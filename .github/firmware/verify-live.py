"""Read-only checks of the public Pages release. No credentials or cookies."""
import concurrent.futures
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen

# Compare the generated licence pages against the same build used for Pages.
output = tempfile.TemporaryDirectory()
subprocess.run(['node', 'tools/build-public.mjs', output.name], check=True)
root = Path('ev-revival-local')
page = Path('ev-revival-local.html')
targets = {page, root/'install.js', root/'integrity.mjs', root/'manifest.json',
           root/'vendor/esp-web-tools.js', root/'licences.js', *root.glob('firmware/*.bin')}
targets.update(map(Path, re.findall(r'href="(ev-revival-local/(?:downloads|vendor)/[^"]+)"', page.read_text())))
targets.update((root/'downloads').glob('*-compliance.zip'))
assert all(f.relative_to(output.name) in targets
           for f in (Path(output.name)/root/'downloads').rglob('*') if f.is_file())

def check(path):
    url = 'https://ev.jworldcreations.com/' + path.as_posix()
    with urlopen(url, timeout=40) as response:
        if response.status != 200 or response.url != url:
            raise ValueError(f'Unexpected response for {path}')
        data = response.read()
    if data != (Path(output.name)/path).read_bytes():
        raise ValueError(f'Content mismatch for {path}')
    if path.suffix in ('.zip','.bin'):
        print(f'::notice::{path} {len(data)} bytes SHA256 {hashlib.sha256(data).hexdigest()}')

with concurrent.futures.ThreadPoolExecutor(5) as pool:
    tasks = [pool.submit(check, p) for p in sorted(targets)]
failures = {}
for path, task in zip(sorted(targets),tasks):
    error = task.exception()
    if error:
        failures.setdefault(str(error), []).append(path.name)
for error, names in failures.items():
    print(f"::error::{len(names)} failures including {names[:3]} {error}")
print(f"::notice::{sum(not t.exception() for t in tasks)} of {len(tasks)} live files matched")
try:
    with urlopen('https://evrevival.jworldcreations.com/',timeout=30) as response:
        assert response.status == 200 and response.read(1024)
        print('::notice::Cloud app public entry HTTP',response.status)
except Exception as error:
    print('::error::Cloud entry',error)
    raise
if failures:
    raise SystemExit(1)

# Upstream citations are supplementary. The licence copies above are local.
index = (root/'downloads/licenses/esp32-sdk/INDEX.md').read_text()
urls = set(re.findall(r'\]\((https://[^)]+)\)', index))
def citation(url):
    try:
        with urlopen(url, timeout=20) as response:
            if response.status == 200 and response.read(1):
                return True
    except OSError as error:
        print(f'::warning::{url} {error}')
    return False

with concurrent.futures.ThreadPoolExecutor(4) as pool:
    print(f'::notice::{sum(pool.map(citation, urls))} of {len(urls)} upstream citations available')
