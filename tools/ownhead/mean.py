#!/usr/bin/env python3
"""web/ownhead/mean: the mean head that every own head is measured from (docs/OWNHEADS.md), cut out of side A's assets/person/face for the page, a tenth of its size. web/ownhead/show.js reads it, and only after somebody chose a photograph.
head.bin: "MEAN", u8 1, 3 x u8 0, a zlib stream; in it u32 length of a JSON text and that text {corners, triangles, solid, step, look, pivot, shapes: [[name, corners]]}, then planes of bytes, low before high:
  places 3 x i16 (times step), uv 2 x u16, slope 2 x i8 (octahedral, z the axis of the poles), what it is 4 x u8 (aX of side A's face.vert): each byte or number the difference to the corner before;
  triangles 3 x u16: the difference to the same corner of the triangle before; for each shape u16 corners (difference to the one before) and 3 x i16 (steps of .02 mm).
skin.jpg, eye.jpg, hair.jpg: pores, eye, lashes and brows, the channels in the order of side A's files.
usage: mean.py [FOLDER with face.bin, skin_n.jpg, fine_0eye_n.jpg, fine_1hair_n.jpg | branch, by default origin/claude/vigilant-cori-keo2c1] [OUT]"""
import io, json, os, struct, subprocess, sys, zlib, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); FROM = sys.argv[1] if len(sys.argv) > 1 else 'origin/claude/vigilant-cori-keo2c1'; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'web', 'ownhead', 'mean'); os.makedirs(OUT, exist_ok=True)
read = lambda f: open(os.path.join(FROM, f), 'rb').read() if os.path.isdir(FROM) else subprocess.check_output(['git', '-C', ROOT, 'show', f'{FROM}:assets/person/face/{f}'])

b = read('face.bin'); n, w = struct.unpack('<II', b[:8]); r = np.cumsum(np.frombuffer(zlib.decompress(b[8:]), np.uint8).reshape(w, -1).T, 0, dtype=np.uint8).tobytes()[:n]; assert r[:4] == b'FACE'
pivot = np.frombuffer(r[8:32], '<f4').reshape(2, 3); p = 32; n, = struct.unpack_from('<I', r, p); p += 4; names = []
for _ in range(n): l = r[p]; names.append(r[p + 1:p + 1 + l].decode()); p += 1 + l
look = np.frombuffer(r[p:p + 60], '<f4').reshape(5, 3); p += 60; c, i, solid, sh = struct.unpack_from('<IIII', r, p); p += 16
v = np.frombuffer(r[p:p + c * 36], np.dtype([('p', '<3f4'), ('n', '<u4'), ('t', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])); p += c * 36; t = np.frombuffer(r[p:p + 4 * i], '<u4').reshape(-1, 3); p += 4 * i; e = np.frombuffer(r[p:p + sh * c * 16], '<i2').reshape(sh, c, 2, 4)

STEP = 1e-5; q = np.stack([v['n'] >> 10 * k & 1023 for k in range(3)], 1).astype(int); q = np.where(q > 511, q - 1024, q) / 511.; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
a = q / np.abs(q).sum(1, keepdims=True); f = np.where(a[:, 2:] < 0, (1 - np.abs(a[:, 1::-1])) * np.where(a[:, :2] >= 0, 1, -1), a[:, :2]); slope = np.round(f * 127).astype(np.int8)
off = np.array([0, 0, 1.6]); place = np.round((v['p'] - off) / STEP); assert np.abs(place).max() < 32767
def planes(a, wide):      # numbers -> their differences, byte by byte
    a = np.asarray(a).astype(np.int64); d = np.diff(a, axis=0, prepend=0); return b''.join((d[:, k] >> 8 * j & 255).astype(np.uint8).tobytes() for k in range(a.shape[1]) for j in range(1 + wide))
body = planes(place, 1) + planes(v['uv'], 1) + planes(slope, 0) + planes(v['x'], 0) + planes(t, 1); shapes = []
for k, name in enumerate(names):
    d = np.round(e[k][:, 0, :3] * 2e-6 / 2e-5).astype(int); at = np.nonzero(np.abs(d).max(1) > 0)[0]; shapes.append([name, len(at)]); body += planes(at[:, None], 1) + planes(d[at], 1)
head = json.dumps(dict(corners=c, triangles=len(t), solid=solid // 3, step=STEP, origin=off.tolist(), look=np.round(look, 4).tolist(), pivot=np.round(pivot, 6).tolist(), shapes=shapes), separators=(',', ':')).encode()
open(f'{OUT}/head.bin', 'wb').write(b'MEAN\1\0\0\0' + zlib.compress(struct.pack('<I', len(head)) + head + body, 9))
for of, to, size, good in [('skin_n.jpg', 'skin', 2048, 72), ('fine_0eye_n.jpg', 'eye', 512, 88), ('fine_1hair_n.jpg', 'hair', 1024, 80)]:
    im = Image.open(io.BytesIO(read(of))); im = im.resize((size, size), Image.BOX) if im.size[0] != size else im; im.save(f'{OUT}/{to}.jpg', quality=good, optimize=True, subsampling=0)
print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT))}, 'KB')
