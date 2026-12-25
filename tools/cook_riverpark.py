#!/usr/bin/env python3
"""Build the Riverside Park ground mesh from riverside.json, riverside_z.bin and the streets already in ground.bin.

  cook_riverpark.py [WORLDDIR]                      (default assets/world; writes riverpark.bin there)
The park is one partition of the plane (walls and stairs cut out, then roads, kerbs, paths, courts, woods, lawns ...) cut by an
adaptive grid so neighbouring surfaces share vertices. Heights come from the 2 m survey grid, except within 3 m of a retaining wall,
where each side is levelled from its own wall face; everything east of x -312 eases into terrain.bin so the city blocks still meet.
File: int n, then per surface: str name, int nv, float32 xyz[nv], int ni, uint32 index[ni]; int n, kerb faces (8 floats each);
int n, footprint triangles (6 floats each: what must be cut out of ground.bin); int n, trees (x y dbh_m species_index height).
"""
import sys, os, json, math, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring
from shapely import STRtree, set_precision
from scipy.ndimage import map_coordinates, gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earcut
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "world")
R = json.load(open(f"{OUT}/riverside.json"))
X0, X1, Y0, Y1 = -640., -300., -700., 700.
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
P = lambda r: Polygon(r[0], r[1:]).buffer(0)
U = lambda L: unary_union(list(L)).buffer(0)

# ------------------------------------------------------------------ existing ground
d = open(f"{OUT}/ground.bin", "rb").read(); p = 4; OLD = {}
for k in range(struct.unpack_from("<i", d, 0)[0]):
    n = d[p]; nm = d[p + 1:p + 1 + n].decode(); p += 1 + n; t = struct.unpack_from("<i", d, p)[0]; p += 4
    a = np.frombuffer(d, np.float32, t * 9, p).reshape(-1, 3, 3); p += t * 36
    a = a[(a[:, :, 0].min(1) < X1 + 12) & (np.abs(a[:, :, 1]).min(1) < 760)]; OLD[nm] = a
def oldpoly(names):
    a = np.concatenate([OLD[n][:, :, :2] for n in names if len(OLD[n])]).astype(float); g = shapely.polygons(a); return shapely.union_all(shapely.buffer(g[shapely.area(g) > 1e-6], .004)).buffer(-.003)

# ------------------------------------------------------------------ heights
def grid(path, skip=0):
    b = open(path, "rb").read(); x0, y0, st, w, h = struct.unpack_from("<fffii", b, 0); return x0, y0, st, np.frombuffer(b, np.float32, w * h, 20).reshape(h, w).astype(float)
G2, GT = grid(f"{OUT}/riverside_z.bin"), grid(f"{OUT}/terrain.bin")
def samp(G, x, y, order=1): return map_coordinates(G[3], [(np.asarray(y, float) - G[1]) / G[2], (np.asarray(x, float) - G[0]) / G[2]], order=order, mode="nearest")
ST = .5; gx, gy = np.meshgrid(np.arange(X0, X1 + .01, ST), np.arange(Y0, Y1 + .01, ST))
sst = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def keep(x, y): return sst(-300, -313, np.asarray(x)) * sst(-700, -650, np.asarray(y)) * sst(700, 645, np.asarray(y))      # 1 = survey grid, 0 = the coarse terrain outside
H0 = np.minimum(samp(G2, gx, gy, 3), samp(G2, gx, gy) + .4); H0 = np.maximum(H0, samp(G2, gx, gy) - .4)
H0 = H0 * keep(gx, gy) + samp(GT, gx, gy) * (1 - keep(gx, gy))
def mask(g, r=0): return shapely.contains_xy(g.buffer(r), gx, gy)
def level(Z, g, sig, fade):
    """smooth a surface along itself (within its own outline) and ease back to the survey over `fade` metres"""
    from scipy.ndimage import distance_transform_edt
    shapely.prepare(g); m = shapely.contains_xy(g, gx, gy).astype(float); s = sig / ST; w = gaussian_filter(m, s); q = gaussian_filter(Z * m, s) / np.maximum(w, 1e-4)
    dist, (iy, ix) = distance_transform_edt(m < .5, return_indices=True); q = q[iy, ix]; t = 1 - np.clip(dist * ST / fade, 0, 1); t = t * t * (3 - 2 * t); return Z * (1 - t) + (q + (Z - Z[iy, ix]) * .35) * t

# ------------------------------------------------------------------ layers
road = U(P(q["rings"]) for q in R["missing"] if q["mat"] == "road" and not q.get("top"))
hatch = U(P(q["rings"]) for q in R["missing"] if q.get("top") == "hatch")
road = U([road, hatch]); isl = U(P(q["rings"]) for q in R["missing"] if q["mat"] == "island" and q["top"] == "planted"); islp = U(P(q["rings"]) for q in R["missing"] if q["mat"] == "island" and q["top"] == "paved")
road = road.difference(U([isl, islp])); walks = {}
for q in R["missing"]:
    if q["mat"] == "sidewalk": walks.setdefault(q["surf"], []).append(P(q["rings"]))
hwy = U(Polygon(r[0], r[1:]).buffer(0) for q in R["parkway"] if q["name"] != "parkway median" for r in q["polys"]); hwy = hwy.buffer(.35, join_style=2).buffer(-.35, join_style=2)
oldroad = oldpoly(["road", "paint", "median"]).intersection(box(-470, -760, X1 + 12, 760));      # the parkway lay-bys west of that are ours
allroad = U([road, oldroad]).buffer(.03).buffer(-.03)
seam = U([road, oldroad]).buffer(.2, join_style=2).buffer(-.2, join_style=2).difference(U([allroad, isl, islp])).intersection(road.buffer(.45)).intersection(oldroad.buffer(.45))      # hairline gaps where the survey's roadway meets the old one: road, not kerb
road = U([road, seam, Polygon([(-337.32, 212.6), (-336, 212.6), (-336, 215.2), (-337.6, 215.2)]).difference(oldroad)]); road = U(g for g in polys(road) if g.area > .05); allroad = U([road, oldroad]).buffer(.03).buffer(-.03)
wl = [w for w in R["walls"]]; wallg = U(LineString(w["p"]).buffer(w["t"] / 2, cap_style=2, join_style=2) for w in wl if len(w["p"]) > 1)
stairs = []                                                  # outlines incl. 0.3 m cheek walls; the engine builds the steps
for s in R["stairs"]:
    if s["p"][0][0] > -330 and s["p"][0][1] < 0: continue     # east bank of the drive stays with the old ground
    stairs.append(LineString(s["p"]).buffer(s["w"] / 2 + .3, cap_style=2, join_style=2))
stairg = U(stairs)
struct_ = U(P(s["rings"]) for s in R["structures"] if s["name"] == "123rd St shelter")
paths = {}
for q in R["paths"]: paths.setdefault(q["mat"], []).append(P(q["rings"]))
paths = {k: U(v) for k, v in paths.items()}; cherry = P(R["paths"][5]["rings"]); cherry = cherry.buffer(-1.1, quad_segs=6).buffer(1.1, quad_segs=6).union(cherry.buffer(.9, quad_segs=6).buffer(-.9, quad_segs=6)).simplify(.03)
ballast = U(Polygon(r[0], r[1:]).buffer(0) for r in R["rail"]["ballast"])
tennis = U(Polygon(f["p"]).buffer(0) for f in R["fences"] if f["kind"] == "chainlink" and f["p"][0] == f["p"][-1])
ten = U(Polygon(c["p"]).buffer(0) for c in R["courts"] if c["kind"] == "tennis"); oth = [c for c in R["courts"] if c["kind"] != "tennis"]
yardc = U(Polygon(c["p"]).buffer(0) for c in oth).buffer(6, join_style=2).buffer(-4.5, join_style=2)
skate = P(R["skatepark"]["rings"]); play = U(P(q["rings"]) for q in R["playgrounds"] if q["name"] != "Sakura Park Playground")
rip = U(Polygon(r[0], r[1:]).buffer(0) for r in R["shore"]["riprap"]); shore = LineString(R["shore"]["line"][0])
rip = U([rip.difference(cherry.buffer(2.7)), rip.intersection(shore.buffer(3.2)).difference(cherry.buffer(.5))])      # a grass strip separates the walk from the stones (2024 photos)
woods, lawns = U(P(q["rings"]) for q in R["woods"]), U(P(q["rings"]) for q in R["lawns"])
rocks = U(P(q["rings"]) for q in R["rocks"]).buffer(0)

# the part of the plane that is ours: west of the drive's east kerb, all of the park side of the east branch north of 120th
kerb0 = allroad.buffer(.18, join_style=2); full = box(X0 - 5, Y0, X1, Y1)
drive_fill = U(Polygon(q.exterior) for q in polys(road)); barrier = U([kerb0.intersection(box(X0, Y0, X1, 640)), box(-330, 640, -319, 700), box(-318, 200, X1, 640)])
ours = []
for g in polys(full.difference(barrier)):
    c = g.representative_point(); W = g.bounds
    if g.contains(Point(-500, 0)) or drive_fill.contains(c) or (c.y > 214 and c.x < -324) or c.x < -365: ours.append(g)
land = U(ours); D = U([land, road, kerb0.intersection(road.buffer(.2, join_style=2)).difference(oldroad), box(-330, 640, X1, 700)])
D = D.difference(oldroad).buffer(.02, join_style=2).buffer(-.02, join_style=2)
sx = np.array(shore.coords); west = Polygon([*(sx - [1.2, 0]), (X1, sx[-1][1]), (X1, sx[0][1])] if sx[0][1] > sx[-1][1] else [*(sx - [1.2, 0]), (X1, Y1 + 9), (X1, Y0 - 9)]).buffer(0)
D = D.intersection(west).intersection(full)

# trodden line on the river side of Cherry Walk and bare edges of the walks
rng = np.random.default_rng(5)
def meander(line, off, amp, wl_, wid):
    pts = []; n = int(line.length / 2)
    ph = rng.uniform(0, 6.28, 4)
    for k in range(n + 1):
        s = min(line.length, 2. * k); a, b = line.interpolate(max(0, s - 1)), line.interpolate(min(line.length, s + 1)); q = line.interpolate(s); t = np.array([b.x - a.x, b.y - a.y]); t /= max(1e-6, np.hypot(*t)); o = off + amp * (math.sin(s / wl_ + ph[0]) + .5 * math.sin(s / (wl_ * .37) + ph[1]))
        pts.append((q.x - t[1] * o, q.y + t[0] * o))
    return LineString(pts).buffer(wid / 2, quad_segs=2)
cw = R["paths"][5]["rings"][0]; ys = np.arange(-690, 455, 2.); wedge = []
for y in ys:
    I = cherry.intersection(LineString([(-600, y), (-500, y)])); b = [q.bounds for q in getattr(I, "geoms", [I]) if not q.is_empty]
    wedge.append((min(q[0] for q in b), y) if b else None)
wl_line = LineString([q for q in wedge if q]).simplify(.3); track = meander(wl_line, 1.8, .95, 14, .55).intersection(box(X0, -690, X1, 452))
def rough(g, r):                                              # worn strip of uneven width outside an edge
    q = []
    for e in [r_ for p_ in polys(g) for r_ in (p_.exterior, *p_.interiors)]:
        n = max(6, int(e.length / 2.4)); t = [e.length * k / n for k in range(n)]; a = np.array([e.interpolate(k).coords[0] for k in t]); b = np.array([e.interpolate((k + .05) % e.length).coords[0] for k in t]); d_ = b - a; d_ /= np.maximum(1e-9, np.hypot(*d_.T))[:, None]
        sg = 1 if e.is_ccw else -1; w_ = r * rng.uniform(.25, 1.0, n); o = a + np.c_[d_[:, 1], -d_[:, 0]] * (sg * w_)[:, None]; i_ = a - np.c_[d_[:, 1], -d_[:, 0]] * (sg * .05)
        for k in range(n):
            l = (k + 1) % n; z = Polygon([i_[k], i_[l], o[l], o[k]]); q.append(z if z.is_valid else z.convex_hull)
    return U(q)
asph = paths["asphalt"]; hexp = paths["hex"]
beside = U(LineString(w["p"]).buffer(w["w"] / 2 + 1.6, cap_style=2, join_style=2) for w in R["stairs"]); hexp = hexp.difference(beside)      # no paving squeezed between a stair and its bank
verge = U([rough(cherry, .8), rough(track, .35), rough(asph.difference(cherry.buffer(1)), .5), rough(hexp, .3), rough(U(walks["asphalt"]), .45)])

# concrete slabs let into Cherry Walk, read off the 2024 aerial (y from, y to)
SLABS = [(-619, -615), (-527.5, -519.5), (-477, -467.3), (-466.5, -465.4), (-413.6, -410.6), (-408.6, -407), (-403.6, -401.4), (-341, -338.4), (-315.2, -312), (-181.6, -179.4), (100.9, 102.3)]
slab = U(box(X0, a, -500, b) for a, b in SLABS).intersection(cherry)

# road paint --------------------------------------------------------
XW = [((-347.6, -429), (-329, -429)), ((-341, -484.6), (-321.4, -482.2)), ((-355.4, -341), (-334.6, -341)), ((-352.8, -361.4), (-333.4, -356.6)), ((-358.4, -278.8), (-341.4, -278.2)), ((-358, -262.6), (-338, -258.6)),
      ((-355.6, -182.8), (-336, -182.8)), ((-355.4, -196.8), (-338.4, -196.8)), ((-337.4, -92.2), (-319, -92.2)), ((-340.6, -116.6), (-320.4, -116.9)), ((-336.4, 148.2), (-317.6, 148.4)), ((-336.6, 135.4), (-318, 134.8)), ((-336.2, 206.2), (-318.4, 204.4)),
      ((-339.6, 227.6), (-330, 227.6)), ((-416.4, 408), (-406.6, 408.8))]
bars = []
for a, b in XW:
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); t = (b - a) / L; n = np.array([-t[1], t[0]]); k = int(L / 1.22)
    for i in range(k):
        c = a + t * (i + .5) * L / k; bars.append(Polygon([c - t * .3 - n * 1.75, c + t * .3 - n * 1.75, c + t * .3 + n * 1.75, c - t * .3 + n * 1.75]))
def edgeline(g, off, w=.12): return g.buffer(-off, join_style=2).boundary.buffer(w / 2, cap_style=2, join_style=2)
xz = U(LineString([a, b]).buffer(5.5, cap_style=2) for a, b in XW)
# hatched buffers (white on the west branch, yellow along the drive's median)
lines = []
for q in R["missing"]:
    if q.get("top") != "hatch": continue
    g = P(q["rings"]); y0, y1 = g.bounds[1], g.bounds[3]; lines.append(g.buffer(-.02).boundary.buffer(.08)); y = y0 - 6
    while y < y1 + 6: lines.append(LineString([(X0 / 1.9, y), (X0 / 1.9 + 60, y + 34)]).buffer(.15, cap_style=2).intersection(g) if False else LineString([(g.centroid.x - 60, y - 34), (g.centroid.x + 60, y + 34)]).buffer(.14, cap_style=2).intersection(g)); y += 4.2
hatchp = U(lines)
carr = road.difference(hatch)
white, yellow = [], []
def dashes(line, on=3., off=9., w=.11):
    s = 2.
    while s + on < line.length: white.append(substring(line, s, s + on).buffer(w / 2, cap_style=2)); s += on + off
# each carriageway of the drive is bounded by a kerb and the planted island: parking line 2.35 m off the outer kerb, dashed line between the lanes, double yellow by the island
def rows(y, poly):
    I = poly.intersection(LineString([(-470, y), (-300, y)])); return sorted((q.bounds[0], q.bounds[2]) for q in getattr(I, "geoms", [I]) if q.geom_type == "LineString" and q.length > 3)
tr = {}
solid = U([road, isl, islp]).buffer(.05)
for y in np.arange(-698, 212, 2.):
    r = rows(y, solid)
    if not r: continue
    a, b = r[0]
    if b - a < 15 or b - a > 24: continue
    Is = [q for q in rows(y, isl.buffer(.6)) if a < q[0] < b]; m0, m1 = (Is[0][0], Is[0][1]) if False else (None, None)
    J = isl.intersection(LineString([(a, y), (b, y)])); jb = [q.bounds for q in getattr(J, "geoms", [J]) if not q.is_empty]
    if jb: m0, m1 = min(q[0] for q in jb), max(q[2] for q in jb)
    else: m0 = m1 = (a + b) / 2
    if m1 - m0 > 4: continue
    for key, x in (("wp", a + 2.45), ("ep", b - 2.45), ("wd", (a + 2.45 + m0 - .3) / 2), ("ed", (b - 2.45 + m1 + .3) / 2), ("y1", m0 - .28), ("y2", m1 + .28)): tr.setdefault(key, []).append((x, y))
def runs(pts):
    out, cur = [], [pts[0]]
    for q in pts[1:]:
        if q[1] - cur[-1][1] > 2.1 or abs(q[0] - cur[-1][0]) > .9: out.append(cur); cur = []
        cur.append(q)
    out.append(cur); return [LineString(c).simplify(.08) for c in out if len(c) > 3]
for k, v in tr.items():
    for l in runs(v):
        if k in ("wp", "ep"): white.append(l.buffer(.06, cap_style=2))
        elif k in ("wd", "ed"): dashes(l)
        else: yellow.append(l.buffer(.05, cap_style=2))
wb = P([q for q in R["missing"] if q["mat"] == "road"][2]["rings"]); pts = {"p": [], "d": [], "e": []}       # west branch: parking line on the park side, dashed centre, parking line east
for k in range(0, 470, 2):
    y = 232. + k; r = rows(y, U([wb, hatch]));
    if not r: continue
    a, b = r[0]; sl = 1.0
    if b - a > 25: continue
    pts["p"].append((a + 2.5, y)); pts["d"].append(((a + b) / 2 + .2, y)); pts["e"].append((b - 2.4, y))
for l in runs(pts["p"]): white.append(l.buffer(.06, cap_style=2))
for l in runs(pts["d"]): dashes(l)
for l in runs(pts["e"]): white.append(l.buffer(.06, cap_style=2))
sb, nb = (Polygon(q["polys"][0][0], q["polys"][0][1:]).buffer(0) for q in R["parkway"][:2]); ramp = Polygon(R["parkway"][2]["polys"][0][0]).buffer(0)
hw, hy = [], []
for g, yel in ((sb, 1), (nb, -1), (ramp, 0)):
    t = {}
    for y in np.arange(-699, 700, 3.):
        I = g.intersection(LineString([(-580, y), (-480, y)])); b = [q.bounds for q in getattr(I, "geoms", [I]) if not q.is_empty]
        if not b: continue
        a, c = min(q[0] for q in b), max(q[2] for q in b)
        if c - a < 5: continue
        n = 3 if yel else 2; e0, e1 = a + .45, c - .45
        t.setdefault("L", []).append((e0, y)); t.setdefault("Rr", []).append((e1, y))
        for i in range(1, n): t.setdefault(f"d{i}", []).append((e0 + (e1 - e0) * i / n, y))
    for k, v in t.items():
        for l in [LineString(v).simplify(.06)]:
            if k[0] == "d":
                s = 4.
                while s + 3 < l.length: hw.append(substring(l, s, s + 3).buffer(.055, cap_style=2)); s += 12.2
            else: (hy if (k == "Rr" and yel == 1) or (k == "L" and yel == -1) else hw).append(l.buffer(.055, cap_style=2))
hw, hy = U(hw).intersection(hwy), U(hy).intersection(hwy)
stop = []                                                    # stop bars before the crossings, on the lane beside the island only
for y, s in ((-424.2, 1), (-489.6, -1), (-336.2, 1), (-368, -1), (-255.4, 1), (-283.6, -1), (-178, 1), (-202, -1), (-87.4, 1), (-121.6, -1), (153.2, 1), (130.2, -1)):
    r = rows(y, solid)
    if not r: continue
    a, b = r[0]; m = (a + b) / 2; J = isl.intersection(LineString([(a, y), (b, y)])); jb = [q.bounds for q in getattr(J, "geoms", [J]) if not q.is_empty]; m0, m1 = (min(q[0] for q in jb), max(q[2] for q in jb)) if jb else (m, m)
    stop.append(box((a + 2.45 + m0 - .3) / 2, y - .16, m0 - .3, y + .16) if s > 0 else box(m1 + .3, y - .16, (b - 2.45 + m1 + .3) / 2, y + .16))
white = U([U(white).difference(xz), U(bars), U(stop), hatchp.intersection(box(X0, 214, X1, Y1))]).intersection(road.buffer(-.15)).difference(U(yellow))
yellow = U([U(yellow).difference(xz), hatchp.intersection(box(X0, Y0, X1, 214))]).intersection(road.buffer(-.1)).difference(white)

# courts lines
def rectline(c, L, W, w=.05):                                 # lines in court space: list of (x0,y0,x1,y1)
    q = np.array(c["p"], float); o = q.mean(0); e = q[1] - q[0]; f = q[2] - q[1]
    if np.hypot(*e) < np.hypot(*f): e, f = f, e
    e, f = e / np.hypot(*e), f / np.hypot(*f)
    return lambda x0, y0, x1, y1: LineString([o + e * x0 + f * y0, o + e * x1 + f * y1]).buffer(w / 2, cap_style=2), (lambda r, a0, a1, cx, cy: LineString([o + e * (cx + r * math.cos(a)) + f * (cy + r * math.sin(a)) for a in np.linspace(a0, a1, 14)]).buffer(w / 2, cap_style=2))
cl = []
for c in R["courts"]:
    l, arc = rectline(c, c["l"], c["w"])
    if c["kind"] == "tennis":
        for y in (-5.485, 5.485, -4.115, 4.115): cl.append(l(-11.885, y, 11.885, y))
        for x in (-11.885, 11.885): cl.append(l(x, -5.485, x, 5.485))
        for x in (-6.4, 6.4): cl.append(l(x, -4.115, x, 4.115))
        cl.append(l(-6.4, 0, 6.4, 0))
    elif c["kind"].startswith("basketball"):
        a, b = c["l"] / 2, c["w"] / 2
        for y in (-b, b): cl.append(l(-a, y, a, y))
        for x in (-a, a, 0): cl.append(l(x, -b, x, b))
        cl.append(arc(1.8, 0, 6.283, 0, 0))
        for s in (-1, 1):
            if c["kind"].endswith("half") and s < 0: continue
            cl += [l(s * a, -1.83, s * (a - 5.8), -1.83), l(s * a, 1.83, s * (a - 5.8), 1.83), l(s * (a - 5.8), -1.83, s * (a - 5.8), 1.83), arc(6.2, math.pi / 2, 3 * math.pi / 2, s * (a - 1.6), 0) if s > 0 else arc(6.2, -math.pi / 2, math.pi / 2, s * (a - 1.6), 0)]
    elif c["kind"] == "pickleball":
        for y in (-3.05, 3.05): cl.append(l(-6.7, y, 6.7, y))
        for x in (-6.7, 6.7, -2.13, 2.13): cl.append(l(x, -3.05, x, 3.05))
        cl += [l(-6.7, 0, -2.13, 0), l(2.13, 0, 6.7, 0)]
cl = U(cl)

# ------------------------------------------------------------------ stack: first claims win
sh = polys(struct_)[0]; hexw = U([U(walks["hex"]).difference(beside), hexp, sh.buffer(9, join_style=2).intersection(box(-434.5, 438.5, -415, 462.5)).difference(U([road.buffer(.18, join_style=2), stairg]))]);      # the paving runs up to the shelter's step
conc = U([paths["concrete"], *walks["concrete"]]); asp = U([paths["asphalt"], *walks["asphalt"]])
kerb = road.buffer(.18, join_style=2).difference(allroad); hk = hwy.buffer(.16, join_style=2).difference(hwy)
kerbh = hk.intersection(U([sb.buffer(.3)])).intersection(U(box(e - .12, y, e + .5, y + 1) for y in range(-700, 700) for e in [max([q.bounds[2] for q in polys(sb.intersection(box(X0, y + .4, -480, y + .6)))] or [-999])]))
STACK = [("", U([wallg, stairg, struct_])), ("paint", white), ("rp_yellow", yellow), ("road", road), ("curb", U([kerb])), ("rp_isl", isl), ("rp_conc", islp),
         ("rp_hwpaint", hw), ("rp_yellow", hy), ("rp_hwy", hwy), ("rp_hkerb", kerbh), ("rp_ballast", ballast),
         ("rp_slab", slab), ("rp_cherry", cherry), ("rp_granite", paths["granite"]), ("rp_hex", hexw), ("rp_path", asp), ("rp_conc", conc), ("rp_gravel", paths["gravel"]),
         ("rp_line", cl), ("rp_tennis", ten), ("rp_tennisg", tennis), ("rp_play", play), ("rp_skate", skate), ("rp_court", yardc),
         ("rp_dirt", U([track, paths["dirt"]])), ("rp_rip", rip.union(LineString(shore.coords).buffer(1.3))), ("rp_edge", verge), ("rp_rock", rocks), ("rp_wood", woods), ("rp_grass", D)]
left = D; LAY = []
for nm, g in STACK:
    q = set_precision(g.intersection(left), .002); q = U(a for a in polys(q) if a.area > .004)
    left = left.difference(q)
    if nm and not q.is_empty: LAY.append([nm, q])
gi, wi = (next(k for k, l in enumerate(LAY) if l[0] == n) for n in ("rp_grass", "rp_wood")); gr = LAY[gi][1]; wood = LAY[wi][1]      # scraps of lawn at the edge of a wood (narrower than 3 m, or under 90 m2) belong to the wood: nobody mows them
broad = U(a for a in polys(gr.buffer(-1.5).buffer(1.52)) if a.area > 90); scrap = [a for a in polys(set_precision(gr.difference(broad), .002)) if a.area > .004 and a.distance(wood) < .02]
if scrap: s_ = U(scrap); LAY[gi][1] = set_precision(gr.difference(s_), .002); LAY[wi][1] = set_precision(wood.union(s_), .002); print("scraps of lawn given to the wood:", len(scrap), round(s_.area), "m2")
print({n: round(g.area) for n, g in LAY}, "unclaimed", round(left.area, 2))

# levelled surfaces
H = H0.copy()
for g, s, f in ((U([asp, hexw, paths["concrete"]]).difference(cherry.buffer(.5)), 1.4, 1.5), (cherry, 2.0, 2.0), (road, 2.2, 2.0), (hwy, 3.0, 3.0), (U([tennis, ten]), 8, 3), (yardc, 6, 2), (paths["gravel"], 4, .6)): H = level(H, g, s, f)
def bil(x, y): return map_coordinates(H, [(np.asarray(y, float) - Y0) / ST, (np.asarray(x, float) - X0) / ST], order=1, mode="nearest")

# ------------------------------------------------------------------ side-aware heights beside the walls
SEG = []
for k, w in enumerate(wl):
    q = np.array(w["p"], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    for i in range(len(q) - 1): SEG.append((k, *q[i], *q[i + 1], w["top"][i], w["top"][i + 1], w["bot"][i], w["bot"][i + 1], 1 if w["up"] == "L" else -1, w["t"] / 2, i == 0, i == len(q) - 2))
SEG = np.array(SEG, float); RW = 3.0
stree = STRtree([LineString([(s[1], s[2]), (s[3], s[4])]) for s in SEG])
def heights(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = bil(x, y); pts = shapely.points(x, y); pi, si = stree.query(pts, predicate="dwithin", distance=RW + .35)
    if not len(pi): return z
    S = SEG[si]; px, py = x[pi], y[pi]; ax, ay, bx, by = S[:, 1], S[:, 2], S[:, 3], S[:, 4]; dx, dy = bx - ax, by - ay; L = np.hypot(dx, dy); dx, dy = dx / L, dy / L
    u = (px - ax) * dx + (py - ay) * dy; t = np.clip(u, 0, L); c = dx * (py - ay) - dy * (px - ax); qx, qy = ax + dx * t, ay + dy * t; dist = np.hypot(px - qx, py - qy); over = np.where((u < 0) & (S[:, 11] > 0), -u, np.where((u > L) & (S[:, 12] > 0), u - L, 0))
    order = np.lexsort((-np.abs(c), np.round(dist, 5), pi)); first = np.r_[True, pi[order][1:] != pi[order][:-1]]; o = order[first]          # nearest segment, ties to the one seen most squarely
    S, dist, t, L, c, over = S[o], dist[o], t[o], L[o], c[o], over[o]; qx, qy, dx, dy = qx[o], qy[o], dx[o], dy[o]; i = pi[o]
    f = t / L; up = np.sign(np.where(np.abs(c) < 1e-6, 1, c)) * S[:, 9] > 0; face = np.where(up, S[:, 5] + (S[:, 6] - S[:, 5]) * f, S[:, 7] + (S[:, 8] - S[:, 7]) * f)
    dw = np.maximum(0, dist - S[:, 10]); nx, ny = -dy * np.sign(c), dx * np.sign(c); far = bil(qx + nx * (RW + S[:, 10]), qy + ny * (RW + S[:, 10])); a = np.clip(dw / RW, 0, 1); a = a * a * (3 - 2 * a) * .5 + a * .5
    v = face + (far - face) * a; k = keep(x[i], y[i]) * np.clip(1 - (over - .2) / 1.8, 0, 1); k = np.where(dw >= RW, 0, k); z[i] = z[i] * (1 - k) + v * k; return z

# ------------------------------------------------------------------ adaptive cells
near = wallg.buffer(1.2); shapely.prepare(near); fine = U([U(g for n, g in LAY if n in ("road", "rp_hwy", "rp_cherry", "rp_hex", "rp_path"))]); shapely.prepare(fine)
cells = []
def split(x, y, s):
    b = box(x, y, x + s, y + s)
    if not Dp.intersects(b): return
    if s > 2:
        hit = near.intersects(b); n = int(s / ST); i, j = int(round((x - X0) / ST)), int(round((y - Y0) / ST)); Z = H[max(0, j):j + n + 1, max(0, i):i + n + 1]; err = 0
        if Z.shape == (n + 1, n + 1) and i >= 0 and j >= 0:
            a = np.linspace(0, 1, n + 1); lin = (Z[0, 0] * (1 - a) + Z[0, -1] * a)[None] * (1 - a[:, None]) + (Z[-1, 0] * (1 - a) + Z[-1, -1] * a)[None] * a[:, None]; err = np.abs(Z - lin).max()
        tol = .07 if fine.intersects(b) else .16
        if hit or err > tol * (2.2 if s <= 4 else 1) or s > 16:
            h = s / 2
            for a in (0, h):
                for c in (0, h): split(x + a, y + c, h)
            return
    cells.append((x, y, s))
Dp = D; shapely.prepare(Dp)
for i in range(int(X0 // 16) , 0):
    for j in range(-44, 44):
        if i * 16 < X1: split(i * 16., j * 16., 16.)
print("cells", len(cells)); corners = set()
for x, y, s in cells:
    for a in (0, s):
        for b in (0, s): corners.add((x + a, y + b))
def ring(x, y, s):
    r = []; n = int(s // 2)
    for k in range(n): r.append((x + 2. * k, y))
    for k in range(n): r.append((x + s, y + 2. * k))
    for k in range(n): r.append((x + s - 2. * k, y + s))
    for k in range(n): r.append((x, y + s - 2. * k))
    return [q for q in r if q in corners]
CP = [Polygon(ring(*c)) for c in cells]; ctree = STRtree(CP); OUTM = {}
for nm, g in LAY:
    V, T, base = OUTM.setdefault(nm, ([], [], [0]))
    for q in polys(g):
        shapely.prepare(q); idx = ctree.query(q, predicate="intersects"); ca = np.array(CP, dtype=object)[idx]; inside = shapely.contains_properly(q, ca)
        for c, ins in zip(ca, inside):
            for r in ([c] if ins else polys(q.intersection(c))):
                if r.area < 2e-3: continue
                v, t = earcut.triangulate(r); V.append(v); T.append(t + base[0]); base[0] += len(v)
names = list(OUTM); allv = np.concatenate([np.concatenate(OUTM[n][0]) for n in names]); Z = heights(allv[:, 0], allv[:, 1])
# raised side of the drive's kerbs: full height at the kerb, gone 5 m away, lowered where a crossing meets it
ends = np.array([q for a, b in XW for q in (a, b)] + [(-338.6, -91), (-337.4, 206), (-339, -125), (-353.6, -363), (-357, -345)]); rl = road.boundary
def kh(x, y):
    e = np.min(np.hypot(ends[:, None, 0] - x[None], ends[:, None, 1] - y[None]), axis=0); return .15 * np.clip((e - 1.6) / 1.2, .1, 1)
kfade = lambda x, y: np.clip(1.08 - shapely.distance(shapely.points(x, y), road) / 5, 0, 1)
RAISE = {"curb", "rp_isl", "rp_conc", "rp_hex", "rp_path", "rp_grass", "rp_dirt", "rp_edge", "rp_granite", "rp_wood", "rp_play"}
oldz = None
def old_top(x, y):
    """height of the kept ground just outside, so the drive's east kerb meets the pavement that is already there"""
    global oldz
    if oldz is None:
        a = np.concatenate([OLD[n] for n in OLD if n not in ("road", "paint", "median", "crosswalk", "water") and len(OLD[n])]).astype(float); c = a.mean(1); g = shapely.polygons(a[:, :, :2]); m = ~shapely.contains_xy(D, c[:, 0], c[:, 1]); oldz = (STRtree(g[m]), a[m])
    return None
off = 0; data = {}
for n in names:
    v = np.concatenate(OUTM[n][0]); t = np.concatenate(OUTM[n][1]); z = Z[off:off + len(v)].copy(); off += len(v)
    if n in RAISE: z += kh(v[:, 0], v[:, 1]) * (np.ones(len(v)) if n in ("rp_isl",) else kfade(v[:, 0], v[:, 1]))
    if n == "rp_hkerb": z += .1
    if n == "rp_rip": e = shapely.distance(shapely.points(v), shore); w = shapely.contains_xy(west.buffer(-1.2), v[:, 0], v[:, 1]); z = np.where(w, z, -.6); z = np.minimum(z, .15 + e * .75) * 1.0
    q = np.c_[v, z]; key = np.round(q * [200, 200, 100]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv[t]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); data[n] = (q[first].astype(np.float32), f[ok].astype(np.uint32))
print({n: len(t) for n, (v, t) in data.items()}, "triangles", sum(len(t) for v, t in data.values()))

# kerb faces (vertical granite) along every road edge that has our kerb behind it
faces = []; kz = U([kerb, isl, islp]).buffer(.03); shapely.prepare(kz); fr = road
for g in polys(fr):
    for r in [g.exterior, *g.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a)); m = (a + b) / 2
            if L < .01 or not shapely.contains_xy(kz, *m): continue
            n = max(1, int(L / 2)); s = [a + (b - a) * k / n for k in range(n + 1)]
            for u, w in zip(s, s[1:]): faces.append((*u, *w))
F = np.array(faces); za, zb = heights(F[:, 0], F[:, 1]), heights(F[:, 2], F[:, 3]); ka, kb = kh(F[:, 0], F[:, 1]), kh(F[:, 2], F[:, 3])
F = np.c_[F[:, :2], za - .02, za + ka, F[:, 2:], zb - .02, zb + kb].astype(np.float32)
# footprint
DT = []
for g in polys(D.buffer(.004)):
    x0, y0, x1, y1 = g.bounds
    for i in range(math.floor(x0 / 20), math.ceil(x1 / 20)):
        for j in range(math.floor(y0 / 20), math.ceil(y1 / 20)):
            for q in polys(g.intersection(box(i * 20, j * 20, i * 20 + 20, j * 20 + 20))):
                if q.area < 1e-4: continue
                v, t = earcut.triangulate(q); DT.append(v[t].reshape(-1, 6))
DT = np.concatenate(DT).astype(np.float32)
# trees: those that would stand in a road, a walk, a wall or on the courts are dropped
bad = U([road, hwy, cherry.buffer(-.2), asp.buffer(-.4), hexw.buffer(-.6), wallg.buffer(.35), stairg.buffer(.2), struct_, tennis, yardc, ballast, rip.buffer(-1.5)]); TR = []; cat = []
nowhere = [t for t in R["trees"]]; inD = shapely.contains_xy(D, [t[0] for t in nowhere], [t[1] for t in nowhere]); inB = shapely.contains_xy(bad, [t[0] for t in nowhere], [t[1] for t in nowhere])
for t, a, b in zip(nowhere, inD, inB):
    if (a and not b) or t[6] == "lidar river":      # those stand between the blocks of the bank
        if t[3] not in cat: cat.append(t[3])
        TR.append((t[0], t[1], t[2] * .0254, cat.index(t[3]), t[4]))
def ws(f, s): b = s.encode(); f.write(struct.pack("<B", len(b)) + b)
with open(f"{OUT}/riverpark.bin", "wb") as f:
    f.write(struct.pack("<i", len(data)))
    for n, (v, t) in data.items(): ws(f, n); f.write(struct.pack("<i", len(v)) + v.tobytes() + struct.pack("<i", t.size) + t.tobytes())
    f.write(struct.pack("<i", len(F)) + F.tobytes() + struct.pack("<i", len(DT)) + DT.tobytes()); f.write(struct.pack("<i", len(cat)))
    for c in cat: ws(f, c)
    f.write(struct.pack("<i", len(TR)) + np.array(TR, np.float32).tobytes())
print("kerb faces", len(F), "footprint", len(DT), "trees", len(TR), "of", len(R["trees"]), os.path.getsize(f"{OUT}/riverpark.bin") // 1024, "KB")
if len(sys.argv) > 2:                                         # debug picture
    from PIL import Image, ImageDraw
    COL = dict(paint=(255, 255, 255), rp_yellow=(255, 200, 0), road=(80, 80, 84), curb=(255, 0, 0), rp_isl=(90, 160, 60), rp_conc=(200, 200, 200), rp_hwpaint=(255, 255, 255), rp_hwy=(60, 60, 64), rp_hkerb=(255, 0, 0), rp_ballast=(120, 100, 90), rp_slab=(230, 225, 230), rp_cherry=(110, 90, 100), rp_granite=(220, 210, 200), rp_hex=(170, 165, 190), rp_path=(120, 120, 140), rp_gravel=(210, 190, 150), rp_line=(255, 255, 255), rp_tennis=(80, 90, 150), rp_tennisg=(60, 130, 80), rp_play=(150, 80, 60), rp_skate=(210, 210, 205), rp_court=(100, 105, 105), rp_dirt=(170, 140, 100), rp_edge=(150, 120, 80), rp_rip=(140, 140, 150), rp_rock=(90, 80, 100), rp_wood=(110, 85, 55), rp_grass=(110, 170, 80))
    S = 4; im = Image.new("RGB", (int((X1 - X0 + 10) * S), int((Y1 - Y0) * S)), (255, 0, 255)); dr = ImageDraw.Draw(im)
    for n, (v, t) in data.items():
        for a in v[t]: dr.polygon([((x - X0) * S, (Y1 - y) * S) for x, y, _ in a], fill=COL[n], outline=tuple(int(c * .8) for c in COL[n]))
    im.save(sys.argv[2])
