"""The bronze doors of the Cathedral of St John the Divine, one leaf 1.49 x 5.35 m at its real size, foot in the middle at the origin, after a photograph taken square to them (Flickr 43983424@N04, no. 47637440101, looked at only) and the landmark report
LP-2585: seven rows of two panels, in the top row an upright oval with a figure laid over the middle, the two lowest rows round medallions in square frames, a plain strip at the foot; vines on the stiles and
on the head, reeded stiles beside the medallions. What the panels tell is ours. Takes the place of `door` in b_cathedral.py.
blender -b -P tools/blender/b_cathdoors.py -- OUTDIR"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_cathedral import *
if not hasattr(bpy.types.Mesh, "use_auto_smooth"):      # Blender 4.1 and later: the libraries here were written for the auto smooth of before
    bpy.types.Mesh.use_auto_smooth = bpy.props.BoolProperty(); bpy.types.Mesh.auto_smooth_angle = bpy.props.FloatProperty(update=lambda me, c: me.set_sharp_from_angle(angle=me["auto_smooth_angle"] if "auto_smooth_angle" in me else .52))
    if not hasattr(bpy.types.Mesh, "calc_normals_split"): bpy.types.Mesh.calc_normals_split = lambda me: None
W, H = 1.49, 5.35
X = [(-.375, -.045), (.060, .395)]                                    # the two columns, as parts of the width from the middle
Z = [(.842, .958), (.702, .813), (.566, .679), (.431, .544), (.300, .413), (.168, .275), (.048, .151)]      # rows from the top, as parts of the height
def bronze(): return mat("BRONZE", (74, 88, 82))
def vine(G, p, q, seed, r=.042):
    """a stem that swings from side to side, a leaf in every bend and grapes over against it"""
    rs = np.random.RandomState(seed); p, q = V(*p), V(*q); d = q - p; L = np.linalg.norm(d); d = d / L; s = V(d[2], 0, -d[0]); n = max(2, int(L / .135)); P = [p + d * L * i / (2 * n) + s * (r * .55 * math.sin(i * PI / 2)) for i in range(2 * n + 1)]; G.tube(P, .0075, .006, sp=3)
    for i in range(n):
        c = p + d * L * (i + .5) / n; e = 1 if i % 2 else -1; a = c + s * e * r * .35
        G.ell(a + V(0, -.003, 0), (.024, .010, .024), .008)
        for t in (-1.7, -.85, 0., .85, 1.7): u = s * e * math.cos(t) + d * math.sin(t); G.ell(a + u * .030 + V(0, -.004, 0), (.021, .009, .021), .005)
        g = c - s * e * r * .55 + d * .03
        for k in range(6): G.ell(g + s * rs.uniform(-.014, .014) - d * (k * .0100 - .02) + V(0, -.007, 0), .0118, .002)
def ring(G, cx, cz, rx, rz, w, y):
    def f(P): q = np.sqrt(((P[0] - cx) / rx) ** 2 + ((P[2] - cz) / rz) ** 2); return np.maximum(np.abs(q - 1) * min(rx, rz) - w, np.abs(P[1] - y) - w * .9)
    G.apply(V(cx - rx - w, y - w, cz - rz - w), V(cx + rx + w, y + w, cz + rz + w), .004, f)
def scene(G, k, x0, x1, z0, z1, seed):
    """round medallions: rays, hills, trees, water; no figures"""
    rs = np.random.RandomState(seed); cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2, min(x1 - x0, z1 - z0) / 2 - .018; at = lambda a, q: (cx + math.cos(a) * q, -.036, cz + math.sin(a) * q); ring(G, cx, cz, r, r, .009, -.045)
    if k == 0: [G.tube([at(a, r * .18), at(a, r * .88)], [.003, .008], .004) for a in np.linspace(.1, PI - .1, 17)]; G.tube([(cx, -.035, cz - r * .7), (cx, -.05, cz - r * .1)], .030, .01)
    elif k == 1: [G.tube([(cx + t * r * .9 * math.sqrt(max(0, 1 - (q / r) ** 2)), -.034, cz + q + .006 * math.sin(t * 9 + i)) for t in np.linspace(-1, 1, 9)], .006, .005) for i, q in enumerate(np.linspace(-r * .75, 0, 8))]; [G.ell((cx + rs.uniform(-.5, .5) * r, -.034, cz + r * rs.uniform(.30, .65)), (.055, .012, .022), .01) for _ in range(6)]
    elif k == 2:
        for t in (-.45, .02, .48):
            G.tube([(cx + t * r, -.036, cz - r * .7), (cx + t * r + .01, -.044, cz + r * .2)], [.014, .007], .006)
            for _ in range(9): G.ell((cx + t * r + rs.uniform(-.05, .05), -.040, cz + r * rs.uniform(.12, .62)), .022, .007)
    else:
        for i, q in enumerate((.35, .05, -.3)): G.tube([(cx + t * r * .85, -.034 - i * .004, cz + r * (q + .18 * math.sin(t * 3 + i * 2) - .1 * abs(t))) for t in np.linspace(-1, 1, 8)], .026, .014)
        G.ell((cx - r * .2, -.046, cz - r * .35), (.060, .018, .036), .012)
def carve(G):
    x = lambda t: t * W; z = lambda t: t * H; vx = (-.445, .0075, .448)
    for t in vx: vine(G, (x(t), -.062, z(.295)), (x(t), -.062, z(.965)), int(t * 100) + 60)
    vine(G, (x(-.42), -.062, z(.980)), (x(.42), -.062, z(.980)), 7)
    for j, (a, c) in enumerate(Z):
        for i, (p, q) in enumerate(X):
            x0, x1, z0, z1 = x(p), x(q), z(a), z(c); w, h = x1 - x0, z1 - z0; cx = (x0 + x1) / 2
            if j >= 5: scene(G, (j * 2 + i) % 4, x0, x1, z0, z1, j * 5 + i); continue
            rs = np.random.RandomState(200 + j * 7 + i); n = 2 if j == 0 else rs.randint(2, 4); o = (.10 if i else -.10) * w if j == 0 else 0; G.tube([(x0 + .01, -.034, z0 + .02), (x1 - .01, -.034, z0 + .028)], .017, .01)
            for k in range(n): small(G, cx + o + (k - (n - 1) / 2) * w * .29, z0 + h * .05, h * rs.uniform(.78, .90), 300 + j * 31 + i * 7 + k, -.040, rs.uniform(-.12, .12))
            if j % 3 == 1: G.box((cx + w * rs.choice((-.36, .36)), -.036, z0 + h * .22), (w * .07, .014, h * .18), .004, .006)
            elif j % 3 == 2: G.tube([(x0 + w * .08, -.034, z0 + h * .1), (x0 + w * .10, -.036, z0 + h * .62), (x0 + w * .2, -.034, z0 + h * .9)], [.013, .010, .006], .008, sp=4)
    cz = z(.900); rx, rz = .215, .345; G.apply(V(-rx, -.075, cz - rz), V(rx, 0, cz + rz), .004, lambda P: np.maximum((np.sqrt((P[0] / rx) ** 2 + ((P[2] - cz) / rz) ** 2) - 1) * rx, np.abs(P[1] + .045) - .020)); ring(G, 0, cz, rx, rz, .013, -.068)
    for a in np.linspace(0, 2 * PI, 34, endpoint=False): G.ell((rx * math.cos(a), -.082, cz + rz * math.sin(a)), (.013, .008, .013), .004)
    small(G, 0, cz - rz * .86, rz * 1.62, 777, -.078, 0.)
    for s in (-1, 1): G.ell((s * W * .445, -.070, z(.968)), (.050, .020, .058), .006)
def leaf():
    lods = []; x = lambda t: t; g = .009
    for l in range(3):
        b = Build(); b.mat(bronze()); cbox(b, (0, -.014, .5), (.5, .024, .5))      # the ground of the panels lies at y = -.038
        y1 = -.030 if l < 2 else -.034; bars = [(-.5, X[0][0]), (X[0][1], X[1][0]), (X[1][1], .5)]; zs = [(Z[0][1], 1.)] + [(Z[j + 1][1], Z[j][0]) for j in range(6)] + [(.036, Z[6][0]), (0., .008)]
        for p, q in bars: cbox(b, ((p + q) / 2, y1, .5), ((q - p) / 2, .028, .5))
        for p, q in zs:
            for u, v in X: cbox(b, ((u + v) / 2, y1 + .0005, (p + q) / 2), ((v - u) / 2, .027, (q - p) / 2))
        if l == 0:
            for a, c in Z:      # a thin roll round every panel, standing over the frame
                for u, v in X:
                    for p, q in (((u + v) / 2, a), ((u + v) / 2, c)): cbox(b, (p, -.060, q), ((v - u) / 2 + .004, .0045, .0013))
                    for p in (u, v): cbox(b, (p, -.060, (a + c) / 2), (.0045, .0045, (c - a) / 2))
            for p, q in bars:      # reeds beside the medallions, a band over them
                for i in range(5): t = p + (q - p) * (i + .5) / 5; cbox(b, (t, -.061, .150), ((q - p) * .055, .006, .128))
                cbox(b, ((p + q) / 2, -.062, .2885), ((q - p) / 2, .008, .0045))
        o = b.obj("leaf", 30); o.data.transform(mathutils.Matrix.Diagonal((W, 1, H, 1))); lods.append([o])
        G = Grid((-W / 2, -.115, 0), (W / 2, -.012, H), g if l < 2 else .014); carve(G); q = G.mesh("r", bronze(), (26000, 5200, 900)[l]); lods[-1].append(q)
    return ship_("cath_doorleaf", lods, (9, 30, 1e9), ao=.12, ground=False)
if __name__ == "__main__":
    names, shot = args(); reset(); leaf()
    if shot:
        ob = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        for o in ob:
            for m in o.data.materials: m.diffuse_color = (.35, .4, .38, 1)
        for o in ob[2:]: o.hide_render = True
        preview(os.path.join(shot, "leaf.png"), ob[:2], (0.5, -4.2, 4.6), (0, 0, 4.3), (900, 1000), 16)
