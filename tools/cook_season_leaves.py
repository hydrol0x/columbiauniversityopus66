"""Blossom and unfolding leaves of the campus trees, and a number for every leaf, for the seasons of src/seasons.cpp.

    python3 tools/cook_season_leaves.py [ids] [bloom] [spring] [far]        # nothing named: all

ids     writes into the alpha of leaf23 to leaf26 (normal and roughness of the summer sprays) a random number per leaf, 0 for the wood: by it single leaves turn and fall. Colours and normals stay as they are.
bloom   leaf27: double cherry, single blossom (crab-apple, plum, Yoshino, redbud), white umbels (pear, hawthorn), magnolia; leaf30 their normals
spring  leaf28: small new leaves (lobed, simple, feathered) and the bracts of the dogwood; leaf31 their normals
far     leaf29: whole boughs of the same for the crowns further away; leaf32 their normals
Everything is modelled in metres with the twig modeller of cook_shrub_twigs.py; sizes and colours are written down here after what the trees of the campus look like in April; nothing is copied from a picture."""
import math, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cook_shrub_twigs as s, cook_tree_leaves as T
from cook_shrub_twigs import V, Z, unit, mix, around, turn, OVAL, OBOVATE, ELLIPTIC, OUT, PX, KEEP
class Twig(T.Twig):
    """a twig that remembers which leaf every piece belongs to"""
    def __init__(t, size, seed): super().__init__(size, seed); t.ids = []; t.q = np.random.default_rng(seed + 9000); t.own = 0.; t.held = None
    def grid(t, P, C, close=False): s.Twig.grid(t, P, C, close); t.ids.append(t.own)
    def leaf(t, *a, **k): t.own = t.held if t.held is not None else t.q.uniform(.07, 1); super().leaf(*a, **k); t.own = 0.
class Held:
    """all pieces drawn inside belong to one leaf or flower"""
    def __init__(h, t): h.t = t
    def __enter__(h): h.was = h.t.held; h.t.held = h.t.q.uniform(.07, 1) if h.was is None else h.was      # inside a cluster its flowers fall together
    def __exit__(h, *a): h.t.held = h.was
T.Twig = Twig; _palmate = T.palmate
def palmate(t, *a, **k):
    with Held(t): _palmate(t, *a, **k)
T.palmate = palmate
def numbers(t):
    """the number of the leaf at every point of the small picture; empty places take the nearest leaf's"""
    g = t.g; t.g = [(P, np.concatenate([C[..., :3], np.full(C.shape[:-1] + (1,), i)], -1), c) for (P, C, c), i in zip(g, t.ids)]; _, n, a = s.draw(t, 0.); t.g = g; f = PX // KEEP; o = f // 2; n, a = n[o::f, o::f, 2], a[o::f, o::f]
    _, lab = cv2.distanceTransformWithLabels((a < .5).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max() + 1); ok = a >= .5; at[lab[ok]] = n[ok]; return at[lab]
# ---- flowers ----------------------------------------------------------------------------------------------------------------
def pompon(t, p, d, R, n, light, deep):
    """a double flower: petals in three rings on a short dome"""
    r = t.r; d = unit(d)
    with Held(t):
        for k in range(n): u = (k + .5) / n; e = around(d, k * 2.39996 + r.normal(0, .15)); L = R * r.uniform(.85, 1.1) * (1.05 - .25 * u); c = mix(light, deep, np.clip(.75 * (1 - u) ** 2 + r.normal(.05, .14), 0, 1)); t.leaf(p + d * R * .12 * u, unit(e * (1.1 - .55 * u) + d * (.18 + .95 * u)), d + e * .3 + V(*r.normal(0, .15, 3)), L, L * r.uniform(.70, .88), OBOVATE, c, mix(c, deep, .35), r.normal(.10, .1), r.normal(-.35, .3), .2, r.normal(0, .3), -.05, 0, None, 0, .72, blot=.03, nu=7, wide=(-1, -.6, -.2, .2, .6, 1))
def flower(t, p, d, R, n, light, deep, heart, wide=.80, cup=-.25):
    """an open single flower with n petals and a tuft of stamens"""
    r = t.r; d = unit(d); a0 = r.uniform(0, 6.28)
    with Held(t):
        for k in range(n): e = around(d, a0 + k * 2 * math.pi / n + r.normal(0, .06)); L = R * r.uniform(.92, 1.06); t.leaf(p, unit(e + d * r.uniform(.12, .40)), d + V(*r.normal(0, .1, 3)), L, L * wide, OBOVATE, mix(light, deep, np.clip(r.normal(.25, .2), 0, 1)), mix(light, deep, .8), .06, cup + r.normal(0, .12), .15, 0, -.06, 0, None, 0, .70, blot=.03, nu=7, wide=(-1, -.6, -.2, .2, .6, 1))
        for k in range(4): e = unit(d + around(d, k * 1.57 + a0) * .45); t.leaf(p, e, Z, R * .36, R * .10, OVAL, heart, None, vein=0, rough=.8, nu=3, wide=(-1, 0, 1))
def small_leaf(t, p, e, L, col, w=.45):
    r = t.r; t.leaf(p, e, Z + V(*r.normal(0, .35, 3)), L, L * w * r.uniform(.9, 1.1), T.POINTED, col, None, r.normal(.35, .1), r.normal(.35, .25), .1, r.normal(0, .3), .2, 8, None, 0, .42, blot=.04, nu=8, wide=(-1, -.55, -.1, .1, .55, 1))
BRONZE, FRESH, WOOD = ((.40, .26, .14), (.52, .42, .18)), ((.36, .46, .14), (.52, .60, .22)), (.27, .21, .18)
def cherry(seed, size=.60, n=9, step=.088, R=.026, petals=17, order=1, reach=.25, leaves=.95, many=(4, 8), deep=.05):
    """Kwanzan: each bud gives one tight ball of flowers as large as a fist, hung under a tuft of bronze leaves; between the balls wood and air (photographs of 13 and 16 April 2026)"""
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .84, n, reach, .75, order, .06, deep); T.woods(t, W, .0040 * size / .6, WOOD); light, dark = V(.935, .680, .770), V(.78, .40, .53)
    for w, o in W:
        for p, d, u in t.along(w, step * (1 if o else 1.3), .16 if o else .10, 1.):
            q = unit(around(d, r.uniform(0, 6.28)) + d * .3); foot = p + (q * .026 + V(0, -.012, .010)) * (R / .026)
            with Held(t):
                for j in range(int(r.integers(*many))):
                    e = unit(V(*r.normal(0, 1, 3)) + V(0, -.15, .55)); c = foot + e * r.uniform(.016, .030) * (R / .026)
                    if not T.inside(t, c, R * 1.3): continue
                    t.stem([foot, mix(foot, c, .5) + V(0, .003, 0), c], .0008, .0007, (.45, .42, .20), 4); pompon(t, c, unit(e + Z * .8), R * r.uniform(.72, 1.1), petals, light, dark)
            if r.random() < leaves:      # the leaves come with the flowers, most of them above each ball and at the ends of the twigs
                for j in range(int(r.integers(2, 4 if u < .7 else 6))): L = r.uniform(.036, .070) * (R / .026) ** .6; e = unit(d * .7 + around(d, r.uniform(0, 6.28)) * .8 + V(0, .45, .25)); small_leaf(t, p, e, L, mix(*BRONZE, r.random()), .42) if T.inside(t, p + e * L, L * .5) else None
    return t
def single(seed, size=.58, n=10, step=.044, R=.017, order=1, reach=.22, leaves=.45, many=(4, 7), light=(.985, .900, .925), dark=(.90, .55, .68), heart=(.80, .74, .36), bud=.22, petals=5, green=FRESH, deep=.05, stalk=.024):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .84, n, reach, .80, order, .06, deep); T.woods(t, W, .0034 * size / .58, WOOD); light, dark, heart = V(*light), V(*dark), V(*heart)
    for w, o in W:
        for p, d, u in t.along(w, step, .08, 1.):
            q = unit(around(d, r.uniform(0, 6.28)) + d * .4 + Z * .4)
            with Held(t):
                for j in range(int(r.integers(*many))):
                    e = unit(q + V(*r.normal(0, .60, 3))); c = p + e * stalk * r.uniform(.7, 1.3)
                    if not T.inside(t, c, R * 1.2): continue
                    t.stem([p, c], .0007, .0006, (.44, .44, .20), 4)
                    if r.random() < bud: t.leaf(c, e, Z, R * .8, R * .7, OVAL, dark, dark, .5, .1, .4, 0, 0, 0, None, 0, .6, nu=5, wide=(-1, -.4, .4, 1))
                    else: flower(t, c, unit(e + Z * .7), R * r.uniform(.85, 1.1), petals, light, dark, heart)
            if r.random() < leaves * (.5 + u):
                for j in range(int(r.integers(1, 4))): L = r.uniform(.022, .042); e = unit(d * .8 + around(d, r.uniform(0, 6.28)) * .8 + Z * .2); small_leaf(t, p, e, L, mix(*green, r.random()), .50) if T.inside(t, p + e * L, L * .5) else None
    return t
def umbels(seed): return single(seed, .56, 9, .056, .0125, 1, .20, 1.3, (10, 17), (.985, .985, .965), (.93, .93, .88), (.62, .50, .40), .10, 5, FRESH, .05, .028)
def magnolia(seed, size=.60, n=7, order=1, reach=.27, R=.072, step=.12):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .80, n, reach, .70, order, .07, .05); T.woods(t, W, .0048 * size / .6, (.40, .35, .31))
    for w, o in W:
        for k, (p, d, u) in enumerate([(w[-1], unit(w[-1] - w[-2]), 1.)] + [q for q in t.along(w, step, .45, .85) if r.random() < .5]):
            d = unit(d * .5 + V(r.normal(0, .25), .8, .35)); L0 = R * r.uniform(.75, 1.1); open_ = r.uniform(.10, .75)
            if not T.inside(t, p + d * L0 * .7, L0 * .8): continue
            with Held(t):
                for j in range(9): e = around(d, j * 2.39996 + r.normal(0, .15)); f = open_ * (1.15 if j > 5 else .8); t.leaf(p + d * .004, unit(d + e * f), d * .4 - e, L0 * r.uniform(.9, 1.08), L0 * .46, OBOVATE, (.97, .90, .90), mix((.93, .66, .76), (.80, .42, .58), r.uniform(0, .8)), -.05, -.45 + r.normal(0, .15), -.35, 0, .05, 5, None, 0, .55, tip=None, blot=.03, nu=10, wide=(-1, -.6, -.2, .2, .6, 1))
            for j in range(2): e = around(d, r.uniform(0, 6)); t.leaf(p, d + e * .8, Z, .018, .009, OVAL, (.45, .38, .24), None, rough=.8, nu=4)
    return t
def dogwood(seed, size=.56, n=9, order=1, reach=.23, R=.034, step=.055):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .84, n, reach, .85, order, .05, .04); T.woods(t, W, .0032 * size / .56, (.34, .25, .22))
    for w, o in W:
        for p, d, u in t.along(w, step, .12, 1.):
            e = unit(Z * 1.0 + V(r.normal(0, .35), .35 + r.normal(0, .3), 0)); c = p + e * .02
            if not T.inside(t, c, R): continue
            t.stem([p, c], .0010, .0009, (.42, .44, .20), 4); flower(t, c, e, R * r.uniform(.8, 1.1), 4, V(.985, .975, .93), V(.95, .90, .84), V(.62, .66, .25), .92, -.15)
            for j in range(2): L = r.uniform(.030, .050); q = unit(around(d, j * math.pi + r.normal(0, .4)) + d * .5); small_leaf(t, p, q, L, mix(*FRESH, r.random()), .52) if T.inside(t, p + q * L, L * .5) else None
    return t
# ---- leaves just out of the bud --------------------------------------------------------------------------------------------
def lobed(seed, size=.80, n=8, step=.085, order=1, reach=.32, L0=(.030, .066), deep=.07):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .82, n, reach, .80, order, .06, deep); T.woods(t, W, .0042 * size / .8, (.36, .31, .22))
    for w, o in W:
        for p, d, u in t.along(w, step, .15, 1.):
            for j in range(int(r.integers(2, 4))):
                L = r.uniform(*L0) * (1.15 - .4 * u); e = unit(around(d, r.uniform(0, 6.28)) + d * .7 + V(0, .1, .3)); q = p + e * L * .6
                if not T.inside(t, q + e * L * .5, L): continue
                t.stem([p, q], .0009, .0007, (.45, .50, .22), 4); palmate(t, q, unit(e + V(*r.normal(0, .3, 3))), Z + V(*r.normal(0, .55, 3)), L, mix((.30, .40, .15), (.46, .54, .22), r.random()), .50)
    return t
def budding(seed, size=.56, n=10, step=.030, order=1, reach=.22, L0=(.016, .038), w=.46, deep=.05, many=(2, 5)):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .84, n, reach, .80, order, .06, deep); T.woods(t, W, .0032 * size / .56, (.33, .28, .22))
    for ww, o in W:
        for p, d, u in t.along(ww, step, .08, 1.):
            q = unit(around(d, r.uniform(0, 6.28)) + d * .5)
            for j in range(int(r.integers(*many))): L = r.uniform(*L0); e = unit(q + d * .3 + V(*r.normal(0, .55, 3)) + Z * .2); small_leaf(t, p, e, L, mix((.30, .40, .14), (.48, .56, .22), r.random()), w) if T.inside(t, p + e * L, L * .5) else None
    return t
def feathered(seed, size=.60):
    t = Twig(size, seed); r = t.r; W = T.ways(t, size * .82, 8, .24, .8, 1, .06, .06); T.woods(t, W, .0034, (.36, .31, .24))
    for w, o in W:
        for p, d, u in t.along(w, .038, .1, 1.):
            for j in range(3):
                e = unit(around(d, r.uniform(0, 6.28)) + d * .7 + Z * .2); L = r.uniform(.035, .075); q = t.way(p, e, L, 6, .05, .02)
                if not T.inside(t, q[-1], .012): continue
                t.stem(q, .0006, .0004, (.45, .50, .22), 4); up = unit(Z + V(*r.normal(0, .4, 3))); col = mix((.36, .46, .16), (.52, .60, .24), r.random())
                for g, h, v in t.along(q, .0085, .15, 1.):
                    b = unit(np.cross(h, up)); l = r.uniform(.010, .015) * (1 - .3 * v)
                    for m in (-1, 1): t.leaf(g, unit(b * m + h * .5), up, l, l * .42, OVAL, col, None, .25, .1, 0, 0, .1, 0, rough=.45, nu=4, wide=(-1, 0, 1))
    return t
TILES = {"cherry": lambda: cherry(3), "single": lambda: single(5), "umbels": lambda: umbels(7), "magnolia": lambda: magnolia(4),
    "lobed": lambda: lobed(12), "budding": lambda: budding(14), "feathered": lambda: feathered(16), "dogwood": lambda: dogwood(18),
    "far_cherry": lambda: cherry(21, 1.3, 11, .135, .030, 9, 2, .48, .80, (4, 7), .12), "far_single": lambda: single(23, 1.3, 11, .080, .020, 2, .48, .55, (5, 9), deep=.12, stalk=.034), "far_budding": lambda: budding(25, 1.3, 12, .046, 2, .50, (.024, .050), .50, .12, (2, 4)), "far_lobed": lambda: lobed(27, 1.5, 10, .105, 2, .58, (.036, .075), .14)}
SETS = {"bloom": ("leaf27_bloom", "leaf30_bloom_n", ("cherry", "single", "umbels", "magnolia")), "spring": ("leaf28_spring", "leaf31_spring_n", ("lobed", "budding", "feathered", "dogwood")), "far": ("leaf29_far", "leaf32_far_n", ("far_cherry", "far_single", "far_budding", "far_lobed"))}
def quarter(i): return slice((i >> 1) * KEEP, (i >> 1) * KEEP + KEEP), slice((i & 1) * KEEP, (i & 1) * KEEP + KEEP)
B8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    want = sys.argv[1:]
    if not want or "ids" in want:
        for name, (other, tiles) in T.SETS.items():
            f = f"{OUT}/{other}.png"; N = cv2.imread(f, cv2.IMREAD_UNCHANGED)
            for i, k in enumerate(tiles): N[quarter(i) + (3,)] = B8(numbers(T.TILES[k]())); print(other, k, flush=True)
            cv2.imwrite(f, N)
    for key, (name, other, tiles) in SETS.items():
        todo = [k for k in tiles if not want or key in want or k in want]
        if not todo: continue
        C, N = (cv2.imread(f"{OUT}/{f}.png", cv2.IMREAD_UNCHANGED) if len(todo) < 4 else None for f in (name, other)); C = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if C is None else C; N = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if N is None else N
        for k in todo:
            tw = TILES[k](); c, n, a = s.smaller(*s.draw(tw, .8 if key == "spring" or k in ("far_budding", "far_lobed") else .55)); w = quarter(tiles.index(k)); C[w] = np.dstack([B8(s.spread(c, a)[..., ::-1]), B8(a)]); N[w] = np.dstack([B8(n[..., ::-1]), B8(numbers(tw))])
            print(f"{name} {k}: {len(tw.g)} pieces, covered {a.mean():.3f}, colour {((c * a[..., None]).sum((0, 1)) / a.sum()).round(3)}", flush=True)
        cv2.imwrite(f"{OUT}/{name}.png", C); cv2.imwrite(f"{OUT}/{other}.png", N)
