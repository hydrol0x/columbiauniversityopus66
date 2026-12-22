"""Draws the shoots and leaves of the shrubs in src/area_shrubs.cpp: four pictures of 2 x 2 tiles, each tile one spray that grows from the middle of its lower edge.

leaf10_broad  box, box again, cherry laurel, rhododendron      leaf11_fine  yew, clipped yew, juniper, sparse small leaves (pale, coloured by the plant)
leaf12_dry    hydrangea head, grass plume, pachysandra, long leaves (pale)      leaf13_mass  what lies behind the sprays, opaque: broad leaves above, needles below (repeats sideways)"""
import math, os
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); T = 1024          # a tile is drawn at 1024 and kept at 512
SIN = lambda u, p: np.maximum(0, np.sin(math.pi * np.clip(u, 0, 1) ** p))
OVAL = lambda u: SIN(u, .85) ** .62
ELLIPTIC = lambda u: SIN(u, .92) ** .85
LANCE = lambda u: SIN(u, .62) ** 1.05
NEEDLE = lambda u: np.minimum(1, np.minimum(np.clip(u, 0, 1) * 9 + .35, np.clip(1 - u, 0, 1) * 5))
class Tile:
    def __init__(s, w=T, h=T, wrap=False, bg=None):
        s.w, s.h, s.wrap = w, h, wrap; s.c = np.zeros((h, w, 3), np.float32); s.a = np.zeros((h, w), np.float32)
        if bg is not None: s.c[:] = bg; s.a[:] = 1
    def leaf(s, x, y, ang, L, W, f, col, fold=.12, vein=.10, gloss=.10, tooth=0., shade=.55, curl=0.):
        """one leaf from (x, y) in direction ang; col is sRGB 0..1 (r, g, b)"""
        if s.wrap:
            for dx in ((0, s.w) if x < L * 1.2 else (0, -s.w) if x > s.w - L * 1.2 else (0,)): s._leaf(x + dx, y, ang, L, W, f, col, fold, vein, gloss, tooth, shade, curl)
        else: s._leaf(x, y, ang, L, W, f, col, fold, vein, gloss, tooth, shade, curl)
    def _leaf(s, x, y, ang, L, W, f, col, fold, vein, gloss, tooth, shade, curl):
        ca, sa = math.cos(ang), math.sin(ang); ex, ey = x + ca * L, y + sa * L; m = W + 14; x0, x1, y0, y1 = int(max(0, min(x, ex) - m)), int(min(s.w, max(x, ex) + m)), int(max(0, min(y, ey) - m)), int(min(s.h, max(y, ey) + m))
        if x1 - x0 < 2 or y1 - y0 < 2: return
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        def cover(ox, oy, soft):
            p, q = X - x - ox, Y - y - oy; u = (p * ca + q * sa) / L; d = -p * sa + q * ca; d = d - curl * W * (u * u); hw = W / 2 * f(u) * (1 + tooth * (np.abs(((u * 11) % 1) - .5) * 2 - .5)); in_u = np.minimum(u, 1 - u) * L; return np.clip(np.minimum(hw - np.abs(d), in_u + 1.) / soft + .5, 0, 1), u, d / np.maximum(hw, 1e-3)
        if shade > 0: k, _, _ = cover(3 + W * .05, 5 + W * .10, 6 + W * .16); s.c[y0:y1, x0:x1] *= 1 - shade * k[..., None]
        k, u, v = cover(0, 0, 1.6); lum = 1 + np.where(v > 0, fold, -fold) * np.minimum(1, np.abs(v) * 6)
        if vein > 0: lum += vein * 2.2 * np.exp(-(v * W * .5 / 1.7) ** 2) * (1 - .5 * u) + vein * (np.maximum(0, np.cos((u * 7.5 - np.abs(v) * .9) * 2 * math.pi)) ** 5 - .16) * (W > 26)
        lum += gloss * np.exp(-((v - .35) / .28) ** 2) * np.sin(math.pi * np.clip(u, 0, 1)) + .16 * (u - .5) - .10 * np.abs(v) ** 4; c = np.array(col, np.float32) * lum[..., None]; c += (gloss * .35 * np.exp(-((v - .35) / .25) ** 2) * np.sin(math.pi * np.clip(u, 0, 1)))[..., None]
        k3 = k[..., None]; s.c[y0:y1, x0:x1] = s.c[y0:y1, x0:x1] * (1 - k3) + np.clip(c, 0, 1) * k3; s.a[y0:y1, x0:x1] = np.maximum(s.a[y0:y1, x0:x1], k)
    def stem(s, pts, w0, w1, col):
        n = len(pts) - 1
        for i in range(n): a, b = pts[i], pts[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]); s.leaf(a[0], a[1], math.atan2(b[1] - a[1], b[0] - a[0]), L + 3, w0 + (w1 - w0) * i / n, lambda u: np.ones_like(u), col, .12, 0, .0, 0, .3)
def mixc(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))
def path(r, x, y, ang, L, n, wob, lift=0.):
    p = [(x, y, ang)]
    for _ in range(n): up = math.remainder(-math.pi / 2 - ang, 2 * math.pi); ang += r.normal(0, wob) + lift * up; x += math.cos(ang) * L / n; y += math.sin(ang) * L / n; p.append((x, y, ang))
    return p
def inside(x, y, m=26): return m < x < T - m and m < y < T
def twiggy(r, shoots, leaf, step, stemcol, w=7.):
    """shoots: (start on the main stem 0..1, angle from it, length); leaf(tile, x, y, ang, side, t) draws one leaf; the stems first, then leaves from the back shoots to the front ones and from the foot to the tip"""
    t = Tile(); main = path(r, T / 2, T - 1, -math.pi / 2, T * .60, 12, .05, .1); ways = []
    for at, da, L in shoots: q = main[min(12, int(at * 12))]; ways.append(path(r, q[0], q[1], -math.pi / 2 + da, L * T, 10, .06, .05))
    t.stem(main, w * 1.5, w * .8, stemcol); [t.stem(p, w, w * .5, stemcol) for p in ways]
    for p in ways + [main]:
        d = np.cumsum([0] + [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:])]); L = d[-1]; k = 0; s = L * .10
        while s < L: i = min(len(p) - 2, int(np.searchsorted(d, s) - 1)); f = (s - d[i]) / (d[i + 1] - d[i]); x, y, a = p[i][0] + (p[i + 1][0] - p[i][0]) * f, p[i][1] + (p[i + 1][1] - p[i][1]) * f, p[i + 1][2]; leaf(t, x, y, a, 1 if k & 1 else -1, s / L); k += 1; s += step * r.uniform(.75, 1.25)
        leaf(t, p[-1][0], p[-1][1], p[-1][2], 0, 1.)
    return t
def box(seed):
    r = np.random.default_rng(seed)
    def leaf(t, x, y, a, side, u):
        for sd in ((-1, 1) if side else (0,)):
            L = r.uniform(74, 104) * (1.05 - .30 * u); an = a + sd * r.uniform(.55, 1.15) + r.normal(0, .12); ex, ey = x + math.cos(an) * L, y + math.sin(an) * L
            if inside(ex, ey, 14): t.leaf(x, y, an, L, L * r.uniform(.50, .62), OVAL, mixc((.27, .37, .14), (.52, .60, .22), np.clip(u * .75 + r.uniform(-.25, .3), 0, 1)), .10, .05, .16)
    return twiggy(r, [(.05, -1.25, .34), (.1, 1.2, .36), (.25, -.95, .42), (.35, .95, .42), (.5, -.65, .42), (.6, .6, .40), (.8, -.35, .34), (.85, .35, .32)], leaf, 44, (.36, .33, .20))
def laurel(seed):
    r = np.random.default_rng(seed)
    def leaf(t, x, y, a, side, u):
        L = r.uniform(230, 290) * (1.05 - .38 * u); an = a + side * r.uniform(.60, 1.05) + r.normal(0, .12); ex, ey = x + math.cos(an) * L, y + math.sin(an) * L
        if inside(ex, ey, 12): t.leaf(x, y, an, L, L * r.uniform(.36, .44), ELLIPTIC, mixc((.22, .33, .14), (.44, .55, .22), np.clip(u * .7 + r.uniform(-.2, .3), 0, 1)), .12, .035, .12, .05, curl=r.normal(0, .10))
    return twiggy(r, [(.05, -1.0, .40), (.15, 1.0, .40), (.45, -.70, .42), (.6, .68, .40)], leaf, 74, (.30, .34, .17), 10)
def rhodo(seed):
    r = np.random.default_rng(seed); t = Tile(); t.stem(path(r, T / 2, T - 1, -math.pi / 2, T * .55, 8, .03), 20, 13, (.34, .30, .20))
    for cx, cy, k, sc in ((T * .5, T * .74, 7, .92), (T * .5, T * .44, 10, 1.)):
        for j in sorted(range(k), key=lambda j: -math.sin(-math.pi / 2 + (j + .5 - k / 2) * 5.4 / k) * -1):
            a = -math.pi / 2 + (j + .5 - k / 2) * 5.4 / k + r.normal(0, .10); L = r.uniform(330, 400) * sc * (1 - .20 * max(0, math.sin(a))); ex = cx + math.cos(a) * L
            if not 14 < ex < T - 14: L *= (T / 2 - 16) / abs(ex - T / 2)
            t.leaf(cx, cy, a, L, L * r.uniform(.27, .33), ELLIPTIC, mixc((.23, .34, .16), (.42, .53, .24), np.clip(r.uniform(0, .9) + .3 * (sc - .92) * 10 * .3, 0, 1)), .13, .035, .10, 0, .6, r.normal(0, .14))
    for j in range(5): t.leaf(T * .5, T * .44, -math.pi / 2 + (j - 2) * .5, 62, 26, OVAL, (.55, .58, .30), .1, 0, .1)
    return t
def shoot(t, r, x, y, a, reach, R, young, lean=.55):
    """the end of a yew shoot seen half from the front: needles all round it, the old ones long and dark, the young ones at the tip short, upright and yellow-green"""
    n = int(r.integers(44, 56)); tx, ty = x + math.cos(a) * reach, y + math.sin(a) * reach; t.stem([(x, y, a), (tx, ty, a)], 13, 8, mixc((.34, .30, .16), (.46, .50, .22), young))
    for k in range(n):
        u = k / n; q = r.uniform(0, 2 * math.pi) if k % 3 else a + r.choice([-1, 1]) * r.uniform(.5, 1.3); px, py = x + (tx - x) * u ** .8, y + (ty - y) * u ** .8; front = math.cos(q - a); L = R * (1.08 - .50 * u) * (lean + (1 - lean) * (.5 + .5 * front)) * r.uniform(.80, 1.12)
        b = np.clip(young * (.10 + 1.0 * u ** 1.6) + r.uniform(-.10, .20), 0, 1); c = mixc(mixc((.17, .27, .10), (.36, .47, .17), min(1, b * 2)), (.66, .73, .29), max(0, b * 2 - 1)); s = .62 + .38 * u + r.normal(0, .06); t.leaf(px, py, q + r.normal(0, .08), L, r.uniform(12, 15.5), NEEDLE, tuple(e * s for e in c), .13, .06, .30 * r.random(), 0, .62, r.normal(0, .5))
def yew(seed, dense):
    """dense: a head of sheared shoots with dark gaps between them; else one open spray"""
    r = np.random.default_rng(seed); t = Tile(); P = []
    for k in range(600):
        if dense: a, d = r.uniform(0, 2 * math.pi), math.sqrt(r.random()); x, y = T * (.5 + .37 * d * math.cos(a)), T * (.50 + .37 * d * math.sin(a))
        else: y = r.uniform(.14, .86); x = T * (.5 + r.uniform(-1, 1) * .36 * math.sin(math.pi * min(1, (1.03 - y) * 1.05)) ** .7); y *= T
        if all(math.hypot(x - p, y - q) > T * (.128 if dense else .145) for p, q in P): P.append((x, y))
    P.sort(key=lambda p: -p[1] + r.normal(0, 90)); hub = (T * .5, T * 1.0)
    for x, y in P: t.stem([(hub[0] + (x - hub[0]) * f, hub[1] + (y - hub[1]) * f ** .8, 0) for f in np.linspace(.30, 1, 6)], 9, 7, (.20, .20, .11))
    for x, y in P: a = math.atan2(y - hub[1] - T * .25, x - hub[0]) + r.normal(0, .25); shoot(t, r, x, y, a, T * r.uniform(.035, .085) * (1 if dense else 1.5), T * r.uniform(.128, .162), r.uniform(.25, 1.), .72 if dense else .5)
    return t
def juniper(seed):
    r = np.random.default_rng(seed); t = Tile(); main = path(r, T / 2, T - 1, -math.pi / 2, T * .93, 22, .05, .05); t.stem(main, 13, 6, (.38, .36, .26))
    def feather(x, y, a, L, k):
        p = path(r, x, y, a, L, 8, .07, .04); col = mixc((.26, .36, .24), (.47, .55, .36), r.uniform(0, .8)); t.stem(p, 13 if k else 15, 8, col); n = int(L / 15)
        for j in range(1, n):
            f = j / n * 8; i = min(7, int(f)); q = p[i + 1]; sd = 1 if j & 1 else -1; l2 = L * .40 * (1 - j / n) + 22
            if k == 0 and l2 > 46: feather(q[0], q[1], q[2] + sd * r.uniform(.5, .75), l2, 1)
            else: t.leaf(q[0], q[1], q[2] + sd * r.uniform(.45, .8), min(l2, 44), 11, NEEDLE, mixc(col, (.50, .58, .40), r.uniform(0, .5)), .1, 0, .08, 0, .35)
    for i in range(1, 22): sd = 1 if i & 1 else -1; q = main[i]; feather(q[0], q[1], q[2] + sd * r.uniform(.6, .95), T * .40 * (1 - (i / 23) ** 1.3) + 40, 0)
    return t
def sparse(seed):
    r = np.random.default_rng(seed)
    def leaf(t, x, y, a, side, u):
        if r.random() < .22: return
        L = r.uniform(66, 120); an = a + side * r.uniform(.5, 1.3) + r.normal(0, .3); b = r.uniform(.60, 1.); ex, ey = x + math.cos(an) * L, y + math.sin(an) * L
        if inside(ex, ey, 14): t.leaf(x, y, an, L, L * r.uniform(.42, .60), ELLIPTIC, (.96 * b, (.89 + r.uniform(-.08, .07)) * b, (.81 + r.uniform(-.13, .08)) * b), .13, .06, .05, 0, .45, r.normal(0, .15))
    return twiggy(r, [(.05, -1.0, .45), (.15, .95, .48), (.35, -.70, .52), (.45, .72, .50), (.65, -.45, .45), (.75, .42, .42), (.9, -.2, .3)], leaf, 58, (.52, .42, .32), 6)
def hydrangea(seed):
    r = np.random.default_rng(seed); t = Tile(); t.stem(path(r, T / 2, T - 1, -math.pi / 2, T * .55, 8, .03), 15, 11, (.55, .44, .32)); t.leaf(T * .5, T * .84, -.6, 230, 74, ELLIPTIC, (.46, .33, .22), .2, .14, 0, 0, .5, .4); t.leaf(T * .5, T * .88, -2.5, 210, 66, ELLIPTIC, (.40, .29, .20), .2, .14, 0, 0, .5, -.4)
    q = []
    for _ in range(330):
        a, d = r.uniform(0, 2 * math.pi), math.sqrt(r.uniform(0, 1)); q.append((d, T * .5 + math.cos(a) * d * T * .36, T * .33 + math.sin(a) * d * T * .27, math.sin(a) * d))
    for d, x, y, v in sorted(q, key=lambda e: -e[0]):
        lit = np.clip(.78 - .42 * v - .25 * d + r.normal(0, .10), .3, 1.05); c = tuple(e * lit for e in mixc((.76, .66, .54), (.62, .52, .44), r.uniform(0, 1))); a0 = r.uniform(0, 6)
        for j in range(4): t.leaf(x, y, a0 + j * 1.571 + r.normal(0, .12), 40, 34, OVAL, c, .12, .07, 0, 0, .30)
    return t
def plume(seed):
    r = np.random.default_rng(seed); t = Tile()
    for s, (lean, L) in enumerate(((-.16, .80), (.13, .88), (.0, .95))):
        p = path(r, T / 2 + (s - 1) * 14, T - 1, -math.pi / 2 + lean, T * L, 40, .012, -.004); t.stem(p, 8, 4, (.72, .60, .42))
        for i in range(18, 41):
            u = (i - 18) / 22; w = math.sin(math.pi * min(1, u * .9 + .08)) ** .7
            for _ in range(12): sd = r.choice([-1, 1]); q = p[i]; b = r.uniform(.62, 1.); t.leaf(q[0] + r.normal(0, 4), q[1] + r.normal(0, 9), q[2] + sd * r.uniform(.12, .55), r.uniform(60, 130) * w, 6.5, NEEDLE, (.88 * b, .79 * b, .65 * b), .05, 0, 0, 0, .22)
    return t
def strap(t):
    """one blade the height of the picture at its left edge, for strap leaves and grass that are modelled as strips"""
    v = (np.arange(0, 100) - 49.5) / 50; y = np.linspace(1, 0, T)[:, None]; lum = 1 - .16 * np.abs(v) ** 3 + .10 * np.exp(-(v / .10) ** 2) + .05 * np.cos(v * 40) + .06 * np.sign(v); lum = lum[None] * (.90 + .12 * y); t.c[:, :100] = np.clip(lum[..., None] * np.array([.70, .75, .53], np.float32), 0, 1); t.a[:, :100] = 1; return t
def pachysandra(seed):
    r = np.random.default_rng(seed); t = Tile(); cx, cy = T * .5, T * .5
    for ring, (k, L0) in enumerate(((8, 440), (7, 340), (5, 200))):
        for j in range(k): a = j * 2 * math.pi / k + ring * .4 + r.normal(0, .12); L = L0 * r.uniform(.85, 1.08); t.leaf(cx + math.cos(a) * 20, cy + math.sin(a) * 20, a, L, L * r.uniform(.40, .48), LANCE if ring < 0 else ELLIPTIC, mixc((.30, .42, .13), (.62, .72, .28), np.clip(ring * .32 + r.uniform(-.1, .35), 0, 1)), .12, .10, .12, .16 * (ring < 2), .6, r.normal(0, .12))
    return t
def longleaf(seed):
    r = np.random.default_rng(seed)
    def leaf(t, x, y, a, side, u):
        L = r.uniform(190, 270) * (1.05 - .3 * u); an = a + side * r.uniform(.55, 1.0) + r.normal(0, .15); b = r.uniform(.55, 1.); ex, ey = x + math.cos(an) * L, y + math.sin(an) * L
        if inside(ex, ey, 12): t.leaf(x, y, an, L, L * r.uniform(.24, .32), LANCE, (.93 * b, .88 * b, .77 * b), .16, .10, .12, 0, .5, r.normal(0, .25))
    return twiggy(r, [(.05, -.95, .46), (.15, .95, .46), (.40, -.62, .48), (.55, .60, .44), (.8, -.3, .3)], leaf, 62, (.60, .48, .38), 8)
def mass(seed):
    r = np.random.default_rng(seed); o = []
    for needles in (0, 1):
        t = Tile(2 * T, T, True, (.055, .075, .035) if not needles else (.05, .065, .035))
        for k in range(1500 if not needles else 900):
            x, y, d = r.uniform(0, 2 * T), r.uniform(-30, T + 30), k / (1500 if not needles else 900); dark = .34 + .66 * d ** 1.4
            if not needles: L = r.uniform(80, 120); t.leaf(x, y, r.uniform(0, 6.28), L, L * .56, OVAL, tuple(e * dark for e in mixc((.24, .34, .13), (.46, .54, .20), r.uniform(0, .8))), .12, .06, .12)
            else:
                a, L = r.uniform(0, 6.28), 118
                for j in range(16): u = j / 16; t.leaf(x, y, a + j * 2.4, L * (1.05 - .5 * u), 17, NEEDLE, tuple(e * dark * (.6 + .4 * u) for e in mixc((.18, .28, .11), (.44, .52, .20), r.uniform(0, .5) + .5 * u)), .12, .05, .12, 0, .5)
        o.append(t)
    return o
def fill(c, a):
    """carry the leaf colour into the empty part of the picture, so that its small mip levels stay green to the edge"""
    lv = [(c * a[..., None], a)]
    while lv[-1][1].shape[0] > 1: p, q = lv[-1]; h, w = q.shape; lv.append((p.reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3)), q.reshape(h // 2, 2, w // 2, 2).mean((1, 3))))
    f = lv[-1][0] / max(1e-4, float(lv[-1][1].mean()))
    for p, q in lv[-2::-1]: f = f.repeat(2, 0).repeat(2, 1); k = np.minimum(1, q * 4)[..., None]; f = f * (1 - k) + p / np.maximum(q, 1e-4)[..., None] * k
    return f
def half(i): h, w = i.shape[:2]; return i.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))
def tile(t): a = t.a; m = np.maximum(half(a)[..., 0], 1e-4); return half(t.c * a[..., None]) / m[..., None], half(a)[..., 0]
def soften(c): return np.clip((c * .86 + c.mean(-1, keepdims=True) * .14) * np.array([1.12, 1.06, 1.52], np.float32), 0, 1)          # real leaves are duller than a pure green: fitted to the beds of the film
def save(name, tiles, green=(0, 1, 2, 3)):
    q = [(soften(c), a) if k in green else (c, a) for k, (c, a) in enumerate(tile(t) for t in tiles)]
    if len(q) == 4: c = np.vstack([np.hstack([fill(*q[0]), fill(*q[1])]), np.hstack([fill(*q[2]), fill(*q[3])])]); a = np.vstack([np.hstack([q[0][1], q[1][1]]), np.hstack([q[2][1], q[3][1]])])
    else: c = np.vstack([q[0][0], q[1][0]]); a = np.vstack([q[0][1], q[1][1]])
    cv2.imwrite(f"{OUT}/{name}.png", (np.clip(np.concatenate([c[..., ::-1], a[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8)); print(name, "covered", [round(float(e[1].mean()), 2) for e in q])
if __name__ == "__main__":
    save("leaf10_broad", [box(3), box(8), laurel(4), rhodo(6)]); save("leaf11_fine", [yew(2, 0), yew(7, 1), juniper(5), sparse(9)], (0, 1, 2)); save("leaf12_dry", [hydrangea(3), strap(plume(4)), pachysandra(5), longleaf(6)], (2,)); save("leaf13_mass", mass(11))
