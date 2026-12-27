#!/usr/bin/env python3
"""CMU motion capture -> loops for the walker. Every stride of the chosen takes is brought to one length (left heel down at 0, right heel at .5), put on our bones, averaged, and its planted feet are held still.
usage: motion.py body.npz BVHDIR OUT.bin [--report]"""
import sys, os, struct, glob, numpy as np
from skeleton import *; from pose import turn, axis, fk; from bvh import Motion, strides, smooth
K = 48; SOLE = .022
MAP = {'pelvis': 'Hips', 'spine_01': 'LowerBack', 'spine_02': 'Spine', 'spine_03': 'Spine1', 'neck_01': 'Neck1', 'head': 'Head'}
for s, S_ in (('_l', 'Left'), ('_r', 'Right')): MAP.update({'clavicle' + s: S_ + 'Shoulder', 'upperarm' + s: S_ + 'Arm', 'lowerarm' + s: S_ + 'ForeArm', 'hand' + s: S_ + 'Hand', 'thigh' + s: S_ + 'UpLeg', 'calf' + s: S_ + 'Leg', 'foot' + s: S_ + 'Foot', 'ball' + s: S_ + 'ToeBase'})
CH = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'thigh': 'calf', 'calf': 'foot'}
def ortho(R):
    u, _, v = np.linalg.svd(R); d = np.sign(np.linalg.det(u @ v)); u = u.copy(); u[..., :, 2] *= d[..., None]; return u @ v
def quat(R):
    q = np.zeros(R.shape[:-2] + (4,)); t = R[..., 0, 0] + R[..., 1, 1] + R[..., 2, 2]; K_ = np.stack([np.stack([R[..., 0, 0] - R[..., 1, 1] - R[..., 2, 2], R[..., 0, 1] + R[..., 1, 0], R[..., 0, 2] + R[..., 2, 0], R[..., 2, 1] - R[..., 1, 2]], -1), np.stack([R[..., 0, 1] + R[..., 1, 0], R[..., 1, 1] - R[..., 0, 0] - R[..., 2, 2], R[..., 1, 2] + R[..., 2, 1], R[..., 0, 2] - R[..., 2, 0]], -1), np.stack([R[..., 0, 2] + R[..., 2, 0], R[..., 1, 2] + R[..., 2, 1], R[..., 2, 2] - R[..., 0, 0] - R[..., 1, 1], R[..., 1, 0] - R[..., 0, 1]], -1), np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1], t], -1)], -2) / 3
    return np.linalg.eigh(K_)[1][..., -1]      # x y z w
def aa(ax, d): ax = np.asarray(ax, float); return np.stack([axis(ax, x) for x in np.atleast_1d(d)])
class Rig:
    def __init__(r, path):
        d = np.load(path); r.H = d['joints'].copy(); r.H[:, 2] += SOLE; r.leg = np.linalg.norm(r.H[ID['calf_l']] - r.H[ID['thigh_l']]) + np.linalg.norm(r.H[ID['foot_l']] - r.H[ID['calf_l']])
rig = None
def retarget(m):
    """world rotations of our driven bones and the place of the hips and ankles, all frames, in metres of our body"""
    H = rig.H; T = m.p[0]; n = m.n; G = np.repeat(np.repeat(np.eye(3)[None, None], n, 0), len(BONES), 1); leg = np.linalg.norm(m.off[m.i['LeftLeg']]) + np.linalg.norm(m.off[m.i['LeftFoot']]); k = rig.leg / leg
    for b, c in MAP.items():
        j = m.i[c]; D = m.R[:, j] @ m.R[0, j].T; s = b[-2:] if b[-2:] in ('_l', '_r') else ''; root = b[:-2] if s else b
        if root in CH: q = MAP[CH[root] + s]; A = turn(H[ID[CH[root] + s]] - H[ID[b]], T[m.i[q]] - T[j])
        elif root == 'hand': A = turn(H[ID['finger_01' + s]] - H[ID[b]], T[m.i[('Left' if s == '_l' else 'Right') + 'HandIndex1']] - T[j])
        elif root in ('foot', 'ball'): f = T[m.i[('Left' if s == '_l' else 'Right') + 'ToeBase']] - T[m.i[('Left' if s == '_l' else 'Right') + 'Foot']]; h = H[ID['ball' + s]] - H[ID['foot' + s]]; A = axis([0, 0, 1], np.degrees(np.arctan2(f[1], f[0]) - np.arctan2(h[1], h[0])))
        else: A = np.eye(3)
        G[:, ID[b]] = D @ A
    return G, {'hip': (m.pos('LeftUpLeg') + m.pos('RightUpLeg')) * k / 2, 'foot_l': m.pos('LeftFoot') * k, 'foot_r': m.pos('RightFoot') * k}, k
MIR = [ID[b[:-1] + {'l': 'r', 'r': 'l'}[b[-1]]] if b[-2:] in ('_l', '_r') else ID[b] for b in BONES]; F = np.diag([1, -1, 1.])
def cyc(x, a, b, c):
    """a stride brought to K keys: a at 0, b at .5"""
    t = np.concatenate([np.linspace(a, b, K // 2, endpoint=False), np.linspace(b, c, K // 2, endpoint=False)]); i = np.floor(t).astype(int); f = (t - i).reshape((-1,) + (1,) * (x.ndim - 1)); return x[i] * (1 - f) + x[np.minimum(i + 1, len(x) - 1)] * f
def gather(paths, vmin=0, vmax=99, straight=10, backwards=False):
    out = []
    for p in paths:
        m = Motion(p); G, P, k = retarget(m); S, sp, d = strides(m)
        for mir in (0, 1):
            if mir: G2, P2 = F @ G[:, MIR] @ F, {q: P[(q[:-1] + {'l': 'r', 'r': 'l'}[q[-1]]) if q != 'hip' else q] @ F for q in P}; r, l = heel(m, 'Right'), heel(m, 'Left'); S_ = [(x, y, z) for x, z in zip(r, r[1:]) for y in l if x < y < z]      # strides that begin with the right foot
            else: G2, P2, S_ = G, P, S
            for a, b, c in S_:
                if c - a > 2.2 / m.dt: continue
                v = (P2['hip'][c] - P2['hip'][a])[:2]; L = np.linalg.norm(v); sec = (c - a) * m.dt; sp_ = L / sec; u = v / L; dd = d @ F[:2, :2] if mir else d
                if not vmin <= sp_ <= vmax or np.degrees(np.arccos(np.clip(dd[a] @ dd[c], -1, 1))) > straight: continue
                R = np.array([[u[0], u[1], 0], [-u[1], u[0], 0], [0, 0, 1]]); g = ortho(cyc(R @ G2, a, b, c)); tt = np.arange(K) / K; q = {n: cyc((x - P2['hip'][a] * [1, 1, 0]) @ R.T, a, b, c) for n, x in P2.items()}
                for n in q: q[n][:, 0] -= L * tt
                my = q['hip'][:, 1].mean()
                for n in q: q[n][:, 1] -= my
                out.append(dict(G=g, P=q, L=L, sec=sec, v=sp_, src=os.path.basename(p)[:-4]))
    return out
def heel(m, S_):
    f = 1 / m.dt; hip = smooth(m.pos('Hips')[:], .04 * f); v = np.gradient(smooth(hip, .25 * f)[:, :2], axis=0) * f; sp = np.linalg.norm(v, axis=1); d = v / np.maximum(sp, 1e-6)[:, None]; r = smooth(((m.pos(S_ + 'Foot') - hip)[:, :2] * d).sum(1), .02 * f); w = int(.22 * f); return [k for k in range(1, m.n - 1) if r[k] == r[max(1, k - w):k + w + 1].max() and r[k] > .12 and sp[k] > .3]
def two(hip, ankle, l1, l2, fwd):
    """knee and the directions of thigh and shin: hip and ankle given, the knee towards fwd"""
    d = ankle - hip; D = np.linalg.norm(d, axis=-1, keepdims=True); D2 = np.minimum(D, (l1 + l2) * .9995); u = d / D; a = (l1 * l1 - l2 * l2 + D2 * D2) / (2 * D2); h = np.sqrt(np.maximum(l1 * l1 - a * a, 0)); f = fwd - (fwd * u).sum(-1, keepdims=True) * u; f /= np.linalg.norm(f, axis=-1, keepdims=True); return hip + u * a + f * h, hip + u * D2
def basis(z, x): z = z / np.linalg.norm(z, axis=-1, keepdims=True); x = x - (x * z).sum(-1, keepdims=True) * z; x /= np.linalg.norm(x, axis=-1, keepdims=True); return np.stack([x, np.cross(z, x), z], -1)
def finish(C, name, to=None, bob=1, lean=0, armout=0, report=True, run=False, ahead=0):
    """average, planted feet, our legs solved again, fingers and twist -> local rotations"""
    H = rig.H; G = ortho(np.mean([c['G'] for c in C], 0)); P = {n: np.mean([c['P'][n] for c in C], 0) for n in C[0]['P']}; L = np.mean([c['L'] for c in C]); sec = np.mean([c['sec'] for c in C]); v = L / sec; ph = np.arange(K) / K; fast = 1
    if to: fast = to[0] / v; v, L = to; sec = L / v; P = {n: x * [1, 1, 1] for n, x in P.items()}
    # noise of the average away, a loop without a seam: keep the first harmonics
    def loop(x, n): f = np.fft.rfft(x, axis=0); f[n:] = 0; return np.fft.irfft(f, K, axis=0)
    G = ortho(loop(G, 11 if not run else 9)); P = {n: loop(x, 10) for n, x in P.items()}
    # hips look ahead on the average, the head level
    y = np.arctan2(G[:, 0, 1, 0], G[:, 0, 0, 0]).mean(); Z = axis([0, 0, 1], -np.degrees(y)); G[:, 0] = Z @ G[:, 0]
    for b in ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'):
        i = ID[b]
        if b in ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'): y = np.arctan2(G[:, i, 1, 0], G[:, i, 0, 0]).mean(); G[:, i] = axis([0, 0, 1], -np.degrees(y)) @ G[:, i]
    pit = lambda i: np.degrees(np.arcsin(np.clip(-G[:, i, 2, 0], -1, 1))); tilt = [round(pit(ID[b]).mean(), 1) for b in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')]
    want = np.interp(v, [0, 1.3, 1.9, 3, 4.5, 7], [0, 2, 3, 4, 6, 9]) + lean      # lean of the chest: people hold themselves nearly upright and lean into a run
    for b, share in (('pelvis', .55), ('spine_01', .7), ('spine_02', .85), ('spine_03', 1), ('neck_01', .5), ('head', .12)): i = ID[b]; G[:, i] = axis([0, 1, 0], want * share + (6 if b == 'neck_01' else 0) - pit(i).mean()) @ G[:, i]
    if not run:      # the shoulders turn against the hips: the mean of several people hides most of it
        for b, more in (('spine_02', .3), ('spine_03', .7)):
            i = ID[b]; y = np.degrees(np.arctan2(G[:, i, 1, 0], G[:, i, 0, 0])); G[:, i] = np.stack([axis([0, 0, 1], a) for a in more * (y - y.mean())]) @ G[:, i]
    # arms: the shoulders of the takes are not ours; hold the upper arms off the body and the swing as it was
    for s, sg in (('_l', 1), ('_r', -1)):
        for b in ('clavicle',): i = ID[b + s]; M = ortho(G[:, i].mean(0)); G[:, i] = G[:, ID['spine_03']] @ ortho(np.eye(3) + .5 * (M.T @ G[:, i] - np.eye(3)))
        for b, c in (('upperarm', 'lowerarm'),):
            i = ID[b + s]; dr = (H[ID[c + s]] - H[i]); dr /= np.linalg.norm(dr); d = G[:, i] @ dr; ab = np.degrees(np.arctan2(d[:, 1] * sg, -d[:, 2] + 1e-9)); w0 = (5 if run else 5.5) + armout; sh = w0 - ab.mean(); R = axis([1, 0, 0], sh * sg)
            for q in ('upperarm', 'lowerarm', 'hand'): G[:, ID[q + s]] = R @ G[:, ID[q + s]]
        if not run:      # how far the arm swings, and an elbow that stays bent a little and gives with the swing
            u, lo_, ha_ = (ID[q + s] for q in ('upperarm', 'lowerarm', 'hand')); side = lambda i, j: (lambda e: np.degrees(np.arctan2(e[:, 0], -e[:, 2])))(np.einsum('kij,j->ki', G[:, i], H[j] - H[i])); turn_ = lambda deg: np.stack([axis([0, 1, 0], -x) for x in deg])
            a_ = side(u, lo_); R = turn_((np.interp(v, [.9, 1.2, 1.85], [22, 28, 44]) / np.ptp(a_) - 1) * (a_ - a_.mean()))
            for q in (u, lo_, ha_): G[:, q] = R @ G[:, q]
            be = side(lo_, ha_) - side(u, lo_); R = turn_(np.interp(v, [.9, 1.85], [21, 25]) + np.clip(np.interp(v, [.9, 1.85], [10, 18]) / np.ptp(be), 0, 1) * (be - be.mean()) - be)
            for q in (lo_, ha_): G[:, q] = R @ G[:, q]
        if run: rel = np.swapaxes(G[:, ID['upperarm' + s]], 1, 2) @ G[:, ID['lowerarm' + s]]; new = G[:, ID['upperarm' + s]] @ slerp(rel, .80); G[:, ID['hand' + s]] = new @ np.swapaxes(G[:, ID['lowerarm' + s]], 1, 2) @ G[:, ID['hand' + s]]; G[:, ID['lowerarm' + s]] = new      # these runners carried their fists at the chin
    # legs: hips up and down as recorded, the ankles where they were, soles on the ground
    hipz = P['hip'][:, 2] - P['hip'][:, 2].mean(); pel = np.stack([(P['hip'][:, 0] - P['hip'][:, 0].mean()) * .9, P['hip'][:, 1] * .95, hipz * bob], -1); foot = {}; on = {}; ank0 = H[ID['foot_l'], 2]
    for s in ('_l', '_r'):
        A = P['foot' + s].copy(); A[:, 0] -= P['hip'][:, 0].mean(); A[:, 0] = A[:, 0] * fast ** .55 + .02 * (fast - 1); A[:, 2] = A[:, 2].min() + (A[:, 2] - A[:, 2].min()) * fast ** .35; i = ID['foot' + s]; t = ID['ball' + s]; mid = (ph - (0 if s == '_l' else .5)) % 1; duty = np.interp(v, [.5, 1.3, 2, 2.6, 3.2, 4.2, 6, 8], [.68, .62, .58, .40, .35, .30, .24, .21]); st = mid < duty; flat = (mid > duty * .28) & (mid < duty * .55); p0 = pit(i)[flat].mean(); G[:, i] = axis([0, 1, 0], -p0) @ G[:, i]; G[:, t] = axis([0, 1, 0], -pit(t)[flat].mean()) @ G[:, t]; yaw = np.degrees(np.arctan2(G[:, i, 1, 0], G[:, i, 0, 0]))[flat].mean(); 
        for q in (i, t): G[:, q] = axis([0, 0, 1], -yaw * .6) @ G[:, q]
        foot[s], on[s] = A, (mid, duty, st, flat)
    zf = np.mean([foot[s][on[s][3], 2].mean() for s in on]); off = {'heel': np.array([-.062, 0, -ank0]), 'ball': H[ID['ball_l']] - H[ID['foot_l']]}; off['ball'][1] = 0; off['ball'][2] = -ank0; toe = np.array([.075, 0, 0])
    for s in on:
        mid, duty, st, flat = on[s]; A = foot[s]; A[:, 2] += ank0 - zf; i = ID['foot' + s]; t = ID['ball' + s]; low = lambda A: np.stack([(A + G[:, i] @ off['heel'])[:, 2], (A + G[:, i] @ off['ball'])[:, 2], (A + G[:, i] @ off['ball'] + G[:, t] @ toe)[:, 2]], -1).min(1)
        z = low(A); w = np.clip(1 - np.minimum(np.abs(mid - duty / 2) - duty / 2, 1 - (mid - duty / 2) - duty / 2) / .06, 0, 1); A[:, 2] -= loop((z * w + np.minimum(z, 0) * (1 - w))[:, None], 14)[:, 0]; free = np.clip(np.minimum(mid - duty - .03, .97 - mid) / .06, 0, 1); A[:, 2] += loop((np.maximum(.022 - low(A), 0) * free)[:, None], 14)[:, 0]      # a sole that swings through keeps two centimetres off the ground
        # the planted point goes back at the speed of the walk, no faster and no slower: the ball of the foot, where the heel has left; the heel before the sole is down
        o = np.argsort(mid); ball = A + (G[:, i] @ off['ball']); hl = A + (G[:, i] @ off['heel']); tr = -v * mid * sec; x0 = np.median((ball[:, :2] - np.stack([tr, 0 * tr], -1))[flat], 0); gait = np.zeros((K, 2)); b_ = x0 + np.stack([tr, 0 * tr], -1) - ball[:, :2]; h_ = x0 - (off['ball'] - off['heel'])[:2] + np.stack([tr, 0 * tr], -1) - hl[:, :2]; e = np.clip(mid / (duty * .35), 0, 1)[:, None]; gait = h_ * (1 - e) + b_ * e; gait[~st] = 0; ends = gait[o][int(st.sum()) - 1], gait[o][0]; sw = np.clip((mid - duty) / (1 - duty), 0, 1)[:, None]; sm = sw * sw * (3 - 2 * sw); gait = np.where(st[:, None], gait, ends[0] * (1 - sm) + ends[1] * sm); A[:, :2] += gait; foot[s] = A
    # the height of the hips: the legs of the standing one must reach, nearly straight in the middle of a walking step
    l1 = np.linalg.norm(H[ID['calf_l']] - H[ID['thigh_l']]); l2 = np.linalg.norm(H[ID['foot_l']] - H[ID['calf_l']]); far = lambda knee: np.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * np.cos(np.radians(knee)))
    knee = lambda u: np.interp(u, *(([0, .2, .5, .72, .85, 1], [6, np.interp(v, [.8, 1.3, 2], [11, 16, 21]), 9, 7, 13, 36]) if not run else ([0, .4, .75, 1], [np.interp(v, [2.5, 6], [16, 24]), np.interp(v, [2.5, 6], [39, 44]), 28, 20])))      # bend of the standing knee through the stance, as gait laboratories measure it
    if ahead: pel[:, 0] -= ahead
    th = {s: np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel for s in on}; za = 0; wa = 0
    for s in on: mid, duty, st, flat = on[s]; u = mid / duty; q = foot[s] - th[s]; z = foot[s][:, 2] + np.sqrt(np.maximum(far(knee(u)) ** 2 - q[:, 0] ** 2 - q[:, 1] ** 2, .01)) - th[s][:, 2]; w = np.where(st, np.clip(np.minimum(u / .22, (.88 - u) / .25), 1e-3, 1), 0) ** 2; za = za + w * (z + pel[:, 2]); wa = wa + w
    B = np.stack([np.ones(K)] + [f(2 * np.pi * h * ph) for h in (2, 4) for f in (np.cos, np.sin)], -1); sw = np.sqrt(wa)[:, None]; reg = np.diag([0, .01, .01, .05, .05]) * K ** .5 * .6; c = np.linalg.lstsq(np.vstack([B * sw, reg]), np.concatenate([za / np.maximum(np.sqrt(wa), 1e-9), np.zeros(5)]), rcond=None)[0]; wave = B[:, 1:] @ c[1:]; wave *= min(1, np.interp(v, [1, 1.8, 2.6, 4, 6], [.035, .05, .085, .085, .07]) / np.ptp(wave)); pel[:, 2] = wave + ((za - wa * wave).sum() / wa.sum())      # hips rise over the standing leg twice a stride
    for s in on:      # where the leg is too short for that the heel leaves the ground (behind), or the toes come up (in front): turned about the point that stands
        mid, duty, st, flat = on[s]; u = mid / duty; i = ID['foot' + s]; t = ID['ball' + s]; h = np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel; add = np.zeros(K)
        for k in np.where(st)[0]:
            o = off['ball'] if u[k] > .35 else off['heel']; sg = 1 if u[k] > .35 else -1; p = foot[s][k] + G[k, i] @ o
            for a in np.arange(0, 50 if sg > 0 else 14, .5):
                add[k] = a * sg
                if np.linalg.norm(p - axis([0, 1, 0], a * sg) @ G[k, i] @ o - h[k]) < far(min(knee(u[k]), 7)): break
        rise = add * (add > 0); after = (mid >= duty) & (mid < duty + .12); last = rise[st][np.argmax(mid[st])]; add = np.where(after, last * (1 - (mid - duty) / .12) ** 2, add)
        o = np.argsort(mid); add[o] = np.convolve(np.pad(add[o], 2, mode='wrap'), [.1, .2, .4, .2, .1], 'valid')
        for k in np.where(np.abs(add) > .01)[0]: o = off['ball'] if u[k] > .35 else off['heel']; R = axis([0, 1, 0], add[k]); foot[s][k] += (G[k, i] - R @ G[k, i]) @ o; G[k, i] = R @ G[k, i]
        print('   heel', s, 'raised by %.0f at most, toes by %.0f' % (add.max(), -add.min()))
    X = np.zeros((K, len(BONES), 3)); ang = {}
    for s in on:
        i, k_, a = ID['thigh' + s], ID['calf' + s], ID['foot' + s]; th = np.einsum('kij,j->ki', G[:, 0], H[i] - H[0]) + pel; fw = np.einsum('kij,j->ki', G[:, i], [1, 0, 0]); ff = np.einsum('kij,j->ki', G[:, a], [1, 0, 0]); fw = loop(ff * .5 + np.einsum('kij,j->ki', G[:, 0], [1, 0, 0]) * .5, 5); kn, an = two(th, foot[s], l1, l2, fw); foot[s] = an
        for q, u, v0, v1 in ((i, th, H[i], H[k_]), (k_, kn, H[k_], H[a])): e = (kn if q == i else an) - u; B = basis(v0 - v1, np.array([1., 0, 0])); G[:, q] = basis(-e, fw) @ B.T
        ang[s] = np.degrees(np.arccos(np.clip(((kn - th) * (an - kn)).sum(1) / l1 / l2, -1, 1))); e = kn - th; ang['hip' + s] = np.degrees(np.arctan2(e[:, 0], -e[:, 2]))
    curl = np.interp(v, [0, 1.5, 3, 5], [1.4, 1.45, 1.9, 2.2])
    for s, sg in (('_l', 1), ('_r', -1)):
        # forearm and hand: little of the noise of the recorded wrists; half of the twist goes to the twist bones
        lo, ha = ID['lowerarm' + s], ID['hand' + s]; rel = np.swapaxes(G[:, lo], 1, 2) @ G[:, ha]; G[:, ha] = G[:, lo] @ ortho(np.eye(3) * .75 + .25 * ortho(loop(rel, 3)))
    palms(G)
    for s in ('_l', '_r'):
        fingers(G, s, curl); lo, ha = ID['lowerarm' + s], ID['hand' + s]
        for a, b, tw in (('upperarm', 'lowerarm', 'upperarm_twist'), ('lowerarm', 'hand', 'lowerarm_twist')): G[:, ID[tw + s]] = G[:, ID[a + s]] if a == 'upperarm' else half(G[:, lo], G[:, ha], H[ha] - H[lo])
    for b in ('bag',): G[:, ID[b]] = G[:, ID['spine_03']]
    for b in ('hair', 'eye_l', 'eye_r'): G[:, ID[b]] = G[:, ID['head']]
    for b in ('coat_f', 'coat_b'): G[:, ID[b]] = G[:, 0]
    if report:
        l = lambda x: '%.0f..%.0f' % (x.min(), x.max()); o = on['_l'][0]; sl = foot['_l'] + (G[:, ID['foot_l']] @ off['ball']); st = (o > on['_l'][1] * .35) & (o < on['_l'][1] * .8); up = lambda b: np.degrees(np.arctan2(*(lambda e: (e[:, 0], -e[:, 2]))(np.einsum('kij,j->ki', G[:, ID[b]], H[ID['lowerarm_l']] - H[ID['upperarm_l']]))))
        el = np.degrees(np.arccos(np.clip((np.einsum('kij,j->ki', G[:, ID['upperarm_l']], H[ID['lowerarm_l']] - H[ID['upperarm_l']]) * np.einsum('kij,j->ki', G[:, ID['lowerarm_l']], H[ID['hand_l']] - H[ID['lowerarm_l']])).sum(1) / np.linalg.norm(H[ID['lowerarm_l']] - H[ID['upperarm_l']]) / np.linalg.norm(H[ID['hand_l']] - H[ID['lowerarm_l']]), -1, 1)))
        print('%-8s %2d strides  v %.2f  L %.2f  cadence %3.0f  knee %s  thigh %s  hips up/down %.1f cm side %.1f cm  arm %s elbow %s  recorded tilt %s' % (name, len(C), v, L, 120 / sec, l(ang['_l']), l(ang['hip_l']), 100 * np.ptp(pel[:, 2]), 100 * np.ptp(pel[:, 1]), l(up('upperarm_l')), l(el), tilt))
    return pack(name, G, pel, v, L, sec, [on['_l'][1]])
def slerp(R, t):
    q = quat(R); q *= np.where(q[..., 3:] < 0, -1, 1); a = 2 * np.arccos(np.clip(q[..., 3], -1, 1)); ax = q[..., :3] / np.maximum(np.linalg.norm(q[..., :3], axis=-1, keepdims=True), 1e-9); return np.stack([axis(x, np.degrees(y) * t) if y > 1e-6 else np.eye(3) for x, y in zip(ax, a)])
def half(A, B, ax):
    """A with half of the twist of B round ax"""
    ax = ax / np.linalg.norm(ax); q = quat(np.swapaxes(A, 1, 2) @ B); q *= np.where(q[:, 3:] < 0, -1, 1); t = 2 * np.arctan2(q[:, :3] @ ax, q[:, 3]); return A @ aa(ax, np.degrees(t) / 2)
def fingers(G, s, c):
    H = rig.H; sg = 1 if s == '_l' else -1; h = G[:, ID['hand' + s]]; ax = H[ID['index_01' + s]] - H[ID['finger_01' + s]]; ax = ax / np.linalg.norm(ax) * -sg
    for b, d, e in (('index', 17, 27), ('finger', 24, 33)): a = h @ axis(ax, d + 26 * (c - 1)); G[:, ID[b + '_01' + s]] = a; G[:, ID[b + '_02' + s]] = a @ axis(ax, e + 34 * (c - 1))
    t = H[ID['thumb_02' + s]] - H[ID['thumb_01' + s]]; to = np.array([.50, -.42 * sg, -.76]); R = quat(turn(t, to)[None])[0]; R = R * np.sign(R[3] or 1); an = 2 * np.degrees(np.arccos(np.clip(R[3], -1, 1))); u = R[:3]      # the thumb of the base mesh stands off at a right angle; at rest it lies along the forefinger
    G[:, ID['thumb_01' + s]] = h @ axis(u, an * .50); G[:, ID['thumb_02' + s]] = h @ axis(ax, 10 * c) @ axis(u, an)
def palms(G, back=14):
    """the recorded wrists know little of the roll of the hand: on the average the palm looks to the thigh, a little to the back"""
    H = rig.H
    for s, sg in (('_l', 1), ('_r', -1)):
        ha = ID['hand' + s]; a = H[ID['finger_01' + s]] - H[ha]; a = a / np.linalg.norm(a); n = np.cross(a, H[ID['index_01' + s]] - H[ID['finger_01' + s]]) * sg; n /= np.linalg.norm(n); A = np.einsum('kij,j->ki', G[:, ha], a); Nn = np.einsum('kij,j->ki', G[:, ha], n)
        m = np.array([-np.sin(np.radians(back)), -sg * np.cos(np.radians(back)), 0]); m = m - (A @ m)[:, None] * A; m /= np.linalg.norm(m, axis=1, keepdims=True); an = np.arctan2((np.cross(Nn, m) * A).sum(1), (Nn * m).sum(1)); th = np.degrees(np.arctan2(np.sin(an).mean(), np.cos(an).mean())); G[:, ha] = G[:, ha] @ axis(a, th); print('   palm', s, 'turned by %.0f' % th)
def pack(name, G, pel, v=0, L=0, sec=1, duty=(1,), loop=1):
    n = len(G); Lq = np.zeros((n, len(BONES), 4))
    for b, p in enumerate(PARENT): Lq[:, b] = quat(G[:, b] if p < 0 else np.swapaxes(G[:, p], 1, 2) @ G[:, b])
    for k in range(1, n): Lq[k] *= np.where((Lq[k] * Lq[k - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    Lq *= np.where(Lq[:1, :, 3:] < 0, -1, 1)
    return dict(name=name, q=Lq, p=pel - 0, v=v, L=L, sec=sec, duty=duty[0], loop=loop)
def write(path, clips):
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sHH', b'CLIP', len(clips), len(BONES)))
        for c in clips: nm = c['name'].encode(); f.write(struct.pack('<B', len(nm)) + nm + struct.pack('<BHffff', c['loop'], len(c['q']), c['sec'], c['v'], c['L'], c['duty'])); f.write(np.asarray(c['p'], '<f4').tobytes()); f.write(np.round(np.clip(c['q'], -1, 1) * 32767).astype('<i2').tobytes())
def fkc(c, k):
    """positions and world rotations of the bones of one key"""
    q = c['q'][k]; x, y, z, w = q.T; R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(-1, 3, 3); G = R.copy(); P = rig.H.copy(); P[0] = c['p'][k] + rig.H[0] * [1, 1, 0] * 1; 
    for b, p in enumerate(PARENT):
        if p >= 0: G[b] = G[p] @ R[b]; P[b] = P[p] + G[p] @ (rig.H[b] - rig.H[p])
    return P, G
def stand(name, path, a, b, n=96, blend=2., feet=((.035, .115, 9), (-.02, -.105, -12)), sway=1., arms=.6, curl=1.35, bend=0.):
    """a quiet take from a to b seconds as a loop of n keys: its end is drawn into its beginning, the feet stay where they stand"""
    H = rig.H; m = Motion(path); G, P, k = retarget(m); f = 1 / m.dt; t = np.linspace(a * f, (b - blend) * f, n, endpoint=False); L = (b - blend - a) * f; ease = np.clip(1 - np.arange(n) / n * L / (blend * f), 0, 1); ease = ease * ease * (3 - 2 * ease)
    def at(x): x = smooth(x.reshape(len(x), -1), .05 * f).reshape(x.shape); i = lambda u: x[np.minimum(np.round(u).astype(int), len(x) - 1)]; e = ease.reshape((-1,) + (1,) * (x.ndim - 1)); return i(t) * (1 - e) + i(t + L) * e
    G = ortho(at(G)); hip = at(P['hip']); fd = (at(P['foot_l']) + at(P['foot_r'])) / 2; face = np.arctan2(G[:, 0, 1, 0], G[:, 0, 0, 0]).mean(); Z = axis([0, 0, 1], -np.degrees(face)); G = Z @ G; hip = (hip - fd) @ Z.T; hip -= hip.mean(0); pel = hip * [sway, sway, .5]
    for b_, want in (('pelvis', 2), ('spine_01', 0), ('spine_02', 1), ('spine_03', 2.5), ('neck_01', 7), ('head', 0)):
        i = ID[b_]; M = ortho(G[:, i].mean(0)); rel = G[:, i] @ M.T; G[:, i] = rel @ axis([0, 1, 0], want)
    for s, sg in (('_l', 1), ('_r', -1)):
        i = ID['clavicle' + s]; M = ortho(G[:, i].mean(0)); G[:, i] = G[:, ID['spine_03']] @ ortho(np.eye(3) + .5 * (M.T @ G[:, i] - np.eye(3)))
        for q, w in (('upperarm', axis([1, 0, 0], -1.5 * sg) @ axis([0, 1, 0], 4)), ('lowerarm', axis([0, 1, 0], -6)), ('hand', axis([0, 1, 0], -8))): i = ID[q + s]; M = ortho(G[:, i].mean(0)); G[:, i] = ortho(np.eye(3) + arms * (G[:, i] @ M.T - np.eye(3))) @ G[:, ID['spine_03']] @ w
    l1 = np.linalg.norm(H[ID['calf_l']] - H[ID['thigh_l']]); l2 = np.linalg.norm(H[ID['foot_l']] - H[ID['calf_l']]); A = {}
    for s, (x, y, yaw) in zip(('_l', '_r'), feet): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis([0, 0, 1], yaw); A[s] = np.array([x + H[0, 0] - .02, y, H[ID['foot_l'], 2]]) * np.ones((n, 3))
    r = [];
    for s in A: th = np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel; q = A[s] - H[0] * [1, 1, 0] - th; r.append(A[s][:, 2] + np.sqrt(((l1 + l2) * .9985) ** 2 - q[:, 0] ** 2 - q[:, 1] ** 2) - th[:, 2])
    pel[:, 2] += np.minimum(*r) - bend
    legs(G, pel, {s: A[s] - H[0] * [1, 1, 0] for s in A}, l1, l2); dress(G, curl); return pack(name, G, pel, 0, 0, (b - blend - a), [1])
def legs(G, pel, A, l1, l2, out=.5):
    H = rig.H
    for s in A:
        i, k_, a = ID['thigh' + s], ID['calf' + s], ID['foot' + s]; th = np.einsum('kij,j->ki', G[:, 0], H[i] - H[0]) + pel; fw = np.einsum('kij,j->ki', G[:, a], [1, 0, 0]) * out + np.einsum('kij,j->ki', G[:, 0], [1, 0, 0]) * (1 - out); kn, an = two(th, A[s], l1, l2, fw)
        ax = (kn - th) / np.linalg.norm(kn - th, axis=1, keepdims=True); up = kn - an; up = up - (up * ax).sum(1, keepdims=True) * ax; back = ((up * fw).sum(1) < 0) & (np.linalg.norm(up, axis=1) > .25 * l2)      # a thigh that rises to the knee has its front where the shank does not go, not where the foot points
        for q, u, e, v0, v1, f in ((i, th, kn, H[i], H[k_], np.where(back[:, None], -fw, fw)), (k_, kn, an, H[k_], H[a], fw)): G[:, q] = basis(u - e, f) @ basis(v0 - v1, np.array([1., 0, 0])).T
def dress(G, curl):
    H = rig.H
    for s in ('_l', '_r'): fingers(G, s, curl); lo, ha = ID['lowerarm' + s], ID['hand' + s]; G[:, ID['upperarm_twist' + s]] = G[:, ID['upperarm' + s]]; G[:, ID['lowerarm_twist' + s]] = half(G[:, lo], G[:, ha], H[ha] - H[lo])
    for b, p in (('bag', 'spine_03'), ('hair', 'head'), ('eye_l', 'head'), ('eye_r', 'head'), ('coat_f', 'pelvis'), ('coat_b', 'pelvis')): G[:, ID[b]] = G[:, ID[p]]
def main():
    global rig; rig = Rig(sys.argv[1]); B = sys.argv[2]; t = lambda *n: [f for x in n for f in sorted(glob.glob('%s/%s.bvh' % (B, x)))]; out = []
    for name, C, o in (('stroll', gather(t('104_02', '104_35'), .7, 1.0), dict(ahead=.07)), ('walk', gather(t('35_*'), 1.0, 1.5), {}), ('brisk', gather(t('07_12', '08_0*', '07_0*'), 1.65, 2.2), {}), ('jog', gather(t('35_*', '16_*'), 2.5, 3.1), dict(run=True)), ('run', gather(t('35_*', '16_*'), 3.4, 4.6), dict(run=True)), ('sprint', gather(t('16_*'), 4.0, 9), dict(run=True, to=(5.8, 3.74)))):
        print(name, [(c['src'], round(c['v'], 2)) for c in C][:12])
        if C: out.append(finish(C, name, **o))
    out.insert(0, stand('idle', B + '/82_08.bvh', .2, 7.8))
    write(sys.argv[3], out)
if __name__ == '__main__': main()
