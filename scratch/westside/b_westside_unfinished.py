"""Carved stone of the buildings west of Broadway and north of 120th Street (src/b_barnardhall.cpp and its neighbours), after the walk films and photographs.
   blender -b --python tools/blender/b_westside.py -- assets/models [names] [--shot DIR]
  ws_col_barnard  smooth column of Barnard Hall with its acanthus capital, 13.28 m          ws_capital  the capital alone on a square pier (responds)
  ws_key          scroll keystone over the arches of Barnard Hall, back at y = 0, z = 0 its foot   ws_barnard  name on the frieze, letters cut .54 m high"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from columns import attic, shaft, arc
from glyphs import text_mesh, slab
import mexport as mx
FONT_ = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"); CREAM = (244, 233, 212)
ST = lambda t=CREAM: mat("LIMESTONE", t)
def acanthus(b, o, out, side, h, w, bell, lean, tip, lod, bend=0.):
    """one leaf standing on o: out / side unit vectors, h height, w full width, bell(z) radius offset of the core behind it, lean how far the crown leaves it, tip length of the nodding end"""
    nu, nv = ((15, 15), (7, 7), (3, 3))[lod]; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); up = V(0, 0, 1); rows = []
    for t in v:
        s = t / .80
        if s <= 1: z = h * s; y = bell(z) + .030 * w * 2 + lean * s ** 2.2
        else: a = (s - 1) / .25 * PI * .92; q = tip * .5; z = h + q * math.sin(a) * .9; y = bell(h) + .06 * w + lean + q * (1 - math.cos(a))
        lob = 1 if lod == 2 else 1 + .15 * math.cos(t * PI * 2 * 3.5 + .4); half = w * .5 * (.80 + .34 * math.sin(min(1, t * 1.15) * PI) - .52 * max(0, t - .62) / .38) * lob; r = []
        for x in u:
            a = abs(x); cup = -.16 * w * a ** 2 * (1 - .5 * t); rib = .05 * w * math.exp(-(x / .13) ** 2); pipe = 0 if lod == 2 else .032 * w * math.cos((a * 3.1 - t * 2.4) * PI * 2 * .62) * min(1, a * 4) * (1 - .3 * t); r.append(o + side * (x * half) + out * (y + cup + rib + pipe) + up * (z - .05 * h * a * a * (t > .3)))
        rows.append(r)
    b.grid(A(rows).transpose(1, 0, 2))
def volute(b, c, out, side, r, turns, w, lod, stem):
    """rolled band in the plane out / up round c; stem: points it rises from"""
    n = (26, 12, 7)[lod]; up = V(0, 0, 1); P = [np.asarray(p, float) for p in stem]
    for t in np.linspace(0, 1, n): q = r * (1 - t) ** .85 + .12 * r; g = PI * .85 - t * 2 * PI * turns; P.append(c + out * q * math.cos(g) + up * q * math.sin(g))
    P = A(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); th = .13 * r; N = np.cross(np.repeat(side[None], len(P), 0), T); k = w * (1 - .35 * np.linspace(0, 1, len(P)))
    b.grid(A([[p - side * e + m * th, p - side * e * .72 + m * th * .35, p + side * e * .72 + m * th * .35, p + side * e + m * th, p + side * e - m * th, p - side * e - m * th] for p, m, e in zip(P, N, k)]).transpose(1, 0, 2), cu=True)
    if lod == 0: b.tube([c - side * w * .8, c + side * w * .8], .16 * r, 8)
def capital(b, r, z0, lod):
    """Corinthian: bell, eight and eight leaves, four horned volutes with pairs of small scrolls between them, hollow-sided abacus with a flower on each face. Returns the top"""
    H = 2.48 * r; an = lambda n, ph=0.: [2 * PI * (i + ph) / n for i in range(n)]; bell = lambda z: r * (.97 + .02 * z / H + .30 * max(0, z / H - .45) ** 1.6 * 1.9); up = V(0, 0, 1)
    b.lathe(arc(1.0 * r, z0 - .02 * r, .075 * r, -90, 90, (6, 3, 2)[lod]), (48, 24, 12)[lod]); b.lathe([(bell(z), z0 + z) for z in np.linspace(0, H, (9, 5, 3)[lod])], (32, 16, 10)[lod])
    for n, ph, h, w, ln, tp in ((8, .5, .80 * r, .80 * r, .10 * r, .30 * r), (8, 0., 1.45 * r, .80 * r, .16 * r, .34 * r)):
        for a in an(n, ph): o = V(math.cos(a), math.sin(a), 0); s = V(-o[1], o[0], 0); acanthus(b, up * z0, o, s, h, w, bell, ln, tp, lod)
    for a in an(4, .5):                                                                          # horns
        o = V(math.cos(a), math.sin(a), 0); s = V(-o[1], o[0], 0); c = o * 1.66 * r + up * (z0 + H * .845); volute(b, c, o, s, .285 * r, 1.6, .085 * r, lod, [o * 1.06 * r + up * (z0 + H * .52), o * 1.16 * r + up * (z0 + H * .70), o * 1.32 * r + up * (z0 + H * .85)])
        if lod < 2:
            for e in (1, -1): d = unit(o + s * .55 * e); acanthus(b, up * (z0 + H * .50), d, V(-d[1], d[0], 0), .42 * r, .42 * r, lambda z: bell(z + H * .5), .10 * r, .18 * r, 1 if lod == 0 else 2)
    for a in an(4):                                                                               # inner scrolls and the flower
        o = V(math.cos(a), math.sin(a), 0); s = V(-o[1], o[0], 0)
        if lod < 2:
            for e in (1, -1): c = o * 1.20 * r + s * .235 * r * e + up * (z0 + H * .80); volute(b, c, s * -e, o, .17 * r, 1.4, .05 * r, lod, [o * 1.08 * r + s * e * .62 * r + up * (z0 + H * .56), o * 1.13 * r + s * e * .56 * r + up * (z0 + H * .72), o * 1.18 * r + s * e * .42 * r + up * (z0 + H * .865)])
            c = o * 1.33 * r + up * (z0 + H * 1.0); k = 7 if lod == 0 else 5
            for i in range(k if lod == 0 else 0): g = 2 * PI * i / k + PI / 2; d = s * math.cos(g) + up * math.sin(g); m = c + d * .15 * r; b.at(np.stack([d, np.cross(o, d), o], 1), m); b.ball((0, 0, 0), (.115 * r, .065 * r, .045 * r), 7, 3, -.3); b.at()
            b.at(np.stack([s, up, o], 1) @ np.diag([-1, 1, 1.]) if False else np.stack([up, np.cross(o, up), o], 1), c); b.ball((0, 0, 0), (.075 * r if lod == 0 else .2 * r,) * 2 + (.085 * r,), 8, 4, -.3); b.at()
    zt = z0 + H * .985; m = (10, 4, 1)[lod]; pr = [(1.20, -.06), (1.27, -.01), (1.30, .05), (1.30, .08), (1.36, .09), (1.41, .16), (1.41, .23)] if lod < 2 else [(1.22, -.05), (1.41, .09), (1.41, .23)]; R = []
    for f, z in pr:
        loop = []
        for i in range(4):
            a0 = -PI / 4 + i * PI / 2; c0 = V(math.cos(a0), math.sin(a0)) * f * 1.36 * r; c1 = V(math.cos(a0 + PI / 2), math.sin(a0 + PI / 2)) * f * 1.36 * r; mid = V(math.cos(a0 + PI / 4), math.sin(a0 + PI / 4))
            for t in np.linspace(.055, .945, m + 1): p = lerp(c0, c1, t) - mid * .20 * r * (1 - (2 * t - 1) ** 2); loop.append((p[0], p[1], zt + z * r))
        R.append(loop)
    b.grid(A(R).transpose(1, 0, 2), cu=True); b.ngon(R[-1]); b.ngon(R[0], flip=True); return zt + .23 * r
def column(H, r0, r1, lod):
    b = Build(); b.mat(ST()); hp = .30 * r0; b.rect([(0, 0), (0, hp)], 1.37 * r0, 1.37 * r0); pr, zb = attic(r0, lod); b.lathe([(r, z + hp) for r, z in pr], (64, 28, 12)[lod]); hc = (2.48 * .985 + .23) * r1; shaft(b, r0, r1, zb + hp, H - hc, False, lod); capital(b, r1, H - hc, lod); return b.obj("col", 40)
def key(lod):
    """cap .62 wide, scroll body tapering from .46 to .30, .74 high; grooves with a row of beads between two leaves"""
    b = Build(); b.mat(ST()); H = .74; nv = (30, 12, 5)[lod]; V0 = np.linspace(0, 1, nv); hw = lambda z: lerp(.150, .225, z / .62)
    def front(t):                                                                              # from the foot up: small roll, hollow, swelling, big roll under the cap
        z = .62 * t; y = -.105 - .035 * math.exp(-((z - .05) / .05) ** 2) - .155 * smooth((z - .10) / .46) + .02 * math.sin(z / .62 * PI * 2); return y, z
    xs = [-1, -.93, -.80, -.72, -.62, -.50, -.40, -.30, -.18, -.10, 0, .10, .18, .30, .40, .50, .62, .72, .80, .93, 1] if lod == 0 else [-1, -.78, -.70, 0, .70, .78, 1] if lod == 1 else [-1, 1]
    dp = {0: [.004, 0, 0, .020, .022, .004, .002, .022, .024, .006, 0, .006, .024, .022, .002, .004, .022, .020, 0, 0, .004], 1: [0, 0, .018, .010, .018, 0, 0], 2: [0, 0]}[lod]; P = []
    for x, d in zip(xs, dp): P.append([(x * hw(front(t)[1]), front(t)[0] + d + (.007 * math.sin(t * 60) * (abs(x) < .45) if lod == 0 else 0), front(t)[1]) for t in V0])
    b.grid(A(P))
    for sx in (1, -1): b.grid(A([[(sx * hw(front(t)[1]), front(t)[0] + dp[0], front(t)[1]) for t in V0], [(sx * hw(front(t)[1]), 0, front(t)[1]) for t in V0]]), flip=sx < 0)
    y, z = front(0); b.ngon([(x * hw(0), y + d, 0) for x, d in zip(xs, dp)] + [(hw(0), 0, 0), (-hw(0), 0, 0)], flip=True); b.rect([(0, .62), (.012, .632), (.028, .655), (.035, .69), (.06, .70), (.06, H)] if lod < 2 else [(0, .62), (.06, .69), (.06, H)], .25, .145, (0, -.145, 0), bottom=True)
    if lod == 0:                                                                               # side rolls
        for sx in (1, -1):
            for zc, r, yc in ((.50, .085, -.165), (.055, .045, -.085)): T = np.linspace(0, 1, 22); Q = [(sx * (hw(zc) + .004), yc + (r * (1 - t) ** .8 + .1 * r) * math.cos(t * 11), zc + (r * (1 - t) ** .8 + .1 * r) * math.sin(t * 11)) for t in T]; b.tube(Q, r * .13, 5)
    return b.obj("key", 40)
def letters():
    out = []; x = 0; em = None; pcs = []
    v, t, e = text_mesh("H", FONT_, 1.0, 2); em = .54 / (v.max(0)[1] - v.min(0)[1]); base = v.min(0)[1]
    for ch, xc in zip("BARNARD", (-2.62, -1.80, -.90, .02, .86, 1.72, 2.62)): v, t, e = text_mesh(ch, FONT_, 1.0, 3); lo, hi = v.min(0), v.max(0); v = (v - V((lo[0] + hi[0]) / 2, base)) * em; pcs.append((v + V(xc, 0), t, e))
    for s in (1, -1): q = V(*[0, 0]); p = A([(0, .27), (.10, .20), (.05, .27), (.10, .34)]) * V(-s, 1) + V(s * 3.10, 0); T = A([(0, 1, 2), (0, 2, 3)]); T = T if s < 0 else T[:, ::-1]; E = [(0, 1), (1, 2), (2, 3), (3, 0)]; pcs.append((p, T, E if s < 0 else [(j, i) for i, j in E]))
    o = slab("fr", pcs, .010); o.data.materials.append(mat("LIMESTONE", (120, 112, 98))); return [o]
ALL = {"ws_col_barnard": (lambda: [column(13.28, .635, .575, l) for l in range(3)], (42, 130, 1e9), .8), "ws_key": (lambda: [key(l) for l in range(3)], (26, 80, 1e9), .3), "ws_barnard": (lambda: [letters()], (1e9,), 0)}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, d, ao) in ALL.items():
        if want and n not in want: continue
        reset(); L = f(); ship(n, L, dist=d, ao=ao, ground=False)
        if shot:
            for l in L[1:]:
                for o in (l if isinstance(l, (list, tuple)) else [l]): o.hide_render = True
            F = L[0] if isinstance(L[0], (list, tuple)) else [L[0]]
            if "col" in n: preview(f"{shot}/{n}.png", F, cam=(-1.0, -6, 10.6), look=(0, 0, 12.4), res=(900, 900), samples=16)
            else: preview(f"{shot}/{n}.png", F, res=(700, 700), samples=12)
