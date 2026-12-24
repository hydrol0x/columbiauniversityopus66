"""A yellow school bus with its engine before the cab.  blender -b --python tools/blender/street_school.py -- OUTDIR [names]      model front is -y; the door is at -x"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street_trucks import *
Y = (CP, (255, 255, 255)); K = BKS; RED = ("SIGN", (170, 22, 18)); RFL = ("SIGN", (238, 186, 24))
W, YC, YB, WF, WR, R, Z0, ZB = 1.20, -3.42, 4.96, 3.98, -2.35, .48, .56, 1.46      # half width, cowl, rear wall, axles, wheel, skirt, sill of the windows
def loft(b, sec, m, close=(1, 1)):
    """sec: list of (y, [(x, z) ..]) with equal counts, x from right to left over the top"""
    n = len(sec[0][1]); b.add([(x, y, z) for y, p in sec for x, z in p], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)[::-1] for i in range(len(sec) - 1) for j in range(n - 1)], m)
def bus():
    b = B(38); q = L.Q; shade(b, -4.95, 5.0, 1.2); n = (10, 5, 3)[q]
    for w, dual in ((WF, 0), (WR, 1)):
        for sg in (1, -1):
            with b.at(sg * (1.02 if not dual else 1.04), -w, R, ry=90 * sg): wheel(b, R, .27, .285, 3, ("SASH", (70, 70, 72)) if dual else ("SASH", (206, 206, 204))); b.lathe([(.12, .05), (.11, .13), (0, .14)], (14, 7, 5)[q], ("SASH", (110, 112, 114)), exact=True, tol=0) if q < 2 else None
            if dual:
                with b.at(sg * .73, -w, R, ry=90 * sg): b.lathe([(R * .7, -.13), (R, -.11), (R, .11), (R * .7, .13)], (20, 10, 6)[q], RB, exact=True, tol=0)
    for x in (-.42, .42): b.box((x - .05, -4.7, .52), (x + .05, 4.8, .72), "DARK")
    b.box((-W + .04, YC, .74), (W - .04, YB - .02, .78), "DARK", skip="")
    # flanks with the rear arch, then the roof
    ar = .60; hz = 2.50; roof = [(W, hz), (1.17, 2.68), (1.09, 2.83), (.92, 2.95), (.55, 3.02), (0, 3.04)] if q < 2 else [(W, hz), (1.05, 2.87), (0, 3.04)]; roof = roof + [(-x, z) for x, z in roof[-2::-1]]
    for sg in (1, -1):
        ac = [(sg * (-WR + ar * cos(t)), max(Z0, R + ar * sin(t))) for t in [pi * k / n for k in range(n + 1)]]; pts = [(sg * YC, Z0), (sg * YC, hz), (sg * YB, hz), (sg * YB, Z0)] + ac
        with side(b, sg * W): b.face(pts if sg < 0 else pts[::-1], Y, 0) if False else b.face(pts[::-1] if sg > 0 else pts, Y, 0)
        a = [(sg * k, -WR + ar * cos(t), max(Z0, R + ar * sin(t))) for t in [pi * k2 / n for k2 in range(n + 1)] for k in (W, W - .5)]; b.add(a, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg > 0 else (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)) for i in range(n)], "DARK")
    c = 2 if q < 2 else 1; back = [(x * .985, z - .035 if z > hz else z) for x, z in roof]      # the top is white against the sun (film of September, from the bridge)
    for i, j, m in ((0, c + 1, Y), (c, len(roof) - c, WHT), (len(roof) - 1 - c, len(roof), Y)): loft(b, [(YC, roof[i:j]), (YB - .10, roof[i:j]), (YB, back[i:j])], m)
    for y, sg in ((YC, -1), (YB, 1)):      # front above the bonnet, and the rear wall
        r = roof if sg < 0 else [(x * .985, z - .035 if z > hz else z) for x, z in roof]; p = [(W, Z0)] + r + [(-W, Z0)]; b.add([(x, y, z) for x, z in p], [tuple(range(len(p)))[::1 if sg > 0 else -1]], Y)
    # windows: two sashes each, in black frames
    N = 11; y0, y1 = -2.42, 4.72; st = (y1 - y0) / N
    for sg in (1, -1):
        with side(b, sg * W):
            for i in range(N):
                u0, u1 = sorted((sg * (y0 + st * i + .035), sg * (y0 + st * (i + 1) - .035)))
                if q == 2:
                    if i % 2 == 0: u0, u1 = sorted((sg * (y0 + st * i + .05), sg * (min(y1, y0 + st * (i + 2)) - .05))); q4(b, u0, ZB + .04, u1, 2.24, CG, .006)
                    continue
                q4(b, u0, ZB, u1, 2.28, K, .003); m = 1.90; q4(b, u0 + .025, ZB + .03, u1 - .025, m - .012, CG, .005); q4(b, u0 + .025, m + .012, u1 - .025, 2.25, CG, .006); b.box((u0 + .015, m - .012, 0), (u1 - .015, m + .012, .012), ("ALU", (180, 182, 184))) if q == 0 else None
            u0, u1 = sorted((sg * (YC + .10), sg * (y0 - .06)))      # driver's window; the folding door across from it
            if sg > 0: q4(b, u0, 1.36, u1, 2.28, K, .003); q4(b, u0 + .03, 1.40, u1 - .03, 2.24, CG, .006)
            else:
                b.box((u0, .60, 0), (u1, 2.34, .012), K); m = (u0 + u1) / 2
                for c, d in ((u0 + .04, m - .025), (m + .025, u1 - .04)): q4(b, c, .72, d, 1.34, CG, .016); q4(b, c, 1.42, d, 2.28, CG, .016)
            if q < 2:
                for z, h in ((.66, .035), (1.02, .05), (1.34, .05)):      # rub rails, pressed out and painted black
                    for c, d in ((y0 - .02, -WR - ar - .02), (-WR + ar + .02, YB - .03)) if z < 1.09 else ((y0 - .02, YB - .03),): e, f = sorted((sg * c, sg * d)); b.box((e, z - h, -.005), (f, z + h, .022), K, .008 if q == 0 else 0)
                q4(b, *((lambda e: (e[0], 2.36, e[1], 2.375))(sorted((sg * y0, sg * YB)))), K, .003)
            if q == 0:
                for y in lin(y0 + .3, YB - .4, 6): e = sg * y; q4(b, e - .035, 1.155, e + .035, 1.205, RFL, .003)
    # bonnet: narrower and lower than the body, rounded, with the wings over the front wheels
    hs = lambda w, z, r: [(w, .92), (w, z - r), (w - r * .3, z - r * .3), (w - r, z), (0, z + .03), (-w + r, z), (-w + r * .3, z - r * .3), (-w, z - r), (-w, .92)]
    sec = [(YC, hs(.98, 1.42, .14)), (-4.2, hs(.90, 1.38, .14)), (-4.72, hs(.80, 1.30, .14)), (-4.90, hs(.74, 1.20, .12))]; loft(b, sec, Y)
    p = sec[-1][1]; b.add([(x, -4.90, z) for x, z in p], [tuple(range(len(p)))[::-1]], Y)
    for sg in (1, -1):
        a = [(-WF + .62 * cos(t), R + .58 * sin(t)) for t in [pi * k / n for k in range(n + 1)]]; a = [(y, max(z, .60)) for y, z in a]; o = [(y + (y + WF) * .16, z + .085 * max(0, sin(pi * k / n)) + .02) for k, (y, z) in enumerate(a)]; m = n + 1
        xs = (W - .02, .78); v = [(sg * x, y, z) for x in xs for y, z in o] + [(sg * xs[0], y, z) for y, z in a] + [(sg * xs[1], y, z) for y, z in a]; F = [(i, i + 1, m + i + 1, m + i) for i in range(n)] + [(2 * m + i, 2 * m + i + 1, i + 1, i) for i in range(n)]; b.add(v, F if sg < 0 else [f[::-1] for f in F], Y); G = [(3 * m + i, 3 * m + i + 1, 2 * m + i + 1, 2 * m + i) for i in range(n)]; b.add(v, G if sg < 0 else [f[::-1] for f in G], "DARK")
        b.box((sg * .96 - .20, -4.80, .74), (sg * .96 + .20, -4.62, 1.10), Y, .05 if q == 0 else 0)      # lamp housing on the wing
        with b.at(sg * .96, -4.80, .94, rx=90): b.lathe([(.125, 0), (.12, .02), (.105, .022)], (18, 10, 6)[q], "CHROME", tol=0); b.lathe([(.105, .018), (.07, .032), (0, .038)], (18, 10, 6)[q], "HEAD", tol=0)
        if q < 2: b.box((sg * .96 - .10, -4.812, .765), (sg * .96 + .10, -4.79, .805), AMBR)
    with b.at(0, -4.90, 0, rx=90):
        b.box((-.56, .80, -.01), (.56, 1.17, .02), K, .02 if q == 0 else 0); [b.box((-.52, .84 + .052 * i, .015), (.52, .860 + .052 * i, .032), GRY) for i in range(6 if q == 0 else 0)]
    b.box((-W + .02, -5.08, .46), (W - .02, -4.93, .74), K, .03 if q == 0 else 0); b.box((-W + .02, 4.97, .46), (W - .02, 5.10, .72), K, .02 if q == 0 else 0)
    # windscreen in two panes, the cap over it with its eight lamps
    with b.at(0, YC, 0, rx=90):
        q4(b, -1.08, 1.44, 1.08, 2.36, K, .004)
        for c, d in ((-1.04, -.018), (.018, 1.04)): q4(b, c, 1.49, d, 2.32, CG, .010)
        if q == 0: [b.tube([(x, 1.47, .02), (x + .42, 1.95, .022)], .010, 4, K, tol=0) for x in (-.86, .22)]
    def cap(y, sg):
        with b.at(0, y, 0, rx=90, rz=0 if sg < 0 else 180):
            if q == 2: q4(b, -.55, 2.60, .55, 2.80, K, .006); return
            for x, m in ((-.94, RED), (-.70, AMBR), (.70, AMBR), (.94, RED)):
                with b.at(x, 2.66, .004): b.lathe([(.125, 0), (.125, .004), (0, .004)], 14, K, exact=True, tol=0); b.lathe([(.088, .004), (.088, .03), (0, .042)], (16, 8)[q], m, exact=True, tol=0)
            with b.at(0, 2.66, .004): b.text("SCHOOL BUS", .19, K, bold=True, z=.004) if q == 0 else q4(b, -.55, 2.60, .55, 2.72, K, .004)
    cap(YC, -1); cap(YB, 1)
    with b.at(0, YB, 0, rx=90, rz=180):      # emergency door between two panes, lamps below
        for c, d in ((-1.06, -.46), (.46, 1.06)): q4(b, c, 1.50, d, 2.30, K, .003); q4(b, c + .03, 1.53, d - .03, 2.27, CG, .006)
        q4(b, -.38, 1.52, .38, 2.34, K, .010); q4(b, -.34, 1.56, .34, 2.30, CG, .013)
        if q < 2: [q4(b, x - .005, .80, x + .005, 2.40, K, .004) for x in (-.42, .42)]; q4(b, -.42, 2.395, .42, 2.405, K, .004); q4(b, -.34, .92, .34, 1.36, K, .004); q4(b, -.31, .95, .31, 1.33, CG, .007); b.box((.30, 1.42, .004), (.38, 1.46, .04), K); [b.box((c, z - .03, -.004), (d, z + .03, .018), K) for z in (1.02, 1.42) for c, d in ((-W + .02, -.44), (.44, W - .02))]
        for x in (-1, 1): b.lathe if False else None; b.box((x * .92 - .11, 1.12, 0), (x * .92 + .11, 1.34, .02), "TAIL", .01 if q == 0 else 0); b.box((x * .66 - .07, 1.15, 0), (x * .66 + .07, 1.30, .02), AMBR if q < 2 else "TAIL")
    if q < 2:
        with side(b, W):      # the arm with its stop sign folded against the flank, on the driver's side
            with b.at(-2.72, 1.14, .045): o = [(.23 * cos(pi / 8 + pi / 4 * i), .23 * sin(pi / 8 + pi / 4 * i)) for i in range(8)]; b.face(o, ("SIGN", (236, 236, 232)), 0); b.face([(x * .92, y * .92) for x, y in o], ("SIGN", (176, 24, 22)), .002); b.text("STOP", .15, ("SIGN", (240, 240, 236)), bold=True, z=.004) if q == 0 else None
            b.box((-2.76, 1.02, 0), (-2.68, 1.26, .042), K)
        for sg in (1, -1):      # flat mirrors by the windscreen, round ones on the wings
            b.tube([(sg * W, YC + .05, 2.25), (sg * (W + .20), YC - .22, 2.2), (sg * (W + .20), YC - .22, 1.55), (sg * W, YC + .02, 1.45)], .014, 5, K, tol=0); b.box((sg * (W + .20) - .09, YC - .25, 1.62), (sg * (W + .20) + .09, YC - .18, 2.10), K, .02); b.box((sg * (W + .20) - .075, YC - .178, 1.65), (sg * (W + .20) + .075, YC - .176, 2.07), CG)
            b.tube([(sg * .80, -4.55, 1.22), (sg * 1.02, -4.82, 1.42), (sg * 1.06, -4.86, 1.56)], .011, 5, K, tol=0)
            with b.at(sg * 1.06, -4.84, 1.66, rx=-90, sc=(.8, 1.15, 1)): b.lathe([(.11, 0), (.10, -.05), (.05, -.08), (0, -.088)][::-1], 12, K, exact=True, tol=0); b.lathe([(.105, .001), (0, .001)], 12, CG, exact=True, tol=0)
        for y in (-.6, 2.4): b.box((-.32, y - .32, 3.02), (.32, y + .32, 3.085), WHT, .02 if q == 0 else 0)
    plate(b, 0, -5.086, .60, True, "", white=True); plate(b, .52, 5.106, .60, False, "", white=True)
    return b
T = dict(bus_school=dict(CD, fn=bus, dist=(35, 110, 700), views=[dict(d=(-.8, -1, .3), lens=60, r=6.4, res=(960, 540), look=(0, 0, 1.4)), dict(d=(1, -.5, .22), lens=60, r=6.4, res=(960, 540), look=(0, 0, 1.4)), dict(d=(.7, 1, .3), lens=60, r=6.4, res=(960, 540), look=(0, 0, 1.4))]))
if __name__ == "__main__":
    if os.environ.get("STREET_PAINT"): L.SHOW["CARPAINT"] = tuple((int(v) / 255) ** 2.2 for v in os.environ["STREET_PAINT"].split(","))
    C.tables(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); run(T)
