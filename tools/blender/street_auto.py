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
    elif style == 4:      # moulded cover: a dished disc with slots
        b.lathe([(rr + .002, h * .90), (rr * .95, zf + .012), (rr * .80, zf + .008), (rr * .55, zf + .002), (rr * .30, zf + .004), (0, zf + .006)], n, rim, exact=True, tol=0)
        for i in range(7 if q0 else 0):
            with b.at(rz=360 / 7 * i): b.add([(rr * .50, -.010, zf + .0045), (rr * .70, -.030, zf + .0075), (rr * .88, -.040, zf + .0125), (rr * .90, .030, zf + .0125), (rr * .70, .012, zf + .0075), (rr * .50, .006, zf + .0045)], [(0, 1, 2, 3, 4, 5)], "DARK")
    if style == 5:      # smooth cover for less drag: a flat face with five wedges cut out, two tones
        for i in range(5):
            with b.at(rz=72 * i):
                a0, a1 = -.50, .24; A = [a0 + (a1 - a0) * j / 5 for j in range(6)]; v = [(r * cos(a), r * sin(a), zz) for r, zz in ((.050, zf - .012), (.115, zf + .001), (e, zf + .006)) for a in A]; b.add(v, [(k * 6 + j, (k + 1) * 6 + j, (k + 1) * 6 + j + 1, k * 6 + j + 1) for k in range(2) for j in range(5)], rim); b.add([v[6], v[12], (v[12][0], v[12][1], zf - .03), (v[6][0], v[6][1], zf - .03)], [(0, 1, 2, 3)[::-1]], POCKET); b.add([v[11], v[17], (v[17][0], v[17][1], zf - .03), (v[11][0], v[11][1], zf - .03)], [(0, 1, 2, 3)], POCKET)
                if q0: a0, a1 = -.42, .10; A = [a0 + (a1 - a0) * j / 4 for j in range(5)]; b.add([(r * cos(a), r * sin(a), zz) for r, zz in ((.125, zf + .0030), (e - .012, zf + .0070)) for a in A], [(j, 5 + j, 6 + j, 1 + j) for j in range(4)], TRM)
    elif style == 6:    # six thick straight ones, for a truck
        for i in range(6):
            with b.at(rz=60 * i): bar(b, st([(.045, 0, .032, zf - .020), (.09, 0, .026, zf - .010), (.16, 0, .025, zf - .002), (e, 0, .040, zf + .002)]), .045, rim, POCKET)
    elif style == 7:    # fourteen thin ones, all leaning the same way
        for i in range(14):
            with b.at(rz=360 / 14 * i): bar(b, st([(.045, 0, .0090, zf - .024), (.09, .006, .0060, zf - .014), (.16, .022, .0062, zf - .003), (e, .046, .0085, zf + .003)]), .030, rim, POCKET)
    elif style == 8:    # seven narrow forks
        for i in range(7):
            with b.at(rz=360 / 7 * i): bar(b, st([(.045, 0, .017, zf - .022), (.10, 0, .011, zf - .012), (.140, 0, .013, zf - .006)]), .034, rim, POCKET); [bar(b, st([(.130, sg * .004, .008, zf - .007), (.17, sg * .018, .0075, zf - .002), (e, sg * .040, .010, zf + .003)]), .034, rim, POCKET) for sg in (1, -1)]
    if style != 4:
        b.lathe([(.060, zf - .055), (.058, zf - .026), (.052, zf - .021), (.034, zf - .020), (.031, zf - .012), (.027, zf - .010), (0, zf - .009)], 20 if q0 else 8, rim, exact=True, tol=0)
        if q0:
            for i in range(5):
                a = 2 * pi * (i + .5) / 5
                with b.at(.0455 * cos(a), .0455 * sin(a), 0): b.lathe([(.0085, zf - .0225), (.0085, zf - .015), (0, zf - .014)], 6, ("SASH", (60, 61, 63)), exact=True, tol=0)

class Auto(Car):
    """flank(s): plan of the crease; zc, zl: height of the shoulder crease and of the lower one; relief: (outline seen from the front or behind, depth, bevel, +1 front / -1 rear)"""
    hol = .020; lowin = .004; s1 = .24; s2 = 2.6; tum = .47; tumc = .10; lip = .007; domeh = .007; relief = (); creasek = .010; lowk = .010; valance = None; belto = .012; tuck = .34; mull = None; belly = (.012, .034); waist = .014; kick = .020; cornf = .26; cornr = .19; swell = None
    def build_field(s):
        Car.build_field(s); s.PW, s.ZC, s.ZL, s.BL, s.DX = (curve(p, sm) for p, sm in ((s.flank, .10), (s.shoulder, .12), (s.lower, .10), (s.beltline, .10), (s.dome, .10)))
    def ht(s, S, X):
        a = np.abs(X); d = s.DX(S) - a; return s.HT(S + s.hbow * X * X) - s.hcrown * X * X - s.domeh * (1 - step(d, -.022, .022)) * step(S, .7, 1.1)
    def half(s, S, Z):
        # seen from above the doors are drawn in between the wheels; seen from ahead they curve in from the shoulder down and kick out again over the sill
        W = s.PW(S) - s.waist * step(S, s.wr + .15, s.wr + 1.0) * (1 - step(S, s.wf - 1.0, s.wf - .15)); zc = s.ZC(S); zl = s.ZL(S); zb = s.BL(np.clip(S, -s.L2 + .3, 1.15)) - s.belto; t = Z - zc; u = -t / np.maximum(zc - zl, .1); up = np.clip(u, 0, 1.6)
        r = np.minimum(*(np.hypot(S - w, Z - s.R) for w in (s.wf, s.wr))); m = step(r, s.arch + .02, s.arch + .34)      # round the arches the skin stands out over the tyre
        fade = step(S, s.wr + s.arch + .02, s.wr + s.arch + .50) * (1 - step(S, s.wf - s.arch - .75, s.wf - s.arch - .10)); deep = m * (s.belly[0] * up + s.belly[1] * up * up); inl = m * (sum(s.belly) - s.kick * fade)
        low = W - deep - m * s.hol * .8 * np.where(u > 0, u * (1.18 - u) * np.exp(-.35 * u), u * .2); low = smax(low, W - inl - .60 * (Z - zl), .020)
        sh = lambda t: W - s.s1 * t - s.s2 * np.maximum(t, 0) ** 2
        ck = s.creasek + .055 * step(S, s.wf - .35, s.wf + .55) + .045 * step(-S, .25 - s.wr, .95 - s.wr)      # the crease of the shoulder dies away over the wings
        x = smin(low, sh(t), ck); x = smin(x, W - inl - s.tuck * (zl - Z) - .8 * np.maximum(zl - Z, 0) ** 2, s.lowk + .03 * (1 - fade))      # sill
        g = sh(zb - zc) - s.tum * (Z - zb) - s.tumc * np.maximum(Z - zb, 0) ** 2 - s.taper_r * step(-S, .7, 2.0) * step(Z, zb, zb + .4) - s.taper_f * step(S, .3, 1.2) * step(Z, zb, zb + .3)
        x = np.where(Z > zc, smax(x, np.minimum(g, W + .2), .004), x)
        x = x + s.lip * (1 - step(r, s.arch + .026, s.arch + .034)) * (Z < zc + .02)
        for z1, t1, a1, up, dn, s0, s1 in s.lines: d = Z - z1 - t1 * S; x = x + a1 * smin(step(d, -dn, 0.), 1 - step(d, 0., up), .02) * step(S, s0, s0 + .35) * (1 - step(S, s1 - .35, s1))
        return x
    def plan(s, X, a): u = np.minimum(X / s.W2, 1.03); return a * (.45 * u * u + .55 * u ** 6), a / s.W2 * (.9 * u + 3.3 * u ** 5)      # how far nose and tail recede toward the corners, and the slope there
    def edge(s, X): return s.plan(X, s.fsweep)[0] * .92
    def press(s, f, X, Z, side):
        for p, d, b, sg, *g in s.relief:
            if sg == side: f = f - d * (1 - step(sdpoly(X, Z, p, g[0] if g else .010), -b, 0.))
        return f
    def fr_(s, X, Z): return s.press(s.FR(Z) - s.plan(X, s.fsweep)[0], X, Z, 1)
    def rr_(s, X, Z): return s.press(s.RR(Z) - s.plan(X, s.rsweep)[0], X, Z, -1)
    def field(s, P):
        S, X, Z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; T = s.top(S, X); sl = (s.top(S + .01, X) - s.top(S - .01, X)) / .02; a = (Z - T) / np.sqrt(1 + sl * sl); b = (X - s.half(S, Z)) / np.where(Z > s.belt, 1.1, 1.)
        hi = step(Z, s.belt - .05, s.belt + .25); f = smax(b, (S - s.fr_(X, Z)) / np.sqrt(1 + s.plan(X, s.fsweep)[1] ** 2), s.cornf); f = smax(f, (-S - s.rr_(X, Z)) / np.sqrt(1 + s.plan(X, s.rsweep)[1] ** 2), s.cornr + (.10 - s.cornr) * hi)      # the corners in plan are wide, the edges of bonnet and boot tight
        k = s.kh + (s.kg - s.kh) * step(Z, s.belt, s.belt + .2); e = step(S, s.L2 - .75, s.L2 - .35); k = k + (s.kf - k) * e; e = step(-S, s.L2 - .75, s.L2 - .35); k = k + (s.kr - k) * e
        return smax(smax(f, a, k), s.ZB(S) - Z, .05)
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
    MATS = dict(Car.MATS, trim=TRM, skid=("SASH", (132, 134, 137)))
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
    emb = "oval"
    def badge(s, b, sg, z):
        '''a plain bright shape on the middle line, no maker's sign'''
        rx, rz, e, low = dict(oval=(.052, .036, 1., 0.), disc=(.041, .041, 1., 0.), diamond=(.040, .056, 1.8, 0.), plaque=(.075, .014, .35, 0.), wing=(.095, .024, 1.5, .0), shield=(.036, .046, .55, .55), square=(.046, .040, .45, 0.), drop=(.060, .030, .8, -.35))[s.emb]
        n = 28; pw = lambda v: math.copysign(abs(v) ** e, v); A = [(rx * pw(cos(t)) * (1 - low * max(0., -sin(t)) ** 1.5 if low > 0 else 1 + low * max(0., sin(t))), rz * pw(sin(t))) for t in [2 * pi * (i + .5) / n for i in range(n)]]; f = lambda k, o: [(x * k, -(c[0] + sg * o), c[2]) for (x, _), c in zip(A, s.sh.surf(float(sg), [k * abs(x) for x, _ in A], [z + h * k for _, h in A], "s+" if sg > 0 else "s-"))]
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
def presses(intakes, plate=None, depth=.018, bevel=.022):
    """every opening of the bumper lies in a bevelled recess; and one for the plate behind"""
    grow = lambda p: [(x, z) for x, z in p]
    return [(grow(p), depth, bevel, 1, .012 + bevel) for p, l in intakes if l not in ("drl", "skid")] + ([(plate, .020, .018, -1)] if plate else [])
number = lambda z, w=.30, h=.095: [(-.1, z - h), (w, z - h), (w - .02, z + h), (-.1, z + h)]
SEDAN = dict(C.SEDAN, gcrown=.15, lines=[], haunch=[], hoodf=2.33, R=.335, arch=.384, tw=.225, rim=.226, track=1.585, wstyle=2, fsweep=.33, fpow=2.7, rsweep=.24, rpow=3., kf=.050, kr=.040, kh=.050, kg=.095, hcrown=.070, hbow=.10, taper_r=.09, taper_f=.01, wellx=.58, hcrease=0.,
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
SEDAN.update(green=[(1.5, .70), (1.3, .858), (1.1, .985), (.85, 1.128), (.6, 1.262), (.4, 1.352), (.2, 1.412), (0, 1.440), (-.25, 1.448), (-.6, 1.436), (-.95, 1.396), (-1.25, 1.335), (-1.55, 1.248), (-1.85, 1.145), (-2.1, 1.06), (-2.3, .96)], intakes=[([(-.1, .612), (.37, .612), (.435, .645), (.425, .690), (-.1, .710)], "grille"), ([(-.1, .235), (.47, .235), (.545, .285), (.49, .395), (-.1, .410)], "grille"), ([(.665, .300), (.800, .312), (.818, .355), (.770, .368), (.685, .340)], "vent")], bars=rows(.630, .692, 4, .40, .007) + rows(.262, .385, 5, .46, .007), rungs=[(x, .245, .40) for x in (.06, .18, .30, .42)], frames=[([(0, .716), (.2, .710), (.37, .700), (.432, .693)], .012, "CHROME")])
SEDAN["relief"] = presses(SEDAN["intakes"], number(SEDAN["prz"])) + [([(-.1, .20), (.56, .20), (.64, .30), (.56, .375), (-.1, .375)], .016, .02, -1)]
SUV = dict(C.SUV, gcrown=.14, lines=[], haunch=[], R=.362, arch=.414, archp=2.35, tw=.235, rim=.244, track=1.60, wstyle=0, fsweep=.31, fpow=2.8, rsweep=.23, rpow=3.2, kf=.045, kr=.040, kh=.050, kg=.085, hcrown=.065, hbow=.09, taper_r=.075, taper_f=.01, hcrease=0., wellx=.58, hol=.022, tum=.38, belto=.012, cladw=.048, tuck=.25, sill=.17, apron=.10,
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
SUV.update(green=[(1.5, .82), (1.3, .965), (1.1, 1.11), (.85, 1.29), (.62, 1.448), (.44, 1.556), (.25, 1.626), (0, 1.670), (-.3, 1.686), (-.8, 1.676), (-1.3, 1.646), (-1.8, 1.602), (-2.0, 1.578), (-2.1, 1.562), (-2.4, 1.49)], rear=[(.15, 2.10), (.24, 2.20), (.32, 2.245), (.48, 2.275), (.62, 2.296), (.68, 2.300), (.71, 2.284), (.76, 2.258), (.95, 2.250), (1.08, 2.240), (1.14, 2.215), (1.27, 2.14), (1.40, 2.055), (1.49, 1.995), (1.535, 2.01), (1.565, 2.045), (1.75, 2.08)], intakes=[([(-.1, .745), (.32, .745), (.415, .815), (.410, .900), (-.1, .916)], "grille"), ([(-.1, .375), (.52, .375), (.605, .430), (.54, .525), (-.1, .535)], "grille"), ([(.775, .520), (.828, .525), (.840, .700), (.815, .716), (.790, .630)], "vent")], bars=rows(.765, .895, 5, lambda z: .33 if z < .79 else .395, .009) + rows(.398, .512, 4, .52, .008), rungs=[(x, .75, .91) for x in (.05, .15, .25)] + [(x, .38, .53) for x in (.08, .24, .40)], frames=[([(0, .926), (.2, .922), (.36, .912), (.424, .904)], .014, "CHROME"), ([(.424, .904), (.428, .815), (.38, .772), (.332, .738)], .009, "CHROME")])
SUV["relief"] = presses(SUV["intakes"], number(SUV["prz"]))
TAXI = dict(SUV, extra=C.cab, reg="T684217C", regw=True, wstyle=1, rimc=("SASH", (176, 178, 182)), fin=None, mirm=TRM)
TAXI.update(head=[(.50, .872), (.70, .850), (1.0, .868), (1.0, .978), (.82, .966), (.52, .936)], drl=[(.4, .892), (.50, .890), (.70, .866), (1.0, .884)], eyes=[(.65, .900), (.765, .908)], emblem=(.880, 1.02), intakes=[([(-.1, .845), (.40, .845), (.452, .872), (.447, .912), (-.1, .925)], "grille"), ([(-.1, .385), (.50, .385), (.600, .465), (.530, .705), (-.1, .725)], "grille"), ([(.700, .470), (.835, .485), (.845, .535), (.790, .545), (.715, .515)], "vent")], bars=rows(.862, .905, 3, .42, .007) + rows(.415, .700, 9, .52, .008), rungs=[(x, .39, .71) for x in (.07, .20, .33, .46)], frames=[([(0, .934), (.2, .930), (.38, .922), (.455, .915)], .011, "CHROME")])
TAXI["relief"] = presses(TAXI["intakes"], number(TAXI["prz"]))
HATCH = dict(C.HATCH, **{k: SEDAN[k] for k in "lines haunch fpow rpow kf kr kh kg hcrown hbow taper_f hcrease recess prec valance".split()})
HATCH.update(gcrown=.15, R=.322, arch=.370, tw=.21, rim=.212, wstyle=1, fsweep=.33, rsweep=.24, taper_r=.05, emblem=(.76, .92), ditch=(.10, -1.45, .55), wellx=.57, hbow=.12,
    flank=[(-2.3, .77), (-2.05, .825), (-1.75, .862), (-1.33, .888), (-.6, .880), (.2, .878), (.8, .882), (1.27, .888), (1.65, .865), (2.0, .812), (2.3, .74)], shoulder=[(2.3, .745), (1.8, .785), (1.27, .815), (.5, .842), (-.4, .872), (-1.33, .905), (-1.8, .925), (-2.3, .935)], lower=[(1.4, .335), (.8, .350), (-.8, .395), (-1.5, .420)], dome=[(2.2, .32), (1.6, .46), (1.0, .57)],
    beltline=[(1.0, .955), (.3, .970), (-.4, .992), (-1.0, 1.030), (-1.5, 1.10)], front=[(.10, 1.93), (.17, 2.03), (.21, 2.070), (.30, 2.092), (.44, 2.112), (.50, 2.128), (.57, 2.132), (.66, 2.122), (.725, 2.098), (.785, 2.045), (.86, 1.93)],
    rear=[(.12, 1.92), (.20, 2.02), (.27, 2.07), (.40, 2.105), (.56, 2.128), (.625, 2.130), (.655, 2.112), (.70, 2.09), (.88, 2.075), (.98, 2.058), (1.06, 2.02), (1.18, 1.935), (1.28, 1.86), (1.33, 1.85), (1.37, 1.875), (1.5, 1.90)],
    intakes=[([(-.1, .635), (.40, .635), (.46, .665), (.45, .705), (-.1, .722)], "grille"), ([(-.1, .235), (.48, .235), (.575, .300), (.52, .480), (-.1, .500)], "grille"), ([(.62, .345), (.765, .325), (.785, .395), (.745, .410), (.64, .385)], "vent")], bars=rows(.655, .70, 3, .43, .007) + rows(.265, .475, 7, .49, .007), rungs=[(x, .25, .49) for x in (.06, .18, .30, .42)], frames=[([(0, .730), (.2, .7245), (.40, .713), (.455, .706)], .012, "CHROME")],
    pfz=.56, grid=cage(2.13, [.18, .24, .30, .36, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96], n=80)); HATCH.update(green=[(1.4, .74), (1.2, .892), (1.0, 1.02), (.75, 1.17), (.5, 1.30), (.3, 1.380), (.1, 1.434), (-.15, 1.466), (-.5, 1.468), (-.9, 1.446), (-1.3, 1.403), (-1.6, 1.358), (-1.85, 1.312), (-2.2, 1.21)], rear=[(.12, 1.92), (.20, 2.02), (.27, 2.07), (.40, 2.105), (.56, 2.128), (.625, 2.130), (.655, 2.112), (.70, 2.09), (.88, 2.075), (.98, 2.055), (1.05, 2.02), (1.16, 1.93), (1.25, 1.855), (1.30, 1.845), (1.34, 1.87), (1.5, 1.89)]); HATCH["relief"] = presses(HATCH["intakes"], number(HATCH["prz"]))
# ---- ten and more years old: softer creases, a drooping nose, tall lamps, a thick bumper
SEDANB = dict(C.SEDANB, **{k: SEDAN[k] for k in "lines haunch hcrease recess prec track R arch tw rim valance".split()})
SEDANB.update(gcrown=.15, wstyle=4, emblem=(.632, .95), ditch=(.18, -.95, .55), creasek=.030, lowk=.022, hol=.012, s1=.20, s2=2.2, lip=.005, domeh=.006, kf=.05, kr=.05, kh=.065, kg=.085, fsweep=.35, fpow=2.6, rsweep=.26, rpow=2.9, hcrown=.05, hbow=.12, taper_r=.06, taper_f=.01, wellx=.58, tum=.44,
    flank=[(-2.6, .78), (-2.35, .84), (-2.0, .880), (-1.35, .908), (-.6, .904), (.2, .902), (.9, .904), (1.48, .908), (1.9, .885), (2.3, .825), (2.6, .75)], shoulder=[(2.6, .665), (2.0, .725), (1.48, .768), (.6, .800), (-.4, .822), (-1.35, .845), (-2.0, .862), (-2.6, .872)], lower=[(1.6, .330), (.9, .340), (-.8, .370), (-1.6, .385)], dome=[(2.5, .30), (1.8, .46), (1.1, .60)],
    beltline=[(1.2, .940), (0, .955), (-.8, .976), (-1.5, 1.010)], front=[(.10, 2.20), (.17, 2.31), (.22, 2.368), (.32, 2.398), (.44, 2.420), (.52, 2.436), (.585, 2.438), (.625, 2.418), (.70, 2.37), (.78, 2.28), (.88, 2.12)], rear=[(.12, 2.21), (.20, 2.32), (.28, 2.382), (.42, 2.420), (.55, 2.438), (.615, 2.436), (.65, 2.415), (.75, 2.392), (.9, 2.380), (1.02, 2.395), (1.1, 2.39)],
    intakes=[([(-.1, .565), (.33, .565), (.405, .598), (.425, .668), (-.1, .694)], "grille"), ([(-.1, .265), (.50, .265), (.60, .345), (.53, .475), (-.1, .490)], "grille"), ([(.72, .320), (.790, .330), (.806, .440), (.770, .455)], "vent")],
    head=[(.47, .616), (.64, .594), (.93, .640), (.935, .755), (.74, .732), (.51, .686)], heads=1.92, drl=[(.40, .30), (.95, .30)], eyes=[(.62, .648), (.755, .672)], eyer=.036, bars=rows(.292, .468, 5, .50, .009) + rows(.588, .668, 4, .39, .008, "CHROME"), frames=[([(0, .700), (.2, .694), (.36, .682), (.432, .672)], .014, "CHROME"), ([(.432, .672), (.412, .596), (.335, .560), (0, .560)], .008, "CHROME")], rungs=[(x, .27, .48) for x in (.10, .26, .42)], grid=cage(2.44, [.18, .24, .30, .36, .42, .48, .54, .60, .66, .72, .78, .84, .90, .96])); SEDANB["relief"] = presses(SEDANB["intakes"], number(SEDANB["prz"])); SEDANB["valance"] = None
SUVB = dict(C.SUVB, **{k: SUV[k] for k in "lines haunch hcrease recess prec track R arch tw rim tuck sill apron cladw belto".split()})
SUVB.update(gcrown=.13, wstyle=2, emblem=(.71, 1.02), creasek=.026, lowk=.02, hol=.014, s1=.22, s2=2.2, lip=.004, domeh=.006, kf=.048, kr=.05, kh=.06, kg=.08, fsweep=.29, fpow=2.8, rsweep=.20, rpow=3.1, hcrown=.045, hbow=.10, taper_r=.045, taper_f=.01, tum=.40, wellx=.58,
    flank=[(-2.5, .80), (-2.25, .858), (-1.9, .896), (-1.3, .915), (-.6, .908), (.2, .906), (.9, .909), (1.385, .916), (1.8, .895), (2.15, .845), (2.5, .77)], shoulder=[(2.5, .860), (2.0, .895), (1.385, .922), (.6, .940), (-.4, .958), (-1.3, .975), (-1.9, .990), (-2.5, 1.0)], lower=[(1.6, .470), (.9, .480), (-.8, .520), (-1.6, .540)], dome=[(2.4, .36), (1.8, .50), (1.05, .62)],
    beltline=[(1.1, 1.070), (0, 1.088), (-.8, 1.105), (-1.5, 1.125), (-2.0, 1.15)], bars=rows(.605, .835, 6, .43, .010) + [(.852, .43, .014, "CHROME")] + rows(.325, .435, 4, .62, .010), rungs=[(x, .58, .86) for x in (.07, .20, .33)], frames=[([(0, .892), (.2, .888), (.44, .862), (.475, .845)], .016, "CHROME")], grid=cage(2.30, [.24, .31, .38, .45, .52, .59, .66, .73, .80, .87, .94, 1.0, 1.06, 1.12])); SUVB.update(green=[(1.5, .80), (1.3, .955), (1.1, 1.095), (.85, 1.27), (.62, 1.425), (.42, 1.54), (.22, 1.614), (0, 1.654), (-.3, 1.674), (-.8, 1.668), (-1.3, 1.646), (-1.8, 1.610), (-2.05, 1.586), (-2.4, 1.54)]); SUVB["relief"] = presses(SUVB["intakes"], number(SUVB["prz"]))
SUVL = dict(C.SUVL, **{k: SUV[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr".split()})
SUVL.update(gcrown=.10, belly=(.012, .026), cornf=.24, cornr=.15, emblem=(.90, 1.14), R=.40, arch=.456, tw=.275, rim=.280, wstyle=1, kh=.050, kg=.080, fsweep=.28, rsweep=.18, hcrown=.055, hbow=.07, hol=.018, s1=.20, s2=3.0, tum=.27, tumc=.08, taper_r=.02, taper_f=.0, domeh=.014, tuck=.26,
    flank=[(-2.9, .90), (-2.6, .955), (-2.2, .988), (-1.48, 1.008), (-.6, .998), (.2, .996), (1.0, .999), (1.6, 1.008), (2.05, .990), (2.45, .945), (2.9, .86)], shoulder=[(2.9, 1.045), (1.6, 1.080), (.6, 1.090), (-.4, 1.100), (-1.48, 1.112), (-2.9, 1.125)], lower=[(1.9, .485), (.9, .495), (-.8, .525), (-1.8, .540)], dome=[(2.8, .46), (2.0, .62), (1.3, .72)],
    front=[(.2, 2.42), (.27, 2.535), (.33, 2.585), (.44, 2.612), (.60, 2.640), (.655, 2.658), (.80, 2.66), (1.0, 2.648), (1.10, 2.618), (1.175, 2.555), (1.27, 2.38)], rear=[(.2, 2.44), (.29, 2.55), (.36, 2.60), (.50, 2.642), (.64, 2.660), (.70, 2.652), (.74, 2.632), (1.0, 2.622), (1.2, 2.61), (1.4, 2.58), (1.6, 2.538), (1.75, 2.49), (1.9, 2.43)],
    beltline=[(1.3, 1.222), (0, 1.238), (-1.5, 1.250), (-2.4, 1.258)], bars=rows(.715, 1.065, 9, .53, .012, "CHROME") + rows(.41, .51, 4, .63, .010), rungs=[(x, .69, 1.08) for x in (.09, .27, .45)], frames=[([(0, 1.118), (.3, 1.112), (.585, 1.10)], .022, "CHROME")], grid=cage(2.66, [.26, .34, .42, .50, .58, .66, .74, .82, .90, .98, 1.05, 1.11, 1.17, 1.22], (0, .14, .28, .42, .56, .7, .82, .92, 1.22), 96)); SUVL.update(green=[(1.75, .92), (1.55, 1.09), (1.35, 1.245), (1.12, 1.42), (.92, 1.57), (.74, 1.69), (.55, 1.775), (.3, 1.830), (-.1, 1.860), (-.6, 1.868), (-1.3, 1.856), (-2.0, 1.828), (-2.45, 1.800), (-2.8, 1.76)], intakes=[([(-.1, .755), (.47, .755), (.545, .80), (.545, 1.060), (-.1, 1.078)], "grille"), ([(-.1, .40), (.62, .40), (.68, .455), (.62, .535), (-.1, .535)], "grille"), ([(.755, .600), (.930, .612), (.935, .672), (.880, .684), (.775, .662)], "vent")], bars=rows(.785, 1.045, 7, .50, .012, "CHROME") + rows(.425, .51, 3, .63, .010), rungs=[(x, .76, 1.06) for x in (.09, .27, .43)], frames=[([(0, 1.090), (.3, 1.084), (.552, 1.070)], .018, "CHROME")], emblem=(.915, 1.14)); SUVL["relief"] = presses(SUVL["intakes"], number(SUVL["prz"]))
class Minivan(Auto, C.Minivan):
    def cuts(s, sh):
        Auto.cuts(s, sh)
        if L.Q == 0: Z = lambda P: P[:, 2]; S = lambda P: P[:, 0]; sh.rect((lambda P: -2.28 - S(P), lambda P: S(P) + 1.06, lambda P: s.trk - Z(P), lambda P: Z(P) - s.trk - .022), "track", labels=("body",), where=lambda c, n: (n[:, 1] > .3) & (c[:, 0] < -.9))
        return sh
MINIVAN = dict(C.MINIVAN, **{k: SUV[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr".split()})
MINIVAN.update(gcrown=.10, cornf=.30, cornr=.16, emblem=(.90, 1.03), ditch=(.55, -2.1, .62), R=.352, arch=.398, tw=.235, rim=.236, wstyle=3, kh=.050, kg=.085, fsweep=.38, rsweep=.22, hcrown=.065, hbow=.10, hol=.018, tum=.36, tumc=.06, taper_r=.03, taper_f=.0, tuck=.30, sill=.11,
    flank=[(-2.8, .88), (-2.5, .935), (-2.1, .968), (-1.5, .985), (-.6, .978), (.2, .976), (1.0, .978), (1.56, .982), (2.0, .958), (2.35, .900), (2.8, .80)], shoulder=[(2.8, .845), (2.2, .895), (1.56, .935), (.6, .958), (-.4, .978), (-1.5, .998), (-2.8, 1.015)], lower=[(1.8, .385), (.9, .400), (-.8, .455), (-1.8, .480)], dome=[(2.7, .36), (2.1, .52), (1.6, .64)],
    front=[(.12, 2.35), (.19, 2.455), (.24, 2.50), (.34, 2.525), (.50, 2.545), (.56, 2.558), (.66, 2.56), (.76, 2.545), (.84, 2.512), (.92, 2.45), (1.02, 2.32)], rear=[(.14, 2.38), (.22, 2.475), (.28, 2.515), (.44, 2.545), (.60, 2.56), (.655, 2.556), (.69, 2.535), (.80, 2.515), (.98, 2.51), (1.12, 2.50), (1.26, 2.46), (1.45, 2.385), (1.58, 2.33), (1.63, 2.345), (1.67, 2.365), (1.8, 2.37)],
    beltline=[(1.6, 1.045), (.8, 1.070), (0, 1.085), (-1.0, 1.10), (-2.0, 1.115), (-2.3, 1.13)], bars=rows(.68, .785, 4, .44, .009) + rows(.325, .53, 6, .62, .009), rungs=[(x, .31, .55) for x in (.08, .24, .40, .56)], frames=[([(0, .828), (.25, .824), (.475, .812)], .014, "CHROME")], grid=cage(2.56, [.20, .27, .34, .41, .48, .55, .62, .70, .78, .85, .92, .98, 1.03, 1.08], (0, .14, .28, .42, .56, .7, .82, .9, 1.2), 96)); MINIVAN.update(green=[(1.95, .86), (1.75, 1.01), (1.55, 1.14), (1.3, 1.295), (1.05, 1.435), (.8, 1.555), (.6, 1.634), (.35, 1.698), (0, 1.734), (-.5, 1.742), (-1.1, 1.726), (-1.7, 1.692), (-2.1, 1.660), (-2.3, 1.638), (-2.7, 1.56)]); MINIVAN["relief"] = presses(MINIVAN["intakes"], number(MINIVAN["prz"]))
class Pickup(Auto, C.Pickup):
    MATS = dict(Auto.MATS, cover=("SASH", (24, 24, 26)), bed="CARPAINT")
    def cuts(s, sh):
        Auto.cuts(s, sh); S = lambda P: P[:, 0]; X = lambda P: np.abs(P[:, 1]); Z = lambda P: P[:, 2]
        if L.Q == 0:
            sh.cut(lambda P: smax(smax(X(P) - .80, S(P) + 1.32, .03), -2.78 - S(P), .03), "cover", labels=("body",), where=lambda c, n: (n[:, 2] > .6) & (c[:, 0] < -1.2)); sh.cut(lambda P: S(P) + 1.215, None, labels=("body",), where=lambda c, n: (np.abs(c[:, 0] + 1.2) < .3) & (c[:, 2] > .5)); c = sh.V[sh.F].mean(1); sh.lab[(sh.lab == 0) & (c[:, 0] < -1.215) & (c[:, 2] > .5)] = sh.lid("bed")
        return sh
PICKUP = dict(C.PICKUP, **{k: SUVL[k] for k in "lines haunch hcrease recess prec fpow rpow kf kr kh kg tw hol s1 s2 tum tumc domeh tuck".split()})
PICKUP.update(gcrown=.10, belly=(.012, .024), cornf=.22, cornr=.12, emblem=(.90, 1.10), R=.402, arch=.462, rim=.262, wstyle=3, fsweep=.27, rsweep=.12, hcrown=.05, hbow=.06, taper_f=.0,
    flank=[(-3.2, .94), (-2.9, .972), (-1.78, 1.000), (-.6, .990), (.4, .988), (1.2, .992), (1.88, 1.000), (2.35, .982), (2.7, .94), (3.2, .85)], shoulder=[(3.2, 1.075), (1.88, 1.105), (.6, 1.115), (-1.78, 1.135), (-3.2, 1.145)], lower=[(2.2, .55), (1.0, .56), (-1.0, .58), (-2.2, .59)], dome=[(3.0, .50), (2.3, .64), (1.6, .74)],
    beltline=[(1.5, 1.235), (.6, 1.255), (0, 1.265), (-.9, 1.28)], bars=rows(.735, 1.07, 6, .565, .020), rungs=[(x, .71, 1.09) for x in (.10, .30, .48)], frames=[([(0, 1.128), (.3, 1.124), (.60, 1.112)], .028, "CHROME"), ([(0, .905), (.3, .903), (.60, .898)], .040, "CHROME")], grid=cage(2.94, [.32, .40, .48, .56, .64, .72, .80, .88, .96, 1.04, 1.11, 1.17, 1.22, 1.26], (0, .14, .28, .42, .56, .7, .82, .92, 1.22), 104)); PICKUP["relief"] = presses(PICKUP["intakes"], number(PICKUP["prz"]))
# ---- faces: each kind has its own nose. hood: bonnet along the middle line, front: the middle line of the nose, fsweep: how far the corners lie behind it, seen from above; outlines (x, z) as seen from straight ahead
NO = [(.3, .1), (1.1, .1)]      # no light strip along the foot of the lamp
FACE = dict(
    # low and pointed: the bonnet runs over into the bumper, slim lamps drawn far back into the wing, a slit, a wide low mouth
    SEDAN=dict(wstyle=2, emb='wing', hood=[(2.62, .50), (2.48, .598), (2.36, .672), (2.2, .742), (2.0, .802), (1.7, .868), (1.4, .918), (1.15, .952), (.9, .975), (0, 1.0), (-1.2, 1.035), (-1.65, 1.082), (-1.95, 1.105), (-2.2, 1.118), (-2.32, 1.122), (-2.4, 1.105), (-2.6, .98)],
        front=[(.10, 2.22), (.17, 2.33), (.21, 2.372), (.30, 2.400), (.42, 2.424), (.50, 2.432), (.56, 2.428), (.62, 2.402), (.68, 2.335), (.74, 2.22), (.84, 1.98)], shoulder=[(2.6, .60), (2.0, .738), (1.44, .796), (.6, .830), (-.4, .860), (-1.39, .892), (-2.0, .918), (-2.6, .935)], fsweep=.46, cornf=.30, kf=.075, hbow=.13, hoodf=2.34,
        head=[(.47, .592), (.66, .580), (.94, .642), (.94, .752), (.80, .726), (.51, .654)], heads=1.70, tip=(.735, 1.1), drl=[(.44, .604), (.66, .593), (.94, .656)], eyes=[(.655, .624), (.775, .656)], eyer=.023, emblem=(.648, .955), pfz=.462,
        intakes=[([(-.1, .572), (.38, .572), (.440, .590), (.41, .606), (-.1, .608)], "grille"), ([(-.1, .262), (.50, .262), (.70, .300), (.800, .392), (.775, .428), (.69, .372), (.56, .345), (-.1, .345)], "grille")], bars=[(.590, .40, .005, "CHROME")] + rows(.283, .325, 3, .54, .007), rungs=[], frames=[]),
    # electric: no grille, a strip of light from lamp to lamp, a short high nose
    HATCH=dict(wstyle=5, emb='plaque', hood=[(2.3, .62), (2.17, .745), (2.06, .822), (1.9, .880), (1.6, .930), (1.3, .960), (1.0, .980), (.9, .984), (0, 1.0), (-1.2, 1.02), (-2.3, 1.02)],
        front=[(.10, 1.93), (.17, 2.03), (.21, 2.070), (.30, 2.098), (.44, 2.122), (.55, 2.131), (.64, 2.124), (.72, 2.095), (.79, 2.03), (.86, 1.91), (.94, 1.74)], fsweep=.42, cornf=.32, kf=.08, hbow=.14, hoodf=2.00,
        head=[(.50, .708), (.64, .664), (.90, .690), (.90, .838), (.74, .836), (.54, .786)], heads=1.56, tip=(.80, .7), drl=NO, eyes=[(.635, .735), (.745, .755)], eyer=.030, emblem=(.655, .92), pfz=.500,
        intakes=[([(-.1, .262), (.335, .262), (.350, .278), (.350, .322), (.335, .338), (-.1, .342)], "grille"), ([(.560, .280), (.655, .300), (.665, .420), (.640, .428), (.600, .345)], "grille"), ([(-.1, .752), (.30, .748), (.505, .738), (.505, .752), (.30, .763), (-.1, .767)], "drl")], bars=rows(.282, .322, 2, .33, .009), rungs=[], frames=[]),
    # ten and more years old: big almond lamps, a small bright grille, a bumper that stands out
    SEDANB=dict(wstyle=4, emb='oval', front=[(.10, 2.20), (.17, 2.31), (.22, 2.368), (.32, 2.402), (.44, 2.428), (.52, 2.440), (.575, 2.438), (.605, 2.412), (.68, 2.375), (.75, 2.31), (.82, 2.19), (.90, 2.02)], hood=[(2.62, .56), (2.46, .672), (2.32, .748), (2.1, .815), (1.8, .872), (1.5, .910), (1.2, .942), (.9, .957), (0, .96), (-1.2, .99), (-1.65, 1.045), (-2.0, 1.068), (-2.28, 1.07), (-2.4, 1.075), (-2.6, 1.02)], fsweep=.44, cornf=.34, kf=.075, hbow=.15, hoodf=2.28,
        head=[(.43, .665), (.62, .612), (.94, .655), (.94, .790), (.72, .772), (.47, .722)], heads=1.84, tip=(.75, .8), drl=NO, eyes=[(.595, .688), (.735, .710)], eyer=.036, emblem=(.655, .95), pfz=.495,
        intakes=[([(-.1, .616), (.22, .616), (.285, .650), (.265, .694), (-.1, .706)], "grille"), ([(-.1, .285), (.245, .285), (.270, .310), (.262, .388), (-.1, .394)], "grille"), ([(.345, .290), (.600, .300), (.625, .322), (.590, .372), (.345, .388)], "grille")], bars=rows(.632, .688, 3, .235, .007, "CHROME") + rows(.310, .368, 2, .245, .010), rungs=[], frames=[([(0, .712), (.15, .708), (.27, .698)], .010, "CHROME"), ([(0, .611), (.22, .611), (.288, .648)], .007, "CHROME")]),
    # split lamps: a thin strip high up, the lamp itself low in the corner; the grille hangs between the strips
    SUV=dict(wstyle=0, emb='diamond', hood=[(2.5, .80), (2.36, .902), (2.25, .955), (2.1, 1.002), (1.9, 1.037), (1.6, 1.067), (1.3, 1.088), (1.05, 1.105), (.8, 1.115), (0, 1.12), (-1.2, 1.13), (-2.4, 1.13)],
        front=[(.15, 2.12), (.22, 2.205), (.29, 2.245), (.40, 2.268), (.56, 2.290), (.68, 2.301), (.78, 2.294), (.86, 2.262), (.93, 2.195), (.99, 2.09), (1.06, 1.93)], fsweep=.42, cornf=.32, kf=.085, hbow=.13, hoodf=2.17,
        head=[(.665, .648), (.80, .632), (.885, .660), (.905, .752), (.84, .782), (.685, .760)], heads=1.84, drl=NO, eyes=[(.735, .706), (.825, .708)], eyer=.030, emblem=(.80, 1.02), pfz=.605,
        intakes=[([(-.1, .705), (.27, .705), (.385, .785), (.450, .876), (-.1, .892)], "grille"), ([(-.1, .425), (.36, .425), (.40, .440), (.585, .545), (.56, .562), (.36, .505), (-.1, .505)], "grille"), ([(-.1, .300), (.30, .300), (.42, .398), (-.1, .398)], "skid"), ([(.445, .862), (.70, .872), (.95, .925), (.95, .958), (.70, .902), (.455, .890)], "drl")], bars=rows(.730, .870, 6, lambda z: .27 if z < .75 else .33 if z < .79 else .39, .008) + rows(.445, .488, 2, .37, .009), rungs=[(x, .715, .885) for x in (.08, .20)], frames=[([(0, .898), (.2, .894), (.36, .888), (.448, .880)], .010, "CHROME")]),
    # older one: round-cornered lamps, two broad bars, fog lamps in the bumper
    SUVB=dict(wstyle=3, emb='disc', hood=[(2.5, .84), (2.36, .955), (2.2, 1.018), (2.0, 1.050), (1.7, 1.070), (1.4, 1.085), (1.1, 1.10), (.8, 1.11), (0, 1.11), (-1.2, 1.12), (-2.4, 1.12)], front=[(.15, 2.10), (.24, 2.21), (.32, 2.262), (.44, 2.288), (.58, 2.302), (.66, 2.300), (.70, 2.275), (.80, 2.262), (.90, 2.235), (.98, 2.17), (1.05, 2.05), (1.12, 1.90)], fsweep=.36, cornf=.34, kf=.10, hbow=.12, hoodf=2.13,
        head=[(.50, .775), (.60, .750), (.96, .765), (.97, .945), (.78, .950), (.53, .915)], heads=1.80, tip=(.86, .4), drl=NO, eyes=[(.625, .845), (.770, .855)], eyer=.040, emblem=(.820, 1.02), pfz=.610,
        intakes=[([(-.1, .735), (.36, .735), (.415, .775), (.415, .880), (-.1, .896)], "grille"), ([(-.1, .405), (.555, .405), (.575, .425), (.575, .470), (.555, .490), (-.1, .492)], "grille"), ([(.690, .520), (.775, .525), (.800, .570), (.770, .615), (.695, .605)], "vent")], bars=[(.790, .385, .026, "CHROME"), (.848, .385, .026, "CHROME")] + rows(.430, .468, 2, .55, .010), rungs=[], frames=[([(0, .903), (.2, .899), (.39, .890)], .012, "CHROME")]),
    # upright, the only square one; its edges are round all the same
    SUVL=dict(wstyle=8, emb='square', kh=.095, kg=.10, hcrown=.075, domeh=.016, front=[(.2, 2.42), (.27, 2.535), (.33, 2.585), (.44, 2.614), (.60, 2.644), (.70, 2.658), (.82, 2.660), (.98, 2.645), (1.07, 2.605), (1.14, 2.525), (1.20, 2.41), (1.28, 2.25)], fsweep=.27, cornf=.36, kf=.12, hbow=.08, hoodf=2.50,
        head=[(.655, .955), (.880, .938), (.925, .950), (.932, 1.066), (.89, 1.094), (.655, 1.090)], heads=2.14, drl=NO, eyes=[(.712, 1.010), (.802, 1.006)], eyer=.034, eyeback=.040, emblem=(.915, 1.14), pfz=.640,
        intakes=[([(-.1, .755), (.54, .755), (.580, .790), (.580, 1.065), (-.1, 1.082)], "grille"), ([(-.1, .440), (.86, .452), (.925, .475), (.925, .560), (.885, .572), (.800, .520), (-.1, .520)], "grille"), ([(-.1, .330), (.42, .330), (.50, .405), (-.1, .410)], "skid")], bars=rows(.790, 1.045, 6, .545, .015, "CHROME") + [(.482, .84, .012, "CHROME")], rungs=[(x, .765, 1.07) for x in (.18, .36)], frames=[([(0, 1.092), (.3, 1.086), (.585, 1.072)], .016, "CHROME")]),
    # soft and round: a small slot above, the large mouth below
    TAXI=dict(wstyle=1, emb='drop', hood=[(2.5, .80), (2.36, .912), (2.25, .968), (2.1, 1.012), (1.9, 1.043), (1.6, 1.069), (1.3, 1.088), (1.05, 1.105), (.8, 1.115), (0, 1.12), (-1.2, 1.13), (-2.4, 1.13)], front=[(.15, 2.12), (.22, 2.215), (.29, 2.262), (.42, 2.292), (.54, 2.303), (.64, 2.300), (.74, 2.280), (.83, 2.240), (.91, 2.165), (.98, 2.05), (1.06, 1.89)], fsweep=.46, cornf=.36, kf=.10, hbow=.15, hoodf=2.14,
        head=[(.545, .838), (.640, .770), (.95, .790), (.95, .965), (.82, .975), (.60, .925)], heads=1.72, tip=(.89, .5), drl=NO, eyes=[(.665, .850), (.785, .868)], eyer=.030, emblem=(.905, 1.02), pfz=.755,
        intakes=[([(-.1, .390), (.50, .390), (.585, .430), (.440, .640), (.38, .665), (-.1, .680)], "grille"), ([(-.1, .842), (.30, .838), (.525, .826), (.525, .840), (.30, .853), (-.1, .857)], "skid")], bars=rows(.420, .645, 7, lambda z: .50 if z < .5 else .43 if z < .6 else .38, .009), rungs=[(x, .40, .66) for x in (.08, .20, .32)], frames=[]),
    # bonnet and windscreen in nearly one line, a short sloping nose, long lamps
    MINIVAN=dict(wstyle=7, emb='shield', hood=[(2.8, .58), (2.62, .715), (2.5, .795), (2.34, .880), (2.1, .972), (1.85, 1.045), (1.6, 1.102), (1.3, 1.137), (0, 1.14), (-1.2, 1.14), (-2.7, 1.14)], front=[(.12, 2.35), (.19, 2.455), (.24, 2.50), (.34, 2.532), (.46, 2.555), (.55, 2.560), (.62, 2.546), (.69, 2.500), (.76, 2.415), (.84, 2.28), (.94, 2.08)], shoulder=[(2.8, .70), (2.2, .845), (1.56, .925), (.6, .958), (-.4, .978), (-1.5, .998), (-2.8, 1.015)], fsweep=.48, cornf=.36, kf=.09, hbow=.13, hoodf=2.40,
        head=[(.50, .690), (.66, .672), (1.0, .792), (1.0, .925), (.86, .880), (.54, .748)], heads=1.80, tip=(.90, 1.0), drl=[(.47, .702), (.66, .686), (1.0, .808)], eyes=[(.670, .724), (.790, .772)], eyer=.025, emblem=(.690, 1.03), pfz=.470,
        intakes=[([(-.1, .315), (.50, .315), (.660, .370), (.40, .590), (-.1, .605)], "grille")], bars=rows(.345, .575, 6, lambda z: .56 if z < .42 else .46 if z < .5 else .40, .009), rungs=[(x, .33, .59) for x in (.10, .28)], frames=[([(0, .612), (.2, .609), (.40, .597), (.53, .495), (.672, .372)], .012, "CHROME")]),
    # tall: a broad bar right across, light in the shape of a C round the lamp
    PICKUP=dict(wstyle=6, emb='plaque', kh=.090, kg=.10, hcrown=.070, domeh=.018, front=[(.22, 2.74), (.30, 2.84), (.38, 2.885), (.52, 2.915), (.68, 2.935), (.80, 2.940), (.95, 2.930), (1.05, 2.900), (1.12, 2.840), (1.18, 2.74), (1.26, 2.58)], fsweep=.27, cornf=.30, kf=.10, hbow=.08, hoodf=2.77,
        head=[(.715, .905), (.915, .905), (.935, .925), (.935, 1.035), (.915, 1.05), (.715, 1.05)], heads=2.46, drl=NO, eyes=[(.775, .978), (.865, .978)], eyer=.034, emblem=(.925, 1.10), pfz=.570,
        intakes=[([(-.1, .735), (.585, .735), (.610, .765), (.610, 1.070), (-.1, 1.085)], "grille"), ([(-.1, .335), (.46, .335), (.50, .400), (-.1, .405)], "grille"), ([(-.1, .455), (.985, .470), (.985, .650), (.93, .672), (-.1, .680)], "skid"), ([(.700, .508), (.830, .512), (.835, .600), (.700, .600)], "vent"), ([(.655, 1.090), (.965, 1.090), (.975, 1.066), (.683, 1.066), (.683, .889), (.975, .889), (.965, .865), (.655, .865)], "drl")], bars=rows(.765, .845, 3, .575, .012) + rows(.995, 1.055, 2, .575, .012) + [], rungs=[], frames=[([(0, .925), (.3, .922), (.606, .915)], .105, "CARPAINT"), ([(0, 1.095), (.3, 1.090), (.612, 1.076)], .014, "CHROME")]))
for k, v in FACE.items(): r = globals()[k]; r.update(v, FACE=k); r["relief"] = presses(r["intakes"], number(r["prz"])) + ([([(-.1, .20), (.56, .20), (.64, .30), (.56, .375), (-.1, .375)], .016, .02, -1)] if k == "SEDAN" else [])
T = {k: dict(C.CD, fn=c(**r)) for k, (c, r) in dict(car_sedan=(Auto, SEDAN), car_suv=(Auto, SUV), car_taxi=(Auto, TAXI), car_hatch=(Auto, HATCH), car_sedan_b=(Auto, SEDANB), car_suv_b=(Auto, SUVB), car_suvl=(Auto, SUVL), car_minivan=(Minivan, MINIVAN), car_pickup=(Pickup, PICKUP)).items()}
if __name__ == "__main__":
    if os.environ.get("STREET_PAINT"): L.SHOW["CARPAINT"] = tuple((int(v) / 255) ** 2.2 for v in os.environ["STREET_PAINT"].split(","))
    L.run(T)
