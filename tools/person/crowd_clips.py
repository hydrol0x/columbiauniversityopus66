#!/usr/bin/env python3
"""What only passers-by do: stand and wait, listen, talk, sit; and arms that hold something, which the engine lays over any other clip (their other bones are those of the standing one).
usage: crowd_clips.py body.npz BVHDIR OUT.bin      CMU takes as for motion.py: 18_08 19_08 113_21 13_04 14_32 114_05 82_08"""
import sys, numpy as np
import motion as M; from motion import *; from bvh import Motion, smooth
UP = [ID['clavicle' + s] for s in ('_l', '_r')]
def loop(path, a, b, n, blend):
    m = Motion(path); G, P, k = retarget(m); f = 1 / m.dt; t = np.linspace(a * f, (b - blend) * f, n, endpoint=False); L = (b - blend - a) * f; ease = np.clip(1 - np.arange(n) / n * L / (blend * f), 0, 1); ease = ease * ease * (3 - 2 * ease)
    def at(x): x = smooth(x.reshape(len(x), -1), .05 * f).reshape(x.shape); i = lambda u: x[np.minimum(np.round(u).astype(int), len(x) - 1)]; e = ease.reshape((-1,) + (1,) * (x.ndim - 1)); return i(t) * (1 - e) + i(t + L) * e
    G = ortho(at(G)); P = {q: at(x) for q, x in P.items()}; face = np.arctan2(G[:, 0, 1, 0], G[:, 0, 0, 0]).mean(); Z = axis([0, 0, 1], -np.degrees(face)); return Z @ G, {q: x @ Z.T for q, x in P.items()}, b - blend - a
def upright(G, head=0, back=None):
    """the leaning of the actors' marker sets out of the trunk: its mean pose becomes ours, what moves about it stays. back: degrees by which pelvis .. chest lean on the average"""
    for b, w in zip(('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'), back or (2, 0, 1, 2.5, 7, head)): i = ID[b]; G[:, i] = G[:, i] @ ortho(G[:, i].mean(0)).T @ axis([0, 1, 0], w)
def calmhead(G, much=.5):      # the actors nod and tilt more than somebody who only waits
    for b in ('neck_01', 'head'): i = ID[b]; L = np.swapaxes(G[:, ID['spine_03']], 1, 2) @ G[:, i]; R = ortho(L.mean(0)); G[:, i] = G[:, ID['spine_03']] @ ortho(R + much * (L - R))
def shoulders(G):
    for i in UP: R = ortho(G[:, i].mean(0)); G[:, i] = G[:, ID['spine_03']] @ ortho(np.eye(3) + .5 * (R.T @ G[:, i] - np.eye(3)))
def lens(): H = M.rig.H; return np.linalg.norm(H[ID['calf_l']] - H[ID['thigh_l']]), np.linalg.norm(H[ID['foot_l']] - H[ID['calf_l']])
def standing(name, path, a, b, n=110, blend=1.6, sway=1., feet=((.04, .11, 10), (-.02, -.11, -14)), curl=1.):
    G, P, sec = loop(path, a, b, n, blend); H = M.rig.H; hip = P['hip'] - (P['foot_l'] + P['foot_r']).mean(0) / 2; pel = (hip - hip.mean(0)) * [sway, sway, .5]; upright(G); calmhead(G); shoulders(G); l1, l2 = lens(); A = {}; r = []
    for s, (x, y, yaw) in zip(('_l', '_r'), feet): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis([0, 0, 1], yaw); A[s] = np.array([x + H[0, 0] - .02, y, H[ID['foot_l'], 2]]) * np.ones((n, 3))
    for s in A: th = np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel; q = A[s] - H[0] * [1, 1, 0] - th; r.append(A[s][:, 2] + np.sqrt(((l1 + l2) * .9985) ** 2 - q[:, 0] ** 2 - q[:, 1] ** 2) - th[:, 2])
    pel[:, 2] += np.minimum(*r); legs(G, pel, {s: A[s] - H[0] * [1, 1, 0] for s in A}, l1, l2); dress(G, curl); return pack(name, G, pel, 0, 0, sec, [1])
def sitting(name, path, a, b, seat, ahead, n=110, blend=1.2, back=None, wide=.13, curl=.8, over=.105):
    """the origin is on the seat, under the hips; the soles are `seat` below it and `ahead` of it, one a little more than the other"""
    G, P, sec = loop(path, a, b, n, blend); H = M.rig.H; pel = (P['hip'] - P['hip'].mean(0)) * .5; pel[:, 2] += over; upright(G, 6, back or (-6, 4, 10, 12, 14, 8)); shoulders(G); l1, l2 = lens(); A = {}
    for s, x, y, yaw in (('_l', ahead, wide, 9), ('_r', ahead + .07, -wide, -12)): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis([0, 0, 1], yaw); A[s] = np.array([x, y, H[ID['foot_l'], 2] - seat]) * np.ones((n, 3))
    legs(G, pel, A, l1, l2, .3); dress(G, curl); return pack(name, G, pel, 0, 0, sec, [1])
def hold(name, base, wrist, elbow, f, palm, curl, clav=(0, 0)):
    """the right arm: its wrist at a point of the standing body, the elbow towards a direction, fingers along f, the palm looking to `palm`"""
    H = M.rig.H; G = base['G'].copy(); n = len(G); pel = base['pel']; c, u, l, h = (ID[b + '_r'] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); S3 = G[:, ID['spine_03']]; G[:, c] = S3 @ axis([1, 0, 0], clav[0]) @ axis([0, 0, 1], clav[1])
    P = np.stack([fk(H + (pel[k] - H[0] * [0, 0, 1]) * 1, G[k]) for k in range(n)]); m3 = ID['spine_03']; r3 = H[m3]; off = np.array(wrist, float) - r3; W = P[:, m3] + np.einsum('kij,j->ki', S3, off); L1 = np.linalg.norm(H[l] - H[u]); L2 = np.linalg.norm(H[h] - H[l]); el, wr = two(P[:, u], W, L1, L2, np.einsum('kij,j->ki', S3, elbow))
    G[:, u] = np.stack([turn(H[l] - H[u], el[k] - P[k, u]) for k in range(n)]); G[:, l] = np.stack([turn(G[k, u] @ (H[h] - H[l]), wr[k] - el[k]) @ G[k, u] for k in range(n)]); f0 = H[ID['finger_01_r']] - H[h]; f, palm = np.array(f, float), np.array(palm, float); R = basis(f, palm) @ basis(f0, np.array([0, 1., 0])).T; G[:, h] = S3 @ R; dress(G, curl)
    return pack(name, G, pel, 0, 0, base['sec'], [1])
def main():
    M.rig = Rig(sys.argv[1]); B = sys.argv[2] + '/'; out = []
    out.append(standing('wait', B + '113_21.bvh', 1.5, 10.6, 96)); out.append(standing('listen', B + '18_08.bvh', .5, 9.4, 96, feet=((.02, .12, 12), (0, -.11, -8)))); out.append(standing('talk', B + '19_08.bvh', 10.3, 17.2, 150, feet=((0, .12, 8), (.05, -.12, -12))))
    for nm, seat, ahead in (('bench', .45, .42), ('step', .31, .58)): out.append(sitting('sit_' + nm + '_a', B + '13_04.bvh', 31.5, 39, seat, ahead, back=(-2, 10, 18, 22, 14, 4))); out.append(sitting('sit_' + nm + '_b', B + '14_32.bvh', 13., 16., seat, ahead + .03, n=60, blend=.8)); out.append(sitting('sit_' + nm + '_c', B + '114_05.bvh', 1., 6.2, seat, ahead - .04, wide=.10, back=(-12, -4, 2, 4, 8, 4)))
    keep = {}; old = M.pack
    def tap(name, G, pel, *a, **k): keep.update(G=G.copy(), pel=pel.copy()); return old(name, G, pel, *a, **k)
    M.pack = tap; b = M.stand('idle', B + '82_08.bvh', .2, 7.8, n=24); M.pack = old; base = dict(keep, sec=b['sec'])
    out.append(hold('arm_phone', base, (.27, -.07, 1.17), (-.25, -.55, -1), (.62, .50, .52), (-.62, .05, .78), 2.2)); out.append(hold('arm_call', base, (.055, -.165, 1.485), (.35, -.75, -.7), (.05, .16, 1), (.1, 1, -.1), 2.0, (0, 0)))
    out.append(hold('arm_cup', base, (.25, -.19, 1.10), (-.35, -.35, -1), (.92, .30, .16), (-.2, 1, 0), 3.0)); out.append(hold('arm_umbrella', base, (.20, -.15, 1.16), (-.25, -.45, -1), (.80, .55, .10), (-.45, .85, 0), 4.2)); out.append(hold('arm_strap', base, (.13, -.155, 1.23), (-.35, -.6, -1), (-.10, .55, .85), (-1, -.2, 0), 4.0))
    for c in out: P, G = fkc(c, 0); print('%-14s %.1f s, %3d keys, hips at %.2f, feet %s, hand %s, elbow %s' % (c['name'], c['sec'], len(c['q']), P[0][2], np.round(P[ID['foot_l']], 2), np.round(P[ID['hand_r']], 2), np.round(P[ID['lowerarm_r']], 2)))
    write(sys.argv[3], out)
if __name__ == '__main__': main()
