#!/usr/bin/env python3
"""检查与发布 plugins/ 里的插件包，只用标准库。

  python3 scripts/plugins.py check [--root 目录] [--base 基线目录 --changed-from 文件 --author 账号] [--maintainer]
  python3 scripts/plugins.py publish --repository <所有者/仓库> --commit <提交>      （只在发布流程里运行）

每个插件一个目录 plugins/<插件 id>/，里面只有一个打包好的 .aplug 与 info.json。这里只核对包的格式与登记信息，
不执行包里的任何东西，也不审查代码。格式与 AIDE+ 的 PluginManifest / PluginIndex 一致；
以应用为准，这里放过的包应用仍可能拒绝，所以提交前要先在 AIDE+ 里导入一次。
"""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

FORMAT = 1
MANIFEST = 'aide-plugin.json'
INFO = 'info.json'
INDEX = 'index.json'
MAX_MANIFEST = 64 * 1024
MAX_INFO = 16 * 1024
MAX_PACKAGE = 64 * 1024 * 1024
MAX_UNPACKED = 512 * 1024 * 1024
MAX_FILES = 20000
MAX_INDEX = 4 * 1024 * 1024
MAX_PLUGINS = 1000
# 比应用的上限（120）短，给附件名 <id>-<versionCode>.aplug 留位置
MAX_ID = 100
MAX_INT = 2 ** 31 - 1

ID = re.compile(r'[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+')
CLASS = re.compile(r'[a-zA-Z_$][a-zA-Z0-9_$]*(\.[a-zA-Z_$][a-zA-Z0-9_$]*)*')
ACCOUNT = re.compile(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}')
# 官方与内置插件的 id；同 id 时应用只认官方的
RESERVED = ('io.github.aideplus.', 'io.github.greglee.', 'io.github.zeroaicy.')
DECLARATIONS = ('languages', 'templates', 'languageServers', 'coursePacks', 'markdownAssets', 'projectTypes')
# 包里的图标；不超过 MAX_INDEX_ICON 的才带进 index.json，应用不用下载包就能显示
ICONS = {'svg': 'image/svg+xml', 'png': 'image/png', 'webp': 'image/webp', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg'}
MAX_ICON = 128 * 1024
MAX_INDEX_ICON = 16 * 1024
# info.json 的字段与最大长度
INFO_FIELDS = {'submitter': 39, 'license': 80, 'author': 80, 'homepage': 300, 'notes': 4000}
INFO_REQUIRED = ('submitter', 'license')


class Invalid(Exception):
    """提交的内容不合格；消息给提交的人看"""


def text(source, key, limit, where, required=False):
    value = source.get(key)
    if value is None:
        if required:
            raise Invalid('%s 缺少 %s' % (where, key))
        return ''
    if not isinstance(value, str) or '\0' in value:
        raise Invalid('%s 的 %s 要是文字' % (where, key))
    value = value.strip()
    if required and not value:
        raise Invalid('%s 的 %s 是空的' % (where, key))
    if len(value) > limit:
        raise Invalid('%s 的 %s 超过 %d 个字符' % (where, key, limit))
    return value


def integer(source, key, default, where):
    value = source.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= MAX_INT:
        raise Invalid('%s 的 %s 要是 1 到 %d 的整数' % (where, key, MAX_INT))
    return value


def https(value, where):
    if value and (not value.startswith('https://') or any(c.isspace() or ord(c) < 32 for c in value)):
        raise Invalid('%s 的 homepage 要以 https:// 开头，不能有空白' % where)


def parse(data, where):
    try:
        value = json.loads(data.decode('utf-8'))
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        raise Invalid('%s 不是 UTF-8 的 JSON：%s' % (where, error))
    if not isinstance(value, dict):
        raise Invalid('%s 要是一个 JSON 对象' % where)
    return value


def entry_names(archive):
    names = set()
    entries = archive.infolist()
    if len(entries) > MAX_FILES:
        raise Invalid('包里的文件超过 %d 个' % MAX_FILES)
    if sum(e.file_size for e in entries) > MAX_UNPACKED:
        raise Invalid('解压后超过 %d MB' % (MAX_UNPACKED >> 20))
    for entry in entries:
        name = entry.orig_filename
        if not name or name.startswith('/') or '\\' in name or '\0' in name or ':' in name.split('/')[0] or '..' in name.split('/'):
            raise Invalid('包里有不安全的路径：%r' % name)
        if entry.flag_bits & 1:
            raise Invalid('包里有加密的文件：%s' % name)
        if name in names:
            raise Invalid('包里有重复的文件：%s' % name)
        names.add(name)
    return names


def limited(archive, name, limit):
    with archive.open(name) as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise Invalid('%s 超过 %d KB' % (name, limit >> 10))
    return data


def directory_name(value, key):
    if not isinstance(value, str):
        raise Invalid('%s 的 %s 要是包里的目录' % (MANIFEST, key))
    value = value.strip().strip('/')
    if '\\' in value or (value and any(part in ('', '.', '..') for part in value.split('/'))):
        raise Invalid('%s 的 %s 不是有效的目录：%r' % (MANIFEST, key, value))
    return value


def array(manifest, key):
    value = manifest.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        raise Invalid('%s 的 %s 要是数组' % (MANIFEST, key))
    return value


def read_icon(archive, names, manifest):
    """清单 icon 指的图片：能进 index.json 时返回 data: 地址，没有或太大时为 None"""
    name = text(manifest, 'icon', 200, MANIFEST)
    if not name:
        return None
    kind = ICONS.get(name.rsplit('.', 1)[-1].lower()) if '.' in name else None
    if kind is None:
        raise Invalid('%s 的 icon 要是 %s 图片：%s' % (MANIFEST, ' / '.join(ICONS), name))
    if name not in names:
        raise Invalid('包里没有清单写的图标 %s' % name)
    data = limited(archive, name, MAX_ICON)
    if not data:
        raise Invalid('图标 %s 是空的' % name)
    if kind == 'image/svg+xml' and re.search(rb'<!(DOCTYPE|ENTITY)', data, re.I):
        raise Invalid('图标 %s 里不能有 DOCTYPE 或 ENTITY' % name)
    return 'data:%s;base64,%s' % (kind, base64.b64encode(data).decode('ascii')) if len(data) <= MAX_INDEX_ICON else None


def check_contents(archive, names, manifest):
    """插件的代码或声明的文件在不在包里"""
    lua = text(manifest, 'lua', 200, MANIFEST)
    entry = text(manifest, 'entry', 300, MANIFEST)
    if lua:
        if not lua.endswith('.lua') or '..' in lua or lua.startswith('/') or '\\' in lua:
            raise Invalid('%s 的 lua 不是有效的脚本路径：%s' % (MANIFEST, lua))
        if lua not in names:
            raise Invalid('包里没有清单写的脚本 %s' % lua)
    elif entry:
        if not CLASS.fullmatch(entry):
            raise Invalid('%s 的 entry 不是有效的类名：%s' % (MANIFEST, entry))
        if 'classes.dex' not in names:
            raise Invalid('包里没有 classes.dex；要提交打包好的插件，不是源码')
        with archive.open('classes.dex') as stream:
            if stream.read(4) != b'dex\n':
                raise Invalid('classes.dex 不是 DEX 文件')
    elif not any(manifest.get(key) for key in DECLARATIONS):
        raise Invalid('%s 里没有 entry、lua，也没有声明任何内容' % MANIFEST)
    for template in array(manifest, 'templates'):
        target = template.get('zip') if isinstance(template, dict) else None
        if not isinstance(target, str) or target.strip() not in names:
            raise Invalid('包里没有模板 %r' % (target,))
    for pack in array(manifest, 'coursePacks'):
        folder = directory_name(pack, 'coursePacks')
        course = (folder + '/' if folder else '') + 'course-pack.json'
        if course not in names:
            raise Invalid('包里没有课程包 %s' % course)
    if manifest.get('markdownAssets'):
        folder = directory_name(manifest['markdownAssets'], 'markdownAssets')
        if not folder or not any(n.startswith(folder + '/') and not n.endswith('/') for n in names):
            raise Invalid('包里没有 markdownAssets 的目录 %r' % folder)


def read_package(path):
    """核对一个 .aplug，返回 (包里的清单原文（解析后的对象）, index.json 里的图标或 None)"""
    if not 0 < path.stat().st_size <= MAX_PACKAGE:
        raise Invalid('插件包不能是空的，也不能超过 %d MB' % (MAX_PACKAGE >> 20))
    try:
        with zipfile.ZipFile(path) as archive:
            names = entry_names(archive)
            if MANIFEST not in names:
                raise Invalid('包的根目录里没有 %s' % MANIFEST)
            manifest = parse(limited(archive, MANIFEST, MAX_MANIFEST), MANIFEST)
            check_contents(archive, names, manifest)
            icon = read_icon(archive, names, manifest)
            broken = archive.testzip()
            if broken:
                raise Invalid('包已损坏：%s' % broken)
    except (zipfile.BadZipFile, zlib.error, NotImplementedError, EOFError, OSError, RuntimeError, ValueError) as error:
        raise Invalid('不是完好的 .aplug（zip）：%s' % error)
    text(manifest, 'id', MAX_ID, MANIFEST, required=True)
    text(manifest, 'name', 80, MANIFEST, required=True)
    text(manifest, 'version', 40, MANIFEST, required=True)
    text(manifest, 'author', 80, MANIFEST)
    text(manifest, 'description', 4000, MANIFEST)
    https(text(manifest, 'homepage', 300, MANIFEST), MANIFEST)
    integer(manifest, 'versionCode', 1, MANIFEST)
    integer(manifest, 'minHostApi', 1, MANIFEST)
    return manifest, icon


def read_info(path):
    if path.stat().st_size > MAX_INFO:
        raise Invalid('%s 超过 %d KB' % (INFO, MAX_INFO >> 10))
    info = parse(path.read_bytes(), INFO)
    unknown = sorted(set(info) - set(INFO_FIELDS))
    if unknown:
        raise Invalid('%s 里有不认识的字段：%s' % (INFO, '、'.join(unknown)))
    values = {key: text(info, key, limit, INFO, key in INFO_REQUIRED) for key, limit in INFO_FIELDS.items()}
    if not ACCOUNT.fullmatch(values['submitter']):
        raise Invalid('%s 的 submitter 要是 GitHub 账号' % INFO)
    https(values['homepage'], INFO)
    return {key: value for key, value in values.items() if value}


class Plugin:
    """plugins/<id>/ 里的一个插件"""

    def __init__(self, directory):
        if directory.is_symlink() or not directory.is_dir():
            raise Invalid('plugins/ 里只能有插件目录')
        files = sorted(directory.iterdir())
        if any(f.is_symlink() or not f.is_file() for f in files):
            raise Invalid('只能有普通文件，不能有子目录或链接')
        packages = [f for f in files if f.name.endswith('.aplug')]
        if len(packages) != 1 or len(files) != 2 or INFO not in [f.name for f in files]:
            raise Invalid('目录里只能有一个打包好的 .aplug 和 %s，不收源代码与其他文件' % INFO)
        self.package = packages[0]
        self.info = read_info(directory / INFO)
        self.manifest, self.icon = read_package(self.package)
        self.id = self.manifest['id'].strip()
        if not ID.fullmatch(self.id):
            raise Invalid('插件 id 要是包名格式，如 com.example.hello：%s' % self.id)
        if self.id != directory.name:
            raise Invalid('目录名要与插件 id 相同：%s' % self.id)
        if self.id.lower().startswith(RESERVED):
            raise Invalid('%s 开头的 id 留给官方插件' % ' / '.join(RESERVED))
        self.version_code = self.manifest.get('versionCode', 1)
        self.size = self.package.stat().st_size
        self.sha256 = hashlib.sha256(self.package.read_bytes()).hexdigest()
        self.tag = '%s-%d' % (self.id, self.version_code)
        self.file = self.tag + '.aplug'

    def entry(self, repository, published):
        """index.json 里的一项，字段见 AIDE+ 的 PluginIndex"""
        entry = {
            'file': self.file,
            'url': 'https://github.com/%s/releases/download/%s/%s' % (repository, self.tag, self.file),
            'size': self.size,
            'sha256': self.sha256,
            'published': published,
        }
        entry.update(self.info)
        if self.icon:
            entry['icon'] = self.icon
        entry['manifest'] = self.manifest
        return entry


def directories(root):
    return sorted(d for d in (root / 'plugins').iterdir() if d.name != '.gitkeep')


def load(root):
    """读 root/plugins，返回 ({id: Plugin}, [不合格的说明])"""
    plugins, problems, folded = {}, [], {}
    for directory in directories(root):
        try:
            plugin = Plugin(directory)
            twin = folded.setdefault(plugin.id.lower(), plugin.id)
            if twin != plugin.id:
                raise Invalid('id 与 %s 只差大小写' % twin)
            plugins[plugin.id] = plugin
        except Invalid as error:
            problems.append('plugins/%s：%s' % (directory.name, error))
    if len(plugins) > MAX_PLUGINS:
        problems.append('插件超过 %d 个，应用读不完' % MAX_PLUGINS)
    return plugins, problems


def render(entries):
    entries = sorted(entries, key=lambda e: e['manifest']['id'])
    data = json.dumps({'format': FORMAT, 'plugins': entries}, ensure_ascii=False, indent=2) + '\n'
    if len(data.encode('utf-8')) > MAX_INDEX and any('icon' in e for e in entries):
        # 先舍图标，列表不能因为图标读不了
        return render([{key: value for key, value in e.items() if key != 'icon'} for e in entries])
    if len(data.encode('utf-8')) > MAX_INDEX:
        raise Invalid('%s 超过 %d MB，应用读不了' % (INDEX, MAX_INDEX >> 20))
    return data


def existing(root, name):
    """(目录在不在, 读得出来的 Plugin 或 None, 读不出来的原因)"""
    directory = root / 'plugins' / name
    if not directory.exists() and not directory.is_symlink():
        return False, None, None
    try:
        return True, Plugin(directory), None
    except Invalid as error:
        return True, None, error


def check_changes(changed, root, base, author, maintainer):
    """一次提交只动一个插件；更新别人的插件、不加版本号就换包都不行"""
    inside = [path for path in changed if path.startswith('plugins/')]
    if not inside:
        return []
    touched = sorted({path.split('/')[1] for path in inside} - {'.gitkeep'})
    problems = []
    if not maintainer:
        outside = [path for path in changed if not path.startswith('plugins/')]
        if outside:
            problems.append('提交插件时不要改别的文件（%s 由发布流程更新）：%s' % (INDEX, '、'.join(outside[:10])))
        if len(touched) > 1:
            problems.append('一次只提交一个插件：%s' % '、'.join(touched))
    for name in touched:
        was, old, broken = existing(base, name)
        _, new, _ = existing(root, name)  # 读不出来的原因 load() 已经报过
        if was and old is None:
            problems.append('plugins/%s：主分支里的版本读不出来，要维护者处理（%s）' % (name, broken))
            continue
        if not maintainer:
            for plugin in (old, new):
                if plugin and plugin.info['submitter'].lower() != author.lower():
                    problems.append('plugins/%s：%s的 submitter 是 %s，提交的人是 %s' % (
                        name, '主分支里' if plugin is old else '这次', plugin.info['submitter'], author or '（未知）'))
                    break
        if old and new and new.sha256 != old.sha256 and new.version_code <= old.version_code:
            problems.append('plugins/%s：换了包就要加大 versionCode（现在是 %d）' % (name, old.version_code))
    return problems


def check(root, base=None, author='', maintainer=False, changed=()):
    plugins, problems = load(root)
    if base is not None:
        problems += check_changes(list(changed), root, base, author, maintainer)
    try:
        render([p.entry('AndroidIDE-CN/AIDE-Plus-Plugins', '2026-01-01T00:00:00Z') for p in plugins.values()])
    except Invalid as error:
        problems.append(str(error))
    return plugins, problems


class GitHub:
    """发布用到的几个 Release 操作（gh 命令行）"""

    def __init__(self, repository, commit):
        self.repository = repository
        self.commit = commit

    def run(self, *arguments):
        return subprocess.run(['gh', *arguments], check=True, stdout=subprocess.PIPE, encoding='utf-8').stdout

    def releases(self):
        """全部 Release，含草稿"""
        pages = json.loads(self.run('api', '--paginate', '--slurp', 'repos/%s/releases?per_page=100' % self.repository))
        return [release for page in pages for release in page]

    def release(self, tag):
        return json.loads(self.run('api', 'repos/%s/releases/tags/%s' % (self.repository, tag)))

    def discard(self, release):
        self.run('api', '--method', 'DELETE', 'repos/%s/releases/%d' % (self.repository, release['id']))

    def create(self, tag, notes, package):
        """先建草稿、传完附件再公开：应用不会看到缺附件的 Release"""
        with tempfile.TemporaryDirectory() as folder:
            body = Path(folder) / 'notes.md'
            body.write_text(notes, encoding='utf-8')
            self.run('release', 'create', tag, '--repo', self.repository, '--draft', '--target', self.commit, '--title', tag,
                     '--notes-file', str(body), '--latest=false', str(package))
        self.run('release', 'edit', tag, '--repo', self.repository, '--draft=false', '--latest=false')


def fence(value):
    """提交的人写的文字放进代码块：不会变成链接、@ 提醒或图片"""
    marks = '`' * max(3, 1 + max((len(m) for m in re.findall('`+', value)), default=0))
    return '%stext\n%s\n%s' % (marks, value, marks)


def release_notes(plugin):
    lines = ['由 `%s` 提交。发布前只核对了包的格式，**没有审查代码**；插件拥有 AIDE+ 的全部权限，安装前请确认信得过。' % plugin.info['submitter'],
             '', 'Submitted by a community member. Only the package format was checked, **not the code**.', '',
             '| | |', '|---|---|', '| id | `%s` |' % plugin.id, '| versionCode | %d |' % plugin.version_code,
             '| SHA-256 | `%s` |' % plugin.sha256, '', fence('License: ' + plugin.info['license'])]
    if plugin.info.get('notes'):
        lines += ['', fence(plugin.info['notes'])]
    return '\n'.join(lines) + '\n'


def publish_one(plugin, github, releases):
    """保证这个版本有公开的 Release，返回公开的时间；已发布过的只核对，不覆盖"""
    found = releases.get(plugin.tag)
    if found is None:
        with tempfile.TemporaryDirectory() as folder:
            package = Path(folder) / plugin.file
            package.write_bytes(plugin.package.read_bytes())
            github.create(plugin.tag, release_notes(plugin), package)
        found = github.release(plugin.tag)
    asset = next((a for a in found['assets'] if a['name'] == plugin.file), None)
    digest = asset.get('digest') if asset else None
    if asset is None or asset['size'] != plugin.size or (digest and digest != 'sha256:' + plugin.sha256):
        raise Invalid('%s 已发布过，附件与仓库里的包不同；换了包要加大 versionCode' % plugin.tag)
    return found['published_at']


def publish(root, repository, github):
    """发布还没发布的版本，重写 index.json；返回出错的说明。一个插件出错不影响其余的，它在目录里保留原来那一项"""
    plugins, problems = load(root)
    previous = {e['manifest']['id']: e for e in json.loads((root / INDEX).read_text(encoding='utf-8'))['plugins']}
    releases, wanted = {}, {p.tag for p in plugins.values()}
    for release in github.releases():
        if not release['draft']:
            releases[release['tag_name']] = release
        elif release['tag_name'] in wanted:
            github.discard(release)  # 上次没传完的
    entries = []
    for directory in directories(root):
        name = directory.name
        try:
            if name in plugins:
                entries.append(plugins[name].entry(repository, publish_one(plugins[name], github, releases)))
                continue
        except (Invalid, subprocess.CalledProcessError) as error:
            problems.append('%s：%s' % (name, error))
        if name in previous:
            entries.append(previous[name])
    (root / INDEX).write_text(render(entries), encoding='utf-8', newline='\n')
    return problems


def report(problems):
    for problem in problems:
        print('✗ ' + problem)
    return 1 if problems else 0


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    checker = commands.add_parser('check', help='核对 plugins/')
    checker.add_argument('--root', type=Path, default=Path('.'))
    checker.add_argument('--base', type=Path, help='主分支的检出目录；给了就一并核对这次改动')
    checker.add_argument('--changed-from', type=Path, help='改动路径的列表，用 NUL 分隔（git diff --name-only -z）')
    checker.add_argument('--author', default='', help='提交的人的 GitHub 账号')
    checker.add_argument('--maintainer', action='store_true', help='维护者提交：不限制文件与提交人')
    publisher = commands.add_parser('publish', help='发布新版本并更新 index.json')
    publisher.add_argument('--root', type=Path, default=Path('.'))
    publisher.add_argument('--repository', required=True)
    publisher.add_argument('--commit', required=True)
    options = parser.parse_args(arguments)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if options.command == 'publish':
        return report(publish(options.root, options.repository, GitHub(options.repository, options.commit)))
    changed = []
    if options.changed_from:
        changed = [p for p in options.changed_from.read_bytes().decode('utf-8', 'replace').split('\0') if p]
    plugins, problems = check(options.root, options.base, options.author, options.maintainer, changed)
    for plugin in plugins.values():
        print('✓ %s %s (%d)  %d bytes  %s' % (plugin.id, plugin.manifest['version'], plugin.version_code, plugin.size, plugin.sha256))
    return report(problems)


if __name__ == '__main__':
    sys.exit(main())
