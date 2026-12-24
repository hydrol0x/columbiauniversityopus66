#!/usr/bin/env python3
"""Heights and crowns north of y = 640 from the 2017 NYC topobathymetric lidar -> assets/world/north_z.bin (4 m grid of the bare ground, centimetres) and RIVERCACHE/north_crowns.npy; for the strip between the park's bank and the river also
RIVERCACHE/north_river.npz: the ground without the raised parkway (with a clean step at the walls along 125th Street) and the parkway's own surface, both on 1 m grids.
  cook_north_z.py LAZDIR RIVERCACHE [WORLDDIR]      (LAZDIR: tiles 992235 and 995235, as cook_riverside.py fetches them). Run before cook_north.py."""
import sys, os, struct, json, numpy as np, laspy, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter, maximum_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import sp2loc, ll2loc, FT
LAZ, RIV = sys.argv[1:3]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "assets", "world")
P = []
for t in ("992235", "995235"):
    f = laspy.read(f"{LAZ}/{t}.laz"); x, y = sp2loc(np.asarray(f.x), np.asarray(f.y)); m = (x > -606) & (x < 206) & (y > 630) & (y < 990); P.append(np.c_[x[m], y[m], np.asarray(f.z)[m] * FT, np.asarray(f.classification)[m]])
P = np.concatenate(P)
def raster(p, x0, y0, st, w, h, q):      # quantile of the heights in every cell, nan where there are none
    i, j = np.rint((p[:, 0] - x0) / st).astype(int), np.rint((p[:, 1] - y0) / st).astype(int); m = (i >= 0) & (i < w) & (j >= 0) & (j < h); k, z = j[m] * w + i[m], p[m, 2]; o = np.lexsort((z, k)); k, z = k[o], z[o]
    u, s, c = np.unique(k, return_index=True, return_counts=True); Z = np.full(w * h, np.nan); Z[u] = z[s + ((c - 1) * q).astype(int)]; return Z.reshape(h, w)
def fill(Z): n = np.isnan(Z); J, I = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; A = griddata((I[~n], J[~n]), Z[~n], (I, J), "linear"); return np.where(np.isnan(A), griddata((I[~n], J[~n]), Z[~n], (I, J), "nearest"), A)
def roofs():      # low roofs that the survey took for ground: outlines of the one-storey buildings behind 125th Street
    d = open(f"{OUT}/buildings.bin", "rb").read(); n = struct.unpack_from("<i", d)[0]; p = 4; out = []
    for _ in range(n):
        z0, z1, cx, cy = struct.unpack_from("<4f", d, p + 12); p += 28
        for k in range(4): p += 1 + d[p]
        m = struct.unpack_from("<i", d, p)[0]; p += 4
        for _ in range(m):
            t, k = chr(d[p]), d[p + 1]; p += 2
            if t == "R" and k > 2 and z1 - z0 < 6 and 700 < cy < 975 and cx > -300: out.append(Polygon(np.frombuffer(d, "<i2", k * 3, p).reshape(-1, 3)[:, :2] / 100. + [cx, cy]).buffer(0))
            p += k * 6
    return unary_union(out).buffer(1.2)
R = roofs(); shapely.prepare(R); g2 = P[P[:, 3] == 2]; g2 = g2[~shapely.contains_xy(R, g2[:, 0], g2[:, 1])]
Z = gaussian_filter(fill(raster(g2, -600, 636, 2, 401, 175, .5)), .8)[::2, ::2]
with open(f"{OUT}/north_z.bin", "wb") as f: f.write(struct.pack("<fffii", -600, 636, 4, Z.shape[1], Z.shape[0]) + np.rint(Z * 100).astype("<i2").tobytes())
q = P[(P[:, 0] < -296) & (P[:, 0] > -508) & (P[:, 1] > 636) & np.isin(P[:, 3], (1, 2))]; G = fill(raster(q[q[:, 3] == 2], -508, 636, 1, 213, 350, .5)); T = raster(q, -508, 636, 1, 213, 350, .95); H = gaussian_filter(np.where(np.isnan(T), 0, np.clip(T - G, 0, 32)), 1.0)
j, i = np.nonzero((H == maximum_filter(H, 7)) & (H > 6)); np.save(os.path.join(RIV, "north_crowns.npy"), np.c_[i - 508., j + 636., H[j, i]]); print("grid", Z.shape, "crowns", len(i))

# west of x = -466: ground beside and below the parkway, and its carriageways
hw = unary_union([Polygon([ll2loc(*q[:2]) for q in p[0]]).buffer(0) for f in json.load(open(f"{RIV}/roadbed.geojson"))["features"] for p in ([f["geometry"]["coordinates"]] if f["geometry"]["type"] == "Polygon" else f["geometry"]["coordinates"]) if len(p[0]) > 2000]).intersection(shapely.box(-580, 690, -460, 990)); hw = hw.buffer(.7).buffer(-.7)
q = P[(P[:, 0] < -462) & (P[:, 1] > 692) & np.isin(P[:, 3], (2, 17))]; inn = shapely.contains_xy(hw.buffer(-.4), q[:, 0], q[:, 1]); far = ~shapely.contains_xy(hw.buffer(1.3), q[:, 0], q[:, 1]) & (q[:, 3] == 2)
deck = gaussian_filter(fill(raster(q[inn], -600, 692, 1, 139, 298, .5)), 1.2); a, b = (fill(raster(q[far & m], -600, 692, 1, 139, 298, .5)) for m in (q[:, 1] < 937.5, q[:, 1] > 941)); np.savez(os.path.join(RIV, "north_river.npz"), deck=deck.astype("f4"), south=gaussian_filter(a, .8).astype("f4"), north=gaussian_filter(b, .8).astype("f4")); print("river strip", deck[:, 60:100].min(), deck[:, 60:100].max())
# the raised head of the Drive inside its walls, and the slopes outside them (blurred together they would climb the walls)
from cook_north_lines import PLATEAU, DECK
q = P[(P[:, 0] > -474) & (P[:, 0] < -340) & (P[:, 1] > 770) & (P[:, 1] < 930) & (P[:, 3] == 2)]; m = shapely.contains_xy(PLATEAU.buffer(-.5), q[:, 0], q[:, 1]); o = ~shapely.contains_xy(PLATEAU.union(DECK).buffer(.9), q[:, 0], q[:, 1])
np.savez(os.path.join(RIV, "north_head.npz"), top=gaussian_filter(fill(raster(q[m], -474, 770, 1, 135, 161, .5)), .8).astype("f4"), bank=gaussian_filter(fill(raster(q[o], -474, 770, 1, 135, 161, .5)), .8).astype("f4"))
