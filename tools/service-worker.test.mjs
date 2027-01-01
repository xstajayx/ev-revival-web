import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { runInNewContext } from 'node:vm';

function worker(network = async () => new Response('fresh public response')) {
  const events = {}, deleted = [];
  let claimed = false, waitingSkipped = false;
  runInNewContext(readFileSync(new URL('../sw.js', import.meta.url), 'utf8'), {
    URL, Response,
    self: {
      location: { origin: 'https://site.example' },
      clients: { claim: async () => { claimed = true; } },
      skipWaiting: () => { waitingSkipped = true; },
      addEventListener: (name, handler) => { events[name] = handler; },
    },
    caches: {
      keys: async () => ['other-product', 'ev-revival-vendor', 'ev-revival-v1', 'ev-revival-v2'],
      delete: async key => { deleted.push(key); },
      open: () => assert.fail('Retirement worker must never read or write a cache'),
    },
    fetch: network,
  });
  return { events, deleted, claimed: () => claimed, skipped: () => waitingSkipped };
}

test('activation removes only obsolete EV public-site caches, without reloading installer tabs', async () => {
  const w = worker();
  w.events.install();
  assert.equal(w.skipped(), true);
  let done;
  w.events.activate({waitUntil: p => { done = p; }});
  await done;
  assert.deepEqual(w.deleted, ['ev-revival-v1', 'ev-revival-v2']);
  assert.equal(w.claimed(), true);
});

test('installer, downloads, assets, cross-origin and non-GET requests are never intercepted', () => {
  const {events} = worker();
  for (const [url, method, mode] of [
    ['https://other.example/pricing.html', 'GET', 'navigate'],
    ['https://site.example/ev-revival-local.html', 'GET', 'navigate'],
    ['https://site.example/ev-revival-local/manifest.json', 'GET', 'navigate'],
    ['https://site.example/ev-revival-local/firmware/file.bin', 'GET', 'cors'],
    ['https://site.example/ev-revival-local/downloads/package.zip', 'GET', 'cors'],
    ['https://site.example/script.js', 'GET', 'cors'],
    ['https://site.example/login.html', 'POST', 'navigate'],
  ]) events.fetch({request: {url, method, mode}, respondWith: () => assert.fail('Protected request intercepted')});
});

test('online retired navigation always uses a fresh network response', async () => {
  const {events} = worker();
  let response;
  events.fetch({request:{url:'https://site.example/pricing.html',method:'GET',mode:'navigate'},respondWith: p => { response = p; }});
  assert.equal(await (await response).text(), 'fresh public response');
});

test('offline navigation returns closure, never obsolete cached cloud content', async () => {
  const {events} = worker(async () => { throw Error('offline'); });
  let response;
  events.fetch({request:{url:'https://site.example/login.html',method:'GET',mode:'navigate'},respondWith: p => { response = p; }});
  const result = await response;
  assert.equal(result.headers.get('Cache-Control'),'no-store');
  const html = await result.text();
  assert.match(html,/EV Revival Cloud has closed/);
  assert.match(html,/href="\/ev-revival-local.html"/);
  assert.doesNotMatch(html,/<form|firebase|stripe|Start.*trial/i);
});
