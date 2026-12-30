"""Kent Hall: fluted Ionic column, wrought-iron gate leaf, grille of the door lunette, keystone and letters, sized from the walk-through video and a c. 1916 bird's-eye view (Library of Congress).
   blender -b --python tools/blender/b_kent.py -- assets/models [names] [--shot DIR]
Pieces on a wall have their back plane at y = 0 and face -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
import columns as col, glyphs, bpy
from ornaments import lobe, spiral_relief
LIME = "LIMESTONE"
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b
three = lambda f: [f(i) for i in range(3)]

def gate(l):
    """one open leaf, .84 wide and 5.0 high, hinge at x = 0, foot on z = 0: twin stiles, rails, and in every panel a lozenge with a ring and C scrolls"""
    b = new("IRON"); W, H = .84, 5.0; r = .017; n = (7, 5, 3)[l]; bar = lambda x0, z0, x1, z1, q=r: b.tube([(x0, 0, z0), (x1, 0, z1)], q, n if l < 2 else 3, False)
    for x in (.02, .14, W - .14, W - .02): b.box((x - .014, -.014, 0), (x + .014, .014, H), "") if l < 2 else bar(x, 0, x, H)
    P = [0.03, .62, 1.38, 2.14, 2.90, 3.66, 4.42, 4.97]
    for z in P: b.box((0, -.016, z - .016), (W, .016, z + .016), "")
    for k in range(len(P) - 1):
        z0, z1 = P[k], P[k + 1]; zc = (z0 + z1) / 2; h = (z1 - z0) / 2; xm = W / 2
        if l < 2:
            for a, c in (((.14, zc), (xm, z1)), ((xm, z1), (W - .14, zc)), ((W - .14, zc), (xm, z0)), ((xm, z0), (.14, zc))): bar(a[0], a[1], c[0], c[1], .010)
            m = (14, 8)[l]; b.tube([(xm + .085 * math.cos(2 * PI * i / m), 0, zc + .085 * math.sin(2 * PI * i / m)) for i in range(m + 1)], .010, (5, 4)[l], False); bar(xm, z0, xm, zc - .085, .009); bar(xm, zc + .085, xm, z1, .009); bar(.02, zc, .14, zc, .009); bar(W - .14, zc, W - .02, zc, .009)
        else: bar(.14, z0, W - .14, z1, .012); bar(W - .14, z0, .14, z1, .012)
        if l == 0:
            for sx in (-1, 1):
                for sz in (-1, 1): q = [(xm + sx * (.27 - .075 * (1 - t * .75) * math.cos(t * 7.5) - .02), 0, zc + sz * (h - .11 - .075 * (1 - t * .75) * math.sin(t * 7.5))) for t in np.linspace(0, 1, 13)]; b.tube(q, .007, 4, False)
    b.extrude([(xm - .16, H - .02), (xm + .16, H - .02), (xm, H + .30)], -.010, .010) if l == 2 else [bar(xm - .28, H, xm, H + .34, .012), bar(xm + .28, H, xm, H + .34, .012), b.ball((xm, 0, H + .36), (.03, .03, .045), 8, 5)]
    return b.obj("gate", 35)

def fan(l):
    """grille of the lunette over the middle door: a half rosette of spokes between rings, scalloped loops outside. Radius 1.2, centre at the origin"""
    b = new("IRON"); R = 1.20; m = (36, 20, 12)[l]; q = (5, 4, 3)[l]
    ring = lambda r, w: b.tube([(r * math.cos(PI * i / m), 0, r * math.sin(PI * i / m)) for i in range(m + 1)], w, q, False)
    for r, w in ((.17, .020), (.52, .014), (.84, .018), (R - .02, .026)): ring(r, w)
    b.box((-R, -.03, -.035), (R, .03, .035), ""); N = 16
    for k in range(N + 1):
        a = PI * k / N; c, s = math.cos(a), math.sin(a); b.tube([(.17 * c, 0, .17 * s), (.84 * c, 0, .84 * s)], .010, q, False)
        if k % 2 == 0: b.tube([(.84 * c, 0, .84 * s), (R * c, 0, R * s)], .012, q, False)
    if l < 2:
        for k in range(N):
            a = PI * (k + .5) / N; e = (9, 5)[l]; b.tube([((.72 + .105 * math.sin(PI * t)) * math.cos(a + (t - .5) * PI / N), 0, (.72 + .105 * math.sin(PI * t)) * math.sin(a + (t - .5) * PI / N)) for t in np.linspace(0, 1, e)], .008, 4, False)
        for k in range(N // 2):
            a = PI * (k + .5) / (N // 2); c = (1.01 * math.cos(a), 1.01 * math.sin(a)); e = (12, 7)[l]; b.tube([(c[0] + .10 * math.cos(2 * PI * i / e), 0, c[1] + .10 * math.sin(2 * PI * i / e)) for i in range(e + 1)], .010, 4, False)
            if l == 0: [lobe(b, c, math.degrees(a) + 90 * j, .085, .04, .018, 0, 4, -.004) for j in range(4)]
        b.ball((0, -.01, .02), (.10, .05, .10), 12, 5, 0)
    return b.obj("fan", 35)

def key(tris=(9000, 2200, 420)):
    """keystone of the great arches (winter film 1106): a tapered stone with a sunk channel down its face, narrow fillets at the sides, a moulded cap and a crest of two small gable scrolls with a palmette. Foot at z = 0 on the crown of the opening, .83 high, wall at y = 0"""
    G = Grid((-.30, -.36, -.02), (.30, .02, .86), .0052); Y = (0, 1, 0); hw = lambda z: .125 + .080 * z / .53; fr = lambda z: .150 + .050 * z / .53
    G.apply(V(-.24, -.22, 0), V(.24, .02, .54), 0, lambda P: np.maximum(np.maximum((np.abs(P[0]) - hw(P[2]) - .030) * .98, -P[1] - fr(P[2]) + .045), np.abs(P[2] - .27) - .27))      # fillets set back at either side
    G.apply(V(-.24, -.22, 0), V(.24, .02, .54), .002, lambda P: np.maximum(np.maximum((np.abs(P[0]) - hw(P[2])) * .98, -P[1] - fr(P[2])), np.abs(P[2] - .27) - .27))
    G.apply(V(-.1, -.24, .03), V(.1, -.1, .49), .004, lambda P: np.maximum(np.maximum(np.abs(P[0]) - .078 + .030 * P[2] / .53, P[1] + fr(P[2]) - .040), np.abs(P[2] - .255) - .225), cut=True)      # the channel
    def pr(z): return np.interp(z, [.52, .535, .54, .560, .565, .60, .615, .62, .635], [.212, .222, .232, .236, .228, .250, .262, .268, .268])
    G.apply(V(-.29, -.30, .52), V(.29, .02, .635), 0, lambda P: np.maximum(np.maximum(np.abs(P[0]) - pr(P[2]), -P[1] - pr(P[2]) - .008) * .75, np.abs(P[2] - .5775) - .0575))
    for q in (-1, 1):
        G.apply(V(-.27, -.27, .62), V(.27, .02, .76), .003, lambda P, q=q: np.maximum(np.maximum(-q * P[0], P[2] - .640 - .085 * np.clip(1 - q * P[0] / .235, 0, 1) ** .8) * .8, np.maximum(-P[1] - .225, np.maximum(q * P[0] - .245, .60 - P[2]))))      # half of the gable
        G.tube([(q * .055, -.238, .728), (q * .13, -.242, .690), (q * .20, -.242, .662), (q * .236, -.242, .668), (q * .252, -.242, .692), (q * .240, -.242, .712), (q * .222, -.242, .704)], [.013, .015, .016, .017, .016, .013, .010], .003, sp=4)
        for r, k in ((.042, 1.),): t = np.linspace(0, 2.6 * PI, 15); G.tube([(q * (.062 - (r - .0042 * a) * math.cos(a)), -.246, .706 + (r - .0042 * a) * math.sin(a)) for a in t], .0085, .002, sp=2)
    for a in (-58, -30, 0, 30, 58): b = math.radians(a); l = .120 - .035 * abs(a) / 58; G.tube([(0, -.215, .715), (l * .6 * math.sin(b), -.242, .715 + l * .6 * math.cos(b)), (l * math.sin(b), -.222, .715 + l * math.cos(b))], [.008, .017, .009], .002, sp=3)
    G.apply(V(-.075, -.21, .70), V(.075, .0, .835), .004, lambda P: np.maximum(np.sqrt((P[0] / .068) ** 2 + ((P[2] - .745) / .090) ** 2) * .068 - .068, np.abs(P[1] + .10) - .095)); G.rough(.0010, 45, 6)
    return G.mesh("key", mat(LIME, (255, 255, 255)), list(tris))
def keysoot(P, N, ao):
    """black where the cap keeps the rain off: the head of the channel, the hollows of the crest, runs down the middle"""
    a = np.asarray(ao, float).reshape(-1) if np.ndim(ao) else np.ones(len(P)); x, z = P[:, 0], P[:, 2]; ch = (np.abs(x) < .075) & (z < .52) & (z > .02); n = .5 + .5 * np.sin(x * 90 + 2 * np.sin(z * 17)); k = np.clip(.42 + .60 * np.clip((a - .22) / .6, 0, 1), 0, 1); k = np.where(ch, k * (1 - .50 * np.clip((z - .22) / .28, 0, 1) * (.55 + .45 * n)), k); k = np.where((z > .70) & (np.abs(x) < .06) & (a < .75), k * .62, k); return np.clip(k - .15 * np.clip(-N[:, 2], 0, 1), .2, 1)[:, None] * A([1., .985, .955])
def words(name, items, depth, m):
    """items (string, cap height, x, z, width to fit or None, angle)"""
    P = []
    for s, cap, x0, z0, W, ang, font in items:
        v, t, e = glyphs.text_mesh(s, os.path.join(mx.ROOT, "tools/fonts", font), 1.12, 2); lo, hi = v.min(0), v.max(0); k = cap / (hi - lo)[1]; q = (v - (lo + hi) / 2) * [W / (hi - lo)[0] if W else k, k]; c, n = math.cos(ang), math.sin(ang); P.append((np.stack([q[:, 0] * c - q[:, 1] * n + x0, q[:, 0] * n + q[:, 1] * c + z0], 1), t, e))
    o = glyphs.slab(name, P, depth); o.data.materials.append(mat(*m)); return o
def shaft_(l):
    """fluted Ionic column of the portico without a plinth: the lower torus lies on the pedestal (walk 1224, 1226; shaft measured on the lidar)"""
    b = Build(); st = mat(LIME); H, r0, r1 = 10.24, .64, .55; b.mat(st); pr, zb = col.attic(r0, l); b.lathe(pr, (64, 28, 12)[l]); p = Build(); p.mat(st); hc = col.ionic_capital(p, r1, 0, 2); zc = H - hc; b.mat(mat(LIME)); col.shaft(b, r0, r1, zb, zc + .13 * r1, True, l); b.mat(st); col.ionic_capital(b, r1, zc, l); return b.obj("kt_column", 40)
SERIF, SANS = "Cinzel-SemiBold.ttf", "Oswald-Medium.ttf"
def arc(s, cap, r, a0, step, top): return [(ch, cap, r * math.cos(a), r * math.sin(a), None, a - PI / 2 if top else a + PI / 2, SANS) for ch, a in zip(s, [a0 + (-step if top else step) * i for i in range(len(s))])]
M = {
    "kt_column": (lambda: three(shaft_), (30, 120, 1e9), dict(ao=.8)),
    "kt_gate": (lambda: three(gate), (16, 50, 1e9), dict(ao=0, ground=False)), "kt_fan": (lambda: three(fan), (18, 60, 1e9), dict(ao=0, ground=False)), "kt_key": (key, (20, 60, 400), dict(ao=.3, ground=False, paint=keysoot)),
    "txt_kt_name": (lambda: [words("n", [("KENT", .34, -1.16, 0, 1.86, 0, SERIF), ("HALL", .34, 1.20, 0, 1.78, 0, SERIF)], .003, ("LIMESTONE", (176, 168, 158)))], (90,), dict(ao=0, shadow=False, ground=False)),
    "txt_kt_ius": (lambda: [words("i", [("IVS EST ARS BONI", .17, -.98, 0, 1.46, 0, SERIF), ("ET AEQVI", .17, .72, 0, .92, 0, SERIF)], .003, ("LIMESTONE", (150, 142, 132)))], (45,), dict(ao=0, shadow=False, ground=False)),
    "txt_kt_return": (lambda: [words("r", arc("LIBRARY", .085, .325, PI / 2 + .84, .28, True) + arc("RETURN", .085, .325, -PI / 2 - .70, .28, False), .002, ("PAINT", (26, 28, 34)))], (40,), dict(ao=0, shadow=False, ground=False)),
}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist, kw) in M.items():
        if want and name not in want: continue
        reset(); L = [q if isinstance(q, list) else [q] for q in f()]; ship(name, L, dist=dist, **kw)
        if shot:
            for i, l in enumerate(L):
                for o in l: o.hide_render = i > 0
            preview(f"{shot}/{name}.png", L[0], res=(560, 420), samples=12)
