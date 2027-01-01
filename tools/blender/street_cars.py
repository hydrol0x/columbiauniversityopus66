"""Vehicles.  blender -b --python tools/blender/street_cars.py -- OUTDIR [names]      model front is -y, origin on the ground at the centre"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
from street_body import Shell, smax, smin, step, curve, sdpoly
CP = "CARPAINT"; CG = "CARGLASS"; RB = "RUBBER"; PL = ("SASH", (34, 35, 37)); GLS = ("SASH", (12, 12, 13)); TRM = ("SASH", (18, 18, 20)); AL = "ALU"; LENS = ("HEAD", (70, 72, 74))

# ---- wheels --------------------------------------------------------------------------------------------------------
def wheel(b, R=.335, w=.215, rr=.232, style=0, rim=("SASH", (208, 210, 214)), hub=None):
    """outer face toward local +z, centred on the tyre"""
    n = (32, 14, 6)[L.Q]; h = w / 2; q0 = L.Q == 0
    if L.Q == 2: b.lathe([(R, -h), (R, h), (rr, h)], n, RB, exact=True, tol=0); b.lathe([(rr, h), (0, h * .8)], n, ("SASH", (150, 152, 156)), exact=True, tol=0); return
    ty = [(rr - .004, -h * .82), (R - .05, -h), (R - .015, -h * .92), (R, -h * .7), (R, h * .7), (R - .015, h * .92), (R - .05, h), (rr + .02, h * .98), (rr - .004, h * .86)]
    b.lathe(ty if q0 else [ty[i] for i in (0, 1, 3, 4, 6, 8)], n, RB, exact=True, tol=0)
    b.lathe([(rr - .004, h * .86), (rr + .006, h * .9), (rr + .002, h * .8), (rr - .022, h * .66), (rr - .03, -h * .6)] if q0 else [(rr, h * .88), (rr - .025, h * .6), (rr - .03, -h * .5)], n, rim, exact=True, tol=0)      # rim lip and barrel, seen from inside
    b.lathe([(rr - .028, -h * .36), (0, -h * .32)], n, "DARK", exact=True, tol=0)
    if q0: b.lathe([(0, h * .02), (.145, h * .02), (.145, -h * .1)][::-1], 14, ("SASH", (120, 122, 124)), exact=True, tol=0)
    zf = h * .62; hubr = .062
    k = (5, 5, 10, 6, 5, 9, 7, 5)[style]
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
    elif style in (4, 6, 7):  # five Y spokes; seven that lean; five broad ones with a dark window in each
        def bar(P, t=.028):      # along (radius, sideways, half width, height)
            for (r0, y0, w0, z0), (r1, y1, w1, z1) in zip(P, P[1:]): b.add([(r0, y0 - w0, z0 - t), (r0, y0 + w0, z0 - t), (r0, y0 + w0 * .72, z0), (r0, y0 - w0 * .72, z0), (r1, y1 - w1, z1 - t), (r1, y1 + w1, z1 - t), (r1, y1 + w1 * .72, z1), (r1, y1 - w1 * .72, z1)], [(3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], rim)
        for i in range(7 if style == 6 else 5):
            with b.at(rz=360 / (7 if style == 6 else 5) * i):
                e = rr - .010
                if style == 4: bar([(.045, 0, .024, zf - .012), (.45 * rr, 0, .021, zf - .004)]); [bar([(.42 * rr, sg * .006, .013, zf - .005), (e, sg * .24 * rr, .014, zf + .008)]) for sg in (1, -1)]
                elif style == 6: bar([(.045, 0, .019, zf - .014), (.6 * rr, .016, .015, zf - .002), (e, .052, .019, zf + .007)])
                else:
                    bar([(.040, 0, .030, zf - .012), (.62 * rr, 0, .040, zf - .002), (e, 0, .058, zf + .006)])
                    if q0: b.add([(.36 * rr, -.007, zf - .004), (.86 * rr, -.020, zf + .0065), (.86 * rr, .020, zf + .0065), (.36 * rr, .007, zf - .004)], [(0, 1, 2, 3)], TRM)
    elif style == 5:          # plastic cover over a steel wheel: a dished disc with nine slots
        b.lathe([(rr - .004, h * .84), (rr * .93, zf + .012), (rr * .60, zf + .006), (rr * .30, zf - .002), (0, zf - .004)], n, rim, exact=True, tol=0)
        for i in range(9 if q0 else 0):
            with b.at(rz=40 * i): b.add([(rr * .52, -.012, zf + .0065), (rr * .87, -.030, zf + .0125), (rr * .89, .004, zf + .0125), (rr * .87, .030, zf + .0125), (rr * .52, .012, zf + .0065)], [(0, 1, 2, 3, 4)], "DARK")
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

def shade(b, y0, y1, hw):
    """flat dark patch on the road; shaders/car.glsl lets it fade out round the car"""
    e = .45; b.add([(-hw - e, y0 - e, .03), (hw + e, y0 - e, .03), (hw + e, y1 + e, .03), (-hw - e, y1 + e, .03)], [(0, 1, 2, 3)], RB)

GOLD = ("SIGN", (238, 172, 39)); WPL = ("SIGN", (236, 236, 231)); NVY = ("SIGN", (18, 34, 84))
def plate(b, x, y, z, front=True, txt="", tilt=0, white=False):
    """New York plates: navy on gold, or the white ones of taxis, liveries and commercial vehicles. The two tints tell shaders/car.glsl to write an invented number on them, a different one for every car"""
    with b.at(x, y, z, rx=90 + tilt if front else 90 - tilt, rz=0 if front else 180):
        if L.Q == 2: b.add([(-.153, -.077, .003), (.153, -.077, .003), (.153, .077, .003), (-.153, .077, .003)], [(0, 1, 2, 3)], WPL if white else GOLD); return
        b.box((-.158, -.082, -.006), (.158, .082, -.001), ("SASH", (30, 31, 33))); b.box((-.153, -.077, -.004), (.153, .077, .003), WPL if white else GOLD)
        if L.Q == 0:
            q = lambda x0, y0, x1, y1, m, h=.0038: b.add([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], m)
            if white: q(-.147, -.071, .147, -.060, ("SIGN", (236, 170, 40))); q(-.05, .052, .05, .066, NVY)
            else: q(-.147, .049, .147, .071, NVY); q(-.05, .056, .05, .064, ("SIGN", (236, 170, 40)), .0042); q(-.06, -.066, .06, -.056, NVY)
            for u in (-.12, .12): b.box((u - .005, .056, .003), (u + .005, .066, .006), ("ALU", (150, 150, 152)))

def eased(poly, r=.16):
    """corners cut twice, so that lamps and openings read as pressed and moulded, not as cut from card; corners on the middle line stay"""
    for k in range(2):
        o = []
        for i, p in enumerate(poly):
            a, c = poly[i - 1], poly[(i + 1) % len(poly)]
            if p[0] < 0: o.append(p); continue
            o += [tuple(p[j] + (q[j] - p[j]) * r * (1 if k == 0 else .9) for j in (0, 1)) for q in (a, c)]
        poly = o
    return poly

def sdround(x, y, cx, cy, hx, hy, r): dx, dy = np.abs(x - cx) - hx + r, np.abs(y - cy) - hy + r; return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r

class Car:
    """body recipe shared by the passenger cars; every number is a designer's curve in metres"""
    def __init__(s, **k): s.__dict__.update(k); s.head, s.tail = eased(s.head), eased(s.tail) if s.hatch is not None else s.tail; s.intakes = [(eased(q), l) for q, l in s.intakes]; s.ends = [(k['tail'][0][1] + k['tail'][-1][1]) / 2, (k['tail'][2][1] + k['tail'][3][1]) / 2, k['tail'][0][0], k['tail'][2][0]] if len(k['tail']) > 3 else None; s.build_field()
    def build_field(s):
        s.HT, s.GT, s.HZ, s.FR, s.RR, s.ZB = (curve(p, sm) for p, sm in ((s.hood, .05), (s.green, .06), (s.side, .02), (s.front, .025), (s.rear, .025), (s.under, .05)))
    def ht(s, S, X): return s.HT(S + s.hbow * X * X) - s.hcrown * X * X + s.hcrease * np.exp(-np.abs(np.sqrt((X - s.hcx(S)) ** 2 + 1.5e-5)) / .05)
    tip = (0., 0.)      # lamps that end in a point behind: height of it, and how blunt
    def edge(s, X): return s.hbow * X ** 2      # how the front edge of the bonnet bends back to the sides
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
        z0 = s.crz + s.crt * S; d = Z - z0; h = h + s.crease * np.exp(-np.sqrt(d * d + 3e-5) / .055) * step(np.abs(S), s.L2 + .15, s.L2 - .5)
        for z1, t1, a1, up, dn, s0, s1 in s.lines: d = Z - z1 - t1 * S; e = np.sqrt(d * d + 1.6e-5); h = h + a1 * np.exp(-np.where(d > 0, e / up, e / dn)) * step(S, s0, s0 + .35) * (1 - step(S, s1 - .35, s1))       # a pressed line: height at s = 0, rise, how far it stands out, how fast it fades above and below, from, to
        for w, z1, a1, ls, lz in s.haunch: h = h + a1 * np.exp(-((S - w) / ls) ** 2 - ((Z - z1) / lz) ** 2)
        return h
    def field(s, P):
        S, X, Z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; T = s.top(S, X); sl = (s.top(S + .01, X) - s.top(S - .01, X)) / .02; a = (Z - T) / np.sqrt(1 + sl * sl); b = X - s.half(S, Z)
        k = s.kh + (s.kg - s.kh) * step(Z, s.belt, s.belt + .2); f = smax(a, b, k); fr = S - (s.FR(Z) - s.fsweep * (X / s.W2) ** s.fpow); rr = -S - (s.RR(Z) - s.rsweep * (X / s.W2) ** s.rpow)
        f = smax(f, fr * .94, s.kf); f = smax(f, rr * .94, s.kr); return smax(f, s.ZB(S) - Z, .05)
    def rbase(s, P): return np.full(len(P), s.rwz) if s.hatch else s.ht(P[:, 0], np.abs(P[:, 1])) + .015
    # ---- outlines used for cutting; all take (n, 3) points
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; low = lambda P: s.top(S(P), X(P)) - Z(P)
        rad = s.rad = lambda P, w: np.where(Z(P) > s.R, (np.abs(S(P) - w) ** s.archp + np.maximum(Z(P) - s.R, 0) ** s.archp) ** (1 / s.archp), np.abs(S(P) - w)); arch = lambda w: (lambda P: np.maximum(rad(P, w) - s.arch, s.wellx - X(P)))
        if Q == 0: [sh.refine(.11, where=lambda c, n: (np.abs(rad(c, w) - s.arch) < .05) & (n[:, 1] > .3) & (c[:, 2] < s.R + s.arch + .1), it=3) for w in (s.wf, s.wr)]
        for w in (s.wf, s.wr): sh.cut(arch(w), "hole", where=lambda c, n: (np.abs(c[:, 0] - w) < .7) & (c[:, 2] < 1.1))
        side = lambda c, n: (n[:, 1] > .45) & (c[:, 2] > s.belt - .2)
        if Q == 0 and isinstance(s, Van):
            sh.refine(.05, where=lambda c, n: side(c, n) & (c[:, 0] > .4) & (c[:, 0] < s.dlof + .1), it=3); sh.refine(.05, where=lambda c, n: (c[:, 0] < -2) & (n[:, 0] < -.5) & (np.abs(sdpoly(c[:, 1], c[:, 2], s.rwpoly, s.rwr)) < .06), it=3)
        belt = curve(s.beltline, .03); cp = curve(s.cpillar, .02); dlo = lambda P, m=0.: smax(smax(belt(S(P)) + m - Z(P), s.rail + m - low(P), .05), smax(cp(Z(P)) + m * 1.2 - S(P), S(P) - s.dlof + m, .02), s.dlor)
        if s.dltop: d0 = dlo; dlo = lambda P, m=0.: smax(d0(P, m), Z(P) - s.dltop + m, max(.06, s.dlor))
        if Q < 2:
            sh.cut(lambda P: dlo(P, -.0), "trim", where=side); sh.cut(lambda P: dlo(P, .016), "glass", ("trim",))
        else: sh.cut(lambda P: dlo(P, .01), "glass", where=side)
        ws = lambda P, m=0.: smax(smax(.062 + m - (s.half(S(P), Z(P)) - X(P)), s.header + m - s.gs(S(P), X(P)), .07), s.ht(S(P), X(P)) + .012 + m - Z(P), .05)
        sh.cut(lambda P: ws(P, 0), "wtrim" if Q < 2 else "wglass", where=lambda c, n: (c[:, 0] > .05) & (n[:, 2] > .3) & (c[:, 2] > s.belt - .12))
        if Q < 2: sh.cut(lambda P: ws(P, .014), "wglass", ("wtrim",))
        if Q < 2: sh.cut(lambda P: s.ht(S(P), X(P)) - s.gt(S(P), X(P)) + .0015, "cowl", where=lambda c, n: (c[:, 0] > .3) & (n[:, 2] > .2) & (c[:, 1] < s.cowlx) & (np.abs(s.ht(c[:, 0], c[:, 1]) - c[:, 2]) < .035))
        rw = lambda P, m=0.: smax(smax(s.rwside + m - (s.half(S(P), Z(P)) - X(P)), (Z(P) + .05 * X(P) ** 2 - s.rhz if s.hatch else s.gs(S(P), X(P)) - s.rheader) + m, .07), s.rbase(P) + m - Z(P), .05)
        if s.rwpoly and Q == 0: sh.refine(.13, where=lambda c, n: (c[:, 0] < -2) & (sdpoly(c[:, 1], c[:, 2], s.rwpoly) < .06), it=3)
        if s.rwpoly: rw = lambda P, m=0.: sdpoly(X(P), Z(P), s.rwpoly, s.rwr - m)
        sh.cut(lambda P: rw(P), "rtrim" if Q < 2 else "rglass", where=lambda c, n: (c[:, 0] < -.6) & ((n[:, 2] > .25) | (n[:, 0] < -.5)) & (c[:, 2] > s.belt - .12))
        if Q < 2: sh.cut(lambda P: rw(P, .014), "rglass", ("rtrim",))
        s.lamps(sh)
        if Q < 2:
            ap = lambda P: step(-S(P), s.L2 - .75, s.L2 - .3) * (s.apron + .06 * (1 - step(X(P), .5, .72))); sh.cut(lambda P: Z(P) - s.ZB(S(P)) - s.sill - ap(P), "sill")
        if s.cladding and Q < 2:
            for w in (s.wf, s.wr): sh.cut(lambda P: rad(P, w) - s.arch - s.cladw, "clad", labels=("body", "sill"), where=lambda c, n: (np.abs(c[:, 0] - w) < .7) & (n[:, 1] > .2) & (c[:, 2] < s.R + s.arch + .2))
        if Q == 0:
            # bonnet, doors, boot lid, bumpers
            xh = curve(s.bonnet, .05); sh.cut(lambda P: smax(smax(X(P) - xh(S(P)), S(P) + s.edge(X(P)) - s.hoodf, .08), s.cowl - s.gs(S(P), X(P)), .03), "bonnet", where=lambda c, n: (c[:, 0] > .8) & (n[:, 2] > .25))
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
        hl = lambda P: smax(sdpoly(X(P), Z(P), s.head, .012), s.heads + s.tip[1] * np.abs(Z(P) - s.tip[0]) - S(P), .02); sh.cut(hl, "head", where=lambda c, n: (c[:, 0] > s.wf + .2) & (n[:, 2] < .9))
        if Q < 2: dr = curve(s.drl, .01); sh.cut(lambda P: Z(P) - dr(X(P)), "drl", ("head",))
        for i, (poly, lab) in enumerate(s.intakes):
            if Q == 0 or i < 2:
                a = np.array(poly); lo, hi = a.min(0), a.max(0)
                if hi[0] - lo[0] > 3 * (hi[1] - lo[1]): sh.cut(lambda P: Z(P) - (lo[1] + hi[1]) / 2, where=lambda c, n: fr(c, n) & (c[:, 1] < hi[0] + .05) & (np.abs(c[:, 2] - (lo[1] + hi[1]) / 2) < .16))
                sh.cut(lambda P: sdpoly(X(P), Z(P), poly, .012), lab, ("body",), where=fr)
        lo, hi = np.array(s.tail).min(0), np.array(s.tail).max(0)
        if hi[1] - lo[1] < .2 and Q == 0 and s.hatch is not None: sh.cut(lambda P: Z(P) - (np.interp(X(P), s.ends[2:], s.ends[:2])), where=lambda c, n: (c[:, 0] < s.wr - .2) & (n[:, 2] < .9) & (c[:, 1] > lo[0] - .04) & (np.abs(c[:, 2] - (lo[1] + hi[1]) / 2) < .2))
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), s.tail, .012), S(P) + s.tails, .02), "tail", where=lambda c, n: (c[:, 0] < s.wr - .2) & (n[:, 2] < .9))
        if Q == 0:
            sh.cut(lambda P: Z(P) - s.reverse[1], "tail2", ("tail",)); sh.cut(lambda P: X(P) - s.reverse[0], "rev", ("tail2",))
        if Q == 0 and s.prec: sh.cut(lambda P: sdpoly(X(P), Z(P), s.prec, .012), "prec", where=rr)
    MATS = dict(track="DARK", trim=TRM, glass=CG, wtrim=GLS, wglass=CG, rtrim=GLS, rglass=CG, post=GLS, cowl=GLS, head=LENS, drl="HEAD", glass2=CG, glass3=CG, tail2="TAIL", band=TRM, bg=CG, grille="DARK", vent=PL, tail="TAIL", rev=("SASH", (214, 214, 214)), diff=PL, sill=PL, clad=PL)
    SEAMS = ("door", "door2", "slide", "track", "bonnet", "boot", "fbump", "rbump", "flap")
    raw = None; thin = ((.007, 8, .005), None); fine = 2.6; dlor = .05; rwr = .02       # how much a normal may err when the near level is thinned; how round the corners of the glass are
    def shell(s):
        """the full cut is made once; every level is a collapsed copy of it, so lamps, glass and arches stay put between levels"""
        q = L.Q
        if s.raw is None: L.Q = 0; sh = s.sh = Shell(s.field); sh.cage(*s.grid, s.top, (s.L2 + .15, s.W2 + .2), (s.L2 - .62, .40), ztc=s.ztc); s.cuts(sh); s.raw = sh; L.Q = q
        sh = s.sh = s.raw.copy()
        if q: [sh.merge(a, ("rim_" + a, "pan_" + a)) for a in ("body", "slide", "door", "boot")]; sh.merge("stripe", ("flap2",)); sh.merge("sill", ("fbump", "rbump")) if s.MATS.get("fbump") == PL else None; sh.merge("body", s.SEAMS); sh.merge("tail", ("tail2", "rev")); sh.merge("head", ("drl",) if q == 2 else ()); sh.merge("glass", ("glass2", "glass3") + (("trim", "post") if q == 2 else ())); sh.merge("glass", ("bg",)) if q else None; sh.merge("body", ("clad",)) if q == 2 else None; sh.merge("wglass", ("wtrim", "cowl") if q == 2 else ()); sh.merge("rglass", ("rtrim",) if q == 2 else ()); sh.merge("body", ("prec",) + (("vent",) if q == 2 and s.novent else ()))
        n0 = len(sh.F); sh.simplify(*((.0022, s.fine, .0015), s.thin[0], s.thin[1] or ((.09, 55, .08, 1.9), (.13, 62, .12, 4.5))[s.L2 > 4])[q]); print("  simplified", n0, len(sh.F))
        g = [("trim", "glass", "glass2", "glass3", "post"), ("wtrim", "wglass", "cowl"), ("rtrim", "rglass"), ("head", "drl"), ("tail", "tail2", "rev"), ("sill", "clad")] + s.flush + [(a, "rim_" + a, "pan_" + a) for a in ("body", "slide", "door", "boot")]
        return sh.object(s.MATS, gap=.0025, depth=.014, flush=g, holes=("hole",), recess=s.recess if q == 0 else {}, grooves=q == 0, well=dict(at=getattr(s, "axles", (s.wf, s.wr)), x=s.wellx, z=s.R, lip=.03) if q < 2 else None, lip=PL if s.cladding else None, paint=s.paint, creased=s.creased)
    # ---- everything that is bolted on
    def parts(s):
        b = B(38); q = L.Q; sf = s.sh.surf; shade(b, -s.L2, 3.7 if getattr(s, 'cutaway', 0) else s.L2, s.W2)
        for w in (s.wf, s.wr):
            for sg in (1, -1):
                with b.at(sg * (s.track / 2), -w, s.R, ry=90 * sg, rz=0):
                    with b.at(rz=17 if w > 0 else 40): wheel(b, s.R, s.tw, s.rim, s.wstyle, s.rimc)
        fl = s.FR(.42); plate(b, 0, -(s.sh.surf(1., 0, s.pfz, "s+")[0, 0] + .012), s.pfz, True, s.reg, white=s.regw); plate(b, 0, -(s.sh.surf(-1., 0, s.prz, "s-")[0, 0] - .008 + (s.recess.get("prec", 0) if q == 0 and s.prec else 0)), s.prz, False, s.reg, white=s.regw)
        if q == 2:
            for sg in (1, -1):          # one dark face stands for the wheel housing, one box for the mirror
                for w in (s.wf, s.wr): b.add([(sg * s.wellx, -w - s.arch, .16), (sg * s.wellx, -w + s.arch, .16), (sg * s.wellx, -w + s.arch, s.R + s.arch), (sg * s.wellx, -w - s.arch, s.R + s.arch)], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0)], "DARK")
                c = sf(s.mir[0], 0, s.mir[1], "x")[0]; b.box((sg * (c[1] + .01), -s.mir[0] - .07, s.mir[1]), (sg * (c[1] + .23 * min(s.mirs, 1.3)), -s.mir[0] + .05, s.mir[1] + .12 * s.mirs), s.mirm or s.paint)
        if q < 2:
            # grille bars that follow the nose
            for z, x1, h, m in s.bars if q == 0 else s.bars[::2]:
                xs = np.linspace(-x1, x1, 9 if q == 0 else 5); p = sf(1.2, np.abs(xs), z, "s+"); b.tube([(x, -(c[0] - (.012 if q == 0 else -.004)), z) for x, c in zip(xs, p)], 0, 4, m, flat=(.016, h), tol=0)
            # mirrors
            for sg in (1, -1):
                c = sf(s.mir[0], 0, s.mir[1], "x")[0]; x = c[1]; y = -s.mir[0]; z = s.mir[1]
                far = .07 if s.mirs > 1.5 else 0.
                for h in (.02, .19) if far else ():      # a tall mirror stands on two arms
                    b.tube([(sg * (x - .03), y + .03, z + h - .01), (sg * (x + .04), y + .015, z + h), (sg * (x + .16), y, z + h)], .013, 8 if q == 0 else 4, TRM, tol=0)
                with b.at(sg * (x + .125 + far), y, z + .045 * s.mirs, sc=(sg, 1, s.mirs)):
                    n = 20 if q == 0 else 7; m = 8 if q == 0 else 3; v = []; f = []
                    for i in range(m + 1):          # housing: rounded box closing toward the front
                        u = i / m; k = (1 - (1 - u) ** 3.2) ** .42 if i else 0
                        for j in range(n): a = 2 * pi * j / n; ca, sa = cos(a), sin(a); e = .62; v.append((.112 * k * math.copysign(abs(ca) ** e, ca) + .012 * (1 - k), -.085 + .15 * u - .02 * ca * k * (1 - 0), .068 * k * math.copysign(abs(sa) ** e, sa) * (1 + .12 * ca)))
                    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m) for j in range(n)]; lo = [q for i, q in enumerate(f) if v[q[0]][2] + v[q[3]][2] < -.045]; b.add(v, [q for q in f if q not in lo], s.mirm or s.paint); b.add(v, lo, TRM); o = m * n; b.add([(p[0] * .93 + .0, p[1] - .004, p[2] * .9) for p in v[o:]], [tuple(range(n))], CG); b.add(v[o:] + [(p[0] * .93, p[1] - .004, p[2] * .9) for p in v[o:]], [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(n)], TRM)
                    b.box((-.16, -.02, -.075), (-.02, .035, -.045), TRM, .008)
            # door pulls
            for S0, Z0 in s.handles if q == 0 else ():
                for sg in (1, -1):
                    p = sf([S0 - .1, S0 - .07, S0 + .07, S0 + .1], 0, [Z0 + .004, Z0, Z0, Z0 - .004], "x"); b.tube([(sg * (c[1] + e), -c[0], c[2]) for c, e in zip(p, (-.004, .03, .03, -.004))], 0, 4, s.pull or s.paint, flat=(.014, .026), tol=0); uw = ((-.055, -.018), (.055, -.018), (.055, .02), (-.055, .02)); c = sf([S0 + u for u, w in uw], 0, [Z0 + w for u, w in uw], "x")
                    b.add([(sg * (k[1] + .0045), -k[0], k[2]) for k in c], [(0, 1, 2, 3)[::-1] if sg > 0 else (0, 1, 2, 3)], ("SASH", (40, 40, 42)))
        if q == 0:
            for poly, lab in s.intakes:      # fog lamps in the corners of the bumper, lens and bezel following its curve
                if lab != "vent" or min(p[0] for p in poly) < .6: continue
                X, Zc = (sum(p[i] for p in poly) / len(poly) for i in (0, 1)); r = .33 * min(max(p[0] for p in poly) - min(p[0] for p in poly), max(p[1] for p in poly) - min(p[1] for p in poly)); A = [2 * pi * i / 18 for i in range(18)]
                def disc(k, d): c = sf(1.2, [X + r * k * cos(a) for a in A], [Zc + r * k * 1.15 * sin(a) for a in A], "s+"); return [(X + r * k * cos(a), -(p[0] - d), Zc + r * k * 1.15 * sin(a)) for a, p in zip(A, c)]
                for sg in (1, -1):
                    f = lambda P: [(sg * x, y, z) for x, y, z in P]; o = 1 if sg > 0 else -1; b.add(f(disc(.80, .004)), [tuple(range(18))[::o]], LENS); b.add(f(disc(.80, .004) + disc(1., .002)), [(j, 18 + j, 18 + (j + 1) % 18, (j + 1) % 18)[::o] for j in range(18)], "CHROME")
            for sg, x0 in ((1, .52), (1, -.12)):     # wipers lying on the glass
                xs = np.linspace(x0, x0 - .56, 6); p = [sf(s.wip + .22 * x * x * -1 - .02 * i, abs(x), .7, "z")[0] for i, x in enumerate(xs)]; b.tube([(x, -c[0], c[2] + .014) for x, c in zip(xs, p)], .007, 4, TRM, tol=0)
            c = sf(s.fin, 0, .8, "z")[0]; b.add([(-.02, -s.fin - .07, c[2] - .002), (.02, -s.fin - .07, c[2] - .002), (.026, -s.fin + .08, c[2] - .004), (-.026, -s.fin + .08, c[2] - .004), (0, -s.fin + .09, c[2] + .055), (0, -s.fin + .055, c[2] + .06)], [(1, 0, 5), (2, 1, 5), (2, 5, 4), (0, 3, 5), (3, 4, 5), (3, 2, 4)], s.paint) if s.fin is not None else None
        if s.extra: s.extra(s, b)
        return b
    def __call__(s): return [s.shell(), s.parts()]

def lin(a, b, n): return [a + (b - a) * i / n for i in range(n)]
def rails(s, b):
    if L.Q < 2:
        for sg in (1, -1): p = s.sh.surf(np.linspace(*s.railx, 7), s.raily, .9, "z"); b.tube([(sg * c[1], -c[0], c[2] + e) for c, e in zip(p, (-.01, .032, .038, .038, .038, .032, -.01))], .014, 6, s.railm, tol=0)

COMMON = dict(lines=[], haunch=[], flush=[], novent=True, taper_r=.09, taper_f=.04, hbow=.10, hcrown=.055, hcrease=.007, wbow=.2, rbow=.15, gcrown=.11, tilt=-.012, pinch=.03, crease=.008, crz=.80, crt=-.028, scallop=.02, flare=.014, kh=.06, kg=.085, kf=.09, kr=.08, fsweep=.36, fpow=3.4, rsweep=.27, rpow=3.6, ztc=.30, wellx=.56, cladding=False, wstyle=0,
    rimc=("SASH", (222, 224, 228)), rail=.062, rwside=.075, qpost=True, hatch=False, prec=None, recess=dict(grille=.03, vent=.012, prec=.02), pull=None, paint=CP, dltop=None, rwpoly=None, rhz=None, extra=None, reg="KRW 4817", regw=False, archp=2., cladw=.055, band=False, cutaway=False, eyer=.022, mirs=1, mirm=None, cowlx=.70, tailres=.15, apron=.03,  sill=.075, fin=-1.02)
SEDAN = dict(COMMON, L2=2.43, W2=.92, R=.345, arch=.386, wf=1.44, wr=-1.39, track=1.6, tw=.22, rim=.252, wstyle=4, belt=.99, crease=.0, scallop=.0, hbow=.08, hcrown=.05, fsweep=.30, fpow=3.6, rsweep=.20, rpow=4., kf=.07, kr=.06, kh=.05, kg=.08, flare=.008, hcrease=.011, wbow=.17, rbow=.12, gcrown=.095, tilt=-.010, taper_r=.08, wellx=.56, sill=.085, apron=.05,
    lines=[(.872, -.048, .034, .085, .13, -2.5, 2.3), (.365, -.05, .026, .10, .07, -1.05, 1.1)], haunch=[(-1.45, .82, .022, .48, .15), (1.42, .78, .012, .42, .14)],
    hood=[(2.62, .56), (2.48, .70), (2.38, .775), (2.22, .825), (2.0, .863), (1.7, .902), (1.4, .938), (1.15, .965), (.9, .982), (0, 1.0), (-1.2, 1.035), (-1.65, 1.082), (-1.95, 1.105), (-2.2, 1.118), (-2.32, 1.122), (-2.4, 1.105), (-2.6, .98)],
    green=[(1.5, .70), (1.3, .858), (1.1, .985), (.85, 1.128), (.6, 1.258), (.4, 1.345), (.2, 1.402), (-.05, 1.436), (-.35, 1.448), (-.7, 1.435), (-1.0, 1.398), (-1.3, 1.332), (-1.6, 1.243), (-1.9, 1.142), (-2.1, 1.065), (-2.3, .96)],
    side=[(.14, .80), (.2, .836), (.28, .860), (.4, .876), (.55, .884), (.7, .886), (.82, .884), (.9, .876), (.96, .864), (1.0, .848), (1.06, .828), (1.2, .757), (1.35, .678), (1.5, .595)],
    front=[(.1, 2.24), (.17, 2.335), (.26, 2.395), (.36, 2.412), (.46, 2.422), (.56, 2.432), (.66, 2.43), (.74, 2.408), (.80, 2.362), (.9, 2.20)], rear=[(.12, 2.22), (.20, 2.31), (.32, 2.385), (.45, 2.42), (.56, 2.43), (.64, 2.418), (.72, 2.385), (.88, 2.375), (1.0, 2.385), (1.08, 2.405), (1.14, 2.41)], under=[(-2.5, .28), (-2.1, .2), (-1, .175), (1, .175), (2.1, .17), (2.5, .2)],
    beltline=[(1.2, .972), (.4, .988), (-.4, 1.008), (-1.0, 1.032), (-1.6, 1.08)], cpillar=[(1.0, -1.60), (1.08, -1.52), (1.18, -1.32), (1.28, -1.08), (1.4, -.75)], dlof=.95, rail=.058, header=.30, rheader=-.98, bootf=-1.98, bootx=.66, bootz=.60, bonnet=[(2.4, .66), (2.1, .70), (1.6, .74), (1.1, .77)], hoodf=2.31, cowl=1.13,
    reardoor=[(.25, -.96), (.5, -.99), (.7, -1.08), (.85, -1.20), (.98, -1.28), (1.1, -1.24), (1.25, -1.07), (1.4, -.8)], doorf=1.0, bpost=-.22, fbz=.60, fbs=1.98, rbz=.60,
    head=[(.47, .700), (.62, .648), (.95, .668), (.95, .790), (.80, .775), (.50, .735)], heads=1.80, drl=[(.45, .708), (.50, .706), (.62, .664), (.95, .684)], eyes=[(.625, .700), (.735, .715)], eyer=.026,
    intakes=[([(-.1, .590), (.36, .590), (.44, .640), (.42, .715), (-.1, .728)], "grille"), ([(-.1, .255), (.48, .255), (.60, .315), (.54, .420), (-.1, .435)], "grille"), ([(.68, .33), (.80, .35), (.815, .50), (.775, .53), (.72, .43)], "vent")],
    bars=[(z, x, .008, TRM) for z, x in ((.612, .37), (.640, .405), (.668, .41), (.290, .53), (.330, .57), (.370, .56), (.405, .53))] + [(.705, .40, .016, "CHROME")],
    tail=[(.34, .905), (.62, .885), (.95, .855), (.95, .965), (.74, .985), (.35, .955)], tails=1.93, reverse=(.52, .925), prec=[(-.1, .655), (.27, .655), (.26, .81), (-.1, .81)],
    pfz=.512, prz=.735, mir=(.84, 1.03), handles=[(-.06, .868), (-1.02, .892)], wip=1.08,
    grid=([-2.6, -2.47, -2.41, -2.34, -2.24, -2.1, -1.95, -1.8, -1.64, -1.5, -1.36, -1.2, -1.02, -.84, -.62, -.36, -.1, .14, .32, .46, .62, .8, .96, 1.08, 1.2, 1.34, 1.5, 1.68, 1.84, 1.98, 2.1, 2.2, 2.29, 2.37, 2.45, 2.6], [0, .2, .4, .6, .78, 1.1], [0, lambda s: .24, lambda s: .30 - .02 * s, lambda s: .335 - .05 * s, lambda s: .365 - .05 * s, lambda s: .40 - .05 * s, lambda s: .56 - .02 * s, lambda s: .74 - .03 * s, lambda s: .838 - .048 * s, lambda s: .872 - .048 * s, lambda s: .905 - .046 * s, lambda s: .985 - .015 * s, .10, .28, .55, 1.0]))
sedan = Car(**SEDAN)

SUV = dict(SEDAN, L2=2.30, W2=.925, R=.366, arch=.411, archp=2.3, wstyle=7, wf=1.375, wr=-1.315, track=1.61, tw=.235, rim=.264, belt=1.12, cladding=True, cladw=.045, hatch=True, crz=1.0, crt=-.045, crease=.0, sill=.16, apron=.10, scallop=.0, kg=.07, kh=.05, kr=.055, kf=.055, hbow=.07, hcrown=.045, fsweep=.25, fpow=3.8, rsweep=.15, rpow=4.4, gcrown=.07, taper_r=.05, taper_f=.03, hcrease=.012, wellx=.58, flare=.010,
    lines=[(.985, -.045, .036, .09, .14, -2.4, 2.2), (.50, -.06, .028, .11, .07, -1.0, 1.05)], haunch=[(-1.40, .93, .022, .48, .17), (1.38, .93, .012, .42, .15)],
    hood=[(2.5, .80), (2.36, .92), (2.26, .985), (2.1, 1.022), (1.9, 1.045), (1.6, 1.068), (1.3, 1.088), (1.05, 1.105), (.8, 1.115), (0, 1.12), (-1.2, 1.13), (-2.4, 1.13)],
    green=[(1.5, .82), (1.3, .965), (1.1, 1.11), (.85, 1.29), (.62, 1.448), (.44, 1.555), (.25, 1.622), (0, 1.660), (-.4, 1.688), (-.9, 1.686), (-1.4, 1.664), (-1.8, 1.632), (-2.0, 1.608), (-2.1, 1.590), (-2.4, 1.52)],
    side=[(.18, .838), (.25, .866), (.34, .882), (.46, .888), (.60, .888), (.75, .890), (.92, .888), (1.02, .880), (1.08, .868), (1.13, .850), (1.22, .832), (1.35, .782), (1.5, .72), (1.65, .645)],
    front=[(.15, 2.12), (.22, 2.20), (.32, 2.255), (.42, 2.272), (.50, 2.285), (.60, 2.298), (.72, 2.30), (.84, 2.292), (.94, 2.268), (1.0, 2.225), (1.1, 2.08)],
    rear=[(.15, 2.10), (.24, 2.19), (.36, 2.262), (.50, 2.295), (.62, 2.30), (.70, 2.285), (.78, 2.255), (.95, 2.252), (1.08, 2.245), (1.16, 2.215), (1.28, 2.15), (1.42, 2.065), (1.52, 2.005), (1.57, 2.02), (1.60, 2.055), (1.75, 2.09)], under=[(-2.4, .36), (-2.0, .27), (-1, .23), (1, .23), (2.0, .24), (2.4, .30)],
    beltline=[(1.1, 1.095), (.4, 1.112), (-.4, 1.132), (-1.0, 1.155), (-1.45, 1.20), (-1.8, 1.275)], cpillar=[(1.1, -1.92), (1.24, -1.90), (1.36, -1.83), (1.46, -1.72), (1.56, -1.52)], dlof=.86, rail=.058, header=.15, rhz=1.525, rwz=1.17, rwside=.13, bootf=-1.9, bootx=.77, bootz=.63,
    bonnet=[(2.3, .70), (2.0, .745), (1.6, .785), (1.1, .80)], hoodf=2.23, cowl=1.05, reardoor=[(.28, -.88), (.55, -.92), (.75, -1.0), (.95, -1.12), (1.1, -1.20), (1.25, -1.22), (1.4, -1.17), (1.55, -1.04)], doorf=.90, bpost=-.18, fbz=.68, fbs=1.84, rbz=.66,
    head=[(.52, .850), (.68, .822), (.99, .838), (.99, .968), (.80, .958), (.52, .930)], heads=1.68, drl=[(.4, .862), (.52, .864), (.68, .838), (.99, .855)], eyes=[(.63, .885), (.745, .892)], eyer=.030,
    intakes=[([(-.1, .710), (.33, .710), (.46, .840), (.45, .922), (-.1, .934)], "grille"), ([(-.1, .350), (.52, .350), (.62, .430), (.54, .570), (-.1, .580)], "grille"), ([(.70, .48), (.82, .50), (.835, .70), (.80, .75), (.755, .68)], "vent")],
    bars=[(z, x, .010, TRM) for z, x in ((.742, .35), (.776, .385), (.810, .42), (.844, .435), (.39, .56), (.432, .595), (.474, .59), (.516, .56), (.553, .54))] + [(.900, .43, .018, "CHROME")],
    tail=[(.36, 1.020), (.70, 1.000), (.99, .955), (.99, 1.085), (.78, 1.098), (.36, 1.078)], tails=1.78, reverse=(.56, 1.052), mirs=1.12, prec=[(-.1, .765), (.28, .765), (.27, .93), (-.1, .93)], pfz=.655, prz=.845, mir=(.76, 1.145), handles=[(-.02, .985), (-.98, 1.02)], wip=1.0, fin=-1.35, railx=(.05, -1.75), raily=.60, railm=("SASH", (30, 31, 33)), extra=rails, reg="LCB 7306",
    grid=([-2.5, -2.33, -2.24, -2.16, -2.08, -2.0, -1.9, -1.78, -1.64, -1.5, -1.36, -1.2, -1.02, -.82, -.6, -.35, -.1, .12, .3, .45, .62, .8, .95, 1.08, 1.2, 1.34, 1.5, 1.66, 1.8, 1.92, 2.02, 2.1, 2.17, 2.24, 2.31, 2.5], [0, .2, .4, .6, .76, 1.13], [0, lambda s: .30, lambda s: .38, lambda s: .465 - .06 * s, lambda s: .50 - .06 * s, lambda s: .54 - .06 * s, lambda s: .64 - .045 * s, lambda s: .78 - .03 * s, lambda s: .88 - .035 * s, lambda s: .95 - .045 * s, lambda s: .985 - .045 * s, lambda s: 1.02 - .045 * s, lambda s: 1.075 - .03 * s, .10, .30, .5, .75, 1.0]))
suv = Car(**SUV)

def cab(s, b):
    """what makes it a New York cab: roof light with the medallion number, the T in a disc, NYC TAXI, fare notes, medallion on the bonnet, an advertising box"""
    y = -.02; z = s.sh.surf(.02, 0, 1., "z")[0, 2]; q = L.Q; K = ("SASH", (22, 22, 24)); W = ("SIGN", (238, 238, 234))
    b.box((-.30, y - .05, z - .012), (.30, y + .05, z + .020), K, .008 if q == 0 else 0)
    b.box((-.255, y - .06, z + .020), (.255, y + .06, z + .150), ("SIGN", (250, 238, 204)), .018 if q == 0 else 0)
    if q == 0:
        for r in (0, 180):
            with b.at(0, y, z + .088, rz=r):
                with b.at(0, -.0605, 0, rx=90): b.text("7K42", .115, K, bold=True, z=.0012, sx=.95)
    b.box((-.24, .42, z + .02), (.24, 1.62, z + .40), K, .02 if q == 0 else 0)          # two-sided advertising box on its feet
    for sg in (1, -1):
        if q < 2: b.box((sg * .2 - .02, .5, z - .03), (sg * .2 + .02, .56, z + .03), K); b.box((sg * .2 - .02, 1.46, z - .04), (sg * .2 + .02, 1.52, z + .03), K)
        with b.at(sg * .2405, 1.02, z + .21, rz=90 * sg, rx=0):
            with b.at(rx=90): b.add([(-.56, -.15, 0), (.56, -.15, 0), (.56, .15, 0), (-.56, .15, 0)], [(0, 1, 2, 3)], ("SIGN", (226, 232, 238)))
            if q == 0:
                with b.at(rx=90): b.add([(-.56, -.15, .001), (-.10, -.15, .001), (.02, .15, .001), (-.56, .15, .001)], [(0, 1, 2, 3)], ("SIGN", (28, 92, 150)));
                with b.at(.30, .0, 0, rx=90): b.text("museums", .10, ("SIGN", (28, 60, 110)), bold=True, z=.0015)
                with b.at(-.30, .0, 0, rx=90): b.text("OPEN", .13, W, bold=True, z=.002)
    if q < 2:
        def skin(u, w): c = s.sh.surf(u, 0, w, "x")[0]; n = s.sh.normal(np.array([[u, c[1], w]]))[0]; return c, 90 - math.degrees(math.asin(n[2]))
        for sg in (1, -1):
            c, t = skin(.44, .80)
            with b.at(sg * (c[1] + .003), -.44, .80, rz=90 * sg):
                with b.at(rx=t):
                    b.face([(.115 * cos(a), .115 * sin(a)) for a in [2 * pi * i / (24 if q == 0 else 10) for i in range(24 if q == 0 else 10)]], K, .001)
                    if q == 0: b.text("T", .17, (CP, (250, 176, 6)), bold=True, z=.0022)
            if q == 0:
                c, t = skin(.12, .80)
                with b.at(sg * (c[1] + .003), -.12 , .80, rz=90 * sg):
                    with b.at(rx=t): b.text("NYC", .115, K, bold=True, z=.0015, sx=.9)
                c, t = skin(-.62, .84)
                with b.at(sg * (c[1] + .003), .62, .84, rz=90 * sg):
                    with b.at(rx=t): b.text("7K42", .10, K, bold=True, z=.0015); [b.add([(-.13, -.07 - .022 * i, .001), (.13 - .05 * (i % 2), -.07 - .022 * i, .001), (.13 - .05 * (i % 2), -.062 - .022 * i, .001), (-.13, -.062 - .022 * i, .001)], [(0, 1, 2, 3)], K) for i in range(4)]
TAXI = dict(SUV, extra=cab, reg="T684217C", regw=True, wstyle=0, rimc=("SASH", (176, 178, 182)), fin=None, mirm=TRM,
    head=[(.50, .865), (.70, .842), (.99, .862), (.99, .955), (.82, .955), (.52, .925)], drl=[(.4, .885), (.50, .882), (.70, .858), (.99, .878)], eyes=[(.65, .893), (.76, .900)],
    intakes=[([(-.1, .80), (.44, .80), (.455, .92), (-.1, .935)], "grille"), ([(-.1, .335), (.50, .335), (.60, .42), (.50, .66), (-.1, .68)], "grille"), ([(.71, .40), (.83, .42), (.835, .60), (.76, .66)], "vent")],
    bars=[(.83, .43, .012, TRM), (.86, .43, .012, TRM), (.89, .43, .012, TRM), (.378, .54, .010, TRM), (.42, .57, .010, TRM), (.462, .56, .010, TRM), (.504, .545, .010, TRM), (.546, .525, .010, TRM), (.588, .51, .010, TRM), (.63, .49, .010, TRM)], pfz=.60)
taxi = Car(**TAXI)

SUVL = dict(SUV, L2=2.66, W2=1.015, R=.41, arch=.458, archp=2.7, cladding=False, cladw=.05, wf=1.60, wr=-1.48, track=1.72, tw=.27, rim=.29, wstyle=2, belt=1.26, crz=1.08, sill=.10, apron=.10, scallop=.0, crease=.0, kg=.08, kh=.055, kf=.055, kr=.05, fsweep=.20, fpow=4.2, rsweep=.10, rpow=4.8, gcrown=.06, taper_r=.03, taper_f=.03, wellx=.62, qpost=True, crt=0., hbow=.05,
    lines=[(1.08, -.02, .026, .09, .14, -2.7, 2.5), (.52, -.02, .022, .10, .08, -1.05, 1.15)], haunch=[(-1.5, 1.0, .018, .55, .18), (1.6, 1.0, .014, .5, .18)],
    hood=[(2.9, 1.02), (2.72, 1.135), (2.6, 1.185), (2.35, 1.212), (2.0, 1.232), (1.6, 1.245), (1.2, 1.262), (0, 1.27), (-1.5, 1.28), (-2.8, 1.28)], green=[(1.75, .92), (1.55, 1.09), (1.35, 1.245), (1.12, 1.42), (.92, 1.57), (.74, 1.69), (.55, 1.775), (.3, 1.828), (-.1, 1.858), (-.7, 1.87), (-1.4, 1.865), (-2.0, 1.85), (-2.45, 1.83), (-2.8, 1.80)],
    side=[(.22, 0.916), (.3, 0.954), (.4, 0.978), (.55, 0.991), (.75, 0.998), (.95, 0.998), (1.1, 0.988), (1.2, 0.970), (1.27, 0.941), (1.33, 0.911), (1.45, 0.871), (1.6, 0.821), (1.75, 0.766), (1.9, 0.696)],
    front=[(.2, 2.44), (.3, 2.55), (.42, 2.62), (.6, 2.65), (.8, 2.66), (1.0, 2.645), (1.1, 2.61), (1.18, 2.54), (1.28, 2.35)], rear=[(.2, 2.45), (.32, 2.56), (.45, 2.64), (.6, 2.66), (.8, 2.645), (1.0, 2.635), (1.2, 2.62), (1.4, 2.59), (1.6, 2.545), (1.75, 2.50), (1.9, 2.43)], under=[(-2.8, .40), (-2.3, .29), (-1, .26), (1, .26), (2.2, .26), (2.8, .33)],
    beltline=[(1.3, 1.245), (0, 1.262), (-1.5, 1.275), (-2.4, 1.285)], cpillar=[(1.1, -2.36), (1.3, -2.35), (1.5, -2.29), (1.7, -2.18)], dlof=1.08, header=.42, rhz=1.72, rwz=1.33, rwside=.12, bootf=-2.4, bootx=.86, bootz=.66, bonnet=[(2.7, .74), (2.3, .80), (1.8, .86), (1.3, .88)], hoodf=2.54, cowl=1.30, cowlx=.90,
    reardoor=[(.3, -.88), (.6, -.93), (.85, -1.02), (1.05, -1.15), (1.25, -1.22), (1.45, -1.22), (1.7, -1.18)], doorf=1.14, bpost=-.02, fbz=.72, fbs=2.2, rbz=.66,
    head=[(.62, .955), (1.07, .955), (1.07, 1.085), (.62, 1.085)], heads=2.16, drl=[(.5, .975), (1.1, .975)], eyes=[(.72, 1.03), (.84, 1.03)], eyer=.030, intakes=[([(-.1, .68), (.52, .68), (.575, .74), (.575, 1.085), (-.1, 1.10)], "grille"), ([(-.1, .38), (.62, .38), (.68, .45), (.62, .54), (-.1, .54)], "grille"), ([(.76, .56), (.93, .57), (.93, .82), (.86, .86), (.76, .80)], "vent")],
    bars=[(z, .53, .012, "CHROME" if i in (0, 5, 10) else TRM) for i, z in enumerate([.715 + .036 * i for i in range(11)])] + [(.42, .62, .012, TRM), (.46, .64, .012, TRM), (.50, .62, .012, TRM)],
    tail=[(.86, 1.02), (1.07, 1.02), (1.07, 1.52), (.90, 1.52)], tails=2.36, reverse=(.95, 1.10), tailres=.10, prec=[(-.1, .82), (.30, .82), (.29, .98), (-.1, .98)], pfz=.61, prz=.90, mir=(.98, 1.32), mirs=1.3, handles=[(.12, 1.12), (-.93, 1.13)], wip=1.24, fin=-1.6, railx=(.25, -2.25), raily=.66, reg="JTR 5520", regw=True,
    grid=([-2.86, -2.66, -2.5, -2.32, -2.1, -1.9, -1.7, -1.5, -1.3, -1.05, -.8, -.5, -.2, .1, .35, .55, .75, .95, 1.12, 1.28, 1.42, 1.6, 1.78, 1.96, 2.1, 2.24, 2.38, 2.5, 2.6, 2.72, 2.86], [0, .22, .44, .66, .87, 1.22], [0, lambda s: .36, lambda s: .52 - .02 * s, lambda s: .72, lambda s: .94 - .01 * s, lambda s: 1.08 - .02 * s, lambda s: 1.15 - .012 * s, lambda s: 1.21 - .008 * s, lambda s: 1.27 - .006 * s, .22, .45, .7, 1.0]))
suvl = Car(**SUVL)

HATCH = dict(SEDAN, L2=2.13, W2=.895, R=.330, arch=.369, wf=1.27, wr=-1.33, track=1.55, tw=.205, rim=.235, wstyle=6, belt=.995, hatch=True, kr=.06, rsweep=.20, taper_r=.09, fsweep=.28,
    lines=[(.872, -.048, .030, .08, .13, -2.2, 2.0), (.365, -.05, .022, .10, .07, -1.0, .95)], haunch=[(-1.36, .84, .022, .42, .15), (1.25, .79, .012, .40, .14)],
    hood=[(2.3, .62), (2.17, .745), (2.06, .815), (1.9, .858), (1.6, .905), (1.3, .945), (1.0, .972), (.9, .98), (0, 1.0), (-1.2, 1.02), (-2.3, 1.02)],
    green=[(1.4, .74), (1.2, .892), (1.0, 1.02), (.75, 1.17), (.5, 1.30), (.3, 1.378), (.1, 1.432), (-.2, 1.470), (-.6, 1.478), (-1.0, 1.460), (-1.4, 1.422), (-1.7, 1.378), (-1.85, 1.352), (-2.2, 1.25)],
    side=[(.14, 0.784), (.2, 0.820), (.28, 0.844), (.4, 0.856), (.55, 0.861), (.7, 0.866), (.82, 0.868), (.9, 0.860), (.96, 0.844), (1.0, 0.822), (1.06, 0.788), (1.2, 0.719), (1.35, 0.642), (1.5, 0.559)],
    front=[(.1, 1.94), (.17, 2.035), (.26, 2.095), (.36, 2.112), (.46, 2.122), (.56, 2.132), (.66, 2.13), (.74, 2.108), (.80, 2.062), (.92, 1.88)], rear=[(.12, 1.92), (.20, 2.01), (.32, 2.085), (.45, 2.12), (.56, 2.13), (.64, 2.115), (.72, 2.085), (.88, 2.075), (.98, 2.058), (1.06, 2.02), (1.18, 1.935), (1.28, 1.86), (1.33, 1.85), (1.37, 1.875), (1.5, 1.90)], under=[(-2.2, .27), (-1.85, .2), (-1, .18), (1, .18), (1.9, .175), (2.2, .2)],
    beltline=[(1.0, .972), (.3, .990), (-.4, 1.012), (-1.0, 1.045), (-1.5, 1.115)], cpillar=[(1.0, -1.52), (1.10, -1.48), (1.2, -1.38), (1.3, -1.22), (1.42, -.98)], dlof=.82, header=.22, rhz=1.300, rwz=1.05, rwside=.11, bootf=-1.70, bootx=.70, bootz=.58, bonnet=[(2.1, .62), (1.8, .67), (1.5, .71), (1.0, .74)], hoodf=2.02, cowl=1.0,
    reardoor=[(.25, -.86), (.5, -.89), (.7, -1.0), (.85, -1.12), (.98, -1.20), (1.1, -1.17), (1.25, -1.02), (1.4, -.8)], doorf=.90, bpost=-.22, fbz=.60, fbs=1.70, rbz=.60, head=[(.47, .705), (.62, .650), (.93, .665), (.93, .800), (.78, .805), (.50, .755)], heads=1.60, drl=[(.43, .716), (.50, .714), (.62, .667), (.93, .683)], eyes=[(.60, .712), (.71, .728)], eyer=.02,
    intakes=[([(-.1, .27), (.50, .27), (.59, .36), (.50, .52), (-.1, .54)], "grille"), ([(-.1, .665), (.42, .665), (.42, .725), (-.1, .735)], "grille"), ([(.70, .32), (.79, .33), (.80, .47), (.75, .50)], "vent")], bars=[(z, x, .010, TRM) for z, x in ((.31, .53), (.347, .565), (.384, .57), (.421, .55), (.458, .53), (.495, .51), (.697, .41))],
    tail=[(.46, .865), (.66, .840), (.93, .820), (.93, .985), (.78, .995), (.50, .93)], tails=1.62, reverse=(.60, .885), prec=[(-.1, .655), (.26, .655), (.25, .80), (-.1, .80)], pfz=.60, prz=.728, mir=(.70, 1.035), handles=[(-.05, .875), (-.98, .90)], wip=.95, fin=-1.2, reg="HNP 2958",
    grid=([-2.3, -2.16, -2.09, -2.02, -1.93, -1.82, -1.7, -1.56, -1.42, -1.3, -1.18, -1.0, -.8, -.58, -.34, -.1, .12, .3, .45, .62, .8, .95, 1.08, 1.2, 1.34, 1.5, 1.65, 1.78, 1.9, 1.98, 2.06, 2.15, 2.3], [0, .2, .4, .6, .76, 1.1], SEDAN["grid"][2][:-4] + [.10, .30, .5, .75, 1.0]))
hatch = Car(**HATCH)

# ---- cars of ten and more years ago: rounder, with a drooping nose and tall lamps
SEDANB = dict(COMMON, L2=2.44, W2=.92, R=.342, arch=.385, wf=1.485, wr=-1.34, track=1.6, tw=.215, rim=.240, wstyle=5, crease=0., lines=[(.80, -.028, .022, .09, .13, -2.5, 2.3), (.33, -.03, .016, .10, .06, -1.1, 1.15)], belt=.96,
    hood=[(2.62, .56), (2.46, .66), (2.32, .735), (2.1, .80), (1.8, .862), (1.5, .905), (1.2, .94), (.9, .955), (0, .96), (-1.2, .99), (-1.65, 1.045), (-2.0, 1.068), (-2.28, 1.07), (-2.4, 1.075), (-2.6, 1.02)],
    green=[(1.45, .72), (1.25, .865), (1.05, .985), (.8, 1.13), (.55, 1.262), (.35, 1.352), (.15, 1.413), (-.15, 1.443), (-.5, 1.438), (-.85, 1.4), (-1.15, 1.322), (-1.45, 1.205), (-1.7, 1.095), (-1.9, 1.0), (-2.1, .89)],
    side=[(.14, 0.790), (.2, 0.835), (.28, 0.872), (.4, 0.888), (.55, 0.900), (.7, 0.906), (.8, 0.898), (.88, 0.878), (.94, 0.850), (.98, 0.822), (1.05, 0.785), (1.2, 0.718), (1.35, 0.642), (1.5, 0.560)],
    front=[(.1, 2.2), (.18, 2.32), (.28, 2.40), (.4, 2.435), (.52, 2.44), (.62, 2.425), (.7, 2.385), (.78, 2.30), (.9, 2.12)], rear=[(.12, 2.2), (.22, 2.33), (.36, 2.415), (.5, 2.44), (.62, 2.432), (.75, 2.40), (.9, 2.385), (1.02, 2.40), (1.1, 2.39)], under=[(-2.5, .27), (-2.1, .2), (-1, .185), (1, .185), (2.1, .175), (2.5, .2)],
    beltline=[(1.2, .955), (0, .972), (-.8, .992), (-1.5, 1.022)], cpillar=[(.9, -1.5), (1.02, -1.42), (1.15, -1.24), (1.28, -1.0), (1.4, -.7)], dlof=.93, header=.30, rheader=-1.0, bootf=-1.86, bootx=.66, bootz=.60, bonnet=[(2.4, .60), (2.1, .66), (1.6, .72), (1.1, .76)], hoodf=2.33, cowl=1.13,
    reardoor=[(.25, -.92), (.5, -.95), (.7, -1.05), (.85, -1.17), (.98, -1.24), (1.1, -1.2), (1.25, -1.03), (1.4, -.8)], doorf=1.0, bpost=-.25, fbz=.60, fbs=2.0, rbz=.60,
    head=[(.44, .618), (.62, .60), (.95, .635), (.95, .73), (.72, .69), (.46, .652)], heads=1.99, drl=[(.40, .634), (.46, .624), (.62, .607), (.95, .642)], eyes=[(.60, .642), (.68, .652)],
    intakes=[([(-.1, .27), (.50, .27), (.60, .38), (.52, .505), (-.1, .52)], "grille"), ([(-.1, .60), (.40, .60), (.39, .638), (-.1, .65)], "vent"), ([(.755, .30), (.80, .33), (.815, .47), (.785, .475)], "vent")],
    bars=[(.31, .53, .012, TRM), (.355, .56, .012, TRM), (.40, .57, .012, TRM), (.445, .55, .012, TRM), (.488, .52, .012, TRM), (.625, .39, .010, "CHROME")],
    tail=[(.40, .80), (.95, .765), (.95, .915), (.66, .925), (.42, .885)], tails=2.03, reverse=(.60, .812), prec=[(-.1, .625), (.27, .625), (.26, .775), (-.1, .775)],
    pfz=.40, prz=.70, mir=(.80, 1.0), handles=[(-.10, .845), (-1.02, .862)], wip=1.03,
    grid=([-2.6, -2.45, -2.34, -2.2, -2.04, -1.88, -1.72, -1.55, -1.38, -1.2, -1.02, -.84, -.62, -.36, -.1, .14, .32, .46, .62, .8, .96, 1.08, 1.2, 1.36, 1.55, 1.74, 1.92, 2.06, 2.18, 2.28, 2.36, 2.46, 2.6], [0, .2, .4, .6, .8, 1.1], [0, lambda s: .27, lambda s: .40, lambda s: .54, lambda s: .68, lambda s: .80 - .028 * s, lambda s: .86 - .02 * s, lambda s: .92 - .012 * s, lambda s: .975 - .01 * s, .25, .55, 1.0]))
sedanb = Car(**SEDANB)
SUVB = dict(SEDANB, L2=2.30, W2=.925, R=.362, arch=.405, archp=2.35, wf=1.385, wr=-1.305, track=1.60, tw=.23, rim=.258, belt=1.10, cladding=True, hatch=True, crz=.95, sill=.12, apron=.12, scallop=.026, kg=.085, kh=.07, kr=.085, kf=.10, fsweep=.30, rsweep=.17, rpow=4.2, gcrown=.075, taper_r=.055, crease=.0, lines=[(.95, -.028, .024, .09, .13, -2.4, 2.2), (.47, -.04, .020, .10, .07, -1.0, 1.05)], hcrease=.012, wellx=.58,
    hood=[(2.5, .82), (2.36, .945), (2.2, 1.0), (2.0, 1.03), (1.7, 1.057), (1.4, 1.08), (1.1, 1.10), (.8, 1.11), (0, 1.11), (-1.2, 1.12), (-2.4, 1.12)],
    green=[(1.5, .80), (1.3, .955), (1.1, 1.095), (.85, 1.27), (.62, 1.425), (.42, 1.54), (.22, 1.612), (0, 1.65), (-.4, 1.678), (-.9, 1.682), (-1.4, 1.668), (-1.8, 1.644), (-2.05, 1.622), (-2.4, 1.585)],
    side=[(.18, 0.825), (.25, 0.862), (.34, 0.893), (.46, 0.904), (.62, 0.910), (.78, 0.915), (.92, 0.911), (1.02, 0.893), (1.08, 0.868), (1.13, 0.840), (1.22, 0.805), (1.35, 0.755), (1.5, 0.695), (1.65, 0.622)],
    front=[(.15, 2.09), (.25, 2.20), (.36, 2.265), (.5, 2.295), (.65, 2.30), (.80, 2.29), (.92, 2.255), (1.0, 2.19), (1.1, 2.02)],
    rear=[(.15, 2.06), (.28, 2.19), (.42, 2.28), (.55, 2.30), (.68, 2.295), (.8, 2.27), (.95, 2.262), (1.08, 2.25), (1.2, 2.215), (1.35, 2.165), (1.5, 2.105), (1.62, 2.05), (1.75, 1.98)], under=[(-2.4, .35), (-2.0, .26), (-1, .23), (1, .23), (2.0, .23), (2.4, .29)],
    beltline=[(1.1, 1.085), (0, 1.105), (-.8, 1.12), (-1.5, 1.14), (-2.0, 1.165)], cpillar=[(1.0, -2.0), (1.14, -1.99), (1.28, -1.93), (1.42, -1.80), (1.56, -1.60)], dlof=.84, header=.17, rhz=1.52, rwz=1.18, rwside=.12, bootf=-1.96, bootx=.79, bootz=.62,
    bonnet=[(2.3, .66), (2.0, .73), (1.6, .775), (1.1, .80)], hoodf=2.2, cowl=1.05, reardoor=[(.28, -.86), (.55, -.90), (.75, -.99), (.95, -1.13), (1.1, -1.20), (1.25, -1.2), (1.4, -1.14), (1.55, -1.02)], doorf=.90, bpost=-.20, fbz=.70, fbs=1.84, rbz=.64,
    head=[(.50, .845), (.70, .812), (.99, .835), (.99, .945), (.76, .94), (.53, .905)], heads=1.80, drl=[(.4, .872), (.50, .863), (.70, .830), (.99, .853)], eyes=[(.635, .880), (.755, .884)], eyer=.03,
    intakes=[([(-.1, .575), (.36, .575), (.47, .67), (.455, .845), (-.1, .875)], "grille"), ([(-.1, .30), (.60, .30), (.68, .37), (.62, .45), (-.1, .46)], "grille"), ([(.74, .50), (.82, .52), (.83, .63), (.76, .64)], "vent")],
    bars=[(.605, .36, .009, TRM), (.635, .39, .009, TRM), (.665, .43, .009, TRM), (.695, .43, .009, TRM), (.725, .43, .009, TRM), (.755, .43, .009, TRM), (.785, .43, .009, TRM), (.815, .42, .009, TRM), (.852, .43, .014, "CHROME"), (.34, .62, .012, TRM), (.38, .64, .012, TRM), (.42, .62, .012, TRM)],
    tail=[(.50, .985), (.72, .965), (.99, .915), (.99, 1.085), (.80, 1.10), (.52, 1.055)], tails=1.90, reverse=(.66, 1.0), prec=[(-.1, .735), (.27, .735), (.26, .895), (-.1, .895)], pfz=.50, prz=.815, mir=(.74, 1.135), handles=[(-.05, .985), (-.96, 1.0)], wip=.99, fin=-1.35, railx=(.0, -1.85), raily=.60, railm=("ALU", (150, 152, 156)), extra=rails, reg="LCB 7306",
    grid=([-2.5, -2.33, -2.2, -2.06, -1.9, -1.74, -1.56, -1.38, -1.2, -1.02, -.82, -.6, -.35, -.1, .12, .3, .45, .62, .8, .95, 1.08, 1.2, 1.34, 1.52, 1.7, 1.86, 1.98, 2.08, 2.17, 2.25, 2.35, 2.5], [0, .2, .4, .6, .8, 1.13], [0, lambda s: .32, lambda s: .47 - .04 * s, lambda s: .62, lambda s: .78, lambda s: .95 - .028 * s, lambda s: 1.01 - .015 * s, lambda s: 1.06 - .01 * s, lambda s: 1.11 - .01 * s, .22, .45, .7, 1.0]))
suvb = Car(**dict(SUVB, wstyle=1))

class Minivan(Car):
    """sliding rear doors with a track below the quarter glass, short bonnet, long roof"""
    def cuts(s, sh):
        Car.cuts(s, sh)
        if L.Q == 0: Z = lambda P: P[:, 2]; S = lambda P: P[:, 0]; sh.rect((lambda P: -2.28 - S(P), lambda P: S(P) + 1.06, lambda P: s.trk - Z(P), lambda P: Z(P) - s.trk - .022), "track", labels=("body",), where=lambda c, n: (n[:, 1] > .3) & (c[:, 0] < -.9))
        return sh
MINIVAN = dict(SUV, L2=2.56, W2=.995, R=.355, arch=.399, archp=2., wf=1.56, wr=-1.50, track=1.72, tw=.235, rim=.255, wstyle=0, belt=1.12, cladding=False, sill=.09, apron=.05, wellx=.62, trk=1.055, flare=.007, fsweep=.34, fpow=3.2, rsweep=.14, rpow=4.4, gcrown=.055, taper_r=.035, taper_f=.05, hbow=.09,
    lines=[(.985, -.02, .024, .08, .14, -2.6, 2.3), (.46, -.03, .024, .10, .07, -1.05, 1.1)], haunch=[(-1.55, .92, .014, .5, .17), (1.56, .88, .012, .42, .15)],
    hood=[(2.8, .70), (2.62, .84), (2.5, .925), (2.34, .985), (2.1, 1.035), (1.85, 1.075), (1.6, 1.11), (1.3, 1.135), (0, 1.14), (-1.2, 1.14), (-2.7, 1.14)],
    green=[(1.95, .86), (1.75, 1.01), (1.55, 1.14), (1.3, 1.295), (1.05, 1.435), (.8, 1.555), (.6, 1.632), (.35, 1.695), (0, 1.735), (-.5, 1.752), (-1.1, 1.748), (-1.7, 1.725), (-2.1, 1.70), (-2.3, 1.68), (-2.7, 1.60)],
    side=[(.16, 0.886), (.23, 0.926), (.32, 0.952), (.46, 0.962), (.60, 0.966), (.75, 0.970), (.92, 0.971), (1.02, 0.966), (1.08, 0.952), (1.13, 0.931), (1.22, 0.901), (1.35, 0.858), (1.5, 0.801), (1.65, 0.736), (1.8, 0.656)],
    front=[(.12, 2.36), (.19, 2.45), (.28, 2.515), (.40, 2.54), (.50, 2.552), (.62, 2.558), (.72, 2.55), (.82, 2.525), (.92, 2.45), (1.02, 2.32)],
    rear=[(.14, 2.38), (.22, 2.47), (.34, 2.535), (.48, 2.555), (.62, 2.56), (.72, 2.53), (.80, 2.515), (.98, 2.51), (1.12, 2.50), (1.26, 2.46), (1.45, 2.385), (1.58, 2.33), (1.63, 2.345), (1.67, 2.365), (1.8, 2.37)], under=[(-2.7, .30), (-2.2, .21), (-1, .18), (1, .18), (2.2, .18), (2.7, .24)],
    beltline=[(1.6, 1.065), (.8, 1.09), (0, 1.105), (-1.0, 1.12), (-2.0, 1.135), (-2.3, 1.15)], cpillar=[(1.1, -2.27), (1.3, -2.235), (1.45, -2.18), (1.6, -2.08)], dlof=1.34, header=.40, rhz=1.60, rwz=1.17, rwside=.12, bootf=-2.2, bootx=.84, bootz=.58, bonnet=[(2.6, .66), (2.3, .75), (1.9, .84), (1.4, .87)], hoodf=2.42, cowl=1.52, cowlx=.80,
    reardoor=[(.28, -1.02), (.55, -1.04), (.95, -1.10), (1.25, -1.10), (1.6, -1.08)], doorf=1.30, bpost=.10, fbz=.62, fbs=2.05, rbz=.60,
    head=[(.50, .795), (.70, .765), (1.03, .800), (1.03, .905), (.84, .895), (.53, .842)], heads=1.98, drl=[(.45, .81), (.52, .808), (.70, .783), (1.03, .818)], eyes=[(.66, .822), (.775, .838)], eyer=.022,
    intakes=[([(-.1, .66), (.45, .66), (.47, .80), (-.1, .815)], "grille"), ([(-.1, .30), (.62, .30), (.70, .40), (.60, .54), (-.1, .56)], "grille"), ([(.78, .40), (.88, .41), (.885, .56), (.83, .58)], "vent")], bars=[(z, x, .011, TRM) for z, x in ((.69, .44), (.725, .45), (.76, .45), (.34, .64), (.38, .68), (.42, .68), (.46, .65), (.50, .62))] + [(.795, .455, .014, "CHROME")],
    tail=[(.50, 1.03), (.80, 1.0), (1.03, .96), (1.03, 1.12), (.88, 1.14), (.52, 1.095)], tails=2.14, reverse=(.66, 1.07), prec=[(-.1, .755), (.28, .755), (.27, .92), (-.1, .92)], pfz=.60, prz=.835, mir=(1.16, 1.135), mirs=1.15, handles=[(.24, .965), (-.86, .98)], wip=1.42, fin=-1.7, extra=None, reg="LKH 5190",
    grid=([-2.76, -2.6, -2.5, -2.42, -2.34, -2.26, -2.16, -2.02, -1.86, -1.68, -1.5, -1.32, -1.12, -.85, -.55, -.2, .1, .35, .55, .75, .95, 1.12, 1.28, 1.42, 1.55, 1.7, 1.85, 2.0, 2.14, 2.26, 2.36, 2.44, 2.51, 2.58, 2.76], [0, .22, .44, .66, .84, 1.2], [0, lambda s: .26, lambda s: .36, lambda s: .46 - .03 * s, lambda s: .495 - .03 * s, lambda s: .60, lambda s: .74, lambda s: .87, lambda s: .985 - .02 * s, lambda s: 1.01 - .02 * s, lambda s: 1.055 - .01 * s, lambda s: 1.105 - .01 * s, .10, .30, .5, .75, 1.0]))
minivan = Minivan(**MINIVAN)

class Pickup(Car):
    """crew cab and a short bed under a soft black cover"""
    def cuts(s, sh):
        Car.cuts(s, sh); S = lambda P: P[:, 0]; X = lambda P: np.abs(P[:, 1]); Z = lambda P: P[:, 2]
        if L.Q == 0:
            sh.cut(lambda P: smax(smax(X(P) - .80, S(P) + 1.32, .03), -2.78 - S(P), .03), "cover", labels=("body",), where=lambda c, n: (n[:, 2] > .6) & (c[:, 0] < -1.2))
            sh.cut(lambda P: S(P) + 1.215, None, labels=("body",), where=lambda c, n: (np.abs(c[:, 0] + 1.2) < .3) & (c[:, 2] > .5)); c = sh.V[sh.F].mean(1); sh.lab[(sh.lab == 0) & (c[:, 0] < -1.215) & (c[:, 2] > .5)] = sh.lid("bed")
        return sh
    MATS = dict(Car.MATS, cover=("SASH", (24, 24, 26)), bed="CARPAINT")
PICKUP = dict(SUVL, L2=2.94, W2=1.01, wf=1.88, wr=-1.78, R=.405, arch=.462, archp=3., track=1.72, tw=.27, rim=.265, wstyle=6, hatch=False, rwpoly=None, qpost=False, cladding=False, sill=.13, apron=.02, rheader=-1.06, rbow=.02, extra=None, bootf=-2.84, bootx=.76, bootz=.72, taper_r=.02,
    hood=[(3.2, 1.0), (3.0, 1.14), (2.88, 1.195), (2.6, 1.222), (2.2, 1.245), (1.8, 1.262), (1.4, 1.275), (0, 1.285), (-1.0, 1.33), (-1.4, 1.375), (-2.0, 1.385), (-2.7, 1.39), (-3.1, 1.39)],
    green=[(1.95, .93), (1.75, 1.10), (1.55, 1.255), (1.32, 1.43), (1.12, 1.575), (.92, 1.70), (.72, 1.79), (.45, 1.85), (.1, 1.885), (-.4, 1.895), (-.8, 1.885), (-1.0, 1.862), (-1.08, 1.80), (-1.14, 1.68), (-1.22, 1.45), (-1.30, 1.2), (-1.4, .9), (-3.1, .5)],
    front=[(.24, 2.72), (.34, 2.83), (.46, 2.90), (.62, 2.93), (.8, 2.94), (1.0, 2.925), (1.1, 2.89), (1.18, 2.82), (1.28, 2.62)], rear=[(.3, 2.8), (.42, 2.88), (.52, 2.935), (.66, 2.94), (.74, 2.90), (.9, 2.885), (1.2, 2.88), (1.38, 2.875), (1.45, 2.86)], under=[(-3.1, .50), (-2.5, .40), (-1, .31), (1, .31), (2.4, .31), (3.1, .38)],
    beltline=[(1.5, 1.255), (.6, 1.275), (0, 1.285), (-.9, 1.30)], cpillar=[(1.2, -.98), (1.4, -.965), (1.6, -.93), (1.8, -.86)], dlof=1.28, header=.60, bonnet=[(3.0, .78), (2.6, .83), (2.1, .88), (1.5, .89)], hoodf=2.82, cowl=1.50, reardoor=[(.3, -1.0), (.6, -1.04), (1.0, -1.10), (1.3, -1.10), (1.8, -1.05)], doorf=1.36, bpost=.18, fbz=.76, fbs=2.46, rbz=.74,
    lines=[(1.09, .0, .024, .09, .14, -3., 2.8), (.58, -.01, .022, .10, .08, -1.1, 1.35)], haunch=[(-1.78, 1.02, .016, .55, .18), (1.88, 1.02, .016, .5, .18)],
    head=[(.66, .90), (1.06, .90), (1.06, 1.095), (.66, 1.095)], heads=2.50, drl=[(.5, .925), (1.1, .925)], eyes=[(.76, 1.01), (.87, 1.01)], intakes=[([(-.1, .70), (.56, .70), (.60, .76), (.60, 1.10), (-.1, 1.115)], "grille"), ([(-.1, .42), (.66, .42), (.70, .48), (.64, .56), (-.1, .56)], "grille"), ([(.76, .56), (.90, .57), (.90, .70), (.76, .70)], "vent")],
    bars=[(z, .57, .020, TRM) for z in (.76, .83, .90, .97, 1.04)] + [(.91, .58, .045, "CHROME"), (.46, .66, .012, TRM), (.50, .67, .012, TRM)],
    tail=[(.885, .92), (1.06, .92), (1.06, 1.34), (.885, 1.34)], tails=2.78, reverse=(.97, 1.02), prec=None, pfz=.62, prz=.66, mir=(1.24, 1.32), mirs=1.35, handles=[(.32, 1.15), (-.86, 1.16)], wip=1.60, fin=None, rwz=1.42, rwside=.16, reg="KCD 8846", regw=False,
    grid=([-3.14, -2.94, -2.8, -2.6, -2.36, -2.14, -1.95, -1.78, -1.6, -1.42, -1.31, -1.25, -1.19, -1.13, -1.07, -1.0, -.88, -.6, -.25, .1, .4, .65, .85, 1.05, 1.22, 1.38, 1.52, 1.7, 1.88, 2.06, 2.24, 2.42, 2.6, 2.76, 2.88, 3.0, 3.14], [0, .22, .44, .66, .82, 1.22], [0, lambda s: .44, lambda s: .58 - .01 * s, lambda s: .625 - .01 * s, lambda s: .74, lambda s: .92, lambda s: 1.09, lambda s: 1.135, lambda s: 1.19, lambda s: 1.26, .10, .30, .5, .75, 1.0]))
pickup = Pickup(**PICKUP)

class Van(Car):
    """high-roof cargo van: one cab window each side, load doors, unpainted bumpers"""
    sheets = (); roofribs = (); backs = (); fine = 1.2; thin = ((.0040, 5.0, .003), (.03, 25, .03, 1.2))
    def field(s, P):        # the load doors are pressed in as well: middle, half size, corner, depth
        f = Car.field(s, P); X, Z = np.abs(P[:, 1]), P[:, 2]
        for q in s.backs: f = np.maximum(f, np.where(P[:, 0] < 0, -P[:, 0] - (s.RR(Z) - s.rsweep * (X / s.W2) ** s.rpow) + q[5] * step(-sdround(X, Z, *q[:5]), 0, .026), -9)) if q[5] else f
        return f
    def sheet(s, S, Z, q): return sdround(S, Z, (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[1] - q[0]) / 2, (q[3] - q[2]) / 2, .07)
    def half(s, S, Z):
        h = Car.half(s, S, Z)
        for q in s.sheets: h = h - q[4] * step(-s.sheet(S, Z, q), 0, .026)
        return h
    def gt(s, S, X):
        z = Car.gt(s, S, X)
        for x in s.roofribs: z = z - .011 * step(.075 - np.abs(np.abs(X) - x), 0, .022) * step(-S, .25, .40) * step(S, -s.L2 + .22, -s.L2 + .36)
        return z
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; sh.refine(.11, it=4) if s.sheets else None
        if Q == 0 and not s.cutaway: sh.refine(.045, where=lambda c, n: (c[:, 0] < -s.L2 + .16) & (n[:, 0] < -.08) & (n[:, 0] > -.985), it=3); sh.refine(.06, where=lambda c, n: (c[:, 0] < .6) & (n[:, 2] > .12) & (n[:, 2] < .97) & (n[:, 1] > .12), it=2)      # the rounded edges behind and along the roof: in wide triangles the light on them ran in scallops
        Car.cuts(s, sh); low = lambda P: s.top(S(P), X(P)) - Z(P)
        if Q == 0:
            sd = lambda c, n: (n[:, 1] > .3)
            sh.cut(lambda P: smax(smax(s.ZB(S(P)) + s.sill + .04 - Z(P), smax(Z(P) - s.zup[0], .035 - low(P), .04), .04), smax(smax(S(P) - s.dr[0], s.dr[1] - S(P), .05), s.arch + .05 - np.hypot(S(P) - s.wf, Z(P) - s.R), .04), .05), "door", where=sd)
            sh.cut(lambda P: smax(smax(s.ZB(S(P)) + s.sill + .05 - Z(P), Z(P) - s.zup[1], .05), smax(S(P) - s.dr[2], s.dr[3] - S(P), .05), .05), "slide", where=sd)
            sh.rect((lambda P: -2.44 - S(P), lambda P: S(P) - s.dr[3] + .04, lambda P: 1.135 - Z(P), lambda P: Z(P) - 1.165), "track", where=lambda c, n: sd(c, n) & (c[:, 0] < -.2))
            sh.cut(lambda P: smax(smax(X(P) - (s.half(S(P), Z(P)) - .055), s.bootz - Z(P), .05), Z(P) + .05 * X(P) ** 2 - s.zup[2], .05), "boot", labels=("body",), where=lambda c, n: (c[:, 0] < -2.) & (n[:, 0] < -.12))
        for q in s.sheets if Q == 0 else ():      # the mesh runs along the foot and the head of every slope; each door keeps its own sheets, so that the gaps round it stay
            g = lambda P: s.sheet(S(P), Z(P), q); on = lambda c, n: (n[:, 1] > .5) & (s.sheet(c[:, 0], c[:, 2], q) < .05); sh.refine(.05, where=lambda c, n: on(c, n) & (s.sheet(c[:, 0], c[:, 2], q) > -.06), labels=("body", "slide", "door"), it=3)
            for a in ("body", "slide", "door"):
                if a in sh.names: sh.cut(lambda P: g(P) - .012, "rim_" + a, (a,), on); sh.cut(lambda P: g(P) + .044, "pan_" + a, ("rim_" + a,), on) if "rim_" + a in sh.names else None; sh.cut(lambda P: g(P) + .013, None, ("rim_" + a,), on)
        for q in s.backs if Q == 0 else ():
            g = lambda P: sdround(X(P), Z(P), *q[:5]); on = lambda c, n: (n[:, 0] < -.5) & (sdround(c[:, 1], c[:, 2], *q[:5]) < .05); sh.refine(.05, where=lambda c, n: on(c, n) & (sdround(c[:, 1], c[:, 2], *q[:5]) > -.06), labels=("boot",), it=3)
            sh.cut(lambda P: g(P) - .012, "rim_boot", ("boot",), on); sh.cut(lambda P: g(P) + .044, "pan_boot", ("rim_boot",), on); sh.cut(lambda P: g(P) + .013, None, ("rim_boot",), on)
        up = lambda c, n: (n[:, 1] > .3) & (c[:, 2] > 1.1)
        if s.band and Q < 2:
            sh.cut(lambda P: smax(smax(S(P) - .40, -2.46 - S(P), .10), smax(1.27 - Z(P), Z(P) - 2.03, .10), .10), "band", labels=("body", "slide"), where=up)
            for a, c in ((-2.43, -1.62), (-1.58, -.62), (-.58, .37)): sh.rect((lambda P: a - S(P), lambda P: S(P) - c, lambda P: 1.30 - Z(P), lambda P: Z(P) - 2.0), "bg", labels=("band",), where=up)
        if s.cutaway: sh.cut(lambda P: S(P) - .44, None, labels=tuple(sh.names)); c = sh.V[sh.F].mean(1); k = c[:, 0] > .44; sh.F = sh.F[k]; sh.lab = sh.lab[k]        # only the cab: behind it stands a bare frame
        return sh
def van_extra(s, b):
    q = L.Q; K = ("SASH", (30, 30, 32))
    zs = lin(.62, s.zup[2] - .03, 5) + [s.zup[2] - .03]; p = [s.sh.surf(-1., 0, z, "s-")[0] for z in zs]; b.tube([(0, -c[0] + .0005, z) for c, z in zip(p, zs)], 0, 4, "DARK", flat=(.012, .006), tol=0) if q == 0 else None
    if q < 2:
        for sg in (1, -1):      # hinges, handle, high stop lamp
            for z in s.hinge if q == 0 else ():
                c = s.sh.surf(-1., .93 - .03 * (z > 1.5) - .03 * (z > 2), z, "s-")[0]; b.box((sg * c[1] - .035, -c[0] - .02, z - .03), (sg * c[1] + .035, -c[0] + .018, z + .03), K, .006)
        for sg in (1, -1):      # lamps on the flanks: amber behind the front wheel, red before the rear bumper; the rail the load door runs in
            for S0, z, m in ((s.wf - .56, .70, ("SIGN", (226, 128, 24))), (-s.L2 + .30, .70, "TAIL")): c = s.sh.surf(S0, 0, z, "x")[0]; b.box((sg * (c[1] - .004), -S0 - .045, z - .016), (sg * (c[1] + .010), -S0 + .045, z + .016), m, .005)
            if q == 0:
                xs = np.linspace(s.dr[3] - .06, -2.42, 9); p = s.sh.surf(xs, 0, 1.150, "x"); b.tube([(sg * (c[1] - .006), -u, 1.146) for u, c in zip(xs, p)], 0, 4, ("ALU", (170, 172, 174)), flat=(.006, .010), tol=0)
        c = s.sh.surf(-1., .09, 1.12, "s-")[0]; b.box((.05, -c[0] - .005, 1.02), (.10, -c[0] + .03, 1.22), K, .008)
        u = s.zup[2] + .04; c = s.sh.surf(-1., 0, u, "s-")[0]; b.box((-.16, -c[0] - .03, u - .015), (.16, -c[0] + .008, u + .02), "TAIL")
        c = s.sh.surf(-1., 0, .40, "s-")[0]; b.box((-.72, -c[0] - .06, .43), (.72, -c[0] + .11, .475), K, .012)     # step bumper
VAN = dict(SEDAN, lines=[], zup=(2.02, 2.20, 2.36), dr=(1.62, .52, .42, -.80), hinge=(.80, 1.72, 2.2), L2=2.74, W2=1.0, R=.345, arch=.405, wf=1.78, wr=-1.52, track=1.72, tw=.225, rim=.215, wstyle=3, rimc=("SASH", (150, 152, 156)), belt=1.24, hatch=True, qpost=False, crz=1.06, crt=0., crease=0., hcrease=.006, scallop=.012, flare=.012, taper_r=0., taper_f=.035, tilt=0., pinch=.018, kh=.06, kg=.10, kf=.06, kr=.045, fsweep=.27, fpow=3.4, rsweep=.03, rpow=4., gcrown=.05, wbow=.16, rbow=0., sill=.12, apron=0., wellx=.62,
    hood=[(2.9, .97), (2.74, 1.05), (2.6, 1.095), (2.4, 1.135), (2.15, 1.19), (1.9, 1.24), (1.6, 1.28), (0, 1.3), (-2.9, 1.3)], green=[(2.3, .93), (2.05, 1.18), (1.80, 1.43), (1.55, 1.68), (1.30, 1.93), (1.12, 2.10), (.95, 2.25), (.72, 2.39), (.42, 2.485), (.1, 2.52), (-.5, 2.535), (-1.5, 2.54), (-2.9, 2.53)],
    side=[(.2, .925), (.3, .965), (.42, .985), (.6, .996), (1.0, .999), (1.3, .996), (1.6, .986), (2.0, .964), (2.3, .945), (2.6, .925)], front=[(.2, 2.60), (.3, 2.69), (.40, 2.735), (.52, 2.74), (.60, 2.728), (.75, 2.712), (.9, 2.69), (1.0, 2.665), (1.08, 2.61), (1.2, 2.45)], rear=[(.2, 2.62), (.35, 2.71), (.5, 2.735), (.8, 2.735), (1.5, 2.725), (2.2, 2.705), (2.6, 2.69)], under=[(-2.9, .36), (-2.2, .28), (-1, .25), (1, .25), (2.3, .24), (2.9, .27)],
    # flat sheets set back between the ribs of the load room: from, to, lower and upper edge, how deep
    sheets=((-2.50, -.90, 1.24, 2.18, .011), (-.70, .32, 1.24, 2.10, .011), (-.70, .32, .60, .98, .007), (.62, 1.26, .60, .98, .007)), roofribs=(.20, .52), backs=((.44, .95, .30, .20, .06, .010),), MATS=dict(Car.MATS, fbump=PL, rbump=PL),
    beltline=[(2.2, 1.15), (1.5, 1.21), (.6, 1.23)], cpillar=[(1.0, .62), (2.2, .62)], dlof=1.74, dltop=1.94, rail=.115, cowlx=.86, header=1.04, dlor=.13, rwr=.07, rwpoly=[(.18, 1.41), (.62, 1.41), (.60, 1.93), (.18, 1.93)], rwz=1.3, rhz=2., bootf=-2.2, bootz=.58, bonnet=[(2.6, .66), (2.2, .74), (1.8, .82)], hoodf=2.52, cowl=1.86, fbz=.62, fbs=2.12, rbz=.58,
    head=[(.665, .80), (.80, .775), (1.03, .80), (1.03, 1.10), (.93, 1.085), (.70, .965)], heads=2.27, drl=[(.55, .835), (.64, .825), (.74, .815), (1.03, .872)], eyes=[(.72, .875), (.82, .915)], eyer=.032, intakes=[([(-.1, .665), (.53, .665), (.60, .72), (.625, .925), (.58, .955), (-.1, .965)], "grille"), ([(-.1, .34), (.60, .34), (.66, .385), (.63, .47), (-.1, .47)], "grille")],
    bars=[(.735, .585, .034, PL), (.815, .60, .034, PL), (.895, .60, .034, PL), (.405, .62, .02, PL)], tail=[(.885, .92), (1.05, .92), (1.05, 1.60), (.885, 1.60)], tails=2.56, reverse=(.99, 1.06), tailres=.075, prec=None, pfz=.53, prz=.80, mir=(1.60, 1.30), mirs=2.1, mirm=TRM, handles=[(.68, 1.08), (.29, 1.08)], wip=1.86, fin=None, extra=van_extra, reg="76403 NC", regw=True,
    grid=([-2.85, -2.62, -2.45, -2.2, -1.95, -1.72, -1.52, -1.3, -1.05, -.7, -.3, .1, .45, .75, 1.0, 1.2, 1.4, 1.58, 1.75, 1.92, 2.08, 2.22, 2.36, 2.48, 2.58, 2.7, 2.85], [0, .22, .44, .64, .84, 1.2], [0, lambda s: .36, lambda s: .5, lambda s: .7, lambda s: .88, lambda s: 1.06, lambda s: 1.17, .12, .35, .6, .82, 1.0]))
van = Van(**VAN)
# the older full-size van: low roof, a real bonnet, upright square nose
VANL = dict(VAN, zup=(1.80, 1.86, 1.93), dr=(1.82, .70, .58, -.74), hinge=(.80, 1.30, 1.80), L2=2.85, W2=1.0, R=.365, arch=.425, wf=1.96, wr=-1.47, tw=.245, rim=.212, taper_f=.03, fsweep=.12, fpow=4., wbow=.12, hbow=.05, rimc=("SASH", (172, 174, 178)),
    hood=[(3.05, 1.00), (2.85, 1.065), (2.7, 1.10), (2.4, 1.16), (2.1, 1.205), (1.9, 1.235), (1.6, 1.26), (0, 1.3), (-3.05, 1.3)], green=[(2.5, .80), (2.25, 1.05), (2.05, 1.26), (1.85, 1.46), (1.65, 1.65), (1.47, 1.81), (1.30, 1.93), (1.05, 2.015), (.65, 2.06), (0, 2.08), (-1, 2.085), (-2, 2.08), (-3.05, 2.05)],
    side=[(.2, .90), (.3, .955), (.42, .982), (.7, .998), (1.0, .998), (1.3, .985), (1.6, .95), (1.9, .905), (2.1, .87), (2.4, .82)], front=[(.25, 2.68), (.36, 2.79), (.5, 2.845), (.64, 2.85), (.72, 2.825), (.9, 2.82), (1.0, 2.805), (1.09, 2.76), (1.2, 2.60)], rear=[(.2, 2.68), (.35, 2.79), (.5, 2.83), (.8, 2.825), (1.4, 2.80), (1.9, 2.765), (2.2, 2.73)], under=[(-3.05, .43), (-2.4, .35), (-1, .30), (1, .30), (2.4, .29), (3.05, .35)],
    beltline=[(2.4, 1.20), (1.5, 1.235), (.6, 1.25)], cpillar=[(1.0, .78), (2.2, .78)], dlof=1.93, dltop=1.80, rail=.10, header=1.24, rwpoly=[(.16, 1.28), (.66, 1.28), (.635, 1.71), (.16, 1.71)], dlor=.10, sheets=((-2.62, -.86, 1.23, 1.78, .010), (-.64, .48, 1.23, 1.76, .010)), roofribs=(.18, .50), backs=((.42, .88, .28, .17, .05, .010),), rwz=1.2, rhz=1.8, bootf=-2.35, bootz=.60, bonnet=[(2.8, .72), (2.4, .80), (2.0, .86)], hoodf=2.70, cowl=2.06, fbz=.62, fbs=2.45, rbz=.58, cowlx=.88,
    head=[(.63, .77), (.965, .77), (.965, 1.03), (.63, 1.03)], heads=2.45, drl=[(.55, .865), (.95, .865)], eyes=[(.70, .935), (.82, .935)], eyer=.045, intakes=[([(-.1, .77), (.575, .77), (.575, 1.03), (-.1, 1.035)], "grille"), ([(-.1, .42), (.56, .42), (.60, .48), (.56, .54), (-.1, .54)], "grille")], bars=[(.82, .54, .012, PL), (.90, .55, .05, PL), (.98, .54, .012, PL), (.48, .56, .02, PL)],
    tail=[(.87, .96), (1.05, .96), (1.05, 1.44), (.87, 1.44)], tails=2.70, reverse=(.99, 1.06), pfz=.60, prz=.72, mir=(1.72, 1.32), mirs=1.75, handles=[(.84, 1.06), (.45, 1.06)], wip=2.02, reg="52718 MN",
    grid=([-3.05, -2.8, -2.6, -2.35, -2.05, -1.75, -1.47, -1.2, -.95, -.6, -.2, .2, .55, .85, 1.1, 1.3, 1.5, 1.7, 1.9, 2.08, 2.25, 2.42, 2.56, 2.68, 2.8, 2.92, 3.05], *VAN["grid"][1:]))
vanl = Van(**VANL)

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
        if Q < 2: sh.rect((lambda P: X(P) - .88, lambda P: .72 - Z(P), lambda P: Z(P) - .96), "vent", labels=("body", "aqua"), where=rr); sh.rect((lambda P: X(P) - .97, lambda P: 1.42 - Z(P), lambda P: Z(P) - 2.62), "rpanel", labels=("body", "stripe"), where=rr)
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), s.head, .02), 5.5 - S(P), .02), "head", where=fr)
        rnd = lambda c, n: np.abs(n[:, 2]) < .8; wave = lambda P: S(P) - 1.6 - 5.2 * np.maximum(Z(P) - .55, 0) ** 1.25
        if Q == 0: sh.refine(.30, where=lambda c, n: rnd(c, n) & (np.abs(c[:, 0] - 1.6 - 5.2 * np.maximum(c[:, 2] - .55, 0) ** 1.25) < .35) & (c[:, 2] < 1.33), it=2)
        sh.cut(lambda P: np.maximum(-wave(P), Z(P) - 1.30), "aqua", where=lambda c, n: rnd(c, n) & (c[:, 2] < 1.5)); sh.cut(lambda P: np.maximum(-.22 - wave(P), Z(P) - 1.30), "stripe", where=lambda c, n: rnd(c, n) & (c[:, 2] < 1.5)) if Q < 2 else None
        tail = lambda P: S(P) + 4.25 + .9 * (Z(P) - 1.0); sh.cut(lambda P: np.maximum(tail(P), 1.0 - Z(P)), "stripe", where=rnd); sh.cut(lambda P: np.maximum(S(P) + 5.6, Z(P) - 1.0), "aqua", where=rnd)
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
        b = B(38); q = L.Q; sf = s.sh.surf; shade(b, -6.2, 6.15, 1.28); K = BLK; WH = (CP, (10, 48, 98)); GR = ("SASH", (150, 152, 154))
        for w, dual in ((s.wf, 0), (s.wr, 1)):
            for sg in (1, -1):
                with b.at(sg * (1.255 - s.tw / 2), -w, s.R, ry=90 * sg): wheel(b, s.R, s.tw, .292, 3, ("SASH", (200, 202, 206)), None); b.lathe([(.13, s.tw * .2), (.12, s.tw * .46), (.10, s.tw * .5), (0, s.tw * .5)], 14 if q == 0 else 7, ("SASH", (70, 72, 74)), exact=True, tol=0) if q < 2 else None
        # roof: rear air conditioning pack, front energy pack, hatches
        for a, c, h, w in ((-5.35, -2.5, .26, .98), (-1.3, 3.1, .21, .92)): b.box((-w, -c, 2.98), (w, -a, 3.045 + h), WH, (.07, .05, 0)[q])
        if q == 0:
            for a in (-4.9, -4.0, -3.1):
                with b.at(0, -a, 3.306): b.lathe([(.30, 0), (.30, .012), (.27, .016), (.27, .004), (0, .004)], 16, ("SASH", (60, 62, 64)), exact=True, tol=0)
            b.box((-.4, 1.65, 3.02), (.4, 2.3, 3.09), WH, .02)
        # kerb-side doors: black frames, two glazed leaves each
        for a, c in ((4.62, 5.58), (-2.42, -1.16)):
            s.skin(b, a, c, .36, 2.52, .012 if q < 2 else .004, K, n=(1, 3 if q < 2 else 2)); m = (a + c) / 2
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
            c = sf(-4., 0, 1.8, "s-")[0]
            with b.at(0, -c[0] + .010, 1.86, rz=180):          # advertising panel below the sign
                with b.at(rx=88): b.add([(-.86, -.36, 0), (.86, -.36, 0), (.86, .36, 0), (-.86, .36, 0)], [(0, 1, 2, 3)], ("SIGN", (38, 74, 148))); b.add([(-.86, -.36, .001), (-.1, -.36, .001), (.2, .36, .001), (-.86, .36, .001)], [(0, 1, 2, 3)], ("SIGN", (196, 206, 220)))
                with b.at(-.45, 0, 0, rx=88): b.text("winter", .20, ("SIGN", (30, 44, 90)), bold=True, z=.003)
                with b.at(.48, 0, 0, rx=88): b.text("concerts", .17, ("SIGN", (236, 238, 240)), bold=True, z=.003)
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
            plate(b, .45, 6.146, .50, False, white=True)
        else:                       # far level keeps its lights and sign
            for sg in (1, -1):
                c = sf(4., .89, .78, "s+")[0]; b.box((sg * .89 - .14, -c[0] - .02, .72), (sg * .89 + .14, -c[0] + .05, .84), "HEAD"); c = sf(-4., 1.10, 1.52, "s-")[0]; b.box((sg * 1.10 - .07, -c[0] - .05, 1.34), (sg * 1.10 + .07, -c[0] + .025, 1.70), "TAIL")
            c = sf(4., .8, 2.66, "s+")[0]; b.box((-.8, -c[0] - .07, 2.58), (.8, -c[0] + .1, 2.74), ("SIGN", (120, 76, 18)))
        return b
BUS = dict(SEDAN, paint=(CP, (10, 56, 112)), L2=6.08, W2=1.285, R=.485, arch=.575, wf=3.86, wr=-3.34, tw=.29, belt=5., crease=0., hcrease=0., hbow=0., hcrown=.03, scallop=0., flare=.006, taper_r=0., taper_f=0., tilt=0., pinch=0., kh=.24, kg=.24, kf=.17, kr=.14, fsweep=.20, fpow=2.6, rsweep=.05, rpow=4., wellx=.86, ztc=.5,
    hood=[(6.3, 3.02), (5, 3.05), (0, 3.06), (-5, 3.05), (-6.3, 3.03)], green=[(6.3, -3), (0, -3), (-6.3, -3)], side=[(.25, 1.25), (.42, 1.28), (.8, 1.285), (1.3, 1.284), (2.0, 1.275), (2.6, 1.257), (3.1, 1.235)], front=[(.3, 6.0), (.5, 6.07), (.8, 6.085), (1.15, 6.08), (1.8, 6.045), (2.4, 5.985), (3.05, 5.88)], rear=[(.3, 6.0), (.5, 6.06), (.8, 6.08), (1.5, 6.07), (2.5, 6.02), (3.05, 5.97)], under=[(-6.3, .40), (-5.4, .33), (0, .32), (5.4, .32), (6.3, .34)],
    head=[(.70, .68), (1.12, .70), (1.12, .87), (.72, .86)], novent=False, mull=(2.72, 1.18, -.36, -1.90, -3.42), flush=[("trim", "g0", "g1", "g2", "g3", "g4", "g5"), ("body", "stripe", "aqua")],
    grid=([-6.3, -6.05, -5.85, -5.5, -4.95, -4.3, -3.9, -3.34, -2.78, -1.9, -.36, 1.18, 2.72, 3.3, 3.86, 4.42, 4.95, 5.4, 5.65, 5.85, 6.0, 6.3], [0, .3, .6, .85, 1.08, 1.5], [0, lambda s: .50, lambda s: .72, lambda s: 1.0, lambda s: 1.28, lambda s: 1.9, lambda s: 2.45, .35, .62, .84, 1.0]))
Bus.MATS = dict(Car.MATS, **{f"g{i}": CG for i in range(8)}, drv=CG, stripe=(CP, (226, 146, 24)), aqua=(CP, (66, 146, 164)), rpanel=GLS)
bus = Bus(**BUS)

class Coach(Bus):
    """45-foot motor coach on three axles: high floor over the luggage bays, one dark band of windows, tall raked windscreen"""
    def cuts(s, sh):
        Q = L.Q; X = lambda P: np.abs(P[:, 1]); S = lambda P: P[:, 0]; Z = lambda P: P[:, 2]; sd = lambda c, n: n[:, 1] > .5; fr = lambda c, n: (c[:, 0] > 5.2) & (n[:, 0] > .02); up = lambda c, n: (n[:, 1] > .5) & (c[:, 2] > 1.3)
        box = lambda f, lo, hi, z0, z1: (lambda P: lo - f(P), lambda P: f(P) - hi, lambda P: z0 - Z(P), lambda P: Z(P) - z1)
        rnd = lambda c, n: np.abs(n[:, 2]) < .8; wave = lambda P: S(P) + .6 + 2.3 * (1.92 - Z(P))         # the sweep of darker paint towards the tail
        if Q == 0: sh.refine(.16, where=lambda c, n: rnd(c, n) & (np.abs(c[:, 0] + .6 + 2.3 * (1.92 - c[:, 2])) < .3) & (c[:, 2] < 2.1), it=3)
        sh.cut(lambda P: np.maximum(wave(P), Z(P) - 1.90), "stripe", where=lambda c, n: rnd(c, n) & (c[:, 2] < 2.6) & (c[:, 0] < .8))
        for w in s.axles:
            if Q == 0: sh.refine(.24, where=lambda c, n: (np.abs(np.hypot(c[:, 0] - w, c[:, 2] - s.R) - s.arch) < .16) & (n[:, 1] > .5), it=2)
            sh.cut(lambda P: np.maximum(smax(np.hypot(S(P) - w, Z(P) - s.R) - s.arch, Z(P) - 1.06, .08), s.wellx - X(P)), "hole", labels=("body", "stripe"), where=lambda c, n: (np.abs(c[:, 0] - w) < 1) & (c[:, 2] < 1.3))
        if Q == 0:
            for q, l in (([(-.1, 1.3), (1.2, 1.3), (1.2, 3.1), (-.1, 3.1)], .30), (s.head, .13)): sh.refine(l, where=lambda c, n: fr(c, n) & (np.abs(sdpoly(c[:, 1], c[:, 2], q)) < .12) & (c[:, 1] > .5), it=2)
        sh.rect(box(S, -6.0, 5.10, 1.92, 2.95), "trim", where=up)
        if Q < 2:
            e = (-6.0,) + s.mull[::-1] + (5.10,)
            for i in range(len(e) - 1): sh.rect(box(S, e[i] + .012, e[i + 1] - .012, 1.95, 2.92), f"g{i}", ("trim",), up)
        sh.rect(box(S, 5.24, 5.92, 1.62, 2.62), "drv", where=lambda c, n: up(c, n) & (c[:, 0] > 4.9))
        ws = lambda P, m=0.: smax(sdpoly(X(P), Z(P), [(-.1, 1.34), (1.20, 1.34), (1.15, 3.08), (-.1, 3.08)], .07 - m), 5.9 + m - S(P), .04); sh.cut(ws, "wtrim", where=fr)
        if Q < 2: sh.cut(lambda P: smax(ws(P, .03), Z(P) - 2.80, .05), "wglass", ("wtrim",))
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), s.head, .02), 6.2 - S(P), .02), "head", where=fr)
        sh.cut(lambda P: smax(sdpoly(X(P), Z(P), [(-.1, .86), (.60, .86), (.70, 1.27), (-.1, 1.27)], .03), 6. - S(P), .02), "wtrim", where=fr)
        rr = lambda c, n: (c[:, 0] < -6.2) & (n[:, 0] < -.3)
        if Q < 2: sh.rect((lambda P: X(P) - .86, lambda P: .78 - Z(P), lambda P: Z(P) - 1.52), "vent", labels=("body", "stripe"), where=rr); sh.rect((lambda P: X(P) - .98, lambda P: 2.02 - Z(P), lambda P: Z(P) - 2.86), "rpanel", labels=("body", "stripe"), where=rr)
        sh.cut(lambda P: Z(P) - .46, "sill")
        if Q == 0:
            for a, c in ((-1.95, -.32), (-.26, 1.37), (1.43, 3.06), (3.12, 4.22), (-6.6, -5.05)): sh.rect(box(S, a, c, .56, 1.42), "flap" if a > -3 else "flap2", labels=("body", "stripe"), where=sd)
        return sh
    def parts(s):
        b = B(38); q = L.Q; sf = s.sh.surf; shade(b, -6.95, 6.9, 1.28); K = BLK; WH = (CP, (236, 236, 236)); AL = ("ALU", (206, 208, 212))
        for w in s.axles:
            for sg in (1, -1):
                with b.at(sg * (1.27 - s.tw / 2), -w, s.R, ry=90 * sg): wheel(b, s.R, s.tw, .30, 3, AL, None); b.lathe([(.13, s.tw * .2), (.12, s.tw * .46), (.10, s.tw * .5), (0, s.tw * .5)], 14 if q == 0 else 7, AL, exact=True, tol=0) if q < 2 else None
        for a in (-4.2, .6) if q < 2 else (): b.box((-.42, -a - .42, 3.38), (.42, -a + .42, 3.475), WH, .03 if q == 0 else 0)
        # the entrance, kerb side ahead of the front axle: one leaf, glazed above
        s.skin(b, 5.56, 6.26, .44, 2.72, .010 if q < 2 else .004, K, n=(2, 4 if q < 2 else 2))
        if q < 2: s.skin(b, 5.62, 6.20, .50, 1.36, .014, s.paint, n=(2, 2)); s.skin(b, 5.62, 6.20, 1.44, 2.66, .014, CG, n=(2, 3))
        if q == 0:
            for t, h, z, x in (("CHARTER", .17, 2.925, 0),):
                c = sf(5., 0, z, "s+")[0]
                with b.at(x, -c[0] - .012, z, rx=72): b.text(t, h, AMB, bold=True, z=.004)
        if q < 2:
            for sg in (1, -1):
                for x, z, r in ((.86, .80, .075), (1.05, .81, .062)):
                    c = sf(5., x, z, "s+"); n = s.sh.normal(c)[0]; c = c[0]; o = b.T; b.T = Matrix.Translation((sg * c[1], -c[0], c[2])) @ Vector((sg * n[1], -n[0], n[2])).to_track_quat("Z", "X").to_matrix().to_4x4(); b.lathe([(r * 1.14, .002), (r * 1.1, .016), (r, .014)], 14, "CHROME", tol=0) if q == 0 else None; b.lathe([(r, .012), (r * .6, .021), (0, .024)], 14 if q == 0 else 8, "HEAD", tol=0); b.T = o
                for z, m in ((1.02, "TAIL"), (1.24, "TAIL"), (1.46, ("SIGN", (190, 92, 20))), (.80, ("SASH", (220, 220, 220)))):
                    c = sf(-5., 1.10, z, "s-")[0]
                    with b.at(sg * 1.10, -c[0] - .006, z, rx=-90): b.lathe([(.088, 0), (.088, .014), (.078, .02), (0, .026)], 16 if q == 0 else 8, m, exact=True, tol=0)
                # mirrors hang from arms at the roof, ahead of the screen
                b.tube([(sg * 1.02, -6.22, 3.10), (sg * 1.22, -6.62, 3.10), (sg * 1.40, -6.80, 2.94), (sg * 1.42, -6.82, 2.70)], .030, 6 if q == 0 else 4, K); b.cbox((sg * 1.42, -6.80, 2.38), (.22, .15, .62), K, .05 if q == 0 else 0); b.box((sg * 1.42 - .09, -6.724, 2.12), (sg * 1.42 + .09, -6.720, 2.62), CG)
            for x in (-.85, -.2, 0, .2, .85):
                c = sf(-5., abs(x), 3.10, "s-")[0]; b.box((x - .05, -c[0] - .02, 3.085), (x + .05, -c[0] + .02, 3.115), "TAIL"); c = sf(5., abs(x), 3.20, "s+")[0]; b.box((x - .05, -c[0] - .014, 3.185), (x + .05, -c[0] + .04, 3.215), ("SIGN", (230, 140, 30)))
            for z in lin(.82, 1.48, 10 if q == 0 else 3): c = sf(-5., 0, z, "s-")[0]; b.box((-.83, -c[0] - .03, z), (.83, -c[0] - .002, z + .014), K)
            p = [sf(5., 0, z, "s+")[0] for z in (1.30, 1.7, 2.1, 2.5, 2.80)]; b.tube([(0, -c[0] - .001, c[2]) for c in p], 0, 4, K, flat=(.03, .008), tol=0)
            if q == 0:
                for x0, x1 in ((.12, 1.0), (-1.0, -.12)): p = [sf(5., abs(x), z, "s+")[0] for x, z in zip(np.linspace(x0, x1, 4), (1.40, 1.415, 1.44, 1.48))]; b.tube([(x, -c[0] - .024, c[2]) for x, c in zip(np.linspace(x0, x1, 4), p)], .009, 4, K, tol=0)
                c = sf(5., 0, 1.10, "s+")[0]; b.box((-.62, -c[0] - .012, .99), (.62, -c[0] + .02, 1.005), "CHROME"); b.box((-.66, -c[0] - .012, 1.20), (.66, -c[0] + .02, 1.212), "CHROME")
                for sg in (1, -1): s.skin(b, -6.0, 5.10, 1.885, 1.91, .006, "CHROME", sg, (6, 1))
            b.box((-1.1, 6.80, .44), (1.1, 6.92, .64), K, .025); plate(b, 0, 6.926, .54, False, white=True); c = sf(5., 0, .60, "s+")[0]; plate(b, 0, -c[0] - .012, .60, True, white=True)
        else:
            for sg in (1, -1):
                c = sf(5., .95, .80, "s+")[0]; b.box((sg * .95 - .15, -c[0] - .02, .74), (sg * .95 + .15, -c[0] + .05, .87), "HEAD"); c = sf(-5., 1.10, 1.2, "s-")[0]; b.box((sg * 1.10 - .08, -c[0] - .05, .95), (sg * 1.10 + .08, -c[0] + .025, 1.35), "TAIL"); b.box((sg * 1.42 - .1, -6.88, 2.1), (sg * 1.42 + .1, -6.72, 2.95), K)
        return b
COACH = dict(BUS, paint=(CP, (255, 255, 255)), L2=6.86, W2=1.30, R=.52, arch=.60, wf=4.95, wr=-3.05, axles=(4.95, -3.05, -4.32), tw=.30, fsweep=.16, kh=.20, kf=.14, wellx=.88, mull=(3.25, 1.40, -.45, -2.30, -4.15),
    hood=[(7.1, 3.34), (6.2, 3.41), (5, 3.44), (0, 3.45), (-6, 3.43), (-7.1, 3.40)], green=[(7.1, -3), (0, -3), (-7.1, -3)], side=[(.3, 1.255), (.46, 1.29), (.8, 1.297), (1.5, 1.297), (2.2, 1.285), (2.9, 1.25), (3.45, 1.195)], front=[(.3, 6.70), (.5, 6.80), (.8, 6.86), (1.15, 6.86), (1.5, 6.80), (2.0, 6.69), (2.6, 6.51), (3.1, 6.31), (3.45, 6.13)], rear=[(.3, 6.74), (.5, 6.82), (.8, 6.86), (1.5, 6.85), (2.5, 6.78), (3.4, 6.66)], under=[(-7.1, .43), (-6.2, .35), (0, .33), (5.9, .33), (7.1, .39)],
    head=[(.74, .69), (1.17, .71), (1.17, .92), (.76, .91)], flush=[("trim", "g0", "g1", "g2", "g3", "g4", "g5"), ("body", "stripe")],
    grid=([-7.05, -6.8, -6.55, -6.2, -5.6, -4.92, -4.32, -3.68, -3.05, -2.45, -1.6, -.45, .6, 1.4, 2.4, 3.25, 4.33, 4.95, 5.57, 5.95, 6.2, 6.42, 6.6, 6.76, 7.05], [0, .3, .6, .85, 1.08, 1.5], [0, lambda s: .50, lambda s: .74, lambda s: 1.06, lambda s: 1.45, lambda s: 2.05, lambda s: 2.75, .35, .62, .84, 1.0]))
Coach.MATS = dict(Bus.MATS, stripe=(CP, (96, 100, 108)), flap2=(CP, (96, 100, 108)), rpanel=(CP, (60, 62, 66)))
coach45 = Coach(**COACH)

def shuttle_extra(s, b):
    van_extra(s, b)
    if L.Q < 2:
        for sg in (1, -1):
            c = s.sh.surf(*[g.ravel() for g in np.meshgrid(np.linspace(-.65, .27, 12), np.linspace(.88, 1.04, 7))][:1], 0, np.repeat(np.linspace(.88, 1.04, 7), 12), "x")[:, 1].max()
            with b.at(sg * (c - .001), .19, .96, rx=90, rz=90 * sg): b.text("SHUTTLE", .17, ("SIGN", (24, 38, 78)), z=.004, bold=True)
shuttle = Van(**dict(VAN, extra=shuttle_extra, sheets=((.62, 1.26, .60, .98, .007),), backs=(), L2=3.01, wr=-1.70, band=True, rear=[(z, q + .27) for z, q in VAN["rear"]], under=[(-3.05, .36)] + VAN["under"][1:], bootf=-2.5, tails=2.83, reg="48127 PB", rimc=("SASH", (196, 198, 202)), mirm=None, green=VAN["green"][:-1] + [(-3.05, 2.47)], hood=VAN["hood"][:-1] + [(-3.1, 1.3)], tail=[(.885, .92), (1.05, .92), (1.05, 1.60), (.885, 1.60)],
    grid=([-3.12, -2.9, -2.7, -2.42] + VAN["grid"][0][4:], *VAN["grid"][1:])))
CV = [dict(d=(-.75, -1, .28), lens=60, r=2.6, res=(800, 480), sky=1), dict(d=(.8, 1, .3), lens=60, r=2.6, res=(800, 480), sky=1), dict(d=(1, 0, .04), lens=90, r=2.45, res=(800, 480), sky=1), dict(d=(-.2, -1, .12), lens=70, r=1.75, res=(800, 480), sky=1)]
CD = dict(dist=(23, 70, 500), ao=1.2, views=CV); VV = [dict(v, r=v["r"] * 1.22) for v in CV]
BV = [dict(CV[0], d=(-1, -.95, .22), r=6), dict(CV[1], d=(.6, 1, .16), r=3.4, look=(0, 5, 1.5)), dict(CV[2], d=(-1, 0, .03), r=6), dict(CV[3], r=2.6, look=(0, -6, 1.6))]
OPEN = lambda P, N: np.where(N[:, 1] > .7, .74, np.where(np.abs(N[:, 2]) < .6, .45, 0.))
T = dict(car_sedan=dict(fn=sedan, **CD), car_suv=dict(fn=suv, **CD), car_taxi=dict(fn=taxi, **CD), car_suvl=dict(fn=suvl, **CD), car_hatch=dict(fn=hatch, **CD), car_sedan_b=dict(fn=sedanb, **CD), car_suv_b=dict(fn=suvb, **CD), car_minivan=dict(fn=minivan, **CD), car_pickup=dict(fn=pickup, **CD), van_delivery=dict(CD, fn=van, views=VV, least=OPEN), van_shuttle=dict(CD, fn=shuttle, views=VV, least=OPEN), van_cargo=dict(CD, fn=vanl, views=VV, least=OPEN), bus_coach=dict(CD, fn=coach45, dist=(35, 110, 700), views=[dict(v, look=(0, v['look'][1] * 1.12, 1.7)) if 'look' in v else dict(v, r=6.8) for v in BV]), bus_mta=dict(CD, fn=bus, dist=(35, 110, 700), views=BV))
def tables(root):
    """what the shaders must know of each kind of vehicle, from the recipes above; vans, trucks and the bus are given by hand"""
    import street_auto as A; SEDAN, SUV, HATCH, TAXI, SUVL, SEDANB, SUVB, MINIVAN, PICKUP = A.SEDAN, A.SUV, A.HATCH, A.TAXI, A.SUVL, A.SEDANB, A.SUVB, A.MINIVAN, A.PICKUP
    KIND = [None, SEDAN, SUV, HATCH, TAXI, VAN, dict(VAN, L2=3.01, wr=-1.70), BUS, SUVL, dict(VAN, wr=-2.02), None, dict(VAN, wr=-2.02), SEDANB, SUVB, MINIVAN, PICKUP, None, VANL, COACH, None, None]; at = lambda c, x: float(np.interp(x, *zip(*sorted(c))))
    hand = dict(A={1: (0.76, 0.3, 1.365, 1.03), 2: (.75, .35, 1.58, 1.168), 3: (.735, .3, 1.38, .985), 5: (.88, .62, 2.05, 1.24), 6: (.9, .7, 2.4, 1.26), 7: (1.17, .42, 2.44, 1.33), 9: (.88, .62, 2.05, 1.24), 10: (1.06, .8, 2.62, 1.46), 11: (.88, .62, 2.05, 1.24), 16: (1.06, 1.0, 2.58, 1.54), 17: (.88, .55, 1.92, 1.25), 18: (1.18, 1.35, 3.05, 1.92), 19: (1.17, .84, 2.98, 1.46)}, B={1: (-0.63, 1.42, 0.36, 0.9), 2: (-.61, 1.95, .365, .88), 3: (-.60, 1.70, .335, .9), 5: (-1.45, -.55, -.92, 9.), 6: (-1.45, 2.85, -.92, .88), 7: (-5.2, 5.75, -3.3, .78), 9: (-1.45, -.55, -.92, 9.), 10: (-2.12, -1.3, -1.55, 9.), 11: (-1.45, -.55, -.92, 9.), 16: (-3.45, -2.2, -2.75, 9.), 17: (-1.62, -.70, -1.10, 9.), 18: (-5.7, 6.4, -4.4, .84), 19: (-3.0, 4.92, -1.95, .70)},
        Y={1: (-2.245, -2.114), 2: (-2.100, -2.001), 3: (-1.953, -1.881)},      # kinds 1 to 3 are modelled through and through (car_near.py, car_export.py): their numbers are measured on those models, they have no lamps drawn by the shader
        C={1: (2., 1.0, 9., 1.), 2: (2., 1.19, 9., 1.), 3: (2., 1.02, 9., 1.), 5: (1., 1.62, 9., 1.), 6: (5., 1.66, -.55, .28), 7: (9., 1.62, -5.3, .55), 9: (1., 1.62, 9., 1.), 10: (1., 1.85, 9., 1.), 11: (1., 1.62, 9., 1.), 16: (1., 1.95, 9., 1.), 17: (1., 1.56, 9., 1.), 18: (13., 2.42, -5.2, .22), 19: (10., 1.75, 9., 1.)}, D={1: (-1.3885, 1.4185, 0.6, 0.3225), 2: (-1.365, 1.355, .66, .362), 3: (-1.31, 1.34, .6, .3225), 18: (-4.95, 3.685, .8, .52), 19: (-3.98, 2.35, .85, .48), 20: (-.56, .54, .6, .30), 10: (-2.05, 1.85, .78, .39), 16: (-2.75, 1.9, .95, .52)}, E={1: (0.655, 0.624, 0.775, 0.656), 2: (.505, .942, .603, .953), 3: (.485, .700, .569, .714), 7: (.8, .775, .985, .785), 5: (.795, .885, .935, .975), 6: (.795, .885, .935, .975), 9: (.795, .885, .935, .975), 11: (.795, .885, .935, .975), 10: (.815, .955, .125, .125), 16: (.94, .99, .13, .14), 17: (.797, .90, .178, .14), 18: (.86, .80, 1.05, .81), 19: (.96, .94, .96, .94)}, R={1: (0.023, 0.315), 2: (.022, .45), 3: (.0145, .38), 7: (.06, .43), 5: (.078, .43), 6: (.078, .43), 9: (.078, .43), 11: (.078, .43), 10: (.1, .43), 16: (.09, .43), 17: (.045, .43), 18: (.065, .43), 19: (.10, .43)}, F={1: (-2.417, 2.443, 0.905), 2: (-2.330, 2.335, .915), 3: (-2.192, 2.169, .880), 7: (-6.15, 6.1, 1.27), 9: (-2.65, 3.65, 1.05), 10: (-3.2, 3.25, 1.08), 11: (-2.65, 3.75, 1.05), 16: (-4.2, 4.3, 1.2), 18: (-6.9, 6.85, 1.28), 19: (-4.95, 5.0, 1.19)},
        N={1: (0.568, 0.7755, 0., 0.), 2: (.598, .863, 0., 0.), 3: (.435, .7622, 0., 0.), 4: (0., 3.), 5: (0., 2.), 6: (0., 2.), 7: (9., .5, .45, 2.), 8: (0., 1.), 9: (.53, .49, -.45, 2.), 10: (.52, .51, .5, 2.), 11: (.53, .49, -.45, 2.), 16: (.62, .8, .6, 2.), 17: (0., 2.), 18: (.60, .54, 0., 2.), 19: (.60, .60, .52, 2.)}, X={1: 0.789, 2: .800, 3: .770, 7: 1.04, 10: .95, 16: 1.0, 18: 1.05, 19: 1.02, 20: .0001})
    T = {k: [] for k in "ABCDERFNXY"}
    def depth(k, x, z): return -(float(curve(k["front"], .025)(np.array([z]))[0]) - (float(A.Auto.plan(type("P", (), k), np.array([x]), k["fsweep"])[0][0]) if "FACE" in k else k["fsweep"] * (x / k["W2"]) ** k["fpow"])) + .012
    for i, k in enumerate(KIND):
        g = lambda t, f: hand.get(t, {}).get(i) or ((1.,) * dict(A=4, B=4, C=4, D=4, E=4, R=2, F=3, N=4).get(t, 1) if k is None else f()); tall = k and k["hatch"]; big = k is not None and k["L2"] > 2.6; top = max(z for _, z in k["green"]) if k else 0
        T["A"].append(g("A", lambda: (k["W2"] - .185, .48 if big else .45 if top > 1.6 else .3, top - .105, at(k["beltline"], 0.))))
        T["B"].append(g("B", lambda: (-(k["cowl"] - .47), min(-k["bootf"], 2.5) + .06 if tall else 1.0 if k is PICKUP else 1.62, .06 - (k["cowl"] - 1.05) * .75, .94)))
        T["C"].append(g("C", lambda: (3. if big and k is not PICKUP else 2., top - .40, *((.24, .17) if tall and k is not HATCH else (9., 1.)))))
        T["D"].append(g("D", lambda: (-k["wf"], -k["wr"], .60 if top < 1.6 else .72 if not big else .8, k["R"])))
        T["E"].append(g("E", lambda: (*k["eyes"][0], *k["eyes"][1]))); T["R"].append(g("R", lambda: (k["eyer"], .43 if i in (5, 6, 9, 11) else k["heads"] - k["wf"] + .055)))
        T["Y"].append(hand["Y"][i] if i in hand["Y"] else (-2., -2.) if k is None or k is BUS or k is COACH or "front" not in k else (depth(k, *k["eyes"][0]) + k.get("eyeback", 0.), depth(k, *k["eyes"][1]) + k.get("eyeback", 0.)))      # eyeback: how much deeper they sit where the cover sweeps far back
        T["F"].append(g("F", lambda: (-k["L2"] + .03, k["L2"] - .04, k["W2"] - .015))); n = hand["N"].get(i, (0., 0.)); T["N"].append(n if len(n) == 4 else (1.,) * 4 if k is None else (k["pfz"], k["prz"], *n)); x = hand["X"].get(i) or (k["track"] / 2 if k else .8); T["X"].append((x,))
    f = lambda v, d=3: ("%.*f" % (d, v)).rstrip("0"); arr = lambda t, n, name: "const %s %s[%d] = %s[%d](%s);\n" % (t, name, len(KIND), t, len(KIND), ", ".join(("%s(%s)" % (t, ", ".join(f(q, d) for q in v)) if n > 1 else f(v[0], d)) for d, v in ((4 if i in (1, 2, 3) else 3, v) for i, v in enumerate(T[name[-1]]))))
    # lamps of trucks by hand: the square ones of the walk-in van and of the refuse truck; the tails of all of them carry round lamps that need no outline
    HAND = dict(head={10: [(.70, .84), (.905, .84), (.93, .865), (.93, 1.07), (.725, 1.07), (.70, 1.045)], 16: [(.82, .86), (1.04, .875), (1.06, .90), (1.06, 1.12), (.845, 1.12), (.82, 1.095)]}, tail={9: None, 11: None})
    pol = lambda n: ", ".join("vec2(%s, %s)" % (f(x), f(y)) for k in KIND for x, y in ((lambda q: q + [q[-1]] * (6 - len(q)))([(max(x, 0.), y) for x, y in k[n]]) if k is not None and k is not KIND[1] and k is not KIND[2] and k is not KIND[3] and n in k and k is not BUS and k is not COACH else [(-9., 0.)] * 6))
    def pol(n, plain=pol):
        t = plain(n).replace("), ", ")|").split("|")
        for i, q in HAND[n].items(): t[6 * i:6 * i + 6] = ["vec2(%s, %s)" % (f(x), f(y)) for x, y in q or [(-9., 0.)] * 6]
        return ", ".join(t)
    for k in KIND: assert k is None or k is BUS or k is COACH or max(len(k["head"]), len(k["tail"])) < 7
    open(root + "/shaders/axles.glsl", "w").write("// written by tools/blender/street_cars.py from the recipes. Of each kind of vehicle (car.glsl): front and rear axle, height the spray reaches, wheel radius; half the distance between the front wheels; places of the plates as in car_kinds.glsl\n" + arr("vec4", 4, "CD") + arr("float", 1, "CX") + arr("vec4", 4, "PN"))
    open(root + "/shaders/car_kinds.glsl", "w").write("""// written by tools/blender/street_cars.py from the recipes. Kinds: 1 sedan, 2 suv, 3 hatch, 4 yellow or green cab, 5 cargo van, 6 minibus, 7 city bus, 8 full-size suv, 9 box truck, 10 step van with a kitchen, 11 kitchen on a van's cab, 12 older sedan, 13 older suv, 14 minivan, 15 pickup, 16 refuse truck, 17 low cargo van, 18 motor coach, 19 school bus, 20 delivery bicycle that is ridden
// CA: half width of the cabin, floor, headliner, belt line; CB: back edge of the dashboard, rear wall, first seat back, distance between rows; CC: rows, top of the seat backs, y behind which the glass is tinted, what it lets through
// CE: place of the two projectors in each headlamp; CR: their radius, and how far behind the axle... ahead of the axle the side marker ends; CF: outline on the ground: front, rear, half width
// CN: height of the front and of the rear plate, sideways place of the rear one; 0 private, 1 for hire, 2 commercial, 3 yellow cab
""".replace("behind the axle... ", "") + "// CH, CT: outlines of head and tail lamp seen from the front and from behind, six corners each; x < -8: none given\n" + "".join("const vec2 %s[%d] = vec2[%d](%s);\n" % (q, 6 * len(KIND), 6 * len(KIND), pol(n)) for q, n in (("CH", "head"), ("CT", "tail"))) + "".join(arr(t, n, q) for t, n, q in (("vec4", 4, "CA"), ("vec4", 4, "CB"), ("vec4", 4, "CC"), ("vec4", 4, "CE"), ("vec2", 2, "CR"), ("vec2", 2, "CY"), ("vec3", 3, "CF"), ("vec4", 4, "CN"))))
if __name__ == "__main__":
    if os.environ.get("STREET_PAINT"): L.SHOW["CARPAINT"] = tuple((int(v) / 255) ** 2.2 for v in os.environ["STREET_PAINT"].split(","))
    tables(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import street_auto; run({n: v for n, v in dict(T, **street_auto.T).items() if n not in ("car_sedan", "car_hatch", "car_suv")})      # the passenger cars themselves are in street_auto.py, the sedan, the hatchback and the SUV come from car_export.py
