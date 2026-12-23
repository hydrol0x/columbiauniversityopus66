#!/usr/bin/env python3
"""Build the engine's material layers.

  cook_textures.py SCANDIR OUTDIR
Scans are CC0 photogrammetry/scan materials (ambientCG, Poly Haven, cgbookcase via the
MatSynth dataset). Layers without a suitable scan are synthesised here by scattering
individually shaded leaves / blades, or by layered weathering on scanned grain.
Each layer becomes NN_name_c.jpg (albedo) and NN_name_n.jpg (R=nx G=ny B=roughness).
"""
import sys, os, math, numpy as np, cv2, multiprocessing as mp
SCAN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
N = 2048
def rd(n, c, size=N):
    p = f"{SCAN}/{n}.{c}." + ("jpg" if c == "basecolor" else "png")
    if not os.path.exists(p): return None
    im = cv2.imread(p, cv2.IMREAD_COLOR if c in ("basecolor", "normal") else cv2.IMREAD_GRAYSCALE)
    im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA) if im.shape[0] != size else im
    return (im[..., ::-1] if im.ndim == 3 else im).astype(np.float32) / 255
def wnoise(size, cells, seed, octaves=4, gain=.5):
    """tileable smooth noise, mean 0, about +-1"""
    r = np.random.default_rng(seed); out = np.zeros((size, size), np.float32); a = 1; tot = 0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > size // 2: break
        g = r.standard_normal((c, c)).astype(np.float32); g = np.pad(g, 3, mode="wrap")
        s = size // c if size % c == 0 else size / c
        b = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); k = int(3 * s); out += a * b[k:k + size, k:k + size]; tot += a * a; a *= gain
    return out / math.sqrt(tot)
def blurw(x, s):
    p = int(s * 3) + 1; y = np.pad(x, [(p, p), (p, p)] + [(0, 0)] * (x.ndim - 2), mode="wrap"); return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]
def h2n(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, gy * l, l], -1)         # +y up (GL convention)
def lum(c): return c @ np.array([.3, .59, .11], np.float32)
def grade(c, mean, sat=1., con=1.):
    """re-centre the scan on a target sRGB mean, keeping its texture"""
    m = c.reshape(-1, 3).mean(0); g = lum(c)[..., None]; d = c - m; dg = (g - g.mean()); d = dg + (d - dg) * sat
    return np.clip(np.array(mean, np.float32) + d * con, 0, 1)
def save(i, name, c, n, r, q=90):
    n = n / np.maximum(1e-6, np.linalg.norm(n, axis=-1, keepdims=True)) if n.shape[-1] == 3 else n
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_c.jpg", (np.clip(c, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
    p = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(r, .02, 1)], -1)
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_n.jpg", (np.clip(p, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
def scan(i, name, src, mean=None, sat=1., con=1., rough=None, nk=1., size=N, cav=.35):
    c, n, r, h = rd(src, "basecolor", size), rd(src, "normal", size), rd(src, "roughness", size), rd(src, "displacement", size)
    if n is None: n = h2n(blurw(h if h is not None else lum(c), 1), 3)
    else: n = n * 2 - 1; n[..., :2] *= nk
    if r is None: r = np.clip(.95 - .35 * lum(c), 0, 1)
    if mean is not None: c = grade(c, mean, sat, con)
    if h is not None and cav: d = h - blurw(h, 12 * size / 2048); s = d.std() + 1e-4; c = c * np.clip(1 + cav * np.minimum(0, d / (3 * s)), .5, 1)[..., None]
    if rough: r = np.clip((r - r.mean()) + rough, .05, 1)
    save(i, name, c, n, r); return name

# ---- leaf scattering ---------------------------------------------------------
def leafshape(kind):
    if kind == "ivy":      # five pointed lobes with a heart-shaped base
        k = [(0, -.42), (.22, -.55), (.5, -.42), (.42, -.12), (.86, .08), (.42, .26), (.3, .3), (.14, .62), (0, 1.0)]
    elif kind == "maple":  # plane / maple outline
        k = [(0, -.5), (.12, -.42), (.5, -.55), (.42, -.28), (.95, -.18), (.72, .02), (1.0, .38), (.55, .3), (.42, .42), (.5, .72), (.24, .62), (0, 1.0)]
    elif kind == "oval":   # elm, cherry, zelkova
        k = [(math.sin(t) * .42 * (1 - .15 * math.cos(t)), -math.cos(t)) for t in np.linspace(0, math.pi, 12)]
    elif kind == "small":  # boxwood, locust leaflets
        k = [(math.sin(t) * .5, -math.cos(t)) for t in np.linspace(0, math.pi, 9)]
    k = np.array(k, np.float32); return np.concatenate([k, k[-2:0:-1] * [-1, 1]])
def scatter(size, kind, count, px, cols, seed, bg, tilt=.45, veins=.16, alpha=False, fill=None, dark=.35, region=None):
    """painter's-order scatter of shaded leaves; returns colour, normal, height, alpha"""
    r = np.random.default_rng(seed); S = leafshape(kind)
    col = np.empty((size, size, 3), np.float32); col[:] = bg if not isinstance(bg, np.ndarray) or bg.ndim == 1 else 0
    if isinstance(bg, np.ndarray) and bg.ndim == 3: col[:] = bg
    nor = np.zeros((size, size, 3), np.float32); nor[..., 2] = 1; A = np.zeros((size, size), np.float32)
    for q in range(count):
        t = q / count; s = px * r.uniform(.6, 1.25); a = r.uniform(0, 2 * math.pi); 
        if region is None: cx, cy = r.uniform(0, size, 2)
        else: cx, cy, a = region(r, t)
        c = np.array(cols[r.integers(len(cols))], np.float32) * r.uniform(.72, 1.2) * (dark + (1 - dark) * t)
        c = c * (1 + r.normal(0, .04, 3)); tx, ty = r.normal(0, tilt, 2)
        ca, sa = math.cos(a), math.sin(a); fo = math.sqrt(max(.2, 1 - min(.8, tx * tx)))
        P = S * [s * fo, s]; P = np.stack([P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca], -1)
        m = int(s * 1.3) + 3
        for ox in ((0, size, -size) if not alpha else (0,)):
            for oy in ((0, size, -size) if not alpha else (0,)):
                X, Y = cx + ox, cy + oy
                if X < -m or Y < -m or X > size + m or Y > size + m: continue
                x0, y0, x1, y1 = max(0, int(X - m)), max(0, int(Y - m)), min(size, int(X + m)), min(size, int(Y + m))
                if x1 <= x0 or y1 <= y0: continue
                M = np.zeros((y1 - y0, x1 - x0), np.uint8)
                cv2.fillPoly(M, [np.round((P + [X - x0, Y - y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
                w = M.astype(np.float32) / 255; yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = xx - X, yy - Y
                u = (dx * ca + dy * sa) / s; v = (-dx * sa + dy * ca) / s
                mid = np.exp(-(u * s / 1.3) ** 2); side = np.exp(-(((np.abs(u) * 1.1 - v * .9) * 3.2 % 1 - .5) * s / 3.6) ** 2) * .5
                fold = np.sign(u) * .22 * np.minimum(1, np.abs(u) * 6)
                nx, ny = tx + fold * ca, ty + fold * sa
                shade = 1 + .18 * v + veins * (mid + side)
                sh = cv2.GaussianBlur(w, (0, 0), max(1, s * .09)) if s > 8 else w
                col[y0:y1, x0:x1] *= (1 - .38 * sh * (1 - w))[..., None]
                col[y0:y1, x0:x1] = col[y0:y1, x0:x1] * (1 - w[..., None]) + (c * shade[..., None]) * w[..., None]
                L = np.stack([np.broadcast_to(nx, w.shape), -np.broadcast_to(ny, w.shape), np.ones_like(w)], -1)
                nor[y0:y1, x0:x1] = nor[y0:y1, x0:x1] * (1 - w[..., None]) + L * w[..., None]; A[y0:y1, x0:x1] = np.maximum(A[y0:y1, x0:x1], w)
    return col, nor, A
def blades(size, count, L, W, cols, seed, bg):
    r = np.random.default_rng(seed); col = np.empty((size, size, 3), np.float32); col[:] = bg; nor = np.zeros((size, size, 3), np.float32); nor[..., 2] = 1
    for q in range(count):
        t = q / count; a = r.uniform(0, 2 * math.pi); l = L * r.uniform(.5, 1.3); x, y = r.uniform(0, size, 2); b = r.normal(0, .5); w = W * r.uniform(.7, 1.3)
        c = np.array(cols[r.integers(len(cols))]) * r.uniform(.7, 1.25) * (.42 + .58 * t); T = np.linspace(0, 1, 5)
        px = x + np.cos(a + b * T) * l * T; py = y + np.sin(a + b * T) * l * T; hw = w * (1 - T ** 2) + .3; nxv, nyv = -np.sin(a + b * T), np.cos(a + b * T)
        P = np.concatenate([np.stack([px + nxv * hw, py + nyv * hw], -1), np.stack([px - nxv * hw, py - nyv * hw], -1)[::-1]]); side = r.normal(0, .5)
        for ox in (0, size, -size):
            for oy in (0, size, -size):
                if px.max() + ox < -4 or px.min() + ox > size + 4 or py.max() + oy < -4 or py.min() + oy > size + 4: continue
                I = np.round((P + [ox, oy]) * 16).astype(np.int32); cv2.fillPoly(col, [I], tuple(float(v) for v in c), cv2.LINE_AA, 4)
                cv2.fillPoly(nor, [I], (float(-math.sin(a) * side), float(-math.cos(a) * side), 1.), cv2.LINE_AA, 4)
    return col, nor

# ---- layer recipes -----------------------------------------------------------
def limestone(i, name, mean, seed, streak=1.):
    g = rd("acg_granite_005_a", "basecolor"); g = lum(g); g = g - blurw(g, 30); h = wnoise(N, 256, seed, 3, .7) * .5 + g * 5
    big = wnoise(N, 4, seed + 1, 5, .6); st = blurw(np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32), 1.5); st = cv2.blur(np.pad(st, ((300, 300), (0, 0)), mode="wrap"), (3, 600))[300:-300]; st /= st.std()
    pits = (wnoise(N, 512, seed + 2, 1) > 2.3).astype(np.float32); pits = blurw(pits, 1.2)
    c = np.array(mean, np.float32)[None, None] * (1 + .035 * big + .025 * st * streak + g * .28 - .22 * pits)[..., None]; c[..., 2] *= 1 - .018 * big; c[..., 0] *= 1 + .008 * st
    save(i, name, c, h2n(blurw(h, .8) * .5 - pits * 1.2, .55), .78 + .05 * big - .05 * st * .3); return name
def copper(i, name):
    b = wnoise(N, 5, 71, 6, .62); f = wnoise(N, 64, 72, 4, .7); st = np.random.default_rng(5).standard_normal((N, N)).astype(np.float32); st = cv2.blur(np.pad(st, ((500, 500), (0, 0)), mode="wrap"), (5, 1000))[500:-500]; st /= st.std()
    k = np.clip(.5 + .22 * b + .1 * f + .16 * st, 0, 1)[..., None]; c = np.array([.36, .53, .47]) * (1 - k) + np.array([.60, .76, .69]) * k
    d = np.clip((-b * .5 - st * .9 + f * .35 - 1.35) * .9, 0, 1)[..., None]; c = c * (1 - d * .55) + np.array([.24, .21, .17]) * d * .55
    save(i, name, c.astype(np.float32), h2n(blurw(f, 1) * .4, .5), .72 + .06 * b); return name
def sidewalk(i, name):
    c, n, r = rd("th_brushed_concrete", "basecolor"), rd("th_brushed_concrete", "normal") * 2 - 1, rd("th_brushed_concrete", "roughness")
    c = grade(c, (.60, .585, .555), .5, 1.1); g = rd("cgbc_granite_002_large", "basecolor"); g = lum(g); c = c * (1 + .22 * (g - blurw(g, 40)))[..., None]
    b = wnoise(N, 6, 9, 5, .6); c = c * (1 + .06 * b)[..., None]; rg = np.random.default_rng(3)
    for _ in range(70):       # trodden-in gum spots, a New York signature
        x, y, s = rg.integers(0, N), rg.integers(0, N), rg.uniform(5, 13); M = np.zeros((N, N), np.float32); cv2.ellipse(M, (int(x), int(y)), (int(s), int(s * rg.uniform(.6, 1))), rg.uniform(0, 180), 0, 360, 1, -1, cv2.LINE_AA); c = c * (1 - .32 * M)[..., None]
    save(i, name, c, n, r if r is not None else .85 + 0 * b); return name
def asphalt(i, name):
    c, n, r = rd("th_asphalt_002", "basecolor"), rd("th_asphalt_002", "normal") * 2 - 1, rd("th_asphalt_002", "roughness"); c = grade(c, (.30, .30, .305), .5, .95)
    b = wnoise(N, 4, 13, 6, .6); save(i, name, c * (1 + .07 * b)[..., None], n, np.clip(r + .02 * b, 0, 1)); return name
def ivy(i, name):
    c, n, a = scatter(N, "ivy", 5200, 46, [(.17, .27, .08), (.21, .33, .10), (.14, .23, .08), (.27, .37, .13), (.23, .29, .12)], 21, np.array([.055, .06, .03]), .42, .22, dark=.25); save(i, name, c, n, .52 + 0 * a); return name
def lawn(i, name):
    b = wnoise(N, 3, 31, 4)[..., None]
    c, n = blades(N, 60000, 58, 2.6, [(.29, .37, .13), (.34, .42, .16), (.25, .33, .12), (.42, .43, .21), (.50, .46, .27), (.31, .39, .13)], 32, np.array([.14, .125, .07])); save(i, name, c * (1 + .07 * b), n, .86 + 0 * b[..., 0]); return name
def litter(i, name):
    r = np.random.default_rng(4); bg = wnoise(N, 128, 41, 4, .7)[..., None] * .03 + np.array([.13, .095, .065])
    bg = np.clip(bg, .02, 1).astype(np.float32); c, n, a = scatter(N, "small", 5000, 15, [(.17, .11, .07), (.24, .16, .10), (.12, .08, .055)], 42, bg, .5, .05, dark=.6)
    c, n2, a = scatter(N, "maple", 230, 62, [(.42, .29, .16), (.36, .23, .12), (.48, .35, .20), (.30, .19, .11)], 43, c, .3, .12, dark=.75); n = n * (1 - a[..., None]) + n2 * a[..., None]
    c, n2, a = scatter(N, "oval", 520, 34, [(.46, .33, .17), (.35, .23, .12), (.53, .42, .22)], 44, c, .35, .12, dark=.75); n = n * (1 - a[..., None]) + n2 * a[..., None]; save(i, name, c, n, .9 + 0 * a); return name
def flat(i, name, mean, rough, seed, amp=.04, nk=.15, src=None):
    b = wnoise(N, 6, seed, 6, .6); f = wnoise(N, 256, seed + 1, 2); save(i, name, np.array(mean, np.float32) * (1 + amp * b)[..., None], h2n(blurw(f, 1.5), nk), rough + .06 * b); return name
def foliage(i, name, kind, cols, px, count, spread, seed, S=1024):
    """alpha card: a spray of leaves on a twig"""
    twigs = np.zeros((S, S, 4), np.float32); rg = np.random.default_rng(seed); ends = []
    def tw(x, y, a, l, w, d):
        for _ in range(int(l / 8)):
            nx, ny = x + math.cos(a) * 8, y + math.sin(a) * 8; cv2.line(twigs, (int(x), int(y)), (int(nx), int(ny)), (.24, .18, .12, 1), max(1, int(w)), cv2.LINE_AA); x, y = nx, ny; a += rg.normal(0, .06); ends.append((x, y, a))
            if d < 2 and rg.random() < .16: tw(x, y, a + rg.choice([-1, 1]) * rg.uniform(.5, 1.0), l * rg.uniform(.4, .65), w * .6, d + 1)
    tw(S / 2, S - 4, -math.pi / 2, S * .72, 7, 0); 
    for s in (-1, 1): tw(S / 2, S * .8, -math.pi / 2 + s * .8, S * .5, 4, 1)
    def reg(r, t):
        x, y, a = ends[r.integers(len(ends))]; b = a + r.choice([-1, 1]) * r.uniform(.3, 1.2); return np.clip(x + math.cos(b) * spread, px, S - px), np.clip(y + math.sin(b) * spread, px, S - px), b - math.pi / 2 + (0)
    c, n, a = scatter(S, kind, count, px, cols, seed, np.array([.2, .16, .1]), .4, .15, True, region=reg, dark=.55)
    m = twigs[..., 3] * (1 - a); c = c * (1 - m[..., None]) + twigs[..., :3] * m[..., None]; a = np.maximum(a, twigs[..., 3]); w = np.maximum(a, 1e-3)
    # bleed colour outward so mips do not pick up the background
    cb, ab = c * (a > .02)[..., None], (a > .02).astype(np.float32)
    for s in (2, 6, 20, 60): k = cv2.GaussianBlur(cb, (0, 0), s); q = cv2.GaussianBlur(ab, (0, 0), s); fillm = (ab < .5)[..., None]; c = np.where(fillm & (q[..., None] > .003), k / np.maximum(q[..., None], 1e-4), c)
    cv2.imwrite(f"{OUT}/leaf{i}_{name}.png", (np.clip(np.concatenate([c[..., ::-1], a[..., None]], -1), 0, 1) * 255).astype(np.uint8)); return name

J = [(scan, (0, "brick_hall", "acg_bricks_054", (.37, .235, .205), 1.0, .85)), (scan, (1, "brick_red", "acg_bricks_025", (.50, .28, .215), .85, .9)), (scan, (2, "brick_buff", "acg_bricks_053", (.66, .57, .43), 1., 1.)),
     (scan, (3, "brick_mixed", "acg_bricks_031", (.44, .27, .22), .8, .8)), (limestone, (4, "limestone", (.665, .615, .535), 11)), (scan, (5, "granite", "acg_granite_005_a", (.60, .575, .55), .5, .75, .62)),
     (scan, (6, "granite_pink", "acg_granite_001_a", (.66, .54, .47), .9, .7, .6)), (scan, (7, "herringbone", "acg_paving_stones_114", (.455, .265, .235), .85, .8)), (scan, (8, "hexpaver", "th_hexagonal_concrete_paving", (.345, .345, .355), .25, .7)),
     (asphalt, (9, "asphalt")), (sidewalk, (10, "sidewalk")), (copper, (11, "copper")), (scan, (12, "slate", "acg_roofing_tiles_003", (.29, .295, .31), .6, 1.2)), (scan, (13, "bark_plane", "acg_bark_009", (.60, .575, .455), .75, .9)),
     (scan, (14, "bark_rough", "acg_bark_004", (.35, .315, .285), .7, .9)), (scan, (15, "bark_smooth", "acg_bark_006", (.345, .325, .30), .45, .8)), (lawn, (16, "lawn")), (ivy, (17, "ivy")), (litter, (18, "litter")), (scan, (19, "gravel", "th_gravel_stones", (.66, .65, .63), .4, 1.3)),
     (flat, (20, "paint", (1., 1., 1.), .45, 81, .03, .12)), (scan, (21, "schist", "th_rock_wall_008", (.36, .335, .31), .7, 1.)), (scan, (22, "ashlar", "th_white_sandstone_blocks_002", (.62, .58, .51), .7, .8)), (scan, (23, "concrete", "th_concrete_floor_002", (.55, .54, .52), .35, .55)),
     (scan, (24, "wood", "acg_wood_053", (.36, .235, .15), .8, 1.4, .6)), (limestone, (25, "terracotta", (.74, .70, .62), 61, .5)),
     (foliage, (0, "plane", "maple", [(.27, .37, .12), (.33, .43, .15), (.22, .32, .10)], 88, 95, 46, 5)), (foliage, (1, "elm", "oval", [(.25, .36, .11), (.31, .42, .14), (.21, .31, .09)], 52, 190, 34, 6)), (foliage, (2, "locust", "small", [(.35, .45, .15), (.42, .50, .18), (.29, .40, .13)], 22, 620, 20, 7)),
     (foliage, (3, "box", "small", [(.13, .20, .07), (.17, .25, .09), (.11, .17, .06), (.21, .28, .11)], 40, 330, 30, 8)), (foliage, (4, "autumn", "oval", [(.42, .24, .10), (.36, .19, .09), (.48, .31, .13)], 50, 34, 30, 9)), (foliage, (5, "magnolia", "oval", [(.12, .20, .08), (.16, .25, .10), (.22, .22, .10)], 96, 70, 50, 10))]
WALLS = {"brick_hall", "brick_red", "brick_buff", "brick_mixed", "limestone", "granite", "granite_pink", "copper", "slate", "schist", "ashlar", "concrete", "terracotta"}      # made by cook_walls.py now
J = [j for j in J if j[1][1] not in WALLS]
def run(j): return j[0](*j[1])
if __name__ == "__main__":
    sel = set(sys.argv[3:]); GROUND = {"herringbone", "hexpaver", "asphalt", "sidewalk", "bark_plane", "bark_rough", "bark_smooth", "lawn", "ivy", "litter", "gravel", "wood"}      # made by cook_ground.py now
    with mp.Pool(4) as p:
        for r in p.imap_unordered(run, [j for j in J if j[1][1] not in GROUND and (not sel or j[1][1] in sel)]): print(r, end=" ", flush=True)
