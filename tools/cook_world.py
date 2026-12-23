#!/usr/bin/env python3
"""Turn raw geodata plus the hand-digitised campus plan into compact engine files.

  cook_world.py RAWDIR OUTDIR
Writes: ground.bin (draped surface triangles), buildings.bin (LoD2 shells with
attributes), terrain.bin (height grids), features.json (trees, props, stairs...).
"""
import sys, os, json, math, struct, re, collections
import time, multiprocessing as mp, shapely
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, box, shape
from shapely.ops import unary_union, linemerge
from shapely import prepared, STRtree, set_precision
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.ndimage import gaussian_filter
from frame import ll2loc, sp2loc, FT
import campus_layout as C, broadway as BW
import earcut

T0 = time.time()
RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
DET = box(-640, -700, 470, 640)              # fully detailed streets
def load(n): return json.load(open(f"{RAW}/{n}.geojson"))["features"]
def toloc(g):
    """geojson geometry -> list of local shapely polygons"""
    if not g: return []
    P = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
    out = []
    for p in P:
        r = [[ll2loc(*c[:2]) for c in ring] for ring in p]
        q = Polygon(r[0], r[1:])
        q = q if q.is_valid else q.buffer(0)
        out += [a for a in (q.geoms if hasattr(q, "geoms") else [q]) if a.area > .05]
    return out
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]

# ---------------------------------------------------------------- terrain
CAMPUS = box(-118.9, -262, 117.9, 200)
LAWZONE = box(145, -90, 224.8, 50)
pts = [(*ll2loc(*f["geometry"]["coordinates"][:2]), float(f["properties"]["elevation"]) * FT) for f in load("elevation") if f["properties"]["feat_code"] == "3000"]
pts = np.array([p for p in pts if p[2] > -2])
inc = np.array([CAMPUS.contains(Point(p[0], p[1])) for p in pts])
street = pts[~inc]
bld = load("buildings_near")
lin = LinearNDInterpolator(street[:, :2], street[:, 2]); near = NearestNDInterpolator(street[:, :2], street[:, 2])
def grid(x0, y0, x1, y1, st, sig):
    xs, ys = np.arange(x0, x1 + .01, st), np.arange(y0, y1 + .01, st)
    gx, gy = np.meshgrid(xs, ys); z = lin(gx, gy); n = near(gx, gy)
    z = np.where(np.isnan(z), n, z); return xs, ys, gaussian_filter(z, sig).astype(np.float32)
NX0, NY0, NST = -700, -760, 4.0
nx, ny, NZ = grid(NX0, NY0, 540, 700, NST, 1.6)
# Slow steps are remembered in RAWDIR/../cook_cache by what went into them, so a change to one corner of the campus takes seconds.
import hashlib, pickle
CACHE = os.path.join(RAW, "..", "cook_cache"); os.makedirs(CACHE, exist_ok=True)
def memo(key, fn):
    h = hashlib.sha1(repr(key).encode() if not isinstance(key, bytes) else key).hexdigest(); p = f"{CACHE}/{h}.pkl"
    if os.path.exists(p):
        try: return pickle.load(open(p, "rb"))
        except Exception: pass
    r = fn(); t = f"{p}.{os.getpid()}"; pickle.dump(r, open(t, "wb"), 4); os.replace(t, p); return r
# The spot heights alone leave the streets up to half a metre off, over a metre in places, so the grid is fitted to the 2017 lidar
# (tools/cook_lidar_ground.py) under every carriageway and pavement: robust least squares on the very bilinear surface the ground is draped on.
# Along the streets a thin-plate term keeps the surface as even as asphalt; away from them the change is what is eased, and it dies out within about 20 m.
def fit_streets(Z, stiff=2.0, ease=.5, hold=.025):
    from scipy.sparse import coo_matrix, diags, eye, kron
    from scipy.sparse.linalg import splu
    L = np.load(f"{RAW}/lidar_ground.npy").astype(float); L = L[(L[:, 0] > -318) & (L[:, 0] < 536) & (L[:, 1] > NY0 + 4) & (L[:, 1] < 696)]; h, w = Z.shape
    rd_ = unary_union([p for f in load("roadbed") for p in toloc(f["geometry"])]).buffer(0); wk_ = unary_union([p for f in load("sidewalk") for p in toloc(f["geometry"])]).difference(rd_).buffer(0)
    camp = unary_union([s[2] for s in C.S if s[1] != "law"]).difference(unary_union([C.PAVE, C.BRICKWALK])).buffer(.5); rn, kn = rd_.buffer(-.3), wk_.buffer(-.4)
    for g in (rn, kn, camp): shapely.prepare(g)
    on = lambda g: shapely.contains_xy(g, L[:, 0], L[:, 1])
    k = on(kn); m = (on(rn) | k) & ~on(camp); L, k = L[m], k[m]
    u, v = (L[:, 0] - NX0) / NST, (L[:, 1] - NY0) / NST; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; n = np.arange(len(L)); q = j * w + i
    A = coo_matrix((np.r_[(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b], (np.r_[n, n, n, n], np.r_[q, q + 1, q + w, q + w + 1])), (len(L), w * h)).tocsr()
    D2 = lambda c: diags([1., -2., 1.], [0, 1, 2], (c - 2, c)); D1 = lambda c: diags([-1., 1.], [0, 1], (c - 1, c)); I = lambda c: eye(c)
    hit = (np.asarray(A.sum(0)).ravel() > .5).astype(float); z0 = Z.astype(float).ravel(); t = L[:, 2] - .15 * k; S_, s0 = 0, 0      # pavements lie a kerb above the grid
    for B, c, e in ((kron(I(h), D2(w)), 1, 4), (kron(D2(h), I(w)), 1, 4), (kron(D1(h), D1(w)), 2, 4)):
        B = B.tocsr(); g = diags((abs(B) @ hit > e - .01).astype(float)); S_ = S_ + c * stiff * (B.T @ g @ B)
    for B in (kron(I(h), D1(w)), kron(D1(h), I(w))):
        B = B.tocsr(); g = diags((abs(B) @ hit < 1.99).astype(float)); Q = B.T @ g @ B; S_ = S_ + ease * Q; s0 = s0 + ease * (Q @ z0)
    pin = np.where(hit > 0, 1e-6, hold); wt = np.ones(len(L))
    for it in range(6):
        z = splu((A.T @ diags(wt) @ A + S_ + diags(pin)).tocsc()).solve(A.T @ (wt * t) + s0 + pin * z0); e = A @ z - t; wt = 1 / (1 + (e / .08) ** 2)
    f = A @ z0 - t; rep = lambda e: "median %+.3f, mean size %.3f, rms %.3f, over 25 cm %.1f%%" % (np.median(e), np.mean(np.abs(e)), np.sqrt(np.mean(e ** 2)), 100 * np.mean(np.abs(e) > .25))
    return z.reshape(h, w).astype(np.float32), f"streets against {len(L)} square metres of lidar: before {rep(f)}; after {rep(e)}"
if os.path.exists(f"{RAW}/lidar_ground.npy"):
    NZ, rep_ = memo(hashlib.sha1(NZ.tobytes() + open(f"{RAW}/lidar_ground.npy", "rb").read() + C.PAVE.wkb + b"streets6").digest(), lambda: fit_streets(NZ)); print(rep_, round(time.time() - T0, 1), flush=True)
else: print("no lidar_ground.npy: the streets stay on the spot heights")
FX0, FY0, FST = -3000, -3300, 40.0
fx, fy, FZ = grid(FX0, FY0, 3000, 3700, FST, .8)
def H(x, y):
    """street-level ground height (bilinear on the near grid)"""
    u, v = np.clip((x - NX0) / NST, 0, len(nx) - 1.001), np.clip((y - NY0) / NST, 0, len(ny) - 1.001)
    i, j = int(u), int(v); a, b = u - i, v - j
    return float((NZ[j, i] * (1 - a) + NZ[j, i + 1] * a) * (1 - b) + (NZ[j + 1, i] * (1 - a) + NZ[j + 1, i + 1] * a) * b)
with open(f"{OUT}/terrain.bin", "wb") as f:
    for (x0, y0, st, Z) in ((NX0, NY0, NST, NZ), (FX0, FY0, FST, FZ)):
        f.write(struct.pack("<fffii", x0, y0, st, Z.shape[1], Z.shape[0])); f.write(Z.tobytes())

# ---------------------------------------------------------------- buildings
lm = {}
for f in load("landmarks"):
    p = f["properties"]; b = str(p.get("bin") or "").split(".")[0]
    if b and b not in lm: lm[b] = p
osm = json.load(open(f"{RAW}/osm.json"))["elements"]
names = []
for e in osm:
    t = e.get("tags", {})
    if e["type"] == "way" and "building" in t and len(e.get("geometry") or []) > 3:
        g = Polygon([ll2loc(p["lon"], p["lat"]) for p in e["geometry"]]).buffer(0)
        if g.area > 5: names.append((g, t))
ntree = STRtree([n[0] for n in names])
attr = {}
for f in load("buildings_far") + bld:
    p = f["properties"]; attr[p["bin"]] = (p, f["geometry"])
raw = json.load(open(f"{RAW}/b3d.json"))
# hero buildings get hand-written generators in the engine; the ids are referenced there
B, seen = [], set()
foot = []
for b in raw:
    S3 = [(t, np.array(v).reshape(-1, 3)) for t, v in b["surf"]]
    A = np.concatenate([p for _, p in S3]); X, Y = sp2loc(A[:, 0], A[:, 1])
    if max(abs(X.min()), abs(X.max())) > 2600 or max(abs(Y.min()), abs(Y.max())) > 2600: continue
    p, g = attr.get(b["bin"], ({}, None)); seen.add(b["bin"])
    surf = []
    for t, q in S3:
        x, y = sp2loc(q[:, 0], q[:, 1]); q = np.stack([x, y, q[:, 2] * FT], 1)
        if np.allclose(q[0], q[-1], atol=1e-3): q = q[:-1]
        if len(q) >= 3: surf.append((t, q))
    G = unary_union([Polygon(q[:, :2]).buffer(0) for t, q in surf if t == "G" and len(q) > 2] or [box(0, 0, 0, 0)])
    if G.area < 4:
        G = unary_union([Polygon(q[:, :2]).buffer(0) for t, q in surf if t == "R"])
    c = G.centroid if not G.is_empty else Point(X.mean(), Y.mean())
    nm, lv = "", 0
    for i in ntree.query(G):
        a = names[i][0].intersection(G).area
        if a > .5 * min(G.area, names[i][0].area) and "name" in names[i][1]: nm = names[i][1]["name"]
        if a > .5 * min(G.area, names[i][0].area) and names[i][1].get("building:levels", "").isdigit(): lv = int(names[i][1]["building:levels"])
    L = lm.get(b["bin"], {})
    B.append(dict(bin=int(b["bin"] or 0), name=nm, year=int(float(p.get("construction_year") or 0)), lv=lv,
                  z0=float(min(q[:, 2].min() for _, q in surf)), z1=float(max(q[:, 2].max() for _, q in surf)),
                  mat=(L.get("mat_prim") or "")[:24], sty=(L.get("style_prim") or "")[:32], typ=(L.get("build_type") or "")[:24], cx=c.x, cy=c.y, surf=surf, foot=G))
    foot.append(G)
# newer buildings (post-2014 survey) only exist as footprints
extra = 0
FT_tree = STRtree(foot)
for k, (p, g) in attr.items():
    if k in seen: continue
    for q in toloc(g):
        if abs(q.centroid.x) > 2600 or abs(q.centroid.y) > 2600 or q.area < 12: continue
        if any(foot[i].intersection(q).area > .4 * q.area for i in FT_tree.query(q)): continue
        h = float(p.get("height_roof") or 0) * FT; z0 = float(p.get("ground_elevation") or 0) * FT
        if h < 2.5: continue
        r = np.array(q.exterior.coords)[:-1]
        if Polygon(r).exterior.is_ccw is False: r = r[::-1]
        surf = [("R", np.c_[r, np.full(len(r), z0 + h)])]
        for a, b2 in zip(r, np.roll(r, -1, 0)): surf.append(("W", np.array([[*a, z0], [*b2, z0], [*b2, z0 + h], [*a, z0 + h]])))
        B.append(dict(bin=int(k or 0), name="", year=int(float(p.get("construction_year") or 0)), lv=0, z0=z0, z1=z0 + h, mat="", sty="", typ="", cx=q.centroid.x, cy=q.centroid.y, surf=surf, foot=q)); foot.append(q); extra += 1
def wstr(f, s): b = s.encode()[:255]; f.write(struct.pack("<B", len(b))); f.write(b)
with open(f"{OUT}/buildings.bin", "wb") as f:
    f.write(struct.pack("<i", len(B)))
    for b in B:
        f.write(struct.pack("<iiiffff", b["bin"], b["year"], b["lv"], b["z0"], b["z1"], b["cx"], b["cy"]))
        for k in ("name", "mat", "sty", "typ"): wstr(f, b[k])
        f.write(struct.pack("<i", len(b["surf"])))
        for t, q in b["surf"]:
            f.write(struct.pack("<cB", t.encode(), min(255, len(q)))); q = q[:255]
            f.write(np.round((q - [b["cx"], b["cy"], b["z0"]]) * 100).astype(np.int16).tobytes() if abs(q - [b["cx"], b["cy"], b["z0"]]).max() < 327 else np.zeros((len(q), 3), np.int16).tobytes())
print("buildings", round(time.time() - T0, 1), len(B), "post-survey", extra)

# ---------------------------------------------------------------- ground surfaces
SURF = ["road", "sidewalk", "curb", "brick", "hex", "granite", "limestone", "pinkgranite", "lawn", "ivy", "mulch", "gravel", "concrete", "pupinpav", "bluestone", "parkgrass", "parkpath", "water", "yard", "median", "crosswalk", "paint", "courtbrick", "palestone", "panel", "plaza", "flagstone", "deckbrick", "leafbed", "litter", "aggregate", "plazabrick", "bandx", "bandy", "bandr"]
SI = {s: i for i, s in enumerate(SURF)}
road = unary_union([p for f in load("roadbed") for p in toloc(f["geometry"])]).intersection(DET).buffer(0)
walk = unary_union([p for f in load("sidewalk") for p in toloc(f["geometry"])]).intersection(DET).buffer(0)
walk = unary_union([walk, C.PAVE]).difference(road)
parks = unary_union([p for f in load("openspace") for p in toloc(f["geometry"])]).intersection(DET).buffer(0)
bf = unary_union([b["foot"].buffer(-.05) for b in B if abs(b["cx"]) < 800 and abs(b["cy"]) < 800 and b["bin"] not in ()]).buffer(0)
campus = unary_union([s[2] for s in C.S]).buffer(.01).buffer(-.01)
layers = []                                  # (surface, zone, geom), non-overlapping
claimed = C.PAVE
for surf, zone, g in reversed(C.S):
    g = g if claimed is None else g.difference(claimed)
    claimed = g if claimed is None else claimed.union(g)
    if not g.is_empty: layers.append((surf, zone, g))
# the law-school deck floats over Amsterdam Avenue, so streets continue beneath it
streetcut = unary_union([s[2] for s in C.S if s[1] != "law"]).difference(C.PAVE).buffer(0)
stairs = unary_union([box(*s["r"]) for s in C.STAIRS])
layers = [(s, z, g.difference(stairs)) for s, z, g in layers]
road_ = road.difference(streetcut).difference(BW.NOSES)
curb = road_.buffer(.18, join_style=2).difference(road_).difference(streetcut).intersection(DET)
walk_ = walk.difference(streetcut).difference(curb)
rest = DET.difference(unary_union([road_, curb, walk_, streetcut, bf.buffer(-.3)]))
river = box(-700, -760, -520, 700)
parks_ = rest.intersection(parks)
nose = parks_.intersection(BW.paved()).union(rest.intersection(BW.NOSES)); parks_ = parks_.difference(nose); rest = rest.difference(nose); walk_ = walk_.union(nose)          # the paved ends of Broadway's median
yard = rest.difference(parks_)
# road interior details: crosswalks, lane lines and stop bars from OSM centre lines
paint = []
ways = [(e, [ll2loc(p["lon"], p["lat"]) for p in e["geometry"]]) for e in osm if e["type"] == "way" and e.get("geometry")]
for e, L in ways:
    t = e["tags"] if "tags" in e else {}
    if len(L) < 2: continue
    l = LineString(L)
    if t.get("highway") == "footway" and t.get("footway") == "crossing":
        l = l.intersection(road_.buffer(-.5))
        for q in (l.geoms if hasattr(l, "geoms") else [l]):
            if q.geom_type != "LineString" or q.length < 4: continue
            a, b = np.array(q.coords[0]), np.array(q.coords[-1]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); k = int(np.linalg.norm(b - a) / 1.22)
            for i in range(k):                # NYC high-visibility ladder: 0.6 m bars
                c = a + d * (i + .5) * np.linalg.norm(b - a) / k
                paint.append(Polygon([c - d * .3 - n * 1.9, c + d * .3 - n * 1.9, c + d * .3 + n * 1.9, c - d * .3 + n * 1.9]))
def markings():
    global paint, lanes
    paint = [p.intersection(road_).difference(BW.AREA) for p in paint] + [p.intersection(road_.buffer(-.1)) for p in BW.paint(road_)]; paintu = unary_union(paint).buffer(0)
    lanes = []
    for e, L in ways:
        t = e.get("tags", {})
        if t.get("highway") not in ("primary", "secondary", "tertiary", "residential", "unclassified"): continue
        l = LineString(L); n = int(t.get("lanes", "2") or 2) if str(t.get("lanes", "2")).isdigit() else 2
        one = t.get("oneway") == "yes"; w = 3.2
        offs = [(-n / 2 + i) * w for i in range(1, n)]
        for o in offs:
            try: m = l.parallel_offset(abs(o), "left" if o > 0 else "right") if abs(o) > .05 else l
            except Exception: continue
            for q in (m.geoms if hasattr(m, "geoms") else [m]):
                dbl = (not one) and abs(o) < .1; s = 0
                if q.is_empty: continue
                while s < q.length:               # 3 m dash, 9 m gap; solid double yellow
                    a, b = q.interpolate(s), q.interpolate(min(q.length, s + (12 if dbl else 3)))
                    if a.distance(b) > .5:
                        seg = LineString([a, b])
                        lanes.append((("y" if dbl else "w"), seg.parallel_offset(.13, "left").buffer(.055, cap_style=2) if dbl else seg.buffer(.06, cap_style=2)))
                        if dbl: lanes.append(("y", seg.parallel_offset(.13, "right").buffer(.055, cap_style=2)))
                    s += 12
    inter = unary_union([Point(ll2loc(e["lon"], e["lat"])).buffer(13) for e in osm if e["type"] == "node" and e.get("tags", {}).get("highway") == "traffic_signals"])
    wl = unary_union([g for k, g in lanes if k == "w"]).difference(BW.AREA).intersection(road_.buffer(-1.6)).difference(inter).difference(paintu.buffer(1.5))
    yl = unary_union([g for k, g in lanes if k == "y"]).intersection(road_.buffer(-1.6)).difference(inter).difference(paintu.buffer(1.5))
    return paintu, wl, yl, road_.difference(unary_union([paintu, wl, yl]))
paintu, wl, yl, road_ = memo(hashlib.sha1(road_.wkb + b"".join(p.wkb for p in paint) + open(BW.__file__, "rb").read() + b"markings2").digest(), markings)
pathlines = [LineString(L).buffer(1.6 if e["tags"].get("highway") != "steps" else 1.4) for e, L in ways if e.get("tags", {}).get("highway") in ("footway", "path", "pedestrian", "cycleway", "steps") and len(L) > 1]
ppath = unary_union(pathlines).intersection(parks_)
kerb = [ll2loc(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e.get("tags", {}).get("barrier") == "kerb"]
ramps = np.array(kerb + C.DROPKERB + [q for e, L in ways if e.get("tags", {}).get("footway") == "crossing" for q in (L[0], L[-1])] or [(1e6, 1e6)])
def curbh(x, y):
    d = np.min(np.hypot(ramps[:, 0] - x, ramps[:, 1] - y)); return .15 * min(1, max(.1, (d - 1.0) / 1.4))
ZC = {k: v for k, v in C.ZF.items()}
print("overlay", round(time.time() - T0, 1), flush=True)
STREET = [("road", 0, road_), ("paint", .004, unary_union([paintu, wl])), ("median", .004, yl), ("curb", 1, curb), ("sidewalk", 1, walk_.difference(C.BRICKWALK)), ("yard", 1, yard.difference(C.BRICKWALK)), ("brick", 1, walk_.union(yard).intersection(C.BRICKWALK)),
          ("parkgrass", 1, parks_.difference(ppath)), ("parkpath", 1, ppath)]
tri = {i: [] for i in range(len(SURF))}
def tiles(p, size):
    """recursive halving keeps every clip cheap even for the city-wide road polygon"""
    x0, y0, x1, y1 = p.bounds
    if max(x1 - x0, y1 - y0) <= size or len(p.exterior.coords) + sum(len(r.coords) for r in p.interiors) < 40: return [p]
    if x1 - x0 > y1 - y0:
        m = round((x0 + x1) / 2 / size) * size; m = m if x0 < m < x1 else (x0 + x1) / 2; h = (box(x0 - 1, y0 - 1, m, y1 + 1), box(m, y0 - 1, x1 + 1, y1 + 1))
    else:
        m = round((y0 + y1) / 2 / size) * size; m = m if y0 < m < y1 else (y0 + y1) / 2; h = (box(x0 - 1, y0 - 1, x1 + 1, m), box(x0 - 1, m, x1 + 1, y1 + 1))
    return [t for c in h for q in polys(p.intersection(c)) for t in tiles(q, size)]
def emit_one(job):
    si, p, mode, arg, cell = job; out = []
    zf = ZC[arg] if mode == "zone" else (lambda x, y: H(x, y) + curbh(x, y)) if arg == 1 else (lambda x, y: H(x, y) + arg)
    x0, y0, x1, y1 = p.bounds; shapely.prepare(p)
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            b = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
            if not p.intersects(b): continue
            for q in ([b] if p.contains(b) else polys(p.intersection(b))):
                if q.area < 1e-3: continue
                V, T = earcut.triangulate(q); Zs = [zf(x, y) for x, y in V]
                for a, b_, c in T: out.append((*V[a], Zs[a], *V[b_], Zs[b_], *V[c], Zs[c]))
    return si, out
jobs = []
for surf, zone, g in layers: jobs += [(SI[surf], t, "zone", zone, 6.0) for p in polys(set_precision(g, .005)) for t in tiles(p, 48)]
for surf, dz, g in STREET: jobs += [(SI[surf], t, "street", dz, 4.0 if surf not in ("yard", "parkgrass") else 6.0) for p in polys(set_precision(g, .005)) for t in tiles(p, 48)]
print("jobs", len(jobs), round(time.time() - T0, 1), flush=True)
def zprobe(job):                              # heights at a few points stand for the height function in the key
    si, p, mode, arg, cell = job; zf = ZC[arg] if mode == "zone" else (lambda x, y: H(x, y) + curbh(x, y)) if arg == 1 else (lambda x, y: H(x, y) + arg); x0, y0, x1, y1 = p.bounds; return [round(float(zf(x, y)), 4) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, (y0 + y1) / 2))]
def emit_batch(b):
    key = hashlib.sha1(b"".join(p.wkb + repr((si, mode, arg, cell)).encode() + repr(zprobe((si, p, mode, arg, cell))).encode() for si, p, mode, arg, cell in b) + b"emit1").digest(); return memo(key, lambda: [emit_one(j) for j in b])
with mp.get_context("fork").Pool(4) as pool:
    for r in pool.imap_unordered(emit_batch, [jobs[k:k + 8] for k in range(0, len(jobs), 8)]):
        for si, o in r: tri[si] += o
print("draped", round(time.time() - T0, 1), flush=True)
# curb faces and the vertical skirts where campus terraces meet lower ground
faces = []; curbz = curb.buffer(.03); shapely.prepare(curbz)
for p in polys(road_.union(paintu).union(wl).union(yl).buffer(.002).buffer(-.002)):
    for r in [p.exterior, *p.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            m = (a + b) / 2
            if not shapely.contains_xy(curbz, *m): continue
            n = max(1, int(np.hypot(*(b - a)) / 2)); q = [a + (b - a) * k / n for k in range(n + 1)]
            for u, v in zip(q, q[1:]): faces.append((*u, H(*u), H(*u) + curbh(*u), *v, H(*v), H(*v) + curbh(*v)))
with open(f"{OUT}/ground.bin", "wb") as f:
    f.write(struct.pack("<i", len(SURF)))
    for i, s in enumerate(SURF):
        wstr(f, s); a = np.array(tri[i], np.float32).reshape(-1, 9); f.write(struct.pack("<i", len(a))); f.write(a.tobytes()); print(f"{s}:{len(a)}", end=" ")
    a = np.array(faces, np.float32); f.write(struct.pack("<i", len(a))); f.write(a.tobytes()); print("curbfaces", len(a))

# ---------------------------------------------------------------- features
F = dict(stairs=[], walls=C.WALLS, hedges=C.HEDGES, points=C.P, chains=C.CHAINS, conifers=C.CONIFERS, trees=[], street=[], names=[])
F["edging"] = C.EDGING                       # strips, kerbs and brick bands between surfaces, see src/area_edging.cpp
for l_ in layers: shapely.prepare(l_[2])
def zcampus(x, y):
    p = Point(x, y)
    for s, z, g in layers:
        if g.intersects(p): return ZC[z](x, y)
    return H(x, y) + .15
for s in C.STAIRS:
    r = s["r"]; d = s["d"]; zs = []
    foot_ = {"N": [(r[0], r[1]), (r[2], r[1])], "S": [(r[0], r[3]), (r[2], r[3])], "E": [(r[0], r[1]), (r[0], r[3])], "W": [(r[2], r[1]), (r[2], r[3])]}[d]
    head_ = {"N": [(r[0], r[3]), (r[2], r[3])], "S": [(r[0], r[1]), (r[2], r[1])], "E": [(r[2], r[1]), (r[2], r[3])], "W": [(r[0], r[1]), (r[0], r[3])]}[d]
    ev = lambda z, q: ZC[z](*q) if isinstance(z, str) else z
    F["stairs"].append(dict(r=r, d=d, a=[ev(s["z0"], q) for q in foot_], b=[ev(s["z1"], q) for q in head_], mat=s["mat"], **({"tint": s["tint"]} if "tint" in s else {})))
sp_ = lambda s: re.sub(r"\s*-\s*", "|", s or "").split("|")[-1]
ct = [(x, y) for x, y, *_ in C.TREES]
for x, y, d, sp in C.TREES: F["trees"].append([round(x, 2), round(y, 2), d, sp, round(zcampus(x, y), 2)])
n0 = len(F["trees"])
for g in (streetcut, bf, road_, DET): shapely.prepare(g)
for f in sorted(load("forestry_trees"), key=lambda f: f["properties"].get("updateddate") or "", reverse=True):      # latest entry first
    p = f["properties"]; g = f.get("geometry") or p.get("location"); x, y = ll2loc(*g["coordinates"][:2])
    if not DET.contains(Point(x, y)) or any(q in (p.get("tpstructure") or "") for q in ("Stump", "Retired")) or "Dead" in (p.get("tpcondition") or ""): continue
    if streetcut.contains(Point(x, y)) or bf.contains(Point(x, y)) or road_.contains(Point(x, y)): continue
    if any(math.hypot(x - a, y - b) < .6 for a, b in C.STREET_GONE + [t[:2] for t in F["trees"][n0:]]): continue      # not in the film, or entered twice
    d = float(p.get("dbh") or 6)
    if BW.AREA.contains(Point(x, y)) and (e := road_.distance(Point(x, y))) < 1: q = shapely.ops.nearest_points(road_, Point(x, y))[0]; x, y = q.x + (x - q.x) / max(e, 1e-3), q.y + (y - q.y) / max(e, 1e-3)      # the city's points west of Broadway stand on the kerb
    if math.hypot(x + 142.71, y - 4.67) < .5: y += 1.9                  # stands behind the end wall by the Earl Hall crossing, not before it (2282 s)
    F["trees"].append([round(x, 2), round(y, 2), min(d, 60), sp_(p.get("genusspecies")), round(H(x, y) + .12, 2)])
print("trees", n0, len(F["trees"]))
for e in osm:
    if e["type"] != "node": continue
    t = e.get("tags", {}); x, y = ll2loc(e["lon"], e["lat"])
    if not DET.contains(Point(x, y)): continue
    k = "signal" if t.get("highway") == "traffic_signals" else "hydrant" if t.get("emergency") == "fire_hydrant" else "busstop" if t.get("highway") == "bus_stop" else "subway" if t.get("railway") == "subway_entrance" else \
        "trash" if t.get("amenity") == "waste_basket" else "bikerack" if t.get("amenity") == "bicycle_parking" else "postbox" if t.get("amenity") == "post_box" else "bench" if t.get("amenity") == "bench" else "streetlamp" if t.get("highway") == "street_lamp" else None
    if k and not (k in ("trash", "bench", "streetlamp") and streetcut.contains(Point(x, y))): F["street"].append([k, round(x, 2), round(y, 2), round(H(x, y), 2), t.get("name", "")])
    if t.get("shop") or t.get("amenity") in ("restaurant", "cafe", "fast_food", "bank", "bar", "pharmacy"): F["names"].append([t.get("name", ""), round(x, 1), round(y, 1), t.get("shop") or t.get("amenity")])
F["roads"] = [[e["tags"].get("name", ""), e["tags"]["highway"], int(e["tags"].get("lanes", 2)) if str(e["tags"].get("lanes", 2)).isdigit() else 2, e["tags"].get("oneway") == "yes", [[round(x, 1), round(y, 1)] for x, y in L]] for e, L in ways if e.get("tags", {}).get("highway") in ("primary", "secondary", "tertiary", "residential", "unclassified")]
F["parkwalls"] = [[[round(x, 1), round(y, 1)] for x, y in L] for e, L in ways if e.get("tags", {}).get("barrier") in ("wall", "retaining_wall", "city_wall") and not (len(L) > 1 and LineString(L).within(C.BRICKWALK.buffer(3)))]      # the one by the Broadway gate is modelled in b_dodge.cpp
F["retaining"] = [[[round(v, 2) for v in ll2loc(*c[:2])] for c in ring] for f in load("retaining") for p in ([f["geometry"]["coordinates"]] if f["geometry"]["type"] in ("LineString", "Polygon") else f["geometry"]["coordinates"]) for ring in ([p] if not hasattr(p[0][0], "__len__") else p)]
json.dump(F, open(f"{OUT}/features.json", "w"), separators=(",", ":"))
for n in os.listdir(OUT): print(n, os.path.getsize(f"{OUT}/{n}") // 1024, "KB")
