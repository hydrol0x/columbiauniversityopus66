# ---- George Grey Barnard, The Great God Pan (1899), on the lawn west of Low ------------------------------------------------------------------------
PZ = .82                                           # top of the bronze plinth above the gravel; the knee stands 1.96 m high in the lidar and in the picture
def pan_volume(h=.009):
    """stretched out on a rock on his left side, head to the viewer's right, right knee drawn up, left leg hanging over the end, a reed pipe at his lips"""
    from figurelib import torso, leg, arm, foot, SOFT
    G = Vol((-1.80, -.62, .42), (1.62, .56, 2.06), h); SOFT[0] = .55; J = {k: V(*v) for k, v in dict(pel=(-.15, .02, 1.300), che=(.36, .02, 1.405), nec=(.64, -.02, 1.500), shL=(.80, -.19, 1.265), shR=(.44, .10, 1.605), hipL=(-.22, -.10, 1.245), hipR=(-.24, .12, 1.365), knL=(-1.075, -.17, 1.335), anL=(-1.545, -.10, .800), knR=(-.865, .10, 1.860), anR=(-.740, .17, 1.160), elL=(1.345, -.12, 1.245), wrL=(1.02, .02, 1.480), elR=(-.085, -.11, 1.560), wrR=(.245, -.245, 1.600)).items()}; g = lambda *k: [J[a] for a in k]
    G.tube([(-1.34, .02, .98), (-.90, .04, 1.03), (-.30, .03, .98), (.30, .03, .97), (.90, .02, 1.02), (1.30, .02, 1.02)], [.17, .20, .17, .17, .20, .16], .10, flat=((0, 1, 0), 2.2)); G.box((.0, .0, .84), (1.38, .42, .06), .05, .05); G.ell((-1.05, .0, 1.12), (.24, .28, .13), .08); G.ell((1.15, .02, 1.08), (.24, .28, .11), .08); G.ell((-.62, .16, 1.05), (.30, .24, .17), .08)
    rs = np.random.RandomState(5)
    for i in range(60): x = rs.uniform(-1.35, 1.35); s = rs.choice([-1, 1]); G.ell((x, s * rs.uniform(.30, .42), rs.uniform(.86, 1.05)), (rs.uniform(.05, .13), .06, rs.uniform(.03, .07)), .03, rot((0, 1, 0), rs.uniform(-30, 30)))
    G.f = redist(G.f, G.h); G.rough(.022, 8, 3); G.rough(.010, 24, 4); G.box((0, 0, PZ - .25), (3, 3, .25), 0, .004, cut=True); G.f = redist(G.f, G.h)
    torso(G, *g("pel", "che", "nec", "shL", "shR", "hipL", "hipR"), (-.05, -.84, .54), 1.15); G.ell((.28, -.02, 1.33), (.30, .20, .19), .10); G.tube([(.60, .02, 1.50), (.70, -.02, 1.58), (.735, -.03, 1.66)], [.14, .13, .12], .08)
    leg(G, *g("hipL", "knL", "anL"), (-.3, -.35, 1), 1.1); leg(G, *g("hipR", "knR", "anR"), (-.8, -.1, .8), 1.1)
    for kn, an, f in ((J["knL"], J["anL"], V(-.8, -.1, .6)), (J["knR"], J["anR"], V(-.9, 0, .5))): G.ell(kn + f * .04, (.060, .058, .060), .03); d = unit(an - kn); G.tube([kn + d * .08 + f * .045, kn + d * .30 + f * .045, an - d * .06 + f * .030], [.028, .024, .018], .02)
    foot(G, J["anL"], (-1.70, -.14, .50), .40, 1, up=(.55, 0, .83)); foot(G, J["anR"], (-.98, .16, 1.02), .40, -1)
    arm(G, *g("shL", "elL", "wrL"), 1.15, inner=(-.5, .2, .8)); arm(G, *g("shR", "elR", "wrR"), 1.15, inner=(.8, -.4, .2)); [G.tube([a, lerp(a, b, .3), lerp(a, b, .7), b], r, .03) for a, b, r in ((J["elL"], J["wrL"], [.066, .076, .058, .046]), (J["elR"], J["wrR"], [.066, .074, .058, .046]), (J["shL"], J["elL"], [.10, .098, .085, .070]), (J["shR"], J["elR"], [.10, .098, .085, .070]))]
    G.f = redist(G.f, G.h); lo = smooth((1.10 - (G.lo[2] + G.h * np.arange(G.n[2]))) / .08)[None, None].astype(np.float32); G.f = G.f + (gsmooth(np.clip(G.f, -.1, .1), .008 / G.h) - G.f) * (np.abs(G.f) < .06) * (1 - lo * .9); SOFT[0] = 1.; G.f = redist(G.f, G.h); G.rough(.0035, 13, 3); return G
def pan_head(h=.0052):
    """broad laughing face bent over the pipe, flat nose, goat's ears, stub horns in a crown of rolled locks, the beard running down over the breast in long wet strands"""
    from figurelib import head
    hd = V(.690, -.155, 1.520); Rh = rot((0, 1, 0), 9) @ rot((0, 0, 1), -10) @ rot((1, 0, 0), 14); k = .385; H = Vol(V(.22, -.56, .98), V(1.10, .30, 2.10), h); head(H, Rh, hd, k, fem=0, age=1., eyes=1, es=.95, bl=.03, deep=.015, neck=False, ears=False, jaw=1.12); H.local(Rh, hd, k); rs = np.random.RandomState(3)
    H.ell((0, -.395, .355), (.075, .050, .038), .03); [H.tube([(s * .03, -.350, .640), (s * .12, -.340, .665), (s * .20, -.27, .640)], [.010, .018, .010], .03, sp=3) for s in (1, -1)]                               # broad nose, wrinkled forehead
    for s, pts in ((-1, [(.27, .02, .56), (.42, -.03, .60), (.60, -.02, .54), (.78, .0, .43)]), (1, [(.27, .04, .56), (.36, .02, .72), (.43, .04, .92), (.47, .05, 1.12)])): P = [(s * x, y, z) for x, y, z in pts]; fl = (0, 0, 1) if s < 0 else (1, .2, 0); H.tube(P, [.050, .085, .072, .012], .02, flat=(fl, 1.7) if s < 0 else ((0, 1, 0), 1.4), sp=4); H.tube([(x + (0 if s < 0 else -.055), y - .070, z + (0 if s < 0 else 0)) for x, y, z in P], [.018, .045, .036, .004], .012, True, sp=4)
    def lock(p, q, n, r, sw, k_=.012):
        p, q = V(*p), V(*q); a = q - p; ln = np.linalg.norm(a); u = unit(np.cross(a, rs.randn(3))); v = np.cross(unit(a), u); t = np.linspace(0, 1, n); ph = rs.uniform(0, 6.28); w = rs.uniform(1.6, 3.0); P = [p + a * x + (u * math.sin(ph + w * 3.1 * x) + v * math.cos(ph + w * 3.1 * x)) * sw * (.3 + .7 * x) for x in t]; H.tube(P, [r * (.7 + .5 * math.sin(3.14 * min(1, x * 1.15 + .1))) * (1 - .75 * max(0, x - .6) / .4) for x in t], k_, sp=3)
    for i in range(150):                                                                                                                                                                                                    # hair
        a = rs.uniform(-PI, PI); e = rs.uniform(-.35, 1.45); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); p = V(0, .08, .66) + d * V(.300, .380, .335)
        if p[1] < -.12 and p[2] < .84 or p[1] < .12 and p[2] < .50: continue
        f = V(d[0] * .6, 0, .8) + rs.randn(3) * .35; q = p + d * rs.uniform(.05, .10) + (f - d * (f @ d)) * .13; lock(p - d * .02, q, 6, .030, .035, .010)
    for s in (1, -1):
        c = V(s * .115, -.235, .955); H.tube([c + V(.055 * math.cos(q) * (1 - q / 16), -.045 - .004 * q, .055 * math.sin(q) * (1 - q / 16)) for q in np.linspace(0, 9, 14)], np.linspace(.034, .018, 14), .008, sp=3); H.tube([c + V(0, .10, -.10), c + V(0, .0, 0)], [.06, .05], .03)                          # two rolled locks over the forehead, where the horns are
        for i in range(16): z = rs.uniform(.12, .62); lock((s * .275, rs.uniform(-.05, .10), z + .05), (s * rs.uniform(.33, .40), rs.uniform(-.06, .10), z - .12), 6, .034, .035, .012)                                    # whiskers
        for i in range(9): lock((s * rs.uniform(.02, .06), -.385, .275), (s * rs.uniform(.20, .30), rs.uniform(-.33, -.25), rs.uniform(.02, .14)), 7, .026, .022, .010)                                                        # moustache
    H.world(); T = lambda x, y, z: (x, y, z)
    for i in range(120):                                                                                                                                                                                                   # beard, falling straight, gathered in two tails
        s = -1 if i % 2 else 1; x0 = .690 + rs.uniform(-.085, .10); y0 = -.27 + rs.uniform(-.02, .05); xe = .690 + s * rs.uniform(.03, .10) - .02; ze = rs.uniform(1.04, 1.30); lock((x0, y0, 1.56 - abs(x0 - .69) * .1), (xe, rs.uniform(-.34, -.26), ze), 9, rs.uniform(.011, .017), rs.uniform(.008, .020), .007)
    for s in (1, -1): H.tube([(.690 + s * .03, -.24, 1.50), (.685 + s * .06, -.27, 1.30), (.675 + s * .065, -.275, 1.10)], [.060, .046, .022], .02, sp=3)
    H.tube([(.30, -.360, 1.475), (.50, -.352, 1.488), (.72, -.335, 1.500)], [.0135, .0135, .0135], .002); [H.ell((x, -.374, 1.480 + (x - .3) * .06), (.006, .006, .006), .002, None, True) for x in np.linspace(.34, .62, 6)]                    # reed pipe
    H.f = redist(H.f, H.h); return H
def pan_hands(h=.0055):
    from figurelib import hand
    wR, wL = V(.245, -.245, 1.600), V(1.02, .02, 1.480); A1 = Vol(wR - .32, wR + .32, h); hand(A1, wR, (.80, -.38, -.46), (-.30, .10, -.95), .33, (.45, .55, .60, .50), .10, (.5, .3), -1, wrist=.12, fat=1.15); A2 = Vol(wL - .32, wL + .32, h); hand(A2, wL, (-.80, -.45, -.40), (-.10, -.50, -.85), .32, (.75, .9, 1.0, 1.0), .05, (.4, .4), 1, wrist=.12, fat=1.15); return A1, A2
def pan_mask(h=.006):
    M = Vol((-.16, -.14, -.16), (.16, .04, .16), h); rs = np.random.RandomState(2)
    for r0, n, w in ((.108, 15, .021), (.088, 13, .020)):
        for i in range(n): a = 2 * PI * (i + rs.uniform(-.2, .2)) / n; d = V(math.sin(a), 0, math.cos(a)); M.tube([d * r0 * .55 + V(0, -.030, 0), d * r0 * .85 + V(0, -.045, 0), d * r0 * 1.12 + V(.016 * math.cos(a), -.022, -.016 * math.sin(a))], [w, w * .95, w * .5], .008, sp=3)
    M.ell((0, -.03, .0), (.072, .050, .078), .02); M.ell((0, -.070, -.024), (.036, .040, .030), .02); M.ell((0, -.098, -.006), (.018, .016, .012), .008); M.tube([(-.028, -.080, -.044), (0, -.096, -.040), (.028, -.080, -.044)], [.006, .012, .006], .006, True)
    for s in (1, -1): M.tube([(s * .012, -.074, .020), (s * .034, -.080, .030), (s * .052, -.062, .024)], [.010, .013, .008], .008); M.ell((s * .029, -.074, .012), (.012, .012, .008), .006, None, True); M.ell((s * .055, -.045, .066), (.018, .014, .022), .01)
    M.f = redist(M.f, M.h); return M
PAN = weathered((30, 42, 38), (46, 68, 58), (92, 128, 108), (28, 28, 24))
def great_pan(shot=None):
    reset(); GRIDS.clear(); MARK.clear(); G = pan_volume(.0088); H = pan_head(); R, L_ = pan_hands(); a = mark("BRONZE", 1, PAN); o = [[], [], []]
    for g, n, q in ((H, "head", [21000, 5000, 900]), (G, "body", [25000, 6500, 1500]), (R, "hr", [2600, 700, 120]), (L_, "hl", [2200, 600, 120])): GRIDS.append(g); [o[i].append(m) for i, m in enumerate(g.mesh(n, a, q))]
    M = pan_mask(); MM = M.mesh("mask", a, [2200, 500, 90]); st = mat("PINKGRANITE", (150, 112, 92)); import bpy, mathutils
    for i in range(3):
        for x in (-.93, 0, .93): c = MM[i].copy(); c.data = MM[i].data.copy(); c.data.transform(mathutils.Matrix.Translation((x, -.575, .435))); bpy.context.scene.collection.objects.link(c); o[i].append(c)
        bpy.context.scene.collection.objects.unlink(MM[i])
        b = Build(); b.mat(st).rect([(.0, -.3), (.0, .705), (-.006, .711)], 1.45, .575); b.mat(a).rect([(-.040, .711), (-.040, .800), (-.030, .806), (-.030, .815), (-.036, .820)], 1.45, .575)
        if i == 0:                                                                                                                                                                                                        # running scroll along the plinth
            for q, w, y in (((1, 0), 1.41, -.535), ((-1, 0), 1.41, .535), ((0, 1), .535, 1.41), ((0, -1), .535, -1.41)):
                n = int(2 * w / .088); 
                for j in range(n): c = (-w + (j + .5) * 2 * w / n); f = lambda u, z, d=.004: (q[0] * u + (0 if q[0] else y + (d if y > 0 else -d)), q[1] * u + ((y + (d if y > 0 else -d)) if q[0] else 0), z); b.tube([f(c + .031 * math.cos(t), .755 + .029 * math.sin(t)) for t in np.linspace(0, 2 * PI, 9)], .0062, 4, caps=False)
        o[i].append(b.obj("base", 40))
    ship2("great_pan", o, (20, 60, 260), collide=True, stone=.4); return o[0]
'''
'''
