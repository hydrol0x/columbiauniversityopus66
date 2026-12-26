// What is in a file of an own head, as a table of whole numbers: node web/ownhead/test/say.mjs FILE.head. The engine prints the same for the same file (HEADTEST=1 ./build/morningside FILE.head); the two must be the same text.
// tests/ownhead/sample.head is a head made of numbers only, nobody's (sample.mjs with side A's face.bin), tests/ownhead/sample.txt its table. Nothing of file.js is used here: this is a reading of docs/OWNHEADS.md of its own.
//
// THE TEXT (a proposal; whoever changes it changes both programs and sample.txt). Lines end with \n, words are parted by one space, there is none at the end of a line. Every number is whole, in decimal, with - before negative ones; nothing is rounded but the pivots.
//   HEAD 2 body B parts N
//   PART NAME BYTES                       for each part in the order of the list, unknown ones too; BYTES: its length in the list
//   MOVE at C X Y Z                       steps of .05 mm from the mean head, for the corners 0, 2669, 5339, 8009 and 10678
//   MOVE sum X Y Z                        over all corners
//   TONE skin R G B hair R G B brow R G B rim R G B iris R G B limbs R G B        rim, iris: the eye at its rim, round the pupil
//   TONE left X Y Z right X Y Z           the pivots in micrometres: floor(metres x 1000000 + .5), reckoned in 64 bits
//   LIDS SHAPE step S corners N sum X Y Z for each shape in the file; the sum is that of the i8, without the step
//   OPEN sum A B                          the bytes as they are in the file, first and second half
//   KIND A B C D E F G H                  its eight bytes
//   then for HAIR, BEAR and GLAS, those that are there:
//   HAIR flags F kind K metal M frame R G B lens R G B density D
//   HAIR range R corners N indexes M      R 0 near, 1 middle, 2 far; an empty range has this line only
//   HAIR range R first ...                its first corner, and with "last" its last one: place X Y Z (i16 steps of .05 mm from 0, 0, 1.6) slope A B (i8) way A B (i8) uv U V (u16) skull C what W open O tint R G B
//   HAIR range R sum ...                  the same words, each number the sum of that of all corners, and behind them: index I
//   COLR bytes N side W sum S             length, width from the frame of the JPEG, sum of its bytes; then in this order, where there: FOLD, THIN, HAIR colour, HAIR cover, BEAR colour, BEAR cover, GLAS colour, GLAS cover
import fs from 'node:fs'; import zlib from 'node:zlib'; import { pathToFileURL } from 'node:url';
export function say(b) {
  b = Buffer.from(b); const out = [], line = (...w) => out.push(w.flat(9).join(' ')), n = b.readUInt16LE(6), at = {}; if (b.toString('latin1', 0, 4) !== 'HEAD' || b[4] !== 2) throw new Error('not a HEAD 2'); line('HEAD 2 body', b[5], 'parts', n);
  for (let i = 0; i < n; i++) { const e = 8 + i * 12, name = b.toString('latin1', e, e + 4), o = b.readUInt32LE(e + 4), l = b.readUInt32LE(e + 8); at[name] = b.subarray(o, o + l); line('PART', name, l); }
  // one column of numbers: `size` bytes each, low bytes first and all of one kind together, differences where `d`
  const column = (r, o, n, size, d, signed) => { const v = new Array(n); let x = 0; for (let i = 0; i < n; i++) { let y = r[o + i]; if (size === 2) y += 256 * r[o + n + i]; if (d) y = x = (x + y) % 256 ** size; v[i] = signed && y >= 256 ** size / 2 ? y - 256 ** size : y; } return v; }, sum = v => v.reduce((a, x) => a + x, 0);
  const picture = (name, p) => { let i = 2; while (![0xc0, 0xc1, 0xc2].includes(p[i + 1])) i += 2 + p.readUInt16BE(i + 2); line(name, 'bytes', p.length, 'side', p.readUInt16BE(i + 7), 'sum', sum([...p])); };
  if (at.MOVE) { const r = zlib.inflateSync(at.MOVE), N = r.length / 6, v = [0, 1, 2].map(c => column(r, c * 2 * N, N, 2, true, true)); for (const c of [0, 2669, 5339, 8009, 10678]) line('MOVE at', c, v.map(a => a[c])); line('MOVE sum', v.map(sum)); }
  if (at.TONE) { const t = at.TONE, micro = k => [0, 1, 2].map(c => Math.floor(t.readFloatLE(20 + 12 * k + 4 * c) * 1e6 + .5) || 0); line('TONE', ['skin', 'hair', 'brow', 'rim', 'iris', 'limbs'].map((w, i) => [w, ...t.subarray(i * 3, i * 3 + 3)])); line('TONE left', micro(0), 'right', micro(1)); }
  if (at.LIDS) { const r = zlib.inflateSync(at.LIDS); let o = 1; for (let k = r[0]; k; k--) { const c = r.readUInt16LE(o + 2), s = [0, 0, 0]; for (let i = 0; i < c * 3; i++) s[i % 3] += r.readInt8(o + 4 + c * 2 + i); line('LIDS', r[o], 'step', r[o + 1], 'corners', c, 'sum', s); o += 4 + c * 5; } }
  if (at.OPEN) { const r = zlib.inflateSync(at.OPEN), h = r.length / 2; line('OPEN sum', sum([...r.subarray(0, h)]), sum([...r.subarray(h)])); } if (at.KIND) line('KIND', [...at.KIND]);
  for (const name of ['HAIR', 'BEAR', 'GLAS']) {
    const p = at[name]; if (!p) continue; line(name, 'flags', p[1], 'kind', p[2], 'metal', p[3], 'frame', p[4], p[5], p[6], 'lens', p[8], p[9], p[10], 'density', p[7]); const packed = p.readUInt32LE(16), r = zlib.inflateSync(p.subarray(32, 32 + packed)); let o = 24;
    for (let k = 0; k < 3; k++) {
      const n = r.readUInt32LE(k * 8), m = r.readUInt32LE(k * 8 + 4); line(name, 'range', k, 'corners', n, 'indexes', m); const take = (size, d, signed) => { const v = column(r, o, n, size, d, signed); o += n * size; return v; };
      const words = [['place', [take(2, true, true), take(2, true, true), take(2, true, true)]], ['slope', [take(1, false, true), take(1, false, true)]], ['way', [take(1, false, true), take(1, false, true)]], ['uv', [take(2, true), take(2, true)]], ['skull', [take(2, true)]], ['what', [take(1)]], ['open', [take(1)]], ['tint', [take(1, true), take(1, true), take(1, true)]]], index = column(r, o, m, 2, true); o += m * 2; if (!n) continue;
      for (const [w, f] of [['first', v => v[0]], ['last', v => v[n - 1]], ['sum', sum]]) line(name, 'range', k, w, words.map(([q, v]) => [q, v.map(f)]), w === 'sum' ? ['index', sum(index)] : []);
    } if (o !== r.length) throw new Error(name + ': more or less in it than it says');
  }
  for (const name of ['COLR', 'FOLD', 'THIN']) if (at[name]) picture(name, at[name]); for (const name of ['HAIR', 'BEAR', 'GLAS']) { const p = at[name]; if (!p) continue; const o = 32 + p.readUInt32LE(16), c = p.readUInt32LE(20), d = p.readUInt32LE(24); if (c) picture(name + ' colour', p.subarray(o, o + c)); if (d) picture(name + ' cover', p.subarray(o + c, o + c + d)); }
  return out.join('\n') + '\n';
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { if (!process.argv[2]) { console.error('node web/ownhead/test/say.mjs FILE.head'); process.exit(1); } process.stdout.write(say(fs.readFileSync(process.argv[2]))); }
