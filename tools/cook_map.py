#!/usr/bin/env python3
"""The map of the whole area (key M, src/mapview.cpp) -> assets/world/map.bin: flat outlines, drawn from what the world itself is built of, so the map is always true to the ground one walks on.
Run after a change of the ground or of buildings.bin: python3 tools/cook_map.py [PICTURE.png]. Needs numpy and shapely.

    "MAP1", int32 number of layers; each: uint8 kind, int32 vertices, int32 triangles, int32 points of outlines, int32 lines;
    vertices int16 x y (5 cm), triangles 3 x uint32, points int16 x y, lines uint16 length (a closed ring is said by its first point standing again at the end)
    int32 number of names; each: uint8 kind, float x y (metres), float width there (0: free), float height there, float turn in degrees, uint8 length and the text
"""
import hashlib, json, math, os, re, struct, sys
import multiprocessing as mp
import numpy as np, shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = R + "/assets/world/"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from earcut import triangulate
ALL = box(-640, -1240, 700, 740); CAMPUS = box(-126.5, -264, 330, 206); UPPER = shapely.union(box(-126.5, -88, 126.5, 206), box(126.5, -100, 330, 60))
WATER, BLOCK, GREEN, PATH, SAND, STEPS, POND, OTHER, OURS, KIN, FIELD = range(11)
KIND = {BLOCK: "sidewalk curb yard median gravel granite limestone palestone pinkgranite concrete litter closewall closedrive playcourt rp_slab", GREEN: "lawn ivy mulch parkgrass leafbed bedsoil rp_grass rp_dirt rp_wood rp_cherry rp_rip rp_ballast",
        PATH: "parkpath rp_path rp_hex", SAND: "brick hex courtbrick panel plaza flagstone aggregate plazabrick chapelwalk deckbrick bandx bandy bandr courtslab greywalk deckew platex platey bluestone pupinpav"}
def mesh(f):      # the ground files: name, triangles of three points
    d = open(W + f, "rb").read(); p = 4; G = {}
    for _ in range(struct.unpack_from("<i", d, 0)[0]): L = d[p]; s = d[p + 1:p + 1 + L].decode(); p += 1 + L; t, = struct.unpack_from("<i", d, p); p += 4; G[s] = np.frombuffer(d, "<f4", t * 9, p).reshape(-1, 3, 3)[..., :2]; p += t * 36
    return G
def park(f):      # riverpark.bin, morningpark.bin: name, points, corners
    d = open(W + f, "rb").read(); p = 4; G = {}
    for _ in range(struct.unpack_from("<i", d, 0)[0]):
        L = d[p]; s = d[p + 1:p + 1 + L].decode(); p += 1 + L; n, = struct.unpack_from("<i", d, p); p += 4; st = next(q for q in (12, 16, 20, 24) if 0 <= struct.unpack_from("<i", d, p + n * q)[0] < 9_000_000 and struct.unpack_from("<i", d, p + n * q)[0] % 3 == 0 and (n == 0 or np.frombuffer(d, "<u4", min(30, struct.unpack_from("<i", d, p + n * q)[0]), p + n * q + 4).max(initial=0) < n))
        v = np.frombuffer(d, "<f4", n * st // 4, p).reshape(n, -1)[:, :2]; p += n * st; t, = struct.unpack_from("<i", d, p); p += 4; G[s] = v[np.frombuffer(d, "<u4", t, p).reshape(-1, 3)]; p += t * 4
    return G
def patch(a): return shapely.union_all(shapely.buffer(shapely.polygons(a[0]), a[1], join_style="mitre", quad_segs=1))
def tiles(g, size=80):      # cut into squares: earcut loses its way in one outline with hundreds of holes, and what is out of sight need not be drawn
    x0, y0, x1, y1 = g.bounds
    if max(x1 - x0, y1 - y0) < size * 1.6: return [g]
    shapely.prepare(g); return [p for i in range(math.floor(x0 / size), math.ceil(x1 / size)) for j in range(math.floor(y0 / size), math.ceil(y1 / size)) for q in [box(i * size, j * size, (i + 1) * size, (j + 1) * size)] if g.intersects(q) for p in polys(g.intersection(q), .01)]
def join(tris, gap=.06):      # what was joined once is kept in the folder MAPKEEP, if that is set: names and lots are then tried in seconds
    d = os.environ.get("MAPKEEP"); f = d and d + "/" + hashlib.sha1(np.concatenate(tris or [np.zeros((0, 3, 2), "f4")]).tobytes()).hexdigest() + ".wkb"
    if f and os.path.exists(f): return shapely.from_wkb(open(f, "rb").read())
    g = joined(tris, gap); f and open(f, "wb").write(shapely.to_wkb(g)); return g
def joined(tris, gap):
    t = np.concatenate(tris).astype(float) if tris else np.zeros((0, 3, 2)); a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; t = t[(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > 1e-4) & (np.abs(t).max((1, 2)) < 3000)]
    if not len(t): return Polygon()
    c = t.mean(1); q = np.floor(c / 60).astype(int); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); part = POOL.map(patch, [(t[inv == k], gap) for k in range(inv.max() + 1)], chunksize=8)      # piece by piece: far quicker than all at once
    return shapely.union_all(part).buffer(-gap, join_style="mitre")
def polys(g, least): return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > least]
def calm(g, tol, least, hole):      # fewer points; crumbs and pinholes out
    o = []
    for p in polys(shapely.make_valid(shapely.simplify(g, tol)), least): o.append(Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > hole]))
    return MultiPolygon(o)
def houses():      # 1059497: East Campus and International Affairs stand on one deck, which is no house
    d = open(W + "buildings.bin", "rb").read(); p = 4; out = []
    for _ in range(struct.unpack_from("<i", d, 0)[0]):
        b, yr, lv, z0, z1, cx, cy = struct.unpack_from("<iiiffff", d, p); p += 28; s = []; roof = []
        for k in range(4): L = d[p]; s.append(d[p + 1:p + 1 + L].decode("utf8", "replace")); p += 1 + L
        m, = struct.unpack_from("<i", d, p); p += 4; near = ALL.contains(Point(cx, cy))
        for i in range(m):
            t, q = d[p], d[p + 1]; p += 2
            if near and chr(t) == "R" and q > 2 and (b != 1059497 or struct.unpack_from("<h", d, p + 4)[0] > 1300): roof.append(shapely.make_valid(Polygon(np.frombuffer(d, "<i2", q * 3, p).reshape(-1, 3)[:, :2] / 100 + [cx, cy])))
            p += q * 6
        if roof:
            g = shapely.union_all([r.buffer(.05, join_style="mitre") for r in roof if r.area > .5]); g = calm(g.buffer(.25, join_style="mitre").buffer(-.3, join_style="mitre"), .18, 6, 6)
            if not g.is_empty: out.append((b, s[0], z1 - z0, g))
    return out
def main():
    F = json.load(open(W + "features.json")); RV = json.load(open(W + "riverside.json")); own = json.load(open(R + "/tools/map_own.json")); L = {k: [] for k in KIND}; of = {n: k for k, v in KIND.items() for n in v.split()}; roads = []
    P1, P2 = park("riverpark.bin"), park("morningpark.bin"); cut = join([t for G in (P1, P2) for t in G.values()]); inPark = {k: [] for k in ("path", "green", "road", "skip")}
    for f in ("ground.bin", "north_ground.bin", "south_ground.bin", "south_far.bin", "close_ground.bin"):
        for s, t in mesh(f).items():
            if s in ("road", "rp_hwy"): roads.append(t)
            elif s in of: L[of[s]].append(t)
    seen = {}
    for G in (P1, P2):
        for s, t in G.items(): seen[s] = len(t); inPark["skip" if any(w in s for w in ("paint", "yellow", "line", "edge", "hkerb", "safe")) else "path" if any(w in s for w in ("path", "hex", "walk", "side", "pav", "slab", "asph", "granite", "conc", "play", "court", "step", "curb", "kerb", "brick", "plat")) else "road" if any(w in s for w in ("road", "hwy")) else "green"].append(t)
    print("parks:", seen); J = {k: join(v) for k, v in L.items()}; road = join(roads); pk = {k: join(v) for k, v in inPark.items()}
    for k in J: J[k] = J[k].difference(cut)
    more = lambda q: unary_union([box(*b) if len(b) == 4 else Polygon(b) for b in q])      # laid by the program itself, not in the ground files: Revson Plaza (area_revson.cpp), the lawns of Barnard College (b_barnard.cpp)
    J[BLOCK] = unary_union([J[BLOCK], more([(127.5, -87.5, 315, 58)])]); lawns = more(LAWNS); J[SAND] = unary_union([J[SAND], more([(120.3, -71.2, 162, -13.2), (148.6, -24.2, 247, 51.2)]).difference(lawns)]); J[GREEN] = unary_union([J[GREEN], lawns])
    road = unary_union([road.difference(cut), pk["road"]]); walks = J[SAND].intersection(CAMPUS); J[BLOCK] = unary_union([J[BLOCK], J[SAND]]); J[GREEN] = unary_union([J[GREEN], pk["green"]]); J[PATH] = unary_union([J[PATH], pk["path"]])
    holes = unary_union([Polygon(h) for g in polys(unary_union([join(v) for v in inPark.values()]).buffer(.1), 0) for h in g.interiors if Polygon(h).area < 9000]).difference(road); J[GREEN] = unary_union([J[GREEN], holes.difference(J[PATH]).difference(J[BLOCK])])      # rocks and beds that are models and no ground
    near = unary_union([J[BLOCK].intersection(UPPER), walks.intersection(UPPER)]).difference(box(-200, -90, 340, -82)); B = houses(); print(len(B), "buildings")
    shore = max((l for l in RV["shore"]["line"]), key=len); river = Polygon([(-2000, shore[0][1])] + shore + [(-2000, shore[-1][1])]).buffer(0)
    for k in J: J[k] = J[k].difference(river)
    road = road.difference(river); out = {BLOCK: calm(J[BLOCK].difference(road), .12, 3, 3), GREEN: calm(J[GREEN], .15, 2.5, 2), PATH: calm(J[PATH].difference(road), .12, 2, 2), WATER: river}
    out[POND] = Polygon([q[:2] for q in json.load(open(W + "morningpark.json"))["water"]["rings"][0]]).buffer(0).simplify(.15); sand = J[SAND].intersection(UPPER); out[SAND] = calm(sand.buffer(.4, join_style="mitre").buffer(-.4, join_style="mitre"), .1, 1, 1.5); out[STEPS] = MultiPolygon([box(*s["r"]) for s in F["stairs"]])
    kin = lambda n, s="": OURS if n in own["ours"] or s in own["names"] else KIN if n in own["kin"] else OTHER; H = {k: [g for b, s, h, g in B if kin(b, s) == k] for k in (OTHER, OURS, KIN)}
    lay = [(k, out[k]) for k in (WATER, BLOCK, GREEN, PATH, POND, SAND, STEPS)]; blob = b""; n = 0; total = 0
    for k, g in lay + [(k, H[k]) for k in (OTHER, KIN, OURS)]:
        V, T, Q, N = [], [], [], []
        for p in [p for h in (g if isinstance(g, list) else [shapely.make_valid(g).intersection(ALL.buffer(1500 if k == WATER else 0))]) for q in polys(h, 0) for p in (tiles(q) if k in (BLOCK, GREEN, PATH, SAND) else [q])]:
            p = shapely.geometry.polygon.orient(p); rings = [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]; pts, tri = triangulate(p); T += list(tri.ravel() + len(V)); V += list(pts)
            if k in (OTHER, KIN, OURS, STEPS): N += [len(r) + 1 for r in rings]; Q += [q for r in rings for q in list(r) + [r[0]]]
        blob += struct.pack("<Biiii", k, len(V), len(T) // 3, len(Q), len(N)) + np.clip(np.round(np.array(V).reshape(-1, 2) * 20), -32767, 32767).astype("<i2").tobytes() + np.array(T, "<u4").tobytes() + np.clip(np.round(np.array(Q, float).reshape(-1, 2) * 20), -32767, 32767).astype("<i2").tobytes() + np.array(N, "<u2").tobytes(); n += 1; print("layer", k, len(V), "points", len(T) // 3, "triangles", len(N), "outlines")
    M = labels(F, B, kin); blob += struct.pack("<i", len(M))
    for k, x, y, w, h, r, s in M: b = s.encode()[:250]; blob += struct.pack("<B5fB", k, x, y, w, h, r, len(b)) + b
    f = W + "map.bin"; open(f + ".new", "wb").write(b"MAP1" + struct.pack("<i", n) + blob); os.replace(f + ".new", f); print(f, len(blob) // 1024, "KB,", len(M), "names")
# names: kind 0 a building (written inside its outline), 1 a street, 2 a large area or park, 3 a small place outdoors, 4 a gate (turn: where the arrow points), 5 a station of the subway
HALLS = """Low Library:0,0|Butler Library:0,-236|John Jay:86,-249|Hartley:108,-170|Wallach:108,-216|Hamilton:86,-129|Kent:86,-80|Philosophy:109,-40|Buell:59,-34|St. Paul's:86,0|Avery:64,40|Fayerweather:109,40|Schermerhorn:88,89|Schermerhorn\nExtension:108,118|Fairchild:62,144
Mudd:77,186|Computer\nScience:99,157|Schapiro\nCEPSR:1,178|Pupin:-62,189|Northwest\nCorner:-107,170|Chandler:-108,116|Havemeyer:-82,94|Uris:0,104|Mathematics:-109,41|Earl:-83,0|Lewisohn:-109,-39|Dodge:-86,-80|Pulitzer:-86,-129|Furnald:-108,-162|Lerner Hall:-86,-219|Carman:-88,-251
Greene (Law):179,-56|Casa\nItaliana:155,5|International\nAffairs:190,38|East\nCampus:262,20|Heyman\nCenter:264,42|Faculty\nHouse:262,-50|President's\nHouse:276,-77|Wien:237,-62|Butler Hall:259,117|Warren:163,-166|School of\nSocial Work:174,336|Lenfest:208,315|Plimpton:165,278
Interchurch\nCenter:-279,175|Knox:-194,294|Riverside\nChurch:-290,318|Union Theological\nSeminary:-218,268|Grace Dodge:47,282|Horace Mann:-103,260|Thorndike:-63,281|Macy:-19,279|Zankel:-13,250|Russell:50,242|Thompson:-70,242|Whittier:105,260|Bancroft:43,323|Milbank:-194,179|Altschul:-211,119|Diana\nCenter:-173,114
Milstein:-212,67|Barnard Hall:-205,3|Sulzberger:-179,-40|Hewitt:-217,-56|Brooks:-196,-80|Reid:-168,-60|Elliott:-263,124|Schapiro:-230,-167|River:-275,-292|McBain:-104,-372|Armstrong:-105,-406|Hogan:-102,-294|Broadway\nResidence:-97,-320|Watt:-62,-332|Ruggles:76,-293
Manhattan School\nof Music:-196,421|Jewish Theological\nSeminary:-70,425|International\nHouse:-276,555|P.S. 36:200,419|Cathedral of\nSt. John the Divine:240,-440|Mount Sinai\nMorningside:190,-300|Bank Street\nCollege:-214,-455|Grant's Tomb:-370,459|Notre Dame:277,-246|Casa\nHispanica:-237,-133|Woodbridge:-300,-170"""
AREAS = [("Barnard\nCollege", -178, 60, 2), ("Teachers College", 0, 262, 2), ("Riverside Park", -440, -40, 2), ("Morningside Park", 372, 20, 2), ("Riverside Park", -440, -520, 2), ("Morningside Park", 470, -420, 2), ("Hudson River", -610, 60, 2), ("Hudson River", -610, -560, 2), ("Sakura Park", -285, 440, 3), ("Low Plaza", 0, -72, 3), ("College Walk", 0, -101, 3), ("South Lawn", 0, -165, 3), ("Alma Mater", -.5, -50, 3), ("Sundial", 0, -112, 3), ("Revson Plaza", 160, -20, 3), ("Dodge Gym", -52, 142, 3)]
GATES = [(-128, -101, 0), (128, -101, 180), (-128, 0, 0), (128, 0, 180), (-128, -194, 0), (-42, -266, 90), (50, -266, 90), (-108, 208, -90), (2, 208, -90), (-157, 0, 180), (-157, 148, 180), (-233, 148, 0), (-48, 224, 90)]
LAWNS = [(-191.2, 31, -166.2, 74.3), (-191.2, 74.3, -178.6, 92), (-179.6, 5, -168.4, 28), (-182, -27, -168.4, -4), (-198, 158, -188, 171), (128.4, -61.2, 138.4, -21.3), (145.1, -61, 149.8, -21.4), (175.9, -18.5, 203.2, -9)]
SUBWAY = [("116 St Columbia University", -137, -92), ("Cathedral Parkway 110 St", -137, -596), ("125 St", -178, 652)]
def labels(F, B, kin):
    M = []; at = [(float(e[1]), float(e[2])) for e in re.findall(r"([^:|]+):([-.\d]+),([-.\d]+)", HALLS)]
    for e in re.findall(r"([^:|]+):([-.\d]+),([-.\d]+)", HALLS):
        for s, x, y in [(e[0].strip("\n"), float(e[1]), float(e[2]))]:
            near = [(max(0, g.distance(Point(x, y)) - 1), g.area, k) for k, (b, n, h, g) in enumerate(B) if g.distance(Point(x, y)) < 14]; g = B[min(near)[2]][3] if near else None
            if g is None: print("no building at", s, x, y); M.append((3, x, y, 0, 0, 0, s)); continue
            for a, b in at:      # two names in one outline: each keeps to its own half
                if (a, b) != (x, y) and math.dist((a, b), (x, y)) < 90 and g.distance(Point(a, b)) < 1: m, d = ((a + x) / 2, (b + y) / 2), math.atan2(b - y, a - x); u, v = math.cos(d), math.sin(d); g = g.intersection(Polygon([(m[0] - v * 300, m[1] + u * 300), (m[0] + v * 300, m[1] - u * 300), (m[0] + v * 300 - u * 600, m[1] - u * 300 - v * 600), (m[0] - v * 300 - u * 600, m[1] + u * 300 - v * 600)]))
            M.append((0, *room(g, s, x, y), s))
    for s, x, y, k in AREAS: M.append((k, x, y, 0, 0, 90 if s == "Hudson River" or "side Park" in s else 0, s))
    for x, y, a in GATES: M.append((4, x, y, 0, 0, a, ""))
    for s, x, y in SUBWAY: M.append((5, x, y, 0, 0, 0, s))
    done = []
    for n, kind, w, one, line in F["roads"]:
        l = LineString(line).intersection(ALL) if len(line) > 1 else None
        if l is None or l.is_empty: continue
        for c in l.geoms if hasattr(l, "geoms") else [l]:
            step = 130 if "Street" in n and "West" in n else 210; k = max(1, int(c.length // step))
            for i in range(k):
                if c.length < 45: continue
                d = c.length * (i + .5) / k; p, a, b = c.interpolate(d), c.interpolate(max(0, d - 14)), c.interpolate(min(c.length, d + 14)); t = math.degrees(math.atan2(b.y - a.y, b.x - a.x)); t = (t + 90) % 180 - 90; t = 90. if t < -80 else t; s = street(n)
                if any(s == q[0] and math.dist((p.x, p.y), q[1:]) < step * .75 for q in done): continue
                done.append((s, p.x, p.y)); M.append((1, p.x, p.y, 0, 0, t, s))
    return M
def street(n):
    return n[5:] if n.startswith("West 1") else n
def room(g, s, x, y):      # the largest upright rectangle of the shape of the words that fits into the outline: middle, width, height, turn
    L = s.split("\n"); w, h = max(len(q) for q in L) * .52, len(L) * 1.15; best = (0,); x0, y0, x1, y1 = g.bounds
    for turn in (0, 90):
        rw, rh = (w, h) if turn == 0 else (h, w)
        for px in np.linspace(x0, x1, 15)[1:-1]:
            for py in np.linspace(y0, y1, 15)[1:-1]:
                if not shapely.contains_xy(g, px, py): continue
                lo, hi = 0., 60.
                for _ in range(9):
                    m = (lo + hi) / 2
                    if g.buffer(1).contains(box(px - rw * m / 2, py - rh * m / 2, px + rw * m / 2, py + rh * m / 2)): lo = m
                    else: hi = m
                v = lo * (1.5 if turn == 0 else 1) - .004 * math.dist((px, py), ((x0 + x1) / 2, (y0 + y1) / 2))
                if v > best[0]: best = (v, px, py, w * lo, h * lo, turn)
    return best[1:] if best[0] > 0 else (x, y, 0, 0, 0)
if __name__ == "__main__":
    with mp.Pool(3) as POOL: main()
