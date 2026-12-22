# ---- Rodin, The Thinker (this cast 1930), before Philosophy Hall -----------------------------------------------------------------------------------
def thinker_colour(P, N, A):
    """black-brown bronze, greenish grey where the rain runs over head, shoulders and knees, rubbed brown on the shins and the hanging hand (alumni film, 2:36 to 3:02)"""
    up = N[:, 2]; h1 = hollow(P, .016); h2 = hollow(P, .05); n = fbm(P, 3.4, 4); v = fbm(P, (30, 30, 3.4), 2, 5); c = mix(rgb(58, 60, 56), rgb(84, 84, 74), (n - .32) * 2.2); c = mix(c, rgb(96, 108, 100), np.clip(up * .9 - .15 + (v - .5) * 1.6, 0, .62)); c = mix(c, rgb(112, 98, 76), np.clip(-h1 * .9 - h2 * .5 - .08, 0, .45)); c = mix(c, rgb(38, 38, 36), np.clip((v - .53) * 6, 0, .6) * (1 - np.abs(up)))
    rock = np.clip((P[:, 1] - .02) / .1, 0, 1) * (P[:, 2] < THZ + .86) + (P[:, 2] < THZ + .20); c = mix(c, mix(rgb(52, 58, 54), rgb(88, 98, 88), (fbm(P, 7, 3, 8) - .3) * 2.2), np.clip(rock, 0, 1) * .8); return mix(c, rgb(24, 25, 25), np.clip(1.05 - A * 1.3 + h1 * .7, 0, .85))
THZ = 1.39
def thinker_volume(h=.0085):
    from figurelib import torso, limb, leg, arm, foot, hand, head, SOFT
    G = Vol((-.62, -.98, -.02), (.62, .90, 1.92), h); SOFT[0] = .50; X = lambda *p: V(*p)
    pel, che, nec = X(.0, .17, .98), X(.02, -.02, 1.37), X(.02, -.20, 1.585); shL, shR = X(.285, -.05, 1.535), X(-.235, -.185, 1.485); hipL, hipR = X(.135, .10, .93), X(-.145, .10, .92)
    knL, anL = X(.170, -.46, .985), X(.120, -.10, .47); knR, anR = X(-.260, -.565, .845), X(-.200, -.375, .335); elR, wrR = X(.125, -.40, 1.170), X(.045, -.485, 1.420); elL, wrL = X(.345, -.225, 1.185), X(.165, -.520, 1.075)
    # rock: seat, long slope behind, draped with a cloth, ledges under the feet
    G.box((.02, .24, .42), (.31, .24, .42), .10, .06, R=rot((0, 0, 1), 6)); G.tube([(0, .30, .70), (.02, .48, .42), (.03, .62, .12), (.03, .68, .0)], [.24, .26, .22, .16], .14, flat=((1, 0, 0), 1.45)); G.ell((-.02, -.05, .06), (.47, .60, .17), .08); G.ell((.02, .30, .05), (.46, .54, .20), .10); G.box((.10, -.20, .17), (.17, .22, .13), .06, .08); G.ell((-.20, -.42, .07), (.21, .26, .10), .06)
    rs = np.random.RandomState(11)
    for i in range(17): a = rs.uniform(-.2, 1.2) * PI; x = .33 * math.cos(a); y = .28 + .34 * math.sin(a); G.tube([(x * .8, .24 + (y - .24) * .55, .84), (x * 1.0, y, rs.uniform(.50, .66)), (x * 1.22 + rs.uniform(-.05, .05), y + .16 * math.sin(a), rs.uniform(.22, .36)), (x * 1.30, y + .28 * math.sin(a), .06)], A([.014, .032, .036, .020]) * rs.uniform(.7, 1.4), .035, sp=4)
    G.rough(.013, 9, 3, hi=(.62, .90, .90), lo=(-.62, -.98, 0)); G.rough(.006, 24, 4, hi=(.62, .90, .90), lo=(-.62, -.98, 0)); G.box((0, 0, -.06), (2, 2, .06), 0, .004, cut=True)
    # trunk: heavy, bent forward and turned, the back one great arch
    torso(G, pel, che, nec, shL, shR, hipL, hipR, (.03, -.80, -.60), 1.35); G.tube([(0, .235, .93), (0, .275, 1.12), (.005, .205, 1.33), (.015, .055, 1.50), (.02, -.10, 1.60)], [.145, .125, .125, .120, .105], .10, flat=((1, 0, 0), 1.75), sp=3)
    for s, sh in ((1, shL), (-1, shR)):
        G.tube([(s * .055, .300, 1.02), (s * .060, .305, 1.18), (s * .062, .220, 1.38), (s * .060, .080, 1.53)], [.030, .040, .040, .030], .022, sp=3); G.ell(sh * .62 + V(s * .04, .155, .515), (.085, .060, .120), .025, rot((1, 0, 0), 32)); G.ell(sh * .80 + V(s * .015, .10, .285), (.095, .075, .085), .03)          # back muscles, shoulder blades
        G.tube([sh + V(-s * .02, .06, -.03), (s * .235, .13, 1.30), (s * .205, .205, 1.14), (s * .13, .245, 1.00)], [.050, .060, .050, .028], .022, sp=3); G.ell(sh + V(s * .010, -.015, -.010), (.092, .098, .105), .02)          # broad back, deltoid
        for i in range(5): z = 1.13 + .046 * i; G.tube([(s * .215, .150 - .02 * i, z + .02), (s * .225, .06 - .02 * i, z - .015), (s * .185, -.035 - .02 * i, z - .045)], [.008, .014, .007], .012, sp=3)                         # ribs in the flank
        G.ell(sh * .45 + V(.0, -.10, .735), (.105, .055, .085), .02, rot((1, 0, 0), 30))                                                                                                                                                       # breast
    G.tube([(0, .335, 1.0), (0, .325, 1.2), (.008, .235, 1.40), (.018, .07, 1.56)], [.010, .012, .012, .008], .02, True, sp=3)                                                                                                                # furrow of the spine
    for i in range(3): G.tube([(-.15, -.03 - .025 * i, 1.05 + .055 * i), (0, -.10 - .028 * i, 1.035 + .055 * i), (.15, -.03 - .025 * i, 1.05 + .055 * i)], [.018, .026, .018], .015, sp=3)                                                     # folds of the belly
    leg(G, hipL, knL, anL, (0, -.35, 1), 1.30); leg(G, hipR, knR, anR, (0, -.4, 1), 1.30)
    for kn, an, s in ((knL, anL, 1), (knR, anR, -1)):
        d = unit(an - kn); f = unit(V(0, -1, .15) - d * (V(0, -1, .15) @ d)); lat = np.cross(d, f); G.ell(kn + f * .030 + V(0, 0, .010), (.052, .040, .056), .015); G.tube([kn + d * .06 + f * .035, kn + d * .25 + f * .045, an - d * .05 + f * .028], [.026, .022, .016], .012)                                          # knee-cap, edge of the shin
        for q, m in ((1, 1.), (-1, .9)): G.tube([kn - f * .045 + lat * q * .030 + d * .03, kn - f * .070 + lat * q * .042 + d * .15, kn - f * .050 + lat * q * .028 + d * .30], [.036, .058 * m, .022], .012, sp=3)                                                                                                         # calf
    foot(G, anL, (.150, -.345, .225), .345, 1); foot(G, anR, (-.225, -.640, .135), .345, -1); G.ell((.13, -.05, .33), (.10, .14, .13), .05)
    for an, h2 in ((anL, V(.120, .0, .345)), (anR, V(-.195, -.29, .225))): G.tube([an + V(0, .035, .05), h2], [.026, .038], .03)                                                                                                             # tendon, heel
    arm(G, shR, elR, wrR, 1.30, inner=(-.4, -.3, .8)); arm(G, shL, elL, wrL, 1.35, inner=(-.3, -.6, .6))
    for sh, el, wr in ((shR, elR, wrR), (shL, elL, wrL)):
        d = unit(el - sh); G.ell(el - unit(wr - el) * .035 + d * .015, (.040, .040, .044), .02); u = unit(wr - el); n = unit(np.cross(d, u)); G.tube([el + n * .035 - d * .04, el + u * .08 + n * .042, el + u * .19 + n * .018], [.030, .040, .018], .014, sp=3); G.tube([el - n * .030, el + u * .10 - n * .040, el + u * .21 - n * .016], [.030, .034, .016], .014, sp=3)
    SOFT[0] = 1.; G.tube([(.02, -.10, 1.60), (.03, -.25, 1.66), (.035, -.33, 1.70)], [.120, .108, .100], .05, sp=3); [G.tube([(.02 + s * .15, -.06, 1.585), (.025 + s * .085, -.18, 1.645), (.03 + s * .075, -.31, 1.70)], [.045, .050, .045], .03, sp=3) for s in (1, -1)]                                                 # bull neck
    return G, (nec, wrR, wrL)
def thinker_head(h=.0040):
    from figurelib import head
    hd = V(.040, -.590, 1.530); Rh = rot((0, 0, 1), 5) @ rot((0, 1, 0), 3) @ rot((1, 0, 0), 36); k = .325; H = Vol(hd + V(-.23, -.22, -.12), hd + V(.23, .42, .42), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.045, deep=.02, neck=False, jaw=1.06); H.local(Rh, hd, k)
    for s in (1, -1): H.tube([(s * .02, -.350, .565), (s * .10, -.362, .575), (s * .19, -.310, .560), (s * .245, -.21, .52)], [.022, .032, .030, .016], .02, sp=3); H.tube([(s * .035, -.350, .640), (s * .12, -.335, .655), (s * .20, -.27, .640)], [.008, .013, .008], .02, sp=3)                          # knotted brow
    H.ell((0, .09, .700), (.322, .400, .318), .012); H.tube([(.25, -.14, .74), (.16, -.255, .80), (0, -.300, .82), (-.16, -.255, .80), (-.25, -.14, .74)], [.020, .026, .026, .026, .020], .015, sp=3)                                          # short hair lying on the skull like a cap, its edge over the forehead
    rs = np.random.RandomState(7)
    for i in range(110):
        a = rs.uniform(-PI, PI); e = rs.uniform(-.35, 1.45); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = V(0, .09, .70) + d * V(.325, .402, .320)
        if p[1] < -.10 and p[2] < .80 or p[1] < .10 and p[2] < .60 or p[2] < .40: continue
        f = V(d[0] * .3, 0, 0) + (V(0, -1, .25) if p[1] < .05 else V(0, .5, -1)); f -= d * (f @ d); f = unit(f); H.tube([p - f * .055, p + d * .010, p + f * .06], [.012, .020, .008], .012, sp=3)
    H.tube([(0, .12, .30), (0, .20, .05), (0, .28, -.15)], [.27, .29, .31], .06); H.world(); return H, hd
def thinker(shot=None):
    """heroic seated nude, 1.86 m with its rock (Musee Rodin gives 1.89 x .98 x 1.40 for the large model), on a plain granite block"""
    from figurelib import hand
    reset(); GRIDS.clear(); MARK.clear(); G, (nec, wrR, wrL) = thinker_volume(.0075); H, hd = thinker_head(); a = mark("BRONZE", 1, thinker_colour); o = [[], [], []]
    M1 = Vol(wrR - .26, wrR + .26, .0048); hand(M1, wrR, (-.05, -.60, .55), (-.05, .70, .55), .250, (1.0, 1.05, 1.1, 1.1), .02, (.2, .7), -1, wrist=.125, fat=1.22); M2 = Vol(wrL - .28, wrL + .28, .0048); hand(M2, wrL, (-.42, -.45, -.70), (-.15, .55, -.55), .262, (.30, .38, .42, .5), .05, (.3, .25), 1, wrist=.125, fat=1.22)
    for g, n, q, w in ((G, "body", [27000, 7000, 1500], None), (H, "head", [6500, 1500, 300], lambda p: .2 + .4 * (p[:, 1] < hd[1] + .10)), (M1, "hr", [2600, 600, 120], None), (M2, "hl", [2600, 600, 120], None)):
        g.rough(.0016, 40, 5); g.f = redist(g.f, g.h); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q, weight=w) if w else g.mesh(n, a, q))]
    import mathutils; [m.data.transform(mathutils.Matrix.Translation((0, 0, THZ))) for l in o for m in l]; GRIDS.append(H); GRIDS.append(G)
    for g in GRIDS: g.lo = g.lo + V(0, 0, THZ)
    st = mat("GRANITE", (240, 222, 206))
    for i in range(3): b = Build(); b.mat(st).rect([(.10, -.3), (.10, .16), (.08, .18), (.0, .19), (0, .60), (0, 1.0), (0, 1.375), (-.015, 1.39)][:: 1 if i < 2 else 7], .60, .84); o[i].append(b.obj("block", 40))
    ship2("thinker", o, (18, 55, 220), collide=True, stone=.3); return o[0]
