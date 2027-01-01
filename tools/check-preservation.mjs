// Independent of firmware release code: fail if website work changes protected bytes.
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const baseline = JSON.parse(readFileSync(new URL('../preservation/esp32-baseline.json',import.meta.url)));
for (const [file, expected] of Object.entries(baseline)) {
  assert.equal(createHash('sha256').update(readFileSync(file)).digest('hex'),expected,`Protected file changed: ${file}`);
}
const localFiles = readdirSync('ev-revival-local',{recursive:true,withFileTypes:true}).filter(e=>e.isFile()).map(e=>`${e.parentPath}/${e.name}`);
for (const file of localFiles) assert(file in baseline,`Unexpected Local file: ${file}`);
console.log(`${Object.keys(baseline).length} protected source files are byte-for-byte identical to main 3906467b4cf5ec54105902ab7e6f69863824ade0.`);
