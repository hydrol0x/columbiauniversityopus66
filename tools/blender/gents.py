"""Alexander Hamilton (W. O. Partridge, 1908) and Thomas Jefferson (the same, 1914), modelled after the 4K films of tour, winter and summer: poses measured from two or more
directions (Jefferson: walk 1916, winter 1666, 1686; Hamilton: winter 1310, 1332, summer 2400). Feet at z = 0, 2.6 m tall, facing -y; the viewer's left is the figure's right (-x)."""
from clothlib import *
TAU = 2 * math.pi
def rag(n, a, seed): rs = np.random.RandomState(seed); p = rs.uniform(0, TAU, n); f = rs.randint(2, 13, n); return lambda th: a * sum(np.sin(th * f[i] + p[i]) for i in range(n)) / n ** .5       # uneven edge of a hem
def creases(G, lines, r=.012, k=.018):
    """soft raised folds or, with a negative radius, grooves: lists of points, thin at both ends"""
    for q in lines: s = 1; w = r; (isinstance(q[-1], (int, float)) and (w := q[-1])); p = [a for a in q if not isinstance(a, (int, float))]; n = len(p); e = np.array([.35] + [1.] * (n - 2) + [.35]); G.tube(p, abs(w) * e, k, cut=w < 0, sp=5)
def limbs(G, W, br):
    """breeches buttoned under the knee, stockings, buckled shoes"""
    for s, (hp, kn, an, toe, fr) in ((-1, W["R"]), (1, W["L"])):
        hp, kn, an = V(*hp), V(*kn), V(*an); fr = unit(V(*fr)); leg(G, hp, kn, an, fr, .85); wrap(G, hp, lerp(hp, kn, 1.04), (.156, .118, .086), .005, 3.2, fr, (.5, 1.3), 3 + s, .03, .7); u = unit(an - kn); o = np.cross(u, fr) * s
        G.tube([kn + u * .035 - o * .02, kn + u * .035 + o * .02], .079, .005, flat=(fr, 1.10)); G.tube([lerp(kn, an, .12), lerp(kn, an, .16)], .076, .012); G.box(kn + u * .035 + o * .090, (.008, .022, .018), .004, .004)
        creases(G, [[lerp(hp, kn, t) + fr * .10 * (1.2 - t) + o * a, lerp(hp, kn, t + .12) + fr * (.125 - .04 * t), lerp(hp, kn, t + .20) + fr * .085 - o * .06] for t, a in ((.30, .09), (.52, .08), (.72, .06))], .009, .022)
        shoe(G, an, V(*toe), W.get('shoe', .43), s)
def dress(G, p):
    """waistcoat and coat; p: numbers of the figure"""
    body = [(1.16, 0, .01, .240, .180), (1.36, 0, .005, .232, .176), (1.58, 0, .0, .205, .158), (1.80, 0, -.012, .230, .172), (1.99, 0, .005, .222, .145), (2.09, 0, .03, .155, .105), (2.20, 0, .04, .09, .085)]; sh = p["lean"]; body = [(z, x + sh(z)[0], y + sh(z)[1], a, b) for z, x, y, a, b in body]
    cloth(G, body[1:], lambda th, z: .006 * np.sin(z * 34 + 1.5 * np.cos(th * 2)) * np.exp(-((z - 1.55) / .10) ** 2)); low = [(z, x, y, a + .008, b + .010) for z, x, y, a, b in body[:4]]
    if p.get('low', True): cloth(G, low, None, lambda z: (np.clip((1.45 - z) * 1.5, 0, 2), np.full_like(z, 1.9)), .05, lambda th: .10 * np.clip(np.abs(np.abs(th) - .45) / .5, 0, 1.2))
    if p.get('low', True): edge(G, [(z, x, y, a + .004, b + .004) for z, x, y, a, b in low], lambda z: max(0, (1.45 - z) * 1.5) + .03, 1.20, 1.45, .0050)
    c = lambda z: sh(z); q = [V(c(z)[0], -.21 + c(z)[1], z) for z in (1.45, 1.60, 1.78, 1.96)]; pts, ok = G.hit(np.array([V(a[0], -1, a[2]) for a in q]), (0, 1, 0)); G.tube(pts, .0045, .010, cut=True, sp=3)
    for i in range(9): z = 1.40 + i * .062; h, ok = G.hit(V(c(z)[0] + .018, -1, z), (0, 1, 0)); G.ell(h[0], (.0125, .008, .0125), .002)
    for s in (1, -1) if p.get('low', True) else (): h, ok = G.hit(V(c(1.34)[0] + s * .125, -1, 1.335), (0, 1, 0)); G.box(h[0], (.058, .012, .022), .004, .004, R=rot((0, 0, 1), s * 38) @ rot((0, 1, 0), s * 6))
    coat = [(z, x + sh(z)[0] * f, y + sh(z)[1] * f, a, b) for z, x, y, a, b, f in p["coat"]]; op = p["open"]; hem = coat[0][0]; pl = p["pleats"]
    def cf(th, z):
        q = np.clip((np.abs(th) - op(z)) / .5, 0, 1); bk = np.minimum(np.abs(th - PI), np.abs(th + PI)); w = np.clip((1.42 - z) / .12, 0, 1)
        return pl(th, z) * (.30 + .70 * q) - .034 * np.exp(-(bk / .05) ** 2) * w + .010 * np.exp(-((np.abs(np.abs(th) - 2.35) / .10) ** 2)) * np.clip((z - 1.42) / .05, 0, 1) - .005 * np.exp(-((z - 1.44) / .010) ** 2) * (np.abs(th) > 1.6)       # vent, back seams, seam of the waist
    e_ = rag(5, p["rag"], 4); cloth(G, coat, cf, lambda z: (op(z), np.full_like(z, 9.)), .030, e_); edge(G, coat, lambda z: float(op(z)) + .02, hem + .02, 1.95, .0070, 20, .001)
    for s in (1, -1) if p.get('low', True) else ():                                                                                                            # flaps of the pockets, three buttons each; arm holes
        R = rot((0, 0, 1), s * 72) @ rot((0, 1, 0), s * 7); h, ok = G.hit(V(s * 1.5 + c(1.30)[0], -.40, 1.295), unit(V(-s, .27, 0))); G.box(h[0] + V(s * .004, 0, 0), (.090, .011, .034), .004, .004, R=R)
        for i in (-1, 0, 1): G.ell(h[0] + R @ V(i * .058, -.012, -.044), .0115, .003)
    lap = p["lapel"]
    if lap: cloth(G, [(z, x, y, a + .016, b + .018) for z, x, y, a, b in coat if z > 1.5], lambda th, z: .012 * np.clip((np.abs(th) - op(z)) / .5, 0, 1), lambda z: (op(z) - .02, lap(z) + op(z)), .028, k=.004)
    n = p["neck"]; cr = [(-.125, -.075, 2.045), (-.142, .03, 2.13), (-.095, .115, 2.185), (0, .145, 2.20), (.095, .115, 2.185), (.142, .03, 2.13), (.125, -.075, 2.045)]; G.tube([V(*a) + n for a in cr], [.018, .030, .036, .038, .036, .030, .018], .012, sp=4, flat=((0, 0, 1), 2.0))        # standing collar
    for i in range(p["buttons"]): z = lerp(1.15, 1.92, i / max(1, p["buttons"] - 1)); a = float(op(z)) + .13; h, ok = G.hit(V(c(z)[0] - math.sin(a), -math.cos(a), z), (math.sin(a), math.cos(a), 0)); G.ell(h[0], .0145, .003)
    G.tube([V(0, .035, 2.12) + n, V(0, .0, 2.22) + n], [.100, .090], .012); G.tube([V(-.07, -.06, 2.18) + n, V(0, -.095, 2.165) + n, V(.07, -.06, 2.18) + n], .012, .006, sp=3)
    rs = np.random.RandomState(3)
    for i in range(6): z = 2.13 - .040 * i; y = -.105 - .017 * i; w = .026 + .008 * i; G.tube([V(-w, y + .02, z + .008) + n, V(-w * .5 + rs.uniform(-.008, .008), y - .020, z - .012) + n, V(0, y - .004, z + .005) + n, V(w * .5, y - .022, z - .010) + n, V(w, y + .02, z + .008 + rs.uniform(-.01, .01)) + n], [.008, .013, .010, .013, .008], .005, sp=4)          # lace falling from the stock
def armpit(G, sh, el, wr, seed, r=(.100, .096, .092, .080, .072)):
    """sleeve cut full, folds radiating from the crook of the arm, deep turned-back cuff with its buttons, lace at the wrist"""
    sh, el, wr = V(*sh), V(*el), V(*wr); s = np.sign(sh[0]); G.tube([sh + V(-.05 * s, .0, .018), sh, lerp(sh, el, .2)], [.088, .098, .092], .06); sleeve(G, sh, el, wr, r=r, amp=.007, seed=seed, end=.86); ax = unit(wr - el); inn = unit(unit(sh - el) + unit(wr - el)); nr = unit(np.cross(unit(el - sh), ax)) if np.linalg.norm(np.cross(unit(el - sh), ax)) > .1 else V(1, 0, 0)
    for i in range(6):
        t = (i - 2.5) / 2.5; q = nr * (1 if i % 2 else -1); c0 = el + inn * .055; far = (lerp(el, sh, .20 + .32 * abs(t)) if t < 0 else lerp(el, wr, .16 + .34 * t)); G.tube([c0 + q * .050, lerp(c0, far, .5) + q * .086, far + q * .070 - inn * .055], [.006, .016, .007], .020, sp=4)
    c0, c1 = lerp(el, wr, .60), lerp(el, wr, .90); w = np.linalg.norm(c1 - c0); mid = (c0 + c1) / 2; Rm = frame(ax)
    def cuff(P): x, y, z = loc(P, mid, Rm); q = np.sqrt(x * x + y * y); a = np.arctan2(y, x); return np.maximum(np.maximum(q - (.094 - .012 * z / w + .004 * np.sin(a * 3 + seed)), .060 - q), np.abs(z) - w / 2)
    G.apply(mid - .17, mid + .17, .003, cuff); up = unit(-inn + ax * (inn @ ax))
    for i in range(3): G.ell(lerp(c0, c1, .2 + .3 * i) + up * .096, .0120, .003)
    G.tube([lerp(el, wr, .80), lerp(el, wr, .97)], [.050, .046], .004); rs = np.random.RandomState(seed)
    for i in range(13): a = i * TAU / 13; d = Rm @ V(math.cos(a), math.sin(a), 0); f = rs.uniform(.8, 1.2); G.tube([lerp(el, wr, .87) + d * .048, lerp(el, wr, .97) + d * .062 * f, lerp(el, wr, 1.04) + d * .076 * f], [.007, .012, .014], .006, sp=3)
def face(hd, R, k, tail, long=0.):
    """clean-shaven, hair drawn back from a high brow over the ears, tied behind (tail) or falling loose on the collar"""
    H = Grid(hd + V(-.21, -.25, -.12), hd + V(.21, .30, .42), .0036); head(H, R, hd, k, fem=0, age=.35, eyes=2, es=1.05, neck=False, deep=.012, jaw=1. + long); H.local(R, hd, k); H.tube([(0, .10, .34), (0, .13, -.12)], [.185, .20], .08); rs = np.random.RandomState(1); H.ell((0, .115, .69), (.300, .345, .315), .05); H.ell((0, .02, .84), (.235, .30, .165), .08)
    for s in (1, -1):
        if tail: L_ = [[(.15, -.29, .88), (.24, -.12, .95), (.29, .10, .86), (.20, .34, .58)], [(.22, -.25, .78), (.30, -.10, .82), (.33, .10, .70), (.18, .36, .48)], [(.27, -.16, .66), (.335, -.02, .68), (.34, .14, .56), (.16, .37, .38)], [(.28, -.09, .54), (.345, .02, .55), (.33, .17, .44), (.14, .37, .30)], [(.285, -.05, .42), (.335, .05, .43), (.30, .20, .34), (.12, .36, .22)]]
        else: L_ = [[(.10, -.31, .90), (.21, -.18, .99), (.31, .02, .86), (.33, .12, .60)], [(.20, -.27, .82), (.30, -.12, .84), (.36, .03, .66), (.35, .10, .40)], [(.26, -.17, .70), (.345, -.03, .68), (.375, .06, .48), (.33, .08, .22)], [(.285, -.09, .56), (.36, .03, .52), (.375, .10, .30), (.30, .10, .06)], [(.24, .22, .62), (.32, .22, .42), (.33, .20, .20), (.25, .18, -.02)], [(.12, .33, .62), (.18, .37, .40), (.20, .34, .18), (.15, .28, -.02)]]
        for i, P in enumerate(L_): lock(H, [(s * a, b, c) for a, b, c in P], [.045, .062, .060, .034], (0, .10, .60), n=5, k=.030, groove=.0065, seed=i + (7 if s > 0 else 0), wave=.05)
    if tail: H.tube([(0, .40, .42), (0, .46, .20), (0, .43, -.16)], [.10, .080, .035], .03, sp=3); H.tube([(-.09, .47, .30), (0, .50, .29), (.09, .47, .30)], [.030, .022, .030], .012, sp=3); [H.tube([(s * .02, .49, .30), (s * .12, .50, .37), (s * .15, .48, .27), (s * .03, .49, .28)], .016, .010, sp=4) for s in (1, -1)]
    for i in range(26):                                                     # the comb went back over the skull
        a = rs.uniform(-1.35, 1.35); q = abs(a); H.tube([(math.sin(a) * .20, -.33 + .12 * q, .93 - .07 * q), (math.sin(a) * .300, -.05, 1.015 - .20 * q), (math.sin(a) * .315, .24, .90 - .20 * q), (math.sin(a) * .18, .43, .62)], rs.uniform(.004, .007), .012, cut=True, sp=6)
    H.world(); return H
def jefferson(put, G):
    """stands easy, right leg forward, right hand at the lapel, the left held out palm upwards; over the left forearm his greatcoat, hanging to the calf"""
    lean = lambda z: (.012 * smooth(np.float64((z - 1.3) / .7)), -.030 * smooth(np.float64((z - 1.5) / .6)))
    limbs(G, dict(R=((-.115, -.01, 1.34), (-.085, -.235, .745), (-.145, -.185, .14), (-.265, -.545, .035), (-.25, -1, 0)), L=((.115, .02, 1.34), (.140, .045, .735), (.150, .110, .135), (.215, -.275, .035), (.15, -1, 0))), None)
    dress(G, dict(lean=lean, neck=V(.012, -.035, .0), rag=.012, buttons=7, coat=[(.76, 0, .090, .290, .215, 1), (1.02, 0, .070, .285, .215, 1), (1.32, 0, .032, .268, .200, 1), (1.58, 0, .010, .246, .188, 1), (1.82, 0, .0, .272, .198, 1), (1.99, 0, .012, .272, .172, 1), (2.09, 0, .03, .215, .130, 1), (2.16, 0, .045, .130, .105, 1)],
        open=lambda z: np.interp(z, [.8, 1.1, 1.40, 1.62, 1.86, 2.0, 2.1], [1.30, 1.15, .88, .56, .30, .34, .60]), pleats=pleats(11, lambda z: np.interp(z, [.76, 1.25, 1.50, 1.75, 2.1], [.046, .030, .010, .005, .003]), 9, .30, .8), lapel=lambda z: np.interp(z, [1.55, 1.70, 1.86, 1.98, 2.10], [.05, .42, .62, .50, .40])))
    shR, elR, wrR = (-.262, .005, 2.040), (-.395, .020, 1.615), (-.155, -.255, 1.790); shL, elL, wrL = (.275, .005, 2.045), (.425, .060, 1.655), (.345, -.215, 1.665)
    armpit(G, shR, elR, wrR, 11); armpit(G, shL, elL, wrL, 21)
    # greatcoat: an inner fall to the calf, an outer one half as long, both gathered over the forearm in heavy rolls
    fold = pleats(9, lambda z: np.interp(z, [.36, .9, 1.4, 1.6], [.060, .052, .036, .016]), 4, .7, .60, .42, .25); w2 = rag(4, .022, 7)
    cloth(G, [(.34, .400, .035, .190, .225), (.60, .400, .030, .172, .205), (1.00, .395, .020, .148, .185), (1.30, .398, -.010, .134, .172), (1.47, .400, -.045, .118, .160), (1.57, .395, -.070, .070, .115)], fold, None, None, lambda th: w2(th) + .05 * np.sin(th + .6), k=.012)
    f2 = pleats(7, lambda z: np.interp(z, [1.0, 1.5, 1.7], [.050, .034, .012]), 13, .9, .65, .40, -.5); w3 = rag(4, .040, 3)
    G.ell((.405, .035, .33), (.150, .180, .20), .015, cut=True)
    cloth(G, [(.98, .470, .050, .118, .175), (1.20, .470, .045, .116, .172), (1.42, .460, .015, .112, .160), (1.56, .440, -.015, .090, .135), (1.645, .415, -.030, .036, .080)], f2, lambda z: (np.full_like(z, .15), np.full_like(z, 3.0)), None, lambda th: w3(th) + .10 * np.cos(th), k=.014, sym=False)
    for P, r in (([(.300, -.225, 1.50), (.340, -.262, 1.615), (.425, -.210, 1.655), (.515, -.080, 1.560), (.565, .040, 1.340)], .030), ([(.330, -.160, 1.42), (.380, -.195, 1.560), (.460, -.130, 1.615), (.545, .010, 1.480), (.575, .090, 1.250)], .032), ([(.365, -.080, 1.660), (.450, -.030, 1.655), (.540, .080, 1.510), (.565, .160, 1.300)], .030), ([(.400, .040, 1.690), (.480, .090, 1.620), (.525, .180, 1.440), (.515, .215, 1.230)], .028)):
        P = [V(*a) for a in P]; n = len(P); G.tube(P, [r * .5] + [r] * (n - 2) + [r * .55], .030, sp=5)
        G.tube([lerp(P[i], P[i + 1], .5) + V(-.004, -.012, .022) for i in range(n - 1)], [.004] + [.010] * (n - 3) + [.004], .012, cut=True, sp=5)
    creases(G, [[(.27, -.150, 1.46), (.262, -.150, 1.10), (.268, -.165, .72), (.275, -.185, .40), .020], [(.36, -.195, 1.44), (.372, -.190, 1.08), (.375, -.210, .70), (.395, -.225, .39), .024], [(.47, -.165, 1.40), (.482, -.165, 1.05), (.495, -.165, .70), (.515, -.165, .40), .022], [(.545, -.02, 1.02), (.560, -.02, .72), (.580, .0, .40), .022], [(.310, -.185, 1.44), (.315, -.190, .95), (.325, -.215, .42), -.014], [(.420, -.200, 1.38), (.430, -.195, .92), (.450, -.215, .41), -.016], [(.520, -.110, 1.02), (.535, -.105, .70), (.555, -.10, .42), -.014]], .02, .022)
    hd = V(.035, -.085, 2.238); H = face(hd, rot((0, 0, 1), -6) @ rot((1, 0, 0), 15), .345, False, .04); put(G, "coat", 17000, lambda p: .25 + .35 * (p[:, 2] > 1.5)); put(H, "head", 5600, lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02))
    hands(put, ((wrR, (.62, -.10, .62), (.45, .85, -.1), -1, (.75, .85, .9, .95)), (wrL, (-.62, -.68, .12), (-.10, .10, 1.), 1, (.22, .30, .40, .50))))
def hands(put, L_):
    for wr, d, p, sd, cu in L_: wr = V(*wr); M = Grid(wr - .29, wr + .29, .0045); hand(M, wr, d, p, .268, cu, .05, (.45, .35), sd, wrist=.115, fat=1.08); put(M, "hand", 1700, None)
def hamilton(put, G):
    """a speaker: right foot forward, right hand at the breast, the left held away from the side with a roll of paper; the coat open and swinging wide"""
    lean = lambda z: (-.010 * smooth(np.float64((z - 1.3) / .7)), .0 * z)
    limbs(G, dict(R=((-.118, .0, 1.34), (-.150, -.185, .745), (-.155, -.200, .135), (-.250, -.565, .035), (-.25, -1, 0)), L=((.120, .03, 1.34), (.135, .085, .735), (.125, .205, .135), (.245, -.165, .035), (.32, -1, 0))), None)
    dress(G, dict(lean=lean, neck=V(-.005, -.010, .0), rag=.008, buttons=6, coat=[(.835, 0, .060, .420, .345, 1), (1.05, 0, .045, .362, .290, 1), (1.32, 0, .022, .292, .225, 1), (1.54, 0, .012, .244, .190, 1), (1.80, 0, .003, .270, .196, 1), (1.99, 0, .018, .275, .172, 1), (2.09, 0, .035, .215, .130, 1), (2.16, 0, .045, .130, .105, 1)],
        open=lambda z: np.interp(z, [.8, 1.1, 1.40, 1.62, 1.9, 2.08], [.50, .46, .36, .30, .24, .60]), pleats=pleats(13, lambda z: np.interp(z, [.83, 1.20, 1.44, 1.52, 2.1], [.048, .034, .012, .004, .003]), 2, .22, .8), lapel=None))
    G.tube([V(-.095, -.150, 2.045), V(-.125, -.185, 1.93), V(-.110, -.200, 1.75), V(-.080, -.195, 1.60)], [.012, .016, .013, .006], .010, sp=4, flat=((1, 0, .1), 2.4)); G.tube([V(.090, -.150, 2.055), V(.115, -.185, 1.95), V(.100, -.200, 1.78), V(.070, -.195, 1.62)], [.012, .018, .014, .006], .010, sp=4, flat=((1, 0, -.1), 2.4))            # narrow turned edges
    shR, elR, wrR = (-.268, .020, 2.045), (-.455, -.085, 1.775), (-.165, -.285, 1.865); shL, elL, wrL = (.268, .025, 2.045), (.440, .115, 1.600), (.590, .070, 1.275); armpit(G, shR, elR, wrR, 11, (.104, .102, .100, .086, .074)); armpit(G, shL, elL, wrL, 21)
    hd = V(-.005, -.040, 2.245); H = face(hd, rot((0, 0, 1), -8) @ rot((1, 0, 0), -7), .352, True); put(G, "coat", 17000, lambda p: .25 + .35 * (p[:, 2] > 1.5)); put(H, "head", 5600, lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02))
    hands(put, ((wrR, (.88, -.10, .42), (.15, 1., .05), -1, (.40, .5, .55, .6)), (wrL, (.42, -.22, -.86), (-.9, -.2, -.35), 1, (.55, .65, .70, .72))))
SIZE = (-.72, -.66, -.01), (.80, .56, 2.27)
ROLL = V(.672, -.025, 1.095), unit(V(.62, -.22, -.62))                     # paper in Hamilton's left hand: middle, direction
def hammerman(G):
    """Constantin Meunier's Marteleur, 1.91 m, resting on his tongs: head and trunk bent forward, left fist on the hip, shirt hanging over the sash, a leather apron open behind (walk 662, 682; winter 706, 726)"""
    k = .03; hip = ((-.095, .015, .93), (.100, .050, .93)); kn = ((-.125, -.130, .50), (.150, .085, .50)); an = ((-.150, -.150, .10), (.185, .205, .10)); fr = ((-.30, -1, 0), (.42, -1, 0))
    for i in (0, 1):
        h, q, a, f = V(*hip[i]), V(*kn[i]), V(*an[i]), unit(V(*fr[i])); o = V(f[1], -f[0], 0); G.tube([h, lerp(h, q, .5), q, lerp(q, a, .5), a + V(0, 0, .10)], [.116, .098, .078, .070, .066], k, sp=3); wrap(G, q, a + V(0, 0, .08), (.078, .074, .074), .008, 3.5, -f, (.6, 1.3), 5 + i, .02, .6)
        G.tube([a + V(0, 0, .12), a, a + V(0, 0, -.03)], [.060, .058, .058], .015); G.tube([a + f * .02 + V(0, 0, -.015), a + f * .11 + V(0, 0, -.022), a + f * .20 + V(0, 0, -.045), a + f * .245 + V(0, 0, -.045)], [.056, .050, .044, .026], .025, sp=3, flat=(o, 1.25)); G.tube([a - f * .055 + V(0, 0, -.082), a + f * .08 + V(0, 0, -.084), a + f * .24 + V(0, 0, -.080)], [.020, .020, .020], .006, flat=(o, 3.0))
    e_ = rag(6, .022, 5); fo = pleats(8, lambda z: np.interp(z, [.2, .6, .95], [.036, .026, .008]), 3, .35, .9, .4)
    cloth(G, [(.225, .015, -.045, .365, .275), (.45, .010, -.035, .305, .245), (.72, .005, -.010, .232, .200), (.90, .0, .010, .190, .165), (1.02, 0, .015, .172, .148)], fo, lambda z: (np.zeros_like(z), np.interp(z, [.2, .6, .9], [2.25, 2.45, 3.3])), .035, lambda th: e_(th) + .055 * np.clip(np.abs(th) - 1.2, 0, 2) - .02 * np.sin(th))          # apron
    creases(G, [[(-.12, -.165, .90), (-.02, -.205, .82), (.14, -.165, .78), .006], [(-.14, -.150, .84), (-.04, -.212, .72), (.13, -.190, .64), .006], [(.04, -.19, .88), (.03, -.230, .62), (.06, -.275, .30), .010], [(-.12, -.20, .74), (-.17, -.235, .50), (-.215, -.255, .28), .010], [(.17, -.13, .80), (.22, -.17, .55), (.27, -.18, .30), .010], [(-.03, -.225, .72), (-.06, -.270, .46), (-.07, -.300, .26), -.010]], .012, .045)
    for z, r, ph in ((.955, .026, 0), (.995, .028, 1.), (1.035, .024, 2.)): G.tube([(.176 * math.cos(a) * (1.02 if z < 1 else .99), .015 + .150 * math.sin(a), z + .012 * math.sin(a * 2 + ph)) for a in np.linspace(0, TAU, 17)], r, .012, sp=2)          # sash, wound three times
    trunk = [(1.00, .0, .005, .195, .160), (1.10, .0, -.010, .200, .165), (1.24, .0, -.040, .205, .166), (1.38, -.005, -.070, .206, .158), (1.47, -.008, -.080, .172, .126), (1.55, -.010, -.090, .105, .092)]; sh_ = pleats(10, lambda z: np.interp(z, [1.0, 1.15, 1.4, 1.5], [.020, .013, .006, .002]), 8, .5, .9, .4, .6); h_ = rag(5, .016, 9)
    cloth(G, trunk, sh_, None, None, lambda th: h_(th) + .012 * np.cos(th)); G.tube([(-.190, -.060, 1.430), (-.01, -.075, 1.50), (.190, -.055, 1.430)], [.058, .076, .058], .06, sp=3); G.tube([(-.05, .04, 1.30), (-.03, .04, 1.42), (-.01, -.02, 1.52)], [.085, .085, .070], .08, sp=3)
    creases(G, [[(-.075, -.170, 1.500), (.010, -.232, 1.36), (.050, -.225, 1.22), -.007], [(-.035, -.175, 1.500), (.035, -.238, 1.37), (.080, -.220, 1.24), .006], [(-.17, -.185, 1.38), (-.10, -.225, 1.26), (-.11, -.190, 1.08), .009], [(-.05, -.235, 1.24), (-.06, -.205, 1.12), (-.05, -.180, 1.02), .010], [(.15, -.185, 1.36), (.125, -.200, 1.22), (.13, -.170, 1.06), .012]], .016, .045)
    for sh, el, wr, r, sd in (((-.215, -.050, 1.430), (-.300, .015, 1.165), (-.268, -.105, .900), (.070, .066, .062, .063, .070), 3), ((.215, -.040, 1.430), (.420, .085, 1.265), (.262, -.045, 1.085), (.070, .066, .061, .058, .064), 6)):
        sh, el, wr = V(*sh), V(*el), V(*wr); G.tube([sh, lerp(sh, el, .3)], [.069, .069], .05); sleeve(G, sh, el, wr, r=r, amp=.004, seed=sd, end=.70); ax = unit(wr - el); c = lerp(el, wr, .70); F = frame(ax); G.tube([c + F @ V(math.cos(a) * .070, math.sin(a) * .066, .012 * math.sin(3 * a)) for a in np.linspace(0, TAU, 13)], .012, .008, sp=2); G.tube([lerp(el, wr, .55), lerp(el, wr, .85), wr], [.052, .040, .034], .006)
    wR, wL = V(-.268, -.105, .900), V(.262, -.045, 1.085); hand(G, wR, (.10, -.25, -.95), (.9, -.2, .1), .195, (.55, .65, .7, .75), .02, (.3, .5), -1, wrist=.12, fat=1.15); hand(G, wL, (-.80, -.42, -.36), (.25, .60, -.70), .215, (.35, .4, .5, .6), .06, (.5, .3), 1, wrist=.12, fat=1.25)
    for q, w in (([(-.245, -.140, .845), (-.300, -.190, .52), (-.400, -.255, .14)], (.013, .014, .015)), ([(-.232, -.150, .840), (-.325, -.215, .50), (-.418, -.290, .15)], (.011, .012, .014))): G.tube(q, w, .006, sp=3)
    c = V(-.435, -.290, .060); R = frame(unit(V(.30, -.55, .5))); G.tube([c + R @ V(math.cos(a) * .058, math.sin(a) * .070, 0) for a in np.linspace(0, TAU, 15)], .0135, .008, sp=2)          # jaws of the tongs
    hd = V(-.018, -.128, 1.530); Rh = rot((0, 0, 1), -30) @ rot((1, 0, 0), 20); head(G, Rh, hd, .270, fem=0, age=.9, eyes=1, es=.95, neck=False, deep=.02); G.tube([(-.010, -.075, 1.46), (-.015, -.100, 1.56)], [.074, .066], .03); G.local(Rh, hd, .270)
    G.ell((0, -.27, .13), (.165, .115, .16), .05); G.tube([(-.13, -.36, .275), (0, -.405, .290), (.13, -.36, .275)], [.020, .042, .020], .02, sp=3); [G.tube([(s * .25, -.10, .55), (s * .24, -.15, .30), (s * .14, -.27, .12)], [.05, .055, .06], .05, sp=3) for s in (1, -1)]          # short beard, moustache
    G.ell((0, .10, .88), (.36, .43, .27), .05)          # cap of stiff leather like a sou'wester: from the crown it widens without a break into a brim, up over the brow, down over the ears, its point thrown forward
    brim = [(0, -.80, .64), (.19, -.67, .680), (.35, -.46, .690), (.44, -.18, .620), (.46, .06, .540), (.43, .32, .570), (.27, .53, .610), (0, .60, .635)]; brim = brim + [(-x, y, z) for x, y, z in brim[-2::-1]]
    for q in np.linspace(0, 1, 11): a = math.cos(1.05 * q ** 1.25); r = .017 + .035 * q; G.tube([(x * a * (.89 + .12 * (1 - q) ** 5), (y - .06) * a * (.89 + .12 * (1 - q) ** 5) + .04, z + .015 + .345 * math.sin(1.25 * q) + .9 * (1 - a) * (.72 - z)) for x, y, z in brim], [r] * len(brim), .014 + .030 * q, sp=3)
    G.tube([(-.16, .02, 1.20), (.04, -.12, 1.20), (.22, .04, 1.16)], .022, .08, cut=True, sp=3)
    G.tube([(-.20, .36, .60), (0, .44, .46), (.20, .36, .60)], [.09, .12, .09], .06, sp=3); G.world()
