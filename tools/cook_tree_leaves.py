"""Leafy sprays of the campus trees for summer, modelled leaf by leaf in metres with the twig modeller of cook_shrub_twigs.py and drawn for the leaf cards of src/trees.cpp.

    python3 tools/cook_tree_leaves.py [tile ...]        # no name: all

Four tiles to a picture, each grown from the middle of its lower edge: colour with alpha in leaf0_plane, leaf1_elm, leaf2_locust, leaf10_bough; normal and roughness in leaf23 to leaf26.
Sizes, shapes and colours are written down here after the leaves seen in the films (kid 72, 288, 700, 1406, 2334); nothing is copied from a picture."""
import math, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cook_shrub_twigs as s
from cook_shrub_twigs import Twig, V, Z, unit, mix, around, turn, OVAL, OBOVATE, ELLIPTIC, OUT, PX, KEEP
LOBE = lambda u: np.sin(math.pi * np.clip(u, 0, 1) ** .62) ** .85 * (1 + .16 * np.sin(u * 2 * math.pi * 2.5 - .6))      # one lobe of a plane leaf, with coarse teeth
POINTED = lambda u: np.sin(math.pi * u ** .74) ** .92 * (1 - .35 * np.clip(u * 4 - 3, 0, 1))                             # elm, zelkova: broad below the middle, drawn out to a tip
OAK = lambda u: np.sin(math.pi * u ** .85) ** .6 * (.34 + .66 * np.abs(np.cos(3.4 * math.pi * u)) ** 1.6)                # pin oak: three pairs of narrow lobes with round bays
FAN = lambda u: np.where(u < .80, .06 + .94 * (u / .80) ** 1.15, np.sqrt(np.clip(1 - ((u - .80) / .20) ** 2, 0, 1)))
def inside(t, p, L): return abs(p[0]) < t.size * .485 - L * .25 and p[1] < t.size * .985 - L * .4 and p[1] > L * .25
def tone(r, dark, light, k): return mix(mix(dark, light, r.random() * .7 + .3 * k), (.44, .52, .20), max(0., k - .55) * r.uniform(.2, .9))      # k: 0 old leaf .. 1 the soft leaves at the tip
def palmate(t, p, d, up, L, col, rough):
    r = t.r; d = unit(d); n = unit(up - d * float(np.dot(up, d))); sag = r.uniform(.15, .55)
    for a, q, w in ((0, 1., .56), (.86, .83, .50), (-.86, .83, .50), (1.85, .52, .40), (-1.85, .52, .40)):
        e = turn(d, n, a + r.normal(0, .05)); t.leaf(p, unit(e - n * .10 * sag), n + V(*r.normal(0, .06, 3)), L * q * r.uniform(.94, 1.05), L * w, LOBE, col, None, r.uniform(.05, .18), sag * r.uniform(.6, 1.3), .10, r.normal(0, .15), .34, 6 if a == 0 else 4, rough=rough, blot=.03, nu=12, wide=(-1, -.55, -.12, 0, .12, .55, 1))
def ways(t, L0, n, reach, spread, order=2, wob=.05, deep=.12, side=.55, up=.05):
    """a main shoot and side shoots to the given order, lying in layers: (points, order)"""
    r = t.r; out = [(t.way(V(r.normal(0, .01) * L0, -.02 * L0, 0), V(r.normal(0, .08), 1, 0), L0, 14, wob), 0)]
    def branch(w, k, m, R, z0):
        S = r.choice([-1, 1])
        for j in range(m):
            u = (j + .6 * r.random() + .25) / m; i = min(len(w) - 2, int(u * (len(w) - 1))); d = unit(w[i + 1] - w[i]); S = -S; a = S * spread * r.uniform(.75, 1.25); e = V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), 0)
            l = R * r.uniform(.75, 1.15) * (1.05 - .5 * u ** 2); z = z0 + r.normal(0, deep); q = t.way(w[i], unit(e + V(0, 0, z / max(.05, l))), l, 9, wob * 1.2, up); out.append((q, k))
            if k < order: branch(q, k + 1, max(1, int(m * side)), R * .52, z)
    branch(out[0][0], 1, n, reach, 0); return out
def woods(t, W, r0, col=(.33, .28, .20)):
    for w, k in W: t.stem(w, r0 * .58 ** k, r0 * .58 ** k * .5, col)
def plane(seed, size=.80, scale=1., n=6, step=.047, order=1, reach=.33, deep=.07):
    t = Twig(size, seed); r = t.r; W = ways(t, size * .80, n, reach, .85, order, .05, deep); woods(t, W, .0042 * size / .8)
    for w, o in W:
        S = 1
        for p, d, u in t.along(w, step, .12 if o else .05, 1.):
            S = -S; L = scale * r.uniform(.105, .165) * (1.06 - .38 * u); a = S * r.uniform(.5, 1.25) * (1 - .4 * u); e = unit(V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), r.normal(.15, .25))); q = p + e * L * r.uniform(.25, .45) + V(0, 0, r.uniform(0, .05))
            if not inside(t, q + e * L * .5, L): continue
            t.stem([p, mix(p, q, .5) + V(0, 0, .004), q], .0011, .0009, (.40, .46, .20), 4); palmate(t, q, unit(e + V(*r.normal(0, .25, 3))), Z + V(*r.normal(0, .42, 3)), L, tone(r, (.185, .285, .115), (.270, .385, .145), u), .42)
    return t
def simple(seed, size, L0, wide, f, n, reach, step, cols, order=1, spiral=False, curl=.4, fold=.22, rough=.36, deep=.05, tilt=.30, veins=9, spread=.80, side=.55, start=.06, vein=.24):
    """leaves along both sides of the shoots (or all round them)"""
    t = Twig(size, seed); r = t.r; W = ways(t, size * .84, n, reach, spread, order, .05, deep, side); woods(t, W, .0030 * size / .56)
    for w, o in W:
        k = 0
        for p, d, u in t.along(w, step, start, 1.):
            k += 1; S = 1 if k & 1 else -1; L = r.uniform(*L0) * (1.05 - .35 * u * u); a = S * r.uniform(.65, 1.15) * (1 - .35 * u)
            e = around(d, k * 2.4 + r.normal(0, .3)) + d * .8 + Z * .2 if spiral else V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), r.normal(.05, .18)); e = unit(e)
            if not inside(t, p + e * L * .6, L): continue
            t.leaf(p + e * L * .07, e, Z + V(*r.normal(0, tilt, 3)), L, L * r.uniform(*wide), f, tone(r, *cols, u), None, r.normal(fold, .1), r.normal(curl, .22), .1, r.normal(0, .3), vein, veins, rough=rough, blot=.04, nu=10 if f is not OAK else 22, wide=(-1, -.6, -.12, 0, .12, .6, 1))
    return t
def locust(seed, size=.60):
    t = Twig(size, seed); r = t.r; W = ways(t, size * .80, 6, .24, .8, 1, .06, .06); woods(t, W, .0034)
    for w, o in W:
        S = 1
        for p, d, u in t.along(w, .036, .1, 1.):
            S = -S; a = S * r.uniform(.6, 1.2) * (1 - .4 * u); L = r.uniform(.12, .175) * (1.05 - .3 * u); e = unit(V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), r.normal(.1, .3))); q = t.way(p, e, L, 8, .05, -.06)
            if not inside(t, q[-1], .02): continue
            t.stem(q, .0007, .0005, (.38, .44, .20), 4); up = unit(Z + V(*r.normal(0, .35, 3))); col = tone(r, (.205, .315, .115), (.300, .420, .150), u)
            for g, h, v in t.along(q, .0135, .12, 1.):
                b = unit(np.cross(h, up)); l = r.uniform(.024, .031) * (1 - .35 * v)
                for m in (-1, 1): t.leaf(g, unit(b * m + h * .28 + V(*r.normal(0, .08, 3))), up + V(*r.normal(0, .25, 3)), l, l * .40, OVAL, col * r.uniform(.9, 1.1), None, .12, .15, 0, 0, .15, 0, rough=.40, nu=5, wide=(-1, -.5, 0, .5, 1))
    return t
def ginkgo(seed, size=.50):
    t = Twig(size, seed); r = t.r; W = ways(t, size * .86, 5, .22, .75, 1, .03, .04); woods(t, W, .0040, (.40, .36, .28))
    for w, o in W:
        for p, d, u in t.along(w, .034, .05, 1.):
            for j in range(5): e = unit(around(d, j * 1.257 + r.normal(0, .3)) * V(1, 1, .5) + Z * .25 + d * .3); l = r.uniform(.042, .060); q = p + e * r.uniform(.03, .05); t.stem([p, q], .0007, .0006, (.45, .52, .24), 4) if inside(t, q + e * l, l) else None; t.leaf(q, e, Z + V(*r.normal(0, .4, 3)), l, l * 1.35, FAN, tone(r, (.225, .330, .120), (.315, .430, .150), u), None, .05, .2, .15, 0, .05, 14, rough=.45, nu=12) if inside(t, q + e * l, l) else None
    return t
GREEN, ELM, SHINY, DEEP = ((.180, .285, .110), (.265, .385, .140)), ((.165, .270, .100), (.250, .375, .130)), ((.165, .275, .110), (.235, .350, .130)), ((.150, .250, .100), (.215, .320, .115))
TILES = {"plane_a": lambda: plane(8), "plane_b": lambda: plane(21), "plane_c": lambda: plane(34, n=5, reach=.37), "plane_d": lambda: plane(47, n=7, step=.052),
    "elm_a": lambda: simple(3, .56, (.060, .092), (.46, .56), POINTED, 11, .22, .0215, ELM, curl=.55, veins=12), "elm_b": lambda: simple(15, .56, (.066, .100), (.42, .52), POINTED, 10, .23, .0235, ELM, curl=.75, tilt=.42, veins=12),
    "broad": lambda: simple(27, .54, (.050, .076), (.66, .80), OVAL, 11, .21, .0195, SHINY, spiral=True, curl=.25, rough=.28, veins=7), "oak": lambda: simple(39, .62, (.095, .135), (.70, .86), OAK, 9, .24, .024, SHINY, curl=.3, rough=.32, veins=7),
    "locust_a": lambda: locust(5), "locust_b": lambda: locust(17), "magnolia": lambda: simple(29, .60, (.105, .150), (.48, .58), OBOVATE, 7, .27, .026, DEEP, spiral=True, curl=.2, rough=.27, veins=10), "ginkgo": lambda: ginkgo(41),
    "bough_pl_a": lambda: plane(6, 1.5, 1.12, 11, .066, 2, .60, .15), "bough_pl_b": lambda: plane(19, 1.5, 1.12, 12, .066, 2, .58, .17), "bough_a": lambda: simple(9, 1.3, (.075, .110), (.54, .66), POINTED, 13, .50, .029, GREEN, 2, curl=.4, deep=.12, tilt=.45, side=.42), "bough_b": lambda: simple(22, 1.3, (.075, .110), (.54, .66), POINTED, 12, .52, .029, GREEN, 2, curl=.4, deep=.14, tilt=.5, side=.45)}
SETS = {"leaf0_plane": ("leaf23_plane_n", ("plane_a", "plane_b", "plane_c", "plane_d")), "leaf1_elm": ("leaf24_elm_n", ("elm_a", "elm_b", "broad", "oak")), "leaf2_locust": ("leaf25_locust_n", ("locust_a", "locust_b", "magnolia", "ginkgo")), "leaf10_bough": ("leaf26_bough_n", ("bough_pl_a", "bough_pl_b", "bough_a", "bough_b"))}
WARM = (1.27, 1.09, 1.60)      # against the leaves of the film the colours above came out too pure a green
if __name__ == "__main__":
    for name, (other, tiles) in SETS.items():
        todo = [t for t in tiles if not sys.argv[1:] or t in sys.argv[1:]]
        if not todo: continue
        C, N = (cv2.imread(f"{OUT}/{f}.png", cv2.IMREAD_UNCHANGED) if len(todo) < 4 else None for f in (name, other)); C = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if C is None else C; N = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if N is None else N
        for t in todo:
            tw = TILES[t](); c, n, a = s.smaller(*s.draw(tw, .8)); i = tiles.index(t); y, x = (i >> 1) * KEEP, (i & 1) * KEEP
            put = lambda P, q, b: P.__setitem__((slice(y, y + KEEP), slice(x, x + KEEP)), (np.clip(np.dstack([q[..., ::-1], b]), 0, 1) * 255 + .5).astype(np.uint8)); c = np.clip(c * WARM, 0, 1); put(C, s.spread(c, a), a); put(N, n, np.ones_like(a))
            m = (c * a[..., None]).sum((0, 1)) / a.sum(); print(f"{name} {t}: {len(tw.g)} pieces, covered {a.mean():.3f}, colour {m.round(3)}", flush=True)
        cv2.imwrite(f"{OUT}/{name}.png", C); cv2.imwrite(f"{OUT}/{other}.png", N)
