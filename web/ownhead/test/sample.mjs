// A head made of numbers only, nobody's: for trying readers of the file (docs/OWNHEADS.md) before the page can make real ones.
//   node web/ownhead/test/sample.mjs OUT.head [path of assets/ownhead/shared/face.bin] [body] [strands: hair and beard as guide strands]
// With face.bin the head is wider, with a long nose, and each lock hangs on the nearest corner of the skin; without it MOVE is 0 and all hangs on corner 0. The hair is a brown dome with locks, the beard red cards, the glasses blue with grey lenses: every piece can be told from the others at a glance.
import fs from 'node:fs'; import zlib from 'node:zlib'; import { pathToFileURL } from 'node:url'; import { CORNERS, HAIRFORM, PIECE, assemble, lid, toSteps, writeHead } from '../file.js';

// ---- a small encoder: baseline JPEG, no thinning of the colours, the usual tables. dot(x, y) -> [r, g, b] or, where grey, a number
const ZIG = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63];
const COARSE = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99];
const DC = [[0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0], [...Array(12).keys()]], AC = [[0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 125], [...Buffer.from('01020300041105122131410613516107227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a434445464748494a535455565758595a636465666768696a737475767778797a838485868788898a92939495969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9fa', 'hex')]];
const codes = ([many, what]) => { const m = []; let c = 0, k = 0; many.forEach((n, l) => { for (; n; n--) m[what[k++]] = [c++, l + 1]; c <<= 1; }); return m; }, COS = Array.from({ length: 64 }, (_, i) => Math.cos((2 * (i & 7) + 1) * (i >> 3) * Math.PI / 16) * (i >> 3 ? .5 : Math.SQRT1_2 / 2));
export function jpeg(w, h, dot, { quality = 85, grey = false } = {}) {
  const s = quality < 50 ? 50 / quality : 2 - quality / 50, Q = COARSE.map(q => Math.min(255, Math.max(1, Math.round(q * s)))), n = grey ? 1 : 3, dc = codes(DC), ac = codes(AC), out = [0xff, 0xd8], part = (m, ...d) => out.push(0xff, m, d.length + 2 >> 8, d.length + 2 & 255, ...d);
  part(0xe0, 0x4a, 0x46, 0x49, 0x46, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0); part(0xdb, 0, ...ZIG.map(z => Q[z])); part(0xc0, 8, h >> 8, h & 255, w >> 8, w & 255, n, ...Array.from({ length: n }, (_, c) => [c + 1, 0x11, 0]).flat()); part(0xc4, 0, ...DC[0], ...DC[1]); part(0xc4, 16, ...AC[0], ...AC[1]); part(0xda, n, ...Array.from({ length: n }, (_, c) => [c + 1, 0]).flat(), 0, 63, 0);
  let acc = 0, held = 0; const put = ([c, l]) => { for (let k = l - 1; k >= 0; k--) { acc = acc << 1 | c >> k & 1; if (++held === 8) { out.push(acc); if (acc === 255) out.push(0); acc = held = 0; } } }, number = v => { const a = Math.abs(v), l = 32 - Math.clz32(a); return [l, [v < 0 ? v + (1 << l) - 1 : v, l]]; };
  const last = [0, 0, 0], b = [new Float32Array(64), new Float32Array(64), new Float32Array(64)], t = new Float32Array(64);
  for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 8) {
    for (let i = 0; i < 64; i++) { const d = dot(Math.min(w - 1, x + (i & 7)), Math.min(h - 1, y + (i >> 3))); if (grey) b[0][i] = d - 128; else { const [r, g, u] = d; b[0][i] = .299 * r + .587 * g + .114 * u - 128; b[1][i] = -.1687 * r - .3313 * g + .5 * u; b[2][i] = .5 * r - .4187 * g - .0813 * u; } }
    for (let c = 0; c < n; c++) {
      const a = b[c]; for (let v = 0; v < 8; v++) for (let u = 0; u < 8; u++) { let q = 0; for (let k = 0; k < 8; k++) q += a[v * 8 + k] * COS[u * 8 + k]; t[v * 8 + u] = q; }
      const z = ZIG.map(i => { let q = 0; for (let k = 0; k < 8; k++) q += t[k * 8 + (i & 7)] * COS[(i >> 3) * 8 + k]; return Math.round(q / Q[i]); }), [l, bits] = number(z[0] - last[c]); last[c] = z[0]; put(dc[l]); put(bits);
      let run = 0; for (let i = 1; i < 64; i++) { if (!z[i]) { run++; continue; } for (; run > 15; run -= 16) put(ac[0xf0]); const [l, bits] = number(z[i]); put(ac[run << 4 | l]); put(bits); run = 0; } if (run) put(ac[0]);
    }
  }
  while (held) put([1, 1]); out.push(0xff, 0xd9); return Uint8Array.from(out);
}

// ---- shapes
export const dice = s => () => { s = s + 0x6d2b79f5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function build(near) { const a = { p: [], n: [], way: [], uv: [], skull: [], tint: [], piece: [], open: [], tri: [] }; return {
  corner(p, n, uv, tint, piece, way = [0, 0, -1], open = 255) { a.p.push(...p); a.n.push(...n); a.way.push(...way); a.open.push(open); a.uv.push(...uv); a.skull.push(near(p)); a.tint.push(...tint); a.piece.push(piece); return a.piece.length - 1; }, tri(...i) { a.tri.push(...i); },
  grid(nu, nv, f, tint, piece) { const k = a.piece.length; for (let v = 0; v <= nv; v++) for (let u = 0; u <= nu; u++) { const { p, n, uv = [u / nu, v / nv], way, open } = f(u / nu, v / nv); this.corner(p, n, uv, tint, piece, way, open); } for (let v = 0; v < nv; v++) for (let u = 0; u < nu; u++) { const q = k + v * (nu + 1) + u; a.tri.push(q, q + nu + 1, q + 1, q + 1, q + nu + 1, q + nu + 2); } },
  done: () => ({ p: Float32Array.from(a.p), n: Float32Array.from(a.n), way: Float32Array.from(a.way), uv: Float32Array.from(a.uv), open: Uint8Array.from(a.open), skull: Uint16Array.from(a.skull), tint: Uint8Array.from(a.tint), piece: Uint8Array.from(a.piece), tri: Uint16Array.from(a.tri) }) }; }
const unit = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); }, M = [.012, 0, 1.655], R = [.112, .102, .118];
const onDome = (az, up, out = 0) => { const n = [Math.cos(up) * Math.cos(az), Math.cos(up) * Math.sin(az), Math.sin(up)]; return { p: n.map((x, c) => M[c] + x * (R[c] + out)), n: unit(n.map((x, c) => x / R[c])), way: unit([Math.sin(up) * Math.cos(az) * R[0], Math.sin(up) * Math.sin(az) * R[1], -Math.cos(up) * R[2]]) }; };
// a dome over the skull, open in front, and locks: strips that stand on it and fall down
const hair = (near, rnd, nu, nv, locks, bits) => { const b = build(near); b.grid(nu, nv, (u, v) => { const az = .9 + u * (2 * Math.PI - 1.8), g = onDome(az, 1.5 - 1.75 * v); return { ...g, uv: [u, v * .5], open: 90 }; }, [128, 128, 128], PIECE.shell);
  for (let k = 0; k < locks; k++) { const az = .9 + rnd() * (2 * Math.PI - 1.8), top = 1.2 * rnd(), len = .10 + .12 * rnd(), t = 96 + 64 * rnd() | 0, wide = .006 + .006 * rnd(), out = .004 + .012 * rnd(), u0 = Math.floor(rnd() * 16) / 16; b.grid(1, bits, (u, v) => { const g = onDome(az + (u - .5) * wide / R[0], top - v * len / R[2], out * Math.sqrt(v)); return { ...g, uv: [u0 + u / 16, .5 + v * .5], open: 150 + 100 * v }; }, [t, t, t], PIECE.lock); } return b.done(); };
const beard = (near, rnd, cards) => { const b = build(near); for (let k = 0; k < cards; k++) { const az = (rnd() - .5) * 2, z = 1.545 + .025 * rnd(), l = .02 + .02 * rnd(); b.grid(1, 2, (u, v) => { const a = az + (u - .5) * .08, n = [Math.cos(a), Math.sin(a), 0]; return { p: [.035 + n[0] * (.068 + .008 * v), n[1] * .06, z - l * v], n }; }, [128, 128, 128], PIECE.lock); } return b.done(); };
const glasses = (near, nu, nv, arm) => { const b = build(near); for (const s of [1, -1]) {
  const c = [.108, s * .033, 1.637], r = .023, d = .0018; b.grid(nu, nv, (u, v) => { const a = u * 2 * Math.PI, q = v * 2 * Math.PI, w = r + d * Math.cos(q); return { p: [c[0] + d * Math.sin(q), c[1] + w * Math.cos(a), c[2] + w * Math.sin(a)], n: [Math.sin(q), Math.cos(q) * Math.cos(a), Math.cos(q) * Math.sin(a)] }; }, [128, 128, 128], PIECE.solid);
  const m = b.corner(c, [1, 0, 0], [.5, .5], [128, 128, 128], PIECE.lens), ring = Array.from({ length: nu }, (_, k) => { const a = k / nu * 2 * Math.PI, y = r * Math.cos(a), z = r * Math.sin(a); return b.corner([c[0], c[1] + y, c[2] + z], [1, 0, 0], [.5 + y / r / 2, .5 - z / r / 2], [128, 128, 128], PIECE.lens); }); ring.forEach((q, k) => b.tri(m, q, ring[(k + 1) % nu]));
  b.grid(1, arm, (u, v) => ({ p: [.108 - .108 * v, s * (.057 + .028 * Math.min(1, v * 2)), 1.640 + (u - .5) * .004], n: [0, s, 0], way: [-1, 0, 0] }), [128, 128, 128], PIECE.solid); }
  b.grid(arm, 1, (u, v) => ({ p: [.110, (u - .5) * .02, 1.642 + (v - .5) * .003], n: [1, 0, 0] }), [128, 128, 128], PIECE.solid); return b.done(); };

// places of the finest range of face.bin (written by tools/person: u32 size, u32 width of a row, zlib of the planes of differences)
export function placesOf(file) {
  const d = fs.readFileSync(file), size = d.readUInt32LE(0), k = d.readUInt32LE(4), z = zlib.inflateSync(d.subarray(8)), rows = z.length / k, a = Buffer.alloc(z.length); for (let c = 0; c < k; c++) for (let r = 0, q = 0; r < rows; r++) a[r * k + c] = q = q + z[c * rows + r] & 255;
  let o = 32; for (let n = a.readUInt32LE(o), i = (o += 4, 0); i < n; i++) o += 1 + a[o]; o += 60; const n = a.readUInt32LE(o); if (a.toString('latin1', 0, 4) !== 'FACE' || n !== CORNERS || size < o + 16 + n * 36) throw new Error('another face.bin than this file is for'); return Float32Array.from({ length: n * 3 }, (_, i) => a.readFloatLE(o + 16 + (i / 3 | 0) * 36 + i % 3 * 4));
}
// The parts as writeHead takes them. pictures: the side of the colour picture; seed: other locks and other spots
export function sample({ seed = 1, places = null, side = 1024, noise = 6 } = {}) {
  const rnd = dice(seed), near = places ? p => { let best = 0, d = 1e9; for (let i = 0; i < CORNERS; i++) { const x = places[i * 3] - p[0], y = places[i * 3 + 1] - p[1], z = places[i * 3 + 2] - p[2], q = x * x + y * y + z * z; if (q < d) d = q, best = i; } return best; } : () => 0;
  const dots = (r, g, b, n = noise) => () => { const k = (rnd() - .5) * n; return [r + k, g + k, b + k]; }, stripes = s => (x, y) => y < s / 2 ? 255 : 255 * Math.max(0, 1 - Math.abs((x % (s / 16)) / (s / 16) - .5) * 2.2 * (.5 + y / s)), all = () => 255;
  const moves = new Float32Array(CORNERS * 3); if (places) for (let i = 0; i < CORNERS; i++) { const [x, y, z] = places.subarray(i * 3, i * 3 + 3), q = Math.max(0, Math.min(1, (z - 1.50) / .06)), nose = Math.exp(-((y / .014) ** 2 + ((z - 1.603) / .018) ** 2)) * (x > .06 ? 1 : 0); moves[i * 3] = .012 * nose; moves[i * 3 + 1] = .10 * y * q; moves[i * 3 + 2] = .004 * q; }
  const picture = (s, r, g, b) => jpeg(s, s, dots(r, g, b)), lids = [0, 1, 4].map(k => lid(k, Array.from({ length: 200 }, (_, i) => i * 7 + k), Array.from({ length: 600 }, () => (rnd() - .5) * 2e-4)));
  return {
    MOVE: toSteps(moves), LIDS: lids, TONE: { skin: [196, 142, 112], hair: [74, 48, 32], brow: [60, 40, 28], rim: [40, 60, 40], iris: [96, 128, 80], limbs: [190, 138, 110], eyes: [.07996, .03176, 1.63703, .08004, -.03179, 1.63696].map((x, i) => !places ? x : i % 3 === 1 ? x * 1.1 : i % 3 ? x + .004 : x) }, COLR: picture(side, 196, 142, 112), FOLD: jpeg(512, 512, dots(128, 128, 128, 3)), THIN: jpeg(256, 256, () => 200, { grey: true }), OPEN: Uint8Array.from({ length: CORNERS * 2 }, (_, i) => i < CORNERS ? i % 7 : 256 - i % 5) /* how open differs otherwise than how thick */,
    HAIR: { ranges: [hair(near, rnd, 60, 40, 850, 10), hair(near, rnd, 24, 12, 140, 4), hair(near, rnd, 12, 8, 40, 2)], colour: picture(256, 74, 48, 32), cover: jpeg(256, 256, stripes(256), { grey: true }) },
    BEAR: { ranges: [beard(near, rnd, 300), beard(near, rnd, 80), beard(near, rnd, 20)], colour: picture(64, 170, 40, 30), cover: jpeg(64, 64, stripes(64), { grey: true }) },
    GLAS: { metal: 200, frame: [30, 60, 200], lens: [120, 120, 124, 40], ranges: [glasses(near, 32, 8, 4), glasses(near, 12, 3, 2), glasses(near, 4, 1, 1)] }, KIND: { hair: 12, form: HAIRFORM.medium, beard: 4, glasses: 1, build: 2, height: 1.05 },
  };
}
// guide strands as HAIR and BEAR have them (docs/OWNHEADS.md, "Strands"): list of {type, wide, amp, wave (mm), p: [[x, y, z]...], c: [[r, g, b]...]}
export function strandsOut(list) { const T = list.reduce((n, g) => n + g.p.length, 0), b = [list.length & 255, list.length >> 8, T & 255, T >> 8]; for (const f of [g => g.type, g => g.p.length, g => g.wide * 5, g => g.amp * 10, g => g.wave * 2]) for (const g of list) b.push(Math.round(f(g)) & 255);
  for (let c = 0; c < 3; c++) { const lo = [], hi = []; let first = 0; for (const g of list) { let was = first; g.p.forEach((q, i) => { const x = Math.round((q[c] - (c === 2 ? 1.6 : 0)) / 5e-5), d = x - was; was = x; if (!i) first = x; lo.push(d & 255); hi.push(d >> 8 & 255); }); } b.push(...lo, ...hi); }
  for (let c = 0; c < 3; c++) { let first = 0; for (const g of list) { let was = first; g.c.forEach((q, i) => { b.push(q[c] - was & 255); was = q[c]; if (!i) first = q[c]; }); } } return Uint8Array.from(b); }
export const strands = (rnd, many, beard) => strandsOut(Array.from({ length: many }, (_, k) => { const az = beard ? (rnd() - .5) * 2 : .9 + rnd() * (2 * Math.PI - 1.8), up = beard ? -.5 - .3 * rnd() : 1.4 * rnd(), m = 3 + (k % 8), l = beard ? .02 : .05 + .10 * rnd(); return { type: beard ? 6 : k % 6, wide: 5 + k % 5, amp: 1 + k % 4, wave: 12 + k % 30, p: Array.from({ length: m }, (_, i) => { const h = i / (m - 1), g = onDome(az, up - h * l / R[2], .02 * Math.sqrt(h)); return g.p; }), c: Array.from({ length: m }, (_, i) => [90 + i * 6, 60 + i * 5, 40 + i * 4]) }; }));
// a file put together from ready parts [name, bytes], right or wrong: for tests of what must be refused
export const whole = (...list) => Buffer.from(assemble(0, list));
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [, , out, face, body = 2, grown = ''] = process.argv; if (!out) { console.error('node web/ownhead/test/sample.mjs OUT.head [face.bin] [body] [strands]'); process.exit(1); }
  const parts = sample({ places: face ? placesOf(face) : null }); parts.KIND.build = +body; if (grown) { const rnd = dice(9); parts.HAIR = { flags: 2, kind: 3, grown: strands(rnd, 600) }; parts.BEAR = { kind: 3, grown: strands(rnd, 300, true) }; } const b = await writeHead(parts, { body: +body }); fs.writeFileSync(out, b); console.log(`${out}: ${(b.length / 1024).toFixed(1)} KB`);
}
