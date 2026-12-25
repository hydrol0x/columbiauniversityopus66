"""Lettering of number plates: tall narrow signs of one stroke width, drawn here as strokes (no typeface), written as small distance fields into shaders/plate_font.glsl.
  python3 tools/cook_plates.py [PREVIEW.png]"""
import os, sys
import numpy as np
W, H = 10, 20                       # cells of a sign; a cell holds 4 bits
ASP = .44                           # width of a stroke's path over its height
def soft(p, n=3, closed=False):
    for _ in range(n):
        q = [] if closed else [p[0]]
        for i in range(len(p) if closed else len(p) - 1): a, b = np.array(p[i]), np.array(p[(i + 1) % len(p)]); q += [tuple(a * .75 + b * .25), tuple(a * .25 + b * .75)]
        p = q if closed else [p[0]] + q[2:-1] + [p[-1]] if n else q
    return p + p[:1] if closed else p
# corners stand twice or lie close together so that the curves stay tight
def ring(x0, x1, y0, y1, r=.26): ry = r * ASP; return soft([(x0, y0 + ry * 2), (x0, y0), (x0 + r * 2, y0), (x1 - r * 2, y0), (x1, y0), (x1, y0 + ry * 2), (x1, y1 - ry * 2), (x1, y1), (x1 - r * 2, y1), (x0 + r * 2, y1), (x0, y1), (x0, y1 - ry * 2)], 3, True)
c = lambda *p: soft(list(p)); l = lambda *p: list(p); M = .54
G = {'0': [ring(0, 1, 0, 1)], '1': [l((.18, .84), (.56, 1), (.56, 0))], '2': [c((0, .76), (0, 1), (.25, 1), (.75, 1), (1, 1), (1, .72), (1, .56), (.6, .36), (.02, .10), (0, 0)), l((0, 0), (1, 0))], '3': [c((0, .80), (0, 1), (.3, 1), (.7, 1), (1, 1), (1, .8), (1, .72), (1, .54), (.8, .54), (.4, .54)), c((.4, .54), (.8, .54), (1, .54), (1, .34), (1, .22), (1, 0), (.7, 0), (.3, 0), (0, 0), (0, .20))],
     '4': [l((.72, 0), (.72, 1), (0, .27), (1.02, .27))], '5': [l((.95, 1), (.08, 1), (.04, .56)), c((.04, .56), (.3, .64), (.7, .64), (1, .62), (1, .42), (1, .22), (1, 0), (.7, 0), (.3, 0), (0, 0), (0, .19))], '6': [c((1, .80), (1, 1), (.7, 1), (.3, 1), (0, 1), (0, .8), (0, .3)), ring(0, 1, 0, .58)], '7': [l((0, 1), (1, 1), (.34, 0))], '8': [ring(.03, .97, .54, 1, .22), ring(0, 1, 0, .54)], '9': [c((0, .20), (0, 0), (.3, 0), (.7, 0), (1, 0), (1, .2), (1, .7)), ring(0, 1, .42, 1)],
     'A': [l((0, 0), (.5, 1), (1, 0)), l((.17, .30), (.83, .30))], 'B': [l((0, 0), (0, 1)), c((0, 1), (.6, 1), (.94, 1), (.94, .85), (.94, .70), (.94, .54), (.6, .54), (0, .54)), c((0, .54), (.6, .54), (1, .54), (1, .38), (1, .18), (1, 0), (.6, 0), (0, 0))], 'C': [c((1, .76), (1, 1), (.7, 1), (.3, 1), (0, 1), (0, .8), (0, .2), (0, 0), (.3, 0), (.7, 0), (1, 0), (1, .24))], 'D': [l((0, 0), (0, 1)), c((0, 1), (.5, 1), (1, 1), (1, .74), (1, .26), (1, 0), (.5, 0), (0, 0))],
     'E': [l((1, 1), (0, 1), (0, 0), (1, 0)), l((0, M), (.8, M))], 'F': [l((1, 1), (0, 1), (0, 0)), l((0, M), (.8, M))], 'G': [c((1, .78), (1, 1), (.7, 1), (.3, 1), (0, 1), (0, .8), (0, .2), (0, 0), (.3, 0), (.7, 0), (1, 0), (1, .2), (1, .44)), l((1, .44), (.55, .44))], 'H': [l((0, 0), (0, 1)), l((1, 0), (1, 1)), l((0, M), (1, M))], 'I': [l((.5, 0), (.5, 1))], 'J': [c((.9, 1), (.9, .3), (.9, 0), (.6, 0), (.35, 0), (0, 0), (0, .24))], 'K': [l((0, 0), (0, 1)), l((1, 1), (.02, .42)), l((.34, .60), (1, 0))], 'L': [l((0, 1), (0, 0), (.95, 0))],
     'M': [l((0, 0), (0, 1), (.5, .36), (1, 1), (1, 0))], 'N': [l((0, 0), (0, 1), (1, 0), (1, 1))], 'O': [ring(0, 1, 0, 1)], 'P': [l((0, 0), (0, 1)), c((0, 1), (.6, 1), (1, 1), (1, .82), (1, .66), (1, .46), (.6, .46), (0, .46))], 'Q': [ring(0, 1, 0, 1), l((.62, .22), (1.05, -.03))], 'R': [l((0, 0), (0, 1)), c((0, 1), (.6, 1), (1, 1), (1, .82), (1, .68), (1, .48), (.6, .48), (0, .48)), l((.5, .48), (1, 0))], 'S': [c((1, .80), (1, 1), (.7, 1), (.3, 1), (0, 1), (0, .8), (0, .72), (0, .54), (.35, .53), (.65, .50), (1, .48), (1, .3), (1, .22), (1, 0), (.7, 0), (.3, 0), (0, 0), (0, .20))], 'T': [l((0, 1), (1, 1)), l((.5, 1), (.5, 0))],
     'U': [c((0, 1), (0, .24), (0, 0), (.3, 0), (.7, 0), (1, 0), (1, .24), (1, 1))], 'V': [l((0, 1), (.5, 0), (1, 1))], 'W': [l((0, 1), (.2, 0), (.5, .52), (.8, 0), (1, 1))], 'X': [l((0, 0), (1, 1)), l((0, 1), (1, 0))], 'Y': [l((0, 1), (.5, .46), (1, 1)), l((.5, .46), (.5, 0))], 'Z': [l((0, 1), (1, 1), (0, 0), (1, 0))]}
# outlines of the two states, as they stand between the groups
NY = [(.0, .60), (.10, .67), (.42, .66), (.50, .76), (.62, .90), (.92, .90), (.95, .62), (1.0, .42), (.95, .34), (1.2, .30), (1.15, .25), (.86, .28), (.82, .36), (.70, .44), (.0, .45)]; NJ = [(.40, .84), (.70, .72), (.62, .58), (.72, .46), (.66, .30), (.42, .16), (.30, .30), (.48, .44), (.34, .60)]
def field(g, half=.108):            # path 1 high; the cell reaches a margin beyond it
    ys, xs = (np.arange(H) + .5) / H, (np.arange(W) + .5) / W; X, Y = np.meshgrid((xs - .5) * (ASP + .36), .5 - (ys - .5) * -1.30 * -1); Y = .5 + (.5 - ys)[:, None] * 1.30 + 0 * X; d = np.full(X.shape, 9.)
    if isinstance(g, tuple):
        P = np.array(g[0]); P = np.stack([(P[:, 0] - .5) * ASP * 1.25, P[:, 1]], 1); ins = np.zeros(X.shape, bool)
        for a, b in zip(P, np.roll(P, -1, 0)):
            e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - e[0] * t, Y - a[1] - e[1] * t)); k = (a[1] > Y) != (b[1] > Y); ins ^= k & (X < a[0] + (Y - a[1]) / (b[1] - a[1] + 1e-12) * e[0])
        return np.where(ins, -d, d)
    for p in g:
        P = np.array(p); P = np.stack([(P[:, 0] - .5) * ASP, P[:, 1]], 1)
        for a, b in zip(P, P[1:]): e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - e[0] * t, Y - a[1] - e[1] * t))
    return d - half * .5
NAMES = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"; F = [field(G[k]) for k in NAMES] + [field((NY,)), field((NJ,))]; Qz = [np.clip(np.round(7.5 - f / .13 * 7.5), 0, 15).astype(int) for f in F]      # 15 deep inside .. 0 outside, .13 of the height each way
bits = np.concatenate([q.reshape(-1) for q in Qz]); bits = np.concatenate([bits, np.zeros(-len(bits) % 8, int)]).reshape(-1, 8); ints = [int(sum(int(v) << (4 * i) for i, v in enumerate(r))) for r in bits]; ints = [v - (1 << 32) if v >= 1 << 31 else v for v in ints]
T = ["NEW YORK", "EMPIRE STATE", "EXCELSIOR", "NEW JERSEY", "GARDEN STATE", "CONNECTICUT", "CONSTITUTION STATE", "UPTOWN MOTORS", "HUDSON VALLEY AUTO", "TLC", "COMMERCIAL"]; code = [(-1 if ch == " " else NAMES.index(ch)) for s in T for ch in s]; off = np.cumsum([0] + [len(s) for s in T]).tolist()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arr = lambda n, v: "const int %s[%d] = int[%d](%s);\n" % (n, len(v), len(v), ", ".join("-2147483647 - 1" if q == -2147483648 else str(q) for q in v))
open(ROOT + "/shaders/plate_font.glsl", "w").write("// written by tools/cook_plates.py: distance fields of 0-9, A-Z and the outlines of two states, %d x %d cells of 4 bits; TX: small print, TO: where each line of it begins\n" % (W, H) + arr("PG", ints) + arr("TX", code) + arr("TO", off))
if len(sys.argv) > 1:
    from PIL import Image
    k = 8; big = [np.array(Image.fromarray((q * 17).astype(np.uint8)).resize((W * k, H * k), Image.BILINEAR)) > 127 for q in Qz]; r = [np.concatenate(big[i:i + 13] + [np.zeros_like(big[0])] * (13 - len(big[i:i + 13])), 1) for i in range(0, len(big), 13)]; Image.fromarray((np.concatenate(r, 0) * 255).astype(np.uint8)).save(sys.argv[1])
