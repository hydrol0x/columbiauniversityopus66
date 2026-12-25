"""Anatomy for the statues, sculpted into a sculptlib.Grid: head(), hand(), foot(), limb and torso muscles.  Lengths are metres in world space."""
from sculptlib import *
def L(p): return A(p, float)
def head(G, R, t, k, fem=0., age=0., eyes=1., ears=True, mouth=0., gaze=(0, 0), neck=True, es=1., mw=1., bl=0., deep=0., jaw=1.):
    """R: columns = figure's own left(+x), back(+y), up(+z) (the face looks along -y); t: chin point at the profile plane x=y=0; k: chin-to-crown height; es, mw: eye and mouth size; bl lowers the brow, deep sets the eyes back, jaw: its width"""
    G.local(R, t, k); e = lambda *a, **q: G.ell(*a, **q); T = lambda *a, **q: G.tube(*a, **q); S = (1, -1)
    e((0, .055, .655), (.312, .400, .345), k=.02); e((0, -.13, .665), (.250, .232, .215), k=.10)                              # cranium, forehead
    e((0, -.10, .345 + .015 * fem), (.222 - .014 * fem, .235, .30), k=.10); e((0, -.205, .285), (.160, .160, .180), k=.08)                     # face block, muzzle
    for s in S:
        e((s * .150 * jaw, -.125, .245 + .3 * (1 - jaw)), (.100, .165, .180), k=.10)                                                                                                             # cheek mass
        T([(s * .245, .045, .40), (s * (.215 - .030 * fem) * jaw, .010, .210), (s * (.125 - .02 * fem) * jaw, -.170, .095), (0, -.275, .060)], [.050, .052 - .010 * fem, .055, .060], k=.12, seg_k=.05)       # jaw
        e((s * .165, -.215, .385), (.085, .080, .075), k=.09); T([(s * .19, -.195, .400), (s * .250, -.07, .430), (s * .270, .06, .45)], [.040, .030, .022], k=.10)                # cheekbone, zygomatic arch
        T([(s * .030, -.343, .572 - bl), (s * .110, -.340, .600 + .012 * fem - bl * 1.6), (s * .195, -.282, .590 - bl), (s * .235, -.20, .545)], [.030, .032 - .008 * fem, .028 - .006 * fem, .020], k=.07 - .3 * bl, sp=3)   # brow
        e((s * .130, -.385, .500), (.078, .072, .050), k=.06, cut=True); e((s * .062, -.375, .500), (.030, .042, .042), k=.04, cut=True)                                                    # orbit
        e((s * .105, -.262, .300), (.085, .075, .10), k=.08)                                                                       # front of the cheek
    e((0, -.292, .068), (.090 - .025 * fem, .068, .066), k=.08); T([(-.05, -.372, .132), (0, -.390, .136), (.05, -.372, .132)], .012, k=.05, cut=True)             # chin, mentolabial fold
    T([(0, -.333, .590), (0, -.356, .540), (0, -.394, .455), (0, -.434, .378), (0, -.447, .348)], [.032, .029, .031, .035, .036], k=.04, seg_k=.02)                  # nose
    for s in S: T([(s * .012, -.33, .53), (s * .030, -.352, .44), (s * .042, -.368, .360)], [.022, .030, .034], k=.05); e((s * .043, -.402, .336), (.027, .037, .027), k=.02)
    e((0, -.457, .347), (.031, .024, .027), k=.03); T([(0, -.43, .320), (0, -.385, .302)], [.014, .016], k=.02)
    for s in S: e((s * .022, -.426, .313), (.012, .020, .010), k=.010, cut=True)     # nostrils
    T([(0, -.403, .296), (0, -.400, .254)], [.008, .011], k=.022, cut=True)                                                          # philtrum
    m = mouth * .5                                                                                                                     # lips
    T([(-.090 * mw, -.318, .213), (-.048 * mw, -.357, .228 + m), (-.017 * mw, -.371, .235 + m), (0, -.371, .230 + m), (.017 * mw, -.371, .235 + m), (.048 * mw, -.357, .228 + m), (.090 * mw, -.318, .213)], [.006, .014, .0165, .015, .0165, .014, .006], k=.016, sp=3)
    T([(-.080 * mw, -.322, .206), (-.043 * mw, -.356, .192 - m), (0, -.368, .188 - m), (.043 * mw, -.356, .192 - m), (.080 * mw, -.322, .206)], [.007, .017, .021, .017, .007], k=.022, sp=3)
    T([(-.086 * mw, -.334, .211), (-.050 * mw, -.380, .2095), (0, -.397, .211), (.050 * mw, -.380, .2095), (.086 * mw, -.334, .211)], [.004, .005 + m, .0055 + m, .005 + m, .004], k=.010, cut=True, sp=3)
    for s in S: T([(s * .078, -.345, .33), (s * .118, -.312, .25), (s * .122, -.28, .17)], [.003, .003 + .008 * age, .002], k=.03, cut=True, sp=3)
    if eyes:                                                                                                                              # eyeballs with lids cut to an almond opening
        for s in S:
            c = L((s * .127, -.281 + deep, .497)); r = .057 * es; G.ell(c, r, k=.004); g = L((gaze[0], 0, gaze[1])); p = c + unit(L((s * .06 + g[0], -1, .04 + g[2]))) * r
            if eyes > 1: G.ell(p, A((.021, .008, .021)) * es, k=.004, cut=True); G.ell(p + L((.007, -.001, .009)) * es, .008 * es, k=.003)
            q = r + .0105; w = G.tr(c); K = G.sc()
            def lid(P, s=s, c=c, q=q):
                x, y, z = G.inv(P); u = (x - c[0]) * s; a = np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - q; u0 = u / (.064 * es); up = .002 + .029 * es * (1 - np.abs(u0 + .1) ** 2.2) - .002 * u0; lo = -.001 - .019 * es * (1 - np.abs(u0 - .1) ** 2.4) - .002 * u0
                op = np.maximum(np.maximum(z - c[2] - up, lo - z + c[2]), np.abs(u) - .062 * es); return np.maximum(np.maximum(a, -np.maximum(op, y - c[1])), y - c[1] + .012) * K
            e2 = np.full(3, (q + .01) * K); G.apply(w - e2, w + e2, .014 * K, lid)
            arc = [(s * (.127 + x * es), -.281 + deep - es * math.sqrt(max(0, .0046 - x * x * .75 - z * z)), .497 + z * es) for x, z in [(-.058, .006), (-.03, .036), (.005, .043), (.04, .034), (.064, .008)]]; G.tube(arc, [.003, .006, .007, .006, .003], k=.012, cut=True, sp=3)
            G.tube([(s * .07, -.330 + deep, .464), (s * .125, -.340 + deep, .436), (s * .170, -.312 + deep, .454)], [.001, .001 + .008 * age, .001], k=.02, cut=True, sp=3)
    if ears:
        for s in S:
            Re = rot((0, 0, 1), s * 22) @ rot((1, 0, 0), -10); c = L((s * .305, .065, .455)); G.ell(c, (.020, .060, .105), k=.018, R=Re); G.ell(c + L((s * .018, -.005, -.005)), (.016, .036, .070), k=.012, R=Re, cut=True)
            G.tube([c + Re @ L(v) for v in [(s * .012, -.045, .02), (s * .018, -.030, .085), (s * .020, .020, .100), (s * .018, .055, .050), (s * .014, .040, -.030), (s * .010, .005, -.085)]], [.010, .012, .013, .012, .010, .018], k=.008, sp=3); G.ell(c + Re @ L((s * .008, -.045, -.02)), (.012, .014, .02), k=.01)
    if neck: neckmuscles(G, fem)
    G.world()
def neckmuscles(G, fem=0., drop=.42, back=.06):
    """in the head's local frame"""
    r = .185 - .028 * fem; G.tube([(0, .10, .34), (0, .105, .05), (0, .105 + back, -drop)], [r, r * .97, r * 1.10], k=.10)
    for s in (1, -1): G.tube([(s * .215, .11, .34), (s * .140, .0, .0), (s * .035, -.045 + back * .5, -drop + .04)], [.040, .038 - .008 * fem, .028], k=.09, sp=3); G.tube([(s * .10, .19, .15), (s * .16, .22, -.16), (s * .40, .22, -drop)], [.09, .095, .09], k=.16, sp=3)
    if fem < .5: G.ell((0, -.075, .0), (.035, .03, .045), k=.05)

FING = [(.092, .030, .30, 1.00), (.030, .0, .335, 1.05), (-.034, .004, .31, 1.0), (-.092, .022, .245, .88)]       # knuckle x, set-back, length, thickness
def hand(G, w, z, palm, k, curl=(.2, .2, .25, .3), spread=.0, thumb=(.4, .3), side=1, wrist=.105, fat=1.):
    """w: wrist point; z: direction the hand points; palm: direction the palm faces; k: hand length wrist-to-middle-fingertip (m)
    side: +1 left hand, -1 right hand (thumb direction = side * palm x z); curl per finger index..little 0 straight..1 fist; thumb = (abduction, curl)"""
    Z = unit(z); Yp = unit(L(palm) - Z * (L(palm) @ Z)); X = np.cross(Z, -Yp) * side; R = np.stack([X, -Yp, Z], 1); M = np.stack([X, -Yp, Z], 1); s = G
    f = lambda p: L(w) + M @ (L(p) * k); tb = lambda P, r, kk, **q: G.tube([f(p) for p in P], [x * k * fat for x in np.atleast_1d(r) * np.ones(len(P))], k=kk * k, **q); fl = (X, 1.55)
    tb([(0, 0, -.12), (0, 0, .02)], [wrist * .78, wrist * .74], .04, flat=(X, 1.25)); tb([(0, .0, .02), (.0, -.004, .20), (0, .002, .40)], [.070, .083, .068], .05, flat=(X, 1.9), sp=3)
    tb([(.075, -.040, .07), (.105, -.050, .19), (.085, -.02, .33)], [.045, .062, .03], .05, sp=3); tb([(-.09, -.035, .08), (-.098, -.035, .22), (-.085, -.015, .36)], [.040, .045, .035], .05, sp=3)
    for i, (x, back, l, th) in enumerate(FING):
        c = curl[i]; a = c * 1.25 + .05; base = L((x, .012, .455 - back)); sp = spread * (1.5 - i); r = .040 * th; p = base; P = [L((x * .85, .012, .30 - back)), p]; rr = [r * 1.05, r * 1.14]; ang = 0
        for frac, bend in ((.46, a), (.30, a * 1.25), (.24, a * .8)): ang += bend; d = L((math.sin(sp) * math.cos(ang * .5), -math.sin(ang), math.cos(ang))); d = unit(d); p = p + d * l * frac; P.append(p); rr.append(r * (1.0 if frac > .4 else .93 if frac > .28 else .74))
        tb(P, rr, .018); tb([P[1] + L((0, .012, 0)), P[1] + L((0, .012, .004))], r * 1.05, .02); tb([P[2] + L((0, .004, 0)), P[2] * .98 + P[3] * .02], r * 1.04, .015)
        for j in range(4): mid = P[-2] * .35 + P[-1] * .65; 
    ab, cu = thumb; p0 = L((.085, -.03, .08)); d1 = unit(L((.55 + ab * .7, -.35 - cu * .4, .80 - ab * .2))); d2 = unit(d1 + L((-.10 - .3 * cu, -.35 * cu, .35))); d3 = unit(d2 + L((-.35 * cu - .1, -.35 * cu, .20))); p1 = p0 + d1 * .20; p2 = p1 + d2 * .165; p3 = p2 + d3 * .115; tb([p0, p1, p2, p3], [.055, .047, .044, .034], .03); return [f(p) for p in (p1, p2, p3)]

def foot(G, ankle, toe, k, side=1, sandal=False, up=(0, 0, 1)):
    """bare foot: ankle joint centre, point under the big toe tip, k = foot length"""
    a = L(ankle); t = L(toe); u = unit(up); f = t - a; h = f @ u; fw = unit(f - u * h); lat = np.cross(fw, u) * side; g = a + u * h; P = lambda x, y, z: g + lat * x * k + fw * y * k + u * z * k                      # x + = outer side, y forward from the ankle, z height
    tb = lambda pts, r, kk, **q: G.tube([P(*p) for p in pts], [x * k for x in np.atleast_1d(r) * np.ones(len(pts))], k=kk * k, **q); H = -h / k
    tb([(0, 0, H), (0, .10, H * .72), (-.02, .33, .15), (-.03, .52, .085)], [.125, .135, .110, .075], .06, sp=3, flat=(lat, 1.25)); tb([(0, -.17, .11), (.0, -.10, .10)], [.105, .11], .06); tb([(.07, -.05, .06), (.12, .25, .055), (.12, .48, .055)], [.065, .055, .055], .05); tb([(-.09, .35, .07), (-.10, .50, .075)], [.05, .07], .05)
    tb([(.10, .0, H * .9), (.105, .0, H * .88)], .05, .04); tb([(-.095, .02, H * .97), (-.10, .02, H * .95)], .05, .04)
    for i, (x, y, l, r) in enumerate([(-.105, .55, .175, .056), (-.035, .57, .175, .036), (.025, .555, .155, .034), (.080, .525, .135, .033), (.130, .48, .115, .034)]): tb([(x, y - .06, r + .035), (x, y + l * .45, r + .035), (x, y + l, r)], [r * .95, r * .98, r * .95], .02)
def shoe(G, ankle, toe, k, side=1, buckle=True, up=(0, 0, 1)):
    """18th-century buckled shoe"""
    a = L(ankle); t = L(toe); u = unit(up); f = t - a; h = f @ u; fw = unit(f - u * h); lat = np.cross(fw, u) * side; g = a + u * h; P = lambda x, y, z: g + lat * x * k + fw * y * k + u * z * k; R = np.stack([lat * side, fw, u], 1)
    tb = lambda pts, r, kk, **q: G.tube([P(*p) for p in pts], [x * k for x in np.atleast_1d(r) * np.ones(len(pts))], k=kk * k, **q); H = -h / k
    tb([(0, 0, H), (0, .05, H * .75), (-.01, .30, .17), (-.03, .52, .11), (-.03, .70, .085)], [.115, .135, .125, .105, .065], .05, sp=3, flat=(lat, 1.25)); tb([(0, -.17, .13), (0, -.08, .13)], [.10, .115], .05); G.box(P(0, -.14, .035), (.105 * k, .095 * k, .035 * k), .02 * k, .01 * k, R=R); tb([(0, .12, .035), (-.02, .45, .03), (-.03, .70, .035)], [.05, .045, .03], .015, flat=(lat, 3.0), sp=3)
    if buckle: G.box(P(-.005, .30, .305), (.085 * k, .055 * k, .018 * k), .01 * k, .01 * k, R=R @ rot((1, 0, 0), -28)); G.box(P(-.005, .305, .318), (.055 * k, .03 * k, .02 * k), .008 * k, .006 * k, R=R @ rot((1, 0, 0), -28), cut=True)

SOFT = [1.]                                                                       # lower = harder muscle definition
def limb(G, a, b, muscles, up, k=.03, rad=None):
    """muscles: list of (t0, side, front, t1, side, front, r0, rm, r1) bellies along the bone a->b; up = front direction. Units: fractions of the bone length"""
    a, b, up = L(a), L(b), L(up); ax = b - a; ln = np.linalg.norm(ax); z = ax / ln; f = unit(up - z * (up @ z)); s = np.cross(z, f)
    for t0, s0, f0, t1, s1, f1, r0, rm, r1 in muscles: p0 = a + ax * t0 + (s * s0 + f * f0) * ln; p1 = a + ax * t1 + (s * s1 + f * f1) * ln; m = (p0 + p1) / 2; G.tube([p0, lerp(p0, p1, .3), lerp(p0, p1, .6), p1], A([r0, rm, rm * .92, r1]) * ln, k=k * ln / .4 * SOFT[0], sp=3)
def arm(G, sh, el, wr, m=1., inner=(0, 0, 1), fore=None):
    """bare arm; inner = side of the elbow crease; m = muscularity"""
    q = .55 + .45 * m; limb(G, sh, el, [(-.02, 0, 0, 1.0, 0, 0, .165 * q, .135 * q, .125), (.12, .0, .075, .92, 0, .035, .07, .125 * q, .05), (.05, 0, -.08, .90, 0, -.05, .09, .125 * q, .07), (-.06, .05, 0, .48, .06, .02, .15 * q, .175 * q, .05)], inner, .03)
    limb(G, el, wr, [(0, 0, 0, 1., 0, 0, .125, .125 * (.8 + .2 * m), .095), (-.10, .07, .02, .62, .035, .02, .075, .115 * q, .045), (-.02, -.06, .02, .60, -.03, .01, .08, .105 * q, .045), (.0, 0, -.06, .5, 0, -.03, .08, .08, .04)], fore if fore is not None else inner, .03)
def leg(G, hip, kn, an, front, m=1.):
    q = .6 + .4 * m; limb(G, hip, kn, [(0, 0, 0, 1., 0, 0, .185, .15 * q, .115), (.05, .04, .07, .90, .02, .05, .10, .145 * q, .06), (.10, .10, .02, .88, .055, .03, .10, .125 * q, .045), (.15, -.09, .02, .93, -.055, .035, .12, .115 * q, .055), (.05, .02, -.09, .92, .045, -.045, .13, .125 * q, .04), (.05, -.05, -.09, .92, -.045, -.045, .12, .11 * q, .04)], front, .03)
    G.ell(L(kn) + unit(front) * .03 * np.linalg.norm(L(kn) - hip), .115 * np.linalg.norm(L(kn) - hip), k=.03); limb(G, kn, an, [(0, 0, 0, 1., 0, 0, .125, .10, .082), (.02, 0, .035, .85, 0, .035, .07, .062, .045), (.05, .05, -.06, .62, .025, -.045, .09, .125 * q, .04), (.05, -.05, -.06, .66, -.025, -.045, .09, .125 * q, .04), (.05, .06, .02, .7, .04, .0, .06, .07 * q, .035)], front, .025)
def torso(G, pelvis, chest, neckb, shl, shr, hipl, hipr, front, m=1.):
    """muscular male trunk. pelvis, chest (sternum height, centre), neck base; shoulders and hips; front = chest normal"""
    p, c, n = L(pelvis), L(chest), L(neckb); fr = unit(front); S = L(shl) - L(shr); W = np.linalg.norm(S); lat = S / W; u = unit(c - p); Rm = frame(u, lat); fwd = -Rm[:, 1] if (-Rm[:, 1]) @ fr > 0 else Rm[:, 1]; bk = -fwd; H = np.linalg.norm(c - p); q = .6 + .4 * m; R = np.stack([lat, bk, np.cross(lat, bk)], 1)
    G.ell(c + u * W * .02, (W * .40, W * .27, W * .40), k=.10 * W, R=R); G.tube([p, lerp(p, c, .45), c], [W * .27, W * .245, W * .28], k=.12 * W, flat=(lat, 1.35)); G.tube([L(hipl), p, L(hipr)], W * .24, k=.1 * W); G.tube([c + u * W * .22, n], [W * .20, W * .15], k=.15 * W, flat=(lat, 1.3))
    for s, sh, hp in ((1, L(shl), L(hipl)), (-1, L(shr), L(hipr))):
        G.ell(c + lat * s * W * .19 + fwd * W * .20 + u * W * .10, (W * .215, W * .10 * q, W * .15), k=.05 * W, R=R); G.ell(sh, W * .135 * q, k=.08 * W); G.tube([n + bk * W * .03, lerp(n, sh, .5) + bk * W * .04 + u * W * .03, sh + u * W * .05], [W * .11, W * .10, W * .08], k=.08 * W)
        G.tube([c + lat * s * W * .37 + bk * W * .08 + u * W * .08, lerp(p, c, .55) + lat * s * W * .27 + bk * W * .08, lerp(p, c, .15) + lat * s * W * .15 + bk * W * .12], [W * .13 * q, W * .11, W * .05], k=.07 * W, sp=3); G.tube([c + bk * W * .20 + lat * s * W * .09 + u * W * .2, p + bk * W * .17 + lat * s * W * .08], [W * .08, W * .075], k=.06 * W); G.ell(c + lat * s * W * .20 + bk * W * .20 + u * W * .10, (W * .15, W * .07, W * .20), k=.07 * W, R=R)
        G.tube([lerp(p, c, .62) + lat * s * W * .30 + fwd * W * .05, p + lat * s * W * .27 + fwd * W * .03 + u * W * .10], [W * .07, W * .10], k=.07 * W); G.ell(hp + bk * W * .20 - u * W * .02, (W * .20, W * .19, W * .20), k=.08 * W, R=R)
        for i, t in enumerate((.30, .50, .70)): G.ell(lerp(p, c, t) + fwd * W * (.225 + .015 * i) + lat * s * W * .072, (W * .070, W * .045 * q, H * .085), k=.03 * W, R=R)
