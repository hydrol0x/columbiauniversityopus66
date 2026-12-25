#!/usr/bin/env python3
"""The body of the walker: MakeHuman's base mesh (CC0) drawn into one invented adult by its own shape targets, 1.75 m tall.
usage: base.py MAKEHUMAN_DATA_DIR OUT.npz [cast.json NAME]      (the directory holds makehuman/data and src/mpfb/data as in the two public repositories)
Out: metres, x ahead, y to the left, z up, the soles at z = 0; joints, bone parents and weights of the 53-bone game rig."""
import json, os, sys, numpy as np
D, OUT = sys.argv[1], sys.argv[2]; T = D + '/makehuman/data/targets/'
def obj(path):
    v, vt, faces, group = [], [], [], ''
    for l in open(path):
        a = l.split()
        if not a: continue
        if a[0] == 'v': v.append([float(x) for x in a[1:4]])
        elif a[0] == 'vt': vt.append([float(x) for x in a[1:3]])
        elif a[0] in 'go' and len(a) > 1: group = a[1]
        elif a[0] == 'f': faces.append((group, [tuple(int(x or 0) - 1 for x in (q + '/').split('/')[:2]) for q in a[1:]]))
    return np.array(v), np.array(vt), faces
def target(name):
    d = np.zeros((19158, 3))
    for l in open(T + name + '.target'):
        if l[0] != '#' and l.strip(): a = l.split(); d[int(a[0])] = [float(x) for x in a[1:4]]
    return d
V, VT, F = obj(D + '/makehuman/data/3dobjs/base.obj')
def both(a, w): V[:] += w * (target(a % 'l') + target(a % 'r'))
def player():
  MALE, MUSCLE, SLIM = .86, .30, .34      # shares of the shapes: a slim, ordinary build
  race = {'caucasian': .46, 'african': .22, 'asian': .32}
  for g, wg in (('male', MALE), ('female', 1 - MALE)):
      for r, wr in race.items(): V[:] += wg * wr * target('macrodetails/%s-%s-young' % (r, g))
      for m, wm in (('averagemuscle', 1 - MUSCLE), ('maxmuscle', MUSCLE)):
          for f, wf in (('averageweight', 1 - SLIM), ('minweight', SLIM)):
              V[:] += wg * wm * wf * target('macrodetails/universal-%s-young-%s-%s' % (g, m, f)); V[:] += wg * wm * wf * .55 * target('macrodetails/proportions/%s-young-%s-%s-idealproportions' % (g, m, f))
  for n, w in (('head/head-oval', .35), ('head/head-scale-horiz-decr', .15), ('nose/nose-hump-incr', .22), ('nose/nose-point-width-decr', .15), ('nose/nose-scale-vert-incr', .10), ('chin/chin-width-incr', .15), ('chin/chin-prominent-incr', .12), ('mouth/mouth-scale-horiz-incr', .12), ('mouth/mouth-angles-up', .20), ('eyebrows/eyebrows-trans-down', .18), ('neck/neck-scale-horiz-decr', .12), ('forehead/forehead-scale-vert-incr', .12)): V[:] += w * target(n)
  for n, w in (('cheek/%s-cheek-bones-incr', .22), ('cheek/%s-cheek-volume-decr', .18), ('eyes/%s-eye-scale-decr', .10), ('ears/%s-ear-wing-decr', .25)): both(n, w)
def shaped(c):
    """somebody else of the cast: female, age (0 young, 1 old), weight and muscle (-1..1, 0 average), race: shares, face: {target: share}; a target with %s is meant for both sides"""
    U = V.copy(); F_, A_, W_, M_ = c['female'], c['age'], c['weight'], c['muscle']; ws = [('averageweight', 1 - abs(W_)), ('maxweight' if W_ > 0 else 'minweight', abs(W_))]; ms = [('averagemuscle', 1 - abs(M_)), ('maxmuscle' if M_ > 0 else 'minmuscle', abs(M_))]
    for g, wg in (('female', F_), ('male', 1 - F_)):
        for a, wa in (('young', 1 - A_), ('old', A_)):
            if wg * wa <= 0: continue
            for r_, wr in c['race'].items(): U += wg * wa * wr * target('macrodetails/%s-%s-%s' % (r_, g, a))
            for m, wm in ms:
                for f, wf in ws:
                    if wm * wf > 0: U += wg * wa * wm * wf * target('macrodetails/universal-%s-%s-%s-%s' % (g, a, m, f)); U += wg * wa * wm * wf * c.get('ideal', .3) * target('macrodetails/proportions/%s-%s-%s-%s-idealproportions' % (g, a, m, f))
    for n, w in list(c['face'].items()) + list(c.get('rest', REST).items()):
        for q in ('lr' if '%s' in n else 'l'): U += w * target(n % q if '%s' in n else n)
    return U
REST = {'mouth/mouth-angles-up': 1.05, 'eyebrows/eyebrows-angle-up': .15, 'eyebrows/eyebrows-trans-up': .25, 'eyes/%s-eye-height2-decr': .10, 'cheek/%s-cheek-trans-up': .15}      # a friendly face at rest: corners of the mouth a little up, brows level and relaxed, eyes open
TOP = None      # how tall the body was with its own head: the scale does not change with another
def other(c):
    """"head": what is different above the neck, where clothes and body know nothing of it: another age, build and race of the face on the same shoulders"""
    B = shaped(c)
    if 'head' in c:
        H = shaped({**c, **c['head']}); nk = sorted({i for g, f in F if g.startswith('joint-neck') for i, _ in f}); o, h = B[nk].mean(0), H[nk].mean(0); H = H + o - h; hd = sorted({i for g, f in F if g.startswith('joint-head') and not g.startswith('joint-head-2') for i, _ in f}); print('neck', o, 'head', B[hd].mean(0) - o, H[hd].mean(0) - o)
        global TOP; TOP = B[sorted({i for g, f in F if g == 'body' for i, _ in f}), 1].max(); t = np.clip((B[:, 1] - o[1] + .05) / .55, 0, 1); far = np.clip((np.abs(B[:, 0]) - 1.0) / .5, 0, 1); t = (t * t * (3 - 2 * t) * (1 - far))[:, None]; B = B + (H - B) * t; m = c['head'].get('sit', [0, 0]); t = np.clip((B[:, 1] - o[1] + .15) / 1.05, 0, 1); B[:, 1:] += ((t * t * (3 - 2 * t) * (1 - far))[:, None]) * [m[1], m[0]]      # sit: how far the head sits farther ahead and up over the shoulders, decimetres
    V[:] = B
if len(sys.argv) > 4: other(json.load(open(sys.argv[3]))[sys.argv[4]])
else: player()
ring = {}
for g, f in F:
    if g.startswith('joint-'): ring.setdefault(g, set()).update(i for i, _ in f)
def joint(n): return V[sorted(ring[n])].mean(0)
body = sorted({i for g, f in F if g == 'body' for i, _ in f}); lo = V[body, 1].min(); H = ((V[body, 1].max() if TOP is None else TOP) - lo) * .1; k = .1 * 1.735 / H      # 1.75 with the soles of the shoes, less a little for the hair
cyc = lambda p: np.stack([p[..., 2], p[..., 0], p[..., 1]], -1)      # MakeHuman looks along +z with y up
rig = json.load(open(D + '/src/mpfb/data/rigs/standard/rig.game_engine.json')); rig = rig.get('bones', rig); W = json.load(open(D + '/src/mpfb/data/rigs/standard/weights.game_engine.json'))['weights']
names = [n for n in rig if n != 'Root']; order = []
def add(n):
    if n in order or n == 'Root': return
    p = rig[n]['parent']
    if p and p != 'Root': add(p)
    order.append(n)
for n in names: add(n)
def end(e): s = e.get('strategy'); return joint(e['cube_name']) if s == 'CUBE' else V[e['vertex_index']] if s == 'VERTEX' else V[e['vertex_indices']].mean(0) if s == 'MEAN' else np.array(e['default_position'])[[0, 2, 1]] * [10, 10, -10]
head = np.array([end(rig[n]['head']) for n in order]); tail = np.array([end(rig[n]['tail']) for n in order]); org = np.array([0, lo, 0.]); X = lambda p: cyc((p - org) * k)
if len(sys.argv) > 4 and 'sculpt' in json.load(open(sys.argv[3]))[sys.argv[4]].get('head', {}):
    import sculpt; U = X(V); near = lambda q: U[q[0]][2] > 1.35; tri = np.array([(q[0], q[j], q[j + 1]) for g, f in F if g == 'body' for q in [[i for i, _ in f]] if near(q) for j in range(1, len(q) - 1)]); sculpt.face(U, tri, body, [sorted({i for g, f in F if g == 'helper-%s-eye' % n for i, _ in f}) for n in 'lr'], json.load(open(sys.argv[3]))[sys.argv[4]]['head']['sculpt']); V[:] = np.stack([U[:, 1], U[:, 2], U[:, 0]], -1) / k + org
Vm, head, tail = X(V), X(head), X(tail); w = np.zeros((19158, len(order)), np.float32)
for n, l in W.items():
    if n in order:
        for i, a in l: w[i, order.index(n)] = a
w /= np.maximum(w.sum(1, keepdims=True), 1e-6); dx = (head[order.index('foot_l'), 0] + head[order.index('foot_r'), 0]) / 2 + .045; Vm[:, 0] -= dx; head[:, 0] -= dx; tail[:, 0] -= dx
groups = sorted({g for g, _ in F if not g.startswith('joint-')}); fv = np.full((len(F), 4, 2), -1); fg = np.full(len(F), -1)
for q, (g, f) in enumerate(F):
    if g in groups: fv[q, :len(f)] = f; fg[q] = groups.index(g)
on = fg >= 0; eye = np.array([X(joint('joint-%s-eye' % n)) - [dx, 0, 0] for n in 'lr'])
far = lambda t, side=1: int(np.argmax(np.where((V[:, 0] * side >= -1e-6) & np.isin(np.arange(len(V)), body), np.linalg.norm(target(t), axis=1), 0))); marks = np.array([far('mouth/mouth-angles-up'), far('nose/nose-point-up'), far('chin/chin-prominent-incr'), far('eyebrows/eyebrows-trans-up')])      # points of the face that assemble_cast.py measures: corner of the mouth, tip of the nose, chin, brow
np.savez_compressed(OUT, marks=marks, v=Vm, raw=V, vt=VT, f=fv[on], g=fg[on], groups=groups, bones=order, parent=[order.index(rig[n]['parent']) if rig[n]['parent'] in order else -1 for n in order], head=head, tail=tail, w=w, eye=eye, k=k, org=org, dx=dx)
print('scale %.4f' % k, 'eyes', eye, '\n'.join('%-12s %s' % (n, np.round(h, 3)) for n, h in zip(order, head)))
