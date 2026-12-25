"""Parts of Pulitzer Hall (Journalism):  blender -b --python tools/blender/b_pulitzer.py -- assets/models [names] [--shot DIR]
pz_col_s    fluted Ionic column of the south portico          pz_col_n   slimmer one of the College Walk colonnade
pz_shield   blank shield in strapwork scrolls over the portico arches   pz_lantern wrought-iron lantern with a crown of spikes, foot of the bracket on the wall
pz_bracket  scroll bracket under the hood of the middle door"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns as C; C.PLAIN = True
STONE = lambda: mat("LIMESTONE", (243, 234, 217))
H, HS = 10.65, 10.84                                                           # podium top to the soffit of the entablature: north, south

def prism(b, poly, y0, y1, bevel=0.):
    """poly [(x,z)] counter-clockwise seen from -Y, front at y0, back at y1; every face looks outwards"""
    p = np.asarray(poly, float); n = len(p); at = lambda q, y: np.stack([q[:, 0], np.full(n, y), q[:, 1]], 1); f, k = at(p, y0 + bevel), at(p, y1); g, rows = f, [f, k]
    if bevel:
        e = np.roll(p, -1, 0) - p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); nr = np.stack([e[:, 1], -e[:, 0]], 1); m = nr + np.roll(nr, 1, 0); m /= np.maximum((m * m).sum(1, keepdims=True) / 2, .3); g = at(p - m * bevel, y0); rows = [g, f, k]
    b.grid(np.stack(rows, 1), cu=True, flip=True); b.ngon(g); b.ngon(k, flip=True)
def ionic(lod):
    C.mat = lambda n: mat(n, (243, 234, 217)); return C.column("pz_col_s", "ionic", HS, .628, .542, True, "LIMESTONE", "LIMESTONE", lod)
def slim(lod):
    C.mat = lambda n: mat(n, (243, 234, 217)); return C.column("pz_col_n", "ionic", H, .525, .46, True, "LIMESTONE", "LIMESTONE", lod)

def smoothed(P, k):
    """points of a Catmull-Rom curve through P, k steps to a span"""
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        for j in range(k): t = j / k; o.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return [tuple(map(float, p)) for p in o + [P[-1]]]

def shield(lod):
    """blank shield held by strapwork scrolls: 1.12 wide, 1.12 high, back on the wall at y = 0, foot on the crown of the arch"""
    b = Build(); b.mat(STONE()); n = (44, 20, 12)[lod]; an = 2 * PI * np.arange(n) / n; zc = .60
    def ov(f, y, w=.335, h=.52):                                               # broad shoulders, sides drawn in to a blunt foot
        c, s = np.sin(an), np.cos(an); up = s > 0; e = np.where(up, .45, .85); x = np.sign(c) * np.abs(c) ** e * w; z = np.sign(s) * np.abs(s) ** np.where(up, .45, .9) * h; x = x * np.where(up, 1, 1 - .22 * np.clip(-z / h, 0, 1)); return np.stack([f * x, np.full(n, y), zc + f * z], 1)
    prism(b, [(-.24, 0), (.24, 0), (.33, .34), (-.33, .34)], -.10, .02, .02 if lod < 2 else 0)
    prof = [(1.10, .02), (1.10, -.08), (1.04, -.13), (.98, -.15), (.90, -.135), (.86, -.15), (.6, -.19), (.3, -.21)] if lod < 2 else [(1.10, .02), (1.06, -.13), (.4, -.20)]
    b.grid(np.stack([ov(f, y) for f, y in prof], 1), cu=True, flip=True); b.ngon(ov(*prof[-1])[::-1])
    r = (8, 6, 4)[lod]
    for s in (-1, 1):
        C1 = [(.27, 1.05), (.38, 1.10), (.48, 1.06), (.53, .95), (.49, .85), (.42, .84), (.39, .91), (.43, .96)]                                  # upper scroll, rolling outwards
        C2 = [(.50, .90), (.44, .74), (.42, .58), (.47, .44), (.52, .33), (.49, .22), (.40, .18), (.34, .25), (.38, .32), (.43, .29)]              # lower scroll
        for P, R0 in ((C1, .060), (C2, .056)):
            P = P[::2] if lod == 2 else smoothed(P, 4 - 2 * lod)
            m = len(P); b.tube([(s * x, -.055 - .03 * math.sin(PI * i / (m - 1)), z) for i, (x, z) in enumerate(P)], [R0 * (1 - .40 * i / (m - 1)) for i in range(m)], r)
        if lod < 2: b.tube([(s * .36, -.07, .20), (s * .28, -.10, .10), (s * .14, -.10, .06), (0, -.11, .09)], [.03, .04, .035, .03], r)
    return b.obj("pz_shield", 40)

def lantern(lod):
    """origin where the axis meets the top of the bracket; the wall is at y = +.56"""
    b = Build(); I = mat("IRON", (120, 122, 128)); G = mat("GLASS", (225, 232, 240)); b.mat(I); n = (12, 8, 6)[lod]; s8 = (8, 8, 4)[lod]
    P = [(-.10, 0), (.56, .02), (.56, -.46), (.42, -.44), (.18, -.20), (-.02, -.12)]; b.at(rot((0, 0, 1), 90)); prism(b, P[::-1], -.07, .07); b.at()                        # solid tapering bracket
    b.lathe([(.055, 0), (.055, .10), (.09, .14), (.05, .20), (.04, .28), (.075, .34), (.12, .40), (.05, .46), (.09, .50), (.21, .55), (.225, .60), (.20, .64), (.17, .64)], n)
    g0, g1 = V(0, 0, .64), V(0, 0, 1.18); an = 2 * PI * np.arange(8) / 8
    b.mat(G); b.lathe([(.155, .64), (.245, 1.18)], 8); b.mat(I)
    if lod < 2:
        for a in an: b.tube([(.165 * math.cos(a), .165 * math.sin(a), .64), (.255 * math.cos(a), .255 * math.sin(a), 1.18)], .016, 4, caps=False)
    b.lathe([(.235, 1.16), (.30, 1.18), (.33, 1.22), (.33, 1.27), (.355, 1.30), (.355, 1.34), (.31, 1.37), (.24, 1.41), (.13, 1.50), (.07, 1.56), (.045, 1.64), (.03, 1.64)], (16, 10, 6)[lod])
    for a in an[:: 1 if lod < 2 else 2]:
        c = V(math.cos(a), math.sin(a), 0); k = [(.29, 1.34), (.315, 1.48), (.33, 1.62), (.36, 1.76), (.42, 1.86)]; b.tube([c * r + V(0, 0, z) for r, z in (k if lod == 0 else k[::2])], [.020, .019, .016, .012, .004] if lod == 0 else [.02, .016, .005], 5 if lod == 0 else 3)
    b.tube([(0, 0, 1.6), (0, 0, 1.9), (0, 0, 2.32)], [.022, .016, .004], 5 if lod == 0 else 3); return b.obj("pz_lantern", 35)

def bracket(lod):
    """scroll console .26 wide, .95 high, .42 deep; top at z = 0, back at y = 0"""
    b = Build(); b.mat(STONE()); n = (14, 7, 3)[lod]
    S = [(0, 0), (-.42, 0)] + [(-.42 + .11 * (1 - math.cos(t)), -.12 - .11 * math.sin(t)) for t in np.linspace(0, PI * .6, n)] + [(-.255 + .12 * math.sin(t * PI / 2), -.24 - .46 * t) for t in np.linspace(.1, 1, n)] + [(-.10 - .07 * math.sin(t), -.80 + .07 * math.cos(t)) for t in np.linspace(0, PI, n)] + [(0, -.93)]
    b.at(rot((0, 0, 1), 90)); prism(b, S, -.13, .13, .015 if lod == 0 else 0); b.at(); b.box((-.15, -.44, -.05), (.15, 0, 0)); return b.obj("pz_bracket", 35)

TABLE = {"pz_col_s": (ionic, (34, 110, 1e9)), "pz_col_n": (slim, (30, 100, 1e9)), "pz_shield": (shield, (22, 60, 260)), "pz_lantern": (lantern, (16, 45, 200)), "pz_bracket": (bracket, (14, 40, 200))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in TABLE.items():
        if want and name not in want: continue
        reset(); L = [f(i) for i in range(3)]; export(name, L[0:1], lods=[[o] for o in L], dist=dist, ao=.35 if "col" in name else .6, ground=False)
        if shot:
            for o in L[1:]: o.hide_render = True
            if "col" in name: preview(f"{shot}/{name}.png", [L[0]], cam=(-2.2, -5.2, H - 2), look=(0, 0, H - .6), res=(560, 420), samples=12)
            else: preview(f"{shot}/{name}.png", [L[0]], res=(560, 560), samples=12)
