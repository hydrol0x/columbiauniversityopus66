#!/usr/bin/env python3
"""The player's finished clothes on somebody else of the cast. Both bodies come from the same mesh, point for point: every point of the cloth moves as the skin below it does, folds and seams stay.
usage: warp.py player_base.npz other_base.npz FINEDIR OUTDIR part...      (bases of base.py; parts as tailor.py, shoe.py and extras.py leave them)"""
import sys, os, numpy as np
import pose, pack; from skeleton import *; from scipy.spatial import cKDTree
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
if __name__ == '__main__':
    os.makedirs(A[3], exist_ok=True)
    for part in A[4:]:
        z = dict(np.load('%s/%s.npz' % (A[2], part))); r = []
        for i in range(int(z['n'])): k = pack.places(z['v%d' % i]); z['w%d' % i] = pack.together(*k, z['w%d' % i]).astype(z['w%d' % i].dtype); v = moved(z['v%d' % i], z['w%d' % i]); lift = 0; v, lift = (v, 0) if part in ('shoes', 'cap') or part.startswith('bag') else clear(v); v = pack.together(*k, v); r.append('%d points moved %.1f cm, %d lifted' % (len(v), 100 * np.linalg.norm(v - z['v%d' % i], axis=1).mean(), lift)); z['v%d' % i] = v.astype(z['v%d' % i].dtype)
        np.savez_compressed('%s/%s.npz' % (A[3], part), **z); print(part, '; '.join(r))
