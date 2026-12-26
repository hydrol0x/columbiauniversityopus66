"""Draws the bare twigs of winter crowns for src/trees.cpp and src/area_shrubs.cpp: leaf8_twig (four sprays of twigs, near) and leaf9_branch (four whole small branches, for trees further off).

Each sheet holds four habits, one in each quarter:
  0 fine     alternate in one plane, thin and slightly zigzag, a small pointed bud at every node (elms, lindens, hornbeams, hackberries)
  1 stout    few thick shoots that bend at every node and end in a group of buds (planes, oaks, honey locusts, magnolias)
  2 spurred  long straight shoots set with short knobby spurs that carry the buds (ginkgos, cherries, pears, crab-apples)
  3 paired   side shoots and buds stand in pairs and turn upwards (maples, ashes)

What is stored is not a picture but the way to draw one at any size (twigAt in shaders/twig.glsl): alpha is the distance to the middle of the nearest shoot, 1 on it and 0 at REACH pixels; red is that shoot's half width
(its root, REACH_W pixels at 1), green its place in the order in which shoots give way when they are thinner than a pixel: none goes before those that it carries, so nothing is ever left hanging in the air; blue its tone.
So a shoot is drawn a pixel wide or wider with a clean edge from its foot to its bud, and where there is no room for all of them whole shoots are left out from the ends inwards. The mean of alpha tells a far crown how dense
the twigs stand; the constant for that is printed (DENSE in twig.glsl), as is the share of the card that is covered (kTwigCover in trees.cpp)."""
import math, os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); T, REACH, REACH_W = 512, 24., 6.
class Spray:
    def __init__(s, seed, mm):      # mm: millimetres to a pixel
        s.r = np.random.default_rng(seed); s.mm = mm; s.seg = []      # x0 y0 x1 y1 w0 w1 rank tone
    def line(s, p, q, w0, w1, rank, tone): s.seg.append((*p, *q, w0 / s.mm, w1 / s.mm, rank, tone))
    def bud(s, p, a, L, W, rank, tone):      # egg-shaped, pointed; millimetres
        d = np.array([math.cos(a), math.sin(a)]) / s.mm; prev, pw = p, W * .55
        for t, w in ((.35, 1.), (.7, .72), (1., .12)): q = (p[0] + d[0] * L * t, p[1] + d[1] * L * t); s.line(prev, q, pw, W * w, rank, tone); prev, pw = q, W * w
    def shoot(s, p, ang, L, k, H, up, par=0.):      # L in millimetres; H: the habit; par: rank of what it grows from
        r = s.r; h = H["order"][k]; own = r.random(); rank = own if k < 2 else par + (1 - par) * own; rank *= .985
        if k == 0: rank = 0.
        elif k == 1: rank *= .75
        tone = float(np.clip(r.normal(.5, .13), .15, .85)); step = h["node"]; n = max(1, int(L / step + .5)); step = L / n; side = r.choice([-1, 1]); bend = r.normal(0, h["curl"]); aim = ang; w0, w1 = h["w"]; w0 = w1 + (w0 - w1) * min(1., .35 + .65 * L / h["L"]); skip = h.get("bare", .12)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; ang += bend * step / 100 + H["zig"] * side * (1 if i else 0) + r.normal(0, H["jit"]); ang += (aim - ang) * .10; ang += H["lift"] * math.sin(up - ang) * step / 100
            q = p; m = max(1, int(step / s.mm / 9 + .5)); sw = 1.16      # the node swells a little
            for j in range(m):
                a = ang - H["zig"] * side * .45 * (1 - 2 * (j + .5) / m); z = (q[0] + math.cos(a) * step / m / s.mm, q[1] + math.sin(a) * step / m / s.mm); u0, u1 = t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m; f = lambda u: w1 + (w0 - w1) * (1 - u) ** .85; s.line(q, z, f(u0) * (sw if j == 0 else 1), f(u1) * (sw if j == m - 1 else 1), rank, tone); q = z
            p = q; end = i == n - 1
            if not (6 < p[0] < T - 6 and 6 < p[1] < T + 2): return
            if end: break
            for sd in ((-1, 1) if H["pairs"] else (side,)):
                b = ang + sd * (H["angle"] + r.normal(0, .10)); left = L * (1 - t1); born = k + 1 < len(H["order"]) and t1 > skip and r.random() < h["branch"]
                if born:
                    l = min(H["order"][k + 1]["L"] * 1.15, left * h["share"]) * r.uniform(.5, 1.12)
                    if l > H["order"][k + 1]["node"] * .7: s.shoot(p, b, l, k + 1, H, up, rank); ang -= sd * (0 if H["pairs"] else r.uniform(.02, .09)); continue
                if H["spur"] and r.random() < H["spur"]:
                    l = r.uniform(5, 17); q = (p[0] + math.cos(b) * l / s.mm, p[1] + math.sin(b) * l / s.mm); s.line(p, q, w1 * 1.35, w1 * 1.7, rank, tone)
                    for e in range(H["ends"]): s.bud(q, b + (e - (H["ends"] - 1) / 2) * .55, H["bud"][0], H["bud"][1], rank, H["budtone"])
                elif r.random() < H["budded"]: s.bud(p, ang + sd * H["press"], H["bud"][0] * .85, H["bud"][1] * .85, rank, H["budtone"])
            side = -side if r.random() < .93 else side
        for e in range(H["ends"]): s.bud(p, ang + (e - (H["ends"] - 1) / 2) * .5, H["bud"][0] * (1.15 if 2 * e == H["ends"] - 1 else .9), H["bud"][1], rank, H["budtone"])
    def field(s):
        D = np.full((T, T), 1e9, np.float32); A = np.zeros((T, T, 4), np.float32)
        for x0, y0, x1, y1, w0, w1, rank, tone in s.seg:
            m = REACH + 3; a, b = int(max(0, min(x0, x1) - m)), int(min(T, max(x0, x1) + m)); c, d = int(max(0, min(y0, y1) - m)), int(min(T, max(y0, y1) + m))
            if a >= b or c >= d: continue
            X, Y = np.meshgrid(np.arange(a, b) + .5, np.arange(c, d) + .5); ex, ey = x1 - x0, y1 - y0; t = np.clip(((X - x0) * ex + (Y - y0) * ey) / max(1e-6, ex * ex + ey * ey), 0, 1); q = np.hypot(X - x0 - t * ex, Y - y0 - t * ey); w = w0 + (w1 - w0) * t; e = q - w
            V = D[c:d, a:b]; on = e < V; V[on] = e[on]; P = A[c:d, a:b]; P[on] = np.stack([w, np.full_like(w, rank), np.full_like(w, tone), q], -1)[on]
        return D, A
def cook(name, mm, habits, seeds, L0):
    im = np.zeros((2 * T, 2 * T, 4), np.float32)
    for k, H in enumerate(habits):
        s = Spray(seeds[k], mm); s.shoot((T / 2, T - 1.), -math.pi / 2, L0, 0, H, -math.pi / 2); D, A = s.field(); a = np.clip(1 - A[..., 3] / REACH, 0, 1); a[D > 1e8] = 0; cover = np.clip(.5 - D, 0, 1).mean()
        im[(k >> 1) * T:(k >> 1) * T + T, (k & 1) * T:(k & 1) * T + T] = np.stack([np.sqrt(np.clip(A[..., 0] / REACH_W, 0, 1)), A[..., 1], A[..., 2], a], -1); on = D < 1e8; print(f"{name} {k}: {len(s.seg)} pieces, covers {cover:.4f}, mean alpha {a.mean():.4f}, mean half width {A[..., 0][on].mean():.2f} px, DENSE {cover / (a.mean() * 2 * A[..., 0][on].mean()):.4f}")
    u = (im * 255 + .5).astype(np.uint8); cv2.imwrite(f"{OUT}/{name}.png", cv2.cvtColor(u, cv2.COLOR_RGBA2BGRA)); return im
def o(L, node, w, curl, branch, share, **k): return dict(L=L, node=node, w=w, curl=curl, branch=branch, share=share, **k)      # w: half width at the foot and at the end, millimetres
FINE = dict(pairs=False, zig=.10, jit=.05, lift=.05, angle=.86, spur=0, budded=.8, press=.45, ends=1, bud=(5.5, 1.5), budtone=.72)
STOUT = dict(pairs=False, zig=.20, jit=.07, lift=.10, angle=.92, spur=0, budded=.9, press=.6, ends=3, bud=(8.5, 2.4), budtone=.80)
SPUR = dict(pairs=False, zig=.05, jit=.04, lift=.10, angle=.80, spur=.72, budded=.7, press=.5, ends=3, bud=(6., 1.7), budtone=.66)
PAIR = dict(pairs=True, zig=0., jit=.05, lift=.22, angle=.74, spur=.12, budded=.9, press=.35, ends=1, bud=(5.5, 1.8), budtone=.92)
def near():
    return [dict(FINE, order=[o(600, 27, (2.7, 1.1), .17, .86, .80, bare=.06), o(300, 25, (1.5, .85), .14, .62, .55), o(120, 22, (1.05, .75), .2, 0, 0)]),
            dict(STOUT, order=[o(600, 46, (3.9, 1.9), .10, .88, .78, bare=.06), o(320, 42, (2.5, 1.55), .14, .60, .55), o(130, 34, (1.8, 1.35), .2, 0, 0)]),
            dict(SPUR, order=[o(600, 32, (3.2, 1.3), .08, .55, .84, bare=.05), o(360, 30, (1.8, 1.1), .10, .26, .5), o(130, 26, (1.3, 1.), .15, 0, 0)]),
            dict(PAIR, order=[o(600, 52, (3.0, 1.2), .15, .80, .72, bare=.06), o(300, 44, (1.7, 1.), .12, .50, .50), o(110, 34, (1.2, .9), .2, 0, 0)])]
def far():
    f = near(); b = [(7., 2.2), (9., 3.), (7.5, 2.4), (7.5, 2.3)]; out = []
    for H, w in zip(f, b): d = dict(H); n = H["order"]; k = 1.5 if not H["pairs"] else 1.35; d["order"] = [o(1450, 58 if not H["pairs"] else 100, w, .10, .82, .78, bare=.07), dict(n[0], L=720, node=n[0]["node"] * k, branch=.62), dict(n[1], L=330, node=n[1]["node"] * k, branch=.40, share=.5), dict(n[2], L=130, node=n[2]["node"] * k)]; d["bud"] = tuple(1.1 * x for x in H["bud"]); out.append(d)
    return out
if __name__ == "__main__":
    cook("leaf8_twig", 620 / T, near(), [4, 11, 7, 5], 585); cook("leaf9_branch", 1500 / T, far(), [3, 8, 6, 9], 1420)
