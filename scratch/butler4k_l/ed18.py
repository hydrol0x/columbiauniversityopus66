p='tools/blender/b_butler_carved.py'; s=open(p).read()
i=s.index('def strap(G, cx, s):'); j=s.index('# ---- framed reliefs under the three middle windows',i)
s=s[:i]+'''def knot(G, cx, s):      # half of the drapery between two swags, on the side s of cx (1748 s, square on): pleats behind a ring, a bunch with two folds, a fluttering ribbon end and a berry
    X = lambda x: cx + s * x
    def cloth(P):
        x = s * (P[0] - cx); z = P[2]; top = .375 - .35 * np.maximum(x - .02, 0); w = .125 + .06 * np.clip((.16 - z) / .1, 0, 1); f = np.min([np.abs(z - k - .05 * x) for k in (.135, .225)], 0)
        return np.maximum(np.maximum(.010 - x, x - w), np.maximum(np.maximum(.036 - z, z - top), -P[1] - .017 + .008 * np.exp(-(f / .011) ** 2) - .006 * np.sin(np.clip(x / .13, 0, 1) * PI)))
    G.apply((min(X(-.01), X(.24)), -.045, .01), (max(X(-.01), X(.24)), .02, .40), .003, cloth)
    def pleat(P): x = s * (P[0] - cx); z = P[2]; e = np.sqrt((x / .160) ** 2 + (np.maximum(z - .46, 0) / .125) ** 2); return np.maximum(np.maximum((e - 1) * .13, .30 - z), np.maximum(-x, -P[1] - .010 - .006 * np.cos(np.clip((x - .09) / .07, 0, 1) * 3 * PI)))
    G.apply((min(X(-.01), X(.20)), -.04, .27), (max(X(-.01), X(.20)), .02, .60), .003, pleat)
    G.tube([(X(.0), -.022, .378), (X(.06), -.026, .366), (X(.14), -.024, .325), (X(.21), -.018, .262)], [.008, .008, .009, .007], .003, sp=5)
    G.tube([(X(.010), -.020, .055), (X(.085), -.026, .030), (X(.155), -.026, .050), (X(.200), -.026, .115), (X(.250), -.026, .130), (X(.300), -.022, .100)], [.008, .010, .010, .010, .010, .007], .003, sp=6)
    for a, b in (((.215, .100), (.235, .038)), ((.250, .108), (.275, .036)), ((.285, .095), (.318, .050))): G.tube([(X(a[0]), -.014, a[1]), (X((a[0] + b[0]) / 2 - .006), -.024, (a[1] + b[1]) / 2), (X(b[0]), -.012, b[1])], [.012, .017, .010], .003, sp=5)
    G.ell((X(.352), -.012, .055), (.013, .013, .013), .003)
def hoop(G, cx):
    G.torus((cx, -.024, .49), .082, .018, .003, (0, 1, 0)) if hasattr(G, "torus") else G.tube([(cx + .082 * math.cos(a), -.024, .49 + .082 * math.sin(a)) for a in np.linspace(0, 2 * PI, 21)], [.018] * 21, .003, sp=2)
    G.ell((cx, -.014, .49), (.066, .012, .066), .003)
def swagend(tris):      # one whole knot, for the ends of the row
    G = Grid((-.40, -.075, -.02), (.40, .02, .62), .0050); [knot(G, 0, s) for s in (1, -1)]; hoop(G, 0); return G.mesh("swagend", mat("LIMESTONE"), tris)
def swag(tris):
    h = .0050; W = SW / 2; G = Grid((-W, -.075, -.02), (W, .02, .62), h); m = mat("LIMESTONE"); rs = np.random.RandomState(9)
    def crescent(P):                                                                                    # round below, slightly hollow above
        x, z = P[0], P[2]; lo = .055 + .235 * (np.abs(x) / .42) ** 2.0; hi = .400 + .05 * (np.abs(x) / .40) ** 2; return np.maximum(np.maximum(lo - z, z - hi) * .8, np.maximum(np.abs(x) - .395, np.abs(P[1]) - .014))
    G.apply((-.44, -.04, .03), (.44, .02, .48), .006, crescent)
    def leaf(cx, cz, a, L, y0):                                                                         # five-lobed leaf lying like a shingle, its tip proud of the row below
        ca, sa = math.cos(a), math.sin(a)
        def f(P): dx, dz = P[0] - cx, P[2] - cz; u, v = dx * ca + dz * sa, dz * ca - dx * sa; r = np.sqrt(u * u + v * v); R = L * (.60 + .42 * np.abs(np.cos(2.5 * np.arctan2(v, u))) ** .8); return np.maximum((r - R) * .75, -(y0 + .017 * np.clip((u + L) / (2 * L), 0, 1) - .005 * np.abs(v) / L) - P[1])
        G.apply((cx - L * 1.1, -.06, cz - L * 1.1), (cx + L * 1.1, .02, cz + L * 1.1), .0015, f)
    for s in (1, -1):
        G.tube([(0, -.022, .052), (s * .15, -.022, .075), (s * .29, -.021, .155), (s * .42, -.018, .275), (s * .47, -.014, .305)], [.010, .010, .010, .009, .006], .003, sp=5)      # cord along the rim
        for r in range(5):
            n = (6, 6, 6, 5, 5)[r]
            for i in range(n):
                x = (i + .5 + .25 * (r % 2)) / n * .375 + .008 * rs.randn(); lo = .055 + .235 * (x / .42) ** 2; hi = .420 + .05 * (x / .40) ** 2; z = lerp(lo + .040, hi - .030, (r + .1 + .10 * rs.randn()) / 4.2); leaf(s * x, z, (math.radians(-104 + 62 * x / .4 + 22 * rs.randn())) if s > 0 else PI - math.radians(-104 + 62 * x / .4 + 22 * rs.randn()), .054 + .006 * rs.rand(), .017 + .003 * rs.rand())
        knot(G, s * W, -s); hoop(G, s * W)
    G.ell((0, -.036, .330), (.012, .010, .012), .002)
    for i in range(5): a = i * PI * .4 + PI / 2; G.ell((.028 * math.cos(a), -.034, .330 + .028 * math.sin(a)), (.019, .010, .014), .002, rot((0, -1, 0), math.degrees(a)))
    return G.mesh("swag", m, tris)

'''+s[j:]
s=s.replace('swag([6000, 1500, 260])','swag([9000, 2200, 420])').replace('swagend([1600, 500, 120])','swagend([3000, 800, 160])')
open(p,'w').write(s)
p='src/b_butler.cpp'; s=open(p).read()
a='const float q = clampf((-v.p.y - .013f) / .02f, 0, 1) * clampf((.50f - std::fabs(v.p.x)) / .08f, 0, 1);'
assert s.count(a)==1
s=s.replace(a,'const float q = clampf((.42f - v.p.z) / .22f, .15f, 1) * clampf((.50f - std::fabs(v.p.x)) / .08f, 0, 1);')
open(p,'w').write(s)
