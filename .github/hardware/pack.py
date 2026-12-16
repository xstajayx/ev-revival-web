"""Run from .github/hardware with the directory of verified test images."""
import base64, hashlib, json, sys, zipfile
from pathlib import Path
web = Path('../../ev-revival-local')
kit = web/'downloads/EV-Revival-Local-2026-11-17-compliance.zip'
def sha(b):
    return hashlib.sha256(b).hexdigest()
def checked(path, digest):
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError(path)
    return data
factory = checked(next((web/'firmware').glob('*2026-11-17-factory.bin')),
                  '68545af13435c7f508f4f82261f364eef27ba067e196d22b17a8b351196a06ec')
prefix = factory[:65536]
files = {kit.name: checked(kit, 'af976ce62d669e78d1454575a34bbf63d67a06a9ca0ad672525fe746ff31e064'),
         'factory-prefix.bin': prefix}
for doc in ('CHECKLIST.txt','MATERIALS.txt'):
    files[doc] = Path(doc).read_bytes()
builds = []
for name, label, digest in [
    ('baseline','A · Baseline rebuild','89e55d37b813d16b9218d70268e0b4e11190766a75d6d3c9e3ed54bbe557af59'),
    ('FrameworkArduino','B · Modified Arduino-ESP32','7a60d497170275ce229eb9f3bac5253b09b658539ccf4470b7dede0b1e62eec1'),
    ('WebSockets','C · Modified arduinoWebSockets','15c22bd827fc83fc9de983f3569bd1aa4269a66db4e5d4aeb0576c74f5c9244c')]:
    app = checked(Path(sys.argv[1])/(name+'.bin'), digest)
    if len(app)>0x1e0000 or app[0]!=0xe9 or hashlib.sha256(app[:-32]).digest()!=app[-32:]:
        raise ValueError(name)
    data = prefix + app
    builds.append(dict(label=label,id=name,hash=sha(data),size=len(data),bytes=base64.b64encode(data).decode()))
    print(name,len(data),sha(data))
with zipfile.ZipFile(kit) as z:
    for lib,path,entry in [
        ('FrameworkArduino','core/cores/esp32/main.cpp',b'extern "C" void app_main() {'),
        ('WebSockets','source/lib/WebSockets/src/WebSockets.cpp',b'void WebSockets::clientDisconnect(')]:
        lines=z.read(path).splitlines(keepends=True)
        pos,=[i for i,line in enumerate(lines) if line.startswith(entry)]
        lines.insert(pos+1, f'    static volatile unsigned int probe_{lib}; probe_{lib} = 0x1234;\n'.encode())
        files['changes/'+path]=b''.join(lines)+b'\n// EV Revival Local, 2026-12-16: added a volatile bench probe in '+entry.split(b'(')[0]+b'.\n'
html=Path('bench.html').read_text().replace('/*BUILDS*/null',json.dumps(builds)).replace('/*VENDOR*/',(web/'vendor/esp-web-tools.js').read_text())
files['START.html']=html.encode()
files['SHA256SUMS.txt']=''.join(f'{sha(data)}  {path}\n' for path,data in files.items()).encode()
with zipfile.ZipFile('PR42-spare-board.zip','w') as out:
    for path,data in files.items():
        out.writestr(zipfile.ZipInfo(path),data,compress_type=zipfile.ZIP_DEFLATED)
