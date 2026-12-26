// The file of a player's own head, "HEAD" 2: docs/OWNHEADS.md to the byte. Written on the player's device, checked by the server (server/src/head.js uses the same functions), read by every page that meets the player. Needs nothing of the page: works in Node too.
//   writeHead({MOVE, LIDS, TONE, COLR, FOLD, HAIR, BEAR, GLAS, KIND}, {body}) -> Promise of the bytes; readHead(bytes) -> Promise of {body, and the same parts}; a part that is missing is undefined.
//   MOVE  Int16Array, CORNERS x 3, steps of STEP metres from the mean head (toSteps makes them of metres)
//   LIDS  [{at: Uint16Array of n corners, by: Int8Array n x 3, steps of .1 mm}], one for each shape
//   TONE  {skin, hair, brow, rim, iris, limbs: each [r, g, b] in sRGB, 0 to 255; eyes: 6 numbers, the pivots of the left and the right one}
//   COLR, FOLD  the bytes of a finished JPEG
//   HAIR, BEAR, GLAS  {kind, flags: a sum of FLAG, lens: [r, g, b, a], ranges: up to three of {p, n: Float32Array k x 3, uv: Float32Array k x 2, skull: Uint16Array k, tint: Uint8Array k x 3 (128 = 1), piece: Uint8Array k (PIECE), tri: Uint16Array m x 3}, colour, cover: the bytes of two JPEGs}; read ones have origin and step too
//   KIND  {hair: a number or null, build, beard, height, wide}
export const CORNERS = 10679, STEP = 5e-5, MOST_PARTS = 16, FLAG = { cloth: 1, low: 2, ears: 4, metal: 8, lenses: 16 }, PIECE = { shell: 0, lock: 1, solid: 2, lens: 3 };
export const TRIANGLES = { HAIR: [22000, 2000, 500], BEAR: [5000, 2000, 500], GLAS: [6000, 2000, 500] };      // the most in each range
const LIDS_MOST = 1 << 16, SHAPES_MOST = 16;      // bytes and shapes when unpacked: the mean head has 5 shapes, and all corners that they move are 50 KB
const MOVE_SIZE = CORNERS * 6, TONE_SIZE = 44, KIND_SIZE = 8, FORM = 60, OF_CORNER = 18, OF_TRIANGLE = 6, NAMES = ['MOVE', 'LIDS', 'TONE', 'COLR', 'FOLD', 'HAIR', 'BEAR', 'GLAS', 'KIND'];
const bad = why => { throw new Error('not a head: ' + why); }, view = b => new DataView(b.buffer, b.byteOffset, b.byteLength), clamp = (x, a, b) => Math.min(b, Math.max(a, x));

// ---- zlib
// In small bites, and what comes out is counted: a file that wants to become a gigabyte is given up at `most`.
async function through(stream, b, most) {
  const w = stream.writable.getWriter(), r = stream.readable.getReader(), got = []; let n = 0;
  (async () => { for (let i = 0; i < b.length; i += 16384) await w.write(b.subarray(i, i + 16384)); await w.close(); })().catch(() => {});      // the reader hears of it too
  for (;;) { const { done, value } = await r.read(); if (done) break; if ((n += value.length) > most) { r.cancel().catch(() => {}); bad('too much in it'); } got.push(value); }
  const out = new Uint8Array(n); n = 0; for (const g of got) { out.set(g, n); n += g.length; } return out;
}
export const pack = b => through(new CompressionStream('deflate'), b, Infinity);
export const unpack = (b, most) => through(new DecompressionStream('deflate'), b, most).catch(e => { throw /^not a head/.test(e.message) ? e : new Error('not a head: ' + e.message); });

// ---- planes: number `o` of each `stride` of a typed array, as its difference to the one `back` rows before; n low bytes, then for u16 and i16 n high ones
function out16(to, at, n, v, stride, o, back) { for (let i = 0, k = o, b = o - back * stride; i < n; i++, k += stride, b += stride) { const d = v[k] - (b < 0 ? 0 : v[b]); to[at + i] = d; to[at + n + i] = d >> 8; } }
function in16(b, at, n, v, stride, o, back) { for (let i = 0, k = o, q = o - back * stride; i < n; i++, k += stride, q += stride) v[k] = (b[at + i] | b[at + n + i] << 8) + (q < 0 ? 0 : v[q]); }
function out8(to, at, n, v, stride, o, back) { for (let i = 0, k = o, b = o - back * stride; i < n; i++, k += stride, b += stride) to[at + i] = v[k] - (b < 0 ? 0 : v[b]); }
function in8(b, at, n, v, stride, o, back) { for (let i = 0, k = o, q = o - back * stride; i < n; i++, k += stride, q += stride) v[k] = b[at + i] + (q < 0 ? 0 : v[q]); }

// ---- MOVE
export const toSteps = metres => Int16Array.from(metres, v => Math.round(clamp(v / STEP, -32767, 32767)));
export function movesOut(v) { if (v.length !== CORNERS * 3) bad('moves'); const b = new Uint8Array(MOVE_SIZE); for (let c = 0; c < 3; c++) out16(b, c * 2 * CORNERS, CORNERS, v, 3, c, 1); return b; }
export function movesIn(b) { if (b.length !== MOVE_SIZE) bad('moves'); const v = new Int16Array(CORNERS * 3); for (let c = 0; c < 3; c++) in16(b, c * 2 * CORNERS, CORNERS, v, 3, c, 1); return v; }

// ---- LIDS
export function lidsOut(shapes) {
  if (shapes.length > SHAPES_MOST) bad('lids'); const b = new Uint8Array(shapes.reduce((n, s) => n + 2 + s.at.length * 5, 1)), v = view(b); if (b.length > LIDS_MOST) bad('lids'); b[0] = shapes.length; let o = 1;
  for (const { at, by } of shapes) { v.setUint16(o, at.length, true); o += 2; for (let i = 0; i < at.length; i++, o += 5) { if (!(at[i] < CORNERS)) bad('lids'); v.setUint16(o, at[i], true); for (let c = 0; c < 3; c++) v.setInt8(o + 2 + c, by[i * 3 + c]); } } return b;
}
export function lidsIn(b) {
  if (!b.length || b[0] > SHAPES_MOST) bad('lids'); const v = view(b), shapes = []; let o = 1;
  for (let k = b[0]; k; k--) {
    if (o + 2 > b.length) bad('lids'); const n = v.getUint16(o, true); o += 2; if (o + n * 5 > b.length) bad('lids'); const at = new Uint16Array(n), by = new Int8Array(n * 3);
    for (let i = 0; i < n; i++, o += 5) { if ((at[i] = b[o] | b[o + 1] << 8) >= CORNERS) bad('lids'); by[i * 3] = b[o + 2]; by[i * 3 + 1] = b[o + 3]; by[i * 3 + 2] = b[o + 4]; } shapes.push({ at, by });
  } if (o !== b.length) bad('lids'); return shapes;
}

// ---- TONE and KIND
const TONES = ['skin', 'hair', 'brow', 'rim', 'iris', 'limbs'];
export function toneOut(t) { const b = new Uint8Array(TONE_SIZE), v = view(b); TONES.forEach((k, i) => t[k].forEach((c, j) => { if (j < 3) b[i * 3 + j] = clamp(Math.round(c), 0, 255); })); for (let i = 0; i < 6; i++) { if (!Number.isFinite(t.eyes[i])) bad('eyes'); v.setFloat32(20 + i * 4, t.eyes[i], true); } return b; }
export function toneIn(b) { if (b.length !== TONE_SIZE) bad('tone'); const v = view(b), t = {}; TONES.forEach((k, i) => t[k] = [...b.subarray(i * 3, i * 3 + 3)]); t.eyes = Float32Array.from({ length: 6 }, (_, i) => v.getFloat32(20 + i * 4, true)); if (!t.eyes.every(Number.isFinite)) bad('eyes'); return t; }
export const kindOut = ({ hair = null, build = 0, beard = 0, height = 1, wide = 1 }) => new Uint8Array([1, hair ?? 255, build, beard, clamp(Math.round(height * 100), 0, 255), clamp(Math.round(wide * 100), 0, 255), 0, 0]);
export function kindIn(b) { if (b.length !== KIND_SIZE || b[0] !== 1) bad('kind'); return { hair: b[1] === 255 ? null : b[1], build: b[2], beard: b[3], height: b[4] / 100, wide: b[5] / 100 }; }

// ---- HAIR, BEAR, GLAS
const rowsOf = r => r?.p ? r.p.length / 3 : 0, threesOf = r => r?.tri ? r.tri.length / 3 : 0;
const allowed = (name, corners, triangles) => { for (let k = 0; k < 3; k++) if (triangles[k] > TRIANGLES[name][k] || corners[k] > 65535) bad('too many corners'); };
// All corners and triangles of the three ranges -> {raw, origin, step}. Places are kept to .05 mm and places in the picture to 1/8192 unless told otherwise: finer ones are only noise that cannot be packed.
export function formOut(name, ranges, { step = STEP, uvBits = 13 } = {}) {
  const corners = [0, 1, 2].map(k => rowsOf(ranges[k])), triangles = [0, 1, 2].map(k => threesOf(ranges[k])); allowed(name, corners, triangles);
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity], origin = new Float32Array(3); let far = 0;
  for (const r of ranges) if (r?.p) for (let i = 0; i < r.p.length; i++) { const x = r.p[i], c = i % 3; if (!Number.isFinite(x)) bad('places'); if (x < lo[c]) lo[c] = x; if (x > hi[c]) hi[c] = x; }
  if (hi[0] >= lo[0]) for (let c = 0; c < 3; c++) { origin[c] = (lo[c] + hi[c]) / 2; far = Math.max(far, hi[c] - origin[c], origin[c] - lo[c]); } step = Math.fround(Math.max(step, far / 32766));
  const raw = new Uint8Array(corners.reduce((n, k) => n + k * OF_CORNER, 0) + triangles.reduce((n, k) => n + k * OF_TRIANGLE, 0)), fine = 1 << uvBits; let o = 0;
  for (let k = 0; k < 3; k++) {
    const r = ranges[k], n = corners[k], m = triangles[k]; if (!n && !m) continue; if (r.n.length !== n * 3 || r.uv.length !== n * 2 || r.skull && r.skull.length !== n || r.tint && r.tint.length !== n * 3 || r.piece && r.piece.length !== n || r.skull?.some(c => c >= CORNERS) || n % 1 || m % 1) bad('corners');
    const at = new Int16Array(n * 3), slope = new Int8Array(n * 2), uv = new Uint16Array(n * 2), tri = r.tri instanceof Uint16Array ? r.tri : Uint16Array.from(r.tri || [], v => v < n ? v : bad('triangles'));
    for (let i = 0; i < n * 3; i++) at[i] = Math.round((r.p[i] - origin[i % 3]) / step); for (let i = 0; i < n * 2; i++) uv[i] = Math.round(Math.round(clamp(r.uv[i], 0, 1) * fine) / fine * 65535);
    for (let i = 0; i < n; i++) {      // octahedron: the lower half is folded over the four sides of the upper one
      let x = r.n[i * 3], y = r.n[i * 3 + 1]; const z = r.n[i * 3 + 2], l = Math.abs(x) + Math.abs(y) + Math.abs(z); if (!(l > 0 && l < Infinity)) continue; x /= l; y /= l; if (z < 0) { const q = x; x = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(q)) * (y < 0 ? -1 : 1); }
      slope[i * 2] = Math.round(x * 127); slope[i * 2 + 1] = Math.round(y * 127);
    }
    for (let i = 0; i < m * 3; i++) if (tri[i] >= n) bad('triangles');
    const put = (f, v, stride) => { const wide = f === out16 ? 2 : 1; for (let c = 0; c < stride; c++, o += n * wide) f(raw, o, n, v, stride, c, 2); };
    put(out16, at, 3); put(out8, slope, 2); put(out16, uv, 2); put(out16, r.skull || new Uint16Array(n), 1); put(out8, r.tint || new Uint8Array(n * 3).fill(128), 3); put(out8, r.piece || new Uint8Array(n), 1);
    for (let c = 0; c < 3; c++, o += m * 2) out16(raw, o, m, tri, 3, c, 1);
  } return { raw, origin, step, corners, triangles };
}
// `bare`: only p, skull, piece and tri, which is all that the server looks at.
export function formIn(raw, { corners, triangles, origin, step, size }, bare = false) {
  if (raw.length !== size) bad('corners'); let o = 0; const ranges = [];
  for (let k = 0; k < 3; k++) {
    const n = corners[k], m = triangles[k], full = bare ? 0 : n, at = new Int16Array(n * 3), slope = new Int8Array(full * 2), uv16 = new Uint16Array(full * 2), skull = new Uint16Array(n), tint = new Uint8Array(full * 3), piece = new Uint8Array(n), tri = new Uint16Array(m * 3), p = new Float32Array(n * 3), nn = new Float32Array(full * 3), uv = new Float32Array(full * 2);
    const get = (f, v, stride) => { const wide = f === in16 ? 2 : 1; for (let c = 0; c < stride; c++, o += n * wide) if (v.length) f(raw, o, n, v, stride, c, 2); };
    get(in16, at, 3); get(in8, slope, 2); get(in16, uv16, 2); get(in16, skull, 1); get(in8, tint, 3); get(in8, piece, 1);
    for (let c = 0; c < 3; c++, o += m * 2) in16(raw, o, m, tri, 3, c, 1);
    for (let i = 0; i < tri.length; i++) if (tri[i] >= n) bad('triangles');
    for (let i = 0, j = 0; i < n; i++, j += 3) {
      if (skull[i] >= CORNERS || piece[i] > 3) bad('corners'); p[j] = at[j] * step + origin[0]; p[j + 1] = at[j + 1] * step + origin[1]; p[j + 2] = at[j + 2] * step + origin[2]; if (bare) continue; uv[i * 2] = uv16[i * 2] / 65535; uv[i * 2 + 1] = uv16[i * 2 + 1] / 65535;
      let x = Math.max(-1, slope[i * 2] / 127), y = Math.max(-1, slope[i * 2 + 1] / 127); const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { x += x < 0 ? -z : z; y += y < 0 ? -z : z; } const l = 1 / Math.sqrt(x * x + y * y + z * z); nn[j] = x * l; nn[j + 1] = y * l; nn[j + 2] = z * l;
    } ranges.push({ p, n: nn, uv, skull, tint, piece, tri });
  } return ranges;
}
// The first 60 bytes of such a part. Nothing is unpacked before the numbers in it are known to be allowed; `size` is what the corners must have when unpacked.
export function formHead(name, b) {
  if (b.length < FORM || b[0] !== 1) bad(name); const v = view(b), corners = [], triangles = [], origin = [4, 8, 12].map(o => v.getFloat32(o, true)), step = v.getFloat32(16, true); for (let k = 0; k < 3; k++) { corners.push(v.getUint32(24 + k * 8, true)); triangles.push(v.getUint32(28 + k * 8, true)); }
  allowed(name, corners, triangles); const [a, c, d] = [48, 52, 56].map(o => v.getUint32(o, true)); if (FORM + a + c + d !== b.length || !(step > 0 && step < Infinity) || !origin.every(Number.isFinite)) bad(name); let o = FORM; const cut = n => b.subarray(o, o += n);
  return { kind: b[1], flags: b[2], lens: [...b.subarray(20, 24)], origin, step, corners, triangles, size: corners.reduce((n, k) => n + k * OF_CORNER, 0) + triangles.reduce((n, k) => n + k * OF_TRIANGLE, 0), packed: cut(a), colour: cut(c), cover: cut(d) };
}
async function pieceOut(name, h) {
  const { raw, origin, step, corners, triangles } = formOut(name, h.ranges, h), packed = await pack(raw), b = new Uint8Array(FORM + packed.length + h.colour.length + h.cover.length), v = view(b); b[0] = 1; b[1] = h.kind || 0; b[2] = h.flags || 0;
  origin.forEach((x, c) => v.setFloat32(4 + c * 4, x, true)); v.setFloat32(16, step, true); b.set(h.lens || [0, 0, 0, 0], 20); for (let k = 0; k < 3; k++) { v.setUint32(24 + k * 8, corners[k], true); v.setUint32(28 + k * 8, triangles[k], true); }
  let o = FORM; [packed, h.colour, h.cover].forEach((x, i) => { v.setUint32(48 + i * 4, x.length, true); b.set(x, o); o += x.length; }); return b;
}
async function pieceIn(name, b) { const { packed, corners, triangles, size, ...h } = formHead(name, b); return { ...h, ranges: formIn(await unpack(packed, size), { ...h, corners, triangles, size }) }; }

// ---- the whole
export async function writeHead(parts, { body }) {
  const out = []; for (const name of NAMES) {
    const p = parts[name]; if (!p) continue;
    out.push([name, name === 'MOVE' ? await pack(movesOut(p)) : name === 'LIDS' ? await pack(lidsOut(p)) : name === 'TONE' ? toneOut(p) : name === 'KIND' ? kindOut(p) : name in TRIANGLES ? await pieceOut(name, p) : p]);
  }
  let o = 8 + out.length * 12; const b = new Uint8Array(out.reduce((n, [, p]) => n + p.length, o)), v = view(b), letters = (s, at) => { for (let i = 0; i < 4; i++) b[at + i] = s.charCodeAt(i); }; letters('HEAD', 0); b[4] = 2; b[5] = body; v.setUint16(6, out.length, true);
  out.forEach(([name, p], i) => { if (!p.length) bad(name + ' is empty'); const at = 8 + i * 12; letters(name, at); v.setUint32(at + 4, o, true); v.setUint32(at + 8, p.length, true); b.set(p, o); o += p.length; }); return b;
}
export const isHead = b => b.length > 8 && b[0] === 72 && b[1] === 69 && b[2] === 65 && b[3] === 68 && b[4] === 2;
// {body, parts: Map of name -> bytes, not copied}: all of it inside of the file, nothing twice, nothing over another
export function partsOf(b) {
  if (!isHead(b)) bad('its beginning'); const v = view(b), n = v.getUint16(6, true), parts = new Map(), spans = []; if (n < 1 || n > MOST_PARTS || 8 + n * 12 > b.length) bad('its list');
  for (let i = 0, at = 8; i < n; i++, at += 12) { const name = String.fromCharCode(b[at], b[at + 1], b[at + 2], b[at + 3]), o = v.getUint32(at + 4, true), l = v.getUint32(at + 8, true); if (!l || o < 8 + n * 12 || o + l > b.length || parts.has(name)) bad('its list'); parts.set(name, b.subarray(o, o + l)); spans.push([o, l]); }
  spans.sort((p, q) => p[0] - q[0]).forEach(([o], i) => { if (i && spans[i - 1][0] + spans[i - 1][1] > o) bad('its list'); }); return { body: b[5], parts };
}
export async function readHead(bytes) {
  const b = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes), { body, parts } = partsOf(b), h = { body };
  for (const [name, p] of parts) if (NAMES.includes(name)) h[name] = name === 'MOVE' ? movesIn(await unpack(p, MOVE_SIZE)) : name === 'LIDS' ? lidsIn(await unpack(p, LIDS_MOST)) : name === 'TONE' ? toneIn(p) : name === 'KIND' ? kindIn(p) : name in TRIANGLES ? await pieceIn(name, p) : p;
  return h;
}
export const SIZES = { MOVE: MOVE_SIZE, LIDS: LIDS_MOST };
