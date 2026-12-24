"""Reads the CMU motion capture files (mocap.cs.cmu.edu, free for all uses) in Bruce Hahne's BVH conversion. Positions in metres, frame 0 is the T-pose looking along +z with y up."""
import numpy as np
U = 2.54 / .45 / 100      # one unit of the CMU skeletons
def rot(ax, d):
    c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); R = np.zeros(d.shape + (3, 3)); i, j = [(1, 2), (2, 0), (0, 1)][ax]; R[..., ax, ax] = 1; R[..., i, i] = R[..., j, j] = c; R[..., i, j] = -s; R[..., j, i] = s; return R
class Motion:
    def __init__(m, path):
        t = open(path).read().split('MOTION'); m.names, m.par, off, ch, st, end = [], [], [], [], [], False
        for l in t[0].splitlines():
            a = l.split()
            if not a: continue
            if a[0] in ('ROOT', 'JOINT'): m.names.append(a[1]); m.par.append(st[-1] if st else -1); off.append(None); ch.append([]); cur = len(off) - 1
            elif a[0] == 'End': end = True
            elif a[0] == '{': st.append(-9 if end else cur)
            elif a[0] == '}':
                if st.pop() == -9: end = False
            elif a[0] == 'OFFSET' and not end: off[cur] = [float(x) for x in a[1:4]]
            elif a[0] == 'CHANNELS': ch[cur] = a[2:]
        l = t[1].split('\n'); m.dt = float(l[2].split()[-1]); D = np.array([[float(x) for x in q.split()] for q in l[3:] if q.strip()]); n = len(D); m.off = np.array(off) * U; J = len(off); m.R = np.zeros((n, J, 3, 3)); m.p = np.zeros((n, J, 3)); c = 0
        for j in range(J):
            R = np.broadcast_to(np.eye(3), (n, 3, 3)); T = np.broadcast_to(m.off[j], (n, 3)).copy()
            for k in ch[j]:
                if k.endswith('position'): T[:, 'XYZ'.index(k[0])] = D[:, c] * U
                else: R = R @ rot('XYZ'.index(k[0]), D[:, c])
                c += 1
            q = m.par[j]
            if q < 0: m.R[:, j], m.p[:, j] = R, T
            else: m.R[:, j] = m.R[:, q] @ R; m.p[:, j] = m.p[:, q] + np.einsum('nij,nj->ni', m.R[:, q], T)
        m.n = n; m.i = {a: k for k, a in enumerate(m.names)}
        # x ahead, y left, z up
        P = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); m.p = m.p @ P.T; m.R = P @ m.R @ P.T
    def pos(m, a): return m.p[:, m.i[a]]
    def rotn(m, a): return m.R[:, m.i[a]]
def smooth(x, s):
    if s <= 0: return x
    k = np.exp(-.5 * (np.arange(-int(3 * s) - 1, int(3 * s) + 2) / s) ** 2); k /= k.sum(); h = len(k) // 2; y = np.concatenate([np.repeat(x[:1], h, 0), x, np.repeat(x[-1:], h, 0)]); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, y)
def strides(m, lo=1, hi=None):
    """[(left strike, right strike, next left strike)] and the heading of each, by the farthest reach of each foot ahead of the hips (Zeni 2008)"""
    f = 1 / m.dt; hip = smooth(m.pos('Hips')[:], .04 * f); v = np.gradient(smooth(hip, .25 * f)[:, :2], axis=0) * f; sp = np.linalg.norm(v, axis=1); d = v / np.maximum(sp, 1e-6)[:, None]; hs = {}
    for s in ('Left', 'Right'):
        r = ((m.pos(s + 'Foot') - hip)[:, :2] * d).sum(1); r = smooth(r, .02 * f); w = int(.22 * f); hs[s] = [k for k in range(max(lo, 1), (hi or m.n) - 1) if r[k] == r[max(1, k - w):k + w + 1].max() and r[k] > .12 and sp[k] > .3]
    out = []
    for a, b in zip(hs['Left'], hs['Left'][1:]):
        q = [k for k in hs['Right'] if a < k < b]
        if len(q) == 1 and .35 * f < b - a < 2.2 * f: out.append((a, q[0], b))
    return out, sp, d
if __name__ == '__main__':
    import sys, os
    for p in sys.argv[1:]:
        m = Motion(p); S, sp, d = strides(m); leg = np.linalg.norm(m.off[m.i['LeftLeg']]) + np.linalg.norm(m.off[m.i['LeftFoot']]); f = 1 / m.dt; o = []
        for a, b, c in S: L = np.linalg.norm((m.pos('Hips')[c] - m.pos('Hips')[a])[:2]); o.append((L / (c - a) * f, L, (b - a) / (c - a), np.degrees(np.arccos(np.clip((d[a] * d[c]).sum(), -1, 1)))))
        o = np.array(o).reshape(-1, 4); ok = o[:, 3] < 12; face = np.einsum('nij,j->ni', m.rotn('Hips'), [1, 0, 0])[:, :2]; an = np.degrees(np.median([np.arctan2(face[a, 1] * d[a, 0] - face[a, 0] * d[a, 1], (face[a] * d[a]).sum()) for a, _, _ in S])) if S else 0
        print('%-8s %5.1fs leg %.2f strides %2d straight %2d  v %s  L %s  half %.2f  facing %4.0f' % (os.path.basename(p)[:-4], m.n * m.dt, leg, len(o), ok.sum(), np.round(o[ok, 0].mean() if ok.any() else 0, 2), np.round(o[ok, 1].mean() if ok.any() else 0, 2), o[ok, 2].mean() if ok.any() else 0, an))
