f='tools/blender/alma.py'; s=open(f).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# pedestal
i=s.index("    for s in (1, -1):                                                                                                       # sloping shoulders"); j=s.index("    if lod < 2:\n        zc = -.105 - MH"); s=s[:i]+s[j:]
r('g = mat("LIMESTONE", BLOCK)','g = mat("GRANITE", BLOCK)'); r('b.mat(mat("LIMESTONE", tuple(int(v * .80) for v in BLOCK)))','b.mat(mat("GRANITE", (90, 110, 100)))')
r('b.box((s * 1.035 - .0035, -1.4010, zc - BH), (s * 1.035 + .0035, -1.39, zc), skip="bd")                                                                          # block joints','b.box((s * 1.006 - .008, -1.4012, zc - BH), (s * 1.006 + .008, -1.39, zc), skip="bd")                                                                          # joints of the three blocks, green from the bronze')
r('b.text(t, .30, (x, -1.40, zc - .598), .020, 1.10, dims=(w, .195), light=True, res=2) for t, x, w in (("ALMA", -.552, .765), ("MATER", .475, .840))','b.text(t, .30, (x, -1.40, zc - .586), .020, 1.10, dims=(w, .196), light=True, res=2) for t, x, w in (("ALMA", -.532, .821), ("MATER", .4985, .895))')
r("(-2.12, -1.80), (2.12, -1.80), (2.12, 1.80), (-2.12, 1.80))]); fine(b, 2.12, 1.80, z - .68, z, m); bot = z - .68","(-2.07, -1.88), (2.07, -1.88), (2.07, 1.80), (-2.07, 1.80))]); fine(b, 2.07, 1.88, z - .68, z, m); bot = z - .68")
# marble
i=s.index("def slab(b, hx, hy, z0, z1, lod):"); j=s.index("def build(parts=\"all\"):")
s=s[:i]+'''def marble(P, N, A):
    """the ground of the breccia (4K film, seconds 240 and 256): dark maroon, green-black and grey, clouded, with a few flesh-coloured lumps"""
    import b_statues as bs
    q = P / SIZE; u = np.where(np.abs(N[:, 1]) > np.abs(N[:, 0]), q[:, 0], q[:, 1] + 3.7); z = q[:, 2] - q[:, 2].min(); a = np.stack([u * .85 + z * .55, z * 1.5 - u * .45, 0 * u], 1); n = bs.fbm(a, 3.1, 4, 3); k = bs.fbm(a, 4.3, 4, 21); g = bs.fbm(a, 26, 2, 9); w = bs.fbm(a, 9, 3, 33)
    c = bs.mix(bs.rgb(104, 62, 66), bs.rgb(60, 62, 58), (n - .44) * 7); c = bs.mix(c, bs.rgb(112, 108, 104), np.clip((k - .56) * 6, 0, .8)); c = bs.mix(c, bs.rgb(52, 46, 48), np.clip((w - .55) * 5, 0, .8)); f = (N[:, 1] < -.5) & (P[:, 1] < 0)
    for x, y, rx, ry in ((-1.02, .13, .09, .11), (-.16, .05, .11, .045), (.06, .05, .12, .04), (.52, .33, .16, .05), (.80, .38, .15, .06)): c = bs.mix(c, bs.rgb(176, 134, 136) if x < .7 else bs.rgb(140, 134, 142), np.clip(1.6 - 1.6 * np.hypot((u - x) / rx, (z - y) / ry) + (w - .5) * 3, 0, .75) * f)
    return np.clip(c * (.62 + .76 * g[:, None]), 0, 1)
VEINS = [  # the front face in the film: width, points (x from the middle, height; units of SIZE); drawn by eye
    (.019, [(-.145, .47), (-.128, .36), (-.122, .26), (-.100, .14), (-.092, .0)]), (.017, [(-.38, .03), (-.29, .10), (-.23, .16), (-.12, .21)]), (.010, [(-.90, .02), (-.78, .08), (-.60, .09), (-.42, .06), (-.36, .08)]), (.018, [(.25, .01), (.42, .09), (.62, .19), (.78, .28), (.95, .34), (1.03, .45)]), (.012, [(.97, .46), (1.08, .33), (1.20, .20), (1.34, .10)]), (.009, [(.75, .0), (.86, .13), (.93, .25), (1.03, .34)]),
    (.008, [(-1.33, .16), (-1.16, .29), (-.90, .36), (-.66, .43)]), (.009, [(-1.36, .33), (-1.10, .27), (-.90, .20), (-.74, .0)]), (.007, [(-.07, .30), (.12, .36), (.28, .40), (.42, .46)]), (.012, [(-1.05, .46), (-.90, .44), (-.76, .46)]), (.007, [(1.36, .40), (1.18, .30), (1.02, .22), (.90, .10)]), (.006, [(-.60, .45), (-.46, .34), (-.30, .30), (-.13, .33)]), (.006, [(.05, .02), (.14, .16), (.13, .30), (.30, .45)]), (.007, [(-.80, .10), (-.60, .25), (-.44, .40), (-.36, .47)]), (.006, [(.45, .46), (.60, .36), (.80, .30), (.92, .18)])]
def slab(b, hx, hy, z0, z1, lod):
    """the slab under the plinth: a clouded dark breccia in a net of soft white and greenish veins; two or three broad ones, then finer and finer, all branching and wandering"""
    b.rect([(-.004, z0), (-.004, z1 - .008), (-.012, z1)], hx, hy); H = z1 - z0; rs = np.random.RandomState(41)
    if lod == 2: return
    vm = [mat("MARBLE", c) for c in ((214, 220, 214), (168, 166, 168), (122, 114, 120), (182, 206, 190))]; bs_ = __import__("b_statues"); gm = bs_.mark("MARBLE", 9, marble)
    for f_, (u, o, half) in enumerate([(V(1, 0, 0), V(0, -hy, 0), hx), (V(0, 1, 0), V(hx, 0, 0), hy), (V(-1, 0, 0), V(0, hy, 0), hx), (V(0, -1, 0), V(-hx, 0, 0), hy)]):
        out = unit(o); at = lambda p, e: o + u * p[0] + V(0, 0, z0 + p[1]) + out * e; st = (.040, .12)[lod]; n = int(2 * half / st); m = max(3, int(H / st)); b.mat(gm); b.grid(A([[at((x, z), 0) for z in np.linspace(0, H - .008, m + 1)] for x in np.linspace(-half, half, n + 1)])); cnt = [0]
        def vein(P_, w, col, kids):
            P_ = spline(A(P_, float), 9); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; k = max(4, int(L_[-1] / (.022, .07)[lod])); t = np.linspace(0, L_[-1], k); p = np.stack([np.interp(t, L_, P_[:, 0]), np.interp(t, L_, P_[:, 1])], 1); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); nr = np.stack([-d[:, 1], d[:, 0]], 1)
            j = rs.normal(0, 1, k); j = np.convolve(j, (.25, .5, .25), "same") * .011 + np.convolve(rs.normal(0, 1, k), np.ones(7) / 7, "same") * .028; j[0] *= .3; j[-1] *= .3; p = p + nr * j[:, None]; W = w * np.exp(np.convolve(rs.normal(0, .8, k), (.3, .4, .3), "same")) * np.interp(np.arange(k), (0, 2, k - 3, k - 1), (.3, 1, 1, .15)); cnt[0] += 1; e = .0010 + cnt[0] * 4e-6; ok = (np.abs(p[:, 0]) < half - W - .002) & (p[:, 1] > W + .002) & (p[:, 1] < H - W - .010); b.mat(vm[col])
            for i in range(k - 1):
                if ok[i] and ok[i + 1]: b.ngon([at(p[i] - nr[i] * W[i], e), at(p[i + 1] - nr[i + 1] * W[i + 1], e), at(p[i + 1] + nr[i + 1] * W[i + 1], e), at(p[i] + nr[i] * W[i], e)])
            for _ in range(kids):
                i = rs.randint(1, k - 1); a = math.atan2(d[i, 1], d[i, 0]) + rs.choice((-1, 1)) * rs.uniform(.25, .9) + (PI if rs.rand() < .4 else 0); l = rs.uniform(.08, .32); q = p[i] + l * V(math.cos(a), math.sin(a), 0)[:2]; vein([p[i], (p[i] + q) / 2 + rs.normal(0, .015, 2), q], max(w * rs.uniform(.18, .5), .0011), min(col % 3 + rs.randint(0, 2), 2), 1 if kids > 2 and rs.rand() < .6 else 0)
        big = VEINS if f_ == 0 else [(w, [(half / hx * x * (1 if f_ == 2 else -1), z) for x, z in q]) for w, q in VEINS]; big = big[::1 if lod == 0 else 2]
        for w, q in big: vein(q, w * .5, 3 if w > .015 else 0 if w > .008 else 1, (4, 0)[lod])
        for _ in range(int((58, 8)[lod] * half / 1.37)): c = V(rs.uniform(-half, half), rs.uniform(0, H), 0)[:2]; a = rs.choice((-1, 1)) * rs.uniform(.2, 1.1); l = rs.uniform(.10, .45); v = V(math.cos(a), math.sin(a), 0)[:2] * l / 2; vein([c - v, c + rs.normal(0, .02, 2), c + v], rs.uniform(.0009, .0024), rs.choice(3, p=(.3, .4, .3)), (1, 0)[lod])
'''+s[j:]
r("bs.MARK.clear(); bs.MARK[DARK] = bronze;","bs.MARK[DARK] = bronze;")
open(f+'.n','w').write(s); import os; os.replace(f+'.n',f)
