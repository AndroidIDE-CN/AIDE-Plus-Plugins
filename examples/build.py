#!/usr/bin/env python3
"""Packages the examples as out/<example>.aplug. Python 3.10 or later, no other Python packages.

    python3 examples/build.py                     the examples without Java code
    python3 examples/build.py ini-viewer          only this one
    python3 examples/build.py markdown-mark --sdk <Android SDK> --api aide-plugin-api-<version>.jar

An example with src/ is Java: it also needs a JDK (11 or later), the Android SDK (a platform and build-tools) and the plugin
API from the AIDE+ releases, https://github.com/AndroidIDE-CN/AIDE-Plus/releases. Copy this file next to your own plugins,
it packs any folder with an aide-plugin.json.

In the package every folder inside a folder called templates/ becomes <name>.zip, everything else keeps its place.
"""
import argparse
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
MANIFEST = 'aide-plugin.json'
# Classes that AIDE+ provides at run time and the plugin API jar does not contain: (Maven path, SHA-256)
LIBRARIES = {
    'markdown-mark': [('org/commonmark/commonmark/0.24.0/commonmark-0.24.0.jar',
                       '679338e0b7fc15c02d275d598654b01a149893bc28a87992e90123c8d06af25b')],
}


def children(folder):
    """The folder's entries in a fixed order, without hidden ones"""
    return sorted(p for p in folder.iterdir() if not p.name.startswith('.') and p.name != '__pycache__')


def files(folder):
    """Every file of a template, hidden ones (.gitignore) too"""
    return sorted(p for p in folder.rglob('*') if p.is_file() and p.name != '.DS_Store')


def write(archive, name, data):
    # A fixed time keeps the package identical when nothing changed
    info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def template(folder):
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as archive:
        for path in files(folder):
            write(archive, path.relative_to(folder).as_posix(), path.read_bytes())
    return data.getvalue()


def pack(archive, root, folder):
    for path in children(folder):
        name = path.relative_to(root).as_posix()
        if path.is_file():
            write(archive, name, path.read_bytes())
        elif folder.name == 'templates':
            write(archive, name + '.zip', template(path))
        elif name not in ('src', 'out', 'build'):
            pack(archive, root, path)


def newest(folder, name):
    """The file in the subfolder with the highest version number"""
    found = [p for p in folder.glob('*/' + name) if p.is_file()]
    if not found:
        sys.exit('%s not found in %s' % (name, folder))
    return max(found, key=lambda p: [int(n) for n in re.findall(r'\d+', p.parent.name)])


def library(path, sha256):
    target = OUT / 'libs' / path.rsplit('/', 1)[1]
    if not target.is_file():
        with urllib.request.urlopen('https://repo.maven.apache.org/maven2/' + path, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != sha256:
            sys.exit('wrong checksum: ' + path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return target


def dex(example, options):
    if not options.sdk or not options.api:
        sys.exit('%s is a Java plugin: pass --sdk and --api, see --help' % example.name)
    android = newest(options.sdk / 'platforms', 'android.jar')
    d8 = newest(options.sdk / 'build-tools', 'd8.bat' if os.name == 'nt' else 'd8')
    provided = [options.api, *(library(*one) for one in LIBRARIES.get(example.name, ()))]
    work = Path(tempfile.mkdtemp(prefix='aplug-'))
    try:
        classes = work / 'classes'
        subprocess.run(['javac', '--release', '11', '-encoding', 'UTF-8', '-cp', os.pathsep.join(map(str, [android, *provided])),
                        '-d', str(classes), *map(str, sorted((example / 'src').rglob('*.java')))], check=True)
        command = [str(d8), '--min-api', '26', '--lib', str(android), '--output', str(work)]
        for jar in provided:
            command += ['--classpath', str(jar)]
        subprocess.run(command + [str(p) for p in sorted(classes.rglob('*.class'))], check=True)
        return (work / 'classes.dex').read_bytes()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def build(example, options):
    code = dex(example, options) if (example / 'src').is_dir() else None
    OUT.mkdir(exist_ok=True)
    target = OUT / (example.name + '.aplug')
    with zipfile.ZipFile(target, 'w') as archive:
        if code:
            write(archive, 'classes.dex', code)
        pack(archive, example, example)
    print(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('example', nargs='*')
    parser.add_argument('--sdk', type=Path, default=os.environ.get('ANDROID_HOME') and Path(os.environ['ANDROID_HOME']))
    parser.add_argument('--api', type=Path, help='aide-plugin-api-<version>.jar')
    options = parser.parse_args()
    examples = [HERE / name for name in options.example] or [p for p in children(HERE) if (p / MANIFEST).is_file()]
    for example in examples:
        if not (example / MANIFEST).is_file():
            sys.exit('no %s in %s' % (MANIFEST, example))
        if not options.example and (example / 'src').is_dir() and not (options.sdk and options.api):
            print('skipped %s: needs --sdk and --api' % example.name)
            continue
        build(example, options)


if __name__ == '__main__':
    main()
