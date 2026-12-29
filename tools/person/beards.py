#!/usr/bin/env python3
"""Beards for the heads of passers-by, each in a file of its own, so that the same head goes with and without one (src/face.cpp, PersonDraw::beard).
   beards.py assets/person/face NAME ...      NAME_beard.bin: as NAME_hair.bin (hair.py), and at its end for each range how many corners of triangles belong to chin and upper lip: those come first and are drawn alone as a goatee"""
import json, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import styles
from gnm import EYE_E, smooth
from gnm_shape import controls
from hair import Cards, Head, write
# how long, in metres, and how full: by eye, for people of these ages
LONG = {'tobin': .0055, 'kwame': .0045, 'ravi': .0065, 'felix': .0080, 'wei': .0050, 'hugo': .0070, 'arjun': .0075, 'leo': .0060, 'kofi': .0045, 'sam': .0050, 'ilir': .0065}

def goatee(a, z):
    """of a beard on chin and lip alone, by distance from the middle of the face and height over the eyes: 1 where it is full, 0 beyond its edge, 11 mm between. The same in readBeard (src/face.cpp)"""
    w = .021 + .010 * smooth(-.092, -.076, z) * smooth(-.050, -.062, z) + .004 * smooth(-.066, -.058, z) - .004 * smooth(-.098, -.112, z); return smooth(w + .011, w, a)

def beard(at, n):
    c = controls(f'{HERE}/faces/{n}.json'); r = c['rng']('beard'); H = Head(at, n, c, [(np.zeros((1, 3)), np.ones((1, 3)))]); s = styles.beard(H, r, {'beard': LONG.get(n, .006)}); q = s['own']; l = np.linalg.norm(np.diff(q, axis=1), axis=2).sum(1)
    a = np.abs(q[:, 0, 1]); z = q[:, 0, 2] - EYE_E[2]; own_ = goatee(a, z); inner = own_ > 0; C = Cards(); C.bare = None; h = c.setdefault('hair', {}); h['tip'] = list(np.array(__import__('gnm').HAIR[h.get('colour', 'brown')]) * [1.10, 1., .92])
    # how far in from the edge each hair stands: the more of its neighbours within 9 mm are hairs too, the farther. Towards the edge fewer, narrower and shorter ones
    from scipy.spatial import cKDTree
    t = cKDTree(q[:, 0]); near = np.array([len(e) for e in t.query_ball_point(q[:, 0], .009)]); deep = smooth(.25, .95, near / np.quantile(near, .85)); lip = (a < .034) & (z > -.066); deep[lip] = np.maximum(deep[lip], .9)      # the strip over the mouth is narrow, but not thin
    own = r.permutation(len(q)); own = own[r.random(len(q)) < .12 + .88 * deep[own]]; up = H.n[H.skin.query(q[:, 0])[1]][:, None]; way = q - q[:, :1]; flat = way - up * (way * up).sum(2, keepdims=True) * .35
    thin = r.random(len(q)) < own_ ** 1.3; short = .35 + .65 * own_
    for layer, where, count in ((3, inner & thin, 1), (1, ~(inner & thin), 1.7)):      # first what fills, and only where the beard is thick, then locks over it
        k = own[where[own]]; k1 = k[deep[k] > .75]
        most = k[-int(900 * count):]; most = np.union1d(most, own[(lip & inner & thin)[own]][:420]) if layer == 3 else most
        for m, wide, col, longer, off, sub in ((k1[:int(150 * count)], .0034, 1, 1.3, .0006, None), (r.permutation(most), .0013, 3, 1.35, .0010, .34)): f = (.55 + .45 * deep[m]) * (short[m] if layer == 3 else 1); C.add(H, r, q[m, :1] + up[m] * (off + .001) + flat[m] * (longer * f)[:, None, None], l[m] * longer * f, 2 if sub is None else 1, wide * (.7 + .3 * f), col, .30, (1, .5), layer=layer, lit=.8, sub=sub)
    path = f'{at}/{n}_beard.bin'; write(path, C, H, c); first = [sum(e['P'].shape[0] * (e['P'].shape[1] - 1) * 6 for e in C.lod[k] if e['layer'] == 3) for k in range(3)]
    d = open(path, 'rb').read(); size, st = struct.unpack('<II', d[:8]); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, size // st), axis=1, dtype=np.uint8).T.reshape(-1).tobytes()
    at_ = 36      # after the three ranges, without what fills up the last row
    for _ in range(3): v, i, s_ = struct.unpack_from('<3I', raw, at_); at_ += 12 + v * 36 + i * 4 + (s_ + 3 & ~3)
    raw = raw[:at_] + struct.pack('<3I', *first); a = np.frombuffer(raw + bytes(-len(raw) % 36), np.uint8).reshape(-1, 36); e = a.copy(); e[1:] -= a[:-1]; open(path, 'wb').write(struct.pack('<II', a.size, 36) + zlib.compress(e.T.tobytes(), 9)); print(n, 'chin and lip first:', first, os.path.getsize(path) // 1024, 'KB')
if __name__ == '__main__':
    for n in sys.argv[2:]: beard(sys.argv[1], n)
