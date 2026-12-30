"""The food on the sides of the kitchens on Broadway: two studio pictures of our own, traced here from simple solids, no photograph of anybody's.
python3 tools/cook_food.py [preview directory]  ->  assets/type/food.pak (packed as packRead() in src/render.cpp reads it; for each picture: width, height and a zero as 16-bit numbers, then sRGB bytes from the lower left corner upwards); read by src/area_kitchens.cpp"""
import sys, struct, zlib, numpy as np
rng = np.random.default_rng(116)
L = lambda v: np.sqrt((v * v).sum(-1))
def hsh(p): q = np.sin(p @ np.array([127.1, 311.7, 74.7])) * 43758.5453; return q - np.floor(q)
def noise(p):
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for k in range(8): o = np.array([k & 1, k >> 1 & 1, k >> 2 & 1]); r = r + hsh(i + o) * np.prod(np.where(o, f, 1 - f), -1)
    return r
def fbm(p): return noise(p) * .5 + noise(p * 2.1 + 7) * .3 + noise(p * 4.3 + 3) * .2
def disc(p, z0, z1, r, e):
    d = np.stack([np.hypot(p[..., 0], p[..., 1]) - r + e, np.abs(p[..., 2] - (z0 + z1) / 2) - (z1 - z0) / 2 + e], -1); return L(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - e
def ell(p, c, r): q = (p - c) / r; k = L(q); return k * (k - 1) / np.maximum(L(q / r), 1e-6)
def boxes(p, C, R, H, e):      # many sticks at once: centres, turns, half sizes
    q = np.abs(np.einsum('kij,...kj->...ki', R, p[..., None, :] - C)) - H + e; d = L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - e; k = d.argmin(-1); return np.take_along_axis(d, k[..., None], -1)[..., 0]
def turn(a, b, c):
    A = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); B = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); C = np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]]); return A @ B @ C
seeds = []
while len(seeds) < 95:
    a, t = rng.uniform(0, 2 * np.pi), np.arccos(rng.uniform(.28, 1)); v = np.array([np.cos(a) * np.sin(t), np.sin(a) * np.sin(t), np.cos(t)])
    if all(np.dot(v, s) < .988 for s in seeds): seeds.append(v)
seeds = np.array(seeds); SC = seeds * np.array([1.06, 1.06, .74]) + np.array([0, 0, .93]); SR = np.array([turn(np.arctan2(v[1], v[0]) + rng.uniform(-1.5, 1.5), 0, np.arccos(v[2]) * .8) for v in seeds]).transpose(0, 2, 1)
fr = [(np.array([1.55 + rng.uniform(-.42, .42), 1.0 + rng.uniform(-.25, .25), .95 + rng.uniform(.12, .55)]), turn(rng.uniform(0, 3), rng.uniform(-.22, .22), rng.uniform(-.25, .25)).T) for _ in range(34)]; FC = np.array([f[0] for f in fr]); FR = np.array([f[1] for f in fr])
def burger(p):
    a = np.arctan2(p[..., 1], p[..., 0]); r = np.hypot(p[..., 0], p[..., 1]); z = p[..., 2]; D = [z + .004 * noise(p * np.array([2, 30, 1]))]
    D.append(disc(p, .02, .29, 1.02, .12)); D.append(disc(p, .27, .60, 1.10, .13) - .045 * fbm(p * 9) + .012)
    s = np.array([np.cos(.6), np.sin(.6)]); x, y = p[..., 0] * s[0] + p[..., 1] * s[1], -p[..., 0] * s[1] + p[..., 1] * s[0]; fall = np.maximum(r - 1.09, 0); zc = .645 - .9 * fall ** 1.1 - .25 * fall; q = np.stack([np.abs(x) - .96, np.abs(y) - .96, (np.abs(z - zc) - .016) * .6], -1); D.append((L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0)) * .7 - .006)
    D.append(np.minimum(disc(p - np.array([.24, -.28, 0]), .65, .74, .68, .035), disc(p - np.array([-.42, -.18, 0]), .66, .75, .60, .035)))
    D.append(disc(p - np.array([.0, .1, 0]), .74, .79, .92, .02))
    zl = .83 + (.055 * np.sin(a * 11 + 1.3 * np.sin(a * 3)) + .03 * np.sin(a * 23 + 2)) * np.clip((r - .55) / .5, 0, 1) - .16 * np.maximum(r - 1.0, 0); rl = 1.13 + .06 * np.sin(a * 5 + .7) + .035 * np.sin(a * 17); D.append(np.maximum(np.abs(z - zl) - .014, r - rl) * .45)
    D.append(np.maximum(ell(p, np.array([0, 0, .90]), np.array([1.07, 1.07, .74])), .90 - z + .03 * np.cos(np.minimum(r, 1.1) * 3)) - .012)
    q = np.abs(np.einsum('kij,...kj->...ki', SR, p[..., None, :] - SC)) / np.array([.062, .036, .022]); k = L(q); D.append(((k - 1) * .024).min(-1))
    D.append(boxes(p, FC, FR, np.array([.048, .048, .55]), .010)); c = p - np.array([1.55, 1.0, .5]); w = .40 + .12 * (c[..., 2] + .5); q = np.stack([np.abs(c[..., 0]) - w * 1.12, np.abs(c[..., 1]) - w * .62, np.abs(c[..., 2]) - .5 - .10 * np.cos(c[..., 0] * 3)], -1); D.append((L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0)) * .9 - .01)
    return np.stack(D, -1)
def burgercol(p, k, n):
    N1 = fbm(p * 6)[..., None]; N2 = noise(p * 26)[..., None]; up = n[..., 2:3]; C = np.zeros(p.shape); G = np.zeros(p.shape[:-1])
    wood = np.array([.085, .040, .018]) * (.55 + .9 * noise(p * np.array([1.6, 34, 1]))[..., None]) * np.where(np.abs((p[..., 1:2] * 1.1) % 1 - .5) > .485, .35, 1)
    bun = np.array([.60, .26, .072]) * (.75 + .45 * N1); bun = np.where(up > .35, np.array([.44, .148, .030]) * (.8 + .45 * N1), bun * np.array([1.15, 1.25, 1.4]))
    T = [wood, np.array([.66, .38, .15]) * (.75 + .5 * N1), np.array([.105, .042, .020]) * (.45 + 1.5 * N2), np.array([.88, .44, .035]) * (.94 + .12 * N1), np.array([.62, .050, .022]) * (.8 + .5 * N1), np.array([.80, .74, .70]) * (.9 + .15 * N1), np.array([.20, .38, .045]) * (.55 + .95 * N1), bun, np.array([.80, .62, .36]) * (.85 + .3 * N2), np.array([.84, .52, .13]) * (.75 + .5 * N1), np.array([.46, .33, .20]) * (.85 + .3 * N1)]
    g = [.05, .05, .35, .35, .8, .3, .35, .5, .25, .12, .15]
    for i in range(len(T)): m = k == i; C = np.where(m[..., None], T[i], C); G = np.where(m, g[i], G)
    return C, G
meat = [(np.array([rng.uniform(-1.35, -.05), rng.uniform(-.72, .72), 0]), turn(rng.uniform(0, 3), rng.uniform(-.6, .6), rng.uniform(-.6, .6)).T, np.array([rng.uniform(.13, .24), rng.uniform(.07, .12), rng.uniform(.04, .07)])) for _ in range(85)]
def heap(x, y): return .42 + .20 * (1 - np.clip((x / 1.75) ** 2 + (y / 1.12) ** 2, 0, 1))
MC = np.array([m[0] + np.array([0, 0, heap(m[0][0], m[0][1]) + .05 + .10 * rng.uniform()]) for m in meat]); MR = np.array([m[1] for m in meat]); MH = np.array([m[2] for m in meat])
GR = np.array([[rng.uniform(-.2, 1.5), rng.uniform(-1.0, .0)] for _ in range(420)]); GR = GR[(GR[:, 0] / 1.80) ** 2 + (GR[:, 1] / 1.18) ** 2 < .80 ** 2]; GC = np.array([[x, y, heap(x, y) + .015 + .03 * rng.uniform()] for x, y in GR]); GT = np.array([turn(rng.uniform(0, 3), rng.uniform(-.4, .4), rng.uniform(-.4, .4)).T for _ in GR])
LC = np.array([[rng.uniform(.25, 1.5), rng.uniform(.15, .85), 0] for _ in range(46)]); LC[:, 2] = heap(LC[:, 0], LC[:, 1]) + .05 + .10 * rng.uniform(size=46); LT = np.array([turn(rng.uniform(0, 3), rng.uniform(-.7, .7), rng.uniform(-.7, .7)).T for _ in LC])
TC = np.array([[rng.uniform(.3, 1.45), rng.uniform(.1, .8), 0] for _ in range(11)]); TC[:, 2] = heap(TC[:, 0], TC[:, 1]) + .17; TT = np.array([turn(rng.uniform(0, 3), rng.uniform(-.5, .5), rng.uniform(-.5, .5)).T for _ in TC])
path = np.array([[-1.25 + 2.45 * t, .58 * np.sin(t * 27) * (1 - .25 * t), 0] for t in np.linspace(0, 1, 150)]); path[:, 2] = heap(path[:, 0], path[:, 1]) + .20
def platter(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; e = np.sqrt((x / 1.80) ** 2 + (y / 1.18) ** 2); D = [z]
    wall = .5 * np.clip((e - .80) / .26, 0, 1); D.append(np.maximum((np.abs(z - wall - .03) - .02) * .42, (e - 1.06) * 1.1)); D.append(np.maximum(np.maximum((z - heap(x, y) - .03 * fbm(p * 11)) * .6, (e - .93) * 1.1), (wall + .03 - z) * .4))
    q = np.abs(np.einsum('kij,...kj->...ki', MR, p[..., None, :] - MC)) - MH + .03; d = (L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - .03).min(-1); D.append((d - .02 * noise(p * 16) + .008) * .8)
    q = np.abs(np.einsum('kij,...kj->...ki', GT, p[..., None, :] - GC)) / np.array([.085, .022, .022]); D.append(((L(q) - 1) * .021).min(-1))
    q = np.einsum('kij,...kj->...ki', LT, p[..., None, :] - LC); q[..., 2] += .05 * np.sin(q[..., 0] * 17) * np.cos(q[..., 1] * 11); q = np.abs(q) - np.array([.22, .13, .010]); D.append((L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0)).min(-1) * .6 - .003)
    D.append(boxes(p, TC, TT, np.array([.085, .07, .055]), .02)); D.append(L(p[..., None, :] - path).min(-1) - .038 - .008 * noise(p * 5)); return np.stack(D, -1)
def plattercol(p, k, n):
    N1 = fbm(p * 7)[..., None]; N2 = noise(p * 24)[..., None]; C = np.zeros(p.shape); G = np.zeros(p.shape[:-1]); slate = np.array([.045, .047, .052]) * (.7 + .6 * N1)
    T = [slate, np.array([.62, .63, .64]) * np.ones_like(N1), np.array([.80, .50, .10]) * (.7 + .5 * N2), np.array([.33, .135, .042]) * (.35 + 1.5 * N2), np.array([.88, .60, .16]) * (.85 + .3 * N1), np.array([.24, .42, .075]) * (.55 + 1.1 * N1), np.array([.68, .055, .025]) * (.8 + .5 * N1), np.array([.92, .90, .84]) * np.ones_like(N1)]; g = [.15, .9, .1, .3, .2, .3, .7, .5]
    for i in range(len(T)): m = k == i; C = np.where(m[..., None], T[i], C); G = np.where(m, g[i], G)
    return C, G
def picture(sdf, col, W, H, eye, look, fov, key, ss=2, bg=(.05, .025, .013)):
    w, h = W * ss, H * ss; y, x = np.mgrid[0:h, 0:w]; u = ((x + .5) / w * 2 - 1) * W / H; v = (y + .5) / h * 2 - 1; eye = np.array(eye, float); f = np.array(look, float) - eye; f /= L(f); r = np.cross(f, [0, 0, 1]); r /= L(r); up = np.cross(r, f); t = np.tan(np.radians(fov) / 2)
    d = (f + r * (u * t)[..., None] + up * (v * t)[..., None]).reshape(-1, 3); d /= L(d)[:, None]; out = np.zeros_like(d); key = np.array(key, float); key /= L(key)
    for a in range(0, len(d), 6000):
        D = d[a:a + 6000]; T = np.full(len(D), 2.); live = np.ones(len(D), bool)
        for _ in range(130):
            if not live.any(): break
            s = sdf(eye + D[live] * T[live, None]).min(-1); T[live] += np.maximum(s * .85, 5e-4); i = np.flatnonzero(live); live[i[(s < 1.2e-3) | (T[i] > 14)]] = False
        P = eye + D * T[:, None]; hit = T < 14; e = 2e-3; n = np.stack([sdf(P + np.eye(3)[q] * e).min(-1) - sdf(P - np.eye(3)[q] * e).min(-1) for q in range(3)], -1); n /= np.maximum(L(n), 1e-9)[:, None]; k = sdf(P).argmin(-1); C, G = col(P, k, n)
        sh = np.ones(len(D)); s = np.full(len(D), .03)
        for _ in range(38): q = sdf(P + n * .008 + key * s[:, None]).min(-1); sh = np.minimum(sh, np.clip(.5 + .5 * q / (.10 * s), 0, 1)); s += np.clip(q, .012, .15)
        ao = np.ones(len(D))
        for q in (.03, .08, .18, .34): ao -= np.clip(q - sdf(P + n * q).min(-1), 0, 1) * .55 / (1 + q * 4) / q * .28
        ao = np.clip(ao, .06, 1); hv = key - D; hv /= L(hv)[:, None]; nl = np.clip((n * key).sum(-1), 0, 1); sp = np.clip((n * hv).sum(-1), 0, 1); fr_ = (1 - np.clip(-(n * D).sum(-1), 0, 1)) ** 4
        back = np.array([-key[0], .8, .5]); back /= L(back); rim = np.clip((n * back).sum(-1), 0, 1) * ao; I = C * ((nl * sh)[:, None] * np.array([3.3, 3.0, 2.6]) + ao[:, None] * (.34 + .30 * n[:, 2:3]) * np.array([1.0, .95, .92]) + rim[:, None] * np.array([.9, .75, .6]) * .8) + (G * (sh * (sp ** 60) * 1.5 + fr_ * ao * .30 + .10 * sp ** 9 * sh))[:, None]
        far = np.exp(-np.maximum(P[:, 1] - 1.6, 0) * .9)[:, None]; I = np.where(hit[:, None], I * far + np.array(bg) * (1 - far), np.array(bg)); out[a:a + 6000] = I
    out = out.reshape(h, w, 3); q = np.random.default_rng(5)
    for _ in range(11):      # lights out of focus behind
        cx, cy, rad = q.uniform(0, w), q.uniform(.60 * h, h), q.uniform(.03, .075) * h; m = np.clip((rad - np.hypot(x - cx, y - cy)) / (.35 * rad), 0, 1); sky = (T_far(out, bg)); out += (m * sky * q.uniform(.02, .10))[..., None] * np.array([1., .55, .22])
    out = out.reshape(H, ss, W, ss, 3).mean((1, 3)); out = 1 - np.exp(-1.15 * out); out = out * out * (3 - 2 * out) * .45 + out * .55; return (np.where(out < .0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
def T_far(img, bg): return np.clip(1 - np.abs(img - np.array(bg)).sum(-1) * 30, 0, 1)
if __name__ == "__main__":
    P = [picture(burger, burgercol, 100, 160, (-.9, -6.2, 1.8), (.22, 0, 1.02), 37, (-.55, -.55, .72)), picture(platter, plattercol, 160, 100, (-.5, -3.6, 3.5), (.02, .02, .30), 33, (-.6, .35, .75), bg=(.02, .02, .022))]
    d = np.frombuffer(b"".join(struct.pack("<3H", p.shape[1], p.shape[0], 0) + p.tobytes() for p in P), np.uint8).reshape(-1, 3).T.copy(); d[:, 1:] = d[:, 1:] - d[:, :-1].copy()
    with open("assets/type/food.pak", "wb") as f: f.write(struct.pack("<2I", d.size, 3) + zlib.compress(d.tobytes(), 9))
    if len(sys.argv) > 1:
        from PIL import Image
        for k, p in enumerate(P): Image.fromarray(p[::-1]).resize((p.shape[1] * 5, p.shape[0] * 5), Image.BICUBIC).save("%s/food%d.png" % (sys.argv[1], k))
