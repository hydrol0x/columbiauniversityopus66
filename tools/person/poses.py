#!/usr/bin/env python3
"""How passers-by stand, and what their hands do: made from the clips that crowd_clips.py left, without the recordings. The movement of the trunk comes from three of those (kept in the file as raw_wait, raw_listen, raw_talk);
the bearing is ours: the weight on one leg with that hip out, the shoulders sloping the other way, arms that hang close, open hands. The engine shows every one of them in the mirror too.
usage: poses.py b/player.npz assets/person        changes clips_people.bin there; running it twice does the same as once"""
import sys, os, struct, numpy as np
import motion as M, crowd_clips as C; from motion import *; from crowd_clips import arm, lens, sitting; import pose
def read(path):
    a = open(path, 'rb').read(); n, bones = struct.unpack('<HH', a[4:8]); p = 8; out = []; assert bones == len(BONES)
    for _ in range(n):
        l = a[p]; name = a[p + 1:p + 1 + l].decode(); p += 1 + l; loop, k, sec, v, L, duty = struct.unpack('<BHffff', a[p:p + 19]); p += 19
        hip = np.frombuffer(a, '<f4', k * 3, p).reshape(k, 3).astype(float); p += k * 12; q = np.frombuffer(a, '<i2', k * bones * 4, p).reshape(k, bones, 4) / 32767.; p += k * bones * 8; out.append(dict(name=name, loop=loop, sec=sec, v=v, L=L, duty=duty, p=hip, q=q))
    return out
def world(c):
    """rotations of all bones in the space of the person, and the hips, of every key"""
    q = c['q'] / np.linalg.norm(c['q'], axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0); R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:2] + (3, 3)); G = R.copy()
    for b, p in enumerate(PARENT):
        if p >= 0: G[:, b] = G[:, p] @ R[:, b]
    return G, c['p'].copy()
X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]
TRUNK = ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head')
def loose(G, s, out=0, ahead=0, bend=9, slope=3, back=12, turn_=0):
    """an arm that hangs: the shoulder let down by `slope`, the upper arm `out` degrees off its place at rest (less than none: nearer to the body), the hand a little before the thigh, its back outwards"""
    sg = 1 if s == '_l' else -1; S3 = G[:, ID['spine_03']]; up = np.stack([pose.axis(Z, np.degrees(np.arctan2(a[1, 0], a[0, 0]))) for a in S3]); free = .55; H = up @ ortho(np.eye(3) * free + (1 - free) * np.swapaxes(up, 1, 2) @ S3)      # it hangs down though the chest leans
    G[:, ID['clavicle' + s]] = S3 @ axis(X, -slope * sg) @ axis(Z, -back * .3 * sg); G[:, ID['upperarm' + s]] = H @ axis(X, (out - 3.5) * sg) @ axis(Y, 5 - ahead); G[:, ID['lowerarm' + s]] = G[:, ID['upperarm' + s]] @ axis(X, -2 * sg) @ axis(Y, -bend); G[:, ID['hand' + s]] = G[:, ID['lowerarm' + s]] @ axis(Y, 2) @ axis(Z, turn_ * sg)
def stance(name, src, side=1, shift=.036, tilt=5., feet=None, slouch=1., twist=6., nod=0., curl=.8, live=.7, arms=None, pick=None, headroll=2.5, knee=5.):
    """side: the leg that stands (1 left, -1 right)"""
    G0, p0 = world(src); n = len(G0); H = M.rig.H; G = G0.copy(); pel = (p0 - p0.mean(0)) * [.6, .3, 0]; mean = [ortho(G0[:, ID[b]].mean(0)) for b in TRUNK]
    pit = np.array([-3, -9, -7, 0, 10, 2]) * slouch + np.array([0, 0, 0, 0, .45, .55]) * nod; roll = np.array([1, .45, -.25, -.75, -.35, 0]) * tilt * side + np.array([0, 0, 0, 0, .4, 1]) * headroll * side; yaw = np.array([-1, -.4, .2, .5, .3, 0]) * twist * side      # hips, small of the back, chest, neck, head
    for b, m, p, r, y in zip(TRUNK, mean, pit, roll, yaw): i = ID[b]; G[:, i] = axis(Z, y) @ axis(X, r) @ axis(Y, p) @ ortho(np.eye(3) + live * (m.T @ G0[:, i] - np.eye(3)))
    pel += [.022 * slouch, side * min(shift, .054), 0]; feet = feet or (((.01, .060, 9), (.09, -.145, -27)) if side > 0 else ((.09, .145, 27), (.01, -.060, -9))); l1, l2 = lens(); A = {}
    for s, (x, y, a) in zip(('_l', '_r'), feet): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis(Z, a); A[s] = np.array([x - .050, y, H[ID['foot_l'], 2]]) * np.ones((n, 3))
    far = np.sqrt(l1 * l1 + l2 * l2 + 2 * l1 * l2 * np.cos(np.radians(knee))); r = []
    for s in A: th = np.einsum('kij,j->ki', G[:, 0], H[ID['thigh' + s]] - H[0]) + pel; q = A[s] - th; full = far if (s == '_l') == (side > 0) else (l1 + l2) * .998; r.append(A[s][:, 2] + np.sqrt(full ** 2 - q[:, 0] ** 2 - q[:, 1] ** 2) - th[:, 2])
    pel[:, 2] += np.minimum(*r); legs(G, pel, A, l1, l2, .5)
    if arms: arms(G, pel, G0)
    dress(G, curl); return pack(name, G, pel, 0, 0, src['sec'], [1])
def seated(name, src, seat, ahead, back, arms, wide=(.13, .13), apart=.07, yaw=(9, -12), curl=.8, live=.6, turn_=0, roll=0, legs_=None):
    """the origin is on the seat, under the hips; the soles are `seat` below it and `ahead` of it, the right one `apart` more"""
    G0, p0 = world(src); n = len(G0); H = M.rig.H; G = G0.copy(); pel = (p0 - p0.mean(0)) * [.4, .4, 0] + [0, 0, .105]; l1, l2 = lens(); A = {}
    for b, w, r, y in zip(TRUNK, back, np.array([0, .4, .8, 1, .4, 0]) * roll, np.array([0, .25, .6, 1, 1, 1]) * turn_): i = ID[b]; G[:, i] = axis(Z, y) @ axis(X, r) @ axis(Y, w) @ ortho(np.eye(3) + live * (ortho(G0[:, i].mean(0)).T @ G0[:, i] - np.eye(3)))
    for s, x, y, a in (('_l', ahead, wide[0], yaw[0]), ('_r', ahead + apart, -wide[1], yaw[1])): G[:, ID['foot' + s]] = G[:, ID['ball' + s]] = axis(Z, a); A[s] = np.array([x, y, H[ID['foot_l'], 2] - seat]) * np.ones((n, 3))
    legs(G, pel, A, l1, l2, .3)
    for s in ('_l', '_r'): G[:, ID['clavicle' + s]] = G[:, ID['spine_03']]
    if legs_: legs_(G, pel)
    arms(G, pel); dress(G, curl); return pack(name, G, pel, 0, 0, src['sec'], [1])
def main():
    M.rig = Rig.__new__(Rig); d = pose.bound(sys.argv[1]); M.rig.H = d['joints'].copy(); M.rig.H[:, 2] += SOLE; H = M.rig.H; M.rig.leg = 1; path = sys.argv[2] + '/clips_people.bin'; had = {c['name']: c for c in read(path)}; own = {c['name']: c for c in read(sys.argv[2] + '/clips.bin')}
    for q in ('wait', 'listen', 'talk'): had.setdefault('raw_' + q, dict(had[q], name='raw_' + q))
    wait, listen, talk = (had['raw_' + q] for q in ('wait', 'listen', 'talk')); out = []
    L, R = '_l', '_r'; both = lambda **k: lambda G, p, G0: [loose(G, s, **k) for s in (L, R)]
    def pocket(G, pel, s): sg = 1 if s == L else -1; arm(G, pel, s, (.020, sg * .185, .900), (-.75, sg * .75, -.1), (.22, -sg * .22, -.95), (-.2, -sg, -.1), False, (-3, 0))
    def strap(G, pel, s, z=1.215): sg = 1 if s == L else -1; arm(G, pel, s, (.150, sg * .165, z), (-.35, sg * .50, -1), (-.05, -sg * .45, .90), (-.95, -sg * .25, 0), False, (0, 2))
    out.append(stance('wait', wait, 1, .042, 4.5, arms=lambda G, p, G0: (loose(G, L, 2.5, bend=5), loose(G, R, 0, ahead=2, bend=9, slope=2))))
    out.append(stance('wait_lean', wait, -1, .066, 8.5, twist=9, slouch=1.25, arms=lambda G, p, G0: (loose(G, L, -2, ahead=3, bend=12), loose(G, R, 6.5, ahead=-3, bend=8, slope=5))))
    out.append(stance('wait_pockets', wait, 1, .040, 5, slouch=1.3, feet=((-.01, .080, 14), (.07, -.13, -24)), arms=lambda G, p, G0: (pocket(G, p, L), pocket(G, p, R))))
    out.append(stance('wait_pocket', wait, -1, .058, 7.5, twist=6, slouch=1.1, arms=lambda G, p, G0: (loose(G, L, -1, ahead=2, bend=9), pocket(G, p, R))))
    def hip(G, p, G0): loose(G, R, -1.5, ahead=4, bend=12); arm(G, p, L, (.045, .205, 1.015), (-.35, 1, -.05), (.55, -.55, -.60), (-.35, -.75, .45), False, (3, 0))
    out.append(stance('wait_hip', wait, 1, .070, 9, twist=10, arms=hip))
    def low(G, p, G0): arm(G, p, L, (.190, .075, .915), (-.6, 1, -.35), (.30, -.62, -.72), (-.85, -.40, 0), False, (-2, 0)); arm(G, p, R, (.215, -.055, .905), (-.6, -1, -.35), (.25, .66, -.70), (-.9, .35, 0), False, (-2, 0))
    out.append(stance('wait_clasp', wait, -1, .036, 4, slouch=.9, arms=low, curl=1.1))
    out.append(stance('listen', listen, -1, .046, 5.5, arms=lambda G, p, G0: (loose(G, L, 0, ahead=4, bend=12), loose(G, R, 2.5, bend=10))))
    def folded(G, p, G0): arm(G, p, R, (.200, .045, 1.150), (-.12, -.62, -.75), (-.05, .97, .20), (-1, 0, .1)); arm(G, p, L, (.240, -.020, 1.170), (-.12, .62, -.75), (-.35, -.90, .12), (-.9, .35, -.1))
    out.append(stance('listen_folded', listen, 1, .056, 7, slouch=1.2, twist=4, arms=folded))
    def hair(G, p, G0): t = np.linspace(0, 2 * np.pi, len(G), endpoint=False)[:, None]; loose(G, L, 2, bend=12); arm(G, p, R, np.array([.045, -.120, 1.600]) + np.array([.004, -.004, .010]) * np.sin(3 * t), (.45, -.85, -.55), (-.55, .10, .83), (.15, 1, .1), False, (10, 0))
    out.append(stance('listen_hair', listen, -1, .062, 8, twist=6, headroll=-6, arms=hair))
    out.append(stance('listen_straps', listen, 1, .038, 4.5, slouch=.9, arms=lambda G, p, G0: (strap(G, p, L), strap(G, p, R, 1.19)), curl=2.4))
    def two(G, p, G0): arm(G, p, R, (.270, -.055, 1.085), (-.2, -.50, -1), (.70, .48, .45), (-.55, .05, .82)); arm(G, p, L, (.275, .055, 1.070), (-.2, .50, -1), (.66, -.62, .40), (-.45, -.15, .86))
    out.append(stance('wait_phone', wait, 1, .050, 6, slouch=1.25, nod=38, twist=3, headroll=0, arms=two, curl=1.7))
    def wave(n, *k): u = np.linspace(0, 2 * np.pi, n, endpoint=False); return sum(np.sin(h * u + f) * a for h, f, a in k)[:, None]
    def speak(G, p, s, back=0): sg = 1 if s == L else -1; n = len(G); up = wave(n, (2, .4 + sg, .065), (5, 1.1 * sg, .045), (9, 2 + sg, .018)); arm(G, p, s, np.array([.245, sg * .155, 1.125 - back]) + up * [.35, .1 * sg, 1] + wave(n, (3, sg, .035), (7, 2, .015)) * [.6, sg, 0], (-.45, sg * .55, -1), np.array([.85, -sg * .30, .20]) + wave(n, (3, 1 + sg, .25), (5, 0, .12)) * [0, 0, 1], (-.15, -sg, -.10) if sg < 0 else (-.1, -.75, .55), False, (-2, 0))
    out.append(stance('talk', talk, -1, .044, 5, live=1., arms=lambda G, p, G0: (speak(G, p, L, .05), speak(G, p, R)))); out.append(stance('talk_lean', talk, 1, .060, 7.5, live=.9, twist=8, arms=lambda G, p, G0: (loose(G, L, 2, bend=10), speak(G, p, R))))
    # sitting on a bench (soles .45 lower) and on steps (.31): hands on the thighs, in the lap, beside them on the stone, at the telephone, round the knees
    def at(G, p, s, wrist, f, palm=(0, 0, -1), elbow=(-.5, .75, -.45)): sg = 1 if s == L else -1; m = np.array([1, sg, 1]); arm(G, p, s, np.array(wrist) * m, np.array(elbow) * m, np.array(f) * m, np.array(palm, float) * m, True, (-2, 0))
    lap = lambda z: lambda G, p: (at(G, p, R, (.215, .030, z), (.45, .85, -.15), (-.25, 0, -1)), at(G, p, L, (.255, .045, z + .030), (.35, -.90, -.10), (-.25, 0, -1)))
    thighs = lambda zl, zr: lambda G, p: (at(G, p, L, (.265, .135, zl), (.92, -.32, -.20)), at(G, p, R, (.215, .125, zr), (.90, -.42, -.15)))
    beside = lambda z: lambda G, p: (at(G, p, L, (-.115, .270, .075), (.35, .90, -.25), elbow=(-.9, .5, .1)), at(G, p, R, (.235, .120, z), (.90, -.42, -.15)))
    phone = lambda x, z: lambda G, p: (at(G, p, R, (x, .055, z), (.72, .46, .42), (-.55, -.05, .82), (-.35, .45, -1)), at(G, p, L, (x + .005, .060, z - .020), (.66, -.60, .38), (-.45, .15, .86), (-.35, .45, -1)))
    def round_(G, p): at(G, p, R, (.360, .080, .255), (.20, .95, -.10), (-1, 0, 0), (-.3, 1, -.4)); at(G, p, L, (.385, .055, .285), (.15, -.97, -.10), (-1, 0, 0), (-.3, 1, -.4))
    crossed = lambda G, p: C.leg(G, p, '_r', (.60, .13, -.115), (.55, .30, 1), axis(Z, 14) @ axis(Y, 28))
    out.append(seated('sit_bench_a', wait, .45, .44, (-8, 2, 9, 13, 14, 6), lap(.215))); out.append(seated('sit_bench_b', listen, .45, .40, (-10, -2, 4, 8, 12, 4), thighs(.215, .220), wide=(.10, .15), apart=.10)); out.append(seated('sit_bench_c', wait, .45, .50, (-18, -10, -2, 6, 14, 6), beside(.215), turn_=8, roll=4)); out.append(seated('sit_bench_d', listen, .45, .40, (-8, 0, 8, 12, 10, 4), lap(.250), legs_=crossed))
    out.append(seated('sit_step_a', wait, .31, .635, (0, 10, 18, 24, 26, 22), phone(.330, .330), wide=(.15, .16), apart=.05)); out.append(seated('sit_step_b', listen, .31, .645, (-6, 4, 12, 16, 12, 3), thighs(.240, .245), wide=(.12, .17), apart=.09)); out.append(seated('sit_step_c', wait, .31, .71, (-20, -14, -6, 2, 14, 6), beside(.240), turn_=10, roll=5, apart=-.07)); out.append(seated('sit_step_d', listen, .31, .63, (-2, 10, 20, 26, 14, 0), round_, wide=(.09, .10), apart=.03, yaw=(6, -8)))
    # arms alone, laid over a walk or a stand; the left ones have larm_ before their name
    idle = own['idle']; G0, p0 = world(idle); G0, p0 = G0[::4], p0[::4]
    def over(name, s, f, curl): G, p = G0.copy(), p0.copy(); f(G, p, s); dress(G, curl); out.append(pack(name, G, p, 0, 0, idle['sec'], [1]))
    for s, a in ((R, 'arm_'), (L, 'larm_')): over(a + 'pocket', s, pocket, 1.); over(a + 'strap', s, strap, 3.4); over(a + 'hang', s, lambda G, p, s: loose(G, s, .5, bend=10), .8)
    over('hand_open', R, lambda G, p, s: loose(G, s), .62)
    names = {c['name'] for c in out}; keep = [c for c in had.values() if c['name'] not in names]; tmp = path + '.new'; write(tmp, keep + out); os.replace(tmp, path)
    print(len(keep), 'kept,', len(out), 'made:', ' '.join(c['name'] for c in out), '%.0f KB' % (os.path.getsize(path) / 1e3))
if __name__ == '__main__': main()
