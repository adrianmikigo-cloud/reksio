import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { existsSync, readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const root = fileURLToPath(new URL('../', import.meta.url));
globalThis.window = {};
require('./js/data/club-data.js');
const reels = globalThis.window.REKSIO_DATA.reels;

assert.equal(reels.length, 20, 'biblioteka musi zawierać 20 rolek');
assert.equal(new Set(reels.map((reel) => reel.id)).size, 20, 'identyfikatory rolek muszą być unikalne');
assert.deepEqual(reels.map((reel) => reel.number), Array.from({ length: 20 }, (_, index) => String(index + 1).padStart(2, '0')));
for (const reel of reels) {
  for (const key of ['video', 'poster']) {
    const file = `${root}${reel[key]}`;
    assert(existsSync(file), `brak pliku: ${reel[key]}`);
    assert(statSync(file).size > 0, `pusty plik: ${reel[key]}`);
  }
  assert.equal(reel.duration, '00:12');
}
assert.equal(readdirSync(`${root}site/assets/video`).filter((name) => name.endsWith('.mp4')).length, 20);
assert.equal(readdirSync(`${root}site/assets/images`).filter((name) => name.endsWith('.jpg')).length, 20);
console.log('20 rolek: dane, plakaty i pliki MP4 OK');
