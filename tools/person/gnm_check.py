#!/usr/bin/env python3
"""Looks over the finished heads (assets/person/face/NAME.bin) as the engine draws them: do the lids close over the eye without cutting into it, do lips and teeth stay clear of each other, do all heads have the same corners, places in the picture, bones and expressions.
usage: gnm_check.py assets/person/face [NAME ...]"""
import struct, sys, zlib, numpy as np
from scipy.ndimage import label
VT = np.dtype([('p', '<3f4'), ('n', '<u4'), ('t', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])
def read(path):
    d = open(path, 'rb').read(); n, k = struct.unpack('<II', d[:8]); a = np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(k, -1).T.copy(); a = np.cumsum(a, 0, dtype=np.uint8).ravel()[:n].tobytes(); assert a[:4] == b'FACE'; at = 8; pivot = np.frombuffer(a, '<f4', 6, at).reshape(2, 3); at += 24; m, = struct.unpack_from('<I', a, at); at += 4; names = []
    for _ in range(m): l = a[at]; names.append(a[at + 1:at + 1 + l].decode()); at += 1 + l
    look = np.frombuffer(a, '<f4', 15, at); at += 60; R = []
    for _ in range(3):
        c, i, solid, sh = struct.unpack_from('<IIII', a, at); at += 16; v = np.frombuffer(a, VT, c, at); at += c * 36; t = np.frombuffer(a, '<u4', i, at).reshape(-1, 3); at += i * 4; q = None
        if sh: q = np.frombuffer(a, '<i2', sh * c * 8, at).reshape(sh, c, 2, 4)[:, :, 0, :3] * 2e-6; at += sh * c * 16
        R.append((v, t, solid // 3, q))
    return names, pivot, look, R
def picture(V, T, kind, mid, yaw, wide, px=.00016):
    """what kind of thing is seen at each place of a small picture, looked at along the turned x axis; -1 nothing"""
    c, s = np.cos(yaw), np.sin(yaw); q = V - mid; q = np.stack([q[:, 1] * c - q[:, 0] * s, q[:, 2], q[:, 0] * c + q[:, 1] * s], 1); n = int(2 * wide / px); A = np.stack([q[:, 0] / px + n / 2, n / 2 - q[:, 1] / px, q[:, 2]], 1)[T]; ok = (A[:, :, :2].max(1) > 0).all(1) & (A[:, :, :2].min(1) < n - 1).all(1); D = np.full((n, n), -9.); I = np.full((n, n), -1)
    for a, k in zip(A[ok], kind[ok]):
        x0, y0 = np.maximum(np.floor(a[:, :2].min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(a[:, :2].max(0)).astype(int), n - 1); d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
        if abs(d) < 1e-9: continue
        x, y = np.arange(x0, x1 + 1)[None], np.arange(y0, y1 + 1)[:, None]; u = ((x - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (y - a[0, 1])) / d; v = ((a[1, 0] - a[0, 0]) * (y - a[0, 1]) - (x - a[0, 0]) * (a[1, 1] - a[0, 1])) / d; z = a[0, 2] * (1 - u - v) + a[1, 2] * u + a[2, 2] * v; w = (slice(y0, y1 + 1), slice(x0, x1 + 1)); m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z > D[w]); D[w][m] = z[m]; I[w][m] = k
    return I
def loose(m, of=None):
    """mm2 (of the part "of") seen apart from the one opening: what has come through the skin"""
    l, n = label(m, np.ones((3, 3))); a = np.bincount(l.ravel()); a[0] = 0; return (m & (l != a.argmax()) & (True if of is None else of)).sum() * .00016 ** 2 * 1e6 if n else 0.
def main(folder, *who):
    who = who or ['face'] + open(folder + '/people.txt').read().split(); first = None; bad = 0; print('mm2 of eye or teeth that come through the skin, the worst of three views (from in front, 40 degrees from either side), near and middle range')
    for w in who:
        names, pivot, look, R = read('%s/%s.bin' % (folder, w)); key = [names] + [(len(r[0]), r[1].tobytes(), r[0]['uv'][r[0]['x'][:, 0] < 2].tobytes(), r[0]['x'][:, 0].tobytes(), r[0]['b'][r[0]['x'][:, 0] == 1].tobytes()) for r in R]; first = first or key; same = key == first; out = []; eyes = {}; lips = {}
        for v, t, solid, q in R[:2]:
            P0 = v['p'].astype(float); K = v['x'][:, 0][t[:, 0]].astype(int); on = np.isin(K, (0, 1, 4, 5)); t, K = t[on], K[on]; S = dict(zip(names, q)); go = lambda mix: P0 + sum([S[k] * a for k, a in mix.items()], 0 * P0)
            for name, a in (('open', 0), ('a quarter shut', .25), ('half', .5), ('three quarters', .75), ('shut', 1)):
                P = go(dict(eyeBlinkLeft=a, eyeBlinkRight=a)); f = (lambda m: m.sum() * .00016 ** 2 * 1e6) if a == 1 else loose; eyes[name] = max([eyes.get(name, 0)] + [f(picture(P, t, K, c, y, .020) == 1) for c in pivot for y in (0, .7, -.7)])
            tc = P0[np.unique(t[K == 4])]; mid = np.array([tc[:, 0].max(), 0, tc[:, 2].mean()])
            for name, mix in (('rest', {}), ('smile', dict(mouthSmileLeft=1, mouthSmileRight=1)), ('open', dict(jawOpen=1)), ('open and smiling', dict(jawOpen=1, mouthSmileLeft=1, mouthSmileRight=1)), ('half open', dict(jawOpen=.5))): P = go(mix); lips[name] = max([lips.get(name, 0)] + [(lambda I: loose(np.isin(I, (4, 5)), I == 4))(picture(P, t, K, mid, y, .038)) for y in (0, .7, -.7)])
        bad += sum(x > .5 for x in list(eyes.values()) + list(lips.values())); print('%-7s %d / %d / %d triangles, built like the others: %s | eyes: %s | teeth: %s' % (w, *(len(r[1]) for r in R), same, ', '.join('%s %.2f' % x for x in eyes.items()), ', '.join('%s %.2f' % x for x in lips.items())), flush=True)
    print('nothing comes through' if not bad else '%d things come through' % bad); return bad
if __name__ == '__main__': sys.exit(int(main(*sys.argv[1:]) > 0))
