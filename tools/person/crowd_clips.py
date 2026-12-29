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
    for b, k in (('neck_01', .5), ('head', .75)):      # and hold the head level: most of its roll goes
        i = ID[b]; f = G[:, i, :, 0]; a = -k * np.arcsin(np.clip(G[:, i, 2, 1], -1, 1)); G[:, i] = np.stack([axis(f[j], np.degrees(a[j])) @ G[j, i] for j in range(len(G))])
def shoulders(G):
    for i in UP: R = ortho(G[:, i].mean(0)); G[:, i] = G[:, ID['spine_03']] @ ortho(np.eye(3) + .5 * (R.T @ G[:, i] - np.eye(3)))
def lens(): H = M.rig.H; return np.linalg.norm(H[ID['calf_l']] - H[ID['thigh_l']]), np.linalg.norm(H[ID['foot_l']] - H[ID['calf_l']])
def arm(G, pel, s, wrist, elbow, f, palm, world=False, clav=(0, 0)):
    """one arm: the wrist at a point (of the standing body, or world: of the clip), the elbow towards a direction, fingers along f, the palm looking to `palm`; one value or one for each key"""
    H = M.rig.H; n = len(G); c, u, l, h = (ID[b + s] for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')); sg = 1 if s == '_l' else -1; S3 = G[:, ID['spine_03']]; m3 = ID['spine_03']; G[:, c] = S3 @ axis([1, 0, 0], clav[0] * sg) @ axis([0, 0, 1], clav[1] * sg); P = np.stack([fk(H + (pel[k] - H[0] * [0, 0, 1]), G[k]) for k in range(n)]); E = np.broadcast_to(np.array(elbow, float), (n, 3)); turned = lambda v: E if world else np.einsum('kij,kj->ki', S3, v)
    W = np.broadcast_to(np.array(wrist, float), (n, 3)); W = W if world else P[:, m3] + np.einsum('kij,kj->ki', S3, W - H[m3]); el, wr = two(P[:, u], W, np.linalg.norm(H[l] - H[u]), np.linalg.norm(H[h] - H[l]), turned(E)); G[:, u] = np.stack([turn(H[l] - H[u], el[k] - P[k, u]) for k in range(n)]); G[:, l] = np.stack([turn(G[k, u] @ (H[h] - H[l]), wr[k] - el[k]) @ G[k, u] for k in range(n)])
    R = basis(np.array(f, float), np.array(palm, float)) @ basis(H[ID['finger_01' + s]] - H[h], np.array([0, -1. * sg, 0])).T; G[:, h] = R if world else S3 @ R
def leg(G, pel, s, ankle, knee, toes):
    """one leg: the ankle at a point of the clip, the knee towards a direction, the foot turned by the matrix toes"""
    H = M.rig.H; i, k_, a = (ID[b + s] for b in ('thigh', 'calf', 'foot')); n = len(G); l1, l2 = lens(); th = np.einsum('kij,j->ki', G[:, 0], H[i] - H[0]) + pel; fw = np.broadcast_to(np.array(knee, float), (n, 3)); kn, an = two(th, np.broadcast_to(np.array(ankle, float) - H[0] * [1, 1, 0], (n, 3)), l1, l2, fw); ahead = fw
    for q, x, e, v0, v1 in ((i, th, kn, H[i], H[k_]), (k_, kn, an, H[k_], H[a])): G[:, q] = basis(x - e, ahead) @ basis(v0 - v1, np.array([1., 0, 0])).T
    G[:, a] = G[:, ID['ball' + s]] = toes
def ease_(G, pel, side, much=.032, tilt=3.4):      # the weight on one leg: that hip out and up, the chest upright again above it
    pel[:, 1] += side * much; G[:, 0] = axis([1, 0, 0], side * tilt) @ G[:, 0]
    for b, k in (('spine_01', .25), ('spine_02', -.25), ('spine_03', -.35)): G[:, ID[b]] = axis([1, 0, 0], side * tilt * k) @ G[:, ID[b]]
FOLDED = lambda G, pel: (arm(G, pel, '_r', (.205, .050, 1.165), (-.15, -.75, -.65), (-.05, .97, .22), (-1, 0, .1)), arm(G, pel, '_l', (.245, -.015, 1.185), (-.15, .75, -.65), (-.35, -.90, .12), (-.9, .35, -.1)))
POCKETS = lambda G, pel: [arm(G, pel, s, (.035, sg * .195, .895), (-.8, sg * .6, -.1), (.16, -sg * .30, -.94), (-.25, -sg, -.1)) for s, sg in (('_l', 1), ('_r', -1))]
def standing(name, path, a, b, n=110, blend=1.6, sway=1., feet=((.04, .11, 10), (-.02, -.11, -14)), curl=1., side=0, arms=None):
    G, P, sec = loop(path, a, b, n, blend); H = M.rig.H; hip = P['hip'] - (P['foot_l'] + P['foot_r']).mean(0) / 2; pel = (hip - hip.mean(0)) * [sway, sway, .5]; upright(G); calmhead(G); shoulders(G); l1, l2 = lens(); A = {}; r = []; ease_(G, pel, side) if side else None
    for s, (x, y, yaw) in zip(('_l', '_r'), feet): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis([0, 0, 1], yaw); A[s] = np.array([x + H[0, 0] - .02, y, H[ID['foot_l'], 2]]) * np.ones((n, 3))
    for s in A: th = np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel; q = A[s] - H[0] * [1, 1, 0] - th; r.append(A[s][:, 2] + np.sqrt(((l1 + l2) * .9985) ** 2 - q[:, 0] ** 2 - q[:, 1] ** 2) - th[:, 2])
    pel[:, 2] += np.minimum(*r); legs(G, pel, {s: A[s] - H[0] * [1, 1, 0] for s in A}, l1, l2); arms(G, pel) if arms else None; dress(G, curl); return pack(name, G, pel, 0, 0, sec, [1])
def sitting(name, path, a, b, seat, ahead, n=110, blend=1.2, back=None, wide=.13, curl=.8, over=.105, more=None):
    """the origin is on the seat, under the hips; the soles are `seat` below it and `ahead` of it, one a little more than the other"""
    G, P, sec = loop(path, a, b, n, blend); H = M.rig.H; pel = (P['hip'] - P['hip'].mean(0)) * .5; pel[:, 2] += over; upright(G, 6, back or (-6, 4, 10, 12, 14, 8)); shoulders(G); l1, l2 = lens(); A = {}
    for s, x, y, yaw in (('_l', ahead, wide, 9), ('_r', ahead + .07, -wide, -12)): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis([0, 0, 1], yaw); A[s] = np.array([x, y, H[ID['foot_l'], 2] - seat]) * np.ones((n, 3))
    legs(G, pel, A, l1, l2, .3); more(G, pel) if more else None; dress(G, curl); return pack(name, G, pel, 0, 0, sec, [1])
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
    out.append(standing('wait_lean', B + '113_21.bvh', 1.5, 10.6, 96, feet=((0, .085, 8), (.09, -.125, -26)), side=1)); out.append(standing('wait_pockets', B + '113_21.bvh', 1.5, 10.6, 96, feet=((.07, .15, 24), (0, -.075, -6)), side=-1, arms=POCKETS)); out.append(standing('listen_folded', B + '18_08.bvh', .5, 9.4, 96, feet=((.09, .15, 26), (0, -.08, -8)), side=-1, arms=FOLDED)); out.append(standing('talk_lean', B + '19_08.bvh', 10.3, 17.2, 150, feet=((0, .08, 8), (.10, -.15, -24)), side=1))
    # a leg over the other on a bench; hands in the lap
    def over(G, pel): leg(G, pel, '_r', (.60, .13, -.115), (.55, .30, 1), axis([0, 0, 1], 14) @ axis([0, 1, 0], 28)); arm(G, pel, '_r', (.25, .015, .245), (-.5, -.8, -.2), (.35, .93, -.1), (0, 0, -1), True); arm(G, pel, '_l', (.27, .095, .265), (-.5, .8, -.2), (.35, -.93, -.05), (0, 0, -1), True)
    out.append(sitting('sit_bench_d', B + '13_04.bvh', 31.5, 39, .45, .40, back=(-4, 6, 12, 14, 10, 4), more=over))
    # elbows on the knees, on the steps
    def knees(G, pel): arm(G, pel, '_r', (.52, -.045, .24), (-.6, -.5, -1), (.55, .75, -.3), (.1, -.2, -1), True); arm(G, pel, '_l', (.50, .055, .25), (-.6, .5, -1), (.55, -.75, -.3), (.1, .2, -1), True)
    out.append(sitting('sit_step_d', B + '13_04.bvh', 31.5, 39, .31, .52, back=(6, 20, 30, 34, 18, 2), more=knees))
    # on the grass: leaning back on both hands with the legs out; with crossed legs; the arms round the knees; on the back with a knee up
    F = lambda yaw, up: axis([0, 0, 1], yaw) @ axis([0, 1, 0], -up)
    def back(G, pel): leg(G, pel, '_l', (.86, .10, .085), (.2, .1, 1), F(14, 52)); leg(G, pel, '_r', (.80, .015, .150), (.2, -.1, 1), F(-10, 56)); [arm(G, pel, s, (-.36, sg * .22, .075), (-1, sg * .4, .1), (-.75, sg * .6, -.12), (0, 0, -1), True, (4, 0)) for s, sg in (('_l', 1), ('_r', -1))]
    def tailor(G, pel): leg(G, pel, '_l', (.27, -.10, .075), (.35, 1, .30), F(-70, 20) @ axis([1, 0, 0], 50)); leg(G, pel, '_r', (.38, .10, .080), (.35, -1, .30), F(70, 20) @ axis([1, 0, 0], -50)); [arm(G, pel, s, (.30, sg * .20, .235), (-.6, sg, -.3), (.85, -sg * .4, -.2), (0, 0, -1), True) for s, sg in (('_l', 1), ('_r', -1))]
    def hug(G, pel): leg(G, pel, '_l', (.44, .10, .085), (.6, .1, 1), F(8, 0)); leg(G, pel, '_r', (.47, -.10, .085), (.6, -.1, 1), F(-8, 0)); arm(G, pel, '_r', (.475, -.055, .335), (-.4, -1, -.3), (.15, .98, -.1), (-1, 0, 0), True); arm(G, pel, '_l', (.50, .045, .315), (-.4, 1, -.3), (.1, -.98, -.1), (-1, 0, 0), True)
    for nm, a_, b_, bk, fn in (('lawn_a', 31.5, 39, (-20, -26, -22, -12, 4, 2), back), ('lawn_b', 31.5, 39, (-4, 10, 18, 22, 14, 4), tailor), ('lawn_c', 31.5, 39, (0, 18, 28, 34, 18, 4), hug)): out.append(sitting(nm, B + '13_04.bvh', a_, b_, .0, .5, back=bk, more=fn))
    def lying(name, path, a, b, n=96):
        G, P, sec = loop(path, a, b, n, 1.2); H = M.rig.H; pel = np.zeros((n, 3)); pel[:, 2] = .125; upright(G, 0, (0, 0, 0, 0, 0, 0)); calmhead(G, .35); shoulders(G); E = lambda b, d: G.__setitem__((slice(None), ID[b]), axis([0, 1, 0], d) @ (np.eye(3) + .3 * (G[:, ID[b]] - np.eye(3))))
        for b, d in (('pelvis', -86), ('spine_01', -88), ('spine_02', -86), ('spine_03', -82), ('neck_01', -66), ('head', -58)): E(b, d)
        G = ortho(G)
        for s in UP: G[:, s] = G[:, ID['spine_03']]
        leg(G, pel, '_l', (.90, .13, .085), (.1, .15, 1), F(24, 62)); leg(G, pel, '_r', (.50, -.12, .085), (.3, -.05, 1), F(-8, 0)); arm(G, pel, '_l', (-.80, .11, .070), (.1, 1, .05), (-.2, -.97, .05), (0, 0, 1), True, (18, 0)); arm(G, pel, '_r', (-.215, -.05, .275), (.3, -1, -.5), (.2, .97, .05), (0, 0, -1), True); dress(G, .7); return pack(name, G, pel, 0, 0, sec, [1])
    out.append(lying('lie_a', B + '113_21.bvh', 1.5, 10.6))
    keep = {}; old = M.pack
    def tap(name, G, pel, *a, **k): keep.update(G=G.copy(), pel=pel.copy()); return old(name, G, pel, *a, **k)
    M.pack = tap; b = M.stand('idle', B + '82_08.bvh', .2, 7.8, n=24); M.pack = old; base = dict(keep, sec=b['sec'])
    out.append(hold('arm_phone', base, (.27, -.07, 1.17), (-.25, -.55, -1), (.62, .50, .52), (-.62, .05, .78), 2.2)); out.append(hold('arm_call', base, (.073, -.150, 1.504), (.35, -.75, -.7), (-.42, .15, 1), (.1, 1, -.1), 2.0, (0, 0)))
    out.append(hold('arm_cup', base, (.25, -.19, 1.10), (-.35, -.35, -1), (.92, .30, .16), (-.2, 1, 0), 3.0)); out.append(hold('arm_umbrella', base, (.185, -.135, 1.27), (-.15, -.60, -1), (.80, .55, .10), (-.45, .85, 0), 4.2)); out.append(hold('arm_lead', base, (.13, -.29, .97), (-.75, -.45, -.5), (.72, .06, -.68), (.05, 1, .05), 3.2)); out.append(hold('arm_strap', base, (.13, -.155, 1.23), (-.35, -.6, -1), (-.10, .55, .85), (-1, -.2, 0), 4.0)); out.append(hold('arm_bike', base, (.33, -.225, 1.035), (-.5, -.5, -1), (.90, .04, -.32), (-.32, 0, -.95), 4.0)); out.append(hold('arm_case', base, (-.13, -.285, .885), (-1, -.3, 0), (-.35, .0, -.94), (-.35, .93, .13), 4.0))
    for c in out: P, G = fkc(c, 0); print('%-14s %.1f s, %3d keys, hips at %.2f, feet %s, hand %s, elbow %s' % (c['name'], c['sec'], len(c['q']), P[0][2], np.round(P[ID['foot_l']], 2), np.round(P[ID['hand_r']], 2), np.round(P[ID['lowerarm_r']], 2)))
    write(sys.argv[3], out)
if __name__ == '__main__': main()
