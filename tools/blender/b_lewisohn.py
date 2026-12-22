"""Carved stone and ironwork of Lewisohn Hall and of the Broadway gate beside it, after the Library of Congress views of
1907, about 1915 and 1923 and the walk-through. Used by src/b_lewisohn.cpp.
   blender -b --python tools/blender/b_lewisohn.py -- assets/models [names] [--shot DIR]
  lw_key    scrolled keystone of the windows (.75 high)        lw_cart  shield and festoons over the great arch (4 m wide)
  lw_col    porch column, fluted, angular volutes (3.95 high)  lw_gate  double iron gate with its posts, arch and lantern
  lw_fence  2.48 m of spear-headed fence                       txt_mines  lettering of the porch frieze
Everything faces -Y; wall pieces have the wall at y = 0 and start at z = 0."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import lobe, spiral_relief, strip, bracket, cartouche, leafring, UP
from columns import attic, shaft, arc
import mexport as mx, mathutils
L = lambda: mat("LIMESTONE")
I = lambda: mat("IRON", (62, 64, 68))
def move(o, d): o.data.transform(mathutils.Matrix.Translation(d)); return o
def scale(o, k): o.data.transform(mathutils.Matrix.Diagonal((k[0], k[1], k[2], 1))); return o

def key(lod):
    b = Build(); b.mat(L()); H = .75
    o = bracket(lod, .37, (-.19, .54), .105, (-.105, .12), .075, .66, .0, .03, "LIMESTONE", 10, True, True, .22)
    b.rect([(0, .655), (.02, .665), (.035, .69), (.035, .72), (.05, .73), (.05, H)], .235, .15, (0, -.13, 0), bottom=True); return [o, b.obj("cap", 30)]

def fruit(G, path, rad, seed, n=7, k=.006):
    rs = np.random.RandomState(seed); P = spline(A(path, float), 6); G.tube(P, [rad(i / (len(P) - 1)) * .8 for i in range(len(P))], .01)
    for i, p in enumerate(P):
        r = rad(i / (len(P) - 1))
        for _ in range(n): d = rs.randn(3); d[1] = -abs(d[1]); d = unit(d); s = r * rs.uniform(.34, .58); G.ell(p + d * r * .85, (s, s, s * rs.uniform(1, 1.5)), k)
def cart(tris=(5200, 1500, 330)):
    out = [scale(o, (1.08, 1.15, 1.10)) for o in cartouche([int(t * .5) for t in tris])]; G = Grid((.42, -.34, .20), (2.06, .02, 1.42), .010); m = L()
    fruit(G, [(.50, -.09, 1.12), (.78, -.10, .78), (1.14, -.11, .66), (1.50, -.10, .82), (1.78, -.08, 1.16)], lambda t: .055 + .075 * math.sin(PI * t) ** .8, 5, 7, .008)
    fruit(G, [(1.80, -.08, 1.14), (1.84, -.09, .80), (1.82, -.08, .48)], lambda t: .05 + .055 * math.sin(PI * min(1, t * .85 + .12)), 9, 7, .008)
    for a, l in ((60, .20), (110, .22), (20, .18)): t = math.radians(a); G.tube([(1.80, -.08, 1.15), (1.80 + l * .6 * math.cos(t), -.11, 1.15 + l * .6 * math.sin(t)), (1.80 + l * math.cos(t) + .03, -.05, 1.15 + l * math.sin(t))], [.03, .05, .015], .01, sp=5)
    r = G.mesh("fest", m, [int(t * .25) for t in tris]); res = []
    for o, f in zip(out, r):
        c = f.copy(); c.data = f.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(mathutils.Matrix.Diagonal((-1, 1, 1, 1))); c.data.flip_normals(); res.append([o, f, c])
    return res

def capital(b, r, z0, lod):
    """one row of acanthus, egg-and-dart, four volutes set on the diagonals under a hollow-sided abacus; height 1.62 r"""
    H = 1.62 * r; seg = (56, 28, 12)[lod]; b.lathe(arc(1.0 * r, z0, .07 * r, -90, 90, (5, 3, 2)[lod]), seg); b.lathe([(.98 * r, z0 + .06 * r), (.99 * r, z0 + .5 * r), (1.06 * r, z0 + .80 * r), (1.22 * r, z0 + 1.0 * r), (1.27 * r, z0 + 1.10 * r), (1.15 * r, z0 + 1.2 * r), (1.12 * r, z0 + 1.42 * r)], seg)
    if lod < 2:
        pr = [(1.0, .05), (1.06, .30), (1.12, .55), (1.24, .74), (1.36, .74), (1.38, .64)][::(1, 2)[lod]]; leafring(b, 8, [(q * r, z0 + z * r) for q, z in pr], A([.55, .72, .70, .55, .34, .12][::(1, 2)[lod]]) * r, 0, .05 * r, .09 * r, .06 * r, 5, (0, 0, 0)); leafring(b, 8, [(q * r * .985, z0 + z * r * 1.08) for q, z in pr], A([.5, .6, .56, .42, .28, .10][::(1, 2)[lod]]) * r, .5, .04 * r, .07 * r, .05 * r, 5, (0, 0, 0))
    if lod == 0:
        ne = 16
        for i in range(ne): a = 2 * PI * (i + .5) / ne; b.ball((1.22 * r * math.cos(a), 1.22 * r * math.sin(a), z0 + 1.0 * r), (.12 * r, .12 * r, .13 * r), 8, 4)
    for i in range(4):
        ca = PI / 4 + i * PI / 2; o = V(math.cos(ca), math.sin(ca), 0); s = V(-math.sin(ca), math.cos(ca), 0); c = o * 1.56 * r + UP * (z0 + .98 * r); n = (34, 14, 8)[lod]; pts = [o * 1.02 * r + UP * (z0 + 1.38 * r), o * 1.30 * r + UP * (z0 + 1.40 * r)]
        for t in np.linspace(0, 1, n): q = .40 * r * (1 - t) ** .85 + .05 * r; g = PI * .52 - t * 2 * PI * (2.0 if lod == 0 else 1.2); pts.append(c + o * q * math.cos(g) + UP * q * math.sin(g))
        T = np.gradient(A(pts), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); th = .055 * r; nr = np.cross(np.repeat(s[None], len(pts), 0), T); w = [.24 * r * (1 - .25 * j / len(pts)) for j in range(len(pts))]; b.grid(A([[p - s * e + m * th, p + s * e + m * th, p + s * e - m * th, p - s * e - m * th] for p, m, e in zip(pts, nr, w)]), cv=True)
        if lod < 2: b.at(np.stack([o, -s, UP], 1)); b.tube([(1.56 * r, y, z0 + .98 * r) for y in (-.26 * r, .26 * r)], .10 * r, 8); b.at()
    zt = z0 + 1.38 * r; m = (8, 4, 1)[lod]; R = []
    for f, z in ([(1.0, 0), (1.06, .03), (1.08, .09), (1.14, .11), (1.14, .24)] if lod < 2 else [(1.05, 0), (1.14, .24)]):
        loop = []
        for i in range(4):
            a0 = -PI / 4 + i * PI / 2; c0 = V(math.cos(a0), math.sin(a0)) * f * 1.62 * r; c1 = V(math.cos(a0 + PI / 2), math.sin(a0 + PI / 2)) * f * 1.62 * r; mid = V(math.cos(a0 + PI / 4), math.sin(a0 + PI / 4))
            for t in np.linspace(.07, .93, m + 1): p = lerp(c0, c1, t) - mid * .22 * r * (1 - (2 * t - 1) ** 2); loop.append((p[0], p[1], zt + z * r))
        R.append(loop)
    b.grid(A(R).transpose(1, 0, 2), cu=True); b.ngon(R[-1]); b.ngon(R[0], flip=True)
    if lod < 2:
        for i in range(4): a = i * PI / 2; d = V(math.cos(a), math.sin(a), 0); b.ball(d * 1.02 * r + UP * (zt + .06 * r), (.17 * r, .17 * r, .17 * r), 10, 5)
    return H
def col(lod, H=3.95, r0=.28, r1=.24):
    b = Build(); st = L(); hp = .30 * r0; b.mat(st); b.rect([(0, 0), (0, hp)], 1.37 * r0, 1.37 * r0); pr, zb = attic(r0, lod); b.lathe([(r, z + hp) for r, z in pr], (64, 28, 12)[lod]); zb += hp; zc = H - 1.62 * r1; shaft(b, r0, r1, zb, zc, True, lod); capital(b, r1, zc, lod); return b.obj("col", 40)

def spear(b, x, z, lod, y=0.):
    """picket head: two curled barbs, collar and lance point"""
    b.box((x - .010, y - .010, z - .24), (x + .010, y + .010, z - .11), "d")
    P = [(0, 0), (.021, -.045), (.012, -.095), (.010, -.11)]; q = [(-w, h) for w, h in P[1:]][::-1] + [(0, 0)] + P[1:]
    f = [(x + w, y - .008, z + h) for w, h in q[:]]; g = [(x + w, y + .008, z + h) for w, h in q[:]]; b.ngon(f, flip=True); b.ngon(g); b.grid(A([f, g]).transpose(1, 0, 2), cu=True)
    if lod == 0:
        b.box((x - .017, y - .017, z - .135), (x + .017, y + .017, z - .115))
        for s in (1, -1): b.tube([(x + s * .008, y, z - .235), (x + s * .036, y, z - .20), (x + s * .047, y, z - .165), (x + s * .036, y, z - .145), (x + s * .027, y, z - .160)], [.007, .008, .008, .007, .006], 5)
def fence(lod):
    b = Build(); b.mat(I()); W = 2.48; n = 16; p = W / n; T = 2.56
    for z, h in ((.09, .020), (T - .43, .020), (T - .295, .018)): b.box((-W / 2, -.024, z - h), (W / 2, .024, z + h))
    for i in range(n):
        x = -W / 2 + p * (i + .5); b.box((x - .010, -.010, .02), (x + .010, .010, T - .22), "td")
        if lod == 2: b.box((x - .008, -.008, T - .24), (x + .008, .008, T - .02), "d")
        else: spear(b, x, T, lod); b.box((x - .017, -.017, T - .375), (x + .017, .017, T - .345), ""); b.box((x - .015, -.015, T - .50), (x + .015, .015, T - .455), "")
    x = -W / 2; b.box((x - .024, -.024, 0), (x + .024, .024, T - .16)); b.box((x - .05, -.05, 0), (x + .05, .05, .05)); b.box((x - .036, -.036, T - .20), (x + .036, .036, T - .14))
    if lod < 2: b.tube([(x, .02, T * .62), (x, .30, T * .28), (x, .46, .02)], .013, 5); b.ball((x, 0, T - .09), .045, 10, 5)                       # stay behind each post
    return b.obj("fence", 30)

def gate(lod):
    """2.2 m opening between two lattice posts; leaves shut; scrolled arch carrying a lantern"""
    b = Build(); b.mat(I()); hw = 1.10; ph = 2.95; q = lod == 0
    for s in (1, -1):
        c = s * (hw + .17)
        for dx in (-.15, .15):
            for dy in (-.15, .15): b.box((c + dx - .018, dy - .018, 0), (c + dx + .018, dy + .018, ph))
        for z in (0, .55, .62, 1.75, 1.82, ph - .30, ph): b.box((c - .175, -.175, z), (c + .175, .175, z + .045))
        for z0, z1 in ((.05, .55), (.67, 1.75), (1.87, ph - .30)):
            for f in range(4 if lod < 2 else 0):
                R = rot((0, 0, 1), 90 * f); b.at(R, (c, 0, 0)); zc = (z0 + z1) / 2; h = (z1 - z0) / 2
                for u in (-1, 1):
                    b.tube([(0, -.15, zc), (u * .11, -.15, zc + h * .45), (u * .02, -.15, zc + h * .95)], .011, 4); b.tube([(0, -.15, zc), (u * .11, -.15, zc - h * .45), (u * .02, -.15, zc - h * .95)], .011, 4)
                    if q:
                        for w in (1, -1): b.tube([(u * .02 + u * .055 * math.sin(t) * (1 - t / 9), -.15, zc + w * h * .45 + .055 * math.cos(t) * (1 - t / 9)) for t in np.linspace(0, 6.5, 14)], .008, 4)
                b.box((-.012, -.158, z0), (.012, -.142, z1)); b.at()
        b.rect([(.02, ph + .045), (.05, ph + .07), (.05, ph + .10), (-.02, ph + .14), (-.09, ph + .22), (-.13, ph + .32)], .16, .16, (c, 0, 0)); b.lathe([(.03, ph + .32), (.025, ph + .36), (.055, ph + .40), (.065, ph + .45), (.045, ph + .51), (.012, ph + .55), (.018, ph + .60), (0, ph + .70)], (12, 8, 5)[lod], (c, 0, 0))
    top = lambda x: 2.42 + .30 * (1 - (x / hw) ** 2)
    n = 15
    for i in range(2 * n + 1):
        x = -hw + .04 + (2 * hw - .08) * i / (2 * n); big = i in (0, n, 2 * n) ; r = .018 if big else .0095; b.box((x - r, -r, .06), (x + r, r, top(x)), "d")
        if not big and lod < 2: b.lathe([(.010, top(x)), (.022, top(x) + .02), (.017, top(x) + .06), (0, top(x) + .13)], 5, (x, 0, 0))
        if i % 2 == 1: b.box((x + (hw - .04) / n / 2 - .007, -.007, .06), (x + (hw - .04) / n / 2 + .007, .007, .95), "d")
    for z in (.08, .95, 1.10): b.box((-hw, -.022, z - .016), (hw, .022, z + .016))
    xs = np.linspace(-hw, hw, (22, 12, 6)[lod]); b.grid(A([[(x, -.022, top(x) - .13), (x, -.022, top(x) - .10), (x, .022, top(x) - .10), (x, .022, top(x) - .13)] for x in xs]), cv=True, flip=True)
    if q:
        for i in range(2 * n): x = -hw + .04 + (2 * hw - .08) * (i + .5) / (2 * n); b.tube([(x + .030 * math.cos(t), 0, 1.025 + .05 * math.sin(t)) for t in np.linspace(0, 2 * PI, 11)], .006, 4)
    ar = lambda t, d=0.: (-(hw + .05) * math.cos(t), 0, ph - .02 + (.62 + d) * math.sin(t))                                                              # overthrow
    ts = np.linspace(0, PI, (26, 14, 7)[lod]); b.tube([ar(t) for t in ts], .022, 6 if lod < 2 else 4); b.tube([ar(t, -.20) for t in ts], .016, 5 if lod < 2 else 4)
    if lod < 2:
        for i in range(9):
            t = PI * (i + 1) / 10; a, c = V(*ar(t, -.20)), V(*ar(t)); b.tube([a, c], .009, 4)
            if q: m = (a + c) / 2; e = .062; b.tube([m + V(.06 + e * math.cos(g) * (1 - g / 11), 0, e * math.sin(g) * (1 - g / 11)) for g in np.linspace(0, 8, 16)], .009, 4)
        for s in (1, -1): b.tube([(s * .52, 0, ph + .52), (s * .40, 0, ph + .74), (s * .20, 0, ph + .78), (s * .12, 0, ph + .68), (s * .20, 0, ph + .62)], [.018, .017, .015, .012, .009], 5)
    zl = ph + .60; b.lathe([(.05, zl), (.06, zl + .05), (.03, zl + .10), (.03, zl + .20), (.10, zl + .24), (.10, zl + .26)], (14, 9, 6)[lod]); k = 6
    for i in range(k): a = 2 * PI * i / k; b.tube([(.105 * math.cos(a), .105 * math.sin(a), zl + .25), (.15 * math.cos(a), .15 * math.sin(a), zl + .62)], .009, 4)
    b.lathe([(.17, zl + .62), (.18, zl + .645), (.12, zl + .72), (.05, zl + .78), (.03, zl + .82), (.04, zl + .86), (0, zl + .92)], k, a0=0); b.mat(mat("GLOBE")); b.lathe([(.085, zl + .26), (.135, zl + .615)], k); return b.obj("gate", 30)

M = {"lw_key": (lambda: [key(i) for i in range(3)], (18, 60, 1e9)), "lw_cart": (cart, (26, 80, 1e9)), "lw_col": (lambda: [col(i) for i in range(3)], (14, 48, 1e9)), "lw_fence": (lambda: [fence(i) for i in range(3)], (10, 34, 1e9)), "lw_gate": (lambda: [gate(i) for i in range(3)], (14, 50, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M.items():
        if want and name not in want: continue
        reset(); ls = [l if isinstance(l, list) else [l] for l in f()]; ship(name, ls, dist=dist, ao=.4 if name != "lw_col" else .8, ground=name in ("lw_col",))
        if shot:
            for i in range(3):
                for j, l in enumerate(ls):
                    for o in l: o.hide_render = j != i
                if i == 0 or "lods" in shot: preview(f"{shot}/{name}_{i}.png", ls[i], res=(720, 720), samples=16)
    if not want or "txt_mines" in want:
        os.environ["ONLY"] = "none"; import letters; letters.make("txt_mines", (["SCHOOL OF MINES"], .31, 3.5, 1, 1.18, .012, "LIMESTONE"))
