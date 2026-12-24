#!/usr/bin/env python3
"""Streets of Manhattanville and the head of Riverside Drive, 124th to 129th Street, from the park to Amsterdam Avenue -> assets/world/north_ground.bin.
The detailed ground of cook_world.py ends at y = 640 and that of cook_riverpark.py at y = 700; this carries roads, kerbs, pavements, yards, the lawn and woods
round the Drive and the street trees on to y = 980, draped on terrain.bin and north_z.bin (heights of the 2017 lidar, 4 m grid, see northHeights() in src/area_north.cpp).
  cook_north.py RAWDIR RIVERCACHE [WORLDDIR]      (RAWDIR: what fetch_geodata.py wrote, RIVERCACHE: the layers cook_riverside.py keeps). Read by northGround()."""
import sys, os, json, math, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import ll2loc
import earcut
RAW, RIV = sys.argv[1:3]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "assets", "world")
AREA = unary_union([box(-300, 640, 180, 700), box(-470, 700, 180, 980)])      # the same rectangles stand in northBox() of src/area_north.cpp
def load(n, d=RAW): return json.load(open(f"{d}/{n}.geojson"))["features"]
def toloc(g):
    P = [] if not g else [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
    out = []
    for p in P:
        r = [[ll2loc(*c[:2]) for c in ring] for ring in p]; q = Polygon(r[0], r[1:]).buffer(0)
        if q.intersects(AREA): out += [a for a in getattr(q, "geoms", [q]) if a.area > .05]
    return out
def polys(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]
d = open(f"{OUT}/terrain.bin", "rb").read() if os.path.exists(f"{OUT}/terrain.bin") else None
if d is None: sys.exit("terrain.bin is not there")
p = 0; G = []
for _ in range(2):
    x0, y0, st, w, h = struct.unpack_from("<fffii", d, p); p += 20; G.append((x0, y0, st, w, h, np.frombuffer(d, "<f4", w * h, p).reshape(h, w))); p += 4 * w * h
def at(g, x, y):
    x0, y0, st, w, h, Z = g; u, v = min(max((x - x0) / st, 0), w - 1.001), min(max((y - y0) / st, 0), h - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return float((Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b)
q = open(f"{OUT}/north_z.bin", "rb").read(); nx, ny, ns, nw, nh = struct.unpack_from("<fffii", q); N = (nx, ny, ns, nw, nh, np.frombuffer(q, "<i2", nw * nh, 20).reshape(nh, nw) / 100.)
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def H(x, y):      # the same mix as northHeights(): survey grid inside, coarse terrain at its rims
    k = ss(640, 656, y) * (1 - ss(950, 985, y)) * ss(-590, -560, x) * (1 - ss(150, 185, x)); return (1 - k) * (at(G[0], x, y) if y < 700 else at(G[1], x, y)) + k * at(N, x, y)
W = box(-470, 700, -300, 980)      # the head of the Drive
bridge = unary_union([q for f in load("transpstruct", RIV) for q in toloc(f["geometry"]) if q.bounds[0] < -400 and q.bounds[2] > -400]); bridge = bridge.union(box(-428, 862, -402.5, 990)).difference(box(-500, 0, 0, 862)).buffer(0)      # deck of the viaduct, drawn by src/area_drive.cpp
road = unary_union([q for f in load("roadbed") for q in toloc(f["geometry"])] + [q.intersection(W) for f in load("roadbed", RIV) for q in toloc(f["geometry"])]).difference(bridge.intersection(box(-500, 0, 0, 935))).intersection(AREA).buffer(.05).buffer(-.05)
green = unary_union([q for f in load("openspace") if f["properties"].get("park_name") == "Greenstreet" for q in toloc(f["geometry"])]).intersection(W); road = road.difference(green.buffer(.18)).buffer(0)
curb = road.buffer(.18, join_style=2).difference(road).intersection(AREA)
def park_walk(f, q): return q.intersects(W) and not q.is_empty and (f["properties"].get("sub_code") == "380010" or q.centroid.x < -330 and q.centroid.y < 812)      # asphalt; the others are slabs of concrete
SW = [(f, q) for f in load("sidewalk") for q in toloc(f["geometry"])]; SR = [(f, q.intersection(W)) for f in load("sidewalk", RIV) for q in toloc(f["geometry"])]
walk = unary_union([q for f, q in SW + SR if not park_walk(f, q)]).intersection(AREA).difference(unary_union([road, curb, green, bridge])).buffer(0)
path = unary_union([q for f, q in SW + SR if park_walk(f, q)]).intersection(W).difference(unary_union([road, curb, green, walk])).buffer(0)
foot = unary_union([q.buffer(-.3) for n in ("buildings_near", "buildings_far") for f in load(n) for q in toloc(f["geometry"])])
rest = W.difference(unary_union([road, curb, walk, path, foot])).buffer(0)
def park(n): return unary_union([q for f in load("openspace") if f["properties"].get("park_name") == "Riverside Park" for q in toloc(f["geometry"]) if (q.bounds[0] < -430) == n])
wood = rest.intersection(unary_union([park(False).difference(green), Polygon([(-470, 700), (-455, 700), (-455, 750), (-436, 800), (-446, 846), (-428, 862), (-428, 936), (-470, 936)]), box(-404, 846, -385, 900)])).difference(green).buffer(0); lawn = rest.intersection(unary_union([park(True), green])).difference(wood).buffer(0)
yard = AREA.difference(unary_union([road, curb, walk, path, wood, lawn, foot]))
osm = json.load(open(f"{RAW}/osm.json"))["elements"]
ways = [(e, [ll2loc(q["lon"], q["lat"]) for q in e["geometry"]]) for e in osm if e["type"] == "way" and e.get("geometry") and e.get("tags", {}).get("footway") == "crossing"]
ramps = np.array([ll2loc(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e.get("tags", {}).get("barrier") == "kerb"] + [q for e, L in ways for q in (L[0], L[-1])] or [(1e6, 1e6)])
def kerbh(x, y): return .15 * min(1, max(.1, (np.min(np.hypot(ramps[:, 0] - x, ramps[:, 1] - y)) - 1.0) / 1.4))
def drape(g, up, cell):
    out = []
    for q in polys(shapely.set_precision(g, .005)):
        shapely.prepare(q); x0, y0, x1, y1 = q.bounds
        for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
            col = q.intersection(box(i * cell, y0 - 1, (i + 1) * cell, y1 + 1))
            if col.is_empty: continue
            for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
                for r in polys(col.intersection(box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                    if r.area < 1e-2: continue
                    V, T = earcut.triangulate(r); Z = [H(x, y) + (kerbh(x, y) if up else 0) for x, y in V]
                    for a, b, c in T: out.append((*V[a], Z[a], *V[b], Z[b], *V[c], Z[c]))
    return out
L = {"road": drape(road, 0, 10), "curb": drape(curb, 1, 10), "sidewalk": drape(walk, 1, 10), "yard": drape(yard, 1, 12), "rp_path": drape(path, 1, 6), "rp_wood": drape(wood, 1, 4), "rp_grass": drape(lawn, 1, 5)}
M = {f["geometry"]["coordinates"][0][0][0][0]: q for f in load("median", RIV) if f["properties"].get("sub_code") == "360010" for q in toloc(f["geometry"])}      # painted buffers: a line round each, bars across every 6 m, yellow slants round the triangle
white, yellow = [], []
for q in M.values():
    q = q.intersection(W).difference(bridge).buffer(0)
    if q.is_empty: continue
    if q.bounds[2] - q.bounds[0] > 40: yellow += [q.difference(q.buffer(-.12))] + [LineString([(-460, c - 45), (-360, c + 55)]).buffer(.13, cap_style=2).intersection(q) for c in np.arange(700, 930, 3.6)]
    else: white += [q.difference(q.buffer(-.13))] + [LineString([(-470, c + 12), (-330, c - 12)]).buffer(.11, cap_style=2).intersection(q) for c in np.arange(690, 900, 6.2)]
inner = road.buffer(-.12); L["rp_line"] = drape(unary_union(white).intersection(inner), 0, 6); L["rp_yellow"] = drape(unary_union(yellow).intersection(inner).difference(unary_union(white).buffer(.05)), 0, 6)
for k in ("rp_line", "rp_yellow"): L[k] = [tuple(v + .012 if i % 3 == 2 else v for i, v in enumerate(t)) for t in L[k]]
SP = []; TR = []      # trees: the Parks inventory
for d in (RAW, RIV):
    for f in load("forestry_trees" if d == RAW else "trees", d):
        g, p = f["geometry"], f["properties"]
        if not g or p.get("tpstructure") not in (None, "Full") or p.get("tpcondition") == "Dead": continue
        x, y = ll2loc(*g["coordinates"][:2]); n = (p.get("genusspecies") or "").split(" - ")[-1].strip() or "Unknown"
        if not (640 < y < 978 and -470 < x < 180 and (y > 700 or x > -300)) or shapely.contains_xy(road, x, y) or shapely.contains_xy(foot, x, y) or any((x - t[0]) ** 2 + (y - t[1]) ** 2 < 1.2 for t in TR): continue
        if n not in SP: SP.append(n)
        TR.append((x, y, min(60, max(2., float(p.get("dbh") or 6))) * .0254, SP.index(n)))
C = os.path.join(RIV, "north_crowns.npy")      # and the crowns the lidar shows on the slopes where nobody has counted them: x, y, height
if os.path.exists(C):
    shapely.prepare(wood)
    for x, y, h in np.load(C):
        if shapely.contains_xy(wood, x, y) and all((x - t[0]) ** 2 + (y - t[1]) ** 2 > 12 for t in TR):
            n = ("Norway maple", "American elm", "black locust", "northern red oak", "black cherry")[int(abs(x * 7 + y * 13)) % 5]
            if n not in SP: SP.append(n)
            TR.append((float(x), float(y), max(.1, (h / 20) ** 1.8 * .5), SP.index(n)))
F = []; near = curb.buffer(.03); shapely.prepare(near)
for q in polys(road.buffer(.002).buffer(-.002)):
    for r in [q.exterior, *q.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            m = (a + b) / 2
            if not shapely.contains_xy(near, *m): continue
            n = max(1, int(np.hypot(*(b - a)) / 5)); s = [a + (b - a) * k / n for k in range(n + 1)]
            for u, v in zip(s, s[1:]): F.append((*u, H(*u), H(*u) + kerbh(*u), *v, H(*v), H(*v) + kerbh(*v)))
c = np.array(shapely.geometry.polygon.orient(AREA).exterior.coords)      # a skirt round the rim, over the step to the coarse land outside
for a, b in zip(c, c[1:]):
    n = max(1, int(np.hypot(*(b - a)) / 10)); s = [a + (b - a) * k / n for k in range(n + 1)]
    if (abs(a[1] - 640) < .1 and abs(b[1] - 640) < .1) or (max(a[1], b[1]) < 700.1 and max(a[0], b[0]) < -299.9): continue
    for u, v in zip(s, s[1:]): F.append((*u, H(*u) - 1.5, H(*u), *v, H(*v) - 1.5, H(*v)))
with open(f"{OUT}/north_ground.bin", "wb") as f:
    f.write(struct.pack("<i", len(L)))
    for k, t in L.items(): f.write(struct.pack("<B", len(k)) + k.encode()); a = np.array(t, "<f4").reshape(-1, 9); f.write(struct.pack("<i", len(a)) + a.tobytes()); print(k, len(a), end="  ")
    a = np.array(F, "<f4"); f.write(struct.pack("<i", len(a)) + a.tobytes()); print("kerb faces", len(a), "trees", len(TR))
    f.write(struct.pack("<i", len(SP)));  [f.write(struct.pack("<B", len(n)) + n.encode()) for n in SP]; f.write(struct.pack("<i", len(TR)) + np.array(TR, "<f4").tobytes())
