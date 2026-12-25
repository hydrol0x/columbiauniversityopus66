"""Shared modelling helpers for the sculpture / ornament scripts (needs only numpy inside Blender's Python).
  Build : tiny polygon accumulator (lathe, loft grids, boxes, tubes, extrusions) -> Blender object, crisp edges by angle
  Grid  : signed-distance sculpting volume. add()/cut() smooth-blend primitives, mesh() extracts a surface-nets mesh, decimates it and
          takes the shading normals from the distance field itself, so low-poly results keep the high-resolution shading."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
from mexport import mat, export, preview, reset
A = np.array; PI = math.pi
def V(*a): return np.array(a, float)
def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)
def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def rot(axis, deg):
    a = unit(axis); t = math.radians(deg); K = A([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def frame(z, x=(1, 0, 0)):
    """rotation whose columns are X,Y,Z with Z along z and X as close to x as possible"""
    z = unit(z); x = np.asarray(x, float); x = x - z * (x @ z)
    if np.linalg.norm(x) < 1e-6: x = V(0, 1, 0) - z * z[1]
    x = unit(x); return np.stack([x, np.cross(z, x), z], 1)
def spline(P, n):
    """Catmull-Rom through the rows of P (any number of columns), n samples per segment"""
    P = np.asarray(P, float)
    if len(P) < 3: return np.stack([lerp(P[0], P[-1], t) for t in np.linspace(0, 1, n + 1)])
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1]])

def mesh_obj(name, P, F, mats, fm=None, angle=35, normals=None):
    """P Nx3, F list of index tuples or an (M,k) array; angle: crease angle; normals: per-vertex shading normals"""
    me = bpy.data.meshes.new(name); P = np.asarray(P, np.float32)
    if isinstance(F, np.ndarray):
        k = F.shape[1]; n = len(F); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.reshape(-1)); me.loops.add(n * k); me.loops.foreach_set("vertex_index", F.reshape(-1).astype(np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * k); me.polygons.foreach_set("loop_total", np.full(n, k, np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(P.tolist(), [], F)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if fm is not None: me.polygons.foreach_set("material_index", np.asarray(fm, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(angle); me.update()
    if normals is not None: me.auto_smooth_angle = PI; me.normals_split_custom_set_from_vertices(np.asarray(normals, float).tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

class Build:
    def __init__(s): s.P = []; s.F = []; s.M = []; s.mats = []; s.n = 0; s.m = 0; s.xf = None
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        s.m = s.mats.index(m); return s
    def verts(s, P):
        P = np.asarray(P, float).reshape(-1, 3)
        if s.xf is not None: P = P @ s.xf[0].T + s.xf[1]
        b = s.n; s.P.append(P); s.n += len(P); return b
    def face(s, *i): s.F.append(tuple(int(x) for x in i)); s.M.append(s.m)
    def at(s, R=None, t=(0, 0, 0)): s.xf = (np.eye(3) if R is None else np.asarray(R, float), np.asarray(t, float)); return s
    def flipped(s): return s.xf is not None and np.linalg.det(s.xf[0]) < 0
    def grid(s, P, cu=False, cv=False, flip=False):
        """P (U,V,3) quads; normal = dP/du x dP/dv; cu/cv close the loop"""
        P = np.asarray(P, float); U, W = P.shape[:2]; b = s.verts(P); flip ^= s.flipped(); Q = P.reshape(-1, 3)
        for i in range(U if cu else U - 1):
            for j in range(W if cv else W - 1):
                q = [i * W + j, ((i + 1) % U) * W + j, ((i + 1) % U) * W + (j + 1) % W, i * W + (j + 1) % W]; k = []
                for a in q:
                    if all(np.abs(Q[a] - Q[x]).max() > 1e-9 for x in k): k.append(a)
                if len(k) > 2: s.face(*[b + a for a in (k[::-1] if flip else k)])
    def ngon(s, P, flip=False):
        b = s.verts(P); n = len(P); flip ^= s.flipped(); s.face(*(range(b + n - 1, b - 1, -1) if flip else range(b, b + n)))
    def lathe(s, prof, seg, c=(0, 0, 0), a0=0., a1=2 * PI, mod=None):
        """prof [(r,z)] bottom to top (outside on the right); mod(angles, r, z) -> r"""
        full = abs(a1 - a0 - 2 * PI) < 1e-6; an = a0 + (a1 - a0) * np.arange(seg if full else seg + 1) / seg; pr = np.asarray(prof, float); r = np.repeat(pr[None, :, 0], len(an), 0); z = np.repeat(pr[None, :, 1], len(an), 0)
        if mod: r = mod(an[:, None], r, z)
        s.grid(np.stack([c[0] + r * np.cos(an)[:, None], c[1] + r * np.sin(an)[:, None], c[2] + z], 2), cu=full)
    def box(s, lo, hi, skip=""):
        """skip any of f b l r t d (front back left right top down)"""
        x0, y0, z0 = lo; x1, y1, z1 = hi; f = {"f": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "b": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], "l": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "r": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], "t": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "d": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
        for k, q in f.items():
            if k not in skip: s.ngon(q)
    def rect(s, prof, hx, hy, c=(0, 0, 0), top=True, bottom=False):
        """square-plan moulding: prof [(projection,z)] bottom to top swept round a rectangle of half sizes hx,hy"""
        R = A([[(hx + o, -hy - o, z), (hx + o, hy + o, z), (-hx - o, hy + o, z), (-hx - o, -hy - o, z)] for o, z in prof], float) + A(c, float)
        for i in range(4): s.grid(np.stack([R[:, i], R[:, (i + 1) % 4]]))
        if top: s.ngon(R[-1])
        if bottom: s.ngon(R[0], flip=True)
    def tube(s, path, rad, seg=8, caps=True, up=None, ell=1.):
        path = np.asarray(path, float); n = len(path); rad = np.broadcast_to(np.asarray(rad, float), (n,)); T = np.gradient(path, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        x = frame(T[0], up if up is not None else (1, 0, 0))[:, 0]; rows = []; an = 2 * PI * np.arange(seg) / seg
        for i in range(n): x = unit(x - T[i] * (x @ T[i])); y = np.cross(T[i], x); rows.append(path[i] + rad[i] * (np.cos(an)[:, None] * x + ell * np.sin(an)[:, None] * y))
        s.grid(np.stack(rows, 1), cu=True)
        if caps: s.ngon(rows[0], flip=True); s.ngon(rows[-1])
    def ball(s, c, r, seg=16, rings=8, z0=-1.):
        t = np.linspace(math.asin(max(-1, z0)), PI / 2, rings + 1); r = np.broadcast_to(np.asarray(r, float), (3,)); an = 2 * PI * np.arange(seg) / seg
        s.grid(np.stack([c[0] + r[0] * np.cos(an)[:, None] * np.cos(t), c[1] + r[1] * np.sin(an)[:, None] * np.cos(t), c[2] + r[2] * np.sin(t)[None].repeat(seg, 0)], 2), cu=True)
    def extrude(s, poly, y0, y1, bevel=0., back=True):
        """poly [(x,z)] counter-clockwise seen from the front (-Y); front face at y0, back at y1"""
        p = np.asarray(poly, float); n = len(p); at = lambda q, y: np.stack([q[:, 0], np.full(n, y), q[:, 1]], 1); b = at(p, y1); f = at(p, y0 + bevel); rows = [f, b]; g = f
        if bevel:
            e = np.roll(p, -1, 0) - p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); nr = np.stack([e[:, 1], -e[:, 0]], 1); m = nr + np.roll(nr, 1, 0); m /= np.maximum((m * m).sum(1, keepdims=True) / 2, .3); g = at(p - m * bevel, y0); rows = [g, f, b]
        s.grid(np.stack(rows, 1), cu=True); s.ngon(g)
        if back: s.ngon(b, flip=True)
    def text(s, txt, size, c, depth, spacing=1.05, dims=None, light=False, res=3, off=0.):
        """raised capitals facing -Y, centred at c = (x, y of the wall, z)"""
        cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.size = size; cu.extrude = depth / 2; cu.space_character = spacing; cu.resolution_u = res; cu.offset = off; f = FONT(light)
        if f: cu.font = f
        o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = A([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); P -= (lo + hi) / 2
        if dims: P[:, 0] *= dims[0] / (hi - lo)[0]; P[:, 1] *= dims[1] / (hi - lo)[1]
        b = s.verts(np.stack([P[:, 0] + c[0], c[1] - depth / 2 - P[:, 2], P[:, 1] + c[2]], 1))
        for p in me.polygons: s.face(*[b + i for i in p.vertices])
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    def obj(s, name="m", angle=35): return mesh_obj(name, np.concatenate(s.P), s.F, s.mats, s.M, angle)
def FONT(light=False):
    k = "ornlight" if light else "ornbold"
    if k in bpy.data.fonts: return bpy.data.fonts[k]
    for p in (("/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf" % ("Regular" if light else "Bold")), "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"):
        if os.path.exists(p): f = bpy.data.fonts.load(p); f.name = k; return f

WF = float(os.environ.get('SCULPT_WF', .0006))                     # weight of Grid.mesh(weight=) against curvature: the term is added to the collapse cost, so it must stay small
# ---- signed-distance sculpting ------------------------------------------------------------------------------------------------
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def loc(P, c, R):
    x, y, z = (P[i] - c[i] for i in range(3)); return (x, y, z) if R is None else tuple(x * R[0, i] + y * R[1, i] + z * R[2, i] for i in range(3))
def d_ell(P, c, r, R=None):
    x, y, z = loc(P, c, R); a = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); b = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2); return a * (a - 1) / np.maximum(b, 1e-9)
def d_box(P, c, h, rad=0., R=None):
    x, y, z = loc(P, c, R); x, y, z = np.abs(x) - h[0] + rad, np.abs(y) - h[1] + rad, np.abs(z) - h[2] + rad
    return np.sqrt(np.maximum(x, 0) ** 2 + np.maximum(y, 0) ** 2 + np.maximum(z, 0) ** 2) + np.minimum(np.maximum(np.maximum(x, y), z), 0) - rad
def d_seg(P, a, b, r0, r1, flat=None):
    """tapered capsule; flat=(dir, s): cross-section stretched by s along the unit vector dir"""
    ab = b - a; L = max(float(ab @ ab), 1e-12); q = [P[i] - a[i] for i in range(3)]; t = np.clip((q[0] * ab[0] + q[1] * ab[1] + q[2] * ab[2]) / L, 0, 1); q = [q[i] - ab[i] * t for i in range(3)]
    if flat is not None: d, s = flat; m = (q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) * (1 - 1 / s); q = [q[i] - d[i] * m for i in range(3)]
    return np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - (r0 + (r1 - r0) * t)

class Grid:
    def __init__(s, lo, hi, h): s.lo = A(lo, float); s.h = float(h); s.n = np.ceil((A(hi, float) - s.lo) / h).astype(int) + 1; s.f = np.full(s.n, 10., np.float32); s.M = None
    def local(s, R, t, k=1.):
        """following primitives are given in a local frame: world = R*(k*p)+t"""
        s.M = (np.asarray(R, float), np.asarray(t, float), float(k)); return s
    def world(s): s.M = None; return s
    def win(s, lo, hi, pad):
        i0 = np.clip(np.floor((A(lo) - pad - s.lo) / s.h).astype(int), 0, s.n); i1 = np.clip(np.ceil((A(hi) + pad - s.lo) / s.h).astype(int) + 1, 0, s.n)
        if (i1 <= i0).any(): return None, None
        ax = [(s.lo[i] + s.h * np.arange(i0[i], i1[i])).astype(np.float32) for i in range(3)]; return tuple(slice(a, b) for a, b in zip(i0, i1)), (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :])
    def apply(s, lo, hi, k, fn, cut=False, pad=None):
        """fn(P) -> distance in WORLD units, evaluated on the window lo..hi"""
        w, P = s.win(lo, hi, (k + 3 * s.h) if pad is None else pad)
        if w is None: return
        d = fn(P); f = s.f[w]; s.f[w] = -smin(-f, d, k) if cut else smin(f, d, k)
    def tr(s, p): p = np.asarray(p, float); return p if s.M is None else (p @ s.M[0].T) * s.M[2] + s.M[1]
    def sc(s): return 1. if s.M is None else s.M[2]
    def ro(s, R): return R if s.M is None else (s.M[0] if R is None else s.M[0] @ R)
    def inv(s, P): x, y, z = loc(P, s.M[1], s.M[0]); return x / s.M[2], y / s.M[2], z / s.M[2]
    def ell(s, c, r, k=.02, R=None, cut=False): c = s.tr(c); q = s.sc(); r = A(np.broadcast_to(r, (3,)), float) * q; R = s.ro(R); e = r if R is None else np.sqrt((R ** 2) @ (r ** 2)); s.apply(c - e, c + e, k * q, lambda P: d_ell(P, c, r, R), cut)
    def box(s, c, h, rad=0., k=.02, R=None, cut=False): c = s.tr(c); q = s.sc(); h = A(h, float) * q; R = s.ro(R); e = h if R is None else np.abs(R) @ h; s.apply(c - e, c + e, k * q, lambda P: d_box(P, c, h, rad * q, R), cut)
    def tube(s, pts, rad, k=.02, cut=False, flat=None, sp=0, seg_k=0.):
        """chain of tapered capsules through pts; sp>0 resamples with a spline; the whole chain is blended into the volume once"""
        q = s.sc(); p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(rad, float), (len(p),))
        if sp: c = spline(np.column_stack([p, r]), sp); p, r = c[:, :3], np.maximum(c[:, 3], 1e-4)
        p = s.tr(p); r = r * q; fl = None if flat is None else (unit(flat[0]) if s.M is None else s.M[0] @ unit(flat[0]), flat[1]); g = fl[1] if fl else 1; kk = k * q; w, P = s.win(p.min(0) - r.max() * g, p.max(0) + r.max() * g, kk + 3 * s.h)
        if w is None: return
        D = np.full([x.stop - x.start for x in w], 10., np.float32)
        for i in range(len(p) - 1):
            m = max(r[i], r[i + 1]) * g; w2, P2 = s.win(np.minimum(p[i], p[i + 1]) - m, np.maximum(p[i], p[i + 1]) + m, kk + 3 * s.h)
            if w2 is None: continue
            l = tuple(slice(w2[j].start - w[j].start, w2[j].stop - w[j].start) for j in range(3)); D[l] = smin(D[l], d_seg(P2, p[i], p[i + 1], r[i], r[i + 1], fl).astype(np.float32), seg_k * q)
        f = s.f[w]; s.f[w] = -smin(-f, D, kk) if cut else smin(f, D, kk)
    def sample(s, p):
        g = np.clip((np.asarray(p, float) - s.lo) / s.h, 0, s.n - 1.001); i = g.astype(int); t = g - i; out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): out = out + s.f[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
        return out
    def normal(s, p, e=None):
        p = np.asarray(p, float); e = e or s.h; g = np.stack([s.sample(p + e * d) - s.sample(p - e * d) for d in np.eye(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    def hit(s, o, d, tmax=5.):
        """first surface point along the rays o+t*d (rows of o); returns points, hit mask"""
        o = np.atleast_2d(np.asarray(o, float)); d = unit(d); out = o.copy(); done = np.zeros(len(o), bool)
        for t in np.arange(0, tmax, s.h * .5):
            q = o + d * t; h = (s.sample(q) < 0) & ~done & np.all((q >= s.lo) & (q <= s.lo + s.h * (s.n - 1)), 1); out[h] = q[h]; done |= h
            if done.all(): break
        return out, done
    def rough(s, amp, freq, seed=0, lo=None, hi=None):
        """hand-modelled surface: smooth lumps of three sizes added to the distance field"""
        rs = np.random.RandomState(seed); w, P = s.win(s.lo if lo is None else lo, s.lo + s.h * s.n if hi is None else hi, 0); d = 0
        for i in range(3):
            F = freq * 2.1 ** i; R = np.linalg.qr(rs.randn(3, 3))[0] * F; ph = rs.uniform(0, 6, 3); q = [P[0] * R[j, 0] + P[1] * R[j, 1] + P[2] * R[j, 2] + ph[j] for j in range(3)]; d = d + np.sin(q[0]) * np.sin(q[1]) * np.sin(q[2]) / 1.7 ** i
        s.f[w] += (amp * d).astype(np.float32)
    def blur(s, n=1):
        for _ in range(n):
            for ax in range(3): a, b, c = ([slice(None)] * 3 for _ in range(3)); a[ax] = slice(0, -2); b[ax] = slice(1, -1); c[ax] = slice(2, None); f = s.f; g = f.copy(); m = f[tuple(b)]; g[tuple(b)] = np.where(np.abs(m) < 8 * s.h, .25 * f[tuple(a)] + .5 * m + .25 * f[tuple(c)], m); s.f = g
    def nets(s, st=1):
        """surface nets on every st-th sample; returns vertices, quads"""
        f = s.f[::st, ::st, ::st].copy(); h = s.h * st
        for ax in range(3):
            for e in (0, -1): q = [slice(None)] * 3; q[ax] = e; f[tuple(q)] = np.maximum(f[tuple(q)], h * .5)
        I = f < 0; n = I.shape; c = np.zeros((n[0] - 1, n[1] - 1, n[2] - 1), np.uint8); cor = A([(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)])
        for a, b, d in cor: c += I[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d]
        cell = np.argwhere((c > 0) & (c < 8)); idx = np.full(c.shape, -1, np.int32); idx[tuple(cell.T)] = np.arange(len(cell)); val = np.stack([f[tuple((cell + o).T)] for o in cor], 1); S = np.zeros((len(cell), 3)); W = np.zeros(len(cell))
        for i in range(8):
            for ax in range(3):
                if cor[i][ax] == 0: a, b = val[:, i], val[:, i + (4, 2, 1)[ax]]; x = (a < 0) != (b < 0); p = np.repeat(cor[i][None].astype(float), len(cell), 0); p[:, ax] = np.where(x, a / np.where(x, a - b, 1), 0); S += p * x[:, None]; W += x
        P = s.lo + h * (cell + S / W[:, None]); Q = []
        for ax in range(3):
            du, dv = np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]; a = [slice(1, -1)] * 3; b = a[:]; a[ax] = slice(0, -1); b[ax] = slice(1, None); off = np.ones(3, int); off[ax] = 0; e = np.argwhere(I[tuple(a)] != I[tuple(b)]) + off; ins = I[tuple(e.T)]; q = np.stack([idx[tuple((e - du - dv).T)], idx[tuple((e - dv).T)], idx[tuple(e.T)], idx[tuple((e - du).T)]], 1); q[~ins] = q[~ins][:, ::-1]; Q.append(q)
        return P, np.concatenate(Q)
    def shell(s, st=1):
        """surface nets without loose crumbs and without the walls of cavities inside, which would eat the triangles of the decimation"""
        P, Q = s.nets(st); l = np.arange(len(P)); e = np.concatenate([Q[:, :2], Q[:, 1:3], Q[:, 2:4], Q[:, [3, 0]]])
        while True:
            m = np.minimum(l[e[:, 0]], l[e[:, 1]]); n = l.copy(); np.minimum.at(n, l[e[:, 0]], m); np.minimum.at(n, l[e[:, 1]], m); n = n[n]; n = n[n]
            if (n == l).all(): break
            l = n
        q = l[Q[:, 0]]; u, c = np.unique(q, return_counts=True); keep = u[c > max(60 // st ** 2, .02 * c.max())]; a = np.isin(q, keep)
        if st == 1 and len(u) > len(keep): print("INFO", len(u) - len(keep), "loose or hidden shells dropped,", int((~a).sum()) * 2, "of", len(Q) * 2, "triangles")
        Q = Q[a]; v = np.unique(Q); i = np.full(len(P), -1); i[v] = np.arange(len(v)); return P[v], i[Q]
    def mesh(s, name, m, tris, weight=None, part=None):
        """object (or list of objects when tris is a list) decimated to the triangle counts given; weight(P) 0..1 keeps more triangles where high; part(P) in metres: only the faces where it is above 0 (two parts that overlap by a hand share a rough and a smooth half between them, each with its own count)"""
        out = []; full = None
        for t in (tris if isinstance(tris, (list, tuple)) else [tris]):
            st = 1 if full is None else int(np.clip(math.sqrt(full / (t * 9)), 1, 5)); P, Q = s.shell(st); Q = Q if part is None else Q[part(P[Q].mean(1)) > 0]; v = np.unique(Q); i = np.full(len(P), -1); i[v] = np.arange(len(v)); P, Q = P[v], i[Q]; full = full or len(Q) * 2; n = len(Q) * 2; a = P[Q[:, 2]] - P[Q[:, 0]]; b = P[Q[:, 3]] - P[Q[:, 1]]; area = float(np.linalg.norm(np.cross(a, b), axis=1).sum() / 2); o = mesh_obj(name, P, Q, m, angle=180); o.modifiers.new("t", "TRIANGULATE")
            if t < n:
                d = o.modifiers.new("d", "DECIMATE"); d.ratio = t / n; d.use_collapse_triangulate = True
                if weight is not None:
                    g = o.vertex_groups.new(name="w"); w = np.round(np.clip(weight(P), 0, 1) * 8) / 8
                    for v in np.unique(w): g.add(np.nonzero(w == v)[0].tolist(), float(v), "REPLACE")
                    d.vertex_group = "w"; d.invert_vertex_group = True; d.vertex_group_factor = WF
            bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3); q = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", q); bpy.data.meshes.remove(me); bpy.data.objects.remove(o); out.append(mesh_obj(f"{name}_{len(out)}", p, q.reshape(-1, 3), m, normals=s.normal(p, max(s.h, .2 * math.sqrt(2 * area / t)))))
        return out if isinstance(tris, (list, tuple)) else out[0]

    def coarse(s, name, m, steps, part=None):
        """objects meshed on wider grids of the given steps (metres) instead of being decimated: hair with many folds, which the decimation tears into stars. The points are drawn back to
        the fine surface and take its normals; part(P) as in mesh()"""
        out = []
        for st in steps:
            k = st / s.h; n = np.maximum((s.n - 1) // k, 2).astype(int); g = Grid(s.lo, s.lo + st * n - 1e-6, st); f = np.clip(s.f, -3 * st, 3 * st); sig = .30 * k
            if sig > .45:
                r_ = int(math.ceil(2.5 * sig)); w = np.exp(-.5 * (np.arange(-r_, r_ + 1) / sig) ** 2); w = (w / w.sum()).astype(np.float32)
                for ax in range(3): b = np.moveaxis(np.pad(f, [(r_, r_) if a == ax else (0, 0) for a in range(3)], "edge"), ax, 0); f = np.moveaxis(sum(w[j] * b[j:len(b) - 2 * r_ + j] for j in range(2 * r_ + 1)), 0, ax)
            t = Grid.__new__(Grid); t.__dict__.update(s.__dict__); t.f = f; ax_ = [s.lo[a] + st * np.arange(g.n[a]) for a in range(3)]
            for i in range(g.n[0]): Y, Z = np.meshgrid(ax_[1], ax_[2], indexing="ij"); g.f[i] = t.sample(np.stack([np.full(Y.size, ax_[0][i]), Y.ravel(), Z.ravel()], 1)).reshape(Y.shape)
            P, Q = g.shell()
            if part is not None: Q = Q[part(P[Q].mean(1)) > 0]; v = np.unique(Q); i = np.full(len(P), -1); i[v] = np.arange(len(v)); P, Q = P[v], i[Q]
            for _ in range(3): e = np.clip(s.sample(P), -.25 * st, .25 * st); P = P - s.normal(P, 1.5 * s.h) * (e * .7)[:, None]
            a, b = P[Q[:, 0]] - P[Q[:, 2]], P[Q[:, 1]] - P[Q[:, 3]]; d = np.linalg.norm(a, axis=1) < np.linalg.norm(b, axis=1); T = np.concatenate([np.where(d[:, None], Q[:, [0, 1, 2]], Q[:, [0, 1, 3]]), np.where(d[:, None], Q[:, [0, 2, 3]], Q[:, [1, 2, 3]])]); print("INFO", name, "step", st, len(T), "triangles"); out.append(mesh_obj(f"{name}_{len(out)}", P, T, m, normals=s.normal(P, max(1.2 * s.h, .45 * st))))
        return out

INDEX = os.path.join(mx.OUT, "sculpture_index.txt")
def ship(name, lods, dist=(25, 70, 400), **kw):
    """export explicit LOD object lists and list the model in the index"""
    lods = [l if isinstance(l, (list, tuple)) else [l] for l in lods]; c = export(name, lods[0], lods=lods, dist=dist, **kw); names = open(INDEX).read().split() if os.path.exists(INDEX) else []
    if name not in names: open(INDEX, "a").write(name + "\n")
    return c
def args():
    """model names after OUTDIR on the command line; --shot DIR also renders previews there"""
    a = sys.argv[sys.argv.index("--") + 2:] if "--" in sys.argv else []; shot = None
    if "--shot" in a: i = a.index("--shot"); shot = a[i + 1]; a = a[:i] + a[i + 2:]
    return a, shot
