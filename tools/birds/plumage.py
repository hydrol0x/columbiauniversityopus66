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
    def body(s, P): P["k"] = s.k; c, g = s.skin(P); r = np.maximum(s.rough, .80 - .10 * smooth(4, 10, P['t']) * smooth(2.2, 1.2, P['f'])); return c, np.broadcast_to(g, P["x"].shape).astype(np.float32), r.astype(np.float32)      # loose feathers of head and belly are dull, those of the back lie close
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
    head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "545e6a 4a535e 616a77 767f8a a0a7af 7b838f 1c1f24 55565b 68717d 212429".split()); check = 0; under = (*C("c9ccd0"), .62); white = 0
    def skin(s, P):
        t, f = P["t"] + cloud(P, 5) * .25, P["f"]; c = mix(s.head, s.neck, smooth(5, 7.5, t)); c = mix(c, s.breast, smooth(10.2, 11.8, t)); c = mix(c, s.belly, smooth(11.5, 15.5, t + 1.5 * smooth(2, 3, f))); c = mix(c, s.shield, smooth(11.5, 12.6, t) * smooth(1.35, .95, f)); c = mix(c, s.rump, smooth(15.2, 16.6, t) * smooth(1.9, 1.2, f)); c = mix(c, s.tail, smooth(17.6, 18.6, t))
        if s.white: c = mix(c, C("e4e4e2"), s.pied(P))
        g = smooth(5.6, 7.4, t) * smooth(12.0, 10.4, t); return c, g * (.75 + .25 * cloud(P, 30, 5)).clip(0, 1) * (1 - (s.pied(P) if s.white else 0))
    def pied(s, P): return np.clip(smooth(.1, .3, .8 * cloud(P, 2.2, 9) + 1.0 * smooth(3.2, 1.2, P["t"]) + .9 * smooth(11, 13, P["t"]) - .25) + 0, 0, 1)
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
        if s.white and (n[0] == "P" or n[:2] in ("SC", "LC", "R3")): c = mix(c, C("e6e6e3"), one * .95)
        return c, g, r
    def sheet(s, n, a, v):
        if n == "UNDER": return np.broadcast_to(C("dcdee0"), a.shape + (3,)) * 1.
        return mix(s.shield, s.bar * 1.2, .75 * s.check * (.5 + .5 * np.sin(a * 60) * np.sin(v * 25)))
    def bill(s, a, v, n1, n2):
        c = mix(C("4c4a4c"), C("2d2b2d"), smooth(.3, .9, a)); w = smooth(.50, .40, a + .02 * n2 + .25 * v) * smooth(.46, .38, v); c = mix(c, C("dcd8d2"), w); slit = np.exp(-((v - .40) / .03) ** 2) * smooth(.18, .25, a) * smooth(.50, .42, a); c = c * (1 - .85 * slit[..., None]); return c * (1 + .06 * n2)[..., None], .5 - .12 * smooth(.3, .5, a) + .2 * w, .10 * w * n1 * .3
class PigeonCheck(Pigeon): check = .75
class PigeonDark(Pigeon): check = 1.; head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "363b42 30353c 3b4048 464b53 5a6068 6a7079 1f2226 34363a 3b4047 1c1e21".split())
class PigeonRed(Pigeon): head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "80584a 744438 865c4f a08e87 c2b9b3 b09f97 74392a 97877f ab9e98 87766d".split()); iris = (C("e0700f"), C("b8380c"), .43); check = .55
class PigeonPale(Pigeon): head, neck, breast, belly, rump, shield, bar, flight, tail, tailband = map(C, "8f9196 7e8086 93959a a9abae c0c2c4 b3b5b7 6d5f58 96979a a5a7aa 86878a".split()); under = (*C('d4d5d6'), .6)
class PigeonPied(Pigeon): white = 1; check = .4
class SparrowM(Plum):
    feather_mm = (1.1, 7.); leg = (C("9a6a50"), C("c9a48c")); claw = C("3a2c26"); lid = (C("1c1816"), C("2a2420")); iris = (C("24140c"), C("140b07"), .62); under = (*C("aaa59c"), .6); male = 1
    crown, ruf, cheek, black, breast, belly, mantle, rump, buff, wing = map(C, "615c57 572b18 8a857b 0c0b0a 7a7163 8b8374 7a5233 72685a a68459 2e2622".split())
    def skin(s, P):
        t, f, x, z = P["t"] + cloud(P, 7) * .18, P["f"], P["x"], P["z"]; c = mix(s.breast, s.belly, smooth(9, 14, t + smooth(1.8, 3, f) * 2)); back = smooth(1.45, .95, f + .1 * cloud(P, 9)); c = mix(c, s.mantle, back * smooth(6.6, 8.0, t) * smooth(13.6, 12.4, t)); c = mix(c, s.rump, back * smooth(12.6, 13.6, t))
        c = mix(c, s.crown * .95, smooth(7.9, 6.6, t) * smooth(1.9, 1.2, f) * smooth(4, 5.5, t))
        if s.male:
            c = mix(c, s.cheek, poly(P, [(662, 192), (600, 184), (575, 212), (562, 262), (585, 292), (640, 280), (655, 236)], 1.4)); c = mix(c, s.crown, smooth(6.0, 5.2, t) * smooth(1.15, .80, f)); r = poly(P, [(652, 148), (610, 146), (582, 158), (548, 205), (536, 246), (552, 262), (572, 252), (578, 212), (596, 190), (616, 176), (636, 160)], .55); c = mix(c, s.ruf, r)
            c = mix(c, C('c4c0b6'), .75 * poly(P, [(668, 156), (650, 153), (638, 156), (644, 161), (666, 163)], .3, .3)); m = poly(P, [(705, 160), (684, 161), (668, 161), (650, 164), (636, 163), (618, 169), (613, 181), (630, 188), (652, 191), (664, 199), (672, 206), (705, 208)], .35, .2); bib = smooth(2.02, 2.28, f + .16 * cloud(P, 16)) * smooth(9.4, 5.0, t + 1.4 * smooth(2.9, 2.0, f)); bib = np.maximum(bib, poly(P, [(700, 196), (662, 196), (655, 232), (668, 262), (700, 262)], .5)); c = mix(c, s.black, np.maximum(m, np.clip(bib * 1.5, 0, 1))); c = mix(c, C("cfcac0"), .85 * poly(P, [(618, 162), (606, 166), (600, 172), (606, 173), (618, 168)], .22, .1))
        else:
            c = mix(c, C("76705f"), smooth(7.5, 6, t) * smooth(1.2, 2.2, f)); c = mix(c, C("554a3b"), smooth(7.4, 6.4, t) * smooth(1.25, .95, f)); c = mix(c, C("94845f"), poly(P, [(640, 158), (600, 156), (556, 190), (556, 206), (596, 178), (622, 170), (640, 168)], .6)); c = mix(c, C("6a5a44"), .8 * poly(P, [(622, 176), (590, 184), (560, 210), (566, 222), (600, 196), (620, 186)], .6))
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
        elif k == "R": c = mix(C("352b24"), C("8a7355"), .75 * smooth(.72, .95, rel))
        elif n[:2] == "GC": c = mix(dk * .7, ruf, np.maximum(smooth(.12, .42, rel), .8 * smooth(.6, .85, x)) * .95); c = mix(c, buff * 1.1, .85 * smooth(.12, .04, edge))
        elif n[:2] == "MC": c = mix(dk * .7, C("dcd6c9") if s.male else C("a5916f"), smooth(.80, .87, x + .1 * np.abs(y)))
        elif n[:2] == "LC": c = (ruf if s.male else C("8a7458")) * (one * (1 + .12 * (x - .5)))[..., None]
        elif n[:2] == "SC": c = mix(mix(s.mantle * 1.15, ruf, .5 * one) if s.male else s.mantle, s.black, smooth(.34, .16, np.abs(y + .05)) * smooth(.98, .85, x)); c = mix(c, buff * 1.25, .85 * smooth(.45, .8, rel) * (side > 0))
        elif n == "UT": c = s.rump * one[..., None]
        elif n == "UV": c = mix(s.belly, C("d5d0c4"), e)
        else: c = mix(dk, buff, .5 * e)
        return c, 0 * x, r
    def sheet(s, n, a, v): return np.broadcast_to(C("b9b2a4") if n == "UNDER" else (s.ruf * 1.2 if s.male else C("8a7458")), a.shape + (3,)) * 1. if n == "UNDER" else mix(mix(s.ruf * 1.2 if s.male else C("8a7458"), C("e2dccf") if s.male else C("cdb894"), smooth(.36, .42, v) * smooth(.52, .46, v) * smooth(.72, .6, a)), s.wing, .8 * smooth(.50, .56, v))
    def bill(s, a, v, n1, n2):
        if s.male: c = mix(C("77767a"), C("454345"), smooth(.1, .9, a) * smooth(.8, .2, v)); c = mix(c, C("a88b62"), .75 * smooth(.42, .6, v) * smooth(1.0, .2, a)); c = mix(c, C("b9964e"), .6 * smooth(.35, .1, a) * smooth(.3, .5, v))
        else: c = mix(C("c9a077"), C("7d5f49"), smooth(.35, 1, a) * smooth(.6, .2, v))
        c = c * (1 - .7 * np.exp(-((a - .16) / .05) ** 2 - ((v - .22) / .05) ** 2))[..., None]; return c * (1 + .05 * n2)[..., None], .36 + .04 * n1, 0 * a
class SparrowF(SparrowM): male = 0; mantle, rump, breast, belly, buff, wing, ruf = map(C, "5b4d3a 5a5044 716a5e 80796d 8d7857 2d2620 684d34".split()); leg = (C("a87860"), C("d0b09a"))
class Starling(Plum):      # late summer to winter: fresh feathers end in spots, white below and buff above
    feather_mm = (1.6, 9.); irid = 2; leg = (C("6d4238"), C("946a5c")); claw = C("241c1a"); lid = (C("121112"), C("1c1a1a")); iris = (C("1e120d"), C("0f0806"), .62); under = (*C("5d554d"), .5); spring = 0; base, wing, buff, white = map(C, "1a1a1d 2b2624 a5814f d9d3c4".split()); rough = .42
    def skin(s, P): t = P["t"]; c = mix(s.base, s.base * .8, cloud(P, 9)); return c, ((smooth(1.5, 4, t) * .95 * smooth(17, 15, t)) * (.52 + .55 * cloud(P, 3, 6) + .25 * cloud(P, 12, 6))).clip(0, 1)
    def size(s, P): t = P["t"]; return (1.9 + 3.4 * smooth(3, 8, t) + 5.4 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.75 * np.ones_like(P["t"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl):
        t, f = P["t"][j, i], P["f"][j, i]; top = f < 1.25 and t > 6; r = rng.random()
        if t > 5 and not top and r > .62: return c
        if s.spring and r > (.42 if top else .10) * (t > 6.5): return c
        w = .12 if t < 6 else .19; a = np.hypot((x - .90) / .11, y / w) if t < 6 or top else np.hypot((x - .90 + .4 * np.abs(y)) / .075, y / .27); return mix(c, s.buff * 1.15 if top else s.white, .92 * smooth(1.3, .7, a) * smooth(.3, 1.6, t) * (.6 + .4 * r))
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); line = smooth(.16, .05, edge); c = s.wing * one[..., None] * (1 + .15 * side * rel)[..., None]
        if n[:2] in ("LC", "MC"): c = mix(s.base * 1.05, s.buff, (.95 if not s.spring else .45) * smooth(.13, .04, edge) * smooth(.35, .8, x))
        elif n[:2] == "SC": c = mix(s.base, s.buff * 1.2, smooth(1.2, .7, np.hypot((x - .92) / .10, y / .35)) * (not s.spring))
        elif n == "UV": c = mix(s.base, s.white * .8, smooth(.2, .08, edge))
        elif n == "UT": c = s.base * one[..., None]
        else: c = mix(c, s.buff * 1.15, (1. if not s.spring else .6) * smooth(.24, .07, edge) * (1 if n[0] in "ST" or n[:2] == "GC" else (side < 0) * smooth(.95, .7, x)))
        return c, 0 * x, .42 * one
    def sheet(s, n, a, v): return np.broadcast_to(C("4f4842") if n == "UNDER" else s.base, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2):
        if s.spring: c = mix(C("8b98a0"), C("e0ab2c"), smooth(.02, .22, a))
        else: c = mix(C("4a4440"), C("2b2725"), smooth(0, .7, a)); c = mix(c, C("8f7a58"), .4 * smooth(.45, .7, v) * smooth(.5, 0, a))
        return c * (1 + .05 * n2)[..., None], .33 + .04 * n1, 0 * a
class StarlingSpring(Starling): spring = 1; leg = (C("a85a48"), C("d09a88"))
class Crow(Plum):
    feather_mm = (4., 22.); irid = 3; leg = (C("1b1a1b"), C("4a4848")); claw = C("121112"); lid = (C("131213"), C("1b1a1b")); iris = (C("2a1a10"), C("120a06"), .55); under = (*C("35353a"), .6); base = C("17191f"); rough = .44
    def skin(s, P): t = P["t"]; return mix(s.base, s.base * .85, cloud(P, 5)), smooth(2, 6, t) * (.55 + .5 * smooth(1.8, 1.1, P["f"]))
    def size(s, P): t = P["t"]; return (3.2 + 6 * smooth(3, 8, t) + 11 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.9 * smooth(5, 9, P["t"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl): return mix(c * 1.12, C('0e0d0d'), .75 * smooth(.20, .05, edge)) if P["t"][j, i] > 6 else c
    def quill(s, n, x, y, rel, side, edge, rng): one = np.ones_like(x); c = s.base * one[..., None] * (1 + .25 * rel * (side < 0))[..., None]; c = mix(c, C('0b0a0a'), .85 * smooth(.16, .04, edge)); c = mix(c, C('2a2c33'), .55 * smooth(.02, .06, edge) * smooth(.13, .08, edge) * (n[0] in 'PSTG')); return c, 0 * x, (.44 if n[0] in "PSTR" else .42) * one
    def sheet(s, n, a, v): return np.broadcast_to(C("2a2b30") if n == "UNDER" else s.base, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2): b = smooth(.36, .28, a + .04 * n2) * smooth(.5, .42, v); return mix(C("1c1b1c"), C("151415"), b) * (1 + .1 * n2)[..., None], .30 + .3 * b + .04 * n1, .3 * b * n1
class CardinalM(Plum):
    feather_mm = (1.6, 8.); male = 1; leg = (C("6e4a42"), C("a98478")); claw = C("2f2624"); lid = (C("1c1212"), C("241a18")); iris = (C("22100a"), C("120806"), .6); under = (*C("b5685a"), .55); red, back, wing, face = map(C, "7a3427 65473f 4c3a35 0b0a0a".split()); rough = .66
    def skin(s, P):
        t, f = P["t"] + cloud(P, 7) * .2, P["f"]; c = mix(s.red, s.red * 1.12, smooth(1.8, 2.8, f)); c = mix(c, s.back, .92 * smooth(1.62, 1.12, f + .15 * cloud(P, 8)) * smooth(5.4, 7.4, t) * smooth(16.5, 14, t)); c = mix(c, C("9c675c"), .42 * smooth(11, 14, t) * smooth(1.6, 2.3, f))
        m = poly(P, [(1078, 300), (1050, 303), (1024, 316), (998, 322), (990, 338), (996, 372), (1004, 402), (1000, 440), (1014, 466), (1036, 474), (1060, 455), (1080, 400)], 1.1, .5); return mix(c, s.face, m * (.96 if s.male else .55)) * (1 + .07 * cloud(P, 22, 6) + .13 * cloud(P, 5, 8) * smooth(6, 9, P['t']))[..., None], 0.
    def size(s, P): t = P["t"]; return (1.7 + 2.2 * smooth(3, 8, t) + 4.5 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.30 + .35 * smooth(6, 8, P["t"]) * smooth(1.5, 1.0, P["f"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl): return mix(c, C("8d7f78") if s.male else C("a8987e"), .5 * smooth(.14, .03, edge)) if P["t"][j, i] > 6.6 and P["f"][j, i] < 1.3 else c
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); w = s.wing; r = s.red
        if n[0] in "PST" and n != "PC" and n[:2] != "SC": c = mix(w * .60, r * .62, .68 * smooth(.35, .75, rel) * ((side < 0) | (n[0] == "T"))); c = mix(c, w * .4, .6 * smooth(.85, 1, x))
        elif n[0] == "R": r = r if s.male else C("96503c"); c = mix(r * .55, r * .85, smooth(.3, .8, rel) * (side < 0))
        elif n[:2] == "SC": c = mix(s.back, s.back * .8, x)
        elif n in ("UT", "UV"): c = r * .9 * one[..., None]
        else: c = mix(w * .9, r * .72, smooth(.35, .95, rel) * .62)
        return mix(c, C("9a7a70"), .25 * smooth(.08, .02, edge)), 0 * x, .62 * one
    def sheet(s, n, a, v): return np.broadcast_to(C("b8705f") if n == "UNDER" else s.wing, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2): c = mix(C("c25a42") if s.male else C("d2643c"), C("b0442e") if s.male else C("c85830"), a); return c * (1 + .05 * n2)[..., None], .40 + .04 * n1, 0 * a
class CardinalF(CardinalM):
    male = 0; red, back, wing, face = map(C, "7e6749 5f5340 74382a 25201e".split()); under = (*C("c08a78"), .5)
    def skin(s, P): c, g = CardinalM.skin(s, P); t, z = P["t"], P["z"]; return mix(c, C("a8402c"), .75 * smooth(262, 235, z + 10 * cloud(P, 9)) * smooth(5, 4, t)), g
class Jay(Plum):
    feather_mm = (2., 12.); leg = (C("26262a"), C("55555c")); claw = C("161616"); lid = (C("15151a"), C("1e1e24")); iris = (C("1a0f0a"), C("0d0705"), .62); under = (*C("8f979f"), .6); crest, back, blue, white, belly, black = map(C, "4a5f90 566690 274f8a a0a3a9 85878c 131419".split()); rough = .60
    def skin(s, P):
        t, f = P["t"] + cloud(P, 7) * .15, P["f"]; c = mix(s.belly, C("c2c2c6"), smooth(12, 15, t)); c = mix(c, s.back, smooth(1.85, 1.35, f + .15 * cloud(P, 6)) * smooth(4.2, 5.4, t)); c = mix(c, s.blue * 1.1, smooth(1.5, 1.1, f) * smooth(13.5, 15.5, t)); c = mix(c, s.white, smooth(5.4, 4.6, t))
        c = mix(c, s.crest, poly(P, [(776, 116), (745, 124), (722, 122), (700, 127), (676, 138), (640, 142), (600, 140), (600, 90), (770, 88)], .9)); c = mix(c, s.black, poly(P, [(775, 132), (764, 127), (752, 131), (736, 138), (712, 139), (692, 142), (668, 144), (666, 148), (690, 147.5), (712, 146), (738, 145), (765, 144)], .8, .5) * .9)
        n = poly(P, [(614, 134), (643, 149), (662, 154), (673, 173), (685, 200), (703, 230), (726, 254), (744, 266), (741, 275), (720, 260), (694, 233), (674, 203), (657, 175), (631, 153)], 1.25, 1.1); c = mix(c, s.belly * 1.1, .30 * (.5 + .5 * cloud(P, 9)).clip(0, 1) * smooth(5.4, 4.2, t)); return mix(c, s.black, n * .90) * (1 + .06 * cloud(P, 22, 6))[..., None], 0.
    def size(s, P): t = P["t"]; return (2. + 3.5 * smooth(3, 8, t) + 6 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.22 * np.ones_like(P["t"])).astype(np.float32)
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); k = n[0]; out = (side < 0); bars = lambda m, d: smooth(.10, .04, np.abs((x * m + .05 * y) % 1 - .5) * d); tip = smooth(.90, .94, x)
        if k == "P" and n != "PC": c = mix(C("2c3036"), s.blue * 1.15, out * smooth(.2, .5, rel))
        elif k in "ST" and n[:2] != "SC": c = mix(C("22252b") if k == "S" else s.blue, s.blue * 1.2, np.maximum(out, k == "T") * smooth(.1, .3, rel)); c = mix(c, s.black, bars(13, 1.) * smooth(.25, .4, x) * np.maximum(out, k == "T")); c = mix(c, s.white, tip)
        elif k == "R": c = mix(s.blue * 1.05, s.blue * 1.3, rel); c = mix(c, s.black, bars(14, 1.1) * smooth(.2, .35, x)); c = mix(c, s.white, smooth(.88, .91, x) * (.0 if n == "R1" else .95))
        elif n[:2] == "GC": c = mix(s.blue * 1.15, s.black, bars(6, .8)); c = mix(c, s.white, smooth(.84, .88, x))
        elif n[:2] in ("MC", "LC"): c = mix(s.blue * 1.05, s.black, .7 * bars(3, .9))
        elif n[:2] == "SC": c = s.back * one[..., None]
        elif n == "UV": c = s.white * one[..., None]
        elif n == "UT": c = s.blue * one[..., None]
        else: c = s.blue * one[..., None]
        return c, 0 * x, .55 * one
    def sheet(s, n, a, v): return np.broadcast_to(C("9aa0a8") if n == "UNDER" else s.blue, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2): return np.broadcast_to(C("1c1d20"), a.shape + (3,)) * (1 + .12 * n2)[..., None], .34 + .05 * n1, 0 * a
class Mocker(Plum):
    feather_mm = (1.6, 8.); leg = (C("2f2b29"), C("5f5954")); claw = C("191716"); lid = (C("44474b"), C("54575b")); iris = (C("8f7c34"), C("5c4a1c"), .60); under = (*C("8c8f93"), .45); grey, pale, wing, white = map(C, "55575a 8f9193 1b1b1d c3c4c3".split())
    def skin(s, P):
        t, f = P["t"] + cloud(P, 7) * .2, P["f"]; c = mix(s.grey, s.pale, smooth(1.5, 2.1, f + .1 * cloud(P, 8))); c = mix(c, C("bdbfbf"), smooth(1.75, 2.35, f + .12 * cloud(P, 7))); c = mix(c, s.pale * .95, smooth(6, 4.5, t) * smooth(1.6, 2.0, f)); c = mix(c, C("45484c"), .7 * poly(P, [(988, 220), (960, 222), (932, 222), (932, 230), (960, 232), (985, 233)], .6)); c = mix(c, C("adb0b2"), .45 * poly(P, [(985, 208), (950, 210), (900, 206), (890, 211), (930, 216), (975, 217)], .6)); return c * (1 + .07 * cloud(P, 22, 6))[..., None], 0.
    def size(s, P): t = P["t"]; return (1.5 + 2.2 * smooth(3, 8, t) + 4.2 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.25 * np.ones_like(P["t"])).astype(np.float32)
    def feather(s, c, x, y, j, i, P, rng, edge, sl): return c * (1 - .18 * smooth(.3, .05, np.abs(y)))[..., None] if P["f"][j, i] < 1.7 else c
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); k = n[0]; ln = smooth(.12, .04, edge)
        if k == "P" and n != "PC": c = mix(s.wing, C("93979b"), .5 * ln * (side < 0)); c = mix(c, s.white, smooth(.50, .44, x + .06 * rel))
        elif k in "ST" and n[:2] != "SC": c = mix(s.wing, C("999da1"), .85 * ln); c = mix(c, s.white, .8 * smooth(.95, .98, x))
        elif k == "R": c = mix(s.wing * .85, s.white, one * {"R1": 0, "R3": .0, "R6": 1.}.get(n, 0)); c = mix(c, s.white, smooth(.86, .92, x) * (n == "R3"))
        elif n == "PC": c = mix(s.white, s.wing, smooth(.85, .92, x))
        elif n[:2] == "GC": c = mix(s.wing, s.white, np.maximum(smooth(.90, .94, x), .25 * ln))
        elif n[:2] == "MC": c = mix(s.wing * 1.6, s.white, smooth(.84, .90, x))
        elif n[:2] in ("LC", "SC"): c = s.grey * .92 * one[..., None]
        elif n == "UV": c = s.white * one[..., None]
        else: c = s.grey * one[..., None]
        return c, 0 * x, .60 * one
    def sheet(s, n, a, v): return np.broadcast_to(C("bcbfc2") if n == "UNDER" else s.grey, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2): return mix(C("2a2826"), C("171615"), a) * (1 + .1 * n2)[..., None], .34 + .04 * n1, 0 * a
class YellowM(Plum):
    feather_mm = (1., 6.); male = 1; leg = (C("b08a78"), C("d8b8a8")); claw = C("6a5248"); lid = (C("1a1716"), C("262220")); iris = (C("1c100a"), C("0e0705"), .62); under = (*C("a5a184"), .55); olive, yellow, flank, belly, wing, mask, rim = map(C, "59472a b8800f 7a6950 93836a 45351f 0e0d0d 9c9da0".split())
    def skin(s, P):
        t, f = P["t"] + cloud(P, 7) * .15, P["f"]; c = mix(s.olive, s.flank, smooth(1.35, 1.75, f + .12 * cloud(P, 8))); c = mix(c, s.belly, smooth(2.3, 2.8, f)); c = mix(c, s.yellow, smooth(1.75, 2.05, f + .1 * cloud(P, 8)) * smooth(10.2, 7.8, t + .8 * cloud(P, 5, 4))); c = mix(c, s.yellow * .9, smooth(2.0, 2.5, f) * smooth(13.5, 15, t))
        if s.male: rim = poly(P, [(935, 278), (890, 246), (850, 232), (812, 238), (772, 275), (770, 330), (800, 384), (822, 384), (795, 330), (800, 290), (830, 262), (870, 256), (905, 270)], 1.0, .5); c = mix(c, s.rim, rim); m = poly(P, [(940, 285), (915, 268), (880, 252), (858, 252), (830, 268), (806, 292), (792, 322), (800, 362), (820, 384), (842, 372), (862, 356), (885, 340), (912, 316), (940, 306)], .5, .3); c = mix(c, s.mask, m * .97)
        else: c = mix(c, C("8a7a56"), smooth(3.8, 2.8, t) * smooth(2.2, 1.7, f)); c = mix(c, C("b8a678"), .6 * poly(P, [(885, 262), (845, 262), (825, 285), (840, 308), (868, 304), (880, 285)], .7))
        return c * (1 + .06 * cloud(P, 22, 6))[..., None], 0.
    def size(s, P): t = P["t"]; return (.9 + 1.4 * smooth(3, 8, t) + 2.8 * smooth(8, 12, t)).astype(np.float32)
    def edge(s, P): return (.18 * np.ones_like(P["t"])).astype(np.float32)
    def quill(s, n, x, y, rel, side, edge, rng):
        one = np.ones_like(x); ln = smooth(.35, .10, edge); up = C("80683a")
        if n in ("UV",): c = s.yellow * one[..., None]
        elif n[:2] in ("LC", "MC", "SC", "UT"): c = mix(s.olive, up, .5 * ln)
        elif n[0] == "R": c = mix(C("6d6638"), C("8f8840"), smooth(.4, .8, rel))
        else: c = mix(s.wing, up, .9 * ln * ((side < 0) | (n[0] == "T") | (n[:2] == "GC")))
        return c, 0 * x, .62 * one
    def sheet(s, n, a, v): return np.broadcast_to(C("b0a884") if n == "UNDER" else s.olive, a.shape + (3,)) * 1.
    def bill(s, a, v, n1, n2): return (mix(C("232020"), C("1a1817"), a) if s.male else mix(C("8a6a55"), C("4a3a32"), smooth(.6, .2, v))) * (1 + .08 * n2)[..., None], .36 + .04 * n1, 0 * a
class YellowF(YellowM): male = 0; olive, yellow, flank, belly = map(C, "594b34 98762a 75664e 8e8066".split())
PLUMS = dict(pigeon=[("blue", Pigeon), ("check", PigeonCheck), ("dark", PigeonDark), ("red", PigeonRed), ("pied", PigeonPied), ("pale", PigeonPale)], sparrow=[("m", SparrowM), ("f", SparrowF)], starling=[("winter", Starling), ("spring", StarlingSpring)], crow=[("a", Crow)], cardinal=[("m", CardinalM), ("f", CardinalF)], jay=[("a", Jay)], mocker=[("a", Mocker)], yellow=[("m", YellowM), ("f", YellowF)])
