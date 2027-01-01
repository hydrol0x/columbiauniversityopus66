"""Trucks built on the van's cab, and kitchens on wheels.  blender -b --python tools/blender/street_trucks.py -- OUTDIR [names]      model front is -y; the kerb is at -x"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_cars as C
from street_cars import *
from street_lib import run
import numpy as np
ST = ("ALU", (190, 192, 196)); GRY = ("SASH", (128, 130, 132)); BKS = ("SASH", (28, 28, 30)); WHT = ("SIGN", (240, 240, 236)); AMBR = ("SIGN", (226, 128, 24))
def q4(b, x0, y0, x1, y1, m, h): b.add([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], m)
def side(b, x, y=0.):
    """drawing plane on a flank: u runs toward the viewer's right, v up"""
    return b.at(x, y, 0, rx=90, rz=90 if x > 0 else -90)
def coach(b, W, y0, y1, z0, z1, m, r=.10, trim=ST, skip=""):
    """box body with rounded roof edges and corner posts"""
    q = L.Q; b.box((-W, y0, z0), (W, y1, z1), m, r if q == 0 else 0, skip + "-x+x"); e = r if q == 0 else 0; ny, nz = ((10, 6), (5, 3), (1, 1))[q]
    for x in (-W, W):      # the flanks in squares, or the shade reckoned at four corners would lie over all of them
        g = [(x, y0 + e + (y1 - y0 - 2 * e) * i / ny, z0 + e + (z1 - z0 - 2 * e) * j / nz) for j in range(nz + 1) for i in range(ny + 1)]; f = [(j * (ny + 1) + i, j * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i) for j in range(nz) for i in range(ny)]; b.add(g, f if x > 0 else [k[::-1] for k in f], m)
    if q < 2:
        for x in (-W, W):
            for y in (y0, y1): b.box((x - .035 if x > 0 else x - .006, y - .006 if y < 0 else y - .05, z0 + r), (x + .006 if x > 0 else x + .035, y + .05 if y < 0 else y + .006, z1 - r), trim)
            b.box((x - .012, y0 + r, z0 - .02), (x + .012, y1 - r, z0 + .07), trim)
SHEET = ("SASH", (206, 206, 202)); BLKS = ("SASH", (16, 16, 18)); REDT = ("SIGN", (186, 24, 26)); WHTT = ("SIGN", (226, 228, 226)); CLR = ("HEAD", (252, 252, 252))
def lamps3(b, x, y, z, kinds, r=.046, up=False, pad=.012):
    """tail lamps of a truck: round lenses in rubber rings on a black plate; r red, a amber, w clear. up: one above the other"""
    n = len(kinds); p = 2 * r + .016; hu, hv = (r + pad, n * p / 2 + pad) if up else (n * p / 2 + pad, r + pad)
    with b.at(x, y, z, rx=90, rz=180):
        if L.Q == 2: q4(b, -hu, -hv, hu, hv, "TAIL", .02); return
        b.box((-hu, -hv, -.012), (hu, hv, .010), BLKS, .008 if L.Q == 0 else 0)
        for i, k in enumerate(kinds):
            u = (i - (n - 1) / 2) * p
            with b.at(*((0, -u) if up else (u, 0)), .010):
                m = {"r": "TAIL", "a": AMBR, "w": CLR}[k]; c = (18, 9)[L.Q]
                if L.Q == 0: b.lathe([(r, 0), (r, .010), (r - .005, .013), (r - .009, .006)], c, ("SASH", (22, 22, 24)), exact=True, tol=0)
                b.lathe([(r - .007, .003), (r - .010, .012), (r * .6, .017), (0, .019)], c, m, exact=True, tol=0)
def louvre(b, u0, v0, u1, v1, n, m=SHEET, h=.012):
    """a pressed door with slots, on a drawing plane"""
    b.box((u0, v0, 0), (u1, v1, h), m, .006)
    if L.Q == 2: return
    for i in range(n if L.Q == 0 else n // 2):
        k = n if L.Q == 0 else n // 2; v = v0 + (v1 - v0) * (.14 + .72 * (i + .5) / k); w = (v1 - v0) * .72 / k * .34
        q4(b, u0 + .05, v - w, u1 - .05, v + w, "DARK", h + .001)
        if L.Q == 0: b.add([(u0 + .05, v + w, h), (u1 - .05, v + w, h), (u1 - .05, v - w * .2, h + .010), (u0 + .05, v - w * .2, h + .010)], [(3, 2, 1, 0)], m)
def bottle(b, x, y, z, r=.152, h=.36):
    """a bottle of propane: foot ring, body, collar with its openings, valve and hose"""
    n = (20, 10, 6)[L.Q]; G = ("SASH", (196, 198, 194))
    with b.at(x, y, z):
        b.lathe([(r * .7, 0), (r * .7, .03), (r * .88, .045), (r, .10), (r, h - .06), (r * .88, h - .015), (r * .5, h + .012), (0, h + .015)], n, G, exact=True, tol=0)
        if L.Q == 2: return
        for a in (0, 180):
            with b.at(rz=a): b.lathe([(r * .62, h), (r * .62, h + .11), (r * .58, h + .11), (r * .58, h)], (10, 6)[L.Q], G, a0=-1.1, a1=1.1, exact=True, tol=0)
        b.cyl(.018, h, h + .075, 8, ("ALU", (190, 160, 90)))
        if L.Q == 0: b.rod((0, 0, h + .06), (.05, 0, h + .06), .012, 6, BKS); b.box((-r - .004, -r * .5, h * .55), (r + .004, r * .5, h * .55 + .03), BKS)
def tape(b, u0, u1, v, h=.0035, w=.05):
    """reflecting tape along the foot of a truck's body: red and white by turns"""
    n = max(1, int(round((u1 - u0) / .457))); d = (u1 - u0) / n
    for i in range(n): a = u0 + d * i; q4(b, a, v, a + d * .61, v + w, REDT, h); q4(b, a + d * .61, v, a + d, v + w, WHTT, h)
def markers(b, W, y0, y1, z):
    for x in (-W + .12, -.18, 0, .18, W - .12): b.box((x - .04, y0 - .012, z - .02), (x + .04, y0 + .01, z + .02), AMBR); b.box((x - .04, y1 - .01, z - .02), (x + .04, y1 + .012, z + .02), "TAIL")
def chassis(b, y1, W, s):
    """what shows below a box body: the frame with its cross pieces, axle and springs, tank, battery box, wheel covers, mud flaps, step bumper; and the back wall of the cab"""
    q = L.Q; yw = -s.wr; FR = BKS if q < 2 else "DARK"
    zs = np.linspace(.36, float(s.top(.44)) - .03, (12, 6, 4)[q]); c = s.sh.surf(.445, 0, zs, "x"); g = [(p[1] - .004, -.445, z) for p, z in zip(c, zs)]; b.add(g + [(-x, y, z) for x, y, z in g[::-1]], [tuple(range(2 * len(g)))[::-1]], ("SASH", (120, 122, 124)))
    for x in (-.42, .42):
        b.box((x - .035, -.9, .56), (x + .035, y1 - .1, .76), FR)
        if q == 0:
            for z in (.565, .755): b.box((x - .035 - .03 * (x > 0), -.9, z - .006), (x + .035 + .03 * (x < 0), y1 - .1, z + .006), FR)
    for y in ((-.35, .35, 1.05, 1.6, 2.5, 3.1) if q == 0 else (.35, 1.6, 3.1) if q == 1 else ()): b.box((-.40, y - .03, .60), (.40, y + .03, .72), FR)
    if q == 0:
        for y in np.arange(-.3, y1 - .2, .42): b.box((-W + .02, y - .025, .76), (W - .02, y + .025, .86), GRY)        # bearers of the box floor
    b.box((-W + .1, y1 - .10, .42), (W - .1, y1 + .06, .56), BKS, .015 if q == 0 else 0)
    b.rod((-.80, yw, s.R), (.80, yw, s.R), .055, (8, 6, 4)[q], FR)
    if q < 2:
        with b.at(0, yw, s.R, ry=90): b.lathe([(.0, -.15), (.13, -.12), (.17, 0), (.13, .12), (0, .15)], (14, 8)[q], FR, exact=True, tol=0)
        b.rod((.0, -.5, .52), (0, yw - .1, s.R + .02), .04, 6, FR)
        b.box((.55, -.25, .40), (W - .12, .62, .78), BKS, .05 if q == 0 else 0); b.box((-W + .14, -.2, .44), (-.52, .32, .78), BKS, .015 if q == 0 else 0)
        for x in (-1, 1):
            if q == 0:
                b.tube([(x * .52, yw - .62, .62), (x * .52, yw - .3, .49), (x * .52, yw, .44), (x * .52, yw + .3, .49), (x * .52, yw + .62, .62)], 0, 4, FR, flat=(.06, .05), tol=0)
                for y in (-.18, .55): b.box((x * .5 if x > 0 else -W + .13, y - .015, .43), (W - .11 if x > 0 else -.51, y + .015, .795), GRY, .003) if x > 0 else None
            n = (12, 6)[q]; r = s.R + .075; A = [math.radians(8 + 164 * i / n) for i in range(n + 1)]; x0, x1 = sorted((x * .50, x * (W - .03))); v = [(u, yw - r * cos(a), min(s.R + r * sin(a), .84) + d) for d in (0, .012) for a in A for u in (x0, x1)]; k = 2 * (n + 1)
            b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(n)] + [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(n)], "RUBBER")
            b.box((x * .62, yw + .48, .20), (x * .98, yw + .495, .70), "RUBBER") if x > 0 else b.box((-.98, yw + .48, .20), (-.62, yw + .495, .70), "RUBBER"); lamps3(b, x * (W - .24), y1 + .004, .72, "rw" if x > 0 else "wr"); b.box((x * .5 - .03, y1 - .1, .5), (x * .5 + .03, y1 - .02, .9), BKS)
        plate(b, -.45, y1 + .066, .49, False, s.reg, white=True)
def cargo(s, b):
    """sheets of aluminium riveted to posts (seams and rivets: boxSheets() in shaders/car.glsl), a door of slats that rolls up, set back in its frame"""
    q = L.Q; W, y0, y1, z0, z1 = 1.14, -.46, 3.62, .86, 3.18; P = (CP, (255, 255, 255)); coach(b, W, y0, y1, z0, z1, P, .05, skip="+y"); chassis(b, y1, W, s); b.box((-.95, y0 - .05, 2.35), (.95, y0 + .02, 2.62), P, .02) if q < 2 else None
    if q < 2: markers(b, W, y0, y1, z1 - .06)
    for x in (-1, 1):
        with side(b, x * W):
            f = -x; u0, u1 = (y0 + .06, y1 - .06) if f < 0 else (-y1 + .06, -y0 - .06); q4(b, u0 - .02, z0 + .025, u1 + .02, z0 + .115, ST, .004); tape(b, u0, u1, z0 + .045, .0055)
            if q == 0:
                with b.at(u1 - .30 if f > 0 else u0 + .30, 1.16): b.text("GVW 14500 LB", .045, ("SIGN", (40, 42, 48)), z=.003, bold=True)
                with b.at(u1 - .30 if f > 0 else u0 + .30, 1.09): b.text("HEIGHT 10-6", .045, ("SIGN", (40, 42, 48)), z=.003, bold=True)
    D, dw, d0, d1, e = -.060, .985, .955, 2.955, -.006      # how far back the door sits, its half width, foot and head
    with b.at(0, y1, 0, rx=90, rz=180):
        for u in (-1, 1): b.box((u * dw if u > 0 else -W + .012, z0 + .02, D - .01), (W - .012 if u > 0 else -dw, z1 - .02, 0), P, .006 if q == 0 else 0)      # posts, header, sill
        b.box((-dw, d1, D - .01), (dw, z1 - .02, 0), P, .006 if q == 0 else 0); b.box((-dw, z0 + .02, D - .01), (dw, d0, 0), ST)
        DR = ("SASH", (212, 214, 214)); ns = 8; h = (d1 - d0) / ns
        if q == 0:
            for i in range(ns): v = d0 + h * i; b.box((-dw, v + .003, D - .008), (dw, v + h - .003, D + .010), DR, .007, skip="-z")
            q4(b, -dw, d0, dw, d1, "DARK", D - .002)
            for i in range(ns): [b.box((u - .018, d0 + h * i - .022, D + .008), (u + .018, d0 + h * i + .022, D + .013), ("SASH", (168, 170, 172))) for u in (-.90, -.32, .32, .90) if i]      # hinges
            for u in (-1, 1): b.tube([(u * 1.05, 1.25, 0), (u * 1.05, 1.25, .045), (u * 1.05, 1.60, .045), (u * 1.05, 1.60, 0)], .010, 6, ST, tol=0)
            b.box((-.10, d0 + .03, D + .008), (.10, d0 + .15, D + .020), ("SASH", (150, 152, 154)), .004); b.box((-.018, d0 + .02, D + .018), (.018, d0 + .13, D + .040), BKS, .005); b.box((-.45, d0 + .10, D + .010), (-.42, d0 + .60, D + .014), BKS)      # latch, strap
        else:
            us, vs = (-dw, -dw + .16, 0, dw - .16, dw), (d0, d0 + .16, (d0 + d1) / 2, d1 - .16, d1); b.add([(u, v, D + .010) for v in vs for u in us], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(4) for i in range(4)], DR)      # not one square: its four corners lie in the shade of the frame
            [q4(b, -dw, d0 + h * i - .005, dw, d0 + h * i + .005, ("SASH", (70, 72, 74)), D + .012) for i in range(1, ns)] if q == 1 else None
            if q == 1: q4(b, -.10, d0 + .03, .10, d0 + .15, ("SASH", (110, 112, 114)), D + .013)
        tape(b, -dw, dw, z0 + .03, .003, .045)
    if q == 0:
        for i in range(5): b.box((-W + .16, y1 - .085 + .028 * i, .56), (W - .16, y1 - .073 + .028 * i, .566), GRY)      # treads of the step
CUT = dict(VAN, cutaway=True, L2=2.74, sheets=((.62, 1.26, .60, .98, .007),), backs=(), roofribs=(), wr=-2.02, extra=cargo, reg="61852 MH", prz=.30, handles=[(.68, 1.08)])
class Cab(Van):
    def parts(s):
        b = Van.parts(s)
        for sg in (1, -1):
            with b.at(sg * .62, -s.wr, s.R, ry=90 * sg): b.lathe([(s.R * .7, -.11), (s.R, -.09), (s.R, .09), (s.R * .7, .11)], (20, 12, 8)[L.Q], RB, exact=True, tol=0)
        return b
box = Cab(**CUT)

class Block:
    """a cab or a nose as one pressed skin: flat faces that lean and bow a little, meeting in soft round edges; outlines are cut into it as into the car bodies. Lengths run forward from `mid`"""
    # sides: height -> half width; nose: height -> how far forward; bow: how much the front bends back to the corners; k: rounding of roof, front and rear edges
    fine = 1.6; holes = (); wins = (); doors = (); fronts = (); raw = None; crown = .03; bow = .08; wing = 1.; ktop = .10; kfront = .12; krear = .03; well = None; paint = CP; mats = {}
    def __init__(s, **k): s.__dict__.update(k); s.H = curve(s.sides, .03); s.N = curve(s.nose, .035); s.Tp = curve(s.roof, .05); s.hw = max(w for _, w in s.sides); s.half = (s.nose_max() - s.back) / 2; s.c0 = (s.nose_max() + s.back) / 2
    def nose_max(s): return max(x for _, x in s.nose)
    def top(s, S, X=0.): return s.Tp(np.asarray(S, float) + s.c0) - s.crown * (np.asarray(X, float) / s.hw) ** 2
    def field(s, P):
        S, X, Z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; f = smax(X - s.H(Z), (Z - s.top(S, X)) * .97, s.ktop); f = smax(f, (S + s.c0 - s.N(Z) + s.bow * (X / s.hw) ** 2.6) * .97, s.kfront); f = smax(f, s.back - s.c0 - S, s.krear); return smax(f, s.low - Z, .03)
    def shell(s):
        q = L.Q; X = lambda P: np.abs(P[:, 1]); Y = lambda P: P[:, 0] + s.c0; Z = lambda P: P[:, 2]; sd = lambda c, n: n[:, 1] > .6; fr = lambda c, n: n[:, 0] > .5
        if s.raw is None:
            sh = Shell(s.field); h = s.half; L.Q = 0; zt = float(max(s.top(0.), s.top(h - .3))); sh.cage(np.linspace(-h - .15, h + .15, 11), [0, s.hw * .25, s.hw * .5, s.hw * .72, s.hw * .9, s.hw + .2], [0] + [(lambda t: lambda S: s.low + (zt - s.low) * t)(t) for t in (.06, .2, .4, .6)] + [.45, .8, 1.], s.top, (h + .15, s.hw + .2), (h - .45, s.hw * .5), ztc=.4, zcore=s.low + .3); sh.refine(.12, it=4)
            for y, z, a in s.holes:
                g = lambda P: np.maximum(np.where(Z(P) > z, np.hypot(Y(P) - y, Z(P) - z), np.abs(Y(P) - y)) - a, s.well - X(P)); sh.refine(.06, where=lambda c, n: (np.abs(np.hypot(c[:, 0] + s.c0 - y, c[:, 2] - z) - a) < .07) & (n[:, 1] > .3), it=3); sh.cut(g, "hole", where=lambda c, n: (np.abs(c[:, 0] + s.c0 - y) < a + .1) & (c[:, 2] < z + a + .1))
            for poly, rr, side_, lab, rim in s.wins + s.fronts:
                a, w = (Y, sd) if side_ else (X, fr); g = lambda P, m=0.: sdpoly(a(P), Z(P), poly, rr - m); cc = (lambda c: c[:, 0] + s.c0) if side_ else (lambda c: c[:, 1])
                sh.refine(.05, where=lambda c, n: w(c, n) & (np.abs(sdpoly(cc(c), c[:, 2], poly, rr)) < .06), it=3); on = lambda c, n: w(c, n) & (sdpoly(cc(c), c[:, 2], poly, rr) < .1); sh.cut(g, lab + "_rim" if rim else lab, where=on); sh.cut(lambda P: g(P, rim), lab, (lab + "_rim",)) if rim else None
            for y0, y1, z0, z1 in s.doors:
                g = lambda P: np.maximum(sdround(Y(P), Z(P), (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2, .07), np.max([s.holes[0][2] + .05 - np.hypot(Y(P) - s.holes[0][0], Z(P) - s.holes[0][1])], 0) if s.holes else -9); sh.refine(.07, where=lambda c, n: sd(c, n) & (np.abs(sdround(c[:, 0] + s.c0, c[:, 2], (y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2, .07)) < .08), it=2); sh.cut(g, "door", where=sd)
            s.raw = sh; L.Q = q
        sh = s.raw.copy(); rims = [(l + "_rim", l) for _, _, _, l, m in s.wins + s.fronts if m]
        if q: sh.merge("body", ("door",)); [sh.merge(b, (a,)) for a, b in rims if q == 2]
        sh.simplify(*((.002, s.fine, .0015), (.005, 6.5, .0035), (.03, 24, .025))[q]); M = dict(glass=CG, glass_rim=GLS, ws=CG, ws_rim=GLS, grille="DARK", grille_rim=PL, head=LENS, head_rim=PL, step="DARK"); M.update(s.mats)
        o = sh.object(M, gap=.0028, depth=.014, flush=rims, holes=("hole",), recess=dict(grille=.03, step=.05) if q == 0 else {}, grooves=q == 0, well=dict(at=tuple(h[0] - s.c0 for h in s.holes), x=s.well, z=s.holes[0][1], lip=.03) if q < 2 and s.holes else None, paint=s.paint)
        for v in o.data.vertices: v.co.y -= s.c0
        s.sh = sh; return o
    def surf(s, Y, X, Z, ax): p = s.sh.surf(np.asarray(Y, float) - s.c0, X, Z, ax); p[:, 0] += s.c0; return p
    def bars(s, b, zs, x1, m, h=.02, sink=.012):
        for z in zs: xs = np.linspace(-x1, x1, (9, 5, 3)[L.Q]); p = s.surf(s.c0, np.abs(xs), z, "s+"); b.tube([(x, -(c[0] - sink), z) for x, c in zip(xs, p)], 0, 4, m, flat=(.016, h), tol=0)
CABOVER = Block(sides=[(.5, 1.20), (.8, 1.215), (1.4, 1.22), (1.9, 1.205), (2.4, 1.165), (2.8, 1.13)], nose=[(.5, 4.10), (.75, 4.13), (1.1, 4.14), (1.42, 4.13), (1.7, 4.085), (2.2, 3.985), (2.6, 3.90), (2.9, 3.83)], roof=[(1.8, 2.74), (3.0, 2.77), (3.7, 2.75), (4.2, 2.70)], back=2.02, low=.62, well=.76, holes=((2.75, .52, .66),), krear=.06, ktop=.12, kfront=.15, bow=.10,
    wins=(([(2.88, 1.56), (3.60, 1.56), (3.74, 1.70), (3.56, 2.38), (2.88, 2.38)], .05, True, "glass", .022),), doors=((2.72, 3.86, .98, 2.50),),
    fronts=(([(-.1, 1.50), (1.02, 1.50), (.985, 2.44), (-.1, 2.44)], .05, False, "ws", .025), ([(-.1, .99), (.58, .99), (.58, 1.27), (-.1, 1.27)], .03, False, "grille", .02), ([(.82, .86), (1.06, .88), (1.06, 1.12), (.82, 1.12)], .025, False, "head", .015)))
SNOUT = Block(sides=[(.4, 1.02), (.7, 1.035), (1.0, 1.03), (1.4, 1.0)], nose=[(.4, 3.10), (.6, 3.125), (.9, 3.13), (1.12, 3.115), (1.3, 3.07), (1.5, 2.98)], roof=[(2.4, 1.40), (2.72, 1.385), (2.95, 1.34), (3.2, 1.27)], back=2.60, low=.50, crown=.045, bow=.12, ktop=.13, kfront=.12, krear=.02,
    fronts=(([(-.1, .74), (.54, .74), (.54, 1.12), (-.1, 1.12)], .03, False, "grille", .022), ([(.70, .84), (.93, .84), (.93, 1.07), (.70, 1.07)], .025, False, "head", .018)))

def hatch_side(b, W, u0, u1, z, sill, q, awn, seedtxt):
    """serving side seen from the pavement: lit galley with shelves and hood, steel counter, flap held open, menu boards and posters"""
    y0, y1 = u0, u1; u0, u1 = -y1, -y0          # on the kerb side u runs from the tail to the nose
    with side(b, -W):
        q4(b, u0 - .05, sill - .05, u1 + .05, z + .05, ST, .003); q4(b, u0, sill, u1, z, ("SIGN", (226, 206, 160)), .005); q4(b, u0, sill, u1, sill + .26, ("SASH", (120, 122, 124)), .007)
        if q < 2:
            q4(b, u0, z - .16, u1, z, ("SASH", (150, 152, 154)), .007); w = u1 - u0
            for i in range(9): x = u0 + w * (i + .5) / 9; q4(b, x - .06, sill + .26, x + .05, sill + .40 + .05 * (i * 7 % 3), ("SIGN", ((190, 40, 30), (230, 170, 40), (70, 110, 50), (210, 206, 196))[i % 4]), .009)
            q4(b, u0 + .1, sill + .56, u1 - .1, sill + .58, ("SASH", (90, 92, 94)), .009); q4(b, u0 + .42, sill + .26, u0 + .74, z - .16, ("SIGN", (62, 58, 52)), .008)
        f = (1, 1, 5)[q]      # far away the layers stand further apart, or they would flicker
        if True:
            for i, (a, c, m) in enumerate(((u0 - .72, u0 - .14, (250, 226, 40)), (u1 + .14, u1 + .62, (232, 60, 130)))):
                q4(b, a, sill - .12, c, sill + .62, ("SIGN", m), .004 * f); q4(b, a + .05, sill + .24, c - .05, sill + .56, ("SIGN", ((206, 92, 40), (250, 240, 220))[i]), .006 * f)
                for j in range((6, 6, 0)[q]): q4(b, a + .06, sill + .15 - .045 * j, c - .10 - .05 * (j * 5 % 3), sill + .17 - .045 * j, ("SIGN", (40, 40, 44)), .006)
        if q < 2:
            with b.at((u0 + u1) / 2, z + .27): b.text(seedtxt, .22, ("SIGN", (250, 246, 232)), z=.004, bold=True)
    b.box((-W - .30, y0, sill - .04), (-W, y1, sill), ST, .006); h = [(-W, y0 - .02, z + .06), (-W, y1 + .02, z + .06), (-W - .80, y1 + .02, z + .26), (-W - .80, y0 - .02, z + .26)]; lo = [(x, y, k - .025) for x, y, k in h]; b.add(h + lo, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], awn)
    if q == 0:
        for y in (y0 + .1, y1 - .1): b.rod((-W, y, z - .45), (-W - .62, y, z + .19), .011, 5, ST)
def roof_kit(b, y, z, q):
    b.box((-.42, y - .45, z), (.38, y + .45, z + .30), ST, .03); b.box((-.36, y + 1.0, z), (.36, y + 1.7, z + .12), ("SASH", (214, 214, 210)), .02)
    with b.at(0, y, 0): b.cyl(.13, z + .30, z + .50, (14, 7, 5)[q], ST)
    if q < 2: b.box((.55, y - .6, z), (.60, y + 1.9, z + .06), BKS)
def kitchen(s, b):
    q = L.Q; W, y0, y1, z0, z1 = 1.14, -.46, 3.40, .74, 3.02; P = (CP, (208, 50, 30)); coach(b, W, y0, y1, z0, z1, P, .06, (CP, (150, 28, 22))); chassis(b, y1, W, s); hatch_side(b, W, .35, 2.35, 2.24, 1.38, q, P, "BURGERS  GYROS"); roof_kit(b, 1.0, z1, q); markers(b, W, y0, y1, z1 - .06) if q < 2 else None
    with b.at(0, y1, 0, rx=90, rz=180): q4(b, -.95, 1.0, .10, 2.7, ("SIGN", (244, 176, 40)), .004); [b.face([(-.42 + .36 * cos(t), z + h * sin(t)) for t in [2 * pi * i / 18 for i in range(18)]], ("SIGN", m), .006 + .001 * j) for j, (z, h, m) in enumerate(((2.12, .22, (196, 112, 40)), (1.96, .08, (92, 150, 50)), (1.90, .09, (112, 56, 30)), (1.80, .12, (204, 126, 52))))] if q < 2 else None; q4(b, .24, .95, .98, 2.75, SHEET, .004)
    # the tail carries a shelf with the generator in its case and a bottle of gas; the door beside them has a frame, a window, hinges and a lever
    b.box((-.20, y1 + .02, .555), (1.02, y1 + .40, .585), GRY); gx0, gx1, gy, gz0, gz1 = .34, .98, y1 + .38, .60, 1.14; b.box((gx0, y1 + .03, gz0), (gx1, gy, gz1), ("SASH", (150, 30, 26)), .03)
    bottle(b, .10, y1 + .205, .585)
    if q < 2:
        with b.at((gx0 + gx1) / 2, gy, 0, rx=90, rz=180): louvre(b, -.24, .72, .24, 1.04, 7, ("SASH", (52, 53, 55)), .006)
        b.rod((gx1 - .10, gy - .10, gz1), (gx1 - .10, gy - .10, gz1 + .10), .022, 8, ST); b.box((gx0 - .012, y1 + .06, gz1 - .10), (gx1 + .012, gy - .03, gz1 - .085), BKS)
        with b.at(0, y1, 0, rx=90, rz=180):
            b.box((.24, .95, 0), (.98, 2.75, .012), SHEET, .006); b.box((.30, 1.02, .010), (.92, 2.68, .028), ("SASH", (188, 190, 190)), .010); b.box((.40, 1.92, .026), (.82, 2.42, .034), BLKS, .004); q4(b, .425, 1.945, .795, 2.395, CG, .036)
            b.box((.85, 1.55, .026), (.89, 1.74, .036), BKS); b.box((.80, 1.66, .036), (.88, 1.69, .058), ST, .005)
            for v in (1.15, 1.85, 2.55): b.box((.235, v - .05, .010), (.285, v + .05, .034), ST, .005)
    with side(b, W): q4(b, -.1, 1.0, 3.2, 2.6, ("SIGN", (236, 160, 36)), .004)
    with side(b, W):
        with b.at(1.55, 2.05): b.text("BURGERS", .52, ("SIGN", (170, 26, 20)), z=.006 if q < 2 else .02, bold=True)
        if q < 2:
            with b.at(1.55, 1.40): b.text("GYROS  FRIES  SHAKES", .24, ("SIGN", (40, 24, 20)), z=.006, bold=True)
kit = Cab(**dict(CUT, extra=kitchen, paint=(CP, (244, 178, 22)), reg="90316 FD"))

def stepvan():
    """walk-in van turned kitchen; paint takes the tint of the instance, the roof stays white"""
    b = B(40); q = L.Q; shade(b, -3.2, 3.3, 1.1); W, y0, y1, z0, z1, R = 1.10, -2.70, 3.15, .58, 2.92, .39; P = (CP, (255, 255, 255)); K = BKS; ya, yb = -2.05, 1.85; ar = .50; n = (12, 6, 4)[q]
    for sg in (1, -1):          # flanks with true wheel openings
        u = lambda y: y * sg; pts = [(u(y0), z0), (u(y0), 2.74), (u(y1), 2.74), (u(y1), z0)]; arc = lambda c: [(u(c + ar * cos(t)), max(z0, R + ar * sin(t))) for t in [math.asin((z0 - R) / ar) + (pi - 2 * math.asin((z0 - R) / ar)) * i / n for i in range(n + 1)]]
        pts += arc(yb) + arc(ya)
        with side(b, sg * W):
            b.face(pts if sg > 0 else pts[::-1], P, 0)
            a, c = sorted((u(y0 + .12), u(y0 + .95))); q4(b, a, .93, c, 2.42, P, .010) if q < 2 else None; q4(b, a + .08, 1.45, c - .06, 2.28, K, .012); q4(b, a + .11, 1.48, c - .09, 2.25, CG, .014)
            if q == 0: b.box((c - .05 if sg < 0 else a + .02, 1.25, .010), (c - .02 if sg < 0 else a + .05, 1.42, .04), ST); b.box((min(u(y0 + 1.05), u(y1 - .06)), z0 + .46, 0), (max(u(y0 + 1.05), u(y1 - .06)), z0 + .50, .014), ST)
        for y in (ya, yb):
            with b.at(sg * (W - .155), y, R, ry=90 * sg): wheel(b, R, .25, .222, 3, ("SASH", (206, 206, 202)))
            b.box((sg * (W - .34), y - ar, R - .02), (sg * (W - .35), y + ar, R + ar), "DARK"); v = [(sg * k, y + ar * cos(t), R + ar * sin(t)) for t in [pi * i / n for i in range(n + 1)] for k in (W, W - .34)]; b.add(v, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg < 0 else (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)) for i in range(n)], "DARK")
    k = (5, 3, 1)[q]; sec = [(W, 2.74)] + [(W - .16 + .16 * cos(t), 2.76 + (z1 - 2.76) * sin(t)) for t in [pi / 2 * i / k for i in range(1, k + 1)]]; sec = sec + [(-x, z) for x, z in sec[::-1]]; m = len(sec); v = [(x, y, z) for y in (y0, y1) for x, z in sec]; b.add(v, [(m + i, m + i + 1, i + 1, i) for i in range(m - 1)], ("SASH", (232, 232, 228)))
    with b.at(0, y0, 0, rx=90): b.face([(-W, z0 + .1), (W, z0 + .1)] + sec, P, 0)
    dw, d0, d1, DP = .64, .80, 2.57, -.045      # two doors stand back in the tail
    with b.at(0, y1, 0, rx=90, rz=180):
        b.face([(-W, z0 + .1), (W, z0 + .1), (W, d0), (-W, d0)], P, 0); b.face([(-W, d0), (-dw, d0), (-dw, d1), (-W, d1)], P, 0); b.face([(dw, d0), (W, d0), (W, d1), (dw, d1)], P, 0); b.face([(-W, d1), (W, d1)] + sec, P, 0)
        b.add([(-dw, d0, 0), (dw, d0, 0), (dw, d1, 0), (-dw, d1, 0)] + [(-dw, d0, DP), (dw, d0, DP), (dw, d1, DP), (-dw, d1, DP)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ST)
    b.box((-W + .37, y0, z0), (W - .37, y1 - .004, z0 + .10), "DARK"); [b.box((sg * (W - .37), a, z0), (sg * (W - .02), c, z0 + .10), "DARK") for sg in (1, -1) for a, c in ((ya + ar, yb - ar), (yb + ar, y1))]
    # nose
    nose = SNOUT.shell(); SNOUT.bars(b, [.77 + .055 * i for i in range(7)] if q == 0 else (.83, .94, 1.05), .55, GRY); K0 = -(SNOUT.nose_max() + .02)
    b.box((-W + .02, K0 - .10, .40), (W - .02, K0 + .10, .62), K, .03)
    for x in (-1, 1) if q < 2 else ():
        c = SNOUT.surf(SNOUT.c0, .81, .74, "s+")[0]; b.box((x * .81 - .12, -c[0] - .012, .715), (x * .81 + .12, -c[0] + .02, .765), AMBR, .004)
    with b.at(0, y0, 0, rx=90):
        q4(b, -1.0, 1.42, 1.0, 2.46, K, .006); [q4(b, x0, 1.46, x1, 2.42, CG, .010) for x0, x1 in ((-.96, -.025), (.025, .96))]
        if q == 0:
            for x in (-.5, .45): b.tube([(x, 1.44, .02), (x + .26, 1.98, .018)], .009, 4, K, tol=0)
    plate(b, 0, K0 - .106, .52, True, "35790 KV", white=True)
    if q < 2:
        for sg in (1, -1): b.tube([(sg * W, y0 + .1, 2.25), (sg * (W + .22), y0 - .22, 2.2), (sg * (W + .22), y0 - .22, 1.6), (sg * W, y0 + .06, 1.45)], .013, 5, K, tol=0); b.box((sg * (W + .22) - .10, y0 - .26, 1.68), (sg * (W + .22) + .10, y0 - .19, 2.12), K, .02); b.box((sg * (W + .22) - .085, y0 - .188, 1.70), (sg * (W + .22) + .085, y0 - .186, 2.10), CG)
        markers(b, W - .1, y0, y1, 2.80)
    else: [b.box((sg * (W + .22) - .10, y0 - .26, 1.68), (sg * (W + .22) + .10, y0 - .19, 2.12), K) for sg in (1, -1)]
    with b.at(0, y1, 0, rx=90, rz=180):
        q4(b, -dw, d0, dw, d1, "DARK", DP); G = ("SASH", (198, 200, 200))
        for sg in (-1, 1):
            a, c = sorted((sg * .006, sg * (dw - .008))); m_ = (a + c) / 2
            b.box((a, d0 + .008, DP + .002), (c, d1 - .008, DP + .030), G, .010); b.box((m_ - .225, 1.74, DP + .028), (m_ + .225, 2.31, DP + .037), BLKS, .004); q4(b, m_ - .20, 1.765, m_ + .20, 2.285, CG, DP + .039)
            if q < 2: b.box((m_ - .21, .95, DP + .029), (m_ + .21, 1.60, DP + .036), G, .006)      # the pressed lower field
            for v in (1.0, 1.7, 2.4) if q == 0 else (): b.box(sorted((sg * (dw - .05), sg * (dw + .045)))[0:1] + [v - .035, DP + .02], sorted((sg * (dw - .05), sg * (dw + .045)))[1:] + [v + .035, .012], ST, .004)
        if q == 0: b.rod((.055, d0 + .02, DP + .045), (.055, d1 - .02, DP + .045), .009, 6, ST); b.box((.035, 1.30, DP + .03), (.075, 1.40, DP + .06), ST, .004); b.box((.045, 1.335, DP + .05), (.21, 1.365, DP + .066), ST, .005); [b.box((.03, v, DP + .03), (.08, v + .03, DP + .055), ST) for v in (.92, 1.68, 2.44)]
        elif q == 1: b.box((.04, d0 + .02, DP + .03), (.07, d1 - .02, DP + .05), ST)
    for x in (-.88, .88): lamps3(b, x, y1 + .012, .985, "raw", .042, up=True)
    b.box((-W + .05, y1, .44), (W - .05, y1 + .16, .58), ST, .02); plate(b, .5, y1 + .168, .51, False, "35790 KV", white=True)
    hatch_side(b, W, -.35, 1.75, 2.20, 1.36, q, ST, "HALAL  GYRO  KEBAB"); roof_kit(b, .5, z1 - .02, q)
    with side(b, W):
        q4(b, -.9, 1.35, 2.7, 2.35, WHT, .004)
        louvre(b, -1.25, .68, -.55, 1.06, 6); louvre(b, -.45, .68, .15, 1.06, 6)      # lockers of the generator and the gas
        if q == 0:
            for u in (-.60, .10): b.box((u - .035, .85, .012), (u - .01, .91, .026), BKS, .004)
            with b.at(-.15, 1.115): b.text("PROPANE", .05, ("SIGN", (170, 26, 24)), z=.014, bold=True)
    b.rod((W - .05, -.9, .50), (W + .02, -.9, .50), .025, (8, 5, 3)[q], ST)
    if q < 2:
        with side(b, W):
            with b.at(.9, 1.98): b.text("HALAL  FOOD", .42, ("SIGN", (190, 30, 28)), z=.006, bold=True)
            with b.at(.9, 1.55): b.text("CHICKEN  LAMB  FALAFEL", .21, ("SIGN", (30, 80, 44)), z=.006, bold=True)
    return [nose, b]
RUST = ("SASH", (66, 60, 54))      # bare steel, scraped by what goes over it: worn() in shaders/car.glsl
def refuse():
    """the city's rear loader: low cab over the front axle, a tall ribbed body, the hopper behind with its rounded tail"""
    b = B(38); q = L.Q; shade(b, -4.2, 4.3, 1.2); P = (CP, (255, 255, 255)); K = BKS; W = 1.22; R = .52; ya, yb, yc = -2.75, 1.25, 2.55; RD = ("SIGN", (196, 40, 32)); YL = ("SIGN", (236, 196, 40))
    for y, dual in ((ya, 0), (yb, 1), (yc, 1)):
        for sg in (1, -1):
            with b.at(sg * (1.0 if not dual else 1.03), y, R, ry=90 * sg): wheel(b, R, .30, .30, 3, ("SASH", (212, 212, 208))); b.lathe([(.13, .06), (.12, .15), (0, .16)], (14, 7, 5)[q], ("SASH", (120, 122, 124)), exact=True, tol=0) if q < 2 else None
            if dual:
                with b.at(sg * .70, y, R, ry=90 * sg): b.lathe([(R * .7, -.14), (R, -.12), (R, .12), (R * .7, .14)], (20, 10, 6)[q], RB, exact=True, tol=0)
    for x in (-.45, .45): b.box((x - .06, -3.2, .72), (x + .06, 3.0, 1.0), "DARK")
    b.box((-.9, 1.1, .45), (.9, 2.7, .60), "DARK")
    cab = CABOVER.shell(); yf = -4.14; sf = CABOVER.surf; CABOVER.bars(b, [1.01 + .06 * i for i in range(5)] if q == 0 else (1.07, 1.19), .58, GRY)
    if q == 0:
        for x0 in (-.92, -.06):       # wipers lie on the glass
            t_ = np.linspace(0, 1, 6); c = sf(CABOVER.c0, np.abs(x0 + .62 * t_), 1.53 + .42 * t_, "s+"); b.tube([(x0 + .62 * u, -p[0] - .016, 1.53 + .42 * u) for u, p in zip(t_, c)], .010, 4, K, tol=0)
        for sg in (1, -1):
            c = sf(2.90, 0, 1.36, "x")[0]; b.box((sg * (c[1] - .004), -2.98, 1.34), (sg * (c[1] + .030), -2.82, 1.38), K, .008); b.rod((sg * 1.235, -2.80, 1.30), (sg * 1.235, -2.80, 2.0), .013, 5, K)
    for sg in (1, -1) if q < 2 else ():
        b.box((sg * .84, -3.72, .44), (sg * 1.20, -3.36, .47), ST); b.box((sg * 1.17, -3.72, .44), (sg * 1.20, -3.36, .64), K)       # step under the door
        for k, m in ((.86, AMBR),): c = sf(CABOVER.c0, k + .08, 1.21, "s+")[0]; b.box((sg * (k + .08) - .12, -c[0] - .014, 1.185), (sg * (k + .08) + .12, -c[0] + .02, 1.235), m, .004)
        n = (12, 6)[q]; A = [math.radians(10 + 160 * i / n) for i in range(n + 1)]; ra = .60
        for y in (yb, yc): v = [(sg * k, y - ra * cos(a), R + ra * sin(a) * .93 + d) for d in (0, .014) for a in A for k in (.56, 1.20)]; m2 = 2 * (n + 1); b.add(v, [(m2 * o + 2 * i, m2 * o + 2 * i + 1, m2 * o + 2 * i + 3, m2 * o + 2 * i + 2)[::(1 if o else -1) * sg] for o in (0, 1) for i in range(n)], "RUBBER") if y == yb else None
    b.box((-W + .03, yf - .20, .46), (W - .03, yf + .10, .76), ("SASH", (206, 206, 202)), .04 if q == 0 else 0); plate(b, 0, yf - .206, .60, True, "31 4406", white=True)
    if q < 2:        # between the axles: fuel tank, air tanks, battery box, and the rails that keep people from the wheels
        b.rod((.86, -1.75, .66), (.86, -.55, .66), .27, (16, 9)[q], ST); b.box((-1.14, -1.7, .44), (-.62, -.95, .88), K, .03 if q == 0 else 0); b.rod((-.88, -.75, .70), (-.88, .35, .70), .15, (12, 7)[q], K)
        for sg in (1, -1):
            for z in (.52, .78): b.box((sg * 1.17, -1.95, z - .045), (sg * 1.20, .55, z + .045), ("SASH", (206, 206, 202)))
            for y in (-1.6, -.4, .4): b.box((sg * 1.12, y - .03, .46), (sg * 1.17, y + .03, .98), K)
    for sg in (1, -1) if q < 2 else ():
        b.tube([(sg * (W - .08), yf + .42, 2.46), (sg * (W + .2), yf - .06, 2.46), (sg * (W + .2), yf - .06, 1.6), (sg * (W - .02), yf + .25, 1.5)], .015, 5, K, tol=0); b.box((sg * (W + .2) - .10, yf - .10, 1.70), (sg * (W + .2) + .10, yf - .02, 2.30), K, .02); b.box((sg * (W + .2) - .085, yf - .018, 1.73), (sg * (W + .2) + .085, yf - .016, 2.27), CG)
    if q == 2: [b.box((sg * (W + .2) - .10, yf - .10, 1.70), (sg * (W + .2) + .10, yf - .02, 2.30), K) for sg in (1, -1)]
    # exhaust and air intake behind the cab, body with ribs, hopper
    b.cyl(.075, .9, 3.1, (12, 7, 5)[q], ("ALU", (150, 150, 150))) if False else None
    y0, y1 = -1.86, 2.35; k = (4, 2, 1)[q]; rr = .13; sec = [(W, .95)] + [(W - rr + rr * cos(u), 3.28 - rr + rr * sin(u)) for u in [pi / 2 * i / k for i in range(k + 1)]]; sec += [(-x, z) for x, z in sec[::-1]]; m = len(sec); ys = [y0 + (y1 - y0) * i / (6, 3, 1)[q] for i in range((6, 3, 1)[q] + 1)]; b.add([(x, y, z) for y in ys for x, z in sec], [(o + m + i, o + m + i + 1, o + i + 1, o + i) for o in range(0, m * (len(ys) - 1), m) for i in range(m - 1)] + [tuple(range(m)), tuple(range(m * (len(ys) - 1), m * len(ys)))[::-1]], P)
    if q < 2:
        for y in lin(y0 + .16, y1 - .16, 5): b.box((-W + .10, y - .05, 3.27), (W - .10, y + .05, 3.315), P)
        b.box((-.30, y0 - .10, 1.0), (.30, y0 + .02, 2.9), K); b.rod((.72, y0 - .09, .9), (.72, y0 - .09, 3.42), .06, (10, 6)[q], ("ALU", (150, 150, 150)))
    for sg in (1, -1) if q < 2 else ():
        for y in lin(y0 + .16, y1 - .16, 5): b.box((sg * W - .01 if sg > 0 else -W - .05, y - .05, 1.05), (sg * W + .05 if sg > 0 else -W + .01, y + .05, 3.16), P)
        b.box((sg * W - .02 if sg > 0 else -W - .04, y0, .93), (sg * W + .04 if sg > 0 else -W + .02, y1, 1.07), ("SASH", (70, 72, 74)))
        with side(b, sg * (W + .05)):      # a plate across the ribs says whose it is
            u = sg * .245; b.box((u - .86, 2.00, -.008), (u + .86, 2.56, .006), ("SIGN", (228, 230, 228)), .004); q4(b, u - .84, 2.02, u + .84, 2.075, ("SIGN", (30, 92, 56)), .008); q4(b, u - .84, 2.485, u + .84, 2.54, ("SIGN", (30, 92, 56)), .008)
            with b.at(u, 2.34): b.text("REFUSE COLLECTION", .15, ("SIGN", (28, 84, 52)), z=.009, bold=True)
            with b.at(u, 2.16): b.text("KEEP CLEAR OF THE REAR", .075, ("SIGN", (40, 42, 44)), z=.009, bold=True)
        with side(b, sg * (W + .041)): u0, u1 = sorted((sg * (y0 + .05), sg * (y1 - .05))); tape(b, u0, u1, .975, .002)
    for sg in (1, -1) if q == 2 else ():      # far away the ribs, the plate and the sill are flat strips
        with side(b, sg * (W + .02)):
            u = sg * .245; q4(b, *sorted((sg * y0, sg * y1))[:1], .93, max(sg * y0, sg * y1), 1.07, ("SASH", (70, 72, 74)), 0)
            for y in lin(y0 + .16, y1 - .16, 5): q4(b, sg * y - .05, 1.07, sg * y + .05, 3.12, (CP, (222, 222, 222)), .004)
            q4(b, u - .86, 2.00, u + .86, 2.56, ("SIGN", (228, 230, 228)), .02); q4(b, u - .84, 2.02, u + .84, 2.075, ("SIGN", (30, 92, 56)), .03); q4(b, u - .84, 2.485, u + .84, 2.54, ("SIGN", (30, 92, 56)), .03)
    nr = (9, 5, 3)[q]; hp = [(2.35, .78), (2.35, 3.28), (2.80, 3.27)] + [((1 - t) ** 2 * 2.80 + 2 * t * (1 - t) * 3.72 + t * t * 3.98, (1 - t) ** 2 * 3.27 + 2 * t * (1 - t) * 3.20 + t * t * 2.20) for t in [i / nr for i in range(1, nr + 1)]] + [(4.12, 1.42), (4.12, .92), (3.90, .66), (2.6, .62)]
    for sg in (1, -1):
        with side(b, sg * (W - .02)): pp = [(y * sg, z) for y, z in hp]; b.face(pp[::-1] if sg > 0 else pp, P, 0); q4(b, *sorted((sg * 3.2, sg * 3.32)), 0, 0, P, 0) if False else None
        if q < 2: b.rod((sg * (W + .02), 2.75, 2.95), (sg * (W + .02), 3.72, 1.75), .05, (8, 5, 4)[q], ("SASH", (60, 62, 64))); b.rod((sg * (W + .02), 3.2, 2.40), (sg * (W + .02), 3.80, 1.64), .028, (8, 5, 4)[q], "CHROME")
    for sg in (1, -1): b.add([(sg * (W - .075), y, z) for y, z in ((3.98, 2.20), (4.12, 1.42), (4.12, 1.12), (3.10, .95), (3.05, 1.75))], [(0, 1, 2, 3, 4) if sg < 0 else (4, 3, 2, 1, 0)], RUST)      # cheeks of the trough
    if q < 2:      # the blade that sweeps it out, its hinge and the pipes to the rams
        b.box((-W + .09, 3.22, 1.72), (W - .09, 3.30, 2.02), RUST, .01); b.rod((-W + .08, 3.26, 2.03), (W - .08, 3.26, 2.03), .045, (10, 6)[q], ("SASH", (70, 72, 74)))
        if q == 0:
            for x in (-.6, 0, .6): b.box((x - .03, 3.29, 1.74), (x + .03, 3.34, 2.02), RUST)
            for sg in (1, -1): b.tube([(sg * (W + .01), 2.45, 3.0), (sg * (W + .035), 2.62, 3.02), (sg * (W + .035), 2.75, 2.86)], .012, 5, BKS, tol=0)
    v = [(x, y, z) for y, z in hp for x in (-W + .02, W - .02)]; m = len(hp); iv = 2 + nr; mats = [None] + [P] * (iv - 1) + [None, None, P, "DARK"]
    for mm in (P, "DARK"): b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(1, m - 1) if mats[i] == mm], mm)
    b.add([(-W + .02, 3.98, 2.20), (W - .02, 3.98, 2.20), (W - .075, 3.05, 1.75), (-W + .075, 3.05, 1.75)], [(0, 1, 2, 3)], RUST); b.add([(-W + .075, 3.05, 1.75), (W - .075, 3.05, 1.75), (W - .075, 3.10, .95), (-W + .075, 3.10, .95)], [(0, 1, 2, 3)], RUST); b.add([(-W + .075, 3.10, .95), (W - .075, 3.10, .95), (W - .02, 4.12, 1.12), (-W + .02, 4.12, 1.12)], [(0, 1, 2, 3)], RUST)
    b.box((-W + .02, 4.02, .92), (W - .02, 4.14, 1.16), ("SASH", (190, 60, 40)) if False else P); [b.box((x0, 4.139, .95), (x0 + .22, 4.146, 1.13), RD if i % 2 else YL) for i, x0 in enumerate(lin(-1.12, .9, 8))] if q < 2 else None
    for sg in (1, -1):
        b.box((sg * 1.12 - .072, 4.02, 1.20), (sg * 1.12 + .072, 4.145, 1.62), P, .01); lamps3(b, sg * 1.12, 4.15, 1.41, "raw", .055, up=True); b.box((sg * .98 - .20, 3.86, .60), (sg * .98 + .20, 4.34, .64), GRY) if q < 2 else None; [b.box((sg * .98 + u - .02, 4.02, .62), (sg * .98 + u + .02, 4.06, .95), "DARK") for u in (-.16, .16)] if q < 2 else None; b.rod((sg * 1.16, 4.12, 1.7), (sg * 1.16, 3.96, 2.35), .018, 5, YL) if q < 2 else None
    plate(b, .6, 4.15, .80, False, "31 4406", white=True); b.box((-.5, 2.9, 3.26), (.5, 3.0, 3.36), AMBR) if q < 2 else None
    return [cab, b]
T = dict(truck_box=dict(CD, least=C.OPEN, fn=box, dist=(28, 80, 600)), truck_kitchen=dict(CD, least=C.OPEN, fn=kit, dist=(28, 80, 600)), truck_refuse=dict(CD, least=C.OPEN, fn=refuse, dist=(30, 90, 650)), food_truck=dict(CD, least=C.OPEN, fn=stepvan, dist=(28, 80, 600)))
if __name__ == "__main__": run(T)
