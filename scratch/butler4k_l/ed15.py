import re
p='tools/blender/b_butler_carved.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
# console
i=s.index('def console(l):'); j=s.index('# ---- bracket under the copper cornice',i)
s=s[:i]+'''def console(l):      # 1764 s: a long shank with a fringed leaf at the top, one big fluted roll below, an acanthus leaf under it; .965 high, .24 wide
    b = new(t=(252, 246, 238)); Z, w, wr, r, cy, cz = .965, .105, .122, .115, -.135, .335
    t = np.linspace(0, 1, (10, 5, 3)[l]); y = np.interp(t, [0, .12, .35, .6, .8, 1], [-.185, -.186, -.160, -.132, -.124, -.150]); z = Z - t * (Z - cz - .07)
    sec = [(-1, 0), (-.80, .012), (-.70, 0), (-.18, .002), (0, .013), (.18, .002), (.70, 0), (.80, .012), (1, 0)] if l == 0 else [(-1, 0), (0, .008), (1, 0)]
    b.grid(A([[(w * u, q - h, v) for u, h in sec] for q, v in zip(y, z)]))
    for sx in (-1, 1): b.ngon([(sx * w, 0, Z)] + [(sx * w, q, v) for q, v in zip(y, z)] + [(sx * w, 0, z[-1])], flip=sx > 0)
    xs = np.linspace(-1, 1, (15, 7, 3)[l]); an = 2 * PI * np.arange((22, 12, 7)[l]) / (22, 12, 7)[l]; R = r * (.78 + .22 * np.abs(xs) ** 1.5) + (.0045 * np.cos(xs * 5.5 * PI) if l == 0 else 0)
    b.grid(A([[(wr * u, cy - q * math.sin(a), cz + q * math.cos(a)) for u, q in zip(xs, R)] for a in an]).transpose(1, 0, 2), cu=True)
    for sx in (-1, 1):
        b.ngon([(sx * wr, cy - R[0] * math.sin(a), cz + R[0] * math.cos(a)) for a in an], flip=sx < 0)
        if l < 2: b.at(A([[0, -sx, 0], [1, 0, 0], [0, 0, 1.]]), (sx * wr, cy, cz)); spiral_relief(b, (0, 0), r * .84, 1.8 if l == 0 else 1.1, r * .26, .018, 20 if l == 0 else 9, 90, -1, .003, l == 0); b.at()
    b.box((-w * .62, -.075, .03), (w * .62, 0, cz), "b")
    if l < 2:
        for x, h, wd in ((-.078, .10, .046), (-.046, .155, .050), (0, .235, .056), (.046, .155, .050), (.078, .10, .046)): petal(b, (x, Z - .008), -90, h, wd, .022, 6 if l == 0 else 3, -.187)
        if l == 0:
            for x in (-.062, -.024, .024, .062): petal(b, (x, Z - .008), -90, .085, .034, .034, 4, -.190)
    t = np.linspace(0, 1, 11 if l == 0 else 5); lobes = .19 * np.sin(np.clip(.30 + .64 * t, 0, 1) * PI) ** .7 * (1 + (.15 * np.cos(t * 9 * PI) if l == 0 else 0)) + .012
    strip(b, np.stack([0 * t, np.interp(t, [0, .25, .5, .8, 1], [-.120, -.158, -.150, -.100, -.060]), .27 - .27 * t], 1), np.repeat(V(0, -.96, -.28)[None], len(t), 0), lobes, .020, .022, .020, 7 if l == 0 else 3)
    return b.obj("console", 40)

'''+s[j:]
# rosette in two rings, reels
i=s.index('def rosette(b, x, y, z, r, l):'); j=s.index('def bar2(b,',i)
s=s[:i]+'''def rosette(b, x, y, z, r, l):      # twelve scallops round eight round a bead
    an = lambda n: 2 * PI * np.arange(n) / n; disc = lambda pr, n: b.grid(np.stack([np.stack([x + q * np.sin(an(n)), np.full(n, y - p), z + q * np.cos(an(n))], 1) for q, p in pr], 1), cu=True, flip=True)
    if l: return disc([(r, 0), (r, .016), (r * .62, .020), (r * .58, .030), (r * .3, .026), (r * .2, .040), (.001, .042)], 10)
    def ring(n, pr):
        k = np.arange(3 * n); g = 2 * PI * k / (3 * n); e = (k % 3 == 0).astype(float); b.grid(np.stack([np.stack([x + q * (1 - c * e) * np.sin(g), y - (h - d * e), z + q * (1 - c * e) * np.cos(g)], 1) for q, h, c, d in pr], 1), cu=True, flip=True)
    ring(12, [(r, 0, .10, 0), (r, .012, .10, .006), (r * .86, .021, .02, .013), (r * .58, .014, 0, .006), (r * .5, .008, 0, 0)]); ring(8, [(r * .60, .004, .10, 0), (r * .60, .024, .12, .010), (r * .48, .032, .02, .016), (r * .26, .022, 0, .004)]); disc([(r * .26, .016), (r * .24, .034), (r * .12, .044), (.001, .045)], 9)
def reel(b, x, y, z, along, step, r):      # an oval bead and two thin discs
    a = step * .27; P = lambda u, v, d: (x + u, y - d, z + v) if along else (x - v, y - d, z + u); k = b.verts([P(-a, -r * .5, 0), P(-a * .4, -r, 0), P(a * .4, -r, 0), P(a, -r * .5, 0), P(a, r * .5, 0), P(a * .4, r, 0), P(-a * .4, r, 0), P(-a, r * .5, 0), P(-a * .45, 0, r * 1.1), P(a * .45, 0, r * 1.1)])
    for f in ((0, 1, 8), (1, 2, 9, 8), (2, 3, 9), (3, 4, 9), (4, 5, 9), (5, 6, 8, 9), (6, 7, 8), (7, 0, 8)): b.face(*(k + i for i in f))
    for u in (.36, .47): c, e, v = P(step * u, 0, 0), step * .034, r * .92; b.box((c[0] - (e if along else v), c[1] - r * .9, c[2] - (v if along else e)), (c[0] + (e if along else v), c[1], c[2] + (v if along else e)), "b")
'''+s[j:]
R('''        st = .046 if l == 0 else .10
        for off, p, r in ((.157, .062, .017), (.297, .062, .017), (.584, .060, .020)):
            for _, P in walk(off, st):
                for x, z in P: bead(b, x, -p, z, r if l == 0 else r * 1.6)
        b.mat(D)
''','''        band = lambda o0, o1, p, t: (b.mat(mat("LIMESTONE", t)), b.grid(A([[(x, -p, z) for x, z in path(o)] for o in (o0, o1)]), flip=True), b.mat(mat("LIMESTONE", S)))      # the ground of the carving, darker with dirt
        for off, p, r in ((.157, .062, .016), (.297, .062, .016), (.584, .060, .018)):
            band(off - r - .002, off + r + .002, p + .001, (150, 137, 127))
            for i, P in walk(off, .075 if l == 0 else .10):
                for x, z in P: reel(b, x, -p, z, i == 1, .075, r) if l == 0 else bead(b, x, -p, z, r * 1.7)
        band(.177, .279, .0512, (168, 153, 142)); b.mat(D)
''')
R('''        for i, P in walk(.228, .105 if l == 0 else .21):                                             # leaf band between the beads
            for x, z in P: petal(b, (x + (.05 if i == 0 else -.05 if i == 2 else 0), z - (.05 if i == 1 else 0)), (180, 90, 0)[i], .105, .092, .024, 4 if l == 0 else 3, -.050)
''','''        for i, P in walk(.228, .088 if l == 0 else .18):                                             # small three-lobed leaves between the beads
            g = (180, 90, 0)[i]; d, q = V(math.cos(math.radians(g)), 0, math.sin(math.radians(g))), V(-math.sin(math.radians(g)), 0, math.cos(math.radians(g)))
            for x, z in P:
                for a, h, wd, o in (((0, .104, .044, 0), (32, .072, .032, .016), (-32, .072, .032, -.016), (180, .035, .040, .044)) if l == 0 else ((0, .104, .11, 0),)): c = V(x, 0, z) - d * .052 + q * o + d * (.052 if a == 180 else 0); petal(b, (c[0], c[2]), g + a, h, wd, .020 if a else .026, 3, -.051)
''')
R('.088, l)\n        for k in range(1, 6)','.099, l)\n        for k in range(1, 6)'); R('OH + .44, .088, l)','OH + .44, .099, l)')
# hood
R('pr = [(0, 0), (.055, .0), (.055, .02), (.10, .10), (.115, .125), (.115, .145), (.09, .15), (.09, .185), (.14, .19), (.14, .235), (.39, .245), (.39, .29), (.415, .30), (.415, .335), (.44, .345), (.46, .42), (.50, .54), (.55, .62), (.555, .66), (.0, .70)]','pr = [(0, 0), (.020, 0), (.020, .012), (.058, .030), (.072, .100), (.072, .128), (.050, .132), (.050, .160), (.190, .166), (.190, .285), (.205, .292), (.205, .328), (.225, .336), (.240, .41), (.275, .51), (.320, .585), (.326, .625), (0, .66)]')
R('pr = [(0, 0), (.10, .1), (.14, .235), (.39, .245), (.44, .345), (.555, .66), (0, .70)]','pr = [(0, 0), (.07, .1), (.05, .16), (.19, .166), (.205, .33), (.326, .62), (0, .66)]')
i=s.index('        n = 44 if l == 0 else 22; W = 2 * (hw + .06)'); j=s.index('    # ---- bronze work: rope columns',i)
s=s[:i]+'''        n = 31 if l == 0 else 22; W = 2 * (hw + .05); e = W / n; b.mat(mat("LIMESTONE", (158, 145, 134))); b.ngon([(-W / 2, -.0215, z + .013), (W / 2, -.0215, z + .013), (W / 2, -.0745, z + .126), (-W / 2, -.0745, z + .126)]); b.mat(mat("LIMESTONE", S))
        for k in range(n):
            x = -W / 2 + e * (k + .5)
            if l: bead(b, x, -.055, z + .07, e * .36); continue
            b.ball((x, -.052, z + .076), (.040, .034, .056), 9, 6, -.9); g = np.linspace(-.12, PI + .12, 9); b.tube([(x + .054 * math.cos(a), -.062 + .022 * math.sin(a), z + .070 - .060 * math.sin(a) + (.045 if a < 0 or a > PI else 0)) for a in g], .0075, 4); b.box((x + e * .46, -.076, z + .016), (x + e * .54, -.03, z + .124), "b")
        n = 60 if l == 0 else 34
        for k in range(n): bead(b, -(hw + .05) + 2 * (hw + .05) * (k + .5) / n, -.050, z + .146, .013)
        n = 72 if l == 0 else 40
        for k in range(n): bead(b, -(hw + .20) + 2 * (hw + .20) * (k + .5) / n, -.205, z + .310, .015)
        n = 15; b.mat(mat("LIMESTONE", (206, 194, 182)))
        for k in range(n):                                                                                # palmettes and leaves alternate on the cyma
            x = -(hw + .20) + 2 * (hw + .20) * (k + .5) / n; e = 2 * (hw + .20) / n; b.at(rot((1, 0, 0), 17), (x, -.238, z + .345))
            for a in ((90, 62, 118, 36, 144) if l == 0 else (90, 50, 130)): petal(b, (.02 * math.cos(math.radians(a)), .02), a, .215 - .001 * abs(a - 90), .072 if l == 0 else .12, .034, 4 if l == 0 else 3, -.006)
            if l == 0:
                petal(b, (e * .5, .0), 90, .20, .075, .030, 4, -.004)
                for s in (1, -1): spiral_relief(b, (s * e * .25, .045), .034, 1.1, .016, .020, 8, 90, s, -.012, True)
            b.at()
'''+s[j:]
# joinery
R('B = mat("BRONZE", (84, 76, 72))','B = mat("BRONZE", (120, 108, 106))')
R('bar2(b, -.93, .93, 2.93, 3.20, y, .03); bar2(b, -.93, .93, 2.26, 2.33, y, .06); bar2(b, -.055, .055, .02, 3.0, y, .035, "btd")','bar2(b, -.93, .93, 2.99, 3.20, y, .03); bar2(b, -.93, .93, 2.255, 2.33, y, .045); bar2(b, -.030, .030, .02, 3.0, y, .030, "btd")')
R('((2.33, 2.93, .045), (.02, 2.26, .062))','((2.33, 2.99, .034), (.02, 2.26, .040))'); s=s.replace('bar2(b, s * .055, s * (.055 + st)','bar2(b, s * .030, s * (.030 + st)'); R('bar2(b, s * .055, s * .93, z1 - st','bar2(b, s * .030, s * .93, z1 - st'); R('bar2(b, s * .055, s * .93, z0, z0 + st','bar2(b, s * .030, s * .93, z0, z0 + st')
R('for u in (.24, .76): x = s * lerp(.10, .87, u); bar2(b, x - .009, x + .009','for u in (.15, .84): x = s * lerp(.07, .89, u); bar2(b, x - .007, x + .007')
# transom
R('b.mat(mat("PAINT", (150, 132, 130))); b.ngon([(-OW, y + .03, z0), (OW, y + .03, z0), (OW, y + .03, z1), (-OW, y + .03, z1)]); b.mat(B)','b.mat(B)')
R('b.grid(np.stack([f(1, 0), f(1, .026 if l < 2 else .03)], 1), flip=False)','b.grid(np.stack([f(1, -.004), f(1, .034)], 1), flip=False)\n            if l == 0 and abs(cx) < X - .02 and cz + dz * 1.22 < z1 - .14: c = cz + dz * 1.22 + .030; b.ngon([(cx - .030, y - .015, c - .006), (cx - .012, y - .015, c - .020), (cx + .012, y - .015, c - .020), (cx + .030, y - .015, c - .006), (cx + .010, y - .015, c + .010), (cx, y - .015, c + .030), (cx - .010, y - .015, c + .010)])')
i=s.index('        b.mat(mat("PAINT", (172, 132, 84)))\n'); j=s.index('        for x, zz, wd, h, c in ((-.42, 1.72',i); s=s[:i]+s[j:]
R('(-.42, 1.72, .112, .125, (176, 82, 104))','(-.42, 1.72, .112, .125, (176, 34, 44))'); R('(104, 160, 108))','(74, 164, 66))')
# lantern crown
R('[.012, .012, .026, .003], 5, False); b.ball(c + V(0, 0, h * .38), (.022, .022, .012), 6, 3)','[.015, .015, .040, .003], 5, False); b.ball(c + V(0, 0, h * .38), (.030, .030, .015), 6, 3)')
R('c + q * s * .030 + V(0, 0, h * .62), c + q * s * .062 + V(0, 0, h * .66), c + q * s * .066 + V(0, 0, h * .46)], [.009, .014, .013, .006]','c + q * s * .036 + V(0, 0, h * .64), c + q * s * .072 + V(0, 0, h * .68), c + q * s * .078 + V(0, 0, h * .44)], [.012, .021, .020, .009]')
open(p,'w').write(s)
p='src/b_butler.cpp'; s=open(p).read()
R('w.put("butler_door", fp(f, xd, 0, ZT), PI, 0, 0, W0);','w.put("butler_door", fp(f, xd, 0, ZT), PI, 0, 0, {250, 243, 231}); w.put("butler_pale", fp(f, xd, .46f, ZT + 4.105f), PI, 1.27f, .635f, {}, 1, .31f); w.put("butler_door_name", fp(f, xd, .375f, ZT + 3.92f), PI);')
R('xd + s * 2.02f, 0, 45.72f), PI, 0, 0, T)','xd + s * 2.0f, 0, 45.72f), PI, 0, 0, {250, 243, 231})')
R('.002f, 46.995f), PI, 0, 0, TL)','.002f, 46.975f), PI, 0, 0, {236, 220, 206}, .66f)'); R('0, 46.56f), PI, 0, 0, TL)','0, 46.56f), PI, 0, 0, {236, 220, 206})')
R('Fr q(w, f, {150, 150, 150}); q.m.box({xd + 2.40f, -.03f, 42.60f}, {xd + 2.86f, .02f, 42.84f}, M_IRON, 8); q.m.tint = {40, 40, 40}; q.m.box({xd + 2.43f, -.034f, 42.63f}, {xd + 2.83f, .02f, 42.81f}, M_DARK, 8);','Fr q(w, f, {150, 156, 158}); q.m.box({xd + 2.40f, -.026f, 42.26f}, {xd + 2.86f, .02f, 42.54f}, M_IRON, 8); q.m.tint = {40, 40, 40}; q.m.box({xd + 2.42f, -.029f, 42.28f}, {xd + 2.84f, .02f, 42.52f}, M_DARK, 8); q.m.tint = {96, 104, 106}; for (int k = 0; k < 6; k++) q.m.box({xd + 2.42f, -.033f, 42.292f + .038f * k}, {xd + 2.84f, .0f, 42.304f + .038f * k}, M_IRON, 8);')
R('addKit(w, "butler_dark", k, 1, 900, 0, 0); }','addKit(w, "butler_dark", k, 1, 900, 0, 0); k[0] = {}; k[0].inst = false; k[0].hall = 41; k[0].fc({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, M_GLASS); addKit(w, "butler_pale", k, 1, 900, 0, 0); }')
open(p,'w').write(s)
p='src/area_lettering.cpp'; s=open(p).read()
R('    signProto(w, "butler_dot", {60, 900}','    signProto(w, "butler_door_name", {20, 60, 400}, [=](MeshBuilder& b, int l) { const Tint gilt{190, 158, 108}; type(b, {{0, 0, .120f}}, "BUTLER", style(T_ROMAN, .170f, gilt, M_PAINT, RAISED, l, .98f, .022f)); type(b, {{0, 0, -.165f}}, "LIBRARY", style(T_ROMAN, .170f, gilt, M_PAINT, RAISED, l, 1.09f, .022f)); });\n    signProto(w, "butler_dot", {60, 900}')
open(p,'w').write(s)
