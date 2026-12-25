#!/usr/bin/env python3
"""Pictures for the papers on doors, boards and poles (src/flyers.cpp): sixteen drawings of our own, printed the way cheap flyers are: two inks a little out of register, a coarse screen, toner that did not hold.
  python3 tools/cook_flyers.py [assets/type]     writes art2.png and its sixteen lines (fly_*) in art.txt; prints the mean colour of each for flyers.cpp"""
import os, sys, numpy as np, cv2
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/type"); N = 508; K = 2; M = N * K; g = np.random.default_rng(7)
Y, X = np.mgrid[0:M, 0:M].astype(np.float32) / M      # Y grows downwards
def smooth(n, a, s=0):
    r = np.random.default_rng(s); o = np.zeros((M, M), np.float32)
    for k in range(a): m = max(2, n * 2 ** k + 2); o += cv2.resize(r.random((m, m), np.float32), (M, M), interpolation=cv2.INTER_CUBIC) / 2 ** k
    o -= o.min(); return o / o.max()
def P(pts): return (np.array(pts, np.float32) * M * 16).astype(np.int32)
def fill(a, pts, v): cv2.fillPoly(a, [P(pts)], v, cv2.LINE_AA, 4)
def line(a, pts, w, v, close=False): cv2.polylines(a, [P(pts)], close, v, max(1, int(w * M)), cv2.LINE_AA, 4)
def disc(a, x, y, r, v, ry=None, t=0): cv2.ellipse(a, (int(x * M), int(y * M)), (int(r * M), int((ry or r) * M)), t, 0, 360, v, -1, cv2.LINE_AA)
def ell(x, y, a, b, t=0): c, s = np.cos(t), np.sin(t); u, v = X - x, Y - y; return np.sqrt(((u * c + v * s) / a) ** 2 + ((v * c - u * s) / b) ** 2)
def screen(t, cell, ang):      # tone 0..1 as dots
    c, s = np.cos(ang), np.sin(ang); u, v = (X * c + Y * s) * M / cell * np.pi, (Y * c - X * s) * M / cell * np.pi; q = (np.cos(u) * np.cos(v) + 1) / 2; return np.clip((t - q) * 5 + .5, 0, 1)
def inks(paper, L):      # L: coverage, colour, shift
    o = np.ones((M, M, 3), np.float32) * np.array(paper, np.float32) / 255
    for a, c, (dx, dy) in L:
        a = np.roll(a.astype(np.float32), (int(dy * K), int(dx * K)), (0, 1)) * (1 - .22 * (smooth(90, 2, int(sum(c))) > .72)); o *= 1 - a[..., None] * (1 - np.array(c, np.float32) / 255)
    return o
def img(): return np.zeros((M, M), np.float32)
W = (232, 230, 222); BK = (30, 30, 34); out = {}
def cat(seed, tone, bg):      # a cat on a sofa, photographed badly and copied twice
    t = .55 + .25 * smooth(3, 3, seed); t = np.where(Y > .74 + .02 * np.sin(9 * X), t - .22, t) + bg; fur = lambda s: (smooth(60, 2, s) - .5) * .25; body = ell(.56, .74, .27, .30) < 1 + fur(1); tail = np.abs(np.hypot(X - .74, Y - .74) - .17) < .035 + .02 * smooth(40, 1, 3); tail &= X > .74
    head = ell(.47, .40, .185, .165) < 1 + fur(2) * .6; ear = img(); fill(ear, [(.30, .37), (.315, .17), (.44, .27)], 1); fill(ear, [(.50, .27), (.62, .16), (.645, .37)], 1); st = .10 * np.sin(38 * (X + .25 * Y) + 5 * smooth(6, 2, 4)) * (smooth(5, 2, 5) > .4); f = tone + st + .15 * (smooth(80, 2, 6) - .5); m = body | head | tail | (ear > .5); t = np.where(m, f, t)
    t = np.where((ell(.52, .74, .11, .17) < 1 + fur(7)) | (ell(.47, .47, .085, .065) < 1), np.minimum(f + .30, .92), t)
    for x in (.405, .545): t = np.where(ell(x, .385, .037, .030) < 1, .80, t); t = np.where(ell(x, .385, .012, .026) < 1, .04, t); t = np.where(ell(x + .012, .372, .006, .006) < 1, 1, t)
    q = img(); fill(q, [(.450, .445), (.495, .445), (.473, .470)], 1); line(q, [(.473, .47), (.473, .49), (.440, .505)], .004, 1); line(q, [(.473, .49), (.506, .505)], .004, 1)
    for s in (-1, 1):
        for k in range(3): line(q, [(.473 + s * .06, .470 + .012 * k), (.473 + s * .25, .44 + .04 * k)], .0025, .8)
    t = t * (1 - q) + .08 * q; t = cv2.GaussianBlur(t, (0, 0), 3) * (1 - .35 * ((X - .5) ** 2 + (Y - .5) ** 2) * 2); return inks(W, [(screen(1 - np.clip((t - .08) * 1.15, 0, 1), 7.5, .78), BK, (0, 0))])
out["cat"] = cat(11, .30, .02); out["cat2"] = cat(23, .62, -.28)
a = img(); [fill(a, [(.5, .62), (.5 + 2 * np.cos(q), .62 + 2 * np.sin(q)), (.5 + 2 * np.cos(q + .1), .62 + 2 * np.sin(q + .1))], 1) for q in np.arange(0, 6.28, .2094)]; b = img(); disc(b, .5, .62, .27, 1); c = img()      # guitar before rays
disc(c, .5, .74, .135, 1, .115); disc(c, .5, .56, .100, 1, .090); fill(c, [(.480, .55), (.520, .55), (.514, .16), (.486, .16)], 1); fill(c, [(.470, .17), (.530, .17), (.540, .07), (.460, .07)], 1); disc(c, .5, .60, .040, 0); line(c, [(.44, .775), (.56, .775)], .016, 0); [line(c, [(.4925 + .005 * k, .09), (.4925 + .005 * k, .775)], .0012, .3) for k in range(4)]
out["guitar"] = inks((236, 226, 196), [(a * (1 - b), (232, 120, 60), (3, 0)), (b, (226, 72, 60), (-2, 2)), (c, (28, 40, 72), (0, 0))])
t = .5 + .5 * np.sin(2 * np.pi * (Y * 26 + 1.8 * np.exp(-((X - .5) / .2) ** 2) * np.sin(7 * X + 3) * 1.6)); out["waves"] = inks(W, [((t > .5) * 1., (24, 60, 130), (0, 0)), ((ell(.62, .36, .22, .22) < 1) * 1., (240, 120, 100), (4, -3))])
a = (ell(.64, .34, .15, .15) < 1) * 1.; h = lambda s, lo, am: Y > lo - am * cv2.GaussianBlur(np.repeat(smooth(4, 5, s)[:1], M, 0), (0, 0), 1.5); out["hills"] = inks((238, 224, 190), [(a, (238, 130, 60), (3, 2)), (h(1, .72, .36) * .45, (90, 140, 150), (0, 0)), (h(2, .86, .36) * .8, (70, 120, 130), (2, 0)), (h(3, 1.0, .30) * 1., (26, 54, 74), (-2, 1))])
a, b, c = img(), img(), img(); x = .08
for k in range(13): w = g.uniform(.035, .085); z = g.uniform(.24, .50); q = (a, b, c)[k % 3]; fill(q, [(x, z), (x + w, z), (x + w, .80), (x, .80)], 1); [line(q, [(x + .008, zz), (x + w - .008, zz)], .006, 0) for zz in (z + .05, z + .065, .74)]; x += w + .004; x = x if x < .86 else 9
line(c, [(.03, .815), (.97, .815)], .022, 1); out["books"] = inks((240, 232, 210), [(a, (200, 70, 54), (2, 0)), (b, (40, 104, 110), (0, 2)), (c, (40, 40, 48), (0, 0))])
a = img(); R = .165; wh = [(.27, .62), (.73, .62)]
for x, y in wh: cv2.circle(a, (int(x * M), int(y * M)), int(R * M), 1, 13, cv2.LINE_AA); [line(a, [(x, y), (x + R * np.cos(q), y + R * np.sin(q))], .0018, .8) for q in np.arange(0, 6.28, .35)]
line(a, [(.27, .62), (.40, .36), (.64, .36), (.46, .62), (.27, .62)], .013, 1); line(a, [(.46, .62), (.385, .32)], .013, 1); line(a, [(.73, .62), (.625, .29), (.68, .27), (.70, .30)], .013, 1); line(a, [(.34, .315), (.43, .315)], .024, 1); disc(a, .46, .62, .035, 1); out["bike"] = inks(W, [(a, BK, (0, 0))])
L = []
for k, c in enumerate([(230, 70, 90), (250, 170, 60), (60, 90, 170)]):
    a = img(); tt = np.linspace(0, 1, 90); [line(a, np.stack([.1 + .8 * tt + .1 * np.sin(5 * tt + k), .5 + (.26 - .05 * k) * np.sin(6.5 * tt + k * 1.4 + .035 * j) + .012 * j - .08 * (k - 1)], 1), .009, 1) for j in range(11)]; L.append((a, c, (k * 2 - 2, 1)))
out["ribbons"] = inks((238, 234, 226), L)
a = img(); b = img(); disc(a, .5, .5, .38, 1); [disc(a, .5 + .235 * np.cos(q), .5 + .235 * np.sin(q), .088, 0) for q in np.arange(.3, 6.5, 1.2566)]; disc(a, .5, .5, .045, 0); fill(b, [(.5, .86), (1, .80), (1, .905), (.5, .905)], 1); [fill(b, [(x, .884), (x + .018, .884), (x + .018, .897), (x, .897)], 0) for x in np.arange(.52, 1, .036)]; out["reel"] = inks((226, 196, 84), [(np.maximum(a, b), (34, 32, 36), (0, 0))])
a = img(); b = img(); p = g.uniform(.1, .9, (34, 2)); [line(a, [p[i], p[j]], .0035, .9) for i in range(34) for j in range(i) if np.hypot(*(p[i] - p[j])) < .21]; [disc(b, *q, g.uniform(.012, .034), 1) for q in p]; out["graph"] = inks((228, 236, 234), [(a, (60, 90, 110), (0, 0)), (b, (20, 130, 130), (2, 2))])
a = img(); b = img(); line(b, [(.5 + .05 * np.sin(4 * q), 1 - q) for q in np.linspace(0, .92, 40)], .010, 1)
for k in range(13):
    q = .16 + .058 * k; x, y = .5 + .05 * np.sin(4 * q), 1 - q; s = 1 if k % 2 else -1; l = .30 * (1.05 - q); u = np.linspace(0, 1, 20); w = .075 * np.sin(np.pi * u ** .8) * (1.2 - q * .6); d = np.array([s * .80, -.60]); n = np.array([.60, s * .80]); e = [np.array([x, y]) + d * l * t + n * v for t, v in zip(u, w)] + [np.array([x, y]) + d * l * t - n * v for t, v in zip(u[::-1], w[::-1])]; fill(a, e, .9); line(b, [(x, y), (x + d[0] * l, y + d[1] * l)], .003, 1)
out["leaf"] = inks((236, 232, 214), [(a, (90, 140, 90), (3, -1)), (b, (30, 66, 50), (0, 0))])
out["dots"] = inks((240, 214, 70), [(screen(np.clip(1.1 - Y * 1.2 + .2 * np.sin(5 * X), 0, 1), 34, .4), (220, 60, 110), (0, 0))])
t = np.full((M, M), .74, np.float32); t[Y > .70] = .44; t = np.where((X > .56) & (X < .90) & (Y > .12) & (Y < .48), .98, t)      # a room with a window, a bed and a lamp
for x in (.56, .73, .90): t = np.where((np.abs(X - x) < .009) & (Y > .11) & (Y < .49), .55, t)
t = np.where((np.abs(Y - .30) < .007) & (X > .56) & (X < .90), .55, t); t = np.where((X > .06) & (X < .60) & (Y > .60) & (Y < .84), .86 - .3 * (Y > .69), t); t = np.where((X > .04) & (X < .075) & (Y > .46) & (Y < .88), .22, t); t = np.where(ell(.16, .61, .09, .035) < 1, .95, t); t = np.where((np.abs(X - .68) < .006) & (Y > .52) & (Y < .84), .15, t); t = np.where((np.abs(X - .68) < .03 + (Y - .48) * .35) & (Y > .48) & (Y < .58), 1, t)
t = cv2.GaussianBlur(t, (0, 0), 4) * (1.05 - .4 * np.hypot(X - .7, Y - .35)) + .06 * (smooth(20, 3, 9) - .5); out["room"] = inks(W, [(screen(1 - np.clip(t, 0, 1), 7.5, .78), (40, 40, 46), (0, 0))])
a = img(); b = img()
for k in range(5): x = .14 + .18 * k; disc(a, x, .5, .075, 1); disc(a, x + (k - 2) * .045, .5, .075, 0) if k != 2 else None
[disc(b, *g.uniform(.03, .97, 2), g.uniform(.002, .005), 1) for _ in range(90)]; b *= 1 - (np.abs(Y - .5) < .11); n = np.maximum(a, b); out["moon"] = inks((236, 232, 214), [(1 - n, (26, 32, 66), (0, 0)), (n * smooth(9, 3, 2) * .4, (150, 140, 120), (0, 0))])
L = []
for k, c in enumerate([(236, 106, 70), (40, 110, 150), (240, 190, 70), (40, 44, 60)]): q = np.arange(0, 6.28, .05); r = .15 + .05 * np.sin(3 * q + k) + .045 * np.sin(5 * q + 2 * k); a = img(); x, y = [(.32, .32), (.68, .38), (.38, .72), (.74, .76)][k]; fill(a, np.stack([x + r * np.cos(q), y + r * np.sin(q)], 1), 1); L.append((a, c, (2 - k, k - 1)))
out["cutouts"] = inks((238, 230, 212), L)
a = img(); b = img(); disc(a, .5, .28, .115, 1, .15); [line(a, [(.36, y), (.64, y)], .005, 0) for y in np.arange(.16, .42, .032)]; [line(a, [(x, .1), (x, .44)], .005, 0) for x in np.arange(.38, .64, .035)]; fill(a, [(.41, .43), (.59, .43), (.55, .50), (.45, .50)], 1); line(a, [(.5, .5), (.5, .93)], .026, 1); line(a, [(.36, .945), (.64, .945)], .03, 1); fill(b, [(.5, -.1), (.98, 1.05), (.02, 1.05)], 1); out["mic"] = inks((222, 90, 70), [((1 - b), (60, 40, 70), (0, 0)), (a, (30, 26, 40), (0, 0))])
S = np.full((2048, 2048, 3), 128, np.uint8); lines = []
for k, (n, a) in enumerate(out.items()):
    a = cv2.resize(np.clip(a, 0, 1) ** 2, (N, N), interpolation=cv2.INTER_AREA) ** .5; a = np.round(np.clip(a, 0, 1) * 63) / 63 * 255; x, y = 2 + 512 * (k % 4), 2 + 512 * (k // 4); q = a[::-1].astype(np.uint8); S[y - 2:y + N + 2, x - 2:x + N + 2] = cv2.copyMakeBorder(q, 2, 2, 2, 2, cv2.BORDER_REPLICATE); lines.append(f"fly_{n} 2 {x} {y} {x + N} {y + N}"); print(n, *(int(v) for v in ((a / 255) ** 2).mean((0, 1)) ** .5 * 255), end="; ")
f = os.path.join(D, "art2.png"); cv2.imwrite(f + ".new.png", S[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); os.replace(f + ".new.png", f); f = os.path.join(D, "art.txt"); old = [q for q in open(f).read().split("\n") if q and not q.startswith("fly_")]; open(f + ".new", "w").write("\n".join(old + lines) + "\n"); os.replace(f + ".new", f); print("\n", os.path.getsize(os.path.join(D, "art2.png")) // 1024, "KB")
