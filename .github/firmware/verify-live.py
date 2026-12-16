"""Read-only checks of the public Pages release. No credentials or cookies."""
import concurrent.futures
import hashlib
from pathlib import Path
import re
from urllib.request import urlopen

root = Path('ev-revival-local')
page = Path('ev-revival-local.html')
targets = {page, root/'install.js', root/'integrity.mjs', root/'manifest.json',
           root/'vendor/esp-web-tools.js', root/'licences.js', *root.glob('firmware/*.bin')}
targets.update(map(Path, re.findall(r'href="(ev-revival-local/(?:downloads|vendor)/[^"]+)"', page.read_text())))
assert all(p in targets for p in (root/'downloads').rglob('*') if p.is_file())

def check(path):
    url = 'https://ev.jworldcreations.com/' + path.as_posix()
    with urlopen(url, timeout=40) as response:
        if response.status != 200 or response.url != url:
            raise ValueError(f'Unexpected response for {path}')
        data = response.read()
    if data != path.read_bytes():
        raise ValueError(f'Content mismatch for {path}')
    print('PASS',path,len(data),hashlib.sha256(data).hexdigest(),flush=True)

with concurrent.futures.ThreadPoolExecutor(5) as pool:
    tasks = [pool.submit(check, p) for p in sorted(targets)]
with urlopen('https://evrevival.jworldcreations.com/',timeout=30) as response:
    assert response.status == 200 and response.read(1024)
    print('Cloud app public entry HTTP',response.status)
for task in tasks:
    task.result()
print('Verified',len(targets),'live files')
