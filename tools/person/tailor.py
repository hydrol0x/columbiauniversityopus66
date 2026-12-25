"""Takes the draped clothes to what the engine draws: seams and uv, three ranges, folds as a normal map, openness, and the cloth itself painted by its measures in metres.
usage: blender -b -P tailor.py -- base.npz CLOTHDIR OUTDIR name...      writes OUTDIR/name.npz (ranges), name_c.png (alpha: openness), name_n.png"""
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pose, raster, pack, wear; from skeleton import *
A = sys.argv[sys.argv.index('--') + 1:]; d = pose.bound(A[0]); CL, OUT = A[1], A[2]; J = {b: d['joints'][ID[b]] for b in BONES}; H0 = d['H0'] + d['off']; R = {b: H0[ID[b]] for b in BONES}
G = list(d['groups']); BF = [[int(q[0]) for q in e if q[0] >= 0] for e, g in zip(d['f'], d['g']) if G[g] == 'body']
RANGES = dict(down=(6500, 1900, 480), tee=(5200, 1500, 420), jeans=(5600, 1500, 420), hoodie=(7000, 1900, 480), puffer=(6500, 1900, 480), boxy=(5200, 1500, 420), crew=(7000, 1900, 480), wide=(5600, 1500, 420)); UNDER = dict(down=['wide'], boxy=['wide'], crew=['wide'], wide=[], tee=['jeans'], hoodie=['jeans'], puffer=['jeans'], jeans=[])
from sew import *
line = lambda x, at, w: np.exp(-((x - at) / w) ** 2)
trees = {'body': BVHTree.FromPolygons(d['vp'].tolist(), BF)}
def load(n): c = np.load('%s/%s.npz' % (CL, dict(down='crew').get(n, n))); return c['v'], c['rest'], c['w'], [[int(x) for x in q if x >= 0] for q in c['f']]
def paint(name, g, h):
    """colour (nearly white, or denim), roughness and a small relief in metres. g: pictures of the measures"""
    z, y, x = g['rest'][..., 2], g['rest'][..., 1], g['rest'][..., 0]; c = np.ones((N, N, 3)); rough = np.full((N, N), .86); H = np.zeros((N, N)); n1, n2, n3 = noise(N, 6, 1), noise(N, 40, 2), noise(N, 300, 3); px = g['px']; warp, weft = g['uv'][..., 0] * N, g['uv'][..., 1] * N
    if name == 'jeans':
        thigh = np.exp(-((z - .68) / .13) ** 2) * np.clip(x * 14 + .1, 0, 1) + .8 * np.exp(-((z - .50) / .06) ** 2) * np.clip(x * 14, 0, 1) + .5 * np.exp(-((z - .80) / .08) ** 2) * np.clip(-x * 10 - .3, 0, 1); fade = np.clip(.22 + .42 * thigh + .03 * n1 + .015 * n2 + .05 * np.clip(g['bump'], -.5, .9), 0, 1)[..., None]; dark, pale = np.array([.030, .042, .075]), np.array([.150, .195, .275]); c = dark * (1 - fade) + pale * fade; c *= (1 + .03 * n3[..., None] + .03 * np.random.default_rng(5).normal(size=(N, N, 1))); s = np.zeros((N, N)); seam = g['seam']
        edge = line(seam, 0, .0016); H -= .0007 * line(seam, 0, .0024); H += .0007 * np.clip(1 - seam / .009, 0, 1); s = np.maximum(s, line(seam, .0075, .0013) * (np.sin(g['along'] * 2 * np.pi / .0032) > -.3)); hem = g['ring_low']; s = np.maximum(s, line(hem, .018, .0009)); H -= .0007 * line(hem, .0195, .0024); band = g['ring_top']; s = np.maximum(s, np.maximum(line(band, .038, .0009), line(band, .003, .0009))); H += .0012 * (band < .040); H -= .0009 * line(band, .0405, .0024); c = c * (1 - .35 * edge[..., None])
        for sg in (1, -1):      # pockets behind, the slanted ones in front, the fly
            u, v = (y * sg - .083) / .072, (z - .905) / .078; q = np.maximum(np.maximum(np.abs(u), v), -v - .22 * (1 - np.abs(u))) ; back = g['nx'] < -.15; s = np.maximum(s, back * line(q, .95, .016)); H += .0011 * back * (q < 1); H -= .0011 * back * line(q, 1.02, .02); r = np.hypot((y * sg - .150) * 1.0, z - 1.0) ; f = (g['nx'] > .05) & (z < .985); s = np.maximum(s, f * line(r, .088, .0010) * (y * sg > .045)); H -= .0013 * f * line(r, .082, .0014)
        f = (g['nx'] > .3); s = np.maximum(s, f * line(y, .036 - .036 * np.clip((.885 - z) / .035, 0, 1) ** 2, .0010) * (z > .85) * (z < .985)); H -= .0011 * f * line(y, 0, .0013) * (z > .84) * (z < .985); c = c * (1 - s[..., None] * .6) + np.array([.34, .23, .11]) * s[..., None] * .6; H += .0005 * s; H += .00007 * np.sin((warp + weft) * np.pi / 1.5); rough = .83 - .05 * fade[..., 0]
        bt = np.hypot(y, z - .995); b = (bt < .0085) & (g['nx'] > .3); c[b] = (.30, .25, .19); rough[b] = .42; H += .0025 * np.sqrt(np.clip(1 - (bt / .0085) ** 2, 0, 1)) * (g['nx'] > .3)
    else:
        c = np.full((N, N, 3), .80) * (1 + .018 * n2[..., None] + .02 * n3[..., None]); rough[:] = dict(tee=.88, hoodie=.93, puffer=.56)[name]; hem, top, cuff, seam = g['ring_low'], g['ring_top'], g['ring_arm'], g['seam']
        if name == 'tee':
            H += .0010 * (top < .021); H -= .0007 * line(top, .0215, .0022); H += .00035 * (top < .020) * np.sin(g['along'] * 2 * np.pi / .0030); 
            for r in (hem, cuff): H -= .0005 * line(r, .0220, .0022); H += .0003 * np.clip((.024 - r) / .004, 0, 1)
            H -= .0006 * line(seam, 0, .0024)
        if name == 'hoodie':
            for r, w in ((hem, .058), (cuff, .062)): rb = (r < w) * np.sin(g['along'] * 2 * np.pi / .0050); H += .00042 * rb; c = c * (1 + .09 * rb - .05 * (r < w))[..., None]; H -= .0014 * line(r, w, .0036)
            H -= .0009 * line(seam, 0, .0032); a, b = np.abs(y), z - .895; pk = np.maximum((a - np.where(b < .10, .155, .155 - (b - .10) * .75)) / .010, np.maximum(b - .175, -b) / .010); f = g['nx'] > .1; H += .0016 * f * np.clip(-pk, 0, 1); H -= .0011 * f * line(pk, -.9, .22); c *= (1 - .06 * np.clip(n1, 0, 2))[..., None]
        if name == 'puffer':
            H -= .0006 * line(seam, 0, .0030); f = (g['nx'] > .2); teeth = f * (np.abs(y) < .0045); flap = f * (np.abs(y) < .018); H += .0016 * flap - .0022 * teeth * (np.sin(z * 2 * np.pi / .0030) > 0) - .0010 * f * line(np.abs(y), .018, .0014); c = c * (1 - .72 * teeth)[..., None]      # the zip in front
            H += .0004 * n2 * np.exp(-(g['quilt'] / .012) ** 2); H -= .0012 * line(g['quilt'], 0, .0026); H += .0005 * line(g['quilt'], 0, .0006) * (np.sin(warp * .9) > 0); H += .0012 * ((hem < .022) | (cuff < .022)) - .0009 * line(hem, .0225, .0030) - .0009 * line(cuff, .0225, .0030)
        c *= (1 - .10 * line(seam, 0, .0012))[..., None]
    return np.clip(c, 0, 1), rough, H
CUT = dict(down='puffer', boxy='tee', crew='hoodie', wide='jeans')      # the wider ones of the crowd are finished like these
for name in A[3:]:
    cut_ = CUT.get(name, name)
    v, rest, w, f = load(name); v, rest = calm(v, f, dict(crew=16, boxy=22, down=60).get(name) or dict(tee=7, jeans=22, hoodie=6, puffer=4)[cut_]), calm(rest, f, 0, 40); o = new(rest, f); m = o.data; nf = np.zeros(len(m.polygons) * 3); m.polygons.foreach_get('normal', nf); nf = nf.reshape(-1, 3); cf = np.zeros_like(nf).ravel(); m.polygons.foreach_get('center', cf); cf = cf.reshape(-1, 3); b = bmesh.new(); b.from_mesh(m); b.edges.ensure_lookup_table(); adj = np.array([[q.index for q in e.link_faces] for e in b.edges if len(e.link_faces) == 2]); b.free()
    side = nf[:, 0] > 0
    if cut_ == 'jeans': side = majority((cf[:, 0] > R['thigh_l'][0] - .005 - .05 * np.clip((.9 - cf[:, 2]), 0, .2)).astype(int), adj, 30) + 2 * (cf[:, 1] > 0)
    else:
        ax = lambda s: (R['hand' + s] - R['upperarm' + s]) / np.linalg.norm(R['hand' + s] - R['upperarm' + s]); arm = np.zeros(len(cf), int)
        for s, k in (('_l', 1), ('_r', 2)): p = cf - R['upperarm' + s]; arm[(p @ ax(s) > .015) & (p @ (np.array([0, 1, 0]) * (1 if k == 1 else -1)) > .015)] = k
        mid = R['upperarm_l'][0] - .01; side = majority((cf[:, 0] > mid).astype(int), adj, 30); low = np.zeros(len(cf), bool)
        for s, k in (('_l', 1), ('_r', 2)): p = cf - R['upperarm' + s]; a = ax(s); q = arm == k; side[q] = 0; dn = np.cross(a, [1, 0, 0]); dn *= np.sign(-dn[2]); 
        side = side + 2 * arm; # a sleeve is one piece, open underneath
    uvl = unwrap(o, side); lp = tris(m); vi = np.zeros(len(m.loops), int); m.loops.foreach_get('vertex_index', vi); uv = np.stack([uvl[:, 0], 1 - uvl[:, 1]], 1)
    b = bmesh.new(); b.from_mesh(m); sv = sorted({x.index for e in b.edges if e.seam for x in e.verts}); b.free(); rings = loops_of(m); cen = [rest[r].mean(0) for r in rings]; g = {}
    if cut_ == 'jeans': k = int(np.argmax([c[2] for c in cen])); top = rings[k]; low = sum([r for i, r in enumerate(rings) if i != k], []); arms = []
    else: arms = sum([r for r, c in zip(rings, cen) if abs(c[1]) > .25], []); mids = [(c[2], r) for r, c in zip(rings, cen) if abs(c[1]) <= .25]; top = max(mids)[1]; low = min(mids)[1]
    D = {n: away(m, rest, r) if len(r) else np.full(len(rest), 9.) for n, r in (('ring_top', top), ('ring_low', low), ('ring_arm', arms), ('seam', sv))}
    if name == 'jeans':
        zk, zh = .56, v[low][:, 2].mean()
        for s_ in (1, -1):
            q = np.nonzero((v[:, 1] * s_ > 0) & (v[:, 2] < zk))[0]; zz = np.linspace(zh, zk, 12); cc = np.array([v[q][np.abs(v[q][:, 2] - z_) < .03][:, :2].mean(0) for z_ in zz]); pf = [np.polyfit(zz, cc[:, j], 2) for j in (0, 1)]; ax_ = np.stack([np.polyval(pf[j], v[q][:, 2]) for j in (0, 1)], 1); t_ = np.clip((zk - v[q][:, 2]) / (zk - zh), 0, 1); r_ = np.linalg.norm(v[q][:, :2] - ax_, axis=1); goal_ = .066 + (.060 - .066) * t_; soft_ = .55 * np.clip(t_ * 2, 0, 1); v[q, :2] = ax_ + (v[q][:, :2] - ax_) * (1 + soft_ * (goal_ / np.maximum(r_, .02) - 1))[:, None]; v[q, 2] -= .034 * t_ ** 1.5
    for rg in rings:      # a sewn edge is an even one: ribbed cuffs lie round the wrist, hems hang in a few wide waves
        kind = 'low' if set(rg) <= set(low) else 'arm' if set(rg) <= set(arms) else 'top'
        if cut_ == 'jeans' and kind == 'top': continue
        EDGE_ = {('jeans', 'low'): (.035, 3, 9), ('tee', 'arm'): (.05, 3, 9), ('tee', 'low'): (.05, 4, 9), ('hoodie', 'arm'): (.062, 2, .043), ('hoodie', 'low'): (.058, 5, 9), ('puffer', 'arm'): (.03, 2, .047), ('puffer', 'low'): (.04, 5, 9)}; deep, waves, most = {('crew', 'top'): (.045, 3, .073), ('boxy', 'top'): (.040, 3, .074), ('down', 'top'): (.045, 3, .074)}.get((name, kind)) or EDGE_.get((cut_, kind), (.02, 5, 9)); dr = away(m, rest, rg); q = np.nonzero(dr < deep * 1.6)[0]; rr, vv = rest[rg], v[rg]; cr, cv = rr.mean(0), vv.mean(0); U_, _, Vt = np.linalg.svd((rr - cr).T @ (vv - cv)); Q = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U_.T))]) @ U_.T
        nr = np.linalg.svd(rr - cr)[2][2]; inn = rest[(dr > deep) & (dr < deep * 1.8)].mean(0) - cr; nr *= np.sign(nr @ inn); e1 = np.cross(nr, [0, 0, 1.] if abs(nr[2]) < .8 else [1., 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(nr, e1); th_ = np.arctan2((rest[q] - cr) @ e2, (rest[q] - cr) @ e1); n1_, f1, f2 = Q @ nr, Q @ e1, Q @ e2
        x = v[q] - cv; A_ = np.stack([f(k * th_) for k in range(waves + 1) for f in ((np.cos, np.sin) if k else (np.cos,))], 1); A2 = np.concatenate([A_, A_ * (dr[q] / deep)[:, None]], 1); near__ = np.exp(-(dr[q] / deep) ** 2)[:, None]; fit_ = lambda y: A2 @ np.linalg.solve((A2 * near__).T @ A2 + 1e-3 * np.eye(A2.shape[1]), (A2 * near__).T @ y); px_ = fit_(x @ f1), fit_(x @ f2); up_ = A_[:, :3] @ np.linalg.lstsq(A_[dr[q] < .002][:, :3], (x @ n1_)[dr[q] < .002], rcond=None)[0] + dr[q]; mean_ = np.hypot(*px_)[dr[q] < deep].mean(); k_ = min(1, most / mean_)
        to = cv + np.outer(px_[0] * k_, f1) + np.outer(px_[1] * k_, f2) + np.outer(up_ if kind == 'arm' or cut_ == 'jeans' else x @ n1_ * .1 + up_ * .9, n1_); t_ = np.clip((deep * 1.6 - dr[q]) / (deep * .6), 0, 1); t_ = (t_ * t_ * (3 - 2 * t_))[:, None]; v[q] = v[q] * (1 - t_) + to * t_; print('   edge', kind, 'radius %.3f to %.3f' % (mean_, mean_ * np.max(k_)), 'moved %.1f cm at most' % (100 * np.abs(to - (cv + x))[dr[q] < deep].max()))
        if kind == 'arm' or cut_ != 'jeans':
            ee = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', ee); ee = ee.reshape(-1, 2); cc = np.maximum(np.bincount(ee.ravel(), minlength=len(v)), 1)[:, None]; zone = np.clip((dr - deep * .92) / (deep * .15), 0, 1) * np.clip((deep * 2.6 - dr) / (deep * .9), 0, 1); zone = zone[:, None]
            for _ in range(26 if kind == 'arm' else 8): s_ = np.zeros_like(v); np.add.at(s_, ee[:, 0], v[ee[:, 1]]); np.add.at(s_, ee[:, 1], v[ee[:, 0]]); v = v + zone * .7 * (s_ / cc - v)
    def even(v, a_, b_, m, goal, soft, end=0, flat=0):      # ring by ring round the line from a_ to b_: the mean radius becomes that of goal(way along, mean radius), the folds stay
        u_ = (b_ - a_) / np.linalg.norm(b_ - a_); q = np.nonzero(m)[0]; t = (v[q] - a_) @ u_; ts = np.linspace(t.min(), t.max(), 26); pick_ = [np.abs(t - x) < .018 for x in ts]; ok = np.array([k.sum() > 20 for k in pick_]); ts = ts[ok]; pick_ = [k for k, y in zip(pick_, ok) if y]; mid = np.array([(v[q][k].max(0) + v[q][k].min(0)) / 2 for k in pick_]); mid = np.stack([np.polyval(np.polyfit(ts, mid[:, j], 3), ts) for j in range(3)], 1); c = np.stack([np.interp(t, ts, mid[:, j]) for j in range(3)], 1); w_ = v[q] - c; w_ -= np.outer(w_ @ u_, u_); r = np.linalg.norm(w_, axis=1); R = np.array([r[k].mean() for k in pick_]); R = np.convolve(np.pad(R, 2, 'edge'), np.ones(5) / 5, 'valid'); k = np.interp(t, ts, goal(ts, R) / R); v = v.copy(); k = 1 + (k - 1) * soft(t); far = np.interp(t, ts, goal(ts, R)) / np.maximum(r, .02); f_ = np.clip((t - t.max() + end) / .02, 0, 1) if end else 0; k = k * (1 - f_) + np.maximum(k, .5 * k + .5 * far) * f_ if end else k; mean_r = np.interp(t, ts, goal(ts, R)); k = k + flat * soft(t) * (mean_r / np.maximum(r, .02) - k); v[q] += w_ * (k - 1)[:, None]; print('   radii along', np.round(R[::4], 3), '->', np.round(goal(ts, R)[::4], 3)); return v
    if name == 'wide':      # falls straight from the thigh and is widest at the shoe, instead of being gathered there
        for s_ in ('_l', '_r'): a_, b_ = J['calf' + s_] + [0, 0, .12], J['foot' + s_]; L_ = np.linalg.norm(b_ - a_); v = even(v, a_, b_, (v[:, 1] * a_[1] > 0) & (v[:, 2] < a_[2]), lambda t, R: R[0] + (.093 - R[0]) * np.clip(t / L_, 0, 1), lambda t: np.clip(t / .10, 0, 1), .045)
    if name == 'boxy':      # and the sleeve an even tube from the armpit down
        for s_ in ('_l', '_r'): a_, b_ = J['upperarm' + s_], J['lowerarm' + s_]; k_ = (np.abs(rest[:, 1]) > abs(R['upperarm' + s_][1]) + .03) & (v[:, 1] * a_[1] > 0); v = even(v, a_, b_, k_, lambda t, R: np.where(t < .05, R, np.interp(t, [.05, .12, .22], [.060, .057, .055])), lambda t: .8 * np.clip((t - .04) / .05, 0, 1) * np.clip((.20 - t) / .02, 0, 1), flat=.6)
    if name in ('boxy', 'crew', 'down'):      # nowhere in the skin: there it would look into the dark, and the neck come through
        for i in range(len(v)):
            q, n, _, d_ = trees['body'].find_nearest(Vector(v[i])); h_ = (Vector(v[i]) - q).dot(n)
            if d_ < .05 and h_ < .009: v[i] += np.array(n) * (.009 - h_)
    if True:      # the armhole, the side seams of the trousers as an even line: where a softened border between sleeve and body has its middle
        en = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', en); en = en.reshape(-1, 2); cn2 = np.bincount(en.ravel(), minlength=len(rest))
        def border(lab, soft_=14):
            x = np.zeros(len(rest)); c_ = np.zeros(len(rest)); fv = [list(q.vertices) for q in m.polygons]
            for q, l in zip(fv, lab): x[q] += l; c_[q] += 1
            x /= np.maximum(c_, 1)
            for _ in range(soft_): s_ = np.zeros(len(x)); np.add.at(s_, en[:, 0], x[en[:, 1]]); np.add.at(s_, en[:, 1], x[en[:, 0]]); x = .4 * x + .6 * s_ / cn2
            g_ = np.zeros(len(x)); sl = np.abs(x[en[:, 0]] - x[en[:, 1]]) / np.maximum(np.linalg.norm(rest[en[:, 0]] - rest[en[:, 1]], axis=1), 1e-4); np.maximum.at(g_, en[:, 0], sl); np.maximum.at(g_, en[:, 1], sl)
            for _ in range(12): s_ = np.zeros(len(x)); np.add.at(s_, en[:, 0], g_[en[:, 1]]); np.add.at(s_, en[:, 1], g_[en[:, 0]]); g_ = .4 * g_ + .6 * s_ / cn2
            return np.where(g_ > 2, np.abs(x - .5) / np.maximum(g_, 2), 9)
        D['seam'] = border((side % 2 if cut_ == 'jeans' else side >= 2).astype(float), 70 if cut_ == 'jeans' else 14)
    if cut_ == 'puffer':      # down in tubes, sewn through every 8 cm: round the body, and round the sleeves
        q = rest[:, 2].copy()
        for s_ in ('_l', '_r'): a_ = R['upperarm' + s_]; dx_ = R['hand' + s_] - a_; dx_ /= np.linalg.norm(dx_); t_ = (rest - a_) @ dx_; on = np.clip((np.abs(rest[:, 1]) - abs(a_[1]) - .0) / .02, 0, 1) * (np.sign(rest[:, 1]) == np.sign(a_[1])); q = q * (1 - on) + (t_ + R['upperarm_l'][2] % .066) * on
        if name == 'down':      # no two tubes alike: some wider, filled unevenly, drawn in where they are sewn
            q += .009 * np.sin(rest[:, 2] * 19 + 1) + .0045 * np.sin(rest[:, 1] * 9 + rest[:, 2] * 5) + .003 * np.sin(rest[:, 1] * 23 + 2); Q_ = .078; k_ = np.floor(q / Q_); u_ = q / Q_ % 1; y_ = rest[:, 1] + .3 * rest[:, 0]; fill = .82 + .20 * np.sin(k_ * 2.4 + 1) + .20 * np.sin(y_ * (17 + 3 * np.sin(k_ * 1.7)) + k_ * 2.1) + .07 * np.sin(y_ * 41 + k_ * 4.3); tube = (4 * u_ * (1 - u_)) ** .62; ends = np.clip(np.minimum(np.minimum(D['ring_low'], D['ring_top']), D['ring_arm']) / .05, .2, 1); n0 = pack.normals(v, vi[lp]); v = v + n0 * ((tube * .0200 * fill - .002) * ends)[:, None]; D['quilt'] = np.minimum(u_, 1 - u_) * Q_
        else: q += .003 * np.sin(rest[:, 1] * 31) * np.sin(rest[:, 2] * 17 + 1); tube = np.abs(np.sin(np.pi * q / .066)) ** .55; ends = np.clip(np.minimum(np.minimum(D['ring_low'], D['ring_top']), D['ring_arm']) / .05, .25, 1); n0 = pack.normals(v, vi[lp]); lump = np.sin(rest[:, 1] * 95 + 3 * np.sin(rest[:, 2] * 41)) * np.sin(rest[:, 2] * 78 + 2 * np.sin(rest[:, 1] * 37)); v = v + n0 * ((tube * (.0095 + .0016 * lump) - .002) * ends)[:, None]; D['quilt'] = np.minimum(q % .066, .066 - q % .066)
    if UNDER[name]:      # the hem hangs in one piece: which leg carries it changes little by little across the front
        ed_ = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', ed_); ed_ = ed_.reshape(-1, 2); cn_ = np.bincount(ed_.ravel(), minlength=len(v))[:, None]; w2 = w.copy(); torso_ = np.abs(rest[:, 1]) < .24
        for _ in range(110): s_ = np.zeros_like(w2); np.add.at(s_, ed_[:, 0], w2[ed_[:, 1]]); np.add.at(s_, ed_[:, 1], w2[ed_[:, 0]]); w2 = .4 * w2 + .6 * s_ / cn_
        t_ = (np.clip((1.04 - rest[:, 2]) / .12, 0, 1) * torso_)[:, None]; w = w * (1 - t_) + w2 * t_
        for _ in range(40): s_ = np.zeros_like(w2); np.add.at(s_, ed_[:, 0], w2[ed_[:, 1]]); np.add.at(s_, ed_[:, 1], w2[ed_[:, 0]]); w2 = .4 * w2 + .6 * s_ / cn_
        t_ = np.clip((.20 - np.sqrt(v[:, 0] ** 2 + (np.abs(v[:, 1]) - .17) ** 2 + ((v[:, 2] - 1.24) * .8) ** 2)) / .10, 0, 1)[:, None]; w = w * (1 - t_) + w2 * t_      # under the arm the cloth goes over from the sleeve to the side little by little: no wing when the arm swings
    if UNDER[name]:      # what is worn over the trousers stays outside of them, also when it is made of few triangles
        jv, _, _, jf = load(UNDER[name][0]); jv = calm(jv, jf, 5, 40); jt = BVHTree.FromPolygons(jv.tolist(), jf); gap = dict(tee=.021, hoodie=.018, puffer=.020)[cut_]
        for _ in range(3):
            for i in np.nonzero(v[:, 2] < 1.06)[0]:
                q, n, _, _ = jt.find_nearest(Vector(v[i])); d_ = (Vector(v[i]) - q).dot(n)
                gap_ = gap * (.45 + .55 * float(np.clip((1.05 - v[i][2]) / .13, 0, 1)))
                if d_ < gap_ and (Vector(v[i]) - q).length < .06 and n.x * q.x + n.y * q.y > .25 * np.hypot(q.x, q.y):      # (the inner side of the waistband does not count)
                    v[i] += np.array(n) * (gap_ - d_)
            v = calm(v, f, 2, 8)
        en = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', en); en = en.reshape(-1, 2); cn2 = np.bincount(en.ravel(), minlength=len(v))[:, None]; mid_ = v[(v[:, 2] < 1.0) & (np.abs(rest[:, 1]) < .24)].mean(0); out_ = (v - mid_) * [1, 1, 0]; out_ /= np.maximum(np.linalg.norm(out_, axis=1, keepdims=True), 1e-6); low_ = np.clip((1.02 - v[:, 2]) / .06, 0, 1) * np.clip((.24 - np.abs(rest[:, 1])) / .02, 0, 1); v1 = v.copy()
        for _ in range(60): s_ = np.zeros_like(v); np.add.at(s_, en[:, 0], v[en[:, 1]]); np.add.at(s_, en[:, 1], v[en[:, 0]]); v = v + out_ * (np.maximum(((s_ / cn2 - v) * out_).sum(1), 0) * .8 * low_)[:, None]      # hanging cloth goes straight over a hollow: between the legs, under the belt
        if name == 'tee':      # behind, light cloth falls close along the seat instead of standing off below the bag
            pull_ = np.zeros_like(v)
            for i in np.nonzero((v[:, 2] < 1.10) & (v[:, 0] < mid_[0] + .03) & (np.abs(rest[:, 1]) < .24))[0]:
                q, n, _, d_ = jt.find_nearest(Vector(v[i])); more = d_ - .012 - .008 * float(np.clip((.98 - v[i][2]) / .08, 0, 1))
                if more > 0 and (Vector(v[i]) - q).dot(n) > 0: pull_[i] = -out_[i] * min(more, .05)
            for _ in range(12): s_ = np.zeros_like(v); np.add.at(s_, en[:, 0], pull_[en[:, 1]]); np.add.at(s_, en[:, 1], pull_[en[:, 0]]); pull_ = .4 * pull_ + .6 * s_ / cn2
            v = v + pull_; print('   seat: drawn in by %.1f cm at most' % (100 * np.linalg.norm(pull_, axis=1).max()))
        print('   hollows bridged: %.1f cm at most' % (100 * np.linalg.norm(v - v1, axis=1).max()))
    if len(arms) and cut_ != 'tee':      # the lower sleeve goes with the arm alone, also where it hangs beside the hip and took after that
        A_ = [ID[b_ + s_] for s_ in ('_l', '_r') for b_ in ('upperarm', 'upperarm_twist', 'lowerarm', 'lowerarm_twist', 'hand')]; on = np.clip((.30 - D['ring_arm']) / .08, 0, 1); S_ = w[:, A_].sum(1); low_a = [ID['lowerarm' + s_] for s_ in ('_l', '_r')]; print('   sleeves: %d points held by less than half to the arm' % ((on > .99) & (S_ < .5)).sum())
        keep_ = np.isin(np.arange(w.shape[1]), A_); w = np.where(keep_, w, w * (1 - on)[:, None]); need = 1 - w.sum(1); far__ = S_ < .05; k_ = np.where(rest[:, 1] > 0, low_a[0], low_a[1]); w = np.where(keep_ & ~far__[:, None], w * (1 + need / np.maximum(w[:, A_].sum(1), 1e-6))[:, None], w); rest_ = 1 - w.sum(1); w[np.arange(len(w)), k_] += np.where(far__, rest_, 0)
    # the draped shape is the fine one
    tri_v = vi[lp]; v = unfold(v, tri_v); hn = pack.normals(v, tri_v); own = BVHTree.FromPolygons(v.tolist(), f); others = [trees['body']]
    for u in UNDER[name]:
        if os.path.exists('%s/%s.npz' % (CL, u)): vv, _, _, ff = load(u); others.append(BVHTree.FromPolygons(vv.tolist(), ff))
    ao = open_(v, hn, [own] + others); e = np.zeros(len(m.edges) * 2, int); m.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); sm = v.copy(); cnt = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(12): s_ = np.zeros_like(sm); np.add.at(s_, e[:, 0], sm[e[:, 1]]); np.add.at(s_, e[:, 1], sm[e[:, 0]]); sm = sm * .5 + .5 * s_ / cnt
    bump = np.clip(((v - sm) * hn).sum(1) / .004, -1, 1); at = np.concatenate([hn, ao[:, None], rest, D['ring_top'][:, None], D['ring_low'][:, None], D['ring_arm'][:, None], D['seam'][:, None], bump[:, None], D.get('quilt', D['seam'])[:, None], pack.normals(rest, tri_v)[:, :1]], 1)[vi]; img, hit = raster.draw(uv, lp, np.concatenate([at, uv], 1), N); hnm = img[..., :3] / np.maximum(np.linalg.norm(img[..., :3], axis=-1, keepdims=True), 1e-9)
    g = dict(ao=img[..., 3], rest=img[..., 4:7], ring_top=img[..., 7], ring_low=img[..., 8], ring_arm=img[..., 9], seam=img[..., 10], bump=img[..., 11], quilt=img[..., 12], nx=img[..., 13], uv=img[..., 14:16]); E = np.linalg.norm(rest[tri_v[:, 1]] - rest[tri_v[:, 0]], axis=1).sum() / np.linalg.norm(uv[lp[:, 1]] - uv[lp[:, 0]], axis=1).sum() / N; g['px'] = E; print(name, '%.2f mm a texel, %.0f %% of the square used' % (E * 1000, hit.mean() * 100), len(rings), 'openings')
    p_ = g['rest']; g['along'] = np.where(np.abs(g['nx']) > .75, p_[..., 1], np.where(p_[..., 2] < 9, np.arctan2(p_[..., 1], p_[..., 0] + 1e-6) * .16, 0)); P_ = [(name, paint(name, g, hit))] if name not in CUT else [('%s%d' % (name, k_), q_) for k_, q_ in enumerate(wear.pictures(name, g, N))]
    # ranges
    keep = None if name in ('jeans', 'tee', 'boxy', 'wide') else np.clip((.11 - D['ring_arm']) / .02, 0, 1); lods = ranges(o, v, hn, w, RANGES[name], keep)
    if keep is not None: print('   within 9 cm of the cuffs', [int((np.linalg.norm(x['v'][x['tri'][:, 0]][:, None] - v[arms][None, ::4], axis=2).min(1) < .09).sum()) for x in lods], 'triangles')
    L = lods[0]; nm, ok = raster.bake(L['v'], L['n'], L['uv'], L['tri'], hnm, hit, N); nm0 = nm
    if name == 'wide': k_ = np.clip((.55 - p_[..., 2]) / .25, 0, 1)[..., None]; nm0[..., :2] *= 1 - .62 * k_      # below the knee more.fall() lets the legs hang straighter than they were draped: what their creases were goes with it
    for file_, (c, rough, H) in P_: nm = nm0.copy(); gy, gx = np.gradient(H, E); nm[..., 0] -= gx * nm[..., 2]; nm[..., 1] += gy * nm[..., 2]; nm /= np.linalg.norm(nm, axis=-1, keepdims=True); A8 = np.clip(raster.spread(np.dstack([np.power(np.clip(c, 0, 1), 1 / 2.2), np.clip(.18 + .92 * g['ao'], 0, 1)]), hit), 0, 1); B8 = np.clip(raster.spread(np.dstack([nm[..., 0] * .5 + .5, nm[..., 1] * .5 + .5, rough]), ok), 0, 1); save('%s/%s_c.png' % (OUT, file_), A8); save('%s/%s_n.png' % (OUT, file_), B8)
    open_v = v[np.concatenate(rings)]; lods = [hemmed(x, open_v) if i < 2 else x for i, x in enumerate(lods)]
    np.savez_compressed('%s/%s.npz' % (OUT, name), n=len(lods), **{k + str(i): x[k] for i, x in enumerate(lods) for k in x}); print(name, [len(x['tri']) for x in lods], 'triangles'); bpy.data.objects.remove(o)
