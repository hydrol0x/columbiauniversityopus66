"""Paints the picture of a bird: feather after feather, from the tail forward, each with its shaft, its barbs and the shade under its end. Nothing here comes from a photograph; what colour lies where is in plumage.py.
Out come colour, relief (as a normal map), roughness, outline of single feathers or gloss of the skin."""
import numpy as np, zlib
from scipy import ndimage as nd
from shape import *
SS = 2; N_ = SIZE * SS
def noise(h, w, sy, sx, seed): r = np.random.default_rng(seed).standard_normal((h, w)); r = nd.gaussian_filter(r, (sy, sx), mode="wrap"); return r / r.std()
class Sheet:
    def __init__(s): s.c = np.zeros((N_, N_, 3), np.float32); s.h = np.zeros((N_, N_), np.float32); s.r = np.full((N_, N_), .62, np.float32); s.m = np.full((N_, N_), 1., np.float32); s.g = np.zeros((N_, N_), np.float32); s.mm = np.ones((N_, N_, 2), np.float32)      # colour (linear), height mm, roughness, outline, gloss, mm a texel along x and y
    def done(s, relief=1.):
        gx = nd.sobel(s.h, 1) / 8 / s.mm[..., 0]; gy = nd.sobel(s.h, 0) / 8 / s.mm[..., 1]; k = lambda a: a.reshape(SIZE, SS, SIZE, SS, *a.shape[2:]).mean((1, 3)); n = np.stack([-gx, -gy], -1) * relief; n /= np.sqrt(1 + (n ** 2).sum(-1, keepdims=True)); return dict(c=k(s.c), n=np.clip(k(n), -.93, .93), rough=np.clip(k(s.r), .05, 1), mask=(np.clip(k(s.m), 0, 1) * 255).astype(np.uint8), gloss=np.clip(k(s.g), 0, 1))
def barbs(x, y, pitch, seed, slope=1.15, clump=1.):      # x, y mm along and across a feather: lines that leave the shaft at some fifty degrees, in uneven bunches; -1..1
    k = (x - np.abs(y) * slope); r = np.random.default_rng(seed); f = r.uniform(0, 7); return .55 * np.sin(k * 2 * np.pi / pitch + f + 1.2 * np.sin(k * .9 / pitch + f)) + clump * .45 * np.sin(k * 2 * np.pi / (pitch * 3.7) + 2 * f + np.sin(y / pitch))
def up_noise(b, ug, mu, mv, mm, seed):      # wobble of about so many millimetres at every place, whatever a texel measures there
    H, W = mu.shape; out = np.zeros((H, W), np.float32); wsum = np.zeros((H, W), np.float32) + 1e-6; lv = [1, 2, 4, 8, 16, 32]; want = np.log2(np.clip(mm / mu / 1.2, 1, 31.9)); wv = np.log2(np.clip(mm / mv / 1.2, 1, 31.9)); r = np.random.default_rng(int(seed * 100 + mm * 10))
    for i in range(6):
        for j in range(6):
            w = np.clip(1 - np.abs(want - i), 0, 1) * np.clip(1 - np.abs(wv - j), 0, 1)
            if w.max() > 0: n = nd.gaussian_filter(r.standard_normal((H, W)).astype(np.float32), (lv[j] * .6, lv[i] * .6), mode="reflect"); out += w * n / n.std(); wsum += w * w
            else: r.random()
    return out / np.sqrt(wsum)
def body(sh, b, plum, seed=1):
    """The skin from bill to tail. plum.body(P) -> colour, gloss, roughness at points P (dict of arrays); plum.size(P) length of the feathers in mm; plum.edge how much ends of feathers show"""
    x0, y0, x1, y1 = [v * SS for v in BODY]; W, H = x1 - x0, y1 - y0; ug = np.linspace(0, 1, 257); fg = np.linspace(0, np.pi, 129); T, F = np.meshgrid(b.t_of(ug), fg, indexing="ij"); G = b.skin(T, F); up = lambda a: nd.map_coordinates(a, np.meshgrid(np.linspace(0, 256, W), np.linspace(0, 128, H), indexing="xy"), order=1).astype(np.float32); X, Y, Z = (up(G[..., k]) for k in range(3))
    soft = plum.soft
    mu = up(np.linalg.norm(np.gradient(G, axis=0), axis=-1) * 256 / W); mv = up(np.maximum(np.linalg.norm(np.gradient(G, axis=1), axis=-1), .02) * 128 / H); U, V = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H)); px = X * b.q["scale"] + b.q["origin"][0]; pz = b.q["origin"][1] - Z * b.q["scale"]
    P = dict(u=U.astype(np.float32), f=V * np.pi, t=np.interp(U, ug, b.t_of(ug)), x=px, z=pz, y=Y); P['n'] = {k: up_noise(b, ug, mu, mv, k, seed) for k in (.7, 2.2, 6.)}; base, gloss, rough = plum.body(P); size = plum.size(P); show = plum.edge(P); C = base.astype(np.float32).copy(); D = np.zeros((H, W), np.float32); A = np.ones((H, W), np.float32); rng = np.random.default_rng(seed); Rr = np.zeros((H, W), np.float32)
    feats = []; u = 0.      # rows from the bill to the tail, set like tiles
    k = 0
    while u < W - 2:
        col = int(min(W - 1, u)); st = size[:, col] * .42; v = rng.uniform(0, 1) * 4
        while v < H: j = int(v); feats.append((u + rng.normal() * st[j] / mu[j, col] * .25, v + rng.normal() * 1.0, size[j, col] * rng.uniform(.85, 1.15))); v += max(1.5, size[j, col] * .52 / mv[j, col])
        u += max(1.2, np.median(size[:, col]) * .36 / np.median(mu[:, col])); k += 1
    flow = plum.flow(P)
    for u, v, L in sorted(feats, key=lambda a: -a[0]):      # those near the bill lie on those behind
        j, i = int(np.clip(v, 0, H - 1)), int(np.clip(u, 0, W - 1)); a, c = mu[j, i], mv[j, i]; rx, ry = int(L / a) + 2, int(L * .62 / c) + 2; i0, i1, j0, j1 = max(0, i - rx // 3), min(W, i + rx), max(0, j - ry), min(H, j + ry); 
        if i1 - i0 < 2 or j1 - j0 < 2: continue
        dx = (np.arange(i0, i1) - u)[None] * a; dy = (np.arange(j0, j1) - v)[:, None] * c; an = flow[j, i] + rng.normal() * .12; x = dx * np.cos(an) + dy * np.sin(an); y = -dx * np.sin(an) + dy * np.cos(an); s = x / L; w = L * .40; sd = int(rng.integers(1 << 30)); bb = barbs(x, y * soft, max(.34, 2.8 * a, L * .05), sd); y2 = y / w; tip = 1 - np.clip((s - .55) / .45, 0, 1) ** 2.2; edge = np.sqrt(np.clip(tip, 0, 1)) - np.abs(y2) + bb * .06 * (s > .3); m = np.clip(edge / .16, 0, 1) * np.clip((s + .15) / .3, 0, 1)
        if m.max() <= 0: continue
        sl = (slice(j0, j1), slice(i0, i1)); e = show[j, i]; tone = 1 + (rng.normal() * .06 + bb * .05) * (.35 + .65 * e); cc = base[sl] * tone[..., None]; cc = plum.feather(cc, s, y2, j, i, P, rng, edge, sl); hh = e * L * (.012 + .030 * np.clip(s, 0, 1)) * (1 - .5 * y2 ** 2) + bb * .006 * L ** .5;
        C[sl] += (cc - C[sl]) * m[..., None]; D[sl] += (hh - D[sl]) * m; Rr[sl] += (bb - Rr[sl]) * m
    ao = np.clip(1 - (nd.gaussian_filter(D, 3) - D) * plum.dark / np.maximum(D.std(), 1e-6) * .09, .55, 1.12); C *= ao[..., None]; n1, n2 = noise(H, W, .75, 5, seed + 5), noise(H, W, 1.7, 11, seed + 6); far = plum.strand(P); C *= (1 + (n1 * .040 + n2 * .035) * far)[..., None]; D += (n1 * .010 + n2 * .016) * far * b.q['eye_r'] ** .5
    s = (slice(y0, y1), slice(x0, x1)); sh.c[s] = np.clip(C, 0, 1); sh.h[s] = D; sh.r[s] = np.clip(rough + Rr * .05, .1, 1); sh.g[s] = gloss; sh.mm[s] = np.stack([mu, mv], -1)
def quills(sh, b, plum):
    """Single feathers, each in its own box: long ones of wing and tail, coverts"""
    hw = b.q["open"]["hw"][0]
    for n, (x0, y0, x1, y1) in CELL.items():
        if n in ("BILL", "EYE", "LID", "LEG", "OVER", "OVER2", "UNDER"): continue
        big = (x1 - x0) > 200; L = {"P": max(b.q["open"]["prim"]), "S": b.q["open"]["sec"][0], "T": b.q["open"]["sec"][0] * .9, "R": np.linalg.norm(np.subtract(*b.q["tail"])) / b.q["scale"]}.get(n[0], hw * 4) if big or n[0] in "PSTR" else hw * 3.2; w = {"R": b.q["tail_w"] * .62}.get(n[0], hw) if big else hw * .95; W, H = (x1 - x0) * SS, (y1 - y0) * SS; sd = zlib.crc32(n.encode()); rng = np.random.default_rng(sd)
        s = np.linspace(0, 1, W)[None].repeat(H, 0); t = np.linspace(-1, 1, H)[:, None].repeat(W, 1); outer = n[0] in "P" and n != "PC"; ax = {"P": -.42 if n != "P1" else -.2, "S": -.25, "T": -.05, "R": -.1 if n == "R1" else -.35, "G": -.2}.get(n[0], -.08) * (n not in ("PC",)); x, y = s * L, (t - ax) * w      # the shaft stands nearer to the leading edge
        sharp = {"P": 1.0, "S": 1.5, "T": 1.0, "R": 1.35}.get(n[0], 1.25) if n not in ("P1", "PC") else 1.0; st = {"P": .62, "S": .88, "T": .78, "R": .90}.get(n[0], .52); q = np.clip((s - st) / (1 - st), 0, 1); wide = np.where(t > ax, (1 - q ** 2.2) ** (.5 * sharp), (1 - q ** 1.9) ** (.62 * sharp)); wide = np.where(s < .12, wide * (.45 + .55 * smooth(0, .12, s)), wide); rel = np.where(t > ax, (t - ax) / (1 - ax), (ax - t) / (1 + ax)); pitch = max(.5 if big else .30, L / W * 3.2)
        bb = barbs(x, y, pitch, sd, 1.4 if big else 1.1, .8); fr = noise(H, W, 1.2, 5, sd % 999); edge = wide * .97 - rel + (bb * .008 + fr * .010) * (1.4 if not big else 1); 
        for _ in range(2 if big else 3):      # where barbs have come apart
            c0 = rng.uniform(.35, .95) * L; k = x - np.abs(y) * (1.4 if big else 1.1); sg = rng.choice([-1, 1]); edge -= np.clip(1 - np.abs(k - c0) / (L * .006), 0, 1) * np.clip(rel - .45, 0, 1) * 1.1 * (np.sign(t - ax) == sg)
        m = np.clip(edge / .05 + .5, 0, 1); shaft = np.exp(-(y / (w * (.055 if big else .035) * (1.15 - s * .8))) ** 2); col, gloss, rough = plum.quill(n, s, t, rel, np.sign(t - ax), edge, rng); vein = 1 + bb * (.055 if big else .06) + rng.normal() * .02; c = col * vein[..., None]; c = c * (1 - shaft[..., None] * .55) + shaft[..., None] * .55 * plum.shaft(n, col); c *= (1 - .22 * np.clip(1 - edge / .06, 0, 1))[..., None] if plum.dark > .5 else 1; c *= (.80 + .20 * smooth(0, .35, s))[..., None] if not big else 1
        h = w * (.045 * shaft + bb * .005) + w * .10 * (1 - np.clip(rel, 0, 1.2) ** 2); sl = (slice(y0 * SS, y1 * SS), slice(x0 * SS, x1 * SS)); sh.c[sl] = np.clip(c, 0, 1); sh.h[sl] = h; sh.r[sl] = np.clip(rough + bb * .05, .1, 1); sh.m[sl] = m; sh.g[sl] = gloss; sh.mm[sl] = [L / W, 2 * w / H]
def eye(sh, plum):
    x0, y0, x1, y1 = [v * SS for v in CELL["EYE"]]; n = x1 - x0; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r = np.hypot(X, Y); a = np.arctan2(Y, X); iris, rim, pupil = plum.iris; k = smooth(pupil - .04, pupil + .03, r); f = 1 + .22 * np.sin(a * 23 + 3 * np.sin(a * 5)) * smooth(pupil, pupil + .1, r) + .12 * np.sin(a * 61); c = np.asarray(iris)[None, None] * (f * (1 + .35 * smooth(pupil + .25, pupil + .02, r)))[..., None]; c = c + (np.asarray(rim) - c) * smooth(.72, .90, r)[..., None]; c = c * k[..., None] + .004 * (1 - k[..., None]); c *= (1 - .75 * smooth(.88, .99, r))[..., None]; sl = (slice(y0, y1), slice(x0, x1)); sh.c[sl] = c; sh.r[sl] = .06; sh.h[sl] = 0
    x0, y0, x1, y1 = [v * SS for v in CELL["LID"]]; H, W = y1 - y0, x1 - x0; s = np.linspace(0, 1, W)[None].repeat(H, 0); c = np.asarray(plum.lid[0])[None, None] * (1 - s[..., None]) + np.asarray(plum.lid[1])[None, None] * s[..., None]; g = nd.gaussian_filter(np.random.default_rng(4).standard_normal((H, W)), 2.2); g /= g.std(); sl = (slice(y0, y1), slice(x0, x1)); sh.c[sl] = np.clip(c * (1 + g[..., None] * .16), 0, 1); sh.h[sl] = g * .02; sh.mm[sl] = .06; sh.r[sl] = .45
def horn(sh, b, plum):      # bill and legs
    x0, y0, x1, y1 = [v * SS for v in CELL["BILL"]]; H, W = y1 - y0, x1 - x0; s = np.linspace(0, 1, W)[None].repeat(H, 0); v = np.linspace(0, 1, H)[:, None].repeat(W, 1); c, r, h = plum.bill(s, v, noise(H, W, 1.5, 6, 11), noise(H, W, 6, 6, 12)); L = np.linalg.norm(np.subtract(b.q["bill"]["top"][0], b.q["bill"]["top"][-1])) / b.q["scale"]; sl = (slice(y0, y1), slice(x0, x1)); sh.c[sl] = np.clip(c, 0, 1); sh.r[sl] = r; sh.h[sl] = h; sh.mm[sl] = [L / W, 2 * b.q["bill"]["w"][0] * 3 / H]
    x0, y0, x1, y1 = [v * SS for v in CELL["LEG"]]; H, W = y1 - y0, x1 - x0; s = np.linspace(0, 1, W)[None].repeat(H, 0); v = np.linspace(0, 1, H)[:, None].repeat(W, 1); q = b.q; tl = np.linalg.norm(np.subtract(q["leg"][1], q["leg"][2])) / q["scale"]; tr = q["tarsus"]; front = np.abs(((v + .5) % 1) - .5) * 2 if plum.scute == 0 else np.abs(((v - .5 + .5) % 1) - .5) * 2      # 0 before the leg, 1 behind
    shank = s < .455; claw = s > .925; k = np.where(shank, s / .45 * tl / (tr * 1.15), (s - .47) / .44 * q["toes"][0] / (q["toes"][4] * 1.05)); fr = np.abs((k + .07 * np.sin(v * 40)) % 1 - .5) * 2; plate = 1 - smooth(.80, .98, fr); hx = np.cos(v * 2 * np.pi * 8) * np.cos(k * 2 * np.pi * 1.6 + np.round(v * 8) * np.pi); fine = smooth(-.55, .2, hx); up = np.abs(v - .5) * 2 if False else front; mix_ = smooth(.42, .55, up); p = plate * (1 - mix_) + fine * mix_; n1, n2 = noise(H, W, 5, 9, 31), noise(H, W, 1.3, 1.3, 32)
    c = np.asarray(plum.leg[0])[None, None] * (1 + .16 * n1 + .07 * n2)[..., None]; c = c * (.62 + .38 * p)[..., None] + (1 - p)[..., None] * .38 * np.asarray(plum.leg[1]); cl = np.asarray(plum.claw)[None, None] * (1 + .1 * n2)[..., None]; c = np.where(claw[..., None], cl, c); sl = (slice(y0, y1), slice(x0, x1)); sh.c[sl] = np.clip(c, 0, 1); sh.r[sl] = np.where(claw, .30, .46 + .1 * (1 - p)); sh.h[sl] = np.where(claw, 0, p * tr * .10); sh.mm[sl] = [np.mean([tl / (.45 * W), q["toes"][0] / (.44 * W)]), 2 * np.pi * tr / H]
def sheets(sh, b, plum, make, look):
    """The small coverts over and under the spread wing, and the whole folded wing as it is seen from the side, for the far meshes: drawn from the near mesh itself"""
    hw = b.q["open"]["hw"][0]
    for n in ("OVER2", "UNDER"):
        x0, y0, x1, y1 = [v * SS for v in CELL[n]]; W, H = x1 - x0, y1 - y0; S = 2; C = np.zeros((H, W, 3)); D = np.zeros((H, W)); s = np.linspace(0, 1, W)[None].repeat(H, 0); v = np.linspace(0, 1, H)[:, None].repeat(W, 1); C[:] = plum.sheet(n, s, v); span = np.linalg.norm(b.q["open"]["tip"]) * 1.4; ch = b.q["open"]["sec"][0] * .5; a, c = span / W, ch / H; rng = np.random.default_rng(5); base = C.copy(); L = hw * 1.25; fs = [(i, j) for j in np.arange(H, -L / c, -L * .42 / c) for i in np.arange(0, W + 8, L * .55 / a)]
        for i, j in fs:
            i += rng.normal() * 2; j += rng.normal() * 1.5; ii = np.arange(max(0, int(i - L / a)), min(W, int(i + L / a))); jj = np.arange(max(0, int(j)), min(H, int(j + L / c)))
            if len(ii) < 2 or len(jj) < 2: continue
            x = (jj - j)[:, None] * c; y = (ii - i)[None] * a; q = x / L; bb = barbs(x, y, 2.6 * c, int(rng.integers(1 << 30))); e = np.sqrt(np.clip(1 - np.clip((q - .5) / .5, 0, 1) ** 2, 0, 1)) - np.abs(y) / (L * .42) + bb * .05; m = np.clip(e / .12, 0, 1); sl = (slice(jj[0], jj[-1] + 1), slice(ii[0], ii[-1] + 1)); cc = plum.covert(n, base[sl] * (1 + bb * .06 + rng.normal() * .05)[..., None], q, e); C[sl] += (cc - C[sl]) * m[..., None]; D[sl] += (L * .035 * q + bb * .01 - D[sl]) * m
        sl = (slice(y0, y1), slice(x0, x1)); sh.c[sl] = np.clip(C, 0, 1); sh.h[sl] = D; sh.mm[sl] = [a, c]; sh.r[sl] = plum.rough; sh.g[sl] = plum.sheen
def flat(sh, tex, b, m):      # OVER: the feathers of the folded wing as they lie, looked at along the normal of the leaf. tex: what Sheet.done gave
    from look import raster
    x0, y0, x1, y1 = CELL["OVER"]; W, H = (x1 - x0) * 3, (y1 - y0) * 3; w = b.fold; keep = (m["b"][:, 0] == B["foldL"]); av = np.linspace(-.02, 1.02, 160); vv = np.linspace(-1.15, 1.25, 90); G = w.at(*np.meshgrid(av, np.clip(vv, -1.2, 1.3), indexing="ij")); from scipy.spatial import cKDTree; t = cKDTree(G.reshape(-1, 3)); _, k = t.query(m["p"][keep]); A, V = av[k // 90], vv[k % 90]; nn = w.normal(A, V); d = ((m["p"][keep] - G.reshape(-1, 3)[k]) * nn).sum(1); idx = np.full(len(keep), -1); idx[keep] = np.arange(keep.sum()); f = idx[m["f"]]; f = f[(f >= 0).all(1)]
    p4 = np.stack([A * W, (V * .5 + .5) * H, -d, np.ones(len(d))], 1); i, bb, _ = raster(f, p4, m["uv"][keep], np.ones(len(f)), tex["mask"], W, H); hit = i >= 0; uv = (m["uv"][keep][f[i[hit]]] * bb[hit][:, :, None]).sum(1); u = np.clip(uv * SIZE, 0, SIZE - 1).astype(int); out = {}
    for n in ("c", "rough", "gloss"): a = tex[n]; o = np.zeros((H, W) + a.shape[2:]); o[hit] = a[u[:, 1], u[:, 0]]; miss = ~hit; ix = nd.distance_transform_edt(miss, return_distances=False, return_indices=True); o = o[ix[0], ix[1]]; out[n] = o.reshape(H // 3, 3, W // 3, 3, *a.shape[2:]).mean((1, 3)); tex[n][y0:y1, x0:x1] = out[n]
    tex["n"][y0:y1, x0:x1] = 0; return tex
