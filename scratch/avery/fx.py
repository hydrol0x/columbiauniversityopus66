"""fx.py SPEC : bundle fit. Lines: P name init [sigma] | C sec x y z yaw pitch [roll] [ground] | O sec u v X ; Y ; Z  (u or v may be -). Expressions use the P names."""
import sys, os, json, re
sys.path.insert(0, '/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8134e1d2de447a1/tools')
import types; sys.modules.setdefault('onnxruntime', types.ModuleType('onnxruntime'))
import video_match as V, numpy as np
P = {}; order = []; init = []; sig = []; C = {}; O = []
for ln in open(sys.argv[1]):
    ln = ln.split('#')[0].strip()
    if not ln: continue
    f = ln.split()
    if f[0] == 'P': order.append(f[1]); init.append(float(f[2])); sig.append(float(f[3]) if len(f) > 3 else 5.)
    elif f[0] == 'C': v = [float(x) for x in f[2:]]; v += [0.] * (6 - len(v)) if len(v) < 6 else []; C[f[1]] = v
    elif f[0] == 'O':
        e = ln.split(None, 4); X = [compile(q.strip(), 'e', 'eval') for q in e[4].split(';')]; O.append((e[1], np.nan if e[2] == '-' else float(e[2]), np.nan if e[3] == '-' else float(e[3]), X, e[4]))
secs = list(C); p0 = np.array(sum([C[s][:6] for s in secs], []) + init); nc = 6 * len(secs); gr = [C[s][6] if len(C[s]) > 6 else None for s in secs]; init = np.array(init); sig = np.array(sig)
UV = np.array([[o[1], o[2]] for o in O]); S = np.array([secs.index(o[0]) for o in O])
def pts(p): d = dict(zip(order, p[nc:])); return np.array([[eval(q, {}, d) for q in o[3]] for o in O], float)
def res(p):
    W = pts(p); r = np.zeros_like(UV)
    for k in range(len(secs)):
        m = S == k; c = p[6 * k:6 * k + 6]; uv, z = V.project(W[m], [*c[:5], V.FOV, c[5]]); e = np.where(np.isnan(UV[m]), 0, uv - UV[m]); e[z < .3] = 99; r[m] = e
    pr = []
    for k, g in enumerate(gr):
        c = p[6 * k:6 * k + 6]; pr += [c[5] / .7, (c[2] - g - 1.65) / .12 if g is not None else 0]
    return np.concatenate([r.ravel(), pr, (p[nc:] - init) / sig])
N = len(p0); p = p0.copy(); lam = 1e-2; r = res(p); m = UV.size
cost = lambda r: (9 * np.log1p(r[:m] ** 2 / 9)).sum() + (r[m:] ** 2).sum()
for it in range(400):
    w = 1 / (1 + (r / 3.) ** 2); w[m:] = 1; J = np.stack([(res(p + np.eye(N)[k] * .01) - r) / .01 for k in range(N)], 1); A = J.T @ (J * w[:, None]); b = J.T @ (w * r)
    ok = False
    while lam < 1e9:
        d = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), b); r2 = res(p + d)
        if cost(r2) < cost(r): dc = cost(r) - cost(r2); p, r = p + d, r2; lam = max(lam * .3, 1e-8); ok = True; break
        lam *= 4
    if not ok or dc < 1e-5: break
for k, s in enumerate(secs): c = p[6 * k:6 * k + 6]; print(s, 'x %.2f y %.2f z %.2f yaw %.2f pitch %.2f roll %.2f' % tuple(c))
w = 1 / (1 + (r / 3.) ** 2); cov = np.sqrt(np.diag(np.linalg.pinv(J.T @ (J * w[:, None]))))
print(' '.join('%s=%.2f(%.2f)' % (n, v, e) for n, v, e in zip(order, p[nc:], cov[nc:])))
R = r[:m].reshape(-1, 2); print('median |r| %.2f' % np.median(np.abs(R[np.abs(R) > 0])))
for o, e in zip(O, R):
    if np.abs(e).max() > (float(sys.argv[2]) if len(sys.argv) > 2 else 2.5): print('  ', o[0], o[1], o[2], '|', o[4], '-> %.1f %.1f' % tuple(e))
K = json.load(open(os.environ['POSES']))
for k, s in enumerate(secs): c = p[6 * k:6 * k + 6]; K[s] = [round(float(v), 3) for v in [*c[:5], V.FOV, c[5]]]
json.dump(dict(sorted(K.items(), key=lambda q: int(q[0]))), open(os.environ['POSES'], 'w'), indent=0)
