"""python3 see.py OUT.jpg breed ...: quick looks without the engine: the skin, or with FUR=1 its hair in shells as shaders/dog.frag makes it"""
import sys, os, numpy as np, cv2
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../birds")); from look import raster
from shape import *; from breeds import BREEDS
def shade(N, d, sun): return np.clip(N @ sun, 0, 1) * 1.9 + (.5 + .5 * N[..., 2]) * .8
def picture(p, f, n, col, view=(0, 5), at=(0, 0, .3), wide=1.1, W=900, H=700, extra=None):
    a, e = np.radians(view[0]), np.radians(view[1]); d = -np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); q = p - np.array(at); s = W / wide; p4 = np.stack([W / 2 + q @ r * s, H / 2 - q @ u * s, q @ d, np.ones(len(p))], 1)
    f3 = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f; i, b, z = raster(f3, p4, np.zeros((len(p), 2)), None, None, W, H); hit = i >= 0; F = f3[i[hit]]; g = lambda x: (x[F] * b[hit][:, :, None]).sum(1); N = unit(g(n)); sun = unit(r * -.5 - d * .5 + V(0, 0, .75)); out = np.full((H, W, 3), .55); out[hit] = g(col) * shade(N, d, sun)[:, None]; return (np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
def furry(c, f, view, at, wide, W, H, pal, curl=0., layers=20, seed=0):      # the same sums as in shaders/dog.vert and .frag
    p, n, fl, L, mix = c["p"], c["n"], c["flow"], c["fur"][:, None], c["mix"]; a, e = np.radians(view[0]), np.radians(view[1]); d = -np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); s = W / wide; Z = np.full((H, W), 1e9); O = np.full((H, W, 3), .45); sun = unit(r * -.5 - d * .45 + V(0, 0, .8)); f3 = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f; T = NOISE
    for k in range(layers + 1):
        h = k / layers; w = p + n * L * h * (1 - .42 * h) + fl * L * h * h * .62 + V(0, 0, -1) * L * L * h * h * 3; q = w - np.array(at); p4 = np.stack([W / 2 + q @ r * s, H / 2 - q @ u * s, q @ d, np.ones(len(p))], 1); i, b, z = raster(f3, p4, np.zeros((len(p), 2)), None, None, W, H); hit = (i >= 0) & (z < Z); F = f3[i[hit]]; B = b[hit][:, :, None]; g = lambda x: (x[F] * B).sum(1); P = g(p); N = unit(g(n)); Fl = g(fl); LL = g(L)[:, 0]; M = g(mix)
        big = T[3](P * 22); q3 = P + (T[1](P * 30)[:, None] * V(1, .4, -.3) + T[2](P * 30)[:, None] * V(-.3, 1, .5)) * (curl * h * LL)[:, None]; clump = T[2](q3 * (70 if curl else 110)); fine = T[0](q3 * (900 if not curl else 620)); q4 = (.55 if curl else .75) * fine + (.45 if curl else .25) * T[1](q3 * 300); hair = q4 * (.75 if curl else .85) + clump * (.65 if curl else .22); th = -1.6 + 2.35 * h ** .8; keep = (hair > th) | (LL < .0012) | (h == 0)
        c0 = M @ pal; c0 = c0 * (1 - .93 * g(((c["kind"] > 0) | (c["bare"] > .5)).astype(float)[:, None])); tip = 1 + .22 * T[1](P * 420); ao = np.where(LL < .0012, 1, .30 + .70 * h ** .9 + (.10 if curl else .04) * clump); lit = np.clip(N @ sun * .8 + .2, 0, 1) * 2.0 + (.5 + .5 * N[:, 2]) * .75; col = c0 * (tip * ao * lit * (1 + .10 * big))[:, None]; ii = np.argwhere(hit)[keep]; O[ii[:, 0], ii[:, 1]] = col[keep]; zz = z[hit][keep]; Z[ii[:, 0], ii[:, 1]] = zz
    return O
def field(f, seed):      # a noise without steps: lattice of 64 that repeats
    r = np.random.default_rng(seed).normal(size=(64, 64, 64))
    def g(p): i = np.floor(p).astype(int); t = p - i; t = t * t * (3 - 2 * t); s = 0; 
    from scipy.ndimage import map_coordinates
    return lambda p: map_coordinates(r, (p % 64).T, order=1, mode="grid-wrap") * 1.6
NOISE = [field(1, k) for k in range(4)]
def ball(o, r, n=14):
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n), indexing="ij"); N = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3); i = np.arange(n * 2 * n).reshape(n, 2 * n); return o + N * r, N, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
def eyes(D, p, f, c, col):
    for g in (1, -1): q, n, F = ball(D.j["eye"] * [1, g, 1], D.j["eyer"]); f = np.vstack([f, F + len(p)]); p = np.vstack([p, q]); col = np.vstack([col, 0 * q + .012]); m = len(q); c = dict(kind=np.r_[c["kind"], np.full(m, 2)], bare=np.r_[c["bare"], np.zeros(m)], p=p, n=np.vstack([c["n"], n]), flow=np.vstack([c["flow"], n]), fur=np.r_[c["fur"], np.zeros(m)], mix=np.vstack([c["mix"], np.tile([0, 0, .1], (m, 1))]))
    return p, f, c, col
if __name__ == "__main__":
    rows = []
    for b in sys.argv[2:]:
        D = BREEDS[b](); FINE = float(os.environ.get("STEP", 1)); D.step *= FINE; K = D.j["size"]; hi = (.72 * K, .30 * K, 1.02 * K); p, f = skin(D, (-.85 * K, -.30 * K, -.01), hi); c = D.corners(p); pal = np.array([[.55, .40, .22], [.75, .62, .45], [.08, .06, .05]]); col = c["mix"] @ pal; F0 = f; p, f, c, col = eyes(D, p, f, c, col); print(b, len(p), len(f), p.min(0), p.max(0))
        PAL = dict(labrador=["cda869", "e2cda4", "b98d50"], shepherd=["8f6236", "b8936a", "14100e"], terrier=["a88a60", "c8b48c", "5a4634"], doodle=["bf8447", "d6a66c", "a86f38"])[b]; pal = np.array([[int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)] for h in PAL]) ** 2.2
        V4 = [((0, 4), (-.05 * K, 0, .38 * K), 1.3 * K, 1100, 860), ((50, 8), (0, 0, .38 * K), 1.15 * K, 900, 860), ((60, 5), tuple(D.j["HEAD"] + V(.05, 0, 0) * K), .42 * K, 860, 860)]
        if "FUR" in os.environ:
            R = []
            for v, at, wd, W, H in V4:
                O = furry({k: x for k, x in c.items()}, f, v, at, wd, W, H, pal, curl=dict(doodle=.55, terrier=.25).get(b, 0)); R.append((np.clip(1 - np.exp(-O * 1.3), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
            rows.append(np.hstack(R))
        else: rows.append(np.hstack([picture(p, f, c["n"], col, v, at=at, wide=wd, W=W, H=H) for v, at, wd, W, H in V4]))
    cv2.imwrite(sys.argv[1], np.vstack(rows)[..., ::-1], [1, 88])
