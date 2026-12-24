"""Brings the body from the pose of the base mesh (arms spread) into the one all clothes are made in and all bones are bound in: standing easily, arms hanging, elbows a little bent, feet under the hips.
usage: pose.py base.npz OUT.npz      also a module: bound(path) and posed(d, points, weights)"""
import sys, numpy as np
from skeleton import *
def axis(a, d): a = np.array(a, float); a /= np.linalg.norm(a); c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def turn(a, b):
    """the shortest rotation that brings direction a to b"""
    a = a / np.linalg.norm(a); b = np.array(b, float) / np.linalg.norm(b); v = np.cross(a, b); return axis(v, np.degrees(np.arctan2(np.linalg.norm(v), a @ b))) if np.linalg.norm(v) > 1e-7 else np.eye(3)
def fk(H, G):
    """G: world rotation of each bone against the pose H -> positions of the bones"""
    P = H.copy()
    for b, p in enumerate(PARENT):
        if p >= 0: P[b] = P[p] + G[p] @ (H[b] - H[p])
    return P
def skin(H, P, G, w, v): return sum(w[:, b:b + 1] * ((v - H[b]) @ G[b].T + P[b]) for b in range(len(H)) if w[:, b].any())
def neutral(H):
    G = np.repeat(np.eye(3)[None], len(H), 0); kids = lambda b: [i for i in range(len(H)) if PARENT[i] == b]
    def spread(b, R):
        G[b] = R
        for c in kids(b): spread(c, R)
    for s, y in (('_l', 1), ('_r', -1)):
        i = lambda n: ID[n + s]; spread(i('clavicle'), axis([1, 0, 0], -5 * y)); U = turn(H[i('lowerarm')] - H[i('upperarm')], [-.03, .185 * y, -.98]); spread(i('upperarm'), U); L = turn(U @ (H[i('hand')] - H[i('lowerarm')]), [.27, .045 * y, -.96]) @ U; spread(i('lowerarm'), L); spread(i('hand'), turn(L @ (H[i('finger_01')] - H[i('hand')]), [.17, -.03 * y, -.98]) @ L)
        a = turn(H[i('foot')] - H[i('thigh')], [.005, -.012 * y, -1]); spread(i('thigh'), a); f = H[i('ball')] - H[i('foot')]; spread(i('foot'), axis([0, 0, 1], (6 * y) - np.degrees(np.arctan2(f[1], f[0]))))
    return G
def together(b, much=.8):
    """the spread fingers of the base mesh brought side by side, each turned in the plane of the palm"""
    B = list(b['bones']); h, v, w = b['head'].copy(), b['v'].copy(), b['w']
    for s in ('_l', '_r'):
        at = lambda f, k: b['head'][B.index('%s_0%d%s' % (f, k, s))]; m = at('middle', 3) - at('middle', 1); n = np.cross(m, at('index', 1) - at('pinky', 1)); n /= np.linalg.norm(n); m -= n * (m @ n); m /= np.linalg.norm(m)
        for f in ('index', 'ring', 'pinky'):
            d = at(f, 3) - at(f, 1); d -= n * (d @ n); a = np.degrees(np.arctan2(np.cross(d, m) @ n, d @ m)); R = axis(n, a * much); o = at(f, 1); ids = [B.index('%s_0%d%s' % (f, k, s)) for k in (1, 2, 3)]; k = w[:, ids].sum(1)[:, None]; v += k * ((b['v'] - o) @ R.T + o - b['v'])
            for i in ids[1:]: h[i] = (b['head'][i] - o) @ R.T + o
    return dict(b, v=v, head=h)
def bound(path):
    b = together(dict(np.load(path))); H, W = reduce(list(b['bones']), b['head'], b['w'], b['v'], b['eye']); G = neutral(H); P = fk(H, G); d = P[[ID['foot_l'], ID['foot_r']], 0].mean() + .045; v = skin(H, P, G, W, b['v'])
    body = np.unique(b['f'][b['g'] == list(b['groups']).index('body')][..., 0]); body = body[body >= 0]; z = v[body, 2].min(); off = np.array([-d, 0, -z]); return dict(b, H0=H, G=G, P0=P, off=off, joints=P + off, W=W, vp=v + off)
def posed(d, v, w):
    """something fitted to the base mesh, with weights of the 53-bone rig"""
    _, W = reduce(list(d['bones']), d['head'], w, v, d['eye']); return skin(d['H0'], d['P0'], d['G'], W, v) + d['off'], W
if __name__ == '__main__':
    d = bound(sys.argv[1]); np.savez_compressed(sys.argv[2], v=d['vp'], f=d['f'], g=d['g'], groups=d['groups'], vt=d['vt'], w=d['W'], joints=d['joints'], bones=BONES, parent=PARENT)
    for n in ('pelvis', 'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'neck_01', 'head', 'eye_l'): print('%-11s %s' % (n, np.round(d['joints'][ID[n]], 3)))
