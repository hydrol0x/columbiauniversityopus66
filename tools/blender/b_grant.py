"""Carved parts of the General Grant National Memorial (src/b_grant.cpp).   blender -b --python tools/blender/b_grant.py -- assets/models [names] [--shot DIR]
Own modelling after the measured sheets HABS NY-5429 and after photographs of the National Park Service and HABS, both in the public domain."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns, ornaments, glyphs
BASE = .5       # as in src/stonework.cpp
def enc(L):
    L = min(max(L / BASE, 0), 1); c = math.sqrt(L)
    for _ in range(6): f = c * c * (c * .3 + .7) - L; c -= f / max(.9 * c * c + 1.4 * c, .05)
    return int(round(min(max(c, 0), 1) * 255))
def G_(k=1., a=(.455, .450, .430)): return mat("GRANITE_PALE", tuple(enc(x * k) for x in a))
def new(k=1.): b = Build(); b.mat(G_(k)); return b
def petal(b, base, ang, l, w, h, n=4, y0=0., curl=0.):
    """leaf with a central ridge on the plane y = y0, ang from +X in the XZ plane; curl bends it, degrees over its length"""
    t = np.linspace(0, 1, n); a = np.radians(ang + curl * t); d = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); p = V(base[0], y0, base[1]) + np.concatenate([[V(0, 0, 0)], np.cumsum((d[1:] + d[:-1]) / 2 * l / (n - 1), 0)]); s = np.stack([-d[:, 2], 0 * a, d[:, 0]], 1); wd = w * np.sin(np.clip(.14 + .80 * t ** 1.2, 0, 1) * PI) ** .75 * .5; wd[-1] = .002; hh = h * (.6 + .4 * np.sin(t * PI * .9)); hh[-1] *= .4; Y = V(0, -1, 0)
    b.grid(np.stack([p + s * wd[:, None], p + Y * hh[:, None], p - s * wd[:, None]], 1), flip=True)

# ---- columns
def doric(l, H=7.63, r0=.73, r1=.60):
    b = new(); zc = H - .66; nf = 20; inner = ((0, .12, .32, .5, .68, .88), (0, .5), None)[l]; J = (2.10, 4.08, 6.05); R = lambda z: r0 - (r0 - r1) * max(0, z / zc) ** 1.35 + .012 * math.sin(PI * z / zc)
    if l < 2:
        t = A(inner); an = (2 * PI * (np.arange(nf)[:, None] + t[None]) / nf).reshape(-1); dep = np.tile(np.sin(t * PI) ** .8, nf); zs = [(0, 0), (.02, 0)]; k = 0
        z = [0.] + ([q for j in J for q in (j - .006, j, j + .006)] if l == 0 else [zc * .5]) + [zc - .16, zc - .13, zc]; rows = []
        for q in z:
            e = .008 if l == 0 and any(abs(q - j) < 1e-6 for j in J) else 0; f = 1. if q < zc - .14 else .85 if q < zc - .01 else .75; r = R(q) - e; w = 2 * PI * r / nf; rows.append(np.stack([(r - .155 * w * f * dep) * np.cos(an), (r - .155 * w * f * dep) * np.sin(an), np.full(len(an), q)], 1))
        b.grid(np.stack(rows, 1), cu=True); s = (40, 20)[l]
        b.lathe([(r1 + .0, zc), (r1 + .025, zc + .01), (r1 + .025, zc + .035), (r1 + .045, zc + .045), (r1 + .045, zc + .07), (r1 + .065, zc + .08), (r1 + .10, zc + .16), (r1 + .145, zc + .26), (r1 + .155, zc + .31), (r1 + .13, zc + .345)] if l == 0 else [(r1, zc), (r1 + .06, zc + .08), (r1 + .15, zc + .28), (r1 + .13, zc + .345)], s)
    else: b.lathe([(R(0), 0), (R(zc * .5), zc * .5), (r1, zc), (r1 + .15, zc + .3)], 12)
    h = .765; b.rect([(-.02, zc + .33), (.0, zc + .335), (.0, zc + .56), (-.03, zc + .60), (-.09, zc + .615), (-.09, H)] if l == 0 else [(0, zc + .335), (0, zc + .57), (-.09, zc + .61), (-.09, H)] if l == 1 else [(0, zc + .335), (0, H)], h, h, top=False, bottom=l < 2); return b.obj("doric", 24 if l == 0 else 30)
def ionic(l, H=6.78, r0=.372, r1=.318):
    b = new(); columns.PLAIN = True; seg = (28, 18, 10)[l]
    b.lathe([(.53, 0), (.53, .035), (.515, .05), (.52, .06), (.50, .075), (.445, .12), (.425, .17), (.435, .215), (.46, .25), (.465, .27), (.48, .275), (.475, .31), (.44, .335), (.44, .35), (.41, .40), (.375, .46), (r0, .47)] if l == 0 else [(.53, 0), (.53, .06), (.43, .16), (.47, .27), (.45, .34), (r0, .47)] if l == 1 else [(.53, 0), (.47, .28), (r0, .47)], seg)
    probe = new(); hc = columns.ionic_capital(probe, r1, 0, 2); zc = H - hc; z0, z1 = .47, zc + .13 * r1; R = lambda z: r0 - (r0 - r1) * max(0, ((z - z0) / (z1 - z0) - .2) / .8) ** 1.4; P = [(R(z0), z0)]
    for j in (1.98, 4.38)[:2 if l < 2 else 0]: P += [(R(j), j - .008), (R(j) - .009, j), (R(j), j + .008)]
    P += [(R(z1 - .10), z1 - .10), (R(z1) + .018, z1 - .085), (R(z1) + .018, z1 - .06), (R(z1), z1 - .05), (R(z1), z1)] if l < 2 else [(R(z1), z1)]; b.lathe(P, seg); columns.ionic_capital(b, r1, zc, min(2, l + 1)); return b.obj("ionic", 40)

# ---- entablature
def triglyph(l, W=.70, H=1.11, D=.075):
    b = new(); h = W / 2; w = W / 6; d = .055
    if l == 2: b.box((-h, -D, 0), (h, 0, H), skip="bd"); return b.obj("tri")
    X = [-h, -h, -h + w * .5, -h + w * 1.5, -h + 2 * w, -h + 2.5 * w, -h + 3.5 * w, -h + 4 * w, -h + 4.5 * w, h - .5 * w, h, h]; Y = [0, -D + d * .7, -D, -D, -D + d, -D, -D, -D + d, -D, -D, -D + d * .7, 0]; T = H - .15
    b.grid(A([[(x, y, 0) for x, y in zip(X, Y)], [(x, y, T) for x, y in zip(X, Y)]]).transpose(1, 0, 2)); b.box((-h, -D - .012, H - .13), (h, 0, H), skip="bt")
    for k in (0, 2.0, 4.0, 6.0): c = -h + k * w; a, e = max(-h, c - .5 * w), min(h, c + .5 * w); b.ngon([(a, -D, T), (e, -D, T), (e, -D + d, T - .0), (a, -D + d, T)], flip=True); b.ngon([(a, -D, T), (e, -D, T), (e, -D - .002, H - .13), (a, -D - .002, H - .13)])
    b.box((-h, -D + .005, -.17), (h, -.0, -.11), skip="bt")
    for k in range(6):
        c = -h + (k + .5) * w; s = (8, 4)[l]
        b.lathe([(.036, -.235), (.024, -.17)], s, c=(c, -.038, 0)); b.ngon([(c + .036 * math.cos(-2 * PI * i / s), -.038 + .036 * math.sin(-2 * PI * i / s), -.235) for i in range(s)])
    return b.obj("tri", 20)
def wreath(l):      # NPS front view: disc .57 across, two boughs with the leaves turned outwards, a tuft of leaves below, 1.2 m wide in all
    b = new(); n = (26, 16, 12)[l]; s = (24, 16, 10)[l]; f = lambda q, y: [(q * math.cos(2 * PI * i / s), y, q * math.sin(2 * PI * i / s)) for i in range(s)]; b.grid(A([f(.29, 0), f(.285, -.045), f(.26, -.06)]).transpose(1, 0, 2), cu=True, flip=True); b.ngon(f(.26, -.06), flip=False)
    if l == 2:
        P = [((.42 + .10 * (i % 2)) * math.cos(2 * PI * i / 24), -.05, (.40 + .08 * (i % 2)) * math.sin(2 * PI * i / 24)) for i in range(24)]; Q = [(.33 * math.cos(2 * PI * i / 24), -.02, .33 * math.sin(2 * PI * i / 24)) for i in range(24)]; b.grid(A([Q, P]).transpose(1, 0, 2), cu=True); return b.obj("wreath")
    for i in range(n):
        u = (i + .5) / n; half = 1 if u < .5 else -1; v = (u if u < .5 else 1 - u) * 2; t = -90 + half * v * 172; a = math.radians(t); R = .385; c = lambda r: (r * math.cos(a), r * math.sin(a) * .98); tang = t + 90 * half; L = lerp(.20, .13, v)
        petal(b, c(R + .01), tang - 40 * half, L, .070, .055, (5, 3)[l], -.004, -26 * half)
        if l == 0: petal(b, c(R - .01), tang - 8 * half, .13, .055, .07, 4, -.010, 10 * half); petal(b, c(R - .02), tang + 18 * half, .10, .045, .045, 4, -.004, 0)
    for k in (-1, 1):
        for x, z, a, L, w, h in [(.06, -.43, -6, .30, .11, .075), (.20, -.41, 18, .28, .10, .07), (.33, -.43, -14, .24, .09, .06), (.40, -.37, 30, .18, .08, .05), (.02, -.40, -50, .13, .08, .07), (.16, -.46, -20, .20, .08, .05)][:(6, 4)[l]]: petal(b, (k * x, z), a if k > 0 else 180 - a, L, w, h, (5, 3)[l], -.012, 22 * k)
    if l == 0: b.ball((0, -.06, -.40), (.05, .04, .05), 10, 4)
    return b.obj("wreath", 45)
def bracket(l):
    b = new(.92); r = lambda hx, y, z: [(-hx, y, z), (hx, y, z), (hx, 0, z), (-hx, 0, z)]; P = [r(.150, -.52, .42), r(.150, -.52, .365), r(.120, -.44, .33), r(.092, -.36, .15), r(.108, -.375, .145), r(.108, -.375, .10)] if l < 2 else [r(.15, -.52, .42), r(.095, -.36, .10)]
    P = A(P)
    for i in range(3): e = [3, 0, 1, 2]; b.grid(np.stack([P[:, e[i]], P[:, e[i + 1]]], 1), flip=False)
    b.ngon(P[-1], flip=True); return b.obj("bracket", 25)
def lion(l): G = ornaments.lionmask([1100, 260, 60]); return G
def lions():
    L = ornaments.lionmask([1000, 260, 56]); m = G_()
    for o in L:
        o.data.materials.clear(); o.data.materials.append(m); o.scale = (.66, .66, .66)
    return [[o] for o in L]
def palmette(l):
    b = new(.9); W = .20; pts = [(-.20, 0), (.20, 0), (.205, .07), (.17, .12), (.20, .18), (.185, .27), (.15, .33), (.13, .39), (.07, .43), (0, .485), (-.07, .43), (-.13, .39), (-.15, .33), (-.185, .27), (-.20, .18), (-.17, .12), (-.205, .07)]; pts = pts if l < 2 else [(-.2, 0), (.2, 0), (.18, .27), (0, .485), (-.18, .27)]; b.extrude(pts, -.02, .07, 0)
    q = [(.255, 0), (.475, 0), (.475, .10), (.44, .20), (.365, .245), (.29, .20), (.255, .10)] if l < 2 else [(.27, 0), (.46, 0), (.365, .24)]; b.extrude(q, -.01, .06, 0)
    if l < 2:
        n = (4, 3)[l]
        for a, L, w, c in [(90, .30, .085, 0), (64, .28, .078, 8), (116, .28, .078, -8), (39, .24, .072, 18), (141, .24, .072, -18), (15, .18, .062, 30), (165, .18, .062, -30)]: t = math.radians(a); petal(b, (.035 * math.cos(t), .16 + .035 * math.sin(t)), a, L, w, .045, n, -.018, c)
        petal(b, (0, .02), 90, .15, .10, .05, n, -.018)
        for s in (1, -1): b.ball((s * .10, -.022, .065), (.055, .03, .055), (10, 6)[l], (3, 2)[l]); b.ball((.365 + s * .055, -.012, .055), (.045, .024, .045), (8, 5)[l], 2)
        petal(b, (.365, .07), 90, .16, .13, .04, n, -.01)
    return b.obj("palm", 40)
def fasces(l):
    b = new(); z0, z1 = .27, 2.06; r = .155; n = (9, 6, 1)[l]
    if l == 2: b.box((-.17, -.17, z0), (.17, 0, z1), skip="b"); b.box((-.20, -.13, z1), (.20, 0, z1 + .26), skip="b"); return b.obj("fasces")
    for i in range(n): a = PI * (i + .5) / n; c = (r * .78 * math.cos(a), -r * .78 * math.sin(a), 0); q = r * 1.72 / n; b.lathe([(q, z0), (q, z1)], (7, 4)[l], c=c, a0=-a - PI * .62, a1=-a + PI * .62)
    for z, h in ((.36, .07), (.86, .06), (1.40, .06), (1.92, .07)): b.lathe([(r + .012, z), (r + .035, z + .012), (r + .035, z + h), (r + .012, z + h + .012)], (14, 8)[l], a0=PI, a1=2 * PI)
    for z in ((.44, .84), (1.0, 1.38), (1.5, 1.9)) if l == 0 else ():
        for s in (1, -1): P = [((r + .012) * math.cos(a) * 1., (r + .012) * math.sin(a), lerp(z[0], z[1], (.5 + s * (.5 - t)))) for t, a in [(t, PI + PI * (.12 + .76 * t)) for t in np.linspace(0, 1, 7)]]; b.tube(P, .017, 5, caps=False)
    for s in (1, -1): b.at(np.diag([s, 1, 1])); b.extrude([(0, z1 + .06), (.05, z1 + .06), (.12, z1 + .01), (.21, z1 - .01), (.235, z1 + .13), (.21, z1 + .27), (.12, z1 + .25), (.05, z1 + .20), (0, z1 + .20)], -.11, -.0, .015 if l == 0 else 0)
    b.at(); b.tube([(0, -.07, z1), (0, -.07, z1 + .28)], .035, 6); b.ball((0, -.07, z1 + .28), .05, 8, 4); b.tube([(0, -.08, z0), (0, -.08, .06)], .035, 6, caps=False); b.lathe([(.0, .0), (.045, .02), (.05, .07), (.03, .10)], 8, c=(0, -.08, 0)); return b.obj("fasces", 35)
def grille(l):
    b = new(.96); W, H = .597, 1.59; X = [-.51 + .255 * k for k in range(5)]; Z = [.045 + .25 * k for k in range(7)]; bw = .026
    if l == 2: b.mat(mat("GRANITE_PALE", tuple(enc(x) for x in (.17, .167, .16)))); b.ngon([(-W, 0, 0), (W, 0, 0), (W, 0, H), (-W, 0, H)]); b.mat(G_()); b.box((-W, -.05, -.33), (W, 0, -.04), skip="blr"); return b.obj("grille")
    for a, c in ((-W, X[0] - bw), (X[-1] + bw, W)): b.box((a, 0, 0), (c, .10, H), skip="btd" + ("l" if a < 0 else "r"))
    b.box((X[0] - bw, 0, 0), (X[-1] + bw, .10, Z[0] - bw), skip="blrd"); b.box((X[0] - bw, 0, Z[-1] + bw), (X[-1] + bw, .10, H), skip="blrt")
    for x in X[1:-1]: b.box((x - bw, 0, Z[0] - bw), (x + bw, .10, Z[-1] + bw), skip="btd")
    for z in Z[1:-1]:
        for i in range(4): b.box((X[i] + bw, 0, z - bw), (X[i + 1] - bw, .10, z + bw), skip="blr")
    for i in range(4):
        for j in range(6):
            s = 1 if (i + j) % 2 == 0 else -1; x0, x1 = X[i] + bw, X[i + 1] - bw; z0, z1 = Z[j] + bw, Z[j + 1] - bw; p, q = (V(x0, 0, z0), V(x1, 0, z1)) if s > 0 else (V(x0, 0, z1), V(x1, 0, z0)); d = unit(q - p); p = p - d * .02; q = q + d * .02; n = V(-d[2], 0, d[0]) * .021; Y = V(0, .09, 0); b.ngon([p - n, q - n, q + n, p + n])
            if l == 0: b.ngon([p + n, q + n, q + n + Y, p + n + Y]); b.ngon([q - n, p - n, p - n + Y, q - n + Y])
    b.mat(mat("DARK", (60, 58, 54))); b.ngon([(-W + .06, .10, 0), (W - .06, .10, 0), (W - .06, .10, H), (-W + .06, .10, H)])
    b.mat(G_()); P = [(0, 0), (-.03, -.005), (-.10, -.10), (-.10, -.15), (-.06, -.16), (-.06, -.24), (-.035, -.25), (-.035, -.33), (0, -.34)]; b.grid(A([[(-W, y, z) for y, z in P], [(W, y, z) for y, z in P]]), flip=False); return b.obj("grille", 18)
def window(l):
    b = Build(); W, H = .675, 2.05; b.mat(mat("GLASS", (120, 124, 126))); b.ngon([(-W, .03, 0), (W, .03, 0), (W, .03, H), (-W, .03, H)]); b.mat(mat("IRON", (150, 146, 134)))
    for a, c in ((-W, -W + .06), (W - .06, W)): b.box((a, -.02, 0), (c, .03, H), skip="btd")
    for a, c in ((0, .07), (H - .06, H)): b.box((-W + .06, -.02, a), (W - .06, .03, c), skip="blr")
    if l < 2:
        for k in range(1, 4): x = -W + 2 * W * k / 4; b.box((x - .014, 0, .07), (x + .014, .03, H - .06), skip="btd" + ("lr" if l else ""))
        for k in range(1, 5): z = H * k / 5; b.box((-W + .06, -.004, z - .014), (W - .06, .03, z + .014), skip="blr" + ("td" if l else ""))
    return b.obj("win")
def door(l):
    b = Build(); b.mat(mat("BRONZE", (96, 104, 92))); W, H = 1.20, 5.12; b.box((-W, 0, 0), (W, .10, H), skip="bd")
    if l == 2: return b.obj("door")
    zs = [.30, 1.38, 2.52, 3.72, 4.92]; hs = [.92, .92, .96, .98]
    for s in (1, -1):
        for z, h in zip([.26, 1.36, 2.62, 3.84], [.90, .92, .98, 1.04]):
            x0, x1 = (.24, .98); c = s * (x0 + x1) / 2; w = (x1 - x0) / 2; P = lambda o, y: [(c - w - o, y, z - o), (c + w + o, y, z - o), (c + w + o, y, z + h + o), (c - w - o, y, z + h + o)]; R = [P(.035, 0), P(.035, -.022), P(.0, -.026), P(-.03, .018), P(-.075, .018), P(-.09, .0), P(-.10, .0)] if l == 0 else [P(.03, 0), P(.0, -.024), P(-.05, .015)]; b.grid(A(R).transpose(1, 0, 2), cu=True, flip=True); b.ngon(R[-1])
        for z in (.12, 1.24, 2.44, 3.70, 5.0):
            for x in (.10, .36, .61, .86, 1.10): b.lathe([(.034, 0), (.030, .014), (.016, .028), (0, .032)], (8, 5)[l]) if False else b.ball((s * x, 0, z), (.036, .034, .036), (8, 5)[l], (4, 2)[l])
        for z in (.52, .90, 1.62, 2.02, 2.92, 3.32, 4.14, 4.60):
            for x in (.10, 1.10): b.ball((s * x, 0, z), (.030, .028, .030), (8, 5)[l], (4, 2)[l])
    b.box((-.022, -.03, 0), (.022, .02, H), skip="bd")
    if l == 0:
        for s in (1, -1): b.tube([(s * .10, -.02, 2.30), (s * .10, -.09, 2.32), (s * .10, -.10, 2.42), (s * .10, -.09, 2.52), (s * .10, -.02, 2.54)], .016, 8)
    b.mat(mat("DARK", (30, 28, 24))); b.box((-.006, -.032, 0), (.006, -.02, H), skip="btd"); return b.obj("door", 30)
def peace(l):
    F = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"); O = []
    for t, z in (("LET", 1.06), ("US HAVE", .72), ("PEACE", .38)): v, f, e = glyphs.text_mesh(t, F, 1.22, 2 if l == 0 else 1); lo, hi = v.min(0), v.max(0); v = (v - (lo + hi) / 2) * (.205 / (hi - lo)[1]) + V(0, z)[None]; O.append((v, f, e))
    o = glyphs.slab("peace", O, .030); o.data.materials.append(G_(.55)); return o
def flagbase(l):
    b = new(); s = (40, 20, 12)[l]; b.lathe([(1.30, -.30), (1.30, .17), (1.27, .20), (.70, .21)], s); b.lathe([(.66, .20), (.66, .27), (.62, .30), (.60, .36)], s); n = 20; P = []
    for z, f in ((.36, 0), (.44, 1), (1.24, 1), (1.32, 0)): t = np.linspace(0, 1, (5, 3)[min(l, 1)])[:-1]; an = (2 * PI * (np.arange(n)[:, None] + t[None]) / n).reshape(-1); r = .56 - .04 * (z - .36) - .035 * f * np.tile(np.sin(t * PI) ** .7, n); P.append(np.stack([r * np.cos(an), r * np.sin(an), 0 * an + z], 1))
    if l < 2: b.grid(np.stack(P, 1), cu=True)
    else: b.lathe([(.56, .36), (.52, 1.32)], s)
    b.lathe([(.525, 1.32), (.55, 1.36), (.60, 1.42), (.62, 1.46), (.62, 1.66), (.58, 1.70), (.20, 1.74)], s); b.mat(mat("PAINT", (240, 240, 236))); b.lathe([(.20, 1.72), (.20, 1.78), (.12, 1.82), (.105, 1.9), (.095, 8.), (.07, 14.), (.045, 18.8)], (16, 10, 6)[l]); b.mat(mat("BRONZE", (255, 214, 120))); b.ball((0, 0, 18.93), .14, (12, 8, 6)[l], (8, 5, 3)[l]); b.mat(mat("PAINT", (214, 212, 204)))
    if l == 0: b.tube([(.13, 0, 2.7), (.13, 0, 18.4)], .006, 4); b.box((-.02, -.17, 2.62), (.02, -.09, 2.80))
    return b.obj("flag", 35)
# ---- figures ---------------------------------------------------------------------------------------------------------------------------------------------
import figurelib as fl, clothlib as cl
def eagle(side):
    """granite eagle on a rock, both wings raised behind it, looking up; outlines from the park service's close view (side elevation in px -> y, z)"""
    G = Grid((-.95, -1.0, -.02), (.95, 1.65, 2.30), .0100); T = G.tube; E = G.ell; q = lambda x, y: ((x - 1060) / 302., (1290 - y) / 302.); rs = np.random.RandomState(7)
    for c, r in [((0, .05, .08), (.62, .74, .24)), ((.0, .12, .22), (.42, .46, .20)), ((-.1, .42, .18), (.42, .38, .20)), ((.28, -.35, .10), (.34, .36, .18)), ((-.3, -.3, .08), (.34, .38, .16))]: E(c, r, k=.06)
    for i in range(26): a = rs.uniform(0, 6.28); z = rs.uniform(.02, .40); r = .70 - .8 * max(0, z - .10); E((r * .95 * math.cos(a), .05 + r * math.sin(a), z), rs.uniform(.10, .24, 3) * (1, 1, .45), k=.012, R=rot((1, 0, 0), rs.uniform(-25, 25)))
    G.box((0, 0, -.05), (.66, .78, .09), .02, .03); G.rough(.022, 9.); G.rough(.010, 30.)
    T([(0, -.52, 1.18), (0, -.40, 1.02), (0, -.08, .98), (0, .28, .88), (0, .52, .72)], [.17, .26, .27, .20, .11], k=.10, sp=4); T([(0, -.33, 1.04), (0, -.50, 1.24), (0, -.58, 1.42)], [.24, .165, .125], k=.10, sp=4)
    E((0, -.60, 1.46), (.115, .15, .125), k=.04); d = V(0, -.55, .83)                                                                                           # head thrown up
    T([(0, -.665, 1.50), (0, -.722, 1.58), (0, -.745, 1.665), (0, -.722, 1.735), (0, -.690, 1.752)], [.066, .056, .044, .028, .010], k=.018, sp=5); T([(0, -.725, 1.47), (0, -.785, 1.56), (0, -.785, 1.625)], [.040, .028, .010], k=.010, sp=3); T([(-.07, -.72, 1.49), (0, -.772, 1.545), (0, -.780, 1.66)], .007, k=.004, cut=True, sp=3); T([(.07, -.72, 1.49), (0, -.772, 1.545), (0, -.780, 1.66)], .007, k=.004, cut=True, sp=3)
    for s in (1, -1): E((s * .098, -.645, 1.50), (.030, .034, .026), k=.012, cut=True); E((s * .092, -.645, 1.50), .024, k=.002); T([(s * .085, -.70, 1.52), (s * .118, -.64, 1.545), (s * .10, -.57, 1.53)], [.012, .018, .010], k=.012, sp=3)
    def plume(p, d, n, l, w, h, k=.004): d = unit(A(d, float)); n = unit(A(n, float)); sd = unit(np.cross(d, n)); p = A(p, float); T([p, p + d * l * .55 + n * h, p + d * l + n * h * .9], [w * .42, w * .5, w * .30], k=k, sp=3, flat=(sd, 1.9))
    for s in (1, -1):
        T([(s * .24, .02, .84), (s * .27, .10, .60), (s * .24, .18, .36)], [.19, .16, .080], k=.05, sp=4)                                                                      # feathered thighs, claws on the rock
        for j in range(5):
            for i in range(7): t = j / 4; a = 2 * PI * (i + .5 * (j % 2)) / 7; r = lerp(.17, .085, t); c = V(s * lerp(.245, .25, t), lerp(.03, .17, t), lerp(.80, .42, t)); n = V(math.cos(a), math.sin(a), .1); plume(c + n * r * .95, (0, .3, -1), n, .15, .058, .035)
        for a in (-.5, 0, .5): T([(s * .24, .16, .38), (s * .24 + .13 * math.sin(a), .16 - .17 * math.cos(a), .41), (s * .24 + .20 * math.sin(a), .16 - .28 * math.cos(a), .30)], [.045, .042, .014], k=.015, sp=3)
        for i in range(5): plume((s * .05 * i, .46 - .01 * i, .72), (s * .05 * i, .35, -1), (s * .3, 1, .2), .48 - .02 * i, .085, .02)                                              # tail behind the rock
        X = lambda y, z: s * (.27 + .20 * max(0., z - 1.05) + .16 * max(0., y) - .10 * max(0, z - 1.7) ** 2)
        P = lambda px, py, o=0.: V(X(*q(px, py)) + s * o, *q(px, py)); nrm = V(s, -.18, -.22)
        lead = [(1035, 960), (1012, 880), (1012, 790), (1062, 705), (1160, 662), (1300, 640), (1440, 640)]; T([P(*p) for p in lead], [.12, .085, .075, .065, .05, .038, .02], k=.05, sp=5)
        web = [((1035, 960), (1180, 1000)), ((1020, 860), (1200, 900)), ((1050, 760), (1230, 800)), ((1130, 690), (1300, 710))]
        for a, b in web: T([P(*a), lerp(P(*a), P(*b), .7)], [.070, .035], k=.07, flat=((0, 0, 1), 2.0))
        tips = [(1484, 638), (1470, 676), (1450, 722), (1436, 765), (1412, 802), (1390, 842), (1378, 882), (1374, 922), (1380, 962), (1396, 1004), (1406, 1034), (1384, 1062), (1330, 1078), (1270, 1086)]; root = [(1180, 672), (1160, 690), (1140, 705), (1125, 725), (1115, 750), (1105, 780), (1098, 810), (1092, 840), (1088, 870), (1085, 900), (1082, 930), (1080, 955), (1078, 975), (1075, 990)]
        for i, (a, b) in enumerate(zip(root, tips)): p, e = P(*a), P(*b); w = .070; T([p, lerp(p, e, .5) + nrm * .012, e], [w * .45, w * .62, w * .50], k=.004, sp=3, flat=(unit(np.cross(e - p, nrm)), 2.1)); T([lerp(p, e, .3) + nrm * .034, e + nrm * .020], [.010, .007], k=.006); T([lerp(p, e, .3) - nrm * .030, e - nrm * .018], [.010, .007], k=.006)
        for i in range(len(tips) - 1):
            a = [(x + y) / 2 for x, y in zip(root[i], root[i + 1])]; b = [(x + y) / 2 for x, y in zip(tips[i], tips[i + 1])]; p, e = P(*a), P(*b)
            for g_ in (1, -1): T([lerp(p, e, .25) + nrm * g_ * .036, lerp(p, e, .7) + nrm * g_ * .040, e + nrm * g_ * .030], [.010, .015, .015], k=.006, cut=True, sp=3)
        def row(R, Q, w, o):
            for a, b in zip(R, Q): p, e = P(*a, o * .5), P(*b, o); T([p, lerp(p, e, .6) + nrm * .012, e], [w * .45, w * .5, w * .34], k=.004, sp=3, flat=(unit(np.cross(e - p, nrm)), 1.9))
        for o in (.045, -.050): row([(1170, 668), (1120, 690), (1095, 715), (1080, 745), (1070, 780), (1065, 820), (1062, 860), (1060, 900), (1058, 935), (1056, 965)], [(1345, 648), (1300, 678), (1262, 716), (1236, 756), (1224, 800), (1218, 846), (1218, 892), (1222, 940), (1226, 985), (1216, 1040)], .068, o)
        for o in (.080, -.075): row([(1090, 712), (1068, 735), (1052, 765), (1044, 800), (1042, 840), (1042, 880), (1044, 920), (1046, 955)], [(1205, 690), (1168, 728), (1146, 770), (1138, 815), (1138, 862), (1142, 910), (1150, 955), (1160, 1010)], .060, o)
        row([(1040, 770), (1028, 810), (1024, 850), (1024, 890), (1028, 930)], [(1100, 780), (1088, 825), (1084, 872), (1086, 920), (1094, 968)], .052, .105)
    def surf(c, n, far=.7):
        n = unit(A(n, float)); c = A(c, float); t = np.arange(.02, far, .004); I = np.round((c + n * t[:, None] - G.lo) / G.h).astype(int); v = G.f[tuple(np.clip(I, 0, np.array(G.f.shape) - 1).T)]; q = np.nonzero(v > 0)[0]; return c + n * t[q[0] if len(q) else -1]
    AX = spline(A([(0, -.60, 1.40), (0, -.50, 1.22), (0, -.40, 1.08), (0, -.24, 1.02), (0, .0, .97), (0, .28, .88), (0, .50, .74)], float), 3)[1:]; FL = np.gradient(AX, axis=0); todo = []
    for j, c in enumerate(AX):                                                                                                                                    # feathers cut as lobes with a sunk outline, long on the neck
        f_ = unit(FL[j]); u = unit(np.cross(f_, (1, 0, 0))); m = 11 if j < 7 else 14; e = AX[min(j + (3 if j < 7 else 1), len(AX) - 1)] if j < len(AX) - 1 else c + f_ * .08
        for i in range(m):
            n = lambda q: V(math.cos(2 * PI * (i + .5 * (j % 2) + q) / m), 0, 0) + u * math.sin(2 * PI * (i + .5 * (j % 2) + q) / m)
            if n(0) @ V(0, 0, 1) > .9 and j > 5: continue
            t = [surf(c, n(-.5)), surf(lerp(c, e, .55), n(-.42)), surf(e, n(0)), surf(lerp(c, e, .55), n(.42)), surf(c, n(.5))]
            if max(np.linalg.norm(x - y) for x, y in zip(t, t[1:])) < .22: todo.append((t, unit(n(0))))
    for t, n in todo: T([t[0], t[1], t[2] + n * .004, t[3], t[4]], [.006, .010, .013, .010, .006], k=.006, cut=True, sp=3); T([lerp((t[0] + t[4]) / 2, t[2], .3) + n * .0, (t[1] + t[3]) / 2 - n * .002, t[2] - n * .010], [.016, .022, .018], k=.02, sp=3)
    return G.mesh("eagle", G_(1.0, (.50, .455, .385)), [30000, 5000, 640])
def seated(east):
    """one of the two reclining women beside the inscription (J. Massey Rhind), about 1.3 times life size and nearly in the round; west figure leans to -x with a palm, east figure is mirrored with flowers"""
    s = -1 if east else 1; m = lambda *p: V(p[0] * s, p[1], p[2]); G = Grid((-3.25, -.95, -.06) if not east else (-.02, -.95, -.06), (.02, .05, 2.30) if not east else (3.25, .05, 2.30), .0125); T = G.tube; E = G.ell
    f = unit(m(-.62, -.72, -.38) if not east else m(-.66, -.66, -.42)); up = unit(m(-.42, 0, 1.) - f * (m(-.42, 0, 1.) @ f)); R = np.stack([np.cross(-f, up), -f, up], 1); chin = m(-.84, -.42, 1.53); k = .50
    T([m(-.74, -.32, 1.62), m(-.60, -.30, 1.42), m(-.48, -.28, 1.28)], [.135, .125, .20], k=.10, sp=4); T([m(-.50, -.29, 1.24), m(-.36, -.29, .98), m(-.33, -.29, .70), m(-.36, -.30, .38)], [.245, .235, .235, .30], k=.12, sp=4, flat=((0, 1, 0), 1.10))
    nsh, fsh = m(-.44, -.50, 1.30), m(-.64, -.10, 1.33); T([nsh, m(-.52, -.30, 1.36), fsh], [.135, .13, .12], k=.12, sp=4); E(m(-.60, -.43, 1.03), (.125, .125, .12), k=.05); E(m(-.68, -.20, 1.05), (.12, .12, .12), k=.05); T([m(-.20, -.45, 1.15), m(-.14, -.30, .95), m(-.14, -.30, .75)], [.03, .035, .03], k=.08, cut=True, sp=3)
    if not east: el, wr, fel, fwr = m(-1.02, -.60, 1.02), m(-1.52, -.52, .98), m(-1.18, -.16, 1.10), m(-1.78, -.24, .92)
    else: el, wr, fel, fwr = m(-.98, -.62, .98), m(-1.66, -.56, .62), m(-1.18, -.20, 1.00), m(-1.72, -.28, .74)
    fl.arm(G, nsh, el, wr, .55, inner=m(-.3, -.2, -1)); fl.arm(G, fsh, fel, fwr, .5, inner=m(0, -.3, -1)); hd = m(-1, .05, -.18) if not east else m(-1, .05, -.42); fl.hand(G, wr, hd, m(0, .2, -1), .40, (.30, .35, .40, .45), .02, (.2, .3), side=-1 * s, wrist=.12); fl.hand(G, fwr, m(-1, -.1, -.35), m(0, -.2, -1), .40, (.5, .55, .6, .6), 0, (.2, .3), side=1 * s, wrist=.12)
    kn = m(-1.50, -.45, .96) if not east else m(-1.16, -.48, .74); an = m(-.92, -.55, .12); hp = m(-.42, -.44, .30); fh, fk, fa = m(-.45, -.20, .28), m(-1.62, -.26, .60 if not east else .50), m(-2.72, -.30, .17)
    cl.wrap(G, hp, kn, (.29, .25, .19), .060, 4, (0, -1, .4), (1., .5), 3, .05); cl.wrap(G, kn, an, (.185, .19, .15), .060, 3.4, m(.5, -1, 0), (.5, 1.), 5, .04); cl.wrap(G, fh, fk, (.26, .23, .185), .055, 4, (0, -1, .3), (1, .6), 7, .05); cl.wrap(G, fk, lerp(fk, fa, .90), (.185, .165, .125), .050, 5, (0, -.9, .3), (.6, 1.), 9, .04)
    T([lerp(fk, fa, .75), fa], [.085, .068], k=.03); fl.foot(G, fa, m(-3.05, -.33, .19), .46, side=-1 * s, up=unit(m(-.55, 0, 1))); fl.foot(G, an + m(.02, -.02, -.02), m(-1.28, -.62, .03), .38, side=1 * s)
    for i in range(9):                                                                                                                                             # cloth hanging from the raised knee and lying on the ledge
        t = i / 8; a = lerp(kn, hp, .12 + .55 * t) + V(0, -.10 - .06 * math.sin(3 * t), -.12); e = m(-1.75 + 1.25 * t, -.62 - .08 * math.sin(i * 2.1), .03); mid = lerp(a, e, .55) + V(s * .07 * math.sin(i * 1.7), -.03, -.03); T([a, mid, e], [.030, .050, .060], k=.07, sp=5, flat=(m(1, 0, 0), 1.3)); 
        if i < 8: T([a + m(.07, -.04, -.1), mid + m(.075, -.055, 0), e + m(.08, -.05, .03)], [.012, .024, .020], k=.035, cut=True, sp=4)
    for i in range(6): t = i / 5; T([lerp(kn, fk, .4) + V(0, -.10, -.08 - .05 * i), m(-1.68 - .10 * i, -.46, .34 - .02 * i), m(-1.95 - .14 * i, -.44, .06)], [.030, .038, .045], k=.06, sp=4)
    T([m(-.70, -.46, .74), m(-.48, -.58, .66), m(-.24, -.54, .70), m(-.07, -.36, .80)], [.050, .062, .060, .045], k=.03, sp=5); T([m(-.72, -.46, .64), m(-.46, -.62, .55), m(-.20, -.56, .58), m(-.06, -.40, .66)], [.04, .05, .05, .04], k=.03, sp=5); T([m(-.06, -.42, .72), m(-.05, -.50, .40), m(-.16, -.55, .08), m(-.60, -.62, .05)], [.05, .06, .07, .06], k=.05, sp=5)
    for i in range(4): t = (i + .2) / 3.4; a = lerp(hp, kn, .10 + .75 * t) + V(0, -.02, .20 - .03 * t); e = lerp(hp, kn, .02 + .60 * t) + V(0, -.16, -.24); c = (a + e) / 2 + V(0, -.27 + .06 * t, .04); T([a, c, e], [.020, .045, .025], k=.07, sp=5)
    for i in range(8): t = i / 7; a = lerp(fh, fk, .35 + .6 * t) if i < 4 else lerp(fk, fa, .15 + .17 * (i - 4)); r = .20 - .012 * i; T([a + V(0, -.03, r), a + V(-s * .10, -r * 1.02, .02), a + V(-s * .22, -r * .75, -r * .8)], [.012, .026, .016], k=.03, sp=5)
    G.box(m(-1.45, -.36, -.03), (1.50, .40, .03), .0, .01)
    fl.head(G, R, chin, k, fem=1., eyes=0., neck=False); G.local(R, chin, k)                                                                                    # eyes cast down: closed lids; hair in waves to a knot
    for q in (1, -1):
        T([(q * .185, -.275, .485), (q * .128, -.335, .470), (q * .070, -.315, .480)], [.012, .016, .010], k=.02, sp=3); E((q * .127, -.285, .505), (.064, .050, .044), k=.02)
        for i in range(6): t = i / 5; T([(q * .02, -.32 + .30 * t, .90 + .10 * math.sin(t * 2.4)), (q * (.20 + .04 * t), -.27 + .30 * t, .80), (q * .30, -.10 + .20 * t, .62 - .02 * i), (q * .24, .22, .46 - .03 * i), (q * .05, .42, .42)], [.042, .058, .062, .055, .04], k=.008, sp=5)
    E((0, .06, .72), (.315, .40, .32), k=.05); E((0, .46, .42), (.16, .15, .16), k=.05); T([(-.12, .50, .50), (0, .60, .44), (.12, .50, .36)], .05, k=.02, sp=4); G.world()
    if not east:
        a, e = m(-2.16, -.20, .80), m(-.10, -.06, 1.98); T([a, lerp(a, e, .5) + V(0, -.02, .03), e], [.028, .024, .012], k=.01, sp=4); d = unit(e - a); n = V(-d[2], 0, d[0])
        for i in range(17):
            for q in (1, -1): p = lerp(a, e, .28 + .042 * i); T([p, p + (d * .8 + n * q * .42) * .20 + V(0, -.03, 0), p + (d + n * q * .32) * .33], [.014, .020, .006], k=.006, sp=3, flat=(n, 1.5))
    else:
        rs = np.random.RandomState(5)
        for i in range(30): t = rs.uniform(); c = m(-1.02 - .62 * t, -.26 - .16 * rs.uniform(), 1.30 - .40 * t + rs.uniform(-.13, .10)); r = rs.uniform(.045, .085); E(c, (r, r, r * .8), k=.015); E(c + V(0, -r * .7, 0), r * .42, k=.01, cut=True); E(c + V(0, -r * .55, 0), r * .25, k=.006)
        T([m(-1.05, -.2, 1.1), m(-1.5, -.24, .75), m(-1.9, -.3, .40)], [.20, .14, .05], k=.05, sp=4)
        for i in range(9): a = m(-.28, -.10, 1.62); d = unit(m(math.cos(.2 + i * .16) * 1., 0, math.sin(.2 + i * .16))); T([a, a + d * .2, a + d * .34 + V(0, .02, -.02)], [.014, .020, .006], k=.006, sp=3)
    return G.mesh("fig", G_(1.03), [9000, 2200, 420])
def trophy():
    """corner block: eagle with raised wings before a shell of rays, the shield of the union, two bundles of rods; origin at the foot, 1.65 wide, 1.95 high"""
    G = Grid((-.92, -.34, -.03), (.92, .03, 2.02), .0105); T = G.tube; E = G.ell; Y = (0, 1, 0)
    for s in (1, -1):
        for i in range(7): a = PI * (i + .5) / 7; x = s * .66 + .125 * math.cos(a); y = -.115 * math.sin(a) - .02; T([(x, y, .20), (x, y, 1.90 + .03 * (i % 2))], .032, k=.006)
        for z, r in ((.50, .175), (.56, .165), (1.50, .165), (1.62, .175), (1.72, .165)): T([(s * .66 + r * math.cos(PI * t), -r * math.sin(PI * t) * .95, z) for t in np.linspace(0, 1, 9)], .026, k=.008)
        for q in (1, -1): T([(s * .66 + .160 * math.cos(PI * t), -.16 * math.sin(PI * t), lerp(1.32, 1.48, t if q > 0 else 1 - t)) for t in np.linspace(0, 1, 7)], .016, k=.008); T([(s * .66 + .160 * math.cos(PI * t), -.16 * math.sin(PI * t), lerp(.60, .76, t if q > 0 else 1 - t)) for t in np.linspace(0, 1, 7)], .016, k=.008)
        E((s * .66, -.05, .20), (.15, .12, .17), k=.02)
        for i in range(9): t = i / 8; b0 = V(s * .16, -.10, 1.02); w0 = V(s * (.22 + .10 * t), -.17, lerp(1.55, 1.18, t)); e = V(s * lerp(.23, .47, math.sin(t * 1.5)), -.13, lerp(1.66, .98, t ** 1.2)); T([b0, lerp(b0, e, .55) + V(s * .03, -.05, .02), e], [.030, .040, .022], k=.008, sp=4, flat=(unit(V(-(e - b0)[2], 0, (e - b0)[0])), 1.5))
        T([(s * .10, -.13, 1.08), (s * .26, -.21, 1.20), (s * .36, -.21, 1.42), (s * .26, -.17, 1.60)], [.05, .055, .045, .02], k=.02, sp=5)
        T([(s * .07, -.13, .92), (s * .10, -.19, .82), (s * .15, -.19, .72)], [.075, .060, .025], k=.02, sp=3); T([(s * .15, -.19, .72), (s * .30, -.18, .80)], [.02, .012], k=.01)
        for i in range(4): E((s * (.50 + .02 * (i % 2)), -.06, .50 + .20 * i), (.055, .05, .075), k=.02)
        for i in range(3): T([(s * .30, -.12, .70 + .03 * i), (s * (.42 + .02 * i), -.12, .76 + .06 * i)], [.018, .008], k=.01)
    for i in range(11): a = math.radians(-10 + 200 * i / 10); d = V(math.cos(a), 0, math.sin(a)); c = V(0, -.03, 1.45); T([c + d * .12, c + d * .30 + V(0, -.045, 0), c + d * .46 + V(0, -.02, 0)], [.03, .048, .042], k=.01, sp=3)
    E((0, -.13, 1.06), (.12, .11, .20), k=.03); T([(0, -.15, 1.20), (.0, -.18, 1.36), (.02, -.20, 1.42)], [.075, .055, .055], k=.03, sp=3); T([(.02, -.23, 1.43), (.08, -.27, 1.42), (.10, -.26, 1.38)], [.030, .020, .008], k=.01, sp=3)
    def shield(P):
        x, y, z = P; t = np.clip((z - .02) / 1.12, 0, 1); w = np.interp(t, [0, .03, .10, .22, .45, 1.], [.0, .05, .17, .27, .33, .43]); d = np.maximum(np.maximum(np.abs(x) - w, (.02 - z)), z - 1.12); return np.maximum(d * .8, np.abs(y + .035 + .05 * (1 - (x / .45) ** 2)) - .035)
    G.apply((-.5, -.16, 0), (.5, .02, 1.2), .008, shield)
    for x in np.linspace(-.24, .24, 7): G.box((x, -.13, .30), (.012, .02, .22), 0, .004, cut=True)
    T([(-.33, -.09, .60), (0, -.135, .60), (.33, -.09, .60)], .020, k=.006, sp=3); T([(-.34, -.09, .78), (0, -.135, .78), (.34, -.09, .78)], .020, k=.006, sp=3)
    for j in range(2):
        for i in range(8): x = -.26 + .52 * i / 7; E((x, -.115 - .02 * (1 - (x / .3) ** 2), .66 + .065 * j), .021, k=.004)
    return G.mesh("trophy", G_(1.0), [6500, 1700, 340])
def L3(f): return [f(l) for l in range(3)]
M = {"doric": lambda: (L3(doric), (22, 70, 1e9), dict(ao=.8, collide=True)), "ionic": lambda: (L3(ionic), (48, 130, 1e9), dict(ao=.5)), "triglyph": lambda: (L3(triglyph), (26, 80, 1e9), dict(ao=.3)), "wreath": lambda: (L3(wreath), (26, 80, 1e9), dict(ao=.2)), "bracket": lambda: (L3(bracket), (45, 120, 1e9), dict(ao=.4)),
     "lion": lambda: (lions(), (26, 70, 400), dict(ao=.15)), "palmette": lambda: (L3(palmette), (50, 120, 1e9), dict(ao=.2)), "fasces": lambda: (L3(fasces), (55, 130, 1e9), dict(ao=.4)), "grille": lambda: (L3(grille), (60, 150, 1e9), dict(ao=.3)), "window": lambda: (L3(window), (60, 160, 1e9), dict(ao=0)),
     "eagle_w": lambda: ([[o] for o in eagle(1)], (9, 32, 1e9), dict(ao=.5, collide=True)), "figure_w": lambda: ([[o] for o in seated(False)], (30, 80, 1e9), dict(ao=.4)), "figure_e": lambda: ([[o] for o in seated(True)], (30, 80, 1e9), dict(ao=.4)), "trophy": lambda: ([[o] for o in trophy()], (28, 75, 1e9), dict(ao=.3)),
     "door": lambda: (L3(door), (18, 60, 1e9), dict(ao=.4)), "peace": lambda: ([peace(0), peace(1)], (40, 260), dict(ao=.1)), "flagbase": lambda: (L3(flagbase), (25, 80, 1e9), dict(ao=.8, collide=True))}
if __name__ == "__main__":
    want, shot = args()
    for n, f in M.items():
        if want and n not in want: continue
        reset(); lods, dist, kw = f(); ship("grant_" + n, lods, dist=dist, **kw)
        if shot:
            for o in bpy.context.scene.objects: o.hide_render = True
            o = lods[0] if not isinstance(lods[0], list) else lods[0][0]; o.hide_render = False; cam = dict(eagle_w=((7.0, -1.6, .3), (0, .1, 1.05)), figure_w=((-1.5, -7, -1.2), (-1.5, 0, 1)), figure_e=((1.5, -7, -1.2), (1.5, 0, 1)), trophy=((0, -6, -.8), (0, 0, 1))).get(n, (None, None)); preview(f"{shot}/{n}.png", [o], cam=cam[0], look=cam[1], lens=50 if cam[0] is None else 85, res=(900, 900), samples=16)
