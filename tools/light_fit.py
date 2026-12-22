"""Fits the camera of the renderer (exposure, tone curve, white balance, vignette) to the film of the walk, and measures how far the finished picture is from it.

Film and render never line up to the pixel, so distributions are compared: quantiles of colour by hour and distance, medians by material, the sky by hour. Every fourth frame is left out of the fit and only tested.
  light_fit.py frames DIR [SEC,SEC,...]   renders the solved frames (640 x 360) with their linear light and keeps each beside its film frame
  light_fit.py table DIR [-v]             film against render; -v lists every material
  light_fit.py fit DIR                    the camera's numbers, to be copied into kPresets and struct Lens (src/render.cpp)
FILM: folder of film frames, one every 2 s, f_0001.jpg = second 0; CAMS: json, second: [x, y, z, yaw, pitch, fov, roll]. Neither is in this repository."""
import glob, json, os, re, sys
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/tools'); NIGHT = 1020      # from this second on the evening's light
# as in src/render.cpp: exposure, white balance (day, evening), slope, half point, shoulder, saturation, fade of bright blues, vignette, glare
CAM = dict(ed=-.55, ee=-.68, dr=.96, db=1.16, er=.945, eb=1.24, slope=1.02, shoulder=3.5e-4, sat=.82, vig=.45); HALF, FADE, GLARE, WIDTH = 1.45, .35, (.070, .016, .003), (.004, .016, .06)
LUM = np.array([.2126, .7152, .0722]); BGR = LUM[::-1]
INSET = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336], [.0792237451477643, .0791661274605434, .879142973793104]]); OUTSET = np.linalg.inv(INSET)
SKIP = {'GLASS', 'GLOBE', 'LAMPGLOW', 'CURTAINWALL', 'LITROOM'}
def materials(): return [n for n in re.findall(r'\bM_([A-Z0-9_]+)', re.search(r'enum Mat[^{]*\{(.*?)\}', open(R + '/src/world.h').read(), re.S).group(1)) if n != 'LAYERS']      # M_LAYERS is only the count of the first group
def lab(bgr): return cv2.cvtColor(np.asarray(bgr, np.float32).reshape(1, -1, 3) / 255, cv2.COLOR_BGR2LAB)[0]
def blocks(a): return a.reshape(90, 4, 160, 4, -1).mean((1, 3))
def frames(out, secs):
    os.environ['MEASURE'] = '2'; import video_match as v; v.W, v.H = 640, 360; os.makedirs(out, exist_ok=True); cams = json.load(open(os.environ['CAMS'])); e = v.Engine('/tmp/light%d' % os.getpid(), tex=512, frames=12)
    for s in secs or [min((k for k in cams if a <= int(k) < a + 26), key=lambda k: abs(int(k) - a - 13)) for a in range(0, 2020, 26) if any(a <= int(k) < a + 26 for k in cams)]:
        w = e.shot('s', cams[s], v.light(s)); q = np.fromfile(e.out + '/s.lin', '<f4'); p = q[1:].reshape(360, 640, 12)[::-1]; v.W, v.H = 1920, 1080; f = v.undistort(cv2.resize(cv2.imread(os.environ['FILM'] + '/f_%04d.jpg' % (int(s) // 2 + 1)), (1920, 1080), interpolation=cv2.INTER_AREA), v.FOV, v.K1); v.W, v.H = 640, 360
        np.savez_compressed(f'{out}/{int(s):04d}.npz', lum=q[0], hdr=p[..., :3].astype(np.float16), emit=p[..., 7:10].max(-1).astype(np.float16), id=w.id[..., 0].astype(int) - 1, z=w.z, rgb=w.rgb, film=cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA))
    e.close()
def align(film, ren, r=14, step=32, tw=48, th=40):       # film drawn over the render by its outlines; also how well each place matches
    def edges(i): g = np.log(cv2.GaussianBlur(i.astype(np.float32), (0, 0), .8) + 12) @ np.array([.2, .5, .3], np.float32); return cv2.GaussianBlur(np.minimum(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), 1.5), (0, 0), 1.)
    a, b = edges(film), edges(ren); h, w = b.shape; ys, xs = np.arange(step // 2, h, step), np.arange(step // 2, w, step); O = np.zeros((len(ys), len(xs), 3), np.float32); A = cv2.copyMakeBorder(a, r + th, r + th, r + tw, r + tw, cv2.BORDER_REFLECT)
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            y0, y1, x0, x1 = max(0, y - th), min(h, y + th), max(0, x - tw), min(w, x + tw); t = b[y0:y1, x0:x1]
            if t.std() > .02: _, m, _, p = cv2.minMaxLoc(cv2.matchTemplate(A[y0 + th:y1 + 2 * r + th, x0 + tw:x1 + 2 * r + tw], t, cv2.TM_CCOEFF_NORMED)); O[i, j] = p[0] - r, p[1] - r, m
    D = O.copy()
    for i in range(len(ys)):       # weighted median of the neighbours keeps lone wrong matches out
        for j in range(len(xs)):
            n = O[max(0, i - 1):i + 2, max(0, j - 1):j + 2].reshape(-1, 3); q = np.maximum(n[:, 2] - .25, 0) ** 2 + 1e-6
            for k in range(2): o = np.argsort(n[:, k]); D[i, j, k] = n[o, k][np.searchsorted(np.cumsum(q[o]), q.sum() / 2)]
    D[..., 2] *= np.where(np.hypot(*(O[..., :2] - D[..., :2]).transpose(2, 0, 1)) > 3, .5, 1); F = cv2.resize(D, (w, h)); y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(film, x + F[..., 0], y + F[..., 1], cv2.INTER_LINEAR), F[..., 2]
def glare(hdr):       # the light at the three widths of the lens glare
    B, t = [], np.minimum(hdr.astype(np.float32), 300)
    for _ in range(6): t = cv2.resize(cv2.GaussianBlur(t, (0, 0), 1.), (max(2, t.shape[1] // 2), max(2, t.shape[0] // 2)), interpolation=cv2.INTER_AREA); B.append(cv2.resize(t, (160, 90), interpolation=cv2.INTER_LINEAR if t.shape[1] < 160 else cv2.INTER_AREA))
    out = 0
    for a, w in zip(GLARE, WIDTH): k = np.clip(np.log2(w * hdr.shape[0]) - 1, 0, 5); i = min(int(k), 4); out = out + a * (B[i] * (i + 1 - k) + B[i + 1] * (k - i))
    return out
def gather(d):       # 4 x 4 pixel blocks of one material that line up with the film, and blocks of sky
    X = {}; rows = []
    for p in sorted(glob.glob(d + '/*.npz')):
        q = dict(np.load(p)); s = int(os.path.basename(p)[:4]); film, seen = align(q['film'], q['rgb']); ok = cv2.erode((q['film'].max(-1) > 4).astype(np.uint8), np.ones((5, 5))) > 0; geo = q['z'] > 0; i = q['id']; one = geo & ok & (seen > .45) & (q['emit'] < .02)
        for t in ((0, 1), (1, 0), (0, -1), (-1, 0)): one &= np.roll(i, t, (0, 1)) == i
        y, x = np.mgrid[0:90, 0:160]; r2 = (((x + .5) / 160 - .5) * 640 / 360 * .8) ** 2 + ((y + .5) / 90 - .5) ** 2; far = cv2.distanceTransform(geo.astype(np.uint8), cv2.DIST_L2, 3); H, G = blocks(q['hdr'].astype(np.float32)), glare(q['hdr'])
        for sky, m, f in ((0, blocks(one.astype(float))[..., 0] > .99, film), (1, cv2.erode((blocks((~geo & ok).astype(float))[..., 0] > .99).astype(np.uint8), np.ones((3, 3))) > 0, q['film'])):
            if m.sum() > 60: rows.append((H[m], G[m], blocks(f)[m], blocks(q['rgb'])[m], np.stack([np.full(m.sum(), s), blocks(i.astype(float))[..., 0][m].round(), blocks(np.minimum(q['z'], 1e4))[..., 0][m], r2[m], np.full(m.sum(), sky), blocks(far)[..., 0][m], np.full(m.sum(), float(q['lum']))], 1)))
    a, b, c, e, m = (np.concatenate(v) for v in zip(*rows)); return dict(h=a, g=b, u=c, r=e, s=m[:, 0], m=m[:, 1].astype(int), z=m[:, 2], r2=m[:, 3], sky=m[:, 4] > 0, edge=m[:, 5], lum=m[:, 6])
def shade(X, p):       # shaders/post.frag
    e = X['s'] >= NIGHT; c = (X['h'] + X['g']) * (np.exp2(-X['lum'] + np.where(e, p['ee'], p['ed'])) * .27 * np.maximum(1 - p['vig'] * X['r2'], .3))[:, None] * np.where(e[:, None], [p['er'], 1, p['eb']], [p['dr'], 1, p['db']])
    y = np.minimum((np.maximum(c @ INSET, 1e-7) / .18) ** p['slope'], 60); v = np.minimum(y * (1 + p['shoulder'] * y ** 3) / (y + HALF), 1); l = (v @ LUM)[:, None]; t = np.clip((l - .6) / .4, 0, 1); blue = np.clip((v[:, 2:] - v[:, :1]) * 8, 0, 1); return np.clip((l + (v - l) * p['sat'] * (1 - FADE * t * t * (3 - 2 * t) * blue)) @ OUTSET, 0, 1)[:, ::-1] * 255
def groups(X):
    e = X['s'] >= NIGHT; w = ~X['sky']; N = materials(); D = [w & (e == k) & (X['z'] >= a) & (X['z'] < b) for k in (0, 1) for a, b in ((0, 12), (12, 30), (30, 80), (80, 500))] + [w & (e == k) & (X['z'] > 25) & (X['edge'] < 14) for k in (0, 1)]
    C = {(k, m): w & (e == k) & (X['m'] == m) for k in (0, 1) for m in np.unique(X['m'][w]) if m < len(N) and N[m] not in SKIP}; S = [X['sky'] & (X['s'] >= a) & (X['s'] < b) for a, b in ((0, 500), (500, NIGHT), (NIGHT, 1420), (1420, 2100))]; return [g for g in D if g.sum() > 500], {k: g for k, g in C.items() if g.sum() > 150}, [g for g in S if g.sum() > 300]
def errors(X, G, L, U):
    q = lambda v, g, p: np.quantile(v[g], p, 0); P = [.02, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .98]; b = np.concatenate([(np.median(L[g], 0) - np.median(U[g], 0)) * min(1, (g.sum() / 4000) ** .5) for g in G[1].values()])
    return [np.concatenate([((q(L, g, P) - q(U, g, P)) * [1, 1.5, 1.5]).ravel() for g in G[0]]) / 3, np.clip(b, -8, 8) * .7, np.concatenate([(q(L, g, [.25, .5, .75]) - q(U, g, [.25, .5, .75])).ravel() for g in G[2]]) * .35]
def fit(d):
    from scipy.optimize import least_squares
    X = gather(d); S = np.unique(X['s']); part = lambda k: {a: b[np.isin(X['s'], k)] for a, b in X.items()}; A, B = part(np.delete(S, slice(None, None, 4))), part(S[::4]); keys = list(CAM); f0 = np.array([CAM[k] for k in keys]); f0[keys.index('shoulder')] *= 1e4
    def cam(x): p = dict(zip(keys, map(float, x))); p['shoulder'] *= 1e-4; return p
    def run(Y): G, U = groups(Y), lab(Y['u']); return lambda x: errors(Y, G, lab(shade(Y, cam(x))), U)
    a, b = run(A), run(B); r = least_squares(lambda x: np.concatenate(a(x)), f0, bounds=([-3, -3, .5, .5, .5, .5, .4, 0, .2, 0], [2, 2, 2, 2, 2, 2, 2, 50, 2, 1]), diff_step=.01, loss='soft_l1', f_scale=3, max_nfev=40)
    for t, e, x in (('fitted frames, as set', a, f0), ('fitted frames, fitted', a, r.x), ('other frames, as set', b, f0), ('other frames, fitted', b, r.x)): print('%-22s distributions %.2f  materials %.2f  sky %.2f' % (t, *(np.sqrt((v ** 2).mean()) for v in e(x))))
    print(' '.join('%s %.3g' % q for q in cam(r.x).items()))
def table(d, full):
    X = gather(d); N = materials(); w = ~X['sky']; u, r = X['u'] @ BGR, X['r'] @ BGR; G = groups(X); U, L = lab(X['u']), lab(X['r']); E = []
    for (k, m), g in G[1].items():
        a, b = np.median(X['u'][g], 0)[::-1], np.median(X['r'][g], 0)[::-1]; E.append((np.linalg.norm(np.median(U[g], 0) - np.median(L[g], 0)), g.sum() ** .5))
        if full: print('  %-13s %6d %s  film %3d %3d %3d  ours %3d %3d %3d  dE %.1f' % (N[m], g.sum(), ('day    ', 'evening')[k], *a.round(), *b.round(), E[-1][0]))
    E = np.array(E); print('%d blocks, %d frames; material medians dE %.2f; median block dE %.2f' % (w.sum(), len(np.unique(X['s'])), (E[:, 0] * E[:, 1]).sum() / E[:, 1].sum(), np.median(np.linalg.norm(U[w] - L[w], axis=1))))
    print('luma at 1 5 25 50 75 95 99 %: film', np.percentile(u[w], [1, 5, 25, 50, 75, 95, 99]).round().astype(int), 'ours', np.percentile(r[w], [1, 5, 25, 50, 75, 95, 99]).round().astype(int)); c = lambda v: np.median(np.ptp(v[w & (u > 30)], 1)); print('median chroma: film %.1f ours %.1f' % (c(X['u']), c(X['r'])))
    print('more than 25 m away, ours - film, by pixels from the sky:', ' '.join('%d-%d: %+.1f' % (a, b, np.median((r - u)[w & (X['z'] > 25) & (X['edge'] >= a) & (X['edge'] < b)])) for a, b in ((2, 12), (12, 30), (30, 80), (80, 400))))
    for a, b in ((0, NIGHT), (NIGHT, 1420), (1420, 2100)): g = X['sky'] & (X['s'] >= a) & (X['s'] < b); print('sky %4d to %4d s: film' % (a, b), np.median(X['u'][g], 0)[::-1].round().astype(int), 'ours', np.median(X['r'][g], 0)[::-1].round().astype(int)) if g.any() else None
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) > 1 and a[0] == 'frames': frames(a[1], a[2].split(',') if len(a) > 2 else None)
    elif len(a) > 1 and a[0] == 'fit': fit(a[1])
    elif len(a) > 1 and a[0] == 'table': table(a[1], '-v' in a)
    else: sys.exit(__doc__)
