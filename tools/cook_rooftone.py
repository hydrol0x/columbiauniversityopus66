"""How pale each flat roof of the neighbourhood is, as three numbers a roof: the brighter middle of its pixels in New York State's public orthophoto of 2022
(orthos.its.ny.gov, no key), against the road (albedo .115) and the concrete walks (.23) beside it. No pixel of the photograph is kept.
Usage: cook_rooftone.py TILEDIR; writes assets/world/rooftone.bin: count, then bin (int32), surface (uint16), square root of the albedo x 255 (3 bytes)."""
import os, struct, sys, urllib.request
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import frame
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'world'); P, T = 3, sys.argv[1]; os.makedirs(T, exist_ok=True)
def tile(x0, y0, n=400):      # n metres square in our own frame, first row north
    f = f'{T}/{x0}_{y0}.jpg'
    if os.path.exists(f): return cv2.imread(f)
    X, Y = np.meshgrid(x0 + (np.arange(n * P) + .5) / P, y0 + n - (np.arange(n * P) + .5) / P); E, N = frame.loc2sp(X, Y); e0, e1, n0, n1 = E.min() - 3, E.max() + 3, N.min() - 3, N.max() + 3; s = P * .3048; w, h = int((e1 - e0) * s), int((n1 - n0) * s)
    u = f'https://orthos.its.ny.gov/arcgis/rest/services/wms/2022/MapServer/export?bbox={e0:.2f},{n0:.2f},{e1:.2f},{n1:.2f}&bboxSR=2263&imageSR=2263&size={w},{h}&format=jpg&f=image'
    im = cv2.imdecode(np.frombuffer(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'map-viewer/1.0'}), timeout=90).read(), np.uint8), 1); sx, sy = im.shape[1] / (e1 - e0), im.shape[0] / (n1 - n0)
    r = cv2.remap(im, ((E - e0) * sx - .5).astype(np.float32), ((n1 - N) * sy - .5).astype(np.float32), cv2.INTER_CUBIC); cv2.imwrite(f, r, [1, 92]); return r
big = np.vstack([np.hstack([tile(a, b) for a in range(-800, 800, 400)]) for b in range(600, -1001, -400)])
d = open(W + '/buildings.bin', 'rb').read(); n = struct.unpack_from('<i', d, 0)[0]; p = 4; out = []; dark = 0
for _ in range(n):
    b, yr, lv, z0, z1, cx, cy = struct.unpack_from('<iiiffff', d, p); p += 28; own = []; lost = []
    for k in range(4): p += 1 + d[p]
    m = struct.unpack_from('<i', d, p)[0]; p += 4
    for i in range(m):
        t, q = d[p], d[p + 1]; p += 2; a = np.frombuffer(d, '<i2', q * 3, p).reshape(-1, 3) / 100 + [cx, cy, z0]; p += q * 6
        if chr(t) != 'R' or abs(cx) > 780 or abs(cy) > 980: continue
        c = sum(np.cross(a[e], a[(e + 1) % q]) for e in range(q)); A = np.linalg.norm(c) / 2
        if A < 1 or abs(c[2]) / 2 / A < .97: continue
        x, y = (a[:, 0] + 800) * P, (1000 - a[:, 1]) * P; x0, y0, x1, y1 = int(x.min()) - 1, int(y.min()) - 1, int(x.max()) + 2, int(y.max()) + 2
        if x0 < 0 or y0 < 0 or x1 >= big.shape[1] or y1 >= big.shape[0]: continue
        M = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(M, [np.round(np.stack([x - x0, y - y0], 1)).astype(np.int32)], 1)
        for k in (3, 1, 0):      # away from the parapets and what leans over them
            E = cv2.erode(M, np.ones((3, 3), np.uint8), iterations=k) if k else M
            if E.sum() > 30: break
        px = big[y0:y1, x0:x1][E > 0]
        if A < 12 or len(px) < 12: lost.append(i); continue
        g = px.mean(1); lo, hi = np.percentile(g, [50, 85]); c = px[(g >= lo) & (g <= hi)].mean(0)[::-1]
        if c.mean() < 100 and c[2] > c[0] + 5: lost.append(i); dark += 1; continue      # blue and dark: the shade of a taller house
        own.append((A, i, .75 * (c / 255) ** 2.2))
    if not own: continue
    own.sort(key=lambda q: -q[0]); own += [(0, i, own[0][2]) for i in lost]
    for A, i, c in own: c = c * .85 + c.mean() * .15; out.append(struct.pack('<iH3B', b, i, *[int(np.clip(255 * v ** .5, 1, 255)) for v in np.minimum(c * .88, .52)]))
open(W + '/rooftone.bin', 'wb').write(struct.pack('<i', len(out)) + b''.join(out)); print(len(out), 'roofs,', dark, 'in shade,', os.path.getsize(W + '/rooftone.bin') >> 10, 'KB')
