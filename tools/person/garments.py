"""Sews the clothes: each begins as a loose shell round the spread body, is cut at neck, hem and cuffs, and hangs by itself (Blender's cloth) while the arms come down. The folds are those of the cloth.
usage: blender -b -P garments.py -- base.npz OUTDIR name...      names: tee jeans hoodie puffer, wider ones for the crowd: boxy crew straight wide; needs base.npz of base.py"""
import bpy, bmesh, sys, os, time, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose; from skeleton import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); OUT = A[1]; G = list(d['groups']); W = d['W']; H0 = d['H0'] + d['off']
F = [[int(q[0]) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body']; used = np.unique(np.concatenate(F)); re = np.full(len(d['v']), -1); re[used] = np.arange(len(used)); F = [[int(re[i]) for i in f] for f in F]; W = W[used]
def at(t):
    """the body (or anything bound to the spread pose) on its way from the spread pose, 0, to the easy one, 1"""
    R = []
    for M in d['G']: q = Matrix(M.tolist()).to_quaternion(); R.append(np.array(Quaternion().slerp(q, t).to_matrix()))
    R = np.array(R); return R, pose.fk(d['H0'], R)
def go(v, w, t): R, P = at(t); return pose.skin(d['H0'], P, R, w, v - d['off']) + d['off']
B0 = d['v'][used] + d['off']; w_ = lambda *n: sum(W[:, ID[b]] for b in n); both = lambda *n: [b + s for b in n for s in ('_l', '_r')]
arm = w_(*both('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand', 'thumb_01', 'thumb_02', 'index_01', 'index_02', 'finger_01', 'finger_02')); torso = arm < .25
sc = bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def new(name, v, f): m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(v).tolist(), [], [list(map(int, q)) for q in f]); m.update(); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def pts(m): a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def applied(o): bpy.context.view_layer.update(); g = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(g)); o.modifiers.clear(); o.data = m; return o
def hull(p):
    b = bmesh.new(); [b.verts.new(q) for q in p]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[x for x in r['geom_interior'] if isinstance(x, bmesh.types.BMVert)], context='VERTS'); m = bpy.data.meshes.new('h'); b.to_mesh(m); b.free(); return pts(m), [list(q.vertices) for q in m.polygons]
def shell(parts, voxel, ease, soft, name):
    """one closed skin round all the parts, so much larger, then smoothed"""
    v, f = [], []; n = 0
    for p, q in parts: v.append(p); f += [[i + n for i in e] for e in q]; n += len(p)
    o = new(name, np.concatenate(v), f); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(b, faces=[x for x in b.faces if len(x.verts) > 4]); b.to_mesh(o.data); b.free()
    def mod(t, **k): m = o.modifiers.new(t, t); [setattr(m, a, x) for a, x in k.items()]
    mod('REMESH', mode='VOXEL', voxel_size=voxel * 1.3); mod('SMOOTH', factor=.5, iterations=6); mod('DISPLACE', strength=ease, mid_level=0); mod('REMESH', mode='VOXEL', voxel_size=voxel); mod('SMOOTH', factor=.5, iterations=soft); return applied(o)
def cut(o, p, n, keep=None):
    """takes away what lies on the side of the plane that n points to; keep(points) limits it to a part"""
    b = bmesh.new(); b.from_mesh(o.data); p, n = Vector(p), Vector(n).normalized(); fs = b.faces[:] if keep is None else [f for f, k in zip(b.faces, keep(np.array([f.calc_center_median()[:] for f in b.faces]))) if k]; ge = set(fs); [ge.update(f.edges) for f in fs]; [ge.update(f.verts) for f in fs]
    bmesh.ops.bisect_plane(b, geom=list(ge), dist=.0008, plane_co=p, plane_no=n); c = np.array([f.calc_center_median()[:] for f in b.faces]); k = np.ones(len(c), bool) if keep is None else keep(c); s = (c - np.array(p)) @ np.array(n) > 0; bmesh.ops.delete(b, geom=[f for f, x, y in zip(b.faces[:], s, k) if x and y], context='FACES'); b.to_mesh(o.data); b.free()
def largest(o):
    b = bmesh.new(); b.from_mesh(o.data); left, best = set(b.verts), []
    while left:
        st = [left.pop()]; c = list(st)
        while st:
            for e in st.pop().link_edges:
                for q in e.verts:
                    if q in left: left.remove(q); st.append(q); c.append(q)
        if len(c) > len(best): best = c
    k = set(best); bmesh.ops.delete(b, geom=[q for q in b.verts if q not in k], context='VERTS'); b.to_mesh(o.data); b.free()
def rings(axis_pts, radii, n=28, squash=1.):
    """a closed tube along the points"""
    v, f = [], []
    for k, (p, r) in enumerate(zip(axis_pts, radii)):
        t = np.array(axis_pts[min(k + 1, len(axis_pts) - 1)]) - np.array(axis_pts[max(k - 1, 0)]); t /= np.linalg.norm(t); a = np.cross(t, [1, 0, 0]); a /= np.linalg.norm(a); c = np.cross(t, a)
        for j in range(n): q = 2 * np.pi * j / n; v.append(np.array(p) + r * (np.cos(q) * a * squash + np.sin(q) * c))
    for k in range(len(axis_pts) - 1):
        for j in range(n): f.append([k * n + j, k * n + (j + 1) % n, k * n + n + (j + 1) % n, k * n + n + j])
    f += [list(range(n))[::-1], [len(v) - n + j for j in range(n)]]; return v, f
def weights(p, tree, tri, w):
    """bones of the nearest place on the body"""
    out = np.zeros((len(p), w.shape[1]))
    for k, q in enumerate(p):
        c, _, i, _ = tree.find_nearest(Vector(q)); a, b, e = tri[i]; pa, pb, pc = (np.array(B0[x]) for x in (a, b, e)); c = np.array(c); v0, v1, v2 = pb - pa, pc - pa, c - pa; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; D = d00 * d11 - d01 * d01 + 1e-14; y, z = (d11 * d20 - d01 * d21) / D, (d00 * d21 - d01 * d20) / D; out[k] = w[a] * (1 - y - z) + w[b] * y + w[e] * z
    return out
def neighbours(m): e = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def relax(x, e, n, f=.5):
    c = np.bincount(e.ravel(), minlength=len(x))[:, None]
    for _ in range(n): s = np.zeros_like(x); np.add.at(s, e[:, 0], x[e[:, 1]]); np.add.at(s, e[:, 1], x[e[:, 0]]); x = x * (1 - f) + f * s / np.maximum(c, 1)
    return x
def hang(o, spec, layers=()):
    """drapes o over the body, and over what is worn under it, while the arms come down"""
    c = new('body', B0, F); c.shape_key_add(name='Basis'); T = spec.get('turn', 36); keys = 9
    for k in range(1, keys):
        s = c.shape_key_add(name='k%d' % k); s.data.foreach_set('co', go(B0, W, k / (keys - 1)).ravel()); 
        for j in range(keys): s.value = 1. if j == k else 0.; s.keyframe_insert('value', frame=1 + 4 + j * T / (keys - 1))
        for fc in c.data.shape_keys.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    m = c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = spec.get('gap', .004); c.collision.thickness_inner = .02; c.collision.cloth_friction = spec.get('friction', 15)
    if 'pin' in spec: g = o.vertex_groups.new(name='pin'); p = pts(o.data); [g.add([int(i)], float(x), 'REPLACE') for i, x in enumerate(spec['pin'](p)) if x > 0]
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; q = m.collision_settings; s.quality = 5; s.mass = spec.get('mass', .15); s.tension_stiffness = s.compression_stiffness = spec.get('stiff', 15); s.compression_stiffness = spec.get('press', s.tension_stiffness); s.shear_stiffness = spec.get('shear', 5); s.bending_stiffness = spec.get('bend', .3); s.air_damping = 1.5; s.tension_damping = s.compression_damping = 8; s.shear_damping = 5; s.bending_damping = .6
    s.shrink_min = spec.get('shrink', 0); q.collision_quality = 2; q.distance_min = spec.get('gap', .004); q.use_self_collision = True; q.self_distance_min = .003; q.friction = 12
    if 'pin' in spec: s.vertex_group_mass = 'pin'; s.pin_stiffness = 1
    end = T + spec.get('settle', 60); m.point_cache.frame_end = end; sc.frame_end = end
    t0 = time.time()
    for f in range(1, end + 1):
        sc.frame_set(f)
        if f % 10 == 0: print(o.name, f, '%.0f s' % (time.time() - t0), flush=True)
    v = pts(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); print(o.name, 'hung', len(v), 'moved up to %.3f' % np.abs(v - go(pts(o.data), o_w[o.name], 1)).max()); bpy.data.objects.remove(c); return v
o_w = {}
J = {b: H0[ID[b]] for b in BONES}; sh = J['upperarm_l']; el = J['lowerarm_l']; ha = J['hand_l']; print({k: np.round(J[k], 3).tolist() for k in ('neck_01', 'head', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_l', 'calf_l', 'foot_l')})
M1 = np.array([1, -1, 1.]); body = (B0, F)
def build(name):
    z = B0[:, 2]; nk = J['neck_01']
    if name in ('tee', 'hoodie', 'puffer', 'boxy', 'crew'):
        T = B0[torso & (z > .86) & (z < nk[2] - .05)]; parts = [body, hull(T)]
        ease, vox, soft = dict(tee=(.016, .0085, 8), hoodie=(.027, .0095, 12), puffer=(.032, .010, 14), boxy=(.026, .0095, 12), crew=(.034, .0100, 14))[name]
        for s in (1, M1):      # sleeves are wider than the arm all the way
            a, b, c = sh * s, el * s, ha * s; r = dict(tee=(.062, .058, .054, .05), hoodie=(.060, .055, .046, .034), puffer=(.064, .060, .052, .040), boxy=(.066, .070, .072, .070), crew=(.064, .064, .060, .046))[name]; parts.append(rings([a + (b - a) * .12, (a + b) / 2, b, b + (c - b) * .98], r))
        o = shell(parts, vox, ease, soft, name); hem = dict(tee=.835, hoodie=.835, puffer=.80, boxy=.795, crew=.790)[name]; cut(o, (0, 0, hem), (.03, 0, -1))
        cut(o, nk + np.array([0, 0, dict(tee=.016, hoodie=.02, puffer=.055, boxy=.022, crew=.024)[name]]), (.42 if name in ('tee', 'boxy') else .30 if name == 'crew' else .25, 0, 1), lambda c: np.abs(c[:, 1]) < .13)
        for s in (1, M1): a, b, c = sh * s, el * s, ha * s; p, n = (a + (b - a) * (.72 if name == 'tee' else .86), b - a) if name in ('tee', 'boxy') else (b + (c - b) * .97, c - b); cut(o, p, n, lambda q: (q[:, 1] * -1 if s is M1 else q[:, 1]) > .2)
        if name not in ('tee', 'boxy'):      # sleeves longer than the arm: they creep up when the arms come down
            q = pts(o.data)
            for s in (1, M1): b, c = el * s, ha * s; d = (c - b) / np.linalg.norm(c - b); t = np.clip((q - b) @ d / np.linalg.norm(c - b) - .1, 0, 1) * ((q[:, 1] * s[1] if s is M1 else q[:, 1]) > .2); q = q + d * (t * .085)[:, None]
            o.data.vertices.foreach_set('co', q.ravel()); o.data.update()
    else:
        L = B0[torso & (z < 1.03) & (z > .80)]; up = z > J['foot_l'][2] + .07; parts = [(B0, [f for f in F if all(up[i] for i in f)])]; hip = hull(L); parts.append(hip)
        for s in (1, M1): a, b, c = J['thigh_l'] * s, J['calf_l'] * s, J['foot_l'] * s; parts.append(rings([a + (b - a) * .35, a + (b - a) * .7, b, b + (c - b) * .45, c + [0, 0, .045], c + [.01, 0, -.09]], dict(jeans=[.080, .073, .064, .060, .057, .057], straight=[.088, .083, .076, .072, .071, .071], wide=[.095, .096, .096, .099, .104, .106])[name]))
        o = shell(parts, .0085, .010, 6, name); cut(o, (0, 0, 1.02), (-.12, 0, 1)); cut(o, (0, 0, J['foot_l'][2] - dict(jeans=.022, straight=.040, wide=.055)[name]), (0, 0, -1))
    largest(o); p = pts(o.data); tree = BVHTree.FromPolygons(B0.tolist(), TRI); w = relax(weights(p, tree, TRI, W), neighbours(o.data), 25); o_w[name] = w; print(name, len(p), 'points'); return o, w
TRI = [t for f in F for t in ([f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1))]
SPEC = dict(tee=dict(mass=.12, stiff=12, press=6, bend=.8, shear=4), jeans=dict(mass=.40, stiff=40, press=30, bend=45, shear=20, pin=lambda p: np.clip((p[:, 2] - .985) / .015, 0, 1), friction=30), hoodie=dict(mass=.3, stiff=15, press=8, bend=1.6, shear=5, gap=.007), puffer=dict(mass=.25, stiff=25, press=15, bend=5, shear=8, gap=.012),
    boxy=dict(mass=.16, stiff=14, press=7, bend=1.4, shear=4), crew=dict(mass=.3, stiff=15, press=8, bend=3.5, shear=5, gap=.007),      # wider ones for the crowd
    straight=dict(mass=.35, stiff=30, press=18, bend=8, shear=10, pin=lambda p: np.clip((p[:, 2] - .985) / .015, 0, 1), friction=30), wide=dict(mass=.32, stiff=25, press=14, bend=5, shear=8, pin=lambda p: np.clip((p[:, 2] - .985) / .015, 0, 1), friction=30))
os.makedirs(OUT, exist_ok=True)      # (an empty folder does not travel to another machine)
for n in A[2:]:
    o, w = build(n); rest = pts(o.data); f = [list(q.vertices) for q in o.data.polygons]; v = hang(o, SPEC[n]); np.savez_compressed('%s/%s.npz' % (OUT, n), v=v, rest=rest, w=w, f=np.array([(q + [-1])[:4] for q in f])); bpy.data.objects.remove(o)
