"""Carved stone, lettering and pressed copper of Havemeyer Hall, modelled from two Library of Congress plates of about 1900 and 1903.
Used by src/b_havemeyer.cpp.   blender -b --python tools/blender/b_havemeyer.py -- assets/models [names] [--shot DIR]
  hv_garland    sunk panel with a fruit garland, rosettes and drops over the middle window of the end fronts
  hv_cartouche  leaning oval shield with acanthus and two side scrolls over the balcony door
  hv_name       letters of the tablet over the porch
  hv_crest      1.32 m of the copper cresting: finial on a shell, two little pilasters, a disc; crestU / crestD climb and fall with the pediment
  hv_peak       its double scroll at the top of the pediment
Everything faces -Y with the wall at y = 0; heights start at the bottom centre."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import lobe, spiral_relief, UP
from b_mathematics import fruit, plume, rolled, oval, C, STONE
import mexport as mx, glyphs
L = lambda: mx.mat("LIMESTONE")      # white: the colour of the stone is given where the piece is placed

def garland(tris=(3600, 900, 160)):
    G = Grid((-1.10, -.20, .05), (1.10, .0, .84), .0085); y = -.0
    fruit(G, [(-.74, y - .02, .585), (-.60, y - .03, .50), (-.36, y - .045, .355), (0, y - .05, .275), (.36, y - .045, .355), (.60, y - .03, .50), (.74, y - .02, .585)], lambda t: .030 + .088 * math.sin(PI * t) ** .8, 11, 8)
    fruit(G, [(-.50, y - .03, .57), (-.25, y - .05, .47), (0, y - .055, .44), (.25, y - .05, .47), (.50, y - .03, .57)], lambda t: .025 + .060 * math.sin(PI * t), 12, 6)
    for s in (1, -1):
        G.tube([(s * .92, y - .01, .665), (s * .80, y - .02, .625), (s * .70, y - .03, .585)], [.014, .040, .062], .008, sp=4); G.tube([(s * .715, y - .035, .655), (s * .70, y - .055, .585), (s * .655, y - .035, .515)], .016, .004, sp=3)
        for k in range(4): G.tube([(s * (.15 - .085 * k), y - .125 - .0 * k, .23 + .085 * k), (s * (.10 - .085 * k), y - .13, .28 + .085 * k)], .024, .004)      # crossed ribbon
        for i in range(10): a = 2 * PI * i / 10; G.ell((s * .93 + .078 * math.cos(a), y - .02, .69 + .078 * math.sin(a)), (.027, .022, .027), .006)
        G.ell((s * .93, y - .012, .69), (.070, .022, .070), .006); G.ell((s * .93, y - .035, .69), (.032, .030, .032), .004)
        for a, l, w in ((-90, .17, .034), (-52, .15, .026), (-128, .15, .026), (-20, .13, .022), (-160, .13, .022)): plume(G, (s * .93, .36), a, l, w, y - .025, 0)
        G.ell((s * .93, y - .03, .37), (.060, .035, .060), .012); G.ell((s * .93, y - .025, .455), (.045, .018, .020), .006); fruit(G, [(s * .93, y - .03, .30), (s * .93, y - .03, .24)], lambda t: .030, 4 + s, 5)
        for x, z, a in ((.33, .235, -60), (.52, .33, -40), (.62, .44, -20)): plume(G, (s * x, z), -90 + s * (90 + a), .13, .020, y - .02, s * 25)
    rel = G.mesh("rel", L(), list(tris)); out = []
    for l in range(3):
        b = Build(); b.mat(L()); hw, H = 1.25, .87; rows = [(0, 0, .02), (0, 0, -.075), (.045, .045, -.080), (.060, .060, -.060), (.125, .125, .0)] if l < 2 else [(0, 0, .02), (0, 0, -.078), (.125, .125, .0)]
        b.grid(A([[(sx * (hw - i), y, H / 2 + sz * (H / 2 - j)) for i, j, y in rows] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), cu=True); b.ngon([(sx * (hw - .125), .0, H / 2 + sz * (H / 2 - .125)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); out.append([b.obj("frame", 25), rel[l]])
    return out

def cartouche(tris=(4200, 1100, 220)):
    """the oval leans to the left (seen from outside) out of its acanthus; its rim is a broad dished band with scrolls at both ends"""
    G = Grid((-2.12, -.40, -.02), (2.12, .02, 1.42), .0135); an = math.radians(24); ca, sa = math.cos(an), math.sin(an); c = (-.22, .72)
    def ov(P):
        x, z = P[0] - c[0], P[2] - c[1]; u = x * ca + z * sa; v = -x * sa + z * ca; r = np.sqrt((u / .47) ** 2 + (v / .72) ** 2); y = -.13 - .10 * np.clip(v / .72, -1, 1)
        rim = -.075 * smooth((r - .60) / .10) * (1 - .55 * smooth((r - .82) / .22)) - .05 * np.clip(1 - (r / .60) ** 2, 0, 1); return np.maximum(np.maximum((r - 1) * .50, y + rim - P[1]), P[1] - .02)
    G.apply((-1.05, -.40, .0), (.62, .02, 1.42), .014, ov)
    for sg, v0 in ((1, .60), (-1, -.60)): q = (c[0] - sa * v0 - ca * .13 * sg, c[1] + ca * v0 - sa * .13 * sg); rolled(G, q, .088, -.12, -.27 - .05 * sg, 1.3, 90 * sg, sg, .024)
    for a, l, w, b in ((74, .62, .052, 22), (52, .74, .056, -38), (36, .66, .052, -52), (20, .56, .046, -58), (6, .42, .038, -50)): plume(G, (.18, .12), a, l, w, -.07, b, .010)
    for a, l, w, b in ((128, .60, .046, 50), (150, .52, .046, 40), (168, .42, .038, 20)): plume(G, (-.34, .14), a, l, w, -.06, b, .010)
    G.tube([(-.42, -.07, .07), (-.10, -.09, .04), (.26, -.07, .08)], [.045, .06, .04], .015, sp=5)
    for s in (1, -1):                                                                                                # long S scrolls that prop the block over the cornice
        G.tube([(s * 1.90, -.09, .98), (s * 1.95, -.10, .82), (s * 1.93, -.10, .60), (s * 1.97, -.10, .38)], [.055, .075, .10, .12], .015, sp=5, flat=((0, 1, 0), 1.0)); rolled(G, (s * 1.94, .97), .080, .0, -.17, 1.3, 90, -s, .022); rolled(G, (s * 1.93, .24), .155, .0, -.19, 1.4, -90, s, .030)
        fruit(G, [(s * 1.92, -.13, .78), (s * 1.92, -.14, .56), (s * 1.96, -.14, .38)], lambda t: .035 + .035 * math.sin(PI * t), 8 + s, 6)
    return G.mesh("cart", L(), list(tris))

def name():
    v, t, e = glyphs.text_mesh("HAVEMEYER", os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), 1.10, 2); lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [2.10, .30] / (hi - lo) + [0, .15]; o = glyphs.slab("name", [(q, t, e)], .010); o.data.materials.append(mat("LIMESTONE", (118, 108, 98))); return [o]

def crest(l, W=1.32, slope=0.):
    b = Build(); b.mat(C()); h = W / 2; k = W / 1.32; n = (20, 9)[min(l, 1)]
    top = [(-h, .43), (-.44 * k, .43), (-.44 * k, .47), (-.27 * k, .47), (-.27 * k, .43), (.27 * k, .43), (.27 * k, .47), (.44 * k, .47), (.44 * k, .43), (h, .43)]; b.extrude([(-h, -.02), (h, -.02)] + top[::-1], -.015, .07, 0)
    if l == 2: b.box((-.13, -.09, .08), (.13, .03, .66), "b"); [b.box((s * .35 - .05, -.045, 0), (s * .35 + .05, 0, .49), "bd") for s in (1, -1)]; o = b.obj("crest", 30)
    else:
        b.box((-h, -.045, -.02), (h, 0, .035), "bd"); b.box((-h, -.030, .385), (h, 0, .43), "b")
        for s in (1, -1):
            x = s * .36 * k; b.box((x - .055, -.045, 0), (x + .055, 0, .47), "bd"); b.box((x - .075, -.060, .455), (x + .075, .075, .495), "b"); b.box((x - .07, -.055, 0), (x + .07, 0, .06), "bd")
            spiral_relief(b, (s * .115, .47), .080, 1.2, .034, .055, (12, 6)[l], 90, -s, -.03, l == 0); t = np.linspace(0, 1, (9, 4)[l]); b.tube(np.stack([s * (.20 - .06 * t), 0 * t - .05, .43 - .30 * t ** 1.2], 1), .030 - .012 * t, (6, 4)[l])
        c = (0, .24); m = (13, 7)[l]; aa = np.linspace(-PI, 0, m)                                                       # shell-shaped swag hanging under the finial
        b.grid(A([[(c[0] + r * 1.05 * math.cos(q), -.015 - d, c[1] + r * math.sin(q)) for r, d in ((.17, 0), (.155, .045), (.115, .075), (.02, .080))] for q in aa]), flip=False)
        for j in range((9, 5)[l]): q = -PI + PI * (j + .5) / (9, 5)[l]; lobe(b, (.03 * math.cos(q), c[1] + .03 * math.sin(q)), math.degrees(q), .16, .050, .035, 0, (4, 3)[l], -.065)
        b.box((-.13, -.075, .255), (.13, 0, .335), "b"); b.box((-.05, -.07, .33), (.05, .03, .56), "bd")
        for j, (a, q) in enumerate(((90, .20), (55, .17), (125, .17), (20, .13), (160, .13))): lobe(b, (0, .50), a, q, .075, .045, 0, (4, 3)[l], -.055)
        b.ball((0, -.03, .60), (.055, .055, .075), (10, 6)[l], (6, 4)[l])
        f = lambda s0: [b.grid(A([[(s0 * .51 * k + r * math.cos(q), y, .215 + r * math.sin(q)) for r, y in ((r0, y0), (r1, y1))] for q in 2 * PI * np.arange(n) / n]), cu=True, flip=True) for r0, r1, y0, y1 in ((.088, .078, -.015, -.045), (.078, .058, -.045, -.030), (.045, .001, -.022, -.060))]
        q0 = h - .51 * k * 0; [b.grid(A([[(q0 + r * math.cos(q), y, .215 + r * math.sin(q)) for r, y in ((r0, y0), (r1, y1))] for q in 2 * PI * np.arange(n) / n]), cu=True, flip=True) for r0, r1, y0, y1 in ((.088, .078, -.015, -.045), (.078, .058, -.045, -.030), (.045, .001, -.022, -.060))]
        o = b.obj("crest", 34)
    if slope:
        for v in o.data.vertices: v.co.z += slope * v.co.x
        o.data.update()
    return [o]

def peak(l):
    b = Build(); b.mat(C()); s8 = .505; out = [(-.62, -s8 * .62 + .02), (0, .0), (.62, -s8 * .62 + .02), (.62, .20), (.44, .34), (.38, .56), (.42, .74), (.32, .82), (.16, .80), (0, .70), (-.16, .80), (-.32, .82), (-.42, .74), (-.38, .56), (-.44, .34), (-.62, .20)]; b.extrude(out, -.04, .09, .012 if l == 0 else 0)
    if l < 2:
        for s in (1, -1):
            spiral_relief(b, (s * .26, .66), .150, 1.35, .055, .055, (20, 9)[l], 90, -s, -.04, l == 0)
            for x, z, a, q in ((.05, .16, 90 - s * 8, .42), (.09, .14, 90 - s * 32, .36), (.14, .08, 90 - s * 62, .34), (.22, .0, 90 - s * 88, .30)): lobe(b, (s * x, z), a, q, .10, .055, 0, (5, 3)[l], -.04)
        b.ball((0, -.06, .56), (.06, .05, .07), (10, 6)[l], (6, 4)[l])
    return [b.obj("peak", 34)]

def three(f, *a): return [f(l, *a) for l in range(3)]
SL = .505; PW = 1.18
M = {"hv_garland": (garland, (16, 50, 1e9)), "hv_cartouche": (cartouche, (20, 60, 1e9)), "hv_name": (lambda: [name()], (90,)), "hv_crest": (lambda: three(crest), (26, 70, 1e9)), "hv_crestU": (lambda: three(crest, PW, SL), (26, 70, 1e9)), "hv_crestD": (lambda: three(crest, PW, -SL), (26, 70, 1e9)), "hv_peak": (lambda: three(peak), (26, 80, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for nm, (f, dist) in M.items():
        if want and nm not in want: continue
        reset(); lods = [l if isinstance(l, list) else [l] for l in f()]; print(nm, "tris", [sum(len(p.vertices) - 2 for o in l for p in o.data.polygons) for l in lods]); ship(nm, lods, dist=dist, ao=.35 if nm in ("hv_garland", "hv_cartouche") else 0)
        if shot:
            for l in lods[1:]:
                for o in l: o.hide_render = True
            preview(f"{shot}/{nm}.png", lods[0], res=(760, 520), samples=16)
