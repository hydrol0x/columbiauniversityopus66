"""Head, hands and arms, eyes, brows, lashes and hair in three ranges with their pictures; the skin's colour and the hair come from MakeHuman's CC0 assets, pores, sheen and openness are made here.
usage: blender -b -P skin.py -- base.npz ASSETS OUTDIR [skin=NAME] [tone=R,G,B] HAIR...      tone: the colour of the middle of the face, linear      ASSETS: the unpacked pack makehuman_system_assets; HAIR: names in its hair folder, the first is the player's"""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose, raster, pack, fit; from skeleton import *; from sew import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); AS, OUT = A[1], A[2]; SKIN = ([x[5:] for x in A[3:] if x.startswith('skin=')] or ['young_caucasian_male2'])[0]; TONE = [np.array([float(y) for y in x[5:].split(',')]) for x in A[3:] if x.startswith('tone=')]; MAN = '_male' in SKIN; A = [x for x in A if not x.startswith(('skin=', 'tone='))]; SKIN = [AS + '/skins/%s/%s' % (SKIN, f) for f in sorted(os.listdir(AS + '/skins/' + SKIN)) if 'diffuse' in f and f.endswith('.png')][0]; J = d['joints']; V = d['vp']; W = d['W']; G = list(d['groups']); F = [[tuple(int(x) for x in q) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body']; VT = np.stack([d['vt'][:, 0], 1 - d['vt'][:, 1]], 1); body = BVHTree.FromPolygons(V.tolist(), [[a for a, _ in q] for q in F]); FN = pack.normals(V, np.array([(q[0][0], q[j][0], q[j + 1][0]) for q in F for j in range(1, len(q) - 1)]))
def whole(lods):      # head, hands and arms meet without an edge: all of them have the normals of the body in one piece
    for L in lods: L['n'] = FN[near(L['v'], V)]
    return lods
def part(name, v, vt, faces, w, sizes, trees, far=.12, flat=False, finer=0):
    """one mesh with the uv it has -> ranges; openness by point"""
    ids = sorted({a for q in faces for a, _ in q}); re = {a: i for i, a in enumerate(ids)}; v, w = v[ids], w[ids]; o = new(v, [[re[a] for a, _ in q] for q in faces]); m = o.data; m.uv_layers.new(name='uv'); uv = np.array([vt[b] for q in faces for _, b in q]); u2 = uv.copy(); u2[:, 1] = 1 - u2[:, 1]; m.uv_layers[0].data.foreach_set('uv', u2.ravel())
    if finer:      # rounder than it came
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = finer; bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m; v2 = get(m, 'co', 3, len(m.vertices)); w = w[near(v2, v)]; v = v2; u2 = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u2); uv = u2.reshape(-1, 2).copy(); uv[:, 1] = 1 - uv[:, 1]
    lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); hn = pack.normals(v, vi[lp]); ao = np.ones(len(v)) if flat else open_(v, hn, trees, 48, far); return o, v, uv, lp, vi, hn, w, ao, ranges(o, v, hn, w, sizes)
def keep(name, lods): np.savez_compressed(OUT + '/%s.npz' % name, n=len(lods), **{k + str(i): x[k] for i, x in enumerate(lods) for k in x}); print(name, [len(x['tri']) for x in lods], 'triangles')
def picture(p, box=(0, 0, 1, 1)):      # box: left, top, right, bottom -> N x N x 4, as stored
    im = bpy.data.images.load(p); w, h = im.size; a = np.zeros(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; x = (box[0] + (np.arange(N) + .5) / N * (box[2] - box[0])) * w - .5; y = (box[1] + (np.arange(N) + .5) / N * (box[3] - box[1])) * h - .5; x0 = np.clip(np.floor(x).astype(int), 0, w - 2); y0 = np.clip(np.floor(y).astype(int), 0, h - 2); fx = np.clip(x - x0, 0, 1)[None, :, None]; fy = np.clip(y - y0, 0, 1)[:, None, None]; return (a[y0][:, x0] * (1 - fx) + a[y0][:, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1][:, x0] * (1 - fx) + a[y0 + 1][:, x0 + 1] * fx) * fy
def uv0(o):      # one uv a point
    m = o.data; vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); u = np.zeros(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); out = np.zeros((len(m.vertices), 2)); out[vi] = u; out[:, 1] = 1 - out[:, 1]; return out
def soft(a, s): k = np.hypot(*np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)); return np.fft.ifft2(np.fft.fft2(a) * np.exp(-(k / s) ** 2)).real
def toned(c):
    """the pictures of skin are orange and far apart in brightness: the middle of the face gets the colour that was asked for, what differs from it keeps its brightness and half its colour"""
    if not TONE: return c
    lin = lambda x: np.where(x < .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); f = lin(picture(SKIN, (.64, .17, 1, .86))[int(.45 * N):int(.62 * N), ..., :3].reshape(-1, 3)); m = np.median(f, 0); y = lin(c); W_ = np.array([.2126, .7152, .0722]); q = np.maximum(y, 1e-5) / m; l = np.maximum(y @ W_, 1e-5) / (m @ W_)
    y = TONE[0] * np.sqrt(q * l[..., None]); return np.clip(np.where(y < .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055), 0, 1)
def grown(h_, p, out):
    """how much of the hair h_ covers each place p of the head, looking that way: the cards' own cover counts, not their outline"""
    k = fit.load(AS + '/hair/%s/%s' % (h_, h_), d); v = pose.posed(d, k['v'], k['w'])[0]; T, U = [], []
    for f in k['f']:
        for j in range(1, len(f) - 1): q = (f[0], f[j], f[j + 1]); T.append([a for a, _ in q]); U.append([k['vt'][b] for _, b in q])
    al = picture([AS + '/hair/%s/%s' % (h_, f) for f in sorted(os.listdir(AS + '/hair/' + h_)) if f.endswith('.png')][0])[..., 3]; t = BVHTree.FromPolygons(v.tolist(), T); r = np.zeros(len(p))
    for i, (a, o) in enumerate(zip(p, out / np.linalg.norm(out, axis=1, keepdims=True))):
        at, left = Vector(a), .06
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
    near__ = lambda t, m: np.array([t.find_nearest(Vector(q))[3] for q in np.stack([X[m], Y[m], Z[m]], 1)]); lid = hit & (np.abs(y - abs(e[1])) < .024) & (np.abs(Z - e[2]) < .018) & (X > e[0] - .02); m = np.zeros((N, N)); d_ = near__(et, lid); m[lid] = np.exp(-(d_ / .0016) ** 2); m = soft(m, 260); mix(np.clip(m, 0, 1), (.56, .46, .45))
    mix(at(abs(e[1]) - .003, e[2] + .004, .019, .013), (.95, .92, .915)); mix(at(abs(e[1]) - .002, e[2] - .014, .016, .006), (.97, .94, .95)); mix(at(.043, e[2] - .040, .026), (1.01, .955, .95)); mix(at(0, e[2] - .038, .013, .012), (1.01, .94, .93)); mix(at(0, e[2] - .104, .016, .010), (1.01, .97, .97)); mix(np.clip((y - .066) / .008, 0, 1) * np.clip(2 - np.abs(Z - e[2] + .015) / .025, 0, 1), (1.01, .93, .92))
    g *= (1 + .030 * noise(N, 9, 21))[..., None] * (1 + noise(N, 16, 22)[..., None] * np.array([.012, -.018, -.016])); hair = np.zeros((N, N)); under = np.ones((N, N)); m = hit & (Z > e[2] - .05) & (X > J[ID['head']][0] - .05)
    for h_ in A[3:5]: k = fit.load(AS + '/hair/%s/%s' % (h_, h_), d); q = np.zeros((N, N)); q[m] = np.clip(1 - near__(BVHTree.FromPolygons(pose.posed(d, k['v'], k['w'])[0].tolist(), [[a for a, _ in f] for f in k['f']]), m) / .013, 0, 1) ** 1.5; hair += soft(q * np.clip((Z - e[2] + .05) / .05, 0, 1), 70) / len(A[3:5]); a_ = np.zeros((N, N)); all_ = hit & (Z > e[2] - .05); all_[::2] = False; all_[:, ::2] = False; pts = np.stack([X[all_], Y[all_], Z[all_]], 1); a_[all_] = grown(h_, pts, pts - [J[ID['head']][0] + .02, 0, e[2] + .02]); a_[::2] = a_[1::2]; a_[:, ::2] = a_[:, 1::2]; under = np.minimum(under, a_)
    mix(np.clip(hair, 0, 1), (.88, .84, .82))
    if MAN: mix(at(0, e[2] - .085, .055, .035) * np.clip((e[2] - .042 - Z) / .012, 0, 1) * np.clip((Z - e[2] + .135) / .02, 0, 1) * (1 + .3 * noise(N, 300, 23)), (.80, .84, .90) if not TONE or TONE[0][1] > .1 else (.90, .87, .85))      # shaved this morning
    u = soft(under, 50); return np.clip(c * g, 0, 1), np.clip((u - .42) * 2.6 + .35 * noise(N, 260, 24) * (1 - np.abs(2 * u - 1)), 0, 1)      # where hair grows out of the scalp, thinning out towards its edge: person.frag gives it the hair's own colour
def skinned(name, faces, box, sizes, trees, far):
    vt = (VT - [box[0], box[1]]) / [box[2] - box[0], box[3] - box[1]]; o, v, uv, lp, vi, hn, w, ao, lods = part(name, V, vt, faces, W, sizes, trees, far); img, hit = raster.draw(uv, lp, np.concatenate([ao[:, None], v], 1)[vi], N); c = toned(picture(SKIN, box)[..., :3]); l = c @ [.3, .6, .1]; H = np.clip(l - soft(l, 60), -.06, .06); mm = np.linalg.norm(v[vi[lp[:, 1]]] - v[vi[lp[:, 0]]], axis=1).sum() / np.linalg.norm(uv[lp[:, 1]] - uv[lp[:, 0]], axis=1).sum() / N
    n3, n4 = noise(N, 380, 6), noise(N, 200, 7); H = H * .0016 + .000035 * n3 + .00004 * np.minimum(n4, .3); gy, gx = np.gradient(H, mm); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); red = np.clip((c[..., 0] - c[..., 1] - .27) * 7, 0, 1); X, Y, Z = img[..., 1], img[..., 2], img[..., 3]; rough = .53 + .03 * noise(N, 30, 8) + .10 * np.clip((Z - 1.25) / .05, 0, 1) * (name != 'head')
    if name == 'head': e = J[ID['eye_l']]; tz = np.exp(-(Y / .022) ** 2 - ((Z - e[2] - .0) / .07) ** 2) * (X > .05); rough = rough - .08 * tz - .13 * red * (Z < e[2] - .04); c, own = alive(c, X, Y, Z, hit); rough = rough + (1 - rough) * own
    oc = np.clip(.12 + .97 * img[..., 0], 0, 1); save(OUT + '/%s_c.png' % name, np.clip(raster.spread(np.dstack([c, oc]), hit), 0, 1)); save(OUT + '/%s_n.png' % name, np.clip(raster.spread(np.dstack([-gx * nz * .5 + .5, gy * nz * .5 + .5, rough]), hit), 0, 1)); keep(name, whole(lods))
weight = lambda *b: sum(W[:, ID[x + s]] for x in b for s in ('_l', '_r')); hd = W[:, ID['head']] + W[:, ID['neck_01']]; low = weight('hand', 'thumb_01', 'thumb_02', 'index_01', 'index_02', 'finger_01', 'finger_02'); fore = low + weight('lowerarm', 'lowerarm_twist'); arm = fore + weight('upperarm_twist', 'upperarm')
headf = [q for q in F if np.mean([hd[a] for a, _ in q]) > .02 or (min(V[a][2] for a, _ in q) > 1.335 and max(abs(V[a][1]) for a, _ in q) < .15)]; handf = [q for q in F if min(fore[a] for a, _ in q) > .5 and max(V[a][2] for a, _ in q) < J[ID['hand_l']][2] + .042]; neckf = [q for q in headf if np.mean([VT[b][0] for _, b in q]) < .635]; ns = {id(q) for q in neckf}; headf = [q for q in headf if id(q) not in ns]; neckf = [q for q in neckf if abs(np.mean([V[a][1] for a, _ in q])) < .17]; hs = {id(q) for q in handf};      # the throat has its colours on the sheet of the rest of the body
armf = [q for q in F if id(q) not in hs and min(arm[a] for a, _ in q) > .35]
eyes = fit.load(AS + '/eyes/high-poly/high-poly', d); eyes['f'] = [q for q in eyes['f'] if not min(eyes['vt'][b][0] for _, b in q) > .85 or not max(eyes['vt'][b][1] for _, b in q) < .15];      # without the clear cap in front of the iris
ev, ew = pose.posed(d, eyes['v'], eyes['w']); et = BVHTree.FromPolygons(ev.tolist(), [[a for a, _ in q] for q in eyes['f']]); skinned('head', headf, (.64, .17, 1, .86), (9000, 2600, 700), [body, et], .10); skinned('hands', handf + neckf, (0, 0, 1, 1), (5400, 1300, 300), [body], .10)
o, v, uv, lp, vi, hn, w, ao, lods = part('arms', V, VT, armf, W, (1300, 500, 160), [body], .10); keep('hands_summer', whole(lods))
# eyes, brows and lashes share one picture: left half eye above; brows right above, lashes right below
C = np.zeros((N, N, 4)); R_ = np.zeros((N, N, 3)); R_[..., :2] = .5; R_[..., 2] = .6; h = N // 2; yy, xx = np.mgrid[0:h, 0:h]
def put(p, x, y, alpha): a = picture(p)[::2, ::2] * .5 + picture(p)[1::2, 1::2] * .5; C[y:y + h, x:x + h] = a; C[y:y + h, x:x + h, 3] = a[..., 3] if alpha else 1
put(AS + '/eyes/materials/brown_eye.png', 0, 0, False); e_ = C[:h, :h, :3]; red = np.clip((e_[..., :1] - e_[..., 1:2]) * 3, 0, 1); C[:h, :h, :3] = e_ * (1 - red) + red * (e_ @ np.array([.45, .4, .15]))[..., None] * np.array([1.35, .92, .55]);      # brown, not red
C[:h, :h, :3] *= 1 - (1 - red) * np.array([.27, .31, .34])      # the white of an eye lies in the shade of lids and lashes and is never white
R_[:h, :h, 2] = .10
def cards(kind, stem, x, y, name, sizes):
    c = fit.load(AS + '/%s/%s/%s' % (kind, stem, stem), d); p, w = pose.posed(d, c['v'], c['w']); vt = np.stack([c['vt'][:, 0] % 1.0001, 1 - c['vt'][:, 1] % 1.0001], 1) * .5 + [x / N, y / N]; o, v, uv, lp, vi, hn, w, ao, lods = part(name, p, vt, c['f'], w, sizes, [], flat=True); keep(name, lods)
vt = np.stack([eyes['vt'][:, 0] % 1.0001, 1 - eyes['vt'][:, 1] % 1.0001], 1) * .5; o, v, uv, lp, vi, hn, w, ao, lods = part('eyes', ev, vt, eyes['f'], ew, (1000, 300, 100), [body], .03); w = lods
for L in lods: L['shade'] = np.array([ao[np.argmin(((v - q) ** 2).sum(1))] for q in L['v']])
keep('eyes', lods); B_, L_ = sorted(os.listdir(AS + '/eyebrows'))[0], sorted(os.listdir(AS + '/eyelashes'))[0]; tex = lambda k, s: [AS + '/%s/%s/%s' % (k, s, f) for f in sorted(os.listdir(AS + '/%s/%s' % (k, s))) if f.endswith('.png')][0]
put(tex('eyebrows', B_), h, 0, True); cards('eyebrows', B_, h, 0, 'brows', (400, 200, 60)); put(tex('eyelashes', L_), h, h, True); cards('eyelashes', L_, h, h, 'brows_lash', (400, 200, 60)); save(OUT + '/eyes_c.png', np.clip(C, 0, 1)); save(OUT + '/eyes_n.png', R_)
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
        if len(ids) and np.min(np.linalg.norm(p[ids] - p[i], axis=1)) < .022: continue
        ids.append(i)
    P, U, W_, T, S = [], [], [], [], []
    for i in ids:
        q0, n = p[i], hn[i]; a = q0 - crown; a = a / max(np.linalg.norm(a), 1e-6); h_ = np.clip((crown[2] - q0[2]) / .07, 0, 1); a = a * (1 - h_) + np.array([0, 0, -1.]) * h_; t = a - n * (a @ n) + g.normal(size=3) * .16; t -= n * (t @ n); t /= max(np.linalg.norm(t), 1e-6); L = g.uniform(.03, .065); wd = g.uniform(.0018, .0030); side = np.cross(n, t); sw = g.normal() * .10; lift = g.uniform(.001, .005) * g.random(); k = g.integers(4); base = len(P) * 10; c = []
        for j in range(5):
            s = j / 4; x = q0 + t * L * s + side * L * sw * s * s + np.array([0, 0, -1]) * L * .2 * s * s; m = int(np.argmin(((p - x) ** 2).sum(1))); x = x + hn[m] * (np.clip((p[m] - x) @ hn[m], -.01, .01) + .0009 + lift * np.sin(min(s * 1.3, 1) * np.pi / 2)); r = np.cross(hn[m], t); r /= max(np.linalg.norm(r), 1e-6); c += [x - r * wd, x + r * wd]
        P.append(c); U.append([[.702 + .29 * s / 4, .953 + .0112 * (k + z)] for s in range(5) for z in (0, 1)]); W_.append(np.repeat(w[i][None], 10, 0)); T.append(base + np.array([[2 * j + a_, 2 * j + b_, 2 * j + c_] for j in range(4) for a_, b_, c_ in ((0, 1, 3), (0, 3, 2))])); S.append([.8, .8] + [1] * 8)
    P, U, W_, T, S = map(np.array, (P, U, W_, T, S)); out = np.einsum('ki,ki->k', np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]), hn[ids]); T[out < 0] = T[out < 0][:, :, ::-1]; return P, U, W_, T, S
def loose():
    """the picture for strands(): four rows of three or four single hairs, along the free strip below the hair's own picture"""
    w_, h = int(N * .294), int(N * .0112); g = np.random.default_rng(5); C_, A_ = np.zeros((h * 4, w_)), np.zeros((h * 4, w_)); x = np.arange(w_) / w_; yy = np.arange(h)[:, None] + .5
    for k in range(4):
        for _ in range(2): r0, r1 = g.uniform(.3, .7), g.uniform(.15, .85); y = (r0 + (r1 - r0) * x + g.normal() * .08 * np.sin(x * np.pi)) * h; a = np.clip(1.2 * np.clip((g.uniform(.7, 1) - x) / .25, 0, 1) ** .5 + .5 - np.abs(yy - y[None]), 0, 1); sl = slice(k * h, k * h + h); C_[sl] = np.maximum(C_[sl], a * g.uniform(.34, .6)); A_[sl] = np.maximum(A_[sl], a)
    return np.where(A_ > .02, np.clip(C_ / np.maximum(A_, .02), .2, .7), .42), A_
def locks():
    """four locks of strands, side by side in a strip of the hair's picture: grey and cover"""
    h, wd = int(N * .38), int(N * .046); g = np.random.default_rng(3); C_, A_ = np.zeros((h, wd * 4)), np.zeros((h, wd * 4)); y = np.arange(h) / h; xx = np.arange(wd)[None] + .5
    for k in range(4):
        for _ in range(22):
            r0, r1 = g.uniform(.10, .90), g.uniform(.1, .9); r1 = r1 * .5 + r0 * .5; bow = g.normal() * .10; end = g.uniform(.45, 1); x = (r0 + (r1 - r0) * y + bow * np.sin(y * np.pi)) * wd; th = (.8 + .6 * g.random()) * N / 1024 * np.clip((end - y) / .35, 0, 1) ** .6; a = np.clip(th[:, None] + .5 - np.abs(xx - x[:, None]), 0, 1) * (np.clip(y / .06, 0, 1))[:, None]; tone = g.uniform(.24, .62); sl = slice(k * wd, k * wd + wd); C_[:, sl] = C_[:, sl] * (1 - a) + tone * a; A_[:, sl] = np.maximum(A_[:, sl], a)
    C_ = np.where(A_ > .02, C_ / np.maximum(A_, .3), .42); return np.clip(C_, .2, .7), A_
for k, hname in enumerate(A[3:]):
    c = fit.load(AS + '/hair/%s/%s' % (hname, hname), d); p, w = pose.posed(d, c['v'], c['w']); vt = np.stack([c['vt'][:, 0] % 1.0001, 1 - c['vt'][:, 1] % 1.0001], 1); ow = np.zeros_like(w); up = np.clip((p[:, 2] - J[ID['eye_l']][2]) / .10, 0, 1); ow[:, ID['head']] = 1 - .6 * up; ow[:, ID['hair']] = .6 * up; hv = BVHTree.FromPolygons(p.tolist(), [[a for a, _ in q] for q in c['f']]); a = picture(tex('hair', hname)); l = a[..., :3] @ [.3, .6, .1]; cx = J[ID['head']][0] + .03; rim = lambda q: J[ID['eye_l']][2] + .040 + .26 * np.clip(q[0] - cx, -.2, .2) - .012 * np.clip((cx - q[0]) / .09, 0, 1); high = [np.mean([p[i][2] - rim(p[i]) for i, _ in q]) > .012 for q in c['f']]
    rm = np.array([rim(q) for q in p]); low_ = np.array([body.find_nearest(Vector(q))[0] for q in p]); t = np.clip((p[:, 2] - rm + .055) / .045, 0, 1); pressed = p + (low_ + (p - low_) * np.minimum(1, .10 + .0030 / np.maximum(np.linalg.norm(p - low_, axis=1), 1e-5))[:, None] - p) * t[:, None]; near_ = [np.mean([p[i][2] - rm[i] for i, _ in q]) < .030 for q in c['f']]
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
        keep(nm, lods)
    a[int(N * .95):, int(N * .7):] = 0; l = a[..., :3] @ [.3, .6, .1]; full = a[..., 3] > .5; mean_ = l[full].mean(); l = np.clip(mean_ + (l - mean_) * 1.5, .06, 1)
    if hname.startswith('short'): c_, a_ = locks(); y_, x_ = int(N * .53), int(N * .815); l[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1]] = c_ * mean_ / .42; a[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1], 3] = a_
    if hname[:4] in ('long', 'bob0', 'pony'): c_, a_ = loose(); y_, x_ = int(N * .953), int(N * .702); l[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1]] = c_ * mean_ / .42; a[y_:y_ + c_.shape[0], x_:x_ + c_.shape[1], 3] = a_
    H = (l - soft(l, 40)) * .0012; gy, gx = np.gradient(H, .0006); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); g = np.clip(l[..., None] * np.array([1.02, .98, .92]) * 1.5, 0, 1); save(OUT + '/hair%d_c.png' % k, np.dstack([g, a[..., 3]])); save(OUT + '/hair%d_n.png' % k, np.dstack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.full((N, N), .58)]))
