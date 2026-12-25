"""Leaves, petals and small flower heads of the beds (src/flora.cpp): sixteen to a picture, drawn from outlines and veins written down here; nothing is copied from photographs.

    python3 tools/cook_garden_leaves.py        # leaf41_flora: tone against the plant's own colour (.832 is 1), alpha the outline; leaf42_flora_n: normal x y, roughness, and in alpha how much light passes

Upper half of the sheet: leaves. Lower half: whatever flowers (gbuffer.vert tells the two apart by that). Everything grows from the middle of the lower edge of its tile and fills the tile; the mesh gives it its true width."""
import os, sys, math
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cook_near_leaves import OUT, N, SS, M, X, Y, noise, dist, line, cells, simple, lobes, OVAL, OBOVATE, POINTED, MLOBE, LINDEN
E = lambda: np.zeros((M, M), np.float32)
HEART = lambda u: np.sin(math.pi * np.clip(u * .90 + .10, 0, 1) ** .72) ** .66 * (1 - .5 * np.clip(u * 5 - 4, 0, 1))
LANCE = lambda u: np.sin(math.pi * np.clip(u, 0, 1) ** .80) ** .90
def band(pts, w):      # vein drawn as curve
    v = E(); line(v, pts, w, w * .35); return v
def hosta():
    m, _ = simple(HEART, .95, 0, 0, 0); m &= (Y > .05 * np.exp(-(X / .10) ** 2) + .10 * np.clip(np.abs(X) - .22, 0, 1) ** 1.4 - .004); v = E(); line(v, [(0, 0), (0, .5), (0, .98)], .020, .006)
    for k in range(1, 9):
        for S in (-1, 1): f = k / 9.; line(v, [(S * .93 * f * math.sin(math.pi * min(1, (t * .93 + .07)) ** .75) ** .8 * (1 - .15 * t), .015 + t * (.985 - .10 * f)) for t in np.linspace(0, 1, 15)], .007, .003, .75)
    return m, v
def linear(): m, v = simple(LANCE, .90, 0, 0, 7, .9, .6); return m, v
def frond():      # thread-leaved shoot: fine hanging branchlets that run almost along it
    v = E(); r = np.random.default_rng(7); line(v, [(0, 0), (.03, .5), (0, .97)], .022, .010, 1)
    for k in range(64):
        y = .01 + .74 * k / 64; S = -1 if k & 1 else 1; L = r.uniform(.20, .30) * (1.1 - .5 * k / 64); W = r.uniform(.30, .97) * (1 - .45 * k / 64); P = [(S * W * t ** .8, y + L * t + .02 * math.sin(6 * t + k)) for t in np.linspace(0, 1, 7)]; line(v, P, .020, .012, r.uniform(.75, 1))
        for q in (2, 4): line(v, [P[q], (P[q][0] + S * .14, P[q][1] + .07)], .015, .010, .9)
    return v > .4, v * .35
def rose():      # five leaflets on a stalk
    m = np.zeros((M, M), bool); v = E(); line(v, [(0, 0), (0, .55)], .016, .012); at = [(0, .50, 0, .50, .46), (.10, .40, 1.15, .74, .36), (-.10, .40, -1.15, .74, .36), (.05, .14, 1.3, .66, .32), (-.05, .14, -1.3, .66, .32)]
    for ox, oy, a, L, W in at:
        px, py = X - ox, (Y - oy) * 2; c, s = math.cos(a), math.sin(a); al = px * s + py * c; ac = px * c - py * s; q = L * (1.95 if a == 0 else 1); u = np.clip(al / q, 1e-3, .999); m |= (np.abs(ac) < W * .92 * OVAL(u) * (.93 + .09 * ((u * 13) % 1))) & (al > 0) & (al < q); P = lambda d, e: (ox + d * s + e * c, oy + (d * c - e * s) / 2); line(v, [P(-.02, 0), P(q * .5, 0), P(q * .95, 0)], .011, .003)
        for k in range(6):
            for S in (-1, 1): d0 = q * (.10 + .13 * k); line(v, [P(d0, 0), P(d0 + .10 * q, S * W * .80 * math.sin(math.pi * (.2 + .13 * k)))], .006, .002, .7)
    return m | (v > .75), v
def fanveins(n, spread, y1, w=.005, amp=.5, fork=True):
    v = E()
    for k in range(n):
        b = (k - (n - 1) / 2) / ((n - 1) / 2) * spread; P = [(math.sin(b * (.55 + .45 * t)) * t * .95, y1 * t * (.62 + .38 * math.cos(b))) for t in np.linspace(.03, .96, 6)]; line(v, P, w, w * .5, amp)
        if fork: line(v, [P[3], (P[5][0] + .07 * (1 if k & 1 else -1), P[5][1] - .01)], w * .7, w * .4, amp * .8)
    return v
def notched():      # impatiens, periwinkle: heart-shaped, narrow foot
    w = np.where(Y < .98, .94 * np.sin(math.pi * np.clip(Y, 0, 1) ** 1.15 * .80 + .05) ** 1.0, 0); top = .90 + .08 * np.sin(np.clip(np.abs(X), 0, 1) * math.pi) - .16 * np.exp(-(X / .16) ** 2) - .52 * np.clip(np.abs(X) - .45, 0, 1) ** 1.6
    return (np.abs(X) < w) & (Y < top), fanveins(9, .95, .92, .0045, .42)
def ray():
    m = (np.abs(X) < .90 * np.sin(math.pi * np.clip(Y * .86 + .10, 0, 1) ** .8) ** .45) & (Y < .965 - .06 * np.abs(np.sin(X * math.pi * 1.5))); v = E()
    for k in range(7): x = (k - 3) / 3.4; line(v, [(x * .35, 0), (x * .85, .4), (x * .8, .93)], .007, .004, .55)
    return m, v
def tulip():
    m = np.abs(X) < .95 * np.sin(math.pi * np.clip(Y * .93 + .06, 0, 1) ** .82) ** .62 * (1 - .35 * np.clip(Y * 6 - 5, 0, 1)); m &= (Y > 0) & (Y < .99); v = E()
    for k in range(-9, 10): f = k / 9.5; line(v, [(f * .30, 0), (f * .90, .40), (f * .82, .74), (f * .15, .985)], .0035, .002, .34)
    line(v, [(0, 0), (0, .97)], .010, .004, .5); return m, v
def ruffled():
    r = np.hypot(X, Y * .98); a = np.arctan2(X, Y + .02); lim = .93 + .035 * np.sin(a * 13) + .02 * np.sin(a * 29 + 1); w = .22 + 1.15 * np.clip(Y, 0, 1) ** .72 * .70; return (r < lim) & (np.abs(X) < w) & (Y > 0), fanveins(13, 1.0, .96, .0045, .45)
def quartet():      # four sepals round a bead: lacecap and mophead hydrangeas
    m = np.zeros((M, M), bool); v = E(); shade = E(); py = (Y - .5) * 2
    for k in range(4):
        a = k * math.pi / 2 + .06 * (k & 1); c, s = math.cos(a), math.sin(a); al = X * s + py * c; ac = X * c - py * s; q = .97; u = np.clip(al / q, 1e-3, .999); z = (np.abs(ac) < .50 * np.sin(math.pi * u ** .85) ** .55) & (al > 0) & (al < q); new = z & ~m; shade[z & m] = np.maximum(shade[z & m], .0); m |= z; edge = np.exp(-dist(~z) / .02) * (~z); shade = np.maximum(shade, .5 * edge * m)
        for f in (-.7, -.35, 0, .35, .7): line(v, [((al0 * s + f * .42 * math.sin(math.pi * al0) ** .8 * c), .5 + (al0 * c - f * .42 * math.sin(math.pi * al0) ** .8 * s) / 2) for al0 in np.linspace(.06, .92, 7)], .0045, .002, .42)
    b = np.hypot(X, py) < .085; return m, v, shade * (~b) + 0, b
def star5():
    m = np.zeros((M, M), bool); v = E(); py = (Y - .5) * 2
    for k in range(5):
        a = k * 2 * math.pi / 5; c, s = math.cos(a), math.sin(a); al = X * s + py * c; ac = X * c - py * s; u = np.clip(al / .97, 1e-3, .999); m |= (np.abs(ac) < .405 * np.sin(math.pi * u ** 1.45) ** .62 + .05) & (al > 0) & (al < .97 - .05 * np.exp(-(ac / .07) ** 2)); r = np.hypot(X, py); gap = np.abs(np.sin(2.5 * np.arctan2(X, py) + math.pi / 2)) * r / 2.5; sh = .34 * np.exp(-(gap / .055) ** 2) * (r > .08)      # each petal lies in the shade of its neighbour at the edge
        for f in (-.5, 0, .5): line(v, [(t * s + f * .5 * t * c, .5 + (t * c - f * .5 * t * s) / 2) for t in np.linspace(.12, .9, 5)], .0045, .002, .35)
    return m, v, np.maximum(np.exp(-(np.hypot(X, py) / .20) ** 2) * .55, sh), np.hypot(X, py) < .06
def fuzz():      # a flat head of hundreds of tiny flowers with their styles standing out
    r = np.random.default_rng(3); h = E(); t = E(); py = (Y - .5) * 2
    for k in range(760):
        q, a = math.sqrt(r.random()) * .90, r.random() * 6.283; q *= .92 + .06 * math.sin(a * 5 + 1) + .05 * math.sin(a * 9); x, y = q * math.sin(a), q * math.cos(a); cx, cy = int((x + 1) / 2 * M), int((1 - (y / 2 + .5)) * M); R = int(r.uniform(.011, .024) * M); z = np.zeros((M, M), np.uint8); cv2.circle(z, (cx, cy), R, 255, -1, cv2.LINE_AA); z = z / 255.; h = np.where(z > .3, r.uniform(.6, 1.), h); t = np.where(z > .3, r.uniform(-1, 1), t)
        for _ in range(3): b = r.random() * 6.283; l = r.uniform(.02, .05) * M; q2 = np.zeros((M, M), np.uint8); cv2.line(q2, (cx, cy), (int(cx + l * math.cos(b)), int(cy + l * math.sin(b))), 255, 3, cv2.LINE_AA); h = np.maximum(h, q2 / 255. * .95)
    return h > .3, E(), np.clip(.28 - .28 * h, 0, 1) - .16 * t, None
def spike():      # salvia, speedwell: whorls of small lipped flowers, open at the foot, buds at the tip
    r = np.random.default_rng(9); h = E(); t = E()
    line(h, [(0, 0), (0, .97)], .035, .012, .5)
    for k in range(13):
        y = .05 + .91 * (k / 13) ** .92; op = 1 - (k / 13) ** 1.4; n = 5
        for j in range(n):
            f = (j - (n - 1) / 2) / (n / 2)
            if op > .5 and r.random() < .22: continue
            x = f * (.36 + .52 * op) + r.uniform(-.05, .05); L = (.016 + .017 * op) * r.uniform(.8, 1.2); z = np.zeros((M, M), np.uint8); cv2.ellipse(z, (int((x + 1) / 2 * M), int((1 - y - .012 * r.random() - .02 * abs(f)) * M)), (int((.11 + .10 * op) * M * .5 * r.uniform(.8, 1.1)), int(L * M)), float(-35 * f + r.uniform(-20, 20)), 0, 360, 255, -1, cv2.LINE_AA); z = z / 255.; h = np.where(z > .3, r.uniform(.6, 1.), h); t = np.where(z > .3, r.uniform(-1, 1), t)
    return h > .3, E(), .22 - .22 * h - .20 * t, None
SHAPES = [("hosta", hosta), ("hydrangea", lambda: simple(LINDEN, .92, 26, .045, 8, .62, .55)), ("lance", lambda: simple(LANCE, .92, 20, .07, 9, .85, .6)), ("linear", linear), ("ovate", lambda: simple(OVAL, .94, 0, 0, 7, .60, .5)), ("oakleaf", lambda: lobes([(0, 1.42, .74, MLOBE), (.80, 1.10, .60, MLOBE), (-.80, 1.10, .60, MLOBE), (1.85, .74, .52, MLOBE), (-1.85, .74, .52, MLOBE)], .16)), ("frond", frond), ("rose", rose),
    ("notched", notched), ("ray", ray), ("tulip", tulip), ("ruffled", ruffled), ("quartet", quartet), ("star", star5), ("fuzz", fuzz), ("spike", spike)]
def cook(name, make, k):
    q = make(); m, v = q[0].astype(np.float32), q[1]; shade = q[2] if len(q) > 2 else E(); bead = q[3] if len(q) > 3 else None; petal = k > 7; inside = dist(m > .5); rim = np.exp(-inside / .012); spot = noise(7, k + 160, 4); fine = noise(70, k + 180, 2); vs = cv2.GaussianBlur(v, (0, 0), 1.6); near = cv2.GaussianBlur(v, (0, 0), 14)
    if petal:      # veins a shade deeper, the foot deeper too, a satin bloom of tiny cells
        c = 1 + .025 * spot + .018 * fine - .24 * vs - .9 * shade + .04 * rim; thin = 1.05 - .35 * vs - .5 * shade; h = -.45 * vs + .06 * cv2.GaussianBlur(spot, (0, 0), 8) - .8 * cv2.GaussianBlur(shade, (0, 0), 2); rough = .62 + .06 * spot; col = c[..., None] * np.ones(3)
        if k < 12: col *= (1 - .16 * np.exp(-(Y / .22) ** 2))[..., None]
        if bead is not None: b = cv2.GaussianBlur(bead.astype(np.float32), (0, 0), 3)[..., None]; col = col * (1 - b) + b * np.array((1.05, .95, .42)); thin = thin * (1 - .6 * b[..., 0]); h = h + .8 * b[..., 0]
    else:
        net = cells(1500 if name != "hosta" else 500, k + 140) if name not in ("frond",) else E(); c = 1 + .045 * spot + .03 * fine - .07 * net - .18 * np.clip(near * 2, 0, 1); col = c[..., None] * np.ones(3); col = col * (1 - vs[..., None]) + vs[..., None] * np.array((1.42, 1.32, 1.22)) if name != "frond" else col * (1 + .25 * vs[..., None])
        brown = np.clip(rim * 1.15 - 1.0 + .16 * spot, 0, 1) * .5; col = col * (1 - brown[..., None]) + brown[..., None] * np.array((1.45, .95, .8)); thin = np.clip(1.02 - .75 * vs - .16 * net * (1 - vs) + .035 * spot + .10 * rim, .05, 1.25) * (1 - .6 * brown); pucker = 1.8 if name == "hosta" else 1.; h = -.9 * vs + .40 * pucker * np.clip(near * 2, 0, 1) - .10 * pucker * net + .10 * cv2.GaussianBlur(spot, (0, 0), 6); rough = .46 + .05 * spot + .08 * vs + .2 * brown
    gx, gy = cv2.Sobel(h.astype(np.float32), cv2.CV_32F, 1, 0, ksize=5) / 16, cv2.Sobel(h.astype(np.float32), cv2.CV_32F, 0, 1, ksize=5) / 16; s = 2.2; nx, ny = -gx * s, gy * s; z = np.sqrt(1 + nx * nx + ny * ny)
    return np.clip(col / 1.5, 0, 1) ** (1 / 2.2), m, nx / z * .5 + .5, ny / z * .5 + .5, np.clip(rough, .2, .95), np.clip(thin / 1.25, .04, 1)
if __name__ == "__main__":
    C, T = np.zeros((4 * N, 4 * N, 4), np.uint8), np.zeros((4 * N, 4 * N, 4), np.uint8)
    for k, (name, make) in enumerate(SHAPES):
        c, m, nx, ny, r, t = cook(name, make, k); g = 3 * SS; m = m.copy(); m[:g // 3] = m[-1:] = 0; m[:, :g // 3] = m[:, -g // 3:] = 0; sm = lambda q: q.reshape(N, SS, N, SS, -1).mean((1, 3)); w = sm(m[..., None]); w1 = np.maximum(w, 1e-4)
        def full(q):      # colours run on beyond the outline, so that no dark rim shows where the picture is small
            p = sm(q * m[..., None]) / w1; P = [(p * w, w[..., 0])]
            while P[-1][1].shape[0] > 1: a, b = P[-1]; h = b.shape[0] // 2; P.append((a.reshape(h, 2, h, 2, -1).mean((1, 3)), b.reshape(h, 2, h, 2).mean((1, 3))))
            f = P[-1][0] / max(1e-4, float(P[-1][1].mean()))
            for a, b in P[-2::-1]: f = f.repeat(2, 0).repeat(2, 1); z = np.minimum(1, b * 4)[..., None]; f = f * (1 - z) + a / np.maximum(b, 1e-4)[..., None] * z
            return f
        a = full(c); b = full(np.dstack([nx, ny, r, t])); y, x = (k >> 2) * N, (k & 3) * N; C[y:y + N, x:x + N] = (np.clip(np.dstack([a[..., ::-1], w]), 0, 1) * 255 + .5).astype(np.uint8); T[y:y + N, x:x + N] = (np.clip(np.dstack([b[..., 2], b[..., 1], b[..., 0], b[..., 3]]), 0, 1) * 255 + .5).astype(np.uint8); print(name, round(float(w.mean()), 3), flush=True)
    cv2.imwrite(f"{OUT}/leaf41_flora.png", C); cv2.imwrite(f"{OUT}/leaf42_flora_n.png", T)
