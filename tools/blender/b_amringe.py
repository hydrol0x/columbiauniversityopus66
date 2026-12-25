"""Bronze bust of J. H. Van Amringe (W. O. Partridge, 1922) on its round foot, for the memorial in the south-east quadrangle:
     GNM=.../gnm_head.npz blender -b --python tools/blender/b_amringe.py -- assets/models
Model frame: x his left, y back (he faces -y), z up from the top of the pedestal; metres. Sizes and lines were measured in the walking tour (seconds 1464 to 1470) after
solving the cameras from the twelve columns and the pedestal. The skull under the likeness starts from the mean head of Google's GNM Head 4.0 (Apache License 2.0; the file is
read from $GNM and is not part of the repository) and is then shaped by hand: age, brows, nose, lids; hair, moustache and whiskers are laid lock by lock; the dress is worked in a
distance volume. Everything is melted into one skin, gone over with strokes of the modelling tool, and thinned."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import b_statues as bs
from b_statues import fbm, mix, rgb, vnoise
TAU = 2 * PI; K = 1.46; HEAD = V(-.018, .008, .777); TURN = rot((0, 0, 1), 4.)      # scale of the head over life, place of the eyes' level, a slight turn to his left
gauss = lambda d, w: np.exp(-(d / w) ** 2)
def dist_poly(P, L, closed=False):
    """distance of the points P (n, k) to the polyline L (m, k), and how far along it (0..1) the nearest point lies"""
    L = np.asarray(L, float); best = np.full(len(P), 1e9); at = np.zeros(len(P)); seg = np.linalg.norm(np.diff(L, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); 
    for i in range(len(L) - 1):
        ab = L[i + 1] - L[i]; t = np.clip((P - L[i]) @ ab / max(ab @ ab, 1e-12), 0, 1); d = np.linalg.norm(P - L[i] - t[:, None] * ab, axis=1); m = d < best; best[m] = d[m]; at[m] = (cum[i] + t[m] * seg[i]) / cum[-1]
    return best, at
def spl(L, n=6): return spline(np.asarray(L, float), n)

# ---- meshes in numpy: join, remesh, normals ------------------------------------------------------------------------------------------------------
def arrays(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", p); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); return p.reshape(-1, 3).astype(float), t.reshape(-1, 3)
def remesh(parts, h):
    """one skin round all the closed meshes (P, F)"""
    P = np.concatenate([p for p, f in parts]); n = 0; F = []
    for p, f in parts: F += [tuple(int(i) + n for i in q) for q in f]; n += len(p)
    me = bpy.data.meshes.new("r"); me.from_pydata(P.tolist(), [], F); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = h; m.adaptivity = 0; bpy.context.view_layer.update(); r = arrays(o); bpy.data.objects.remove(o); return r
def normals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3):
        for a in range(3): N[:, a] += np.bincount(F[:, k], n[:, a], len(P))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def neighbours(F, n): e = np.unique(np.sort(np.concatenate([F[:, :2], F[:, 1:], F[:, [2, 0]]]), 1), axis=0); return np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]), n
def relax(X, nb, it=1, k=.5, w=None):
    i, j, n = nb; c = np.maximum(np.bincount(i, minlength=n), 1); X = X.copy(); one = X.ndim == 1; X = X[:, None] if one else X
    for _ in range(it):
        a = np.stack([np.bincount(i, X[j, q], n) for q in range(X.shape[1])], 1) / c[:, None]; X = X + (a - X) * (k if w is None else (k * w)[:, None])
    return X[:, 0] if one else X
def tube_mesh(pts, r, wide=1.7, lobes=3, groove=.28, up=None, seg=20, twist=0.):
    """a lock: a tapered, flattened strand with grooves along it; up: the direction in which it is flat (the normal of the skin)"""
    p = np.asarray(pts, float); n = len(p); r = np.broadcast_to(r, (n,)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.broadcast_to(up, p.shape); U = up - T * (up * T).sum(1, keepdims=True); U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9); W = np.cross(T, U); a = np.arange(seg) * TAU / seg; out = []
    for i in range(n): tw = twist * i / n; rr = r[i] * (1 - groove * (.5 + .5 * np.cos(a * lobes * 2 + .4)) * (np.abs(np.cos(a)) ** .5)); q = p[i] + (np.cos(a + tw) * rr * wide)[:, None] * W[i] + (np.sin(a + tw) * rr)[:, None] * U[i]; out.append(q)
    P = np.concatenate(out + [p[:1], p[-1:]]); F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]; b = n * seg; F += [(b, (k + 1) % seg, k) for k in range(seg)] + [(b + 1, (n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg) for k in range(seg)]; return P, F
def ball(c, r, R=None, n=20):
    th = np.linspace(0, PI, n)[1:-1]; a = np.arange(2 * n) * PI / n; P = np.stack([np.outer(np.sin(th), np.cos(a)), np.outer(np.sin(th), np.sin(a)), np.outer(np.cos(th), np.ones(2 * n))], -1).reshape(-1, 3); P = np.concatenate([P, [(0, 0, 1), (0, 0, -1)]]) * r; P = P if R is None else P @ R.T; m = 2 * n; q = n - 2
    F = [(i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m) for i in range(q - 1) for k in range(m)] + [(q * m, k, (k + 1) % m) for k in range(m)] + [(q * m + 1, (q - 1) * m + (k + 1) % m, (q - 1) * m + k) for k in range(m)]; return P + c, F

# ---- the head: x his left, y back, z up, zero between the eyes, metres at the size of the bronze ------------------------------------------------
def skull():
    d = np.load(os.environ["GNM"], allow_pickle=False); T = d["template_vertex_positions"].astype(float); names = [str(n) for n in d["vertex_group_names"]]; G = d["vertex_groups"]; comp = d["mesh_component_names"]; Q = d["quads"]
    g = lambda n: G[names.index(n)] > .5
    X = np.stack([T[:, 0], .044 - T[:, 2], T[:, 1] - .303], 1) * K; skin = g("skin"); eye = g("eyes"); qs = Q[skin[Q].all(1)]
    warp = shape(X); parts = []
    # skin, closed at the neck
    ids = np.unique(qs); im = np.full(len(X), -1); im[ids] = np.arange(len(ids)); F = im[qs]; P = warp[ids]; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); s = {(a, b) for a, b in e.tolist()}; bd = {a: b for a, b in s if (b, a) not in s}; FF = [tuple(q) for q in F.tolist()]
    while bd:
        a0, b = bd.popitem(); loop = [a0]
        while b != a0: loop.append(b); b = bd.pop(b)
        c = P[loop].mean(0); P = np.concatenate([P, [c]]); k = len(P) - 1; FF += [(k, loop[(i + 1) % len(loop)], loop[i]) for i in range(len(loop))]; print("INFO hole of", len(loop), "closed at", c.round(3))
    parts.append((P, FF)); return parts
DROP = -.0105      # the eyes sit lower than in the mean head, close over a short strong nose
EYE = [V(s * .0305 * K, (.044 - .0995) * K + .0062, DROP) for s in (1, -1)]; RE = .0149 * K
def shape(X):
    """from the mean young head to a heavy-browed man of seventy: every line moves a soft region by so many millimetres (his left out, back, up)"""
    X = X.copy(); s = np.sign(X[:, 0]); ax = np.abs(X[:, 0]); y, z = X[:, 1].copy(), X[:, 2].copy(); D = np.zeros_like(X)
    def pull(c, r, v, mirror=True):
        r = np.broadcast_to(r, (3,)); q = np.stack([(ax if mirror else X[:, 0]) - c[0], y - c[1], z - c[2]], 1) / r; w = np.exp(-(q ** 2).sum(1)); D[:, 0] += w * v[0] / 1000 * (s if mirror else 1); D[:, 1] += w * v[1] / 1000; D[:, 2] += w * v[2] / 1000
    up = smooth((z - .035) / .10); D[:, 2] += .020 * up; D[:, 0] += X[:, 0] * (.040 * smooth((z + .02) / .06) + .055 * smooth((z - .04) / .06))      # high crown, broad temples
    front = smooth((-y - .02) / .06); pull((.060, -.1, .017), (.016, .03, .011), (0, -2.5, -4.5))
    pull((0, -.112, .075), (.070, .05, .045), (0, -4, 0)); pull((.055, -.09, .085), (.035, .05, .04), (3, -3, 0))      # full, square forehead
    pull((.026, -.118, .030), (.020, .03, .010), (0, -7.5, -4)); pull((.050, -.105, .029), (.018, .03, .010), (1, -6.5, -4.5)); pull((0, -.12, .024), (.012, .03, .012), (0, -4.5, 0)); pull((.074, -.075, .022), (.015, .03, .016), (2, -2, -2))      # the bar of the brows, low and forward
    pull((.044, -.085, .001), (.028, .025, .017), (0, 5.5, 0)); pull((.022, -.1, .004), (.008, .02, .012), (0, 5, 0))      # eyes sunk, the corners by the nose deepest
    pull((0, -.125, .004), (.010, .03, .020), (0, -3.5, 0)); pull((0, -.14, -.026), (.012, .03, .018), (0, -3.5, 0)); pull((0, -.145, -.050), (.016, .03, .013), (0, -4.5, -3)); pull((.020, -.128, -.052), (.010, .02, .012), (2.0, -2, -1)); pull((.013, -.125, -.020), (.007, .03, .022), (-2.6, 1, 0)); pull((0, -.13, -.020), (.007, .03, .025), (0, -2.5, 0))      # straight strong nose, wide wings
    pull((.066, -.085, -.026), (.022, .03, .016), (2.0, -1.5, 0)); pull((.056, -.09, -.060), (.026, .03, .030), (-1, 5.0, 0)); pull((.044, -.1, -.034), (.018, .03, .014), (0, 2.5, 0)); pull((.070, -.045, -.090), (.03, .04, .03), (2.5, 0, -4)); pull((.085, -.06, .03), (.02, .03, .025), (-3.0, 0, 0))      # cheekbones, hollow cheeks, heavy jaw, temples
    pull((.042, -.112, -.022), (.015, .02, .007), (0, -1.6, -1.0))      # bags under the eyes
    pull((0, -.12, -.128), (.034, .04, .022), (0, -9, 9)); pull((0, -.12, -.108), (.045, .03, .012), (0, 5, 0)); pull((0, -.08, -.155), (.05, .05, .018), (0, 9, 8))      # the chin a round knob, deep under the lip and under itself
    ear = smooth((ax - .094) / .018) * gauss(y - .012, .06) * gauss(z + .035, .075); D[:, 0] += s * .003 * ear; D[:, 1] -= (y - .02) * .10 * ear; D[:, 1] += .004 * ear; D[:, 2] += (.015 + (z + .035) * .06) * ear      # long ears, a little out
    X = X + D; face = smooth((-X[:, 1] - .035) / .035); X[:, 2] += face * DROP * smooth((X[:, 2] + .050) / .042) * smooth((.085 - X[:, 2]) / .060)
    c = V(0, .020); r = np.hypot(X[:, 0] - c[0], X[:, 1] - c[1]); lim = .072 + .06 * smooth((X[:, 2] + .215) / .045); q = np.where(r > lim, lim / np.maximum(r, 1e-6), 1.) * (X[:, 2] < -.165) + (X[:, 2] >= -.165); X[:, :2] = c + (X[:, :2] - c) * q[:, None]; return X      # the neck, without the shoulders

def rays(S, O, d):
    """where the rays from the points O along d first meet the skin; what misses is left out by the strokes"""
    out = []
    for o in O: h = S.tree().ray_cast(tuple(o), tuple(d)); out.append(tuple(h[0]) if h[0] is not None else (np.nan,) * 3)
    return A(out)
def surf_front(S, xz): return rays(S, [(x, -.4, z) for x, z in xz], (0, 1, 0))
def surf_side(S, s, yz): return rays(S, [(s * .4, y, z) for y, z in yz], (-s, 0, 0))
class Skin:
    """dense mesh under the tool: strokes push it along its normals"""
    def __init__(s, P, F): s.P, s.F = P, F; s.nb = neighbours(F, len(P)); s.N = normals(P, F)
    def refresh(s): s.N = normals(s.P, s.F); s.t = None; return s
    t = None
    def tree(s):
        from mathutils.bvhtree import BVHTree
        if s.t is None: s.t = BVHTree.FromPolygons(s.P.tolist(), s.F.tolist())
        return s.t
    def add(s, d): s.P = s.P + s.N * np.asarray(d)[:, None]; return s
    def near(s, L, r): L = np.asarray(L); lo, hi = L.min(0) - r, L.max(0) + r; return np.nonzero(((s.P > lo) & (s.P < hi)).all(1))[0]
    def stroke(s, L, amp, w, taper=(.15, .15), side=0., wside=None, up=None):
        """amp metres (negative: cut in) along the line L of width w; side: puffs the flank below (negative) or above by that much over wside"""
        L = np.asarray(L); L = L[np.isfinite(L).all(1)]
        if len(L) < 3: return s
        r = 3.2 * max(w, wside or 0); i = s.near(L, r); d, t = dist_poly(s.P[i], L); e = np.minimum(smooth(t / max(taper[0], 1e-6)) if taper[0] else 1, smooth((1 - t) / max(taper[1], 1e-6)) if taper[1] else 1); a = amp * gauss(d, w) * e; m = s.N[i] @ (up if up is not None else V(0, 0, 0)) if up is not None else 1
        s.P[i] += s.N[i] * (a * (np.clip(m * 2, 0, 1) if up is not None else 1))[:, None]; return s
def head_skin(h):
    P, F = remesh(skull() + [ball(c, RE) for c in EYE], h); P, F = main_shell(P, F); x, y, z = P.T; up = smooth((z + .11) / .16); lim = np.interp(z, [-.17, -.13, -.10, -.07, -.04, 0], [.078, .083, .092, .106, .128, .20]); y = lim - np.logaddexp(0, (lim - y) / .010) * .010; P = np.stack([x, y, z], 1); P = P + np.stack([-np.sign(x) * .0045 * gauss(y + .012, .050) * gauss(z - .042, .038) * smooth((np.abs(x) - .05) / .03), .010 * smooth((y - .02) / .10) * up, 0 * z], 1); S = Skin(P, F);      # the skull longer behind and flatter at the temples than the mean one
    S.P = relax(S.P, S.nb, 2); return S.refresh()
def main_shell(P, F):
    l = np.arange(len(P)); e = np.concatenate([F[:, :2], F[:, 1:]])
    while True:
        m = np.minimum(l[e[:, 0]], l[e[:, 1]]); n = l.copy(); np.minimum.at(n, l[e[:, 0]], m); np.minimum.at(n, l[e[:, 1]], m); n = n[n]; n = n[n]
        if (n == l).all(): break
        l = n
    u, c = np.unique(l, return_counts=True); k = l == u[c.argmax()]; i = np.full(len(P), -1); i[k] = np.arange(k.sum()); return P[k], i[F[k[F].all(1)]]

def face(S):
    """what the tool does on the face: frown, lids, iris, folds"""
    F_ = lambda L, n=5: surf_front(S, spl(A(L, float) / 1000, n)); e = DROP * 1000
    def both(L, *a, **k):
        for s in (1, -1): S.stroke(F_([(s * x, z) for x, z in L]), *a, **k)
    # forehead: three long shallow wrinkles, broken by the thumb, and the two upright ones over the nose
    S.stroke(F_([(-56, 55), (-30, 60), (-4, 57), (24, 61), (56, 53)]), -.0022, .0045, (.3, .3)); S.stroke(F_([(-44, 75), (-20, 79), (6, 76), (30, 80), (46, 74)]), -.0017, .0050, (.3, .3)); S.stroke(F_([(-30, 40), (-12, 43), (0, 40), (16, 43), (34, 39)]), -.0016, .0036, (.3, .3)); S.stroke(F_([(-50, 66), (0, 68), (50, 65)]), .0013, .006, (.3, .3))
    both([(8, 6 + e), (10, 20 + e), (14, 34 + e)], -.0036, .0036, (.3, .3)); S.stroke(F_([(-9, 7 + e), (0, 4 + e), (9, 7 + e)]), -.0016, .0036, (.3, .3)); S.refresh()
    # the sockets sunk under a heavy brow, lowest at the nose, that keeps the whole eye in the shade
    q = lambda L: [(x, z + e) for x, z in L]
    for s in (1, -1): i = np.nonzero(S.P[:, 1] < -.03)[0]; g_ = np.exp(-((S.P[i, 0] - s * .043) / .021) ** 2 - ((S.P[i, 2] - .002 - DROP) / .0135) ** 2); S.P[i] += V(0, .0058, 0) * g_[:, None]
    S.refresh(); both(q([(12, 15), (24, 18.5), (40, 21), (56, 18.5), (69, 9)]), .0052, .0066, (.12, .25)); S.refresh(); both(q([(16, 9), (28, 12.5), (42, 14), (56, 10)]), -.0026, .0032, (.2, .2)); both(q([(56, 11), (65, 3), (71, -7)]), .0030, .0042, (.3, .3)); S.refresh()
    # eyes: a deep fold under the brow, the edge of the upper lid, the lower lid with its bag
    q = lambda L: [(x, z + e) for x, z in L]
    both(q([(24, 4), (31, 11.5), (43, 13.5), (56, 8), (66, -3), (72, -11)]), -.0072, .0044, (.12, .25)); both(q([(27, 1), (34, 7.2), (43, 8.6), (53, 5), (61, -2.5)]), .0036, .0024, (.1, .1)); S.refresh()
    both(q([(27, -.5), (34, 4.8), (43, 6.0), (53, 2.6), (61, -4)]), -.0042, .0017, (.05, .05)); both(q([(28, -2), (36, -6.8), (45, -7.6), (54, -5.8), (61, -3.6)]), .0022, .0018, (.1, .1)); both(q([(29, -5.2), (37, -10.6), (46, -11.6), (56, -8.8)]), -.0018, .0020, (.2, .2)); both(q([(27, -10), (36, -20), (48, -24), (61, -18)]), -.0036, .0042, (.2, .3)); both(q([(35, -14), (46, -17), (55, -14)]), .0024, .0048, (.3, .3)); both(q([(64, -5), (73, -10), (80, -17)]), -.0014, .0022); S.refresh()
    for s in (1, -1):      # iris: a cut ring and a deep pupil that leaves a crumb of metal for the light
        c = V(s * 42.0, 0.2 + e) / 1000; m = (S.P[:, 1] < -.05) & (np.abs(S.P[:, 0] - c[0]) < .02) & (np.abs(S.P[:, 2] - c[1]) < .012); i = np.nonzero(m)[0]; d = np.hypot(S.P[i, 0] - c[0], S.P[i, 2] - c[1]); r = np.hypot(S.P[i, 0] - c[0] + .0022, S.P[i, 2] - c[1] - .0026); a = -.0014 * gauss(d - .0082, .0012) - .0040 * smooth((.0052 - d) / .0022) + .0030 * smooth((.0024 - r) / .0014); vis = smooth((.0046 - (S.P[i, 2] - c[1])) / .002); S.P[i] += V(0, -1, 0) * (a * vis)[:, None]
    S.refresh()
    # nose: wings and nostrils; the long folds to the corners of the moustache; cheek planes
    both([(13, -41), (19, -44), (23, -50), (23, -57)], -.0034, .0028); both([(9, -63), (15, -61.5)], -.0060, .0038, (.05, .05)); S.refresh()
    both([(28, -46), (36, -56), (46, -68), (56, -80)], -.0042, .0075, (.25, .3)); both([(66, -50), (72, -70), (72, -92)], -.0030, .012, (.3, .3)); S.refresh()
    for s in (1, -1):      # the ear: shell cut deep, rim standing, lobe free of the jaw
        Y = lambda L: surf_side(S, s, spl(A(L, float) / 1000, 5)); S.stroke(Y([(14, -20), (20, -32), (18, -46), (10, -52)]), -.0055, .0055, (.1, .1)); S.stroke(Y([(12, -2), (26, -4), (33, -18), (30, -38)]), -.0022, .0022); S.stroke(Y([(-1, -30), (-3, -52), (0, -74)]), -.0040, .0030)
    return S.refresh()

def combed(S):
    """the short hair and the brows, drawn into the clay with the comb: long uneven furrows between low ridges, no more"""
    rs = np.random.RandomState(11); e = DROP * 1000
    for s in (1, -1):
        for k in range(15):      # brows: strokes up and out; a tuft stands off at the outer end
            u = k / 14; x = 13 + 52 * u; z = 15 + 6 * math.sin(u * 2.6) - 5 * u + e; dx, dz = 9 + 5 * u, 6 - 8 * u; S.stroke(surf_front(S, spl(A([(s * (x - .4 * dx), z - .5 * dz), (s * (x + .3 * dx), z + .3 * dz), (s * (x + dx), z + dz)]) / 1000, 4)), rs.choice([-.0018, .0022]) * (.55 + .5 * u), .0024, (.3, .5))
        S.stroke(surf_front(S, spl(A([(s * 50, 19 + e), (s * 59, 19 + e), (s * 68, 15 + e)]) / 1000, 5)), .0042, .0042, (.4, .3)); S.refresh()
        def skin(L): q = surf_side(S, s, L); q[np.abs(q[:, 0]) < .063] = np.nan; return q      # not where the ray only grazes the forehead
        def region(y, z): zt = np.interp(y, [-58, -46, -20, 30, 92], [38, 62, 82, 80, 64]); zb = np.interp(y, [-58, -40, -8, 25, 60, 92], [14, 4, 22, 24, -70, -96]); return min(z - zb, zt - z) / 12
        q = S.P[:, 1:] * 1000; m = S.P[:, 0] * s > .05; r = np.zeros(len(S.P)); r[m] = [min(1, max(0, region(y, z))) for y, z in q[m]]; S.add(.0014 * smooth(r)); S.refresh()      # the hair stands a little off the bald skin
        for k in range(150):
            y, z = rs.uniform(-58, 92), rs.uniform(-96, 82)
            if region(y, z) < -.3 or (-10 < y < 56 and z < 26): continue
            ln = rs.uniform(22, 46); back = np.clip((y + 5) / 75, 0, 1); L = []; ph = rs.uniform(0, 6)
            for i in range(6): L.append((y, z)); y += ln / 5 * (1 - .45 * back); z += ln / 5 * (.22 - 1.15 * back) + 1.1 * math.sin(i * 1.3 + ph)
            S.stroke(skin(spl(A(L) / 1000, 3)), rs.choice([-1, -1, 1]) * rs.uniform(.0010, .0026), rs.uniform(.0017, .0032), (.3, .4))
        S.stroke(skin(spl(A([(-34, 26), (-14, 22), (4, 27), (22, 26)]) / 1000, 5)), -.0040, .0034, (.3, .2)); S.stroke(skin(spl(A([(-30, 33), (-10, 30), (10, 34), (30, 30)]) / 1000, 5)), .0032, .0050, (.3, .3))      # the lock that lies over the ear
    for k in range(120):
        x, z = rs.uniform(-76, 76), rs.uniform(-100, 60); L = []; ph = rs.uniform(0, 6); ln = rs.uniform(24, 48)
        for i in range(6): L.append((x, .4, z)); z -= ln / 5; x += x * .03 + 1.2 * math.sin(i * 1.2 + ph)
        S.stroke(rays(S, [V(p[0] / 1000, .4, p[2] / 1000) for p in spl(L, 3)], (0, -1, 0)), rs.choice([-1, -1, 1]) * rs.uniform(.0010, .0024), rs.uniform(.0018, .0034), (.3, .4))
    return S.refresh()

# ---- hair -----------------------------------------------------------------------------------------------------------------------------------------
class Skinhit:
    def __init__(s, P, F):
        from mathutils.bvhtree import BVHTree
        s.t = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], [tuple(f) for f in F.tolist()])
    def __call__(s, p): h = s.t.find_nearest(tuple(p)); return A(h[0]), A(h[1])
def relax_line(c, it):
    for _ in range(it): c[1:-1] = c[1:-1] * .5 + (c[:-2] + c[2:]) * .25
    return c
def lay(H, guide, r, lift, sp=5, **k):
    """a lock along the guide points: each is drawn to the skin and lifted off it by lift (one number or one for each point; None keeps the point free in the air)"""
    P = []; N = []
    for p, l in zip(guide, lift if isinstance(lift, (list, tuple)) else [lift] * len(guide)): q, n = H(p); P.append(p if l is None else q + n * l); N.append(n)
    c = spline(np.column_stack([P, N]), sp); m = len(c); t = np.linspace(0, 1, m); R = r * np.minimum(1, .45 + 2.2 * t) * np.clip((1 - t) * 2.6, .10, 1) ** .7; return tube_mesh(c[:, :3], R, up=c[:, 3:], **k)
W = [(76, -62, -112, 13, 16, 16), (68, -75, -134, 17, 19, 24), (62, -80, -163, 21, 20, 27), (57, -76, -193, 22, 18, 25), (54, -70, -214, 19, 14, 17)]      # the body of the whiskers: place and half sizes in mm
FILL = [(70, -46, -112, 11, 24, 20), (62, -50, -136, 16, 26, 24), (56, -52, -164, 18, 24, 26), (54, -50, -192, 17, 22, 24), (51, -90, -118, 13, 15, 17), (47, -86, -142, 13, 15, 20), (46, -80, -166, 13, 15, 20)]      # and what joins it to the jaw behind
JAW = A([(-10, -4), (-3, -34), (-5, -66), (4, -92), (-2, -118), (-18, -146), (-26, -176), (-30, -212), (-90, -214), (-104, -150), (-92, -118), (-66, -100), (-44, -78), (-31, -50), (-25, -6)], float)      # where the beard grows, from the side: before the ear, down over the jaw to the collar
def jaw(P):
    """0 on the bare skin, 1 well inside the beard (points in mm)"""
    q = P[:, 1:]; d, _ = dist_poly(q, np.vstack([JAW, JAW[:1]])); n = vnoise(P / 40., 3.1, 21) - .5; return smooth((np.where(poly_in(q, JAW), d, -d) + 3 + 9 * n) / 15) * smooth((np.abs(P[:, 0]) - 34) / 12)
def hair(S):
    P = S.P * 1000.; jm = jaw(P); S.add(jm * .001 * np.interp(-P[:, 2], [0, 40, 80, 110, 150, 220], [1.2, 2.2, 4.5, 8.0, 9.0, 8.0])); S.P += (relax(S.P, S.nb, 6, .5) - S.P) * jm[:, None]; S.refresh()
    from mathutils.bvhtree import BVHTree
    H = Skinhit(S.P, S.F); rs = np.random.RandomState(7); out = []; j = lambda a: rs.normal(0, a / 1000., 3); mm = lambda *p: V(*p) / 1000.; e = DROP * 1000
    for s in (1, -1):
        f = lambda x, y, z: mm(s * x, y, z)
        # moustache: a full wedge of hair over the whole mouth, two layers, sweeping out over the whiskers; tips turned up a little
        out.append(ball(f(21, -128, -86), mm(22, 13, 10), rot((0, 1, 0), s * 22))); out.append(ball(f(43, -113, -101), mm(20, 12, 10), rot((0, 1, 0), s * 38)))
        up_ = lambda u, v: [(3 + 15 * u, -146 + 9 * u, -69 + 1 * u), (13 + 14 * u, -143 + 9 * u, -75 + 5 * u), (29 + 14 * u, -132 + 11 * u, -86 + 8 * u + v), (44 + 13 * u + 2 * v, -118 + 12 * u, -103 + 13 * u + 2 * v), (55 + 12 * u + 3 * v, -106 + 13 * u, -120 + 16 * u + 3 * v), (62 + 11 * u + 3 * v, -98 + 12 * u, -132 + 17 * u + 5 * v)]
        lo_ = lambda u, v: [(1.5 + 13 * u, -148 + 6 * u, -75 + 1 * u), (7 + 15 * u, -148 + 7 * u, -83 + 3 * u), (19 + 16 * u, -140 + 11 * u, -93 + 7 * u), (33 + 15 * u + 2 * v, -127 + 13 * u, -107 + 11 * u + 2 * v), (44 + 14 * u + 2 * v, -114 + 12 * u, -126 + 15 * u + 3 * v), (49 + 14 * u + 3 * v, -108 + 12 * u, -138 + 17 * u + 4 * v)]
        for path, n, base in ((up_, 8, A([.001, .0055, .0075, .0080, .0070, .0045])), (lo_, 7, A([.003, .0080, .0090, .0085, .0070, .0045]))):      # each lock pressed on by itself: broad and narrow, long and short, some crossing their neighbours
            for k in range(n):
                u = np.clip((k + rs.uniform(-.45, .45)) / (n - 1), -.05, 1.05); v = rs.uniform(-1.6, 1.6); g = spline(np.column_stack([A(path(u, v), float), base + rs.uniform(-.002, .0045)]), 6); n_ = len(g); i0 = 0 if k % 3 == 0 else int(n_ * rs.uniform(.0, .34)); i1 = int(n_ * rs.uniform(.68, 1.)); g = g[i0:i1]; t = np.linspace(0, 1, len(g)); g[:, 2] += rs.uniform(-3.5, 3.5) * np.sin(PI * t) + rs.uniform(-2.5, 2.5) * np.sin(TAU * t); g = g[::max(1, len(g) // 6)]
                out.append(lay(H, [f(*p[:3]) + j(.8) for p in g], rs.choice([.0046, .0060, .0078, .0092]) * rs.uniform(.9, 1.1), g[:, 3].tolist(), lobes=int(rs.choice([1, 2, 2, 3])), wide=rs.uniform(1.2, 1.8), groove=rs.uniform(.2, .45)))
        # the whiskers: a body of hair along the jaw, and on it locks that fall forward and down on both sides of the chin and curl at their ends
        body = [ball(f(x, y, z), mm(a, b, c) - .0015, n=12) for x, y, z, a, b, c in W + FILL]; out += body; PB = np.concatenate([p for p, _ in body]); n = 0; FB = []
        for p, q in body: FB += [tuple(i + n for i in t) for t in q]; n += len(p)
        tb = BVHTree.FromPolygons([tuple(p) for p in PB.tolist()], FB); cen = lambda z: A([np.interp(-z, [-w[2] for w in W], [w[i] for w in W]) for i in (0, 1)])
        def HB(z, t):
            c = cen(z); o = V(s * c[0], c[1], z) / 1000; d = V(s * math.sin(t), -math.cos(t), 0); h = tb.ray_cast(tuple(o + d * .07), tuple(-d)); return (A(h[0]), d) if h[0] is not None else (o + d * .010, d)
        # one mass from the ear to the moustache: flat locks half sunk in it, down and forward over the cheek, down and back over the neck
        tj = BVHTree.FromPolygons([tuple(p) for p in np.vstack([S.P, PB]).tolist()], S.F.tolist() + [tuple(i + len(S.P) for i in t) for t in FB]); m_ = 0
        while m_ < 74:
            y, z = rs.uniform(-100, 4), rs.uniform(-196, -78)
            if not poly_in(A([(y, z)]), JAW)[0]: continue
            m_ += 1; lo = smooth(A([(-z - 85) / 60]))[0]; ln = rs.uniform(24, 40) + 26 * lo; ph = rs.uniform(0, 6); am = rs.uniform(2, 7) * (.35 + lo); L = []; r = rs.uniform(.0040, .0058) + rs.uniform(.0005, .0036) * lo; sl = -.42 + .75 * lo * smooth(A([(y + 95) / 50]))[0]
            for i in range(6): t = i / 5; L.append((y + sl * ln * t + am * (math.sin(t * 4 + ph) - math.sin(ph)), z - ln * t))
            c = []
            for y_, z_ in spl(A(L), 4) / 1000:
                h = tj.ray_cast((s * .4, y_, z_), (-s, 0, 0))
                if h[0] is not None and abs(h[0][0]) > .034: c.append(np.concatenate([A(h[0]), A(h[1])]))
            if len(c) < 9: continue
            c = relax_line(A(c), 3); t = np.linspace(0, 1, len(c)); n_ = unit_rows(c[:, 3:]); out.append(tube_mesh(c[:, :3] + n_ * (r * (-.55 + .80 * np.sin(PI * np.clip(t * .9, 0, 1))))[:, None], r * np.minimum(1, .35 + 2.5 * t) * np.clip((1 - t) * 2.2, .12, 1) ** .75, up=n_, lobes=2, wide=rs.uniform(1.3, 2.0), groove=.35))
        for k in range(46):
            top = -98 - 100 * ((k + .5) / 54) ** .9; th = -1.75 + 3.9 * ((k * .618034) % 1.) + rs.uniform(-.1, .1); top -= 12 * max(0, -math.sin(th)); l = rs.uniform(44, 84) * (1 - .25 * k / 54); sw = rs.uniform(.25, .75) * (1 if rs.uniform() < .5 else -1); ph = rs.uniform(-.8, .8); fr = rs.uniform(3.4, 5.6); hi = rs.uniform(.0030, .0070); g = []
            for q in range(7): u = q / 6; t = th + sw * (math.sin(u * fr + ph) - math.sin(ph)) * (.5 + .6 * u) - .22 * u; P, d = HB(top - l * u, t); g.append(np.concatenate([P + d * (.0005 + hi * math.sin(PI * min(1, .12 + u * .95)) + .003 * u), d]))
            c = spline(A(g), 5); t = np.linspace(0, 1, len(c)); r = rs.uniform(.0060, .0100); out.append(tube_mesh(c[:, :3], r * np.minimum(1, .4 + 3 * t) * np.clip((1 - t) * 2.0, .12, 1) ** .75, up=c[:, 3:], lobes=2, wide=rs.uniform(1.1, 1.6), groove=.45))
    return out

def melt(S):
    """the inner edge of the whiskers wiped into chin and jaw with the thumb, before the wire goes over them"""
    S.P = relax(S.P, S.nb, 1, .5); P = S.P * 1000.; x = np.abs(P[:, 0]); m = smooth((x - 26) / 6) * smooth((50 - x) / 9) * smooth((-P[:, 2] - 104) / 10) * smooth((190 + P[:, 2]) / 14) * smooth((-62 - P[:, 1]) / 10); S.P += (relax(S.P, S.nb, 40, .6) - S.P) * (.85 * m)[:, None]; return S.refresh()
def strands(S):
    """moustache and whiskers gone over with the wire tool: furrows that wind along together, as the locks do"""
    P = S.P * 1000.; cen = lambda z: [np.interp(-z, [-w[2] for w in W], [w[i] for w in W]) for i in range(5)]; d = np.zeros(len(P)); wave = lambda q: 1 - np.abs(np.sin(q)) ** .8 * 2
    for s in (1, -1):
        x, y, z = P[:, 0] * s, P[:, 1], P[:, 2]; cx, cy, _, a, b = cen(z); r = np.sqrt(((x - cx) / a) ** 2 + ((y - cy) / b) ** 2); m = smooth((1.85 - r) / .45) * smooth((-z - 100) / 12) * (x > 12); t = np.arctan2(x - cx, -(y - cy)); q = np.stack([x / 40, y / 40, z / 40], 1); n1 = vnoise(q, 1.1, 3 + s) - .5; n2 = vnoise(q, 2.6, 8 + s) - .5; n3 = vnoise(q, 5.5, 5) - .5
        u = t * 21 + 11 * np.sin(z * .085 + 5 * n1 + s) * (.4 + .6 * smooth((-z - 110) / 60)) + 16 * n1 + 5 * n2; d += -m * (.0021 * wave(u / 7.4 * PI) * (.75 + .9 * n2) + .0009 * wave(u / 2.9 * PI + 3 * n2) + .0016 * n3)
        # the moustache: along its own sweep
        L = spl([(2, -73), (15, -79), (30, -92), (45, -110), (58, -127), (68, -136)], 6); fr = np.nonzero((y < -70) & (x > 0) & (z < -60) & (z > -152) & (x < 84))[0]; e, at = dist_poly(np.stack([x, z], 1)[fr], L); sd = np.sign((z[fr] - np.interp(x[fr], L[:, 0], L[:, 1]))); v = sd * e; mm_ = smooth((21 - e) / 5) * smooth((S.N[fr] @ V(0, -1, 0) + .35) / .3) * smooth((x[fr] - 1) / 3) * (1 - m[fr]); k = v * (1 - .35 * at) + 2.0 * np.sin(at * 6 + n1[fr] * 3) + (3 + 7 * at) * n2[fr]; d[fr] += -mm_ * (.0010 * wave(k / 7.1 * PI + 7 * n2[fr]) * np.clip(.45 + 2.6 * n2[fr], 0, 1.3) + .0005 * wave(k / 2.7 * PI + 5 * n3[fr]) * np.clip(.5 + 3 * n1[fr], 0, 1) + .0012 * n3[fr])
    mj = jaw(P) * (np.abs(d) < 1e-9); q = P / 40.; n1 = vnoise(q, 1.3, 31) - .5; n2 = vnoise(q, 3.4, 32) - .5; u = P[:, 1] - .30 * P[:, 2] * np.sign(P[:, 2] + 110) + 16 * n1 + 8 * n2; d += -mj * (.0012 * wave(u / 7.0 * PI) * np.clip(.6 + 2 * n2, 0, 1.4) + .0006 * wave(u / 2.9 * PI + 3 * n2))
    d = relax(d, S.nb, 1, .5); S.add(d); S.P = relax(S.P, S.nb, 1, .35); return S.refresh()

# ---- the dress, in a distance volume over (angle about the body, height) -------------------------------------------------------------------------
Zb = [.10, .155, .21, .30, .38, .45, .50, .54, .58, .62, .68]; BF = [.150, .163, .172, .163, .142, .115, .090, .060, .040, .034, .032]; BB = [.080, .092, .105, .118, .125, .122, .118, .108, .098, .090, .084]; CY = [.000, .000, .000, .000, .002, .008, .014, .022, .030, .036, .030]
Za = [.10, .155, .25, .35, .43, .48, .515, .54, .56, .58, .60, .64, .68]; AW = [.258, .264, .273, .281, .280, .272, .255, .230, .185, .140, .112, .090, .086]
FZ = np.linspace(.06, .72, 661)
def crv(z, x, y):
    """the measured profile, its corners rounded"""
    f = np.interp(FZ, x, y); k = np.exp(-.5 * (np.arange(-60, 61) / 16.) ** 2); k /= k.sum(); return np.interp(z, FZ, np.convolve(np.pad(f, 60, "edge"), k, "valid"))
def frontal(x, z): a = crv(z, Za, AW); return crv(z, Zb, BF) * np.maximum(0, 1 - np.minimum(1, np.abs(x) / a) ** 2.3) ** (1 / 2.3)
def ang(x, z): return np.arctan2(x, frontal(x, z))      # 0 in front, to his left positive
def poly_in(P, L):
    L = np.asarray(L, float); x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool)
    for i in range(len(L)): (x0, y0), (x1, y1) = L[i - 1], L[i]; k = (y0 > y) != (y1 > y); c ^= k & (x < (x1 - x0) * (y - y0) / (y1 - y0 if y1 != y0 else 1e-12) + x0)
    return c
U = .200      # metres per radian in the drawing of the cloth
class Cloth:
    """how far the cloth stands off the body, drawn on a sheet: across = angle * U, up = height; one cell 1.5 mm"""
    def __init__(s): s.h = .0015; s.u = np.arange(-PI * U, PI * U + s.h, s.h); s.z = np.arange(.10, .66, s.h); a, b = np.meshgrid(s.u, s.z, indexing="ij"); s.Q = np.stack([a.ravel(), b.ravel()], 1); s.f = np.zeros(len(s.Q))
    def line(s, L, n=8): L = A(L, float) / 1000; L = spl(L, n); return np.stack([ang(L[:, 0], L[:, 1]) * U, L[:, 1]], 1)
    def ridge(s, L, amp, w, taper=(.12, .12), raw=False, sharp=0.):
        L = L if raw else s.line(L); d, t = dist_poly(s.Q, L); e = (smooth(t / taper[0]) if taper[0] else 1) * (smooth((1 - t) / taper[1]) if taper[1] else 1); w = w if np.isscalar(w) else np.interp(t, np.linspace(0, 1, len(w)), w); s.f += amp * e * (np.exp(-(d / w) ** 2) if not sharp else np.clip(1 - d / w, 0, 1) ** sharp)
    def side(s, L, raw=False):
        """signed distance to the line, positive on its left"""
        L = L if raw else s.line(L); best = np.full(len(s.Q), 1e9); sg = np.ones(len(s.Q))
        for i in range(len(L) - 1):
            ab = L[i + 1] - L[i]; l = max(ab @ ab, 1e-12); t = (s.Q - L[i]) @ ab / l; t = np.clip(t, 0 if i else -1e3, 1 if i < len(L) - 2 else 1e3); r = s.Q - L[i] - t[:, None] * ab; d = np.linalg.norm(r, axis=1); m = d < best; best[m] = d[m]; sg[m] = np.sign(ab[0] * r[m, 1] - ab[1] * r[m, 0])
        return best * sg
    def at(s, u, z):
        g = s.f.reshape(len(s.u), len(s.z)); a = np.clip((u - s.u[0]) / s.h, 0, len(s.u) - 1.001); b = np.clip((z - s.z[0]) / s.h, 0, len(s.z) - 1.001); i, j = a.astype(int), b.astype(int); p, q = a - i, b - j; return g[i, j] * (1 - p) * (1 - q) + g[i + 1, j] * p * (1 - q) + g[i, j + 1] * (1 - p) * q + g[i + 1, j + 1] * p * q
def dress():
    C = Cloth(); st = lambda d, w: smooth(d / w + .5)
    Ae = [(-150, 575), (-131, 540), (-99, 486), (-62, 431), (-27, 386), (9, 341), (33, 308), (62, 273), (97, 236), (118, 211), (127, 194), (144, 172), (146, 120)]; Gl = [(140, 580), (123, 545), (108, 476), (89, 421), (69, 363), (45, 320), (28, 300)]; La = [(-112, 590), (-97, 563), (-81, 500), (-63, 451), (-34, 405), (-3, 362), (18, 330)]; Ll = [(104, 590), (96, 559), (89, 489), (71, 433), (51, 387), (33, 338), (24, 312)]
    Co = [(236, 560), (229, 502), (223, 441), (222, 388), (212, 330), (186, 281), (152, 239), (124, 209)]; Dr = [(-236, 550), (-231, 492), (-214, 434), (-203, 382), (-179, 326), (-149, 278), (-129, 244), (-93, 205), (-60, 172), (-46, 150)]
    a = C.side(Ae); g = C.side(Gl); la = C.side(La); ll = C.side(Ll); co = C.side(Co); dr = C.side(Dr); z = C.Q[:, 1]; u = C.Q[:, 0]; fr = np.abs(u) < 1.75 * U
    inA = st(-a, .0030); inL = st(g, .0060)      # inA: under his right facing, which lies uppermost; inL: his left facing
    A_, B_ = C.line(Ae), C.line(Gl); high = smooth((z - .30) / .02)
    # depth of the opening: gown 0, coat and its lapels 8 mm down, shirt 20 mm down
    opening = np.clip((1 - inA) * (1 - inL), 0, 1) * fr * (z > .295); lapel = np.maximum(st(la * -1, .003) * (1 - inA), st(ll, .003) * (1 - inL)) * opening; C.f += -.034 * opening + .0185 * lapel
    C.ridge(La, .0055, .0055); C.ridge(Ll, .0060, .0055); C.ridge([(p[0] + 9, p[1] + 4) for p in Ae[:7]], -.0100, .0055, (.02, .3)); C.ridge([(p[0] - 13, p[1] - 4) for p in La[1:]], .0026, .006); C.ridge([(p[0] + 11, p[1]) for p in Ll[1:]], .0026, .006)      # rolled edges of the lapels
    C.ridge(Gl, -.0170, .0070, (.02, .2))      # the dark slot between his left lapel and the facing of the gown
    # his left facing: a smooth broad band, its outer edge a step down into a deep fold
    band = inL * st(-co, .004) * (1 - inA) * fr; C.f += .0045 * band; C.ridge([(p[0] + 9, p[1] - 1) for p in Co], -.0230, [.008, .010, .013, .015, .013, .008], (.05, .05)); C.ridge([(p[0] - 5, p[1]) for p in Co], .0030, .005); C.ridge([(p[0] + 27, p[1] - 14) for p in Co[2:]], .0065, .013)
    # his right facing: thicker, with a rolled rim, over the other
    fa = inA * st(dr, .008) * fr; C.f += .0100 * inA * fr * np.exp(-np.clip(-a - .10, 0, 1) / .05); C.ridge([(p[0] - 6, p[1] - 3) for p in Ae[1:]], .0042, .0052, (.02, .05)); C.ridge([(p[0] - 17, p[1] - 9) for p in Ae[1:]], -.0020, .007)
    C.ridge(Dr, .0100, [.006, .007, .008, .010, .011, .009], (.03, .1)); C.ridge([(p[0] - 16, p[1] - 6) for p in Dr], -.0190, [.007, .008, .010, .012, .012, .009], (.05, .15))
    # the cloth under the breast: a long soft hollow, and the folds that run into it
    C.ridge([(-122, 270), (-83, 250), (-24, 222), (33, 200), (90, 180)], .0085, .011, (.1, .4)); C.ridge([(-96, 236), (-50, 214), (10, 192), (70, 172)], -.0170, .017, (.15, .3)); C.ridge([(-60, 196), (-20, 176), (30, 160)], .0050, .010); C.ridge([(-70, 330), (-20, 285), (40, 235)], .0022, .022); C.ridge([(-110, 380), (-60, 330), (0, 280)], -.0022, .018)
    C.ridge([(110, 420), (150, 380), (200, 350)], -.0022, .016); C.ridge([(70, 330), (110, 318), (165, 330)], .0025, .012); C.ridge([(60, 300), (100, 290), (150, 285)], -.0026, .010)
    # his right side, below the sleeve: hanging pipes of cloth
    C.ridge([(-243, 478), (-248, 390), (-245, 327), (-229, 249), (-216, 150)], .0160, [.007, .008, .009, .011]); C.ridge([(-228, 455), (-231, 370), (-223, 296), (-210, 225), (-193, 150)], -.0180, [.007, .008, .009, .009]); C.ridge([(-196, 330), (-184, 280), (-165, 228), (-138, 150)], .0120, .011); C.ridge([(-176, 270), (-150, 215), (-118, 150)], -.0130, .010, (.3, .05)); C.ridge([(-262, 330), (-256, 250), (-243, 150)], -.0140, .010); C.ridge([(-272, 320), (-270, 240), (-258, 150)], .0060, .010)
    # his left side: the plain fall of the gown, two quiet folds
    C.ridge([(262, 330), (256, 260), (232, 190), (205, 150)], -.0075, .012, (.2, .1)); C.ridge([(240, 300), (222, 240), (190, 185), (175, 150)], .0060, .014); C.ridge([(277, 330), (276, 240), (268, 150)], .0050, .010)
    # back: a yoke across the shoulders and the pleats of the gown hanging from it
    bk = st(np.abs(u) - 1.95 * U, .10); yo = st(z - (.470 + .012 * np.cos(u / U * 2)), .0035); C.f += bk * (.0070 * yo + (1 - yo) * smooth((.475 - z) / .05) * (.0135 * (2 * np.abs(.5 + .5 * np.sin(u / U * 9 + 1.2 * np.sin(z * 14) + .8 * np.sin(u * 23))) ** .75 - 1)))
    # small broken folds, pressed in by the thumb and left: short, crooked, never two alike; longer ones hang at the sides and behind
    rs = np.random.RandomState(29); body = np.clip(1 - opening, 0, 1); keep = C.f.copy(); C.f = np.zeros(len(u))
    for k in range(120):
        a_, b_ = rs.uniform(-PI, PI) * U, rs.uniform(.15, .50); front = abs(a_) < 1.1 * U; t_ = (rs.normal(-.75, .30) if a_ < .3 * U else rs.normal(.85, .35)) if front else rs.normal(-1.5, .16); l_ = rs.uniform(.018, .055) if front else rs.uniform(.05, .13); d_ = V(math.cos(t_), math.sin(t_)) * l_; e_ = V(-d_[1], d_[0]) * rs.normal(0, .18); c_ = V(a_, b_); C.ridge(spl(A([c_ - d_, c_ - d_ * .3 + e_, c_ + d_ * .35 - e_ * .6, c_ + d_]), 5), rs.choice([-1, -1, 1]) * rs.uniform(.0016, .0040 if front else .0070), rs.uniform(.0035, .0080), (.35, .45), raw=True)
    C.f = keep + C.f * body
    # tie, knot, wing collar
    # tooth of the cloth: broad strokes across, as the thumb and the wooden tool leave them
    q = np.column_stack([C.Q, np.zeros(len(u))]); C.f += .0034 * (fbm(q, (22, 34, 1), 3, 3) - .5) * 2 + .0022 * (fbm(q @ rot((0, 0, 1), 38).T, (120, 26, 1), 2, 8) - .5) * 2 * np.clip(fbm(q, (13, 13, 1), 2, 9) * 3 - .7, .2, 1.4) + .0016 * (fbm(q @ rot((0, 0, 1), -50).T, (170, 40, 1), 2, 15) - .5) * 2
    n = C.h; g = C.f.reshape(len(C.u), len(C.z)); g = bs.gsmooth(g[:, :, None].astype(np.float32), 1.15)[:, :, 0]; C.f = g.ravel().astype(float); return C
def torso(h):
    G = Grid((-.36, -.215, .10), (.34, .175, .665), h); x, y, z = (G.lo[i] + h * np.arange(G.n[i]) for i in range(3)); Z = z[None, None, :]; X = x[:, None, None]; cy = crv(z, Zb, CY)[None, None]; Y = y[None, :, None] - cy; a = crv(z, Za, AW)[None, None]; bf = crv(z, Zb, BF)[None, None] + cy; bb = crv(z, Zb, BB)[None, None]
    e = 2.3; r = ((np.abs(X) / a) ** e + (np.abs(Y) / np.where(Y < 0, bf, bb)) ** e + 1e-9) ** (1 / e); F = (r - 1).astype(np.float32); g = np.sqrt(sum(np.gradient(F, h, axis=i) ** 2 for i in range(3))); d = F / np.maximum(g, 2.); del F, r
    C = dress(); k = np.argwhere(np.abs(d) < .05); p = G.lo + h * k; dd = d[tuple(k.T)]; fr_ = -p[:, 1]; th = np.arctan2(p[:, 0], fr_); d[tuple(k.T)] = dd - C.at(th * U, p[:, 2]); G.f = d.astype(np.float32); del d, g
    rs = np.random.RandomState(3)
    # sleeve heads: gathered into the seam at the shoulder; a few unequal pipes that swell, fall and are cut off below. His right one hangs out further
    for s, lo, ou, kn in ((1, .345, .0, (-58, -30, -8, 12, 38, 60)), (-1, .322, .014, (-60, -38, -12, 8, 34, 58))):
        c = V(s * .250, .036, .428 if s < 0 else .402); r = V(.052 + ou, .084, .112 if s < 0 else .138); G.ell(c, r, k=.022); at = lambda al, be, o=0.: c + V(s * math.cos(be) * math.cos(al), math.cos(be) * math.sin(al), math.sin(be)) * (r + o)
        for q, al in enumerate(kn):      # the gathers: deep slits that open downwards, a knuckle of cloth between each two
            w = rs.uniform(-1, 1, 4); al = math.radians(al); b0 = 1.12 + .06 * w[0]; b1 = (.25, -.55, -.05, -.60, .10, -.4)[q]; B_ = np.linspace(b0, b1, 5); G.tube([at(al * (.80 + .35 * math.cos(b_)) + .05 * w[1] * i, b_, .0005) for i, b_ in enumerate(B_)], [.0055, .0100, .0085 + .003 * w[2], .0050, .0010], k=.009, sp=5, cut=True)
        w_, P = G.win(tuple(c - r - .02), tuple(c + r + .02), 0); P = [np.broadcast_to(p_, G.f[w_].shape) for p_ in P]; q_ = np.stack([p_.ravel() for p_ in P], 1); al = np.arctan2(q_[:, 1] - c[1], s * (q_[:, 0] - c[0])); hz = q_[:, 2] - c[2]; n1 = fbm(q_, 9, 2, 5 + s) - .5; n2 = fbm(q_, 34, 3, 9 + s) - .5      # ragged folds between them: edges sharp, hollows wide, broken across by the thumb
        pl = np.abs(np.sin(al * 2.9 + hz * 6 * s + 7 * n1)) ** .8; G.f[w_] += ((.0120 * (.62 - pl) * np.clip(1.1 + 2.5 * n1, .3, 1.5) - .0050 * n2) * smooth((s * q_[:, 0] - .226) / .03) * smooth((q_[:, 2] - c[2] + .8 * r[2]) / .06)).reshape(G.f[w_].shape).astype(np.float32)
        s < 0 and G.tube([at(-1.2, -.72, -.004), at(-.6, -.80, .000), at(0, -.82, .001), at(.6, -.80, .000), at(1.2, -.72, -.004)], .0062, k=.012, sp=4);
        G.tube([V(s * .214, -.045, .470), V(s * .222, -.030, .505), V(s * .226, .010, .530), V(s * .228, .060, .545)], [.0025, .0040, .0045, .0030], k=.006, sp=4, cut=True)      # the seam
    # the neck of the gown stands open round the throat, higher behind
    w, P = G.win((-.13, -.14, .44), (.12, .14, .665), 0); nx, ny = P[0] + .010, P[1] - .020; rim = .575 + .52 * np.maximum(P[1] - .02, -.06); q = np.maximum(np.sqrt((nx / .088) ** 2 + (ny / .092) ** 2) * .09 - .09, (rim - .058) - P[2]); G.f[w] = -smin(-G.f[w], q.astype(np.float32), .008); top = rim + .012 + .6 * np.maximum(0, np.sqrt(nx ** 2 + ny ** 2) - .100); G.f[w] = -smin(-G.f[w], (top - P[2]).astype(np.float32), .008)
    # shirt collar: a standing band with its two points turned down, drawn on a cylinder round the throat
    R_ = .0835; c0 = V(-.010, .014); x_, y_ = P[0] - c0[0], P[1] - c0[1]; rr = np.sqrt(x_ ** 2 + y_ ** 2); an = np.arctan2(x_, -y_); hh = P[2] - .10 * (P[1] - c0[1]); u_ = an * R_; uu, zz = np.broadcast_arrays(u_, hh); pts = np.stack([uu.ravel(), zz.ravel()], 1); near = (np.abs(rr - R_) < .03); near = np.broadcast_to(near, uu.shape).ravel(); wing = np.full(len(pts), .02)
    for s in (1, -1):
        T = A([(s * .006, .562), (s * .012, .528), (s * .048, .474), (s * .074, .530), (s * .078, .566)]); T = T if s > 0 else T[::-1]; d_, _ = dist_poly(pts[near], np.vstack([T, T[:1]])); inside = poly_in(pts[near], T); wing[near] = np.minimum(wing[near], np.where(inside, -d_, d_))
    wing = wing.reshape(uu.shape); band = np.maximum(hh - .562, np.where(wing < .004, .455, .520) - hh); off = .0050 * smooth(.5 - wing / .0025) + .0012 * smooth(.5 - (wing + .0045) / .002) * -1; col = np.maximum(np.maximum(rr - (R_ + off), (R_ - .006) - rr), band); G.f[w] = np.minimum(G.f[w], np.broadcast_to(col, G.f[w].shape)).astype(np.float32)
    # cravat: a firm knot, the long blade widening and slipping under the gown
    lv = lambda z, o: float(frontal(0., z)) * -1 - o
    G.tube([V(-.008, -.0835, .524), V(-.007, -.0885, .511), V(-.005, -.0905, .496), V(-.004, -.0890, .484)], [.0058, .0068, .0060, .0046], k=.004, sp=4, flat=((1, 0, 0), 3.3), seg_k=.004); G.tube([V(-.016, -.095, .520), V(-.010, -.097, .502), V(-.006, -.096, .486)], [.0010, .0020, .0012], k=.005, sp=3, cut=True); T = [V(-.004, -.092, .492), V(.000, lv(.455, -.016), .455), V(.005, lv(.405, -.013), .405), V(.013, lv(.355, -.014), .355), V(.022, lv(.305, -.016), .305)]; G.tube(T, [.0062, .0080, .0098, .0100, .0092], k=.003, sp=6, flat=((1, 0, 0), 2.9), seg_k=.006)
    for x0, x1, z1, r in ((-.004, .003, .435, .0024), (.012, .020, .450, .0014)): G.tube([V(x0, -.106, .497), V((x0 + x1) / 2, lv(.462, -.0055), .462), V(x1, lv(z1, -.003), z1)], [.0018, r, .0010], k=.005, cut=True, sp=4)
    # the cut under the breast: a wavy hem, rounded below, hollow behind it
    w, P = G.win(G.lo, G.lo + h * (G.n - 1), 0); hq = np.stack([p_.ravel() for p_ in np.broadcast_arrays(P[0][:, :, :1], P[1][:, :, :1], np.zeros((1, 1, 1)))], 1); hem = (.155 + .0035 * np.sin(hq[:, 0] * 31 + 1) + .012 * (fbm(hq, 26, 3, 6) - .5) + .013 * np.clip(fbm(hq, 60, 2, 12) - .60, 0, .3)).reshape(len(x), len(y), 1);      # torn rather than cut
    G.f = -smin(-G.f, -(hem - P[2]).astype(np.float32) * 1.0, .007)
    G.tube([V(0, 0, .06), V(0, 0, .175)], [.10, .085], k=.01, cut=True); G.ell((0, .0, .147), (.21, .095, .022), k=.01, cut=True)
    P, Q = G.shell(); return P, Q

# ---- foot: bronze, turned -------------------------------------------------------------------------------------------------------------------------
FOOT = [(0, 0), (.170, 0), (.1755, .003), (.1795, .012), (.1800, .022), (.1770, .033), (.1690, .0405), (.1600, .0435), (.1560, .0450), (.1555, .0485), (.1520, .0505), (.1430, .0550), (.1320, .0625), (.1235, .0730), (.1185, .0850), (.1170, .0960), (.1185, .1060), (.1225, .1130), (.1300, .1185), (.1360, .1205), (.1365, .1245), (.1400, .1255), (.1470, .1295), (.1500, .1360), (.1480, .1425), (.1420, .1460), (.1360, .1475), (.1360, .1640), (0, .1650)]
def foot(seg, coarse=False):
    p = [FOOT[i] for i in (1, 3, 4, 6, 8, 12, 15, 18, 20, 23, 25, 27)] if coarse else FOOT[1:-1]; b = Build().mat(mat("BRONZE", (251, 251, 251))); b.lathe(p, seg); return b.obj("foot", 40)

# ---- the metal -----------------------------------------------------------------------------------------------------------------------------------
HOLES = []
def relief_of(P, F):
    """how deep every point lies below its surroundings, near (5 mm) and wide (2 cm): kept for the colouring of the thinned meshes"""
    from mathutils.kdtree import KDTree
    nb = neighbours(F, len(P)); N = normals(P, F); q = relax(P, nb, 10, .6); a = ((q - P) * N).sum(1); q = relax(q, nb, 90, .6); b = ((q - P) * N).sum(1); return P, a, b
def lookup(P):
    from mathutils.kdtree import KDTree
    if not isinstance(HOLES[0], KDTree):
        Q = np.concatenate([h[0] for h in HOLES]); a = np.concatenate([h[1] for h in HOLES]); b = np.concatenate([h[2] for h in HOLES]); t = KDTree(len(Q)); [t.insert(p, i) for i, p in enumerate(Q.tolist())]; t.balance(); HOLES[:] = [t, a, b]
    t, a, b = HOLES; u, inv = np.unique(np.round(P * 1e5).astype(np.int64), axis=0, return_inverse=True); i = A([t.find(tuple(p / 1e5))[1] for p in u])[inv.reshape(-1)]; return a[i], b[i]
def verdigris(P, N, A_):
    """as in the film: brown-black where the cast is sheltered, slate on the face, bright green wherever rain falls or runs: crown, shoulders, his left breast, the edges of the cloth; the foot green all over"""
    P = P.astype(float); up = N[:, 2]; h1, h2 = lookup(P); h1 = np.clip(h1 / .0011, -1, 1); h2 = np.clip(h2 / .0045, -1, 1); n = fbm(P, 9, 4, 1); f = fbm(P, 38, 3, 4); g = fbm(P, 120, 2, 7); v = fbm(P, (46, 46, 6), 3, 5); z = P[:, 2]; ft = z < .148
    c = mix(rgb(44, 52, 51), rgb(76, 88, 90), (n - .30) * 2.2); c = mix(c, rgb(96, 108, 112), np.clip((f - .52) * 3, 0, .7))
    west = np.clip(N @ unit((.80, -.55, .25)), 0, 1); wet = up * .85 + .55 * west + (n - .5) * .9 + (f - .5) * .9 + (g - .5) * .7 + (v - .5) * 1.5 * (1 - np.abs(up)) - .36 - .30 * h2 + .20 * np.clip(-h1, 0, 1); wet -= np.where((z > .545), .34 - .42 * np.clip((z - .86) / .06, 0, 1), 0)      # the head keeps its darker skin, but for the crown
    wet = np.where(ft, .72 + (n - .5) * 1.7 + (f - .5) * 1.2 - 1.3 * np.clip((z - .105) / .02, 0, 1) * (n < .56) * .6, wet); k = np.clip(wet * 1.5, 0, 1); c = mix(c, rgb(84, 134, 116), k * .92); c = mix(c, rgb(122, 176, 154), np.clip(k * 1.6 - .85, 0, .75) * np.clip(.4 + (g - .4) * 3, 0, 1))
    c = c * (1 - .34 * smooth((z - .53) / .02) * smooth((.735 - z) / .05) * smooth((.02 - P[:, 1]) / .04))[:, None]      # beard, mouth and chin stay dark, under the brow of the roof and full of soot
    op = A([(-131, 555), (-99, 486), (-62, 431), (-27, 386), (9, 341), (36, 306), (45, 320), (69, 363), (89, 421), (108, 476), (118, 555)]) / 1000; q = P[:, [0, 2]]; d_, _ = dist_poly(q, np.vstack([op, op[:1]])); d_ = np.where(poly_in(q, op), d_, -d_)      # coat, tie and shirt lie deep between the facings: hardly any green gets there
    c = c * (.70 - .36 * smooth((d_ + .002) / .010) * smooth((-.03 - P[:, 1]) / .02) * ~ft + .10 * ft)[:, None]
    c = mix(c, rgb(150, 164, 156), np.clip(-h1 * .9 - .35, 0, .28) * np.clip(A_ * 1.5 - .5, 0, 1)); c = mix(c, rgb(26, 30, 29), np.clip(h1 * .85 + h2 * .70, 0, .92)); c = mix(c, rgb(38, 34, 28), np.clip(-up * .9 - .20, 0, .8) * np.where(ft, .55, 1)); return mix(c, rgb(16, 18, 18), np.clip(.92 - A_ * 1.35, 0, .88))

def thin(P, F, tris, weight, name):
    """the dense skin thinned to so many triangles, more of them where weight is high, with the shading of the dense one"""
    from mathutils.bvhtree import BVHTree
    N = normals(P, F); t = BVHTree.FromPolygons(P.tolist(), F.tolist()); out = []
    for n in tris:
        o = mesh_obj(name, P, F, mat("BRONZE", (251, 251, 251)), angle=180); d = o.modifiers.new("d", "DECIMATE"); d.ratio = min(1, n / len(F)); d.use_collapse_triangulate = True; g = o.vertex_groups.new(name="w"); w = np.round(np.clip(weight(P), 0, 1) * 8) / 8
        for x in np.unique(w): g.add(np.nonzero(w == x)[0].tolist(), float(x), "REPLACE")
        d.vertex_group = "w"; d.invert_vertex_group = True; d.vertex_group_factor = WF; bpy.context.view_layer.update(); p, f = arrays(o); bpy.data.objects.remove(o); m = N if n > 9000 else normals_soft(P, F, 6 if n > 4000 else 30); q = []
        for a in p.tolist(): h = t.find_nearest(a); i = F[h[2]]; e = 1 / (np.linalg.norm(P[i] - A(h[0]), axis=1) + 1e-6); q.append((m[i] * e[:, None]).sum(0))
        out.append(mesh_obj(f"{name}_{n}", p, f, mat("BRONZE", (251, 251, 251)), normals=unit_rows(A(q))))
    return out
def unit_rows(n): return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def normals_soft(P, F, it): return unit_rows(relax(normals(P, F), neighbours(F, len(P)), it, .6))
def head(h=.0014):
    S = head_skin(h); face(S); combed(S); P, F = main_shell(*remesh([(S.P, S.F.tolist())] + hair(S), h)); S = Skin(P, F); melt(S); strands(S); return S.P @ TURN.T + HEAD, S.F
def bust(parts=None):
    reset(); bs.MARK.clear(); HOLES.clear(); (HP, HF), (DP, DF) = parts or (head(), dressed()); HOLES.append(relief_of(HP, HF)); HOLES.append(relief_of(DP, DF)); keep = (HP[HF][:, :, 2].max(1) > .505); HF = HF[keep]; v = np.unique(HF); i = np.full(len(HP), -1); i[v] = np.arange(len(v)); HP, HF = HP[v], i[HF]
    wh = lambda P: np.where((P[:, 1] < -.02) & (P[:, 2] > .53) & (P[:, 2] < .85), .875, .25); wd = lambda P: np.where(P[:, 1] < .03, .7, .15); H = thin(HP, HF, (36000, 9500, 2300), wh, "head"); D = thin(DP, DF, (20000, 5200, 1300), wd, "dress"); L = [[H[0], D[0], foot(80)], [H[1], D[1], foot(36)], [H[2], D[2], foot(16, True)]]
    HOLES.append(None); HOLES.pop(); fp = A([v_.co for v_ in L[0][2].data.vertices]); HOLES.append((fp, np.zeros(len(fp)), np.zeros(len(fp)))); bs.MARK[(251, 251, 251)] = bs.painted(verdigris); bs.ship2("amringe_bust", L, (9, 30, 1e9), ao=.35, bronze=.9)
def dressed(h=.0022): P, Q = torso(h); return P, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
if __name__ == "__main__": bust()
