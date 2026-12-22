"""Carved stone and pressed copper of Fayerweather Hall, sized from the frontal Library of Congress plate of about 1905 (det.4a11093, 1 px = 1.5 cm)
and checked against the walk-through video. Used by src/b_fayerweather.cpp.   blender -b --python tools/blender/b_fayerweather.py -- assets/models [names] [--shot DIR]
  fw_wreath   oval laurel wreath round the window over each door, origin at its centre       fw_garland  panel with a swag of fruit above it
  fw_horns    the two horns of plenty lying on the tablet                                    fw_scrolls  scrolled leaves at both ends of the tablet
  fw_shield   small oval shield over the narrow window                                       fw_crest    one length (1.38 m) of the copper cresting: shell over a lion's head between two half blocks
  txt_fw_name the name on the frieze of the doors
Everything faces -Y with the wall at y = 0; heights start at the bottom centre unless noted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from b_mathematics import fruit, plume, rolled, oval, L, C, STONE
import glyphs
UP = V(0, 0, 1)
def petal(b, base, ang, l, w, h, n=5, y0=0., back=True, blunt=False):
    """leaf with a central ridge on the plane y = y0, ang from +X in the XZ plane"""
    a = math.radians(ang); t = np.linspace(0, 1, n); d = V(math.cos(a), 0, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)); p = V(base[0], y0, base[1]) + d * (t * l)[:, None]; wd = w * np.sin(np.clip(.12 + .80 * t ** 1.3, 0, 1) * PI) ** .8 * .5; wd[-1] = .001; wd = w * .5 * np.interp(t, [0, .75, .93, 1], [.12, .92, .85, .45]) if blunt else wd; hh = h * (.55 + .45 * np.sin(t * PI * .9)); hh[-1] *= .5; Y = V(0, -1, 0)
    F = np.stack([p + s * wd[:, None], p + s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None]], 1); b.grid(F, flip=True)
    if back: b.grid(F * [1, 0, 1] + [0, y0 + .05, 0])

# ---- oval wreath ------------------------------------------------------------------------------------------------------------
AX, AZ, BX, BZ = .70, 1.0, 1.02, 1.33          # half axes of the opening and of the outer edge
def wreath(l):
    b = Build(); b.mat(L()); n = (72, 36, 18)[l]; m = (9, 6, 4)[l]; q = np.linspace(0, 1, m); t = 2 * PI * np.arange(n) / n
    rx = AX + (BX - AX) * q; rz = AZ + (BZ - AZ) * q; y = -.05 - .125 * np.sin(PI * np.clip(q, .04, .96)) ** .7; y[0] = .02; y[-1] = 0
    b.grid(A([[(x * math.cos(a), yy, z * math.sin(a)) for x, z, yy in zip(rx, rz, y)] for a in t]), cu=True, flip=True); b.grid(A([[(AX * math.cos(a), yy, AZ * math.sin(a)) for yy in (.30, .02)] for a in t]), cu=True, flip=True)
    if l < 2:
        k = (30, 15)[l]
        for s in (1, -1):
            for i in range(k):                                                                      # leaves climb from the foot to the crown on both sides
                a = -PI / 2 + PI * (i + .3) / k
                for r, w, off in ((.24, .135, 0), (.52, .15, .5), (.80, .135, 0)):
                    g = a + off * PI / k; cx, cz = AX + (BX - AX) * r, AZ + (BZ - AZ) * r; tx, tz = -cx * math.sin(g), cz * math.cos(g); h = -.05 - .125 * math.sin(PI * r) ** .7; petal(b, (s * cx * math.cos(g), cz * math.sin(g)), math.degrees(math.atan2(tz, s * tx)) + s * (r - .5) * 40, .19 if l == 0 else .30, w, .035, (4, 3)[l], h + .012, False)
        for a in (0, 90, 180, 270):                                                                 # ribbons tied round it
            g = math.radians(a + 14); P = [((AX + (BX - AX) * r) * math.cos(g + .10 * (r - .5)), -.075 - .125 * math.sin(PI * min(.96, max(.04, r))) ** .7, (AZ + (BZ - AZ) * r) * math.sin(g + .10 * (r - .5))) for r in np.linspace(.02, .98, (8, 5)[l])]; b.tube(P, .022, 5)
    return b.obj("wreath", 45)

def garland(tris=(5200, 1300, 260)):
    G = Grid((-.92, -.24, .16), (.92, -.02, 1.16), .010)
    for s in (1, -1):
        fruit(G, [(s * .60, -.055, .90), (s * .50, -.075, .66), (s * .30, -.09, .47), (0, -.10, .39)], lambda t: .045 + .055 * math.sin(PI * min(1, .12 + t * .62)), 4 + s, 8)
        G.ell((s * .665, -.055, .92), (.075, .045, .075), .006)
        for a in range(6): g = 2 * PI * a / 6; G.ell((s * .665 + .055 * math.cos(g), -.075, .92 + .055 * math.sin(g)), (.030, .025, .030), .004)
        for z, r in ((.80, .038), (.70, .050), (.60, .046), (.50, .056), (.41, .034)): G.ell((s * .665, -.05, z), (r, .040, r * .95), .006)
        G.tube([(s * .60, -.045, .98), (s * .47, -.065, .99), (s * .38, -.05, .93), (s * .30, -.06, 1.00), (s * .21, -.045, .96)], [.022, .034, .020, .032, .012], .006, sp=4); G.tube([(s * .30, -.05, .98), (s * .26, -.055, .90), (s * .20, -.04, .86)], [.016, .024, .010], .006, sp=4)
    rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3):
        b = Build(); b.mat(L()); W, H = 1.09, 1.27; f = -.085                                       # frame with ears at the four corners round a sunk field
        for x0, x1, z0, z1 in ((-W, -.90, .02, H), (.90, W, .02, H), (-.90, .90, .04, .17), (-.90, .90, 1.10, H)): b.box((x0, f, z0), (x1, 0, z1), "b")
        for s in (1, -1): b.box((s * .92 - .22, f - .012, 0), (s * .92 + .22, 0, .30), "b"); b.box((s * .92 - .22, f - .012, .96), (s * .92 + .22, 0, H + .02), "b")
        b.box((-.90, -.035, .17), (.90, 0, 1.10), "b")
        if l < 2:
            for k, (o, y) in enumerate(((0, -.068), (.035, -.050))): b.box((-.90 + o, y, 1.10 - o - .035), (.90 - o, 0, 1.10 - o), "b"); b.box((-.90 + o, y, .17 + o), (.90 - o, 0, .17 + o + .035), "b"); [b.box((s * (.90 - o) - (.035 if s > 0 else 0), y, .17 + o), (s * (.90 - o) + (0 if s > 0 else .035), 0, 1.10 - o), "b") for s in (1, -1)]
        out.append([b.obj("panel", 30), rel[l]])
    return out

def horns(tris=(7000, 1700, 340)):
    G = Grid((-1.52, -.36, -.02), (1.52, .02, .76), .012)
    G.box((0, -.10, .05), (1.30, .09, .05), .01, .01)
    for s in (1, -1):
        G.tube([(s * .16, -.14, .12), (s * .30, -.16, .22), (s * .46, -.17, .16), (s * .62, -.18, .17), (s * .78, -.18, .27), (s * .88, -.18, .40)], [.055, .085, .085, .115, .155, .185], .02, sp=8)
        for t in np.linspace(0, 1, 7): G.tube([(s * (.38 + .44 * t), -.10 - .15 * math.sin(PI * .5), .05 + .02 * t), (s * (.42 + .40 * t), -.30 - .04 * t, .15 + .14 * t), (s * (.44 + .30 * t), -.20, .28 + .22 * t)], [.010, .018, .010], .010, sp=3)
        G.ell((s * .90, -.18, .455), (.255, .15, .055), .012); rs = np.random.RandomState(7 + s)
        for i in range(24): a = rs.uniform(0, PI); r = rs.uniform(.05, .22); q = rs.uniform(.040, .070); G.ell((s * .90 + r * math.cos(a), -.17 - rs.uniform(0, .10), .50 + r * .72 * math.sin(a)), (q, q, q), .006)
        rolled(G, (s * .175, .155), .135, .0, -.21, 1.4, 90 if s > 0 else 90, s, .024); rolled(G, (s * 1.33, .13), .115, .0, -.18, 1.3, 90, -s, .022)
        G.tube([(s * 1.02, -.12, .10), (s * 1.14, -.15, .20), (s * 1.27, -.15, .25), (s * 1.36, -.12, .24)], [.05, .06, .045, .02], .014, sp=4); plume(G, (s * 1.12, .10), 90 - s * 18, .30, .040, -.10, -s * 50); plume(G, (s * 1.22, .20), 90 - s * 50, .20, .032, -.10, s * 60)
    for a, q in ((90, .52), (68, .44), (112, .44), (48, .34), (132, .34)): plume(G, (0, .12), a, q, .034, -.12, (90 - a) * -.6)
    G.box((0, -.13, .11), (.05, .10, .10), .012, .01); G.ell((0, -.13, .62), (.045, .05, .065), .012)
    return G.mesh("horns", L(), list(tris))

def scrolls(tris=(3600, 900, 200)):
    G = Grid((-1.96, -.34, -.02), (1.96, .02, 1.12), .012)
    for s in (1, -1):
        rolled(G, (s * 1.645, .215), .205, .0, -.24, 1.75, 100, -s, .030); G.tube([(s * 1.46, -.12, .24), (s * 1.44, -.14, .50), (s * 1.43, -.13, .78), (s * 1.48, -.11, .96)], [.07, .075, .055, .025], .02, sp=5)
        for z, a, q, w in ((.44, 38, .24, .045), (.58, 48, .25, .045), (.72, 58, .24, .042), (.84, 72, .20, .036)): plume(G, (s * 1.44, z), a if s > 0 else 180 - a, q, w, -.13, -s * 85)
        G.tube([(s * 1.50, -.15, .42), (s * 1.62, -.17, .44), (s * 1.74, -.15, .38)], [.045, .04, .02], .014, sp=4); G.ell((s * 1.52, -.12, .99), (.075, .07, .06), .012)
    return G.mesh("scrolls", L(), list(tris))

def shield(tris=(1500, 380, 80)):
    G = Grid((-.34, -.22, -.02), (.34, .02, .90), .0085); z = .43
    G.ell((0, -.03, z), (.275, .10, .415), .012); oval(G, (0, z), .245, .375, .030, -.085, .05, .008); G.ell((0, -.085, z), (.165, .085, .255), .008); oval(G, (0, z), .175, .270, .012, -.105, .03, .005)
    for s in (1, -1):
        rolled(G, (s * .085, .735), .060, .0, -.165, 1.2, -90, s, .016); rolled(G, (s * .065, .135), .050, .0, -.155, 1.2, 90, -s, .014); G.tube([(s * .15, -.12, .74), (s * .21, -.12, .62), (s * .225, -.11, .43), (s * .20, -.11, .25), (s * .12, -.12, .12)], [.018, .026, .026, .026, .018], .010, sp=4)
    G.box((0, -.10, .79), (.055, .06, .05), .012, .012); return G.mesh("shield", L(), list(tris))

# ---- copper cresting ----------------------------------------------------------------------------------------------------------
PITCH = 1.38
def crest(l):
    """shell and lion's head at x = 0, half a fluted block at either end; stands on the ledge, 0.70 m high"""
    b = Build(); b.mat(C()); h = PITCH / 2; back = .10
    curve = [(.0, .34), (.22, .34), (.30, .345), (.37, .375), (.41, .43), (.42, .50)] if l < 2 else [(0, .34), (.33, .345), (.42, .50)]; top = curve + [(.475, .53), (h, .53)]; pts = [(-x, z) for x, z in top[::-1]] + top[1:]
    b.extrude([(-h, -.01), (h, -.01)] + pts[::-1], -.02, back, 0)
    if l == 2: b.box((-.19, -.06, .15), (.19, .04, .68), "b"); b.box((-h, -.05, 0), (-.49, back, .58)); b.box((.49, -.05, 0), (h, back, .58)); b.box((-h, -.05, 0), (h, 0, .07), ""); return b.obj("crest", 30)
    for s in (1, -1):
        x0, x1 = sorted((s * .49, s * h)); b.box((x0, -.055, 0), (x1, 0, .53), "bd"); b.box(tuple(sorted((s * .465, s * h)))[:1] + (-.080, .515), (sorted((s * .465, s * h))[1], back + .02, .555)); b.box((sorted((s * .52, s * h))[0], -.065, .555), (sorted((s * .52, s * h))[1], back, .585)); a = 2 * PI * np.arange((12, 7)[l]) / (12, 7)[l]
        for c, r in (((s * .405, .465), .052),): b.extrude([(c[0] + r * math.cos(q), c[1] + r * math.sin(q)) for q in a], -.065, back, .010 if l == 0 else 0)
        t = np.linspace(0, 1, (9, 4)[l]); b.tube(np.stack([s * (.10 + .29 * t), 0 * t - .025, .345 + .085 * t ** 3], 1), .022, (6, 4)[l])
        if l == 0:
            for q in (.545, .63): b.box((s * q - .024, -.075, .05), (s * q + .024, -.05, .49), "b")
            for z in (.235, .165): b.box((sorted((s * .15, s * .46))[0], -.036, z), (sorted((s * .15, s * .46))[1], -.015, z + .030), "b")
    b.box((-h, -.050, 0), (h, 0, .055), "bd")
    n = (9, 7)[l]; c = V(0, 0, .375); R = .31                                                         # shell, slightly wider than high
    b.extrude([(.90 * R * .76 * math.sin(a), .375 + .90 * R * math.cos(a)) for a in np.radians(np.linspace(-112, 112, (13, 7)[l]))][::-1], -.035, back, 0)
    for i in range(n): a = -106 + 212 * (i + .5) / n; g = math.radians(90 - a); petal(b, (.02 * math.cos(g), .385 + .02 * math.sin(g)), 90 - a, R * (1 - .26 * (abs(a) / 106) ** 1.5), .118 if l == 0 else .15, .045, (6, 4)[l], -.035, False, True)
    b.ball((0, -.075, .270), (.105, .080, .115), (14, 7)[l], (8, 5)[l]); b.ball((0, -.140, .225), (.060, .050, .050), (10, 5)[l], (6, 4)[l])      # lion: skull, muzzle, mane, chin
    if l == 0:
        for i in range(12): a = 2 * PI * i / 12; b.ball((.118 * math.cos(a), -.050, .275 + .125 * math.sin(a)), (.038, .035, .038), 6, 4)
        for s in (1, -1): b.ball((s * .042, -.140, .300), (.022, .022, .014), 6, 4); b.ball((s * .028, -.165, .212), (.030, .026, .022), 6, 4); b.ball((s * .085, -.080, .355), (.030, .025, .032), 6, 4)
        b.ball((0, -.125, .160), (.050, .040, .030), 8, 4)
        for k in range(11): x = -h + (k + .5) * PITCH / 11; b.grid(A([[(x + rx * math.cos(a), .10 - .030 * d - .085, -.100 + rz * math.sin(a)) for a in 2 * PI * np.arange(7) / 7] for rx, rz, d in ((.045, .062, 0), (.030, .044, 1), (.001, .001, 1.3))]), cv=True)
    return b.obj("crest", 40)

def name():
    v, t, e = glyphs.text_mesh("FAYERWEATHER", os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), 1.18, 2); lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [2.59 / (hi - lo)[0], .255 / (hi - lo)[1]]; o = glyphs.slab("n", [(q, t, e)], .003); o.data.materials.append(mat("LIMESTONE", (150, 138, 122))); return o

three = lambda f: (lambda: [f(l) for l in range(3)])
M = {"fw_wreath": (three(wreath), (16, 50, 1e9), dict(ao=.3)), "fw_garland": (garland, (16, 50, 1e9), dict(ao=.3)), "fw_horns": (horns, (16, 50, 1e9), dict(ao=.3)), "fw_scrolls": (scrolls, (16, 50, 1e9), dict(ao=.3)), "fw_shield": (shield, (16, 50, 1e9), dict(ao=.3)),
     "fw_crest": (three(crest), (24, 60, 1e9), dict(ao=0)), "txt_fw_name": (lambda: [name()], (70,), dict(ao=0, shadow=False, ground=False))}
if __name__ == "__main__":
    want, shot = args()
    for nm, (f, dist, kw) in M.items():
        if want and nm not in want: continue
        reset(); lods = [q if isinstance(q, list) else [q] for q in f()]; ship(nm, lods, dist=dist, **{"ground": False, **kw})
        if shot:
            for j, l in enumerate(lods):
                for o in l: o.hide_render = j > 0
            preview(f"{shot}/{nm}.png", lods[0], res=(560, 480), samples=10)
