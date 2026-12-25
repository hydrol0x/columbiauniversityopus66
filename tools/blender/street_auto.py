"""Cars as they are pressed: a flank is not one bulging curve but taut sheets that meet in creases of a few millimetres radius.
The flank is put together from a hollow door skin, a shoulder above the crease, a sill that tucks under and the plane of the side windows; bonnet, nose and tail carry
steps and recesses with bevelled edges.  Edge loops are laid along every crease before the panels are cut (street_body.Shell), so reflections break exactly there."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import street_lib as L
from street_lib import *
from street_body import Shell, smax, smin, step, curve, sdpoly
import street_cars as C
from street_cars import Car, plate, shade, CP, CG, RB, PL, GLS, TRM, AL, LENS

class Skin(Shell):
    hn = .004
    def loops(s, g, w, where=None):
        """edge loops on both sides of a crease g = 0 and along it"""
        for o in (0, w, -w): s.cut(lambda P: g(P) + o, None, tuple(s.names), where, snap=.28)
        return s
    def adapt(s, ang, minlen, it=4, where=None, maxlen=9.):
        for _ in range(it):
            M = s.mask(where, tuple(s.names)); F = s.F[M]; e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); N = s.normal(s.V, .004); l = np.linalg.norm(s.V[e[:, 0]] - s.V[e[:, 1]], axis=1); a = np.degrees(np.arccos(np.clip((N[e[:, 0]] * N[e[:, 1]]).sum(1), -1, 1)))
            q = ((a > ang) & (l > minlen)) | (l > maxlen); e = e[q]
            if not len(e): break
            lk = s.lock[e[:, 0]] & s.lock[e[:, 1]]; P = s.project((s.V[e[:, 0]] + s.V[e[:, 1]]) / 2); n0 = len(s.V); s.V = np.concatenate([s.V, P]); s.lock = np.concatenate([s.lock, lk]); s._split({(x, y): n0 + i for i, (x, y) in enumerate(e.tolist())}, np.ones(len(s.F), bool))
        return s

def tyre(b, R, w, rr):
    n = (40, 20, 8)[L.Q]; h = w / 2
    o = [(R, 0), (R - .0005, .45 * h), (R - .003, .70 * h), (R - .010, .86 * h), (R - .022, .955 * h), (R - .040, .995 * h), (R - .058, 1.0 * h), (rr + .030, .985 * h), (rr + .016, .94 * h), (rr + .008, .885 * h), (rr - .004, .86 * h)]
    if L.Q == 1: o = [o[i] for i in (0, 2, 4, 6, 8, 10)]
    if L.Q == 2: o = [o[i] for i in (2, 6, 10)]
    p = [(r, z) for r, z in o[::-1]] ; p = [(r, -z) for r, z in p] + [(r, z) for r, z in o[1:]]; b.lathe(p, n, RB, exact=True, tol=0)

ALLOY = ("SASH", (208, 210, 214)); POCKET = ("SASH", (58, 59, 62))
def bar(b, P, t, m, side=None):
    """spoke along stations (radius, sideways, half width, height): flat face, chamfers, flanks that go back into the dark"""
    v, f, g = [], [], []; k = 6
    for r, y, w, z in P: c = min(.004, w * .3); v += [(r, y - w * 1.12, z - t), (r, y - w, z - c), (r, y - w + c, z), (r, y + w - c, z), (r, y + w, z - c), (r, y + w * 1.12, z - t)]
    for i in range(len(P) - 1):
        for j in range(k - 1): (f if 0 < j < 4 else g).append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1))
    b.add(v, f, m); b.add(v, g, side or m)
def wheel(b, R, w, rr, style, rim=ALLOY):
    """outer face toward local +z, centred on the tyre"""
    h = w / 2; n = (40, 20, 8)[L.Q]; q0 = L.Q == 0; tyre(b, R, w, rr)
    if L.Q == 2: b.lathe([(rr, h * .86), (0, h * .55)], n, ("SASH", (120, 122, 126)), exact=True, tol=0); return
    b.lathe(([(rr + .007, h * .885), (rr + .005, h * .915), (rr - .003, h * .905), (rr - .007, h * .84), (rr - .014, h * .70), (rr - .024, h * .55), (rr - .026, -h * .7)] if q0 else [(rr, h * .87), (rr - .012, h * .8), (rr - .026, -h * .5)]), n, rim, exact=True, tol=0)
    b.lathe([(rr - .024, -h * .45), (0, -h * .42)], n, "DARK", exact=True, tol=0)
    zf = h * .74; e = rr - .009
    if q0:      # brake disc, its hat and the caliper
        b.lathe([(.148, -h * .16), (.148, h * .02), (.088, h * .02), (.084, h * .16), (0, h * .16)], 32, ("SASH", (128, 129, 131)), exact=True, tol=0)
        with b.at(0, 0, 0, rz=200): b.add(*(lambda A: ([(r * cos(a), r * sin(a), z) for a in A for r, z in ((.105, h * .20), (.158, h * .20), (.158, -h * .2))], [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j)[::-1] for i in range(len(A) - 1) for j in (0, 1)] + [(0, 1, 2), (len(A) * 3 - 3, len(A) * 3 - 1, len(A) * 3 - 2)]))([-.42 + .14 * i for i in range(7)]), ("SASH", (70, 71, 73)))
    st = lambda P: P if q0 else [P[0], P[-1]]
    if style == 0:        # five double spokes, a leaning pair each
        for i in range(5):
            with b.at(rz=72 * i):
                for sg in (1, -1): bar(b, st([(.040, sg * .016, .014, zf - .026), (.075, sg * .019, .0095, zf - .018), (.13, sg * .027, .0095, zf - .008), (.185, sg * .037, .0105, zf - .002), (e, sg * .046, .014, zf + .003)]), .034, rim, POCKET)
    elif style == 1:      # ten slim ones
        for i in range(10):
            with b.at(rz=36 * i): bar(b, st([(.040, 0, .013, zf - .024), (.08, 0, .0085, zf - .014), (.15, 0, .0085, zf - .004), (e, 0, .0125, zf + .003)]), .032, rim, POCKET)
    elif style == 2:      # five broad blades that turn, a dark facet along one side
        for i in range(5):
            with b.at(rz=72 * i): bar(b, st([(.040, 0, .024, zf - .026), (.08, .002, .020, zf - .018), (.13, .010, .021, zf - .009), (.18, .024, .026, zf - .002), (e, .040, .036, zf + .003)]), .034, rim, POCKET); q0 and bar(b, [(.085, -.012, .004, zf - .0155), (.13, -.006, .006, zf - .007), (.18, .006, .009, zf + .0004), (e - .004, .016, .012, zf + .0045)], .002, TRM)
    elif style == 3:      # Y spokes
        for i in range(5):
            with b.at(rz=72 * i): bar(b, st([(.040, 0, .022, zf - .026), (.075, 0, .015, zf - .018), (.105, 0, .015, zf - .012)]), .034, rim, POCKET); [bar(b, st([(.095, sg * .003, .011, zf - .014), (.14, sg * .020, .0095, zf - .007), (.185, sg * .042, .010, zf - .002), (e, sg * .060, .013, zf + .003)]), .034, rim, POCKET) for sg in (1, -1)]
    else:                 # moulded cover: a dished disc with slots
        b.lathe([(rr + .002, h * .90), (rr * .95, zf + .012), (rr * .80, zf + .008), (rr * .55, zf + .002), (rr * .30, zf + .004), (0, zf + .006)], n, rim, exact=True, tol=0)
        for i in range(7 if q0 else 0):
            with b.at(rz=360 / 7 * i): b.add([(rr * .50, -.010, zf + .0045), (rr * .70, -.030, zf + .0075), (rr * .88, -.040, zf + .0125), (rr * .90, .030, zf + .0125), (rr * .70, .012, zf + .0075), (rr * .50, .006, zf + .0045)], [(0, 1, 2, 3, 4, 5)], "DARK")
    if style != 4:
        b.lathe([(.060, zf - .055), (.058, zf - .026), (.052, zf - .021), (.034, zf - .020), (.031, zf - .012), (.027, zf - .010), (0, zf - .009)], 20 if q0 else 8, rim, exact=True, tol=0)
        if q0:
            for i in range(5):
                a = 2 * pi * (i + .5) / 5
                with b.at(.0455 * cos(a), .0455 * sin(a), 0): b.lathe([(.0085, zf - .0225), (.0085, zf - .015), (0, zf - .014)], 6, ("SASH", (60, 61, 63)), exact=True, tol=0)

class Auto(Car):
    """flank(s): plan of the crease; zc, zl: height of the shoulder crease and of the lower one; relief: (outline seen from the front or behind, depth, bevel, +1 front / -1 rear)"""
    hol = .020; lowin = .004; s1 = .24; s2 = 2.6; tum = .47; tumc = .10; lip = .007; domeh = .007; relief = (); creasek = .010; lowk = .010; valance = None; belto = .012; tuck = .34; mull = None
    def build_field(s):
        Car.build_field(s); s.PW, s.ZC, s.ZL, s.BL, s.DX = (curve(p, sm) for p, sm in ((s.flank, .10), (s.shoulder, .12), (s.lower, .10), (s.beltline, .10), (s.dome, .10)))
    def ht(s, S, X):
        a = np.abs(X); d = s.DX(S) - a; return s.HT(S + s.hbow * X * X) - s.hcrown * X * X - s.domeh * (1 - step(d, -.022, .022)) * step(S, .7, 1.1)
    def half(s, S, Z):
        W = s.PW(S); zc = s.ZC(S); zl = s.ZL(S); zb = s.BL(np.clip(S, -s.L2 + .3, 1.15)) - s.belto; t = Z - zc; u = -t / np.maximum(zc - zl, .1)
        r = np.minimum(*(np.hypot(S - w, Z - s.R) for w in (s.wf, s.wr))); m = step(r, s.arch + .03, s.arch + .30)      # round the arches the skin stands out over the tyre
        low = W - s.lowin * u - m * s.hol * 4 * np.where(u > 0, u * (1.18 - u) * np.exp(-.35 * u), u * .8)
        sh = lambda t: W - s.s1 * t - s.s2 * np.maximum(t, 0) ** 2
        x = smin(low, sh(t), s.creasek); x = smin(x, W - s.lowin - m * s.hol * .5 - s.tuck * (zl - Z) - .8 * np.maximum(zl - Z, 0) ** 2, s.lowk)      # sill
        g = sh(zb - zc) - s.tum * (Z - zb) - s.tumc * np.maximum(Z - zb, 0) ** 2 - s.taper_r * step(-S, .7, 2.0) * step(Z, zb, zb + .4) - s.taper_f * step(S, .3, 1.2) * step(Z, zb, zb + .3)
        x = np.where(Z > zc, smax(x, np.minimum(g, W + .2), .004), x)
        x = x + s.lip * (1 - step(r, s.arch + .026, s.arch + .034)) * (Z < zc + .02)
        for z1, t1, a1, up, dn, s0, s1 in s.lines: d = Z - z1 - t1 * S; x = x + a1 * smin(step(d, -dn, 0.), 1 - step(d, 0., up), .02) * step(S, s0, s0 + .35) * (1 - step(S, s1 - .35, s1))
        return x
    def fr_(s, X, Z):
        f = s.FR(Z) - s.fsweep * (X / s.W2) ** s.fpow
        for p, d, b, sg, *g in s.relief:
            if sg > 0: f = f - d * (1 - step(sdpoly(X, Z, p, g[0] if g else .010), -b, 0.))
        return f
    def rr_(s, X, Z):
        f = s.RR(Z) - s.rsweep * (X / s.W2) ** s.rpow
        for p, d, b, sg, *g in s.relief:
            if sg < 0: f = f - d * (1 - step(sdpoly(X, Z, p, g[0] if g else .010), -b, 0.))
        return f
    def field(s, P):
        S, X, Z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; T = s.top(S, X); sl = (s.top(S + .01, X) - s.top(S - .01, X)) / .02; a = (Z - T) / np.sqrt(1 + sl * sl); b = (X - s.half(S, Z)) / np.where(Z > s.belt, 1.1, 1.)
        k = s.kh + (s.kg - s.kh) * step(Z, s.belt, s.belt + .2); f = smax(a, b, k); f = smax(f, (S - s.fr_(X, Z)) * .92, s.kf); f = smax(f, (-S - s.rr_(X, Z)) * .92, s.kr); return smax(f, s.ZB(S) - Z, .05)
    def creased(s, V, C):
        out = []
        for s.mode in (1, 2): out.append(s.sh.normal(V, .004))
        s.mode = 0; out.append(s.sh.normal(V, .004)); d = s.gt(C[:, 0], C[:, 1]) - s.ht(C[:, 0], C[:, 1]); return out, np.where((np.abs(s.sh.normal(C)[:, 1]) > .62) | (np.abs(d) > .10), 2, (d > 0).astype(int))
    def cuts(s, sh):
        if L.Q == 0:
            S = lambda P: P[:, 0]; X = lambda P: np.abs(P[:, 1]); Z = lambda P: P[:, 2]; sd = lambda c, n: n[:, 1] > .35; near = lambda w: (lambda c, n: (n[:, 1] > .3) & (np.hypot(c[:, 0] - w, c[:, 2] - s.R) < s.arch + .13))
            for w in (s.wf, s.wr): sh.adapt(9, .02, 3, near(w), .06)
            sh.loops(lambda P: Z(P) - s.ZC(S(P)), .006, lambda c, n: sd(c, n) & (np.abs(c[:, 2] - s.ZC(c[:, 0])) < .1))
            sh.loops(lambda P: Z(P) - s.ZL(S(P)), .006, lambda c, n: sd(c, n) & (np.abs(c[:, 2] - s.ZL(c[:, 0])) < .1) & (c[:, 0] < s.wf - s.arch - .02) & (c[:, 0] > s.wr + s.arch + .02))
            for w in (s.wf, s.wr): sh.loops(lambda P: np.hypot(S(P) - w, Z(P) - s.R) - s.arch - .030, .005, near(w))
            sh.loops(lambda P: X(P) - s.DX(S(P)), .022, lambda c, n: (n[:, 2] > .6) & (c[:, 0] > .9) & (np.abs(c[:, 1] - s.DX(c[:, 0])) < .12))
            for p, d, b, sg, *g in s.relief:
                g = g[0] if g else .010; wh = lambda c, n: (n[:, 0] * sg > .15) & (np.abs(sdpoly(c[:, 1], c[:, 2], p, .01)) < .11); sh.adapt(12, .02, 3, wh, .05); sh.cut(lambda P: sdpoly(X(P), Z(P), p, g), None, tuple(sh.names), wh); sh.cut(lambda P: sdpoly(X(P), Z(P), p, g) + b, None, tuple(sh.names), wh)
            sh.adapt(7, .014, 4)
        if s.valance and L.Q == 0: sh.cut(lambda P: sdpoly(np.abs(P[:, 1]), P[:, 2], s.valance, .012), "vent", ("body",), where=lambda c, n: (n[:, 0] < -.15) & (c[:, 0] < s.wr))
        Car.cuts(s, sh)
        if L.Q == 0: s.islands(sh)
        return sh
    def islands(s, sh, small=.0045):
        """scraps of paint cut off between two lines join the part round them"""
        F, lab = sh.F, sh.lab; par = np.arange(len(F)); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); o = np.lexsort((E[:, 1], E[:, 0])); E = E[o]; f = np.tile(np.arange(len(F)), 3)[o]; m = (E[1:] == E[:-1]).all(1); a, b = f[:-1][m], f[1:][m]
        same = lab[a] == lab[b]
        while True:
            q = np.minimum(par[a[same]], par[b[same]]); old = par.copy(); np.minimum.at(par, a[same], q); np.minimum.at(par, b[same], q); par = par[par]
            if (old == par).all(): break
        T = sh.V[F]; ar = np.bincount(par, .5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1), len(F)); names = list(sh.names); big = [i for i, n in enumerate(names) if n in ("body", "clad", "sill") or n in s.SEAMS]; n = 0
        for c in np.unique(par):
            i = par == c
            if ar[c] < small and lab[c] in big: e = ~same & (i[a] ^ i[b]); w = np.where(i[a[e]], lab[b[e]], lab[a[e]]); w = w[np.isin(w, big)]; lab[i] = np.bincount(w).argmax() if len(w) else lab[c]; n += len(w) > 0
        print("  islands", n)
    MATS = dict(Car.MATS, trim=TRM)
    def shell(s):
        q = L.Q
        if s.raw is None: L.Q = 0; sh = s.sh = Skin(s.field); sh.cage(*s.grid, s.top, (s.L2 + .15, s.W2 + .2), (s.L2 - .62, .40), ztc=s.ztc); s.cuts(sh); s.raw = sh; L.Q = q; print("  raw", len(sh.F))
        r = s.raw; sh = s.sh = Skin(r.f); sh.V, sh.F, sh.lab, sh.names, sh.lock = r.V.copy(), r.F.copy(), r.lab.copy(), list(r.names), r.lock.copy()
        if q: sh.merge("body", s.SEAMS); sh.merge("tail", ("tail2", "rev")); sh.merge("head", ("drl",) if q == 2 else ()); sh.merge("glass", ("glass2", "glass3") + (("trim", "post") if q == 2 else ())); sh.merge("body", ("clad",)) if q == 2 else None; sh.merge("wglass", ("wtrim", "cowl") if q == 2 else ()); sh.merge("rglass", ("rtrim",) if q == 2 else ()); sh.merge("body", ("prec",) + (("vent",) if q == 2 and s.novent else ()))
        n0 = len(sh.F); ST = (dict(tol=.0008, ang=2.8, seam=.0006, passes=7, thin=.0008, slim=.006), dict(tol=.004, ang=9, seam=.004, passes=8, thin=.001, slim=.004), dict(tol=.006, ang=12, seam=.006, passes=8, thin=.001, slim=.002), dict(tol=.03, ang=35, seam=.03, longest=1.2, passes=8, thin=.0006, slim=.0006), dict(tol=.05, ang=50, seam=.04, longest=1.9, passes=12, thin=.0006, slim=.0006))
        for k in ((0,), (0, 1, 2), (0, 1, 2, 3, 4))[q]: sh.hn = (.004, .006, .008, .012, .012)[k]; sh.simplify(**ST[k])
        print("  simplified", n0, len(sh.F))
        g = [("trim", "post")] + ([] if q == 0 else [("trim", "glass"), ("rtrim", "rglass")]) + [("wtrim", "wglass", "cowl"), ("head", "drl"), ("tail", "tail2", "rev"), ("sill", "clad")] + s.flush; g = [("trim", "post", "glass", "glass2", "glass3")] + g[1:] if q else g
        return sh.object(s.MATS, gap=.0021, depth=.014, flush=g, holes=("hole",), recess=dict(s.recess, glass=.005, glass2=.005, glass3=.005, rglass=.003, **(dict(clad=-.006, sill=-.006) if s.cladding else {})) if q == 0 else {}, grooves=q == 0, well=dict(at=(s.wf, s.wr), x=s.wellx, z=s.R, lip=.03) if q < 2 else None, lip=PL if s.cladding else None, paint=s.paint, creased=s.creased)
    def along(s, b, line, rad, m, front=True, out=.004, close=False, n=6, flat=None):
        """a bar that follows the nose (or the tail) along an outline (x, z) on one side, mirrored over"""
        P = np.array(line, float); a = s.sh.surf(1. if front else -1., P[:, 0], P[:, 1], "s+" if front else "s-"); p = [(c[1], -(c[0] + (out if front else -out)), c[2]) for c in a]
        if P[0, 0] < .01: b.tube([(-x, y, z) for x, y, z in p[::-1]] + p[1:], rad, n, m, tol=0, flat=flat)
        else: [b.tube([(sg * x, y, z) for x, y, z in p], rad, n, m, closed=close, tol=0, flat=flat) for sg in (1, -1)]
    def parts(s):
        b = B(38); q = L.Q; sf = s.sh.surf; shade(b, -s.L2, s.L2, s.W2)
        for w in (s.wf, s.wr):
            for sg in (1, -1):
                with b.at(sg * (s.track / 2), -w, s.R, ry=90 * sg):
                    with b.at(rz=17 if w > 0 else 40, sc=(1, 1, 1)): wheel(b, s.R, s.tw, s.rim, s.wstyle, s.rimc)
        plate(b, 0, -(sf(1., 0, s.pfz, "s+")[0, 0] + .014), s.pfz, True, s.reg, white=s.regw); plate(b, 0, -(sf(-1., 0, s.prz, "s-")[0, 0] - .009), s.prz, False, s.reg, white=s.regw)
        c = sf(s.mir[0], 0, s.mir[1], "x")[0]
        if q == 2:
            for sg in (1, -1):
                for w in (s.wf, s.wr): b.add([(sg * s.wellx, -w - s.arch, .16), (sg * s.wellx, -w + s.arch, .16), (sg * s.wellx, -w + s.arch, s.R + s.arch), (sg * s.wellx, -w - s.arch, s.R + s.arch)], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], "DARK")
                b.box((sg * (c[1] + .03), -s.mir[0] - .06, s.mir[1] - .02), (sg * (c[1] + .22 * min(s.mirs, 1.3)), -s.mir[0] + .04, s.mir[1] + .12 * s.mirs), s.mirm or s.paint)
        else:
            for sg in (1, -1): s.mirror(b, sg, c)
            s.nose(b)
        if q == 0:
            # door pulls: a bar on two feet over a hollow in the skin
            for S0, Z0 in s.handles:
                for sg in (1, -1):
                    c = sf([S0 - .11, S0 - .06, S0, S0 + .06, S0 + .11], 0, [Z0 + .003, Z0 + .002, Z0, Z0 - .002, Z0 - .003], "x"); x = c[2][1]; n = 10; v = []; st = [(-.106, .30, .004), (-.100, .72, .016), (-.085, 1., .027), (-.03, 1.05, .032), (.03, 1.05, .032), (.085, 1., .029), (.100, .72, .018), (.106, .30, .006)]
                    for u, k, o in st: xb = float(np.interp(u, (-.11, -.06, 0, .06, .11), c[:, 1])); v += [(sg * (xb + o + .008 * k * cos(2 * pi * j / n)), -(S0 + u), Z0 - .03 * u + .0135 * k * sin(2 * pi * j / n)) for j in range(n)]
                    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::sg] for i in range(len(st) - 1) for j in range(n)]; b.add(v, f, s.pull or s.paint); A = [2 * pi * i / 16 for i in range(16)]; k = sf([S0 + .012 + .062 * cos(a) for a in A], 0, [Z0 + .021 * sin(a) for a in A], "x"); b.add([(sg * (p[1] + .0015), -p[0], p[2]) for p in k], [tuple(range(16))[::-sg]], ("SASH", (26, 26, 28)))
            # wipers: arm and blade
            for x0 in (.56, -.06):
                xs = np.linspace(x0, x0 - .58, 7); p = [sf(s.wip - .20 * x * x - .035 * i / 6, abs(x), .7, "z")[0] for i, x in enumerate(xs)]; b.tube([(x, -c[0], c[2] + .010) for x, c in zip(xs, p)], 0, 4, RB, tol=0, flat=(.007, .016)); a = p[3]; h = sf(s.wip + .045, abs(x0 - .02), .7, "z")[0]; b.tube([(x0 - .02, -h[0], h[2] + .012), (x0 - .12, -(h[0] + a[0]) / 2 - .012, (h[2] + a[2]) / 2 + .026), (xs[3], -a[0], a[2] + .021)], 0, 4, TRM, tol=0, flat=(.014, .008))
            if s.fin is not None:
                c = sf(s.fin, 0, .8, "z")[0]; v = []; st = [(-.085, .004, .0), (-.05, .016, .016), (0, .021, .036), (.04, .021, .054), (.066, .016, .058), (.074, .010, .034), (.078, .004, .0)]
                for u, w, h in st: v += [(-w, -s.fin + u, c[2] - .004), (-w * .55, -s.fin + u, c[2] + h * .6), (0, -s.fin + u, c[2] + h), (w * .55, -s.fin + u, c[2] + h * .6), (w, -s.fin + u, c[2] - .004)]
                b.add(v, [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(len(st) - 1) for j in range(4)], s.paint)
            s.badge(b, 1, s.emblem[0]); s.badge(b, -1, s.emblem[1])
            if s.ditch:       # the strips that hide the welds of the roof
                for sg in (1, -1): p = sf(np.linspace(s.ditch[0], s.ditch[1], 9), s.ditch[2], .9, "z"); b.tube([(sg * c[1], -c[0], c[2] + .0005) for c in p], 0, 4, TRM, tol=0, flat=(.013, .004))
            if s.hatch:       # wiper of the rear window
                xs = np.linspace(-.02, .34, 5); p = sf(-1., xs, s.rwz + .055, "s-"); b.tube([(x, -c[0] + .012, c[2]) for x, c in zip(xs, p)], 0, 4, RB, tol=0, flat=(.016, .012)); y = -p[0][0]
                with b.at(0, y - .01, s.rwz + .045, rx=-90): b.lathe([(.026, 0), (.024, .022), (0, .026)], 12, TRM, exact=True, tol=0)
        if s.extra: s.extra(s, b)
        return b
    emblem = (.76, .93); ditch = None
    def badge(s, b, sg, z, rx=.052, rz=.036):
        '''a plain bright oval on the middle line, no maker's sign'''
        n = 20; A = [2 * pi * i / n for i in range(n)]; f = lambda k, o: [(rx * k * cos(a), -(c[0] + sg * o), c[2]) for a, c in zip(A, s.sh.surf(float(sg), [rx * k * abs(cos(a)) for a in A], [z + rz * k * sin(a) for a in A], "s+" if sg > 0 else "s-"))]
        v = f(1., -.001) + f(.96, .004) + f(.80, .005) + f(.74, .002); q = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j)[::sg] for k in range(3) for j in range(n)]; b.add(v, q, "CHROME"); b.add(v[3 * n:], [tuple(range(n))[::sg]], ("SASH", (22, 24, 30)))
    def mirror(s, b, sg, c):
        """housing: rounded shell that closes toward the front, glass set back in it, on a foot at the door"""
        q = L.Q; y = -s.mir[0]; z = s.mir[1]; n = 28 if q == 0 else 10; m = 9 if q == 0 else 3
        with b.at(sg * (c[1] + .150), y, z + .058 * s.mirs, sc=(sg * s.mirs, s.mirs, s.mirs)):
            v = []; e = .72
            for i in range(m + 1):
                u = i / m; k = (1 - (1 - u) ** 2.4) ** .5 if i else 0
                for j in range(n): a = 2 * pi * j / n; ca, sa = cos(a), sin(a); X = .108 * k * math.copysign(abs(ca) ** e, ca); v.append((X + .010 * (1 - k), -.095 + .155 * u + .10 * (X - .06) * u * .9, .066 * k * math.copysign(abs(sa) ** e, sa) * (1 - .9 * X) + .10 * X * .3))
            f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m) for j in range(n)]; lo = [g for g in f if v[g[0]][2] + v[g[2]][2] < -.062]; b.add(v, [g for g in f if g not in lo], s.mirm or s.paint); b.add(v, lo, TRM)
            r = v[m * n:]; i1 = [(p[0] * .95, p[1] - .001, p[2] * .93) for p in r]; i2 = [(p[0] * .92, p[1] - .012, p[2] * .89) for p in r]; b.add(r + i1 + i2, [(k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n) for k in (0, 1) for j in range(n)], TRM); b.add(i2, [tuple(range(n))], CG)
        with b.at(sg * (c[1] + .150), y, z + .058 * s.mirs, sc=(sg * s.mirs, s.mirs, s.mirs)): b.add([(-.175, -.045, -.100), (-.175, .045, -.100), (-.175, .040, -.055), (-.175, -.045, -.055), (-.045, -.030, -.066), (-.045, .030, -.066), (-.045, .026, -.035), (-.045, -.035, -.035)], [(1, 5, 4, 0), (2, 6, 5, 1), (3, 7, 6, 2), (0, 4, 7, 3)], TRM)
    def nose(s, b):
        """grille: slats that follow the nose, set back in the opening; uprights between them; a bright or black surround"""
        q = L.Q
        for z, x1, h, m in s.bars if q == 0 else s.bars[::2]: xs = np.linspace(0, x1, 7 if q == 0 else 4); s.along(b, [(x, z) for x in xs], 0, m, out=-.020, flat=(.022, h))
        if q == 0:
            for x, z0, z1 in s.rungs: s.along(b, [(x, z0), (x, z1)], 0, TRM, out=-.028, flat=(.006, .012))
            for line, w, m in s.frames: s.along(b, line, 0, m, out=.001, flat=(.010, w))
    rungs = (); frames = ()

def rows(z0, z1, n, x, h=.008, m=TRM): return [(z0 + (z1 - z0) * i / (n - 1), x if not callable(x) else x(z0 + (z1 - z0) * i / (n - 1)), h, m) for i in range(n)]
def cage(l, zs, xs=(0, .12, .24, .36, .48, .6, .72, .84, 1.1), n=90): return ([float(v) for v in np.linspace(-l - .16, l + .16, n)], list(xs), [0] + [(lambda s, v=v: v) for v in zs] + [.06, .14, .24, .36, .5, .66, .82, 1.0])
SEDAN = dict(C.SEDAN, lines=[], haunch=[], hoodf=2.33, R=.335, arch=.384, tw=.225, rim=.226, track=1.585, wstyle=2, fsweep=.33, fpow=2.7, rsweep=.24, rpow=3., kf=.035, kr=.035, kh=.045, kg=.07, hcrown=.045, hbow=.10, taper_r=.06, taper_f=.01, wellx=.58, hcrease=0.,
    flank=[(-2.6, .775), (-2.35, .835), (-2.0, .882), (-1.4, .915), (-.6, .907), (.2, .904), (.9, .907), (1.45, .915), (1.9, .892), (2.3, .838), (2.6, .77)],
    shoulder=[(2.6, .725), (2.0, .768), (1.44, .800), (.6, .830), (-.4, .860), (-1.39, .892), (-2.0, .918), (-2.6, .935)], lower=[(1.6, .335), (.9, .350), (-.8, .400), (-1.6, .425)], dome=[(2.5, .34), (1.8, .50), (1.1, .61)],
    beltline=[(1.2, .950), (.4, .966), (-.4, .986), (-1.0, 1.012), (-1.6, 1.065)],
    front=[(.10, 2.22), (.17, 2.33), (.21, 2.372), (.30, 2.392), (.44, 2.412), (.50, 2.428), (.57, 2.432), (.66, 2.418), (.725, 2.392), (.775, 2.345), (.84, 2.24)], rear=[(.12, 2.22), (.20, 2.32), (.27, 2.372), (.40, 2.405), (.56, 2.428), (.625, 2.430), (.655, 2.412), (.70, 2.392), (.90, 2.384), (1.02, 2.394), (1.085, 2.420), (1.12, 2.42)],
    head=[(.49, .672), (.64, .628), (.94, .660), (.94, .775), (.80, .768), (.51, .722)], heads=1.84, drl=[(.45, .668), (.50, .668), (.64, .640), (.94, .672)], eyes=[(.64, .684), (.755, .702)], eyer=.027,
    intakes=[([(-.1, .600), (.38, .600), (.465, .640), (.455, .700), (-.1, .722)], "grille"), ([(-.1, .235), (.50, .235), (.585, .290), (.53, .415), (-.1, .430)], "grille"), ([(.725, .325), (.790, .330), (.808, .475), (.785, .495), (.755, .430)], "vent")],
    relief=[([(-.1, .582), (.40, .582), (.485, .632), (.472, .712), (-.1, .738)], .014, .018, 1), ([(-.1, .215), (.52, .215), (.615, .285), (.555, .435), (-.1, .450)], .018, .022, 1), ([(.665, .265), (.815, .280), (.835, .490), (.785, .530), (.710, .430)], .022, .028, 1), ([(-.1, .665), (.315, .665), (.285, .865), (-.1, .865)], .022, .020, -1), ([(-.1, .20), (.56, .20), (.64, .30), (.56, .375), (-.1, .375)], .016, .02, -1)],
    bars=rows(.618, .704, 5, lambda z: .40 if z < .63 else .44, .007) + rows(.262, .405, 6, lambda z: .50, .007), rungs=[(x, .245, .42) for x in (.06, .18, .30, .42)], frames=[([(0, .728), (.2, .7215), (.40, .710), (.463, .702)], .014, "CHROME")],
    valance=[(-.1, .215), (.55, .215), (.62, .30), (.55, .36), (-.1, .36)], recess=dict(grille=.045, vent=.018, prec=.0), prec=None, prz=.765, pfz=.515, emblem=(.655, .955), ditch=(.20, -.95, .545),
    tail=[(.36, .905), (.62, .880), (.95, .845), (.95, .985), (.74, .992), (.37, .965)], reverse=(.53, .927), grid=cage(2.43, [.18, .24, .30, .36, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96]))
sedan = Auto(**SEDAN)
SUV = dict(C.SUV, lines=[], haunch=[], R=.362, arch=.414, archp=2.35, tw=.235, rim=.244, track=1.60, wstyle=0, fsweep=.28, fpow=2.8, rsweep=.19, rpow=3.2, kf=.032, kr=.032, kh=.042, kg=.06, hcrown=.040, hbow=.09, taper_r=.045, taper_f=.01, hcrease=0., wellx=.58, hol=.022, tum=.38, belto=.012, cladw=.048, tuck=.25, sill=.17, apron=.10,
    flank=[(-2.5, .80), (-2.25, .855), (-1.9, .898), (-1.32, .920), (-.6, .910), (.2, .908), (.9, .912), (1.38, .922), (1.8, .902), (2.15, .855), (2.5, .78)],
    shoulder=[(2.5, .905), (2.0, .930), (1.375, .955), (.6, .975), (-.4, .998), (-1.32, 1.022), (-1.9, 1.045), (-2.5, 1.06)], lower=[(1.6, .475), (.9, .490), (-.8, .545), (-1.6, .570)], dome=[(2.4, .40), (1.8, .54), (1.05, .64)],
    beltline=[(1.1, 1.085), (.4, 1.100), (-.4, 1.120), (-1.0, 1.145), (-1.45, 1.190), (-1.8, 1.26)],
    hood=[(2.5, .82), (2.36, .935), (2.27, .985), (2.1, 1.022), (1.9, 1.045), (1.6, 1.068), (1.3, 1.088), (1.05, 1.105), (.8, 1.115), (0, 1.12), (-1.2, 1.13), (-2.4, 1.13)],
    front=[(.15, 2.12), (.22, 2.205), (.29, 2.242), (.40, 2.258), (.56, 2.272), (.62, 2.292), (.72, 2.300), (.84, 2.292), (.93, 2.268), (.985, 2.222), (1.06, 2.10)],
    rear=[(.15, 2.10), (.24, 2.20), (.32, 2.245), (.48, 2.275), (.62, 2.296), (.68, 2.300), (.71, 2.284), (.76, 2.258), (.95, 2.250), (1.08, 2.242), (1.14, 2.222), (1.28, 2.15), (1.42, 2.065), (1.52, 2.005), (1.57, 2.02), (1.60, 2.055), (1.75, 2.09)],
    head=[(.53, .862), (.70, .826), (1.0, .848), (1.0, .955), (.82, .952), (.54, .922)], heads=1.72, drl=[(.4, .872), (.53, .872), (.70, .838), (1.0, .860)], eyes=[(.665, .884), (.78, .896)], eyer=.028,
    intakes=[([(-.1, .690), (.36, .690), (.475, .790), (.470, .912), (-.1, .928)], "grille"), ([(-.1, .365), (.54, .365), (.63, .430), (.56, .545), (-.1, .555)], "grille"), ([(.735, .545), (.822, .550), (.838, .690), (.806, .712), (.768, .640)], "vent")],
    relief=[([(-.1, .668), (.375, .668), (.500, .780), (.495, .930), (-.1, .948)], .016, .020, 1), ([(-.1, .345), (.55, .345), (.660, .425), (.580, .565), (-.1, .575)], .018, .022, 1), ([(.690, .445), (.845, .465), (.862, .705), (.805, .760), (.735, .625)], .022, .028, 1), ([(-.1, .765), (.315, .765), (.285, .955), (-.1, .955)], .022, .020, -1)],
    bars=rows(.712, .900, 7, lambda z: .33 if z < .72 else .40 if z < .77 else .455, .009) + rows(.390, .530, 5, .54, .008), rungs=[(x, .70, .915) for x in (.05, .15, .25, .35)] + [(x, .37, .55) for x in (.08, .24, .40)], frames=[([(0, .938), (.2, .934), (.40, .924), (.484, .916)], .016, "CHROME"), ([(.486, .912), (.490, .80), (.43, .735), (.375, .683)], .010, "CHROME")],
    recess=dict(grille=.045, vent=.018), prec=None, prz=.855, pfz=.62, emblem=(.80, 1.02), railx=(.0, -1.62), tail=[(.38, 1.022), (.70, 1.000), (1.0, .950), (1.0, 1.090), (.78, 1.100), (.38, 1.080)], reverse=(.58, 1.050), grid=cage(2.30, [.24, .31, .38, .45, .52, .59, .66, .73, .80, .87, .94, 1.0, 1.06, 1.12]))
suv = Auto(**SUV)
def presses(intakes, plate=None, depth=.018, bevel=.022):
    """every opening of the bumper lies in a bevelled recess; and one for the plate behind"""
    grow = lambda p: [(x, z) for x, z in p]
    return [(grow(p), depth, bevel, 1, .012 + bevel) for p, _ in intakes] + ([(plate, .020, .018, -1)] if plate else [])
number = lambda z, w=.30, h=.095: [(-.1, z - h), (w, z - h), (w - .02, z + h), (-.1, z + h)]
TAXI = dict(SUV, extra=C.cab, reg="T684217C", regw=True, wstyle=1, rimc=("SASH", (176, 178, 182)), fin=None, mirm=TRM)
taxi = Auto(**TAXI)
HATCH = dict(C.HATCH, **{k: SEDAN[k] for k in "lines haunch fpow rpow kf kr kh kg hcrown hbow taper_f hcrease recess prec valance".split()})
HATCH.update(R=.322, arch=.370, tw=.21, rim=.212, wstyle=1, fsweep=.33, rsweep=.24, taper_r=.05, emblem=(.76, .92), ditch=(.10, -1.45, .55), wellx=.57, hbow=.12,
    flank=[(-2.3, .77), (-2.05, .825), (-1.75, .862), (-1.33, .888), (-.6, .880), (.2, .878), (.8, .882), (1.27, .888), (1.65, .865), (2.0, .812), (2.3, .74)], shoulder=[(2.3, .745), (1.8, .785), (1.27, .815), (.5, .842), (-.4, .872), (-1.33, .905), (-1.8, .925), (-2.3, .935)], lower=[(1.4, .335), (.8, .350), (-.8, .395), (-1.5, .420)], dome=[(2.2, .32), (1.6, .46), (1.0, .57)],
    beltline=[(1.0, .955), (.3, .970), (-.4, .992), (-1.0, 1.030), (-1.5, 1.10)], front=[(.10, 1.93), (.17, 2.03), (.21, 2.070), (.30, 2.092), (.44, 2.112), (.50, 2.128), (.57, 2.132), (.66, 2.122), (.725, 2.098), (.785, 2.045), (.86, 1.93)],
    rear=[(.12, 1.92), (.20, 2.02), (.27, 2.07), (.40, 2.105), (.56, 2.128), (.625, 2.130), (.655, 2.112), (.70, 2.09), (.88, 2.075), (.98, 2.058), (1.06, 2.02), (1.18, 1.935), (1.28, 1.86), (1.33, 1.85), (1.37, 1.875), (1.5, 1.90)],
    intakes=[([(-.1, .635), (.40, .635), (.46, .665), (.45, .705), (-.1, .722)], "grille"), ([(-.1, .235), (.48, .235), (.575, .300), (.52, .480), (-.1, .500)], "grille"), ([(.62, .345), (.765, .325), (.785, .395), (.745, .410), (.64, .385)], "vent")], bars=rows(.655, .70, 3, .43, .007) + rows(.265, .475, 7, .49, .007), rungs=[(x, .25, .49) for x in (.06, .18, .30, .42)], frames=[([(0, .730), (.2, .7245), (.40, .713), (.455, .706)], .012, "CHROME")],
    pfz=.56, grid=cage(2.13, [.18, .24, .30, .36, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96], n=80)); HATCH["relief"] = presses(HATCH["intakes"], number(HATCH["prz"])); hatch = Auto(**HATCH)
# ---- ten and more years old: softer creases, a drooping nose, tall lamps, a thick bumper
SEDANB = dict(C.SEDANB, **{k: SEDAN[k] for k in "lines haunch hcrease recess prec track R arch tw rim valance".split()})
SEDANB.update(wstyle=4, emblem=(.632, .95), ditch=(.18, -.95, .55), creasek=.030, lowk=.022, hol=.012, s1=.20, s2=2.2, lip=.005, domeh=.006, kf=.05, kr=.05, kh=.065, kg=.085, fsweep=.35, fpow=2.6, rsweep=.26, rpow=2.9, hcrown=.05, hbow=.12, taper_r=.06, taper_f=.01, wellx=.58, tum=.44,
    flank=[(-2.6, .78), (-2.35, .84), (-2.0, .880), (-1.35, .908), (-.6, .904), (.2, .902), (.9, .904), (1.48, .908), (1.9, .885), (2.3, .825), (2.6, .75)], shoulder=[(2.6, .665), (2.0, .725), (1.48, .768), (.6, .800), (-.4, .822), (-1.35, .845), (-2.0, .862), (-2.6, .872)], lower=[(1.6, .330), (.9, .340), (-.8, .370), (-1.6, .385)], dome=[(2.5, .30), (1.8, .46), (1.1, .60)],
    beltline=[(1.2, .940), (0, .955), (-.8, .976), (-1.5, 1.010)], front=[(.10, 2.20), (.17, 2.31), (.22, 2.368), (.32, 2.398), (.44, 2.420), (.52, 2.436), (.585, 2.438), (.625, 2.418), (.70, 2.37), (.78, 2.28), (.88, 2.12)], rear=[(.12, 2.21), (.20, 2.32), (.28, 2.382), (.42, 2.420), (.55, 2.438), (.615, 2.436), (.65, 2.415), (.75, 2.392), (.9, 2.380), (1.02, 2.395), (1.1, 2.39)],
    intakes=[([(-.1, .565), (.33, .565), (.405, .598), (.425, .668), (-.1, .694)], "grille"), ([(-.1, .265), (.50, .265), (.60, .345), (.53, .475), (-.1, .490)], "grille"), ([(.72, .320), (.790, .330), (.806, .440), (.770, .455)], "vent")],
    head=[(.47, .616), (.64, .594), (.93, .640), (.935, .755), (.74, .732), (.51, .686)], heads=1.92, drl=[(.40, .30), (.95, .30)], eyes=[(.62, .648), (.755, .672)], eyer=.036, bars=rows(.292, .468, 5, .50, .009) + rows(.588, .668, 4, .39, .008, "CHROME"), frames=[([(0, .700), (.2, .694), (.36, .682), (.432, .672)], .014, "CHROME"), ([(.432, .672), (.412, .596), (.335, .560), (0, .560)], .008, "CHROME")], rungs=[(x, .27, .48) for x in (.10, .26, .42)], grid=cage(2.44, [.18, .24, .30, .36, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96])); SEDANB["relief"] = presses(SEDANB["intakes"], number(SEDANB["prz"])); SEDANB["valance"] = None; sedanb = Auto(**SEDANB)
SUVB = dict(C.SUVB, **{k: SUV[k] for k in "lines haunch hcrease recess prec track R arch tw rim tuck sill apron cladw belto".split()})
SUVB.update(wstyle=2, emblem=(.71, 1.02), creasek=.026, lowk=.02, hol=.014, s1=.22, s2=2.2, lip=.004, domeh=.006, kf=.048, kr=.05, kh=.06, kg=.08, fsweep=.29, fpow=2.8, rsweep=.20, rpow=3.1, hcrown=.045, hbow=.10, taper_r=.045, taper_f=.01, tum=.40, wellx=.58,
    flank=[(-2.5, .80), (-2.25, .858), (-1.9, .896), (-1.3, .915), (-.6, .908), (.2, .906), (.9, .909), (1.385, .916), (1.8, .895), (2.15, .845), (2.5, .77)], shoulder=[(2.5, .860), (2.0, .895), (1.385, .922), (.6, .940), (-.4, .958), (-1.3, .975), (-1.9, .990), (-2.5, 1.0)], lower=[(1.6, .470), (.9, .480), (-.8, .520), (-1.6, .540)], dome=[(2.4, .36), (1.8, .50), (1.05, .62)],
    beltline=[(1.1, 1.070), (0, 1.088), (-.8, 1.105), (-1.5, 1.125), (-2.0, 1.15)], bars=rows(.605, .835, 6, .43, .010) + [(.852, .43, .014, "CHROME")] + rows(.325, .435, 4, .62, .010), rungs=[(x, .58, .86) for x in (.07, .20, .33)], frames=[([(0, .892), (.2, .888), (.44, .862), (.475, .845)], .016, "CHROME")], grid=cage(2.30, [.24, .31, .38, .45, .52, .59, .66, .73, .80, .87, .94, 1.0, 1.06, 1.12])); SUVB["relief"] = presses(SUVB["intakes"], number(SUVB["prz"])); suvb = Auto(**SUVB)
SUVL = dict(C.SUVL, **{k: SUV[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr".split()})
SUVL.update(emblem=(.90, 1.14), R=.40, arch=.456, tw=.275, rim=.280, wstyle=1, kh=.040, kg=.055, fsweep=.24, rsweep=.14, hcrown=.035, hbow=.07, hol=.018, s1=.20, s2=3.0, tum=.27, tumc=.08, taper_r=.02, taper_f=.0, domeh=.014, tuck=.26,
    flank=[(-2.9, .90), (-2.6, .955), (-2.2, .988), (-1.48, 1.008), (-.6, .998), (.2, .996), (1.0, .999), (1.6, 1.008), (2.05, .990), (2.45, .945), (2.9, .86)], shoulder=[(2.9, 1.045), (1.6, 1.080), (.6, 1.090), (-.4, 1.100), (-1.48, 1.112), (-2.9, 1.125)], lower=[(1.9, .485), (.9, .495), (-.8, .525), (-1.8, .540)], dome=[(2.8, .46), (2.0, .62), (1.3, .72)],
    front=[(.2, 2.42), (.27, 2.535), (.33, 2.585), (.44, 2.612), (.60, 2.640), (.655, 2.658), (.80, 2.66), (1.0, 2.648), (1.10, 2.618), (1.175, 2.555), (1.27, 2.38)], rear=[(.2, 2.44), (.29, 2.55), (.36, 2.60), (.50, 2.642), (.64, 2.660), (.70, 2.652), (.74, 2.632), (1.0, 2.622), (1.2, 2.61), (1.4, 2.58), (1.6, 2.538), (1.75, 2.49), (1.9, 2.43)],
    beltline=[(1.3, 1.222), (0, 1.238), (-1.5, 1.250), (-2.4, 1.258)], bars=rows(.715, 1.065, 9, .53, .012, "CHROME") + rows(.41, .51, 4, .63, .010), rungs=[(x, .69, 1.08) for x in (.09, .27, .45)], frames=[([(0, 1.118), (.3, 1.112), (.585, 1.10)], .022, "CHROME")], grid=cage(2.66, [.26, .34, .42, .50, .58, .66, .74, .82, .90, .98, 1.05, 1.11, 1.17, 1.22], (0, .14, .28, .42, .56, .7, .82, .92, 1.22), 96)); SUVL["relief"] = presses(SUVL["intakes"], number(SUVL["prz"])); suvl = Auto(**SUVL)
class Minivan(Auto, C.Minivan):
    def cuts(s, sh):
        Auto.cuts(s, sh)
        if L.Q == 0: Z = lambda P: P[:, 2]; S = lambda P: P[:, 0]; sh.rect((lambda P: -2.28 - S(P), lambda P: S(P) + 1.06, lambda P: s.trk - Z(P), lambda P: Z(P) - s.trk - .022), "track", labels=("body",), where=lambda c, n: (n[:, 1] > .3) & (c[:, 0] < -.9))
        return sh
MINIVAN = dict(C.MINIVAN, **{k: SUV[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr".split()})
MINIVAN.update(emblem=(.90, 1.03), ditch=(.55, -2.1, .62), R=.352, arch=.398, tw=.235, rim=.236, wstyle=3, kh=.045, kg=.06, fsweep=.35, rsweep=.18, hcrown=.045, hbow=.10, hol=.018, tum=.36, tumc=.06, taper_r=.03, taper_f=.0, tuck=.30, sill=.11,
    flank=[(-2.8, .88), (-2.5, .935), (-2.1, .968), (-1.5, .985), (-.6, .978), (.2, .976), (1.0, .978), (1.56, .982), (2.0, .958), (2.35, .900), (2.8, .80)], shoulder=[(2.8, .845), (2.2, .895), (1.56, .935), (.6, .958), (-.4, .978), (-1.5, .998), (-2.8, 1.015)], lower=[(1.8, .385), (.9, .400), (-.8, .455), (-1.8, .480)], dome=[(2.7, .36), (2.1, .52), (1.6, .64)],
    front=[(.12, 2.35), (.19, 2.455), (.24, 2.50), (.34, 2.525), (.50, 2.545), (.56, 2.558), (.66, 2.56), (.76, 2.545), (.84, 2.512), (.92, 2.45), (1.02, 2.32)], rear=[(.14, 2.38), (.22, 2.475), (.28, 2.515), (.44, 2.545), (.60, 2.56), (.655, 2.556), (.69, 2.535), (.80, 2.515), (.98, 2.51), (1.12, 2.50), (1.26, 2.46), (1.45, 2.385), (1.58, 2.33), (1.63, 2.345), (1.67, 2.365), (1.8, 2.37)],
    beltline=[(1.6, 1.045), (.8, 1.070), (0, 1.085), (-1.0, 1.10), (-2.0, 1.115), (-2.3, 1.13)], bars=rows(.68, .785, 4, .44, .009) + rows(.325, .53, 6, .62, .009), rungs=[(x, .31, .55) for x in (.08, .24, .40, .56)], frames=[([(0, .828), (.25, .824), (.475, .812)], .014, "CHROME")], grid=cage(2.56, [.20, .27, .34, .41, .48, .55, .62, .70, .78, .85, .92, .98, 1.03, 1.08], (0, .14, .28, .42, .56, .7, .82, .9, 1.2), 96)); MINIVAN["relief"] = presses(MINIVAN["intakes"], number(MINIVAN["prz"])); minivan = Minivan(**MINIVAN)
class Pickup(Auto, C.Pickup):
    MATS = dict(Auto.MATS, cover=("SASH", (24, 24, 26)), bed="CARPAINT")
    def cuts(s, sh):
        Auto.cuts(s, sh); S = lambda P: P[:, 0]; X = lambda P: np.abs(P[:, 1]); Z = lambda P: P[:, 2]
        if L.Q == 0:
            sh.cut(lambda P: smax(smax(X(P) - .80, S(P) + 1.32, .03), -2.78 - S(P), .03), "cover", labels=("body",), where=lambda c, n: (n[:, 2] > .6) & (c[:, 0] < -1.2)); sh.cut(lambda P: S(P) + 1.215, None, labels=("body",), where=lambda c, n: (np.abs(c[:, 0] + 1.2) < .3) & (c[:, 2] > .5)); c = sh.V[sh.F].mean(1); sh.lab[(sh.lab == 0) & (c[:, 0] < -1.215) & (c[:, 2] > .5)] = sh.lid("bed")
        return sh
PICKUP = dict(C.PICKUP, **{k: SUVL[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr kh kg tw hol s1 s2 tum tumc domeh tuck".split()})
PICKUP.update(emblem=(.90, 1.10), R=.402, arch=.462, rim=.262, wstyle=3, fsweep=.22, rsweep=.10, hcrown=.03, hbow=.06, taper_f=.0,
    flank=[(-3.2, .94), (-2.9, .972), (-1.78, 1.000), (-.6, .990), (.4, .988), (1.2, .992), (1.88, 1.000), (2.35, .982), (2.7, .94), (3.2, .85)], shoulder=[(3.2, 1.075), (1.88, 1.105), (.6, 1.115), (-1.78, 1.135), (-3.2, 1.145)], lower=[(2.2, .55), (1.0, .56), (-1.0, .58), (-2.2, .59)], dome=[(3.0, .50), (2.3, .64), (1.6, .74)],
    beltline=[(1.5, 1.235), (.6, 1.255), (0, 1.265), (-.9, 1.28)], bars=rows(.735, 1.07, 6, .565, .020), rungs=[(x, .71, 1.09) for x in (.10, .30, .48)], frames=[([(0, 1.128), (.3, 1.124), (.60, 1.112)], .028, "CHROME"), ([(0, .905), (.3, .903), (.60, .898)], .040, "CHROME")], grid=cage(2.94, [.32, .40, .48, .56, .64, .72, .80, .88, .96, 1.04, 1.11, 1.17, 1.22, 1.26], (0, .14, .28, .42, .56, .7, .82, .92, 1.22), 104)); PICKUP["relief"] = presses(PICKUP["intakes"], number(PICKUP["prz"])); pickup = Pickup(**PICKUP)
T = {k: dict(C.CD, fn=f) for k, f in dict(car_sedan=sedan, car_suv=suv, car_taxi=taxi, car_hatch=hatch, car_sedan_b=sedanb, car_suv_b=suvb, car_suvl=suvl, car_minivan=minivan, car_pickup=pickup).items()}
if __name__ == "__main__":
    if os.environ.get("STREET_PAINT"): L.SHOW["CARPAINT"] = tuple((int(v) / 255) ** 2.2 for v in os.environ["STREET_PAINT"].split(","))
    L.run(T)
