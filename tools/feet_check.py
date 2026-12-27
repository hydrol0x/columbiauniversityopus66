#!/usr/bin/env python3
"""The foot of every flight of steps against the paving before it: python3 tools/feet_check.py [ground.bin]
slit: no ground at all between the paving and the riser. bare: Low Plaza's brick where shaders/plaza.glsl has no brick to draw (its frames stand at fixed places; outside them all is joint: a black strip).
Both are measured every 25 cm along the foot, from the riser out to 40 cm; bare also over the whole plaza."""
import json, math, os, sys
import numpy as np, shapely
from shapely import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from paving import load
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "world")
P1, PR, PFX, PFY = 1.16, 3.73, 23.05, -71.      # as in shaders/plaza.glsl
def bare(x, y):
    """how far the point lies outside the brick that plazaBrick() draws, 0 on it"""
    x += .5; i = min(2, max(-2, math.floor(x / 9.16 + .5))); cy = 1 if y >= -71.3 else 0; qx, qy = x - i * 9.16, y + 76.35 - 10.1 * cy; e = min(3.88 - abs(qx), 4.35 - abs(qy)); g = -1 if x < 0 else 1
    if abs(i) > 1: e = min(e, math.hypot(x - (1 if i > 0 else -1) * PFX, y - PFY) - PR)
    if e > -.02: return 0.
    vx, vy = x - g * PFX, y - PFY; R = math.hypot(vx, vy); a = abs(vy); X = abs(x); walk = vx * g > 0; o = max(4.89 - R, 2 - a if walk else -9.); f = min(R - PR, a - .72 if walk else 9., o, X - 23.5, 30.7 - X if X < 31.5 else X - 32.3); return max(0., -max(f, e))
def main():
    G = load(sys.argv[1] if len(sys.argv) > 1 else W + "/ground.bin"); T = []; N = []
    for n, t in G.items():
        t = np.asarray(t, float)
        if len(t): T.append(t); N += [n] * len(t)
    T = np.concatenate(T); keep = (T[..., 0].max(1) > -480) & (T[..., 0].min(1) < 480) & (T[..., 1].max(1) > -620) & (T[..., 1].min(1) < 720); T = T[keep]; N = np.array(N)[keep]; P = shapely.polygons(T[..., :2]); tree = STRtree(P); bad = 0; F = json.load(open(W + "/features.json"))["stairs"]
    def at(x, y, z):      # what lies there at the height of the foot
        o = []
        for k in tree.query(shapely.Point(x, y).buffer(.002), "intersects"):
            t = T[k]; M = np.array([t[1][:2] - t[0][:2], t[2][:2] - t[0][:2]]).T
            if abs(np.linalg.det(M)) < 1e-9: continue
            u, v = np.linalg.solve(M, np.array([x, y]) - t[0][:2]); h = t[0][2] + u * (t[1] - t[0])[2] + v * (t[2] - t[0])[2]
            if abs(h - z) < .30: o.append(N[k])
        return o
    for s in F:
        x0, y0, x1, y1 = s["r"]; d = s["d"]; a, b, n = {"N": ((x0, y0), (x1, y0), (0, -1)), "S": ((x1, y1), (x0, y1), (0, 1)), "E": ((x0, y1), (x0, y0), (-1, 0)), "W": ((x1, y0), (x1, y1), (1, 0))}[d]; L = math.dist(a, b); m = max(2, int(L / .25)); slit = []; bar = []; seen = set()
        for k in range(m):
            u = (k + .5) / m; p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); z = s["a"][0] + (s["a"][1] - s["a"][0]) * u; q = [at(p[0] + n[0] * o, p[1] + n[1] * o, z) for o in (.01, .05, .10, .15, .20, .30, .40)]
            if not any(q): continue      # another flight, a wall or a drop
            for v in q: seen.update(v)
            first = next(i for i, v in enumerate(q) if v)
            if first: slit.append((.05, .10, .15, .20, .30, .40)[first - 1])
            for v, o in zip(q, (.01, .05, .10, .15, .20, .30, .40)):
                if v == ["plazabrick"] and bare(p[0] + n[0] * o, p[1] + n[1] * o) > 0: bar.append(o); break
        if slit or bar: bad += 1; print("%-5s x %.1f to %.1f, y %.1f to %.1f: %d of %d places with a slit (up to %.2f m), %d with bare joint; before it %s" % (d, x0, x1, y0, y1, len(slit), m, max(slit, default=0), len(bar), "/".join(sorted(seen))))
    k = np.nonzero(N == "plazabrick")[0]; U = shapely.union_all(P[k], grid_size=.001); x0, y0, x1, y1 = U.bounds; X, Y = np.meshgrid(np.arange(x0 + .02, x1, .04), np.arange(y0 + .02, y1, .04)); shapely.prepare(U); on = shapely.contains_xy(U, X.ravel(), Y.ravel()); q = np.array([(x, y) for x, y in zip(X.ravel()[on], Y.ravel()[on]) if bare(x, y) > .012]).reshape(-1, 2)
    print("%d flights, %d with a fault; %.2f m2 of the plaza's brick without a brick to draw%s" % (len(F), bad, len(q) * .0016, "" if not len(q) else ", x %.1f to %.1f, y %.1f to %.1f" % (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()))); return bad or len(q) * .0016 > .05
if __name__ == "__main__": sys.exit(1 if main() else 0)
