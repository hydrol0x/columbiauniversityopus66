#!/usr/bin/env python3
"""Ground, water and trees beyond the detailed blocks, out to the horizon.

  cook_skyland.py RAWDIR OUTDIR
Run after cook_skyline.py, with the same RAWDIR (ras.npz comes from there; trees.json: NYC Parks tree points, NYC Open Data; the rest is named there). Writes skyland.pak: corners
and triangles of the land by kind (0 town, 1 woods, 2 lawn) with water left out, and trees as single crowns near by, clumps of crowns farther off.
"""
import sys, os, json, math, pickle, struct, gzip, zlib, time, collections
import numpy as np, shapely
from shapely import STRtree, prepared
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
from pyproj import Transformer
from scipy.ndimage import map_coordinates, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import sp2loc, ll2loc, FT, _T, _c, _s, OX, OY
import earcut
R0 = 19200.; T0 = time.time(); RAW, OUT = sys.argv[1:3]
def say(*a): print(f"{time.time() - T0:6.1f}", *a, flush=True)
NEAR = (-640., -950., 620., 980.); BOX = (-6200., -13200., 9000., 9300.); HOLE = box(-560, -940, 610, 972)
VIEW = [(0, 0, 230), (-100, 200, 150), (80, -140, 145), (0, -400, 145), (60, -160, 160), (-470, -100, 60), (285, -36, 60), (285, 200, 100), (-130, 80, 130), (-250, 500, 120), (100, 600, 120)]
def ll2(c):
    X, Y = _T.transform(c[:, 0], c[:, 1]); dx, dy = X - OX, Y - OY; return np.stack([(dx * _c + dy * _s) * FT, (-dx * _s + dy * _c) * FT], 1)
def geoms(rows): g = shapely.transform(shapely.from_wkb([r["geometry"] for r in rows]), ll2); return np.where(shapely.is_valid(g), g, shapely.buffer(g, 0))
def hgt(n): return np.frombuffer(gzip.open(f"{RAW}/{n}.hgt.gz").read(), ">i2").reshape(3601, 3601).astype(np.float32)
_ti = Transformer.from_crs(2263, 4326, always_xy=True); _tiles = {}
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); X = OX + (x * _c - y * _s) / FT; Y = OY + (x * _s + y * _c) / FT; lo, la = _ti.transform(X, Y); z = np.zeros(x.shape, np.float32)
    for a in (40, 41):
        for b in (74, 75):
            m = (np.floor(la) == a) & (np.floor(lo) == -b)
            if m.any():
                if (a, b) not in _tiles: _tiles[a, b] = hgt(f"N{a}W0{b}")
                z[m] = map_coordinates(_tiles[a, b], [(a + 1 - la[m]) * 3600, (lo[m] + b) * 3600], order=1, mode="nearest")
    z = np.where(x < -1500, z - 18 * np.clip((z - 14) / 46, 0, 1) * np.clip((-1500 - x) / 300, 0, 1), z)      # the radar saw the crowns and roofs of the Jersey heights: drone2 at 180 s, with the bridge for a gauge, has them some 18 m lower
    return np.maximum(z, 0)
W = pickle.load(open(f"{RAW}/w.pkl", "rb")); GW = geoms(W); pool = {"swimming_pool", "reflecting_pool", "wastewater", "fairway", "bay", "cape", "shoal", "drain", "ditch"}
wat = unary_union([g for w, g in zip(W, GW) if w["class"] not in pool and "Polygon" in g.geom_type and g.area > 1500]).simplify(4)
I = pickle.load(open(f"{RAW}/i.pkl", "rb")); pier = [i for i in I if i["class"] == "pier"]; pier = unary_union([g if "Polygon" in g.geom_type else g.buffer(5) for g in geoms(pier)]).simplify(1.5); wat = wat.difference(pier)
_b = pickle.load(open(f"{RAW}/b.pkl", "rb")); _g = geoms([b for b in _b if not b["is_underground"]]); shapely.prepare(wat); _g = _g[(shapely.area(_g) > 90) & shapely.intersects(wat, _g)]; wat = wat.difference(unary_union(shapely.buffer(_g, 9, join_style="mitre")).simplify(1.5)); del _b      # what is built over the water stands on a pier, whether or not that is mapped
wat = shapely.clip_by_rect(wat, -R0, -R0, R0, R0).buffer(0); WIN = shapely.transform(box(-74.06, 40.69, -73.87, 40.90).segmentize(.02), ll2)      # inside this the maps know what is water
wat = wat.union(box(-1900, -700, -537, 700).intersection(wat.buffer(60))); say("water", wat.area / 1e6, "km2")
U = pickle.load(open(f"{RAW}/u.pkl", "rb")); GU = geoms(U); L = pickle.load(open(f"{RAW}/l.pkl", "rb")); GL = geoms(L)
def uni(k, G, R, amin=0):      # what is too small from the campus is left out, what is far has fewer corners
    o = []
    for r, g in zip(R, G):
        if r["class"] in k and "Polygon" in g.geom_type and g.area > amin:
            c = g.centroid; d = max(0, math.hypot(c.x, c.y) - math.sqrt(g.area) * .6)
            if g.area > (d * .0066) ** 2: o.append(g.simplify(max(3, d * .0016)).buffer(0))
    return unary_union(o).simplify(5)
wood = uni({"wood", "forest", "scrub"}, GL, L, 400); park = uni({"park", "cemetery", "golf_course", "nature_reserve"}, GU, U, 3000); lawn = uni({"grass", "pitch", "fairway", "green", "meadow", "track"}, GU, U, 1500); wood = wood.difference(wat); green = park.union(lawn).difference(wood).difference(wat); say("greens", wood.area / 1e6, green.area / 1e6)
for g in (wat, wood, green): shapely.prepare(g)

# ---------------------------------------------------------------- the land as a quadtree, finer where it is near or steep
leaf = {}
def size_at(x, y, s):
    d = math.hypot(max(0, abs(x) - s), max(0, abs(y) - s)); nj = -3300 < x < -1700 and abs(y) < 5600
    if s > 200 and d < 14000 or s > 800: return 0
    if d < 1500 or s * 2 <= (50 if nj and d < 6000 else 100 if d < 3600 else 200 if d < 8000 else 400 if d < 14000 else 1600): return 100 if d < 1500 and not nj else 1600 if d >= 1500 else 50
    u = np.linspace(-1, 1, 9); a, b = np.meshgrid(u, u); g = ground(x + a * s, y + b * s); f = lambda i, j: g[i, j] * (1 + (1 if j else -1) * a) * (1 + (1 if i else -1) * b) / 4; bent = np.abs(g - f(0, 0) - f(0, -1) - f(-1, 0) - f(-1, -1)).max()
    return 1600 if bent < d * (.0011 if d < 2500 else .002) else 0      # as big as it can be without the hill losing its shape: two pixels
def split(x, y, s):      # centre, half side
    if s * 2 > size_at(x, y, s) and s > 25:
        for a in (-1, 1):
            for b in (-1, 1): split(x + a * s / 2, y + b * s / 2, s / 2)
    else: leaf[(x, y)] = s
R = 38400 / 2
for i in range(-1, 1):
    for j in range(-1, 1): split(i * R * 2 + R, j * R * 2 + R, R)
say("cells", len(leaf)); bc = np.array(list(leaf)); hs = np.array(list(leaf.values())); cells = shapely.box(bc[:, 0] - hs, bc[:, 1] - hs, bc[:, 0] + hs, bc[:, 1] + hs); inwin = shapely.intersects(WIN, cells); iw, ww = shapely.intersects(wat, cells), shapely.contains(wat, cells); wi, wc = shapely.intersects(wood, cells), shapely.contains(wood, cells); gi, gc = shapely.intersects(green, cells), shapely.contains(green, cells); ho, hc = shapely.intersects(HOLE, cells), shapely.contains(HOLE, cells)
V, F, idx = [], [], {}
def vid(x, y, k):
    q = (round(x * 4), round(y * 4), k)
    if q not in idx: idx[q] = len(V); V.append((x, y, k))
    return idx[q]
def emit(g, k):
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 4: continue
        p = shapely.geometry.polygon.orient(p); ext = list(p.exterior.coords)[:-1]
        if len(ext) == 4 and not p.interiors: a = [vid(*q, k) for q in ext]; F.append((a[0], a[1], a[2])); F.append((a[0], a[2], a[3])); continue
        q, t = earcut.triangulate(p)
        for a, b, c in t:
            if abs((q[b][0] - q[a][0]) * (q[c][1] - q[a][1]) - (q[c][0] - q[a][0]) * (q[b][1] - q[a][1])) > .5: F.append((vid(*q[a], k), vid(*q[b], k), vid(*q[c], k)))
_part = {}
def piece(name, G, x, y):      # the part of a big outline in a square of 1600 m
    k = (name, math.floor(x / 1600), math.floor(y / 1600))
    if k not in _part: _part[k] = shapely.clip_by_rect(G, k[1] * 1600 - 1, k[2] * 1600 - 1, k[1] * 1600 + 1601, k[2] * 1600 + 1601).buffer(0)
    return _part[k]
CORNER = {(float(x + a * h), float(y + b * h)) for (x, y), h in zip(bc, hs) for a in (-1, 1) for b in (-1, 1)}
WFAR = shapely.simplify(wat, 10).buffer(0)
WQ = []                                                 # cells with water in them
for n in range(len(cells)):
    c = cells[n]; x, y = bc[n]; h = hs[n]
    if hc[n]: continue
    if inwin[n] and iw[n]: WQ.append(n)
    if ww[n] and inwin[n]: continue
    # a finer neighbour puts corners on this cell's edges
    e = []
    for (ax, ay), (bx, by), (nx, ny) in (((x - h, y - h), (x + h, y - h), (0, -1)), ((x + h, y - h), (x + h, y + h), (1, 0)), ((x + h, y + h), (x - h, y + h), (0, 1)), ((x - h, y + h), (x - h, y - h), (-1, 0))):
        e.append((ax, ay)); m = int(round(h / 25)); e += [q for k in range(1, m) for q in [(ax + (bx - ax) * k / m, ay + (by - ay) * k / m)] if q in CORNER]
    p = Polygon(e)
    if ho[n]: p = p.difference(HOLE)
    if inwin[n] and iw[n]: p = p.difference(WFAR if h > 400 else piece('v', WFAR, x, y) if math.hypot(x, y) > 6500 else piece('w', wat, x, y))
    if p.is_empty: continue
    if wc[n]: emit(p, 1); continue
    if wi[n]: q = piece('f', wood, x, y) if h <= 400 else wood; emit(p.intersection(q), 1); p = p.difference(q)
    if gc[n]: emit(p, 2); continue
    if gi[n]: q = piece('g', green, x, y) if h <= 400 else green; emit(p.intersection(q), 2); p = p.difference(q)
    emit(p, 0)
say('cut'); V = np.array(V); F = np.array(F, np.uint32); z = ground(V[:, 0], V[:, 1]); far = ~shapely.contains(WIN, shapely.points(V[:, 0], V[:, 1])); z = np.where(far, np.where(z < .5, -3, np.maximum(z, 1.2)), np.maximum(z, 1.6)); z = z - (np.hypot(V[:, 0], V[:, 1]) ** 2 / 14.9e6) * np.clip((z - 20) / 30, 0, 1); say("land", len(V), "corners", len(F), "triangles", len(WQ), "cells with water")
# trees
rz = np.load(f"{RAW}/ras.npz"); Z, G0 = rz["z"], rz["g"]; ST = 5.
def at(A, x, y): i = ((x - BOX[0]) / ST).astype(int); j = ((y - BOX[1]) / ST).astype(int); ok = (i >= 0) & (j >= 0) & (i < A.shape[1]) & (j < A.shape[0]); return np.where(ok, A[np.clip(j, 0, A.shape[0] - 1), np.clip(i, 0, A.shape[1] - 1)], 0)
rng = np.random.default_rng(5); TR = []
def scatter(d0, d1, s, share_wood, share_green, share_town, size):
    x, y = np.meshgrid(np.arange(max(BOX[0], -d1), min(BOX[2], d1), s), np.arange(max(BOX[1], -d1), min(BOX[3], d1), s)); x = x.ravel() + rng.uniform(-.45, .45, x.size) * s; y = y.ravel() + rng.uniform(-.45, .45, y.size) * s; d = np.hypot(x, y); m = (d >= d0) & (d < d1) & ~((x > NEAR[0]) & (x < NEAR[2]) & (y > NEAR[1]) & (y < NEAR[3])); x, y = x[m], y[m]
    m = at(Z, x, y) < at(G0, x, y) + 1.5; x, y = x[m], y[m]; p = shapely.points(x, y); w = shapely.contains(wood, p); g = shapely.contains(green, p); lw = shapely.contains(lawn, p); a = shapely.contains(wat, p); u = rng.random(len(x)); steep = np.abs(ground(x + 25, y) - ground(x - 25, y)) > 14
    r = np.where(a, 0, np.where(steep & (x < -1500), share_wood * .6, np.where(w | steep, share_wood, np.where(lw, share_green * .12, np.where(g, share_green, np.where(x < -1500, share_town * 3 + .05, share_town)))))); m = u < r; TR.append(np.stack([x[m], y[m], np.full(m.sum(), size) * rng.uniform(.75, 1.25, m.sum()), np.zeros(m.sum())], 1))
shapely.prepare(lawn)
import sys as _s; from frame import ll2loc as _ll
BANK = shapely.Polygon([_ll(a, b) for a, b in ((-73.9657, 40.7838), (-73.9592, 40.7838), (-73.9592, 40.7885), (-73.9657, 40.7885))]).buffer(120).intersection(wat); BANK = BANK.buffer(55).difference(wat); shapely.prepare(BANK)      # the bridle path round the reservoir runs under old trees: from the north-west they hide most of its water (drone1 at 154 s)
x = np.arange(BANK.bounds[0], BANK.bounds[2], 9.); y = np.arange(BANK.bounds[1], BANK.bounds[3], 9.); x, y = (q.ravel() for q in np.meshgrid(x, y)); x = x + rng.uniform(-3.5, 3.5, x.size); y = y + rng.uniform(-3.5, 3.5, y.size); m = shapely.contains_xy(BANK, x, y) & (rng.random(x.size) < .85); TR.append(np.stack([x[m], y[m], rng.uniform(15, 20, m.sum()), np.zeros(m.sum())], 1)); say("round the reservoir", int(m.sum()))
scatter(0, 1500, 8.5, .95, .60, 0, 10.5); scatter(1500, 3000, 12, .95, .7, .012, 14.5); scatter(3000, 5200, 19, .95, .75, .06, 23); scatter(5200, 9500, 34, .95, .8, .16, 40)
if os.path.exists(f"{RAW}/trees.json"):
    q = json.load(open(f"{RAW}/trees.json")); c = np.array([(float(t["x"]), float(t["y"])) for t in q]); x, y = (ll2(c).T if len(c) else (np.zeros(0), np.zeros(0))); d = np.hypot(x, y); dbh = np.array([float(t.get("dbh") or 8) for t in q]); m = (d < 3200) & (dbh > 4) & ~((x > NEAR[0]) & (x < NEAR[2]) & (y > NEAR[1]) & (y < NEAR[3])); p = shapely.points(x[m], y[m]); g = shapely.contains(wood, p) | shapely.contains(green, p)
    x, y, dbh = x[m][~g], y[m][~g], dbh[m][~g]; TR.append(np.stack([x, y, np.clip(3.5 + dbh * .42, 5, 13), np.ones(len(x))], 1)); say("street trees", len(x))
TR = np.concatenate(TR); tz = ground(TR[:, 0], TR[:, 1]); seen = np.zeros(len(TR), bool); top = tz + np.minimum(TR[:, 2] * 1.1, 17)
for vx, vy, vz in VIEW:
    dx, dy = TR[:, 0] - vx, TR[:, 1] - vy; dist = np.hypot(dx, dy); hz = np.full(len(TR), -9.); s = 25.
    for _ in range(700):
        on = s < dist - 12
        if not on.any(): break
        o = np.flatnonzero(on); f = s / dist[o]; hz[o] = np.maximum(hz[o], (at(Z, vx + dx[o] * f, vy + dy[o] * f) - vz) / s); s += 8 if s < 600 else 14 if s < 3000 else 26
    seen |= top - (vz + hz * dist) > .0008 * dist
TR, tz = TR[seen], tz[seen]; o = np.argsort(np.hypot(TR[:, 0], TR[:, 1])); TR, tz = TR[o], tz[o]; say("trees", len(seen), "seen", len(TR))
def pack(raw, st): a = np.frombuffer(bytes(raw), np.uint8).reshape(-1, st).T; return zlib.compress(np.diff(a, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
vb = np.zeros(len(V), [("x", "<f4"), ("y", "<f4"), ("z", "<i2"), ("k", "<u2")]); vb["x"], vb["y"], vb["z"], vb["k"] = V[:, 0], V[:, 1], np.round(z * 10), V[:, 2]
wb = np.zeros(len(WQ), [("x", "<f4"), ("y", "<f4"), ("s", "<f4")]); wb["x"], wb["y"], wb["s"] = bc[WQ, 0], bc[WQ, 1], hs[WQ]
tb = np.zeros(len(TR), [("x", "<f4"), ("y", "<f4"), ("z", "<i2"), ("s", "u1"), ("k", "u1")]); tb["x"], tb["y"], tb["z"], tb["s"], tb["k"] = TR[:, 0], TR[:, 1], np.round(tz * 10), np.clip(np.round(TR[:, 2] * 4), 1, 255), TR[:, 3]
with open(f"{OUT}/skyland.pak", "wb") as f:
    f.write(b"SKL1")
    for a in (vb, F.reshape(-1).astype("<u4"), wb, tb): z_ = pack(a.tobytes(), a.dtype.itemsize); f.write(struct.pack("<III", a.nbytes, a.dtype.itemsize, len(z_))); f.write(z_)
say("written", os.path.getsize(f"{OUT}/skyland.pak"))
