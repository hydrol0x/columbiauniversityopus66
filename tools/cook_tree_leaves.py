"""Leafy sprays of the campus trees for summer, modelled leaf by leaf in metres with the twig modeller of cook_shrub_twigs.py and drawn for the leaf cards of src/trees.cpp.

    python3 tools/cook_tree_leaves.py [tile ...]        # no name: all

Four tiles to a picture, each grown from the middle of its lower edge: colour with alpha in leaf0_plane, leaf1_elm, leaf2_linden, leaf10_bough; normal and roughness in leaf23 to leaf26, whose alpha
holds a random number for every leaf, 0 for the wood (by it single leaves turn and fall). The leaves of the first twelve tiles also go one by one into assets/world/sprigs.bin: near the eye the very
same spray stands there leaf by leaf (src/sprigs.cpp), each a single picture of cook_near_leaves.py.
Sizes, shapes and colours are written down here after the leaves seen in the films (kid 72, 288, 700, 1011, 1406, 2334); nothing is copied from a picture."""
import math, os, struct, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cook_shrub_twigs as s
from cook_shrub_twigs import V, Z, unit, mix, around, turn, OVAL, OBOVATE, ELLIPTIC, OUT, PX, KEEP
from cook_near_leaves import CHERRY, LINDEN, OAK, POINTED, TOOTHED as LOBE, OAKLOBE, NLOBE, MLOBE
FAN = lambda u: np.where(u < .80, .06 + .94 * (u / .80) ** 1.15, np.sqrt(np.clip(1 - ((u - .80) / .20) ** 2, 0, 1)))
PICS = ["plane", "jmaple", "maple", "elm", "cherry", "broad", "oak", "linden", "pinnate", "magnolia", "ginkgo"]
class Twig(s.Twig):
    """writes down what it is made of: which piece belongs to which leaf, and the leaves and stems themselves"""
    def __init__(t, size, seed): super().__init__(size, seed); t.ids = []; t.q = np.random.default_rng(seed + 9000); t.now = -1; t.leaves = []; t.stems = []
    def grid(t, P, C, close=False): super().grid(P, C, close); t.ids.append(t.now)
    def one(t, pic, p, d, up, L, W, fold, curl, col):      # a new leaf: what is drawn from here on belongs to it
        t.now = len(t.leaves); t.leaves.append([PICS.index(pic), *p, *unit(d), *unit(up), L, W, fold, curl, max(.07, t.q.random()), *col])
    def wood(t, pts, r0, r1, col, thin=False): t.now = -1; t.stem(pts, r0, r1, col, 4 if thin else 6); t.stems.append((np.array(pts), r0, r1, col, thin))
def inside(t, p, L): return abs(p[0]) < t.size * .485 - L * .25 and p[1] < t.size * .985 - L * .4 and p[1] > L * .25
def tone(r, dark, light, k): return mix(mix(dark, light, r.random() * .7 + .3 * k), (.44, .52, .20), max(0., k - .55) * r.uniform(.2, .9))      # k: 0 old leaf .. 1 the soft leaves at the tip
PALM = {"plane": ((0, 1., .56), (.86, .83, .50), (-.86, .83, .50), (1.85, .52, .40), (-1.85, .52, .40)), "maple": ((0, 1., .51), (.80, .80, .41), (-.80, .80, .41), (1.75, .43, .30), (-1.75, .43, .30)), "jmaple": ((0, 1., .24), (.62, .90, .23), (-.62, .90, .23), (1.25, .69, .18), (-1.25, .69, .18), (2., .37, .11), (-2., .37, .11))}
def palmate(t, p, d, up, L, col, rough, kind="plane"):
    r = t.r; d = unit(d); n = unit(up - d * float(np.dot(up, d))); sag = r.uniform(.15, .55); t.one(kind, p, d, n, L, L * 1.41, .10, sag, col)
    for a, q, w in PALM[kind]: e = turn(d, n, a); t.leaf(p, unit(e - n * .10 * sag), n, L * q, L * w, {"plane": LOBE, "maple": MLOBE, "jmaple": NLOBE}[kind], col, None, .10, sag, .10, 0, .34, 6 if a == 0 else 4, rough=rough, blot=.03, nu=12, wide=(-1, -.55, -.12, 0, .12, .55, 1))
def ways(t, L0, n, reach, spread, order=2, wob=.05, deep=.12, side=.55, up=.05, hang=0.):
    """a main shoot and side shoots to the given order, lying in layers; hang: how far their ends sink below the plane of the picture: (points, order)"""
    r = t.r; out = [(t.way(V(r.normal(0, .01) * L0, -.02 * L0, 0), V(r.normal(0, .08), 1, 0), L0, 14, wob, 0., V(0, 0, -hang * .10)), 0)]
    def branch(w, k, m, R, z0):
        S = r.choice([-1, 1])
        for j in range(m):
            u = (j + .6 * r.random() + .25) / m; i = min(len(w) - 2, int(u * (len(w) - 1))); d = unit(w[i + 1] - w[i]); S = -S; a = S * spread * r.uniform(.75, 1.25); e = V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), 0)
            l = R * r.uniform(.75, 1.15) * (1.05 - .5 * u ** 2); z = z0 + r.normal(0, deep); q = t.way(w[i], unit(e + V(0, 0, z / max(.05, l))), l, 9, wob * 1.2, up, V(0, 0, -hang * .16)); out.append((q, k))
            if k < order: branch(q, k + 1, max(1, int(m * side)), R * .52, z)
    branch(out[0][0], 1, n, reach, 0); return out
def woods(t, W, r0, col=(.25, .24, .125)):
    for w, k in W: t.wood(w, r0 * .58 ** k, r0 * .58 ** k * .5, col)
def beside(d, a, z): return V(d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), z)
def lobed(seed, size, L0, n, step, order, reach, deep, cols, kind="plane", stalk=(.25, .5), tilt=.5, hang=.5, pairs=False, rough=.42, r0=.0042, tuft=.5):
    """leaves on long stalks, crowded towards the ends of the shoots; pairs: two by two"""
    t = Twig(size, seed); r = t.r; W = ways(t, size * .80, n, reach, .85, order, .05, deep, hang=hang); woods(t, W, r0)
    for w, o in W:
        S = 1
        for p, d, u in t.along(w, step, .12 if o else .05, 1.):
            if r.random() < tuft * (1 - u) ** 1.2: continue
            for S in ((-1, 1) if pairs else (-S,)):
                L = r.uniform(*L0) * (1.06 - .38 * u); a = S * r.uniform(.5, 1.35) * (1 - .4 * u); e = unit(beside(d, a, r.normal(.10, .35))); q = p + e * L * r.uniform(*stalk) + V(0, 0, r.uniform(-.02, .05) * L * 6)
                if not inside(t, q + e * L * .5, L): continue
                t.wood([p, mix(p, q, .5) + V(0, 0, .004), q], .0011 * min(1, L / .1), .0009 * min(1, L / .1), (.40, .46, .20), True); palmate(t, q, unit(e + V(*r.normal(0, .25, 3)) - Z * r.uniform(0, .5) * hang), Z + V(*r.normal(0, tilt, 3)), L, tone(r, *cols, u), rough, kind)
    return t
def simple(pic, seed, size, L0, wide, f, n, reach, step, cols, order=1, spiral=False, curl=.4, fold=.22, rough=.36, deep=.05, tilt=.30, veins=9, spread=.80, side=.55, start=.06, vein=.24, stalk=.07, droop=0., hang=.4, bare=0.):
    """leaves along both sides of the shoots (or all round them); stalk: its length against the leaf's, droop: how far the leaves hang from it"""
    t = Twig(size, seed); r = t.r; W = ways(t, size * .84, n, reach, spread, order, .05, deep, side, hang=hang); woods(t, W, .0030 * size / .56)
    for w, o in W:
        k = 0
        for p, d, u in t.along(w, step, start, 1.):
            k += 1; S = 1 if k & 1 else -1; L = r.uniform(*L0) * (1.05 - .35 * u * u); a = S * r.uniform(.65, 1.15) * (1 - .35 * u)
            if r.random() < bare: continue
            e = unit(around(d, k * 2.4 + r.normal(0, .3)) + d * .8 + Z * .2 if spiral else beside(d, a, r.normal(.05, .18))); q = p + unit(e + Z * .15) * L * stalk * r.uniform(.8, 1.2); g = unit(e - Z * droop * r.uniform(.3, 1.6))
            if not inside(t, q + g * L * .55, L): continue
            if stalk > .15: t.wood([p, mix(p, q, .5) + Z * .003, q], .0008, .0007, (.42, .46, .20), True)
            up = Z + e * droop * .9 + V(*r.normal(0, tilt, 3)); W1 = L * r.uniform(*wide); c = tone(r, *cols, u); fo, cu = max(.02, r.normal(fold, .1)), r.normal(curl, .22); t.one(pic, q, g, up - g * float(np.dot(up, g)), L, W1, fo, cu, c)
            if pic == "oak":      # lobes that point forward, on a narrow blade
                y = unit(up - g * float(np.dot(up, g))); t.leaf(q, g, y, L, W1 * .34, lambda u: np.interp(u, (0, .1, .5, .72, .84, 1), (.35, .9, .85, .62, 1., 0)), c, None, fo, cu, .1, 0, vein, 0, rough=rough, blot=.04, nu=12, wide=(-1, -.6, -.12, 0, .12, .6, 1))
                for v0, a1, l1, w1 in ((.05, 1.28, .30, .16), (.24, .92, .49, .20), (.50, .86, .35, .145)):
                    for m in (-1, 1): e1 = turn(g, y, m * a1); l1_ = L * l1 * (.5 + .5 * W1 / L / .76) * r.uniform(.92, 1.06); t.leaf(q + g * L * (v0 + (.02 if m > 0 else 0)) - y * L * cu * v0 * v0 * .5, unit(e1 + y * fo * .8 - y * cu * .5 * v0), y, l1_, L * w1, OAKLOBE, c, None, .06, cu * .7, .05, 0, vein, 3, rough=rough, blot=.02, nu=14, wide=(-1, -.5, -.1, .1, .5, 1))
                continue
            t.leaf(q, g, up, L, W1, f, c, None, fo, cu, .1, r.normal(0, .3), vein, veins, rough=rough, blot=.04, nu=10 if f is not OAK else 22, wide=(-1, -.6, -.12, 0, .12, .6, 1))
    return t
def locust(seed, size=.60):
    t = Twig(size, seed); r = t.r; W = ways(t, size * .80, 6, .24, .8, 1, .06, .06); woods(t, W, .0034)
    for w, o in W:
        S = 1
        for p, d, u in t.along(w, .036, .1, 1.):
            S = -S; a = S * r.uniform(.6, 1.2) * (1 - .4 * u); L = r.uniform(.12, .175) * (1.05 - .3 * u); e = unit(beside(d, a, r.normal(.1, .3))); q = t.way(p, e, L, 8, .05, -.06)
            if not inside(t, q[-1], .02): continue
            up = unit(Z + V(*r.normal(0, .35, 3))); col = tone(r, (.205, .315, .115), (.300, .420, .150), u); t.one("pinnate", p, q[-1] - p, up, L, L * .52, .05, .1, col); t.stem(q, .0007, .0005, (.38, .44, .20), 4)
            for g, h, v in t.along(q, .0135, .12, 1.):
                b = unit(np.cross(h, up)); l = r.uniform(.024, .031) * (1 - .35 * v)
                for m in (-1, 1): t.leaf(g, unit(b * m + h * .28 + V(*r.normal(0, .08, 3))), up + V(*r.normal(0, .25, 3)), l, l * .40, OVAL, col * r.uniform(.9, 1.1), None, .12, .15, 0, 0, .15, 0, rough=.40, nu=5, wide=(-1, -.5, 0, .5, 1))
    return t
def ginkgo(seed, size=.50):
    t = Twig(size, seed); r = t.r; W = ways(t, size * .86, 5, .22, .75, 1, .03, .04); woods(t, W, .0040, (.30, .32, .17))
    for w, o in W:
        for p, d, u in t.along(w, .034, .05, 1.):
            for j in range(5):
                e = unit(around(d, j * 1.257 + r.normal(0, .3)) * V(1, 1, .5) + Z * .25 + d * .3); l = r.uniform(.042, .060); q = p + e * r.uniform(.03, .05)
                if inside(t, q + e * l, l): up = Z + V(*r.normal(0, .4, 3)); c = tone(r, (.225, .330, .120), (.315, .430, .150), u); t.wood([p, q], .0007, .0006, (.45, .52, .24), True); t.one("ginkgo", q, e, up - e * float(np.dot(up, e)), l * 1.2, l * 1.8, .05, .2, c); t.leaf(q, e, up, l, l * 1.35, FAN, c, None, .05, .2, .15, 0, .05, 14, rough=.45, nu=12)
    return t
GREEN, ELM, SHINY, DEEP = ((.180, .285, .110), (.265, .385, .140)), ((.165, .270, .100), (.250, .375, .130)), ((.165, .275, .110), (.235, .350, .130)), ((.150, .250, .100), (.215, .320, .115))
PLANE, LIND, BRONZE = ((.185, .285, .115), (.270, .385, .145)), ((.170, .285, .105), (.265, .395, .140)), ((.200, .275, .115), (.285, .370, .150))
TILES = {"plane_a": lambda: lobed(8, .80, (.105, .170), 5, .050, 1, .33, .16, PLANE), "plane_b": lambda: lobed(21, .80, (.105, .170), 6, .052, 1, .31, .18, PLANE),
    "jmaple": lambda: lobed(34, .42, (.045, .070), 8, .030, 1, .19, .05, BRONZE, "jmaple", (.35, .6), .30, .35, True, .40, .0024, .35), "maple": lambda: lobed(47, .60, (.070, .105), 6, .044, 1, .25, .10, GREEN, "maple", (.5, .8), .45, .5, True, .38, .0034, .45),
    "elm": lambda: simple("elm", 3, .56, (.070, .105), (.50, .60), POINTED, 9, .23, .030, ELM, curl=.55, veins=12, deep=.07, droop=.25, hang=.5), "cherry": lambda: simple("cherry", 15, .52, (.080, .118), (.46, .56), CHERRY, 6, .22, .034, SHINY, curl=.45, fold=.30, tilt=.42, veins=8, deep=.10, stalk=.26, droop=1.1, hang=.7),
    "broad": lambda: simple("broad", 27, .50, (.050, .080), (.62, .76), OVAL, 9, .20, .026, SHINY, spiral=True, curl=.25, rough=.28, veins=7, deep=.08, stalk=.30, droop=.35), "oak": lambda: simple("oak", 39, .62, (.100, .145), (.68, .84), OAK, 8, .24, .034, SHINY, curl=.3, rough=.32, veins=7, deep=.08, stalk=.2, droop=.2),
    "linden": lambda: simple("linden", 5, .54, (.055, .085), (.84, .98), LINDEN, 8, .22, .029, LIND, curl=.25, fold=.12, rough=.38, veins=6, tilt=.40, deep=.09, stalk=.42, droop=.75, hang=.6), "locust": lambda: locust(17), "magnolia": lambda: simple("magnolia", 29, .60, (.105, .150), (.48, .58), OBOVATE, 7, .27, .032, DEEP, spiral=True, curl=.2, rough=.27, veins=10), "ginkgo": lambda: ginkgo(41),
    # boughs for the crowns farther off: side shoots with their leaves towards the ends and the sky between them, never a closed patch
    "bough_pl": lambda: lobed(6, 1.6, (.12, .185), 9, .096, 2, .66, .30, PLANE, tuft=.9), "bough_mp": lambda: lobed(19, 1.2, (.065, .095), 9, .064, 2, .48, .14, GREEN, "maple", (.4, .8), .4, .4, True, .4, .0040, .95), "bough_a": lambda: simple("linden", 9, 1.4, (.08, .115), (.62, .78), POINTED, 10, .60, .046, GREEN, 2, curl=.4, deep=.20, tilt=.45, side=.42, stalk=.25, droop=.5, hang=.6, start=.25, bare=.08), "bough_b": lambda: simple("elm", 22, 1.4, (.08, .115), (.58, .72), POINTED, 9, .62, .041, GREEN, 2, curl=.4, deep=.22, tilt=.5, side=.45, stalk=.25, droop=.5, hang=.6, start=.25, bare=.08)}
SETS = {"leaf0_plane": ("leaf23_plane_n", ("plane_a", "plane_b", "jmaple", "maple")), "leaf1_elm": ("leaf24_elm_n", ("elm", "cherry", "broad", "oak")), "leaf2_linden": ("leaf25_linden_n", ("linden", "locust", "magnolia", "ginkgo")), "leaf10_bough": ("leaf26_bough_n", ("bough_pl", "bough_mp", "bough_a", "bough_b"))}
WARM = (1.27, 1.09, 1.60)      # against the leaves of the film the colours above came out too pure a green
SPRIGS = os.path.join(os.path.dirname(OUT), "world/sprigs.bin")
def pack(t, tones):
    """one spray for src/sprigs.cpp: size, leaves (picture, foot, way, upper side, length, width, fold, curl, number, colour), stems (points, radii, colour)"""
    k = 1 / t.size; o = struct.pack("<fii", t.size, len(t.leaves), len(t.stems))
    for l, c in zip(t.leaves, tones): o += struct.pack("<18f", l[0], *(np.array(l[1:4]) * k), *l[4:10], l[10] * k, l[11] * k, *l[12:15], *c)
    for p, a, b, c, thin in t.stems: o += struct.pack("<iifffff", len(p), int(thin), a * k, b * k, *np.clip(np.array(c) * WARM, 0, 1)) + (p * k).astype("<f4").tobytes()
    return o
if __name__ == "__main__":
    old = {}; names = [t for q in list(SETS.values())[:3] for t in q[1]]
    if os.path.exists(SPRIGS) and sys.argv[1:]:
        b = open(SPRIGS, "rb").read(); at = 4 * len(names); n = struct.unpack(f"<{len(names)}i", b[:at])
        for t, l in zip(names, n): old[t] = b[at:at + l]; at += l
    for name, (other, tiles) in SETS.items():
        todo = [t for t in tiles if not sys.argv[1:] or t in sys.argv[1:]]
        if not todo: continue
        C, N = (cv2.imread(f"{OUT}/{f}.png", cv2.IMREAD_UNCHANGED) if len(todo) < 4 else None for f in (name, other)); C = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if C is None else C; N = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if N is None else N
        for t in todo:
            tw = TILES[t](); c1, n1, a1 = s.draw(tw, .55); c, n, a = s.smaller(c1, n1, a1); i = tiles.index(t); y, x = (i >> 1) * KEEP, (i & 1) * KEEP; g = tw.g; tw.g = [(P, np.concatenate([q[..., :3], np.full(q.shape[:-1] + (1,), e + 1.)], -1), z) for (P, q, z), e in zip(g, tw.ids)]; _, w, _ = s.draw(tw, 0.); tw.g = g; ids = np.where(a1 > .5, np.round(w[..., 2]), 0).astype(int)
            f = PX // KEEP; at = ids[f // 2::f, f // 2::f]; own = np.array([0.] + [l[14] for l in tw.leaves]); hold = own[at]; k = (hold <= 0) & (a > .02)      # the edge of a leaf belongs to it too
            big = cv2.dilate(hold.astype(np.float32), np.ones((3, 3), np.uint8)); hold = np.where(k & (at == 0) & (big > 0) & (a < .95), big, hold); n_ = len(tw.leaves) + 1; m = np.bincount(ids.ravel(), minlength=n_); col = np.stack([np.bincount(ids.ravel(), c1[..., q].ravel(), n_) for q in range(3)], 1) / np.maximum(m, 1)[:, None]; own_c = np.array([l[15:18] for l in tw.leaves]); tones = np.clip(np.where(m[1:, None] > 40, col[1:], own_c * .55) * WARM, 0, 1)
            put = lambda P, q, b: P.__setitem__((slice(y, y + KEEP), slice(x, x + KEEP)), (np.clip(np.dstack([q[..., ::-1], b]), 0, 1) * 255 + .5).astype(np.uint8)); c = np.clip(c * WARM, 0, 1); put(C, s.spread(c, a), a); put(N, n, hold)
            m = (c * a[..., None]).sum((0, 1)) / a.sum(); print(f"{name} {t}: {len(tw.leaves)} leaves of {np.mean([l[10] for l in tw.leaves]) * 100:.1f} cm, {len(tw.stems)} stems, covered {a.mean():.3f}, colour {m.round(3)}", flush=True)
            if t in names: old[t] = pack(tw, tones)
        cv2.imwrite(f"{OUT}/{name}.png", C); cv2.imwrite(f"{OUT}/{other}.png", N)
    open(SPRIGS, "wb").write(struct.pack(f"<{len(names)}i", *(len(old[t]) for t in names)) + b"".join(old[t] for t in names))
