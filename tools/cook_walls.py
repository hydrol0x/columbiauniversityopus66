#!/usr/bin/env python3
"""Wall materials: brickwork and dressed stone (copper and slate: tools/cook_metal.py).

  cook_walls.py SCANDIR OUTDIR [layer names]

Brick layers are laid, not tiled: single bricks are cut out of several CC0 scans (their colour over its mean, relief and
roughness), graded, and set in the real bond at true size on a mortar bed. src/world.cpp (kBond) tells the shader the bond, so it
can give every brick of a wall its own choice from the sheet and nothing repeats. Stone layers are woven from patches of
one or two evened scans. Heights are in millimetres until the last step, so relief, normals and
the parallax depth (kDepth) agree. SCANDIR holds NAME.basecolor.jpg, NAME.normal.jpg, NAME.roughness.jpg and
NAME.displacement.png at 4096 (or 2048) from the MatSynth collection, CC0 entries only.
Each layer becomes NN_name_c.jpg (albedo), _n.jpg (nx, ny, roughness) and _h.jpg (relief, 1 = highest).
"""
import sys, os, math, numpy as np, cv2, multiprocessing as mp
N = 2048
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
LUM = np.array([.3, .59, .11], np.float32)
def rd(n, c, size=None):
    for e in ("jpg", "png"):
        p = f"{SCAN}/{n}.{c}.{e}"
        if os.path.exists(p): break
    else: return None
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED); s = 65535. if im.dtype == np.uint16 else 255.
    if size and im.shape[0] != size: im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA if im.shape[0] > size else cv2.INTER_CUBIC)
    return ((im[..., ::-1] if im.ndim == 3 else im) / s).astype(np.float32)
def blurw(x, s):
    if s > 12: k = 2 if s < 24 else 4 if s < 64 else 8; n = x.shape[0]; return cv2.resize(np.pad(blurw(cv2.resize(x, (n // k, n // k), interpolation=cv2.INTER_AREA), s / k), [(2, 2), (2, 2)] + [(0, 0)] * (x.ndim - 2), mode="wrap"), None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)[2 * k:-2 * k, 2 * k:-2 * k]
    p = min(int(s * 3) + 1, x.shape[0] - 1); y = np.pad(x, [(p, p), (p, p)] + [(0, 0)] * (x.ndim - 2), mode="wrap"); return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]
def noise(cells, seed, octaves=4, gain=.5, size=N, ax=1):
    """tileable smooth noise, mean 0, deviation about 1; ax > 1 stretches it vertically"""
    r = np.random.default_rng(seed); out = np.zeros((size, size), np.float32); a = 1; tot = 0
    for o in range(octaves):
        cx, cy = cells * 2 ** o, max(1, int(cells * 2 ** o / ax))
        if cx > size // 2: break
        g = np.pad(r.standard_normal((cy, cx)).astype(np.float32), 3, mode="wrap"); b = cv2.resize(g, None, fx=size / cx, fy=size / cy, interpolation=cv2.INTER_CUBIC); x, y = int(3 * size / cx), int(3 * size / cy); out += a * b[y:y + size, x:x + size]; tot += a * a; a *= gain
    return (out - out.mean()) / out.std()
def integrate(n, keep=None):
    """height in pixels from a normal map (Frankot-Chellappa); keep = longest wavelength in pixels that is kept"""
    m = n * 2 - 1; z = np.maximum(m[..., 2], .25); p, q = -m[..., 0] / z, m[..., 1] / z; fy = np.fft.fftfreq(p.shape[0])[:, None]; fx = np.fft.rfftfreq(p.shape[1])[None]
    wx, wy = 2j * np.pi * fx, 2j * np.pi * fy; d = np.abs(wx) ** 2 + np.abs(wy) ** 2; d[0, 0] = 1; H = (np.conj(wx) * np.fft.rfft2(p - p.mean()) + np.conj(wy) * np.fft.rfft2(q - q.mean())) / d; H[0, 0] = 0
    if keep: H *= 1 - np.exp(-(fx * fx + fy * fy) * keep * keep)
    return np.fft.irfft2(H, p.shape).astype(np.float32)
def h2n(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, gy * l, l], -1)
def save(i, name, c, h, r, mm, depth, nk=1., soft=.6, qc=90, qn=90, qh=86, mean=None):
    """c linear albedo, h relief in mm (0 = face), r roughness, mm = size of a pixel, depth = kDepth in mm (0: stretch h)"""
    c = c.astype(np.float32); M = np.array(mean if mean is not None else MEAN[i], np.float32)
    for _ in range(3): c *= M / lin(srgb(c)).reshape(-1, 3).mean(0)                  # the colours were matched to the footage: keep every layer's mean
    n = h2n(blurw(h, soft) if soft else h, nk / mm)
    lo, hi = (-depth, 0) if depth else np.percentile(h, (.5, 99.5)); u = np.clip((h - lo) / (hi - lo), 0, 1)
    c, n, r, u = c[::-1], n[::-1], r[::-1], u[::-1]                                  # the renderer puts the first row at the foot of the wall
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_c.jpg", (srgb(c)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, qc])
    p = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(r, .02, 1)], -1); cv2.imwrite(f"{OUT}/{i:02d}_{name}_n.jpg", (np.clip(p, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, qn, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_h.jpg", (u * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, qh]); return name
# linear mean of every layer as calibrated against the footage (kMat in src/world.cpp multiplies these)
MEAN = {0: (.1160, .0490, .0385), 1: (.2152, .0610, .0435), 2: (.4201, .2853, .1596), 3: (.1718, .0653, .0450), 4: (.4057, .3401, .2495), 5: (.3304, .3013, .2719), 6: (.4074, .2654, .1985), 21: (.1114, .0962, .0820), 22: (.3360, .2964, .2267), 23: (.2688, .2588, .2389), 25: (.4915, .4342, .3375), 28: (.1280, .0575, .0505)}

# ---- cutting bricks out of scans --------------------------------------------------------------------------------------
def segment(n, S=1024):
    """brick mask of a scan: start from the height, then let a linear discriminant on colour, height and roughness settle it"""
    c, h, r = rd(n, "basecolor", S), rd(n, "displacement", S), rd(n, "roughness", S); H = integrate(rd(n, "normal", S), S / 6); lc = np.log(lin(c) + .01); lc = lc - blurw(lc, S / 8)
    f = [blurw(lc @ LUM, 1.5), blurw(lc[..., 0] - lc[..., 1], 2), blurw(lc[..., 1] - lc[..., 2], 2), blurw(H, 1), blurw(r, 2) - blurw(r, S / 10)]
    if h is not None: f.append(blurw(h - blurw(h, S / 24), 1))
    F = np.stack(f, -1).reshape(-1, len(f)); F = (F - F.mean(0)) / (F.std(0) + 1e-6); s = F[:, 3] * 1. + (F[:, 5] if h is not None else 0)
    for it in range(5):
        t = s[::17]; o = np.histogram(t, 256); w = o[0].astype(float); x = (o[1][1:] + o[1][:-1]) / 2; cw = np.cumsum(w); cm = np.cumsum(w * x); v = (cm[-1] * cw / cw[-1] - cm) ** 2 / (cw * (cw[-1] - cw) + 1e-9); th = x[np.argmax(v[:-1])]; m = s > th
        a, b = F[m][::13], F[~m][::13]; W = np.cov(a.T) + np.cov(b.T) + np.eye(F.shape[1]) * .15; s = F @ np.linalg.solve(W, a.mean(0) - b.mean(0))
    m = m.reshape(S, S).astype(np.uint8); return m, H
def bricks(n, debug=None):
    """list of (rect, kind) in mask pixels, with the smoothed mask and the relief"""
    m, H = segment(n); P = 160; S = m.shape[0]; M = np.pad(m, P, mode="wrap"); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)); M = cv2.morphologyEx(cv2.morphologyEx(M, cv2.MORPH_CLOSE, k), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    cnt, lab, st, cen = cv2.connectedComponentsWithStats(M, connectivity=4); hs = np.median([st[i][3] for i in range(1, cnt) if st[i][4] > 400 and st[i][2] > st[i][3] * 1.1]); out = []
    for i in range(1, cnt):
        x, y, w, h, a = st[i]
        if not (P <= cen[i][0] < P + S and P <= cen[i][1] < P + S) or h > hs * 1.35 or h < hs * .72 or w > hs * 5.2 or w < hs * 1.1 or x < 2 or y < 2 or x + w > M.shape[1] - 2 or y + h > M.shape[0] - 2: continue
        q = (lab[y:y + h, x:x + w] == i).astype(np.uint8); cs, _ = cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = cv2.drawContours(np.zeros_like(q), cs, -1, 1, -1); X = q.sum(0) > h * .45; Y = q.sum(1) > w * .5
        if X.sum() < 8 or Y.sum() < 8: continue
        x0, x1 = np.flatnonzero(X)[[0, -1]]; y0, y1 = np.flatnonzero(Y)[[0, -1]]; w2, h2 = x1 - x0 + 1, y1 - y0 + 1; f = q[y0:y1 + 1, x0:x1 + 1].mean(); xs = np.arange(x0, x1 + 1); mid = np.array([np.flatnonzero(q[:, u]).mean() if q[:, u].any() else np.nan for u in xs]); ok = np.isfinite(mid); ang = np.polyfit(xs[ok], mid[ok], 1)[0] if ok.sum() > 8 else 0
        if f < .88 or abs(ang) > .08: continue
        out.append((x + (x0 + x1 + 1) / 2 - P, y + (y0 + y1 + 1) / 2 - P, float(w2), float(h2), float(ang)))
    if debug: 
        d = (rd(n, "basecolor", S)[..., ::-1] * 255).astype(np.uint8).copy(); d[m == 0] = d[m == 0] // 2 + np.array([90, 0, 0], np.uint8)
        for cx, cy, w, h, a in out: cv2.polylines(d, [np.int32(cv2.boxPoints(((cx, cy), (w, h), math.degrees(a))))], True, (0, 255, 0) if w / h > 2.6 else (0, 255, 255), 3)
        cv2.imwrite(debug, cv2.resize(d, (900, 900), interpolation=cv2.INTER_AREA))
    return out, m, H
# ---- laying them -----------------------------------------------------------------------------------------------------
def ratio(n, size, s, even=1.):
    """a scan's colour over its local mean, linear"""
    c = lin(rd(n, "basecolor", size)); return c / np.maximum(blurw(c, s), 1e-3) if even else c / c.reshape(-1, 3).mean(0)
def lay(i, name, src, bond, brick, joint, look, mortar, recess, depth, seed, relief=1., ragged=.3, kinds=None, flash=0., rough=.80, grime=.13, sooty=0., smear=.9, axis=(-.35, .25, -.55)):
    """bond (pairs, courses, kind): kind 1 Flemish, 2 running, 3 running with a header course every sixth (kBond in world.cpp);
    brick (length, height) and joint in mm, joint may be (bed joint, head joint); look (lum spread, warm-cool spread, saturation of the scan's own variation);
    ragged = how far a scan's worn arris may eat into the face, in joint widths; kinds = the sorts of brick in the wall, a list of (share of the stretchers,
    share of the headers, colour over the mean, gloss: added to the roughness); flash = darker bands and ends left by the kiln; sooty = dark dust on the bed joints; axis = the colour
    in which one brick differs from the next besides its brightness"""
    P, C, kind = bond; L, Hb = brick; jb, jh = joint if isinstance(joint, tuple) else (joint, joint); joint = min(jb, jh); rg = np.random.default_rng(seed); hd = (L - jh) / 2; pitch = L + hd + 2 * jh if kind == 1 else L + jh; T = P * pitch; mm = T / N; ch = T / C; bh = ch - jb
    kinds = kinds or [(1., 1., (1., 1., 1.), 0.)]; cells = []            # centre x, centre y, length, header?
    for r in range(C):
        for p in range(P):
            o = (p + .5 * (r & 1)) * pitch; y = T - (r + .5) * ch
            if kind == 1: cells += [(o + jh / 2 + L / 2, y, L, 0), (o + jh * 1.5 + L + hd / 2, y, hd, 1)]
            elif kind == 3 and r % 6 == 5: cells += [(o + pitch * .25, y, hd, 1), (o + pitch * .75, y, hd, 1)]
            else: cells += [(o + pitch / 2, y, L, 0)]
    col = np.zeros((N, N, 3), np.float32); hh = np.zeros((N, N), np.float32); rr = np.full((N, N), .85, np.float32); al = np.zeros((N, N), np.float32); lib = {0: [], 1: []}; S = {}
    for n in src:
        b, m, H = bricks(n); q = m.shape[0]; hs = np.median([k[3] for k in b]); z = 2048 if hs > 34 else 4096; k = z // q; c = lin(rd(n, "basecolor", z)); H = integrate(rd(n, "normal", z), z / 5); ro = rd(n, "roughness", z); sc = Hb / (hs * k)                  # mm per source pixel
        fill = cv2.resize(blurw(cv2.morphologyEx(np.pad(m, 20, mode="wrap"), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))[20:-20, 20:-20].astype(np.float32), .8), (z, z), interpolation=cv2.INTER_CUBIC)
        if sc < mm / 1.25: g = .45 * mm / sc; c, H, ro = blurw(c, g), blurw(H, g), blurw(ro, g)
        S[n] = (c, H * sc * relief, ro, fill); pad = 60
        S[n] = tuple(np.pad(a, [(pad, pad), (pad, pad)] + [(0, 0)] * (a.ndim - 2), mode="wrap") for a in S[n])
        for cx, cy, w, h, a in b:
            asp = w / h; cx, cy, w, h = cx * k + pad, cy * k + pad, w * k, h * k; t = (n, cx, cy, w, h, a)
            x0, x1, y0, y1 = int(cx - w * .42), int(cx + w * .42), int(cy - h * .3), int(cy + h * .3); f = S[n][0][max(0, y0):y1, max(0, x0):x1].reshape(-1, 3); 
            if len(f) < 50: continue
            mu = f.mean(0); sd = f @ LUM; sd = sd.std() / sd.mean(); g = S[n][1][max(0, y0):y1, max(0, x0):x1]; sdh = (g - blurbox(g)).std(); t += (mu, sd, sdh)
            if asp > 2.6: lib[0].append(t); lib[1] += [(n, cx + e * w * .25, cy, w * .5, h, a, mu, sd, sdh) for e in (-1, 1)] if asp > 3 else []
            elif asp > 1.25: lib[1].append(t); lib[1].append(t)
    for k in (0, 1): v = np.array([t[7] for t in lib[k]]); g = np.array([t[8] for t in lib[k]]); lib[k] = [t for t in lib[k] if t[7] < np.percentile(v, 88) and t[8] < np.percentile(g, 90)]
    bags = {0: [], 1: []}; sorts = {0: [], 1: []}; count = {h: sum(1 for c in cells if c[3] == h) for h in (0, 1)}; wob = noise(150, seed + 9, 3) * .22; print(name, f"tile {T:.0f} mm, {mm:.3f} mm per pixel, course {ch:.1f}, pitch {pitch:.1f}, {len(cells)} bricks from {len(lib[0])} stretchers and {len(lib[1])} headers", flush=True)
    for h in (0, 1):                                                    # exact shares, shuffled, so that one sheet holds every sort in its due number
        w = np.array([k[h] for k in kinds]); w = np.floor(np.cumsum(w) / w.sum() * count[h] + .5).astype(int); sorts[h] = [k for k in range(len(kinds)) for _ in range(w[k] - (w[k - 1] if k else 0))]; sorts[h] = [sorts[h][k] for k in rg.permutation(count[h])]
    for x, y, l, hdr in cells:
        if not bags[hdr]: bags[hdr] = list(rg.permutation(len(lib[hdr])))
        n, cx, cy, w, h, a, mu, sd, sdh = lib[hdr][bags[hdr].pop()]; c, H, ro, fill = S[n]; x += rg.normal(0, .4); y += rg.normal(0, .3); l2 = l + rg.normal(0, .6); h2 = bh + rg.normal(0, .35); rot = rg.normal(0, .0018); fx, fy = rg.choice([-1, 1]), rg.choice([-1, 1]); sort = kinds[sorts[hdr].pop()]
        mgx, mgy = l / 2 + jh * .8, bh / 2 + jb * .8; u0, u1, v0, v1 = int((x - mgx) / mm), int((x + mgx) / mm) + 1, int((y - mgy) / mm), int((y + mgy) / mm) + 1
        sx, sy = fx * w / l2 * mm, fy * h / h2 * mm; A = np.array([[sx, sx * rot], [-sy * rot, sy]]); A = np.array([[1, 0], [a, 1]]) @ A; o = np.array([cx, cy]) + A @ (np.array([u0, v0]) + .5 - np.array([x, y]) / mm) - .5; M = np.concatenate([A, o[:, None]], 1).astype(np.float64); sz = (u1 - u0, v1 - v0)
        W = lambda im: cv2.warpAffine(im, M, sz, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        ix, iy = np.arange(u0, u1) % N, np.arange(v0, v1) % N; J = np.ix_(iy, ix)
        cc, hc, rc, fc = W(c), W(H), W(ro), W(fill); yy, xx = np.mgrid[v0:v1, u0:u1].astype(np.float32); dx, dy = (xx + .5) * mm - x, (yy + .5) * mm - y; rad = rg.uniform(1.2, 3.2); qx, qy = np.maximum(np.abs(dx) - (l2 / 2 - rad), 0), np.maximum(np.abs(dy) - (h2 / 2 - rad), 0); e = np.where((qx > 0) & (qy > 0), rad - np.hypot(qx, qy), np.minimum(l2 / 2 - np.abs(dx), h2 / 2 - np.abs(dy))) + wob[J]      # distance to the arris, corners a little rounded, edges not quite straight
        box = np.clip(e / mm + .5, 0, 1); core = np.clip((e - joint * ragged) / 2, 0, 1) if ragged > .1 else box
        f = np.maximum(np.clip((fc - .5) * 2.2 + .5, 0, 1), core) * box; w8 = core + 1e-4; hc = hc - (hc * w8).sum() / w8.sum(); hc = np.clip(hc, -2.6 * min(1, relief * 1.5), 1.1 * min(1, relief * 1.5)) + rg.normal(0, .25) + dx * rg.normal(0, .0025) + dy * rg.normal(0, .005) - .55 * np.exp(-np.maximum(e, 0) / 1.1)
        lum, wc, sat = look; q = cc / mu; g = (q @ LUM)[..., None]; q = g + (q - g) * sat; d = rg.normal(0, lum); t = rg.normal(0, wc) + .5 * d; tone = np.exp(d + np.array(axis) * t)
        tone = tone * np.array(sort[2])
        if flash > 0:                                                   # kiln marks: one end, both ends or a band where the next brick lay across it burnt darker and less red
            u, vv = dx / l2 + .5, dy / h2 + .5; s = rg.integers(0, 4 if not hdr else 3); lo = rg.uniform(.12, .42); sl = rg.uniform(-.06, .06); u = u + sl * vv; u = 1 - u if rg.random() < .5 else u; F = 1 - np.clip((u - lo) / .10 + .5, 0, 1) if s == 0 else np.maximum(np.clip((.13 - u) / .07 + .5, 0, 1), np.clip((u - .87) / .07 + .5, 0, 1)) if s == 1 else 1 - np.clip(e / 9., 0, 1) if s == 2 else np.clip((.16 - np.abs(u - .5)) / .06 + .5, 0, 1)
            F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 3.5 / mm)[..., None] * rg.uniform(.15, 1.) * flash; q = q * (1 - F * np.array([.95, .62, .38]))
        f0 = f[..., None]; col[J] = col[J] * (1 - f0) + q * tone * f0; hh[J] = hh[J] * (1 - f) + hc * f; rr[J] = rr[J] * (1 - f) + (rough + sort[3] + (rc - rc.mean()) * .5) * f; al[J] = np.maximum(al[J], f)
    # mortar bed: evened concrete grain, tooled a little hollow, dirtier in patches, smeared up against the bricks
    g = np.tile(cv2.resize(ratio("acg_concrete_040", N, 30), (N // 2, N // 2), interpolation=cv2.INTER_AREA), (2, 2, 1)); gr = g @ LUM; grain = noise(420, seed + 1, 2) * .5 + (gr - blurw(gr, 3)) * 5; d = cv2.distanceTransform(np.pad((al < .5).astype(np.uint8), 40, mode="wrap"), cv2.DIST_L2, 5)[40:-40, 40:-40] * mm
    hm = -recess - .5 * np.clip(d / (joint * .5), 0, 1) + grain * .14 + noise(40, seed + 2, 4) * .25 + smear * np.exp(-d / 1.1); face = -.9
    dirt = noise(14, seed + 3, 5, .6); mc = np.array(mortar, np.float32) * (np.clip(1 + (g - 1) * .7, .55, 1.35)) * np.clip(1 + grime * dirt + .05 * grain, .55, 1.4)[..., None]
    f = al[..., None]; base = np.array(BASE[i], np.float32); h = al * (hh + face) + (1 - al) * hm; joints = mc * (1 - f); bricks_ = col * base * f; ao = np.clip(1 - .22 * np.clip((blurw(h, 3.5 / mm) - h) / 2.2, 0, 1), .6, 1)[..., None]
    if sooty > 0: up = np.roll(al, int(round(.45 * jb / mm)), 0); ao = ao * (1 - sooty * np.clip(blurw(up, .8 / mm), 0, 1) * (1 - al))[..., None]            # the bed joint lies in the shade of the brick above it
    bricks_ *= ao; M = np.array(MEAN[i])                             # joints get their shade from the shader (jointSky in shaders/facade.glsl)
    if sooty > 0: joints *= ao
    k = (M - joints.reshape(-1, 3).mean(0)) / bricks_.reshape(-1, 3).mean(0); print(name, "brick", (k * base).round(4), "mortar", np.array(mortar), "joint share %.3f" % (1 - al.mean()), flush=True); c = joints + bricks_ * k.astype(np.float32); r = al * rr + (1 - al) * .93
    return save(i, name, c, h, r, mm, depth, nk=.8, soft=.55, qc=90, qn=86, qh=88)
def blurbox(g): return cv2.blur(g, (9, 9))
BASE = {0: (.075, .032, .034), 28: (.10, .042, .036), 1: (.23, .062, .045), 2: (.42, .28, .16), 3: (.17, .055, .037)}          # first guess of the brick colour in layer space; the mean decides

# ---- stone, copper, slate --------------------------------------------------------------------------------------------
def weave(F, ok, seed, patch=420, power=3.):
    """fill a tile with patches from random places of a scan, feathered into each other without losing contrast (F is zero-mean);
    ok = where patches may lie (joints and stains are left out)"""
    rg = np.random.default_rng(seed); Z = F.shape[0]; out = np.zeros((N, N, F.shape[2]), np.float32); w1 = np.zeros((N, N), np.float32); w2 = np.zeros((N, N), np.float32); step = N / round(N / (patch * .5)); t = np.linspace(-1, 1, patch); u = np.maximum(0, 1 - np.abs(t)) ** .5; w = np.minimum.outer(u, u) ** power + 1e-6
    I = cv2.integral((~ok).astype(np.uint8)) if ok is not None else None; m = int(round(N / step))
    for a in range(m):
        for b in range(m):
            best = None
            for _ in range(60):
                y, x = rg.integers(0, Z - patch, 2); bad = 0 if I is None else I[y + patch, x + patch] - I[y, x + patch] - I[y + patch, x] + I[y, x]
                if best is None or bad < best[0]: best = (bad, y, x)
                if bad == 0: break
            _, y, x = best; q = F[y:y + patch, x:x + patch]; q = q[:, ::-1] if rg.random() < .5 else q; o = rg.integers(-step * .15, step * .15 + 1, 2); iy, ix = (np.arange(patch) + int(a * step) + o[0]) % N, (np.arange(patch) + int((b + .5 * (a & 1)) * step) + o[1]) % N; J_ = np.ix_(iy, ix); out[J_] += q * w[..., None]; w1[J_] += w; w2[J_] += w * w
    return out / np.sqrt(w2)[..., None]
def scanf(n, z, even):
    """scan resampled to z pixels as (log colour over local mean, relief in pixels, roughness about its mean)"""
    z = int(round(z / 64)) * 64; s = 2048 if z <= 2048 and os.path.exists(f"{SCAN}/{n}.basecolor.jpg") else 4096; q = lambda im: cv2.resize(im, (z, z), interpolation=cv2.INTER_AREA if z < s else cv2.INTER_CUBIC); c = np.log(np.maximum(q(lin(rd(n, "basecolor", s))), 1e-3)); c = c - blurw(c, even); H = q(integrate(rd(n, "normal", s), s / 6)) * z / s; H = H - blurw(H, even); r = q(rd(n, "roughness", s)); return np.concatenate([c, H[..., None], (r - blurw(r, even))[..., None]], -1).astype(np.float32)
def mono(c, k): g = (c @ LUM)[..., None]; return g + (c - g) * k
def joints(h, reach=16):
    """mask of the joints of a coursed scan: rows that dip along the whole width, then columns that dip along a whole course"""
    Z = h.shape[0]; dip = lambda v: np.median(np.stack([np.roll(v, k) for k in range(-40, 41, 8)]), 0) - np.minimum(np.roll(v, 1), np.minimum(v, np.roll(v, -1))); out = np.zeros((Z, Z), np.uint8); v = dip(np.median(h, 1)); rows = [y for y in range(Z) if v[y] > .12 and v[y] == v[max(0, y - Z // 12):y + Z // 12].max()]; print("  courses at", rows)
    for y in rows: out[max(0, y - reach):y + reach] = 1
    for a, b in zip(rows, rows[1:] + [rows[0] + Z]):
        if b - a < 120: continue
        t = np.take(h, np.arange(a + 30, b - 30) % Z, 0); u = dip(np.median(t, 0)); cols = np.flatnonzero(u > .10)
        for x in cols: out[np.ix_(np.arange(a, b) % Z, np.arange(x - reach, x + reach) % Z)] = 1
    return out.astype(bool)
def flecks(n, size, seed, tilt=None, ecc=(.35, .8), sub=4):
    """n small tileable grains as a coverage mask: size = (smallest, largest) semi-axis in pixels, tilt = angle field they lie along, ecc = short over long axis"""
    rg = np.random.default_rng(seed); P = int(size[1]) + 4; m = np.zeros((N + 2 * P, N + 2 * P), np.float32); x, y = rg.uniform(0, N, n), rg.uniform(0, N, n); s = size[0] * (size[1] / size[0]) ** (rg.random(n) ** 2.2); e = rg.uniform(*ecc, n); v = rg.uniform(.45, 1, n); a = rg.normal(0, 22, n)
    if tilt is not None: a = a + np.degrees(tilt[y.astype(int) % N, x.astype(int) % N])
    k = 1 << sub
    for q in range(n):
        for ox in ((0, N) if x[q] < P else (0, -N) if x[q] > N - P else (0,)):
            for oy in ((0, N) if y[q] < P else (0, -N) if y[q] > N - P else (0,)): cv2.ellipse(m, (int((x[q] + ox + P) * k), int((y[q] + oy + P) * k)), (int(s[q] * k), max(k // 3, int(s[q] * e[q] * k))), a[q], 0, 360, float(v[q]), -1, cv2.LINE_AA, sub)
    return m[P:-P, P:-P]
def limestone(i, name, T, seed):
    """Indiana limestone, rubbed, a century old: a cemented sand of fossil grains about a millimetre across. The grain is that of a scanned fine sandstone; bedding (laminae a few
    millimetres to a few centimetres thick, gently folded, strong in one place and absent in the next), shell fragments, small voids and the soot that sits in them are laid over it"""
    mm = T / N
    A = scanf("th_sandstone_blocks_008", 2816, 40); e = joints(A[..., 3]) | (blurw((np.abs(A[..., 3]) > 1.1).astype(np.float32), 6) > .2); a = weave(A - blurw(A, 9), ~e, seed, 336); rg = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N; fold = .028 * noise(2, seed + 1, 2, .35) + .0035 * noise(9, seed + 2, 3, .5) + .0007 * noise(90, seed + 19, 3, .7); gy, gx = np.gradient(fold); tilt = -np.arctan(gx * N)                     # cross-bedding: the laminae dip up to 20 degrees
    v = (yy + fold) % 1.; lam = np.zeros(N * 4, np.float32); t = np.arange(N * 4) / (N * 4)
    for c, w in ((29, .35), (71, .6), (157, .8), (311, .7), (560, .4)): g = rg.standard_normal(c); g = np.interp(t * c, np.arange(c + 1), np.append(g, g[0])); lam += w * g
    lam = (lam - lam.mean()) / lam.std(); bed = cv2.remap(np.pad(lam, 2, mode="wrap")[None], (v * N * 4 + 1.5).astype(np.float32), np.zeros_like(v, np.float32), cv2.INTER_LINEAR); bed = blurw(bed, 1.2); zone = np.clip(.40 + .50 * noise(4, seed + 3, 4, .6), .04, 1.3) * np.clip(.75 + .45 * noise(26, seed + 20, 4, .8), .1, 1.5)
    coarse = np.clip(.5 + .35 * bed * zone + .35 * noise(5, seed + 4, 3), 0, 1); g1 = noise(900, seed + 5, 1); g2 = noise(460, seed + 6, 2, .7); grain = g1 * .5 + g2 * (.45 + .75 * coarse); grain /= grain.std()
    shell = flecks(7000, (.8, 2.8), seed + 7, tilt) * (.35 + .9 * coarse); dark = flecks(5200, (.7, 2.2), seed + 8, tilt) * (.4 + .8 * coarse); shard = flecks(520, (3., 8.5), seed + 9, tilt, (.12, .28)); shard = np.clip(shard - .4 * grain * shard, 0, 1)
    pit = flecks(2600, (.7, 2.8), seed + 10, tilt, (.35, .85)) * np.clip(noise(6, seed + 11, 3) * .8 + .55, 0, 1.); pit = np.maximum(pit, flecks(70, (2., 4.6), seed + 12, tilt, (.3, .7))); halo = blurw(pit, 2.2)
    sc = a[..., :3] @ LUM; big = noise(4, seed + 13, 4, .6); warm = noise(5, seed + 14, 4, .6) + .45 * bed * zone; rust = np.clip(flecks(60, (1.2, 3.), seed + 15) - .3, 0, 1); rust = blurw(rust, 1.5)
    f = .026 * grain + .10 * np.clip(sc, -.22, .14) + .006 * bed * zone + .004 * big + .10 * shell - .09 * dark + .06 * shard - .50 * pit - .12 * halo; c = np.exp(np.clip(f, -.9, .32)[..., None] + (.0048 * warm)[..., None] * np.array([1., .1, -1.6]) + rust[..., None] * np.array([-.02, -.14, -.34]))
    h = .026 * grain + .15 * np.clip(a[..., 3] * mm, -.15, .10) + .008 * bed * zone + .06 * shell + .06 * shard - .04 * dark - .75 * blurw(pit, .8) + .03 * noise(40, seed + 16, 3); tool = noise(300, seed + 17, 2, ax=60) * np.clip(.4 + .8 * noise(4, seed + 18, 2), 0, 1); h += .014 * tool
    return save(i, name, c, h, .86 + .35 * a[..., 4] + .012 * grain + .05 * pit - .03 * shard, mm, 0, nk=.9, soft=.45, qc=90, qn=84, qh=60)
def terracotta(i, name, T, seed):
    """pale matt terracotta and fine precast: an even slip peppered with paler and darker grit, pinholes, faint clouds from firing or pouring"""
    mm = T / N; A = scanf("th_sandstone_blocks_008", 2816, 40); a = weave(A - blurw(A, 7), joints(A[..., 3]) == 0, seed, 336); g = noise(820, seed + 1, 2, .7); cl = noise(4, seed + 2, 5, .62); wipe = noise(90, seed + 3, 3, ax=.12) * np.clip(.4 + .7 * noise(4, seed + 4, 2), 0, 1)
    lt, dk = flecks(6500, (.6, 1.7), seed + 5, None, (.6, 1.)), flecks(4200, (.6, 1.6), seed + 6, None, (.6, 1.)); pin = flecks(420, (.7, 2.4), seed + 7, None, (.7, 1.)) * np.clip(noise(5, seed + 8, 3) + .6, 0, 1); f = .016 * g + .25 * np.clip(a[..., :3] @ LUM, -.3, .3) + .016 * cl + .010 * wipe + .085 * lt - .13 * dk - .45 * pin - .12 * blurw(pin, 2.)
    c = np.exp(f[..., None] + (.0035 * noise(6, seed + 9, 4))[..., None] * np.array([1., 0, -1.4])); h = .016 * g + .25 * np.clip(a[..., 3] * mm, -.2, .2) + .02 * lt - .55 * blurw(pin, .8) + .07 * noise(22, seed + 10, 3) + .010 * wipe
    return save(i, name, c, h, .62 + .25 * a[..., 4] + .02 * cl + .08 * pin, mm, 0, nk=.9, soft=.5, qc=90, qn=84, qh=60)
def cells(mm, cell, seed, warp=.25, ay=1.):
    """periodic Voronoi cells about `cell` mm across (ay times as many rows as columns), edges roughened by warp: index and offset to the centre in mm"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); T = N * mm; nx, ny = int(round(T / cell)), int(round(T / cell * ay)); g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2).astype(np.float64); P = ((g + .5 + r.uniform(-.5, .5, g.shape)) * T / np.array([nx, ny])) % T
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) * mm; w = min(N // 4, max(8, int(T / cell * 1.6))); xx = (xx + noise(w, seed + 1, 4, .6) * cell * warp) % T; yy = (yy + noise(w, seed + 2, 4, .6) * cell * warp) % T
    i = cKDTree(P * [1, ay], boxsize=[T, T * ay]).query(np.stack([xx.ravel(), yy.ravel() * ay], 1) % [T, T * ay], workers=2)[1].reshape(N, N); o = np.stack([xx, yy], -1) - P[i]; return i, ((o + T / 2) % T - T / 2).astype(np.float32), len(P)
def granite(i, name, T, seed, big, feld, share, plag, quartz, bio, cover, K, rough):
    """bush-hammered granite grown crystal by crystal, because no scan has the coarse salt-and-pepper grain of the campus stone: blocky feldspars of about `big` mm in a
    matrix of quartz and white feldspar, and black mica threaded along their edges in ragged clots. Sizes, share of black (cover) and contrast at 1, 2.5, 5, 10 and
    20 mm were fitted to a sharp photograph of Alma Mater's pedestal (Library of Congress, highsm 12463, 1.1 mm a pixel). Colours are linear and as seen on the wall:
    K = the layer's kMat multiplier. The fine bruising comes from a scan."""
    mm = T / N; r = np.random.default_rng(seed); at = lambda v, k: v.astype(np.float32)[k]
    i1, o, n = cells(mm, big, seed + 10, .10); a = at(r.uniform(0, np.pi, n), i1); ex, ey = at(r.uniform(.34, .62, n), i1) * big, at(r.uniform(.26, .48, n), i1) * big; ca, sa = np.cos(a), np.sin(a); q = ((np.abs(o[..., 0] * ca + o[..., 1] * sa) / ex) ** 3 + (np.abs(o[..., 1] * ca - o[..., 0] * sa) / ey) ** 3) ** (1 / 3) + .13 * noise(260, seed + 3, 3, .7)
    f = np.clip((1 - q) * big * .21 / mm + .5, 0, 1); C1 = at(np.array(feld)[r.choice(len(share), n, p=np.array(share) / sum(share))] * np.exp(r.normal(0, .07, n))[:, None], i1)
    i2, o, n = cells(mm, big * .42, seed + 20, .22); C2 = at(np.where((r.random(n) < .55)[:, None], np.array(quartz) * np.exp(r.normal(0, .11, n))[:, None], np.array(plag) * np.exp(r.normal(0, .08, n))[:, None]), i2); c = C2 * (1 - f[..., None]) + C1 * f[..., None]
    i3, o, n = cells(mm, 1.55, seed + 30, .35, 1.55); cnt = np.maximum(np.bincount(i3.ravel(), minlength=n), 1); av = lambda x: np.bincount(i3.ravel(), x.ravel(), minlength=n) / cnt
    s = av(noise(int(T / 7.5), seed + 31, 2, .8, ax=.62) + .22 * noise(int(T / 70), seed + 32, 3) + .9 * np.exp(-((q - 1) / .22) ** 2) - .5 * f) + r.normal(0, .30, n); t0, t1 = np.quantile(s[cnt > 1], (1 - cover * 1.5, 1 - cover * .35)); m = blurw(at(np.clip((s - t0) / (t1 - t0), 0, 1) ** .8, i3), .62)[..., None]
    c = np.exp(np.log(c) * (1 - m) + np.log(np.array(bio) * at(np.exp(r.normal(0, .35, n)), i3)[..., None]) * m); m = m[..., 0]
    g = weave(scanf("acg_granite_005_a", 1200, 100), None, seed + 1, 380)[..., :3] @ LUM; pits = noise(int(T / 4.2), seed + 4, 3, .8); fine = noise(int(T / 1.9), seed + 5, 2, .8)
    c = c * np.exp(.075 * fine + .05 * pits + .16 * np.clip(g, -.6, .5) + .03 * noise(6, seed + 6, 5, .6))[..., None] / np.array(K); h = .085 * fine + .13 * pits + .06 * noise(int(T / 26), seed + 7, 3) - .22 * m
    return save(i, name, c, h, rough - .22 * m + .02 * pits - .05 * (1 - f), mm, 0, nk=1., soft=.6, qc=88, qn=80, qh=60)
def concrete(i, name, T, seed):
    mm = T / N; a = weave(scanf("acg_concrete_040", 1700, 50), None, seed, 420); b = weave(scanf("acg_concrete_031", 2048, 110), None, seed + 1, 900, 1.5); p = weave(scanf("th_plaster_grey_004", 1800, 60), None, seed + 2, 420); g = a[..., :3]; g = np.clip(mono(g, .5), -.45, .22)
    c = np.exp(.75 * g + mono(b[..., :3], .5) * .7 + mono(p[..., :3], .4) * .45); return save(i, name, c, (a[..., 3] * .8 + p[..., 3] * .5 + b[..., 3] * .3) * mm, .80 + .5 * a[..., 4] + .2 * b[..., 4], mm, 0, nk=1., soft=.5, qc=88, qn=82, qh=60)
def blocks(i, name, src, T, depth, sat, con, even, gain=1., z=4096):
    """a scanned wall as it is, evened"""
    c, H, r = lin(rd(src, "basecolor", N)), integrate(rd(src, "normal", N), N / 5), rd(src, "roughness", N); h = rd(src, "displacement", N); lc = np.log(np.maximum(c, 1e-3)); lc = lc - blurw(lc @ LUM, even)[..., None]; lc = lc - lc.mean((0, 1)); mm = T / N; H = H * mm * gain
    H = H - blurw(H, N / 14); hi = np.percentile(H, 97); return save(i, name, np.exp(mono(lc, sat) * con), np.clip(H - hi, -depth, 0), .85 + .6 * (r - r.mean()), mm, depth, nk=.9, soft=.5, qc=88, qn=84)
def faces(n, S=512, least=13, gap=1):
    """the largest upright rectangles that fit inside the single stones of a scanned wall: x, y, w, h in S pixels"""
    m = cv2.resize(segment(n)[0], (S, S), interpolation=cv2.INTER_AREA); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.erode(m, np.ones((2 * gap + 1,) * 2, np.uint8)); out = []
    while len(out) < 90:
        up = np.zeros(S, int); best = (0,)
        for y in range(S):
            up = np.where(m[y] > 0, up + 1, 0); st = []
            for x in range(S + 1):
                v = up[x] if x < S else 0; x0 = x
                while st and st[-1][1] >= v:
                    x0, q = st.pop(); w, h = x - x0, min(q, int((x - x0) / 1.1))
                    if w <= 7 * h and w * h > best[0]: best = (w * h, x0, y - h + 1, w, h)
                st.append((x0, v))
        if best[0] == 0 or best[4] < least: break
        _, x, y, w, h = best; m[y:y + h, x:x + w] = 0; out.append((x, y, w, h))
    return out
def rubble(i, name, src, T, bands, seed, depth, joint=13., unit=62.5, mortar=.45, even=.6, spread=.27, gneiss=.2):
    """park and church walls of Manhattan schist: squared, split-faced stones of every size laid in broken courses with thin raked joints, as measured on the
    retaining wall of Riverside Park (HAER NY-334): stones 12 to 38 cm high and 25 to 110 cm long, one in five a speckled gneiss. The sheet is `bands` strips that each close on a
    level bed and at the sides, so the shader can lay them in any order and shift (rubblePick in facade.glsl) and the wall never repeats. Stone faces come out of scans; src maps each
    to the faces that are free of mortar (none listed: all)."""
    rg = np.random.default_rng(seed); mm = T / N; R = int(round(T / bands / unit)); U = int(round(T / unit)); lib = []; Z = {}
    for n in src:
        c = lin(rd(n, "basecolor", 4096)); H = integrate(rd(n, "normal", 4096), 700); r = rd(n, "roughness", 4096); f = [t for q, t in enumerate(faces(n)) if not src[n] or q in src[n]]; k = 8; print(n, len(f), "faces"); M = np.mean([np.log(c[y * k:(y + h) * k, x * k:(x + w) * k].reshape(-1, 3).mean(0)) for x, y, w, h in f], 0); Z[n] = (c, H, r)
        lib += [(n, x * k, y * k, w * k, h * k, np.log(c[y * k:(y + h) * k, x * k:(x + w) * k].reshape(-1, 3).mean(0)) - M) for x, y, w, h in f]
    col = np.zeros((N, N, 3), np.float32); hh = np.full((N, N), -99., np.float32); rr = np.full((N, N), .92, np.float32); al = np.zeros((N, N), np.float32); wob = [noise(int(T / 90), seed + k, 5, .6) for k in (1, 2, 3, 4)]; cnt = 0; used = np.zeros(len(lib)); grit = [noise(int(T / 5), seed + 5, 2, .8), noise(int(T / 11), seed + 6, 3, .7, ax=1.6)]
    for b in range(bands):
        G = np.zeros((R, U), bool); V = np.zeros((R, U), bool)             # taken cells; upright joints at their left
        for row in range(R):
            for x0 in range(U):
                if G[row, x0]: continue
                w = 0
                while w < 18 and x0 + w < U and not G[row, x0 + w]: w += 1
                left = R - row; h = int(rg.choice([2, 3, 4, 5, 6], p=[.32, .33, .21, .09, .05])); h = min(h, left); h = left if left - h == 1 else h
                l = int(np.clip(round(h * rg.uniform(1.5, 4.8)), 4, 18)); l = min(l, w); l = w if w - l < 3 else l
                h = min(h, max(2, l)); h -= 1 if left - h == 1 and h > 2 else 0
                if row and l < w: l += next((q for q in (0, 1, -1, 2) if 3 <= l + q <= w and w - l - q != 1 and not V[row - 1, (x0 + l + q) % U]), 0)       # break the joint below
                while any(G[row + a, (x0 + e) % U] for a in range(h) for e in range(l)): h -= 1
                for a in range(h): G[row + a, [(x0 + e) % U for e in range(l)]] = True; V[row + a, [x0, (x0 + l) % U]] = True
                W, Hh = l * unit, h * unit; X, Y = x0 * unit, (b * R + row) * unit; cnt += 1
                asp = np.array([t[3] / t[4] for t in lib]); size = np.array([t[4] for t in lib]) * 1.; q = np.abs(np.log(asp / (W / Hh))) + .5 * np.maximum(0, np.log(Hh / mm / size)) + 1.1 * used + rg.uniform(0, .5, len(lib)); j = int(np.argmin(q)); used *= .97; used[j] += 1; n, fx, fy, fw, fh, tone = lib[j]; c, H, ro = Z[n]
                m = 14; u0, v0 = int(X / mm) - m, int(Y / mm) - m; sw, sh = int(W / mm) + 2 * m, int(Hh / mm) + 2 * m; sc = min(1.6, fw / (W / mm), fh / (Hh / mm)); ox, oy = fx + (fw - W / mm * sc) * rg.random(), fy + (fh - Hh / mm * sc) * rg.random(); mir = rg.random() < .5
                A = np.array([[sc * (-1 if mir else 1), 0, ox + (W / mm * sc if mir else 0) - (-1 if mir else 1) * m * sc], [0, sc, oy - m * sc]]); g = lambda a: cv2.warpAffine(a, A, (sw, sh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
                cc, hc, rc = g(c), g(H) * mm / sc * 1.0, g(ro); yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32); xm, ym = (xx - m) * mm, (yy - m) * mm; I = np.ix_((v0 + np.arange(sh)) % N, (u0 + np.arange(sw)) % N)
                e = np.minimum(np.minimum(xm + wob[0][I] * 2.2, W - xm + wob[1][I] * 2.2), np.minimum(ym + wob[2][I] * 1.8, Hh - ym + wob[3][I] * 1.8)) - joint / 2; f = np.clip(e / mm / 1.3 + .5, 0, 1); inn = np.clip(e / 30, 0, 1); hc = hc - np.median(hc); hc = np.clip(hc, -7, 7)
                hc = hc + 5 * (1 - (1 - inn) ** 2.5) - 11 * np.exp(-np.maximum(e, 0) / 3.) + (xm / W - .5) * rg.normal(0, 4) + (ym / Hh - .5) * rg.normal(0, 4) + rg.normal(0, 2.); mu = cc[m:-m, m:-m].reshape(-1, 3).mean(0); d = rg.normal(0, spread); t = tone * even; t = t - (t @ LUM) * .35 + d
                q = (cc / mu) ** .55; q = q * np.exp(.13 * grit[0][I] - .75 * np.clip(grit[1][I] * 2 - 2.6, 0, 1))[..., None] if rg.random() < gneiss else q; q = q * np.exp(-.10 * np.exp(-np.maximum(e, 0) / 9.))[..., None]; top = f > .5; ff = f[..., None]; col[I] = col[I] * (1 - ff) + q * np.exp(t) * ff; hh[I] = np.where(top, hc, hh[I]); rr[I] = rr[I] * (1 - f) + np.clip(.80 + (rc - rc.mean()) * .6, .5, 1) * f; al[I] = np.maximum(al[I], f)
    print(name, cnt, "stones in", bands, "bands"); hi = np.percentile(hh[al > .5], 98); g = ratio("acg_concrete_040", N, 30); d = cv2.distanceTransform(np.pad((al < .5).astype(np.uint8), 40, mode="wrap"), cv2.DIST_L2, 5)[40:-40, 40:-40] * mm
    hm = hi - depth * .80 - 2.5 * np.clip(d / 5, 0, 1) + .8 * wob[0] + 2.2 * noise(300, seed + 9, 2) * .3; h = np.where(al > .5, np.maximum(hh, hm - 1), hm); mc = mortar * np.array([1.0, .97, .90]) * np.clip(1 + (g - 1) * .8, .4, 1.6) * np.exp(.22 * noise(9, seed + 10, 4))[..., None]; f = al[..., None]; c = col * f + mc * (1 - f)
    mica = blurw((np.random.default_rng(seed + 11).random((N, N)) < .012).astype(np.float32), .55); mica = mica / mica.max() * al; c = c * (1 + .9 * mica)[..., None]; ao = np.clip(1 - .30 * np.clip((blurw(h, 9 / mm) - h) / 9, 0, 1), .55, 1); r = rr - .35 * mica
    return save(i, name, c * ao[..., None], np.clip(h - hi, -depth, 0), r, mm, depth, nk=.8, soft=.7, qc=88, qn=84)
KPINK = (.81, .99, 1.42)
CHAR = (.60, .88, .78)                                                 # over-burnt: charcoal, close to grey, a little olive in the film
BURNT = [(.42, .38, (1.14, .90, .96), 0.), (.34, .28, (1.0, .96, 1.10), -.06), (.21, .21, (.92, .91, .92), 0.), (.01, .17, CHAR, -.16)]      # crimson, purple, maroon, charcoal: the hard-burnt brick of the halls
HARD = ["th_red_brick_003", "acg_bricks_059", "acg_bricks_051", "th_red_brick_003"]; HUE = (.20, -.15, -.50)
# Sizes: courses and pairs were counted on glass plates of 1900 to 1906 (Fayerweather: 64.1 mm a course, 296 mm a pair) and on the walk-through (Avery 61 and 293 mm); joints on 4K footage of 2021: Fayerweather a tenth of a course, five times as light as the brick; the chapel, 4.64 courses a pair, a seventh and far lighter
J = [(lay, (0, "brick_hall", HARD, (6, 28, 1), (189.7, 56.4), 7, (.10, .08, .30), (.268, .133, .098), 4.9, 7, 7, .45, .06, BURNT, .30, .68, .13, 0., .9, HUE)),
     (lay, (28, "brick_chapel", HARD, (6, 28, 1), (194.5, 55.6), (10, 9.5), (.10, .08, .30), (.213, .128, .103), 5.6, 8, 57, .5, .10, [(.57, .42, (1.02, .97, .97), 0.), (.40, .29, (.95, 1.0, 1.07), 0.), (.03, .05, (1.18, 1.0, .93), 0.), (0., .24, (.50, .90, .80), -.08)], .25, .72, .15, 0., .9, HUE)),
     (lay, (1, "brick_red", ["acg_bricks_051", "th_red_brick_003", "acg_bricks_028", "acg_bricks_051"], (8, 24, 2), (193.7, 58.2), 9.5, (.12, .11, .50), (.57, .190, .124), 2.6, 6, 17, .6, .08, None, .12, .78)),
     (lay, (2, "brick_buff", ["acg_bricks_053", "acg_bricks_051", "th_factory_brick", "th_red_brick_003"], (11, 36, 3), (205, 56.6), (9.5, 9.5), (.10, .06, .40), (.31, .285, .24), 2.8, 6, 27, .55, .12, [(.46, .46, (1.05, 1.0, .96), 0.), (.34, .30, (.95, .97, .98), 0.), (.14, .14, (1.02, .93, .82), 0.), (.06, .10, (.74, .72, .72), -.06)], .10, .76, .13, 0., .9, (-.2, 0., .3))),
     (lay, (3, "brick_mixed", ["th_factory_brick", "acg_bricks_028", "th_brick_004", "acg_bricks_051", "th_red_brick_003"], (11, 36, 3), (205, 56.6), (9.5, 9.5), (.15, .12, .55), (.255, .168, .114), 3.2, 7, 37, .7, .25, [(.44, .40, (1.08, .97, .92), 0.), (.30, .26, (.92, .98, 1.02), 0.), (.16, .14, (1.16, 1.06, .98), .03), (.10, .20, (.52, .82, .95), -.10)], .18, .80)),
     (limestone, (4, "limestone", 1600, 11)), (terracotta, (25, "terracotta", 1600, 61)), 
     (granite, (5, "granite", 1100, 81, 10., [(.66, .655, .64), (.67, .62, .585), (.62, .58, .51)], (.45, .45, .10), (.66, .655, .64), (.545, .555, .565), (.055, .055, .052), .042, (.78, .90, 1.), .80)),      # Milford and Mohegan stone: near white, a little rose
     (granite, (6, "granite_pink", 1100, 91, 14., [(.560, .405, .375), (.600, .470, .435), (.580, .530, .490)], (.50, .32, .18), (.600, .540, .505), (.400, .368, .372), (.045, .042, .044), .070, KPINK, .74)),              # Stony Creek stone: rose feldspar up to 2 cm, smoky quartz, black mica
     (rubble, (21, "schist", {"th_castle_wall_slates": (2, 3, 6, 8, 14, 17, 18, 19, 20, 22, 26, 27), "th_rock_wall_008": (1, 3, 4, 5, 6, 8, 9, 12, 15, 16, 19, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 34, 36, 38, 39, 40, 41, 42, 45, 46, 47, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 72, 73, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 86, 87, 88)}, 3000, 4, 211, 28)), (blocks, (22, "ashlar", "th_sandstone_blocks_005", 2600, 14, .7, .9, 300)), (concrete, (23, "concrete", 2400, 101))]
def run(j): return j[0](*j[1])
if __name__ == "__main__":
    SCAN, OUT = sys.argv[1], sys.argv[2]
    if OUT == "segment":
        for n in sys.argv[4:]: b, m, H = bricks(n, f"{sys.argv[3]}/seg_{n}.jpg"); print(n, len(b), "bricks", sum(1 for q in b if q[2] / q[3] > 2.6), "stretchers; median height", np.median([q[3] for q in b]), "aspect", np.percentile([q[2] / q[3] for q in b], (10, 50, 90)).round(2))
        sys.exit()
    os.makedirs(OUT, exist_ok=True); sel = set(sys.argv[3:])
    for j in J:
        if not sel or j[1][1] in sel:
            try: print(run(j), "done", flush=True)
            except Exception: import traceback; traceback.print_exc()
