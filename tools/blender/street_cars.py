"""Vehicles.  blender -b --python tools/blender/street_cars.py -- OUTDIR [names]      model front is -y, origin on the ground at the centre"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
from street_body import Shell, smax, smin, step, curve, sdpoly
CP = "CARPAINT"; CG = "CARGLASS"; RB = "RUBBER"; PL = ("SASH", (34, 35, 37)); GLS = ("SASH", (12, 12, 13)); TRM = ("SASH", (18, 18, 20)); AL = "ALU"

# ---- wheels --------------------------------------------------------------------------------------------------------
def wheel(b, R=.335, w=.215, rr=.232, style=0, rim=("ALU", (225, 226, 230)), hub=None):
    """outer face toward local +z, centred on the tyre"""
    n = (24, 14, 8)[L.Q]; h = w / 2; q0 = L.Q == 0
    if L.Q == 2: b.lathe([(0, -h), (R * .97, -h), (R, 0), (R * .97, h), (rr, h), (0, h * .6)], n, RB, exact=True, tol=0); b.lathe([(rr * .97, h * 1.0), (0, h * .66)], n, ("ALU", (120, 122, 126)), exact=True, tol=0); return
    ty = [(rr - .004, -h * .82), (R - .05, -h), (R - .015, -h * .92), (R, -h * .7), (R, h * .7), (R - .015, h * .92), (R - .05, h), (rr + .02, h * .98), (rr - .004, h * .86)]
    b.lathe(ty if q0 else [ty[i] for i in (0, 1, 3, 4, 6, 8)], n, RB, exact=True, tol=0)
    b.lathe([(rr - .004, h * .86), (rr + .006, h * .9), (rr + .002, h * .8), (rr - .022, h * .66), (rr - .03, -h * .6)] if q0 else [(rr, h * .88), (rr - .025, h * .6), (rr - .03, -h * .5)], n, rim, exact=True, tol=0)      # rim lip and barrel, seen from inside
    b.lathe([(rr - .028, -h * .36), (0, -h * .32)], n, "DARK", exact=True, tol=0)
    if q0: b.lathe([(0, h * .02), (.145, h * .02), (.145, -h * .1)][::-1], 14, ("SASH", (120, 122, 124)), exact=True, tol=0)
    zf = h * .62; hubr = .062
    k = (5, 5, 10, 6)[style]
    if style in (0, 1):       # twin or single tapering spokes, dished toward the hub
        for i in range(k):
            with b.at(rz=360 / k * i):
                for sg in ((-1, 1) if style == 0 else (0,)):
                    y0, y1 = sg * .018, sg * (.052 if style == 0 else 0); w0, w1 = (.011, .013) if style == 0 else (.032, .024); r0, r1 = .045, rr - .012; z0, z1 = zf - .012, zf + .006; t = .026
                    v = [(r0, y0 - w0, z0 - t), (r0, y0 + w0, z0 - t), (r0, y0 + w0 * .8, z0), (r0, y0 - w0 * .8, z0), (r1, y1 - w1, z1 - t), (r1, y1 + w1, z1 - t), (r1, y1 + w1 * .8, z1), (r1, y1 - w1 * .8, z1)]; b.add(v, [(3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], rim)
                    if style == 1 and q0: zs = lambda r: z0 + (z1 - z0) * (r - r0) / (r1 - r0) + .003; b.add([(r0 + .03, -.006, zs(r0 + .03)), (r1 - .03, -.004, zs(r1 - .03)), (r1 - .03, .004, zs(r1 - .03)), (r0 + .03, .006, zs(r0 + .03))], [(0, 1, 2, 3)], TRM)
    elif style == 2:          # ten spoke
        for i in range(k):
            with b.at(rz=36 * i): v = [(.045, -.012, zf - .03), (.045, .012, zf - .03), (.045, .009, zf - .01), (.045, -.009, zf - .01), (rr - .012, -.014, zf - .02), (rr - .012, .014, zf - .02), (rr - .012, .01, zf + .006), (rr - .012, -.01, zf + .006)]; b.add(v, [(3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], rim)
    else:                     # steel disc with vents (van, bus)
        b.lathe([(rr - .03, h * .4), (rr - .05, zf - .03), (rr * .66, zf), (rr * .5, zf - .012), (0, zf - .012)], n, rim, exact=True, tol=0)
        for i in range(8 if q0 else 0):
            a = 2 * pi * i / 8
            with b.at(.78 * rr * cos(a), .78 * rr * sin(a), zf - .012, rz=math.degrees(a), ry=-20): b.face([(.012 * cos(t), .022 * sin(t)) for t in [2 * pi * j / 8 for j in range(8)]], "DARK", .012)
    b.lathe([(hubr, zf - .035), (hubr, zf - .012), (hubr - .008, zf - .004), (.034, zf - .002), (.031, zf + .003), (0, zf + .005)], 12 if q0 else 8, hub or rim, exact=True, tol=0)
    if q0:
        for i in range(5):
            a = 2 * pi * (i + .5) / 5
            with b.at(.047 * cos(a), .047 * sin(a), 0): b.lathe([(.0075, zf - .012), (.0075, zf + .003), (0, zf + .0035)], 6, ("SASH", (90, 92, 94)), exact=True, tol=0)

def plate(b, x, y, z, front=True, txt="KRW 4817", tilt=0):
    """NY-size licence plate standing on the y plane"""
    with b.at(x, y, z, rx=90 + tilt if front else 90 - tilt, rz=0 if front else 180):
        b.box((-.153, -.077, -.004), (.153, .077, .003), ("SIGN", (238, 238, 232)))
        if L.Q == 0:
            for q in ((-.147, .05, .147, .071), (-.147, -.071, .147, -.058)): b.add([(q[0], q[1], .0038), (q[2], q[1], .0038), (q[2], q[3], .0038), (q[0], q[3], .0038)], [(0, 1, 2, 3)], ("SIGN", (28, 48, 104)))
            with b.at(0, -.004): b.text(txt, .08, ("SIGN", (28, 48, 104)), z=.0045, bold=True, sx=.72)
        elif L.Q == 1: b.add([(-.11, -.03, .0045), (.11, -.03, .0045), (.11, .03, .0045), (-.11, .03, .0045)], [(0, 1, 2, 3)], ("SIGN", (120, 132, 160)))

def seats(b, rows, z=.52, w=.5, back=.62):
    """simple cloth seats: list of (y of the hip point, x centres)"""
    C = ("FABRIC", (58, 58, 62))
    for y, xs in rows:
        for x in xs:
            b.box((x - w / 2, y - .42, z - .2), (x + w / 2, y + .08, z), C)
            with b.at(x, y + .06, z - .06, rx=-16): b.box((-w / 2, -.06, 0), (w / 2, .06, back), C); b.box((-.13, -.05, back + .03), (.13, .05, back + .2), C)

class Car:
    """body recipe shared by the passenger cars; every number is a designer's curve in metres"""
    def __init__(s, **k): s.__dict__.update(k); s.build_field()
    def build_field(s):
        s.HT, s.GT, s.HZ, s.FR, s.RR, s.ZB = (curve(p, sm) for p, sm in ((s.hood, .05), (s.green, .06), (s.side, .02), (s.front, .025), (s.rear, .025), (s.under, .05)))
    def ht(s, S, X): return s.HT(S + s.hbow * X * X) - s.hcrown * X * X + s.hcrease * np.exp(-np.abs(np.sqrt((X - s.hcx(S)) ** 2 + 1.5e-5)) / .05)
    hcx = staticmethod(lambda S: .56 + .05 * (2 - S))
    def gs(s, S, X): b = step(S, -.6, .2); return S + X * X * (s.wbow * b - s.rbow * (1 - b))
    def gt(s, S, X): return s.GT(s.gs(S, X)) - s.gcrown * X * X
    def top(s, S, X=0.): S = np.asarray(S, float); X = np.zeros_like(S) + X; return s.ht(S, X) if s.mode == 1 else s.gt(S, X) if s.mode == 2 else smax(s.ht(S, X), s.gt(S, X), .02)
    mode = 0
    def creased(s, V, C):
        out = []
        for s.mode in (1, 2): out.append(s.sh.normal(V, .008))
        s.mode = 0; out.append(s.sh.normal(V, .012)); d = s.gt(C[:, 0], C[:, 1]) - s.ht(C[:, 0], C[:, 1]); return out, np.where((np.abs(s.sh.normal(C)[:, 1]) > .62) | (np.abs(d) > .16), 2, (d > 0).astype(int))
    def half(s, S, Z):
        h = s.HZ(Z - s.tilt * S); e = np.abs(S) / s.L2; h = h * (1 - s.pinch * e ** 3)
        up = step(Z, s.belt - .06, s.belt + .22); h = h - up * (s.taper_r * step(-S, .5, 1.9) + s.taper_f * step(S, .2, 1.2))
        for w in (s.wf, s.wr): r = np.hypot(S - w, Z - s.R); h = h + s.flare * np.exp(-((r - s.arch - .02) / .075) ** 2) * (Z < 1.3)
        mid = step(S, s.wr + .35, s.wr + .75) * (1 - step(S, s.wf - .75, s.wf - .35)); h = h - s.scallop * np.exp(-((Z - .43 - .03 * (S < 9) * (S - .1)) / .085) ** 2) * mid
        z0 = s.crz + s.crt * S; d = Z - z0; h = h + s.crease * np.exp(-np.sqrt(d * d + 3e-5) / .055) * step(np.abs(S), s.L2 + .15, s.L2 - .5); return h
    def field(s, P):
        S, X, Z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; T = s.top(S, X); sl = (s.top(S + .01, X) - s.top(S - .01, X)) / .02; a = (Z - T) / np.sqrt(1 + sl * sl); b = X - s.half(S, Z)
        k = s.kh + (s.kg - s.kh) * step(Z, s.belt, s.belt + .2); f = smax(a, b, k); fr = S - (s.FR(Z) - s.fsweep * (X / s.W2) ** s.fpow); rr = -S - (s.RR(Z) - s.rsweep * (X / s.W2) ** s.rpow)
        f = smax(f, fr * .94, s.kf); f = smax(f, rr * .94, s.kr); return smax(f, s.ZB(S) - Z, .05)
    def rbase(s, P): return np.full(len(P), s.rwz) if s.hatch else s.ht(P[:, 0], np.abs(P[:, 1])) + .015
    # ---- outlines used for cutting; all take (n, 3) points
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; low = lambda P: s.top(S(P), X(P)) - Z(P)
        arch = lambda w: (lambda P: np.maximum(np.hypot(S(P) - w, Z(P) - s.R) - s.arch, s.wellx - X(P)))
        for w in (s.wf, s.wr): sh.cut(arch(w), "hole", where=lambda c, n: (np.abs(c[:, 0] - w) < .7) & (c[:, 2] < 1.1))
        side = lambda c, n: (n[:, 1] > .45) & (c[:, 2] > s.belt - .2)
        belt = curve(s.beltline, .03); cp = curve(s.cpillar, .02); dlo = lambda P, m=0.: smax(smax(belt(S(P)) + m - Z(P), s.rail + m - low(P), .05), smax(cp(Z(P)) + m * 1.2 - S(P), S(P) - s.dlof + m, .02), .05)
        if s.dltop: d0 = dlo; dlo = lambda P, m=0.: smax(d0(P, m), Z(P) - s.dltop + m, .06)
        if Q < 2:
            sh.cut(lambda P: dlo(P, -.0), "trim", where=side); sh.cut(lambda P: dlo(P, .016), "glass", ("trim",))
        else: sh.cut(lambda P: dlo(P, .01), "glass", where=side)
        ws = lambda P, m=0.: smax(smax(.062 + m - (s.half(S(P), Z(P)) - X(P)), s.header + m - s.gs(S(P), X(P)), .07), s.ht(S(P), X(P)) + .012 + m - Z(P), .05)
        sh.cut(lambda P: ws(P, 0), "wtrim" if Q < 2 else "wglass", where=lambda c, n: (c[:, 0] > .05) & (n[:, 2] > .3) & (c[:, 2] > s.belt - .12))
        if Q < 2: sh.cut(lambda P: ws(P, .014), "wglass", ("wtrim",))
        if Q < 2: sh.cut(lambda P: s.ht(S(P), X(P)) - s.gt(S(P), X(P)) + .0015, "cowl", where=lambda c, n: (c[:, 0] > .3) & (n[:, 2] > .2) & (c[:, 1] < s.cowlx) & (np.abs(s.ht(c[:, 0], c[:, 1]) - c[:, 2]) < .035))
        rw = lambda P, m=0.: smax(smax(s.rwside + m - (s.half(S(P), Z(P)) - X(P)), (Z(P) + .05 * X(P) ** 2 - s.rhz if s.hatch else s.gs(S(P), X(P)) - s.rheader) + m, .07), s.rbase(P) + m - Z(P), .05)
        if s.rwpoly and Q == 0: sh.refine(.13, where=lambda c, n: (c[:, 0] < -2) & (sdpoly(c[:, 1], c[:, 2], s.rwpoly) < .06), it=3)
        if s.rwpoly: rw = lambda P, m=0.: sdpoly(X(P), Z(P), s.rwpoly, .02 - m)
        sh.cut(lambda P: rw(P), "rtrim" if Q < 2 else "rglass", where=lambda c, n: (c[:, 0] < -.6) & ((n[:, 2] > .25) | (n[:, 0] < -.5)) & (c[:, 2] > s.belt - .12))
        if Q < 2: sh.cut(lambda P: rw(P, .014), "rglass", ("rtrim",))
        s.lamps(sh)
        if Q < 2:
            ap = lambda P: step(-S(P), s.L2 - .75, s.L2 - .3) * (s.apron + .06 * (1 - step(X(P), .5, .72))); sh.cut(lambda P: Z(P) - s.ZB(S(P)) - s.sill - ap(P), "sill")
        if s.cladding and Q < 2:
            for w in (s.wf, s.wr): sh.cut(lambda P: np.hypot(S(P) - w, Z(P) - s.R) - s.arch - .055, "clad", labels=("body", "sill"), where=lambda c, n: (np.abs(c[:, 0] - w) < .7) & (n[:, 1] > .2))
        if Q == 0:
            # bonnet, doors, boot lid, bumpers
            xh = curve(s.bonnet, .05); sh.cut(lambda P: smax(smax(X(P) - xh(S(P)), S(P) + s.hbow * X(P) ** 2 - s.hoodf, .08), s.cowl - s.gs(S(P), X(P)), .03), "bonnet", where=lambda c, n: (c[:, 0] > .8) & (n[:, 2] > .25))
            if isinstance(s, Van): sh.cut(lambda P: Z(P) - s.fbz - (.3 * step(S(P), s.fbs, s.fbs + .2)), "fbump", where=lambda c, n: c[:, 0] > s.wf); sh.cut(lambda P: Z(P) - s.rbz, "rbump", where=lambda c, n: c[:, 0] < s.wr); return sh
            rd = curve(s.reardoor, .03); sh.cut(lambda P: smax(smax(s.ZB(S(P)) + s.sill + .035 - Z(P), .024 - low(P), .03), smax(smax(S(P) - s.doorf, rd(Z(P)) - S(P), .03), s.arch + .05 - np.hypot(S(P) - s.wr, Z(P) - s.R), .04), .05), "door", where=lambda c, n: (n[:, 1] > .3) & (c[:, 0] < s.doorf + .3) & (c[:, 0] > s.wr - .3))
            sp = lambda P: S(P) - s.bpost - .06 * np.maximum(0, Z(P) - s.belt); sh.cut(sp, "door2", ("door",)); sh.cut(lambda P: sp(P) - .038, "glass2", ("glass",)); sh.cut(lambda P: -.038 - sp(P), "post", ("glass2",))
            if s.qpost: sh.cut(lambda P: S(P) - rd(Z(P)) - .075, "glass3", ("glass2",)); sh.cut(lambda P: rd(Z(P)) + .03 - S(P), "post", ("glass3",))
            sh.cut(lambda P: smax(smax(X(P) - (s.bootx + (s.half(S(P), Z(P)) - .05 - s.bootx) * step(Z(P), s.belt - .08, s.belt + .1) if s.hatch else s.bootx), s.bootz - Z(P), .06), s.gs(S(P), X(P)) - s.bootf, .04), "boot", labels=("body",), where=lambda c, n: (c[:, 0] < -1.) & ((n[:, 0] < -.12) | (n[:, 2] > .45)) & (c[:, 2] < s.belt + .13 if not s.hatch else True))
            sh.cut(lambda P: Z(P) - s.fbz - (.3 * step(S(P), s.fbs, s.fbs + .2)), "fbump", where=lambda c, n: c[:, 0] > s.wf)
            sh.cut(lambda P: Z(P) - s.rbz, "rbump", where=lambda c, n: c[:, 0] < s.wr)
        return sh
    def lamps(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; fr = lambda c, n: (c[:, 0] > s.wf + .2) & (n[:, 0] > .05); rr = lambda c, n: (c[:, 0] < s.wr - .2) & (n[:, 0] < -.05)
        if Q == 0:
            for poly, sg, l in [(s.head, 1, .14), (s.tail, -1, s.tailres)] + [(q, 1, .125) for q, _ in s.intakes] + ([(s.prec, -1, .17)] if s.prec else []):
                for r, k in ((.13, 1.6), (.05, 1)): sh.refine(l * k, where=lambda c, n: (sg * c[:, 0] > s.L2 - .62) & (sdpoly(c[:, 1], c[:, 2], poly) < r) & (n[:, 0] * sg > -.1), it=2)
        hl = lambda P: smax(sdpoly(X(P), Z(P), s.head, .012), s.heads - S(P), .02); sh.cut(hl, "head", where=lambda c, n: (c[:, 0] > s.wf + .2) & (n[:, 2] < .9))
        if Q < 2: dr = curve(s.drl, .01); sh.cut(lambda P: Z(P) - dr(X(P)), "drl", ("head",))
        for i, (poly, lab) in enumerate(s.intakes):
            if Q == 0 or i < 2:
                a = np.array(poly); lo, hi = a.min(0), a.max(0)
                if hi[0] - lo[0] > 3 * (hi[1] - lo[1]): sh.cut(lambda P: Z(P) - (lo[1] + hi[1]) / 2, where=lambda c, n: fr(c, n) & (c[:, 1] < hi[0] + .05) & (np.abs(c[:, 2] - (lo[1] + hi[1]) / 2) < .16))
                sh.cut(lambda P: sdpoly(X(P), Z(P), poly, .012), lab, ("body",), where=fr)
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), s.tail, .012), S(P) + s.tails, .02), "tail", where=lambda c, n: (c[:, 0] < s.wr - .2) & (n[:, 2] < .9))
        if Q == 0:
            sh.cut(lambda P: Z(P) - s.reverse[1], "tail2", ("tail",)); sh.cut(lambda P: X(P) - s.reverse[0], "rev", ("tail2",))
        if Q == 0 and s.prec: sh.cut(lambda P: sdpoly(X(P), Z(P), s.prec, .012), "prec", where=rr)
    MATS = dict(track="DARK", trim=TRM, glass=CG, wtrim=GLS, wglass=CG, rtrim=GLS, rglass=CG, post=GLS, cowl=GLS, head=GLS, drl="HEAD", glass2=CG, glass3=CG, tail2="TAIL", grille="DARK", vent=PL, tail="TAIL", rev=("SASH", (214, 214, 214)), diff=PL, sill=PL, clad=PL)
    SEAMS = ("door", "door2", "slide", "track", "bonnet", "boot", "fbump", "rbump", "flap")
    raw = None
    def shell(s):
        """the full cut is made once; every level is a collapsed copy of it, so lamps, glass and arches stay put between levels"""
        q = L.Q
        if s.raw is None: L.Q = 0; sh = s.sh = Shell(s.field); sh.cage(*s.grid, s.top, (s.L2 + .15, s.W2 + .2), (s.L2 - .62, .40), ztc=s.ztc); s.cuts(sh); s.raw = sh; L.Q = q
        sh = s.sh = s.raw.copy()
        if q: sh.merge("body", s.SEAMS); sh.merge("tail", ("tail2", "rev")); sh.merge("head", ("drl",) if q == 2 else ()); sh.merge("glass", ("glass2", "glass3") + (("trim", "post") if q == 2 else ())); sh.merge("wglass", ("wtrim", "cowl") if q == 2 else ()); sh.merge("rglass", ("rtrim",) if q == 2 else ()); sh.merge("body", ("prec",) + (("vent",) if q == 2 and s.novent else ()))
        n0 = len(sh.F); sh.simplify(*((.0022, 2.6, .0015), (.007, 8, .005), (.022, 24, .018))[q]); print("  simplified", n0, len(sh.F))
        g = [("trim", "glass", "glass2", "glass3", "post"), ("wtrim", "wglass", "cowl"), ("rtrim", "rglass"), ("head", "drl"), ("tail", "tail2", "rev"), ("sill", "clad")] + s.flush
        return sh.object(s.MATS, flush=g, holes=("hole",), recess=s.recess if q == 0 else {}, grooves=q == 0, well=dict(at=(s.wf, s.wr), x=s.wellx, z=s.R, lip=.03), lip=PL if s.cladding else None, paint=s.paint, creased=s.creased)
    # ---- everything that is bolted on
    def parts(s):
        b = B(38); q = L.Q; sf = s.sh.surf
        for w in (s.wf, s.wr):
            for sg in (1, -1):
                with b.at(sg * (s.track / 2), -w, s.R, ry=90 * sg, rz=0):
                    with b.at(rz=17 if w > 0 else 40): wheel(b, s.R, s.tw, s.rim, s.wstyle, s.rimc)
        fl = s.FR(.42); plate(b, 0, -(s.sh.surf(1., 0, s.pfz, "s+")[0, 0] + .012), s.pfz, True, s.reg); plate(b, 0, -(s.sh.surf(-1., 0, s.prz, "s-")[0, 0] - .008 + (s.recess.get("prec", 0) if q == 0 and s.prec else 0)), s.prz, False, s.reg)
        if q < 2:
            # grille bars that follow the nose
            for z, x1, h, m in s.bars if q == 0 else s.bars[::2]:
                xs = np.linspace(-x1, x1, 9 if q == 0 else 5); p = sf(1.2, np.abs(xs), z, "s+"); b.tube([(x, -(c[0] - (.012 if q == 0 else -.004)), z) for x, c in zip(xs, p)], 0, 4, m, flat=(.016, h), tol=0)
            # mirrors
            for sg in (1, -1):
                c = sf(s.mir[0], 0, s.mir[1], "x")[0]; x = c[1]; y = -s.mir[0]; z = s.mir[1]
                with b.at(sg * (x + .125), y, z + .045 * s.mirs, sc=(sg, 1, s.mirs)):
                    n = 12 if q == 0 else 7; m = 6 if q == 0 else 3; v = []; f = []
                    for i in range(m + 1):          # housing: rounded box closing toward the front
                        u = i / m; k = (1 - (1 - u) ** 2.4) ** .5 if i else 0; 
                        for j in range(n): a = 2 * pi * j / n; ca, sa = cos(a), sin(a); e = .62; v.append((.112 * k * math.copysign(abs(ca) ** e, ca) + .012 * (1 - k), -.085 + .15 * u - .02 * ca * k * (1 - 0), .068 * k * math.copysign(abs(sa) ** e, sa) * (1 + .12 * ca)))
                    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m) for j in range(n)]; b.add(v, f, s.mirm or s.paint); o = m * n; b.add([(p[0] * .93 + .0, p[1] - .004, p[2] * .9) for p in v[o:]], [tuple(range(n))], CG); b.add(v[o:] + [(p[0] * .93, p[1] - .004, p[2] * .9) for p in v[o:]], [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(n)], TRM)
                    b.box((-.16, -.02, -.075), (-.02, .035, -.045), TRM, .008)
            # door pulls
            for S0, Z0 in s.handles if q == 0 else ():
                for sg in (1, -1):
                    p = sf([S0 - .1, S0 - .07, S0 + .07, S0 + .1], 0, [Z0 + .004, Z0, Z0, Z0 - .004], "x"); b.tube([(sg * (c[1] + e), -c[0], c[2]) for c, e in zip(p, (-.004, .03, .03, -.004))], 0, 4, s.pull or s.paint, flat=(.014, .026), tol=0); uw = ((-.055, -.018), (.055, -.018), (.055, .02), (-.055, .02)); c = sf([S0 + u for u, w in uw], 0, [Z0 + w for u, w in uw], "x")
                    b.add([(sg * (k[1] + .0045), -k[0], k[2]) for k in c], [(0, 1, 2, 3)[::-1] if sg > 0 else (0, 1, 2, 3)], ("SASH", (40, 40, 42)))
        if q == 0:
            for sg, x0 in ((1, .52), (1, -.12)):     # wipers lying on the glass
                xs = np.linspace(x0, x0 - .56, 6); p = [sf(s.wip + .22 * x * x * -1 - .02 * i, abs(x), .7, "z")[0] for i, x in enumerate(xs)]; b.tube([(x, -c[0], c[2] + .014) for x, c in zip(xs, p)], .007, 4, TRM, tol=0)
            c = sf(s.fin, 0, .8, "z")[0]; b.add([(-.02, -s.fin - .07, c[2] - .002), (.02, -s.fin - .07, c[2] - .002), (.026, -s.fin + .08, c[2] - .004), (-.026, -s.fin + .08, c[2] - .004), (0, -s.fin + .09, c[2] + .055), (0, -s.fin + .055, c[2] + .06)], [(1, 0, 5), (2, 1, 5), (2, 5, 4), (0, 3, 5), (3, 4, 5), (3, 2, 4)], s.paint) if s.fin is not None else None
            seats(b, s.seats); b.box((-.68, -s.dash, .55), (.68, -s.dash + .3, .92), ("SASH", (30, 30, 32)))
            with b.at(.36, -s.dash + .42, .86, rx=-68): b.lathe([(.17 + .014 * cos(t), .014 * sin(t)) for t in [2 * pi * i / 5 for i in range(6)]], 14, TRM, exact=True, tol=0); b.box((-.16, -.02, -.01), (.16, .02, .01), TRM)
            b.box((-.7, -s.wf + .5, .24), (.7, -s.wr - .3, .3), ("SASH", (28, 28, 30)))
            for x, z in s.eyes:         # projector lenses set into the dark lamp glass
                for sg in (1, -1):
                    c = sf(1.2, x, z, "s+"); n = s.sh.normal(c)[0]; c = c[0]; d = Vector((sg * n[1], -n[0], n[2])); r = d.to_track_quat("Z", "X").to_matrix().to_4x4(); o = b.T; b.T = Matrix.Translation((sg * c[1], -c[0], c[2])) @ r; b.lathe([(s.eyer * 1.25, .001), (s.eyer * 1.2, .004), (s.eyer * .98, .003)], 14, "CHROME", tol=0); b.lathe([(s.eyer, .003), (s.eyer * .6, .0065), (0, .008)], 12, "HEAD", tol=0); b.T = o
        elif s.eyes:                # lit lenses for the far levels, so headlights do not vanish at night
            for sg in (1, -1):
                x0, x1 = s.eyes[0][0] - s.eyer * 1.3, s.eyes[-1][0] + s.eyer * 1.3; zz = (s.eyes[0][1] - s.eyer, s.eyes[-1][1] - s.eyer, s.eyes[-1][1] + s.eyer, s.eyes[0][1] + s.eyer); p = np.concatenate([sf(1.2, x, z, "s+") for x, z in zip((x0, x1, x1, x0), zz)])
                b.add([(sg * c[1], -c[0] - .012, c[2]) for c in p], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], "HEAD")
        if s.extra: s.extra(s, b)
        return b
    def __call__(s): return [s.shell(), s.parts()]

def lin(a, b, n): return [a + (b - a) * i / n for i in range(n)]
def rails(s, b):
    if L.Q < 2:
        for sg in (1, -1): p = s.sh.surf(np.linspace(*s.railx, 7), s.raily, .9, "z"); b.tube([(sg * c[1], -c[0], c[2] + e) for c, e in zip(p, (-.01, .032, .038, .038, .038, .032, -.01))], .014, 6, s.railm, tol=0)

COMMON = dict(flush=[], novent=True, taper_r=.09, taper_f=.04, hbow=.10, hcrown=.055, hcrease=.007, wbow=.2, rbow=.15, gcrown=.11, tilt=-.012, pinch=.03, crease=.008, crz=.80, crt=-.028, scallop=.02, flare=.014, kh=.06, kg=.085, kf=.09, kr=.08, fsweep=.36, fpow=3.4, rsweep=.27, rpow=3.6, ztc=.30, wellx=.56, cladding=False, wstyle=0,
    rimc=("ALU", (222, 224, 228)), rail=.062, rwside=.075, qpost=True, hatch=False, prec=None, recess=dict(grille=.03, vent=.012, prec=.02), pull=None, paint=CP, dltop=None, rwpoly=None, rhz=None, extra=None, reg="KRW 4817", eyer=.022, mirs=1, mirm=None, cowlx=.70, tailres=.15, apron=.03,  sill=.075, fin=-1.02)
SEDAN = dict(COMMON, L2=2.44, W2=.92, R=.335, arch=.378, wf=1.485, wr=-1.34, track=1.6, tw=.215, rim=.232, belt=.96,
    hood=[(2.62, .56), (2.46, .66), (2.32, .735), (2.1, .80), (1.8, .862), (1.5, .905), (1.2, .94), (.9, .955), (0, .96), (-1.2, .99), (-1.65, 1.045), (-2.0, 1.068), (-2.28, 1.07), (-2.4, 1.075), (-2.6, 1.02)],
    green=[(1.45, .72), (1.25, .865), (1.05, .985), (.8, 1.13), (.55, 1.262), (.35, 1.352), (.15, 1.413), (-.15, 1.443), (-.5, 1.438), (-.85, 1.4), (-1.15, 1.322), (-1.45, 1.205), (-1.7, 1.095), (-1.9, 1.0), (-2.1, .89)],
    side=[(.14, .80), (.2, .845), (.28, .882), (.4, .898), (.55, .91), (.7, .916), (.8, .908), (.88, .888), (.94, .860), (.98, .832), (1.05, .795), (1.2, .728), (1.35, .652), (1.5, .57)],
    front=[(.1, 2.2), (.18, 2.32), (.28, 2.40), (.4, 2.435), (.52, 2.44), (.62, 2.425), (.7, 2.385), (.78, 2.30), (.9, 2.12)], rear=[(.12, 2.2), (.22, 2.33), (.36, 2.415), (.5, 2.44), (.62, 2.432), (.75, 2.40), (.9, 2.385), (1.02, 2.40), (1.1, 2.39)], under=[(-2.5, .27), (-2.1, .2), (-1, .185), (1, .185), (2.1, .175), (2.5, .2)],
    beltline=[(1.2, .955), (0, .972), (-.8, .992), (-1.5, 1.022)], cpillar=[(.9, -1.5), (1.02, -1.42), (1.15, -1.24), (1.28, -1.0), (1.4, -.7)], dlof=.93, header=.30, rheader=-1.0, bootf=-1.86, bootx=.66, bootz=.60, bonnet=[(2.4, .60), (2.1, .66), (1.6, .72), (1.1, .76)], hoodf=2.33, cowl=1.13,
    reardoor=[(.25, -.92), (.5, -.95), (.7, -1.05), (.85, -1.17), (.98, -1.24), (1.1, -1.2), (1.25, -1.03), (1.4, -.8)], doorf=1.0, bpost=-.25, fbz=.60, fbs=2.0, rbz=.60,
    head=[(.44, .618), (.62, .60), (.95, .635), (.95, .73), (.72, .69), (.46, .652)], heads=1.99, drl=[(.40, .634), (.46, .624), (.62, .607), (.95, .642)], eyes=[(.60, .642), (.68, .652)],
    intakes=[([(-.1, .27), (.50, .27), (.60, .38), (.52, .505), (-.1, .52)], "grille"), ([(-.1, .60), (.40, .60), (.39, .638), (-.1, .65)], "vent"), ([(.755, .30), (.80, .33), (.815, .47), (.785, .475)], "vent")],
    bars=[(.31, .53, .012, TRM), (.355, .56, .012, TRM), (.40, .57, .012, TRM), (.445, .55, .012, TRM), (.488, .52, .012, TRM), (.625, .39, .010, "CHROME")],
    tail=[(.40, .80), (.95, .765), (.95, .915), (.66, .925), (.42, .885)], tails=2.03, reverse=(.60, .812), prec=[(-.1, .625), (.27, .625), (.26, .775), (-.1, .775)],
    pfz=.40, prz=.70, mir=(.80, 1.0), handles=[(-.10, .845), (-1.02, .862)], wip=1.03, seats=[(-.02, (-.37, .37)), (.88, (-.4, 0, .4))], dash=.92,
    grid=([-2.6, -2.45, -2.34, -2.2, -2.04, -1.88, -1.72, -1.55, -1.38, -1.2, -1.02, -.84, -.62, -.36, -.1, .14, .32, .46, .62, .8, .96, 1.08, 1.2, 1.36, 1.55, 1.74, 1.92, 2.06, 2.18, 2.28, 2.36, 2.46, 2.6], [0, .2, .4, .6, .8, 1.1], [0, lambda s: .27, lambda s: .40, lambda s: .54, lambda s: .68, lambda s: .80 - .028 * s, lambda s: .86 - .02 * s, lambda s: .92 - .012 * s, lambda s: .975 - .01 * s, .25, .55, 1.0]))
sedan = Car(**SEDAN)

SUV = dict(SEDAN, L2=2.32, W2=.935, R=.365, arch=.412, wf=1.40, wr=-1.31, track=1.61, tw=.235, rim=.245, belt=1.08, cladding=True, hatch=True, crz=.93, sill=.10, apron=.10, scallop=.016, kg=.10, kr=.10, rsweep=.24, gcrown=.09, taper_r=.07, crease=.009, wellx=.58,
    hood=[(2.5, .72), (2.36, .86), (2.22, .935), (2.0, .985), (1.7, 1.03), (1.4, 1.06), (1.1, 1.08), (.8, 1.09), (0, 1.09), (-1.2, 1.1), (-2.4, 1.1)],
    green=[(1.5, .72), (1.25, .93), (1.0, 1.11), (.75, 1.29), (.5, 1.45), (.3, 1.55), (.1, 1.615), (-.2, 1.665), (-.6, 1.69), (-1.0, 1.688), (-1.4, 1.668), (-1.8, 1.635), (-2.05, 1.602), (-2.4, 1.54)],
    side=[(.18, .82), (.25, .862), (.34, .898), (.46, .915), (.62, .928), (.78, .932), (.9, .922), (1.0, .90), (1.06, .876), (1.1, .85), (1.2, .812), (1.35, .752), (1.5, .685), (1.65, .60)],
    front=[(.15, 2.08), (.25, 2.20), (.36, 2.28), (.5, 2.315), (.65, 2.32), (.78, 2.30), (.88, 2.25), (.98, 2.15), (1.1, 1.95)],
    rear=[(.15, 2.05), (.28, 2.2), (.42, 2.30), (.55, 2.325), (.68, 2.32), (.8, 2.285), (.95, 2.27), (1.08, 2.255), (1.2, 2.215), (1.35, 2.15), (1.5, 2.075), (1.62, 2.005), (1.75, 1.92)], under=[(-2.4, .33), (-2.0, .25), (-1, .22), (1, .22), (2.0, .22), (2.4, .27)],
    beltline=[(1.1, 1.065), (0, 1.085), (-.8, 1.105), (-1.5, 1.135), (-1.9, 1.17)], cpillar=[(1.0, -1.93), (1.14, -1.92), (1.28, -1.87), (1.42, -1.76), (1.56, -1.58)], dlof=.80, header=.22, rhz=1.52, rwz=1.17, rwside=.10, bootf=-1.93, bootx=.78, bootz=.60,
    bonnet=[(2.3, .62), (2.0, .70), (1.6, .76), (1.1, .79)], hoodf=2.2, cowl=1.0, reardoor=[(.28, -.86), (.55, -.90), (.75, -1.0), (.95, -1.15), (1.1, -1.22), (1.25, -1.2), (1.4, -1.1), (1.55, -.95)], doorf=.90, bpost=-.22, fbz=.68, fbs=1.86, rbz=.63,
    head=[(.47, .77), (.66, .755), (.97, .785), (.97, .87), (.74, .855), (.49, .805)], heads=1.88, drl=[(.4, .79), (.49, .782), (.66, .767), (.97, .797)], eyes=[(.62, .807), (.71, .815)], eyer=.024,
    intakes=[([(-.1, .59), (.35, .59), (.42, .67), (.42, .80), (-.1, .81)], "grille"), ([(-.1, .30), (.56, .30), (.63, .37), (.59, .455), (-.1, .465)], "grille"), ([(.76, .36), (.805, .39), (.82, .55), (.79, .56)], "vent")],
    bars=[(.625, .37, .014, TRM), (.665, .40, .014, TRM), (.705, .41, .014, TRM), (.745, .41, .014, TRM), (.782, .41, .010, "CHROME"), (.35, .58, .014, TRM), (.41, .59, .014, TRM)],
    tail=[(.44, .945), (.70, .93), (.97, .90), (.97, 1.05), (.74, 1.065), (.46, 1.01)], tails=1.93, reverse=(.62, .965), prec=[(-.1, .705), (.26, .705), (.25, .865), (-.1, .865)], pfz=.525, prz=.785, mir=(.70, 1.12), handles=[(-.06, .965), (-.96, .985)], wip=.93, fin=-1.35, railx=(.05, -1.82), raily=.60, railm=("ALU", (150, 152, 156)), extra=rails, reg="LCB 7306", dash=.8,
    seats=[(-.05, (-.38, .38)), (.85, (-.4, 0, .4))],
    grid=([-2.5, -2.33, -2.2, -2.06, -1.9, -1.74, -1.56, -1.38, -1.2, -1.02, -.82, -.6, -.35, -.1, .12, .3, .45, .62, .8, .95, 1.08, 1.2, 1.34, 1.52, 1.7, 1.86, 1.98, 2.08, 2.17, 2.25, 2.35, 2.5], [0, .2, .4, .6, .8, 1.13], [0, lambda s: .32, lambda s: .46, lambda s: .62, lambda s: .78, lambda s: .93 - .028 * s, lambda s: .99 - .015 * s, lambda s: 1.04 - .01 * s, lambda s: 1.09 - .01 * s, .22, .45, .7, 1.0]))
suv = Car(**SUV)

def cab(s, b):
    rails(s, b); y = .12; z = s.sh.surf(-.12, 0, 1., "z")[0, 2]; q = L.Q; Y = ("SIGN", (250, 196, 40)); K = ("SASH", (22, 22, 24)); 
    b.box((-.46, y - .05, z - .012), (.46, y + .05, z + .022), K, .008 if q == 0 else 0)        # roof light: lit box between two amber off-duty ends
    b.box((-.27, y - .06, z + .022), (.27, y + .06, z + .172), ("SIGN", (250, 236, 196)), .018 if q == 0 else 0)
    for sg in (1, -1): b.box((sg * .36 - .085, y - .055, z + .022), (sg * .36 + .085, y + .055, z + .12), Y, .014 if q == 0 else 0)
    if q == 0:
        for r in (0, 180):
            with b.at(0, y, z + .098, rz=r):
                with b.at(0, -.0605, 0, rx=90): b.text("7K42", .125, K, bold=True, z=.0012, sx=.95)
    if q < 2:         # door lettering, laid on the skin
        for sg in (1, -1):
            c = s.sh.surf(.33, 0, .80, "x")[0]; n = s.sh.normal(np.array([[.33, c[1], .80]]))[0]
            with b.at(sg * (c[1] + .003), -.33, .80, rz=90 * sg):
                with b.at(rx=90 - math.degrees(math.asin(n[2]))):
                    if q == 0: b.text("TAXI", .20, K, bold=True, z=.001)
                    else: b.add([(-.24, -.07, .002), (.24, -.07, .002), (.24, .07, .002), (-.24, .07, .002)], [(0, 1, 2, 3)], ("SASH", (90, 72, 24)))
YEL = (CP, (248, 178, 8))
taxi = Car(**dict(SUV, paint=YEL, extra=cab, reg="T684217C", wstyle=3, rimc=("ALU", (176, 178, 182)), railm=TRM, fin=-1.5))

HATCH = dict(SEDAN, L2=2.13, W2=.895, R=.325, arch=.367, wf=1.29, wr=-1.31, track=1.55, tw=.205, rim=.222, wstyle=1, belt=.965, hatch=True, kr=.09, rsweep=.26, crz=.81, crease=.007, taper_r=.10,
    hood=[(2.3, .62), (2.16, .73), (2.0, .80), (1.8, .85), (1.5, .90), (1.2, .935), (.9, .95), (0, .96), (-1.2, .98), (-2.3, .98)],
    green=[(1.4, .72), (1.2, .87), (1.0, 1.0), (.75, 1.155), (.5, 1.285), (.3, 1.365), (.1, 1.42), (-.2, 1.462), (-.6, 1.472), (-1.0, 1.455), (-1.4, 1.418), (-1.75, 1.368), (-2.0, 1.315), (-2.2, 1.25)],
    side=[(.14, .78), (.2, .822), (.28, .857), (.4, .874), (.55, .886), (.7, .892), (.8, .885), (.88, .866), (.94, .840), (.98, .813), (1.05, .778), (1.2, .712), (1.35, .636), (1.5, .555)],
    front=[(.1, 1.9), (.18, 2.02), (.28, 2.10), (.4, 2.13), (.52, 2.135), (.64, 2.115), (.74, 2.06), (.82, 1.97), (.95, 1.78)], rear=[(.14, 1.9), (.24, 2.03), (.36, 2.105), (.5, 2.13), (.62, 2.13), (.74, 2.10), (.86, 2.085), (.96, 2.068), (1.06, 2.02), (1.2, 1.925), (1.35, 1.81), (1.5, 1.68)], under=[(-2.2, .27), (-1.85, .2), (-1, .18), (1, .18), (1.9, .175), (2.2, .2)],
    beltline=[(1.0, .955), (0, .975), (-.8, 1.0), (-1.5, 1.045)], cpillar=[(.95, -1.42), (1.06, -1.40), (1.2, -1.33), (1.32, -1.2), (1.42, -1.0)], dlof=.80, header=.22, rhz=1.335, rwz=1.03, rwside=.10, bootf=-1.70, bootx=.70, bootz=.58, bonnet=[(2.1, .58), (1.8, .65), (1.5, .70), (1.0, .74)], hoodf=2.02, cowl=1.0,
    reardoor=[(.25, -.84), (.5, -.87), (.7, -.98), (.85, -1.10), (.98, -1.16), (1.1, -1.12), (1.25, -.97), (1.4, -.75)], doorf=.90, bpost=-.24, fbz=.60, fbs=1.70, rbz=.60, head=[(.44, .635), (.62, .62), (.93, .67), (.93, .775), (.72, .735), (.46, .675)], heads=1.66, drl=[(.40, .652), (.46, .643), (.62, .630), (.93, .682)], eyes=[(.60, .667), (.69, .685)],
    intakes=[([(-.1, .25), (.52, .25), (.60, .34), (.50, .47), (-.1, .48)], "grille"), ([(-.1, .60), (.40, .605), (.39, .65), (-.1, .655)], "vent"), ([(.735, .29), (.78, .32), (.79, .45), (.762, .455)], "vent")], bars=[(.29, .54, .012, TRM), (.335, .57, .012, TRM), (.38, .55, .012, TRM), (.425, .52, .012, TRM), (.63, .39, .010, "CHROME")],
    tail=[(.50, .80), (.72, .775), (.93, .765), (.93, .965), (.76, .965), (.54, .90)], tails=1.70, reverse=(.66, .815), prec=[(-.1, .655), (.26, .655), (.25, .80), (-.1, .80)], pfz=.375, prz=.728, mir=(.68, 1.0), handles=[(-.09, .85), (-.95, .87)], wip=.93, fin=-1.2, reg="HNP 2958", dash=.8,
    grid=([-2.3, -2.15, -2.02, -1.88, -1.72, -1.55, -1.37, -1.18, -1.0, -.8, -.58, -.34, -.1, .12, .3, .45, .62, .8, .95, 1.08, 1.22, 1.4, 1.58, 1.74, 1.86, 1.96, 2.05, 2.15, 2.3], [0, .2, .4, .6, .8, 1.1], SEDAN["grid"][2]))
hatch = Car(**HATCH)

class Van(Car):
    """high-roof cargo van: one cab window each side, load doors, unpainted bumpers"""
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; Car.cuts(s, sh); low = lambda P: s.top(S(P), X(P)) - Z(P)
        if Q == 0:
            sd = lambda c, n: (n[:, 1] > .3)
            sh.cut(lambda P: smax(smax(s.ZB(S(P)) + s.sill + .04 - Z(P), smax(Z(P) - 2.02, .035 - low(P), .04), .04), smax(smax(S(P) - 1.62, .52 - S(P), .05), s.arch + .05 - np.hypot(S(P) - s.wf, Z(P) - s.R), .04), .05), "door", where=sd)
            sh.cut(lambda P: smax(smax(s.ZB(S(P)) + s.sill + .05 - Z(P), Z(P) - 2.20, .05), smax(S(P) - .42, -.80 - S(P), .05), .05), "slide", where=sd)
            sh.rect((lambda P: -2.44 - S(P), lambda P: S(P) + .84, lambda P: 1.135 - Z(P), lambda P: Z(P) - 1.165), "track", where=lambda c, n: sd(c, n) & (c[:, 0] < -.2))
            sh.cut(lambda P: smax(smax(X(P) - (s.half(S(P), Z(P)) - .055), s.bootz - Z(P), .05), Z(P) + .05 * X(P) ** 2 - 2.36, .05), "boot", labels=("body",), where=lambda c, n: (c[:, 0] < -2.) & (n[:, 0] < -.12))
        return sh
def van_extra(s, b):
    q = L.Q; K = ("SASH", (30, 30, 32))
    zs = lin(.62, 2.33, 5)[:5] + [2.33]; p = [s.sh.surf(-1., 0, z, "s-")[0] for z in zs]; b.tube([(0, -c[0] + .0005, z) for c, z in zip(p, zs)], 0, 4, "DARK", flat=(.012, .006), tol=0) if q == 0 else None
    if q < 2:
        for sg in (1, -1):      # hinges, handle, high stop lamp
            for z in (.80, 1.72, 2.2) if q == 0 else ():
                c = s.sh.surf(-1., .93 - .03 * (z > 1.5) - .03 * (z > 2), z, "s-")[0]; b.box((sg * c[1] - .035, -c[0] - .02, z - .03), (sg * c[1] + .035, -c[0] + .018, z + .03), K, .006)
        c = s.sh.surf(-1., .09, 1.12, "s-")[0]; b.box((.05, -c[0] - .005, 1.02), (.10, -c[0] + .03, 1.22), K, .008)
        c = s.sh.surf(-1., 0, 2.40, "s-")[0]; b.box((-.16, -c[0] - .03, 2.385), (.16, -c[0] + .008, 2.42), "TAIL")
        c = s.sh.surf(-1., 0, .40, "s-")[0]; b.box((-.72, -c[0] - .06, .43), (.72, -c[0] + .11, .475), K, .012)     # step bumper
VAN = dict(SEDAN, L2=2.68, W2=1.0, R=.345, arch=.405, wf=1.78, wr=-1.52, track=1.72, tw=.225, rim=.215, wstyle=3, rimc=("ALU", (150, 152, 156)), belt=1.24, hatch=True, qpost=False, crz=1.06, crt=0., crease=.004, hcrease=.006, scallop=.012, flare=.012, taper_r=0., taper_f=.05, tilt=0., pinch=.035, kh=.07, kg=.13, kf=.11, kr=.07, fsweep=.34, fpow=3., rsweep=.05, rpow=4., gcrown=.05, wbow=.16, rbow=0., sill=.12, apron=.12, wellx=.62,
    hood=[(2.85, .85), (2.7, .99), (2.55, 1.07), (2.35, 1.13), (2.1, 1.19), (1.85, 1.24), (1.6, 1.28), (0, 1.3), (-2.9, 1.3)], green=[(2.35, .92), (2.1, 1.17), (1.85, 1.42), (1.6, 1.67), (1.4, 1.865), (1.2, 2.05), (1.0, 2.20), (.75, 2.34), (.4, 2.44), (0, 2.485), (-1, 2.51), (-2, 2.50), (-2.8, 2.47)],
    side=[(.2, .90), (.3, .955), (.42, .982), (.7, .998), (1.0, .998), (1.3, .985), (1.6, .965), (2.0, .935), (2.3, .91), (2.6, .885)], front=[(.2, 2.42), (.3, 2.55), (.42, 2.65), (.6, 2.68), (.8, 2.67), (.95, 2.63), (1.05, 2.56), (1.15, 2.42)], rear=[(.2, 2.5), (.35, 2.62), (.5, 2.665), (.8, 2.66), (1.5, 2.63), (2.2, 2.59), (2.6, 2.56)], under=[(-2.8, .36), (-2.2, .28), (-1, .25), (1, .25), (2.3, .24), (2.8, .27)],
    beltline=[(2.2, 1.15), (1.5, 1.21), (.6, 1.23)], cpillar=[(1.0, .62), (2.2, .62)], dlof=1.74, dltop=1.94, rail=.115, cowlx=.86, header=1.04, rwpoly=[(.13, 1.36), (.66, 1.36), (.63, 1.98), (.13, 1.98)], rwz=1.3, rhz=2., bootf=-2.2, bootz=.58, bonnet=[(2.6, .66), (2.2, .74), (1.8, .82)], hoodf=2.52, cowl=1.86, fbz=.70, fbs=2.12, rbz=.58,
    head=[(.60, .80), (.74, .79), (1.03, .85), (1.03, 1.06), (.86, 1.02), (.64, .90)], heads=2.18, drl=[(.55, .835), (.64, .825), (.74, .815), (1.03, .872)], eyes=[(.72, .875), (.82, .915)], eyer=.032, intakes=[([(-.1, .60), (.50, .60), (.55, .70), (.50, .87), (-.1, .90)], "grille"), ([(-.1, .33), (.60, .33), (.64, .40), (.60, .46), (-.1, .46)], "grille")],
    bars=[(.65, .51, .02, PL), (.71, .53, .02, PL), (.77, .52, .02, PL), (.83, .50, .02, PL), (.40, .60, .02, PL)], tail=[(.885, .92), (1.05, .92), (1.05, 1.60), (.885, 1.60)], tails=2.56, reverse=(.99, 1.06), tailres=.075, prec=None, pfz=.53, prz=.80, mir=(1.60, 1.30), mirs=2.1, mirm=TRM, handles=[(.68, 1.08)], wip=1.86, fin=None, extra=van_extra, reg="76403 NC", dash=1.75, seats=[(-.98, (-.45, .45))],
    grid=([-2.85, -2.62, -2.45, -2.2, -1.95, -1.72, -1.52, -1.3, -1.05, -.7, -.3, .1, .45, .75, 1.0, 1.2, 1.4, 1.58, 1.75, 1.92, 2.08, 2.22, 2.36, 2.48, 2.58, 2.7, 2.85], [0, .22, .44, .64, .84, 1.2], [0, lambda s: .36, lambda s: .5, lambda s: .7, lambda s: .88, lambda s: 1.06, lambda s: 1.17, .12, .35, .6, .82, 1.0]))
van = Van(**VAN)

BLU = ("SASH", (22, 78, 160)); AMB = ("SIGN", (255, 164, 40)); BLK = ("SASH", (16, 16, 18))
class Bus(Car):
    """12 m low-floor city bus; the skin is mirrored, the doors are laid onto the kerb side (-x)"""
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; sd = lambda c, n: n[:, 1] > .5; fr = lambda c, n: (c[:, 0] > 5) & (n[:, 0] > .02); rr = lambda c, n: (c[:, 0] < -5.4) & (n[:, 0] < -.3)
        box = lambda f, lo, hi, z0, z1: (lambda P: lo - f(P), lambda P: f(P) - hi, lambda P: z0 - Z(P), lambda P: Z(P) - z1)
        for w in (s.wf, s.wr):
            if Q == 0: sh.refine(.24, where=lambda c, n: (np.abs(np.hypot(c[:, 0] - w, c[:, 2] - s.R) - s.arch) < .16) & (n[:, 1] > .5), it=2)
            sh.cut(lambda P: np.maximum(smax(np.hypot(S(P) - w, Z(P) - s.R) - s.arch, Z(P) - 1.0, .08), s.wellx - X(P)), "hole", where=lambda c, n: (np.abs(c[:, 0] - w) < 1) & (c[:, 2] < 1.3))
        if Q == 0:
            for q, l in (([(-.1, 1.1), (1.2, 1.1), (1.2, 2.9), (-.1, 2.9)], .30), (s.head, .13)): sh.refine(l, where=lambda c, n: fr(c, n) & (np.abs(sdpoly(c[:, 1], c[:, 2], q)) < .12) & (c[:, 1] > .5), it=2)
        up = lambda c, n: (n[:, 1] > .5) & (c[:, 2] > .9); sh.rect(box(S, -4.9, 4.30, 1.33, 2.40), "trim", where=up)
        if Q < 2:
            e = (-4.9,) + s.mull[::-1] + (4.30,)
            for i in range(len(e) - 1): sh.rect(box(S, e[i] + (.03 if i else .03), e[i + 1] - .03, 1.36, 2.37), f"g{i}", ("trim",), up)
        sh.rect(box(S, 4.66, 5.42, 1.33, 2.40), "drv", where=lambda c, n: up(c, n) & (c[:, 0] > 4.3))
        ws = lambda P, m=0.: smax(sdpoly(X(P), Z(P), [(-.1, 1.16), (1.14, 1.16), (1.12, 2.86), (-.1, 2.86)], .05 - m), 5.62 + m - S(P), .04); sh.cut(ws, "wtrim", where=fr)
        if Q < 2: sh.cut(lambda P: smax(ws(P, .035), Z(P) - 2.44, .05), "wglass", ("wtrim",))
        if Q < 2: sh.rect((lambda P: X(P) - .88, lambda P: .72 - Z(P), lambda P: Z(P) - .96), "vent", where=rr); sh.rect((lambda P: X(P) - .97, lambda P: 1.42 - Z(P), lambda P: Z(P) - 2.62), "rpanel", where=rr)
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), s.head, .02), 5.5 - S(P), .02), "head", where=fr)
        rnd = lambda c, n: (c[:, 2] < 2) & (np.abs(n[:, 2]) < .6); sh.rect((lambda P: 1.0 - Z(P), lambda P: Z(P) - 1.27), "stripe", where=rnd); sh.rect((lambda P: .955 - Z(P), lambda P: Z(P) - .98), "stripe", where=rnd) if Q < 2 else None
        sh.cut(lambda P: Z(P) - .50 - .10 * step(np.abs(S(P)), 5.5, 5.75), "sill")
        if Q == 0:
            for a, c in ((-5.75, -4.2), (-.9, .5), (.56, 1.96)): sh.rect(box(S, a, c, .60, .93), "flap", where=sd)
        return sh
    def skin(s, b, s0, s1, z0, z1, off, m, sg=-1, n=(1, 3)):
        ss, zz = np.linspace(s0, s1, n[0] + 1), np.linspace(z0, z1, n[1] + 1); g = [[s.sh.surf(u, 0, w, "x")[0] for w in zz] for u in ss]; v = [(sg * (c[1] + off), -c[0], c[2]) for r in g for c in r]; k = n[1] + 1
        b.add(v, [((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) if sg > 0 else (i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1)) for i in range(n[0]) for j in range(n[1])], m)
        if off > .004:
            e = [(0, 0), (n[0], 0), (n[0], n[1]), (0, n[1])]
            for (i, j), (p, q) in zip(e, e[1:] + e[:1]):
                a, c = g[i][j], g[p][q]; r = [(sg * (a[1] + off), -a[0], a[2]), (sg * (c[1] + off), -c[0], c[2]), (sg * (c[1] - .004), -c[0], c[2]), (sg * (a[1] - .004), -a[0], a[2])]; b.add(r, [(0, 1, 2, 3)[::-1] if sg < 0 else (0, 1, 2, 3)], m)
    def parts(s):
        b = B(38); q = L.Q; sf = s.sh.surf; K = BLK; WH = ("SASH", (226, 228, 230)); GR = ("SASH", (150, 152, 154))
        for w, dual in ((s.wf, 0), (s.wr, 1)):
            for sg in (1, -1):
                with b.at(sg * (1.255 - s.tw / 2), -w, s.R, ry=90 * sg): wheel(b, s.R, s.tw, .292, 3, ("ALU", (205, 207, 210)), None); b.lathe([(.13, s.tw * .2), (.12, s.tw * .46), (.10, s.tw * .5), (0, s.tw * .5)], 14 if q == 0 else 7, ("SASH", (70, 72, 74)), exact=True, tol=0) if q < 2 else None
        # roof: rear air conditioning pack, front energy pack, hatches
        for a, c, h, w in ((-5.35, -2.5, .26, .98), (-1.3, 3.1, .21, .92)): b.box((-w, -c, 2.98), (w, -a, 3.045 + h), WH, (.07, .05, 0)[q])
        if q == 0:
            for a in (-4.9, -4.0, -3.1):
                with b.at(0, -a, 3.306): b.lathe([(.30, 0), (.30, .012), (.27, .016), (.27, .004), (0, .004)], 16, ("SASH", (60, 62, 64)), exact=True, tol=0)
            b.box((-.4, 1.65, 3.02), (.4, 2.3, 3.09), WH, .02)
        # kerb-side doors: black frames, two glazed leaves each
        for a, c in ((4.62, 5.58), (-2.42, -1.16)):
            s.skin(b, a, c, .36, 2.52, .012, K); m = (a + c) / 2
            if q < 2:
                for u, w in ((a + .06, m - .03), (m + .03, c - .06)): s.skin(b, u, w, .52, 1.28, .016, CG, n=(1, 1)); s.skin(b, u, w, 1.36, 2.42, .016, CG, n=(1, 2))
                if q == 0:
                    for u in (m - .10, m + .10): p = [sf(u, 0, z, "x")[0] for z in (.95, 1.75)]; b.rod((-p[0][1] - .035, -u, .95), (-p[1][1] - .035, -u, 1.75), .012, 6, ("SASH", (236, 190, 40)))
        # destination signs
        c = sf(4., 0, 2.66, "s+")[0]
        if q == 0:
            for t, x, h, z in (("M104", -.70, .24, 2.655), ("BROADWAY", .27, .155, 2.735), ("125 ST", .27, .135, 2.565)):
                c = sf(4., abs(x), z, "s+")[0]; n = s.sh.normal(c[None])[0]; a = math.degrees(math.atan2(n[1], n[0])) * (1 if x > 0 else -1)
                with b.at(x, -(c[0] + (.02 if abs(x) < .5 else .012)), z, rz=a * (.35 if abs(x) < .5 else 1)): 
                    with b.at(rx=86): b.text(t, h, AMB, bold=True, z=.002)
            for sg, u in ((-1, 4.02), (1, 4.02)):
                s.skin(b, u - .28, u + .28, 2.12, 2.36, .006, K, sg, (1, 1)); c = sf(u, 0, 2.24, "x")[0]
                with b.at(sg * (c[1] + .008), -u, 2.24, rz=90 * sg):
                    with b.at(rx=88): b.text("M104", .15, AMB, bold=True, z=.001)
            c = sf(-4., 0, 2.46, "s-")[0]
            with b.at(0, -c[0] + .004, 2.44, rz=180):
                with b.at(rx=88): b.text("M104", .17, AMB, bold=True, z=.002)
            c = sf(4., 0, .87, "s+")[0]
            with b.at(0, -c[0] - .003, .835, rx=90): b.text("4182", .10, K, bold=True, z=.001)
        elif q == 1: b.add([(-.85, -(c[0] + .008), 2.58), (.75, -(c[0] + .008), 2.58), (.75, -(c[0] + .008), 2.74), (-.85, -(c[0] + .008), 2.74)], [(0, 1, 2, 3)], ("SIGN", (120, 76, 18)))
        # lamps
        if q < 2:
            for sg in (1, -1):
                for x, z, r in ((.80, .775, .07), (.985, .785, .06)):
                    c = sf(4., x, z, "s+"); n = s.sh.normal(c)[0]; c = c[0]; o = b.T; b.T = Matrix.Translation((sg * c[1], -c[0], c[2])) @ Vector((sg * n[1], -n[0], n[2])).to_track_quat("Z", "X").to_matrix().to_4x4(); b.lathe([(r * 1.14, .002), (r * 1.1, .016), (r, .014)], 14 if q == 0 else 8, "CHROME", tol=0) if q == 0 else None; b.lathe([(r, .012), (r * .6, .021), (0, .024)], 14 if q == 0 else 8, "HEAD", tol=0); b.T = o
                for z, m in ((1.42, "TAIL"), (1.62, "TAIL"), (1.82, ("SIGN", (190, 92, 20))), (.88, ("SASH", (220, 220, 220)))):
                    c = sf(-4., 1.10, z, "s-")[0]
                    with b.at(sg * 1.10, -c[0] - .006, z, rx=-90): b.lathe([(.082, 0), (.082, .014), (.074, .02), (0, .026)], 16 if q == 0 else 8, m, exact=True, tol=0)
            for x in (-.62, 0, .62):
                c = sf(-4., abs(x), 2.92, "s-")[0]; b.box((x - .06, -c[0] - .02, 2.90), (x + .06, -c[0] + .02, 2.93), "TAIL"); c = sf(4., abs(x), 2.985, "s+")[0]; b.box((x - .06, -c[0] - .012, 2.975), (x + .06, -c[0] + .04, 3.005), ("SIGN", (230, 140, 30)))
            # louvres on the engine door
            for z in lin(.74, .98, 7 if q == 0 else 3): c = sf(-4., 0, z, "s-")[0]; b.box((-.84, -c[0] - .03, z), (.84, -c[0] - .002, z + .012), K)
            # windscreen divider, wipers, mirrors on arms, bumper lips
            p = [sf(4., 0, z, "s+")[0] for z in (1.12, 1.55, 2.0, 2.44)]; b.tube([(0, -c[0] - .001, c[2]) for c in p], 0, 4, K, flat=(.03, .008), tol=0)
            if q == 0:
                for x0, x1 in ((.12, .95), (-.95, -.12)): p = [sf(4., abs(x), z, "s+")[0] for x, z in zip(np.linspace(x0, x1, 4), (1.2, 1.215, 1.24, 1.28))]; b.tube([(x, -c[0] - .024, c[2]) for x, c in zip(np.linspace(x0, x1, 4), p)], .008, 4, K, tol=0)
            for sg in (1, -1):
                b.tube([(sg * 1.16, -5.82, 2.55), (sg * 1.30, -6.10, 2.52), (sg * 1.40, -6.16, 2.40), (sg * 1.40, -6.16, 2.24)], .017, 6 if q == 0 else 4, K); b.cbox((sg * 1.40, -6.15, 2.02), (.23, .10, .44), K, .035 if q == 0 else 0); b.box((sg * 1.40 - .095, -6.099, 1.83), (sg * 1.40 + .095, -6.095, 2.21), CG)
            b.box((-1.05, 6.03, .40), (1.05, 6.14, .60), K, .025)
            plate(b, .45, 6.146, .50, False, "14826 MB")
        else:                       # far level keeps its lights and sign
            for sg in (1, -1):
                c = sf(4., .89, .78, "s+")[0]; b.box((sg * .89 - .14, -c[0] - .02, .72), (sg * .89 + .14, -c[0] + .05, .84), "HEAD"); c = sf(-4., 1.10, 1.52, "s-")[0]; b.box((sg * 1.10 - .07, -c[0] - .05, 1.34), (sg * 1.10 + .07, -c[0] + .025, 1.70), "TAIL")
            c = sf(4., .8, 2.66, "s+")[0]; b.box((-.8, -c[0] - .07, 2.58), (.8, -c[0] + .1, 2.74), ("SIGN", (120, 76, 18)))
        return b
BUS = dict(SEDAN, L2=6.08, W2=1.285, R=.485, arch=.575, wf=3.86, wr=-3.34, tw=.29, belt=5., crease=0., hcrease=0., hbow=0., hcrown=.03, scallop=0., flare=.006, taper_r=0., taper_f=0., tilt=0., pinch=0., kh=.24, kg=.24, kf=.17, kr=.14, fsweep=.20, fpow=2.6, rsweep=.05, rpow=4., wellx=.86, ztc=.5,
    hood=[(6.3, 3.02), (5, 3.05), (0, 3.06), (-5, 3.05), (-6.3, 3.03)], green=[(6.3, -3), (0, -3), (-6.3, -3)], side=[(.25, 1.25), (.42, 1.28), (.8, 1.285), (1.3, 1.284), (2.0, 1.275), (2.6, 1.257), (3.1, 1.235)], front=[(.3, 6.0), (.5, 6.07), (.8, 6.085), (1.15, 6.08), (1.8, 6.045), (2.4, 5.985), (3.05, 5.88)], rear=[(.3, 6.0), (.5, 6.06), (.8, 6.08), (1.5, 6.07), (2.5, 6.02), (3.05, 5.97)], under=[(-6.3, .40), (-5.4, .33), (0, .32), (5.4, .32), (6.3, .34)],
    head=[(.70, .68), (1.12, .70), (1.12, .87), (.72, .86)], novent=False, mull=(2.72, 1.18, -.36, -1.90, -3.42), flush=[("trim", "g0", "g1", "g2", "g3", "g4", "g5"), ("body", "stripe")],
    grid=([-6.3, -6.05, -5.85, -5.5, -4.95, -4.3, -3.9, -3.34, -2.78, -1.9, -.36, 1.18, 2.72, 3.3, 3.86, 4.42, 4.95, 5.4, 5.65, 5.85, 6.0, 6.3], [0, .3, .6, .85, 1.08, 1.5], [0, lambda s: .50, lambda s: .72, lambda s: 1.0, lambda s: 1.28, lambda s: 1.9, lambda s: 2.45, .35, .62, .84, 1.0]))
Bus.MATS = dict(Car.MATS, **{f"g{i}": CG for i in range(8)}, drv=CG, stripe=BLU, rpanel=GLS)
bus = Bus(**BUS)

CV = [dict(d=(-.75, -1, .28), lens=60, r=2.6, res=(800, 480), sky=1), dict(d=(.8, 1, .3), lens=60, r=2.6, res=(800, 480), sky=1), dict(d=(1, 0, .04), lens=90, r=2.45, res=(800, 480), sky=1), dict(d=(-.2, -1, .12), lens=70, r=1.75, res=(800, 480), sky=1)]
CD = dict(dist=(26, 75, 500), ao=1.2, views=CV); VV = [dict(v, r=v["r"] * 1.22) for v in CV]
BV = [dict(CV[0], d=(-1, -.95, .22), r=6), dict(CV[1], d=(.6, 1, .16), r=3.4, look=(0, 5, 1.5)), dict(CV[2], d=(-1, 0, .03), r=6), dict(CV[3], r=2.6, look=(0, -6, 1.6))]
T = dict(car_sedan=dict(fn=sedan, **CD), car_suv=dict(fn=suv, **CD), car_taxi=dict(fn=taxi, **CD), car_hatch=dict(fn=hatch, **CD), van_delivery=dict(CD, fn=van, views=VV), bus_mta=dict(CD, fn=bus, dist=(35, 110, 700), views=BV))
if __name__ == "__main__":
    if os.environ.get("STREET_PAINT"): L.SHOW["CARPAINT"] = tuple((int(v) / 255) ** 2.2 for v in os.environ["STREET_PAINT"].split(","))
    run(T)
