#!/usr/bin/env python3
"""How dark and of what hue the walls of the blocks round the campus are, measured in solved frames of films.

  measure_tones.py WORLDRAW FILMDIR OUT.json
FILMDIR: per film a folder of frames (every 2 s), NAME.poses.json and lens.json (local, not in the repository).  For every surveyed building the pixels of its walls
that nothing hides are collected frame by frame; light, haze and exposure are taken out by comparing buildings with each other.  Only one mean tone per building is kept.
"""
import sys, os, json, math, collections
import numpy as np, cv2
from shapely.geometry import Polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import sp2loc, FT
WR, FD, OUT = sys.argv[1:4]; R = 2600; ST = 2.; N = int(2 * R / ST); Z = np.zeros((N, N), np.float32); PT = []; NR = []; ID = []; bins = []
for b in json.load(open(f"{WR}/b3d.json")):
    k = len(bins); bins.append(int(b["bin"] or 0)); S = [(t, np.array(v, np.float64).reshape(-1, 3)) for t, v in b["surf"]]
    for t, q in S:
        x, y = sp2loc(q[:, 0], q[:, 1]); z = q[:, 2] * FT; p = np.stack([x, y, z], 1)
        if t == "R":
            c = np.round((p[:, :2] + R) / ST * 16 - 8).astype(np.int32); cc = c // 16; x0, y0 = np.maximum(0, cc.min(0) - 1); x1, y1 = np.minimum(N, cc.max(0) + 2)
            if x1 <= x0 or y1 <= y0: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [(c - [x0 * 16, y0 * 16]).astype(np.int32)], 1, shift=4); s = Z[y0:y1, x0:x1]; s[m > 0] = np.maximum(s[m > 0], z.mean())
        elif t == "W" and len(q) > 3:
            n = np.zeros(3)
            for i in range(len(p)): n += np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0])
            a = np.linalg.norm(n) / 2; n = n / (2 * a + 1e-9)
            if a < 40 or abs(n[2]) > .2: continue
            z0, z1 = p[:, 2].min(), p[:, 2].max(); u = np.array([-n[1], n[0]]); s = p[:, :2] @ u; L = s.max() - s.min(); base = p[0, :2] - u * s[0]
            if L < 4 or z1 - z0 < 6: continue
            if np.hypot(*base) > 2100: continue
            q3 = []
            for a_ in np.linspace(.08, .92, int(min(16, max(4, L / 1.7)))):
                for h in np.linspace(.4, .95, 9): q3.append((*(base + u * (s.min() + L * a_)), z0 + (z1 - z0) * h))
            PT.append(np.array(q3, np.float32)); NR.append(np.repeat(n[None].astype(np.float32), len(q3), 0)); ID.append(np.full(len(q3), k, np.int32))
PT, NR, ID = (np.concatenate(q) for q in (PT, NR, ID)); print(len(bins), "buildings", len(PT), "points")
lens = json.load(open(FD + "/lens.json")); obs = []            # frame, building, facing, distance, rgb
def look(f, s, q, dbg=None):
    i = cv2.imread(f"{FD}/{f}/f_{int(s) // 2 + 1:04d}.jpg")
    if i is None: return
    W, H = 1920, 1080; i = cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (0, 0), 1); L = (i[..., ::-1].astype(np.float32) / 255) ** 2.2
    c = np.array(q[:3], np.float32); ya, pi, fo, ro = np.radians(q[3]), np.radians(q[4]), np.radians(q[5]), np.radians(q[6] if len(q) > 6 else 0); d = np.array([np.cos(pi) * np.cos(ya), np.cos(pi) * np.sin(ya), np.sin(pi)]); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); r, u = r * np.cos(ro) - u * np.sin(ro), u * np.cos(ro) + r * np.sin(ro); d, r, u = (x.astype(np.float32) for x in (d, r, u))
    v = PT - c; w = v @ d; dist = np.linalg.norm(v, axis=1); ok = (w > 60) & (dist < 2300) & (-(v * NR).sum(1) / dist > .25); o = np.flatnonzero(ok); v, w = v[o], w[o]; F = 1 / math.tan(fo / 2); X = (v @ r) / w * F; Y = (v @ u) / w * F
    r2 = (X * X + Y * Y) / F ** 2; k = lens.get(f, [0, 0, 0]); m = 1 + k[1] * r2 + k[2] * r2 * r2; px = (X * m * H / 2 + W / 2).astype(int); py = (H / 2 - Y * m * H / 2).astype(int); ok = (px > 4) & (px < W - 5) & (py > 4) & (py < H - 5); o, px, py = o[ok], px[ok], py[ok]
    vis = np.ones(len(o), bool); P = PT[o] + NR[o] * 3.; V = c - P; D = np.hypot(V[:, 0], V[:, 1])
    for s_ in np.concatenate([np.arange(3, 60, 3), np.arange(60, 600, 8), np.arange(600, 2300, 14)]):
        t = s_ / D; on = vis & (t < .98)
        if not on.any(): break
        a = P[on] + V[on] * t[on, None]; ix, iy = ((a[:, 0] + R) / ST).astype(int), ((a[:, 1] + R) / ST).astype(int); inn = (ix >= 0) & (iy >= 0) & (ix < N) & (iy < N); z = np.where(inn, Z[np.clip(iy, 0, N - 1), np.clip(ix, 0, N - 1)], 0); vis[on] = a[:, 2] > z - .5
    o, px, py = o[vis], px[vis], py[vis]; col = L[py, px]; dist = np.linalg.norm(PT[o] - c, axis=1); fac = (np.degrees(np.arctan2(NR[o][:, 1], NR[o][:, 0])) // 45).astype(int) % 8
    if dbg:
        for a, b_, k in zip(px, py, ID[o]): i[b_, a] = [(k * 53) % 256, (k * 97) % 256, (k * 193) % 256]
        cv2.imwrite(dbg, i)
    key = ID[o] * 8 + fac
    for kk in np.unique(key):
        m = key == kk
        if m.sum() < 14: continue
        c_ = col[m]; l = c_ @ [.21, .72, .07]; a, b_ = np.percentile(l, [45, 85]); e = c_[(l >= a) & (l <= b_)].mean(0); obs.append((f + s, kk // 8, kk % 8, float(dist[m].mean()), *e))
for f, st in (("drone1", 1), ("drone2", 1)):
    P = json.load(open(f"{FD}/{f}.poses.json"))
    for j, (s, q) in enumerate(P.items()):
        if j % st == 0: look(f, s, q)
fr = sorted({o[0] for o in obs}); fi = {f: i for i, f in enumerate(fr)}; A = np.array([(fi[o[0]], *o[1:]) for o in obs]); print(len(fr), "frames", len(A), "sights of", len(np.unique(A[:, 1])))
FO = A[:, 0].astype(int) * 8 + A[:, 2].astype(int); B_ = A[:, 1].astype(int); hz = np.percentile(A[:, 4:], 90, axis=0) * 2.; f = 1 - np.exp(-6e-5 * A[:, 3:4]); C = np.log(np.maximum((A[:, 4:] - hz * f) / (1 - f), .004))
def med(key, v):
    out = {}; o = np.argsort(key, kind="stable"); k = key[o]; at = np.flatnonzero(np.r_[True, k[1:] != k[:-1], True])
    for a, b in zip(at[:-1], at[1:]): out[k[a]] = (np.median(v[o[a:b]], axis=0), b - a)
    return out
T = np.zeros_like(C); E = np.zeros_like(C)
for _ in range(12): g = med(FO, C - T); E = np.array([g[k][0] for k in FO]); g = med(B_, C - E); T = np.array([g[k][0] for k in B_])
print("left over", np.abs(C - T - E).mean(0)); g = med(B_, C - E); q = np.array([v for v, _ in g.values()]); mid = np.median(q, axis=0); out = {}
for k, (v, n) in g.items():
    if bins[k]: out[bins[k]] = [*(float(x) for x in np.exp(v - mid)), int(n)]
json.dump(out, open(OUT, "w")); v = np.array(list(out.values())); print(len(out), "tones; luminance against the median, percentiles", np.percentile(v[:, :3] @ [.21, .72, .07], [5, 25, 50, 75, 95]).round(2), "red/blue", np.percentile(v[:, 0] / v[:, 2], [5, 25, 50, 75, 95]).round(2))
