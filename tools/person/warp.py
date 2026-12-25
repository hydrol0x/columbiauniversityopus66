#!/usr/bin/env python3
"""The player's finished clothes on somebody else of the cast. Both bodies come from the same mesh, point for point: every point of the cloth moves as the skin below it does, folds and seams stay.
usage: warp.py player_base.npz other_base.npz FINEDIR OUTDIR part...      (bases of base.py; parts as tailor.py, shoe.py and extras.py leave them)"""
import sys, os, numpy as np
import pose, pack; from skeleton import *; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
A = sys.argv[1:]; a, b = pose.bound(A[0]), pose.bound(A[1]); G = list(a['groups']); B = np.unique(a['f'][a['g'] == G.index('body')][..., 0]); B = B[B >= 0]; P, Q, W = a['vp'][B], b['vp'][B], a['W'][B]; D = Q - P; TP, TQ = cKDTree(P), cKDTree(Q)
def moved(v, w, k=20):
    out = np.empty_like(v, dtype=float)
    near = TP.query(v, 160)[1]
    for i in range(0, len(v), 1000):
        p, q, c = v[i:i + 1000], w[i:i + 1000], near[i:i + 1000]; d = ((p[:, None] - P[c]) ** 2).sum(-1) + (.10 * np.abs(q[:, None] - W[c]).sum(-1)) ** 2      # a sleeve keeps to the arm, though the chest is as near
        n = np.argpartition(d, k, 1)[:, :k]; e = np.take_along_axis(d, n, 1); n = np.take_along_axis(c, n, 1); s = 1 / (e + .012 ** 2) ** 1.5; s /= s.sum(1, keepdims=True); out[i:i + 1000] = p + (D[n] * s[..., None]).sum(1)
    return out
def clear(v, gap=.004):
    """nowhere inside the skin: what the smoothing left there is lifted out along the skin's normal"""
    f = b['f'][b['g'] == G.index('body')][..., 0]; T = np.concatenate([f[:, [0, 1, 2]], f[f[:, 3] >= 0][:, [0, 2, 3]]]); vp = b['vp']; N = np.zeros_like(vp); c = np.cross(vp[T[:, 1]] - vp[T[:, 0]], vp[T[:, 2]] - vp[T[:, 0]])
    for j in range(3): np.add.at(N, T[:, j], c)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[B]; v = v.copy(); cnt = 0
    for i in range(0, len(v), 800):
        p = v[i:i + 800]; n = TQ.query(p)[1]; h = ((p - Q[n]) * N[n]).sum(1); near = np.linalg.norm(p - Q[n], axis=1) < .05; l = np.where(near & (h < gap), gap - h, 0); cnt += (l > 0).sum(); v[i:i + 800] = p + N[n] * l[:, None]
    return v, cnt
def bands(v, tri, k):
    """the padded part of a strap narrows towards its lower end; the thin band from there to the back is made wide and thick enough not to sink into the cloth"""
    n = len(v); tri = k[tri]; g = connected_components(coo_matrix((np.ones(len(tri) * 2), (np.r_[tri[:, 0], tri[:, 1]], np.r_[tri[:, 1], tri[:, 2]])), (n, n)), directed=False)[1][k]; v = v.copy(); web = np.zeros(n, bool)
    for a_ in np.unique(g):
        m = g == a_; q = v[m]
        if np.ptp(q[:, 1]) > .12 or np.abs(q[:, 1]).min() < .05 or q[:, 0].max() < 0: continue
        if q[:, 2].max() < 1.18: web |= m; z = np.polyfit(q[:, 0], q[:, 2], 2); c = np.polyval(z, q[:, 0]); q[:, 2] = c + (q[:, 2] - c) * 1.35 - .012 * np.clip((.10 - q[:, 0]) / .15, 0, 1); v[m] = q
        else: lo = q[q[:, 0] > .02][:, 2].min(); e = m & (v[:, 0] > .02) & (v[:, 2] < lo + .07); c = np.median(v[e & (v[:, 2] < lo + .03)][:, 1]); t = np.clip((lo + .07 - v[e, 2]) / .07, 0, 1); v[e, 1] += (c - v[e, 1]) * .62 * t
    return v, web
def over(v, w, cloth, i, web):
    """straps lie on the cloth here as they do on the player's, at least six millimetres clear of it"""
    r = []
    for f in (A[2], A[3]): c = np.load('%s/%s.npz' % (f, cloth)); cv, ct = c['v%d' % i], c['tri%d' % i]; cn = pack.normals(cv, ct); mid = cn[ct].mean(1); r.append((np.concatenate([cv, cv[ct].mean(1)]), np.concatenate([cn, mid / np.maximum(np.linalg.norm(mid, axis=1, keepdims=True), 1e-9)])))      # the same step of detail, for a coarse sleeve lies elsewhere than a fine one
    n = cKDTree(r[1][0]).query(v)[1]; h = ((v - r[1][0][n]) * r[1][1][n]).sum(1); near = np.linalg.norm(v - r[1][0][n], axis=1) < .04; l = np.where(near, np.clip(np.where(web, .011, .006) + (.003 if i else 0) - h, 0, .03), 0) * np.clip((.9 - w[:, ID['bag']]) * 4, 0, 1); return v + r[1][1][n] * l[:, None], int((l > 0).sum())
if __name__ == '__main__':
    os.makedirs(A[3], exist_ok=True)
    for part in A[4:]:
        z = dict(np.load('%s/%s.npz' % (A[2], part))); r = []
        for i in range(int(z['n'])): k = pack.places(z['v%d' % i]); z['w%d' % i] = pack.together(*k, z['w%d' % i]).astype(z['w%d' % i].dtype); v = moved(z['v%d' % i], z['w%d' % i]); lift = 0; v, lift = (v, 0) if part in ('shoes', 'cap') or part.startswith('bag') else clear(v, .008 if part in ('boxy', 'crew') else .004); v, lift = (lambda q: over(q[0], z['w%d' % i], dict(bag_summer='tee', bag_autumn='hoodie', bag_winter='puffer')[part], i, q[1]))(bands(pack.together(*k, v), z['tri%d' % i], k[0])) if part.startswith('bag') else (v, lift); v = pack.together(*k, v); r.append('%d points moved %.1f cm, %d lifted' % (len(v), 100 * np.linalg.norm(v - z['v%d' % i], axis=1).mean(), lift)); z['v%d' % i] = v.astype(z['v%d' % i].dtype)
        np.savez_compressed('%s/%s.npz' % (A[3], part), **z); print(part, '; '.join(r))
