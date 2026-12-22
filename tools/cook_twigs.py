"""Draws the two bare-twig cards used by src/trees.cpp: leaf8_twig (one shoot with its side twigs, on a card .85 m wide) and leaf9_branch (a whole small branch, for trees further off).

The alpha channel is coverage: the shader keeps that share of the pixels, so its mip levels turn into the soft haze of a winter crown. Shoots are long and thin, wander in smooth curves, taper to hair and leave their parent at an acute angle that opens as they go (4K film, seconds 216, 276, 288 and 434). The blue channel names the shoot a pixel belongs to (or lies nearest to): a distant card drops whole shoots, never pieces of them. trees.cpp must know the printed coverage (cov8, cov9)."""
import math, os
import cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/textures"); S, Q = 1024, 4          # size, supersampling
def cook(name, seed, L0, orders):
    """orders: per branching order (width at the base, at the tip in pixels, curl in radians per 100 px, first side shoot as a share, spacing, side angle, side length as a share of what is left)"""
    a = np.zeros((S * Q, S * Q), np.uint8); shade = np.full((S * Q, S * Q), 128, np.uint8); r = np.random.default_rng(seed); own = np.zeros((S, S), np.int32); ids = [0]
    def shoot(x, y, ang, L, k, open_=0.):
        w0, w1, curl, first, sp, sa, sl = orders[k]; ds = 5.; n = max(3, int(L / ds)); cur = r.normal(0, curl); nxt = L * first + r.uniform(.2, 1) * sp; side = r.choice([-1, 1]); tone = int(np.clip(r.normal(128, 24), 70, 195)); scale = min(1, .45 + L / 520); aim = ang + open_; ids.append(1); me = len(ids) - 1
        for i in range(n):
            t = i / n; cur = cur * .955 + r.normal(0, curl * .30); ang += cur * ds / 100 + open_ * math.exp(-i * ds / 38) * ds / 38; ang += .010 * math.sin(aim - ang) + .0030 * math.sin(-math.pi / 2 - ang); x2, y2 = x + math.cos(ang) * ds, y + math.sin(ang) * ds
            if not (10 < x2 < S - 10 and 10 < y2 < S): return
            w = (w0 * (1 - t) ** .8 + w1) * scale; p, q = (int(x * Q), int(y * Q)), (int(x2 * Q), int(y2 * Q)); cv2.line(a, p, q, 255, max(3, round(w * Q))); cv2.line(shade, p, q, tone, max(3, round(w * Q))); cv2.line(own, (int(x), int(y)), (int(x2), int(y2)), me, max(1, round(w))); x, y = x2, y2
            if i * ds >= nxt:
                nxt += sp * r.uniform(.45, 1.6)
                if k + 1 < len(orders): b = sa + r.normal(0, .16); shoot(x, y, ang + side * b * .55, (L - i * ds) * sl * r.uniform(.35, 1.2) + 18, k + 1, side * b * .45); ang -= side * r.uniform(.02, .13); side = -side if r.random() < .8 else side
                else: b = ang + side * .9; cv2.line(a, q, (int((x2 + math.cos(b) * 3.2) * Q), int((y2 + math.sin(b) * 3.2) * Q)), 255, round(2.2 * Q)); side = -side          # a bud
        cv2.circle(a, (int(x * Q), int(y * Q)), round(1.25 * Q), 255, -1)
    shoot(S / 2, S - 1, -math.pi / 2, L0, 0)
    c = cv2.resize(a, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; sh = cv2.resize(cv2.GaussianBlur(shade, (0, 0), 3), (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 128
    _, near = cv2.distanceTransformWithLabels((own == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); who = np.zeros(near.max() + 1, np.int64); who[near[own > 0]] = own[own > 0]; one = who[near] * .61803 % 1
    tone = .35 * (.75 + .25 * sh); cv2.imwrite(f"{OUT}/{name}.png", (np.clip(np.stack([one, tone * .909, tone, c], -1), 0, 1) * 255 + .5).astype(np.uint8)); print(name, "coverage %.4f" % c.mean())
cook("leaf8_twig", 9, 960, [(4.6, 1.5, 0.26, 0.05, 54, 0.8, 0.66), (2.4, 1.2, 0.42, 0.1, 46, 0.78, 0.52), (1.3, 1.0, 0.7, 0.2, 60, 0.75, 0.5)])
cook("leaf9_branch", 15, 960, [(8.5, 1.8, 0.26, 0.05, 40, 0.84, 0.76), (3.6, 1.3, 0.4, 0.08, 38, 0.8, 0.58), (1.7, 1.1, 0.6, 0.1, 38, 0.78, 0.52), (1.0, 0.9, 0.8, 0.2, 50, 0.75, 0.5)])
