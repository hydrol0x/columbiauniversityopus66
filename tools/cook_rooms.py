"""Pictures of rooms (tools/blender/rooms.py) made ready for shaders/rooms.glsl: python3 tools/cook_rooms.py EXRDIR assets/textures/rooms [NAME ...]
NAME_l.jpg: the room by its own lamps, NAME_d.jpg: by the light that falls in at the front (sRGB; times the gain in rooms.txt, the mean of the picture is then .5 by its lamps and .6 by day), NAME_z.png: red distance from the front in room depths, green 0 plain, 128 painted wall, 255 lamp. rooms.txt: name, width, depth, height, gain of the lamps, gain of the day.
Noise is taken out with Intel's Open Image Denoise if OIDN names its library, else with a filter led by slope and distance."""
import sys, os, ctypes, numpy as np; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; import cv2
def load(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a is None:      # an OpenCV without OpenEXR
        import OpenEXR; c = OpenEXR.File(p, separate_channels=True).channels(); g = lambda n: next((v.pixels for k, v in c.items() if k.split('.')[-1] == n), None); r = [g(n) for n in 'RGB']; r = [next(iter(c.values())).pixels] * 3 if r[0] is None else r; return np.stack(r, -1).astype(np.float32).copy(order='C')
    return a[..., ::-1].astype(np.float32).copy(order='C')
def oidn(c, a, n):
    L = ctypes.CDLL(os.environ['OIDN']); V = ctypes.c_void_p
    for f in ('oidnNewDevice', 'oidnNewFilter'): getattr(L, f).restype = V
    d = V(L.oidnNewDevice(0)); L.oidnCommitDevice(d); f = V(L.oidnNewFilter(d, b'RT')); o = np.zeros_like(c); h, w, _ = c.shape
    for k, im in ((b'color', c), (b'albedo', a), (b'normal', n), (b'output', o)): L.oidnSetSharedFilterImage(f, k, im.ctypes.data_as(V), 3, ctypes.c_size_t(w), ctypes.c_size_t(h), ctypes.c_size_t(0), ctypes.c_size_t(12), ctypes.c_size_t(w * 12))
    L.oidnSetFilter1b(f, b'hdr', True); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = ctypes.c_char_p(); 
    if L.oidnGetDeviceError(d, ctypes.byref(e)): print('oidn', e.value)
    L.oidnReleaseFilter(f); L.oidnReleaseDevice(d); return o
def guided(c, a, n, z):
    q = np.log1p(c / np.maximum(a, .03)); 
    for s in (1, 2, 4, 8):
        S = np.zeros_like(q); W = np.zeros(q.shape[:2] + (1,), np.float32)
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                r = lambda im: np.roll(im, (dy * s, dx * s), (0, 1)); w = np.exp(-(dx * dx + dy * dy) / 4 - 24 * ((r(n) - n) ** 2).sum(-1, keepdims=True) - np.abs(r(z) - z) * 14 / s - ((r(q) - q) ** 2).sum(-1, keepdims=True) * 1.5); S += w * r(q); W += w
        q = S / W
    return np.expm1(q) * np.maximum(a, .03)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
LEVEL, WARMTH = {'marblehall': .15, 'hamhall': .28}, {'marblehall': .25, 'hamhall': .45, 'mathroom': .6, 'oldclass': .6, 'scholar': .45, 'dept': .6, 'narrow': .55, 'gradroom': .5}      # halls of pale marble under few warm lamps: how bright beside a common room, and how much of the lamps' colour the eye takes away (.8 elsewhere)
def one(src, dst, name):      # rods and chains thinner than the search can hit lose their depth and lie on what is behind them
    g = {k: load(f'{src}/{name}.{k}0001.exr') for k in ('lamp', 'day', 'alb', 'nrm', 'z', 'mat')}; W, D, H = map(float, open(f'{src}/{name}.txt').read().split()); z = g['z'][..., :1] / D - 1.25; lamp = g['mat'][..., 0] > 1.5; wall = (g['mat'][..., 0] > .5) & ~lamp; a = np.clip(g['alb'], 0, 1); out = {}; gain = {}
    lum = lambda c: c @ np.array([.2126, .7152, .0722], np.float32)
    for k in ('lamp', 'day'):
        c = np.nan_to_num(g[k]); m = lum(c); top = np.percentile(m[~lamp], 99.9) * 3 + 1e-6; c = c * np.minimum(1, top / np.maximum(m, 1e-9))[..., None] if k == 'day' else c; c = oidn(c, a, g['nrm']) if os.environ.get('OIDN') else guided(c, a, g['nrm'], z)
        if k == 'lamp': q = (c / np.maximum(a, .05))[~lamp].mean(0); q = q / lum(q); c = c / q ** WARMTH.get(name, .8)      # an eye among such lamps takes them for nearly white
        mid = float(lum(np.maximum(c, 0))[~lamp].mean()) / (.5 if k == 'lamp' else .6); c = np.maximum(c, 0) / mid; g1 = gain[k] = float(np.clip(np.percentile(c[~lamp].max(-1), 99.4), .5, 8)); c = c / g1
        if k == 'lamp': c[lamp] = c[lamp] / np.maximum(c[lamp].max(-1, keepdims=True), 1e-6)
        out[k] = c; print(f'{name:12s} {k} light {mid:.4f}  gain {g1:.2f}  mean {lum(c)[~lamp].mean() * g1:.3f}', flush=True)
    os.makedirs(dst, exist_ok=True)
    for k, s in (('lamp', 'l'), ('day', 'd')): cv2.imwrite(f'{dst}/{name}_{s}.jpg', (srgb(out[k]) * 255 + .5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    m = np.zeros(z.shape[:2] + (3,), np.uint8); m[..., 2] = np.clip(z[..., 0] * 255 + .5, 0, 255); m[..., 1] = np.where(lamp, 255, np.where(wall, 128, 0)); m[..., 2] = cv2.medianBlur(m[..., 2], 5); cv2.imwrite(f'{dst}/{name}_z.png', m); return f"{name} {W} {D} {H} {gain['lamp'] * LEVEL.get(name, 1):.3f} {gain['day'] * (.6 + .4 * LEVEL.get(name, 1)):.3f}"
if __name__ == '__main__':
    src, dst = sys.argv[1:3]; t = f'{dst}/rooms.txt'; got = {l.split()[0]: l for l in open(t).read().splitlines()} if os.path.exists(t) else {}
    for n in sys.argv[3:] or sorted(f[:-4] for f in os.listdir(src) if f.endswith('.txt')): got[n] = one(src, dst, n)
    open(t, 'w').write('\n'.join(got[n] for n in sorted(got)) + '\n')
