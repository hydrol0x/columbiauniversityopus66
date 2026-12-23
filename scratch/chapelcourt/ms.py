"""ms.py grid OUT SEC [u0 v0 u1 v1 scale] | fit SEC "x y z yaw pitch" "u v X Y Z" ... | at SEC PLANE "u v" ... (PLANE like x=65.7, y=12.3, z=46.5, or line:x0,y0,x1,y1) | proj SEC "X Y Z" ..."""
import sys, os, json, math
sys.path.insert(0, '/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/tools')
import types; sys.modules.setdefault('onnxruntime', types.ModuleType('onnxruntime'))
import video_match as V, numpy as np, cv2
F = os.environ['FRAMES']; PF = os.environ['POSES']; load = lambda: json.load(open(PF)) if os.path.exists(PF) else {}
pic = lambda s: cv2.imread(f'{F}/f_{int(s) // 2 + 1:04d}.jpg')
a = sys.argv[1:]
if a[0] == 'grid':
    s = a[2]; u0, v0, u1, v1, k = [float(x) for x in a[3:8]] if len(a) > 4 else (0, 0, 640, 360, 2.4); u = V.undistort(pic(s), V.FOV, V.K1) if s.isdigit() else cv2.imread(s); c = cv2.resize(u[int(v0):int(v1), int(u0):int(u1)], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    st = 10 if k >= 4 else 20
    for x in range(int(math.ceil(u0 / st) * st), int(u1), st): X = int((x - u0) * k); cv2.line(c, (X, 0), (X, 6 if x % (st * 5) else 14), (0, 255, 255), 1); cv2.putText(c, str(x), (X + 2, 12), 0, .36, (0, 255, 255), 1); cv2.line(c, (X, c.shape[0]), (X, c.shape[0] - 6), (0, 255, 255), 1)
    for y in range(int(math.ceil(v0 / st) * st), int(v1), st): Y = int((y - v0) * k); cv2.line(c, (0, Y), (6, Y), (0, 255, 0), 1); cv2.putText(c, str(y), (8, Y + 4), 0, .36, (0, 255, 0), 1); cv2.line(c, (c.shape[1], Y), (c.shape[1] - 6, Y), (0, 255, 0), 1)
    cv2.imwrite(a[1], c); print(c.shape)
elif a[0] == 'fit':        # "u v X Y Z" with - for a coordinate not measured, name:init for an unknown shared scalar; prior eye height 1.62 over GROUND (env)
    s = a[1]; g = [float(x) for x in a[2].split()]; T = []; names = []; init = []; spec = []
    for q in a[3:]:
        f = q.split(); row = []
        for x in f[2:5]:
            if ':' in x or not x.lstrip('-').replace('.', '', 1).isdigit():
                n = x.split(':')[0]
                if n not in names: names.append(n); init.append(float(x.split(':')[1]))
                row.append(names.index(n) * 1j + 1j)
            else: row.append(float(x))
        spec.append(row); T.append([np.nan if x == '-' else float(x) for x in f[:2]])
    T = np.array(T); gz = float(os.environ.get('GROUND', g[2] - 1.62)); p = np.array(g[:5] + [g[5] if len(g) > 5 else 0.] + init)
    def pts(p): return np.array([[p[6 + int(c.imag) - 1] if isinstance(c, complex) else c for c in r] for r in spec], float)
    def res(p):
        uv, z = V.project(pts(p), [*p[:5], V.FOV, p[5]]); r = np.where(np.isnan(T), 0, uv - T); r[z < .3] = 99; return np.concatenate([r.ravel(), [(p[2] - gz - 1.62) / (.04 if 'NOG' not in os.environ else float(os.environ['NOG'])), p[5] / .4], (p[6:] - init) / 5.]) 
    N = len(p); lam = 1e-2; r = res(p); m = T.size
    for it in range(300):
        w = 1 / (1 + (r / 3.) ** 2); w[m:] = 1; J = np.stack([(res(p + np.eye(N)[k] * .01) - r) / .01 for k in range(N)], 1); A = J.T @ (J * w[:, None]); b = J.T @ (w * r); d = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), b); c = lambda r: (9 * np.log1p(r[:m] ** 2 / 9)).sum() + (r[m:] ** 2).sum(); r2 = res(p + d)
        if c(r2) < c(r): p, r = p + d, r2; lam = max(lam * .3, 1e-8)
        else: lam *= 4
        if lam > 1e9: break
    cam = [*p[:5], V.FOV, p[5]]; print(s, 'cam x %.2f y %.2f z %.2f yaw %.2f pitch %.2f roll %.2f' % (*p[:5], p[5]), 'eye %.2f' % (p[2] - gz), ' '.join('%s=%.2f' % q for q in zip(names, p[6:]))); R = r[:m].reshape(-1, 2)
    for q, e in zip(a[3:], R): print('   ', q, '-> du %.1f dv %.1f' % (e[0], e[1]))
    K = load(); K[s] = [round(float(v), 3) for v in cam]; json.dump(dict(sorted(K.items(), key=lambda q: int(q[0]))), open(PF, 'w'), indent=0)
elif a[0] == 'at':
    cam = load()[a[1]]; pl = a[2]
    for q in a[3:]:
        u, v = map(float, q.split()[:2]); d = V.unproject(np.array([[u, v]]), np.array([1.]), cam)[0] - np.array(cam[:3]); o = np.array(cam[:3])
        if pl[0] in 'xyz' and pl[1] == '=': i = 'xyz'.index(pl[0]); t = (float(pl[2:]) - o[i]) / d[i]
        else: x0, y0, x1, y1 = map(float, pl[5:].split(',')); n = np.array([y1 - y0, x0 - x1, 0]); t = np.dot(np.array([x0, y0, 0]) - o * [1, 1, 0], n) / np.dot(d, n)
        p = o + d * t; print(f'{q}: x {p[0]:.2f} y {p[1]:.2f} z {p[2]:.2f}' + ('  BEHIND' if t < 0 else ''))
elif a[0] == 'proj':
    cam = load()[a[1]]
    for q in a[2:]: P = np.array([[float(x) for x in q.split()[:3]]]); uv, z = V.project(P, cam); print(q, np.round(uv[0], 1), 'depth', round(float(z[0]), 1))
