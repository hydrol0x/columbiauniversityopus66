"""Solves where a photograph or video frame was taken from by matching it with the engine's own render, then reports how far the model is from the picture.

Needs onnxruntime, opencv and the EfficientLoFTR weights (eloftr_outdoor_opt.onnx, SpatialHub/efficient-loftr-onnx on Hugging Face, Apache 2.0). Reference pictures are only measured, never copied into assets.
  Engine(...)            keeps one renderer running and returns colour, material, normal and depth for a camera
  solve(eng, img, cam)   refines a guessed camera; returns the camera, matched points, inliers and residuals in pixels"""
import math, os, subprocess, sys
import cv2, numpy as np, onnxruntime as ort
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 640, 360
class Engine:
    def __init__(s, out, tex=256, frames=1, env=None, disp=None):
        s.out = out; os.makedirs(out, exist_ok=True); e = dict(os.environ, MEASURE=os.environ.get('MEASURE', '1'), LP_NUM_THREADS='3')
        s.p = subprocess.Popen(['xvfb-run', '-a', '-s', '-screen 0 1280x800x24', f'{R}/build/morningside', '--tex', str(tex), '--shots', '-', out, '--size', str(W), str(H), '--frames', str(frames)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=e)
    def shot(s, name, cam, preset='overcast'):
        s.p.stdin.write(f'{name} {preset} ' + ' '.join('%.4f' % v for v in cam) + '\n'); s.p.stdin.flush()
        while True:
            l = s.p.stdout.readline()
            if not l: raise RuntimeError('renderer stopped')
            if l.startswith('done'): break
        return read(f'{s.out}/{name}')
    def close(s):
        s.p.stdin.close()
        try: s.p.wait(5)
        except subprocess.TimeoutExpired: s.p.terminate()
class View: pass
# the camera's white balance and the falling light, fitted to the footage: how far the light has gone towards the blue hour at each second of the tour
LIGHT = [(1000, 0), (1080, .36), (1200, .84), (1320, .56), (1440, .38), (1700, .30), (1920, .45), (2160, .45), (2280, .84), (2400, .9)]
def light(sec): d = float(np.interp(float(sec), *zip(*LIGHT))); return 'overcast' if d < .05 else f'evening:{d:.2f}'
def read(path):
    b = open(path + '.msr', 'rb').read(); w, h = np.frombuffer(b, '<i4', 2); v = View(); v.cam = np.frombuffer(b, '<f4', 7, 8).astype(float); v.ground = float(np.frombuffer(b, '<f4', 1, 36)[0]); v.id = np.frombuffer(b, 'u1', w * h * 4, 40).reshape(h, w, 4); v.z = np.frombuffer(b, '<f4', w * h, 40 + w * h * 4).reshape(h, w); v.rgb = cv2.imread(path + '.jpg'); return v
# camera: x y z yaw pitch fov roll (degrees); pixel coordinates have y down
def basis(yaw, pitch, roll):
    a, b, r = (math.radians(q) for q in (yaw, pitch, roll)); f = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]); u0 = np.array([0, 0, 1.]) * math.cos(r) + np.array([math.sin(a), -math.cos(a), 0]) * math.sin(r); s = np.cross(f, u0); s /= np.linalg.norm(s); return np.stack([s, -np.cross(s, f), f])
def focal(fov): return H / 2 / math.tan(math.radians(fov) / 2)
FOV, K1, K2 = 55.5, -.08, .01         # the walking tour's lens, fitted to surveyed buildings over many frames
def distort(xy, k): r2 = (xy ** 2).sum(-1, keepdims=True); return xy * (1 + k * r2 + (K2 if k else 0) * r2 * r2)
def project(P, cam, k=0.):
    q = (P - np.array(cam[:3])) @ basis(cam[3], cam[4], cam[6]).T; z = q[:, 2]; xy = distort(q[:, :2] / np.maximum(z, 1e-3)[:, None], k); return xy * focal(cam[5]) + [W / 2, H / 2], z
def unproject(px, z, cam): d = np.concatenate([(px - [W / 2, H / 2]) / focal(cam[5]), np.ones((len(px), 1))], 1) * z[:, None]; return d @ basis(cam[3], cam[4], cam[6]) + np.array(cam[:3])
def undistort(img, fov, k):
    f = focal(fov); y, x = np.mgrid[0:H, 0:W].astype(np.float32); p = np.stack([(x - W / 2 + .5) / f, (y - H / 2 + .5) / f], -1); q = distort(p, k) * f; return cv2.remap(img, (q[..., 0] + W / 2 - .5).astype(np.float32), (q[..., 1] + H / 2 - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
_net = None
def _match(a, b):
    global _net
    if _net is None: o = ort.SessionOptions(); o.intra_op_num_threads = 3; o.log_severity_level = 3; _net = ort.InferenceSession(os.environ.get('ELOFTR', 'eloftr_outdoor_opt.onnx'), o, providers=['CPUExecutionProvider'])
    def prep(i): g = cv2.cvtColor(i, cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(2., (8, 5)).apply(g); return cv2.copyMakeBorder(g, 0, 384 - H, 0, 0, cv2.BORDER_REPLICATE)[None, None].astype(np.float32) / 255
    p, q, c = _net.run(None, {'image0': prep(a), 'image1': prep(b)}); m = (c > .25) & (p[:, 1] < H - 2) & (q[:, 1] < H - 2); return p[m] + .5, q[m] + .5, c[m]
# The network crashes the process when two pictures share nothing, so it runs in a child that is restarted when that happens.
_child = None
def _serve(c):
    while True:
        a = c.recv()
        try: r = _match(*a)
        except Exception: r = (np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0))
        c.send(r)
def match(a, b):
    global _child
    if _child is None: import multiprocessing as mp; x, y = mp.Pipe(); p = mp.get_context('fork').Process(target=_serve, args=(y,), daemon=True); p.start(); y.close(); _child = (p, x)
    try: _child[1].send((a, b)); return _child[1].recv()
    except (EOFError, ConnectionError, OSError): _child = None; return np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0)
def fit(P, uv, cam, k, free_fov, w=None, iters=40, ground=None):
    """robust least squares (Cauchy) over position, yaw, pitch, roll and optionally fov and distortion"""
    cam = np.array(cam, float); names = [0, 1, 2, 3, 4, 6] + ([5] if free_fov else []); step = {0: .01, 1: .01, 2: .01, 3: .02, 4: .02, 5: .05, 6: .02}; lam = 1e-3; w0 = np.ones(len(P)) if w is None else w
    def res(c, k): uv2, z = project(P, c, k); r = uv2 - uv; r[z < .3] = 60; return r
    def cost(r, s, c): return (w0 * s * s * np.log1p((r ** 2).sum(1) / (s * s))).sum() + prior(c)[0]
    def prior(c):           # a hand-held camera: about 1.6 m above the ground and level
        t = [] if ground is None else [(2, c[2] - ground - 1.6, 3000.)]; t.append((6, c[6], 150.)); return sum(q * d * d for _, d, q in t), t
    for it in range(iters):
        s = max(2., 12. * .8 ** it); r = res(cam, k); w = w0 / (1 + (r ** 2).sum(1) / (s * s)); J = []
        for n in names: c = cam.copy(); c[n] += step[n]; J.append((res(c, k) - r) / step[n])
        if free_fov == 2: J.append((res(cam, k + .002) - r) / .002)
        J = np.stack(J, -1); A = np.einsum('i,ijk,ijl->kl', w, J, J); g = np.einsum('i,ijk,ij->k', w, J, r); c0 = cost(r, s, cam)
        for n, d, q in prior(cam)[1]: i = names.index(n); A[i, i] += q; g[i] += q * d
        for _ in range(6):
            d = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g); c = cam.copy()
            for i, n in enumerate(names): c[n] += d[i]
            k2 = k + (d[-1] if free_fov == 2 else 0)
            if cost(res(c, k2), s, c) < c0: cam, k = c, k2; lam = max(lam * .3, 1e-7); break
            lam *= 5
    r = np.sqrt((res(cam, k) ** 2).sum(1)); return cam, k, r
def solve(eng, img, cam, k=0., free_fov=0, preset='overcast', rounds=3, name='probe', verbose=False):
    best = None; cam = np.array(list(cam) + [0] * (7 - len(cam)), float)
    for it in range(rounds):
        v = eng.shot(name, cam, preset); cam = v.cam.copy(); cam[3] = math.degrees(cam[3]); cam[4] = math.degrees(cam[4]); cam[6] = math.degrees(cam[6]); p, q, c = match(v.rgb, img); xi, yi = np.clip(p.astype(int), 0, [W - 1, H - 1]).T; z = v.z[yi, xi]; g = (z > .5) & (z < 900)
        if g.sum() < 24: return best or dict(cam=cam, n=int(g.sum()), inl=0, res=99., view=v, ok=False)
        P = unproject(p[g], z[g], cam); uv = q[g]; at = cam.copy(); ini = None
        K = np.array([[focal(cam[5]), 0, W / 2], [0, focal(cam[5]), H / 2], [0, 0, 1]]); f = focal(cam[5]); und = (uv - [W / 2, H / 2]) / f
        for _ in range(5): r2 = (und ** 2).sum(1, keepdims=True); und = (uv - [W / 2, H / 2]) / f / (1 + k * r2 + (K2 if k else 0) * r2 * r2)
        und = und * f + [W / 2, H / 2]; ok, rv, tv, inl = cv2.solvePnPRansac(P.astype(np.float64), und.astype(np.float64), K, None, reprojectionError=6., iterationsCount=3000, confidence=.999, flags=cv2.SOLVEPNP_SQPNP)
        if ok and inl is not None and len(inl) > 20:
            Rm = cv2.Rodrigues(rv)[0]; pos = (-Rm.T @ tv).ravel(); fw = Rm[2]; yaw = math.degrees(math.atan2(fw[1], fw[0])); pit = math.degrees(math.asin(np.clip(fw[2], -1, 1))); b0 = basis(yaw, pit, 0); roll = math.degrees(math.atan2(np.dot(Rm[0], b0[1]), np.dot(Rm[0], b0[0]))); c2 = np.array([*pos, yaw, pit, cam[5], 0.]); best_r = 1e9
            for s in (roll, -roll):
                t = c2.copy(); t[6] = s; r = np.median(np.linalg.norm(project(P, t, k)[0] - uv, axis=1)); 
                if r < best_r: best_r, ini = r, t
        if ini is not None and (abs(ini[2] - v.ground - 1.6) > 6 or np.linalg.norm(ini[:3] - at[:3]) > 80): ini = None
        cands = [fit(P, uv, c, k, free_fov, ground=v.ground) for c in ([cam] if ini is None else [ini, cam])]; cam2, k2, r = max(cands, key=lambda c: (c[2] < 4).sum()); inl = r < 4; d = np.linalg.norm(cam2[:3] - at[:3])
        if verbose: print(f'   round {it}: {g.sum()} matches, {inl.sum()} inliers, median {np.median(r):.2f}px, moved {d:.2f} m, cam {np.round(cam2, 2)}, k {k2:.4f}')
        best = dict(cam=cam2, ground=v.ground, k=k2, n=int(g.sum()), inl=int(inl.sum()), res=float(np.median(r)), view=v, P=P, uv=uv, r=r, at=at, ok=inl.sum() > 60 and inl.mean() > .3)
        cam = cam2; k = k2 if free_fov == 2 else k
        if d < (.12 if it else .05): break
    return best
def outlines(v):
    """where the model's depth, normal or material changes: the lines to lay over the picture"""
    z = np.where(v.z > 0, v.z, 5000.); lz = np.log(z); e = np.zeros((H, W), np.float32); n = v.id[..., 1:].astype(np.float32) / 127.5 - 1
    for ax in (0, 1): d = np.abs(np.diff(lz, axis=ax)); dn = np.abs(np.diff(n, axis=ax)).sum(-1); dm = np.diff(v.id[..., 0].astype(int), axis=ax) != 0; q = (d > .03) | ((dn > .5) & (z[tuple(slice(0, -1) if a == ax else slice(None) for a in (0, 1))] < 200)); e[tuple(slice(0, -1) if a == ax else slice(None) for a in (0, 1))] += q | (dm & (d > .004))
    return e > 0
def overlay(img, v, col=(60, 60, 255)): o = img.copy(); m = outlines(v); o[m] = (o[m] * .25 + np.array(col) * .75).astype(np.uint8); return o
USAGE = """video_match.py solve  OUT.jpg "SEC X Y YAW [PITCH]" ...   solve each video frame from a rough guess (metres, degrees; yaw 0 = +x east, 90 = +y uptown), remember it, and write
                                                                rows of [frame, lens removed | model outlines on it | render]. A bare "SEC" reuses the remembered camera.
video_match.py big    OUT.jpg SEC [PRESET]                      a larger side by side of one solved frame: picture above, render below (1280 wide each)
video_match.py size   SEC U VBASE VTOP [U2]                     how tall (and, with U2, how wide) something is in the picture in metres, if its foot stands on the model's ground at pixel U, VBASE
                                                                (pixels in the 640x360 left panel of "solve"); also what the model has at those pixels
video_match.py colour SEC [SEC ...]                             average colour of each material in the footage and in the render, over the pixels where the two agree, and the linear ratio
video_match.py rank   OUTDIR [SEC ...]                          renders every solved frame (or the ones named), scores it against the footage and writes numbered pairs, worst first, as contact sheets
Environment: FRAMES (folder of f_%04d.jpg, one every 2 s), POSES (json of solved cameras), ELOFTR (weights), WORK (scratch folder)"""
def main(a):
    import json
    if len(a) < 2: print(USAGE); return
    F = os.environ.get('FRAMES', 'frames'); PF = os.environ.get('POSES', 'poses.json'); work = os.environ.get('WORK', '/tmp') + '/vm%d' % os.getpid(); load = lambda: json.load(open(PF)) if os.path.exists(PF) else {}
    def pic(s): i = cv2.imread(f'{F}/f_{int(s) // 2 + 1:04d}.jpg'); return i if i is None or i.shape[1] == 640 else cv2.resize(i, (640, 360), interpolation=cv2.INTER_AREA)
    def keep(s, cam): K = load(); K[str(s)] = [round(float(v), 3) for v in cam]; json.dump(dict(sorted(K.items(), key=lambda q: int(q[0]))), open(PF, 'w'), indent=0)
    global W, H
    if a[0] == 'solve':
        eng = Engine(work); rows = []
        for q in a[2:]:
            v = q.split(); s = int(v[0]); img = pic(s)
            if len(v) > 1:
                r = solve(eng, img, [float(v[1]), float(v[2]), 1.7, float(v[3]), float(v[4]) if len(v) > 4 else 6, FOV], k=K1, name='s'); cam = r['cam']; e = cam[2] - r['view'].ground; ok = r['ok'] and .8 < e < 2.8
                print(f"{s}s {'solved' if ok else 'NOT SOLVED (improve the guess)'}: {r['inl']} of {r['n']} points within 4 px, median {r['res']:.1f} px, x {cam[0]:.1f} y {cam[1]:.1f} yaw {cam[3]:.1f} pitch {cam[4]:.1f}, eye {e:.2f} m above ground", flush=True)
                if ok: keep(s, cam)
            else: cam = np.array(load()[str(s)])
            w = eng.shot('s', cam, light(s)); u = undistort(img, FOV, K1); rows.append(np.hstack([u, overlay(u, w), w.rgb]))
        cv2.imwrite(a[1], np.vstack(rows)); eng.close()
    elif a[0] == 'big':
        cam = load()[a[2]]; u = undistort(pic(a[2]), FOV, K1); W, H = 1280, 720; eng = Engine(work, tex=1024, frames=12); w = eng.shot('s', cam, a[3] if len(a) > 3 else light(a[2])); cv2.imwrite(a[1], np.vstack([cv2.resize(u, (W, H), interpolation=cv2.INTER_CUBIC), w.rgb])); eng.close()
    elif a[0] == 'colour': colour(a[1:], load, pic, work)
    elif a[0] == 'rank': rank(a[1], a[2:], load, pic, work)
    elif a[0] == 'size':
        cam = load()[a[1]]; u, vb, vt = map(float, a[2:5]); eng = Engine(work); w = eng.shot('s', cam); ray = lambda x, y: np.array([(x - W / 2) / focal(cam[5]), (y - H / 2) / focal(cam[5]), 1]) @ basis(cam[3], cam[4], cam[6]); foot = unproject(np.array([[u, vb]]), np.array([w.z[int(vb), int(u)]]), cam)[0]
        d = np.linalg.norm(foot[:2] - cam[:2]); r = ray(u, vt); top = cam[2] + r[2] * d / np.linalg.norm(r[:2]); print(f'foot at x {foot[0]:.2f} y {foot[1]:.2f} z {foot[2]:.2f}, {d:.1f} m away; height {top - foot[2]:.2f} m' + (f'; width {abs(float(a[5]) - u) / focal(cam[5]) * w.z[int(vb), int(u)]:.2f} m' if len(a) > 5 else ''))
        t = unproject(np.array([[u, vt]]), np.array([w.z[int(vt), int(u)]]), cam)[0]; print(f'model at the top pixel: x {t[0]:.2f} y {t[1]:.2f} z {t[2]:.2f} (sky if the camera position)'); eng.close()
def colour(a, load, pic, work):
    import re
    names = [n for n in re.findall(r'M_[A-Z0-9_]+', re.search(r'enum Mat[^{]*\{(.*?)\}', open(R + '/src/world.h').read(), re.S).group(1)) if n != 'M_LAYERS']; eng = Engine(work, tex=512, frames=8); lin = lambda c: ((c / 255.) ** 2.2); S = {}
    for s in [q for q in a if q in load()]:
        cam = load()[s]; u = undistort(pic(s), FOV, K1); w = eng.shot('s', cam, light(s)); e = cv2.dilate(outlines(w).astype(np.uint8), np.ones((3, 3))) > 0; ids = w.id[..., 0].astype(int) - 1; ids[w.z <= 0] = -2; u2, r2 = lin(cv2.GaussianBlur(u, (0, 0), 1.2).astype(float)), lin(w.rgb.astype(float))
        for m in np.unique(ids):
            k = (ids == m) & ~e & (w.z < 260)
            if k.sum() > 250: S.setdefault(m, []).append((s, int(k.sum()), np.median(u2[k], 0)[::-1], np.median(r2[k], 0)[::-1]))
    g = lambda c: '%3d %3d %3d' % tuple((np.clip(c, 0, 1) ** (1 / 2.2) * 255).round())
    for m, rows in sorted(S.items()):
        for s, n, u, r in rows: print(f"{'sky' if m == -2 else names[m] if 0 <= m < len(names) else m:16} {s:>5}s {n:7d} px  footage {g(u)}   render {g(r)}   ratio " + ' '.join('%.2f' % q for q in u / np.maximum(r, 1e-4)))
    # what is left of each material's error once every frame's own exposure and white balance are taken out (alternating medians)
    R_ = {(m, s): np.log(np.maximum(u, 1e-4) / np.maximum(r, 1e-4)) for m, q in S.items() if m >= 0 for s, n, u, r in q}; Wt = {(m, s): n for m, q in S.items() for s, n, u, r in q}; F = {s: np.zeros(3) for _, s in R_}; M = {m: np.zeros(3) for m, _ in R_}
    def med(v, w): v = np.array(v); w = np.sqrt(np.array(w, float)); return np.array([v[o := np.argsort(v[:, c]), c][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)] for c in range(3)])
    for _ in range(12):
        for s in F: q = [k for k in R_ if k[1] == s]; F[s] = med([R_[k] - M[k[0]] for k in q], [Wt[k] for k in q])
        for m in M: q = [k for k in R_ if k[0] == m]; M[m] = med([R_[k] - F[k[1]] for k in q], [Wt[k] for k in q]) * len(q) / (len(q) + 1.)
    print('material: multiply the render by (R G B) to meet the footage; frames; spread')
    for m in sorted(M): q = [k for k in R_ if k[0] == m]; e = np.exp(M[m]); print(f"{names[m]:14} {e[0]:.2f} {e[1]:.2f} {e[2]:.2f}   {len(q):2d}   {np.mean([np.abs(R_[k] - F[k[1]] - M[m]).mean() for k in q]):.2f}")
    eng.close()
def score(u, r):
    """colour difference (CIE76, in 40 px blocks) and structure difference (1 - best correlation of edge maps within 6 px, in 80 px blocks); lens-black corners are left out"""
    ok = cv2.erode((u.max(-1) > 4).astype(np.uint8), np.ones((5, 5))).astype(np.float32); lab = lambda i: cv2.cvtColor(i.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); box = lambda i: cv2.resize(i, (16, 9), interpolation=cv2.INTER_AREA)
    k = box(ok) > .7; dE = np.sqrt(((box(lab(u)) - box(lab(r))) ** 2).sum(-1)); dE[~k] = np.nan
    def edge(i): g = cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2); m = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); return cv2.GaussianBlur(m, (0, 0), 1.)
    a, b = edge(u) * ok, edge(r) * ok; S = np.full((4, 8), np.nan)
    for j in range(4):
        for i in range(8):
            y, x = j * 90, i * 80; t = b[y + 6:y + 84, x + 6:x + 74]
            if ok[y:y + 90, x:x + 80].mean() < .8 or (t.std() < 3 and a[y:y + 90, x:x + 80].std() < 3): continue
            S[j, i] = 1 - max(0., float(cv2.matchTemplate(a[y:y + 90, x:x + 80], t, cv2.TM_CCOEFF_NORMED).max()) if t.std() > .5 else 0.)
    return float(np.nanmean(dE)), float(np.nanmean(S)) if np.isfinite(S).any() else 0., dE, S
def rank(out, secs, load, pic, work):
    os.makedirs(out, exist_ok=True); K = load(); eng = Engine(work, tex=512, frames=5); T = []
    for s in [q for q in secs or list(K) if q in K or print(f'{q}s has no solved camera, skipped')]:
        u = undistort(pic(s), FOV, K1); r = eng.shot('s', K[s], light(s)).rgb; c, e, dE, S = score(u, r); T.append((c / 25 + e, int(s), c, e, np.hstack([u, r])))
        p = T[-1][4]
        for j in range(4):
            for i in range(8):
                if np.isfinite(S[j, i]) and S[j, i] > .8: cv2.rectangle(p, (W + i * 80 + 2, j * 90 + 2), (W + i * 80 + 77, j * 90 + 87), (60, 60, 255), 1)
        cv2.putText(p, f'{s}s  colour {c:.0f}  structure {e:.2f}', (8, 20), 0, .55, (0, 255, 255), 2)
    eng.close(); T.sort(key=lambda t: -t[0])
    for t in T: print(f'{t[1]:5d}s  colour {t[2]:5.1f}  structure {t[3]:.2f}')
    print(f'mean of {len(T)}: colour {np.mean([t[2] for t in T]):.1f}, structure {np.mean([t[3] for t in T]):.3f}')
    for k in range(0, len(T), 5): cv2.imwrite(f'{out}/rank_{k // 5:02d}.jpg', np.vstack([t[4] for t in T[k:k + 5]]))
if __name__ == '__main__': main(sys.argv[1:])
