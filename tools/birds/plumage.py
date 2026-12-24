"""Which colour lies where on which bird. Places on the body are given in the units the outlines of species.py were read in (x ahead, z down) or by ring t and angle f (0 back .. pi belly). Colours are written as sRGB and used linear."""
import numpy as np
from shape import smooth
def C(h): v = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.; return np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def mix(a, b, k): k = np.asarray(k, float)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
def cloud(P, f=6., seed=3): return P["n"][.7 if f > 12 else 2.2 if f > 4 else 6.] * .5      # wobble for uneven borders
def poly(P, pts, soft=.6, rough=.35):      # inside of an outline: 1, outside 0; soft and rough in mm
    x, z = P["x"], P["z"]; d = np.full(x.shape, 1e9); ins = np.zeros(x.shape, bool); pts = np.asarray(pts, float); x = x + cloud(P, 14) * rough * P["k"]
    for a, b in zip(pts, np.roll(pts, -1, 0)):
        e = b - a; q = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - q * e[0], z - a[1] - q * e[1])); c = (a[1] > z) != (b[1] > z); ins ^= c & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1e-9) + a[0])
    return smooth(-soft, soft, np.where(ins, d, -d) / P["k"])
class Plum:
    dark = 1.; rough = .62; sheen = 0.; scute = 0; under = (*C("9a9a98"), .55); iris = (C("2a1a12"), C("140c08"), .55); lid = (C("3a3a3a"), C("4a4a48")); leg = (C("8a5a4a"), C("d8b8a8")); claw = C("2a2422"); feather_mm = (1.6, 8.); irid = 0; soft = .45
    def __init__(s, k): s.k = k      # units a millimetre
    def body(s, P): P["k"] = s.k; c, g = s.skin(P); return c, np.broadcast_to(g, P["x"].shape).astype(np.float32), np.full(P["x"].shape, s.rough, np.float32)
    def size(s, P): a, b = s.feather_mm; return (a + (b - a) * smooth(2, 13, P["t"])).astype(np.float32)
    def edge(s, P): return (.35 + .65 * smooth(6, 12, P["t"]) * smooth(2.4, 1.2, P["f"])).astype(np.float32)
    def strand(s, P): return np.ones_like(P['x'])      # how much loose ends of barbs streak it
    def flow(s, P): return (.30 * smooth(9, 14, P["t"]) * np.sin(P["f"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl): return c
    def shaft(s, n, c): return c * .55
    def quill(s, n, x, y, rel, side, edge, rng): raise NotImplementedError
    def covert(s, n, c, q, e): return c
    def bill(s, a, v, n1, n2): c = np.broadcast_to(C("3a3634"), a.shape + (3,)) * (1 + .15 * n2 + .06 * n1)[..., None]; return c, .34 + .05 * n1, 0 * a
class Pigeon(Plum):
    slant = -.10
    feather_mm = (2.4, 15); iris = (C("e0560f"), C("b8280c"), .43); lid = (C("6f6a68"), C("8f8b88")); leg = (C("c4423e"), C("e8b4aa")); claw = C("2b2726"); irid = 1; dark = .9
    head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "56606c 4c5560 666f7c 7f8893 a9b0b8 8d95a1 202328 55565b 68717d 212429".split()); check = 0; under = (*C("c9ccd0"), .62); white = 0
    def skin(s, P):
        t, f = P["t"] + cloud(P, 5) * .25, P["f"]; c = mix(s.head, s.neck, smooth(5, 7.5, t)); c = mix(c, s.breast, smooth(10.2, 11.8, t)); c = mix(c, s.belly, smooth(11.5, 15.5, t + 1.5 * smooth(2, 3, f))); c = mix(c, s.shield, smooth(11.5, 12.6, t) * smooth(1.35, .95, f)); c = mix(c, s.rump, smooth(15.2, 16.6, t) * smooth(1.9, 1.2, f)); c = mix(c, s.tail, smooth(17.6, 18.6, t))
        if s.white: c = mix(c, C("e4e4e2"), s.pied(P))
        g = smooth(5.6, 7.4, t) * smooth(12.0, 10.4, t); return c, g * (.75 + .25 * cloud(P, 30, 5)).clip(0, 1) * (1 - (s.pied(P) if s.white else 0))
    def pied(s, P): return np.clip(smooth(.25, .5, cloud(P, 2.2, 9) + .9 * smooth(3.2, 1.2, P["t"])) + 0, 0, 1)
    def edge(s, P): t = P["t"]; return (.30 + .55 * smooth(5, 8, t) - .45 * smooth(10, 12, t) + .1 * smooth(13, 16, t)).astype(np.float32)
    def size(s, P): t = P["t"]; return (2.2 + 4.5 * smooth(4, 8, t) + 8 * smooth(9, 13, t)).astype(np.float32)
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); g = 0 * x; r = .58 * one; k = n[0]; j = .010 * np.sin(y * 9 + 5 * x) + s.slant * y
        if k == "P" and n != "PC": c = mix(s.flight, s.flight * .62, smooth(.45, 1, x)); c = mix(c, s.shield * .95, .55 * smooth(.62, .1, x) * (side < 0)); c = mix(c, s.flight * 1.8, .35 * smooth(.10, .0, edge) * (side < 0))
        elif k in "ST" and n[:2] != "SC": lo, hi = {"S": (.63, .90), "T": (.69, .90)}[k]; b = smooth(lo - .02, lo + .02, x + j) * smooth(hi + .02, hi - .02, x + j); c = mix(s.shield, s.bar, b); c = mix(c, s.flight * 1.15, smooth(hi, hi + .05, x) * (.75 if k == "S" else .45)); c = mix(c, s.bar, .85 * smooth(.62, .70, x) * smooth(.75, .7, s.check * -1 + 1) if s.check > .8 else 0 * x)
        elif k == "R": b = smooth(.80, .825, x + j) * smooth(.965, .94, x); c = mix(s.tail, s.tailband, b); c = mix(c, s.tail * .8, smooth(.95, .97, x)); c = mix(c, C("dfe2e4"), smooth(.60, .75, rel) * (side < 0) * smooth(.78, .72, x)) if n == "R6" else c
        elif n[:2] == "GC": b = smooth(.24, .30, x + j) * smooth(.755, .725, x + j); c = mix(s.shield, s.bar, b)
        elif n == "PC": c = mix(s.shield, s.flight, .55 * one)
        elif n in ("UT",): c = mix(s.rump, s.tail, .4 * one)
        elif n in ("UV",): c = s.belly * one[..., None]
        elif n == "AL": c = s.flight * one[..., None]
        else: c = mix(s.shield, s.shield * .90, smooth(.95, .4, x))
        if s.check and (n[:2] in ("MC", "LC", "SC", "GC")):      # dark with two pale notches at the end, more or less of it
            a = np.abs(y); notch = smooth(.30, .12, np.hypot((x - .90) / .34, (a - .62) / .52) - .55); tip = smooth(.94, .97, x) * .5; d = s.check * (1 if n[:2] != "SC" else .9); c = mix(s.shield, s.bar * 1.25, np.clip(1 - np.maximum(notch, tip) * (1.25 - .55 * (d > .8)), 0, 1) * min(1, d + .1))
        c = mix(c, c * 1.12 + .01, .8 * smooth(.09, .02, edge)); 
        if s.white and n in ("P10", "P8", "P6", "R3", "SC1", "MC2", "GC2", "LC2"): c = mix(c, C("e6e6e3"), one * .95)
        return c, g, r
    def sheet(s, n, a, v):
        if n == "UNDER": return np.broadcast_to(C("dcdee0"), a.shape + (3,)) * 1.
        return mix(s.shield, s.bar * 1.2, .75 * s.check * (.5 + .5 * np.sin(a * 60) * np.sin(v * 25)))
    def bill(s, a, v, n1, n2):
        c = mix(C("4c4a4c"), C("2d2b2d"), smooth(.3, .9, a)); w = smooth(.50, .40, a + .02 * n2 + .25 * v) * smooth(.46, .38, v); c = mix(c, C("dcd8d2"), w); slit = np.exp(-((v - .40) / .03) ** 2) * smooth(.18, .25, a) * smooth(.50, .42, a); c = c * (1 - .85 * slit[..., None]); return c * (1 + .06 * n2)[..., None], .5 - .12 * smooth(.3, .5, a) + .2 * w, .10 * w * n1 * .3
class PigeonCheck(Pigeon): check = .75
class PigeonDark(Pigeon): check = 1.; head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "363b42 30353c 3b4048 464b53 5a6068 6a7079 1f2226 34363a 3b4047 1c1e21".split())
class PigeonRed(Pigeon): head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "8a6a5e 7c5448 8d6a5f a89a94 cbc5c0 bdb3ad 7e4636 a0938c b4aaa5 8f8078".split()); iris = (C("e0700f"), C("b8380c"), .43); check = .55
class PigeonPied(Pigeon): white = 1; check = .4
class SparrowM(Plum):
    feather_mm = (1.1, 7.); leg = (C("9a6a50"), C("c9a48c")); claw = C("3a2c26"); lid = (C("1c1816"), C("2a2420")); iris = (C("24140c"), C("140b07"), .62); under = (*C("aaa59c"), .6); male = 1
    crown, ruf, cheek, black, breast, belly, mantle, rump, buff, wing = map(C, "716c65 6b3a24 b3ada0 191614 9a8f7c b1a896 865c3a 7d7263 b18d62 332b26".split())
    def skin(s, P):
        t, f, x, z = P["t"] + cloud(P, 7) * .18, P["f"], P["x"], P["z"]; c = mix(s.breast, s.belly, smooth(9, 14, t + smooth(1.8, 3, f) * 2)); back = smooth(1.45, .95, f + .1 * cloud(P, 9)); c = mix(c, s.mantle, back * smooth(6.6, 8.0, t) * smooth(13.6, 12.4, t)); c = mix(c, s.rump, back * smooth(12.6, 13.6, t))
        c = mix(c, s.crown * .95, smooth(7.9, 6.6, t) * smooth(1.9, 1.2, f) * smooth(4, 5.5, t))
        if s.male:
            c = mix(c, s.cheek, poly(P, [(662, 192), (600, 184), (575, 212), (562, 262), (585, 292), (640, 280), (655, 236)], 1.4)); c = mix(c, s.crown, smooth(6.0, 5.2, t) * smooth(1.15, .80, f)); r = poly(P, [(652, 148), (610, 146), (582, 158), (548, 205), (536, 246), (552, 262), (572, 252), (578, 212), (596, 190), (616, 176), (636, 160)], .55); c = mix(c, s.ruf, r)
            m = poly(P, [(705, 150), (672, 153), (640, 160), (616, 168), (612, 180), (628, 190), (660, 194), (672, 200), (705, 204)], .35, .2); bib = smooth(2.02, 2.28, f + .16 * cloud(P, 16)) * smooth(9.4, 5.0, t + 1.4 * smooth(2.9, 2.0, f)); bib = np.maximum(bib, poly(P, [(700, 196), (662, 196), (655, 232), (668, 262), (700, 262)], .5)); c = mix(c, s.black, np.maximum(m, np.clip(bib * 1.5, 0, 1))); c = mix(c, C("cfcac0"), .85 * poly(P, [(618, 162), (606, 166), (600, 172), (606, 173), (618, 168)], .22, .1))
        else:
            c = mix(c, C("a39880"), smooth(7.5, 6, t) * smooth(1.2, 2.2, f)); c = mix(c, C("7f7058"), smooth(7.4, 6.4, t) * smooth(1.25, .95, f)); c = mix(c, C("c9b48c"), poly(P, [(640, 158), (600, 156), (556, 190), (556, 206), (596, 178), (622, 170), (640, 168)], .6)); c = mix(c, C("6a5a44"), .8 * poly(P, [(622, 176), (590, 184), (560, 210), (566, 222), (600, 196), (620, 186)], .6))
        c = mix(c, C('76695a'), (.38 + .3 * cloud(P, 7)).clip(0, 1) * smooth(9.5, 12.5, t) * smooth(1.2, 1.5, f) * smooth(2.7, 2.1, f)); return c * (1 + .08 * cloud(P, 22, 6))[..., None], 0.
    def size(s, P): t = P["t"]; return (.9 + 2.3 * smooth(3, 8, t) + 3.4 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): t = P["t"]; return (.32 + .55 * smooth(6.6, 8, t) * smooth(1.45, 1.0, P["f"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl):
        t, f = P["t"][j, i], P["f"][j, i]
        if 6.8 < t < 13 and f < 1.25: ln = np.sin(f * 17 + .8 * np.sin(t * 1.3)) > -.15; k = smooth(.42 - .2 * np.clip(x, 0, 1), .16 - .1 * np.clip(x, 0, 1), np.abs(y)) * ln; c = mix(mix(c, s.buff, .5 * smooth(.25, .08, edge)), s.black, k * .92)
        elif t < 5.6 and f < 1.15: c = mix(c, c * .62, .6 * smooth(.3, .1, np.abs(y)))
        elif f > 1.9 and s.male and 4.5 < t < 9.5: c = mix(c, s.breast * 1.15, .55 * smooth(.22, .06, edge) * smooth(4.5, 7, t))
        return c
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); k = n[0]; dk = s.wing; e = smooth(.30, .10, edge); wide = smooth(.62, .30, edge); r = .60 * one; ruf = s.ruf * 1.25 if s.male else C("9a7350"); buff = s.buff
        if k == "P" and n != "PC": c = mix(dk, C("b08a5e"), .85 * smooth(.62, .85, rel) * (side < 0) * smooth(.98, .85, x)); c = mix(c, C("8d8578"), .4 * (side > 0) * smooth(.6, .1, x))
        elif k == "S" and n[:2] != "SC": c = mix(dk, mix(buff, ruf, .35 * one), .92 * smooth(.45, .80, rel) * (side < 0)); c = mix(c, buff, .7 * smooth(.10, .02, edge))
        elif k == "T": c = mix(dk * .8, mix(ruf, buff, smooth(.5, .95, x)), np.clip(smooth(.50, .72, rel) + smooth(.88, .95, x) * .9, 0, 1)); c = mix(c, C("dbc49c"), .6 * smooth(.10, .02, edge))
        elif k == "R": c = mix(C("463b32"), C("a08c70"), .75 * smooth(.62, .9, rel))
        elif n[:2] == "GC": c = mix(dk * .7, ruf, np.maximum(smooth(.12, .42, rel), .8 * smooth(.6, .85, x)) * .95); c = mix(c, buff * 1.1, .85 * smooth(.12, .04, edge))
        elif n[:2] == "MC": c = mix(dk * .7, C("e2dccf") if s.male else C("cdb894"), smooth(.60, .72, x + .1 * np.abs(y)))
        elif n[:2] == "LC": c = (ruf if s.male else C("8a7458")) * (one * (1 + .12 * (x - .5)))[..., None]
        elif n[:2] == "SC": c = mix(mix(s.mantle * 1.15, ruf, .5 * one) if s.male else s.mantle, s.black, smooth(.34, .16, np.abs(y + .05)) * smooth(.98, .85, x)); c = mix(c, buff * 1.25, .85 * smooth(.45, .8, rel) * (side > 0))
        elif n == "UT": c = s.rump * one[..., None]
        elif n == "UV": c = mix(s.belly, C("d5d0c4"), e)
        else: c = mix(dk, buff, .5 * e)
        return c, 0 * x, r
    def sheet(s, n, a, v): return np.broadcast_to(C("b9b2a4") if n == "UNDER" else (s.ruf * 1.2 if s.male else C("8a7458")), a.shape + (3,)) * 1. if n == "UNDER" else mix(mix(s.ruf * 1.2 if s.male else C("8a7458"), C("e2dccf") if s.male else C("cdb894"), smooth(.36, .42, v) * smooth(.52, .46, v) * smooth(.72, .6, a)), s.wing, .8 * smooth(.50, .56, v))
    def bill(s, a, v, n1, n2):
        if s.male: c = mix(C("4a4644"), C("2a2726"), smooth(.1, .8, a)); c = mix(c, C("b9964e"), .7 * smooth(.3, .05, a) * smooth(.42, .6, v))
        else: c = mix(C("c9a077"), C("7d5f49"), smooth(.35, 1, a) * smooth(.6, .2, v))
        c = c * (1 - .7 * np.exp(-((a - .16) / .05) ** 2 - ((v - .22) / .05) ** 2))[..., None]; return c * (1 + .05 * n2)[..., None], .36 + .04 * n1, 0 * a
class SparrowF(SparrowM): male = 0; mantle, rump, breast, belly, buff, wing, ruf = map(C, "8d7452 8a7c66 a89c86 bdb29d c4a678 40352c 8f6c4c".split()); leg = (C("a87860"), C("d0b09a"))
PLUMS = dict(pigeon=[("blue", Pigeon), ("check", PigeonCheck), ("dark", PigeonDark), ("red", PigeonRed), ("pied", PigeonPied)], sparrow=[("m", SparrowM), ("f", SparrowF)])
