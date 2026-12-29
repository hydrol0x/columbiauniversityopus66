// node web/ownhead/test/lens.mjs: the focal length out of a photograph's own words, both ways round, cut out, and files that say nothing or nonsense
import { focal } from '../lens.js'; import assert from 'node:assert';
const jpeg = (mm, W, H, little = true, junk = 0) => {
  const t = new DataView(new ArrayBuffer(200)), u16 = (p, v) => t.setUint16(p, v, little), u32 = (p, v) => t.setUint32(p, v, little), row = (p, tag, kind, v) => { u16(p, tag); u16(p + 2, kind); u32(p + 4, 1); kind === 3 ? u16(p + 8, v) : u32(p + 8, v); };
  t.setUint16(0, little ? 0x4949 : 0x4d4d); u16(2, 42); u32(4, 8); u16(8, 1); row(10, 0x8769, 4, 40); u16(40, 3); row(42, 0xa002, 4, W); row(54, 0xa003, 4, H); row(66, 0xa405, 3, mm);
  const s = [0xff, 0xd8, ...junk ? [0xff, 0xe0, 0, 16, ...Array(14).fill(0)] : [], 0xff, 0xe1, 0, 208, 0x45, 0x78, 0x69, 0x66, 0, 0, ...new Uint8Array(t.buffer), 0xff, 0xda, 0, 0]; return new Blob([new Uint8Array(s)]); };
const near = async (b, wh, v) => { const f = await focal(b, wh); assert(Math.abs(f - v) < 1e-6, `${f} instead of ${v}`); };
await near(jpeg(26, 4032, 3024), [4032, 3024], 26 / 43.27); await near(jpeg(26, 4032, 3024, false, 1), [3024, 4032], 26 / 43.27); await near(jpeg(26, 4032, 3024), [2016, 1512], 26 / 43.27);      // made smaller: the same share
await near(jpeg(26, 4000, 3000), [1000, 1000], 26 / 43.27 * 5000 / Math.hypot(1000, 1000)); await near(jpeg(26, 400, 300), [1000, 1000], 0); await near(jpeg(0, 4000, 3000), [4000, 3000], 0);
await near(new Blob([]), [1, 1], 0); await near(new Blob(['no picture, but some words that are long enough']), [9, 9], 0); const b = new Uint8Array(await jpeg(26, 4000, 3000).arrayBuffer()); for (let i = 0; i < b.length; i++) { await focal(new Blob([b.slice(0, i)]), [4, 3]); const c = b.slice(); c[i] ^= 0xff; const f = await focal(new Blob([c]), [4000, 3000]); assert(Number.isFinite(f) && f >= 0); }
console.log('the lens is read, and nonsense does no harm');
