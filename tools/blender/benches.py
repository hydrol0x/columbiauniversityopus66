"""Every kind of bench on and round the campus, measured from the solved 4K film frames.
  blender -b --python tools/blender/benches.py -- assets/models [name ...]        (env STREET_PREVIEW=dir also renders each model)
Metres, front faces -Y, origin on the ground in the middle of the footprint (the curved benches: centre of their circle)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
import glyphs
from street_lib import B, bez, arc, rdp, offset, pi, sin, cos, hypot, radians
SERIF = os.path.join(L.mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
CAST, LEG = ("JURA", (220, 218, 217)), ("JURA", (244, 233, 220))          # the pale cast limestone of the campus benches; the legs are a little browner under the slab
MARB, MARBD = ("MARBLE", (232, 232, 238)), ("MARBLE", (150, 146, 142))
DARKM = ("CONCRETE", (92, 86, 80)); BLK = ("IRON", (255, 255, 255))

def loft(b, W, D, rows, m, z0=0, caps=(True, True)):
    """rectangular slab: rows of (inset, z) going up, mitred corners"""
    rows = rdp(rows, L.tolq()); v, f = [], []
    for o, z in rows: x, y = W / 2 - o, D / 2 - o; v += [(-x, -y, z0 + z), (x, -y, z0 + z), (x, y, z0 + z), (-x, y, z0 + z)]
    for k in range(len(rows) - 1): f += [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for i in range(4)]
    n = 4 * len(rows) - 4
    if caps[0]: f.append((3, 2, 1, 0))
    if caps[1]: f.append((n, n + 1, n + 2, n + 3))
    b.add(v, f, m)

def prism(b, prof, x0, x1, m, bev=.006):
    """profile of (y, z) extruded along x"""
    with b.at(x0, 0, 0, rx=90, rz=90): b.plate(prof, x1 - x0, m, bev=bev)

def mirror(p): return p + [(-y, z) for y, z in reversed(p)]

# ---- the classic campus bench: a moulded slab on two or three scrolled legs -------------------------------------------------------------------------------
SLAB = [(.066, 0), (.062, .003), (.060, .036), (.050, .041), (.046, .047), (.036, .055), (.022, .064), (.008, .072), (.001, .078), (0, .084), (.002, .091), (.008, .097), (.016, .100)]
def scroll_leg(b, x, h, d, t=.165):
    k = d / .65; q = lambda p: [(y * k, z) for y, z in p]
    side = q([(.292, .070), (.292, .094), (.284, .098)] + bez([(.262, .106), (.243, .132), (.236, .165), (.241, .200), (.262, .235), (.294, .264), (.322, .292), (.335, .324), (.328, .357), (.306, .381), (.284, .392)], 3)[1:])
    side = [(y, z * h / .392) for y, z in side]; side = rdp(side, (.0012, .008, .03)[L.Q]); prism(b, mirror(side), x - t / 2, x + t / 2, LEG, .005)
    b.box((x - t / 2 - .006, -d / 2, 0), (x + t / 2 + .006, d / 2, .071), LEG, .007)
def cu_bench(W=2.44, legs=(-.74, .74), D=.705, H=.49):
    b = B(38)
    with b.at(0, 0, H - .10): loft(b, W, D, SLAB, CAST)
    for x in legs: scroll_leg(b, x, H - .10 + .001, .65)
    return b
def cu_bench3(): return cu_bench(4.0, (-1.42, 0, 1.42))

# ---- polished granite against Butler's front: bullnosed slab, three console legs ---------------------------------------------------------------------------
BGR, BGL = ("GRANITE", (208, 180, 157)), ("GRANITE", (196, 170, 146))
def butler_bench():
    b = B(40); W, D, H = 2.74, .72, .46
    with b.at(0, 0, H - .110): loft(b, W, D, [(.060, 0), (.055, .004), (.052, .016), (.038, .021), (.018, .026), (.006, .038), (0, .058), (.004, .078), (.016, .095), (.034, .106), (.052, .110)], BGR)
    y1 = D / 2 - .03
    for x in (-1.13, 0, 1.13):
        front = [(-.290, 0), (-.290, .055), (-.278, .066), (-.250, .082), (-.226, .116), (-.218, .158), (-.228, .200), (-.254, .232), (-.284, .254), (-.300, .282), (-.300, .312), (-.286, .336), (-.268, .351)]
        prism(b, rdp(front, (.001, .01, .04)[L.Q]) + [(y1, .351), (y1, 0)], x - .10, x + .10, BGL, .005)
        if L.Q == 0:
            for s in (-1, 1): b.tube([(x + s * .101, -.262 + .022 * cos(a), .297 + .022 * sin(a)) for a in [i * pi / 5 for i in range(10)]], .005, 4, BGL, closed=True)      # eye of the volute
            b.box((x - .104, -.300, 0), (x + .104, y1, .05), BGL, .005)
    return b

# ---- Revson Plaza: thick speckled granite slab on two concrete blocks -------------------------------------------------------------------------------------
def slab_bench():
    b = B(35); W, D, H = 2.74, .80, .475; G, C = ("GRANITE", (186, 182, 182)), ("CONCRETE", (196, 186, 174))
    b.box((-W / 2, -D / 2, H - .115), (W / 2, D / 2, H), G, .006)
    for x in (-.83, .83):
        b.box((x - .20, -.26, .012), (x + .20, .26, H - .121), C, .010); b.box((x - .215, -.275, 0), (x + .215, .275, .014), ("CONCRETE", (210, 206, 198)), .004); b.box((x - .185, -.245, H - .125), (x + .185, .245, H - .112), DARKM)
    return b

# ---- low limestone seat along the area railing of Wallach: a bullnosed coping on a plain base --------------------------------------------------------------
def wall_seat():
    b = B(40); W, D, H = 5.0, .60, .53; n = 2
    for i in range(n):
        w = W / n - .004
        with b.at((i + .5) * W / n - W / 2, 0, H - .135): loft(b, w if n == 1 else w, D, [(.040, 0), (.032, .010), (.016, .018), (.004, .034), (0, .062), (.003, .092), (.014, .118), (.032, .131), (.05, .135)], CAST)
    m = 4
    for i in range(m): x = -W / 2 + .045 + (W - .09) * i / m; b.box((x + .0015, -D / 2 + .045, 0), (x + (W - .09) / m - .0015, D / 2 - .045, H - .134), LEG, .004)
    b.box((-W / 2 + .06, -D / 2 + .06, 0), (W / 2 - .06, D / 2 - .06, H - .13), DARKM); return b

# ---- high-backed seats with scrolled ends: the 1886 exedra on Low's east walk and the two long seats that face the Van Amringe memorial --------------------
# section: d from the nose of the seat towards the back, z up
BODY = [(.080, 0), (.080, .045), (.108, .072)] + bez([(.142, .120), (.163, .195), (.160, .275), (.134, .345), (.104, .382)], 2) + [(.045, .390), (.014, .401), (0, .420), (.005, .439), (.026, .450), (.300, .436)] + bez([(.375, .441), (.440, .466), (.482, .510), (.506, .575)], 2) + [(.604, 1.030)] + bez([(.616, 1.078), (.642, 1.107), (.682, 1.118), (.722, 1.108), (.748, 1.080), (.752, 1.045)], 2) + [(.742, .950), (.716, .700), (.700, .400), (.708, .150), (.728, 0)]
ES = bez([(.128, .468), (.170, .474), (.222, .500), (.274, .556), (.326, .650), (.376, .770), (.424, .895), (.474, 1.010), (.536, 1.100), (.612, 1.160), (.690, 1.180)], 4)         # upper edge of the end piece, from the low scroll to the high one
def end_outline():
    n = 8 if L.Q == 0 else 4; lo = arc(.075, .535, .066, -pi * .42, -pi * 1.5, n)[::-1]; lo = arc(.075, .535, .066, pi * .30, pi * 1.62, n * 2)          # low scroll, open towards the seat
    front = [(.050, 0), (.050, .05), (.070, .16), (.082, .28), (.072, .38), (.046, .445)]; hi = arc(.690, 1.070, .110, pi / 2, -pi * .62, n * 2)
    back = [(.716, .930), (.704, .700), (.692, .400), (.700, .150), (.722, 0)]
    return front + arc(.075, .535, .066, pi * 1.28, pi * .28, n) + [(.108, .480)] + ES + hi[1:] + back
def rosette(b, m, r=.085):
    """five petals in a rim, facing +z of the local frame"""
    b.tube([(r * cos(a), r * sin(a), .004) for a in [i * 2 * pi / 20 for i in range(20)]], r * .13, 5, m, closed=True)
    for k in range(5):
        a = k * 2 * pi / 5 + .3
        with b.at(r * .52 * cos(a), r * .52 * sin(a), 0, rz=math.degrees(a), sc=(1, .86, .42)): b.ball((0, 0, 0), r * .36, 8, m, z0=0)
    b.ball((0, 0, 0), r * .2, 8, m, rz=r * .14, z0=0)
def end_piece(b, t, m, face, rose=True):
    """in the local frame x = d, y = z, extruded from z = 0 to t; `face`: +1 mouldings on top, -1 underneath, 0 both"""
    o = end_outline(); o = rdp(o + o[:1], (0, .006, .03)[L.Q])[:-1] if L.Q else o; b.plate(o, t, m, bev=.005)
    for a, r in ((.690, .110),): pass
    if L.Q: return
    for s in ((1,) if face > 0 else (-1,) if face < 0 else (1, -1)):
        with b.at(0, 0, t if s > 0 else 0, sc=(1, 1, s)):
            P = [(p[0], p[1]) for p in ES]; N = []
            for i in range(len(P)): a, c = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; l = hypot(c[0] - a[0], c[1] - a[1]); N.append(((c[1] - a[1]) / l, -(c[0] - a[0]) / l))
            for e, r in ((.012, .0075), (.029, .0075), (.045, .006)): b.tube([(p[0] + q[0] * e, p[1] + q[1] * e, .001) for p, q in zip(P, N)][0:], r, 6, m, tol=0)
            if rose:
                with b.at(.690, 1.070, 0): rosette(b, m, .092)
            else: b.tube([(.690 + r_ * cos(a), 1.070 + r_ * sin(a), .001) for r_, a in [(.098 - .040 * i / 26, pi / 2 - i * pi / 13) for i in range(27)]], .010, 5, m); b.ball((.690, 1.070, 0), .040, 10, m, rz=.034, z0=0)
            for r in (.054, .034): b.tube([(.075 + r * cos(a), .535 + r * sin(a), .001) for a in [i * 2 * pi / 16 for i in range(16)]], .007, 5, m, closed=True)
            b.ball((.075, .535, 0), .018, 8, m, rz=.012, z0=0)
def back_at(v):
    """point (d, z) on the sloping back at height v along it"""
    a, c = (.506, .575), (.604, 1.030); u = (v - a[1]) / (c[1] - a[1]); return a[0] + (c[0] - a[0]) * u, v
def carve(b, txt, size, z, put, m, sx=1., fit=0):
    """cut lettering: flat dark letter shapes laid just before the back; put(s, v) -> point; fit: longest line in metres"""
    if L.Q or not txt: return
    v, t, _ = glyphs.text_mesh(txt, SERIF, 1.04, 2); x0, x1 = v[:, 0].min(), v[:, 0].max(); k = size * sx; k = min(k, fit / (x1 - x0)) if fit else k
    b.add([put((x - (x0 + x1) / 2) * k, z + (y - .36) * size) for x, y in v.tolist()], [tuple(q) for q in t.tolist()], m)
def arcbody(b, R, sec, a0, a1, joints, m, seg, core=("MARBLE", (150, 146, 142))):
    """section revolved about the origin; angle 0 looks along +y; stones parted by fine joints over a dark core"""
    sec = rdp(sec + sec[:1], (0, .006, .025)[L.Q])[:-1]; ks = [a0] + (joints if L.Q < 2 else []) + [a1]; g = .0012 / R if L.Q < 2 else 0
    def piece(s2, u0, u1, n, mm):
        v, f = [], []; k = len(s2)
        for i in range(n + 1): a = u0 + (u1 - u0) * i / n; v += [((R + d) * sin(a), (R + d) * cos(a), z) for d, z in s2]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)] + [tuple(range(k)), tuple(n * k + j for j in reversed(range(k)))]; b.add(v, f, mm)
    for u0, u1 in zip(ks, ks[1:]): piece(sec, u0 + g, u1 - g, max(1, L.seg(max(2, int(abs(u1 - u0) / seg)), 1)), m)
    if L.Q == 0: piece(offset(sec, .007), a0 + .01, a1 - .01, int((a1 - a0) / seg), core)
EXR = 3.42
def exedra_bench():
    b = B(40); A = pi / 2 - .050; n = 9; J = [-A + 2 * A * i / n for i in range(1, n)]; arcbody(b, EXR, BODY, -A, A, J, MARB, .05)
    put = lambda s, v: (lambda q: ((EXR + q[0] - .006) * sin(s / (EXR + .56)), (EXR + q[0] - .006) * cos(s / (EXR + .56)), q[1]))(back_at(v))
    carve(b, "TO \u00b7 FELLOWSHIP \u00b7 AND \u00b7 LOVE \u00b7 OF \u00b7 ALMA \u00b7 MATER", .205, .905, put, MARBD, 1.12); carve(b, "CLASS OF 1886 ARTS MINES POLITICAL SCIENCE 25TH ANNIVERSARY 1911", .108, .745, put, MARBD, 1.08)
    for s in (-1, 1):           # the ends stand square to the walk: d runs outwards along x, the moulded face looks to -y
        with b.at(s * EXR, 0, 0, rx=90, sc=(s, 1, 1)):
            with b.at(0, 0, -.23): end_piece(b, .23, MARB, 1)
    return b
PW = ("JURA", (184, 185, 182)); PWD = ("JURA", (112, 106, 98))
PEW = [[], []]          # four worn lines are cut in the south one; the films do not show them well enough to read, so they are left out
def pew_bench(lines=()):
    b = B(40); W = 4.70; t = .20; x1 = W / 2 - t; y0 = -.41; sec = [(d * 1.06, z) for d, z in BODY]; s2 = rdp(sec + sec[:1], (0, .006, .025)[L.Q])[:-1]; ks = [-x1, -.02, x1] if L.Q < 2 else [-x1, x1]
    for u0, u1 in zip(ks, ks[1:]):
        k = len(s2); v = [(u, y0 + d, z) for u in (u0 + (.0015 if u0 > -x1 else -.02), u1 - (.0015 if u1 < x1 else -.02)) for d, z in s2]; b.add(v, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k)), tuple(k + j for j in reversed(range(k)))], PW)
    put = lambda s, v: (s, y0 + back_at(v)[0] * 1.06 - .004, v)
    for i, l in enumerate(lines): carve(b, l, .092, .985 - .105 * i, put, PWD, 1.06)
    for s in (-1, 1):
        with b.at(s * (W / 2), y0 - .050, 0, rx=90, rz=90, sc=(1.06, 1, 1)):
            with b.at(0, 0, -t if s > 0 else 0): end_piece(b, t, PW, s, False)
    b.v = [type(p)((p[0], p[1], p[2] * .96)) for p in b.v]; return b

# ---- the Goetze memorial bench on Low's west walk: white marble, three curved stones with a back on four legs --------------------------------------------
GO = dict(R=2.55, da=.508)
GSEC = [(.055, .352), (.024, .354), (.008, .364), (0, .388), (.003, .418), (.016, .440), (.042, .450), (.350, .440)] + bez([(.405, .448), (.450, .478), (.478, .530)], 2) + [(.560, .872)] + [(.566, .892), (.580, .902), (.658, .902), (.672, .892), (.676, .872), (.655, .700), (.625, .520), (.600, .420), (.575, .352)]
def goetze_bench():
    b = B(40); R, da = GO["R"], GO["da"]; A = 1.5 * da + .035; arcbody(b, R, GSEC, -A, A, [-da / 2, da / 2], MARB, .04)
    for i in range(4):
        a = (i - 1.5) * da; side = [(-.025, 0), (-.025, .040), (-.008, .052)] + bez([(.052, .110), (.096, .185), (.098, .250), (.088, .310), (.070, .353)], 2); back = [(.585, .353)] + bez([(.566, .310), (.552, .250), (.556, .185), (.580, .110), (.610, .052)], 2) + [(.625, .040), (.625, 0)]
        o = rdp(side, (.001, .008, .03)[L.Q]) + rdp(back, (.001, .008, .03)[L.Q])
        with b.at(R * sin(a), R * cos(a), 0, rz=-math.degrees(a)): prism(b, o, -.105, .105, MARB, .006)
    d0, d1 = (.478, .530), (.560, .872)
    def put(s, v): d = d0[0] + (d1[0] - d0[0]) * (v - d0[1]) / (d1[1] - d0[1]) - .005; a = s / (R + .52); return (R + d) * sin(a), (R + d) * cos(a), v
    for i, (l, h) in enumerate((("IN MEMORY OF FREDERICK ARTHUR GOETZE Sc D", .080), ("1870 \u2014 1950", .060), ("A CHAMPION AND GUARDIAN OF THE UNIVERSITY FOR FIFTY THREE YEARS", .060), ("AS DEAN OF THE FACULTY OF APPLIED SCIENCE AND TREASURER OF THE UNIVERSITY", .060))): carve(b, l, h, (.800, .728, .664, .600)[i], put, ("MARBLE", (120, 112, 104)), 1.1, 4.45)
    return b

# ---- black steel strap benches: round tube frame, flat upright straps that run from the back through the seat ---------------------------------------------
def strap_bench(W=1.83, n=29, sw=.034, long=False):
    b = B(50); yb = .235; xe = W / 2 - .020
    top = .866 if long else .884; prof = [(.356 if not long else .352, top + .002), (.300, .700), (.246, .520), (.232, .478), (.206, .446), (.168, .430), (.120, .426), (-.120, .440), (-.185, .440), (-.215, .430), (-.232, .408), (-.234, .388)]
    if L.Q == 2: b.add([(s * (W / 2 - .06), y, z) for y, z in (prof[0], prof[4], prof[-3]) for s in (-1, 1)] , [(0, 1, 3, 2), (2, 3, 5, 4), (2, 3, 1, 0), (4, 5, 3, 2)], BLK)
    else:
        p = prof if L.Q == 0 else [prof[i] for i in (0, 3, 5, 8, 11)]; m = n if L.Q == 0 else n // 2; w = sw if L.Q == 0 else sw * 1.9; x0 = xe - .055
        for i in range(m): x = -x0 + 2 * x0 * i / (m - 1); b.tube([(x, y, z) for y, z in p], 0, 4, BLK, flat=(.0065, w), tol=0)      # flat side up
    for y, z, r in ((.360 if long else .364, top, .0185), (.258, .500, .0125), (-.218, .392, .0165)): b.tube([(-xe, y, z), (xe, y, z)], r, 8, BLK)        # top rail and the bars the straps are welded to
    if L.Q < 2: b.tube([(-xe, .03, .418), (xe, .03, .418)], .011, 6, BLK)
    r = .0170
    for s in (-1, 1):
        x = s * xe
        if long: front = [(x, -.300, .010), (x, -.272, .390), (x, -.262, .600)] + [(x, -.262 + .062 * (1 - cos(a)), .600 + .066 * sin(a)) for a in [pi / 2 * i / 5 for i in range(1, 6)]] + [(x, .02, .660), (x, .312, .640)]
        else: front = bez([(x, -.330, .010), (x, -.296, .200), (x, -.258, .400), (x, -.246, .525), (x, -.230, .598), (x, -.182, .643), (x, -.105, .656), (x, .060, .650), (x, .300, .641)], 3)
        b.tube(front, r, 10, BLK, tol=.3); b.tube([(x, .372 if not long else .340, .010), (x, .286, .230), (x, .240, .420), (x, .250, .500), (x, .362, .884)] if not long else [(x, .330, .010), (x, .262, .400), (x, .262, .500), (x, .358, .866)], r, 10, BLK, tol=.3)
        b.box((x - .006, -.262, .384), (x + .006, .245, .440), BLK, .002)                                       # side plate that carries the seat
        if L.Q == 0: b.box((x + s * .0055, -.05, .400), (x + s * .0070, .03, .422), ("PAINT", (128, 130, 130)))       # maker's label
        for y in (-.330 if not long else -.300, .372 if not long else .330):
            with b.at(x, y + (.012 if y > 0 else -.012), 0): b.box((-.024, -.062, 0), (.024, .062, .009), BLK, .003)
            if L.Q == 0:
                with b.at(x, y + (.034 if y > 0 else -.034), .009): b.cyl(.008, 0, .008, 6, ("ALU", (120, 118, 114)), .002)
    return b
def strap_long(): return strap_bench(2.44, 25, .052, True)

# ---- the 1939 World's Fair bench of the parks and Broadway: dark slats, cast frames with a hoop for an arm ------------------------------------------------
WD, WI = ("WOOD", (74, 66, 58)), ("IRON", (255, 255, 250))
def slat(b, x0, x1, c, w, t, tilt, m, r=.008):
    """board from x0 to x1, centre c = (y, z), width w across, thickness t, tilted about x; long edges eased"""
    with b.at(0, c[0], c[1], rx=tilt): 
        if L.Q == 0: s = L.rrect(w, t, r, 2); k = len(s); v = [(x, a, z) for x in (x0, x1) for a, z in s]; b.add(v, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(range(k)), tuple(k + j for j in reversed(range(k)))], m)
        else: b.box((x0, -w / 2, -t / 2), (x1, w / 2, t / 2), m)
def bolt(b, x, c, d, tilt, m):
    if L.Q: return
    with b.at(x, c[0], c[1], rx=tilt): b.ball((0, 0, d), .0085, 6, m, rz=.005, z0=0)
def flatarc(b, pts, w, t, m):
    """flat bar standing on edge: width w along x, thickness t in the plane of the frame; pts in (y, z)"""
    P = rdp(pts, (0, .008, .03)[L.Q]); o, i = [], []
    for k in range(len(P)): a, c = P[max(0, k - 1)], P[min(len(P) - 1, k + 1)]; l = hypot(c[0] - a[0], c[1] - a[1]); n = (-(c[1] - a[1]) / l, (c[0] - a[0]) / l); h = (t[k * (len(t) - 1) // max(1, len(P) - 1)] if hasattr(t, "__len__") else t) / 2; o.append((P[k][0] + n[0] * h, P[k][1] + n[1] * h)); i.append((P[k][0] - n[0] * h, P[k][1] - n[1] * h))
    v = [(x, *p) for x in (-w / 2, w / 2) for p in o + i[::-1]]; k = 2 * len(P); f = [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)]; n = len(P)
    f += [(j, j + 1, k - 2 - j, k - 1 - j) for j in range(n - 1)] + [(k + k - 1 - j, k + k - 2 - j, k + j + 1, k + j) for j in range(n - 1)]; b.add(v, f, m)
def worldsfair_bench(W=2.44, frames=(-1.06, 0, 1.06)):
    b = B(45); t = 13; X = W / 2
    for y, z in ((-.262, .428), (-.186, .437), (-.110, .438), (-.034, .434), (.042, .427), (.118, .418)): slat(b, -X, X, (y, z), .070, .030, 2 if y > -.2 else -9, WD)
    BK = ((.196, .560), (.227, .690), (.258, .820))
    for y, z in BK: slat(b, -X, X, (y - .018, z), .076, .028, 90 - 13.5, WD)
    for x in frames:
        with b.at(x, 0, 0):
            flatarc(b, [(.330, .012), (.288, .150), (.222, .300), (.170, .395), (.176, .470), (.222, .650), (.274, .868)], .042, (.036, .030, .026, .034, .030, .026, .018), WI)        # back leg and back stay
            flatarc(b, bez([(.170, .395), (.060, .372), (-.060, .372), (-.180, .392), (-.262, .402), (-.296, .396)], 3), .042, .024, WI)                                                         # seat bearer
            flatarc(b, bez([(.225, .300), (.120, .268), (.000, .262), (-.110, .285), (-.200, .330), (-.262, .392)], 3), .036, .022, WI)                                                       # brace that makes the web under the seat
            flatarc(b, bez([(.060, .300), (-.080, .262), (-.200, .200), (-.268, .110), (-.292, .012)], 4), .042, (.024, .034, .034, .030, .036), WI)                                          # front leg, bowed forwards
            flatarc(b, [(-.030 + .222 * cos(a), .475 + .255 * sin(a)) for a in [pi * (1.16 - 1.30 * i / 16) for i in range(17)]], .040, .013, WI)                                            # hoop
            for y in (.330, -.300): b.box((-.032, y - .038, 0), (.032, y + .038, .014), WI, .004)
        for y, z in BK: [bolt(b, x + e, (y - .018, z), .013, 90 - 13.5, WI) for e in (-.012, .012)] if False else bolt(b, x, (y - .018, z), .013, 90 - 13.5, WI)
        for y in (-.186, -.034, .118): bolt(b, x, (y, .436 if y < 0 else .418), .015, 2, WI)
    b.tube([(-X + .16, -.05, .268), (X - .16, -.05, .268)], .008, 6, WI)
    if L.Q == 0 and len(frames) > 1:
        for x0, x1 in zip(frames, frames[1:]): b.tube([(x0, .268, .835), ((x0 + x1) / 2, .232, .560)], .007, 5, WI); b.tube([(x1, .268, .835), ((x0 + x1) / 2, .232, .560)], .007, 5, WI)
    return b
def worldsfair_long(): return worldsfair_bench(4.88, (-2.28, -1.14, 0, 1.14, 2.28))

# ---- the settee of Riverside Park: grey weathered boards, round iron frames that scroll over the back, bowed legs through a rosette, bell feet ------------
WG, IK = ("WOOD", (168, 166, 160)), ("IRON", (255, 255, 255))
def settee_bench(W=2.74, frames=(-1.30, 0, 1.30)):
    b = B(50); X = W / 2; ys = [-.262, -.166, -.070, .026, .122]
    for i, y in enumerate(ys): slat(b, -X, X, (y, .452 - (.006 if i in (0,) else 0) + .004 * (2 - abs(i - 2)) * -1 + .004), .088, .034, (5, 1.5, 0, -1.5, -3)[i], WG, .007)
    BK = ((.243, .640), (.278, .790)); 
    for y, z in BK: slat(b, -X, X, (y - .012, z), .088, .030, 90 - 13, WG, .007)
    r = .0165; jr, jf = (.205, .425), (-.335, .425); hub = (-.065, .215)
    for x in frames:
        q = lambda P: [(x, y, z) for y, z in P]; n = 4
        b.tube(q([jr, (.236, .560), (.278, .740), (.300, .845)] + bez([(.300, .845), (.296, .893), (.262, .910), (.230, .884), (.213, .825)], n)[1:] + bez([(.213, .825), (.180, .720), (.140, .655), (.060, .630), (-.060, .638), (-.180, .640), (-.270, .600), (-.322, .520), jf], n)[1:]), r, 8, IK, tol=.4)
        up = bez([jr, (.150, .320), (.040, .245), hub, (-.170, .245), (-.282, .320), jf], n); dn = bez([(.215, .050), (.150, .140), (.050, .200), hub, (-.180, .200), (-.282, .140), (-.345, .050)], n); b.tube(q(up), r * .95, 8, IK, tol=.4); b.tube(q(dn), r * .95, 8, IK, tol=.4)
        with b.at(x, hub[0], hub[1], rx=90, rz=90):
            b.cyl(.044, -.018, .018, 12, IK, .005)
            if L.Q == 0:
                for k in range(8): a = k * pi / 4 + .39; b.ball((.046 * cos(a), .046 * sin(a), 0), .017, 6, IK)
        for y, z in (jr, jf):
            with b.at(x, y, z - .042): b.lathe([(0, 0), (.020, .002), (.026, .012), (.026, .030), (.030, .036), (.030, .062), (.022, .072), (0, .074)], 10, IK)
        for y in (.222, -.352):
            with b.at(x, y, 0): b.lathe([(0, 0), (.046, 0), (.046, .010), (.036, .022), (.029, .036), (.028, .048), (.032, .054), (.026, .064), (0, .066)], 12, IK)
        b.tube([(x, jf[0], .418), (x, jr[0], .418)], .011, 5, IK)
        for y in ys: bolt(b, x, (y, .452), .017, 0, ("ALU", (225, 224, 220))) ; bolt(b, x - .035 if x > 0 else x + .035, (y, .452), .017, 0, ("ALU", (225, 224, 220)))
        for y, z in BK: bolt(b, x, (y - .012, z), .015, 90 - 13, ("ALU", (225, 224, 220)))
    b.tube([(-X + .07, hub[0] - .02, hub[1] - .035), (X - .07, hub[0] - .02, hub[1] - .035)], .009, 6, IK); return b
def settee_long(): return settee_bench(5.0, (-2.40, -1.2, 0, 1.2, 2.40))

V = [dict(d=(-.6, -1, .45)), dict(d=(-1, -.12, .15))]
T = {      # ao: how far the baked occlusion looks, in metres
    "cu_bench": dict(ao=0.4, fn=cu_bench, dist=(20, 60, 260), views=V + [dict(d=(-.8, -1, .25), look=(-.9, -.25, .3), r=.42)]), "cu_bench3": dict(ao=0.4, fn=cu_bench3, dist=(22, 65, 280), views=V),
    "cu_butler_bench": dict(ao=0.4, fn=butler_bench, dist=(18, 55, 220), views=V), "cu_slab_bench": dict(ao=0.4, fn=slab_bench, dist=(18, 55, 260), views=V),
    "cu_wall_seat": dict(fn=wall_seat, dist=(20, 60, 260), views=V), "exedra_bench": dict(fn=exedra_bench, dist=(24, 70, 320), views=[dict(d=(-.25, -1, .42), res=(900, 600)), dict(d=(.5, -1, .3), look=(3.8, 0, .6), r=.9), dict(d=(0, -1, .1), look=(0, 3.9, .75), r=1.4, res=(900, 520))]),
    "cu_pew_s": dict(ao=0.7, fn=lambda: pew_bench(PEW[0]), dist=(22, 65, 280), views=V + [dict(d=(-1, -.6, .4), look=(-2.2, 0, .7), r=.8)]), "cu_pew_n": dict(ao=0.7, fn=lambda: pew_bench(PEW[1]), dist=(22, 65, 280), views=V),
    "goetze_bench": dict(fn=goetze_bench, dist=(22, 65, 280), views=[dict(d=(-.3, -1, .4), res=(900, 600)), dict(d=(-1, -.4, .3), look=(-2.0, 1.9, .5), r=1.), dict(d=(0, -1, .1), look=(0, 3, .75), r=1.2, res=(900, 520))]),
    "cu_strap_bench": dict(fn=strap_bench, dist=(16, 50, 220), views=V), "cu_strap_long": dict(fn=strap_long, dist=(16, 50, 220), views=V),
    "wf_bench": dict(fn=worldsfair_bench, dist=(16, 50, 220), views=V), "wf_bench_long": dict(fn=worldsfair_long, dist=(16, 50, 240), views=V),
    "rp_settee": dict(fn=settee_bench, dist=(16, 50, 220), views=V), "rp_settee_long": dict(fn=settee_long, dist=(16, 50, 240), views=V),
}
if __name__ == "__main__": L.run(T)
