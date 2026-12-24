"""Trucks built on the van's cab, and kitchens on wheels.  blender -b --python tools/blender/street_trucks.py -- OUTDIR [names]      model front is -y; the kerb is at -x"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_cars as C
from street_cars import *
from street_lib import run
ST = ("ALU", (190, 192, 196)); GRY = ("SASH", (128, 130, 132)); BKS = ("SASH", (28, 28, 30)); WHT = ("SIGN", (240, 240, 236)); AMBR = ("SIGN", (226, 128, 24))
def q4(b, x0, y0, x1, y1, m, h): b.add([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], m)
def side(b, x, y=0.):
    """drawing plane on a flank: u runs toward the viewer's right, v up"""
    return b.at(x, y, 0, rx=90, rz=90 if x > 0 else -90)
def coach(b, W, y0, y1, z0, z1, m, r=.10, trim=ST):
    """box body with rounded roof edges and corner posts"""
    q = L.Q; b.box((-W, y0, z0), (W, y1, z1), m, r if q == 0 else 0)
    if q < 2:
        for x in (-W, W):
            for y in (y0, y1): b.box((x - .035 if x > 0 else x - .006, y - .006 if y < 0 else y - .05, z0 + r), (x + .006 if x > 0 else x + .035, y + .05 if y < 0 else y + .006, z1 - r), trim)
            b.box((x - .012, y0 + r, z0 - .02), (x + .012, y1 - r, z0 + .07), trim)
def markers(b, W, y0, y1, z):
    for x in (-W + .12, -.18, 0, .18, W - .12): b.box((x - .04, y0 - .012, z - .02), (x + .04, y0 + .01, z + .02), AMBR); b.box((x - .04, y1 - .01, z - .02), (x + .04, y1 + .012, z + .02), "TAIL")
def chassis(b, y1, W, s):
    """what shows below a box body: rails, tank, step bumper, mud flaps, second pair of rear tyres"""
    q = L.Q
    for x in (-.42, .42): b.box((x - .04, -.6, .55), (x + .04, y1 - .1, .80), "DARK")
    b.box((-W + .1, y1 - .10, .42), (W - .1, y1 + .06, .56), BKS, .015)
    if q < 2:
        b.box((.55, -.1, .42), (W - .12, .75, .80), BKS, .04)
        for x in (-1, 1): b.box((x * .62, -s.wr + .48, .20), (x * .98, -s.wr + .495, .86), "RUBBER"); b.box((x * (W - .22) - .11, y1 - .012, .66), (x * (W - .22) + .11, y1 + .016, .78), "TAIL"); b.box((x * .5 - .03, y1 - .1, .5), (x * .5 + .03, y1 - .02, .9), BKS)
        plate(b, -.45, y1 + .066, .49, False, s.reg, white=True)
def cargo(s, b):
    q = L.Q; W, y0, y1, z0, z1 = 1.14, -.46, 3.62, .86, 3.18; P = (CP, (255, 255, 255)); coach(b, W, y0, y1, z0, z1, P, .05); chassis(b, y1, W, s); b.box((-.95, y0 - .05, 2.35), (.95, y0 + .02, 2.62), P, .02) if q < 2 else None
    if q < 2: markers(b, W, y0, y1, z1 - .06)
    for x in (-1, 1):
        with side(b, x * W):
            f = -x; q4(b, y0 + .05 if f < 0 else -y1 + .05, 1.02, y1 - .05 if f < 0 else -y0 - .05, 1.20, ("SIGN", (176, 30, 34)), .004)
            if q == 0:
                for i in range(1, 9): u = (y0 + (y1 - y0) * i / 9) * -f; b.box((u - .012, .94, 0), (u + .012, z1 - .08, .005), ("SIGN", (214, 216, 218)))
    with b.at(0, y1, 0, rx=90, rz=180):       # roll-up door in its frame
        q4(b, -1.0, .95, 1.0, 3.0, ("SASH", (168, 170, 172)), .004); q4(b, -.95, 1.0, .95, 2.92, ("SIGN", (222, 224, 224)), .006)
        for i in range(1, 6 if q == 0 else 0): q4(b, -.95, 1.0 + .32 * i - .006, .95, 1.0 + .32 * i + .006, ("SASH", (90, 92, 94)), .008)
        b.box((-.12, 1.10, .006), (.12, 1.16, .03), ST) if q == 0 else None
CUT = dict(VAN, cutaway=True, L2=2.68, wr=-2.02, extra=cargo, reg="61852 MH", prz=.30, handles=[(.68, 1.08)])
class Cab(Van):
    def parts(s):
        b = Van.parts(s)
        for sg in (1, -1):
            with b.at(sg * .62, -s.wr, s.R, ry=90 * sg): b.lathe([(s.R * .7, -.11), (s.R, -.09), (s.R, .09), (s.R * .7, .11)], (20, 12, 8)[L.Q], RB, exact=True, tol=0)
        return b
box = Cab(**CUT)

def hatch_side(b, W, u0, u1, z, sill, q, awn, seedtxt):
    """serving side seen from the pavement: lit galley with shelves and hood, steel counter, flap held open, menu boards and posters"""
    y0, y1 = u0, u1; u0, u1 = -y1, -y0          # on the kerb side u runs from the tail to the nose
    with side(b, -W):
        q4(b, u0 - .05, sill - .05, u1 + .05, z + .05, ST, .003); q4(b, u0, sill, u1, z, ("SIGN", (226, 206, 160)), .005); q4(b, u0, sill, u1, sill + .26, ("SASH", (120, 122, 124)), .007)
        if q < 2:
            q4(b, u0, z - .16, u1, z, ("SASH", (150, 152, 154)), .007); w = u1 - u0
            for i in range(9 if q == 0 else 0): x = u0 + w * (i + .5) / 9; q4(b, x - .06, sill + .26, x + .05, sill + .40 + .05 * (i * 7 % 3), ("SIGN", ((190, 40, 30), (230, 170, 40), (70, 110, 50), (210, 206, 196))[i % 4]), .009)
            q4(b, u0 + .1, sill + .56, u1 - .1, sill + .58, ("SASH", (90, 92, 94)), .009); q4(b, u0 + .42, sill + .26, u0 + .74, z - .16, ("SIGN", (62, 58, 52)), .008)
            for i, (a, c, m) in enumerate(((u0 - .72, u0 - .14, (250, 226, 40)), (u1 + .14, u1 + .62, (232, 60, 130)))):
                q4(b, a, sill - .12, c, sill + .62, ("SIGN", m), .004); q4(b, a + .05, sill + .24, c - .05, sill + .56, ("SIGN", ((206, 92, 40), (250, 240, 220))[i]), .006)
                for j in range(6 if q == 0 else 0): q4(b, a + .06, sill + .15 - .045 * j, c - .10 - .05 * (j * 5 % 3), sill + .17 - .045 * j, ("SIGN", (40, 40, 44)), .006)
        if q < 2:
            with b.at((u0 + u1) / 2, z + .27): b.text(seedtxt, .22, ("SIGN", (250, 246, 232)), z=.004, bold=True)
    b.box((-W - .30, y0, sill - .04), (-W, y1, sill), ST, .006); h = [(-W, y0 - .02, z + .06), (-W, y1 + .02, z + .06), (-W - .80, y1 + .02, z + .26), (-W - .80, y0 - .02, z + .26)]; lo = [(x, y, k - .025) for x, y, k in h]; b.add(h + lo, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], awn)
    if q == 0:
        for y in (y0 + .1, y1 - .1): b.rod((-W, y, z - .45), (-W - .62, y, z + .19), .011, 5, ST)
def roof_kit(b, y, z, q):
    b.box((-.42, y - .45, z), (.38, y + .45, z + .30), ST, .03); b.box((-.36, y + 1.0, z), (.36, y + 1.7, z + .12), ("SASH", (214, 214, 210)), .02)
    if q < 2: b.cyl(.13, z + .30, z + .50, 14 if q == 0 else 7, ST); b.box((.55, y - .6, z), (.60, y + 1.9, z + .06), BKS)
def kitchen(s, b):
    q = L.Q; W, y0, y1, z0, z1 = 1.14, -.46, 3.40, .74, 3.02; P = (CP, (208, 50, 30)); coach(b, W, y0, y1, z0, z1, P, .06, (CP, (150, 28, 22))); chassis(b, y1, W, s); hatch_side(b, W, .35, 2.35, 2.24, 1.38, q, P, "BURGERS  GYROS"); roof_kit(b, 1.0, z1, q); markers(b, W, y0, y1, z1 - .06) if q < 2 else None
    with b.at(0, y1, 0, rx=90, rz=180): q4(b, -.95, 1.0, .10, 2.7, ("SIGN", (244, 176, 40)), .004); [b.face([(-.42 + .36 * cos(t), z + h * sin(t)) for t in [2 * pi * i / 18 for i in range(18)]], ("SIGN", m), .006 + .001 * j) for j, (z, h, m) in enumerate(((2.12, .22, (196, 112, 40)), (1.96, .08, (92, 150, 50)), (1.90, .09, (112, 56, 30)), (1.80, .12, (204, 126, 52))))] if q < 2 else None; q4(b, .24, .95, .98, 2.75, ("SASH", (176, 178, 180)), .004)
    b.box((-.98, y1, 1.15), (-.42, y1 + .42, 1.85), ("SASH", (206, 206, 202)), .02)
    with side(b, W): q4(b, -.1, 1.0, 3.2, 2.6, ("SIGN", (236, 160, 36)), .004)
    if q < 2:
        with side(b, W):
            with b.at(1.55, 2.05): b.text("BURGERS", .52, ("SIGN", (170, 26, 20)), z=.006, bold=True)
            with b.at(1.55, 1.40): b.text("GYROS  FRIES  SHAKES", .24, ("SIGN", (40, 24, 20)), z=.006, bold=True)
kit = Cab(**dict(CUT, extra=kitchen, paint=(CP, (244, 178, 22)), reg="90316 FD"))

def stepvan():
    """walk-in van turned kitchen; paint takes the tint of the instance, the roof stays white"""
    b = B(40); q = L.Q; shade(b, -3.2, 3.3, 1.1); W, y0, y1, z0, z1, R = 1.10, -2.55, 3.15, .58, 2.92, .39; P = (CP, (255, 255, 255)); K = BKS; ya, yb = -2.05, 1.85; ar = .50; n = (12, 6, 4)[q]
    for sg in (1, -1):          # flanks with true wheel openings
        u = lambda y: y * sg; pts = [(u(y0), z0), (u(y0), 2.74), (u(y1), 2.74), (u(y1), z0)]; arc = lambda c: [(u(c + ar * cos(t)), max(z0, R + ar * sin(t))) for t in [math.asin((z0 - R) / ar) + (pi - 2 * math.asin((z0 - R) / ar)) * i / n for i in range(n + 1)]]
        pts += arc(yb) + arc(ya)
        with side(b, sg * W):
            b.face(pts if sg > 0 else pts[::-1], P, 0)
            a, c = sorted((u(y0 + .12), u(y0 + .95))); q4(b, a, .74, c, 2.42, P, .010) if q < 2 else None; q4(b, a + .08, 1.45, c - .06, 2.28, K, .012); q4(b, a + .11, 1.48, c - .09, 2.25, CG, .014)
            if q == 0: b.box((c - .05 if sg < 0 else a + .02, 1.25, .010), (c - .02 if sg < 0 else a + .05, 1.42, .04), ST); b.box((min(u(y0 + 1.05), u(y1 - .06)), z0 + .46, 0), (max(u(y0 + 1.05), u(y1 - .06)), z0 + .50, .014), ST)
        for y in (ya, yb):
            with b.at(sg * (W - .155), y, R, ry=90 * sg): wheel(b, R, .25, .222, 3, ("SASH", (206, 206, 202)))
            b.box((sg * (W - .34), y - ar, R - .02), (sg * (W - .35), y + ar, R + ar), "DARK"); v = [(sg * k, y + ar * cos(t), R + ar * sin(t)) for t in [pi * i / n for i in range(n + 1)] for k in (W, W - .34)]; b.add(v, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg < 0 else (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)) for i in range(n)], "DARK")
    k = (5, 3, 1)[q]; sec = [(W, 2.74)] + [(W - .16 + .16 * cos(t), 2.76 + (z1 - 2.76) * sin(t)) for t in [pi / 2 * i / k for i in range(1, k + 1)]]; sec = sec + [(-x, z) for x, z in sec[::-1]]; m = len(sec); v = [(x, y, z) for y in (y0, y1) for x, z in sec]; b.add(v, [(m + i, m + i + 1, i + 1, i) for i in range(m - 1)], ("SASH", (232, 232, 228)))
    for y, rz in ((y0, 0), (y1, 180)):
        with b.at(0, y, 0, rx=90, rz=rz): b.face([(-W, z0 + .1), (W, z0 + .1)] + sec, P, 0)
    b.box((-W + .02, y0, z0), (W - .02, y1, z0 + .12), "DARK")
    # nose
    b.box((-W + .06, y0 - .56, .50), (W - .06, y0 + .04, 1.34), P, .12); b.box((-W + .02, y0 - .72, .40), (W - .02, y0 - .54, .64), K, .03)
    with b.at(0, y0 - .56, 0, rx=90):
        q4(b, -.56, .72, .56, 1.18, K, .004); [q4(b, -.53, .75 + .055 * i, .53, .775 + .055 * i, GRY, .008) for i in range(8 if q == 0 else 0)]
        for x in (-1, 1): q4(b, x * .78 - .15, .80, x * .78 + .15, 1.12, ("ALU", (170, 172, 176)), .004); (b.box((x * .78 - .12, .84, .004), (x * .78 + .12, 1.08, .022), "HEAD", .01)); q4(b, x * .78 - .15, .70, x * .78 + .15, .77, AMBR, .006)
    with b.at(0, y0, 0, rx=90):
        q4(b, -1.0, 1.42, 1.0, 2.46, K, .006); [q4(b, x0, 1.46, x1, 2.42, CG, .010) for x0, x1 in ((-.96, -.025), (.025, .96))]
        if q == 0:
            for x in (-.5, .45): b.tube([(x, 1.44, .02), (x + .26, 1.98, .018)], .009, 4, K, tol=0)
    plate(b, 0, y0 - .726, .52, True, "35790 KV", white=True)
    if q < 2:
        for sg in (1, -1): b.tube([(sg * W, y0 + .1, 2.25), (sg * (W + .22), y0 - .22, 2.2), (sg * (W + .22), y0 - .22, 1.6), (sg * W, y0 + .06, 1.45)], .013, 5, K, tol=0); b.box((sg * (W + .22) - .10, y0 - .26, 1.68), (sg * (W + .22) + .10, y0 - .19, 2.12), K, .02); b.box((sg * (W + .22) - .085, y0 - .188, 1.70), (sg * (W + .22) + .085, y0 - .186, 2.10), CG)
        markers(b, W - .1, y0, y1, 2.80)
    with b.at(0, y1, 0, rx=90, rz=180):
        q4(b, -.62, .80, .62, 2.55, ("SASH", (198, 200, 200)), .004); q4(b, -.008, .80, .008, 2.55, K, .007); [q4(b, x - .22, 1.75, x + .22, 2.3, CG, .008) for x in (-.31, .31)]; [b.box((x - .06, .85, .002), (x + .06, 1.12, .03), "TAIL") for x in (-.88, .88)]
    b.box((-W + .05, y1, .44), (W - .05, y1 + .16, .58), ST, .02); plate(b, .5, y1 + .168, .51, False, "35790 KV", white=True)
    hatch_side(b, W, -.35, 1.75, 2.20, 1.36, q, ST, "HALAL  GYRO  KEBAB"); roof_kit(b, .5, z1 - .02, q)
    with side(b, W): q4(b, -.9, 1.35, 2.7, 2.35, WHT, .004)
    if q < 2:
        with side(b, W):
            with b.at(.9, 1.98): b.text("HALAL  FOOD", .42, ("SIGN", (190, 30, 28)), z=.006, bold=True)
            with b.at(.9, 1.55): b.text("CHICKEN  LAMB  FALAFEL", .21, ("SIGN", (30, 80, 44)), z=.006, bold=True)
    return b
def refuse():
    """the city's rear loader: low cab over the front axle, a tall ribbed body, the hopper behind with its rounded tail"""
    b = B(38); q = L.Q; shade(b, -4.2, 4.3, 1.2); P = (CP, (255, 255, 255)); K = BKS; W = 1.22; R = .52; ya, yb, yc = -2.75, 1.25, 2.55; RD = ("SIGN", (196, 40, 32)); YL = ("SIGN", (236, 196, 40))
    for y, dual in ((ya, 0), (yb, 1), (yc, 1)):
        for sg in (1, -1):
            with b.at(sg * (1.0 if not dual else 1.03), y, R, ry=90 * sg): wheel(b, R, .30, .30, 3, ("SASH", (212, 212, 208))); b.lathe([(.13, .06), (.12, .15), (0, .16)], (14, 7, 5)[q], ("SASH", (120, 122, 124)), exact=True, tol=0) if q < 2 else None
            if dual:
                with b.at(sg * .70, y, R, ry=90 * sg): b.lathe([(R * .7, -.14), (R, -.12), (R, .12), (R * .7, .14)], (20, 10, 6)[q], RB, exact=True, tol=0)
    for x in (-.45, .45): b.box((x - .06, -3.2, .72), (x + .06, 3.0, 1.0), "DARK")
    b.box((-.9, 1.1, .45), (.9, 2.7, .60), "DARK")
    # cab: flanks with door lines, raked windscreen
    n = (10, 5, 3)[q]; ar = .66; yf, yk = -4.12, -2.02; z0, zb, zt = .62, 1.62, 2.72
    for sg in (1, -1):
        u = lambda y: y * sg; ac = [(u(ya + ar * cos(t)), max(z0, R + ar * sin(t))) for t in [pi * k / n for k in range(n + 1)]]; pts = [(u(yf), z0), (u(yf), 1.45), (u(yf + .20), zt - .10), (u(yf + .34), zt), (u(yk), zt), (u(yk), z0)] + ac
        with side(b, sg * W):
            b.face(pts if sg > 0 else pts[::-1], P, 0)
            f = [(u(yf + .30), 1.66), (u(yf + .44), 2.46), (u(yf + 1.36), 2.46), (u(yf + 1.36), 1.50), (u(yf + .62), 1.50)]; g = lambda pp: pp[::-1] if sg > 0 else pp; b.face(g(f), K, .004); c = [sum(p[k] for p in f) / 5 for k in (0, 1)]; b.face(g([(c[0] + (p[0] - c[0]) * .93, c[1] + (p[1] - c[1]) * .93) for p in f]), CG, .008)
            if q == 0:
                a = sorted((u(yf + .22), u(yf + 1.46))); [q4(b, x - .004, 1.18, x + .004, 2.56, K, .003) for x in a]; q4(b, a[0], 1.175, a[1], 1.185, K, .003); h = u(yf + 1.28); b.box((h - .07, 1.40, .004), (h + .07, 1.44, .035), K, .008); b.box((u(yf + .75) - .28, .66, -.02), (u(yf + .75) + .28, .70, .05), ST)
        arcv = [(sg * k, ya + ar * cos(t), max(z0, R + ar * sin(t))) for t in [pi * k / n for k in range(n + 1)] for k in (W, W - .42)]; b.add(arcv, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sg < 0 else (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)) for i in range(n)], "DARK")
    sec = [(yf, z0), (yf, 1.45), (yf + .20, zt - .10), (yf + .34, zt), (yk, zt)]; v = [(x, y, z) for y, z in sec for x in (-W, W)]; b.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], P); b.add([(-W, yk, z0), (W, yk, z0), (W, yk, zt), (-W, yk, zt)], [(1, 0, 3, 2)], P)
    tilt = math.degrees(math.atan2(.20, zt - .10 - 1.45))
    with b.at(0, yf, 1.45, rx=90 - tilt):
        q4(b, -1.12, .04, 1.12, 1.10, K, .005); q4(b, -1.06, .10, 1.06, 1.04, CG, .010)
        if q == 0: [b.tube([(x, .06, .022), (x + .5, .62, .02)], .011, 4, K, tol=0) for x in (-.95, -.1)]
    with b.at(0, yf, 0, rx=90):
        q4(b, -.62, .98, .62, 1.34, K, .004); [q4(b, -.58, 1.01 + .06 * i, .58, 1.035 + .06 * i, GRY, .009) for i in range(6 if q == 0 else 0)]
        for x in (-1, 1): b.box((x * .95 - .17, .86, 0), (x * .95 + .17, 1.10, .012), K); b.box((x * .95 - .14, .89, .010), (x * .95 + .14, 1.07, .03), "HEAD", .01 if q == 0 else 0); q4(b, x * .95 - .14, 1.14, x * .95 + .14, 1.20, AMBR, .008)
    b.box((-W, yf - .16, .48), (W, yf + .05, .78), ("SASH", (206, 206, 202)), .03 if q == 0 else 0); plate(b, 0, yf - .165, .62, True, "31 4406", white=True)
    for sg in (1, -1) if q < 2 else ():
        b.tube([(sg * W, yf + .3, 2.5), (sg * (W + .2), yf - .06, 2.46), (sg * (W + .2), yf - .06, 1.6), (sg * W, yf + .25, 1.5)], .015, 5, K, tol=0); b.box((sg * (W + .2) - .10, yf - .10, 1.70), (sg * (W + .2) + .10, yf - .02, 2.30), K, .02); b.box((sg * (W + .2) - .085, yf - .018, 1.73), (sg * (W + .2) + .085, yf - .016, 2.27), CG)
    # exhaust and air intake behind the cab, body with ribs, hopper
    b.cyl(.075, .9, 3.1, (12, 7, 5)[q], ("ALU", (150, 150, 150))) if False else None
    y0, y1 = -1.86, 2.35; b.box((-W, y0, .95), (W, y1, 3.28), P, .10 if q == 0 else 0)
    for sg in (1, -1) if q < 2 else ():
        for y in lin(y0 + .16, y1 - .16, 5): b.box((sg * W - .01 if sg > 0 else -W - .05, y - .05, 1.05), (sg * W + .05 if sg > 0 else -W + .01, y + .05, 3.16), P)
        b.box((sg * W - .02 if sg > 0 else -W - .04, y0, .93), (sg * W + .04 if sg > 0 else -W + .02, y1, 1.07), ("SASH", (70, 72, 74)))
        with side(b, sg * W): a = sorted((-sg * 0 + sg * .30, sg * 1.18)); q4(b, a[0] + .06, 1.9, a[1] - .06, 2.5, ("SIGN", (34, 96, 60)), .004)
    hp = [(2.35, .78), (2.35, 3.28), (3.05, 3.24), (3.62, 2.86), (3.98, 2.20), (4.12, 1.42), (4.12, .92), (3.90, .66), (2.6, .62)]
    for sg in (1, -1):
        with side(b, sg * (W - .02)): pp = [(y * sg, z) for y, z in hp]; b.face(pp[::-1] if sg > 0 else pp, P, 0); q4(b, *sorted((sg * 3.2, sg * 3.32)), 0, 0, P, 0) if False else None
        if q < 2: b.rod((sg * (W + .02), 2.75, 2.95), (sg * (W + .02), 3.72, 1.75), .05, (8, 5, 4)[q], ("SASH", (60, 62, 64))); b.rod((sg * (W + .02), 3.2, 2.40), (sg * (W + .02), 3.80, 1.64), .028, (8, 5, 4)[q], "CHROME")
    v = [(x, y, z) for y, z in hp for x in (-W + .02, W - .02)]; m = len(hp); mats = [None, P, P, P, None, None, P, "DARK"]
    for i in range(1, m - 1):
        if i in (4, 5): continue
        b.add([v[2 * i], v[2 * i + 1], v[2 * i + 3], v[2 * i + 2]], [(0, 1, 2, 3)], mats[i] or P)
    b.add([(-W + .02, 3.98, 2.20), (W - .02, 3.98, 2.20), (W - .1, 3.05, 1.75), (-W + .1, 3.05, 1.75)], [(0, 1, 2, 3)], "DARK"); b.add([(-W + .1, 3.05, 1.75), (W - .1, 3.05, 1.75), (W - .1, 3.10, .95), (-W + .1, 3.10, .95)], [(0, 1, 2, 3)], ("SASH", (62, 58, 52))); b.add([(-W + .1, 3.10, .95), (W - .1, 3.10, .95), (W - .02, 4.12, 1.12), (-W + .02, 4.12, 1.12)], [(0, 1, 2, 3)], ("SASH", (54, 50, 46)))
    b.box((-W + .02, 4.02, .92), (W - .02, 4.14, 1.16), ("SASH", (190, 60, 40)) if False else P); [b.box((x0, 4.139, .95), (x0 + .22, 4.146, 1.13), RD if i % 2 else YL) for i, x0 in enumerate(lin(-1.12, .9, 8))] if q < 2 else None
    for sg in (1, -1):
        b.box((sg * 1.12 - .07, 4.10, 1.22) if sg > 0 else (-1.19, 4.06, 1.22), (sg * 1.12 + .07, 4.17, 1.60) if sg > 0 else (-1.05, 4.17, 1.60), "TAIL"); b.box((sg * .98 - .20, 3.86, .60), (sg * .98 + .20, 4.34, .64), GRY) if q < 2 else None; [b.box((sg * .98 + u - .02, 4.02, .62), (sg * .98 + u + .02, 4.06, .95), "DARK") for u in (-.16, .16)] if q < 2 else None; b.rod((sg * 1.16, 4.12, 1.7), (sg * 1.16, 3.96, 2.35), .018, 5, YL) if q < 2 else None
    plate(b, .6, 4.15, .80, False, "31 4406", white=True); b.box((-.5, 2.9, 3.26), (.5, 3.0, 3.36), AMBR) if q < 2 else None
    return b
T = dict(truck_box=dict(CD, fn=box, dist=(28, 80, 600)), truck_kitchen=dict(CD, fn=kit, dist=(28, 80, 600)), truck_refuse=dict(CD, fn=refuse, dist=(30, 90, 650)), food_truck=dict(CD, fn=stepvan, dist=(28, 80, 600)))
if __name__ == "__main__": run(T)
