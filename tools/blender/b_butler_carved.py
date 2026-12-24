"""Carved and cast parts of Butler Library that the 4K films show close up:  blender -b --python tools/blender/b_butler_carved.py -- assets/models [names] [--shot DIR]
Sizes were read from rectified drone frames (drone1 14 s, drone2 20 and 22 s: 1 px = 8 mm) and from the walking tour at 1734 to 1764 s.
Fronts face -Y with the wall plane at y = 0; the origin is the middle of the part's lower edge unless noted."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns, ornaments as orn, glyphs
from ornaments import spiral_relief, strip
from b_earl import petal, scroll, disk
CINZEL = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"); OSWALD = os.path.join(mx.ROOT, "tools/fonts/Oswald-Medium.ttf"); SEG = (1, .55, .3)
def new(m="LIMESTONE", t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b
def bx(b, x0, x1, y0, y1, z0, z1, skip="b"): b.box((min(x0, x1), y0, z0), (max(x0, x1), y1, z1), skip)

# ---- column of the great front: no plinth, attic base straight on the ledge, volutes 2.1 m across, abacus 1.56 m ----------------------
def capital(b, r, zt, l):
    """drone2 at 20 s and tour at 1748 s: volutes .83 m high and .73 wide, two turns round a plain eye; a smooth cushion that sags between them; below it a fringe of leaves, a bead and a neck ring. zt: top of the abacus; returns the top of the shaft"""
    R, eye, turns, ex, yf, dep = .455, .066, 2, .66, .60, .055; n = (24, 10, 6)[l]; za = zt - .135; ez = za - R; rr = lambda t: max(eye, R * .53 ** (t / (2 * PI))); band = lambda t: rr(t) - rr(t + 2 * PI)
    prof = ([(0, 0), (0, 1), (.09, 1), (.14, .42), (.50, .46), (.90, .84), (1, .45)], [(0, 0), (0, 1), (.12, .45), (1, .85)], [(0, 0), (0, .8), (1, .6)])[l]; T = np.arange(0, 2 * PI * (turns if l < 2 else 1) + 1e-6, 2 * PI / n)
    for sy in (1, -1):
        for sx in (1, -1):
            b.at(np.diag([sx, sy, 1.])); rows = []
            for x in ((0, .30 * ex, .58 * ex, .82 * ex) if l == 0 else (0, .5 * ex) if l == 1 else (0,)): g = .17 * (1 - (x / ex) ** 2); rows.append([(x, -yf - dep * h - .02 * math.sin(f * PI) * (1 - x / ex), za - f * (band(0) + g)) for f, h in prof])
            for t in T: q = rr(t); w = band(t); u = 1 + .7 * t / (2 * PI * turns); rows.append([(ex + (q - f * w) * math.sin(t), -yf - (dep * h * u + .018 * t / (2 * PI) if h else 0), ez + (q - f * w) * math.cos(t)) for f, h in prof])
            b.grid(A(rows), flip=True); k = (14, 8, 6)[l]; e = rr(T[-1] + 2 * PI) if l < 2 else .24; y0 = -yf - (dep * 1.4 if l < 2 else .03)
            b.grid(A([[(ex + e * c * math.sin(a), y, ez + e * c * math.cos(a)) for a in 2 * PI * np.arange(k) / k] for c, y in ((1.05, -yf + .02), (1.05, y0 - .02), (.80, y0 - .038), (.02, y0 - .044))]).transpose(1, 0, 2), cu=True, flip=True)
    m = (24, 12, 6)[l]; tt = np.linspace(0, 2 * PI, m + 1)[:-1]; ys = [(-1, 1), (-.93, .97), (-.80, .81), (-.55, .61), (-.28, .52), (0, .50)] if l == 0 else [(-1, 1), (-.7, .70), (0, .50)]; ys = ys + [(-y, k) for y, k in ys[-2::-1]]      # bolsters: trumpets with a slim waist
    for sx in (1, -1):
        b.at(np.diag([sx, 1., 1.])); b.grid(A([[(ex + rr(t) * k * math.sin(t), y * yf, ez + (1 - k) * .13 + rr(t) * k * math.cos(t)) for y, k in ys] for t in tt]), cu=True)
    b.at(); ze = za - .50; hw = .15; ne = 24
    if l == 0:
        def eggs(a, rad, z): u = (a * ne / (2 * PI)) % 1 - .5; v = (z - ze) / hw; return rad + .045 * np.clip(1 - (u / .40) ** 2, 0, None) ** .5 * np.sin(np.clip(v, 0, 1) * PI * .8 + .2) - .03 * (np.abs(u) > .42)
        b.lathe([(r, ze)] + [(r * (1.0 + .20 * math.sin(v * PI / 2)), ze + hw * v) for v in (.06, .25, .5, .75, 1.)], ne * 6, mod=eggs); b.lathe([(r * 1.2, ze + hw), (r * 1.0, ze + hw + .06)], 40)
        for i in range(48): a = 2 * PI * i / 48; b.ball((r * 1.035 * math.cos(a), r * 1.035 * math.sin(a), ze - .022), (.030, .030, .024), 5, 3)
        b.lathe([(r, ze), (r, ze - .045), (r + .035, ze - .055), (r + .045, ze - .075), (r + .035, ze - .095), (r + .012, ze - .105)], 48)
    else: b.lathe([(r * .98, ze - .105), (r + .04, ze - .08), (r, ze - .04), (r * 1.02, ze), (r * 1.2, ze + hw), (r, ze + hw + .06)] if l == 1 else [(r, ze - .105), (r * 1.2, ze + hw)], (24, 10)[l - 1])
    b.box((-ex + .06, -yf * .97, za - .26), (ex - .06, yf * .97, za), skip="t"); b.rect([(-.09, za), (-.09, za + .012), (-.05, za + .040), (-.02, za + .052), (-.02, za + .062), (0, za + .066), (0, zt)] if l < 2 else [(-.08, za), (0, za + .06), (0, zt)], .78, .68, bottom=l < 2); return ze - .105
def col(l):
    b = new(); r0, r1, H = .69, .58, 11.25; pr, zb = columns.attic(r0, l); b.lathe(pr, (64, 28, 12)[l]); z1 = capital(b, r1, H, l); columns.shaft(b, r0, r1, zb, z1 + .01, True, l); return b.obj("col", 40)

# ---- bronze lion's head with a ring in its jaw, on the piers either side of the steps: .76 m wide, 1.02 m high ---------------------------------
def lion(tris):
    G = Grid((-.42, -.34, -.03), (.42, .03, 1.06), .0062); m = mat("VERDIGRIS", (150, 178, 164)); rs = np.random.RandomState(5)
    G.ell((0, .0, .60), (.355, .095, .37), .02); G.ell((0, -.05, .60), (.24, .13, .31), .04)
    for s in (1, -1):                                                                                  # mane: long combed locks, swept back from the brow and hanging beside the jaws
        for k, (n, r0, r1, y, w) in enumerate([(13, .235, .375, -.030, .038), (12, .20, .325, -.075, .036), (10, .175, .265, -.110, .030)]):
            for i in range(n):
                a = math.radians(4 + 146 * (i + .5 * (k == 1)) / (n - 1)); d = V(s * math.sin(a) * .98, 0, math.cos(a)); dr = smooth((a - .9) / 1.2); o = V(0, y, .60); p0 = o + d * r0; p1 = o + d * lerp(r0, r1, .55) + V(s * .010, -.030, -.02 * dr); p2 = o + d * r1 * (1.02 if i % 2 else .96) + V(0, .02, -.075 * dr)
                G.tube([p0, lerp(p0, p1, .6) + V(0, -.012, 0), p1, p2], [w * .75, w, w * .85, .012], .007, sp=4, flat=((0, 1, 0), .8))
        G.ell((s * .245, -.115, .865), (.062, .042, .060), .012, rot((0, 1, 0), s * 30)); G.ell((s * .250, -.150, .865), (.036, .030, .036), .008, cut=True)      # ears
        G.ell((s * .135, -.150, .575), (.085, .075, .125), .03); G.ell((s * .075, -.225, .745), (.085, .055, .055), .03)      # cheekbone, brow
        G.tube([(s * .035, -.255, .700), (s * .095, -.262, .712), (s * .165, -.215, .672)], [.018, .026, .016], .014, sp=4)
        G.ell((s * .108, -.232, .655), (.050, .032, .024), .010, cut=True); G.ell((s * .108, -.212, .652), (.034, .026, .027), .003); G.ell((s * .104, -.239, .652), (.010, .008, .010), .002, cut=True)
        G.tube([(s * .065, -.235, .628), (s * .110, -.232, .624), (s * .155, -.205, .640)], [.010, .013, .009], .006, sp=4)
        G.ell((s * .062, -.262, .425), (.078, .062, .066), .022); G.tube([(s * .012, -.312, .425), (s * .070, -.318, .385), (s * .125, -.262, .365)], [.018, .026, .018], .012, sp=4)      # muzzle and lip
        for i in range(3): G.ell((s * (.055 + .028 * i), -.318 + .012 * i, .425 - .018 * i), (.007, .008, .007), .003, cut=True)
        G.ell((s * .032, -.318, .478), (.013, .014, .010), .004, cut=True); G.tube([(s * .085, -.255, .345), (s * .080, -.262, .305)], [.014, .005], .004)
    G.tube([(0, -.235, .775), (0, -.262, .680), (0, -.290, .575), (0, -.312, .505)], [.060, .046, .050, .044], .03, sp=4, flat=((1, 0, 0), 1.15)); G.ell((0, -.322, .488), (.052, .024, .026), .010)
    G.ell((0, -.262, .335), (.098, .085, .036), .008, cut=True); G.ell((0, -.170, .270), (.098, .090, .062), .02); G.ell((0, -.225, .235), (.066, .052, .050), .02); G.ell((0, -.215, .310), (.055, .060, .018), .006)
    G.tube([(0, -.21, .20), (0, -.19, .165)], [.05, .02], .02); an = np.linspace(0, 2 * PI, 25); G.tube([(.150 * math.sin(a), -.232 + .04 * (1 - math.cos(a)) * .5, .152 + .150 * math.cos(a)) for a in an], [.023] * 25, .003)
    G.rough(.0016, 38, 3); return G.mesh("lion", m, tris)

# ---- garland frieze: a crescent of leaves between two discs with folded cloth under them. One unit is 1.21 m wide and carries half a disc either side ----
SW = 1.2115
def knot(G, cx, s):      # half of the drapery between two swags, on the side s of cx (1748 s, square on): pleats behind a ring, a bunch with two folds, a fluttering ribbon end and a berry
    X = lambda x: cx + s * x
    def cloth(P):
        x = s * (P[0] - cx); z = P[2]; top = .375 - .35 * np.maximum(x - .02, 0); w = .125 + .06 * np.clip((.16 - z) / .1, 0, 1); f = np.min([np.abs(z - k - .05 * x) for k in (.135, .225)], 0)
        return np.maximum(np.maximum(.010 - x, x - w), np.maximum(np.maximum(.036 - z, z - top), -P[1] - .017 + .008 * np.exp(-(f / .011) ** 2) - .006 * np.sin(np.clip(x / .13, 0, 1) * PI)))
    G.apply((min(X(-.01), X(.24)), -.045, .01), (max(X(-.01), X(.24)), .02, .40), .003, cloth)
    def pleat(P): x = s * (P[0] - cx); z = P[2]; e = np.sqrt((x / .160) ** 2 + (np.maximum(z - .46, 0) / .125) ** 2); return np.maximum(np.maximum((e - 1) * .13, .30 - z), np.maximum(-x, -P[1] - .010 - .006 * np.cos(np.clip((x - .09) / .07, 0, 1) * 3 * PI)))
    G.apply((min(X(-.01), X(.20)), -.04, .27), (max(X(-.01), X(.20)), .02, .60), .003, pleat)
    G.tube([(X(.0), -.022, .378), (X(.06), -.026, .366), (X(.14), -.024, .325), (X(.21), -.018, .262)], [.008, .008, .009, .007], .003, sp=5)
    G.tube([(X(.010), -.020, .055), (X(.085), -.026, .030), (X(.155), -.026, .050), (X(.200), -.026, .115), (X(.250), -.026, .130), (X(.300), -.022, .100)], [.008, .010, .010, .010, .010, .007], .003, sp=6)
    for a, b in (((.215, .100), (.235, .038)), ((.250, .108), (.275, .036)), ((.285, .095), (.318, .050))): G.tube([(X(a[0]), -.014, a[1]), (X((a[0] + b[0]) / 2 - .006), -.024, (a[1] + b[1]) / 2), (X(b[0]), -.012, b[1])], [.012, .017, .010], .003, sp=5)
    G.ell((X(.352), -.012, .055), (.013, .013, .013), .003)
def hoop(G, cx):
    G.torus((cx, -.024, .49), .082, .018, .003, (0, 1, 0)) if hasattr(G, "torus") else G.tube([(cx + .082 * math.cos(a), -.024, .49 + .082 * math.sin(a)) for a in np.linspace(0, 2 * PI, 21)], [.018] * 21, .003, sp=2)
    G.ell((cx, -.014, .49), (.066, .012, .066), .003)
def swagend(tris):      # one whole knot, for the ends of the row
    G = Grid((-.40, -.075, -.02), (.40, .02, .62), .0050); [knot(G, 0, s) for s in (1, -1)]; hoop(G, 0); return G.mesh("swagend", mat("LIMESTONE"), tris)
def swag(tris):
    h = .0050; W = SW / 2; G = Grid((-W, -.075, -.02), (W, .02, .62), h); m = mat("LIMESTONE"); rs = np.random.RandomState(9)
    def crescent(P):                                                                                    # round below, slightly hollow above
        x, z = P[0], P[2]; lo = .055 + .235 * (np.abs(x) / .42) ** 2.0; hi = .400 + .05 * (np.abs(x) / .40) ** 2; return np.maximum(np.maximum(lo - z, z - hi) * .8, np.maximum(np.abs(x) - .395, np.abs(P[1]) - .014))
    G.apply((-.44, -.04, .03), (.44, .02, .48), .006, crescent)
    def leaf(cx, cz, a, L, y0):                                                                         # five-lobed leaf lying like a shingle, its tip proud of the row below
        ca, sa = math.cos(a), math.sin(a)
        def f(P): dx, dz = P[0] - cx, P[2] - cz; u, v = dx * ca + dz * sa, dz * ca - dx * sa; r = np.sqrt(u * u + v * v); R = L * (.60 + .42 * np.abs(np.cos(2.5 * np.arctan2(v, u))) ** .8); return np.maximum((r - R) * .75, -(y0 + .017 * np.clip((u + L) / (2 * L), 0, 1) - .005 * np.abs(v) / L) - P[1])
        G.apply((cx - L * 1.1, -.06, cz - L * 1.1), (cx + L * 1.1, .02, cz + L * 1.1), .0015, f)
    for s in (1, -1):
        G.tube([(0, -.022, .052), (s * .15, -.022, .075), (s * .29, -.021, .155), (s * .42, -.018, .275), (s * .47, -.014, .305)], [.010, .010, .010, .009, .006], .003, sp=5)      # cord along the rim
        for r in range(5):
            n = (6, 6, 6, 5, 5)[r]
            for i in range(n):
                x = (i + .5 + .25 * (r % 2)) / n * .375 + .008 * rs.randn(); lo = .055 + .235 * (x / .42) ** 2; hi = .420 + .05 * (x / .40) ** 2; z = lerp(lo + .040, hi - .030, (r + .1 + .10 * rs.randn()) / 4.2); leaf(s * x, z, (math.radians(-104 + 62 * x / .4 + 22 * rs.randn())) if s > 0 else PI - math.radians(-104 + 62 * x / .4 + 22 * rs.randn()), .054 + .006 * rs.rand(), .017 + .003 * rs.rand())
        knot(G, s * W, -s); hoop(G, s * W)
    G.ell((0, -.036, .330), (.012, .010, .012), .002)
    for i in range(5): a = i * PI * .4 + PI / 2; G.ell((.028 * math.cos(a), -.034, .330 + .028 * math.sin(a)), (.019, .010, .014), .002, rot((0, -1, 0), math.degrees(a)))
    return G.mesh("swag", m, tris)

# ---- framed reliefs under the three middle windows: the side ones a round seal, the middle one an oval shield under a scroll; 1.80 x 1.42 m, sunk .07 m --------
def seal(tris, mid):
    W, H = .90, 1.42; G = Grid((-W - .03, -.13, -.03), (W + .03, .10, H + (.36 if mid else .02)), .0082); m = mat("LIMESTONE", (242, 238, 232)); G.box((0, .078, H / 2), (W, .012, H / 2), 0, 0)
    def turned(x0, zz, rs, y0=.045, flute=0, zf=(0, 0), k=.004):      # half-round turned piece
        zz, rs = A(zz, float), A(rs, float); r1 = rs.max() + .02
        def f(P):
            r = np.interp(P[2], zz, rs, left=-.05, right=-.05); d = np.hypot(P[0] - x0, P[1] - y0)
            if flute: r = r - .010 * (.5 + .5 * np.cos(np.arctan2(P[0] - x0, y0 - P[1]) * flute)) * ((P[2] > zf[0]) & (P[2] < zf[1]))
            return (d - r) * .7
        G.apply((x0 - r1, y0 - r1, zz[0] - .01), (x0 + r1, y0 + .04, zz[-1] + .01), k, f)
    def leaf(o, a, L, w, y=-.005, s=1): d = V(s * math.cos(a), 0, math.sin(a)); G.tube([V(o[0], y + .02, o[1]), V(o[0], y - .02, o[1]) + d * L * .45, V(o[0], y + .012, o[1]) + d * L], [w * .45, w, w * .12], .004, sp=4, flat=((0, 1, 0), .50)); G.tube([V(o[0], y - .012, o[1]) + d * L * .08, V(o[0], y - .045, o[1]) + d * L * .45, V(o[0], y - .004, o[1]) + d * L * .92], [.004, .0055, .003], .002, cut=True, sp=3)
    zc = .98 if mid else 1.13; x0 = .755
    for s in (1, -1):      # a torch at either edge: flame, collar, reeded bell, a scarf wound round the shaft, turned foot
        z = zc; turned(s * x0, [.03, .05, .12, .15, .16, .185, .195, .21, .48, z - .32, z - .27, z - .06, z - .055, z - .04, z + .035, z + .05, z + .06, z + .085, z + .095, z + .12, z + .13, z + .17, z + .24, z + .29], [.018, .045, .058, .060, .088, .088, .066, .080, .088, .092, .084, .112, .095, .132, .132, .10, .074, .100, .100, .066, .062, .080, .052, .008], flute=11, zf=(z - .27, z - .07))
        t = 8 * s; c = V(s * x0, .045, z - .37); G.apply((s * x0 - .15, -.09, z - .52), (s * x0 + .15, .08, z - .22), .003, lambda P: np.maximum(np.abs((P[2] - c[2]) * math.cos(math.radians(t)) + (P[0] - c[0]) * math.sin(math.radians(t))) - .085, np.hypot(P[0] - c[0], P[1] - c[1]) - .114))
        G.tube([(s * .86, .03, z - .40), (s * .885, .02, z - .56), (s * .85, .03, z - .72)], [.030, .024, .012], .004, sp=4, flat=((0, 1, 0), .5)); G.tube([(s * .66, .02, z - .33), (s * .625, .0, z - .20), (s * .635, .03, z - .05)], [.034, .028, .012], .004, sp=4, flat=((0, 1, 0), .5))
        for i in range(6): a = (12 + 13 * i) if not mid else (4 + 15 * i); g = math.radians(a); q = (.62 * math.sin(g), .72 - .62 * math.cos(g)) if not mid else (.10 + .56 * math.sin(g), .62 - .60 * math.cos(g)); leaf((s * q[0], q[1]), g + .55, .20, .030, .012, s); leaf((s * q[0], q[1]), g - .50, .19, .030, -.002, s)      # two sprays of laurel under the shield
        leaf((s * .10, .055), .10, .22, .032, -.01, s); leaf((s * .30, .06), -.05, .22, .030, 0, s)
    if mid:
        cz = .765; egg = lambda P: (np.sqrt((P[0] / (.565 * (1 - .20 * np.clip((cz - P[2]) / .75, 0, 1) ** 1.7) + 1e-9)) ** 2 + ((P[2] - cz) / .75) ** 2) - 1) * .52
        G.apply((-.60, -.12, 0), (.60, .09, 1.55), .004, lambda P: np.maximum(egg(P), np.abs(P[1] + .005) - .085)); G.apply((-.60, -.12, 0), (.60, .06, 1.55), .010, lambda P: np.maximum(egg(P) + .058, P[1] - .028 + .30 * np.clip(-egg(P) - .058, 0, .2) * .5), cut=True)      # a dished field inside a round rim
        for s in (1, -1): G.tube([(0, -.075, 1.44), (s * .11, -.085, 1.40), (s * .20, -.075, 1.42), (s * .30, -.06, 1.36), (s * .33, -.045, 1.22), (s * .24, -.03, 1.20)], [.075, .070, .050, .040, .028, .012], .008, sp=6); G.tube([(s * .03, -.07, 1.38), (s * .10, -.075, 1.28), (s * .20, -.05, 1.24)], [.060, .050, .008], .010, sp=5)
        G.tube([(0, -.07, 1.40), (0, -.065, 1.27), (0, -.03, 1.20)], [.07, .045, .006], .012, sp=4)
        G.apply((-.60, -.12, 1.42), (.60, .09, 1.80), .004, lambda P: np.maximum(np.maximum(np.abs(P[2] - (1.625 - .10 * (P[0] / .52) ** 2)) - .088, np.abs(P[0]) - .52), np.abs(P[1] + .035 - .04 * (P[0] / .5) ** 2) - .035))      # scroll with the motto
        for s in (1, -1): G.apply((s * .70 - .22, -.08, 1.28), (s * .70 + .22, .09, 1.66), .004, lambda P: np.maximum(np.maximum(np.abs(P[2] - (1.47 + .05 * (s * P[0] - .7))) - .085, np.abs(P[0] - s * .70) - .19), np.abs(P[1] - .01 - .05 * (s * P[0] - .55) ** 2 * 4) - .025))
        for i, u in enumerate((-.34, -.27, -.20, -.13, -.02, .05, .12, .19, .30)): G.tube([(u, -.075, 1.665 - .1 * (u / .52) ** 2), (u + (.02 if i % 2 else 0), -.075, 1.575 - .1 * (u / .52) ** 2)], [.0085, .0085], .002, cut=True)
        fz, k = .72, 1.0; y0 = .012; g = .45
    else:
        cz = .72; an = lambda P: np.hypot(P[0], P[2] - cz); G.apply((-.64, -.12, .06), (.64, .09, 1.40), .004, lambda P: np.maximum(an(P) - .600, np.abs(P[1] - .04) - .045)); G.apply((-.64, -.12, .06), (.64, .09, 1.40), .004, lambda P: np.maximum(np.abs(an(P) - .475) - .020, np.abs(P[1] - .02) - .060)); G.apply((-.5, -.12, .2), (.5, .03, 1.2), .006, lambda P: np.maximum(an(P) - .455, P[1] - .012), cut=True)
        for i in range(44): a = 2 * PI * i / 44; c, q = math.cos(a), math.sin(a); G.tube([(.520 * c, -.006, cz + .520 * q), ((.575 if i % 3 else .56) * c, -.006, cz + (.575 if i % 3 else .56) * q)], [.0075, .0075], .002, cut=True)
        G.box((0, .015, 1.345), (.255, .045, .062), .008, .004)
        for s in (1, -1): G.box((s * .335, .03, 1.33), (.070, .035, .070), .01, .004, rot((0, 1, 0), 8 * s)); G.box((s * .475, .035, 1.30), (.055, .03, .095), .01, .004, rot((0, 1, 0), 24 * s))
        G.tube([(-.36, .0, .40), (.36, .0, .40)], [.012, .012], .004); fz, k, y0, g = .66, .86, .012, .7
    # throned figure with raised arms, rays above her head, an open book and three children before her, all in low relief
    E = lambda x, z, rx, rz: G.ell((x, y0, fz + z), (rx, .055 * g, rz), .010)
    E(0, -.07 * k, .15 * k, .15 * k); E(0, .13 * k, .080 * k, .14 * k); E(0, .32 * k, .042 * k, .055 * k)
    for s in (1, -1):
        G.tube([(s * .07 * k, y0 - .01, fz + .20 * k), (s * .18 * k, y0 - .02, fz + .13 * k), (s * .25 * k, y0 - .01, fz + .26 * k)], [.024, .020, .013], .006, sp=5, flat=((0, 1, 0), g)); G.tube([(s * .06, y0 - .015, fz - .05), (s * .085, y0 - .03, fz - .15), (s * .075, y0 - .01, fz - .25)], [.045, .036, .026], .008, sp=5, flat=((0, 1, 0), g)); E(s * .26 * k, .30 * k, .055 * k, .035 * k); E(s * .23, -.20, .034, .080); E(s * .23, -.095, .020, .024)
        for q in (12, 42, 72): c, n = math.cos(math.radians(q)), math.sin(math.radians(q)); G.tube([(s * .062 * k * c, y0 + .008, fz + (.33 + .072 * n) * k), (s * .125 * k * c, y0 + .010, fz + (.33 + .135 * n) * k)], [.010, .004], .002, sp=2, flat=((0, 1, 0), g))
    return G.mesh("seal", m, tris)

# ---- blocks at the ends of the attic (drone1 at 14 and 150 s): a plain face .93 m high under a barrel with a carved lunette, on the inner side a slope with a roll between two scrolls. y = 0 is the front, z = 0 the top of the attic cornice --------
def endshell(l, g):
    b = new(); q = (20, 10, 6)[l]; a = np.linspace(0, PI, (20, 10, 6)[l] + 1); X = lambda x0, x1: (min(g * x0, g * x1), max(g * x0, g * x1)); bxx = lambda x0, x1, y0, y1, z0, z1, k="d": b.box((X(x0, x1)[0], y0, z0), (X(x0, x1)[1], y1, z1), k); o = lambda P: P if g > 0 else P[::-1]
    bxx(-.76, .76, 0, .95, 0, .93); bxx(-1.10, -.70, .06, .90, 0, .93); bxx(.70, 1.32, .06, .90, 0, .86); b.box((-.80, -.035, .90), (.80, .97, .97), "")
    b.extrude([(.70 * math.cos(t), .97 + .70 * math.sin(t)) for t in a], .06, .95, 0)
    for r0, r1, y in ((.62, .78, -.05), (.54, .62, -.01)): b.grid(A([[(r0 * math.cos(t), .07, .97 + r0 * math.sin(t)), (r0 * math.cos(t), y, .97 + r0 * math.sin(t)), (r1 * math.cos(t), y, .97 + r1 * math.sin(t)), (r1 * math.cos(t), .95, .97 + r1 * math.sin(t))] for t in a]))
    b.ngon([(.78 * math.cos(t), .95, .97 + .78 * math.sin(t)) for t in a][::-1])
    if l < 2:
        for i in range(7): t = 24 + 132 * i / 6; k = math.radians(t); petal(b, (.10 * math.cos(k), 1.10 + .10 * math.sin(k)), t, .36, .15, .06, (6, 4)[l], .055)
        for s in (1, -1): disk(b, (s * .30, 1.10), .115, -.02, .08, q); scroll(b, (s * .30, 1.10), .105, l, s, -.02, .035)
    b.extrude(o([(g * .72, .80), (g * 2.12, .42), (g * 2.12, .66), (g * .74, 1.32)]), .12, .82, 0); b.extrude(o([(g * .72, .40), (g * 2.12, .40), (g * 2.12, .45), (g * .72, .83)]), .14, .80, 0)
    n = (9, 5, 3)[l]; u = np.linspace(0, 1, n); b.tube(np.stack([g * (.80 + 1.28 * u), np.full(n, .22), 1.32 - .60 * u], 1), .095 - .02 * u, (10, 6, 4)[l]); b.tube(np.stack([g * (.80 + 1.28 * u), np.full(n, .72), 1.32 - .60 * u], 1), .095 - .02 * u, (10, 6, 4)[l])
    for x, z, r in ((.88, 1.30, .155), (2.12, .60, .12)): disk(b, (g * x, z), r, .07, .85, q); scroll(b, (g * x, z), r * .92, l, g, .07, .035) if l < 2 else None
    return b.obj("endshell", 42)

# ---- console of the entrance, .29 wide, 1.05 high: a large roll above, a small one below, a leaf on its foot -----------------------------------------------------------------------------
def console(l):      # 1764 s: a long shank with a fringed leaf at the top, one big fluted roll below, an acanthus leaf under it; .965 high, .24 wide
    b = new(t=(252, 246, 238)); Z, w, wr, r, cy, cz = .965, .105, .122, .115, -.135, .335
    t = np.linspace(0, 1, (10, 5, 3)[l]); y = np.interp(t, [0, .12, .35, .6, .8, 1], [-.185, -.186, -.160, -.132, -.124, -.150]); z = Z - t * (Z - cz)
    sec = [(-1, 0), (-.80, .012), (-.70, 0), (-.18, .002), (0, .013), (.18, .002), (.70, 0), (.80, .012), (1, 0)] if l == 0 else [(-1, 0), (0, .008), (1, 0)]
    b.grid(A([[(w * u, q - h, v) for u, h in sec] for q, v in zip(y, z)]))
    for sx in (-1, 1): b.ngon([(sx * w, 0, Z)] + [(sx * w, q, v) for q, v in zip(y, z)] + [(sx * w, 0, z[-1])], flip=sx > 0)
    xs = np.linspace(-1, 1, (25, 7, 3)[l]); an = 2 * PI * np.arange((22, 12, 7)[l]) / (22, 12, 7)[l]; R = r * (.70 + .30 * np.abs(xs) ** 1.4) + (.0055 * np.cos(xs * 6 * PI) if l == 0 else 0)
    b.grid(A([[(wr * u, cy - q * math.sin(a), cz + q * math.cos(a)) for u, q in zip(xs, R)] for a in an]).transpose(1, 0, 2), cu=True)
    for sx in (-1, 1):
        b.ngon([(sx * wr, cy - R[0] * math.sin(a), cz + R[0] * math.cos(a)) for a in an], flip=sx < 0)
        if l < 2: b.at(A([[0, -sx, 0], [1, 0, 0], [0, 0, 1.]]), (sx * wr, cy, cz)); spiral_relief(b, (0, 0), r * .84, 1.8 if l == 0 else 1.1, r * .26, .018, 20 if l == 0 else 9, 90, -1, .003, l == 0); b.at()
    b.box((-w * .62, -.075, .03), (w * .62, 0, cz), "b")
    if l < 2:
        for x, h, wd in ((-.078, .10, .046), (-.046, .155, .050), (0, .235, .056), (.046, .155, .050), (.078, .10, .046)): petal(b, (x, Z - .008), -90, h, wd, .022, 6 if l == 0 else 3, -.187)
        if l == 0:
            for x in (-.062, -.024, .024, .062): petal(b, (x, Z - .008), -90, .085, .034, .034, 4, -.190)
    t = np.linspace(0, 1, 11 if l == 0 else 5); lobes = .19 * np.sin(np.clip(.30 + .64 * t, 0, 1) * PI) ** .7 * (1 + (.15 * np.cos(t * 9 * PI) if l == 0 else 0)) + .012
    strip(b, np.stack([0 * t, np.interp(t, [0, .25, .5, .8, 1], [-.120, -.158, -.150, -.100, -.060]), .27 - .27 * t], 1), np.repeat(V(0, -.96, -.28)[None], len(t), 0), lobes, .020, .022, .020, 7 if l == 0 else 3)
    return b.obj("console", 40)

# ---- bracket under the copper cornice of the upper block: 0.26 wide, 0.34 high, 0.62 deep, top at z = 0 --------------------------------------------------------------------------------------------------------
def bracket(l):
    b = new(); w = .13; n = (8, 4, 2)[l]; P = [(0, -.005), (-.62, -.005), (-.62, -.10)] + [(-.55 + .07 * math.cos(t) - .0, -.13 - .07 * math.sin(t)) for t in np.linspace(PI * .9, PI * .25, n)] + [(lerp(-.48, -.10, t), -.155 - .06 * math.sin(t * PI) - .10 * t) for t in np.linspace(0, 1, n + 1)] + [(-.07 + .07 * math.sin(t) * -1, -.29 - .055 * (1 - math.cos(t))) for t in np.linspace(0, PI * .8, n)] + [(0, -.37)]
    b.grid(A([[(-w, y, z), (w, y, z)] for y, z in P])); b.ngon([(-w, y, z) for y, z in P]); b.ngon([(w, y, z) for y, z in P], flip=True)
    if l == 0:
        for sx in (-1, 1): b.at(A([[0, -sx, 0], [1, 0, 0], [0, 0, 1.]]), (sx * w, -.53, -.11)); spiral_relief(b, (0, 0), .065, 1.1, .02, .015, 8, 90, -1, .0, True)
        b.at()
    return b.obj("bracket", 40)

# ---- cresting of the copper cornice: tall palmette on a post, small one between -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def crest(l, big):
    b = new("COPPER", (226, 226, 220)); h = .52 if big else .28; w = .20 if big else .13; n = (12, 7, 4)[l]; a = np.linspace(-.35, PI + .35, n + 1); b.extrude([(w * math.cos(t) * (1 - .18 * max(0, math.sin(t)) ** 3), h * .52 + h * .48 * math.sin(t)) for t in a] + [(-w * .72, 0), (w * .72, 0)], -.03, .05, .0)
    if l < 2:
        k = 7 if big else 5
        for i in range(k): t = 25 + 130 * i / (k - 1); g = math.radians(t); petal(b, (w * .16 * math.cos(g), h * .30 + h * .06 * math.sin(g)), t, h * (.62 - .16 * abs(t - 90) / 65), w * .52, .035, (5, 3)[l], -.031)
        if l == 0:
            for s in (1, -1): spiral_relief(b, (s * w * .46, h * .15), w * .24, 1.1, w * .11, .018, 8, 90, -s, -.031, True)
    return b.obj("crest", 40)

# ---- wreath of leaves on the end blocks of the frieze, 1.45 m across the ribbons, .95 high ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def wreath(tris):      # two laurel branches tied below, 1.5 m wide, filling the height of the frieze
    G = Grid((-.80, -.13, -.02), (.80, .02, 1.0), .0080); m = mat("LIMESTONE"); K = 1.50; c = V(0, -.01, .485)
    for s in (1, -1):
        an = np.radians(np.linspace(176, 14, 22)); at = lambda a, r: c + V(s * r * K * math.sin(a), 0, r * math.cos(a)); G.tube([at(a, .385) for a in an], list(np.linspace(.088, .060, 22)), .004, flat=((0, 1, 0), .8))
        for i in range(13):
            for q in (-1, 0, 1):
                a = math.radians(172 - 12.6 * i - (5 if q else 0)); r = .385 + .060 * q; o = at(a, r) + V(0, -.060 + .016 * abs(q), 0); g = unit(at(a - .1, r) - at(a, r)); e = unit(g + q * .60 * unit(at(a, r + .1) - at(a, r))); G.tube([o, o + e * .080 + V(0, -.024, 0), o + e * .165], [.018, .042, .006], .004, sp=3, flat=((0, 1, 0), .50))
        G.tube([(s * .02, -.06, .10), (s * .16, -.075, .16), (s * .22, -.06, .06), (s * .05, -.06, .07)], [.022, .034, .028, .014], .005, sp=5, flat=((0, 1, 0), .45)); G.tube([(s * .04, -.06, .10), (s * .10, -.045, .26), (s * .05, -.03, .42)], [.026, .040, .020], .006, sp=5, flat=((0, 1, 0), .45))
    G.ell((0, -.07, .10), (.055, .045, .050), .01)
    G.tube([(0, -.03, .24), (0, -.045, .50), (0, -.05, .74)], [.030, .048, .078], .008, sp=4, flat=((0, 1, 0), .6)); G.ell((0, -.05, .80), (.10, .045, .055), .01)      # a torch stands between the branches, its foot in ribbons and leaves that fill the lower third (drone1 at 14 s)
    for s in (1, -1):
        for x, z, a in ((.10, .20, 40), (.22, .19, 25), (.34, .22, 55), (.15, .31, 65), (.27, .32, 20), (.08, .36, 75)): e = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); p = V(x, -.045, z); q = p + e * .14; G.tube([(s * p[0], p[1], p[2]), (s * (p[0] + q[0]) / 2, p[1] - .025, (p[2] + q[2]) / 2), (s * q[0], q[1] + .02, q[2])], [.014, .034, .006], .005, sp=3, flat=((0, 1, 0), .5))
    return G.mesh("wreath", m, tris)

# ---- hanging drop of fruit and leaves beside the arches of the pavilions: .34 wide, .95 high ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def drop(tris):
    G = Grid((-.22, -.12, -.02), (.22, .02, 1.02), .0058); m = mat("LIMESTONE"); rs = np.random.RandomState(3); G.ell((0, -.01, .40), (.10, .045, .36), .02)
    for k in range(34): t = (k + .5) / 34; w = .115 * math.sin(PI * (.10 + .80 * t)) ** .8; x = rs.uniform(-1, 1) * w; G.ell((x, -.045 + .2 * abs(x) * .5, .06 + .66 * t), rs.uniform(.024, .036, 3) * [1, .9, 1.1], .005)
    for i in range(6):
        for s in (1, -1): z = .10 + .115 * i; G.tube([(s * .06, -.03, z), (s * .125, -.045, z + .035), (s * .17, -.015, z + .0)], [.012, .030, .006], .005, sp=3, flat=((0, 1, 0), .5))
    for s in (1, -1): G.tube([(0, -.04, .80), (s * .09, -.055, .87), (s * .15, -.04, .80), (s * .05, -.035, .78)], [.014, .026, .020, .010], .005, sp=5, flat=((0, 1, 0), .5)); G.tube([(0, -.03, .80), (s * .10, -.035, .70), (s * .17, -.015, .62)], [.018, .022, .008], .005, sp=4, flat=((0, 1, 0), .5))
    G.tube([(0, -.02, .80), (0, -.03, .92), (0, -.02, .99)], [.020, .016, .012], .006); G.ell((0, -.03, .97), (.032, .028, .032), .006); return G.mesh("drop", m, tris)

# ---- stone bench by the door: 2.8 m slab on three scrolled legs, seat .39 above the terrace ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# ---- wrought-iron lantern: z = 0 is 43.00 m, the foot of its bracket plate is at .28 -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def lantern(l):
    """six sides, a corner to the front. Heights and widths read off feb21 1534 and 1536 and the tour at 1760 with a metre scale laid through the solved cameras; the panes are milk glass (GLOBE, 205 in blue: shaders/lampglass.glsl)"""
    UP = V(0, 0, 1); T = (44, 47, 54); I = mat("PAINT", T); b = new("PAINT", T); Y = -.98; R, z0, z1 = .325, 1.905, 2.555; AP = math.cos(PI / 6); hi = l == 0; O = V(0, Y, 0)
    HX = lambda r, z: [(r * math.cos(math.radians(60 * i + 30)), Y + r * math.sin(math.radians(60 * i + 30)), z) for i in range(6)]
    def hexl(pr): b.grid(np.stack([A(HX(r, z)) for r, z in pr], 1), cu=True)
    def side(deg, r):                                                                                 # x along the side, -y outwards, z up; origin r before the axis
        n = V(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0); b.at(np.stack([np.cross(-n, UP), -n, UP], 1), O + n * r)
    def corner(pr, w, d):                                                                             # a moulding that breaks forward round the pier at every corner
        for i in range(6): side(60 * i + 30, R); b.grid(np.stack([A([(w + o, .05, z), (w + o, -d - o, z), (-w - o, -d - o, z), (-w - o, .05, z)]) for o, z in pr], 1)[::-1], cu=True); b.ngon([(w + pr[-1][0], .05, pr[-1][1]), (w + pr[-1][0], -d - pr[-1][0], pr[-1][1]), (-w - pr[-1][0], -d - pr[-1][0], pr[-1][1]), (-w - pr[-1][0], .05, pr[-1][1])]); b.ngon([(w + pr[0][0], .05, pr[0][1]), (w + pr[0][0], -d - pr[0][0], pr[0][1]), (-w - pr[0][0], -d - pr[0][0], pr[0][1]), (-w - pr[0][0], .05, pr[0][1])], flip=True)
        b.at()
    # plate on the wall with a cable up its face, the arm to the drum
    n = (9, 5, 2)[l]; q = np.linspace(0, 1, n); b.box((-.095, -.035, .10), (.095, 0, .84), "b"); b.box((-.075, -.055, .12), (.075, -.03, .82), "b")
    if l < 2:
        for k in range(22 if hi else 8): N = 22 if hi else 8; z = .16 + .46 * (k + .5) / N; b.tube([(-.030, -.062, z - .012), (0, -.074, z), (.030, -.062, z + .012)], .011, 5 if hi else 3, False)
        for s in (-1, 1): b.tube([(s * .058, -.056, .14), (s * .058, -.056, .80)], .010, 5 if hi else 3, False)
    edge = [(0, .60), (-.07, .56)] + [(-.07 - .20 * math.sin(t * PI / 2), .56 + .07 * (1 - math.cos(t * PI / 2))) for t in q[1:]] + [(-.90, .635), (-.90, .765), (0, .80)]
    f = [[(x, y, z) for y, z in edge] for x in (-.052, .052)]; b.ngon(f[0], flip=True); b.ngon(f[1]); b.grid(np.stack([A(f[0]), A(f[1])], 1), cu=True)
    if l < 2:
        for s in (-1, 1): b.tube([(s * .053, -.16, .75), (s * .053, -.85, .725)], .008, 4, False); b.tube([(s * .053, -.16, .665), (s * .053, -.85, .660)], .008, 4, False)
    # drop: a ball, leaves, a moulding; the drum with sunk panels and dentils; the swept skirt, stem and rings
    m = 18 if hi else 10; ro = lambda a, r, z: r * (1 + (.16 * np.abs(np.cos(a * 3 + PI / 2)) - .06) * smooth((z - .515) / .03) * smooth((.605 - z) / .03)); b.lathe([(0, .487), (.011, .491), (.016, .502), (.011, .513), (.014, .520), (.030, .540), (.045, .566), (.066, .590), (.076, .604), (.074, .610)], m * (2 if hi else 1), O, mod=ro if l < 2 else None)
    K = 1.10; hexl([(r * K, z) for r, z in [(0, .600), (.088, .604), (.090, .612), (.082, .620), (.080, .628), (.080, .748), (.083, .752), (.083, .757)]]); hexl([(r * K, z) for r, z in [(.080, .757), (.080, .782), (.088, .788), (.094, .796), (.116, .806), (.120, .812), (.120, .826), (.110, .838), (.088, .852), (.070, .874), (.058, .905), (.050, .950), (.044, 1.000), (.043, 1.030), (.050, 1.038), (.052, 1.048), (.046, 1.056), (.044, 1.074), (.054, 1.084), (.068, 1.094), (.066, 1.104), (.050, 1.116), (.048, 1.130), (.056, 1.142), (.062, 1.152), (.060, 1.166), (.046, 1.180), (0, 1.182)]])
    if hi:
        for i in range(6):
            side(60 * i + 60, .080 * K * AP)
            for p, e in (((-.030, .642), (-.030, .734)), ((.030, .642), (.030, .734)), ((-.030, .642), (.030, .642)), ((-.030, .734), (.030, .734))): b.tube([(p[0], -.001, p[1]), (e[0], -.001, e[1])], .0045, 4, False)
            for k in range(5): u = (k - 2) * .0165; b.box((u - .005, -.008, .760), (u + .005, .004, .779), "b")
        b.at()
    # six S-shaped ribs, each rolled up at its head, and a ball between every two of them
    sp = [(.040, 1.150), (.085, 1.158), (.142, 1.205), (.180, 1.310), (.210, 1.415), (.250, 1.480), (.295, 1.492), (.336, 1.468), (.348, 1.425), (.322, 1.402), (.300, 1.420), (.310, 1.442)]; hw = [.020, .026, .027, .025, .024, .025, .027, .028, .027, .025, .022, .020]; th = [.022, .026, .026, .023, .021, .021, .021, .020, .018, .015, .012, .008]
    if l == 2: sp = [sp[k] for k in (0, 2, 3, 5, 7, 8)]; hw = [hw[k] for k in (0, 2, 3, 5, 7, 8)]; th = [th[k] for k in (0, 2, 3, 5, 7, 8)]
    C = spline(np.concatenate([A(sp), A(hw)[:, None], A(th)[:, None]], 1), (4, 2, 1)[l]); D = np.gradient(C[:, :2], axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N2 = np.stack([-D[:, 1], D[:, 0]], 1)
    for i in range(6):
        side(60 * i + 30, 0); ring = [(1, -.6), (1, .6), (.55, 1), (-.55, 1), (-1, .6), (-1, -.6), (-.55, -1), (.55, -1)] if hi else [(1, -1), (1, 1), (-1, 1), (-1, -1)]
        b.grid(np.stack([np.stack([u * C[:, 2], -(C[:, 0] + v * C[:, 3] * N2[:, 0]), C[:, 1] + v * C[:, 3] * N2[:, 1]], 1) for u, v in ring]), cu=True)
        if l < 2:
            for s in (-1, 1): b.tube([(s * .022, -.319, 1.428), (s * .038, -.319, 1.428)], [.022, .013], 8 if hi else 5)      # eye of the roll
            b.at(); a = math.radians(60 * i + 60); b.ball(O + V(math.cos(a) * .070, math.sin(a) * .070, 1.205), (.030, .030, .034), 10 if hi else 6, 6 if hi else 3)
            side(60 * i + 30, .300); b.extrude([(-.026, 1.470), (.026, 1.470), (.034, 1.505), (.036, 1.580), (-.036, 1.580), (-.034, 1.505)], -.012, .040, .006 if hi else 0); b.tube([(-.040, -.036, 1.540), (.040, -.036, 1.540)], .022, 10 if hi else 5)      # neck between rib and cage with a roll
    b.at()
    # floor of the cage: a rim and a star of six points, open between them
    if l < 2:
        hexl([(.315, 1.575), (.255, 1.575), (.250, 1.585)][::-1])
        for i in range(6): a = math.radians(60 * i + 60); b.tube([O + V(0, 0, 1.578), O + V(math.cos(a) * .26, math.sin(a) * .26, 1.578)], [.030, .010], 4, False)
        b.tube([O + V(0, 0, 1.17), O + V(0, 0, 1.60)], .012, 6, False)
    hexl([(0, 1.592), (.30, 1.592)][::-1]); hexl([(.315, 1.572), (.330, 1.572), (.336, 1.580), (.338, 1.600), (.326, 1.610), (.324, 1.620), (.324, 1.690), (.330, 1.698), (.342, 1.704), (.344, 1.716), (.330, 1.726), (.322, 1.730)])
    corner([(.012, 1.566), (.014, 1.602), (.004, 1.612), (.002, 1.690), (.012, 1.700), (.018, 1.708), (.018, 1.718), (.006, 1.730), (.002, 1.738), (.002, 1.752)], .036, .020)
    # parapet of little balusters before a dark slot, the sill above it
    r1 = .318; hexl([(r1, 1.728), (r1, 1.756), (r1 - .035, 1.756)]); hexl([(r1 - .045, 1.750), (r1 - .045, 1.880)]); hexl([(r1 - .035, 1.868), (r1, 1.868), (r1 + .006, 1.876), (r1 + .010, 1.888), (r1 + .010, 1.898), (r1 - .004, 1.906), (r1 - .030, 1.908)])
    nb = 6; seg = 10 if hi else 5
    for i in range(6):
        side(60 * i + 60, r1 * AP)
        if l < 2:
            for k in range(nb): b.lathe([(.011, 1.756), (.011, 1.764), (.006, 1.770), (.013, 1.786), (.0135, 1.796), (.006, 1.818), (.0055, 1.838), (.011, 1.848), (.011, 1.868)] if hi else [(.010, 1.756), (.013, 1.79), (.006, 1.83), (.010, 1.868)], seg, ((k - 2.5) * .0385, .018, 0))
        else: b.box((-.12, .010, 1.756), (.12, .022, 1.868))
        # front of the pane: round-headed opening with its moulding, imposts and keystone
        W, zs, zt = .150, 2.445, 2.612; w = .1125; na = (14, 7, 4)[l]; an = np.linspace(0, PI, na + 1); arc = [(w * math.cos(a), zs + (z1 - zs) * math.sin(a)) for a in an]; top = [(W * (1 - 2 * k / na), zt) for k in range(na + 1)]
        b.grid(np.stack([A([(x, 0, z) for x, z in arc]), A([(x, 0, z) for x, z in top])], 1))
        for s in (-1, 1): b.ngon([(s * w, 0, 1.90), (s * W, 0, 1.90), (s * W, 0, zt), (s * w, 0, zs)] if s > 0 else [(s * W, 0, 1.90), (s * w, 0, 1.90), (s * w, 0, zs), (s * W, 0, zt)])
        path = [(w, 1.90)] + arc + [(-w, 1.90)]; b.grid(np.stack([A([(x, 0, z) for x, z in path]), A([(x, .030, z) for x, z in path])], 1))
        if l < 2:
            b.tube([(x * 1.0 + .006 * (1 if x > 0 else -1), -.004, z) for x, z in path], .0065, 5 if hi else 3, False)
            b.tube([(x * 1.17, -.003, zs + (z - zs) * 1.17) for x, z in arc], .0055, 5 if hi else 3, False)
            for s in (-1, 1): b.box((min(s * .108, s * .140), -.011, zs - .016), (max(s * .108, s * .140), .004, zs + .002), "b"); b.box((min(s * .110, s * .136), -.007, zs - .026), (max(s * .110, s * .136), .004, zs - .016), "b")
            b.extrude([(-.013, z1 - .012), (.013, z1 - .012), (.020, zt - .004), (-.020, zt - .004)], -.017, .004, .003 if hi else 0)
        if hi: b.at(); 
    b.at()
    # half-round columns at the corners: base, shaft, leaf capital
    for i in range(6):
        a = math.radians(60 * i + 30); c = O + V(math.cos(a), math.sin(a), 0) * (R + .010); sg = (14, 8, 5)[l]
        lf = lambda an, r, z: r * (1 + .20 * np.abs(np.cos(an * 4)) ** 1.5 * smooth((z - 2.560) / .02) * smooth((2.632 - z) / .015)) if hi else r
        b.lathe([(.036, 1.752), (.036, 1.766), (.030, 1.772), (.033, 1.782), (.027, 1.792), (.0255, 1.800), (.0235, 2.540), (.0275, 2.546), (.0275, 2.553), (.024, 2.558), (.025, 2.570), (.029, 2.590), (.027, 2.598), (.030, 2.610), (.038, 2.628), (.036, 2.636), (.042, 2.640), (.042, 2.650)] if l < 2 else [(.034, 1.752), (.025, 1.80), (.024, 2.55), (.040, 2.65)], sg * (2 if hi else 1), c, mod=lf)
        if hi:
            for k in range(8): e = a + (k - 3.5) * PI / 6; p = c + V(math.cos(e), math.sin(e), 0) * .030; o = V(math.cos(e), math.sin(e), 0); b.tube([p + V(0, 0, 2.575), p + o * .006 + V(0, 0, 2.598), p + o * .013 + V(0, 0, 2.606), p + o * .015 + V(0, 0, 2.598)], [.008, .009, .007, .003], 5, False)
    # frieze and cornice, both broken forward over the columns, the low roof
    hexl([(R - .005, 2.600), (R + .004, 2.612), (R + .010, 2.640), (R + .012, 2.655), (R + .002, 2.662), (R + .002, 2.735), (R + .010, 2.742), (R + .018, 2.752), (R + .046, 2.768), (R + .052, 2.774), (R + .052, 2.790), (R + .060, 2.800), (R + .062, 2.812), (R + .054, 2.826), (R + .040, 2.832), (.26, 2.842), (.15, 2.88), (.045, 2.94), (0, 2.945)])
    corner([(.006, 2.650), (.008, 2.660), (.002, 2.668), (.002, 2.735), (.010, 2.744), (.018, 2.754), (.044, 2.770), (.048, 2.776), (.048, 2.792), (.056, 2.802), (.058, 2.814), (.050, 2.830), (.030, 2.838)], .036, .024)
    # milk glass, one flat pane a side
    b.mat(mat("GLOBE", (255, 255, 205)))
    for i in range(6): side(60 * i + 60, r1 * AP - .024); b.ngon([(-.125, 0, 1.895), (.125, 0, 1.895), (.125, 0, z1 + .02), (-.125, 0, z1 + .02)])
    b.at(); b.mat(I)
    # horns: a sickle blade at every corner with a second one that leaves it low down and bends further out
    def blade(c, d, pts, w, k):
        q = spline(A([(x, z, e) for (x, z), e in zip(pts, w)]), (5, 3, 1)[l]); s = np.cross(d, UP); t = np.gradient(q[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); rows = []
        for u, v in ((0, 1.0), (k, .15), (.35 * k, -1.0), (-.35 * k, -1.0), (-k, .15)) if hi else ((0, 1.), (k, -.6), (-k, -.6)): rows.append(c + np.outer(q[:, 0] - t[:, 1] * v * q[:, 2] * -1, d) + np.outer(q[:, 1] - t[:, 0] * v * q[:, 2], UP) + np.outer(u * q[:, 2], s))
        b.grid(np.stack(rows), cu=True)
    for i in range(6):
        a = math.radians(60 * i + 30); d = V(math.cos(a), math.sin(a), 0); c = O + d * (R + .012) + V(0, 0, 2.835)
        b.ball(c + V(0, 0, .004), (.034, .034, .022), 10 if hi else 5, 4 if hi else 2)
        blade(c, d, [(0, 0), (-.012, .13), (-.014, .27), (.006, .41), (.050, .54), (.118, .655)], [.024, .022, .019, .0155, .010, .0015], .85)
        blade(c, d, [(-.004, .10), (.012, .19), (.040, .28), (.082, .355), (.138, .410), (.190, .432)], [.012, .0165, .0155, .012, .007, .001], .7)
    # a lily between every two horns: spear, two arms that roll over and down, a clasp, two feet that roll outwards
    for i in range(6):
        side(60 * i + 60, (R + .018) * AP); z = 2.832; Q = lambda pts, r, s=5: b.tube(spline(A([(x, 0, z + h) for x, h in pts]), (5, 2)[l] if l < 2 else 1), np.interp(np.linspace(0, 1, (len(pts) - 1) * ((5, 2)[l] if l < 2 else 1) + 1), np.linspace(0, 1, len(r)), r), s if hi else 3, False)
        if l < 2:
            b.grid(np.stack([np.stack([x * A([.007, .014, .022, .026, .021, .011, .001]), A([y] * 7) * A([.7, .9, 1, 1, .9, .6, .1]), z + A([.075, .105, .135, .165, .195, .222, .252])], 1) for x, y in ((1, 0), (.0, .013), (-1, 0), (.0, -.013))])[::-1], cu=True)
            for s in (-1, 1):
                Q([(s * .010, .072), (s * .016, .105), (s * .032, .138), (s * .062, .155), (s * .088, .138), (s * .090, .110), (s * .074, .100), (s * .068, .116)], [.008, .011, .014, .015, .013, .011, .010, .008], 7)
                Q([(s * .010, .070), (s * .022, .040), (s * .048, .014), (s * .082, .010), (s * .106, .030), (s * .102, .058), (s * .082, .060), (s * .084, .044)], [.009, .011, .012, .013, .012, .011, .009, .008], 7)
                if hi: b.ball((s * .072, 0, z + .112), (.013, .013, .013), 8, 5); b.ball((s * .090, 0, z + .046), (.013, .013, .013), 8, 5)
            b.box((-.030, -.015, z + .064), (.030, .015, z + .080)); b.box((-.012, -.010, z - .004), (.012, .010, z + .070))
        else: b.ngon([(-.085, 0, z), (.085, 0, z), (.09, 0, z + .13), (.02, 0, z + .15), (0, 0, z + .25), (-.02, 0, z + .15), (-.09, 0, z + .13)])
    b.at()
    # stays to the wall: two from the frieze, a stout turned one from the foot of the cage
    for p, e in ((V(-.30, Y + .17, 2.66), V(-.66, -.02, 2.545)), (V(.30, Y + .17, 2.66), V(.66, -.02, 2.545))):
        b.tube([p, e], .0105, 6 if hi else 3, False); u = unit(p - e)
        if l < 2: b.tube([e, e + u * .035], [.030, .030], 6); b.tube([e + u * .035, e + u * .05], [.018, .012], 6, False)
    k = [(0, .013), (.12, .013), (.16, .022), (.20, .015), (.55, .017), (.72, .024), (.80, .015), (.92, .015), (1, .015)]; p, e = V(0, Y + .30, 1.60), V(0, -.02, 1.56); b.tube([lerp(p, e, t) for t, _ in k], [r for _, r in k], 8 if hi else 4, False)
    if l < 2: b.tube([e, e + V(0, -.035, 0)], .034, 6)
    return b.obj("lantern", 32)

# ---- reading-room window: three lights wide, a lattice of eight-rayed panes .835 m high behind heavy transoms, a palmette between scrolls on the sill (1748, square on) -----------
def lathe(b, pr, n, c=(0, 0)):
    an = 2 * PI * np.arange(n) / n; b.grid(np.stack([np.stack([c[0] + r * np.cos(an), c[1] + r * np.sin(an), np.full(n, z)], 1) for r, z in pr], 1), cu=True)
def boss(b, x, y, z, pr, n):
    an = 2 * PI * np.arange(n) / n; b.grid(np.stack([np.stack([x + r * np.sin(an), np.full(n, y - p), z + r * np.cos(an)], 1) for r, p in pr], 1), cu=True, flip=True)
def grille(l):
    GW, GH, D = 2.36, 8.19, (42, 46, 44); b = new("SASH", D); x1 = GW / 2; w = .075; bx = lambda x0, x1, y0, y1, z0, z1, k="b": b.box((x0, y0, z0), (x1, y1, z1), k)
    def bar(p, q, w, y0, y1):
        p, q = A(p, float), A(q, float); d = unit(q - p); n = V(-d[1], d[0]) * w / 2; f = [(k[0], y0, k[1]) for k in (p - n, q - n, q + n, p + n)]; b.ngon(f)
        if l == 0: g = [(x, y1, z) for x, _, z in f]; [b.ngon([f[i], g[i], g[(i + 1) % 4], f[(i + 1) % 4]]) for i in (0, 2)]
    for s in (-1, 1): bx(min(s * x1, s * (x1 - w)), max(s * x1, s * (x1 - w)), -.06, .06, 0, GH, "btd")
    bx(-x1, x1, -.06, .06, 0, .09); bx(-x1, x1, -.06, .06, GH - .09, GH)
    for x in (-.393, .393): bx(x - .034, x + .034, -.075, .05, 0, GH, "btd")
    Z = [.045, .7775, 1.51, 2.345, 3.18, 4.015, 4.85, 5.685, 6.52, 7.355, GH - .045]      # two rows of stars between the transoms of the window, which stand behind the lattice
    for z in Z[2:-1:2]: bx(-x1, x1, .035, .11, z - .055, z + .055, "blr")
    for z in Z[1:-1]:
        if l < 2: bx(-x1, x1, -.035, .02, z - .017, z + .017, "blr")
        else: b.ngon([(-x1, -.03, z - .02), (x1, -.03, z - .02), (x1, -.03, z + .02), (-x1, -.03, z + .02)])
    if l < 2:
        for c in (-.780, 0, .780):
            for z0, z1 in zip(Z, Z[1:]):
                zc = (z0 + z1) / 2; hx, hz = .352, (z1 - z0) / 2 - .015
                for dx, dz in ((hx, 0), (0, hz), (hx, hz), (-hx, hz)): bar((c - dx, zc - dz), (c + dx, zc + dz), .018 if l == 0 else .022, -.030 + .001 * (dx == 0), .0)
                boss(b, c, -.028, zc, [(.060, 0), (.060, .012), (.045, .020), (.040, .034), (.016, .042), (.001, .043)] if l == 0 else [(.060, .012), (.001, .03)], 8 if l == 0 else 6)
    b.mat(mat("VERDIGRIS", (98, 134, 126)))
    if l == 2: b.ngon([(-.13, -.12, .05), (.13, -.12, .05), (.25, -.12, .40), (.13, -.12, .72), (-.13, -.12, .72), (-.25, -.12, .40)]); return b.obj("grille", 30)
    rs = (9, 5)[l]; t = np.linspace(0, 1, rs)
    us = A((0, .12, .28, .45, .62, .77, .87, .93, .97, .992, 1.) if l == 0 else (0, .3, .62, .86, .96, 1.), float); fine = np.linspace(0, 1, 60); C, Dn = [], []      # nine hollow lobes that bend outwards and close into a rounded shell with sharp rims
    for i in range(-5, 6):
        r = i / 4; ph = np.radians(26 * r + 100 * r * fine ** .75); ln = .485 - .235 * min(1.2, abs(r)) ** 1.25; X = ln * np.concatenate([[0], np.cumsum((np.sin(ph[1:]) + np.sin(ph[:-1])) / 2) / 59]); Z = ln * np.concatenate([[0], np.cumsum((np.cos(ph[1:]) + np.cos(ph[:-1])) / 2) / 59])
        C.append(np.stack([np.interp(us, fine, X), np.interp(us, fine, Z)], 1)); g = np.interp(us, fine, ph); Dn.append(np.stack([np.sin(g), np.cos(g)], 1))
    for i in sorted(range(1, 10), key=lambda i: -abs(i - 5)):
        rows = []
        for k, u in enumerate(us):
            e = min(.066, .30 * (np.linalg.norm(C[i][k] - C[i - 1][k]) + np.linalg.norm(C[i + 1][k] - C[i][k])) + .010); v = max(0, (u - (.70 if i == 5 else .87)) / (.303 if i == 5 else .1303)); e = max(.004, e * (math.sqrt(max(0, 1 - v * v)) if i != 5 else max(0, 1 - v) ** .75)); d = Dn[i][k]; q = V(d[1], 0, -d[0]); P = V(C[i][k][0], -.105 - .075 * math.sin(PI * min(1, u * .86)) - .006 * (i % 2), .165 + C[i][k][1]); h = .032 * min(1, u * 4) * min(1, e / .03)
            rows.append([P - q * e, P - q * e * .80 + V(0, .004, 0), P - q * e * .42 + V(0, h * .8, 0), P + V(0, h, 0), P + q * e * .42 + V(0, h * .8, 0), P + q * e * .80 + V(0, .004, 0), P + q * e] if l == 0 else [P - q * e, P + V(0, h, 0), P + q * e])
        b.grid(A(rows))
    for s in (-1, 1):                                                                                 # two scrolls at its foot, half a palmette in either corner
        u = np.linspace(0, 1, (22, 12)[l]); g = -PI / 2 + s * u * 2.6 * PI; r = .085 * (1 - u) ** .8 + .014; b.tube(np.stack([s * .085 + r * np.cos(g), np.full(len(u), -.12), .115 + r * np.sin(g)], 1), .020 * (1 - .4 * u), 5)
        for i in range(4): a = math.radians(-s * (6 + 27 * i)); L = .25 - .03 * i; d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); o = V(s * (x1 - .02), -.09, .10); b.grid(A([[P - q * e, P + V(0, -.028, 0), P + q * e] for P, e in ((o + d * L * v, .010 + .034 * math.sin(min(1, v * 1.02) * PI * .8)) for v in t[::(1, 2)[l]])]))
        boss(b, s * (x1 - .05), -.09, .10, [(.07, 0), (.07, .03), (.03, .05), (.001, .052)], 10)
    boss(b, 0, -.10, .23, [(.05, 0), (.05, .05), (.03, .075), (.001, .08)], 10); bx(-.17, .17, -.17, 0, 0, .05); return b.obj("grille", 30)

# ---- side door (1606): spear grilles before the narrow windows, bronze standards with a globe under an eagle --------------------------------------------------------------------------------------------
def spears(l):
    b = new("PAINT", (62, 74, 70)); n = 7; W = .43; top = 1.66
    for z in (.07, .74, 1.24): b.box((-W - .03, -.018, z - .016), (W + .03, .018, z + .016), "blr" if l else "")
    def spear(x, z1, r, c):
        b.mat(mat("PAINT", c)); b.tube([(x, 0, 0), (x, 0, z1 - .17)], r, (6, 4, 3)[l], False)
        if l < 2: b.ball((x, 0, z1 - .165), (.019, .019, .014), 6, 3); k = b.verts([(x - .026, 0, z1 - .10), (x, -.012, z1 - .10), (x + .026, 0, z1 - .10), (x, .012, z1 - .10), (x, 0, z1), (x, 0, z1 - .155)]); [(b.face(k + i, k + (i + 1) % 4, k + 4), b.face(k + (i + 1) % 4, k + i, k + 5)) for i in range(4)]
        else: b.ngon([(x - .02, 0, z1 - .14), (x + .02, 0, z1 - .14), (x, 0, z1)])
    for i in range(n): spear(-W + 2 * W * (i + .5) / n, top, .0095, (92, 132, 118))
    for i in range(n + 1): spear(-W + 2 * W * i / n, .92, .008, (70, 92, 86))
    return b.obj("spears", 30)
def eaglelamp(l):      # 1606 s, both lamps measured: globe centre 3.16 over the foot, wing tips 4.10, foot .77 wide
    G = (176, 250, 240); b = new("VERDIGRIS", G); n = (28, 14, 8)[l]
    lathe(b, [(.385, 0), (.388, .022), (.372, .050), (.352, .058), (.335, .066), (.330, .085), (.306, .172), (.302, .186), (.312, .196), (.302, .216), (.278, .222), (.284, .240), (.268, .262), (.250, .268), (.252, .284), (.225, .296), (.190, .325), (.170, .352), (.170, .362), (.188, .372), (.190, .392), (.178, .408), (.140, .420), (.122, .440), (.120, .478), (.135, .496)] if l == 0 else [(.385, 0), (.36, .055), (.30, .18), (.27, .26), (.18, .34), (.19, .39), (.122, .44), (.13, .50)], n)
    lathe(b, [(.13, .492), (.168, .512), (.178, .552), (.165, .598), (.120, .626), (.092, .634), (.084, .650), (.090, .745), (.098, .772), (.106, .780), (.106, .804), (.088, .812), (.084, .822)] if l < 2 else [(.13, .49), (.19, .55), (.10, .63), (.09, .82)], n)
    if l < 2:
        k = 8 if l == 0 else 6                                                                        # the bunch of folded leaves over the foot
        for i in range(k):
            a = 2 * PI * (i + .5) / k; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); u = np.linspace(-1, 1, 7 if l == 0 else 3); w = .066
            pr = ((.120, .628, .55), (.172, .634, .85), (.203, .606, 1.0), (.206, .560, .96), (.190, .522, .66), (.176, .512, .20)); b.grid(A([[(w * q * v, -r + .020 * q * q - .008 * math.cos(q * 3 * PI) * v, z - .010 * q * q) for q in u] for r, z, v in pr]))
        if l == 0:
            for i in range(12): a = 2 * PI * i / 12; b.ball((.096 * math.cos(a), .096 * math.sin(a), .768), (.013, .013, .020), 5, 4)
        b.at()
    m = 48 if l == 0 else 12 if l == 1 else 6; an = 2 * PI * np.arange(m) / m; fl = (lambda r: r * (1 - .045 * (.5 + .5 * np.cos(an * 12)) ** 2)) if l == 0 else (lambda r: np.full(m, r * .98))      # twelve very shallow flutes
    b.grid(np.stack([np.stack([fl(r) * np.cos(an), fl(r) * np.sin(an), np.full(m, z)], 1) for r, z in ((.084, .82), (.083, 1.2), (.080, 1.9), (.075, 2.60))], 1), cu=True)
    b.mat(mat("VERDIGRIS", (150, 206, 176)))                                                          # capital with a row of leaves, the drip dish, the roped neck
    lathe(b, [(.076, 2.598), (.094, 2.604), (.094, 2.622), (.080, 2.632), (.078, 2.70), (.088, 2.775), (.100, 2.800), (.128, 2.818), (.178, 2.846), (.203, 2.880), (.206, 2.898), (.196, 2.908), (.130, 2.918), (.116, 2.932), (.134, 2.944), (.140, 2.962), (.132, 2.980), (.118, 2.988), (.126, 3.000), (.122, 3.012)] if l < 2 else [(.076, 2.60), (.08, 2.75), (.204, 2.88), (.12, 2.94), (.13, 3.0)], n)
    if l == 0:
        for i in range(9): a = 2 * PI * i / 9; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); b.grid(A([[(w * q, -r - .006 * (1 - abs(q)), z) for q in (-1, 0, 1)] for r, z, w in ((.080, 2.632, .024), (.083, 2.70, .028), (.092, 2.752, .022), (.112, 2.772, .012), (.118, 2.762, .003))]))
        b.at(); t = np.arange(36) * 2 * PI / 36
        for a in t: c, q = math.cos(a), math.sin(a); b.box((.137 * c - .007, .137 * q - .007, 2.948), (.137 * c + .007, .137 * q + .007, 2.976))
    b.mat(mat("GLOBE", (255, 255, 225))); q = np.linspace(-1.02, 1.12, (12, 8, 5)[l]); lathe(b, [(.234 * math.cos(a), 3.16 + .234 * math.sin(a)) for a in q], (24, 14, 8)[l])
    b.mat(mat("VERDIGRIS", (88, 112, 118)))                                                           # greyer above the globe: leaf dish, stem with two collars, ball and eagle
    lathe(b, [(.118, 3.360), (.128, 3.372), (.132, 3.398), (.148, 3.418), (.146, 3.440), (.118, 3.462), (.072, 3.474), (.062, 3.496), (.046, 3.510), (.043, 3.556), (.052, 3.568), (.030, 3.588), (.027, 3.600), (.025, 3.772), (.034, 3.784), (.030, 3.798), (.034, 3.806), (.043, 3.826), (.045, 3.848), (.038, 3.870), (.018, 3.884), (0, 3.89)] if l < 2 else [(.13, 3.37), (.147, 3.43), (.05, 3.5), (.026, 3.6), (.026, 3.78), (.045, 3.85), (0, 3.89)], (18, 8, 5)[l])
    if l == 0:
        for r0, r1, z0, z1, k, w in ((.138, .156, 3.446, 3.404, 12, .034), (.044, .062, 3.574, 3.560, 6, .024), (.030, .050, 3.796, 3.780, 6, .020)):
            for i in range(k): a = 2 * PI * i / k; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); b.grid(A([[(w * q * v, -r, z) for q in (-1, 0, 1)] for r, z, v in ((r0, z0 + .012, .8), (r1, z0 + .010, 1), (r1 + .010, (z0 + z1) / 2, .8), (r1 + .004, z1, .1))]))
        b.at()
    z = 3.945; b.ball((0, .006, z), (.026, .032, .058), 9 if l == 0 else 5, 6 if l == 0 else 4); b.ball((0, -.016, z + .066), (.017, .021, .022), 8 if l == 0 else 5, 5 if l == 0 else 3)
    if l < 2: k = b.verts([(-.008, -.032, z + .070), (.008, -.032, z + .070), (0, -.030, z + .080), (0, -.056, z + .056)]); b.face(k, k + 1, k + 3); b.face(k + 1, k + 2, k + 3); b.face(k + 2, k, k + 3); b.box((-.018, .010, z - .09), (.018, .044, z - .03))
    for s in (-1, 1):                                                                                 # wings lifted in a V, a notched trailing edge
        f = 7 if l == 0 else 3; t = np.linspace(0, 1, f); lead = np.stack([s * (.022 + .056 * t ** .8), -.004 + .022 * t, z - .010 + .165 * t], 1); w = np.interp(t, [0, .25, .6, .88, 1], [.030, .058, .054, .036, .012]); d = V(s * .88, .10, -.46)
        trail = lead + d * w[:, None] + V(0, .016, 0); b.grid(np.stack([lead, (lead + trail) / 2 + V(0, -.007, 0), trail], 1), flip=s < 0); b.grid(np.stack([trail, (lead + trail) / 2 + V(0, .006, 0), lead], 1), flip=s < 0)
        if l == 0:
            for i in range(f - 1): e = trail[i] + d * .010 + V(0, 0, -.012); b.ngon([lerp(trail[i], lead[i], .3), e, lerp(trail[i + 1], lead[i + 1], .1)][::s])
    return b.obj("eaglelamp", 32)

def sideconsole(b, x, z1, l):      # tall slender bracket of the side doors: three reeds from a volute down to a small roll, a long leaf under it; .18 wide, 1.35 high
    w = .088; n = (22, 9, 5)[l]; t = np.linspace(0, 1, n); H = .86; z = z1 - H * t; y = -np.interp(t, [0, .06, .16, .28, .45, .65, .85, 1], [.325, .345, .340, .285, .215, .165, .135, .130])
    u = np.linspace(-1, 1, 19 if l == 0 else 4 if l == 1 else 2); h = .016 * np.abs(np.cos(u * 1.5 * PI)) ** .5 if l == 0 else 0 * u
    b.grid(A([[(x + w * a, q - k, v) for a, k in zip(u, h)] for q, v in zip(y, z)]))
    for s in (-1, 1): b.grid(A([[(x + s * w, q, v), (x + s * w, .01, v)] for q, v in zip(y, z)]), flip=s < 0)
    an = 2 * PI * np.arange((14, 8, 6)[l]) / (14, 8, 6)[l]; zr = z1 - H - .035; r = .060                 # the small roll
    b.grid(A([[(x + w * 1.08 * a, -.105 - (r - (.012 * (1 - abs(math.cos(a * 1.5 * PI))) if l == 0 else 0)) * math.sin(q), zr + r * math.cos(q)) for a in np.linspace(-1, 1, 13 if l == 0 else 3)] for q in an]).transpose(1, 0, 2), cu=True)
    for s in (-1, 1):
        b.ngon([(x + s * w * 1.08, -.105 - r * math.sin(q), zr + r * math.cos(q)) for q in an], flip=s < 0)
        if l == 0: b.at(A([[0, -s, 0], [1, 0, 0], [0, 0, 1.]]), (x + s * w, -.175, z1 - .13)); spiral_relief(b, (0, 0), .125, 1.5, .034, .020, 18, 90, -1, .002, True); b.at()
    b.box((x - w * .7, -.05, zr - .40), (x + w * .7, .01, zr), "b"); t = np.linspace(0, 1, 13 if l == 0 else 5)                                                                   # leaf, narrow, with a curled foot
    zz = zr - .045 - .375 * t; yy = np.interp(t, [0, .2, .5, .8, .93, 1], [-.105, -.112, -.086, -.066, -.082, -.070]); ww = np.interp(t, [0, .15, .45, .8, .93, 1], [.060, .076, .062, .040, .050, .030]) * (1 + (.16 * np.cos(t * 10 * PI) if l == 0 else 0))
    b.grid(A([[(x + p * a, q + .020 * a * a - (.010 if abs(a) < .1 else 0), v) for a in ((-1, -.5, 0, .5, 1) if l == 0 else (-1, 0, 1))] + [] for p, q, v in zip(ww, yy, zz)]))
    b.grid(A([[(x - p, q + .02, v), (x - p, .01, v)] for p, q, v in zip(ww, yy, zz)]), flip=True); b.grid(A([[(x + p, q + .02, v), (x + p, .01, v)] for p, q, v in zip(ww, yy, zz)]))

def slimconsole(l): b = new("LIMESTONE", (250, 243, 231)); sideconsole(b, 0, 0, l); return b.obj("slimconsole", 32)      # the same bracket by itself, for the hoods of the middle windows; origin at the top on the wall

# ---- side door (east 1606 s, the west one after it): stone case with ears, frieze with two rosettes, tongues, hood on slender consoles; bronze frame, transom light, two leaves. Origin on the landing, wall face y = 0; opening 2.10 x 4.20
def sidedoor(l):
    S = (250, 243, 231); b = new("LIMESTONE", S); X = lambda s, a, c, z0, z1, d, y1=.03: b.box((min(s * a, s * c), -d, z0), (max(s * a, s * c), y1, z1), "b"); C = lambda w, z0, z1, d: b.box((-w, -d, z0), (w, .03, z1), "b")
    for s in (-1, 1):
        X(s, 1.05, 1.35, 0, 4.20, .022, .26); X(s, 1.35, 1.425, 0, 4.18, .046); X(s, 1.425, 1.50, 0, 4.08, .072); X(s, 1.42, 1.51, 4.07, 4.52, .046); X(s, 1.51, 1.572, 4.07, 4.62, .072); X(s, 1.50, 1.576, 4.05, 4.085, .078)
        if l < 2: X(s, 1.480, 1.505, 0, 4.06, .080); X(s, 1.552, 1.577, 4.085, 4.64, .080)
    b.box((-1.42, -.022, 4.20), (1.42, .26, 4.50), "b"); C(1.51, 4.50, 4.605, .046); C(1.572, 4.605, 4.64, .072); C(1.580, 4.64, 4.665, .088); C(1.590, 4.665, 4.695, .104)
    C(1.60, 4.695, 4.98, .016); C(1.60, 4.98, 5.00, .050); C(1.60, 5.00, 5.105, .040); C(1.60, 5.105, 5.125, .098)
    if l < 2:
        n = 80 if l == 0 else 40; b.mat(mat("LIMESTONE", (214, 203, 190)))
        for k in range(n): x = -1.58 + 3.16 * k / (n - 1); b.box((x - .0125, -.082, 5.008), (x + .0125, -.03, 5.100), "bt")
        b.mat(mat("LIMESTONE", S))
        for s in (-1, 1): rosette(b, s * 1.335, -.016, 4.84, .076, l)
    hw = 1.80; pr = [(0, 5.12), (.36, 5.125), (.36, 5.15), (.372, 5.156), (.380, 5.160), (.396, 5.215), (.396, 5.235), (.412, 5.240), (.412, 5.258), (.425, 5.262), (.436, 5.290), (.462, 5.316), (.490, 5.334), (.495, 5.352), (0, 5.385)] if l < 2 else [(0, 5.12), (.36, 5.125), (.40, 5.23), (.495, 5.35), (0, 5.385)]
    b.grid(A([[(-hw - o + .36 if o else -hw, 0, h), (-hw - o + .36 if o else -hw, -o, h), (hw + o - .36 if o else hw, -o, h), (hw + o - .36 if o else hw, 0, h)] for o, h in pr]).transpose(1, 0, 2))
    if l < 2:                                                                                          # eggs under the drip edge
        n = 40 if l == 0 else 26; e = 2 * (hw + .03) / n
        for k in range(n):
            x = -hw - .03 + e * (k + .5)
            if l: bead(b, x, -.385, 5.188, e * .36); continue
            b.ball((x, -.384, 5.192), (.030, .026, .034), 7, 5, -.9); b.box((x + e * .44, -.402, 5.158), (x + e * .56, -.37, 5.226), "b")
    for s in (-1, 1): sideconsole(b, s * 1.695, 5.125, l)
    # ---- bronze, weathered blue-green, .20 back in the opening
    B = mat("PAINT", (48, 58, 66)); b.mat(B); y = .20
    for s in (-1, 1): bar2(b, s * .93, s * 1.05, .10, 4.20, y, .07, "btd"); bar2(b, s * .86, s * .93, .10, 3.84, y, .02, "btd"); bar2(b, s * .92, s * 1.05, 3.80, 3.90, y, .085); bar2(b, s * .92, s * 1.05, .10, .30, y, .085)
    for z0, z1, d in ((3.77, 3.84, .02), (3.84, 3.90, .06), (3.90, 4.035, .045), (4.035, 4.06, .075), (4.06, 4.10, .10), (4.10, 4.14, .13), (4.14, 4.20, .16)): bar2(b, -1.05, 1.05, z0, z1, y, d)
    if l == 0:
        for k in range(6): boss(b, -.90 + .36 * k, y - .045, 3.967, [(.036, 0), (.036, .008), (.022, .014), (.001, .018)], 9)
        for k in range(5): x = -.90 + .36 * (k + .5); a = np.linspace(-1, 1, 7); b.tube(np.stack([x + a * .15, 0 * a + y - .050, 3.967 + .022 * np.sin(a * PI) * (1 if k % 2 else -1)], 1), .007, 4)
    bar2(b, -.93, .93, 2.32, 2.47, y, .04); bar2(b, -.86, .86, 2.36, 2.43, y, .052); bar2(b, -.95, .95, 2.47, 2.50, y, .085); bar2(b, -.96, .96, 2.50, 2.525, y, .105); bar2(b, -.86, .86, 2.525, 2.545, y, .02)
    if l < 2: b.ball((0, y - .06, 2.585), (.036, .026, .058), 8 if l == 0 else 5, 6 if l == 0 else 4)
    if l < 2:
        for x in (-.69, -.20, .20, .69): bar2(b, x - .009, x + .009, 2.53, 3.78, y, .008, "btd"); bar2(b, x - .009, x + .009, .40, 2.25, y, .008, "btd")
        for z in (2.76, 3.53): bar2(b, -.86, .86, z - .009, z + .009, y, .008)
    for s in (-1, 1): bar2(b, 0, s * .066, .12, 2.32, y, .015, "btd"); bar2(b, s * .815, s * .86, .12, 2.32, y, .015, "btd"); bar2(b, 0, s * .86, 2.25, 2.32, y, .015); bar2(b, 0, s * .86, .12, .40, y, .015)
    bar2(b, -.018, .018, .12, 2.32, y, .034, "btd"); b.mat(mat("VERDIGRIS", (92, 122, 138)))
    for s in (-1, 1): bar2(b, s * .085, s * .80, .15, .37, y, .026)
    if l < 2:
        b.mat(mat("PAINT", (128, 92, 74)))
        for s in (-1, 1):
            for z in (1.06, 1.26): b.tube([(s * .05, y - .075, z), (s * .87, y - .075, z)], .012, 6 if l == 0 else 4)
            for x in (.13, .83): b.tube([(s * x, y - .072, 1.04), (s * x, y - .072, 1.28)], .009, 5)
            for x in (.055, .855): b.box((s * x - .014, y - .078, 1.245), (s * x + .014, y, 1.275)); b.box((s * x - .014, y - .078, 1.045), (s * x + .014, y, 1.075))
    b.mat(mat("GRANITE", (226, 216, 210))); b.box((-1.05, -.03, -.02), (1.05, .34, .10), "b"); return b.obj("sidedoor", 32)

def fitted(txt, cap, width, steps):
    """glyph outlines scaled to the capital height and spaced out to the measured width"""
    H = glyphs.text_mesh("H", CINZEL, 1, 1)[0][:, 1]; k = cap / (H.max() - H.min()); w = lambda q: (lambda v: v[:, 0].max() - v[:, 0].min())(glyphs.text_mesh(txt, CINZEL, q, 1)[0]) * k; a, c = w(1.0), w(1.3); sp = 1.0 + .3 * (width - a) / (c - a); sp = min(max(sp, .92), 1.6); v, T, e = glyphs.text_mesh(txt, CINZEL, sp, steps); v = v * k; v[:, 0] *= width / (v[:, 0].max() - v[:, 0].min()); v[:, 0] -= (v[:, 0].max() + v[:, 0].min()) / 2; return v, T, e
def name(txt, cap, width, l, tint, depth=.012, dz=0.):
    v, T, e = fitted(txt, cap, width, (3, 1)[l]); return v + [0, dz - cap / 2], T, e
def lines(rows, l, tint, depth=.004):
    o = glyphs.slab("t", [name(t, c, w, l, tint, dz=z) for t, c, w, z in rows], depth); o.data.materials.append(mat("LIMESTONE", tint)); return o
# ---- entrance: opening 2.54 x 4.74 m; surround with rosettes, leaf band and beads; hood on consoles; bronze screen .42 m inside. z = 0 is the terrace --------------------
OW, OH = 1.27, 4.74
def bead(b, x, y, z, r):
    k = b.verts([(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r), (x, y - r * 1.1, z)])
    for i in range(4): b.face(k + i, k + (i + 1) % 4, k + 4)
def rosette(b, x, y, z, r, l):      # twelve scallops round eight round a bead
    an = lambda n: 2 * PI * np.arange(n) / n; disc = lambda pr, n: b.grid(np.stack([np.stack([x + q * np.sin(an(n)), np.full(n, y - p), z + q * np.cos(an(n))], 1) for q, p in pr], 1), cu=True, flip=True)
    if l: return disc([(r, 0), (r, .016), (r * .62, .020), (r * .58, .030), (r * .3, .026), (r * .2, .040), (.001, .042)], 10)
    def ring(n, pr):
        k = np.arange(3 * n); g = 2 * PI * k / (3 * n); e = (k % 3 == 0).astype(float); b.grid(np.stack([np.stack([x + q * (1 - c * e) * np.sin(g), y - (h - d * e), z + q * (1 - c * e) * np.cos(g)], 1) for q, h, c, d in pr], 1), cu=True, flip=True)
    ring(12, [(r, 0, .06, 0), (r, .013, .06, .003), (r * .90, .020, .02, .005), (r * .60, .013, 0, .003), (r * .5, .008, 0, 0)]); ring(8, [(r * .62, .004, .06, 0), (r * .62, .024, .07, .004), (r * .52, .030, .02, .006), (r * .26, .020, 0, .002)]); disc([(r * .26, .016), (r * .24, .034), (r * .12, .044), (.001, .045)], 9)
def reel(b, x, y, z, along, step, r):      # an oval bead and two thin discs
    a = step * .27; P = lambda u, v, d: (x + u, y - d, z + v) if along else (x - v, y - d, z + u); k = b.verts([P(-a, -r * .5, 0), P(-a * .4, -r, 0), P(a * .4, -r, 0), P(a, -r * .5, 0), P(a, r * .5, 0), P(a * .4, r, 0), P(-a * .4, r, 0), P(-a, r * .5, 0), P(-a * .45, 0, r * 1.1), P(a * .45, 0, r * 1.1)])
    for f in ((0, 1, 8), (1, 2, 9, 8), (2, 3, 9), (3, 4, 9), (4, 5, 9), (5, 6, 8, 9), (6, 7, 8), (7, 0, 8)): b.face(*(k + i for i in f))
    for u in (.36, .47): c, e, v = P(step * u, 0, 0), step * .034, r * .92; b.box((c[0] - (e if along else v), c[1] - r * .9, c[2] - (v if along else e)), (c[0] + (e if along else v), c[1], c[2] + (v if along else e)), "b")
def bar2(b, x0, x1, z0, z1, y, d, skip="b"): b.box((min(x0, x1), y - d, z0), (max(x0, x1), y + .06, z1), skip)
def worn(w):      # brass rubbed bright (1) down to its brown coat (0); the same scale as src/doorware.h
    return mat("BRONZE", (255, 255, int(120 * (1 - min(1, max(0, w))) + .5)))
def grip(b, pts, r, n, f):      # a tube whose polish changes along it: f(point) in 0..1
    if n > 6: pts = [tuple(lerp(x, y, i / 4) for x, y in zip(p, q)) for p, q in zip(pts, pts[1:]) for i in range(4)] + [tuple(pts[-1])]      # short steps, so that the wear has no seams
    for p, q in zip(pts, pts[1:]): b.mat(worn(f([(x + y) / 2 for x, y in zip(p, q)]))); b.tube([p, q], r, n)
def door(l):
    S = (255, 251, 244); b = new("LIMESTONE", S); D = mat("LIMESTONE", (234, 226, 217))
    prof = [(0, -.45), (0, .012), (.045, .012), (.05, .030), (.10, .034), (.105, .050), (.145, .054), (.15, .062), (.165, .062), (.17, .050), (.285, .050), (.29, .062), (.305, .062), (.31, .042), (.330, .042), (.36, .042), (.515, .042), (.545, .042), (.565, .042), (.57, .060), (.598, .060), (.60, 0)] if l < 2 else [(0, -.45), (0, .02), (.15, .055), (.6, .045), (.6, 0)]
    path = lambda o: [(-OW - o, -.02), (-OW - o, OH + o), (OW + o, OH + o), (OW + o, -.02)]; b.grid(A([[(x, -p, z) for x, z in path(o)] for o, p in prof]), flip=True)
    def walk(o, step):
        q = path(o)
        for i in range(3):
            L = math.dist(q[i], q[i + 1]); n = max(1, int(L / step)); t = (np.arange(n) + .5) / n; yield i, [(lerp(q[i][0], q[i + 1][0], a), lerp(q[i][1], q[i + 1][1], a)) for a in t]
    if l < 2:
        band = lambda o0, o1, p, t: (b.mat(mat("LIMESTONE", t)), b.grid(A([[(x, -p, z) for x, z in path(o)] for o in (o0, o1)]), flip=True), b.mat(mat("LIMESTONE", S)))      # the ground of the carving, darker with dirt
        for off, p, r in ((.157, .062, .016), (.297, .062, .016), (.584, .060, .018)):
            band(off - r - .002, off + r + .002, p + .001, (206, 193, 182))
            for i, P in walk(off, .075 if l == 0 else .10):
                for x, z in P: reel(b, x, -p, z, i == 1, .075, r) if l == 0 else bead(b, x, -p, z, r * 1.7)
        band(.177, .279, .0512, (212, 198, 186)); b.mat(D)
        for i, P in walk(.228, .066 if l == 0 else .13):                                             # small three-lobed leaves between the beads
            g = (180, 90, 0)[i]; d, q = V(math.cos(math.radians(g)), 0, math.sin(math.radians(g))), V(-math.sin(math.radians(g)), 0, math.cos(math.radians(g)))
            for x, z in P:
                for a, h, wd, o in (((0, .104, .036, 0), (34, .066, .028, .013), (-34, .066, .028, -.013)) if l == 0 else ((0, .104, .09, 0),)): c = V(x, 0, z) - d * .052 + q * o + d * (.052 if a == 180 else 0); petal(b, (c[0], c[2]), g + a, h, wd, .010 if a else .015, 3, -.051)
        b.mat(mat("LIMESTONE", S))
        for k in range(9):
            for s in (-1, 1): rosette(b, s * (OW + .438), -.042, OH + .44 - .53 * k - .0, .099, l)
        for k in range(1, 6): rosette(b, -(OW + .438) + (2 * OW + .876) * k / 6, -.042, OH + .44, .099, l)
    z = OH + .60; hw = OW + .60 - .02                                                                     # egg and dart, beads, soffit, leafy cyma
    pr = [(0, 0), (.020, 0), (.020, .012), (.058, .030), (.072, .100), (.072, .128), (.050, .132), (.050, .160), (.190, .166), (.190, .285), (.205, .292), (.205, .328), (.225, .336), (.240, .41), (.275, .51), (.320, .585), (.326, .625), (0, .66)]
    if l == 2: pr = [(0, 0), (.07, .1), (.05, .16), (.19, .166), (.205, .33), (.326, .62), (0, .66)]
    b.grid(A([[(-hw - o, 0, z + h), (-hw - o, -o, z + h), (hw + o, -o, z + h), (hw + o, 0, z + h)] for o, h in pr]).transpose(1, 0, 2)); 
    if l < 2:
        n = 31 if l == 0 else 22; W = 2 * (hw + .05); e = W / n; b.mat(mat("LIMESTONE", (205, 192, 180))); b.ngon([(-W / 2, -.0215, z + .013), (W / 2, -.0215, z + .013), (W / 2, -.0745, z + .126), (-W / 2, -.0745, z + .126)]); b.mat(mat("LIMESTONE", S))
        for k in range(n):
            x = -W / 2 + e * (k + .5)
            if l: bead(b, x, -.055, z + .07, e * .36); continue
            b.ball((x, -.052, z + .076), (.040, .034, .056), 9, 6, -.9); g = np.linspace(-.12, PI + .12, 9); b.tube([(x + .054 * math.cos(a), -.062 + .022 * math.sin(a), z + .070 - .060 * math.sin(a) + (.045 if a < 0 or a > PI else 0)) for a in g], .0075, 4); b.box((x + e * .46, -.076, z + .016), (x + e * .54, -.03, z + .124), "b")
        n = 60 if l == 0 else 34
        for k in range(n): bead(b, -(hw + .05) + 2 * (hw + .05) * (k + .5) / n, -.050, z + .146, .013)
        n = 72 if l == 0 else 40
        for k in range(n): bead(b, -(hw + .20) + 2 * (hw + .20) * (k + .5) / n, -.205, z + .310, .015)
        n = 15; b.mat(mat("LIMESTONE", (206, 194, 182)))
        for k in range(n):                                                                                # palmettes and leaves alternate on the cyma
            x = -(hw + .20) + 2 * (hw + .20) * (k + .5) / n; e = 2 * (hw + .20) / n; b.at(rot((1, 0, 0), 17), (x, -.238, z + .345))
            for a in ((90, 62, 118, 36, 144) if l == 0 else (90, 50, 130)): petal(b, (.02 * math.cos(math.radians(a)), .02), a, .215 - .001 * abs(a - 90), .072 if l == 0 else .12, .034, 4 if l == 0 else 3, -.006)
            if l == 0:
                petal(b, (e * .5, .0), 90, .20, .075, .030, 4, -.004)
                for s in (1, -1): spiral_relief(b, (s * e * .25, .045), .034, 1.1, .016, .020, 8, 90, s, -.012, True)
            b.at()
    # ---- bronze work: rope columns, entablature, transom lights over two leaves
    B = mat("BRONZE", (120, 108, 106)); b.mat(B); y = .42
    for s in (-1, 1):
        bar2(b, s * 1.06, s * OW, 0, 3.20, y, .10, "btd"); bar2(b, s * 1.03, s * OW, 0, .24, y, .14); bar2(b, s * 1.04, s * OW, 3.10, 3.20, y, .13)
        if l < 2: t = np.linspace(0, 1, 60 if l == 0 else 16); a = t * 40 * PI; b.tube([(s * 1.165, y - .115, .26), (s * 1.165, y - .115, 3.10)], .026, 6); 
        if l == 0: b.tube(np.stack([s * 1.165 + .024 * np.cos(a), y - .115 + .024 * np.sin(a), lerp(.26, 3.10, t)], 1), .012, 4)
        bar2(b, s * .93, s * 1.06, 0, 3.20, y, .03, "btd")
    for h, q, d in ((3.20, .05, .14), (3.25, .13, .11), (3.38, .05, .16), (3.43, .05, .21), (3.48, .05, .26)): bar2(b, -OW, OW, h, h + q, y, d)
    if l < 2:
        n = 58 if l == 0 else 28
        for k in range(n): bead(b, -OW + 2 * OW * (k + .5) / n, y - .16, 3.405, .018)
    bar2(b, -.93, .93, 2.99, 3.20, y, .03); bar2(b, -.93, .93, 2.255, 2.33, y, .045); bar2(b, -.030, .030, .02, 3.0, y, .030, "btd")
    for s in (-1, 1):
        for z0, z1, st in ((2.33, 2.99, .034), (.02, 2.26, .040)):
            bar2(b, s * .030, s * (.030 + st), z0, z1, y, .01, "btd"); bar2(b, s * (.93 - st), s * .93, z0, z1, y, .01, "btd"); bar2(b, s * .030, s * .93, z1 - st, z1, y, .01); bar2(b, s * .030, s * .93, z0, z0 + st, y, .01)
        if l < 2:
            for u in (.15, .84): x = s * lerp(.07, .89, u); bar2(b, x - .007, x + .007, .28, 2.90, y, .012, "btd")
    b.mat(mat("BRONZE", (196, 160, 104)))
    if l < 2:
        for s in (-1, 1):
            hand = lambda p: .06 + .94 * math.exp(-((abs(p[0]) - .20) / .20) ** 2)      # hands take the bars beside the middle; towards the hinges they are nearly black (feb21 1532, 1536)
            for z in (1.03, 1.22): grip(b, [(s * x, y - .075, z) for x in ((.08, .13, .18, .24, .30, .38, .48, .60, .75, .90) if l == 0 else (.08, .30, .90))], .014, 10 if l == 0 else 4, hand)
            for x in (.09, .89):
                b.mat(worn(.75 if x < .5 else .08)); b.tube([(s * x, y - .075, .97), (s * x, y - .075, 1.28)], .015, 10 if l == 0 else 5); b.box((min(s * x - .016, s * x + .016), y - .075, 1.20), (max(s * x - .016, s * x + .016), y, 1.24))
                if l == 0:
                    for z in (.965, 1.285): b.ball((s * x, y - .075, z), .0185, 10, 6)
            b.mat(worn(.10))
            if l == 0:
                for z in (.42, 1.45, 2.10):                                                          # knuckles of the hinges at the jamb
                    for k in range(5): b.tube([(s * .935, y - .032, z + .024 * k), (s * .935, y - .032, z + .0225 + .024 * k)], .010, 10)
                    for e in (-.008, .128): b.ball((s * .935, y - .032, z + e), .0095, 8, 5)
            b.ball((s * .96, y - .05, 2.29), .022, 6, 4)
    if l < 2:                                                                                             # brass strip over the gap of the leaves, bright at the height of the lock; the key cylinder in the right-hand leaf
        grip(b, [(0, y - .040, z) for z in ((.03, .5, .85, 1.0, 1.1, 1.2, 1.3, 1.45, 1.7, 2.0, 2.24) if l == 0 else (.03, .9, 1.4, 2.24))], .013, 8 if l == 0 else 4, lambda p: .10 + .75 * math.exp(-((p[2] - 1.15) / .28) ** 2))
        if l == 0:
            b.mat(worn(.35)); b.box((.030, y - .036, 1.06), (.066, y - .008, 1.19)); b.mat(worn(.9)); b.tube([(.048, y - .036, 1.145), (.048, y - .046, 1.145)], .0125, 14); b.mat(mat("DARK")); b.box((.047, y - .0475, 1.139), (.049, y - .0455, 1.151))
    b.mat(mat("VERDIGRIS", (104, 124, 126)))
    for s in (-1, 1): bar2(b, s * .06, s * .92, .03, .27, y, .016)
    # transom: rows of pointed scales before a pale blind, gilt name
    z0, z1 = 3.53, OH; b.mat(B); bar2(b, -OW, OW, z1 - .10, z1, y, .04); bar2(b, -OW, -OW + .10, z0, z1, y, .04, "btd"); bar2(b, OW - .10, OW, z0, z1, y, .04, "btd"); X = OW - .10
    for x in (-.70, -.234, .234, .70): bar2(b, x - .020, x + .020, z0, z1 - .1, y, .02, "btd")
    dx, dz = .1555, .128; nx = 15; nz = int((z1 - .1 - z0) / dz) + 1
    for j in range(nz):
        for i in range(nx + (j % 2)):
            cx = -X + dx * (i + (.5 if j % 2 == 0 else 0)); cz = z0 - .02 + dz * j; u = np.linspace(-1, 1, 9 if l == 0 else 5); f = lambda k, g: np.clip(np.stack([cx + dx * .5 * u * k, np.full(len(u), y - .012), cz + dz * 1.10 * (1 - np.abs(u) ** 1.9) ** .8 * k + g], 1), [-X, -9, z0], [X, 9, z1 - .1]); b.grid(np.stack([f(1, -.006), f(1, .040)], 1), flip=False)
            if l == 0 and abs(cx) < X - .02 and cz + dz * 1.10 < z1 - .14: c = cz + dz * 1.10 + .030; b.ngon([(cx - .030, y - .015, c - .006), (cx - .012, y - .015, c - .020), (cx + .012, y - .015, c - .020), (cx + .030, y - .015, c - .006), (cx + .010, y - .015, c + .010), (cx, y - .015, c + .030), (cx - .010, y - .015, c + .010)])
    if l < 2:
        for x, zz, wd, h, c in ((-.42, 1.72, .125, .165, (40, 72, 140)), (-.42, 1.72, .112, .125, (176, 34, 44)), (-.42, 1.42, .10, .125, (205, 205, 196)), (.44, 1.64, .13, .165, (36, 70, 140)), (.44, 1.635, .118, .125, (74, 164, 66)), (.44, 1.62, .045, .06, (186, 90, 50)), (.44, 1.33, .125, .085, (212, 214, 216)), (.39, 1.33, .050, .055, (150, 40, 60))): b.mat(mat("PAINT", c)); d = .017 + .001 * (wd < .124) + .001 * (wd < .06); b.ngon([(x - wd, y - d, zz - h), (x + wd, y - d, zz - h), (x + wd, y - d, zz + h), (x - wd, y - d, zz + h)])
    b.mat(mat("GRANITE", (238, 226, 220))); b.box((-OW, -.02, -.05), (OW, .52, .02), "b"); return b.obj("door", 32)

# ---- book return on the terrace (1734 s): beige steel box with a hood that leans out over the slot; a black roundel with the reader and two arcs of letters. Front is -y --------
def bookreturn(l):
    C = (212, 204, 188); b = new("PAINT", C); a = np.linspace(0, PI / 2, (6, 3, 2)[l]); pr = [(-.50, 0), (-.50, 1.05), (-.70, 1.15), (-.78, 1.33)] + [(.40 + .10 * math.sin(t), 1.24 + .10 * math.cos(t)) for t in a] + [(.50, 0)]; W = .52
    g = A([[(x, y, z) for y, z in pr] for x in (-W, W)]); b.grid(g); b.ngon(list(g[0])[::-1]); b.ngon(list(g[1]))
    if l == 2: return b.obj("return", 30)
    b.mat(mat("PAINT", (150, 144, 132))); fr = [A([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]), A([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]), np.eye(3)]
    def side(k): b.at(*[(fr[0], (W, 0, .68)), (fr[1], (-W, 0, .68)), (np.eye(3), (0, -.50, .60))][k])
    b.box((-W, -.503, 1.043), (W, -.49, 1.050), "kd"); K = mat("PAINT", (24, 24, 26)); O = mat("PAINT", (206, 202, 192)); n = (32, 14)[l]
    for k in range(3):
        side(k); r = .165; b.mat(mat("PAINT", (166, 160, 146)))
        if k < 2: b.box((-.498, -.0015, .366), (.498, 0, .370), "k")
        b.mat(K); b.ngon([(r * math.sin(t), -.002, r * math.cos(t)) for t in 2 * PI * np.arange(n) / n][::-1]); b.mat(O); y = -.0035
        b.ngon([(-.036 + .038 * math.sin(t), y, .090 + .038 * math.cos(t)) for t in 2 * PI * np.arange(n // 2) / (n // 2)][::-1]); b.ngon([(-.078, y, -.120), (-.018, y, -.090), (-.018, y, .040), (-.045, y, .050), (-.078, y, .035)]); b.ngon([(-.078, y, -.125), (.060, y, -.125), (.072, y, -.092), (-.018, y, -.085), (-.078, y, -.085)]); b.ngon([(.018, y, -.055), (.070, y, -.088), (.122, y, -.040), (.066, y, .010)])
        if l == 0:
            b.mat(K)
            for t, up in (("LIBRARY", 1), ("RETURN", 0)):
                v, T, e = glyphs.text_mesh(t, OSWALD, 1.12, 2); v = v * (.052 / .81); v[:, 0] -= (v[:, 0].max() + v[:, 0].min()) / 2; v[:, 1] -= v[:, 1].min(); R = (.183 + v[:, 1]) if up else (.235 - v[:, 1]); th = v[:, 0] / .205; m = b.verts([(q * math.sin(h), y, q * math.cos(h) * (1 if up else -1)) for q, h in zip(R, th)]); [b.face(*(m + c for c in q)) for q in T.tolist()]
    side(2); b.mat(K); b.box((-.12, -.003, .33), (.12, 0, .40), "k"); b.at(); b.mat(mat("PAINT", (120, 116, 106))); b.box((-W, -.46, 0), (W, .46, .02), "td"); return b.obj("return", 30)

FRONT = [("HOMER", 3.62), ("HERODOTUS", 6.36), ("SOPHOCLES", 6.04), ("PLATO", 3.42), ("ARISTOTLE", 5.63), ("DEMOSTHENES", 7.72), ("CICERO", 3.90), ("VERGIL", 3.80)]
SIDES = [("HORACE", 4.5), ("TACITUS", 4.9), ("ST AUGUSTINE", 7.8), ("AQUINAS", 5.1), ("DANTE", 3.7), ("CERVANTES", 6.4), ("SHAKESPEARE", 7.6), ("MILTON", 4.3), ("VOLTAIRE", 5.5), ("GOETHE", 4.3)]
PANELS = [("GEORGE WASHINGTON", "BENJAMIN FRANKLIN"), ("JOHN ADAMS", "THOMAS JEFFERSON"), ("ALEXANDER HAMILTON", "JOHN JAY"), ("JAMES MADISON", "JOHN MARSHALL"), ("JOHN QUINCY ADAMS", "HENRY CLAY"), ("DANIEL WEBSTER", "ABRAHAM LINCOLN"),
          ("JONATHAN EDWARDS", "WASHINGTON IRVING"), ("JAMES FENIMORE COOPER", "WILLIAM CULLEN BRYANT"), ("RALPH WALDO EMERSON", "NATHANIEL HAWTHORNE"), ("HENRY WADSWORTH LONGFELLOW", "EDGAR ALLAN POE"), ("HENRY DAVID THOREAU", "HERMAN MELVILLE"), ("WALT WHITMAN", "MARK TWAIN")]
INK = (150, 142, 130)
DIRS = [unit(V(math.cos(a) * c, math.sin(a) * c, z)) for z, c, k in ((.95, .31, 3), (.45, .89, 7), (-.2, .98, 7), (-.75, .66, 5)) for a in np.linspace(0, 2 * PI, k, endpoint=False) + z]
def orient(o):
    """give every surface its outside: neighbours are first made to agree across their common edge, then rays from the faces of each piece vote; where both sides are open the front of the wall (-y) and the top win"""
    import bmesh; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm); F = bm.faces; ids = {}; E = {}; D = [Vector(d) for d in DIRS]; rs = np.random.RandomState(1)
    key = [ids.setdefault(tuple(round(c, 5) for c in v.co), len(ids)) for v in bm.verts]; loops = [[key[v.index] for v in f.verts] for f in F]
    for i, L in enumerate(loops):
        for a, b in zip(L, L[1:] + L[:1]):
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    nb = [[] for _ in F]
    for q in E.values():
        if len(q) == 2 and q[0][0] != q[1][0]: (i, u), (k, v) = q; same = u != v; nb[i].append((k, same)); nb[k].append((i, same))
    sg = [0] * len(F); flip = []
    for f0 in range(len(F)):
        if sg[f0]: continue
        sg[f0] = 1; isle = [f0]; k = 0
        while k < len(isle):
            for g, same in nb[isle[k]]:
                if not sg[g]: sg[g] = sg[isle[k]] * (1 if same else -1); isle.append(g)
            k += 1
        w = np.array([F[f].calc_area() for f in isle]) + 1e-12; vote = 0.
        for k in rs.choice(len(isle), min(len(isle), 90), p=w / w.sum()):
            f = F[isle[k]]; c = f.calc_center_median(); n = f.normal * sg[isle[k]]
            for d in D:
                g = n.dot(d)
                if abs(g) > .12 and bvh.ray_cast(c + d * 2e-4, d, 50.)[0] is None: vote += (1 if g > 0 else -1) * (1. if d.y < -.05 else .35)
            vote += .6 * (-n.y) + .1 * n.z
        flip += [F[f] for f in isle if sg[f] * (1 if vote >= 0 else -1) < 0]
    if flip: bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(o.data)
    print(o.name, "turned", len(flip), "of", len(F), "faces"); bm.free(); return o
def one(n, f, dist, **kw): ship(n, f if n.startswith(("butler_n_", "butler_p")) else [orient(o) for o in f], dist=dist, **kw)
P = {"butler_col": lambda: one("butler_col", [col(l) for l in range(3)], (30, 110, 1e9), ao=.8),
     "butler_door": lambda: one("butler_door", [door(l) for l in range(3)], (14, 46, 1e9), ao=.07, collide=True),
     "butler_lion": lambda: one("butler_lion", lion([7000, 1800, 420]), (12, 40, 1e9), ao=.10, ground=False),
     "butler_swag": lambda: one("butler_swag", swag([9000, 2200, 420]), (13, 38, 1e9), ao=0, ground=False, shadow=False),
     "butler_swagend": lambda: one("butler_swagend", swagend([3000, 800, 160]), (13, 38, 1e9), ao=0, ground=False, shadow=False),
     "butler_seal": lambda: one("butler_seal", seal([9000, 2400, 500], 0), (24, 70, 1e9), ao=.12, ground=False, shadow=False),
     "butler_seal_mid": lambda: one("butler_seal_mid", seal([9000, 2400, 500], 1), (24, 70, 1e9), ao=.12, ground=False, shadow=False),
     "butler_endshell_e": lambda: one("butler_endshell_e", [endshell(l, 1) for l in range(3)], (40, 130, 1e9), ao=.2, ground=False),
     "butler_endshell_w": lambda: one("butler_endshell_w", [endshell(l, -1) for l in range(3)], (40, 130, 1e9), ao=.2, ground=False),
     "butler_sidedoor": lambda: one("butler_sidedoor", [sidedoor(l) for l in range(3)], (14, 46, 1e9), ao=0, collide=True),
     "butler_slimconsole": lambda: one("butler_slimconsole", [slimconsole(l) for l in range(3)], (18, 55, 1e9), ao=0, ground=False),
     "butler_console": lambda: one("butler_console", [console(l) for l in range(3)], (14, 45, 1e9), ao=.12, ground=False),
     "butler_bracket": lambda: one("butler_bracket", [bracket(l) for l in range(3)], (30, 90, 1e9), ao=0, ground=False, shadow=False),
     "butler_crest": lambda: one("butler_crest", [crest(l, True) for l in range(3)], (30, 90, 1e9), ao=0, ground=False),
     "butler_crest_s": lambda: one("butler_crest_s", [crest(l, False) for l in range(3)], (30, 80, 700), ao=0, ground=False, shadow=False),
     "butler_wreath": lambda: one("butler_wreath", wreath([4500, 1200, 260]), (30, 80, 1e9), ao=.12, ground=False, shadow=False),
     "butler_drop": lambda: one("butler_drop", drop([2600, 700, 160]), (22, 60, 1e9), ao=.12, ground=False, shadow=False),
     "butler_return": lambda: one("butler_return", [bookreturn(l) for l in range(3)], (14, 45, 1e9), ao=.5, collide=True),
     "butler_grille": lambda: one("butler_grille", [grille(l) for l in range(3)], (26, 85, 1e9), ao=0, ground=False),
     "butler_spears": lambda: one("butler_spears", [spears(l) for l in range(3)], (14, 45, 1e9), ao=0, ground=False),
     "butler_eaglelamp": lambda: one("butler_eaglelamp", [eaglelamp(l) for l in range(3)], (16, 60, 1e9), ao=.3, collide=True),
     "butler_lantern": lambda: one("butler_lantern", [lantern(l) for l in range(3)], (16, 55, 1e9), ao=.10, ground=False)}
for t, w in FRONT + SIDES: P["butler_n_" + t.replace(" ", "_").lower()] = (lambda t=t, w=w: one("butler_n_" + t.replace(" ", "_").lower(), [lines([(t, .63, w, 0)], l, (255, 255, 255), .010) for l in (0, 1)], (60, 900), ao=0, ground=False, shadow=False))
for i, (a, c) in enumerate(PANELS): P["butler_p%d" % i] = (lambda i=i, a=a, c=c: one("butler_p%d" % i, [lines([(a, .150, min(2.12, .112 * len(a) + .04), .125), (c, .150, min(2.12, .112 * len(c) + .04), -.125)], l, (255, 255, 255)) for l in (0, 1)], (34, 130), ao=0, ground=False, shadow=False))
if __name__ == "__main__":
    want, shot = args()
    for n, f in P.items():
        if want and n not in want and not any(w.endswith("*") and n.startswith(w[:-1]) for w in want): continue
        reset(); f()
        if shot:
            o = [q for q in bpy.context.scene.objects if q.type == "MESH"]
            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(900, 760), samples=14)
