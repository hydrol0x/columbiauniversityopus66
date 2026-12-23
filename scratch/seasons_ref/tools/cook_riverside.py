#!/usr/bin/env python3
"""Cook Riverside Park (W 108th - W 125th, Riverside Drive to the Hudson) from open data.

  cook_riverside.py CACHEDIR OSM.json [OUTDIR]        (OUTDIR defaults to assets/world)
Writes riverside.json (vector layers, local frame, see "_doc" in the file) and riverside_z.bin
(2 m bare-earth grid: float32 x0,y0,step; int32 w,h; float32 heights, rows south to north).

Sources, all public and keyless: NYC Open Data planimetrics, Parks trees/monuments (Socrata), the 2017
NYC topobathymetric classified lidar (six LAZ tiles read by HTTP range out of the published zip), and
the OpenStreetMap extract fetch_geodata.py already saves. Layers are requested with intersects(), not
within_box(): within_box() silently drops any polygon that leaves the box, which is how Riverside Drive,
the Henry Hudson Parkway and the whole park path network came to be missing from ground.bin.
Needs: numpy scipy shapely>=2 pyproj requests laspy lazrs.
"""
import sys, os, json, math, re, struct, time, zlib, collections
import numpy as np, requests, shapely
from shapely import STRtree
from shapely.geometry import shape, box, Polygon, LineString, Point
from shapely.ops import unary_union, linemerge
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import (gaussian_filter, maximum_filter, median_filter, map_coordinates, distance_transform_edt,
                           binary_opening, binary_closing, uniform_filter, label)
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import ll2loc, sp2loc, FT
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE, OSMF = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "assets", "world")
os.makedirs(CACHE + "/laz", exist_ok=True)
BB = box(-640, -700, -300, 700); T0 = time.time()
def say(*a): print("%6.1f" % (time.time() - T0), *a, flush=True)
S = requests.Session(); S.headers["User-Agent"] = "campus-recreation/1.0"

# ================================================================= download (skipped when cached)
SOC = dict(sidewalk="52n9-sdep", monuments="6rrm-vxj9", railline="anc7-97cy", openother="b7j8-z8a7", railstruct="dwer-xbgx",
           median="ees7-4ufv", trees="hn5i-inap", roadbed="i36f-5ih7", boardwalk="p9cw-7gsv", hydro="pjs3-c3z5",
           transpstruct="r9cu-9r7b", retaining="s2pi-ccum", openpark="y6ja-fw4f", structures="n8q6-i44s", buildings="5zhs-2jue")
def socrata(nm):
    p = f"{CACHE}/{nm}.geojson"
    if os.path.exists(p): return
    s, w, n, e = 40.7995, -73.9760, 40.8180, -73.9590
    cols = S.get(f"https://data.cityofnewyork.us/api/views/{SOC[nm]}/columns.json", timeout=60).json()
    g = [c["fieldName"] for c in cols if c["dataTypeName"] in ("point", "location", "multipolygon", "multilinestring", "polygon", "line")][0]
    q = (f"within_box({g},{n},{w},{s},{e})" if nm in ("trees", "monuments") else
         f"intersects({g},'POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))')")
    F = []
    while True:
        r = S.get(f"https://data.cityofnewyork.us/resource/{SOC[nm]}.geojson", timeout=120,
                  params={"$where": q, "$limit": 5000, "$offset": len(F), "$order": ":id"}); r.raise_for_status()
        f = r.json()["features"]; F += f; time.sleep(.5)
        if len(f) < 5000: break
    json.dump({"type": "FeatureCollection", "features": F}, open(p, "w")); say("fetched", nm, len(F))
LAZURL = "https://data.cityofnewyork.us/api/views/7sc8-jtbz/files/dfe8b336-0307-4235-b00e-2742d8ac552a?filename=TopoBathymetric_Classified_LAZ.zip"
TILES = ["992232", "990232", "992235", "992230", "995235", "990230"]
def rng(a, b):
    for k in range(5):
        r = S.get(LAZURL, headers={"Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"}, timeout=120)
        if r.status_code == 206: return r.content, int(r.headers["Content-Range"].split("/")[1])
        time.sleep(3 + 3 * k)
    raise SystemExit(f"lidar range read: HTTP {r.status_code}")
def lidar_tiles():
    need = [t for t in TILES if not os.path.exists(f"{CACHE}/laz/{t}.laz")]
    if not need: return
    _, n = rng(0, 9); t, _ = rng(n - 70000, n - 1); i = t.rfind(b"PK\x05\x06"); sz, off = struct.unpack("<II", t[i + 12:i + 20]); j = t.rfind(b"PK\x06\x06")
    if j >= 0: sz, off = struct.unpack("<QQ", t[j + 40:j + 56])
    cd, _ = rng(off, off + sz - 1); p = 0; L = {}
    while cd[p:p + 4] == b"PK\x01\x02":
        m, = struct.unpack("<H", cd[p + 10:p + 12]); c, u = struct.unpack("<II", cd[p + 20:p + 28]); nl, el, cl = struct.unpack("<HHH", cd[p + 28:p + 34]); lo, = struct.unpack("<I", cd[p + 42:p + 46]); ex = cd[p + 46 + nl:p + 46 + nl + el]; q = 0
        while q + 4 <= len(ex):
            h, l = struct.unpack("<HH", ex[q:q + 4])
            if h == 1:
                v = list(struct.unpack(f"<{l // 8}Q", ex[q + 4:q + 4 + l // 8 * 8]))
                if u == 0xffffffff: u = v.pop(0)
                if c == 0xffffffff: c = v.pop(0)
                if lo == 0xffffffff: lo = v.pop(0)
            q += 4 + l
        L[cd[p + 46:p + 46 + nl].decode().split("/")[-1][:-4]] = (m, c, lo); p += 46 + nl + el + cl
    for nm in need:
        m, c, lo = L[nm]; h, _ = rng(lo, lo + 29); nl, el = struct.unpack("<HH", h[26:30]); a = st = lo + 30 + nl + el; d = zlib.decompressobj(-15) if m == 8 else None
        with open(f"{CACHE}/laz/{nm}.part", "wb") as f:
            while a < st + c:
                b = min(st + c, a + (8 << 20)) - 1; x, _ = rng(a, b); f.write(d.decompress(x) if d else x); a = b + 1
        os.rename(f"{CACHE}/laz/{nm}.part", f"{CACHE}/laz/{nm}.laz"); say("fetched lidar", nm)
for nm in SOC: socrata(nm)
def points():
    p = f"{CACHE}/pts.npy"
    if not os.path.exists(p):
        import laspy
        lidar_tiles(); O = []
        for n in TILES:
            with laspy.open(f"{CACHE}/laz/{n}.laz") as l:
                for c in l.chunk_iterator(3000000):
                    x, y = sp2loc(np.asarray(c.x), np.asarray(c.y)); m = (x > -665) & (x < -275) & (y > -725) & (y < 725)
                    O.append(np.stack([x[m], y[m], np.asarray(c.z)[m] * FT, np.asarray(c.classification)[m]], 1).astype(np.float32))
        np.save(p, np.concatenate(O))
    return np.load(p, mmap_mode="r")

# ================================================================= heights
A = points(); X, Y, ZP, CL = (np.array(A[:, k]) for k in range(4)); GX, GY, GS = -660., -720., .5
if not os.path.exists(CACHE + "/dem05.npy"):
    g = np.array(A[CL == 2][:, :3], np.float64); k = ((g[:, 1] + 725) // .5).astype(int) * 2000 + ((g[:, 0] + 665) // .5).astype(int); o = np.lexsort((g[:, 2], k)); g = g[o]
    u, s, c = np.unique(k[o], return_index=True, return_counts=True); g = g[s + c // 2]; L = LinearNDInterpolator(g[:, :2], g[:, 2]); ys = np.arange(-720, 720.01, .5); xs = np.arange(-660, -279.9, .5)
    np.save(CACHE + "/dem05.npy", np.concatenate([L(*np.meshgrid(xs, ys[i:i + 200])) for i in range(0, len(ys), 200)]).astype(np.float32))
DEM = np.load(CACHE + "/dem05.npy"); IY, IX = np.indices(DEM.shape); CX, CY = GX + IX * GS, GY + IY * GS
nan = np.isnan(DEM); idx = distance_transform_edt(nan, return_distances=False, return_indices=True); DEMF = DEM[tuple(idx)]
def zat(x, y, G=DEMF): return map_coordinates(G, [(np.atleast_1d(y) - GY) / GS, (np.atleast_1d(x) - GX) / GS], order=1, mode="nearest")
HAG = ZP - zat(X, Y); say("lidar", len(X), "points")
D = np.full(DEM.shape, -99, np.float32); m = (CL != 7) & (ZP < 200) & (HAG < 45); i, j = np.round((Y[m] - GY) / GS).astype(int), np.round((X[m] - GX) / GS).astype(int); k = (i >= 0) & (i < DEM.shape[0]) & (j >= 0) & (j < DEM.shape[1])
np.maximum.at(D, (i[k], j[k]), ZP[m][k]); CHM = median_filter(np.clip(np.where(D > -50, D - DEMF, 0), 0, 45), 3)      # canopy height

# ================================================================= vectors in the local frame
def loc(g): return shapely.transform(shapely.force_2d(g), lambda c: np.stack(ll2loc(c[:, 0], c[:, 1]), 1))
def layer(n): return [(loc(shape(f["geometry"])), f["properties"]) for f in json.load(open(f"{CACHE}/{n}.geojson"))["features"] if f["geometry"]]
def polys(g, a=.5): return [] if g.is_empty else [g] if g.geom_type == "Polygon" and g.area > a else [q for p in getattr(g, "geoms", []) for q in polys(p, a)]
def lines(g): return [g] if g.geom_type == "LineString" else [q for p in getattr(g, "geoms", []) for q in lines(p)]
def merged(g):
    g = unary_union(g) if isinstance(g, list) else g; return lines(linemerge(g)) if g.geom_type == "MultiLineString" else lines(g)
def r2(v): return round(float(v), 2)
def pl(c): return [[r2(a), r2(b)] for a, b in np.asarray(c)[:, :2]]
def ringset(p, tol=.06):
    p = p.simplify(tol); return [pl(p.exterior.coords)[:-1]] + [pl(r.coords)[:-1] for r in p.interiors if Polygon(r).area > .3]
def code(p): return str(p.get("sub_code") or p.get("sub_featur") or "")
OSM = json.load(open(OSMF))["elements"]
def way(w):
    c = [ll2loc(g["lon"], g["lat"]) for g in w.get("geometry") or [] if g]; return c if len(c) > 1 else None
W = [(e, way(e), e.get("tags") or {}) for e in OSM if e["type"] == "way"]; W = [w for w in W if w[1] and w[2] and LineString(w[1]).intersects(BB)]
NODES = [(*ll2loc(e["lon"], e["lat"]), e["tags"], e["id"]) for e in OSM if e["type"] == "node" and e.get("tags")]; NODES = [n for n in NODES if -640 < n[0] < -300 and -700 < n[1] < 700]
doc = {}; R = {"_doc": doc}
water = unary_union([g.buffer(0) for g, p in layer("hydro")]).intersection(box(-700, -760, -280, 760))
RB = [(g.buffer(0), p) for g, p in layer("roadbed") if g.intersects(BB)]; road = unary_union([g for g, _ in RB])
MED = [(g.buffer(0), p) for g, p in layer("median") if g.intersects(BB) and g.buffer(0).intersection(BB).area > 2]; med = unary_union([g for g, _ in MED])
SW = [(g.buffer(0), p) for g, p in layer("sidewalk") if g.intersects(BB)]; bw = unary_union([g.buffer(0) for g, _ in layer("boardwalk")])
BL = [(g.buffer(0), p) for g, p in layer("buildings") if g.intersects(BB)]; bld = unary_union([g for g, _ in BL])

# ---- what ground.bin already has, so the rest can be listed as missing
d = open(os.path.join(HERE, "..", "assets", "world", "ground.bin"), "rb").read(); n, = struct.unpack_from("<i", d, 0); o = 4; have = []
for _ in range(n):
    k = d[o]; nm = d[o + 1:o + 1 + k].decode(); o += 1 + k; t, = struct.unpack_from("<i", d, o); o += 4; T = np.frombuffer(d, np.float32, t * 9, o).reshape(-1, 3, 3).astype(float); o += t * 36
    if nm in ("road", "sidewalk", "curb", "brick", "median", "parkpath", "paint", "crosswalk"):
        c = T.mean(1); T = T[(c[:, 0] > -660) & (c[:, 0] < -280) & (abs(c[:, 1]) < 720)]; P = shapely.polygons(T[:, :, :2]); P = P[shapely.is_valid(P) & (shapely.area(P) > 1e-4)]; have += list(shapely.set_precision(P, 1e-3))
have = shapely.union_all(have).buffer(.03)
def lacking(g): return unary_union(polys(g.intersection(BB).difference(have).buffer(-.12).buffer(.12), 1.5))
HHP = [g for g, _ in RB if g.intersects(box(-565, -650, -505, 480)) and g.intersection(box(-565, -700, -488, 700)).area > .8 * g.intersection(BB).area]
hhp = unary_union(HHP); streets = unary_union([g for g, _ in RB if not any(g is q for q in HHP)])
missing = []
missing += [{"mat": "road", "rings": ringset(p)} for p in polys(lacking(streets).difference(med).buffer(-.4).buffer(.4), 6)]
parkwalk = [g for g, p in SW if g.intersects(box(-520, -700, -345, 700)) and g.centroid.x < -345 and not g.equals(BB)]
rsdwest = [g for g in parkwalk if 2000 < g.intersection(BB).area < 2300 and g.bounds[1] > 200 and g.centroid.x < -385]      # curb walk of the west branch
streetwalk = unary_union([g for g, p in SW if not any(g is q for q in parkwalk)] + rsdwest)
walkgap = polys(lacking(streetwalk).difference(road), 2)
isl = [(g, p) for g, p in MED if g.intersection(BB).centroid.x > -460]
for g, p in isl:
    pk = code(p) == "360020" or code(p) == "360060"
    for q in polys(g.intersection(BB).difference(have) if g.intersection(have).area < .3 * g.area else lacking(g), 2):
        c = q.centroid; tri = g.intersects(box(-326, 522, -314, 541)); mid116 = -108 < c.y < -100 and c.x > -320      # read off the aerial: mulched triangle; raised W 116th median
        if pk or tri or mid116: missing.append({"mat": "island", "top": "planted" if pk or tri else "paved", "rings": ringset(q)})
        else: missing.append({"mat": "road", "top": "hatch", "rings": ringset(q)})
R["missing"] = missing; doc["missing"] = "street surfaces absent from ground.bin: Riverside Drive south of 120th, its west branch past Grant's Tomb, their kerb walk and islands. top: planted (kerbed bed, grass/shrubs) or paved (raised). road with top=hatch is a flush painted buffer (white edge lines and diagonal bars, flexible posts on the west branch), NOT a kerbed island; surf: paving of a sidewalk piece from the nearest OSM way"

# ---- park paths, split by surface with the nearest OpenStreetMap way
net = unary_union([g for g in parkwalk if not any(g is q for q in rsdwest)]).intersection(BB).difference(unary_union([road, bld]))
tomb = unary_union([g.buffer(0) for g, p in layer("openother") if g.intersects(box(-400, 410, -340, 490)) and g.area > 1500])
SURF = dict(paving_stones="hex", asphalt="asphalt", concrete="concrete", sett="sett", dirt="dirt", unhewn_cobblestone="cobble", unpaved="dirt")
seg, mat = [], []
for e, c, t in W:
    if t.get("highway") in ("footway", "path", "pedestrian", "cycleway", "steps") and t.get("surface") in SURF and c[0] != c[-1] and t.get("footway") != "crossing":
        seg.append(LineString(c)); mat.append(SURF[t["surface"]])
tr = STRtree(seg)
paths = collections.defaultdict(list)       # mapped plazas first (the stone forecourt of Grant's Tomb), then nearest way for the rest
plz = unary_union([Polygon(c).buffer(.5) for e, c, t in W if t.get("highway") == "pedestrian" and t.get("surface") == "rock" and c[0] == c[-1]]); paths["granite"] += polys(net.intersection(plz))
def split(p):
    x0, y0, x1, y1 = p.bounds; q = 1.0; gx, gy = np.meshgrid(np.arange(x0, x1 + q, q), np.arange(y0, y1 + q, q)); cells = shapely.box(gx - q / 2, gy - q / 2, gx + q / 2, gy + q / 2).ravel(); shapely.prepare(p)
    cells = cells[shapely.intersects(p, cells)]; near = tr.nearest(shapely.centroid(cells)); M = np.array([mat[a] for a in near], object)
    return {m_: polys(shapely.union_all(cells[M == m_]).intersection(p), .4) for m_ in sorted(set(M))}
for p in polys(net.difference(plz)):
    for m_, v in split(p).items(): paths[m_] += v
for k in list(paths):                      # give slivers of the wrong surface back to their neighbour
    big = [q for q in paths[k] if q.area > 12]; small = [q for q in paths[k] if q.area <= 12]; paths[k] = big
    for q in small:
        to = max((z for z in paths if z != k and paths[z]), key=lambda z: q.buffer(.05).intersection(unary_union(paths[z])).area, default=k); paths[to].append(q)
paths["asphalt"] += polys(bw.intersection(BB).difference(road))
P = []
for k, v in paths.items(): P += [{"mat": k, "rings": ringset(q)} for q in polys(unary_union([q.buffer(.01) for q in v]), 1)]
overlook = [Polygon(r) for p in polys(net) for r in p.interiors if Polygon(r).contains(Point(-482, -100))]; face = box(-500, -140, -491.6, -60).union(box(-500, -115.8, -488.2, -84.9))      # west of the arcade wall line (retaining layer)
P += [{"mat": "gravel", "name": "116th St overlook terrace", "rings": ringset(z)} for q in overlook for z in polys(q.difference(net).difference(face), 5)] + [{"mat": "concrete", "name": "116th St arcade forecourt", "rings": ringset(z)} for q in overlook for z in polys(q.difference(net).intersection(face), 1)]
P += [{"mat": "granite", "name": "Grant's Tomb terrace", "rings": ringset(q)} for q in polys(tomb.difference(bld))]
dirt = [LineString(c) for e, c, t in W if t.get("surface") == "dirt" and t.get("highway")]
for g in dirt: P += [{"mat": "dirt", "name": "Forever Wild trail", "rings": ringset(q)} for q in polys(g.buffer(.75, cap_style="flat").intersection(BB).difference(net), 2)]
R["paths"] = P; missing += [{"mat": "sidewalk", "surf": m_, "rings": ringset(q)} for p in walkgap for m_, v in split(p).items() for q in v if q.area > 1]; allpath = unary_union([net, bw, tomb] + overlook + [g.buffer(.75) for g in dirt]); say("paths", collections.Counter(p["mat"] for p in P), round(net.area + bw.intersection(BB).area), "m2")
doc["paths"] = "polygons {mat, rings:[outer, hole...]}. hex = hexagonal asphalt pavers. Extents from the city planimetrics, surface from the nearest OpenStreetMap way"

# ---- retaining walls with ground heights on both sides and the parapet from lidar
tree2 = cKDTree(np.c_[X, Y][(CL != 7) & (HAG > -8) & (HAG < 12)]); ZW = ZP[(CL != 7) & (HAG > -8) & (HAG < 12)]
walls = []
for g, p in layer("retaining"):
    for l in merged(g.intersection(BB)):
        if l.length < 6 or l.centroid.x > -340: continue
        n = max(2, int(l.length / 5) + 1); s = sorted(set(np.linspace(0, l.length, n).round(2)) | {round(l.project(Point(c)), 2) for c in l.simplify(.15).coords}); q = np.array([l.interpolate(a).coords[0] for a in s]); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; nr = np.c_[-t[:, 1], t[:, 0]]
        side = [np.median([zat(*(q + sg * o_ * nr).T, G=DEMF) for o_ in (1., 1.5, 2., 2.5)], 0) for sg in (1, -1)]; hi, lo = np.maximum(*side), np.minimum(*side); left = np.median(side[0] - side[1]) > 0; pa = []
        for a, b in zip(q, hi):
            z = ZW[tree2.query_ball_point(a, 1.1)] - b; z = z[(z > .3) & (z < 1.5)]; pa.append(np.percentile(z, 90) if len(z) >= 4 else np.nan)
        pm = np.nanmedian(pa) if np.isfinite(pa).sum() > len(pa) * .4 else 0
        walls.append({"kind": "retaining", "p": pl(q), "top": [r2(v) for v in hi], "bot": [r2(v) for v in lo], "para": r2(pm), "up": "L" if left else "R", "t": .6})
R["walls"] = walls; say("walls", len(walls), [(round(LineString(w["p"]).length), round(np.median(np.array(w["top"]) - w["bot"]), 1), w["para"]) for w in walls])
doc["walls"] = "p vertices with top = ground on the upper side, bot = ground on the lower side (NAVD88 m), para = parapet height above top (0 = none seen), up = which side of p is high, t thickness (assumed)"

# ---- steps
steps = []
for e, c, t in W:
    if t.get("highway") != "steps": continue
    l = LineString(c).intersection(BB)
    if l.is_empty or l.length < 1 or l.geom_type != "LineString": continue
    c = np.array(l.coords); z = zat(c[:, 0], c[:, 1]); a, b = zat(*c[0])[0], zat(*c[-1])[0]
    if a > b: c = c[::-1]; a, b = b, a
    w = 0; mid = l.interpolate(.5, normalized=True); dx, dy = c[-1] - c[0]; L_ = math.hypot(dx, dy) or 1; ch = LineString([(mid.x - dy / L_ * 5, mid.y + dx / L_ * 5), (mid.x + dy / L_ * 5, mid.y - dx / L_ * 5)]).intersection(net)
    for q in lines(ch): w = max(w, q.length if q.distance(mid) < .3 else 0)
    rise = b - a; n = int(t["step_count"]) if t.get("step_count", "").isdigit() and int(t["step_count"]) else max(2, round(rise / .155))
    steps.append({"p": pl(c), "w": r2(w if 1 < w < 7 else 2.4), "n": n, "z0": r2(a), "z1": r2(b), "src": ("osm count" if t.get("step_count", "0") != "0" else "count from rise") + ("" if 1 < w < 7 else ", width assumed"), **({"rail": 1} if t.get("handrail") == "yes" else {})})
R["stairs"] = steps; say("stairs", len(steps)); doc["stairs"] = "p runs bottom to top, w width, n risers, z0/z1 ground at the ends. Long flights include landings: riser*n may be less than z1-z0 where part of the way is ramped"

# ---- parkway
def edges(g, y): 
    q = g.intersection(LineString([(-640, y), (-300, y)])); L_ = [(a.bounds[0], a.bounds[2]) for a in lines(q)]; return sorted(L_)
sb, nb = sorted(sorted(HHP, key=lambda g: -g.area)[:2], key=lambda g: g.intersection(BB).centroid.x)      # southbound runs beside the river
rest = [g for g in HHP if g is not nb and g is not sb]; ramp = [g for g in rest if g.area > 2000]; layby = [g for g in rest if g.area <= 2000]
def carriage(e_, ids, nm, dr, lanes, **k):
    cl = merged([q for q in (LineString(c).intersection(BB) for e, c, t in W if e["id"] in ids) if not q.is_empty]); sg = -1 if dr == "S" else 1; cl = [pl(x.simplify(.1).coords) for x in cl]; return {"name": nm, "dir": dr, "lanes": lanes, "center": [c if (c[-1][1] - c[0][1]) * sg > 0 else c[::-1] for c in cl], "polys": [ringset(q) for g in e_ for q in polys(g.intersection(BB))], **k}
R["parkway"] = [carriage([sb], (22941409, 1499616919), "Henry Hudson Parkway southbound", "S", 3, mph=50), carriage([nb], (46563135, 8608691, 968394732), "Henry Hudson Parkway northbound", "N", 3, mph=50), carriage(ramp, (5669370,), "exit ramp to W 125th St", "N", 2)]
R["parkway"] += [{"name": "parkway median", "dir": "", "lanes": 0, "polys": [ringset(q) for g, p in MED if code(p) == "360060" or g.centroid.x < -500 for q in polys(g.intersection(BB))]}, {"name": "layby", "dir": "S", "lanes": 0, "polys": [ringset(q) for g in layby for q in polys(g.intersection(BB))]}]
rails = collections.defaultdict(list)
for y in np.arange(-699, 700, 3.):
    s, n_, r_ = edges(sb, y), edges(nb, y), [e for g in ramp for e in edges(g, y)]
    if s: rails["sb_west"].append((s[0][0] - .55, y))
    if n_: rails["nb_west"].append((n_[0][0] - 1.0, y))
    if n_ and y > 95 and (not r_ or r_[0][0] - n_[-1][1] > 1.6): rails["nb_east"].append((n_[-1][1] + .55, y))
    if r_: rails["ramp_east"].append((r_[-1][1] + .55, y)); (rails["ramp_west"].append((r_[0][0] - .55, y)) if n_ and r_[0][0] - n_[-1][1] > 3 else 0)
G_ = []; WHY = dict(sb_west="2024 photos", nb_west="2012 HAER photo, aerial", nb_east="lidar y>200, aerial", ramp_east="aerial", ramp_west="aerial")
for k, v in rails.items():
    run = []
    for q in v + [None]:
        if q and (not run or (q[1] - run[-1][1] < 7 and abs(q[0] - run[-1][0]) < 2.5)): run.append(q); continue
        if len(run) > 4:
            for jersey in (0, 1):               # a cast concrete wall takes over from the W-beam at the north end of Cherry Walk
                r_ = [z for z in run if (k == "sb_west" and z[1] > 602) == bool(jersey)]
                if len(r_) > 1: G_.append({"side": k, "kind": "relief_wall" if jersey else "wbeam", "h": 1.1 if jersey else .72, "p": pl(LineString(r_).simplify(.12).coords), "src": WHY[k]})
        run = [q] if q else []
R["guardrails"] = G_; doc["guardrails"] = "wbeam = galvanised W-beam on block-out posts about 1.9 m apart; relief_wall = tan-brown cast concrete panels with fish/wave reliefs, black pipe rail on top (2024 photos). Offsets from the surveyed carriageway edge are assumed. The east edge of the southbound side has only a concrete kerb"
say("parkway", [round(g.intersection(BB).area) for g in (sb, nb, *ramp)], "guardrails", len(G_))
Q = (X > -566) & (X < -489) & (HAG > 6.5) & (HAG < 11) & (CL != 7) & (abs(Y) < 700); px, py, pz = X[Q], Y[Q], HAG[Q]; i, j = ((py + 702) / .4).astype(int), ((px + 570) / .4).astype(int); O_ = np.zeros((3520, 215), np.float32); O_[i, j] = 1
ok = (O_ > 0) & (uniform_filter(O_, 21) * 441 < 26) & (uniform_filter(O_, (7, 11)) * 77 >= 2); lab, n = label(uniform_filter(ok.astype(np.float32), 5) > 0); lb = lab[i, j] * ok[i, j]; poles = []; cw_ = unary_union([sb, nb, *ramp])
for k in range(1, n + 1):
    q = np.c_[px, py, pz][lb == k]
    if len(q) < 8 or np.ptp(q[:, 1]) > 3 or not 8.2 < q[:, 2].max() < 10.8 or not 1.2 < np.ptp(q[:, 0]) < 8: continue
    y, a, b = float(np.median(q[:, 1])), float(q[:, 0].min()), float(q[:, 0].max()); s, n_ = edges(sb, y), edges(nb, y); mid = (s[-1][1] + n_[0][0]) / 2 if s and n_ else -999
    if y < 60 and abs((a + b) / 2 - mid) < 4: poles.append({"x": r2(mid), "y": r2(y), "h": r2(q[:, 2].max()), "arms": "both" if a < mid - 1 and b > mid + 1 else "west" if a < mid - 1 else "east", "src": "lidar"}); continue
    out_ = [cw_.distance(Point(v, y)) if not cw_.contains(Point(v, y)) else -cw_.boundary.distance(Point(v, y)) for v in (a, b)]; w_ = out_[0] > out_[1]; poles.append({"x": r2(a if w_ else b), "y": r2(y), "h": r2(q[:, 2].max()), "arms": "east" if w_ else "west", "src": "lidar"})
for yy in np.arange(-688 + 29.2, 40, 29.2):      # the median row is regular; fill the ones hidden by tree crowns
    if all(abs(q["y"] - yy) > 13 for q in poles if q["y"] < 60): s, n_ = edges(sb, yy), edges(nb, yy); poles.append({"x": r2((s[-1][1] + n_[0][0]) / 2), "y": r2(yy), "h": 10.0, "arms": "both", "src": "inferred"})
poles.sort(key=lambda q: q["y"]); poles = [q for k, q in enumerate(poles) if not (k and q["y"] - poles[k - 1]["y"] < 3 and abs(q["x"] - poles[k - 1]["x"]) < 3 and not poles[k - 1].update(arms="both"))]; R["parkway_lamps"] = poles; doc["parkway_lamps"] = "steel cobra-head poles, about 10 m, on a concrete footing; median row every 29 m south of y 60, single-arm poles beside each carriageway north of it"; say("parkway lamps", collections.Counter(q["src"] for q in poles))
doc["parkway"] = "carriageway polygons plus OSM centrelines (in the direction of travel)"

# ---- railway
rl = [(g, code(p)) for g, p in layer("railline")]; port = [g for g, p in layer("transpstruct") if g.intersects(box(-530, 500, -490, 530))]
R["rail"] = {"open_tracks": [pl(l.simplify(.08).coords) for g, c in rl if c != "240010" for l in lines(g.intersection(BB)) if l.length > 5], "tunnel_tracks": [pl(l.simplify(.2).coords) for g, c in rl if c == "240010" for l in lines(g.intersection(BB)) if l.length > 5],
             "portal": [ringset(q) for g in port for q in polys(g)], "grates": [ringset(q) for g, p in layer("railstruct") if g.intersects(BB) and code(p) == "247000" for q in polys(g.intersection(BB), 2)]}
R["rail"]["grates"] = [g for g in R["rail"]["grates"] if -515 < g[0][0][0] < -430]
doc["rail"] = "standard gauge, two tracks. Open cut north of the portal, tunnel roof carries the lower park south of it. grates: steel ventilation gratings on a low concrete kerb"

# ---- courts, playgrounds, fences, other areas
KIND = {"491010": "basketball", "491020": "basketball_half", "491030": "handball", "491060": "tennis"}
def rect(g):
    q = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = q[1] - q[0], q[2] - q[1]; a, b = (a, b) if np.hypot(*a) > np.hypot(*b) else (b, a); return q, r2(math.degrees(math.atan2(a[1], a[0])) % 180), r2(np.hypot(*a)), r2(np.hypot(*b))
courts = []
for g, p in layer("openpark"):
    if code(p) in KIND and g.intersects(BB) and g.centroid.x < -430: q, yaw, a, b = rect(g); courts.append({"kind": KIND[code(p)], "p": pl(q), "yaw": yaw, "l": a, "w": b, "z": r2(np.median(zat(*np.array(g.buffer(0).representative_point().coords).T)))})
for e, c, t in W:
    if t.get("sport") == "pickleball": q, yaw, a, b = rect(Polygon(c)); courts.append({"kind": "pickleball", "p": pl(q), "yaw": yaw, "l": a, "w": b, "z": r2(zat(*q.mean(0))[0])})
    if t.get("leisure") == "skate_park": R["skatepark"] = {"name": t["name"], "mat": "concrete", "rings": [pl(c)[:-1]], "bowl": {"c": [-473, -628], "r": [9, 12], "deep_c": [-472, -632], "deep_r": 3.5}, "note": "pale new concrete street plaza y -700..-644, oval bowl north of it (bowl outline read off the aerial, +-1 m)"}
R["courts"] = courts
R["playgrounds"] = [{"name": re.sub(r"[()]|Children's Play Area", "", t["name"]).strip(), "rings": [pl(c)[:-1]], "z": r2(zat(*Polygon(c).centroid.coords[0])[0])} for e, c, t in W if t.get("leisure") == "playground"]
R["areas"] = [{"kind": "goat paddock" if t.get("landuse") == "animal_keeping" else "pollinator garden", "rings": [pl(c)[:-1]]} for e, c, t in W if t.get("landuse") == "animal_keeping" or t.get("leisure") == "garden" and c[0][0] < -330]
F_ = [{"kind": "chainlink" if t.get("sport") == "tennis" else "iron", "h": 3.0 if t.get("sport") == "tennis" else 1.2, "p": pl(LineString(c).intersection(BB).simplify(.1).coords), "src": "osm"} for e, c, t in W if t.get("barrier") == "fence" and LineString(c).intersection(BB).geom_type == "LineString"]
if R["rail"]["portal"]:                    # the open cut is fenced along both rims
    for w in walls:
        if w["p"][0][0] < -495 and max(q[1] for q in w["p"]) > 500: F_.append({"kind": "chainlink", "h": 1.8, "p": w["p"], "src": "inferred"})
def westside(g, y0, y1, off):               # polyline along the west edge of a north-south strip
    v = [(edges(g, y)[0][0] - off, y) for y in np.arange(y0, y1, 2.) if edges(g, y)]; out, run = [], []
    for q in v + [None]:
        if q and (not run or (q[1] - run[-1][1] < 5 and abs(q[0] - run[-1][0]) < 2.5)): run.append(q); continue
        if len(run) > 3: out.append(pl(LineString(run).simplify(.12).coords))
        run = [q] if q else []
    return out
F_ += [{"kind": "pipe", "h": 1.1, "p": l, "src": "photo 2024"} for l in westside(bw, 462, 700, .25)]
F_ += [{"kind": "picket", "h": 1.1, "p": l, "src": "photo 2024"} for a, b in ((352, 430), (466, 576), (586, 700)) for l in westside(unary_union(rsdwest), a, b, .3)]
F_ += [{"kind": "picket", "h": 1.1, "p": l, "src": "photo 2012"} for l in westside(net.intersection(box(-460, 428, -432, 500)), 430, 500, .3)] + [{"kind": "picket", "h": 1.1, "p": l, "src": "inferred"} for l in westside(net.intersection(box(-460, 500, -440, 584)), 500, 584, .3)]
for q in polys(net.intersection(box(-349.6, 100, -338.6, 222)), 8):      # low two-rail fences down both sides of the walks crossing the grass strip
    x0, y0, x1, y1 = q.bounds
    if x1 - x0 > 6 and y1 - y0 < 8: F_ += [{"kind": "rail2", "h": .85, "p": pl([(x0, v), (x1 - .8, v)]), "src": "photo 2024"} for v in (y0 - .15, y1 + .15)]
F_ += [{"kind": "picket", "h": 1.1, "p": w["p"], "src": "inferred"} for w in walls if w["para"] == 0 and w["p"][0][0] < -455]
R["fences"] = F_; doc["fences"] = "picket = black iron pickets through two rails, h 1.1; pipe = black round-tube post and four rails on a concrete kerb; rail2 = low black posts with two rails round the grass panels; chainlink = court cage or railway cut. src: osm mapped line (kind/height inferred), photo (seen, line taken from the path edge), inferred (same detail assumed to continue)"; doc["courts"] = "p corners, l x w metres, yaw = long axis in degrees; handball courts have one wall"
blk = unary_union([Polygon(c["p"]) for c in courts] + [Polygon(p["rings"][0]) for p in R["playgrounds"]] + ([Polygon(R["skatepark"]["rings"][0])] if "skatepark" in R else []))

# ---- shore: water line and riprap belt between it and the first flat ground
shore = [l for l in lines(water.boundary.intersection(BB)) if l.length > 20 and l.centroid.x < -500]; shore = merged(shore)
band = unary_union([l.buffer(9) for l in shore]).difference(water); inner = []
for l in shore:
    for a in np.arange(0, l.length, 2.):
        q = l.interpolate(a); pr = zat(q.x + np.arange(0, 9, .5), np.full(18, q.y)); gsl = np.convolve(np.diff(pr) / .5, np.ones(3) / 3, "same"); u = np.nonzero((gsl < .16) & (pr[:-1] > 1.2))[0]; inner.append((q.x + (u[0] * .5 if len(u) else 5.), q.y))
inner = np.array(sorted(inner, key=lambda q: q[1])); inner[:, 0] = median_filter(inner[:, 0], 11); rip = Polygon(list(map(tuple, inner)) + [(-600, inner[-1, 1]), (-600, inner[0, 1])]).buffer(0).difference(unary_union([water, allpath, hhp]))
R["shore"] = {"line": [pl(l.simplify(.15).coords) for l in shore], "riprap": [ringset(q, .15) for q in polys(rip, 5)], "z": 0.0}; doc["shore"] = "line = mean high-water edge of the planimetric hydrography; riprap = quarried blocks 0.5-1.5 m between it and the first flat ground in the lidar"
say("riprap width", np.percentile(inner[:, 0] - np.interp(inner[:, 1], *np.array(sorted([q[::-1] for l in shore for q in l.coords])).T), (10, 50, 90)).round(1))

# ---- open ground: woods where the slope is wooded, lawn elsewhere
bal = unary_union([LineString(l).buffer(2.6) for l in R["rail"]["open_tracks"]]).buffer(1.2).buffer(-1.2).intersection(BB).difference(unary_union([road] + port)); R["rail"]["ballast"] = [ringset(q) for q in polys(bal)]
free = BB.difference(unary_union([water, bal, road, bld, allpath, blk, rip, med, streetwalk])); free = free.intersection(unary_union([g.buffer(0) for g, p in layer("openpark") if str(p.get("feat_code") or "").startswith("498")] + [box(-575, -700, -480, 700)]))
sm = gaussian_filter(DEMF, 4); gy, gx = np.gradient(sm, GS); slope = np.hypot(gx, gy); can = gaussian_filter((CHM > 5).astype(np.float32), 8); wd = (gaussian_filter(slope, 6) > .15) & (can > .45); wd = binary_closing(binary_opening(wd, iterations=8), iterations=8) & (CX < -350) & (CX > -520)
lab, nl_ = label(wd); szs = np.bincount(lab.ravel()); wd &= szs[lab] > 1600
c_ = shapely.box(CX[::4, ::4] - 1.02, CY[::4, ::4] - 1.02, CX[::4, ::4] + 1.02, CY[::4, ::4] + 1.02)[wd[::4, ::4]]; wood = shapely.union_all(c_).buffer(2).simplify(1.2).buffer(-1.5)
R["woods"] = [{"rings": ringset(q, .15)} for q in polys(free.intersection(wood), 15)]; R["lawns"] = [{"rings": ringset(q, .15)} for q in polys(free.difference(wood).buffer(-.15).buffer(.15), 3)]
doc["woods"] = "unmown ground under trees on the slopes: leaf litter, bare soil and ivy, little grass"; doc["lawns"] = "remaining open ground: grass, worn to bare earth under the elms and beside the paths"; say("woods", round(free.intersection(wood).area), "lawns", round(free.difference(wood).area), "m2")

# ---- rock: OSM outcrop plus very steep natural ground away from walls and structures
sl1 = np.hypot(*np.gradient(gaussian_filter(DEMF, 1.2), GS)); near_w = unary_union([LineString(w["p"]).buffer(5) for w in walls] + [bld.buffer(4), blk.buffer(4), rip.buffer(4), water, hhp.buffer(3)] + [LineString(s["p"]).buffer(4) for s in steps] + [q.buffer(4) for q in port])
st = (sl1 > .95) & (CX < -345) & (CX > -500); lab, nl_ = label(binary_closing(st, iterations=2)); rocks = []
for k in range(1, nl_ + 1):
    m = lab == k
    if m.sum() < 20: continue
    q = shapely.union_all(shapely.box(CX[m] - .26, CY[m] - .26, CX[m] + .26, CY[m] + .26)).buffer(.6).buffer(-.3).difference(near_w).difference(net)
    rocks += [{"rings": ringset(z, .2), "z0": r2(DEMF[m].min()), "z1": r2(DEMF[m].max()), "src": "steep lidar ground"} for z in polys(q, 6)]
rocks += [{"rings": [pl(c)[:-1]], "z0": r2(zat(*np.array(c).T).min()), "z1": r2(zat(*np.array(c).T).max()), "src": "osm bare_rock"} for e, c, t in W if t.get("natural") == "bare_rock"]
R["rocks"] = rocks; say("rocks", len(rocks)); doc["rocks"] = "Manhattan schist. 'steep lidar ground' (> 43 degrees, not near a wall) is a candidate outcrop, not a surveyed one"

# ---- trees
trees, F0 = [], json.load(open(os.path.join(HERE, "..", "assets", "world", "features.json")))["trees"]; old = cKDTree([t[:2] for t in F0])
for f in json.load(open(CACHE + "/trees.geojson"))["features"]:
    p = f["properties"]; g = f.get("geometry") or p.get("location")
    if not g or p.get("tpstructure") in ("Retired", "Stump", "Stump - Uprooted", "Shaft") or p.get("tpcondition") == "Dead": continue
    x, y = ll2loc(*g["coordinates"][:2])
    if not (-640 < x < -300 and -700 < y < 700): continue
    i, j = int(round((y - GY) / GS)), int(round((x - GX) / GS)); h = float(np.percentile(CHM[max(0, i - 4):i + 5, max(0, j - 4):j + 5], 80)); sp = (p.get("genusspecies") or "").split(" - ")[-1].strip()
    trees.append([r2(x), r2(y), round(float(p.get("dbh") or 0)), sp or "Unknown", round(h, 1), 1 if old.query((x, y))[0] < .3 else 0, "nyc"])
G0 = gaussian_filter(CHM, 1.8); pk = (G0 == maximum_filter(G0, footprint=(np.hypot(*np.mgrid[-7:8, -7:8]) <= 7))) & (G0 > 8); i, j = np.nonzero(pk); c = np.c_[GX + j * GS, GY + i * GS]; hh = CHM[i, j]; o = np.argsort(-hh); c, hh = c[o], hh[o]
kt = cKDTree([t[:2] for t in trees]); sel = []; bad = unary_union([road.buffer(-3), net.buffer(-1), blk, bld.buffer(2), water, rip]); shapely.prepare(bad); dom = shapely.union_all([wood, box(-520, -700, -385, 700)]); shapely.prepare(dom)
for q, h in zip(c, hh):
    pt = Point(q)
    if h > 34 or not dom.contains(pt) or bad.contains(pt) or kt.query(q)[0] < 5.5 or any(math.hypot(q[0] - s[0], q[1] - s[1]) < 5 for s in sel): continue
    sel.append((*q, h))
trees += [[r2(x), r2(y), max(5, round(h * .85)), "Unknown woodland", round(float(h), 1), 0, "lidar"] for x, y, h in sel]
R["trees"] = trees; doc["trees"] = "[x, y, dbh inches, species, canopy height m, 1 if already in features.json, source]. nyc = Parks forestry point; lidar = crown peak on the wooded slope with no inventory point near it (position +-3 m, dbh guessed from height, species unknown)"
say("trees", collections.Counter(t[6] for t in trees), "already placed", sum(t[5] for t in trees))

# ---- benches: a seat-high strip of lidar returns, 1.9-2.3 m long, parallel to a path edge
edge = net.boundary; wl = unary_union([LineString(w["p"]) for w in walls]); res = .15; bx, by = -520, -705; w_, h_ = int(220 / res), int(1410 / res)
def ras(a, b):
    m = (X > bx) & (X < bx + 219.8) & (Y > by) & (Y < by + 1409.8) & (HAG > a) & (HAG < b) & (CL != 7); Q = np.zeros((h_, w_), np.float32); np.add.at(Q, (((Y[m] - by) / res).astype(int), ((X[m] - bx) / res).astype(int)), 1); return np.minimum(Q, 3)
lo, up = ras(.27, .98), ras(1.15, 2.2)
def kern(th, L_, Wd, ox=0, oy=0):
    r = np.arange(-33, 34) * res; a, b = np.meshgrid(r, r); u = a * math.cos(th) + b * math.sin(th) - ox; v = -a * math.sin(th) + b * math.cos(th) - oy; return ((abs(u) < L_ / 2) & (abs(v) < Wd / 2)).astype(np.float32)[::-1, ::-1]
cand, BC = [], CACHE + "/bench_cand.json"
for Ln in (4.9, 2.3) if not os.path.exists(BC) else ():                       # five-metre units (116th overlook, parts of the promenade), then single benches
    best = np.full((h_, w_), -9, np.float32); ang = np.zeros((h_, w_), np.float32); N_ = np.zeros((h_, w_), np.float32)
    for k in range(18):
        th = math.radians(k * 10); K = kern(th, Ln, .75); n = fftconvolve(lo, K, "same"); sc = n - 1.6 * sum(fftconvolve(lo, kern(th, .9, .75, s * (Ln / 2 + .75)), "same") for s in (1, -1)) - .9 * sum(fftconvolve(lo, kern(th, Ln, .6, 0, s * .95), "same") for s in (1, -1)) - fftconvolve(up, K, "same"); m = sc > best; best[m] = sc[m]; ang[m] = k * 10; N_[m] = n[m]
    i, j = np.nonzero((best == maximum_filter(best, int(1.8 / res))) & (best > 5 * Ln / 2.3) & (N_ >= 7))
    for x, y, s, t in zip(bx + (j + .5) * res, by + (i + .5) * res, best[i, j] * 2.3 / Ln, ang[i, j]):
        p = Point(x, y); de = edge.distance(p)
        if de > 3.3 or road.distance(p) < .6 or wl.distance(p) < 1 or blk.contains(p): continue
        a0 = edge.interpolate(edge.project(p) - 1.2); a1 = edge.interpolate(edge.project(p) + 1.2); e_ = math.degrees(math.atan2(a1.y - a0.y, a1.x - a0.x)) % 180; df = abs((t - e_ + 90) % 180 - 90)
        if df > 16: continue
        u_ = np.array((math.cos(math.radians(e_)), math.sin(math.radians(e_)))); ends = [lo[int((y + d_ * u_[1] - by) / res) - 3:int((y + d_ * u_[1] - by) / res) + 4, int((x + d_ * u_[0] - bx) / res) - 3:int((x + d_ * u_[0] - bx) / res) + 4].sum() for d_ in np.arange(-Ln / 2 + .4, Ln / 2 - .3, .8)]
        if Ln > 3 and (min(ends) < 3 or s < 9): continue      # a long unit has to be continuous
        cand.append((float(s), x, y, e_, de, Ln))
if cand: json.dump([[float(v) for v in c] for c in cand], open(BC, "w"))
cand = sorted(json.load(open(BC)), key=lambda c: (-c[5], -c[0])); ben = []
def face(x, y, e_):                         # a bench looks at the paving it stands beside
    if -359.4 < x < -357.2 and -90 < y < 222: return 180.
    n = (-math.sin(math.radians(e_)), math.cos(math.radians(e_))); a = sum(net.contains(Point(x + n[0] * k, y + n[1] * k)) for k in (.8, 1.4, 2., 2.8)); b = sum(net.contains(Point(x - n[0] * k, y - n[1] * k)) for k in (.8, 1.4, 2., 2.8)); s = 1 if a >= b else -1; return math.degrees(math.atan2(s * n[1], s * n[0]))
for s, x, y, e_, de, Ln in cand:
    if s >= (9 if Ln > 3 else 13) and de < 1.1 and all(math.hypot(x - b[0], y - b[1]) > (Ln + b[4]) / 2 - .8 for b in ben): ben.append((x, y, e_, "lidar", Ln))
row2 = lambda x, y: -359.4 < x < -357.2 and -90 < y < 222      # second row, 3 m in front of the parapet, turned to the river view
for s, x, y, e_, de, Ln in cand:
    if Ln < 3 and s >= 7 and row2(x, y) and all(math.hypot(x - b[0], y - b[1]) > 3.5 or abs(x - b[0]) > 1.2 for b in ben): ben.append((x, y, e_, "lidar", Ln))
strong = list(ben)                          # a weak return counts only where it continues the spacing of two strong neighbours in line
for s, x, y, e_, de, Ln in cand:
    if Ln > 3 or s >= 13 or de > 1.6 or any(math.hypot(x - b[0], y - b[1]) < b[4] / 2 + .8 for b in ben): continue
    u = (math.cos(math.radians(e_)), math.sin(math.radians(e_))); al = [((b[0] - x) * u[0] + (b[1] - y) * u[1], abs(-(b[0] - x) * u[1] + (b[1] - y) * u[0])) for b in strong]; al = [a for a, o_ in al if o_ < .7 and abs(a) < 24]
    if len(al) >= 2 and any(abs(abs(a) - m_) < .7 for a in al for m_ in (2.6, 4.6, 10.3, 20.6)): ben.append((x, y, e_, "lidar weak", 2.3))
osm_b = [(n[0], n[1], float(n[2]["direction"]) if n[2].get("direction", "").replace(".", "").isdigit() else None) for n in NODES if n[2].get("amenity") == "bench"]
R["benches"] = [{"x": r2(x), "y": r2(y), "yaw": r2((face(x, y, e_) + 90) % 360), "len": 5.0 if l_ > 3 else 2.1, "src": s} for x, y, e_, s, l_ in ben]
for x, y, dr in osm_b:
    if all(math.hypot(x - b[0], y - b[1]) > 2 for b in ben):
        p = Point(x, y); a0, a1 = edge.interpolate(edge.project(p) - 1.2), edge.interpolate(edge.project(p) + 1.2); e_ = math.degrees(math.atan2(a1.y - a0.y, a1.x - a0.x)); R["benches"].append({"x": r2(x), "y": r2(y), "yaw": r2((face(x, y, e_) + 90) % 360), "len": 2.1, "src": "osm"})
doc["benches"] = "yaw in degrees as props.cpp put() takes it (model front is -Y), so the sitter faces yaw-90. len 5.0 = continuous five-metre unit (or two seats end to end), 2.1 = single bench. src lidar = clear seat-shaped return; lidar weak = fainter return on the same spacing; osm = mapped node. The row at x -358 between 116th and 120th faces the parapet and river (facing inferred from the back-to-back layout)"
say("benches", collections.Counter((b["src"], b["len"]) for b in R["benches"]))

# ---- lamps
lam = [[n[0], n[1], "osm"] for n in NODES if n[2].get("highway") == "street_lamp"] + [[-495.6, y, "photo"] for y in (-70., -91., -106.)]; cw = sorted([l for l in lam if l[0] < -528], key=lambda l: l[1]); xs_, ys_ = np.array([l[0] for l in cw]), np.array([l[1] for l in cw]); sp = float(np.median(np.diff(ys_)[np.diff(ys_) < 30])) if len(cw) > 3 else 21.3
def cwx(y): q = bw.intersection(LineString([(-640, y), (-480, y)])); return q.bounds[2] + .6 if not q.is_empty else None
y = ys_[0] if len(ys_) else -690
for a, b in zip(list(ys_[:-1]) + [ys_[-1]], list(ys_[1:]) + [700]):
    n = int(round((b - a) / sp))
    for k in range(1, n): yy = a + (b - a) * k / n if b < 699 else a + sp * k; xx = cwx(yy); (lam.append([xx, yy, "inferred"]) if xx and yy < 700 else 0)
say("cherry walk lamp spacing", round(sp, 1), "osm", len(cw)); have_l = [l[:2] for l in lam]
def along(l, spc, off, side):               # B-pole lanterns at a regular spacing beside a path centreline
    for a in np.arange(spc / 2, l.length, spc):
        p, q = l.interpolate(a), l.interpolate(min(l.length, a + .5)); t = math.atan2(q.y - p.y, q.x - p.x); hit = None
        for d_ in np.arange(1., 9, .25):
            z = Point(p.x - math.sin(t) * d_ * side, p.y + math.cos(t) * d_ * side)
            if not net.contains(z): hit = Point(p.x - math.sin(t) * (d_ + off) * side, p.y + math.cos(t) * (d_ + off) * side); break
        if hit and BB.contains(hit) and road.distance(hit) > 1 and all(math.hypot(hit.x - h[0], hit.y - h[1]) > 14 for h in have_l): lam.append([hit.x, hit.y, "inferred"]); have_l.append((hit.x, hit.y)); side = side if spc < 22 else -side
for e, c, t in W:
    if e["id"] in (760880914, 224160377, 850598578, 850598581, 850598580, 224147629, 366453956, 815950309, 1098142228): 
        for l in lines(LineString(c).intersection(BB)): along(l, 30., .5, 1)
R["lamps"] = [{"x": r2(x), "y": r2(y), "src": s} for x, y, s in lam]; doc["lamps"] = "park B-pole: fluted black cast-iron post about 3.7 m to the lantern. osm = mapped; photo = the crook-neck lanterns on the walk in front of the 116th arcade (HAER NY-334-26, y +-2 m); inferred = spacing rule (Cherry Walk continues the mapped spacing, other paths 30 m alternating sides) and NOT surveyed"
say("lamps", collections.Counter(l["src"] for l in R["lamps"]))
def yaw_to(x, y, a, b): return r2((math.degrees(math.atan2(b - y, a - x)) + 90) % 360)

# ---- monuments and park buildings
MON = [("Grant's Tomb", -369.5, 458.6, 0, "granite mausoleum, front faces south down the mall"), ("General Horace Porter flagpole", -352.4, 425.4, 0, "steel flagpole on granite pedestal"), ("Frederick D. Grant flagpole", -379.9, 421.4, 0, "steel flagpole on granite pedestal"),
       ("Amiable Child Monument", -451.6, 585.9, 90, "granite urn on a 1.4 m pedestal inside an iron fence, beside the west branch walk"), ("Woman's Health Protective Association Fountain", -355, -85, 90, "1910 white marble stele with a curved exedra bench and drinking bowl, faces east to the drive"),
       ("Samuel J. Tilden", -312, -429, 270, "bronze on granite, faces west along 112th"), ("Lajos Kossuth", -326, -367, 270, "bronze group on granite"), ("Rolling Bench (mosaic) east", -354, 472, 0, "undulating mosaic concrete bench, 1972-74"), ("Rolling Bench (mosaic) west", -390, 467, 0, "undulating mosaic concrete bench"),
       ("Chinese tablet (Li Hongzhang tree)", -378, 521, 0, "bronze tablet by a ginkgo behind the tomb"), ("Claremont Inn tablet", -399, 694, 0, "bronze tablet in the paving")]
R["monuments"] = [{"name": n, "x": x, "y": y, "yaw": w, "z": r2(zat(x, y)[0]), "note": t} for n, x, y, w, t in MON]; doc["monuments"] = "positions from the Parks monuments layer or OSM; yaw (same convention as benches) is from photographs or inferred, see NOTES"
R["structures"] = [{"name": nm, "rings": ringset(q, .1), "z": r2(np.median(zat(*np.array(q.exterior.coords).T))), "note": t} for g, p in BL for q in polys(g.intersection(BB)) for nm, b, t in (("123rd St shelter", (-441, 439, -429, 463), "1912 open pavilion: stone piers and fluted columns, hipped red-tile roof on exposed rafters, floor level with the west-branch walk, stairs down at both ends"), ("119th St tennis comfort station", (-453, 141, -443, 151), "built 1937 (city data); walls not photographed"), ("Claremont comfort station", (-393, 626, -383, 636), "built 1937 (city data); walls not photographed"), ("108th St skate park building", (-460, -700, -448, -678), "built against the tunnel wall, roof near promenade level")) if box(*b).contains(q.centroid)]
R["structures"] += [{"name": "116th St overlook arcade", "face": [[-488.0, -115.8], [-488.0, -84.9]], "arches": 5, "pitch": 6.2, "arch_w": 4.0, "z": 6.1, "z_top": 11.4, "note": "wall face looks west (-X). Five segmental-to-semicircular arches springing from the lower walk, pale granite voussoir rings, dark vertical-bar iron grilles, random ashlar granite/schist between, granite string and coping, 0.9 m parapet; projecting plain wall blocks at both ends with pairs of small square grilles. Arch count and pitch from HAER NY-334-26 and the wall length, width estimated"}]
for q in R["structures"]:
    if q["name"].startswith("123rd"): q["note"] = "1912 open pavilion about 21.5 x 8.5 m: square ashlar piers at the corners, six fluted Doric columns between them on the street side, matching columns to the river, pierced star-pattern stone balustrade, low hipped dark roof with exposed bracketed rafter ends, coffered ceiling with globe lights; floor level with the hex-paved walk, one storey of plain stone below on the river side (HAER NY-334-27/28)"
R["bbox"] = [-640, -700, -300, 700]

# ================================================================= output
xs, ys = np.arange(-640, -299, 2.), np.arange(-700, 701, 2.); gx, gy = np.meshgrid(xs, ys); Z = np.mean([zat((gx + a).ravel(), (gy + b).ravel()) for a in (-.5, .5) for b in (-.5, .5)], 0).reshape(gx.shape)
pts = shapely.points(gx.ravel(), gy.ravel()); shapely.prepare(water); inw = shapely.contains(water, pts).reshape(gx.shape); dw = shapely.distance(unary_union(shore), pts).reshape(gx.shape); Z = np.where(inw, np.maximum(-6., -.3 - .3 * dw), Z).astype(np.float32)
with open(f"{OUT}/riverside_z.bin", "wb") as f: f.write(struct.pack("<fffii", -640., -700., 2., len(xs), len(ys))); f.write(Z.tobytes())
s = json.dumps(R, separators=(",", ":"), ensure_ascii=False); open(f"{OUT}/riverside.json", "w").write(s); say("riverside.json", len(s) // 1024, "kB;", "z", Z.min(), Z.max(), Z.shape)
print({k: len(v) for k, v in R.items() if k[0] != "_"})
