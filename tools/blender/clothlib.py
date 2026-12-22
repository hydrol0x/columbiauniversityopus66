"""Clothing for the statues: thin pleated shells with real hems and openings, wrinkled sleeves and breeches (all sculpted into a sculptlib.Grid)."""
from figurelib import *
def prof_at(prof, z):
    q = spline(np.asarray(prof, float), 8); q = q[np.argsort(q[:, 0])]; return [np.interp(z, q[:, 0], q[:, i]).astype(np.float32) for i in range(1, 5)]
def pleats(n, amp, seed=0, sway=.35, sharp=.75, base=.35, lean=0.):
    """fold(th, z) for cloth(): n folds round the axis with uneven heights; amp: function of z (metres)"""
    rs = np.random.RandomState(seed); tab = rs.uniform(.35, 1., n).astype(np.float32); a, b, c = rs.uniform(0, 6, 3)
    def f(th, z):
        u = th * n / (2 * PI) + sway * np.sin(z * 2.6 + a) + lean * z + .30 * np.sin(th * 2 + b) + .18 * np.sin(th * 3 + z * 3 + c); i = np.floor(u).astype(int) % n; return amp(z) * (tab[i] * np.abs(np.sin(PI * u)) ** sharp - base)
    return f
def cloth(G, prof, fold=None, span=None, thick=None, hem=None, k=.006, sym=True):
    """prof rows (z, cx, cy, rx, ry): elliptical shell about a vertical axis. th = 0 at the front (-y), + towards +x.
    span(z) -> (a0, a1): kept angles (of |th| when sym); thick: shell thickness (None = solid); hem(th) -> extra height of the lower edge"""
    p = np.asarray(prof, float); z0, z1 = p[:, 0].min(), p[:, 0].max(); m = .07; lo = V((p[:, 1] - p[:, 3]).min() - m, (p[:, 2] - p[:, 4]).min() - m, z0); hi = V((p[:, 1] + p[:, 3]).max() + m, (p[:, 2] + p[:, 4]).max() + m, z1)
    def fn(P):
        x, y, z = P; zz = z.ravel(); cx, cy, rx, ry = prof_at(prof, zz); dx = x - cx; dy = y - cy; q = np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2); g = np.sqrt((dx / rx ** 2) ** 2 + (dy / ry ** 2) ** 2); d = q * (q - 1) / np.maximum(g, 1e-4); th = np.arctan2(dx, -dy)
        if fold is not None: d = d - fold(th, zz)
        if thick: d = np.maximum(d, -(d + thick))
        if span is not None: a0, a1 = span(zz); r = np.sqrt(dx * dx + dy * dy); t = np.abs(th) if sym else th; d = np.maximum(d, np.maximum(a0 - t, t - a1) * r)
        return np.maximum(d, np.maximum(z0 + (hem(th) if hem else 0) - z, z - z1)).astype(np.float32)
    G.apply(lo, hi, k, fn)
def wrap(G, a, b, r, amp=.012, freq=5., inn=(0, -1, 0), env=(1., 1.), seed=0, k=.03, tilt=.45, sharp=.8):
    """wrinkled tube of cloth from a to b; r = radii along it, inn = side where the folds gather, env = fold strength at each end"""
    a, b = L(a), L(b); ax = b - a; ln = np.linalg.norm(ax); z = ax / ln; i = L(inn); i = unit(i - z * (i @ z)); j = np.cross(z, i); r = np.asarray(r, float); m = r.max() + abs(amp) * 1.3; rs = np.random.RandomState(seed); p1, p2 = rs.uniform(0, 6, 2); tab = rs.uniform(.45, 1, 64).astype(np.float32); kn = np.linspace(0, 1, len(r))
    def fn(P):
        q = [P[c] - a[c] for c in range(3)]; t = (q[0] * z[0] + q[1] * z[1] + q[2] * z[2]) / ln; tc = np.clip(t, 0, 1); q = [q[c] - ax[c] * tc for c in range(3)]; u = q[0] * i[0] + q[1] * i[1] + q[2] * i[2]; v = q[0] * j[0] + q[1] * j[1] + q[2] * j[2]; ph = np.arctan2(v, u); w = tc * freq + tilt * np.cos(ph - .5) + .25 * np.sin(2 * ph + p1) + .2 * np.sin(tc * 9 + p2)
        return np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - np.interp(tc, kn, r) - amp * (env[0] + (env[1] - env[0]) * tc) * (.62 + .38 * np.cos(ph)) * (tab[np.floor(w).astype(int) % 64] * np.abs(np.sin(PI * w)) ** sharp - .3)
    G.apply(np.minimum(a, b) - m, np.maximum(a, b) + m, k, fn)
def sleeve(G, sh, el, wr, r=(.098, .092, .086, .076, .070), amp=.014, seed=0, k=.03, end=1.):
    sh, el, wr = L(sh), L(el), L(wr); inn = (sh + wr) / 2 - el; wrap(G, sh, el, (r[0], r[1], r[2]), amp, 4.2, inn, (.45, 1.25), seed, k); wrap(G, el, lerp(el, wr, end), (r[2], r[3], r[4]), amp, 4., inn, (1.25, .5), seed + 1, k)
def edge(G, prof, ang, z0, z1, r, n=14, off=0., k=.008, side=0, sp=2):
    """rolled hem or lapel edge: a cord following cloth(prof) at angle ang(z) from z0 to z1"""
    for s in ((1, -1) if side == 0 else (side,)):
        z = np.linspace(z0, z1, n); cx, cy, rx, ry = prof_at(prof, z); t = s * A([ang(q) for q in z]); d = np.stack([np.sin(t), -np.cos(t)], 1); rad = 1 / np.sqrt((d[:, 0] / rx) ** 2 + (d[:, 1] / ry) ** 2) + off; G.tube(np.stack([cx + d[:, 0] * rad, cy + d[:, 1] * rad, z], 1), r, k, sp=sp)
def lock(G, pts, r, cen, n=4, k=.012, groove=.008, seed=0, sp=6, wave=.08):
    """thick tress of hair scored with n strand lines on its outer side; works in the grid's local frame. cen = middle of the skull"""
    rs = np.random.RandomState(seed); q = spline(np.column_stack([L(pts), r]), sp); m = len(q); c = q[:, :3]; rr = q[:, 3] * (1 + wave * np.sin(np.arange(m) * .8 + rs.uniform(0, 6))); G.tube(c, rr, k); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = c - L(cen); O -= T * (O * T).sum(1, keepdims=True); O /= np.maximum(np.linalg.norm(O, axis=1, keepdims=True), 1e-6); N = np.cross(T, O)
    for i in range(n): ph = math.radians(-60 + 120 * (i + .5) / n + rs.uniform(-6, 6)) + .10 * np.sin(np.arange(m) * .5 + rs.uniform(0, 6)); G.tube((c + (O * np.cos(ph)[:, None] + N * np.sin(ph)[:, None]) * rr[:, None])[1:-1], groove, .012, cut=True)
