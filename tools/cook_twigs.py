"""Draws the two bare-twig cards used by src/trees.cpp: leaf6_twig (a shoot about a metre long with its side twigs) and leaf7_branch (a whole small branch, for trees seen from far away).

The alpha channel is coverage: the shader keeps that share of the pixels, so its mip levels turn into the soft haze of a winter crown."""
import math, os
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); S, Q = 1024, 4          # size, supersampling
def cook(name, seed, orders):
    """orders: per branching order (width at the base, width at the tip, wobble, first side shoot, spacing, side angle, side length as a share of what is left)"""
    a = np.zeros((S * Q, S * Q), np.uint8); shade = np.full((S * Q, S * Q), 128, np.uint8); r = np.random.default_rng(seed)
    def shoot(x, y, ang, L, k):
        w0, w1, wob, first, sp, sa, sl = orders[k]; ds = 9.; n = max(2, int(L / ds)); bend = r.normal(0, .010 + .006 * k); nxt = L * first + r.uniform(0, sp); side = r.choice([-1, 1]); tone = int(np.clip(r.normal(128, 26), 60, 200))
        for i in range(n):
            t = i / n; ang += r.normal(0, wob) + bend; up = -math.pi / 2 - ang; ang += .012 * math.sin(up); x2, y2 = x + math.cos(ang) * ds, y + math.sin(ang) * ds
            if not (12 < x2 < S - 12 and 12 < y2 < S): return
            w = (w0 + (w1 - w0) * t) * min(1, .55 + L / 420); p, q = (int(x * Q), int(y * Q)), (int(x2 * Q), int(y2 * Q)); cv2.line(a, p, q, 255, max(1, round(w * Q))); cv2.line(shade, p, q, tone, max(1, round(w * Q))); x, y = x2, y2
            if k + 1 < len(orders) and i * ds >= nxt:
                nxt += sp * r.uniform(.6, 1.5); shoot(x, y, ang + side * (sa + r.normal(0, .13)), (L - i * ds) * sl * r.uniform(.55, 1.15) + 16, k + 1); side = -side if r.random() < .85 else side
                if k == 0 and r.random() < .25: ang -= side * .22          # the shoot bends away from a strong side twig
    shoot(S / 2, S - 1, -math.pi / 2, S * .93, 0)
    c = cv2.resize(a, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; sh = cv2.resize(cv2.GaussianBlur(shade, (0, 0), 3), (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 128
    rgb = np.array([.36, .30, .27], np.float32) * (.75 + .25 * sh)[..., None]; cv2.imwrite(f"{OUT}/{name}.png", (np.clip(np.concatenate([rgb[..., ::-1], c[..., None]], -1), 0, 1) * 255 + .5).astype(np.uint8)); print(name, "coverage %.3f" % c.mean())
cook("leaf6_twig", 5, [(6.2, 2.8, .045, .05, 30, .80, .60), (3.6, 2.2, .06, .08, 32, .78, .50), (2.4, 1.8, .07, .2, 34, .7, .5)])
cook("leaf7_branch", 9, [(11., 3.4, .050, .05, 30, .84, .68), (5.0, 2.2, .06, .06, 22, .80, .55), (2.6, 1.7, .07, .08, 17, .78, .5), (1.8, 1.4, .08, .2, 24, .7, .5)])
