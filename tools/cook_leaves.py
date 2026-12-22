"""Draws the leaf cards used by src/trees.cpp: single sprays for near trees (leaf0_plane, leaf1_elm, leaf2_locust, leaf5_magnolia), a handful of shrivelled winter leaves (leaf4_autumn) and a whole leafy bough for trees seen from further away (leaf10_bough).

Every leaf lies inside its card, so that crowns end in leaves and never in the straight edge of a picture. Colours are near neutral greens; the species tint is multiplied in the shader. Alpha is coverage."""
import math, os, sys
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); S, Q = 1024, 3          # size, supersampling
def ovate(n=26, wide=.36, at=.42, tip=1.6, teeth=.035, count=15):      # outline of a simple leaf, foot at 0,0, tip at 1,0: greatest half width, where, how drawn out the tip is
    t = np.linspace(0, 1, n); w = np.where(t < at, np.sqrt(np.clip(1 - ((at - t) / at) ** 2, 0, 1)), np.clip(1 - ((t - at) / (1 - at)) ** tip, 0, 1)) * wide; z = w * (1 + teeth * 4 * ((t * count) % 1 - .5)); return np.r_[np.c_[t, z], np.c_[t[::-1], -z[::-1]]]
def palmate():                                                          # plane leaf: five pointed lobes with a few coarse teeth
    p = []; lobes = [(-118, .52), (-58, .80), (0, 1.), (58, .80), (118, .52)]
    for k, (a, r) in enumerate(lobes):
        for da, q in ((-24, .56), (-17, .70), (-13, .66), (-7, .86), (0, 1.), (7, .86), (13, .66), (17, .70), (24, .56)): b = math.radians(a + da); p.append((r * q * math.cos(b), r * q * math.sin(b)))
    p = np.array(p + [(-.30, .10), (-.12, .02), (-.12, -.02), (-.30, -.10)]); p = p[np.argsort(np.arctan2(p[:, 1], p[:, 0] + .05))]; return (p + [.30, 0]) / 1.30
class Card:
    def __init__(c, seed, sat=150): c.sat = sat; c.a = np.zeros((S * Q, S * Q), np.uint8); c.rgb = np.zeros((S * Q, S * Q, 3), np.uint8); c.r = np.random.default_rng(seed); c.leaves = []
    def wood(c, x, y, x2, y2, w, tone=1.): p, q = (int(x * Q), int(y * Q)), (int(x2 * Q), int(y2 * Q)); w = max(1, round(w * Q)); cv2.line(c.a, p, q, 255, w, cv2.LINE_AA); cv2.line(c.rgb, p, q, tuple(int(v * tone) for v in (46, 58, 66)), w, cv2.LINE_AA)
    def leaf(c, x, y, ang, L, shape, hue, val, z, veins=7): c.leaves.append((z, x, y, ang, L, shape, hue, val, veins))
    def paint(c, x, y, ang, L, shape, hue, val, veins):
        r = c.r; sq = r.uniform(.38, 1.) if r.random() < .75 else r.uniform(.2, .45); bow = r.normal(0, .16); ca, sa = math.cos(ang), math.sin(ang)        # sq: the leaf is seen at a slant
        def at(p): p = np.asarray(p, float); u, v = p[:, 0], p[:, 1] * sq + bow * p[:, 0] * (1 - p[:, 0]); return (np.c_[x + (u * ca - v * sa) * L, y + (u * sa + v * ca) * L] * Q).astype(np.int32)
        if not (at(shape).min() > 10 * Q and at(shape).max() < (S - 10) * Q): return
        sh = at(shape) + np.array([3 * Q, 5 * Q]); x0, y0 = np.maximum(sh.min(0) - 3, 0); x1, y1 = np.minimum(sh.max(0) + 3, S * Q); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [sh - [x0, y0]], 255); reg = c.rgb[y0:y1, x0:x1]; reg[:] = np.where(m[..., None] > 0, (reg * .66).astype(np.uint8), reg)          # shadow on the leaves below
        base = np.array(cv2.cvtColor(np.uint8([[[hue, c.sat + r.integers(-18, 18), val]]]), cv2.COLOR_HSV2BGR)[0, 0], float); lit = r.uniform(.05, .16) * r.choice([-1, 1]); P = np.asarray(shape); up, lo = P[P[:, 1] >= -1e-6], P[P[:, 1] <= 1e-6]
        cv2.fillPoly(c.rgb, [at(P)], tuple(base * (1 - lit)), cv2.LINE_AA); half = np.r_[up[np.argsort(up[:, 0])], [[1, 0], [0, 0]]] if veins < 90 else None; cv2.fillPoly(c.a, [at(P)], 255, cv2.LINE_AA)
        if veins and L > 26:
            if veins < 90: cv2.fillPoly(c.rgb, [at(half)], tuple(base * (1 + lit)), cv2.LINE_AA)
            lt = tuple(np.minimum(base * 1.32 + 8, 255)); dk = tuple(base * .86)
            if veins == 90:
                for a, q in ((-58, .8), (0, 1), (58, .8), (-112, .5), (112, .5)): b = math.radians(a); cv2.polylines(c.rgb, [at([(.23, 0), (.23 + .72 * q * math.cos(b) * .77, .72 * q * math.sin(b) * .77)])], False, lt, max(1, int(L * Q / 95)), cv2.LINE_AA)
            else:
                for k in range(1, veins + 1): t = k / (veins + 1.); w = np.interp(t + .13, np.sort(up[:, 0]), up[np.argsort(up[:, 0]), 1]) * .86; [cv2.polylines(c.rgb, [at([(t, 0), (t + .13, s * w)])], False, dk, max(1, int(L * Q / 170)), cv2.LINE_AA) for s in (1, -1)]
                cv2.polylines(c.rgb, [at([(0, 0), (.96, 0)])], False, lt, max(1, int(L * Q / 80)), cv2.LINE_AA)
    def done(c, name, gain=1.):
        for q in sorted(c.leaves, key=lambda q: q[0]): c.paint(*q[1:])
        a = cv2.resize(c.a, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; k = (c.a > 0).astype(np.float32); f = c.rgb.astype(np.float32) * k[..., None]; f = cv2.resize(f, (S, S), interpolation=cv2.INTER_AREA); k = cv2.resize(k, (S, S), interpolation=cv2.INTER_AREA); full = f / np.maximum(k, 1e-3)[..., None]
        z = 16; f8, k8 = cv2.resize(f, (S // z, S // z), interpolation=cv2.INTER_AREA), cv2.resize(k, (S // z, S // z), interpolation=cv2.INTER_AREA); far = np.zeros_like(f8)          # carry the colour out past the edge, so that coarser mip levels show no dark rim
        for q in (12, 4, 1.2): b, w = cv2.GaussianBlur(f8, (0, 0), q), cv2.GaussianBlur(k8, (0, 0), q); far = np.where((w > .02)[..., None], b / np.maximum(w, 1e-3)[..., None], far)
        full = np.where((k > .02)[..., None], full, cv2.resize(far, (S, S), interpolation=cv2.INTER_LINEAR))
        out = np.concatenate([np.clip(full * gain, 0, 255), a[..., None] * 255], -1).astype(np.uint8); cv2.imwrite(f"{OUT}/{name}.png", out); print(name, "leaves", len(c.leaves), "coverage %.3f" % a.mean())
def spray(name, seed, L, shape, step, order, hue=(37, 5), val=(118, 26), petiole=.22, angle=.95, veins=7, wood=5., reach=.90, side=(.62, .17), pinnate=0, droop=.0, hang=0, sat=122, gain=.65, deep=0):
    """a shoot with side shoots to the given order; leaves of length L (pixels) stand by turns every `step` pixels; deep: the shoots lie over each other in tufts, the lower ones in shade"""
    c = Card(seed, sat); r = c.r
    def shoot(x, y, ang, R, k, up=.5):
        n = max(3, int(R / 10)); sd = r.choice([-1, 1]); nl = step * r.uniform(.3, 1); ns = R * r.uniform(.10, .2); w = wood * (.55 ** k); bend = r.normal(0, .006)
        for i in range(n):
            t = i / n; ang += bend + r.normal(0, .035) + droop * math.cos(ang) * .02; x2, y2 = x + math.cos(ang) * 10, y + math.sin(ang) * 10
            if not (14 < x2 < S - 14 and 14 < y2 < S): break
            c.wood(x, y, x2, y2, w * (1 - .6 * t) + .7); x, y = x2, y2; d = i * 10
            if k < order and d >= ns: ns += R * side[1] * r.uniform(.7, 1.4); shoot(x, y, ang + sd * r.uniform(.55, .95), (R - d) * side[0] * r.uniform(.7, 1.15) + step, k + 1, np.clip(up + r.normal(0, .30), 0, 1) if deep and k < 2 else up); sd = -sd
            if d >= nl or i == n - 1:
                nl += step * r.uniform(.75, 1.3); sd = -sd; a = ang + sd * angle * r.uniform(.6, 1.35) if i < n - 1 else ang + r.normal(0, .3); l = L * r.uniform(.62, 1.12) * (1 - .25 * t); px, py = x + math.cos(a) * l * petiole, y + math.sin(a) * l * petiole; c.wood(x, y, px, py, max(.9, l * .012)); a += r.normal(0, .3) + hang * math.cos(a)
                h, v = int(np.clip(r.normal(*hue), 8, 60)), int(np.clip(r.normal(*val), 50, 215)); z = r.random()
                if deep: z = up + .3 * z; v = int(np.clip(v * (1 + deep * (z - .72)), 34, 215))
                if pinnate:          # a compound leaf: leaflets in pairs along a midrib
                    m = pinnate; ex, ey, b = px, py, a; q = L * 3.1 * r.uniform(.7, 1.1) / m
                    for j in range(m): b += r.normal(0, .05); nx, ny = ex + math.cos(b) * q, ey + math.sin(b) * q; c.wood(ex, ey, nx, ny, 1.4); ex, ey = nx, ny; [c.leaf(ex, ey, b + s * r.uniform(1.0, 1.35), L * .52 * r.uniform(.8, 1.1) * (1 - .3 * j / m), shape, h, int(v * r.uniform(.88, 1.12)), z, 0) for s in (1, -1)]
                else: c.leaf(px, py, a, l, shape, h, v, z, veins)
    shoot(S / 2, S - 2, -math.pi / 2 + r.normal(0, .08), S * reach, 0); c.done(name, gain)
spray("leaf0_plane", 8, 225, palmate(), 62, 2, hue=(38, 3), val=(122, 13), petiole=.34, veins=90, side=(.66, .19), wood=6, reach=.86)
spray("leaf1_elm", 15, 124, ovate(), 42, 2, hue=(39, 3), val=(116, 14), petiole=.08, side=(.72, .125), reach=.88)
spray("leaf2_locust", 7, 60, ovate(wide=.24, at=.5, tip=2.2, teeth=0), 58, 2, hue=(35, 3), val=(136, 13), petiole=.3, veins=0, pinnate=11, side=(.66, .17), reach=.86, gain=.78)
spray("leaf4_autumn", 21, 270, ovate(wide=.27, at=.45, teeth=.05), 120, 1, hue=(9, 3), val=(160, 22), petiole=.12, side=(.75, .26), wood=7, hang=.5, sat=112, gain=.70)
spray("leaf5_magnolia", 5, 240, ovate(wide=.27, at=.55, tip=2.2, teeth=0), 72, 1, hue=(42, 3), val=(92, 11), petiole=.08, side=(.74, .17), wood=7, gain=.62)
spray("leaf10_bough", 32, 52, ovate(wide=.38), 25, 3, hue=(40, 3), val=(100, 16), petiole=.08, veins=0, wood=7, side=(.72, .09), reach=.90, gain=.62, deep=.95)
