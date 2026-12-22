p='tools/blender/b_butler_carved.py'; s=open(p).read()
a=s.index('def eaglelamp(l):'); b=s.index('def fitted(txt, cap, width, steps):')
s=s[:a]+'''def eaglelamp(l):      # 1606 s, both lamps measured: globe centre 3.16 over the foot, wing tips 4.10, foot .77 wide
    G = (176, 250, 240); b = new("VERDIGRIS", G); n = (28, 14, 8)[l]
    lathe(b, [(.385, 0), (.388, .022), (.372, .050), (.352, .058), (.335, .066), (.330, .085), (.306, .172), (.302, .186), (.312, .196), (.302, .216), (.278, .222), (.284, .240), (.268, .262), (.250, .268), (.252, .284), (.225, .296), (.190, .325), (.170, .352), (.170, .362), (.188, .372), (.190, .392), (.178, .408), (.140, .420), (.122, .440), (.120, .478), (.135, .496)] if l == 0 else [(.385, 0), (.36, .055), (.30, .18), (.27, .26), (.18, .34), (.19, .39), (.122, .44), (.13, .50)], n)
    lathe(b, [(.13, .492), (.168, .512), (.178, .552), (.165, .598), (.120, .626), (.092, .634), (.084, .650), (.090, .745), (.098, .772), (.106, .780), (.106, .804), (.088, .812), (.084, .822)] if l < 2 else [(.13, .49), (.19, .55), (.10, .63), (.09, .82)], n)
    if l < 2:
        k = 8 if l == 0 else 6                                                                        # the bunch of folded leaves over the foot
        for i in range(k):
            a = 2 * PI * (i + .5) / k; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); u = np.linspace(-1, 1, 7 if l == 0 else 3); w = .066
            pr = ((.120, .628, .55), (.172, .634, .85), (.203, .606, 1.0), (.206, .560, .96), (.190, .522, .66), (.176, .512, .20)); b.grid(A([[(w * q * v, -r + .020 * q * q - .008 * math.cos(q * 3 * PI) * v, z - .010 * q * q) for q in u] for r, z, v in pr]))
        if l == 0:
            for i in range(12): a = 2 * PI * i / 12; b.ball((.096 * math.cos(a), .096 * math.sin(a), .768), (.013, .013, .020), 5, 4)
        b.at()
    m = 48 if l == 0 else 12 if l == 1 else 6; an = 2 * PI * np.arange(m) / m; fl = (lambda r: r * (1 - .045 * (.5 + .5 * np.cos(an * 12)) ** 2)) if l == 0 else (lambda r: np.full(m, r * .98))      # twelve very shallow flutes
    b.grid(np.stack([np.stack([fl(r) * np.cos(an), fl(r) * np.sin(an), np.full(m, z)], 1) for r, z in ((.084, .82), (.083, 1.2), (.080, 1.9), (.075, 2.60))], 1), cu=True)
    b.mat(mat("VERDIGRIS", (150, 206, 176)))                                                          # capital with a row of leaves, the drip dish, the roped neck
    lathe(b, [(.076, 2.598), (.094, 2.604), (.094, 2.622), (.080, 2.632), (.078, 2.70), (.088, 2.775), (.100, 2.800), (.128, 2.818), (.178, 2.846), (.203, 2.880), (.206, 2.898), (.196, 2.908), (.130, 2.918), (.116, 2.932), (.134, 2.944), (.140, 2.962), (.132, 2.980), (.118, 2.988), (.126, 3.000), (.122, 3.012)] if l < 2 else [(.076, 2.60), (.08, 2.75), (.204, 2.88), (.12, 2.94), (.13, 3.0)], n)
    if l == 0:
        for i in range(9): a = 2 * PI * i / 9; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); b.grid(A([[(w * q, -r - .006 * (1 - abs(q)), z) for q in (-1, 0, 1)] for r, z, w in ((.080, 2.632, .024), (.083, 2.70, .028), (.092, 2.752, .022), (.112, 2.772, .012), (.118, 2.762, .003))]))
        b.at(); t = np.arange(36) * 2 * PI / 36
        for a in t: c, q = math.cos(a), math.sin(a); b.box((.137 * c - .007, .137 * q - .007, 2.948), (.137 * c + .007, .137 * q + .007, 2.976))
    b.mat(mat("GLOBE", (255, 255, 255))); q = np.linspace(-1.02, 1.12, (12, 8, 5)[l]); lathe(b, [(.234 * math.cos(a), 3.16 + .234 * math.sin(a)) for a in q], (24, 14, 8)[l])
    b.mat(mat("VERDIGRIS", (88, 112, 118)))                                                           # greyer above the globe: leaf dish, stem with two collars, ball and eagle
    lathe(b, [(.118, 3.360), (.128, 3.372), (.132, 3.398), (.148, 3.418), (.146, 3.440), (.118, 3.462), (.072, 3.474), (.062, 3.496), (.046, 3.510), (.043, 3.556), (.052, 3.568), (.030, 3.588), (.027, 3.600), (.025, 3.772), (.034, 3.784), (.030, 3.798), (.034, 3.806), (.043, 3.826), (.045, 3.848), (.038, 3.870), (.018, 3.884), (0, 3.89)] if l < 2 else [(.13, 3.37), (.147, 3.43), (.05, 3.5), (.026, 3.6), (.026, 3.78), (.045, 3.85), (0, 3.89)], (18, 8, 5)[l])
    if l == 0:
        for r0, r1, z0, z1, k, w in ((.138, .156, 3.446, 3.404, 12, .034), (.044, .062, 3.574, 3.560, 6, .024), (.030, .050, 3.796, 3.780, 6, .020)):
            for i in range(k): a = 2 * PI * i / k; b.at(rot((0, 0, 1), math.degrees(a)), (0, 0, 0)); b.grid(A([[(w * q * v, -r, z) for q in (-1, 0, 1)] for r, z, v in ((r0, z0 + .012, .8), (r1, z0 + .010, 1), (r1 + .010, (z0 + z1) / 2, .8), (r1 + .004, z1, .1))]))
        b.at()
    z = 3.945; b.ball((0, .006, z), (.026, .032, .058), 9 if l == 0 else 5, 6 if l == 0 else 4); b.ball((0, -.016, z + .066), (.017, .021, .022), 8 if l == 0 else 5, 5 if l == 0 else 3)
    if l < 2: k = b.verts([(-.008, -.032, z + .070), (.008, -.032, z + .070), (0, -.030, z + .080), (0, -.056, z + .056)]); b.face(k, k + 1, k + 3); b.face(k + 1, k + 2, k + 3); b.face(k + 2, k, k + 3); b.box((-.018, .010, z - .09), (.018, .044, z - .03))
    for s in (-1, 1):                                                                                 # wings lifted in a V, a notched trailing edge
        f = 7 if l == 0 else 3; t = np.linspace(0, 1, f); lead = np.stack([s * (.022 + .070 * t ** .8), -.004 + .022 * t, z - .010 + .165 * t], 1); w = np.interp(t, [0, .25, .6, .88, 1], [.030, .058, .054, .036, .012]); d = V(s * .88, .10, -.46)
        trail = lead + d * w[:, None] + V(0, .016, 0); b.grid(np.stack([lead, (lead + trail) / 2 + V(0, -.007, 0), trail], 1), flip=s < 0); b.grid(np.stack([trail, (lead + trail) / 2 + V(0, .006, 0), lead], 1), flip=s < 0)
        if l == 0:
            for i in range(f - 1): e = trail[i] + d * .010 + V(0, 0, -.012); b.ngon([lerp(trail[i], lead[i], .3), e, lerp(trail[i + 1], lead[i + 1], .1)][::s])
    return b.obj("eaglelamp", 32)

def sideconsole(b, x, z1, l):      # tall slender bracket of the side doors: three reeds from a volute down to a small roll, a long leaf under it; .18 wide, 1.35 high
    w = .088; n = (22, 9, 5)[l]; t = np.linspace(0, 1, n); H = .86; z = z1 - H * t; y = -np.interp(t, [0, .06, .16, .28, .45, .65, .85, 1], [.325, .345, .340, .285, .215, .165, .135, .130])
    u = np.linspace(-1, 1, 19 if l == 0 else 4 if l == 1 else 2); h = .016 * np.abs(np.cos(u * 1.5 * PI)) ** .5 if l == 0 else 0 * u
    b.grid(A([[(x + w * a, q - k, v) for a, k in zip(u, h)] for q, v in zip(y, z)]))
    for s in (-1, 1): b.grid(A([[(x + s * w, q, v), (x + s * w, .01, v)] for q, v in zip(y, z)]), flip=s < 0)
    an = 2 * PI * np.arange((14, 8, 6)[l]) / (14, 8, 6)[l]; zr = z1 - H - .035; r = .060                 # the small roll
    b.grid(A([[(x + w * 1.08 * a, -.105 - (r - (.012 * (1 - abs(math.cos(a * 1.5 * PI))) if l == 0 else 0)) * math.sin(q), zr + r * math.cos(q)) for a in np.linspace(-1, 1, 13 if l == 0 else 3)] for q in an]).transpose(1, 0, 2), cu=True)
    for s in (-1, 1):
        b.ngon([(x + s * w * 1.08, -.105 - r * math.sin(q), zr + r * math.cos(q)) for q in an], flip=s < 0)
        if l == 0: b.at(A([[0, -s, 0], [1, 0, 0], [0, 0, 1.]]), (x + s * w, -.175, z1 - .13)); spiral_relief(b, (0, 0), .125, 1.5, .034, .020, 18, 90, -1, .002, True); b.at()
    b.box((x - w * .7, -.05, zr - .40), (x + w * .7, .01, zr), "b"); t = np.linspace(0, 1, 13 if l == 0 else 5)                                                                   # leaf, narrow, with a curled foot
    zz = zr - .045 - .375 * t; yy = np.interp(t, [0, .2, .5, .8, .93, 1], [-.105, -.112, -.086, -.066, -.082, -.070]); ww = np.interp(t, [0, .15, .45, .8, .93, 1], [.060, .076, .062, .040, .050, .030]) * (1 + (.16 * np.cos(t * 10 * PI) if l == 0 else 0))
    b.grid(A([[(x + p * a, q + .020 * a * a - (.010 if abs(a) < .1 else 0), v) for a in ((-1, -.5, 0, .5, 1) if l == 0 else (-1, 0, 1))] + [] for p, q, v in zip(ww, yy, zz)]))
    b.grid(A([[(x - p, q + .02, v), (x - p, .01, v)] for p, q, v in zip(ww, yy, zz)]), flip=True); b.grid(A([[(x + p, q + .02, v), (x + p, .01, v)] for p, q, v in zip(ww, yy, zz)]))

# ---- side door (east 1606 s, the west one after it): stone case with ears, frieze with two rosettes, tongues, hood on slender consoles; bronze frame, transom light, two leaves. Origin on the landing, wall face y = 0; opening 2.10 x 4.20
def sidedoor(l):
    S = (250, 243, 231); b = new("LIMESTONE", S); X = lambda s, a, c, z0, z1, d, y1=.03: b.box((min(s * a, s * c), -d, z0), (max(s * a, s * c), y1, z1), "b"); C = lambda w, z0, z1, d: b.box((-w, -d, z0), (w, .03, z1), "b")
    for s in (-1, 1):
        X(s, 1.05, 1.35, 0, 4.20, .022, .26); X(s, 1.35, 1.425, 0, 4.18, .046); X(s, 1.425, 1.50, 0, 4.08, .072); X(s, 1.42, 1.51, 4.07, 4.52, .046); X(s, 1.51, 1.572, 4.07, 4.62, .072); X(s, 1.50, 1.576, 4.05, 4.085, .078)
        if l < 2: X(s, 1.480, 1.505, 0, 4.06, .080); X(s, 1.552, 1.577, 4.085, 4.64, .080)
    b.box((-1.42, -.022, 4.20), (1.42, .26, 4.50), "b"); C(1.51, 4.50, 4.605, .046); C(1.572, 4.605, 4.64, .072); C(1.580, 4.64, 4.665, .088); C(1.590, 4.665, 4.695, .104)
    C(1.60, 4.695, 4.98, .016); C(1.60, 4.98, 5.00, .050); C(1.60, 5.00, 5.105, .040); C(1.60, 5.105, 5.125, .098)
    if l < 2:
        n = 80 if l == 0 else 40; b.mat(mat("LIMESTONE", (214, 203, 190)))
        for k in range(n): x = -1.58 + 3.16 * k / (n - 1); b.box((x - .0125, -.082, 5.008), (x + .0125, -.03, 5.100), "bt")
        b.mat(mat("LIMESTONE", S))
        for s in (-1, 1): rosette(b, s * 1.335, -.016, 4.84, .076, l)
    hw = 1.80; pr = [(0, 5.12), (.36, 5.125), (.36, 5.15), (.372, 5.156), (.380, 5.160), (.396, 5.215), (.396, 5.235), (.412, 5.240), (.412, 5.258), (.425, 5.262), (.436, 5.290), (.462, 5.316), (.490, 5.334), (.495, 5.352), (0, 5.385)] if l < 2 else [(0, 5.12), (.36, 5.125), (.40, 5.23), (.495, 5.35), (0, 5.385)]
    b.grid(A([[(-hw - o + .36 if o else -hw, 0, h), (-hw - o + .36 if o else -hw, -o, h), (hw + o - .36 if o else hw, -o, h), (hw + o - .36 if o else hw, 0, h)] for o, h in pr]).transpose(1, 0, 2))
    if l < 2:                                                                                          # eggs under the drip edge
        n = 40 if l == 0 else 26; e = 2 * (hw + .03) / n
        for k in range(n):
            x = -hw - .03 + e * (k + .5)
            if l: bead(b, x, -.385, 5.188, e * .36); continue
            b.ball((x, -.384, 5.192), (.030, .026, .034), 7, 5, -.9); b.box((x + e * .44, -.402, 5.158), (x + e * .56, -.37, 5.226), "b")
    for s in (-1, 1): sideconsole(b, s * 1.695, 5.125, l)
    # ---- bronze, weathered blue-green, .20 back in the opening
    B = mat("PAINT", (74, 88, 104)); b.mat(B); y = .20
    for s in (-1, 1): bar2(b, s * .93, s * 1.05, .10, 4.20, y, .07, "btd"); bar2(b, s * .86, s * .93, .10, 3.84, y, .02, "btd"); bar2(b, s * .92, s * 1.05, 3.80, 3.90, y, .085); bar2(b, s * .92, s * 1.05, .10, .30, y, .085)
    for z0, z1, d in ((3.77, 3.84, .02), (3.84, 3.90, .06), (3.90, 4.035, .045), (4.035, 4.06, .075), (4.06, 4.10, .10), (4.10, 4.14, .13), (4.14, 4.20, .16)): bar2(b, -1.05, 1.05, z0, z1, y, d)
    if l == 0:
        for k in range(6): boss(b, -.90 + .36 * k, y - .045, 3.967, [(.036, 0), (.036, .008), (.022, .014), (.001, .018)], 9)
        for k in range(5): x = -.90 + .36 * (k + .5); a = np.linspace(-1, 1, 7); b.tube(np.stack([x + a * .15, 0 * a + y - .050, 3.967 + .022 * np.sin(a * PI) * (1 if k % 2 else -1)], 1), .007, 4)
    bar2(b, -.93, .93, 2.32, 2.47, y, .04); bar2(b, -.86, .86, 2.36, 2.43, y, .052); bar2(b, -.95, .95, 2.47, 2.50, y, .085); bar2(b, -.96, .96, 2.50, 2.525, y, .105); bar2(b, -.86, .86, 2.525, 2.545, y, .02)
    if l < 2: b.ball((0, y - .06, 2.585), (.036, .026, .058), 8 if l == 0 else 5, 6 if l == 0 else 4)
    if l < 2:
        for x in (-.69, -.20, .20, .69): bar2(b, x - .009, x + .009, 2.53, 3.78, y, .008, "btd"); bar2(b, x - .009, x + .009, .40, 2.25, y, .008, "btd")
        for z in (2.76, 3.53): bar2(b, -.86, .86, z - .009, z + .009, y, .008)
    for s in (-1, 1): bar2(b, 0, s * .066, .12, 2.32, y, .015, "btd"); bar2(b, s * .815, s * .86, .12, 2.32, y, .015, "btd"); bar2(b, 0, s * .86, 2.25, 2.32, y, .015); bar2(b, 0, s * .86, .12, .40, y, .015)
    bar2(b, -.018, .018, .12, 2.32, y, .034, "btd"); b.mat(mat("VERDIGRIS", (92, 122, 138)))
    for s in (-1, 1): bar2(b, s * .085, s * .80, .15, .37, y, .026)
    if l < 2:
        b.mat(mat("PAINT", (128, 92, 74)))
        for s in (-1, 1):
            for z in (1.06, 1.26): b.tube([(s * .05, y - .075, z), (s * .87, y - .075, z)], .012, 6 if l == 0 else 4)
            for x in (.13, .83): b.tube([(s * x, y - .072, 1.04), (s * x, y - .072, 1.28)], .009, 5)
            for x in (.055, .855): b.box((s * x - .014, y - .078, 1.245), (s * x + .014, y, 1.275)); b.box((s * x - .014, y - .078, 1.045), (s * x + .014, y, 1.075))
    b.mat(mat("GRANITE", (226, 216, 210))); b.box((-1.05, -.03, -.02), (1.05, .34, .10), "b"); return b.obj("sidedoor", 32)

'''+s[b:]
k='     "butler_console": lambda'; assert s.count(k)==1
s=s.replace(k,'     "butler_sidedoor": lambda: one("butler_sidedoor", [sidedoor(l) for l in range(3)], (14, 46, 1e9), ao=.07, collide=True),\n'+k)
open(p,'w').write(s)
