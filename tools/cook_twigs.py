"""Draws the bare twigs of winter crowns for src/trees.cpp and src/area_shrubs.cpp: leaf8_twig (four sprays of twigs, near) and leaf9_branch (four whole small branches, for trees further off).

Each sheet holds four habits, one in each quarter:
  0 fine     alternate in one plane, thin, arching over towards the tip, small pointed buds (elms, lindens, hornbeams, hackberries)
  1 stout    few thick shoots that bend a little at every node (planes, oaks, honey locusts, magnolias)
  2 spurred  long straight shoots set with short knobby spurs that carry the buds (ginkgos, cherries, pears, crab-apples)
  3 paired   side shoots and buds stand in pairs and turn upwards (maples, ashes)

The stem runs along the diagonal, from the lower left corner of its quarter to the upper right: a card of two triangles can then be folded along it and is no flat fan (trees.cpp, shrubkit.h).

What is stored is not a picture but the way to draw one at any size (shaders/twig.glsl). Red is the half width of the nearest shoot (its root, REACH_W pixels at 1); green its rank, counted in length: of all shoots together the
share that comes before it, those that carry others always first. So whoever draws only the shoots below a rank f draws exactly the share f of their length, and nothing is left hanging in the air. Alpha of the first sheet is the
distance to the middle of the nearest shoot, 1 on it and 0 at REACH pixels. Alpha of the second is the distance to the nearest of the main shoots alone, 0 at FAR pixels: the stem and so many of its longest side shoots that they, drawn as twig.glsl does it, cover exactly what the first sheet covers close by. Its blue is the distance to the nearest of all, as in the first: where a pixel is wider than the room between small shoots only main shoots are drawn, for the cards of the first sheet too, and always from the second. The distance that counts has to stand in alpha: the
colours share four steps to a block of the packed texture, and shoots drawn from them break up into beads. Printed at the end are the constants for twig.glsl, shadow.frag and trees.cpp."""
import math, os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); T, REACH, REACH_W, FAR, MAIN = 512, 24., 6., 60., .22; FIRM, SOFT = 1.3, .08      # FIRM: how many times its own cover a main shoot stands for; SOFT: what the tone between the shoots covers, of the whole (twigOf in twig.glsl)
class Spray:
    def __init__(s, seed, mm):      # mm: millimetres to a pixel
        s.r = np.random.default_rng(seed); s.mm = mm; s.seg = []; s.key = []; s.lev = []; s.long = []      # x0 y0 x1 y1 w0 w1 shoot; for every shoot its place in the order and its length
    def line(s, p, q, w0, w1, me): s.seg.append((*p, *q, w0 / s.mm, w1 / s.mm, me)); s.long[me] += math.hypot(q[0] - p[0], q[1] - p[1])
    def bud(s, p, a, L, W, me):      # egg-shaped, pointed; millimetres
        d = np.array([math.cos(a), math.sin(a)]) / s.mm; prev, pw = p, W * .55
        for t, w in ((.35, 1.), (.7, .72), (1., .12)): q = (p[0] + d[0] * L * t, p[1] + d[1] * L * t); s.line(prev, q, pw, W * w, me); prev, pw = q, W * w
    def shoot(s, p, ang, L, k, H, up, par=0., to=None):      # L in millimetres; H: the habit; par: rank of what it grows from; to: the way it wants to go once it has left its bearer
        r = s.r; h = H["order"][k]; last = len(H["order"]) - 1; me = len(s.key); s.key.append(0. if k == 0 else max(par + 1e-4, k + r.random() * 1.3)); s.long.append(0.); s.lev.append(k); par = s.key[me]
        aim = ang if to is None else to; w0, w1 = h["w"]; w0 = w1 + (w0 - w1) * min(1., .35 + .65 * L / h["L"]); drift = r.normal(0, h["curl"]); gone, side = 0., r.choice([-1, 1]); rest = L * h.get("bare", .10) * r.uniform(.5, 2.2); busy = r.random() < .6
        while gone < L:
            t0 = gone / L; step = min(h["node"] * float(np.clip(r.lognormal(0, .34), .45, 2.1)) * (1.12 - .45 * t0), L - gone); t1 = (gone + step) / L      # no two internodes are alike, they get shorter towards the tip
            drift = drift * .72 + r.normal(0, h["curl"] * .75); ang += H["zig"] * side * r.uniform(.25, 1.5) * (1 if gone else 0) + drift * step / 60; ang += (aim - ang) * min(1., step / H.get("stiff", 95));
            if gone and r.random() < H.get("kink", 0): turn = r.choice([-1, 1]) * r.uniform(.45, .95); ang += turn; aim += turn * .45      # the end bud died here and a side bud went on: a sharp bend
            ang += H["lift"] * math.sin(up - ang) * step / 100 * (1 - 1.5 * t0 * H.get("nod", 0))
            q = p; m = max(1, int(step / s.mm / 7 + .5)); bow = r.normal(0, H.get("bow", .05)) + drift * .35
            for j in range(m):
                a = ang - bow + 2 * bow * (j + .5) / m; z = (q[0] + math.cos(a) * step / m / s.mm, q[1] + math.sin(a) * step / m / s.mm); u0, u1 = t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m; f = lambda u: w1 + (w0 - w1) * (1 - min(1, u)) ** .85; s.line(q, z, f(u0) * (1.14 if j == 0 else 1), f(u1), me); q = z
            ang += bow * .5; p = q; gone += step
            if not (5 < p[0] < T - 5 and 5 < p[1] < T - 1): return
            if gone >= L - 1e-6: break
            if gone > rest and r.random() < .22: busy = not busy      # long stretches carry nothing but buds
            for sd in ((-1, 1) if H["pairs"] else (side,)):
                left = L - gone; may = k < last and gone > rest and r.random() < (h["branch"] if busy else h["branch"] * .15); b = H["angle"] * r.uniform(.62, 1.22)
                if may:
                    l = h["share"] * left ** .82 * h["L"] ** .18 * float(np.clip(r.lognormal(-.22, .50), .18, 1.5)); l = min(l, H["order"][k + 1]["L"] * 1.2)
                    if l > 16: s.shoot(p, ang + sd * b, l, k + 1, H, up, par, ang + sd * b * r.uniform(.25, 1.0)); ang -= sd * (0 if H["pairs"] else r.uniform(.03, .16) * min(1, l / left)); continue
                if H["spur"] and r.random() < H["spur"] * (1 if busy else .5):
                    l = r.uniform(4, 17); q = (p[0] + math.cos(ang + sd * b) * l / s.mm, p[1] + math.sin(ang + sd * b) * l / s.mm); s.line(p, q, w1 * 1.35, w1 * 1.7, me)
                    for e in range(H["ends"]): s.bud(q, ang + sd * b + (e - (H["ends"] - 1) / 2) * .55, H["bud"][0], H["bud"][1], me)
                elif r.random() < H["budded"]: s.bud(p, ang + sd * H["press"], H["bud"][0] * .85, H["bud"][1] * .85, me)
            side = -side if r.random() < .82 else side
        for e in range(H["ends"]): s.bud(p, ang + (e - (H["ends"] - 1) / 2) * .5, H["bud"][0] * (1.15 if 2 * e == H["ends"] - 1 else .9), H["bud"][1], me)
    def ranks(s):
        o = np.argsort(s.key); L = np.array(s.long)[o]; r = np.empty(len(o)); r[o] = (np.cumsum(L) - L * .5) / L.sum(); return r
    def main(s, long):      # the stem and its longest side shoots, together of this area (pixels)
        o = np.lexsort((-np.array(s.long), s.lev)); W = np.zeros(len(o)); np.add.at(W, [a[6] for a in s.seg], [math.hypot(a[2] - a[0], a[3] - a[1]) * (a[4] + a[5]) for a in s.seg]); L = W[o]; m = np.zeros(len(o), bool); m[o[:int(np.searchsorted(np.cumsum(L) - L * .5, long))]] = True; return m
    def field(s, long=None):
        D = np.full((T, T), 1e9, np.float32); A = np.zeros((T, T, 3), np.float32); M = np.full((T, T), 1e9, np.float32); R = s.ranks(); major = s.main(long) if long else np.zeros(len(R), bool)
        for x0, y0, x1, y1, w0, w1, me in s.seg:
            main = major[me]; m = (FAR if main else REACH) + 3; a, b = int(max(0, min(x0, x1) - m)), int(min(T, max(x0, x1) + m)); c, d = int(max(0, min(y0, y1) - m)), int(min(T, max(y0, y1) + m))
            if a >= b or c >= d: continue
            X, Y = np.meshgrid(np.arange(a, b) + .5, np.arange(c, d) + .5); ex, ey = x1 - x0, y1 - y0; t = np.clip(((X - x0) * ex + (Y - y0) * ey) / max(1e-6, ex * ex + ey * ey), 0, 1); q = np.hypot(X - x0 - t * ex, Y - y0 - t * ey); w = w0 + (w1 - w0) * t; e = q - w
            V = D[c:d, a:b]; on = e < V; V[on] = e[on]; P = A[c:d, a:b]; P[on] = np.stack([w, np.full_like(w, R[me]), q], -1)[on]
            if main: M[c:d, a:b] = np.minimum(M[c:d, a:b], q)
        return D, A, M
def best(H, mm, L0, want, from_, long):      # of many sprays the one that is full, reaches to both sides and leaves no corner empty
    top = None
    for seed in range(from_, from_ + 160):
        s = Spray(seed, mm); s.shoot((3., T - 3.), -math.pi / 4, L0, 0, H, -math.pi / 4); q = np.array([(a[0], a[1], math.hypot(a[2] - a[0], a[3] - a[1]), a[4] + a[5]) for a in s.seg]); area = float((q[:, 2] * q[:, 3]).sum()) / T / T; g, _, _ = np.histogram2d(q[:, 0], q[:, 1], bins=(6, 6), range=((0, T), (0, T)), weights=q[:, 2]); g = g / g.sum()
        e = -float((g[g > 0] * np.log(g[g > 0])).sum()); score = e - 1.6 * abs(math.log(area / want)) - 2.5 * abs(q[:, 0].mean() + q[:, 1].mean() - T) / T
        if long:      # of this sheet the main shoots are seen most: they too should fill it, with side shoots of different length on both sides
            M = s.main(long); on = np.array([M[a[6]] for a in s.seg]); g, _, _ = np.histogram2d(q[on, 0], q[on, 1], bins=(6, 6), range=((0, T), (0, T)), weights=q[on, 2]); g = g / g.sum(); score += 1.3 * -float((g[g > 0] * np.log(g[g > 0])).sum()) + .05 * min(12, int(M.sum()))
        if top is None or score > top[0]: top = (score, seed, s)
    return top[2], top[1]
def cook(name, mm, habits, wants, L0, near=None):      # near: what the first sheet covers
    im = np.zeros((2 * T, 2 * T, 4), np.float32); cov = []; dense = []; wide = []; soft = []
    for k, H in enumerate(habits):
        long = near and near[k] * T * T * (1 - SOFT) / FIRM; s, seed = best(H, mm, L0, wants[k], 1000 * k, long); D, A, M = s.field(long); a = np.clip(1 - A[..., 2] / REACH, 0, 1); a[D > 1e8] = 0; b = np.clip(1 - M / FAR, 0, 1); a, b = (b, a) if near else (a, A[..., 1]); cover = np.clip(.5 - D, 0, 1).mean(); g = np.array([(math.hypot(q[2] - q[0], q[3] - q[1]), (q[4] + q[5]) / 2) for q in s.seg])
        im[(k >> 1) * T:(k >> 1) * T + T, (k & 1) * T:(k & 1) * T + T] = np.stack([np.sqrt(np.clip(A[..., 0] / REACH_W, 0, 1)), A[..., 1], b, a], -1); cov.append(cover); soft.append(SOFT * near[k] / b.mean() if near else 0); dense.append((near[k] if near else cover) / a.mean()); wide.append((g[:, 0] * g[:, 1]).sum() / g[:, 0].sum()); print(f"{name} {k}: seed {seed}, {len(s.key)} shoots, covers {cover:.4f}, mean half width {wide[-1]:.2f}")
    u = (im * 255 + .5).astype(np.uint8); cv2.imwrite(f"{OUT}/{name}.png", cv2.cvtColor(u, cv2.COLOR_RGBA2BGRA)); print("kTwigCover", ", ".join(f"{c:.4f}f" for c in cov), "  twigDense %.3f  twigWide %.2f  tone %.4f" % (sum(dense) / 4, sum(wide) / 4, sum(soft) / 4)); return cov
def o(L, node, w, curl, branch, share, **k): return dict(L=L, node=node, w=w, curl=curl, branch=branch, share=share, **k)      # w: half width at the foot and at the end, millimetres
FINE = dict(pairs=False, zig=.24, kink=.07, stiff=120., lift=.06, nod=1., angle=.70, spur=0, budded=.7, press=.40, ends=1, bud=(5., 1.4), budtone=.72)
STOUT = dict(pairs=False, bow=.02, zig=.32, kink=.13, stiff=170., lift=.14, angle=1.12, spur=0, budded=.75, press=.55, ends=1, bud=(5.5, 1.5), budtone=.80)
SPUR = dict(pairs=False, zig=.18, kink=.05, stiff=110., lift=.12, angle=.86, spur=.50, budded=.6, press=.5, ends=2, bud=(5.5, 1.6), budtone=.66)
PAIR = dict(pairs=True, zig=.07, lift=.20, angle=.74, spur=.08, budded=.8, press=.35, ends=1, bud=(5., 1.7), budtone=.92)
def near():
    return [dict(FINE, order=[o(600, 30, (2.0, .80), .11, .86, .74, bare=.04), o(360, 27, (1.2, .65), .15, .72, .66), o(200, 24, (.85, .55), .18, .5, .55), o(90, 20, (.62, .5), .2, 0, 0)]),
            dict(STOUT, order=[o(600, 38, (2.9, 1.2), .07, .92, .66, bare=.04), o(330, 32, (1.8, 1.0), .09, .80, .60), o(150, 25, (1.25, .85), .10, .6, .58), o(70, 19, (.95, .75), .11, 0, 0)]),
            dict(SPUR, order=[o(600, 34, (3.0, 1.1), .10, .74, .80, bare=.04), o(380, 31, (1.7, .95), .12, .56, .64), o(150, 27, (1.2, .85), .15, 0, 0)]),
            dict(PAIR, order=[o(600, 55, (2.8, 1.05), .10, .72, .72, bare=.04), o(320, 45, (1.6, .9), .13, .5, .6), o(130, 34, (1.1, .75), .17, 0, 0)])]
def far():
    f = near(); b = [(6.4, 1.7), (8., 2.2), (6.8, 1.9), (6.8, 1.9)]; out = []
    for H, w in zip(f, b): d = dict(H); n = H["order"]; k = 1.3; d["order"] = [o(1450, 62 if not H["pairs"] else 96, w, .12, .84, .74, bare=.04)] + [dict(q, L=q["L"] * 1.25, node=q["node"] * k) for q in n[:3]]; out.append(d)
    return out
if __name__ == "__main__":
    c = cook("leaf8_twig", 800 / (T * 2 ** .5), near(), (.034, .028, .030, .030), 760); cook("leaf9_branch", 1700 / (T * 2 ** .5), far(), (.036, .032, .032, .032), 1620, c)
