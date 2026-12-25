"""Head, hands and arms, eyes, brows, lashes and hair in three ranges with their pictures; the skin's colour and the hair come from MakeHuman's CC0 assets, pores, sheen and openness are made here.
usage: blender -b -P skin.py -- base.npz ASSETS OUTDIR [skin=NAME] [tone=R,G,B] HAIR...      tone: the colour of the middle of the face, linear      ASSETS: the unpacked pack makehuman_system_assets; HAIR: names in its hair folder, the first is the player's"""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose, raster, pack, fit, cut; from skeleton import *; from sew import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); AS, OUT = A[1], A[2]; SKIN = ([x[5:] for x in A[3:] if x.startswith('skin=')] or ['young_caucasian_male2'])[0]; TONE = [np.array([float(y) for y in x[5:].split(',')]) for x in A[3:] if x.startswith('tone=')]; MAN = '_male' in SKIN; A = [x for x in A if not x.startswith(('skin=', 'tone='))]; SKIN = [AS + '/skins/%s/%s' % (SKIN, f) for f in sorted(os.listdir(AS + '/skins/' + SKIN)) if 'diffuse' in f and f.endswith('.png')][0]; J = d['joints']; V = d['vp']; W = d['W']; G = list(d['groups']); F = [[tuple(int(x) for x in q) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body']; VT = np.stack([d['vt'][:, 0], 1 - d['vt'][:, 1]], 1); body = BVHTree.FromPolygons(V.tolist(), [[a for a, _ in q] for q in F]); FN = pack.normals(V, np.array([(q[0][0], q[j][0], q[j + 1][0]) for q in F for j in range(1, len(q) - 1)]))
def whole(lods):      # head, hands and arms meet without an edge: all of them have the normals of the body in one piece
    for L in lods: L['n'] = FN[near(L['v'], V)]
    return lods
def spread(p, q, w, n=4):      # w, known at q, at the places p: a mean of the nearest, without steps
    t = KDTree(len(q)); [t.insert(Vector(x), i) for i, x in enumerate(q)]; t.balance(); out = np.zeros((len(p), w.shape[1]))
    for i, x in enumerate(p): f = t.find_n(Vector(x), n); k = np.array([1 / (1e-9 + z ** 2) for _, _, z in f]); out[i] = k @ w[[j for _, j, _ in f]] / k.sum()
    return out
def sides(m):      # of how many faces each edge is part
    n = np.zeros(len(m.edges), int); e = np.zeros(len(m.loops), int); m.loops.foreach_get('edge_index', e); np.add.at(n, e, 1); return n
def part(name, v, vt, faces, w, sizes, trees, far=.12, flat=False, finer=0, also=None):
    """one mesh with the uv it has -> ranges; openness by point"""
    ids = sorted({a for q in faces for a, _ in q}); re = {a: i for i, a in enumerate(ids)}; v, w = v[ids], w[ids]; o = new(v, [[re[a] for a, _ in q] for q in faces]); m = o.data; m.uv_layers.new(name='uv'); uv = np.array([vt[b] for q in faces for _, b in q]); u2 = uv.copy(); u2[:, 1] = 1 - u2[:, 1]; m.uv_layers[0].data.foreach_set('uv', u2.ravel())
    if also is not None: m.uv_layers.new(name='also'); m.uv_layers[1].data.foreach_set('uv', also.ravel()); m.uv_layers.active_index = 0
    if finer:      # rounder than it came
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = finer; bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m; v2 = get(m, 'co', 3, len(m.vertices)); w = spread(v2, v, w); rim = np.zeros(len(v2), int); np.add.at(rim, np.array([tuple(e.vertices) for e, q in zip(m.edges, sides(m)) if q == 1]).ravel(), 1); v2[rim > 0] = [body.find_nearest(Vector(q))[0] for q in v2[rim > 0]]; m.vertices.foreach_set('co', v2.ravel()); v = v2; u2 = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u2); uv = u2.reshape(-1, 2).copy(); uv[:, 1] = 1 - uv[:, 1]
    if also is not None: m.uv_layers[1].data.foreach_get('uv', q_ := np.zeros(len(m.loops) * 2)); also = q_.reshape(-1, 2); m.uv_layers.remove(m.uv_layers[1])
    lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); hn = pack.normals(v, vi[lp]); ao = np.ones(len(v)) if flat else open_(v, hn, trees, 48, far); got = (o, v, uv, lp, vi, hn, w, ao, ranges(o, v, hn, w, sizes, mirror=1)); return got if also is None else got + (also,)
def keep(name, lods): np.savez_compressed(OUT + '/%s.npz' % name, n=len(lods), **{k + str(i): x[k] for i, x in enumerate(lods) for k in x}); print(name, [len(x['tri']) for x in lods], 'triangles')
def picture(p, box=(0, 0, 1, 1)):      # box: left, top, right, bottom -> N x N x 4, as stored
    im = bpy.data.images.load(p); w, h = im.size; a = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; x = (box[0] + (np.arange(N) + .5) / N * (box[2] - box[0])) * w - .5; y = (box[1] + (np.arange(N) + .5) / N * (box[3] - box[1])) * h - .5; x0 = np.clip(np.floor(x).astype(int), 0, w - 2); y0 = np.clip(np.floor(y).astype(int), 0, h - 2); fx = np.clip(x - x0, 0, 1)[None, :, None]; fy = np.clip(y - y0, 0, 1)[:, None, None]; return (a[y0][:, x0] * (1 - fx) + a[y0][:, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1][:, x0] * (1 - fx) + a[y0 + 1][:, x0 + 1] * fx) * fy
def uv0(o):      # one uv a point
    m = o.data; vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); u = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); out = np.zeros((len(m.vertices), 2)); out[vi] = u; out[:, 1] = 1 - out[:, 1]; return out
def soft(a, s): k = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)); return np.fft.ifft2(np.fft.fft2(a) * np.exp(-(k / s) ** 2)).real
def blur(a, s): k = np.exp(-np.arange(-3, 4) ** 2 / (2. * s * s)); k /= k.sum(); return sum(w * v * np.roll(a, (i - 3, j - 3), (0, 1)) for i, w in enumerate(k) for j, v in enumerate(k))      # by pixels, for pictures of any size
def toned(c):
    """the pictures of skin are orange and far apart in brightness: the middle of the face gets the colour that was asked for, what differs from it keeps its brightness and half its colour"""
    if not TONE: return c
    lin = lambda x: np.where(x < .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); f = lin(picture(SKIN, (.64, .17, 1, .86))[int(.45 * N):int(.62 * N), ..., :3].reshape(-1, 3)); m = np.median(f, 0); y = lin(c); W_ = np.array([.2126, .7152, .0722]); q = np.maximum(y, 1e-5) / m; l = np.maximum(y @ W_, 1e-5) / (m @ W_)
    y = TONE[0] * np.sqrt(q * l[..., None]); return np.clip(np.where(y < .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055), 0, 1)
def grown(h_, p, out, kind='hair', far=.06):
    """how much of the hair h_ covers each place p of the head, looking that way: the cards' own cover counts, not their outline"""
    k = fit.load(AS + '/%s/%s/%s' % (kind, h_, h_), d); v = pose.posed(d, k['v'], k['w'])[0]; T, U = [], []
    for f in k['f']:
        for j in range(1, len(f) - 1): q = (f[0], f[j], f[j + 1]); T.append([a for a, _ in q]); U.append([k['vt'][b] for _, b in q])
    al = picture([AS + '/%s/%s/%s' % (kind, h_, f) for f in sorted(os.listdir(AS + '/%s/%s' % (kind, h_))) if f.endswith('.png')][0])[..., 3]; t = BVHTree.FromPolygons(v.tolist(), T); r = np.zeros(len(p))
    for i, (a, o) in enumerate(zip(p, out / np.linalg.norm(out, axis=1, keepdims=True))):
        at, left = Vector(a), far
        for _ in range(5):
            q, _, n, s = t.ray_cast(at, Vector(o), left)
            if q is None: break
            A_, B_, C_ = v[T[n]]; e0, e1, e2 = B_ - A_, C_ - A_, np.array(q) - A_; G_ = np.array([[e0 @ e0, e0 @ e1], [e0 @ e1, e1 @ e1]]); x, y = np.linalg.solve(G_ + np.eye(2) * 1e-14, [e2 @ e0, e2 @ e1]); u = (1 - x - y) * U[n][0] + x * U[n][1] + y * U[n][2]
            r[i] = max(r[i], al[int((1 - u[1] % 1.0001) * (N - 1)), int(u[0] % 1.0001 * (N - 1))])
            if r[i] > .9: break
            at = q + Vector(o) * .0004; left -= s + .0004
    return r
def alive(c, X, Y, Z, hit):
    """what a face has besides its colour: dark edges of the lids, shaded sockets, blood in cheeks, nose, ears and chin, blotches, and the shadow of the hair along its edge"""
    e = J[ID['eye_l']]; y = np.abs(Y); at = lambda ay, az, r, rz=None: np.exp(-((y - ay) / r) ** 2 - ((Z - az) / (rz or r)) ** 2) * (X > e[0] - .035); g = np.ones((N, N, 3)); mix = lambda m, k: g.__imul__(1 - m[..., None] * (1 - np.array(k)))
    near__ = lambda t, m: np.array([t.find_nearest(Vector(q))[3] for q in np.stack([X[m], Y[m], Z[m]], 1)]); lid = hit & (np.abs(y - abs(e[1])) < .024) & (np.abs(Z - e[2]) < .018) & (X > e[0] - .02); m = np.zeros((N, N)); d_ = near__(et, lid); m[lid] = np.exp(-(d_ / .0016) ** 2); m = soft(m, 260); mix(np.clip(m, 0, 1), (.80, .68, .66)); wet = np.zeros((N, N)); wet[lid] = np.clip((.0013 - d_) / .0005, 0, 1); wet = np.clip(soft(wet, 300), 0, 1)
    mix(at(abs(e[1]) - .003, e[2] + .004, .019, .013), (.98, .95, .945)); mix(at(abs(e[1]) - .002, e[2] - .014, .016, .006), (.98, .94, .95)); mix(at(.041, e[2] - .038, .026), (1.01, .975, .972)); mix(at(0, e[2] - .038, .015, .014), (1.01, .965, .96)); mix(np.clip((y - .066) / .008, 0, 1) * np.clip(2 - np.abs(Z - e[2] + .015) / .025, 0, 1), (1.04, .90, .89))
    g *= (1 + .012 * noise(N, 9, 21))[..., None] * (1 + noise(N, 22, 22)[..., None] * np.array([.002, -.006, -.006])); hair = np.zeros((N, N)); under = np.ones((N, N)); m = hit & (Z > e[2] - .05) & (X > J[ID['head']][0] - .05)
    for h_ in A[3:5]:
        if h_.startswith('short'): q = cut.inside(np.stack([X, Y, Z], -1), J); hair += np.exp(-(np.minimum(q, 0) / .007) ** 2) * hit / len(A[3:5]); under = np.minimum(under, np.clip((q + .0035 + .0012 * noise(N, 60, 25)) / .008, 0, 1) * hit); continue
        k = fit.load(AS + '/hair/%s/%s' % (h_, h_), d); q = np.zeros((N, N)); q[m] = np.clip(1 - near__(BVHTree.FromPolygons(pose.posed(d, k['v'], k['w'])[0].tolist(), [[a for a, _ in f] for f in k['f']]), m) / .013, 0, 1) ** 1.5; hair += soft(q * np.clip((Z - e[2] + .05) / .05, 0, 1), 70) / len(A[3:5]); a_ = np.zeros((N, N)); all_ = hit & (Z > e[2] - .05); all_[::2] = False; all_[:, ::2] = False; pts = np.stack([X[all_], Y[all_], Z[all_]], 1); a_[all_] = grown(h_, pts, pts - [J[ID['head']][0] + .02, 0, e[2] + .02]); a_[::2] = a_[1::2]; a_[:, ::2] = a_[:, 1::2]; under = np.minimum(under, a_)
    mix(np.clip(hair, 0, 1), (.88, .84, .82))
    if MAN: mix(np.exp(-((Z - e[2] + .088) / .036) ** 2) * np.clip((e[2] - .042 - Z + .5 * np.clip(y - .042, 0, .03)) / .014, 0, 1) * np.clip((Z - e[2] + .135) / .02, 0, 1) * np.clip((X - e[0] + .098 - .3 * np.clip(-.045 - Z + e[2], 0, .05)) / .020, 0, 1) * (1 - np.exp(-(y / .031) ** 2 - ((Z - e[2] + .076) / .013) ** 2)) * (1 + .22 * noise(N, 300, 23)), (.91, .92, .935) if not TONE or TONE[0][1] > .1 else (.92, .90, .88))      # shaved this morning
    u = soft(raster.spread(under[..., None], hit, 40)[..., 0], 50); return np.clip(c * g, 0, 1), np.clip((u - .42) * 2.6 + .35 * noise(N, 260, 24) * (1 - np.abs(2 * u - 1)), 0, 1), wet      # where hair grows out of the scalp, thinning out towards its edge: person.frag gives it the hair's own colour
def laid(u, v, box, to, fold=None, turn=False):
    """a piece of the big picture in its place on a sheet of ours: box and to are left, top, right, bottom; fold: the right hand lies on the left one"""
    if fold is not None: u = np.minimum(u, 2 * fold - u)
    s = min((to[2] - to[0]) / ((box[3] - box[1]) if turn else (box[2] - box[0])), (to[3] - to[1]) / ((box[2] - box[0]) if turn else (box[3] - box[1]))); p, q = (u - box[0]) * s, (v - box[1]) * s; return np.stack([to[0] + (q if turn else p), to[1] + (p if turn else q)], 1)
SK = None; FINE = [0, 0]; THROAT = J[ID['eye_l']][2] - .125
def sampled(u, v):
    global SK
    if SK is None: im = bpy.data.images.load(SKIN); w, h = im.size; a = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(a); SK = a.reshape(h, w, 4)[::-1][..., :3]
    h, w = SK.shape[:2]; x, y = np.clip(u * w - .5, 0, w - 1.001), np.clip(v * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); fx, fy = (x - i)[..., None], (y - j)[..., None]; return (SK[j, i] * (1 - fx) + SK[j, i + 1] * fx) * (1 - fy) + (SK[j + 1, i] * (1 - fx) + SK[j + 1, i + 1] * fx) * fy
def handmade(c, u, v):
    """on the hands: nails, darker creased skin over the joints, veins on the back. -> colour, height in metres, roughness to add, and where the nails are. Places on the big picture, in quarters of its pixels from (725, 1630): about 7 to the millimetre"""
    x, y = (u * 2048 - 725) * 4, (v * 2048 - 1630) * 4; h, nail, vein = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N)); c = c.copy(); hands = (v > .79) & (u > .35) & (u < .78); lum = float(np.median(c[hands].mean(-1)))
    def tint(m, k): c.__imul__(1 - m[..., None] * (1 - np.array(k)))
    for k, (tip, mid, root) in enumerate([((444, 1000), (560, 930), (690, 860)), ((494, 1290), (655, 1160), (790, 1020)), ((754, 1530), (828, 1355), (890, 1150)), ((1204, 1526), (1142, 1365), (1080, 1170)), ((1500, 1196), (1440, 1140), (1330, 1010))]):
        tip, mid, root = map(np.array, (tip, mid, root)); d = (tip - mid) / np.linalg.norm(tip - mid); far = lambda p: ((x - p[0]) * d[0] + (y - p[1]) * d[1], -(x - p[0]) * d[1] + (y - p[1]) * d[0])
        s, t = far(tip); big = (.82, 1, 1, 1, 1.15)[k]; e = ((np.abs(s) / (36 * big)) ** 2.6 + (np.abs(t) / (29 * big)) ** 2.6) ** (1 / 2.6); on = np.clip((1 - e) * 9, 0, 1) * hands; tint(np.exp(-((s + 5) ** 2 + t ** 2) / (85 * big) ** 2) * hands * (1 - on), (1.0, .92, .91))
        rim = np.exp(-((e - 1.05) / .075) ** 2) * hands * (s < 30 * big); tint(rim, (.86, .76, .74)); moon = np.exp(-(((s + 36 * big) / 13) ** 2 + (t / 19) ** 2))[..., None]; edge = np.clip((s - 24 * big) / 4, 0, 1)[..., None]
        q = np.array([.86, .655, .60]) * (1 - .05 * np.clip(np.abs(t) / 29, 0, 1)[..., None] ** 2) + edge * [.08, .22, .24] + moon * [.02, .06, .055]; c[:] = c * (1 - on[..., None]) + on[..., None] * q * np.clip(lum / .66, .3, 1.15); h += .00022 * on - .00020 * rim + .00002 * on * np.sin(t * .8); nail = np.maximum(nail, on)
        for p, a, wide, dark in ((mid, 1., 40, 1.), (tip * .52 + mid * .48, .5, 30, .6)) + (((root, 0., 62, .8),) if k < 4 else ()):      # the joints
            s, t = far(p); m = np.exp(-((s / wide) ** 2 + (t / wide) ** 2)) * hands; tint(m * dark, (.90, .80, .77)); wob = 3 * np.sin(t * .09 + k) + 2 * np.sin(t * .21 + k * 2)
            for z, b in ((-17, .7), (-9, 1), (-2, .8), (6, 1), (14, .7), (22, .5)): r = np.exp(-((s - z + wob * (1 + z * .02)) / 2.1) ** 2) * m * a * b; h -= .00016 * r; tint(r * .3, (.80, .68, .64))
    wx = x + 9 * noise(N, 14, 31)
    for line, a in (([(1190, 690), (1130, 850), (1010, 965), (940, 1070), (905, 1190)], 1.), ([(1130, 850), (1140, 1000), (1100, 1120), (1040, 1230)], .8), ([(960, 700), (870, 850), (770, 960), (700, 1030)], .9), ([(870, 850), (880, 960), (935, 1075)], .7), ([(1310, 780), (1245, 900), (1190, 1050), (1175, 1200)], .8), ([(1010, 965), (1060, 1060), (1040, 1180)], .5)):
        for p, q in zip(line, line[1:]): g = np.array(q) - p; t = np.clip(((wx - p[0]) * g[0] + (y - p[1]) * g[1]) / (g @ g), 0, 1); vein = np.maximum(vein, a * np.exp(-(np.hypot(wx - p[0] - t * g[0], y - p[1] - t * g[1]) / 9.5) ** 2))
    vein = soft(vein * hands, 120).clip(0, 1) * (1 - nail); tint(vein, (.86, .95, .985)); return np.clip(c, 0, 1), h + .00034 * vein, -.26 * nail, nail
def skinned(name, pieces, trees, far):
    """pieces: (part, faces, uv on this sheet, triangles in every range), all on the one sheet `name`. The alpha of its colour tells how thick the place is: 1 thick, 0 as thin as the rim of an ear (kind `flesh`); openness is kept by point"""
    img = np.zeros((N, N, 8), np.float32); hit = np.zeros((N, N), bool); done = []
    for nm, faces, vt, sizes in pieces:
        o, v, uv, lp, vi, hn, w, ao, lods, src = part(nm, V, vt, faces, W, sizes, trees, far, finer=1 if nm == 'head' else 0, also=np.array([VT[b] for q in faces for _, b in q])); thick = np.array([body.ray_cast(Vector(p - n * .0006), Vector(-n), .04)[3] or .04 for p, n in zip(v, hn)])
        T, B = raster.frames(v[vi], hn[vi], uv, lp); mm = 1 / (N * np.maximum(np.linalg.norm(T, axis=1), np.linalg.norm(B, axis=1)).clip(1e-6)); at = np.concatenate([ao[vi][:, None], v[vi], src, np.exp(-thick[vi] / .007)[:, None], np.zeros((len(vi), 1))], 1)[lp].reshape(-1, 8); at[:, 7] = np.repeat(mm, 3)
        i2, h2 = raster.draw(uv[lp].reshape(-1, 2), np.arange(len(lp) * 3).reshape(-1, 3), at, N); more = h2 & ~hit; img[more] = i2[more]; hit |= h2
        if nm == 'head': FINE[:] = [v, hn]
        for L in lods:
            i_ = near(L['v'], v); L['shade'] = np.clip(.12 + .97 * ao[i_], 0, 1); L['w'] = w[i_]      # by place: left and right, and more, lie on each other on the sheet
        done.append((nm, lods))
    img = raster.spread(img, hit, 24); u, v_ = img[..., 4], img[..., 5]; u = u if name == 'head' else np.where(v_ > .79, np.minimum(u, bh[0] + bh[2] - u), u); c = toned(sampled(u, v_)); l = c @ [.3, .6, .1]; H = np.clip(l - soft(l, 60), -.06, .06); X, Y, Z, thin, mm = img[..., 1], img[..., 2], img[..., 3], img[..., 6], np.clip(img[..., 7], .00012, .002)
    n3, n4 = noise(N, 380, 6), noise(N, 200, 7); red = np.clip((c[..., 0] - c[..., 1] - .27) * 7, 0, 1); rough = .49 + .03 * noise(N, 30, 8) + .035 * n4
    if name == 'head':      # forehead, nose, cheekbones and chin are a little greasy
        e = J[ID['eye_l']]; H = H * .0018 + .000040 * n3 - .00005 * np.maximum(n4 - .7, 0); at = lambda ay, az, r, rz: np.exp(-((np.abs(Y) - ay) / r) ** 2 - ((Z - e[2] - az) / rz) ** 2) * (X > .05); oil = np.clip(.8 * at(0, .048, .040, .020) + at(0, -.018, .011, .030) + .5 * at(.036, -.024, .013, .010) + .4 * at(0, -.104, .012, .009), 0, 1)
        raw = c; low = soft(l, 7); c = np.clip(c * (np.clip(np.median(l[hit]) / np.maximum(low, .05), .72, 1.35)[..., None]) ** (.85 if TONE else .40), 0, 1)      # a light was painted on forehead and cheeks: the middle of the face stood pale in it
        q_ = np.hypot((np.abs(Y) - abs(e[1])) / .0160, (Z - e[2] + .001) / .0108); fold_ = np.exp(-((q_ - 1) / .075) ** 2) * np.clip((Z - e[2] - .0015) / .003, 0, 1) * (X > e[0] - .012) * np.clip(1.35 - np.abs(np.abs(Y) - abs(e[1])) / .013, 0, 1); H = H - .00055 * fold_; c = c * (1 - fold_[..., None] * np.array([.16, .22, .22]))      # the upper lid folds a finger's breadth over its edge
        c, own, wet = alive(c, X, Y, Z, hit); m = hit & (np.abs(np.abs(Y) - abs(e[1])) < .040) & (Z > e[2] + .006) & (Z < e[2] + .038) & (X > e[0] - .035); br = np.zeros((N, N)); pts = np.stack([X[m], Y[m], Z[m]], 1); br[m] = grown(sorted(os.listdir(AS + '/eyebrows'))[0], pts - [.004, 0, 0], np.array([[1., 0, 0]]).repeat(len(pts), 0) + pts * [0, 2, 0], 'eyebrows', .02)
        a_ = np.abs(Y); q_ = (a_ * .45 - Z * .9) * 2300; r_ = a_ * .9 + Z * .45; hairs = np.sin(q_ + 2.2 * np.sin(r_ * 300 + 40 * Z) + 1.5 * noise(N, 60, 41)); br = np.clip(blur(br, .8) * 1.15 - .05, 0, 1) * np.clip(.62 + .38 * hairs + .10 * n4, .12, 1); print('brows', m.sum(), br.max()); own = np.maximum(own, np.clip(1.45 * br, 0, 1))      # brows are painted hair by hair where MakeHuman's lie: cards of them showed as a grid of dots
        own = raster.spread(own[..., None], hit, 24)[..., 0]      # up to the edges of the sheet's pieces, or a line of bare skin runs down the back of the head
        at_ = V[sorted({a for q in headf for a, _ in q} & {a for q in neckf for a, _ in q})]; k = np.ones((N, N)); [np.minimum(k, np.sqrt((X - q[0]) ** 2 + (Y - q[1]) ** 2 + (Z - q[2]) ** 2) / .024, out=k) for q in at_]; k = (k * k * (3 - 2 * k))[..., None]; c = raw + (c - raw) * k      # towards the throat, which is on the other sheet, nothing is painted on: no line there
        rough = rough + .04 - .09 * oil - .13 * red * (Z < e[2] - .04); rough = rough * (1 - wet) + .16 * wet; rough = rough + (1 - rough) * own; thin = thin * (1 - own) * np.clip(np.clip((np.abs(Y) - .058) / .008, 0, 1) + .7 * at(.012, -.050, .012, .012), .10, 1)      # only ears and the wings of the nose: over the mouth's hollow the lips and cheeks are not thin
    else:
        z_ = J[ID['hand_l']][2]; k = np.exp(-((Z - z_) / .020) ** 2) * hit; gy_, gx_ = np.mgrid[0:N, 0:N] / N; arm_ = hit & (gx_ > .645) & (gy_ > .34) & (gy_ < .75); k = np.maximum(k, np.clip((.97 - soft(arm_.astype(float), 12)) / .45, 0, 1) * arm_); ring = hit & (np.abs(Z - z_) < .012); smear = np.dstack([soft(c[..., q], 40) for q in range(3)]); c = np.clip(c * (1 + k[..., None] * (np.clip(np.median(c[ring], 0) / np.maximum(smear, .05), .7, 1.4) - 1)), 0, 1)      # hand and arm are from two pieces of the picture: at the wrist, and where the arm's picture meets itself under the arm, all take one tone
        c, h, r, nail = handmade(c, u, v_); H = H * .0030 + .000030 * n3 * (1 - nail) + h; rough = rough + r + .10 * np.clip((Z - 1.25) / .05, 0, 1)
    gy, gx = np.gradient(H); gx, gy = gx / mm, gy / mm; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); save(OUT + '/%s_c.png' % name, np.clip(np.dstack([c, 1 - thin]), 0, 1)); save(OUT + '/%s_n.png' % name, np.clip(np.dstack([-gx * nz * .5 + .5, gy * nz * .5 + .5, rough]), 0, 1))
    for nm, lods in done:
        if nm != 'head': whole(lods); keep(nm, lods); continue
        for L in lods: i_ = near(L['v'], FINE[0]); b_ = near(L['v'], V); low_ = np.clip((L['v'][:, 2] - THROAT) / .02, 0, 1)[:, None]; n_ = FINE[1][i_] * low_ + FN[b_] * (1 - low_); L['n'] = n_ / np.linalg.norm(n_, axis=1, keepdims=True)      # its own rounder shape has its own normals; at the throat those of the body it runs into
        keep(nm, lods)
weight = lambda *b: sum(W[:, ID[x + s]] for x in b for s in ('_l', '_r')); hd = W[:, ID['head']] + W[:, ID['neck_01']]; low = weight('hand', 'thumb_01', 'thumb_02', 'index_01', 'index_02', 'finger_01', 'finger_02'); fore = low + weight('lowerarm', 'lowerarm_twist'); arm = fore + weight('upperarm_twist', 'upperarm')
headf = [q for q in F if np.mean([hd[a] for a, _ in q]) > .02 or (min(V[a][2] for a, _ in q) > 1.335 and max(abs(V[a][1]) for a, _ in q) < .15)]; handf = [q for q in F if min(fore[a] for a, _ in q) > .5 and max(V[a][2] for a, _ in q) < J[ID['hand_l']][2] + .042]; neckf = [q for q in headf if np.mean([VT[b][0] for _, b in q]) < .635]; ns = {id(q) for q in neckf}; headf = [q for q in headf if id(q) not in ns]; neckf = [q for q in neckf if abs(np.mean([V[a][1] for a, _ in q])) < .17]; hs = {id(q) for q in handf};      # the throat has its colours on the sheet of the rest of the body
armf = [q for q in F if id(q) not in hs and min(arm[a] for a, _ in q) > .35]
eyes = fit.load(AS + '/eyes/high-poly/high-poly', d); eyes['f'] = [q for q in eyes['f'] if not min(eyes['vt'][b][0] for _, b in q) > .85 or not max(eyes['vt'][b][1] for _, b in q) < .15];      # without the clear cap in front of the iris
ev, ew = pose.posed(d, eyes['v'], eyes['w']); et = BVHTree.FromPolygons(ev.tolist(), [[a for a, _ in q] for q in eyes['f']]); 
skinned('head', [('head', headf, np.stack([np.interp(VT[:, 0], [.64, .77, 1], [0, .26, 1]), np.interp(VT[:, 1], [.17, .345, .691, .86], [0, .13, .87, 1])], 1), (22000, 2600, 700))], [body, et], .10)      # most of the sheet for the face, little for what lies under the hair
used = lambda f: sorted({b for q in f for _, b in q}); box = lambda i: (*VT[i].min(0), *VT[i].max(0)); half = lambda b: (b[0], b[1], (b[0] + b[2]) / 2, b[3]); axis = lambda b: (b[0] + b[2]) / 2; hand_ = [b for b in used(handf) if VT[b][1] > .79]; wrist = [b for b in used(handf) if VT[b][1] <= .79]; red_ = [b for b in used(neckf) if VT[b][0] < .17 and VT[b][1] > .3]; neck_ = [b for b in used(neckf) if VT[b][1] <= .3]
ba, bh = box(used(armf) + wrist), box(hand_); VA = laid(VT[:, 0], VT[:, 1], half(ba), (.668, .37, .996, .88), axis(ba), True); VH = laid(VT[:, 0], VT[:, 1], box(neck_), (.004, .004, .66, .35)); VH[hand_] = laid(VT[hand_, 0], VT[hand_, 1], half(bh), (.004, .37, .65, .996), axis(bh)); VH[wrist] = VA[wrist]; print('sheet', ba, bh, box(neck_), len(red_))
if red_: VH[red_] = laid(VT[red_, 0], VT[red_, 1], box(red_), (.70, .90, .80, .99))
skinned('hands', [('hands', handf + neckf, VH, (5400, 1300, 300)), ('hands_summer', armf, VA, (2600, 700, 200))], [body], .10)      # left and right share one place on the sheet
# eyes, brows and lashes share one picture: left half eye above; brows right above, lashes right below
C = np.zeros((N, N, 4)); R_ = np.zeros((N, N, 3)); R_[..., :2] = .5; R_[..., 2] = .6; h = N // 2; yy, xx = np.mgrid[0:h, 0:h]
def put(p, x, y, alpha): a = picture(p)[::2, ::2] * .5 + picture(p)[1::2, 1::2] * .5; C[y:y + h, x:x + h] = a; C[y:y + h, x:x + h, 3] = a[..., 3] if alpha else 1
put(AS + '/eyes/materials/brown_eye.png', 0, 0, False); e_ = C[:h, :h, :3]; red = np.clip((e_[..., :1] - e_[..., 1:2]) * 3, 0, 1); C[:h, :h, :3] = e_ * (1 - red) + red * (e_ @ np.array([.45, .4, .15]))[..., None] * np.array([1.35, .92, .55]);      # brown, not red
C[:h, :h, :3] *= 1 - (1 - red) * np.array([.05, .08, .10])      # the white of an eye lies in the shade of lids and lashes and is never white
R_[:h, :h, 2] = .10
def cards(kind, stem, x, y, name, sizes):
    c = fit.load(AS + '/%s/%s/%s' % (kind, stem, stem), d); p, w = pose.posed(d, c['v'], c['w']); p = p - [.012, 0, 0] if kind == 'eyebrows' else p; vt = np.stack([c['vt'][:, 0] % 1.0001, 1 - c['vt'][:, 1] % 1.0001], 1) * .5 + [x / N, y / N]; o, v, uv, lp, vi, hn, w, ao, lods = part(name, p, vt, c['f'], w, sizes, [], flat=True); keep(name, lods)
vt = np.stack([eyes['vt'][:, 0] % 1.0001, 1 - eyes['vt'][:, 1] % 1.0001], 1) * .5; o, v, uv, lp, vi, hn, w, ao, lods = part('eyes', ev, vt, eyes['f'], ew, (1000, 300, 100), [body], .03); w = lods
for L in lods: L['shade'] = np.array([ao[np.argmin(((v - q) ** 2).sum(1))] for q in L['v']])
img, hit = raster.draw(uv, lp, np.concatenate([v, hn], 1)[vi], N); P_, want = img[..., :3], img[..., 3:].copy(); left = P_[..., 1] > 0      # the clear dome over the iris stands out of the ball, and the lids and lashes throw their shade on what is under them
for q in (hit & left, hit & ~left):
    mid_ = v[v[:, 1] > 0 if (P_[q][:, 1] > 0).mean() > .5 else v[:, 1] < 0]; c_ = (mid_.max(0) + mid_.min(0)) / 2; iris = q & (np.linalg.norm(C[..., :3] - [.24, .13, .06], axis=-1) < .22) & (P_[..., 0] > c_[0] + .006); at_ = np.median(P_[iris], 0) if iris.sum() > 50 else c_ + [.012, 0, 0]; ax = (at_ - c_) / np.linalg.norm(at_ - c_); w_ = P_[q] - c_; out = w_ - (w_ @ ax)[:, None] * ax; far_ = np.linalg.norm(out, axis=1); dome = np.clip((.0068 - far_) / .0012, 0, 1); n_ = want[q] / np.linalg.norm(want[q], axis=1, keepdims=True); ball = ax * np.sqrt(np.maximum(1 - (far_ / .0084) ** 2, .1))[:, None] + out / .0084; n_ = n_ * (1 - dome)[:, None] + ball * dome[:, None]; want[q] = n_ / np.linalg.norm(n_, axis=1, keepdims=True); print('iris', iris.sum(), at_.round(4), c_.round(4))
    d_, up_ = np.array([(lambda h_: (h_[3], h_[0][2] - p_[2]))(body.find_nearest(Vector(p_))) for p_ in P_[q]]).T; lid_ = np.where(up_ > -.0004, np.exp(-(np.maximum(d_ - .0004, 0) / .0030) ** 1.3) * .26, np.exp(-(d_ / .0012) ** 2) * .10); C[q, :3] *= 1 - lid_[:, None] * np.array([.94, 1., 1.])
tn, ok = raster.bake(lods[0]['v'], pack.normals(lods[0]['v'], lods[0]['tri']), lods[0]['uv'], lods[0]['tri'], want, hit, N); R_[ok, :2] = np.clip(tn[ok, :2] * .5 + .5, 0, 1); R_[:h, :h, 2] = .07
keep('eyes', lods); B_, L_ = sorted(os.listdir(AS + '/eyebrows'))[0], sorted(os.listdir(AS + '/eyelashes'))[0]; tex = lambda k, s: [AS + '/%s/%s/%s' % (k, s, f) for f in sorted(os.listdir(AS + '/%s/%s' % (k, s))) if f.endswith('.png')][0]
put(tex('eyebrows', B_), h, 0, True); cards('eyebrows', B_, h, 0, 'brows', (400, 200, 60)); put(tex('eyelashes', L_), h, h, True); a_ = C[h:, h:, 3]; low_ = (yy / h > .61) & (xx / h > .75) | (yy / h > .645); C[h:, h:, 3] = np.where(low_, np.clip(blur(a_, .8) * 1.3 - .35, 0, .40), np.clip(blur(a_, .5) * 1.15 - .16, 0, .80));      # (the lower ones are finer and stand further apart)
cards('eyelashes', L_, h, h, 'brows_lash', (400, 200, 60)); save(OUT + '/eyes_c.png', np.clip(C, 0, 1)); save(OUT + '/eyes_n.png', R_)
def tufts(v, hn, uv, w, alpha, seed, many=1., calm=False):
    """short locks over a shell of short hair, as it grows from the crown: they break its outline. -> (points, uv, weights, triangles, shade) sorted so that the first third stands for all. calm: combed flat, the player's; else as in the crowd"""
    g = np.random.default_rng(seed); e = J[ID['eye_l']]; crown = np.array([J[ID['head']][0] - .025, .012, v[:, 2].max()]); al = alpha[np.clip((uv[:, 1] * N).astype(int), 0, N - 1), np.clip((uv[:, 0] * N).astype(int), 0, N - 1)]; ok = np.nonzero(al > .75)[0]; ids = []; order = g.permutation(ok)
    for i in order:      # evenly strewn
        if len(ids) and np.min(np.linalg.norm(v[ids] - v[i], axis=1)) < (.0082 if calm else .0088) / many: continue
        ids.append(i)
    P, U, W_, T, S, B = [], [], [], [], [], []
    for i in ids:
        p, n = v[i], hn[i]; tilt = g.normal() * .22; nl = []; a = p - crown; t = a - n * (a @ n) + g.normal(size=3) * (.006 if calm else .012); t -= n * (t @ n); t /= max(np.linalg.norm(t), 1e-6); high = np.clip((p[2] - e[2] - .03) / .07, 0, 1); L = (.020 + .016 * high) * g.uniform(.75, 1.3); wd = g.uniform(.0040, .0066) if calm else g.uniform(.0030, .0052); side = np.cross(n, t); sw = g.normal() * (.14 if calm else .25); lift = (.0010 + .0020 * high) * g.uniform(.5, 1.3) if calm else (.0015 + .0040 * high) * g.uniform(.4, 1.5); thin, down = (.35, .93) if calm else (.6, .8); k = g.integers(4); base = len(P) * 8; c = []
        for j in range(4):
            q = j / 3; x = p + t * L * (q - .25) + side * L * sw * q * q; near__ = int(np.argmin(((v - x) ** 2).sum(1))); x = x + hn[near__] * ((v[near__] - x) @ hn[near__] + .0008 + lift * np.sin(q * np.pi * down)); nn = hn[near__]; sd = np.cross(nn, t); sd /= np.linalg.norm(sd); c += [x - sd * wd * (1 - thin * q), x + sd * wd * (1 - thin * q)]; nl += [nn + sd * (tilt - .4) + t * .25 * q, nn + sd * (tilt + .4) + t * .25 * q]
        P.append(c); U.append([[.815 + .046 * (k + z), .53 + .38 * j / 3] for j in range(4) for z in (0, 1)]); W_.append(np.repeat(w[i][None], 8, 0)); T.append(base + np.array([[2 * j + a_, 2 * j + b_, 2 * j + c_] for j in range(3) for a_, b_, c_ in ((0, 1, 3), (0, 3, 2))])); S.append([.62, .62, .85, .85, 1, 1, 1, 1]); B.append(nl)
    P, U, W_, T, S, B = map(np.array, (P, U, W_, T, S, B)); B /= np.linalg.norm(B, axis=2, keepdims=True); f = P[0][[0, 1, 3]]; out = np.einsum('ki,ki->k', np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]), hn[ids]); T[out < 0] = T[out < 0][:, :, ::-1]; return P, U, W_, T, S, B
def strands(p, hn, uv, w, alpha, seed, front=.03):
    """loose strands over long hair: they stand off the crown and the outline a little and fall with the rest; none before the face, there they look wet. -> as tufts(); their picture is the strip that loose() draws"""
    g = np.random.default_rng(seed); e = J[ID['eye_l']]; cx = J[ID['head']][0]; crown = np.array([cx - .02, 0, p[:, 2].max()]); al = alpha[np.clip((uv[:, 1] * N).astype(int), 0, N - 1), np.clip((uv[:, 0] * N).astype(int), 0, N - 1)]
    ok = np.nonzero((al > .6) & (p[:, 2] > e[2] - .02) & (p[:, 0] < cx + front))[0]; ids = []
    for i in g.permutation(ok):
        if len(ids) and np.min(np.linalg.norm(p[ids] - p[i], axis=1)) < .028: continue
        ids.append(i)
    P, U, W_, T, S = [], [], [], [], []
    for i in ids:
        q0, n = p[i], hn[i]; a = q0 - crown; a = a / max(np.linalg.norm(a), 1e-6); h_ = np.clip((crown[2] - q0[2]) / .07, 0, 1); a = a * (1 - h_) + np.array([0, 0, -1.]) * h_; t = a - n * (a @ n) + g.normal(size=3) * .16; t -= n * (t @ n); t /= max(np.linalg.norm(t), 1e-6); L = g.uniform(.03, .065); wd = g.uniform(.0011, .0019); side = np.cross(n, t); sw = g.normal() * .10; lift = g.uniform(.001, .005) * g.random(); k = g.integers(4); base = len(P) * 10; c = []
        for j in range(5):
            s = j / 4; x = q0 + t * L * s + side * L * sw * s * s + np.array([0, 0, -1]) * L * .2 * s * s; m = int(np.argmin(((p - x) ** 2).sum(1))); x = x + hn[m] * (np.clip((p[m] - x) @ hn[m], -.01, .01) + .0009 + lift * np.sin(min(s * 1.3, 1) * np.pi / 2)); r = np.cross(hn[m], t); r /= max(np.linalg.norm(r), 1e-6); c += [x - r * wd, x + r * wd]
        P.append(c); U.append([[.702 + .29 * s / 4, .953 + .0112 * (k + z)] for s in range(5) for z in (0, 1)]); W_.append(np.repeat(w[i][None], 10, 0)); T.append(base + np.array([[2 * j + a_, 2 * j + b_, 2 * j + c_] for j in range(4) for a_, b_, c_ in ((0, 1, 3), (0, 3, 2))])); S.append([.8, .8] + [1] * 8)
    P, U, W_, T, S = map(np.array, (P, U, W_, T, S)); out = np.einsum('ki,ki->k', np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]), hn[ids]); T[out < 0] = T[out < 0][:, :, ::-1]; return P, U, W_, T, S
def loose():
    """the picture for strands(): four rows of three or four single hairs, along the free strip below the hair's own picture"""
    w_, h = int(N * .294), int(N * .0112); g = np.random.default_rng(5); C_, A_ = np.zeros((h * 4, w_)), np.zeros((h * 4, w_)); x = np.arange(w_) / w_; yy = np.arange(h)[:, None] + .5
    for k in range(4):
        for _ in range(2): r0, r1 = g.uniform(.3, .7), g.uniform(.15, .85); y = (r0 + (r1 - r0) * x + g.normal() * .08 * np.sin(x * np.pi)) * h; a = np.clip(1.2 * (np.clip((g.uniform(.7, 1) - x) / .25, 0, 1) * np.clip(x / .12, 0, 1)) ** .5 + .5 - np.abs(yy - y[None]), 0, 1); sl = slice(k * h, k * h + h); C_[sl] = np.maximum(C_[sl], a * g.uniform(.45, .7)); A_[sl] = np.maximum(A_[sl], a)
    return np.where(A_ > .02, np.clip(C_ / np.maximum(A_, .02), .2, .7), .42), A_
def locks():
    """four locks of strands, side by side in a strip of the hair's picture: grey and cover"""
    h, wd = int(N * .38), int(N * .046); g = np.random.default_rng(3); C_, A_ = np.zeros((h, wd * 4)), np.zeros((h, wd * 4)); y = np.arange(h) / h; xx = np.arange(wd)[None] + .5
    for k in range(4):
        for _ in range(22):
            r0, r1 = g.uniform(.10, .90), g.uniform(.1, .9); r1 = r1 * .5 + r0 * .5; bow = g.normal() * .10; end = g.uniform(.45, 1); x = (r0 + (r1 - r0) * y + bow * np.sin(y * np.pi)) * wd; th = (.8 + .6 * g.random()) * N / 1024 * np.clip((end - y) / .35, 0, 1) ** .6; a = np.clip(th[:, None] + .5 - np.abs(xx - x[:, None]), 0, 1) * (np.clip(y / .06, 0, 1))[:, None]; tone = g.uniform(.24, .62); sl = slice(k * wd, k * wd + wd); C_[:, sl] = C_[:, sl] * (1 - a) + tone * a; A_[:, sl] = np.maximum(A_[:, sl], a)
    C_ = np.where(A_ > .02, C_ / np.maximum(A_, .3), .42); return np.clip(C_, .2, .7), A_
HI = np.nonzero((W[:, ID['head']] > .3) & (np.abs(V[:, 1]) < .1) & np.isin(np.arange(len(V)), np.unique([a for q in headf for a, _ in q])))[0]; re = -np.ones(len(V), int); re[HI] = np.arange(len(HI)); HT = re[np.array([(q[0][0], q[j][0], q[j + 1][0]) for q in headf for j in range(1, len(q) - 1)])]; HT = HT[(HT >= 0).all(1)]      # the skin of the head
for k, hname in enumerate(A[3:]):
    if hname.startswith('short'):      # cut here
        i, t = HI, HT; up = np.clip((V[i, 2] - J[ID['eye_l']][2]) / .10, 0, 1)[:, None]; ow = W[i].copy(); ow *= 1 - .6 * up; ow[:, ID['hair']] += .6 * up[:, 0]
        for q, lods in cut.cut(V[i], FN[i], J, int(hname[5:7]), sum(map(ord, os.path.basename(OUT.rstrip('/')))) + k, t).items(): [L.update(w=ow[L.pop('root')]) for L in lods]; keep('hair%d%s' % (k, q), lods)
        l, a = cut.picture(N); H = (l - soft(l, 60)) * .00016; gy, gx = np.gradient(H, .00012); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); save(OUT + '/hair%d_c.png' % k, np.dstack([np.clip(l[..., None] * (.30 / l[a > .5].mean()) * np.array([1.02, .98, .92]) * 1.5, 0, 1), a])); save(OUT + '/hair%d_n.png' % k, np.dstack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.full((N, N), .58)])); continue
    c = fit.load(AS + '/hair/%s/%s' % (hname, hname), d); p, w = pose.posed(d, c['v'], c['w']); vt = np.stack([c['vt'][:, 0] % 1.0001, 1 - c['vt'][:, 1] % 1.0001], 1); ow = np.zeros_like(w); up = np.clip((p[:, 2] - J[ID['eye_l']][2]) / .10, 0, 1); ow[:, ID['head']] = 1 - .6 * up; ow[:, ID['hair']] = .6 * up; hv = BVHTree.FromPolygons(p.tolist(), [[a for a, _ in q] for q in c['f']]); a = picture(tex('hair', hname)); l = a[..., :3] @ [.3, .6, .1]; cx = J[ID['head']][0] + .03; rim = lambda q: J[ID['eye_l']][2] + .040 + .26 * np.clip(q[0] - cx, -.2, .2) - .012 * np.clip((cx - q[0]) / .09, 0, 1); high = [np.mean([p[i][2] - rim(p[i]) for i, _ in q]) > .012 for q in c['f']]
    rm = np.array([rim(q) for q in p]); low_ = np.array([body.find_nearest(Vector(q))[0] for q in p]); t = np.clip((p[:, 2] - rm + .055) / .045, 0, 1); pressed = p + (low_ + (p - low_) * np.minimum(1, .10 + .0030 / np.maximum(np.linalg.norm(p - low_, axis=1), 1e-5))[:, None] - p) * t[:, None]; near_ = [np.mean([p[i][2] - rm[i] for i, _ in q]) < .030 for q in c['f']]
    ho = np.array([(q[0][1], q[j][1], q[j + 1][1]) for q in c['f'] for j in range(1, len(q) - 1)]); _, used = raster.draw(vt, ho, np.zeros((len(vt), 1)), 256); used[-14:, 176:] = 1; used = np.cumsum(np.cumsum(np.pad(used.astype(int), ((1, 0), (1, 0))), 0), 1); slot = None      # a place on the sheet that no lock of the style takes: for the short hairs along its edge
    for w0, h0 in ((76, 38), (76, 26), (60, 20), (76, 11)):
        s_ = used[h0 + 4:, w0 + 4:] - used[:-h0 - 4, w0 + 4:] - used[h0 + 4:, :-w0 - 4] + used[:-h0 - 4, :-w0 - 4]
        if slot is None and (s_ == 0).any(): y0, x0 = np.argwhere(s_ == 0)[-1]; slot = ((x0 + 2) / 256, (y0 + 2) / 256, w0 / 256, h0 / 256)
    curly = hname.startswith('afro'); fr = None if slot is None else cut.edge(V[HI], FN[HI], J, HT, hv, k + 5, curly); print(hname, 'slot', slot, 'hairs along the edge', 0 if fr is None else len(fr[0]))
    co = cut.comb(hv, J, k + 9) if hname == 'long01' and slot and slot[3] > .1 else None
    if co: co = (co[0], co[1] * [slot[2], slot[3] / 2 - .004] + [slot[0], slot[1] + slot[3] / 2 + .002], np.array([ow[np.argmin(((p - q[4]) ** 2).sum(1))] for q in co[0]])) + co[2:]; slot = (slot[0], slot[1], slot[2], slot[3] / 2 - .002); print(len(co[0]), 'locks combed from the parting')
    if fr is not None: fr = (fr[0], fr[1] * [slot[2], slot[3]] + [slot[0], slot[1]], np.array([ow[np.argmin(((p - q[0]) ** 2).sum(1))] for q in fr[0]])) + fr[2:]; fh = np.array([q[0][2] - rim(q[0]) > .012 for q in fr[0]])
    for nm, sel in (('hair%d' % k, [q for q, t in zip(c['f'], high) if not t]), ('hair%dtop' % k, [q for q, t in zip(c['f'], high) if t]), ('hair%dcap' % k, [q for q, t in zip(c['f'], near_) if t])):      # above the rim of a cap, and below
        if not sel: continue
        o, v, uv, lp, vi, hn, w2, ao, lods = part(nm, pressed if nm.endswith('cap') else p, vt, sel, ow, (3600, 900, 260), [body, hv], .06, finer=1)
        for L in lods: L['shade'] = np.clip(.35 + .75 * np.array([ao[np.argmin(((v - q) ** 2).sum(1))] for q in L['v']]), 0, 1)
        if hname.startswith('short') and not nm.endswith('cap'):
            P_, U_, W2, T_, S_, B_ = tufts(v, hn, uv0(o), w2, a[..., 3], k + len(nm), calm=not TONE); print(nm, len(P_), 'locks')
            for i, L in enumerate(lods[:2]): z = len(P_) if not i else len(P_) // 3; b0 = len(L['v']); L.update(n=np.concatenate([pack.normals(L['v'], L['tri']), B_[:z].reshape(-1, 3)]), v=np.concatenate([L['v'], P_[:z].reshape(-1, 3)]), uv=np.concatenate([L['uv'], U_[:z].reshape(-1, 2)]), w=np.concatenate([L['w'], W2[:z].reshape(z * 8, -1)]), tri=np.concatenate([L['tri'], T_[:z].reshape(-1, 3) + b0]), shade=np.concatenate([L['shade'], S_[:z].ravel()]))
        if hname[:4] in ('long', 'bob0', 'pony') and not nm.endswith('cap'):
            P_, U_, W2, T_, S_ = strands(v, hn, uv0(o), w2, a[..., 3], k + len(nm), -.02 if hname[:4] == 'pony' else .03); print(nm, len(P_), 'loose strands')
            for i, L in enumerate(lods[:2]): z = len(P_) if not i else len(P_) // 4; b0 = len(L['v']); Q_ = P_[:z].reshape(-1, 3); L.update(n=np.concatenate([pack.normals(L['v'], L['tri']), hn[near(Q_, v)]]), v=np.concatenate([L['v'], Q_]), uv=np.concatenate([L['uv'], U_[:z].reshape(-1, 2)]), w=np.concatenate([L['w'], W2[:z].reshape(z * 10, -1)]), tri=np.concatenate([L['tri'], T_[:z].reshape(-1, 3) + b0]), shade=np.concatenate([L['shade'], S_[:z].ravel()]))
        if co and nm.endswith('top'): L = lods[0]; b0 = len(L['v']); L['shade'] = L['shade'] * .55; L.update(v=np.concatenate([L['v'], co[0].reshape(-1, 3)]), uv=np.concatenate([L['uv'], co[1].reshape(-1, 2)]), w=np.concatenate([L['w'], np.repeat(co[2], 14, 0)]), tri=np.concatenate([L['tri'], co[3].reshape(-1, 3) + b0]), shade=np.concatenate([L['shade'], co[4].ravel()]), n=np.concatenate([L['n'], co[5].reshape(-1, 3)]))
        if fr is not None:
            on = np.nonzero(fh if nm.endswith('top') else ~fh)[0]
            if len(on):
                T_ = (np.arange(len(on)) * 8)[:, None, None] + (fr[3][0] - fr[3][0].min())[None]; L = lods[0]; b0 = len(L['v']); L.update(v=np.concatenate([L['v'], fr[0][on].reshape(-1, 3)]), uv=np.concatenate([L['uv'], fr[1][on].reshape(-1, 2)]), w=np.concatenate([L['w'], np.repeat(fr[2][on], 8, 0)]), tri=np.concatenate([L['tri'], T_.reshape(-1, 3) + b0]), shade=np.concatenate([L['shade'], fr[4][on].ravel()]), n=np.concatenate([L['n'], fr[5][on].reshape(-1, 3)]))
        keep(nm, lods)
    a[int(N * .95):, int(N * .7):] = 0; l = a[..., :3] @ [.3, .6, .1]; full = a[..., 3] > .5; mean_ = l[full].mean(); l = np.clip(mean_ + (l - mean_) * 1.5, .06, 1)
    if hname.startswith('short'): c_, a_ = locks(); y_, x_ = int(N * .53), int(N * .815); l[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1]] = c_ * mean_ / .42; a[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1], 3] = a_
    if hname[:4] in ('long', 'bob0', 'pony'): c_, a_ = loose(); y_, x_ = int(N * .953), int(N * .702); l[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1]] = c_ * mean_ / .42; a[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1], 3] = a_
    if slot: x_, y_, w_, h_ = [int(round(q * N)) for q in slot]; c_, a_ = cut.wisps(h_, w_, curly); l[y_:y_ + h_, x_:x_ + a_.shape[1]] = c_ * mean_ / .42; a[y_:y_ + h_, x_:x_ + a_.shape[1], 3] = a_
    if co: y_ += h_ + int(.004 * N); c_, a_ = cut.combed(h_ - int(.002 * N), w_); l[y_:y_ + c_.shape[0], x_:x_ + a_.shape[1]] = c_ * mean_ / .42 * 1.25; a[y_:y_ + c_.shape[0], x_:x_ + a_.shape[1], 3] = a_
    H = (l - soft(l, 40)) * .0012; gy, gx = np.gradient(H, .0006); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); g = np.clip(l[..., None] * np.array([1.02, .98, .92]) * 1.5, 0, 1); save(OUT + '/hair%d_c.png' % k, np.dstack([g, a[..., 3]])); save(OUT + '/hair%d_n.png' % k, np.dstack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.full((N, N), .58)]))
