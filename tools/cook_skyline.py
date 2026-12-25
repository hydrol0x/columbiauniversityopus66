#!/usr/bin/env python3
"""The city beyond the detailed blocks: Manhattan down to the harbour, Harlem, the Bronx, Queens and the New Jersey shore, as stacked prisms.

  cook_skyline.py RAWDIR WORLDRAW OUTDIR
RAWDIR: b.pkl p.pkl w.pkl u.pkl l.pkl (Overture Maps, themes buildings and base: OpenStreetMap contributors and others, ODbL), da12.pkl da10.pkl (NYC 3-D
Building Model, NYC Open Data), yr.json (building footprints, NYC Open Data), N4xW07x.hgt.gz (terrain tiles, USGS). WORLDRAW: the folder of cook_world.py.
Writes skyline.pak: buildings.  A building stands on its ground with levels; each level is an outline between two heights; every edge knows
how far down it is free (its neighbour covers the rest) and how much of the sky its foot and its top see.  What nobody can see from the campus, from the
street up to 230 m, is left out, and detail finer than half a pixel there is smoothed away.
"""
import sys, os, json, math, pickle, struct, gzip, zlib, time, collections
import numpy as np, shapely
from shapely import wkb, STRtree
from shapely.geometry import Polygon, box, MultiPolygon
from shapely.ops import unary_union
from pyproj import Transformer
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import sp2loc, ll2loc, FT, _T, _c, _s, OX, OY
T0 = time.time(); RAW, WRAW, OUT = sys.argv[1:4]
def say(*a): print(f"{time.time() - T0:6.1f}", *a, flush=True)
NEAR = (-640., -950., 620., 980.)                      # the blocks which city.cpp and its finer relatives build
BOX = (-6200., -13200., 9000., 9300.)
VIEW = [(0, 0, 230), (-100, 200, 150), (80, -140, 145), (0, -400, 145), (60, -160, 160), (-470, -100, 60), (285, -36, 60), (285, 200, 100), (-130, 80, 130), (-250, 500, 120), (100, 600, 120)]
PX = .00055                                            # one pixel of a 1080 line picture through a lens of 34 degrees, in radians
def ll2(c):
    X, Y = _T.transform(c[:, 0], c[:, 1]); dx, dy = X - OX, Y - OY; return np.stack([(dx * _c + dy * _s) * FT, (-dx * _s + dy * _c) * FT], 1)
def geoms(rows): return shapely.transform(shapely.from_wkb([r["geometry"] for r in rows]), ll2)
def dcampus(x, y): return np.hypot(np.maximum(0, np.maximum(NEAR[0] - x, x - NEAR[2])), np.maximum(0, np.maximum(NEAR[1] - y, y - NEAR[3])))

# ---------------------------------------------------------------- terrain: 30 m tiles, metres above the sea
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

# ---------------------------------------------------------------- sources
B = pickle.load(open(f"{RAW}/b.pkl", "rb")); G = geoms(B); bd = shapely.bounds(G); cx, cy = (bd[:, 0] + bd[:, 2]) / 2, (bd[:, 1] + bd[:, 3]) / 2; d = dcampus(cx, cy); area = shapely.area(G)
hh = np.array([b["height"] or (b["num_floors"] or 0) * 3.2 or 0. for b in B], np.float32); nj = (cx < -1500 - .12 * np.maximum(0, cy - 2000)) & (cy > -7000) | (cx < -400) & (cy <= -7000)
fl = np.array([b["num_floors"] or 0 for b in B], np.float32); m = nj & (fl > 7) & ((hh < fl * 2.2) | (hh > fl * 2.95)); hh = np.where(m, fl * 2.65, hh); say('New Jersey towers by their floors', int(m.sum()))      # their given heights are those of a podium, or guesses: 31 storeys of the Winston Towers measure some 82 m in drone2
hh = np.where((np.hypot(cx + 2430, cy - 1457) < 12) | (np.hypot(cx + 2422, cy - 1378) < 12), 64, hh)      # the two slim towers beside the Winston Towers: some 18 m lower than those in drone2 at 180 s, not a third of their height
rnd = np.array([zlib.crc32(b["id"].encode()) & 0xffff for b in B]) / 65536.
hh = np.where(hh > 0, hh, np.where(area < 45, 3.2, np.where(area < 260, 7.5 + 3 * rnd, 8 + 5 * rnd)))
names = [(b["names"] or {}).get("primary") or "" for b in B]
LATER = {"2 World Trade Center", "The Torch", "343 Madison Avenue", "262 Fifth Avenue", "520 5th Avenue", "270 Park Avenue"}      # not there in December 2022 when the drone flew
hh = np.where([n == "270 Park Avenue" for n in names], 150, hh); hh = np.where([b["id"].startswith("56533d97") for b in B], 24.3, hh)      # Amsterdam Avenue at 96th Street: thirty storeys on the map, but the old houses in the film and over the avenue in September 2025
late = np.array([n in LATER and n != "270 Park Avenue" for n in names])
keep = (d > 0) & (cx > BOX[0]) & (cx < BOX[2]) & (cy > BOX[1]) & (cy < BOX[3]) & ~late & (hh > np.where(d < 2500, 2.6, np.where(d < 4500, 4.5, d * .0016))) & (np.sqrt(area) > d * PX * 1.5)
keep &= ~np.array([bool(b["is_underground"]) or b["class"] in ("roof", "bridge_structure") for b in B]); ix = np.flatnonzero(keep); say("buildings", len(B), "kept", len(ix))
parts = collections.defaultdict(list); P = pickle.load(open(f"{RAW}/p.pkl", "rb")); GP = geoms(P)
for p, g in zip(P, GP):
    if not p["is_underground"]: parts[p["building_id"]].append((g, p))
yr = {int(r["bin"]): int(float(r.get("construction_year") or 0)) for r in json.load(open(f"{RAW}/yr.json"))}
for f in json.load(open(f"{WRAW}/buildings_far.geojson"))["features"]:
    q = f["properties"]
    try: yr[int(q["bin"])] = int(float(q.get("construction_year") or 0))
    except Exception: pass
# surveyed roofs (2014)
SV = []
for b in json.load(open(f"{WRAW}/b3d.json")): SV.append((int(b["bin"] or 0), [(t, np.array(v, np.float32).reshape(-1, 3)) for t, v in b["surf"] if t in "RG"]))
have = {b for b, _ in SV if b}
for f in ("da12", "da10"): SV += [q for q in pickle.load(open(f"{RAW}/{f}.pkl", "rb")) if q[0] not in have or not q[0]]
def flat(S, k): return [(Polygon(np.stack(sp2loc(q[:, 0].astype(float), q[:, 1].astype(float)), 1)), q[:, 2] * FT) for t, q in S if t == k and len(q) > 3]
SF = []
for b, S in SV:
    r = [Polygon(np.stack(sp2loc(q[:, 0].astype(float), q[:, 1].astype(float)), 1)) for t, q in S if t == "R" and len(q) > 3]; SF.append(max((p.envelope for p in r), key=lambda p: p.area, default=box(0, 0, 0, 0)) if r else box(0, 0, 0, 0))
    if r: SF[-1] = MultiPolygon([p for p in r if p.is_valid and p.area > .5]).envelope if any(p.is_valid and p.area > .5 for p in r) else SF[-1]
ST = STRtree(SF); say("surveyed", len(SV))

# ---------------------------------------------------------------- heights of everything as a raster, for sight lines, party walls and sky light
import cv2
class Ras:
    def __init__(s, b, st): s.b, s.st = b, st; s.w, s.h = int((b[2] - b[0]) / st), int((b[3] - b[1]) / st); gx, gy = np.meshgrid(b[0] + (np.arange(0, s.w, 8) + .5) * st, b[1] + (np.arange(0, s.h, 8) + .5) * st); s.g = cv2.resize(ground(gx, gy), (s.w, s.h), interpolation=cv2.INTER_LINEAR).astype(np.float32); s.z = s.g.copy()
    def fill(s, g, z):
        for p in getattr(g, "geoms", [g]):
            if p.is_empty: continue
            r = [np.round((np.asarray(q.coords) - [s.b[0], s.b[1]]) / s.st * 16 - 8).astype(np.int32) for q in (p.exterior, *p.interiors)]; x, y, w, h = cv2.boundingRect(np.concatenate(r) // 16); x0, y0 = max(0, x - 1), max(0, y - 1); x1, y1 = min(s.w, x + w + 2), min(s.h, y + h + 2)
            if x1 <= x0 or y1 <= y0: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [(q - [x0 * 16, y0 * 16]).astype(np.int32) for q in r], 1, shift=4); t = s.z[y0:y1, x0:x1]; t[m > 0] = np.maximum(t[m > 0], z)
    def at(s, x, y, a="z"):
        i = ((np.asarray(x) - s.b[0]) / s.st).astype(int); j = ((np.asarray(y) - s.b[1]) / s.st).astype(int); ok = (i >= 0) & (j >= 0) & (i < s.w) & (j < s.h); return np.where(ok, getattr(s, a)[np.clip(j, 0, s.h - 1), np.clip(i, 0, s.w - 1)], 0)
R1 = Ras((-3800, -3800, 3800, 3800), 2.); R2 = Ras(BOX, 5.); say("rasters", R1.z.shape, R2.z.shape)
gz = ground(cx, cy)
bnear = [b for b in json.load(open(f"{WRAW}/b3d.json"))]
for b in bnear:                                         # the blocks of the campus stand in the way too
    for t, v in b["surf"]:
        if t != "R": continue
        q = np.array(v).reshape(-1, 3); x, y = sp2loc(q[:, 0], q[:, 1])
        if NEAR[0] < x.mean() < NEAR[2] and NEAR[1] < y.mean() < NEAR[3]: p = Polygon(np.stack([x, y], 1)); p = p if p.is_valid else p.buffer(0); z = float(q[:, 2].mean()) * FT; R1.fill(p, z); R2.fill(p, z)
del bnear

# ---------------------------------------------------------------- levels
def clean(g, tol, rough=0):
    if g.is_empty: return []
    if tol > .3: g = g.buffer(tol, join_style=2, mitre_limit=2).buffer(-tol * 2, join_style=2, mitre_limit=2).buffer(tol, join_style=2, mitre_limit=2)
    g = g.simplify(max(.12, tol, rough), preserve_topology=True); g = g if g.is_valid else g.buffer(0); out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < max(3., (tol * 3) ** 2): continue
        out.append(shapely.geometry.polygon.orient(Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > max(6., (tol * 4) ** 2, (rough * 5) ** 2)])))
    return out
def levels(L, z0, q):
    """L: (outline, top, bottom) pieces; -> [(outline, from, to)] stacked from the ground, each the union of all that reach higher"""
    tops = sorted({round(float(t), 2) for _, t, _ in L}); G_ = []
    for t in tops:
        if G_ and t - G_[-1][-1] < q and t - G_[-1][0] < q * 1.5: G_[-1].append(t)
        else: G_.append([t])
    out = []; prev = z0; base = [b for *_, b in L]
    for g in G_:
        a = [(p, t, b) for p, t, b in L if t >= g[0] - .011]; w = [(p.area, t) for p, t, b in L if g[0] - .011 <= t <= g[-1] + .011]; top = sum(x * y for x, y in w) / max(1e-6, sum(x for x, _ in w)); u = unary_union([p.buffer(.05, join_style=2) for p, t, b in a if b < top - .5]); out.append((u, prev, top)); prev = top
    return out
SPOT = {}                                              # the survey number of the house on this spot, for its tone, even where its heights are not used
# the number of the footprint on the city's map that holds the middle of the house, for its year
_f = [(int(f["properties"]["bin"] or 0), shapely.geometry.shape(f["geometry"])) for f in json.load(open(f"{WRAW}/buildings_far.geojson"))["features"] if f["geometry"]]; _g = [shapely.transform(g, lambda c: np.stack(ll2loc(c[:, 0], c[:, 1]), 1)) for _, g in _f]
_a, _b = STRtree(_g).query(shapely.points(cx, cy), predicate="within"); KNOWN = {(581, -1696): (3, (150, 146, 140)), (632, -963): (0, (112, 58, 62)), (-261, -1134): (5, (108, 99, 98)), (1023, -4849): (5, (188, 182, 170)), (823, -4848): (4, (118, 128, 138)), (46, -6858): (4, (84, 98, 112)), (49, -6783): (4, (80, 92, 104)), (38, -7019): (4, (70, 84, 96)), (580, -4728): (4, (60, 72, 86)),
         (31, -1432): (4, (50, 64, 82)), (-51, -1441): (3, (112, 110, 108))}      # high towers by what they are made of: limestone on Central Park South, glass at Hudson Yards and at 99th Street
MAP = {int(i): _f[j][0] for i, j in zip(_a, _b)}; say("on the city's map", len(MAP))
CUT = {(1743, -2253): (1753, 26.)}                      # 45 East 89th Street: the tower stands on the western part of its base (drone1 at 154 s)
def shapes(i):
    """the levels of building i, their source and its survey number"""
    g = G[i]; g = g if g.is_valid else g.buffer(0); q = max(.9, d[i] * PX * (1.6 if d[i] < 1000 else 2.8 if d[i] < 1400 else 3.6)); z0 = float(gz[i]); H = float(hh[i]); lv = None; src = 0; num = 0
    if B[i]["id"] in parts and (H > 60 or d[i] < 3000): 
        L = [(p if p.is_valid else p.buffer(0), z0 + float(a["height"] or H), z0 + float(a["min_height"] or 0)) for p, a in parts[B[i]["id"]]]; L = [l for l in L if l[1] - z0 < 1.4 * H + 60 and l[1] > l[2]]
        cov = unary_union([p for p, *_ in L]).area if L else 0
        if cov > .5 * g.area:
            if cov < .9 * g.area: L.append((g, z0 + min(l[1] - z0 for l in L) * .6, z0))
            lv = levels(L, z0, q); src = 2
    if lv is None or d[i] < 6500:
        best = None; a0 = 0
        for k in ST.query(g):
            a = SF[k].intersection(g).area
            if a > a0 and a > .55 * min(SF[k].area, g.area * 1.3): best, a0 = k, a
        if best is not None:
            num, S = SV[best]; SPOT[i] = num; R = [(p if p.is_valid else p.buffer(0), float(z.mean()), -99.) for p, z in flat(S, "R")]; R = [r for r in R if r[0].area > .3]; ov = sum(r[0].intersection(g).area for r in R)
            if R and ov > .55 * g.area and ov > .4 * sum(r[0].area for r in R):
                top = max(r[1] for r in R); zg = min([float(z.min()) for _, z in flat(S, "G")] or [z0])
                if not (H > (top - zg) * 1.18 + 8) and (src != 2 or top - zg > H * .93 and len(R) > 3 * len(lv)): z0 = zg; lv = levels(R, z0, q); src = 1
            else: num = 0
    if lv is None: lv = [(g, z0, z0 + H)]
    for (x_, y_), (xe, hb) in CUT.items():
        if abs(cx[i] - x_) < 14 and abs(cy[i] - y_) < 14: g1 = g.intersection(box(-1e5, -1e5, xe, 1e5)); lv = levels([(g, z0 + hb, z0), (g1, z0 + H, z0)], z0, q)
    return lv, src, num, z0
D = []; stat = collections.Counter()
for n, i in enumerate(ix):
    lv, src, num, z0 = shapes(i); stat[src] += 1; tol = max(.18, d[i] * PX * .55); L = []; 
    for g, a, b in lv:
        if b - a < .3: continue
        pp = clean(g, tol, d[i] * PX * 2.2 * min(1, max(0, (d[i] - 300) / 1600)))
        if pp and L and d[i] > 900 and sum(p.area for p in pp) > .8 * sum(p.area for p in L[-1][0]) and b - a < d[i] * PX * 5: L[-1] = (L[-1][0], L[-1][1], b); continue      # a ledge nobody sees from here: the storey below goes on up
        if pp and L and d[i] > 1500 and sum(p.area for p in pp) < (d[i] * PX * 3) ** 2: continue
        if pp: L.append((pp, a if L else z0, b))
    if not L: continue
    ras = R1 if d[i] < 2900 else R2
    for pp, a, b in L:
        for p in pp: R2.fill(p, b); (R1.fill(p, b) if d[i] < 3500 else None)
    D.append((i, L, src, num, z0))
    if n % 20000 == 0: say(n, stat)
say("shaped", len(D), stat)

# ---------------------------------------------------------------- what the campus can see of them
top = np.array([L[-1][2] for _, L, *_ in D]); X, Y = np.array([cx[q[0]] for q in D]), np.array([cy[q[0]] for q in D]); wid = np.array([math.sqrt(area[q[0]]) for q in D]); seen = np.zeros(len(D), np.float32)
R2m = R2.z
for vx, vy, vz in VIEW:
    for side in (0, -.42, .42):                        # past its left and its right edge too: a wide house looks out behind a narrow one
        r0 = np.hypot(X - vx, Y - vy); tx, ty = X - (Y - vy) / r0 * wid * side, Y + (X - vx) / r0 * wid * side; dx, dy = tx - vx, ty - vy; dist = np.hypot(dx, dy); hz = np.full(len(D), -9., np.float32); s = 25.
        for _ in range(900):
            on = s < dist - np.maximum(18, wid * .7)
            if not on.any(): break
            o = np.flatnonzero(on); f = s / dist[o]; z = R2.at(vx + dx[o] * f, vy + dy[o] * f); hz[o] = np.maximum(hz[o], (z - vz) / s); s += 7 if s < 600 else 12 if s < 3000 else 24
        vis = np.minimum(top - (vz + hz * dist), top - np.array([q[4] for q in D])); seen = np.maximum(seen, np.where(vis > 0, vis / dist / PX, 0))
ok = (seen > .9) | (np.hypot(X, Y) < 1500) | (np.hypot(X, Y) < 7500) & (top - np.array([q[4] for q in D]) > 60); say("seen", ok.sum(), "of", len(D)); D = [q for q, o in zip(D, ok) if o]

# ---------------------------------------------------------------- edges: what a neighbour covers, sky light
def rast(x, y, dd): return np.where(dd < 2900, R1.at(x, y), R2.at(x, y))
E = []                                                 # building, level, ring, x0, y0, x1, y1, z0, z1
rings = []
for k, (i, L, *_) in enumerate(D):
    for l, (pp, a, b) in enumerate(L):
        for p in pp:
            for hole, r in enumerate([p.exterior, *p.interiors]):
                c = np.asarray(r.coords)[:-1]; rings.append((k, l, hole > 0, len(E), len(c))); E += [(k, l, *c[j], *c[(j + 1) % len(c)], a, b) for j in range(len(c))]
E = np.array(E, np.float64); say("edges", len(E), "rings", len(rings)); ex, ey = E[:, 4] - E[:, 2], E[:, 5] - E[:, 3]; el = np.hypot(ex, ey) + 1e-9; nx, ny = ey / el, -ex / el; de = dcampus((E[:, 2] + E[:, 4]) / 2, (E[:, 3] + E[:, 5]) / 2); off = np.where(de < 2900, 2.6, 6.5)
cov = np.full(len(E), 1e9)
for t in (.2, .5, .8): cov = np.minimum(cov, rast(E[:, 2] + ex * t + nx * off, E[:, 3] + ey * t + ny * off, de))
gnd = rast(E[:, 2] + ex * .5, E[:, 3] + ey * .5, de * 0 + 1e9) * 0 + ground((E[:, 2] + E[:, 4]) / 2, (E[:, 3] + E[:, 5]) / 2); free = np.clip(np.maximum(E[:, 6], cov - .8), E[:, 6], E[:, 7]); party = (cov > E[:, 6] + 4) & (cov < E[:, 7] - 1)
# Walls and roofs that stay hidden from every place over the campus and its neighbourhood (behind the house opposite, in courts, or a roof seen so flat that it is less than a pixel): once for eyes up to 62 m, where people walk (whoever
# stands lower on the same spot sees less), once up to 155 m, where the drones flew, once up to 245 m. The rest is drawn only for whoever flies higher or out there.
def clear(px_, py_, eye, dd):      # how high something has to stand at these places to be seen from there
    vx, vy, vz = eye; dx, dy = vx - px_, vy - py_; dist = np.hypot(dx, dy); low = np.full(len(px_), -1e9); st = np.where(dd < 2900, 3.5, 8.)
    for _ in range(64):
        o = np.flatnonzero(st < dist - 60)
        if not len(o): break
        q = st[o] / dist[o]; h = rast(px_[o] + dx[o] * q, py_[o] + dy[o] * q, dd[o]); low[o] = np.maximum(low[o], (h - vz * q) / (1 - q)); st[o] = st[o] + np.maximum(4, st[o] * .055)      # the line from the eye over this roof comes down here at this height
    return low, dist
RF = []                                                 # house, level, a place on its roof, its height, its breadth
for k, (i, L, *_) in enumerate(D):
    for l, (pp, a, b) in enumerate(L):
        for p in pp:
            c = p.representative_point(); r = np.asarray(p.exterior.coords)[:-1]; w = math.sqrt(p.area); RF.append((k, l, c.x, c.y, b, w))
            for q in r[::max(1, len(r) // 4)]: RF.append((k, l, c.x + (q[0] - c.x) * .7, c.y + (q[1] - c.y) * .7, b, w))
RF = np.array(RF, np.float64); rd = dcampus(RF[:, 2], RF[:, 3]); far = np.flatnonzero(de > 500); rf = np.flatnonzero(rd > 500); hidden, flatly = [], []
for zz in (62., 155., 245.):
    best = np.full(len(E), 99.); best[far] = 0; bestr = np.full(len(RF), 99.); bestr[rf] = 0
    for eye in ([(x_, y_, zz) for x_ in range(-660, 661, 132) for y_ in range(-960, 981, 138)] if zz < 100 else [(x_, y_, zz) for x_ in (-1050, -350, 350, 1000) for y_ in (-1250, -600, 0, 600, 1250)]) + [q for q in VIEW if q[2] <= zz]:
        for t in (.12, .5, .88):
            f = far[(eye[0] - E[far, 2]) * nx[far] + (eye[1] - E[far, 3]) * ny[far] > 0]; low, dist = clear(E[f, 2] + ex[f] * t + nx[f] * .8, E[f, 3] + ey[f] * t + ny[f] * .8, eye, de[f]); best[f] = np.maximum(best[f], (E[f, 7] - np.maximum(low, free[f])) / dist / PX)
        low, dist = clear(RF[rf, 2], RF[rf, 3], eye, rd[rf]); bestr[rf] = np.maximum(bestr[rf], np.where(low < RF[rf, 4] + .3, RF[rf, 5] * np.maximum(0, eye[2] - RF[rf, 4]) / dist / dist / PX, 0))
    hidden.append(best < 1.4); r = {}
    for (k, l), v in zip(RF[:, :2].astype(int), bestr): r[k, l] = max(r.get((k, l), 0), v)
    flatly.append({q for q, v in r.items() if v < .7}); say("eyes up to", zz, "walls hidden", int(hidden[-1].sum()), "of", len(E), "roofs", len(flatly[-1]), "of", len(r))
def sky(z):
    acc = np.zeros(len(E)); mx, my = (E[:, 2] + E[:, 4]) / 2 + nx * 1.5, (E[:, 3] + E[:, 5]) / 2 + ny * 1.5
    for a, w in ((-1.1, .5), (-.45, .95), (0., 1.), (.45, .95), (1.1, .5)):
        c, s = math.cos(a), math.sin(a); ux, uy = nx * c - ny * s, nx * s + ny * c; h = np.zeros(len(E))
        for r in (6, 12, 20, 32, 50, 80, 130, 210): h = np.maximum(h, (rast(mx + ux * r, my + uy * r, de) - z) / r)
        acc += w * (1 - h / np.sqrt(1 + h * h))
    return acc / 3.9
s0, s1 = sky(free + 1.5), sky(E[:, 7] - 1.); say("light", s0.mean(), s1.mean(), "covered whole", (free > E[:, 7] - .6).mean())

# ---------------------------------------------------------------- dress and write
KIND = dict(old=0, row=1, slab=2, white=3, glass=4, stone=5, works=6, house=7)
def lin(h): return [int(h[k:k + 2], 16) for k in (1, 3, 5)]
PAL = {0: [(168, 150, 122), (150, 128, 100), (140, 96, 78), (120, 84, 72), (176, 164, 146), (146, 134, 118), (128, 104, 88), (188, 178, 160), (110, 80, 70), (124, 66, 52), (108, 58, 48), (206, 198, 182), (172, 146, 104)], 1: [(158, 62, 52), (128, 58, 46), (106, 56, 48), (178, 92, 78), (206, 188, 164), (214, 208, 198), (186, 148, 108), (118, 84, 72), (196, 184, 164), (134, 96, 80), (112, 88, 78), (150, 132, 112), (92, 74, 68), (140, 118, 100), (170, 160, 146)],
       2: [(124, 70, 56), (112, 66, 56), (124, 88, 76), (116, 84, 74), (134, 98, 84), (128, 104, 92), (150, 124, 104)], 3: [(196, 188, 174), (178, 168, 152), (206, 202, 194), (164, 150, 134), (150, 134, 118), (186, 176, 158)], 4: [(96, 116, 132), (84, 100, 114), (110, 128, 138), (70, 82, 94), (124, 138, 144)],
       5: [(170, 162, 148), (156, 146, 130), (182, 174, 160), (138, 126, 112), (122, 114, 106)], 6: [(140, 124, 110), (150, 146, 140), (124, 100, 88), (166, 160, 150)], 7: [(190, 186, 178), (164, 156, 146), (150, 120, 104), (176, 170, 150), (136, 142, 146)]}
# tones of walls measured in the drone films (measure_tones.py), against the median wall; that one is taken for the usual brick of these blocks
TONE = {}; MID = np.array([.136, .115, .102])
if os.path.exists(f"{RAW}/tones.json"):
    for q, (r_, g_, b_, n_) in json.load(open(f"{RAW}/tones.json")).items():
        if n_ >= 2:
            v = np.clip(np.array([r_, g_, b_]), .2, 4.5) ** (n_ / (n_ + 1.)); l = v @ [.21, .72, .07]; v = np.maximum(l + (v - l) * 1.45, .12); v = v * np.array([np.clip(v[0] / v[2], .78, 2.6) / (v[0] / v[2]), 1, 1]) ** .7; v[1] = min(v[1], v[0] * 1.03); v[2] = min(v[2], v[1] * 1.12); TONE[int(q)] = np.clip(np.sqrt(np.clip(MID * v, .022, .62)) * 255, 0, 255).astype(int).tolist(); t = TONE[int(q)]; t[1] = min(t[1], int((t[0] + t[2]) / 2 + 1))
# second round: our own pictures from the same places as the films, house against house (audit of 36 frames of drone1 and drone2): what is left of the difference, as logarithms, damped by how often and how evenly it was seen
FIX = {int(q): v for q, v in json.load(open(f"{RAW}/fix.json")).items()} if os.path.exists(f"{RAW}/fix.json") else {}
CAST = np.array([-.018, 0, .059])      # and what all walls had too much of yellow
for q, t in TONE.items(): TONE[q] = np.clip(np.array(t) * np.exp(np.array(FIX[q][:3] if q in FIX else CAST) / 2), 30, 225).astype(int).tolist()
def dress(i, L, num, H, a):
    b = B[i]; r = rnd[i]; r2 = (r * 97.3) % 1; r3 = (r * 991.7) % 1; y = yr.get(num) or yr.get(SPOT.get(i, 0)) or yr.get(MAP.get(i, 0)) or 0; c = b["class"] or ""; x, yy = cx[i], cy[i]; mat = b["facade_material"]; man = not nj[i] and x < 3300 + max(0, yy * .1); mid = man and yy < -4300
    if mat == "glass": k = 4
    elif nj[i]: k = 3 if H > 32 else 7 if a < 420 and H < 16 else 3 if r < .4 else 0 if r < .7 else 6
    elif H < 19: k = (6 if a > 1500 else 1) if man else (7 if a < 260 and r < .5 else 6 if a > 1500 else 1)
    elif y and y < 1946: k = 5 if (mid or H > 75) and H > 45 and r < .75 else 0
    elif y and y < 1985: k = (4 if r < .55 else 5) if mid and H > 60 else 2 if (c in ("apartments", "residential") or r < .5) and not mid and yy > -3600 else 3
    elif y: k = 4 if (mid or H > 90) and r < .75 else 3 if r < .6 else 0
    else: k = (4 if r < .6 else 3) if H > 110 else 5 if mid and H > 50 and r < .5 else 2 if r < .35 and yy > -3500 else 0 if r < .8 else 3
    col = b["facade_color"]; n = names[i]
    pc = [q["facade_color"] for _, q in parts.get(b["id"], []) if q["facade_color"]]; col = col or (max(set(pc), key=pc.count) if pc else None)
    if col and len(col) == 7 and col.startswith("#"):
        q = lin(col); m = sum(q) / 3; q = [min(210, max(38, m + (v - m) * (.85 if d[i] < 2200 else .55 if d[i] < 3500 else .35))) for v in q]
        if m > 60 or k == 4: rgb = q
        else: rgb = PAL[k][int(r2 * len(PAL[k]))]
    else: rgb = PAL[k][int(r2 * len(PAL[k]))]
    dark = (1 if d[i] < 2200 else .84 if d[i] < 3500 else .72) * {0: .68, 1: .80, 2: .72, 3: .80, 4: .85, 5: .76, 6: .74, 7: .84}[k]
    if man and x > 1250 and -5400 < yy < -1300 and k in (0, 2) and (r * 419.3) % 1 < .72: rgb = [(172, 163, 148), (158, 147, 132), (184, 178, 168), (148, 136, 122), (166, 159, 151), (142, 128, 114)][int(r2 * 6)]      # the Upper East Side: limestone, buff and white brick
    for (x_, y_), (k_, c_) in KNOWN.items():
        if abs(x - x_) < 9 and abs(yy - y_) < 9 and H > 60: k, rgb, dark = k_, c_, 1
    if nj[i] and H < 15 and a < 1200: r4 = (r * 613.7) % 1; rgb = [208, 206, 201] if r4 < .55 else [172, 166, 154] if r4 < .75 else [122, 112, 104] if r4 < .9 else [134, 88, 76]; dark = .97      # the houses on the heights: white clapboard, most of them (drone2 at 180 s)
    num = SPOT.get(i, num)
    if num in TONE:
        rgb = TONE[num]; dark = 1 / (.9 + .2 * r3)
        if d[i] > 2200: m = sum(rgb) / 3; rgb = [m + (v - m) * .5 for v in rgb]; dark *= .9
    elif num in FIX: rgb = [min(225, max(30, v * math.exp(e / 2))) for v, e in zip(rgb, FIX[num])]
    if k != 4: rgb = [rgb[0], min(rgb[1], (rgb[0] + rgb[2]) / 2 + 1), min(rgb[2], rgb[1] * (1.03 if num in FIX else .96))]      # no green masonry
    v = (.9 + .2 * r3) * dark; rgb = [int(min(235, q * v + (hash((i, t)) % 9 - 4))) for t, q in enumerate(rgb)]
    fl = {0: 3.2, 1: 3.4, 2: 2.75, 3: 2.95, 4: 3.9 if mid else 3.2, 5: 3.7, 6: 4.2, 7: 3.0}[k] + .2 * r3; bay = {0: 2.7, 1: 2.2, 2: 3.4, 3: 3.6, 4: 1.7, 5: 2.6, 6: 4.4, 7: 3.2}[k] * (.9 + .25 * r2)
    # roofs: silver paint, black tar, gravel, white membrane, copper seldom
    ro = 1 if r3 < .42 else 0 if r3 < .66 else 2 if r3 < .84 else 3
    if y > 2000 and r3 > .4: ro = 3
    if k == 7 and a < 420: ro = 5
    tank = (0 if nj[i] or not man or H < 17 or H > 75 or (y and y > 1950) or k in (4, 6) else (2 if r3 > .7 and H > 30 else 1) if r2 < (.86 if H > 24 else .24) else 0) * (d[i] < 3600)
    return k, rgb, fl, bay, ro, tank
def u16(v): return int(min(65535, max(0, round(v))))
hd, lvb, rgb_, edb = bytearray(), bytearray(), bytearray(), bytearray(); ne = collections.Counter(); cnt = collections.Counter(); keepE = free < E[:, 7] - .6
rk = collections.defaultdict(list)
for q in rings: rk[q[0]].append(q)
order = np.argsort([np.hypot(X_, Y_) for X_, Y_ in ((cx[q[0]], cy[q[0]]) for q in D)]); NB = 0; tri = 0
for k in order:
    i, L, src, num, z0 = D[k]; H = L[-1][2] - z0; K, col, fl, bay, ro, tank = dress(i, L, num, H, area[i]); X0, Y0 = round(cx[i], 1), round(cy[i], 1); cnt[K] += 1; NB += 1
    hd += struct.pack("<ffhBBBBBBBBBB", X0, Y0, int(round(z0 * 10)), K, ro, *col, int(fl * 40), int(bay * 40), int(tank), len(L) if len(L) < 255 else 255, int(rnd[i] * 255))
    for l, (pp, a, b) in enumerate(L[:255]):
        rr = [q for q in rk[k] if q[1] == l]; lvb += struct.pack("<HHH", u16((a - z0) * 10), u16((b - z0) * 10), len(rr) | (0x4000 if (k, l) in flatly[2] else 0) | (0x8000 if (k, l) in flatly[1] else 0) | (0x2000 if (k, l) in flatly[0] else 0))
        for _, _, hole, at, n in rr:
            rgb_ += struct.pack("<HB", n, int(hole)); tri += n - 2
            for e in range(at, at + n):
                w = keepE[e]; tri += 2 * int(w); edb += struct.pack("<hhHBBB", int(np.clip(round((E[e, 2] - X0) * 10), -32767, 32767)), int(np.clip(round((E[e, 3] - Y0) * 10), -32767, 32767)), u16((free[e] - z0) * 10), int(255 * min(1, max(0, s0[e]))), int(255 * min(1, max(0, s1[e]))), (1 if w else 0) | (2 if party[e] else 0) | (4 if hidden[2][e] else 0) | (8 if hidden[1][e] else 0) | (16 if hidden[0][e] else 0))
say("buildings", NB, "kinds", dict(cnt), "triangles", tri, "bytes", len(hd), len(lvb), len(rgb_), len(edb))
def pack(raw, st):
    a = np.frombuffer(bytes(raw), np.uint8).reshape(-1, st).T; return zlib.compress(np.diff(a, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
with open(f"{OUT}/skyline.pak", "wb") as f:
    f.write(b"SKY1"); 
    for raw, st in ((hd, 20), (lvb, 6), (rgb_, 3), (edb, 9)): z = pack(raw, st); f.write(struct.pack("<III", len(raw), st, len(z))); f.write(z)
    raw = b"".join(struct.pack("<IBBBB", b, *t, 0) for b, t in sorted(TONE.items())) or bytes(8); z = pack(raw, 8); f.write(struct.pack("<III", len(raw), 8, len(z))); f.write(z); say("tones", len(TONE))
np.savez_compressed(f"{RAW}/ras.npz", z=R2.z, g=R2.g); say("written", os.path.getsize(f"{OUT}/skyline.pak"))
