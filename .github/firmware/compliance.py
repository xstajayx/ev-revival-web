"""Build a public kit from curated release inputs, or validate every published pair."""
import argparse
import hashlib
import io
import json
from pathlib import Path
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


# The retained, reviewed package supplies the exact inventory and hashes for
# this dependency set. Never infer permission from a folder or extension.
REFERENCE = '2026-11-17'
REFERENCE_SHA = 'af976ce62d669e78d1454575a34bbf63d67a06a9ca0ad672525fe746ff31e064'
OBJECTS = {'objects/main.cpp.o', 'objects/nfc_reader.cpp.o', 'objects/touch.cpp.o'}
SITE = {'EV-Revival-Local-info.png', 'EV-Revival-Local-info.webp', 'install.js',
        'install.css', 'licences.js', 'integrity.mjs', 'manifest.json',
        'approved-releases.json', 'vendor/esp-web-tools.js',
        'downloads/SHA256SUMS.txt', 'firmware/SHA256SUMS.txt'}


def profile():
    data = (downloads/filename(REFERENCE)).read_bytes()
    require(sha(data) == REFERENCE_SHA, 'Historical compliance package changed')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: sha(z.read(n)) for n in z.namelist() if n != 'SHA256SUMS.txt'}


def public_notice(name):
    return name.startswith(('downloads/', 'vendor/'))


def check_site(catalog, inventory):
    allowed = SITE | {n for n in inventory if public_notice(n)}
    for release in catalog:
        v = release['version']
        allowed.add('downloads/' + filename(v))
        expected = f'firmware/EV-Revival-Local-ESP32-2432S028-{v}-factory.bin'
        require([p['path'] for p in release['parts']] == [expected], 'Unexpected firmware path')
        allowed.add(expected)
    require(not root.is_symlink(), 'Unexpected release symlink')
    for p in root.rglob('*'):
        require(not p.is_symlink(), f'Unexpected symlink: {p}')
        if not p.is_dir():
            require(p.is_file() and p.relative_to(root).as_posix() in allowed,
                    f'Unreviewed public file: {p}')


PRIVATE = re.compile(
    rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[a-zA-Z0-9_]{30,}'
    rb'|AKIA[A-Z0-9]{16}|(?:/Users/|/home/|/tmp/|[A-Z]:[\\/]Users[\\/])'
    rb'|(?:password|passwd|secret|token|api[_-]?key|ssid|psk)\s*[:=]\s*["\x27]?[\w/+.-]{4,}'
    rb'|#\s*include\s*[<"]|void\s+(?:setup|loop)\s*\(', re.I)


def check_input(name, data, inventory):
    require(name in inventory, f'Unreviewed file: {name}')
    if name in OBJECTS:
        # No embedded debug sections or data appended beyond the ELF section table.
        section_end = int.from_bytes(data[32:36], 'little') + 40 * int.from_bytes(data[48:50], 'little')
        require(section_end == len(data) and data[46:48] == b'\x28\x00' and len(data) >= 52 and data[:6] == b'\x7fELF\x01\x01' and
                data[16:20] == b'\x01\x00\x5e\x00' and b'.symtab' in data and
                b'.rela.' in data and not any(tag in data for tag in
                (b'.debug', b'.zdebug', b'.gnu.lto', b'.gnu_debuglink')),
                f'Expected stripped relocatable Xtensa object: {name}')
    elif name not in {'README.md', 'downloads/THIRD-PARTY-NOTICES.md', 'downloads/LICENSE'}:
        require(sha(data) == inventory[name], f'Changed dependency or licence needs review: {name}')
        return
    # The embedded dashboard assigns response fields to token at runtime.
    if name == 'objects/main.cpp.o':
        data = data.replace(b'response.json();token=d.token;', b'')
        data = data.replace(b"chargers=d.chargers;token=owner?(d.token||'')", b'')
    require(data and not PRIVATE.search(data), f'Possible private content: {name}')


def package(stage, inventory):
    require(stage.is_dir() and not stage.is_symlink() and not stage.resolve().is_relative_to(Path.cwd()),
            'Use an external directory of reviewed public inputs')
    files = notices()
    for p in stage.rglob('*'):
        require(not p.is_symlink(), f'Symlink in inputs: {p}')
        if not p.is_dir():
            name = p.relative_to(stage).as_posix()
            require(name in inventory and not public_notice(name) and p.is_file(),
                    f'Unexpected build input: {name}')
            files[name] = p.read_bytes()
    require(files.keys() == inventory.keys(), 'Incomplete release inputs')
    for name, data in files.items():
        check_input(name, data, inventory)
    files['SHA256SUMS.txt'] = ''.join(f'{sha(files[n])}  {n}\n' for n in sorted(files)).encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as z:
        for n in sorted(files):
            z.writestr(zipfile.ZipInfo(n), files[n], compress_type=zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def verify(data, version, digest, current, inventory, firmware):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = set(z.namelist())
        require(len(names) == len(z.namelist()) and names == set(inventory) | {'SHA256SUMS.txt'},
                'Missing, duplicate or unexpected ZIP entry')
        require(not z.comment and all(not i.comment and not i.extra and
                (i.external_attr >> 16) & 0o170000 in (0, 0o100000) for i in z.infolist()),
                'Unexpected ZIP metadata or symlink')
        lines = z.read('SHA256SUMS.txt').decode().splitlines()
        sums = {n: h for h,n in (line.split('  ',1) for line in lines)}
        require(len(lines) == len(sums) and sums.keys() == inventory.keys(), 'Incomplete ZIP inventory')
        for name,h in sums.items():
            payload = z.read(name)
            require(sha(payload) == h, f'Bad checksum: {name}')
            check_input(name, payload, inventory)
        doc = z.read('README.md').decode()
        elf = firmware[0x100b0:0x100d0].hex()
        require(len(elf) == 64 and elf in doc and version in doc and digest in doc,
                'Kit does not identify this release and embedded ELF')
        if current:
            for n,b in notices().items():
                require(z.read(n) == b, f'Outdated notice: {n}')


def run(stage=None):
    catalog = json.loads((root/'approved-releases.json').read_text())
    pins = json.loads(registry.read_text())
    inventory = profile()
    check_site(catalog, inventory)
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
        firmware = binary.read_bytes()
        digest = sha(firmware)
        require(digest == part['sha256'], f'Firmware mismatch: {version}')
        path = downloads/filename(version)
        if stage and version == current:
            require(version not in pins and not path.exists(), 'Cannot replace a historical package')
            pending = data = package(stage, inventory)
            pins[version] = dict(firmware=digest, package=sha(data))
        else:
            data = path.read_bytes()
        require(pins[version] == dict(firmware=digest, package=sha(data)), f'Pin mismatch: {version}')
        verify(data, version, digest, version == current, inventory, firmware)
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
