# Writes and reads the file of a player's own head, "HEAD" 2 (docs/OWNHEADS.md). For tests and as the second description of the format beside src/headmath.cpp.
#   headfile.py say FILE.head                  what is in it
#   headfile.py from FACE_FOLDER NAME OUT.head [NAME2 SHARE]      one of side A's people (or a mixture of two) as such a file
import io, struct, sys, zlib
import numpy as np
STEP = 5e-5
FREE_PLANES = '6 2 2 4 2 1 1'
VT = np.dtype([('p', '<f4', 3), ('n', '<u4'), ('t', '<u4'), ('uv', '<u2', 2), ('b', 'u1', 4), ('w', 'u1', 4), ('x', 'u1', 4)])

def mean(path):      # side A's face.bin -> places of the finest range, openness and thickness, whole file
    b = open(path, 'rb').read(); total, wide = struct.unpack('<II', b[:8]); a = np.frombuffer(zlib.decompress(b[8:]), np.uint8).reshape(wide, -1).T; r = np.cumsum(a, 0, dtype=np.uint8).tobytes(); assert r[:4] == b'FACE'
    piv = np.frombuffer(r, '<f4', 6, 8).reshape(2, 3).copy(); o = 32; n, = struct.unpack_from('<I', r, o); o += 4; names = []
    for _ in range(n): l = r[o]; names.append(r[o + 1:o + 1 + l].decode()); o += 1 + l
    look = np.frombuffer(r, '<f4', 15, o).reshape(5, 3).copy(); o += 60; R = []
    for _ in range(3):
        c, i, s, e = struct.unpack_from('<IIII', r, o); o += 16; v = np.frombuffer(r, VT, c, o); o += c * VT.itemsize; t = np.frombuffer(r, '<u4', i, o); o += i * 4; m = np.frombuffer(r, '<i2', e * c * 8, o).reshape(e, c, 2, 4); o += e * c * 16; R.append(dict(v=v, i=t, solid=s, shapes=m))
    return dict(pivot=piv, names=names, look=look, r=R)
def planes(a): a = np.ascontiguousarray(a); return a.view(np.uint8).reshape(len(a), -1).T.tobytes()
def delta(a): return np.diff(a, axis=0, prepend=np.zeros_like(a[:1])).astype(a.dtype)
def oct8(n):
    n = np.asarray(n, float); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = n / np.abs(n).sum(1, keepdims=True); xy = q[:, :2].copy(); m = q[:, 2] < 0; xy[m] = (1 - np.abs(q[m][:, 1::-1])) * np.where(q[m][:, :2] < 0, -1, 1); return np.round(xy * 127).clip(-127, 127).astype(np.int8)
def srgb(l): l = np.clip(np.asarray(l, float), 0, 1); return np.round(np.where(l < .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055) * 255).astype(np.uint8)
def jpeg(a, q=88, sub=0): from PIL import Image; b = io.BytesIO(); Image.fromarray(a).save(b, 'JPEG', quality=q, **({} if a.ndim == 2 else dict(subsampling=sub))); return b.getvalue()

def move(p, m): return zlib.compress(planes(delta(np.round((p - m['r'][0]['v']['p']) / STEP).clip(-1600, 1600).astype('<i2'))), 9)
def tone(six, pivot):      # skin, hair, brow, iris rim, iris middle, skin of neck, arms and hands (missing: the first)
    six = np.asarray(six, float); six = six if len(six) == 6 else np.vstack([six, six[:1]]); return srgb(six).reshape(-1).tobytes() + b'\0\0' + np.asarray(pivot, '<f4').tobytes()
def opened(x, m): return zlib.compress(planes((np.asarray(x, np.int16) - m['r'][0]['v']['x'][:, 1:3]).astype(np.uint8)), 9)      # two for each corner: how open to the sky, how thick the flesh
def lids(shapes):      # {number of the shape: (corners, moves in metres added to it)}
    o = bytes([len(shapes)])
    for s, (at, d) in shapes.items(): step = max(1, int(np.ceil(np.abs(d).max() / 1e-5 / 127))); o += struct.pack('<BBH', s, step, len(at)) + np.asarray(at, '<u2').tobytes() + np.round(np.asarray(d) / (step * 1e-5)).astype(np.int8).tobytes()
    return zlib.compress(o, 9)
def free(ranges, colour=None, cover=None, flags=0, kind=0, metal=0, tint=(255, 255, 255), lens=(0, 0, 0, 0)):
    """ranges: three of dict(p, n, t, uv, on: corner of the skull, what, open, i, tint: 128 = 1, may be missing); colour, cover: JPEGs; lens: density, then its colour"""
    head = []; body = b''
    for r in ranges:
        k = len(r['p']); head += [k, len(np.ravel(r['i']))]; q = np.round((np.asarray(r['p'], float) - [0, 0, 1.6]) / STEP).clip(-32767, 32767).astype('<i2').reshape(-1, 3); uv = np.round(np.clip(np.asarray(r['uv'], float), 0, 1) * 65535).astype('<u2').reshape(-1, 2)
        body += planes(delta(q)) + planes(oct8(r['n'])) + planes(oct8(r['t'])) + planes(delta(uv[:, :1])) + planes(delta(uv[:, 1:])) + planes(delta(np.asarray(r['on'], '<u2')[:, None])) + np.asarray(r['what'], np.uint8).tobytes() + np.asarray(r['open'], np.uint8).tobytes() + b''.join(delta(np.asarray(r.get('tint', np.full((k, 3), 128)), np.uint8)[:, c]).tobytes() for c in range(3)) + planes(delta(np.ravel(r['i']).astype('<u2')[:, None]))
    raw = struct.pack('<6I', *head) + body; z = zlib.compress(raw, 9); colour, cover = colour or b'', cover or b''
    return struct.pack('<BBBB3BB3BB', 1, flags, kind, metal, *tint, *lens, 0) + struct.pack('<IIIII', len(raw), len(z), len(colour), len(cover), 0) + z + colour + cover
def kind(ready=255, build=0, beard=0, tall=1., wide=1., form=0, glasses=0): return bytes([1, ready, build, beard, round(tall * 100), round(wide * 100), form, glasses])
def write(path, body, parts):
    parts = [(k, v) for k, v in parts.items() if v]; o = 8 + 12 * len(parts); h = b'HEAD' + struct.pack('<BBH', 2, body, len(parts)); d = b''
    for k, v in parts: h += k.encode() + struct.pack('<II', o + len(d), len(v)); d += v + bytes(-len(v) % 4)
    open(path, 'wb').write(h + d); return len(h + d)
def parts(b): assert b[:5] == b'HEAD\2'; return {b[8 + k * 12:12 + k * 12].decode(): b[o:o + l] for k in range(struct.unpack_from('<H', b, 6)[0]) for o, l in [struct.unpack_from('<II', b, 12 + k * 12)]}
def person(folder, name, other=None, share=0., size=1024, warp=None, colour=None):
    """parts of a file out of side A's people"""
    from PIL import Image; m = mean(folder + '/face.bin'); a = mean(f'{folder}/{name}.bin'); mix = lambda f: f(a)
    if other: b = mean(f'{folder}/{other}.bin'); mix = lambda f: f(a) * (1 - share) + f(b) * share
    p = mix(lambda q: q['r'][0]['v']['p'].astype(float)); piv = mix(lambda q: q['pivot'].astype(float)); look = mix(lambda q: q['look'].astype(float)); x = mix(lambda q: q['r'][0]['v']['x'][:, 1:3].astype(float))
    if warp: p, piv = warp(p), warp(piv)
    pic = [Image.open(f'{folder}/{name}{e}.jpg') for e in ('_c', '_n', '_h')]
    if other: pic = [Image.blend(i, Image.open(f'{folder}/{other}{e}.jpg').convert(i.mode), share) for i, e in zip(pic, ('_c', '_n', '_h'))]
    if colour: pic[0] = colour(pic[0])
    s = lambda i, n: np.asarray(i.resize((n, n), Image.LANCZOS)); return m, p, dict(MOVE=move(p, m), TONE=tone(look, piv), OPEN=opened(np.round(x), m), COLR=jpeg(s(pic[0].convert('RGB'), size), 86, 2), FOLD=jpeg(s(pic[1].convert('RGB'), 512), 88), THIN=jpeg(s(pic[2].convert('L'), 256), 80), KIND=kind())
if __name__ == '__main__':
    if sys.argv[1] == 'say':
        b = open(sys.argv[2], 'rb').read(); print(len(b), 'bytes, body', b[5])
        for k, v in parts(b).items(): print(k, len(v), dict(zip(('corners0', 'indexes0', 'corners1', 'indexes1', 'corners2', 'indexes2'), struct.unpack_from('<6I', zlib.decompress(v[32:32 + struct.unpack_from('<I', v, 16)[0]])))) if k in ('HAIR', 'BEAR', 'GLAS') and v[0] == 1 else 'strands %d, points %d' % struct.unpack_from('<2H', zlib.decompress(v[32:])) if k in ('HAIR', 'BEAR') else '')
    else: m, p, q = person(sys.argv[2], sys.argv[3], *(sys.argv[5:6]), **(dict(share=float(sys.argv[6])) if len(sys.argv) > 6 else {})); print(write(sys.argv[4], 0, q), {k: len(v) for k, v in q.items()})
