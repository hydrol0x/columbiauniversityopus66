"""Twigs of the campus shrubs, modelled leaf by leaf in metres and drawn for the leaf cards of src/area_shrubs.cpp.

    python3 tools/cook_twigs.py [name ...]        # no name: all; writes assets/textures/leaf15 .. leaf22 and leaf33 .. leaf38

Every spray grows from the middle of the lower edge of its picture along +Y, the viewer looks down -Z. The surfaces are sampled more finely than the pixels and kept by depth; the shade the
leaves throw on each other is taken from the depths. Colour with alpha goes into layers 14 to 17, the normal (x right, y up: red, green) and the roughness (blue) four layers further on.
Nothing is copied from photographs: shapes, sizes and colours are written down here, compared with the film by eye."""
import math, os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); PX, KEEP = int(os.environ.get("TWPX", 1536)), 512      # TWPX=1024: a quick draft
V = lambda *a: np.array(a, float)
def unit(v): return v / max(1e-9, float(np.linalg.norm(v)))
def mix(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def turn(v, k, a): return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * float(np.dot(k, v)) * (1 - math.cos(a))
# outlines: half width at u, 0 foot .. 1 tip
OVAL = lambda u: np.sin(math.pi * u ** .92) ** .62
OBOVATE = lambda u: np.sin(math.pi * u ** 1.25) ** .70
ELLIPTIC = lambda u: np.sin(math.pi * u ** .95) ** .88
LANCE = lambda u: np.sin(math.pi * u ** .70) ** 1.0
NEEDLE = lambda u: np.minimum(1, np.minimum(u * 9 + .30, (1 - u) * 7 + .02))
class Twig:
    def __init__(s, size, seed): s.size = size; s.r = np.random.default_rng(seed); s.g = []
    def grid(s, P, C, close=False): s.g.append((P, np.clip(C, 0, 1), close))
    def leaf(s, p, d, up, L, W, f, col, back=None, fold=.25, curl=.15, cup=0., twist=0., vein=.25, veins=0, edge=None, spines=0, rough=.40, tip=None, blot=.06, nu=12, rim=.55, wide=(-1, -.62, -.30, -.07, 0, .07, .30, .62, 1)):
        """one leaf from p along d, its upper face towards `up`; curl bends the tip away from the face, fold lifts the halves, col/back upper and lower face, edge a margin of another colour, spines the number of teeth per side"""
        r = s.r; d = unit(d); side = np.cross(d, up); side = unit(side if np.linalg.norm(side) > 1e-6 else np.cross(d, V(.3, .5, .8))); n = np.cross(side, d); w = np.array(wide); u = np.linspace(0, 1, nu + 1); hw = W / 2 * f(np.clip(u, 1e-4, 1 - 1e-4))
        if spines: z = (u * spines * .999) % 1; hw = hw * (1 + .34 * (z ** 3) * np.sin(math.pi * u) ** .3 - .10)
        ang = curl * u; y = np.concatenate([[0], np.cumsum(np.cos((ang[1:] + ang[:-1]) / 2))]) * L / nu; h = -np.concatenate([[0], np.cumsum(np.sin((ang[1:] + ang[:-1]) / 2))]) * L / nu; tw = twist * u
        X = hw[:, None] * w[None]; Z = np.abs(X) * fold - cup * X * X / max(W, 1e-6) * 4 + (.005 * W * np.cos((u[:, None] * veins - np.abs(w[None]) * .9) * 2 * math.pi) * (1 - np.abs(w[None])) if veins else 0) + (.10 * W * np.abs(w[None]) * np.sin(u[:, None] * spines * 2 * math.pi) if spines else 0)
        X, Z = X * np.cos(tw)[:, None] - Z * np.sin(tw)[:, None], X * np.sin(tw)[:, None] + Z * np.cos(tw)[:, None]; dn = np.stack([np.zeros_like(u), np.sin(ang), np.cos(ang)], 1)
        P = p + d * (y[:, None, None] + Z[..., None] * dn[:, 1][:, None, None]) + n * (h[:, None, None] + Z[..., None] * dn[:, 2][:, None, None]) + side * X[..., None]
        flip = back is not None and (n - d * math.sin(curl * .5))[2] < 0; base = np.asarray(back if flip else col, float); C = np.ones((nu + 1, len(w), 4)); C[..., :3] = base; t = u[:, None, None]
        if tip is not None and not flip: C[..., :3] = mix(C[..., :3], np.broadcast_to(np.asarray(tip, float), C[..., :3].shape), np.clip(t * 1.6 - .5, 0, 1))
        mid = np.exp(-(w / .09) ** 2)[None, :, None] * (1 - .6 * t); C[..., :3] = C[..., :3] * (1 + vein * mid) + vein * .10 * mid * V(1, 1, .6)
        if veins: C[..., :3] *= 1 + .05 * vein / .25 * (np.maximum(0, np.cos((u[:, None] * veins - np.abs(w[None]) * .9) * 2 * math.pi)) ** 4 - .3)[..., None]
        if edge is not None: C[..., :3] = mix(C[..., :3], np.broadcast_to(np.asarray(edge, float), C[..., :3].shape), (np.abs(w) > rim)[None, :, None] * .85)
        C[..., :3] *= (1 + r.normal(0, blot)) * (1 + r.normal(0, blot * .5, (nu + 1, len(w), 1))) * (.90 + .16 * t); C[..., 3] = min(1, rough * (1.35 if flip else 1) * r.uniform(.9, 1.12)); s.grid(P, C)
    def stem(s, pts, r0, r1, col, sides=6, rough=.75):
        pts = np.array(pts); n = len(pts); T = np.gradient(pts, axis=0); P = np.zeros((n, sides, 3)); C = np.ones((n, sides, 4))
        for i in range(n): t = unit(T[i]); e = unit(np.cross(t, V(.13, .21, .97))); g = np.cross(t, e); a = np.arange(sides) * 2 * math.pi / sides; P[i] = pts[i] + (e[None] * np.cos(a)[:, None] + g[None] * np.sin(a)[:, None]) * (r0 + (r1 - r0) * i / (n - 1)); C[i, :, :3] = np.asarray(col, float) * (1 + s.r.normal(0, .07))
        C[..., 3] = rough; s.grid(P, C, True)
    def bead(s, p, q, r, col, rough=.28):
        """a berry or hip from p to q"""
        u = np.linspace(0, 1, 9); a = np.arange(12) * math.pi / 6; d = unit(q - p); e = unit(np.cross(d, V(.13, .21, .97))); g = np.cross(d, e); w = r * np.sqrt(np.maximum(.004, 1 - (2 * u - 1) ** 2)); P = p + (q - p) * u[:, None, None] + (e * np.cos(a)[:, None] + g * np.sin(a)[:, None])[None] * w[:, None, None]; C = np.ones((9, 12, 4)); C[..., :3] = np.asarray(col, float) * (.80 + .25 * u[:, None, None]); C[-1, :, :3] = (.20, .13, .08); C[..., 3] = rough; s.grid(P, C, True)
    def way(s, p, d, L, n=8, wob=.05, lift=0., pull=None):
        """a crooked line of n pieces; lift turns it towards +Y (light)"""
        q = [np.array(p, float)]; d = unit(np.asarray(d, float))
        for _ in range(n): d = unit(d + s.r.normal(0, wob, 3) + V(0, lift, 0) + (0 if pull is None else pull)); q.append(q[-1] + d * L / n)
        return np.array(q)
    def along(s, w, step, start=.0, end=1.):
        """points every `step` metres on a line: place, direction, share of the way"""
        g = np.linalg.norm(np.diff(w, axis=0), axis=1); c = np.concatenate([[0], np.cumsum(g)]); L = c[-1]; x = L * start
        while x <= L * end: i = min(len(g) - 1, int(np.searchsorted(c, x, "right") - 1)); yield w[i] + (w[i + 1] - w[i]) * (x - c[i]) / g[i], unit(w[i + 1] - w[i]), x / L; x += step * s.r.uniform(.8, 1.2)
Z = V(0, 0, 1)
def around(t, a):
    """a direction at right angles to t, turned by a from the viewer's side"""
    e = np.cross(t, Z); e = unit(e if np.linalg.norm(e) > .05 else V(1, 0, 0)); return turn(e, t, a)
# ---- the species ---------------------------------------------------------------------------------------------------------
def yewshoot(t, w, young, reach=.023, ranks=True, step=.00115):
    """needles 20-25 mm by 2.2 mm all along a green twig: on lying shoots parted to both sides, on upright ones all round"""
    r = t.r; t.stem(w, .0011, .0007, mix((.33, .30, .15), (.42, .47, .19), young)); k = 0
    for p, d, u in t.along(w, step, .03):
        k += 1; a = (0 if k & 1 else math.pi) + r.normal(0, .55) + (.45 if k & 1 else -.45) if ranks else k * 2.4 + r.normal(0, .3); o = around(d, a); f = .52 + .50 * u ** 1.5; q = unit(o * (1.15 - f * .62) + d * f + r.normal(0, .09, 3)); L = reach * r.uniform(.80, 1.08) * (1 - .42 * max(0, u - .55) / .45) * (.75 + .25 * min(1, u * 5))
        g = np.clip(young * u ** 2.2 * 1.15 + r.normal(0, .10), 0, 1); t.leaf(p, q, unit(Z + d * .35 + r.normal(0, .25, 3)), L, .0023, NEEDLE, mix(mix((.155, .235, .105), (.235, .335, .135), r.random()), (.46, .53, .20), g), (.36, .44, .22), -.18, r.normal(.12, .22), vein=-.12, rough=.42, blot=.09, nu=5, wide=(-1, 0, 1))
def yew_loose():
    t = Twig(.17, 3); m = t.way(V(0, -.01, 0), V(.03, 1, 0), .135, 12, .035); t.stem(m, .0024, .0012, (.36, .27, .16)); S = 1
    for p, d, u in t.along(m, .0098, .02, .93): S = -S; L = (.030 + .040 * math.sin(math.pi * min(1, .25 + u * .85))) * t.r.uniform(.8, 1.15); yewshoot(t, t.way(p, unit(V(S * t.r.uniform(.75, 1.1), t.r.uniform(.55, .95), t.r.normal(.15, .32))), L, 6, .05, .08), t.r.uniform(.25, .9))
    yewshoot(t, m[7:], .8, ranks=False); return t
def yew_clipped():
    """a piece of the skin of a clipped yew, seen square on: short shoots by the hundred that end in one surface, turned to the light, each a small star or a small feather, night between them; the rim is ragged so that neighbouring cards grow into one another"""
    t = Twig(.24, 7); r = t.r; P = []
    for _ in range(9000):
        x, y = r.uniform(-.112, .112), r.uniform(.008, .232); w = math.atan2(y - .12, x); q = .96 + .05 * math.sin(3 * w + .6) + .05 * math.sin(7 * w + 2.1) + .04 * math.sin(13 * w); e = math.hypot(x / .108, (y - .12) / .108) / q
        if e > 1 or any((x - p) ** 2 + (y - q) ** 2 < .0106 ** 2 for p, q in P): continue
        P.append((x, y)); lump = .5 + .5 * math.sin(x * 61 + 1.3) * math.sin(y * 57 + .4); z = -.034 * (1 - lump) - .022 * r.random() - .02 * max(0, e - .7) / .3; lie = r.random() < .45
        d = unit(V(r.normal(0, .55), .55 + r.normal(0, .45), (.35 if lie else 1.25) + r.normal(0, .2))); L = r.uniform(.020, .040) if lie else r.uniform(.016, .030)
        yewshoot(t, t.way(V(x, y, z) - d * L * .6, d, L, 4, .05), float(np.clip(r.uniform(.05, .75) * (.5 + .7 * lump), 0, 1)), .0195, lie and r.random() < .6, .0013)
    for _ in range(60):      # what shows in the depth: old needles, dull and dark, and the twigs
        a, e = r.uniform(0, 6.283), .060 * math.sqrt(r.random()); w = t.way(V(e * math.cos(a), .10 + e * math.sin(a), -.075), V(r.normal(0, .6), 1, .3), .04, 5, .08); t.stem(w, .0016, .0008, (.17, .13, .09)); yewshoot(t, w, 0., .019, True, .0018)
    return t
def leafy(t, main, side, leaf, gap, wood, w0=.0018, own=.06):
    """a main stem with side shoots (place 0..1, turn, length, towards the viewer) and leaves on all of them; leaf(place, direction, count, share, towards the tip)"""
    ways = []; t.stem(main, w0, w0 * .5, wood); n = len(main) - 1
    for at, a, L, z in side: i = min(n, int(at * n)); ways.append(t.way(main[i], V(math.sin(a), math.cos(a), z), L, 7, .05, .05))
    for w in ways: t.stem(w, w0 * .6, w0 * .35, wood)
    for w in ways + [main]:
        k = 0
        for p, d, u in t.along(w, gap, own if w is main else .10): leaf(p, d, k, u); k += 1
        leaf(w[-1], unit(w[-1] - w[-2]), -1, 1.)
FAN = [(.05, -1.10, .042, .1), (.10, 1.10, .044, -.1), (.22, -.90, .052, .35), (.32, .92, .054, .2), (.45, -.70, .052, -.1), (.55, .66, .050, .4), (.68, -.48, .044, .3), (.78, .45, .040, .1), (.40, .15, .050, .8), (.62, -.12, .045, .8)]
def box():
    t = Twig(.135, 5); r = t.r
    def leaf(p, d, k, u):
        for q in ((0, 1) if k >= 0 else (0, 1, 2)):
            o = around(d, (k % 2) * 1.57 + q * math.pi + r.normal(0, .25)) if k >= 0 else around(d, q * 2.09); L = r.uniform(.0165, .0225) * (1.08 - .30 * u); g = np.clip(u ** 2 * r.uniform(.2, 1.1), 0, 1)
            t.leaf(p, o + d * (.55 + .5 * u), Z + d * .5 + r.normal(0, .2, 3), L, L * r.uniform(.50, .58), OVAL, mix(mix((.175, .275, .10), (.27, .39, .14), r.random()), (.47, .57, .20), g), (.42, .50, .25), .05, r.normal(.35, .2), .35, vein=.14, rough=.30, nu=8, wide=(-1, -.55, -.08, .08, .55, 1))
    leafy(t, t.way(V(0, -.01, 0), V(0, 1, 0), .118, 12, .035), FAN, leaf, .0078, (.42, .38, .20), .0014); return t
def holly():
    t = Twig(.20, 9); r = t.r
    def leaf(p, d, k, u):
        for q in ((0,) if k >= 0 else (0, 1, 2)):
            o = around(d, k * 2.4 + r.normal(0, .3)) if k >= 0 else around(d, q * 2.09 + 1); o = o + Z * .25; L = r.uniform(.036, .048) * (1.05 - .25 * u); g = np.clip(u ** 3 * r.uniform(.1, .9), 0, 1)
            t.leaf(p, o + d * (.45 + .5 * u), Z + d * .4 + r.normal(0, .25, 3), L, L * r.uniform(.50, .60), ELLIPTIC, mix(mix((.095, .165, .085), (.145, .235, .105), r.random()), (.27, .37, .15), g), (.36, .44, .24), .10, r.normal(.45, .25), .25, r.normal(0, .25), .30, 0, None, 4, .20, nu=24)
    leafy(t, t.way(V(0, -.01, 0), V(0, 1, 0), .165, 12, .035), [(a, b, L * 1.45, z) for a, b, L, z in FAN], leaf, .0105, (.30, .33, .18), .0022); return t
def laurel():
    t = Twig(.20, 11); r = t.r
    def leaf(p, d, k, u):
        for q in ((0, 1) if k >= 0 else (0, 1, 2, 3)):
            o = around(d, (k % 2) * 1.57 + q * math.pi + r.normal(0, .3)) if k >= 0 else around(d, q * 1.57 + .4); L = r.uniform(.046, .062) * (1.05 - .28 * u); g = np.clip(u ** 1.6 * r.uniform(.2, 1.15), 0, 1)
            t.leaf(p, o + d * (.55 + .5 * u), Z + d * .45 + r.normal(0, .3, 3), L, L * r.uniform(.46, .56), OBOVATE, mix(mix((.185, .315, .105), (.275, .435, .135), r.random()), (.50, .64, .20), g), (.46, .56, .27), .22, r.normal(.45, .3), .15, r.normal(0, .2), .22, 6, None, 0, .27, nu=14)
    leafy(t, t.way(V(0, -.01, 0), V(0, 1, 0), .150, 12, .035), [(a, b, L * 1.25, z) for a, b, L, z in FAN[2:8]], leaf, .019, (.38, .46, .20), .0022, .12); return t
def rhodo():
    """whorls of long leathery leaves at the ends of three stout shoots, a fat bud in the middle of each"""
    t = Twig(.32, 13); r = t.r; ends = []
    for at, a, L, z in ((0, -.62, .125, .15), (0, .66, .12, .2), (0, .03, .20, .35)): w = t.way(V(0, -.01 + at, -.03), V(math.sin(a), math.cos(a), z), L, 8, .04, .03); t.stem(w, .0040, .0032, (.36, .34, .20)); ends.append((w[-1], unit(w[-1] - w[-2] + V(0, 0, .02)), 1.)); ends.append((w[5], unit(w[5] - w[4]), .7))
    for p, d, k in sorted(ends, key=lambda e: e[0][2]):
        n = 9 if k == 1 else 5; a0 = r.uniform(0, 6)
        for j in range(n):
            o = around(d, a0 + j * 2 * math.pi / n + r.normal(0, .12)); L = r.uniform(.088, .118) * (1 if k == 1 else .92); t.leaf(p - d * r.uniform(0, .012), o + d * r.uniform(.05, .45), d + Z * .7 + r.normal(0, .1, 3), L, L * r.uniform(.29, .35), ELLIPTIC, mix(mix((.13, .215, .095), (.205, .315, .13), r.random()), (.34, .45, .19), r.random() ** 3), (.40, .42, .24), .12, r.normal(.65, .22), .25, r.normal(0, .15), .32, 9, None, 0, .30, nu=20)
        if k == 1:
            for j in range(9): o = around(d, j * 2.4); t.leaf(p + d * .002 * j * .5, d + o * .28, o + Z * .1, .021 - .001 * j, .010, OVAL, (.44, .50, .24), None, .0, -.5, .8, vein=0, rough=.45, nu=6)
    return t
def azalea():
    t = Twig(.15, 15); r = t.r
    def leaf(p, d, k, u):
        if k >= 0 and u < .45: return
        for q in range(1 if k >= 0 else 5):
            o = around(d, k * 2.4 + r.normal(0, .3)) if k >= 0 else around(d, q * 1.257 + r.normal(0, .2)); L = r.uniform(.018, .030); z = r.random(); c = mix((.19, .25, .11), (.30, .35, .16), r.random()) if z < .72 else mix((.43, .40, .18), (.47, .34, .17), r.random()) if z < .88 else mix((.36, .18, .12), (.28, .13, .10), r.random())
            t.leaf(p, o + d * (.35 + .5 * u), Z + d * .5 + r.normal(0, .3, 3), L, L * r.uniform(.36, .46), ELLIPTIC, c, c * 1.15, .22, r.normal(.35, .4), 0, r.normal(0, .3), .20, 0, None, 0, .52, nu=8, wide=(-1, -.5, -.08, .08, .5, 1))
    leafy(t, t.way(V(0, -.01, 0), V(0, 1, 0), .122, 12, .05), FAN, leaf, .0048, (.40, .31, .22), .0015, .4); return t
def leucothoe():
    """arching wands with leaves in two rows, wine-red where the frost has been"""
    t = Twig(.34, 17); r = t.r
    for a, L, z in ((-.52, .25, -.02), (.50, .25, .0), (-.17, .29, .05), (.16, .30, .1)):
        w = t.way(V(0, -.01, 0), V(math.sin(a), math.cos(a), z), L, 12, .03); t.stem(w, .0024, .0012, (.42, .24, .16)); S = 1; red = r.uniform(.1, .75)
        for p, d, u in t.along(w, .0165, .10): S = -S; o = around(d, 0 if S > 0 else math.pi); k = r.uniform(.070, .092) * (1.05 - .40 * u); g = np.clip(red + u * .5 + r.normal(0, .25) - .2, 0, 1); t.leaf(p, o * .85 + d * .75 + r.normal(0, .08, 3), Z + r.normal(0, .25, 3), k, k * r.uniform(.29, .35), LANCE, mix(mix((.135, .22, .10), (.23, .33, .13), r.random()), (.29, .085, .085), g), (.36, .34, .22), .15, r.normal(.55, .2), .05, r.normal(0, .2), .30, 7, None, 0, .32, nu=16)
    return t
def juniper():
    """creeping juniper: plumes of thread-like twigs in small scales, olive with bronze ends"""
    t = Twig(.20, 19); r = t.r
    def thread(w, tone):
        t.stem(w, .0009, .0005, mix((.24, .27, .13), (.36, .36, .17), tone)); k = 0
        for p, d, u in t.along(w, .0017, .0):
            k += 1
            for q in (0, 1): o = around(d, k * 1.05 + q * math.pi + r.normal(0, .2)); t.leaf(p, o * .42 + d, o + Z * .3, r.uniform(.0040, .0062) * (1 - .25 * u), .0013, NEEDLE, mix(mix((.165, .235, .115), (.29, .355, .155), r.random()), mix((.44, .47, .20), (.40, .32, .16), r.random()), np.clip(tone * u * 1.1 + r.normal(0, .12), 0, 1)), None, 0, .0, vein=0, rough=.62, blot=.10, nu=3, wide=(-1, 0, 1))
    m = t.way(V(0, -.01, 0), V(0, 1, 0), .175, 16, .04); t.stem(m, .0024, .0010, (.40, .29, .18)); S = 1
    for p, d, u in t.along(m, .0092, .03, .97):
        S = -S; L = (.082 * (1 - u) ** .6 + .016) * r.uniform(.45, 1.25); b = t.way(p, V(S * r.uniform(.35, .85), .80, r.normal(.12, .30)), L, 8, .08, .07); thread(b, r.uniform(.2, 1)); T = S
        for q, e, x in t.along(b, .0062, .12, .92): T = -T; f = unit(e + around(e, 0 if T > 0 else math.pi) * .75 + r.normal(0, .12, 3)); thread(t.way(q, f, L * .34 * (1 - x) + .010, 4, .06, .04), r.uniform(.2, 1))
    thread(m[9:], .8); return t
def hydrangea():
    """a dry flower head: some two hundred papery florets of four sepals on a dome, a withered leaf or two under it"""
    t = Twig(.21, 21); r = t.r; w = t.way(V(0, -.01, 0), V(.02, 1, 0), .115, 8, .02); t.stem(w, .0026, .0020, (.52, .40, .27))
    for S in (-1, 1): t.leaf(w[4 + (S > 0)], V(S * .8, -.25 - .3 * r.random(), .3), Z, .075, .040, ELLIPTIC, (.42, .28, .17), (.50, .37, .25), .5, 1.5, 0, 1.2 * S, .3, 7, None, 0, .75, nu=16)
    c = V(0, .118, 0)
    for k in range(230):
        z = 1 - (k + .5) / 230 * 1.45; a = k * 2.39996; q = math.sqrt(max(0, 1 - z * z)); o = V(q * math.cos(a), z, q * math.sin(a))
        if o[2] < -.45: continue
        p = c + o * V(.074, .056, .070) * r.uniform(.90, 1.04); o = unit(o + r.normal(0, .22, 3)); a0 = r.uniform(0, 6); col = mix(mix((.66, .53, .38), (.50, .36, .24), r.random()), (.60, .50, .40), r.random() ** 2)
        if k % 3 == 0: t.stem(np.array([c - V(0, .03, 0), p]), .0007, .0005, (.45, .34, .22), 4)
        for j in range(4): e = around(o, a0 + j * 1.571); t.leaf(p, e + o * .25, o, r.uniform(.0085, .0125), .0105, OVAL, col, col * .9, .1, r.normal(-.2, .5), 0, r.normal(0, .3), .25, 4, None, 0, .85, nu=6, wide=(-1, -.5, 0, .5, 1))
    return t
def golden():
    """the winter-flowering twig beside the sign on College Walk: bare grey wands with small butter-yellow tufts"""
    t = Twig(.30, 23); r = t.r
    m = t.way(V(0, -.01, 0), V(0, 1, 0), .27, 14, .06); ways = [m]; t.stem(m, .0024, .0011, (.44, .37, .32))
    for at, a, L in ((.12, -.55, .15), (.25, .60, .16), (.42, -.50, .14), (.55, .52, .12), (.70, -.42, .09)): w = t.way(m[int(at * 14)], V(math.sin(a), math.cos(a), r.normal(0, .25)), L, 9, .08, .05); t.stem(w, .0015, .0008, (.47, .38, .30)); ways.append(w)
    for w in ways:
        for p, d, u in t.along(w, .026, .25):
            if r.random() < .22: continue
            o = around(d, r.uniform(0, 6.28)); c = mix((.68, .63, .38), (.60, .52, .30), r.random())
            for j in range(int(r.integers(10, 16))): e = unit(o + r.normal(0, .65, 3)); t.leaf(p + o * .002, e, Z + r.normal(0, .4, 3), r.uniform(.011, .018), r.uniform(.0035, .0065), LANCE, c, c, .15, r.normal(.4, .8), 0, r.normal(0, .8), 0, 0, None, 0, .7, nu=6, wide=(-1, 0, 1))
            t.leaf(p, o, Z, .006, .004, OVAL, (.40, .26, .16), None, vein=0, rough=.7, nu=4, wide=(-1, 0, 1))
    return t
def barberry():
    """thin arching red-brown twigs, a thorn at every joint, a last few small wine-red leaves and hanging berries"""
    t = Twig(.24, 25); r = t.r
    for a, L in ((-.55, .18), (.52, .19), (-.25, .215), (.22, .22), (.0, .225)):
        w = t.way(V(0, -.01, 0), V(math.sin(a), math.cos(a), r.normal(0, .2)), L, 12, .06); ways = [w] + [t.way(w[int(i)], V(math.sin(a + b), math.cos(a + b), r.normal(0, .3)), .06, 6, .08) for i, b in ((4, -.7), (6, .7), (8, -.6), (9, .5))]
        for x in ways:
            t.stem(x, .0013 if x is w else .0009, .0006, mix((.36, .28, .26), (.45, .36, .33), r.random()))
            for p, d, u in t.along(x, .0125, .1):
                o = around(d, r.uniform(0, 6.28)); t.leaf(p, o, Z, .009, .0011, NEEDLE, (.50, .33, .22), None, vein=0, rough=.6, nu=3, wide=(-1, 0, 1)); z = r.random()
                if z < .12:
                    c = mix((.27, .17, .17), (.36, .24, .18), r.random()) if r.random() < .8 else V(.40, .40, .16)
                    for j in range(int(r.integers(2, 5))): e = unit(o + d * .5 + r.normal(0, .5, 3)); t.leaf(p, e, Z + r.normal(0, .3, 3), r.uniform(.009, .016), r.uniform(.004, .007), OBOVATE, c, c * 1.2, .1, r.normal(.3, .4), 0, r.normal(0, .3), .15, 0, None, 0, .5, nu=6, wide=(-1, -.4, 0, .4, 1))
                elif z < .16:
                    for j in range(2): q = p + V(r.normal(0, .004), -.008 - .004 * j, .004); t.bead(q + V(0, .0045, 0), q + V(0, -.0045, 0), .0024, (.56, .085, .06))
    return t
def rose():
    """a rose in December: green and red canes with thorns, leaflets by fives turning yellow and bronze, orange hips"""
    t = Twig(.28, 27); r = t.r
    for a, L in ((-.42, .22), (.40, .22), (.0, .26)):
        w = t.way(V(0, -.01, 0), V(math.sin(a), math.cos(a), r.normal(0, .15)), L, 12, .05); t.stem(w, .0024, .0014, mix((.30, .34, .14), (.40, .20, .13), r.random())); S = 1
        for p, d, u in t.along(w, .011, .05): o = around(d, r.uniform(0, 6.28)); t.leaf(p, o - d * .3, Z, .0055, .0028, LANCE, (.50, .24, .17), None, vein=0, rough=.5, nu=3, wide=(-1, 0, 1))
        for p, d, u in t.along(w, .030, .18):
            S = -S
            if r.random() < .62: continue
            x = t.way(p, around(d, 0 if S > 0 else math.pi) * .9 + d * .6 + Z * r.normal(.1, .25), .052, 5, .05); t.stem(x, .0007, .0005, (.36, .36, .16), 5); z = r.random(); c = mix((.17, .26, .10), (.28, .37, .14), r.random()) if z < .55 else mix((.46, .42, .18), (.44, .30, .15), r.random()) if z < .78 else V(.36, .19, .14)
            for i, q in ((2, -1), (2, 1), (4, -1), (4, 1), (5, 0)): e = unit(x[min(5, i)] - x[min(5, i) - 1]); f = around(e, 0 if q > 0 else math.pi) * abs(q) + e * (.55 if q else 1); L = r.uniform(.015, .023); t.leaf(x[min(5, i)], f, Z + r.normal(0, .25, 3), L, L * .60, OVAL, c, c * 1.1, .2, r.normal(.3, .3), 0, r.normal(0, .2), .25, 6, None, 9, .42, nu=20)
        if r.random() < .9: q = w[-1]; t.bead(q, q + V(0, .013, 0), .0055, (.62, .23, .09))
    return t
# ---- second set: tufts for clipped hedges, conifer sprays, the kitchen garden ------------------------------------------------
def tuft(size, seed, n, shoot, r0, r1, spread=1.15, lean=.55):
    """a boss of short shoots out of one cut twig, seen from the side: the shears make a hedge a skin of these, each four to eight centimetres wide"""
    t = Twig(size, seed); r = t.r; w = t.way(V(0, -.006, -.02), V(0, 1, .2), size * .30, 5, .06); t.stem(w, .0022, .0014, (.33, .25, .16))
    for k in range(n):
        a = spread * (2 * (k + r.uniform(.1, .9)) / n - 1); z = lean * r.uniform(-.7, 1.5); f = max(.45, 1 - .28 * abs(a)); d = V(math.sin(a), math.cos(a) * .95, z); L = r.uniform(r0, r1) * f; o = V(.10 * size * a, size * r.uniform(.02, .16), -.012 + .010 * z); shoot(t, t.way(o + d * size * .10, d, L, 6, .05, .04), r)
    return t
def star(t, p, d, L, reach, young, step=.00095, wide=.0027, flat=0.):
    """the end of one yew shoot: flat shiny needles all round it, square to the shoot below and leaning forward to its tip, so that from outside it is a star of six to eight centimetres (film of June: 306, 510, 646)"""
    r = t.r; w = t.way(p - unit(d) * L, d, L, 6, .05); t.stem(w, .0010, .0007, mix((.24, .27, .11), (.36, .42, .16), young)); k = 0; own = r.uniform(.86, 1.14)
    for q, e, u in t.along(w, step, .02):
        k += 1; o = around(e, k * 2.39996 + r.normal(0, .22)); f = .10 + 1.7 * u ** 3.; l = reach * r.uniform(.86, 1.10) * (1 - .42 * max(0, u - .80) / .20); g = np.clip(young * u ** 2 + r.normal(0, .08), 0, 1)
        t.leaf(q, unit(o + e * f + r.normal(0, .07, 3)), unit(e * (1 - flat) + Z * flat * 1.4 + r.normal(0, .16, 3)), l, wide * r.uniform(.9, 1.1), NEEDLE, mix(mix((.120, .205, .090), (.205, .315, .125), r.random()), (.43, .53, .19), g) * own, (.27, .37, .18), -.12, r.normal(.16, .14), vein=-.22, rough=.33, blot=.07, nu=6, wide=(-1, -.45, 0, .45, 1))
def yewtuft():
    """a cut twig from the side with the short shoots it has sent out: it stands through the middle of the picture below, so that a hand of hedge has depth. Needles 14 to 19 mm by 2 mm as on the plant: one big star reads as the leaf of a maple (1486)"""
    t = Twig(.088, 41); r = t.r; w = t.way(V(0, -.004, -.010), V(.03, 1, .05), .052, 6, .05); t.stem(w, .0016, .0009, (.30, .25, .13)); S = 1
    for p, d, u in t.along(w, .0072, .10, .98): S = -S; L = r.uniform(.026, .038) * (1 - .25 * u); star(t, p + unit(V(S * (1.05 - .55 * u), .62 + .5 * u, r.normal(.15, .35))) * L, V(S * (1.05 - .55 * u), .62 + .5 * u, r.normal(.15, .35)), L, r.uniform(.0145, .0185), r.uniform(.2, .9), .00080, .0021, .6)
    star(t, w[-1] + V(.002, .026, .004), V(.08, 1, .12), .030, .0185, .85, .00080, .0021, .6); return t
def yewface():
    """the same from outside, end on: seven or eight shoots of three to four centimetres close together, each turned a little its own way, the younger in front"""
    t = Twig(.084, 43); r = t.r
    for x, y, z, k in ((.002, .043, .010, .8), (-.019, .053, .001, .55), (.021, .055, -.002, .6), (-.015, .026, -.003, .35), (.018, .027, .002, .7), (.002, .066, -.008, .4), (-.027, .038, -.013, .15), (.029, .040, -.014, .2), (.001, .015, -.015, .1)):
        star(t, V(x, y, z), V(x * 16 + r.normal(0, .25), (y - .042) * 16 + r.normal(0, .25), 1), .026, r.uniform(.0145, .0185), k, .00088, .0021)
    return t
def boxtuft():
    t = Twig(.095, 45); r = t.r
    def leaf(p, d, k, u):
        for q in ((0, 1) if k >= 0 else (0, 1, 2)):
            o = around(d, (k % 2) * 1.57 + q * math.pi + r.normal(0, .25)) if k >= 0 else around(d, q * 2.09); L = r.uniform(.0125, .0175) * (1.05 - .25 * u); g = np.clip(u ** 2 * r.uniform(.1, 1.), 0, 1)
            t.leaf(p, o + d * (.55 + .5 * u), Z + d * .5 + r.normal(0, .2, 3), L, L * r.uniform(.52, .62), OVAL, mix(mix((.125, .215, .085), (.21, .32, .115), r.random()), (.40, .50, .17), g), (.40, .48, .24), .05, r.normal(.35, .2), .35, vein=.12, rough=.30, nu=7, wide=(-1, -.55, -.08, .08, .55, 1))
    ways = []
    for k in range(15): a = 1.1 * (2 * (k + r.uniform(.1, .9)) / 15 - 1); z = r.uniform(-.4, .8); d = V(math.sin(a), math.cos(a), z); w = t.way(V(.010 * a, r.uniform(-.004, .016), -.012 + .01 * z), d, r.uniform(.048, .078) * (1 - .25 * abs(a)), 7, .05, .05); t.stem(w, .0010, .0006, (.38, .36, .20)); ways.append(w)
    for w in ways:
        k = 0
        for p, d, u in t.along(w, .0068, .12): leaf(p, d, k, u); k += 1
        leaf(w[-1], unit(w[-1] - w[-2]), -1, 1.)
    return t
def bark():
    """grey-brown wood for the stems that show through a thin hedge; fills its tile, repeats along the stem"""
    t = Twig(.05, 47); r = t.r; y = np.linspace(-.002, .052, 90); x = np.linspace(-.026, .026, 60); X, Y = np.meshgrid(x, y); q = np.zeros_like(X)
    for k in range(40): a, b, c = r.uniform(-.025, .025), r.uniform(.0006, .0022), r.uniform(0, 6.3); q += r.uniform(-.0009, .0005) * np.exp(-((X - a - .0012 * np.sin(Y * 2 * math.pi / .05 + c)) / b) ** 2)
    C = np.ones(X.shape + (4,)); C[..., :3] = np.array((.42, .35, .29)) * (1 + q[..., None] * 420) * (1 + r.normal(0, .05, X.shape + (1,))); C[..., 3] = .85; t.grid(np.stack([X, Y, q], -1), C); return t
def scales(t, w, tone, lo, hi, tip, L0=.0055):
    """a thread of a cypress or juniper: tiny scales pressed to the twig, the last ones light"""
    r = t.r; t.stem(w, .0010, .0005, mix(lo, hi, .3)); k = 0
    for p, d, u in t.along(w, .0017, .0):
        k += 1
        for q in (0, 1): o = around(d, k * 1.05 + q * math.pi + r.normal(0, .25)); t.leaf(p, o * .50 + d, o + Z * .3, r.uniform(.7, 1.1) * L0 * (1 - .25 * u), .0014, NEEDLE, mix(mix(lo, hi, r.random()), tip, np.clip(tone * u ** 1.5 + r.normal(0, .10), 0, 1)), None, 0, .0, vein=0, rough=.60, blot=.10, nu=3, wide=(-1, 0, 1))
def plume(size, seed, lo, hi, tip, gap, reach, droop, side=.8, lace=1.):
    """a feathered spray: threads in two rows from side twigs in two rows, everything bending over at its end"""
    t = Twig(size, seed); r = t.r; D = V(0, -droop, 0); m = t.way(V(0, -.008, 0), V(0, 1, .12), size * .88, 16, .045); t.stem(m, .0026, .0010, (.36, .26, .17)); S = 1
    for p, d, u in t.along(m, gap, .05, .97):
        S = -S; L = size * reach * ((1 - u) ** .7 + .13) * r.uniform(.55, 1.15); b = t.way(p, V(S * side * r.uniform(.6, 1.1), .72, r.normal(.10, .28)), L, 9, .07, .02, D * .10); scales(t, b, r.uniform(.2, 1), lo, hi, tip); T = S
        for q, e, x in t.along(b, .0068 / lace, .10, .94): T = -T; f = unit(e + around(e, 0 if T > 0 else math.pi) * .80 + r.normal(0, .14, 3)); scales(t, t.way(q, f, L * .36 * (1 - x) + .011, 5, .07, .02, D * .10), r.uniform(.2, 1), lo, hi, tip)
    scales(t, m[9:], .8, lo, hi, tip); return t
def cedar(): return plume(.24, 51, (.13, .205, .15), (.23, .33, .22), (.40, .47, .25), .0100, .40, .35)      # the loose blue-green cypresses by the kiosk (530)
def cedartip(): return plume(.17, 53, (.15, .235, .165), (.27, .38, .24), (.46, .53, .28), .0085, .34, .9, .55)
def seagreen(): return plume(.18, 55, (.13, .25, .14), (.25, .40, .21), (.42, .53, .27), .0078, .36, .15, .75, 1.1)      # the spreading juniper over the tiled wall (832)
def variegated():
    """four small pictures in one: a rosette seen from above, two side shoots and a single leaf. Long oval leaves, dull green with a narrow cream margin, in whorls at the ends of the shoots (534, 530, 1700)"""
    t = Twig(.32, 57); r = t.r
    def one_leaf(p, d, up, L, k=.33, curl=.3, dim=1.):
        g = r.random(); mid = mix((.30, .43, .15), (.42, .55, .21), g) * dim; pale = mix((.66, .74, .36), (.78, .83, .50), r.random()) * dim; t.leaf(p, d, up, L, L * r.uniform(k - .03, k + .05), ELLIPTIC, mid, mix(mid, (.62, .70, .42), .55), .16, curl, .05, r.normal(0, .22), .22, 0, pale, 0, .38, blot=.07, nu=16, rim=.75, wide=(-1, -.80, -.66, -.30, -.07, 0, .07, .30, .66, .80, 1))
    def whorl(p, axis, up, L, n, lift, turn0):      # leaves all round the end of a shoot, the younger inside smaller and steeper
        for ring, (m, k, l) in enumerate(((n, 1., lift), (max(3, n - 3), .72, lift + .55), (3, .42, lift + 1.1))):
            for q in range(m): o = around(axis, turn0 + ring * .5 + q * 2 * math.pi / m + r.normal(0, .16)); one_leaf(p + axis * (.004 * ring), unit(o + axis * (l + r.normal(0, .10))), axis + r.normal(0, .12, 3), L * k * r.uniform(.84, 1.12), curl=r.uniform(.15, .55), dim=1. - .06 * (2 - ring))
    whorl(V(-.080, .238, .0), unit(V(.10, -.12, 1)), Z, .068, 8, .10, .3)
    for x, y, s, sd in ((.080, .163, 1., 1), (-.080, .003, 1., -1)):      # shoots from the side
        w = t.way(V(x, y, 0), V(.10 * sd, 1, .10), .092, 9, .05, .03); t.stem(w, .0016, .0009, (.42, .38, .24))
        for k, (p, d, u) in enumerate(t.along(w, .017, .30, .86)):
            for q in (0, 1): o = around(d, k * 1.9 + q * math.pi + r.normal(0, .3)); one_leaf(p, unit(o * (1.1 - .3 * u) + d * .35 - V(0, .10, 0)), d + Z * .7, .050 * r.uniform(.8, 1.1), curl=.4, dim=.72 + .2 * u)
        whorl(w[-1], unit(w[-1] - w[-2] + Z * .55), Z, .056, 7, .20, .8 * sd)
    one_leaf(V(.080, .006, 0), V(0, 1, 0), Z, .148, .36, .10); return t
def kale():
    """a bunch of curly leaves out of one crown: the rows of the kitchen garden (530)"""
    t = Twig(.24, 61); r = t.r
    for k in range(13):
        a = 1.15 * (2 * (k + .5) / 13 - 1) + r.normal(0, .08); w = t.way(V(.012 * a, -.01, r.uniform(-.02, .02)), V(math.sin(a), math.cos(a), r.normal(.15, .3)), r.uniform(.10, .19) * (1 - .3 * abs(a)), 9, .05, .0, V(0, -.03, 0)); t.stem(w, .0024, .0012, (.52, .60, .32)); c = mix((.24, .42, .13), (.42, .58, .20), r.random())
        for p, d, u in t.along(w, .0105, .28):
            for S in (-1, 1):
                for j in range(2): o = around(d, (0 if S > 0 else math.pi) + r.normal(0, .5)); L = r.uniform(.018, .032) * math.sin(math.pi * min(1, .22 + .8 * u)) ** .5; t.leaf(p, o + d * r.uniform(.2, .9), Z + r.normal(0, .45, 3), L, L * r.uniform(.7, .95), OBOVATE, c * r.uniform(.8, 1.15), c * 1.2, .35, r.normal(.3, .9), .4, r.normal(0, .5), .2, 5, None, 5, .55, nu=15)
    return t
def lettuce():
    """broad upright leaves of chard, pale green ribs"""
    t = Twig(.22, 63); r = t.r
    for k in range(9): a = .95 * (2 * (k + .5) / 9 - 1) + r.normal(0, .1); d = V(math.sin(a), math.cos(a), r.normal(.1, .25)); L = r.uniform(.11, .18) * (1 - .25 * abs(a)); c = mix((.27, .46, .14), (.46, .64, .22), r.random()); w = t.way(V(.01 * a, -.01, 0), d, L * .35, 4, .03); t.stem(w, .0042, .0030, (.72, .76, .52)); t.leaf(w[-1], d, Z + r.normal(0, .4, 3), L * .75, L * r.uniform(.38, .50), OBOVATE, c, c * 1.15, .35, r.normal(.7, .4), .1, r.normal(0, .4), .32, 8, None, 3, .50, nu=30)
    return t
def deadstalk():
    """thin brown stalks with withered leaves and seed heads left standing over the winter"""
    t = Twig(.42, 65); r = t.r
    for a, L in ((-.42, .30), (-.20, .37), (-.05, .40), (.12, .36), (.30, .33), (.50, .26)):
        w = t.way(V(.01 * a, -.01, 0), V(math.sin(a), math.cos(a), r.normal(0, .15)), L, 14, .05); c = mix((.50, .38, .26), (.36, .26, .18), r.random()); t.stem(w, .0020, .0009, c); ways = [w]
        for p, d, u in t.along(w, .026, .25): b = t.way(p, around(d, r.uniform(0, 6.3)) * .7 + d * .8, r.uniform(.03, .085) * (1.15 - u), 5, .10); t.stem(b, .0009, .0005, c); ways.append(b)
        for x in ways:
            for p, d, u in t.along(x, .020, .3):
                if r.random() < .45: continue
                e = mix((.52, .36, .24), (.34, .20, .15), r.random()); t.leaf(p, around(d, r.uniform(0, 6.3)) + V(0, -.5, 0), Z + r.normal(0, .5, 3), r.uniform(.014, .030), r.uniform(.006, .012), ELLIPTIC, e, e * 1.15, .4, r.normal(1.2, .8), 0, r.normal(0, 1.), .2, 0, None, 0, .8, nu=8, wide=(-1, -.4, 0, .4, 1))
            p = x[-1]; [t.leaf(p, unit(x[-1] - x[-2]) + r.normal(0, .5, 3), Z + r.normal(0, .3, 3), r.uniform(.005, .011), .003, LANCE, (.42, .29, .19), None, vein=0, rough=.8, nu=4, wide=(-1, 0, 1)) for _ in range(7)]
    return t
def fallen():
    """one withered oval leaf, curled: what lies on hedges and beds in December"""
    t = Twig(.07, 67); t.leaf(V(0, .002, 0), V(.06, 1, 0), Z, .064, .037, ELLIPTIC, (.62, .47, .26), (.66, .53, .34), .35, .9, .2, .35, .16, 6, None, 0, .75, tip=(.46, .29, .16), nu=40); return t
def one(L, k, f, col, back, seed, **o):
    """a single leaf for the outermost shoots, which are modelled leaf by leaf; the picture is as high as the leaf"""
    def go(): t = Twig(L, seed); t.leaf(V(0, .004 * L, 0), V(0, 1, 0), Z, L * .985, L * k, f, col, back, curl=.12, blot=.03, nu=40, **o); return t
    return go
TILES = {"yew": yew_loose, "yewclip": yew_clipped, "box": box, "holly": holly, "laurel": laurel, "rhodo": rhodo, "azalea": azalea, "leucothoe": leucothoe, "juniper": juniper, "hydrangea": hydrangea, "golden": golden, "barberry": barberry,
    "yewtuft": yewtuft, "yewface": yewface, "boxtuft": boxtuft, "bark": bark, "cedar": cedar, "cedartip": cedartip, "seagreen": seagreen, "variegated": variegated, "kale": kale, "lettuce": lettuce, "deadstalk": deadstalk, "fallen": fallen,
    "rose": rose, "leaf_laurel": one(.055, .52, OBOVATE, (.24, .385, .125), None, 31, fold=.2, veins=6, vein=.25, rough=.27), "leaf_rhodo": one(.11, .33, ELLIPTIC, (.17, .275, .115), None, 32, fold=.12, cup=.25, veins=9, vein=.32, rough=.30), "leaf_holly": one(.044, .56, ELLIPTIC, (.12, .20, .095), None, 33, fold=.1, cup=.25, vein=.30, spines=4, rough=.20)}
# ---- drawing --------------------------------------------------------------------------------------------------------------
def normals(P, close):
    e = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if close else P; a, b = np.gradient(P, axis=0), np.gradient(e, axis=1); b = b[:, 1:-1] if close else b; n = np.cross(b, a); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
def finer(n, m): x = np.linspace(0, n - 1, m); i = np.minimum(x.astype(int), n - 2); w = np.zeros((m, n), np.float32); w[np.arange(m), i] = 1 - (x - i); w[np.arange(m), i + 1] = x - i; return w
def draw(t, deep=1.35):
    """colour, normal with roughness, alpha at PX pixels"""
    k = PX / t.size; zb = np.full(PX * PX, -9., np.float32); buf = np.zeros((PX * PX, 7), np.float32); hold = []; many = 0
    def flush():
        nonlocal many
        if not hold: return
        q = np.concatenate(hold); hold.clear(); many = 0; ix, iy = np.floor(q[:, 0]).astype(int), np.floor(q[:, 1]).astype(int); ok = (ix >= 0) & (ix < PX) & (iy >= 0) & (iy < PX); q, at = q[ok], (iy * PX + ix)[ok]; ok = q[:, 2] > zb[at]; q, at = q[ok], at[ok]; o = np.argsort(q[:, 2], kind="stable"); zb[at[o]] = q[o, 2]; buf[at[o]] = q[o, 3:]
    for P, C, close in t.g:
        N = normals(P, close)
        if close: P, C, N = (np.concatenate([e, e[:, :1]], 1) for e in (P, C, N))
        a, b = P.shape[:2]; la, lb = (np.linalg.norm(np.diff(P[..., :2], axis=x), axis=-1).sum(x).max() * k for x in (0, 1)); A, B = finer(a, max(a, int(la * 1.7) + 2)), finer(b, max(b, int(lb * 1.7) + 2)); G = np.concatenate([P, C, N], -1).astype(np.float32); G = np.einsum("ia,abk,jb->ijk", A, G, B, optimize=True).reshape(-1, 10)
        n = G[:, 7:] * np.where(G[:, 9:] < 0, -1, 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); hold.append(np.column_stack([G[:, 0] * k + PX / 2, PX - 1 - G[:, 1] * k, G[:, 2], G[:, 3:7], n])); many += len(G)
        if many > 900000: flush()
    flush(); z = zb.reshape(PX, PX); full = z > -8; occ = np.zeros((PX, PX), np.float32); tot = 0; e = np.arange(0, PX)
    for r in (.012, .03, .07):
        for j in range(12): x = (j + r * 40) * 2 * math.pi / 12; dx, dy = int(round(math.cos(x) * r * PX)), int(round(math.sin(x) * r * PX)); q = np.roll(z, (dy, dx), (0, 1)); h = (q - z) / (r * t.size); w = 1.25 if dy > 0 else .8; occ += w * np.where((q > -8) & full, np.clip(h * 1.6 - .1, 0, 1) * np.clip(2.6 - h * .5, 0, 1), 0); tot += w      # what lies above throws the longer shade
    buf = buf.reshape(PX, PX, 7); shade = np.clip(1 - deep * cv2.GaussianBlur(occ / tot, (0, 0), 2.), .16, 1) ** 1.15; c = buf[..., :3] * shade[..., None]; n = np.dstack([buf[..., 4] * .5 + .5, buf[..., 5] * .5 + .5, buf[..., 3]]); return c, n, full.astype(np.float32)
def smaller(c, n, a):
    f = PX // KEEP; m = lambda q: q.reshape(KEEP, f, KEEP, f, -1).mean((1, 3)); w = m(a[..., None]); return m(c * a[..., None]) / np.maximum(w, 1e-4), m(n * a[..., None]) + np.array((.5, .5, .6)) * (1 - w), w[..., 0]
def spread(c, a):
    """carry the leaf colour into the empty part of the picture, so that its small copies stay green to the edge"""
    lv = [(c * a[..., None], a)]
    while lv[-1][1].shape[0] > 1: p, q = lv[-1]; h = q.shape[0] // 2; lv.append((p.reshape(h, 2, h, 2, 3).mean((1, 3)), q.reshape(h, 2, h, 2).mean((1, 3))))
    f = lv[-1][0] / max(1e-4, float(lv[-1][1].mean()))
    for p, q in lv[-2::-1]: f = f.repeat(2, 0).repeat(2, 1); k = np.minimum(1, q * 4)[..., None]; f = f * (1 - k) + p / np.maximum(q, 1e-4)[..., None] * k
    return f
BROAD = {"laurel", "rhodo", "holly", "leaf_laurel", "leaf_rhodo", "leaf_holly", "box"}
def grade(c, k, t):
    """lighter by k, and the greens greyed towards blue: every leaf in the open carries a little of the sky"""
    c = 1 - (1 - np.clip(c, 0, 1)) ** k; d = np.maximum(0, c[..., 1:2] - np.minimum(c[..., 0:1], c[..., 2:3])) * (c[..., 1:2] > c[..., 0:1]); return c * np.array((1.04, .99, 1.10)) + d * np.array((.24, 0, .40) if t in BROAD else (.07, 0, .30))
GAIN = {"yew": 1.95, "yewclip": 1.95, "box": 1.75, "juniper": 1.45, "hydrangea": 1.2, "golden": 1.7, "barberry": 2.6, "azalea": 1.95, "rose": 1.45, "leucothoe": 1.5, "yewtuft": 1.6, "yewface": 1.6, "boxtuft": 1.55, "bark": 1., "cedar": 1.35, "cedartip": 1.35, "seagreen": 1.35, "variegated": 1.15, "kale": 1.2, "lettuce": 1.2, "deadstalk": 1.1, "fallen": 1.}      # how much lighter than written above, 1 - (1 - c) ^ k: leaves in the open are paler and duller than a single leaf looks; fitted to the beds of the film
SETS = {"leaf15_ever": ("yew", "yewclip", "box", "holly"), "leaf16_leafy": ("laurel", "rhodo", "azalea", "leucothoe"), "leaf17_winter": ("juniper", "hydrangea", "golden", "barberry"), "leaf18_one": ("leaf_laurel", "leaf_rhodo", "leaf_holly", "rose"),
    "leaf33_tuft": ("yewtuft", "yewface", "boxtuft", "bark"), "leaf34_conifer": ("cedar", "cedartip", "seagreen", "variegated"), "leaf35_garden": ("kale", "lettuce", "deadstalk", "fallen")}
if __name__ == "__main__":
    for name, tiles in SETS.items():
        todo = [t for t in tiles if not sys.argv[1:] or t in sys.argv[1:]]; other = f"leaf{int(name[4:6]) + (3 if name > 'leaf2' else 4)}{name[6:]}_n"
        if not todo: continue
        C, N = (cv2.imread(f"{OUT}/{f}.png", cv2.IMREAD_UNCHANGED) if len(todo) < 4 else None for f in (name, other)); C = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if C is None else C; N = np.zeros((KEEP * 2, KEEP * 2, 4), np.uint8) if N is None else N
        for t in todo:
            c, n, a = smaller(*draw(TILES[t]())); i = tiles.index(t); y, x = (i >> 1) * KEEP, (i & 1) * KEEP; put = lambda P, q, b: P.__setitem__((slice(y, y + KEEP), slice(x, x + KEEP)), (np.clip(np.dstack([q[..., ::-1], b]), 0, 1) * 255 + .5).astype(np.uint8)); put(C, spread(grade(c, GAIN.get(t, 1.35), t), a), np.clip(a * 1.12, 0, 1)); put(N, n, np.ones_like(a)); print(f"{name} {t}: covered {a.mean():.2f}", flush=True)
        cv2.imwrite(f"{OUT}/{name}.png", C); cv2.imwrite(f"{OUT}/{other}.png", N)
