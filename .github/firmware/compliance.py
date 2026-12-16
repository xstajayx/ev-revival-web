"""Build a public kit from curated release inputs, or validate every published pair."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

root = Path('ev-revival-local')
downloads = root/'downloads'
registry = Path('.github/firmware/compliance.json')
page = Path('ev-revival-local.html')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def filename(version):
    require(re.fullmatch(r'\d{4}-\d\d-\d\d', version), 'Invalid version')
    return f'EV-Revival-Local-{version}-compliance.zip'


def notices():
    paths = [downloads/'LICENSE', downloads/'THIRD-PARTY-NOTICES.md',
             root/'vendor/ESP-WEB-TOOLS-LICENSE', root/'vendor/THIRD-PARTY-LICENSES.txt',
             *(downloads/'licenses').rglob('*')]
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in paths if p.is_file()}


def permitted(name):
    p = PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or p.as_posix() != name or '\\' in name:
        return False
    if any(c.isspace() for c in name) or p.suffix.lower() in {'.elf','.map','.key','.pem','.bin','.zip'}:
        return False
    return (name in {'README.md','setup.sh','relink.py','source/platformio.ini'}
            or re.fullmatch(r'esptool-[0-9.]+\.tar\.gz', name)
            or re.fullmatch(r'objects/[\w.-]+\.o', name)
            or name.startswith(('source/lib/', 'core/', 'esp32-libs/')))


def package(stage):
    require(stage.is_dir() and not stage.resolve().is_relative_to(Path.cwd()),
            'Use an external directory of reviewed public inputs')
    files = notices()
    for p in stage.rglob('*'):
        require(not p.is_symlink(), f'Symlink in inputs: {p}')
        if p.is_file():
            name = p.relative_to(stage).as_posix()
            require(permitted(name), f'Unexpected build input: {name}')
            files[name] = p.read_bytes()
    files['SHA256SUMS.txt'] = ''.join(f'{sha(files[n])}  {n}\n' for n in sorted(files)).encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as z:
        for n in sorted(files):
            z.writestr(zipfile.ZipInfo(n), files[n], compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def verify(data, version, digest, current):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = set(z.namelist())
        require(len(names) == len(z.namelist()), 'Duplicate ZIP entry')
        sums = {n: h for h,n in (line.split('  ',1) for line in z.read('SHA256SUMS.txt').decode().splitlines())}
        require(set(sums) == names - {'SHA256SUMS.txt'}, 'Incomplete ZIP inventory')
        for name,h in sums.items():
            require(permitted(name) or name.startswith(('downloads/','vendor/')), name)
            require(sha(z.read(name)) == h, f'Bad checksum: {name}')
        for name in ['source/platformio.ini','setup.sh','relink.py','core/cores/esp32/Arduino.h',
                     'source/lib/WebSockets/src/WebSockets.cpp','esp32-libs/ld/sections.ld',
                     'esp32-libs/ld/memory.ld','downloads/LICENSE','downloads/THIRD-PARTY-NOTICES.md']:
            require(z.read(name), f'Empty file: {name}')
        require(any(n.startswith('esptool-') and n.endswith('.tar.gz') for n in names), 'Missing esptool source')
        require(any(n.startswith('esp32-libs/lib/') and n.endswith('.a') for n in names), 'Missing SDK libraries')
        objects = [n for n in names if n.startswith('objects/')]
        require(objects, 'Missing application objects')
        for n in objects:
            obj = z.read(n)
            require(obj[:6] == b'\x7fELF\x01\x01' and obj[16:20] == b'\x01\x00\x5e\x00'
                    and b'.debug_info' not in obj, f'Expected stripped Xtensa relocatable: {n}')
        doc = z.read('README.md').decode()
        require(version in doc and digest in doc, 'Kit does not identify this release')
        if current:
            for n,b in notices().items():
                require(z.read(n) == b, f'Outdated notice: {n}')


def run(stage=None):
    catalog = json.loads((root/'approved-releases.json').read_text())
    pins = json.loads(registry.read_text())
    current = catalog[0]['version']
    manifest = json.loads((root/'manifest.json').read_text())
    require(current == manifest['version'], 'Wrong active release')
    build, = manifest['builds']
    require(build['chipFamily'] == catalog[0]['chipFamily'] and
            build['parts'] == [dict(path=p['path'], offset=p['offset']) for p in catalog[0]['parts']],
            'Manifest does not match current firmware')
    kits, binaries = [], []
    pending = None
    for release in catalog:
        version = release['version']
        part, = release['parts']
        binary = root/part['path']
        digest = sha(binary.read_bytes())
        require(digest == part['sha256'], f'Firmware mismatch: {version}')
        path = downloads/filename(version)
        if stage and version == current:
            require(version not in pins and not path.exists(), 'Cannot replace a historical package')
            pending = data = package(stage)
            pins[version] = dict(firmware=digest, package=sha(data))
        else:
            data = path.read_bytes()
        require(pins[version] == dict(firmware=digest, package=sha(data)), f'Pin mismatch: {version}')
        verify(data, version, digest, version == current)
        kits.append(f'{sha(data)}  {path.name}\n')
        binaries.append(f'{digest}  {binary.name}\n')
    require(len(pins) == len(catalog) and set(pins) == {r['version'] for r in catalog}, 'Release history mismatch')
    html = page.read_text()
    updated = re.sub(r'EV-Revival-Local-\d{4}-\d\d-\d\d-compliance\.zip', filename(current), html)
    updated = re.sub(r'(<p>EV Revival Local · )[^<]+</p>', lambda m:m[1]+catalog[0]['date']+' ('+current+')</p>', updated)
    updated = re.sub(r'(id="verified-release">Version )[^<]+</p>', lambda m:m[1]+current+' · '+catalog[0]['date']+'</p>', updated)
    require(filename(current) in updated and f'({current})' in updated, 'Missing active download')
    outputs = {downloads/'SHA256SUMS.txt': ''.join(kits+binaries),
               root/'firmware/SHA256SUMS.txt': ''.join(binaries), page: updated}
    if pending:
        (downloads/filename(current)).write_bytes(pending)
        registry.write_text(json.dumps(pins, indent=2)+'\n')
        for dest,content in outputs.items():
            dest.write_text(content)
    for dest,content in outputs.items():
        require(dest.read_text() == content, f'Stale generated file: {dest}')
    print('Verified firmware and compliance packages:', ', '.join(pins))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', type=Path, help='Assemble the new active kit from reviewed public inputs')
    run(parser.parse_args().stage)
