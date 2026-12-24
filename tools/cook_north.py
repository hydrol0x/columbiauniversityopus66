#!/usr/bin/env python3
"""Streets of Manhattanville and the head of Riverside Drive, 124th to 129th Street, from the park to Amsterdam Avenue -> assets/world/north_ground.bin.
The detailed ground of cook_world.py ends at y = 640 and that of cook_riverpark.py at y = 700; this carries roads, kerbs, pavements, yards, the lawn and woods
round the Drive and the street trees on to y = 980, draped on terrain.bin and north_z.bin (heights of the 2017 lidar, 4 m grid, see northHeights() in src/area_north.cpp).
  cook_north.py RAWDIR RIVERCACHE [WORLDDIR]      (RAWDIR: what fetch_geodata.py wrote, RIVERCACHE: the layers cook_riverside.py keeps). Read by northGround()."""
import sys, os, json, math, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import ll2loc
import earcut
from cook_north_lines import PLATEAU, WALLS, HEX
RAW, RIV = sys.argv[1:3]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "assets", "world")
def lines(n, d): return [np.array([ll2loc(*c[:2]) for c in r]) for f in json.load(open(f"{d}/{n}.geojson"))["features"] if f["geometry"] for r in ([f["geometry"]["coordinates"]] if f["geometry"]["type"] == "LineString" else f["geometry"]["coordinates"])]
SH = next(c for c in (r[(r[:, 1] > 660) & (r[:, 1] < 1010) & (r[:, 0] < -500)] for r in lines("shoreline", RIV)) if len(c)); SH = SH[np.argsort(SH[:, 1])]; STRIP = Polygon([*map(tuple, SH), (-470, 1010), (-470, 660)]).buffer(0).intersection(box(-600, 700, -470, 980))      # from the river to the bank
AREA = unary_union([box(-300, 640, 180, 700), box(-470, 700, 180, 980), STRIP])      # the same rectangles stand in northBox() of src/area_north.cpp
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
Q = np.load(f"{RIV}/north_river.npz"); Q = {k: (-600., 692., 1., Q[k].shape[1], Q[k].shape[0], Q[k]) for k in Q.files}
HD = np.load(f"{RIV}/north_head.npz"); HD = {k: (-474., 770., 1., HD[k].shape[1], HD[k].shape[0], HD[k]) for k in HD.files}; shapely.prepare(PLATEAU)
def H(x, y, deck=False):
    h = H0(x, y)
    if -470 < x < -342 and 772 < y < 928:
        k = ss(772, 790, y) * (1 - ss(905, 928, y)) * ss(-470, -462, x) * (1 - ss(-362, -342, x)); v = at(HD["top" if shapely.contains_xy(PLATEAU, x, y) else "bank"], x, y)
        if 854 < y < 872 and -433 < x < -396.5 and not shapely.contains_xy(PLATEAU, x, y): u = min(1, max(0, (872 - y) / 4)) * min(1, max(0, (x + 433) / 3), max(0, (-396.5 - x) / 3.5)); v += (18.1 + (x + 428) / 27 * .5 - v) * u      # the walk that goes through under the roadway
        h += (v - h) * k
    if x > -466 and not deck: return h
    v = at(Q["deck"], x, y) if deck else max(.8, at(Q["south" if y < 938.5 else "north"], x, y)); k = ss(700, 712, y) * (1 if deck else 1 - ss(-476, -466, x)); return h + (v - h) * k
def H0(x, y):      # the same mix as northHeights(): survey grid inside, coarse terrain at its rims
    k = ss(640, 656, y) * (1 - ss(950, 985, y)) * ss(-590, -560, x) * (1 - ss(150, 185, x)); return (1 - k) * (at(G[0], x, y) if y < 700 else at(G[1], x, y)) + k * at(N, x, y)
W = unary_union([box(-470, 700, -300, 980), STRIP])      # the head of the Drive and the strip along the river
bridge = unary_union([q for f in load("transpstruct", RIV) for q in toloc(f["geometry"]) if q.bounds[0] < -400 and q.bounds[2] > -400]); bridge = bridge.union(box(-428, 857, -402.5, 990)).difference(box(-500, 0, 0, 857)).buffer(0)      # deck of the viaduct, drawn by src/area_drive.cpp
RB = [q.intersection(W) for f in load("roadbed", RIV) for q in toloc(f["geometry"])]; big = lambda q: q.bounds[0] < -505 and q.bounds[2] < -480 and q.area > 700      # the carriageways of the parkway, the ramp from 125th Street
hwy = unary_union([q for q in RB if big(q)]); hx = [q for q in RB if big(q)]; ramp = unary_union([q for q in hx if q.bounds[1] > 730]); hwy = unary_union([q for q in hx if q.bounds[1] < 730]).difference(ramp).intersection(box(-600, 700, -470, 938.5)).buffer(0)
kerbm = unary_union([q for f in load("median", RIV) if f["properties"].get("sub_code") == "360060" for q in toloc(f["geometry"])]).intersection(box(-600, 700, -470, 938.5)); hwy = hwy.difference(kerbm).buffer(0)
def west(y): i = unary_union([hwy, ramp]).intersection(LineString([(-600, y), (-470, y)])); return i.bounds[0]
WE = np.array([(west(y), y) for y in np.arange(700.01, 938, 4)]); cherry = Polygon([*((x - 4.4, y) for x, y in WE), *((x - 1.25, y) for x, y in WE[::-1])]).buffer(0).intersection(STRIP)
RL = [r for r in lines("railline", RIV)]; TK = [r[(r[:, 0] < -470) & (r[:, 1] > 600) & (r[:, 1] < 1100)] for r in RL]; TK = [r for r in TK if len(r) > 1 and r[:, 1].min() < 720]; TK = [r[np.argsort(r[:, 1])] for r in TK]; ballast = unary_union([Polygon([*((x - 2.7, y) for x, y in r), *((x + 2.6, y) for x, y in r[::-1])]).buffer(0) for r in TK]).buffer(1).buffer(-1).intersection(STRIP).intersection(box(-600, 700, -470, 938.5))
rip = STRIP.intersection(LineString(SH).buffer(6.5)).difference(cherry.buffer(.4)); special = unary_union([hwy, ramp, cherry, ballast, rip, kerbm])
special = special.union(box(-427.65, 857, -402.64, 880.5).difference(box(-430, 859.2, -400, 865.8)))      # solid under the first span but for the vaulted walk
road = unary_union([q for f in load("roadbed") for q in toloc(f["geometry"])] + [q for q in RB if not big(q)]).difference(bridge.intersection(box(-500, 0, 0, 935))).intersection(AREA).buffer(.05).buffer(-.05)
green = unary_union([q for f in load("openspace") if f["properties"].get("park_name") == "Greenstreet" for q in toloc(f["geometry"])]).intersection(W); road = road.difference(green.buffer(.18)).buffer(0)
tri = Polygon([(-411.2, 834.2), (-413.4, 833.4), (-418, 818), (-423, 803), (-421.8, 799.6), (-418, 800.4), (-408, 801.6), (-398.4, 802), (-395.2, 804.2), (-402, 815), (-409, 831)]).buffer(-.5).buffer(.5); APRON = unary_union([g for g in polys(green) if tri.centroid.within(g)]).difference(tri).buffer(0); green = green.difference(APRON)      # the island between the arms: lawn in the middle, concrete round it
road = road.difference(special).buffer(0); curb = road.buffer(.18, join_style=2).difference(road).difference(special).intersection(AREA)
def park_walk(f, q): return q.intersects(W) and not q.is_empty and (f["properties"].get("sub_code") == "380010" or q.centroid.x < -330 and q.centroid.y < 812)      # asphalt; the others are slabs of concrete
SW = [(f, q) for f in load("sidewalk") for q in toloc(f["geometry"])]; SR = [(f, q.intersection(W)) for f in load("sidewalk", RIV) for q in toloc(f["geometry"])]
walk = unary_union([q for f, q in SW + SR if not park_walk(f, q)]).intersection(AREA).difference(unary_union([road, curb, green, bridge, special])).buffer(0)
path = unary_union([q for f, q in SW + SR if park_walk(f, q)]).intersection(W).difference(unary_union([road, curb, green, walk, special])).buffer(0)
BANK = unary_union([box(-402.68, 847.45, -396, 857.3), box(-431, 847.7, -427.55, 857.3)]); walk = walk.union(box(-427.55, 846.9, -425.2, 857)).difference(road).difference(curb).buffer(0); walk = walk.difference(BANK); path = path.difference(BANK)      # behind the pedestals the bank falls away
path = path.difference(APRON); walk = walk.union(APRON).difference(road).difference(curb).buffer(0); hexw = unary_union([walk, path]).intersection(HEX.difference(APRON)).buffer(0); walk = walk.difference(HEX.difference(APRON)).buffer(0); path = path.difference(HEX).buffer(0); low = unary_union(WALLS).buffer(.24, cap_style=2).union(box(-402.68, 847.45, -402.64, 857)).union(box(-427.65, 847.7, -427.55, 857)).difference(unary_union([walk, path.intersection(PLATEAU), road, curb])).buffer(0); walk, path, hexw = (g.difference(low).buffer(0) for g in (walk, path, hexw)); special = special.union(low).union(hexw)
def feet():      # outlines of the houses that the engine builds; what has been pulled down since the footprints were drawn is open ground
    d = open(f"{OUT}/buildings.bin", "rb").read(); n = struct.unpack_from("<i", d)[0]; p = 4; out = []
    for _ in range(n):
        b, z0, cx, cy = struct.unpack_from("<i", d, p)[0], *struct.unpack_from("<f", d, p + 12), *struct.unpack_from("<ff", d, p + 20); p += 28
        for k in range(4): p += 1 + d[p]
        m = struct.unpack_from("<i", d, p)[0]; p += 4
        for _ in range(m):
            t, k = chr(d[p]), d[p + 1]; p += 2
            if t in "GR" and k > 2 and 600 < cy < 980 and b not in (1091635, 1059981, 1000000): g = Polygon(np.frombuffer(d, "<i2", k * 3, p).reshape(-1, 3)[:, :2] / 100. + [cx, cy]).buffer(0); out.append(g)
            p += k * 6
    return unary_union(out).buffer(-.35)
foot = feet()
rest = W.difference(unary_union([road, curb, walk, path, foot, special])).buffer(0)
def park(n): return unary_union([q for f in load("openspace") if f["properties"].get("park_name") == "Riverside Park" for q in toloc(f["geometry"]) if (q.bounds[0] < -430) == n])
wood = rest.intersection(unary_union([park(False).difference(green), Polygon([(-470, 700), (-455, 700), (-455, 750), (-436, 800), (-446, 846), (-428, 857), (-428, 936), (-470, 936)]), box(-404, 846, -385, 900), Polygon([(-446.5, 812), (-446.5, 849), (-440, 860), (-426, 860), (-426, 846), (-444, 830)]), *(q.intersection(STRIP) for f in load("openpark", RIV) for q in toloc(f["geometry"]) if q.centroid.x > -480 or q.area > 2e4 and q.bounds[2] > -330)])).difference(green).buffer(0); lawn = rest.intersection(unary_union([park(True), green, STRIP.intersection(box(-600, 700, -470, 938.5))])).difference(wood).buffer(0)
yard = AREA.difference(unary_union([road, curb, walk, path, wood, lawn, foot, special]))
dry = box(-428.4, 880, -401.6, 937).intersection(unary_union([yard, wood, lawn])); yard, wood, lawn = (g.difference(dry).buffer(0) for g in (yard, wood, lawn))      # under the viaduct no rain falls and no grass grows
osm = json.load(open(f"{RAW}/osm.json"))["elements"]
ways = [(e, [ll2loc(q["lon"], q["lat"]) for q in e["geometry"]]) for e in osm if e["type"] == "way" and e.get("geometry") and e.get("tags", {}).get("footway") == "crossing"]
ramps = np.array([ll2loc(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e.get("tags", {}).get("barrier") == "kerb"] + [q for e, L in ways for q in (L[0], L[-1])] or [(1e6, 1e6)])
LOW = unary_union([hwy, ramp, cherry, ballast, rip]).buffer(.03); shapely.prepare(LOW)
def kerbh(x, y): return 0 if shapely.contains_xy(LOW, x, y) else .15 * min(1, max(.1, (np.min(np.hypot(ramps[:, 0] - x, ramps[:, 1] - y)) - 1.0) / 1.4))
def drape(g, up, deck=False):      # every surface is cut along the same lines, 4 m apart on the slopes, 8 m in the streets: neighbours share their corners and no slit opens between them
    out = []
    for cell, q in [(c, q) for c, half in ((4, box(-700, 600, -300, 1200)), (8, box(-300, 600, 400, 1200))) for q in polys(shapely.set_precision(g, .005).intersection(half))]:
        shapely.prepare(q); x0, y0, x1, y1 = q.bounds
        for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
            col = q.intersection(box(i * cell, y0 - 1, (i + 1) * cell, y1 + 1))
            if col.is_empty: continue
            for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
                for r in polys(col.intersection(box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                    if r.area < 1e-2: continue
                    if cell > 4 and r.bounds[0] == -300: r = Polygon([v for u, w in zip(r.exterior.coords, r.exterior.coords[1:]) for v in ((u, (-300, j * cell + 4)) if u[0] == w[0] == -300 and min(u[1], w[1]) < j * cell + 4 < max(u[1], w[1]) else (u,))], r.interiors)      # the corners of the finer cells next door
                    V, T = earcut.triangulate(r); Z = [H(x, y, deck) + (kerbh(x, y) if up else 0) for x, y in V]
                    for a, b, c in T: out.append((*V[a], Z[a], *V[b], Z[b], *V[c], Z[c]))
    return out
L = {"road": drape(road, 0), "curb": drape(curb, 1), "sidewalk": drape(walk, 1), "yard": drape(yard, 1), "rp_path": drape(path, 1), "rp_hex": drape(hexw, 1), "rp_wood": drape(wood, 1), "rp_grass": drape(lawn, 1), "rp_dirt": drape(dry, 1)}
M = {f["geometry"]["coordinates"][0][0][0][0]: q for f in load("median", RIV) if f["properties"].get("sub_code") == "360010" for q in toloc(f["geometry"])}      # painted buffers: a line round each, bars across every 6 m, yellow slants round the triangle
white, yellow = [], []
for q in M.values():
    q = q.intersection(W).difference(bridge).buffer(0)
    if q.is_empty: continue
    if q.bounds[2] - q.bounds[0] > 40: yellow += [q.difference(q.buffer(-.12))] + [LineString([(-460, c - 45), (-360, c + 55)]).buffer(.13, cap_style=2).intersection(q) for c in np.arange(700, 930, 3.6)]
    else: white += [q.difference(q.buffer(-.13))] + [LineString([(-470, c + 12), (-330, c - 12)]).buffer(.11, cap_style=2).intersection(q) for c in np.arange(690, 900, 6.2)]
side = road.intersection(road.boundary.intersection(Polygon([(-406, 866), (-398, 866), (-398, 846), (-384, 822), (-370, 796), (-378, 796), (-398, 818), (-407, 846)])).buffer(2.75)).intersection(box(-406.5, 799, -370, 865))      # at the east kerb no car may stand: white slants
LP = Polygon([(-450, 775), (-434, 786.4), (-424, 795.2), (-412, 799.7), (-400, 799.8), (-390, 797.6), (-385, 795.2), (-374, 786), (-374, 775)]); loop = [q.intersection(LP) for q in yellow]; yellow = [q.difference(LP) for q in yellow]; white += loop + [side.difference(side.buffer(-.12)).difference(curb.buffer(.35))] + [LineString([(-420, c + 9), (-360, c - 17)]).buffer(.13, cap_style=2).intersection(side) for c in np.arange(780, 890, 3.5)]
inner = road.buffer(-.12); L["rp_line"] = drape(unary_union(white).intersection(inner), 0); L["rp_yellow"] = drape(unary_union(yellow).intersection(inner).difference(unary_union(white).buffer(.05)), 0)
for k in ("rp_line", "rp_yellow"): L[k] = [tuple(v + .012 if i % 3 == 2 else v for i, v in enumerate(t)) for t in L[k]]
L["rp_hwy"] = drape(hwy, 0, True); L["rp_hkerb"] = [tuple(v + .14 if i % 3 == 2 else v for i, v in enumerate(t)) for t in drape(kerbm, 0, True)]; L["rp_slab"] = drape(ramp, 0); L["rp_cherry"] = drape(cherry, 0); L["rp_ballast"] = drape(ballast, 0); L["rp_rip"] = drape(rip, 0)
def row(y, k): i = hwy.intersection(LineString([(-600, y), (-470, y)])); g = sorted((q.bounds[0], q.bounds[2]) for q in getattr(i, "geoms", [i]) if q.length > 5); return g[k] if len(g) == 2 else None
ys = [y for y in np.arange(700.02, 938.4, 4) if row(y, 0)]; hp = []; edge = lambda k, e, o: np.array([(row(y, k)[e] + o, y) for y in ys])
for k in (0, 1):
    for e, o in ((0, .45), (1, -.45)): hp.append((e == 0 and k == 1 or e == 1 and k == 0, LineString(edge(k, e, o)).buffer(.055, cap_style=2)))
    for l in (1, 2):      # lanes of 3.1 m, broken lines
        c = LineString([((row(y, k)[0] + row(y, k)[1]) / 2 + (l - 1.5) * 3.1, y) for y in ys]); hp += [(False, shapely.ops.substring(c, s, s + 3).buffer(.055, cap_style=2)) for s in np.arange(2, c.length, 12.2)]
for n, f in (("rp_hwpaint", False), ("rp_yellow", True)): L[n] = L.get(n, []) + [tuple(v + .012 if i % 3 == 2 else v for i, v in enumerate(t)) for t in drape(unary_union([g for a, g in hp if a == f]).intersection(hwy), 0, True)]
SP = []; TR = []      # trees: the Parks inventory
for d in (RAW, RIV):
    for f in load("forestry_trees" if d == RAW else "trees", d):
        g, p = f["geometry"], f["properties"]
        if not g or p.get("tpstructure") not in (None, "Full") or p.get("tpcondition") == "Dead": continue
        x, y = ll2loc(*g["coordinates"][:2]); n = (p.get("genusspecies") or "").split(" - ")[-1].strip() or "Unknown"
        if not (640 < y < 978 and -580 < x < 180 and (y > 700 or x > -300)) or shapely.contains_xy(road, x, y) or shapely.contains_xy(special, x, y) or shapely.contains_xy(foot, x, y) or any((x - t[0]) ** 2 + (y - t[1]) ** 2 < 1.2 for t in TR): continue
        if n not in SP: SP.append(n)
        TR.append((x, y, min(60, max(2., float(p.get("dbh") or 6))) * .0254, SP.index(n)))
C = os.path.join(RIV, "north_crowns.npy")      # and the crowns the lidar shows on the slopes where nobody has counted them: x, y, height
if os.path.exists(C):
    slope = wood.union(Polygon([(-331, 636), (-320, 636), (-319.5, 699), (-333, 699)])); shapely.prepare(slope); OLD = [t for t in json.load(open(f"{OUT}/riverside.json"))["trees"] if t[1] > 620]      # and on the bank between the roadways, among those of the park's survey
    for x, y, h in np.load(C):
        if shapely.contains_xy(slope, x, y) and all((x - t[0]) ** 2 + (y - t[1]) ** 2 > 12 for t in TR + OLD):
            n = ("Norway maple", "American elm", "black locust", "northern red oak", "black cherry")[int(abs(x * 7 + y * 13)) % 5]
            if n not in SP: SP.append(n)
            TR.append((float(x), float(y), max(.1, (h / 20) ** 1.8 * .5), SP.index(n)))
def cells(a, b):      # a line cut where drape() cuts the surfaces beside it
    c = 4 if a[0] + b[0] < -600 else 8; t = {0., 1.}
    for k in (0, 1):
        lo, hi = sorted((a[k], b[k]))
        if hi - lo > 1e-6: t |= {(m * c - a[k]) / (b[k] - a[k]) for m in range(math.ceil(lo / c), math.floor(hi / c) + 1)}
    return [a + (b - a) * q for q in sorted(q for q in t if 0 <= q <= 1)]
F = []; near = curb.buffer(.03); shapely.prepare(near)
for q in polys(road.buffer(.002).buffer(-.002)):
    for r in [q.exterior, *q.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            m = (a + b) / 2
            if not shapely.contains_xy(near, *m): continue
            s = cells(a, b)
            for u, v in zip(s, s[1:]): F.append((*u, H(*u), H(*u) + kerbh(*u), *v, H(*v), H(*v) + kerbh(*v)))
stand = unary_union(WALLS).buffer(.3); c = np.array(shapely.segmentize(shapely.geometry.polygon.orient(PLATEAU).exterior, 1).coords)      # the edge of the raised ground where no wall stands: a sill beside the walk that goes down to the park
for a, b in zip(c, c[1:]):
    d = b - a; o = np.array([d[1], -d[0]]) / max(1e-6, np.hypot(*d)) * .02; m = (a + b) / 2
    if m[1] > 856.5 or stand.contains(Point(*m)): continue
    z = [H(*(q + s * o)) for q in (a, b) for s in (1, -1)]
    if max(z[1] - z[0], z[3] - z[2]) > .02: F.append((*a, z[0] - .05, z[1] + kerbh(*a), *b, z[2] - .05, z[3] + kerbh(*b)))
for x in range(-568, -300, 2):      # the two halves of the park meet at y = 700: a strip below the joint
    for u, v in ((x, x + 2), (x + 2, x)): F.append((u, 700., H(u, 700.) - .5, H(u, 700.) - .01, v, 700., H(v, 700.) - .5, H(v, 700.) - .01))
def skirts():      # houses that begin above the surveyed ground stand on a plinth
    d = open(f"{OUT}/buildings.bin", "rb").read(); n = struct.unpack_from("<i", d)[0]; p = 4; k0 = len(F)
    for _ in range(n):
        z0, z1, cx, cy = struct.unpack_from("<4f", d, p + 12); p += 28
        for k in range(4): p += 1 + d[p]
        m = struct.unpack_from("<i", d, p)[0]; p += 4; R = []
        for _ in range(m):
            t, k = chr(d[p]), d[p + 1]; p += 2
            if t in "GR" and k > 2 and 640 < cy < 980 and cx > -470: R.append(Polygon(np.frombuffer(d, "<i2", k * 3, p).reshape(-1, 3)[:, :2] / 100. + [cx, cy]).buffer(0))
            p += k * 6
        for q in polys(unary_union(R).buffer(.02).buffer(-.05)):
            c = np.array(shapely.segmentize(shapely.geometry.polygon.orient(q).exterior, 4).coords)
            for a, b in zip(c, c[1:]):
                g = [H(*a), H(*b)]
                if z0 - min(g) > .02 and AREA.contains(Point(*a)): F.append((*a, g[0] - .2, z0 + .05, *b, g[1] - .2, z0 + .05))
                if max(g) > z1 - .3 and AREA.contains(Point(*a)): F.append((*b, z1 - .6, g[1] + .16, *a, z1 - .6, g[0] + .16))      # a low roof below the yard behind it
    print("plinths", len(F) - k0)
skirts()
WALL = []      # sides of the raised parkway and the walls that carry street, railway and parkway up to 125th Street: x, y, foot, top at both ends
for q in polys(unary_union([hwy, kerbm]).buffer(.02)):
    c = np.array(shapely.segmentize(q.exterior, 4).coords)
    for a, b in zip(c, c[1:]):
        if max(a[1], b[1]) > 700.3: o = np.array([b[1] - a[1], a[0] - b[0]]) / max(1e-6, np.hypot(*(b - a))) * .3 * (1 if q.exterior.is_ccw else -1); WALL.append((*a, min(H(*(a + o)), H(*(a + o * 4))) - .5, H(*a, True), *b, min(H(*(b + o)), H(*(b + o * 4))) - .5, H(*b, True)))
for q in polys(unary_union([hwy, kerbm]).buffer(.02)):      # where the ground stands higher than the edge of the parkway
    c = np.array(shapely.geometry.polygon.orient(q).exterior.coords)
    for a, b in zip(c, c[1:]):
        s = cells(a, b)
        for u, v in zip(s, s[1:]):
            g = H(*u), H(*v); k = H(*u, True), H(*v, True)
            if max(g[0] - k[0], g[1] - k[1]) > .01: F.append((*v, k[1] - .05, g[1] + .01, *u, k[0] - .05, g[0] + .01))
for q in polys(kerbm):
    c = np.array(shapely.geometry.polygon.orient(q).exterior.coords)
    for a, b in zip(c, c[1:]):
        s = cells(a, b)
        for u, v in zip(s, s[1:]): F.append((*u, H(*u, True) - .05, H(*u, True) + .14, *v, H(*v, True) - .05, H(*v, True) + .14))
cut = [x for x in np.arange(-560, -465, 2.) if (x > -473 or STRIP.contains(Point(x, 938.5))) and not hwy.buffer(.5).contains(Point(x, 938.3))]
for u in cut:
    a, b, c, d = H(u, 938.4), H(u + 2, 938.4), H(u, 938.6), H(u + 2, 938.6)
    if max(a - c, b - d) > .05: WALL.append((u, 938.5, c - .6, a + .02, u + 2, 938.5, d - .6, b + .02))
c = np.array(shapely.geometry.polygon.orient(AREA).exterior.coords)      # a skirt round the rim, over the step to the coarse land outside
for a, b in zip(c, c[1:]):
    n = max(1, int(np.hypot(*(b - a)) / 10)); s = [a + (b - a) * k / n for k in range(n + 1)]
    if min(a[0], b[0]) < -472 and max(a[1], b[1]) < 979.5: continue
    if (abs(a[1] - 640) < .1 and abs(b[1] - 640) < .1) or (max(a[1], b[1]) < 700.1 and max(a[0], b[0]) < -299.9): continue
    for u, v in zip(s, s[1:]): F.append((*u, H(*u) - 1.5, H(*u), *v, H(*v) - 1.5, H(*v)))
with open(f"{OUT}/north_ground.bin", "wb") as f:
    f.write(struct.pack("<i", len(L)))
    for k, t in L.items(): f.write(struct.pack("<B", len(k)) + k.encode()); a = np.array(t, "<f4").reshape(-1, 9); f.write(struct.pack("<i", len(a)) + a.tobytes()); print(k, len(a), end="  ")
    a = np.array(F, "<f4"); f.write(struct.pack("<i", len(a)) + a.tobytes()); print("kerb faces", len(a), "trees", len(TR))
    f.write(struct.pack("<i", len(SP)));  [f.write(struct.pack("<B", len(n)) + n.encode()) for n in SP]; f.write(struct.pack("<i", len(TR)) + np.array(TR, "<f4").tobytes())
raw = [q for f in load("roadbed", RIV) for q in toloc(f["geometry"]) if q.bounds[1] < -4000]; DK = []      # on over 125th Street: y, west and east edge of both carriageways, height
for y in [938.5, *np.arange(946, 1187, 12)]:
    i = sorted((g.bounds[0], g.bounds[2]) for q in raw for g in getattr(q.intersection(LineString([(-600, y), (-440, y)])), "geoms", [q.intersection(LineString([(-600, y), (-440, y)]))]) if g.length > 5)
    if len(i) == 2: DK.append([round(float(v), 2) for v in (y, *i[0], *i[1], at(Q["deck"], (i[0][1] + i[1][0]) / 2, min(y, 984)))])
def grid(r): return [[round(float(x), 2), round(float(y), 2)] for x, y in r]
def tab(f): return grid([(f(y), y) for y in np.arange(700.5, 938, 6)])
mid = lambda k: tab(lambda y: sum(row(y, k)) / 2); over = lambda k: [[round((d[1 + 2 * k] + d[2 + 2 * k]) / 2, 2), d[0]] for d in DK[1:]]; ends = lambda k, e, o: tab(lambda y: row(y, k)[e] + o)      # what area_riverside.cpp puts along its lines goes on along these
json.dump({"parkway": {"S": mid(0) + over(0), "N": mid(1) + over(1)}, "guardrails": [{"side": "nb_west", "kind": "wbeam", "p": ends(1, 0, -.75)}, {"side": "nb_east", "kind": "wbeam", "p": ends(1, 1, .6)}, {"side": "sb_west", "kind": "relief_wall", "p": tab(lambda y: west(y) - .6)}],
    "deck": DK, "fences": [{"kind": "pipe", "h": 1.1, "p": tab(lambda y: west(y) - 4.75)}, {"kind": "picket", "h": 1.1, "p": [[-459.1, 698], [-459.9, 712], [-460.3, 728], [-460.0, 744], [-458.4, 760], [-455.6, 774], [-451.4, 787], [-446.6, 797]]}], "tracks": [grid(r[r[:, 1] > 700]) for r in TK], "shore": grid(SH[(SH[:, 1] > 700) & (SH[:, 1] < 985)]), "lamps": [{"x": round(west(y) - .5, 2), "y": float(y), "h": 9.1, "arms": "east"} for y in (736, 781, 826, 871, 916)], "walls": [[round(float(v), 2) for v in q] for q in WALL]}, open(f"{OUT}/north_river.json", "w"), separators=(",", ":")); print("walls", len(WALL), "tracks", len(TK))
