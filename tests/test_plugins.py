import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import plugins as repo  # noqa: E402

REPOSITORY = 'AndroidIDE-CN/AIDE-Plus-Plugins'
PREFIX = 'https://github.com/AndroidIDE-CN/AIDE-Plus-Plugins/releases/download/'


def manifest(**changes):
    value = {'id': 'com.example.hello', 'name': 'Hello', 'version': '1.0', 'versionCode': 1, 'entry': 'com.example.hello.Hello'}
    value.update(changes)
    return {k: v for k, v in value.items() if v is not None}


def package(data, files=None):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        if data is not None:
            z.writestr(repo.MANIFEST, data if isinstance(data, (str, bytes)) else json.dumps(data))
        for name, content in ({'classes.dex': b'dex\n035\0'} if files is None else files).items():
            z.writestr(name, content)
    return out.getvalue()


class FakeGitHub:
    def __init__(self, releases=()):
        self.published = {r['tag_name']: r for r in releases}
        self.created, self.discarded, self.fail = [], [], set()

    def releases(self):
        return list(self.published.values())

    def release(self, tag):
        return self.published[tag]

    def discard(self, release):
        self.discarded.append(release['tag_name'])

    def create(self, tag, notes, package):
        if tag in self.fail:
            raise repo.subprocess.CalledProcessError(1, ['gh'])
        self.created.append((tag, notes))
        self.published[tag] = {'id': 1, 'tag_name': tag, 'draft': False, 'published_at': '2026-12-02T00:00:00Z',
                               'assets': [{'name': package.name, 'size': package.stat().st_size,
                                           'digest': 'sha256:' + repo.hashlib.sha256(package.read_bytes()).hexdigest()}]}


class PluginsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.base = Path(folder.name) / 'pr', Path(folder.name) / 'base'
        for root in (self.root, self.base):
            (root / 'plugins').mkdir(parents=True)
            (root / 'plugins/.gitkeep').touch()
            (root / 'index.json').write_text('{"format": 1, "plugins": []}', encoding='utf-8')

    def put(self, root, data=None, files=None, info=None, name=None):
        data = manifest() if data is None else data
        folder = root / 'plugins' / (name or data['id'])
        folder.mkdir(exist_ok=True)
        (folder / 'plugin.aplug').write_bytes(package(data, files))
        (folder / 'info.json').write_text(json.dumps({'submitter': 'octocat', 'license': 'MIT', **(info or {})}), encoding='utf-8')
        return folder

    def problems(self, **options):
        return repo.check(self.root, **options)[1]

    def rejects(self, expected, data=None, files=None, info=None, name=None):
        with self.subTest(expected):
            folder = self.put(self.root, data, files, info, name)
            problems = self.problems()
            self.assertEqual(1, len(problems), problems)
            self.assertIn(expected, problems[0])
            for f in folder.iterdir():
                f.unlink()
            folder.rmdir()

    def test_repository_itself_is_valid(self):
        self.assertEqual([], repo.check(ROOT)[1])
        json.loads((ROOT / 'index.json').read_text(encoding='utf-8'))

    def test_accepts_every_kind_of_plugin(self):
        self.put(self.root)
        self.put(self.root, manifest(id='com.example.lua', entry=None, lua='main.lua'), {'main.lua': 'aide.log("hi")'})
        self.put(self.root, manifest(id='com.example.language', entry=None, languages=[{'id': 'x'}]), {})
        self.put(self.root, manifest(id='com.example.course', entry=None, coursePacks=['courses/']), {'courses/course-pack.json': '{}'})
        self.put(self.root, manifest(id='com.example.template', entry=None, templates=[{'name': 'T', 'zip': 't/a.zip'}]), {'t/a.zip': b'PK'})
        self.put(self.root, manifest(id='com.example.markdown', entry=None, markdownAssets='md'), {'md/a.js': ''})
        self.put(self.root, manifest(id='com.example.project', entry=None, projectTypes=[{'id': 'x'}]), {})
        plugins, problems = repo.check(self.root)
        self.assertEqual([], problems)
        self.assertEqual(7, len(plugins))

    def test_icon_goes_into_the_index(self):
        def index(files, **changes):
            self.put(self.root, manifest(**changes), {'classes.dex': b'dex\n', **files})
            plugins, problems = repo.check(self.root)
            self.assertEqual([], problems)
            entry = json.loads(repo.render([p.entry(REPOSITORY, '') for p in plugins.values()]))['plugins'][0]
            return entry.get('icon')

        self.assertIsNone(index({}))
        self.assertEqual('data:image/svg+xml;base64,PHN2Zy8+', index({'icon.svg': '<svg/>'}, icon='icon.svg'))
        self.assertEqual('data:image/png;base64,AAAA', index({'art/i.PNG': b'\0\0\0'}, icon='art/i.PNG'))
        self.assertIsNone(index({'i.webp': b'x' * (repo.MAX_INDEX_ICON + 1)}, icon='i.webp'))

    def test_rejects_bad_icons(self):
        def rejects(expected, icon, files):
            self.rejects(expected, manifest(icon=icon), {'classes.dex': b'dex\n', **files})

        rejects('要是 svg', 'icon.gif', {'icon.gif': b'GIF'})
        rejects('要是 svg', 'icon', {'icon': b'x'})
        rejects('没有清单写的图标', 'icon.svg', {})
        rejects('是空的', 'icon.svg', {'icon.svg': b''})
        rejects('DOCTYPE', 'icon.svg', {'icon.svg': '<!doctype svg [<!ENTITY a "b">]><svg/>'})
        rejects('超过 128 KB', 'icon.png', {'icon.png': b'x' * (repo.MAX_ICON + 1)})

    def test_a_full_index_loses_its_icons_first(self):
        entries = [{'icon': 'data:' + 'x' * 1000, 'manifest': {'id': 'p%03d' % i}} for i in range(5)]
        self.assertIn('"icon"', repo.render(entries))
        with unittest.mock.patch.object(repo, 'MAX_INDEX', 2000):
            self.assertNotIn('"icon"', repo.render(entries))
        with unittest.mock.patch.object(repo, 'MAX_INDEX', 10), self.assertRaises(repo.Invalid):
            repo.render(entries)

    def test_examples_would_pass(self):
        subprocess.run([sys.executable, '-B', str(ROOT / 'examples/build.py')], check=True, stdout=subprocess.DEVNULL)
        for example in ('ini-viewer', 'hugo-site'):
            data = json.loads((ROOT / 'examples' / example / repo.MANIFEST).read_text(encoding='utf-8'))
            folder = self.root / 'plugins' / data['id']
            folder.mkdir()
            (folder / 'a.aplug').write_bytes((ROOT / 'examples/out' / (example + '.aplug')).read_bytes())
            (folder / 'info.json').write_text('{"submitter": "octocat", "license": "MIT"}', encoding='utf-8')
        plugins, problems = repo.check(self.root)
        self.assertEqual([], problems)
        self.assertTrue(all(p.icon for p in plugins.values()))

    def test_rejects_bad_packages(self):
        self.rejects('没有 classes.dex', files={'src/Hello.java': 'class Hello {}'})
        self.rejects('不是 DEX', files={'classes.dex': b'PK\x03\x04'})
        self.rejects('不安全的路径', files={'classes.dex': b'dex\n', '../evil': ''})
        self.rejects('不安全的路径', files={'classes.dex': b'dex\n', '/evil': ''})
        self.rejects('没有清单写的脚本', manifest(entry=None, lua='main.lua'), {})
        self.rejects('有效的脚本路径', manifest(entry=None, lua='../main.lua'), {})
        self.rejects('没有声明任何内容', manifest(entry=None), {})
        self.rejects('没有模板', manifest(entry=None, templates=[{'zip': 'a.zip'}]), {})
        self.rejects('没有课程包', manifest(entry=None, coursePacks=['a']), {})
        self.rejects('有效的目录', manifest(entry=None, coursePacks=['../a']), {})
        self.rejects('没有 markdownAssets', manifest(entry=None, markdownAssets='md'), {'md/': ''})
        self.rejects('有效的类名', manifest(entry='com.example.1'))
        self.rejects('缺少 name', manifest(name=None))
        self.rejects('versionCode', manifest(versionCode='2'))
        self.rejects('versionCode', manifest(versionCode=0))
        self.rejects('versionCode', manifest(versionCode=2 ** 31))
        self.rejects('minHostApi', manifest(minHostApi=True))
        self.rejects('https', manifest(homepage='http://example.com'))
        self.rejects('超过', manifest(description='x' * 4001))
        self.rejects('超过 64 KB', manifest(extra='x' * 70000))
        self.rejects('包名格式', manifest(id='hello'))
        self.rejects('目录名', manifest(), name='com.example.other')
        self.rejects('留给官方', manifest(id='io.github.aideplus.hello'))
        self.rejects('不认识的字段', info={'stars': 5})
        self.rejects('GitHub 账号', info={'submitter': 'a/b'})
        self.rejects('缺少 license', info={'license': None})

    def test_rejects_broken_archives(self):
        folder = self.put(self.root)
        good = (folder / 'plugin.aplug').read_bytes()
        for data in (b'', b'not a zip', good[:-30], package(None), package('[]'), package(b'\xff')):
            (folder / 'plugin.aplug').write_bytes(data)
            self.assertEqual(1, len(self.problems()), data[:20])
        stored = io.BytesIO()
        with zipfile.ZipFile(stored, 'w') as z:
            z.writestr(repo.MANIFEST, json.dumps(manifest()))
            z.writestr('classes.dex', b'dex\n035\0')
        (folder / 'plugin.aplug').write_bytes(stored.getvalue().replace(b'dex\n035\0', b'dex\n036\0'))
        self.assertIn('CRC', self.problems()[0])

    def test_only_finished_packages(self):
        folder = self.put(self.root)
        (folder / 'Hello.java').write_text('class Hello {}', encoding='utf-8')
        self.assertIn('不收源代码', self.problems()[0])
        (folder / 'Hello.java').unlink()
        (folder / 'second.aplug').write_bytes(b'')
        self.assertIn('只能有一个', self.problems()[0])
        (folder / 'second.aplug').unlink()
        (folder / 'src').mkdir()
        self.assertIn('子目录', self.problems()[0])
        (folder / 'src').rmdir()
        (self.root / 'plugins/readme.md').write_text('x', encoding='utf-8')
        self.assertIn('只能有插件目录', self.problems()[0])

    def review(self, changed, author='octocat', maintainer=False):
        return self.problems(base=self.base, author=author, maintainer=maintainer, changed=changed)

    def test_new_plugin_by_its_submitter(self):
        self.put(self.root)
        changed = ['plugins/com.example.hello/plugin.aplug', 'plugins/com.example.hello/info.json']
        self.assertEqual([], self.review(changed, 'OctoCat'))
        self.assertIn('提交的人是 someone', self.review(changed, 'someone')[0])
        self.assertIn('未知', self.review(changed, '')[0])
        self.assertEqual([], self.review(changed, 'someone', maintainer=True))
        self.assertIn('不要改别的文件', self.review(changed + ['index.json'])[0])
        self.assertIn('不要改别的文件', self.review(changed + ['scripts/plugins.py'])[0])
        self.assertIn('一次只提交一个', self.review(changed + ['plugins/com.example.b/info.json'])[0])

    def test_updates(self):
        changed = ['plugins/com.example.hello/plugin.aplug']
        self.put(self.base)
        self.put(self.root, manifest(version='1.1'))
        self.assertIn('加大 versionCode', self.review(changed)[0])
        self.assertIn('加大 versionCode', self.review(changed, maintainer=True)[0])
        self.put(self.root, manifest(version='1.1', versionCode=2))
        self.assertEqual([], self.review(changed))
        # 别人把 submitter 改成自己，也更新不了
        self.put(self.root, manifest(version='1.1', versionCode=2), info={'submitter': 'mallory'})
        self.assertIn('主分支里的 submitter 是 octocat', self.review(changed, 'mallory')[0])
        self.assertIn('这次的 submitter 是 mallory', self.review(changed, 'octocat')[0])

    def test_removal(self):
        self.put(self.base)
        changed = ['plugins/com.example.hello/plugin.aplug', 'plugins/com.example.hello/info.json']
        self.assertEqual([], self.review(changed))
        self.assertIn('提交的人是 mallory', self.review(changed, 'mallory')[0])

    def test_changes_elsewhere_are_not_restricted(self):
        self.assertEqual([], self.review(['README.md', 'scripts/plugins.py'], 'someone'))

    def test_publish_matches_what_the_app_accepts(self):
        self.put(self.root, info={'notes': '```\n@everyone\n```', 'homepage': 'https://example.com'})
        github = FakeGitHub()
        self.assertEqual([], repo.publish(self.root, REPOSITORY, github))
        index = json.loads((self.root / 'index.json').read_text(encoding='utf-8'))
        self.assertEqual(1, index['format'])
        entry, = index['plugins']
        data = (self.root / 'plugins/com.example.hello/plugin.aplug').read_bytes()
        self.assertEqual({
            'file': 'com.example.hello-1.aplug', 'url': PREFIX + 'com.example.hello-1/com.example.hello-1.aplug', 'size': len(data),
            'sha256': repo.hashlib.sha256(data).hexdigest(), 'published': '2026-12-02T00:00:00Z', 'submitter': 'octocat', 'license': 'MIT',
            'homepage': 'https://example.com', 'notes': '```\n@everyone\n```', 'manifest': manifest()}, entry)
        self.assertRegex(entry['file'], r'^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.aplug$')
        self.assertIn('````text\n```\n@everyone\n```\n````', github.created[0][1])
        # 再跑一遍不重发，目录不变
        before = (self.root / 'index.json').read_bytes()
        self.assertEqual([], repo.publish(self.root, REPOSITORY, github))
        self.assertEqual(1, len(github.created))
        self.assertEqual(before, (self.root / 'index.json').read_bytes())

    def test_longest_id_still_fits_the_file_name(self):
        name = 'a.' + 'b' * (repo.MAX_ID - 2)
        self.put(self.root, manifest(id=name, versionCode=repo.MAX_INT))
        plugin = repo.check(self.root)[0][name]
        self.assertRegex(plugin.file, r'^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.aplug$')

    def test_a_published_version_is_never_replaced(self):
        self.put(self.root)
        github = FakeGitHub()
        repo.publish(self.root, REPOSITORY, github)
        first = (self.root / 'index.json').read_bytes()
        self.put(self.root, manifest(name='Other'))
        self.assertIn('附件与仓库里的包不同', repo.publish(self.root, REPOSITORY, github)[0])
        self.assertEqual(1, len(github.created))
        self.assertEqual(first, (self.root / 'index.json').read_bytes())

    def test_one_failure_does_not_stop_the_others(self):
        self.put(self.root)
        self.put(self.root, manifest(id='com.example.b'))
        github = FakeGitHub()
        github.fail.add('com.example.b-1')
        self.assertEqual(1, len(repo.publish(self.root, REPOSITORY, github)))
        ids = [e['manifest']['id'] for e in json.loads((self.root / 'index.json').read_text(encoding='utf-8'))['plugins']]
        self.assertEqual(['com.example.hello'], ids)

    def test_unfinished_drafts_are_replaced(self):
        self.put(self.root)
        github = FakeGitHub([{'id': 7, 'tag_name': 'com.example.hello-1', 'draft': True, 'published_at': None, 'assets': []},
                             {'id': 8, 'tag_name': 'other', 'draft': True, 'published_at': None, 'assets': []}])
        self.assertEqual([], repo.publish(self.root, REPOSITORY, github))
        self.assertEqual(['com.example.hello-1'], github.discarded)
        self.assertEqual(1, len(github.created))

    def test_removed_plugins_leave_the_index(self):
        folder = self.put(self.root)
        github = FakeGitHub()
        repo.publish(self.root, REPOSITORY, github)
        for f in folder.iterdir():
            f.unlink()
        folder.rmdir()
        self.assertEqual([], repo.publish(self.root, REPOSITORY, github))
        self.assertEqual({'format': 1, 'plugins': []}, json.loads((self.root / 'index.json').read_text(encoding='utf-8')))

    def test_command_line(self):
        self.put(self.root)
        listing = self.root.parent / 'changed'
        listing.write_bytes(b'plugins/com.example.hello/plugin.aplug\0plugins/com.example.hello/info.json\0')
        arguments = ['check', '--root', str(self.root), '--base', str(self.base), '--changed-from', str(listing), '--author']
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(0, repo.main(arguments + ['octocat']))
            self.assertEqual(1, repo.main(arguments + ['mallory']))
        self.assertIn('✓ com.example.hello 1.0 (1)', out.getvalue())


class WorkflowsTest(unittest.TestCase):
    """提交里的内容是别人写的：检查它的任务不能有写权限，也不能运行它带来的脚本"""

    def read(self, name):
        return (ROOT / '.github/workflows' / name).read_text(encoding='utf-8')

    def test_pull_requests_are_checked_without_write_access(self):
        check = self.read('check.yml')
        self.assertIn('permissions: {}', check)
        self.assertNotIn('pull_request_target', check)
        self.assertNotIn(': write', check)
        self.assertNotIn('secrets.', check)
        self.assertIn('python3 -I base/scripts/plugins.py check', check)

    def test_actions_are_pinned(self):
        for name in ('check.yml', 'publish.yml'):
            uses = [line.split('uses:')[1].strip() for line in self.read(name).splitlines() if 'uses:' in line]
            self.assertTrue(uses)
            for use in uses:
                self.assertRegex(use, r'^[\w./-]+@[0-9a-f]{40} # v')

    def test_only_publishing_can_write(self):
        publish = self.read('publish.yml')
        self.assertNotIn('pull_request', publish)
        self.assertEqual(1, publish.count(': write'))
        self.assertIn("github.ref == 'refs/heads/main'", publish)


if __name__ == '__main__':
    unittest.main()
