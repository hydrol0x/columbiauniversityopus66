#!/usr/bin/env python3
# The leaf sprays of the crowns are quarters of a square picture and fill only a third to a half of them. For every quarter: the smallest four-cornered outline that holds all of its leaves, so that
# the card can be drawn no larger than that (sprayCorner() in shaders/season.glsl). Writes src/spray_quads.h. Run again after the pictures of assets/textures/leaf{0,1,2,10,27,28,29}_* have changed.
import glob, itertools, os, cv2, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); LAYERS = [0, 1, 2, 10, 27, 28, 29]
def hull(a):                      # of what a fragment may find there, close by and in the smaller copies of the picture
    n = a.shape[0]; pts = []; q = a.astype(np.float32) / 255
    for k in range(5):
        ys, xs = np.nonzero(q > (.25 if k else .15)); s = 1 << k; m = .6 * s      # half a texel of filtering
        for dx, dy in ((-m, -m), (m, -m), (-m, m), (m, m)): pts.append(np.stack([(xs + .5) * s + dx, (ys + .5) * s + dy], 1))
        q = cv2.resize(q, (q.shape[1] // 2, q.shape[0] // 2), interpolation=cv2.INTER_AREA)
    return np.clip(cv2.convexHull(np.concatenate(pts).astype(np.float32) / n)[:, 0], 0, 1).astype(float)
def quad(h):                      # four of the hull's directions, ten degrees apart, whose lines enclose the least
    L = [(n := np.array([np.cos(t), np.sin(t)]), (h @ n).max()) for t in np.radians(np.arange(0, 360, 10))]; best = None; N = len(L)
    for s in itertools.combinations(range(N), 4):
        g = [(s[(i + 1) % 4] - s[i]) % N for i in range(4)]
        if max(g) >= N // 2: continue
        v = []
        for i in range(4):
            (a, c), (b, e) = L[s[i]], L[s[(i + 1) % 4]]; D = a[0] * b[1] - a[1] * b[0]; v.append(((c * b[1] - e * a[1]) / D, (a[0] * e - b[0] * c) / D))
        if min(min(p) for p in v) < -.004 or max(max(p) for p in v) > 1.004: continue
        F = abs(sum(v[i][0] * v[(i + 1) % 4][1] - v[i][1] * v[(i + 1) % 4][0] for i in range(4))) / 2
        if best is None or F < best[0]: best = (F, np.array(v))
    return best if best else (1., np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float))
out = []; tot = []
for l in LAYERS:
    i = cv2.imread(glob.glob(f'{R}/assets/textures/leaf{l}_*.png')[0], -1); n = i.shape[0] // 2
    for t in range(4):
        a = i[(t >> 1) * n:((t >> 1) + 1) * n, (t & 1) * n:((t & 1) + 1) * n, 3]; F, v = quad(hull(a)); m = v.mean(0); c = np.array([[0, 1], [1, 1], [1, 0], [0, 0]])
        x, y = v.T; v = v if np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)) < 0 else v[::-1]      # the way round of the full card
        v = min((np.roll(v, k, 0) for k in range(4)), key=lambda q: ((q - c) ** 2).sum()); v = np.clip(m + (v - m) * 1.012, 0, 1); q = [[int(np.clip(round((e - .004) / .992 * 255), 0, 255)) for e in p] for p in v]
        out.append((q[0][0] | q[0][1] << 8 | q[1][0] << 16 | q[1][1] << 24, q[2][0] | q[2][1] << 8 | q[3][0] << 16 | q[3][1] << 24)); tot.append(F); print(f'layer {l} quarter {t}: leaves {(a > 110).mean():.2f}, card {F:.2f}', v.round(2).tolist())
with open(f'{R}/src/spray_quads.h', 'w') as f:
    f.write('// Written by tools/cook_spray_quads.py: the corners of the leaf sprays in their pictures, 8 bits each; layers 0, 1, 2, 10, 27, 28, 29, four quarters each, two quarters to a row.\n#pragma once\n#include <cstdint>\nstatic const uint32_t kSprayQuads[%d][4] = {\n' % (len(out) // 2))
    for k in range(0, len(out), 2): f.write('    {%du, %du, %du, %du},\n' % (*out[k], *out[k + 1]))
    f.write('};\n')
print('mean card %.2f' % np.mean(tot))
