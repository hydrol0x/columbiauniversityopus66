// What the page's reader (file.js) finds in the file of an own head, as a table: the same text that the engine prints with HEADTEST=1 (src/headsay.cpp).
//   node web/ownhead/test/say.mjs FILE.head [mean head]
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url'; import { CORNERS, STEP, readHead } from '../file.js';
const HERE = path.dirname(fileURLToPath(import.meta.url)), [, , file, mean = path.join(HERE, '../../../assets/ownhead/shared/face.bin')] = process.argv; if (!file) { console.error('node web/ownhead/test/say.mjs FILE.head [mean head]'); process.exit(2); }
// of the mean head: places, how open and how thick each corner is (side A's face.bin, packed as tools/person/pack.py does it)
function meanOf(name) {
  const d = fs.readFileSync(name), k = d.readUInt32LE(4), z = zlib.inflateSync(d.subarray(8)), rows = z.length / k, a = Buffer.alloc(z.length); for (let c = 0; c < k; c++) for (let r = 0, q = 0; r < rows; r++) a[r * k + c] = q = q + z[c * rows + r] & 255;
  let o = 32; for (let n = a.readUInt32LE(o), i = (o += 4, 0); i < n; i++) o += 1 + a[o]; o += 60; if (a.toString('latin1', 0, 4) !== 'FACE' || a.readUInt32LE(o) !== CORNERS) throw new Error('not the mean head'); const at = i => o + 16 + i * 36, shapes = a.readUInt32LE(o + 12);
  return { p: Float32Array.from({ length: CORNERS * 3 }, (_, i) => a.readFloatLE(at(i / 3 | 0) + i % 3 * 4)), x: Uint8Array.from({ length: CORNERS * 2 }, (_, i) => a[at(i >> 1) + 33 + (i & 1)]), shapes };
}
const f32 = Math.fround, m = meanOf(mean), h = await readHead(fs.readFileSync(file)), out = [], say = s => out.push(s), sum = () => ({ all: 0, order: 0, k: 0, add(v) { this.all += v; this.order += v * (this.k++ % 97 + 1); } }), told = (what, s) => `  ${what} ${s.all} ${s.order}`, near = v => { const r = Math.round(Math.abs(v)); return v < 0 ? 0 - r : r; };
const sizeOf = b => { if (!b) return 0; for (let i = 2; ;) { const c = b[i + 1]; if (c >= 0xc0 && c <= 0xc2) return b[i + 7] << 8 | b[i + 8]; i += 2 + (b[i + 2] << 8 | b[i + 3]); } };
const oct = (v, i) => { const l = Math.abs(v[i]) + Math.abs(v[i + 1]) + Math.abs(v[i + 2]); let x = v[i] / l, y = v[i + 1] / l; if (v[i + 2] < -1e-6) { const q = x; x = (1 - Math.abs(y)) * (q < 0 ? -1 : 1); y = (1 - Math.abs(q)) * (y < 0 ? -1 : 1); } return [near(x * 127), near(y * 127)]; }, smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const at = Float32Array.from(m.p, (v, i) => f32(v + f32(h.MOVE[i] * f32(STEP)))), K = h.KIND || { hair: 255, form: 0, beard: 0, glasses: 0, height: 1, wide: 1 }, T = h.TONE;
say(`body ${h.body & 7}`); say(`ready ${K.hair ?? 255} form ${K.form} beard ${K.beard} glasses ${K.glasses} height ${K.height.toFixed(2)} width ${K.wide.toFixed(2)}`); for (const k of ['skin', 'hair', 'brow', 'rim', 'iris', 'limbs']) say(`${k} ${T[k].join(' ')}`); for (const e of [0, 3]) say(`eye ${[0, 1, 2].map(k => T.eyes[e + k].toFixed(5)).join(' ')}`);
for (const k of [0, 490, 503, 5339, CORNERS - 1]) say(`corner ${k}: ${[0, 1, 2].map(c => at[k * 3 + c].toFixed(4)).join(' ')}`); ['x', 'y', 'z'].forEach((n, c) => { const s = sum(); for (let k = 0; k < CORNERS; k++) s.add(h.MOVE[k * 3 + c]); say(told('moves ' + n, s)); });
if (!h.OPEN) say('openness of the mean head'); else ['open', 'thick'].forEach((n, w) => { const s = sum(); for (let k = 0; k < CORNERS; k++) s.add(m.x[k * 2 + w] + h.OPEN[w * CORNERS + k] & 255) /* all of the first, then all of the second */; say(told(n, s)); });
say(`eyes open ${[[490, 503], [3367, 3380]].map(([a, b]) => Math.min(2, Math.max(.3, (at[a * 3 + 2] - at[b * 3 + 2]) / Math.max(1e-4, m.p[a * 3 + 2] - m.p[b * 3 + 2]))).toFixed(3)).join(' ')}`);
for (let e = 2; e < m.shapes; e++) { const d = new Float64Array(CORNERS * 3), s = sum(); for (const l of h.LIDS || []) if (l.shape === e) l.at.forEach((c, i) => { for (let a = 0; a < 3; a++) d[c * 3 + a] += l.step * 5 * l.by[i * 3 + a]; }); d.forEach(v => s.add(v)); say(`shape ${e}, added:${told('', s)}`); }
say(`colour ${sizeOf(h.COLR)}, folds ${h.FOLD ? sizeOf(h.FOLD) : 16}`);
for (const name of ['HAIR', 'BEAR', 'GLAS']) {
  const f = h[name]; if (!f?.ranges[0].p.length) { say(name + ' none'); continue; } const stiff = f.flags & 4 || name === 'GLAS'; say(`${name} flags ${f.flags} kind ${f.kind} metal ${f.metal} frame ${f.frame.join(' ')} lens ${f.lens.join(' ')} picture ${sizeOf(f.colour)}`);
  f.ranges.forEach((r, i) => {
    const n = r.skull.length; say(` range ${i}: ${n} corners, ${r.tri.length / 3} triangles`); if (!n) return; const step = (k, c) => near((r.p[k * 3 + c] - (c === 2 ? 1.6 : 0)) / STEP), uv = (k, c) => near(r.uv[k * 2 + c] * 65535), of = k => [step(k, 0), step(k, 1), step(k, 2), '|', ...oct(r.n, k * 3), '|', ...oct(r.way, k * 3), '|', uv(k, 0), uv(k, 1), '|', r.piece[k], r.open[k], '|', ...r.tint.subarray(k * 3, k * 3 + 3)].join(' ');
    say(`  first: ${of(0)}`); say(`  last: ${of(n - 1)}`); const s = Object.fromEntries(['x', 'y', 'z', 'slope', 'strand', 'u', 'v', 'what', 'open', 'tint', 'triangles'].map(k => [k, sum()])); let loose = 0;
    for (let k = 0; k < n; k++) { s.x.add(step(k, 0)); s.y.add(step(k, 1)); s.z.add(step(k, 2)); oct(r.n, k * 3).forEach(v => s.slope.add(v)); oct(r.way, k * 3).forEach(v => s.strand.add(v)); s.u.add(uv(k, 0)); s.v.add(uv(k, 1)); s.what.add(r.piece[k]); s.open.add(r.open[k]); for (let c = 0; c < 3; c++) s.tint.add(r.tint[k * 3 + c]); if (!stiff && r.piece[k] < 2) { const q = r.skull[k] * 3; loose += Math.round(255 * smooth(.03, .30, Math.hypot(r.p[k * 3] - at[q], r.p[k * 3 + 1] - at[q + 1], r.p[k * 3 + 2] - at[q + 2]))); } }
    r.tri.forEach(v => s.triangles.add(v)); for (const [k, v] of Object.entries(s)) say(told(k, v)); say(`  swings ${(loose / n).toFixed(1)}`);
  });
}
console.log(out.join('\n'));
