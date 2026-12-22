p='tools/blender/b_stpauls.py'; t=open(p).read()
def rep(a,b,n=1):
    global t
    assert a in t,a[:90]; t=t.replace(a,b,n)
# gate post: narrower block, denser iron
i=t.index("def gatepost"); j=t.index("def gatearch"); s=t[i:j]
def r(a,b,n=1):
    global s
    assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r("block .66 wide","block .62 wide"); r("(150, 142, 120)","(96, 90, 74)"); r("b.box((-.33, -.33, -.3), (.33, .33, .60), \"td\"); b.rect([(0, .60), (-.02, .62)], .33, .33)","b.box((-.31, -.31, -.3), (.31, .31, .60), \"td\"); b.rect([(0, .60), (-.02, .62)], .31, .31)")
r("(sx * W - .017, sy * W - .017, z0), (sx * W + .017, sy * W + .017, z0 + 1.40)","(sx * W - .021, sy * W - .021, z0), (sx * W + .021, sy * W + .021, z0 + 1.40)"); r("(.017, .015, .014), 4)","(.024, .022, .019), 4)")
r("z0 + .74)], .0085, k)","z0 + .74)], .013, k)"); r("z0 + .98)], .007, k); b.tube([(x + .066","z0 + .98)], .011, k); b.tube([(x + .066"); r("(x, y, z0 + .98)], .007, k)\n","(x, y, z0 + .98)], .011, k)\n"); r("z0 + 1.17)], .007, k)","z0 + 1.17)], .011, k)"); r("1.1, .006, 4","1.1, .010, 4"); r("z0 + .62)], .006, 4)","z0 + .62)], .010, 4)"); r(".036, 0, 1.0 if lod else 1.5, .007","0.036, 0, 1.0 if lod else 1.5, .011"); r("PI, 1.3, .007","PI, 1.3, .011"); r(".0065, 4, caps=False)",".011, 4, caps=False)"); r("z + .45 / n)], .006, 4); b.tube([(w * .9","z + .45 / n)], .010, 4); b.tube([(w * .9"); r("(-w * .9, -w, z + .45 / n)], .006, 4)","(-w * .9, -w, z + .45 / n)], .010, 4)")
t=t[:i]+s+t[j:]
# overthrow
i=t.index("def gatearch"); j=t.index("def gateleaf")
t=t[:i]+'''def gatearch(lod, span=2.82, rise=.70):
    """overthrow of the gate: two bars .15 apart on either face, S-scrolls in pairs between them, two crest scrolls that stop short of each other; origin on the ground midway between the piers, whose cages end at 2.98 (860)"""
    b = IR(); k = (5, 4, 3)[lod]; h = span / 2; z0 = 2.96; n = (24, 12, 6)[lod]
    def P(t, d): a = PI * t; e = .62; c = math.cos(a); s = math.sin(a); x = -math.copysign(abs(c) ** e, c) * (h + d); z = z0 + (rise - .075 + d) * abs(s) ** .72; return x, z
    for y in (-.055, .055):
        for d in (-.07, .07): b.tube([(P(t, d)[0], y, P(t, d)[1]) for t in .5 - .5 * np.cos(PI * np.linspace(0, 1, n + 1))], .017, k)
    if lod < 2:
        for t0, t1 in ((.012, .060), (.075, .150), (.165, .26), (.28, .39), (.61, .72), (.74, .835), (.85, .925), (.94, .988)):
            u = 1 if t0 < .5 else -1; ts = np.linspace(t0, t1, 9 if lod == 0 else 5); b.tube([(P(q, .042 * math.cos(PI * w) * u)[0], 0, P(q, .042 * math.cos(PI * w) * u)[1]) for q, w in zip(ts, np.linspace(0, 1, len(ts)))], .009, 4)
            for q, d, a in ((t0, .010 * u, 1.2), (t1, -.010 * u, 4.3)): x, z = P(q, d); spiral(b, (x, 0, z), .045, a, 1.5, .009, 4, u, n=11 if lod == 0 else 5)
    for s in (-1, 1):
        zc = z0 + rise; b.tube(spline([(s * .86, 0, zc - .07), (s * .68, 0, zc + .03), (s * .44, 0, zc + .22), (s * .28, 0, zc + .305), (s * .18, 0, zc + .30)], (4, 3, 1)[lod]), .013, k)
        if lod < 2: q = 16 if lod == 0 else 8; spiral(b, (s * .205, 0, zc + .365), .066, -PI / 2, 1.5, .011, k, -s, n=q); spiral(b, (s * .81, 0, zc - .01), .060, -PI / 2, 1.4, .010, k, s, n=q); spiral(b, (s * .31, 0, zc + .105), .115, PI / 2, 1.7, .011, k, s, n=q + 4); b.tube([(s * .165, 0, zc + .24), (s * .160, 0, zc - .01)], .011, k); b.box((s * .17 - .034, -.03, zc + .215), (s * .17 + .034, .03, zc + .275))
    return b.obj("ga", 40)
'''+t[j:]
i=t.index("def gateleaf"); j=t.index("LAST = []")
t=t[:i]+'''def gateleaf(lod):
    """one leaf, .92 wide, hinged at x = 0 and running to +X: spear bars between two stiles, a top rail falling in a quarter curve from the hinge, a latch rail, a bar sweeping down from the hinge to the foot of the free stile (860, 862)"""
    b = IR(); k = (6, 4, 3)[lod]; L = .92; top = lambda x: 1.60 + .26 * math.sqrt(max(0, 1 - (x / L) ** 2)); br = lambda x: 1.32 - 1.0 * (x / L) ** 1.25
    b.box((-.022, -.022, .02), (.022, .022, 1.93)); b.ball((0, 0, 1.95), (.030, .030, .032), 7, 4); b.box((L - .019, -.019, .05), (L + .019, .019, 1.62))
    for z in (.075, 1.52): b.box((0, -.013, z - .019), (L, .013, z + .019))
    b.tube([(L * math.sin(a), 0, 1.60 + .26 * math.cos(a)) for a in np.linspace(.03, PI / 2, (13, 8, 4)[lod])], .017, k); b.tube([(x, -.004, br(x)) for x in np.linspace(.015, L, (12, 7, 4)[lod])], .019, k)
    for i in range(1, 9):
        x = L * i / 9; t = top(x) + .07; b.tube([(x, 0, .07), (x, 0, t)], .0125, k)
        if lod < 2: b.lathe([(.012, t - .035), (.023, t - .025), (.023, t - .010), (.012, t), (.018, t + .025), (.013, t + .05), (0, t + .09)], k, (x, 0, 0))
    if lod == 0: b.box((.30, -.024, 1.10), (.52, -.017, 1.26))
    return b.obj("gl", 40)
def bracket(lod):
    """long fluted bracket of the marble memorials: a shaft that swells out under the shelf, a ball and a drop at its foot; .80 high, .19 wide, origin at the wall under the drop"""
    b = Build().mat(mat("MARBLE")); m = (13, 7, 3)[lod]; n = (10, 6, 3)[lod]; hw = .078; rows = []
    for q in np.linspace(0, 1, n):
        z = .27 + .53 * q; y = .075 + .115 * smooth(q) ** 1.5; w = hw * (.86 + .22 * q); rows.append([(u * w, -y + ((.010 * abs(math.sin(u * PI * 1.5))) if lod == 0 else 0), z) for u in np.linspace(-1, 1, m)])
    R = A(rows); b.grid(R.transpose(1, 0, 2), cu=False); [b.grid(np.stack([A([(s * abs(r[0][0]), .02, r[0][2]) for r in rows]), A([(s * abs(r[0][0]), r[0][1], r[0][2]) for r in rows])], 1), flip=s < 0) for s in (1, -1)]
    b.box((-.10, -.215, .775), (.10, .02, .80)); b.ball((0, -.075, .225), (.080, .082, .062), (12, 8, 5)[lod], (7, 5, 3)[lod]); b.lathe([(.050, .18), (.058, .15), (.052, .10), (.030, .045), (.012, .01), (0, 0)], (10, 7, 4)[lod], (0, -.055, 0)); b.box((-.045, -.06, .03), (.045, .02, .24)); return b.obj("bk", 42)
'''+t[j:]
# dolphins: heavier bodies that wind up to the wreath
i=t.index("    for s in (-1, 1):\n        g.tube([(s * .30, -.05, .16)"); j=t.index("    return [[o] for o in g.mesh(\"dl\"")
t=t[:i]+'''    for s in (-1, 1):
        g.tube([(s * .93, -.045, .10), (s * .885, -.055, .045), (s * .81, -.065, .06), (s * .70, -.080, .115), (s * .58, -.090, .12), (s * .46, -.095, .17), (s * .42, -.095, .28), (s * .49, -.085, .37), (s * .58, -.075, .38), (s * .62, -.065, .31), (s * .56, -.060, .26)], (.034, .040, .052, .080, .098, .098, .086, .070, .055, .042, .026), .016, sp=4)
        g.ell((s * .93, -.05, .13), (.042, .035, .040), .012); g.ell((s * .29, -.075, .14), (.10, .06, .075), .02); g.tube([(s * .38, -.08, .10), (s * .28, -.085, .07), (s * .20, -.08, .06)], (.05, .042, .026), .012)
        for x, z, dx, dz in ((.40, .36, -.07, .16), (.47, .43, .02, .14), (.56, .43, .09, .10), (.33, .22, -.05, .12), (.66, .19, .07, .10), (.75, .13, .06, .09)): g.tube([(s * x, -.075, z), (s * (x + dx * .6), -.08, z + dz * .6), (s * (x + dx), -.045, z + dz)], (.036, .032, .012), .010)
        for q in range(6): a = -2.2 + .55 * q; g.tube([(s * (.55 + .10 * math.cos(a)), -.150, .25 + .13 * math.sin(a)), (s * (.55 + .19 * math.cos(a)), -.120, .25 + .21 * math.sin(a))], .008, .004, cut=True)
        g.tube([(s * .20, -.03, .02), (s * .45, -.035, .02), (s * .80, -.03, .02)], (.035, .032, .026), .01)
'''+t[j:]
rep('''"sp_gatepost": lambda''','''"sp_bracket": lambda: ship("sp_bracket", bracket, (16, 45, 400), ao=.18, ground=False), "sp_gatepost": lambda''')
open(p,'w').write(t)
p='src/area_chapelcourt_grounds.cpp'; t=open(p).read()
rep("w.groundZ(xc - 1.47f, y), w.groundZ(xc + 1.47f, y)","w.groundZ(xc - 1.41f, y), w.groundZ(xc + 1.41f, y)"); rep('w.put("sp_gatepost", {xc + s * 1.47f, y, z}, 0); w.put("sp_gateleaf", {xc + s * 1.27f, y + .22f, z}, s < 0 ? 1.45f : PI - 1.45f);','w.put("sp_gatepost", {xc + s * 1.41f, y, z}, 0); w.put("sp_gateleaf", {xc + s * 1.25f, y + .10f, z}, s < 0 ? -1.30f : -1.84f);')
open(p,'w').write(t)
p='tools/campus_layout.py'; t=open(p).read()
rep('R(72.4, 8, 100, 18.93)','R(72.4, 8, 100, 18.72)'); rep('R(72.7, 18.93, 100, 19.4))      # two rows','R(72.7, 18.72, 100, 19.14))      # two rows'); rep('stair((72.7, 17.65, 100, 18.93)','stair((72.7, 17.45, 100, 18.72)'); rep('add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5)); add("palestone", "avery", R(72.6, 19.4, 100.4, 20.05))','add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5)); add("palestone", "avery", unary_union([R(72.6, 19.4, 100.4, 20.05), R(72.7, 19.14, 100, 19.5)]))')
open(p,'w').write(t)
