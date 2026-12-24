#!/usr/bin/env python3
"""Build Morningside Park (110th to 123rd Street) and the streets east of it as far as x 560.

  cook_morningside.py RAWDIR [WORLDDIR] [PICTURE]        writes morningpark.bin and morningpark.json
RAWDIR: soc/*.geojson, New York City's planimetric survey (sidewalks and park paths, roadbeds, retaining walls, pond, buildings) and tree
inventory; osm_park.json, OpenStreetMap; dem.npy, bare earth of the 2017 city lidar on a 0.5 m grid from (220, -605); ortho4.npy, the leaf-off
aerial at 4 px/m, used only to tell grass from leaf litter and sand. The great wall, its bays and the stairs are written out below from those.
morningpark.bin: as riverpark.bin (surfaces, kerb faces, footprint, trees), then the height grid: float x0 y0 step, int w h, uint16 cm.
morningpark.json: walls, stairs (treads), lamps, benches, fences, rock zones and the places of everything else that stands in the park.
"""
import sys, os, json, math, struct, re
import numpy as np, shapely, cv2
from shapely.geometry import Polygon, LineString, Point, box, shape
from shapely.ops import unary_union, substring
from shapely import STRtree, set_precision
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt, median_filter
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earcut
from frame import ll2loc
RAW = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "world")
X0, X1, Y0, Y1 = 236., 560., -600., 460.
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
U = lambda L: unary_union(list(L)).buffer(0)
def loc(g): return shapely.transform(shapely.force_2d(g), lambda c: np.stack(ll2loc(c[:, 0], c[:, 1]), 1))
def layer(n, b=0): return [((lambda g: g if b is None else g.buffer(b))(loc(shape(f["geometry"]))), f["properties"]) for f in json.load(open(f"{RAW}/soc/{n}.geojson"))["features"] if f["geometry"] and f["geometry"]["coordinates"]]
def pts(s): return [tuple(map(float, q.split(","))) for q in s.split()]
rng = np.random.default_rng(11)

# ------------------------------------------------------------------ the great wall: outer face of its top, from north to south, park on the left hand
# kind: main = random rubble with a batter and buttresses; bay = coursed rock-faced ashlar of the overlooks; stair = walls that carry the stairs
W_ = []
def wall(kind, s, **k): W_.append(dict(kind=kind, p=pts(s), **k))
wall("main", "260.2,370.2 269.2,361.2 273.8,354.9 278.6,346.4 282.5,337.9 285.5,326.9 287.4,316.5 289.0,305.9")
wall("bay", "289.0,305.9 293.1,306.2 296.6,303.7 297.2,299.8 295.2,296.8 289.8,295.8", n=121)
wall("main", "289.8,295.8 292.1,281.6 294.3,266.2 297.0,248.5 298.8,231.7 299.9,225.9")
wall("bay", "299.9,225.9 308.8,227.3 310.6,226.0 311.5,224.3 312.0,221.1 312.1,219.9 311.4,218.4 310.2,217.0", n=120)
wall("stair", "310.2,217.0 310.6,212.0 311.8,206.7 314.5,198.4 316.2,195.0", slope=1)
wall("main", "303.6,217.0 304.0,209 304.9,196 306.7,176.8 309.3,158.1 309.9,154.7 310.3,151.5 310.3,144.8")
wall("bay", "310.3,144.8 314.1,144.8 317.6,142.1 317.5,138.1 315.7,135.6 314.5,135.2 310.1,135.2", n=119)
wall("main", "310.1,135.2 310.1,108.3 310.1,93.3 310.1,65.2")
wall("stair", "318.7,95.0 318.6,65.0", slope=1)
wall("bay", "318.6,65.0 321.0,63.1 320.9,57.5 319.0,55.4 310.0,55.2", n=118)
wall("main", "310.0,55.2 310.0,-14.7")
wall("bay", "310.0,-14.7 314.1,-14.7 316.9,-17.6 316.8,-21.6 314.3,-24.4 309.6,-24.6", n=117)
wall("main", "309.6,-24.6 309.0,-95.5")
wall("bay", "309.0,-95.5 313.3,-95.6 313.3,-97.7 320.0,-97.6 320.1,-100.4 322.2,-100.9 323.9,-102.0 324.9,-103.6 325.2,-105.3 324.8,-107.1 323.7,-108.7 322.1,-109.8 320.2,-110.4 320.1,-113.4", n=116)
wall("stair", "320.1,-113.4 320.1,-144.2", slope=1)
wall("stair", "320.9,-144.2 320.9,-136.4", slope=1)
wall("stair", "328.1,-136.4 328.1,-144.2 328.1,-150.2 328.1,-158.2", slope=1)
wall("stair", "320.9,-158.2 320.9,-150.2 312.6,-150.2 312.6,-115.2 309.2,-115.1", slope=1)
wall("main", "309.2,-115.1 309.2,-179.3 309.6,-181.2 310.4,-184.6")
wall("bay", "310.4,-184.6 314.9,-183.5 318.4,-185.3 319.8,-189.0 317.7,-192.9 312.9,-194.1", n=115)
wall("main", "312.9,-194.1 316.1,-206.1 321.1,-226.7 327.9,-252.8 331.4,-267.6")
wall("main", "332.7,-273.6 351.8,-348.3")
wall("main", "353.6,-355.1 365.8,-402.6")
wall("main", "367.4,-409.3 370.9,-423.3")
wall("bay", "370.9,-423.3 375.1,-422.1 379.3,-424.4 380.2,-428.3 378.2,-432.2 373.5,-433.3", n=112)
wall("main", "373.5,-433.3 376.4,-445.9 382.2,-468.5 388.5,-492.6 391.1,-503.2")
wall("bay", "391.1,-503.2 396.4,-502.6 399.4,-504.6 400.9,-508.0 399.0,-512.0 393.8,-513.8", n=111)
wall("main", "393.8,-513.8 399.4,-536.3 405.7,-561.2 409.8,-572.8")
wall("main", "426.0,-573.6 506.0,-573.8", low=1)
wall("main", "311.0,449.0 239.0,449.4", low=1)
MW = [w for w in W_ if w["kind"] == "main" and "low" not in w]
T = .56                                                      # thickness of the parapet
def norm(p, side=1):
    """unit normals to the left of a path at its points (mitred)"""
    p = np.array(p, float); d = np.diff(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; a = np.r_[n[:1], n]; b = np.r_[n, n[-1:]]; m = a + b; m /= np.hypot(*m.T)[:, None]; return m / np.maximum(.5, (m * b).sum(1))[:, None]
def dens(p, st):
    l = LineString(p); s = sorted({0., l.length, *[l.project(Point(q)) for q in p], *np.arange(st, l.length - st * .4, st)}); s = [a for i, a in enumerate(s) if i == 0 or a - s[i - 1] > .02]; return [l.interpolate(a).coords[0] for a in s]
for w in W_:
    w["p"] = dens(w["p"], 3.); w["face"] = w["p"]; q = np.array(w["p"]); c = q - norm(q) * T / 2 * (1 if w["kind"] != "x" else 0); w["c"] = c       # going south the park lies to the left (east)
wallg = U(LineString(w["c"]).buffer(T / 2, cap_style=2, join_style=2) for w in W_)

# ------------------------------------------------------------------ survey layers
O = json.load(open(f"{RAW}/osm_park.json")); PARK = Polygon(O["park"]).buffer(0)
near = box(X0 - 10, Y0 - 10, X1 + 10, Y1 + 10)
sw = [g.intersection(near) for g, p in layer("sidewalk") if g.intersects(near)]; road_s = U(g.intersection(near) for g, p in layer("roadbed") if g.intersects(near))
bldg = U(g for g, p in layer("buildings") if g.intersects(near)); stru = U(g for g, p in layer("structures") if g.intersects(PARK)); med = U(g for g, p in layer("median") if g.intersects(near))
pond = max(polys(U(g for g, p in layer("hydro") if g.intersects(near))), key=lambda g: g.area); pond = pond.buffer(1.2).buffer(-2.4).buffer(1.2).simplify(.05)
parkpoly = U([g for g, p in layer("openpark") if g.intersection(PARK).area > .5 * g.area and g.centroid.within(PARK)] + [PARK.buffer(-.02), wallg])
drive = U(g for g in sw if g.intersects(LineString([(304, -160), (306, -150)])) or g.intersects(LineString([(303, 100), (307, 101)])) or g.intersects(LineString([(286, 260), (290, 262)])) or g.intersects(LineString([(362, -430), (366, -431)])))
west = U(Polygon([*[tuple(q) for q in w["c"]], (w["c"][-1][0] - 14, w["c"][-1][1]), (w["c"][0][0] - 14, w["c"][0][1])]).buffer(0) for w in MW if w["p"][0][0] > 280)      # everything behind the great wall belongs to the Drive

# ------------------------------------------------------------------ existing ground
d = open(f"{OUT}/ground.bin", "rb").read(); p = 4; OLD = {}
for k in range(struct.unpack_from("<i", d, 0)[0]):
    n = d[p]; nm = d[p + 1:p + 1 + n].decode(); p += 1 + n; t = struct.unpack_from("<i", d, p)[0]; p += 4
    a = np.frombuffer(d, np.float32, t * 9, p).reshape(-1, 3, 3); p += t * 36; a = a[(a[:, :, 0].max(1) > X0 - 20) & (np.abs(a[:, :, 1]).min(1) < 640)]; OLD[nm] = a
def oldpoly(names):
    a = np.concatenate([OLD[n][:, :, :2] for n in names if len(OLD[n])]).astype(float); g = shapely.polygons(a); return shapely.union_all(shapely.buffer(g[shapely.area(g) > 1e-6], .004)).buffer(-.003)
oldstreet = oldpoly([n for n in OLD if n in ("road", "paint", "median", "crosswalk", "sidewalk", "curb")]); oldall = oldpoly(list(OLD))

# ------------------------------------------------------------------ heights
def grid(path):
    b = open(path, "rb").read(); x0, y0, st, w, h = struct.unpack_from("<fffii", b, 0); return x0, y0, st, np.frombuffer(b, np.float32, w * h, 20).reshape(h, w).astype(float)
GT = grid(f"{OUT}/terrain.bin"); ST = .5
gx, gy = np.meshgrid(np.arange(X0, X1 + .01, ST), np.arange(Y0, Y1 + .01, ST))
DEM = np.load(f"{RAW}/dem.npy"); bad = ~np.isfinite(DEM); DEM = DEM[tuple(distance_transform_edt(bad, return_indices=True)[1])] if bad.any() else DEM
def dem(x, y, o=1): return map_coordinates(DEM, [(np.asarray(y, float) + 605) * 2, (np.asarray(x, float) - 220) * 2], order=o, mode="nearest")
def dem1(x, y): return float(dem([x], [y])[0])
def terr(x, y): return map_coordinates(GT[3], [(np.asarray(y, float) - GT[1]) / GT[2], (np.asarray(x, float) - GT[0]) / GT[2]], order=1, mode="nearest")
H0 = np.where(gx > 552, terr(gx, gy), dem(gx, gy))
if True:                                                     # ease the last metres of the lidar into the coarse terrain
    k = np.clip((552 - gx) / 10, 0, 1); H0 = np.where(gx > 552, terr(gx, gy), H0 * k + terr(gx, gy) * (1 - k)); lo = H0 < 2; H0[lo] = terr(gx, gy)[lo]
# walls: height of the walk behind and of the ground in front, both smoothed along the wall
for w in W_:
    c, n = w["c"], norm(w["c"]); q = np.array([dem(*(c - n * r).T) for r in (1.4, 2.0, 2.8)]); top = np.median(q, 0); f = np.array([dem(*(c + n * r).T) for r in (1.8, 2.6, 3.4, 5.0)]); bot = np.minimum(f[1], f[2]) - np.clip((f[2] - f[3]) * .35, 0, .8)
    w["top"], w["bot"] = median_filter(top, 3, mode="nearest"), np.minimum(median_filter(bot, 3, mode="nearest"), top - .05)

# floors that are level by themselves: overlook bays, stair landings
def med_z(g): m = shapely.contains_xy(g.buffer(-.6), gx, gy); return float(np.median(H0[m]))
PLAT = []
def bayfloor(n, z=None, name="rp_mbay"):
    w = next(w for w in W_ if w.get("n") == n); g = Polygon([tuple(q) for q in w["c"]]).buffer(0); PLAT.append([name, g, med_z(g) if z is None else z, n]); return g
bays = {n: bayfloor(n) for n in (121, 120, 119, 118, 117, 115, 112, 111)}
# the 116th Street terrace reaches to the Drive's pavement
B116 = Polygon([(308.8, -95.8), *[tuple(q) for q in next(w for w in W_ if w.get("n") == 116)["c"]], (319.8, -113.2), (308.9, -113.2)]).buffer(0); PLAT.append(["rp_mbrick", B116.difference(box(300, -115, 309.0, -90)), 41.02, 116])
L116 = box(312.5, -150.2, 328.0, -144.0); PLAT.append(["rp_mstone", L116, 31.3, 0])
Z = lambda n: next(q[2] for q in PLAT if q[3] == n)
for w in W_:                                                  # walls round a level floor are level
    if "n" in w: w["top"][:] = Z(w["n"])

# ------------------------------------------------------------------ stairs. Tall ones have flights and landings written out; the park's step-ramps follow the slope with groups of steps
STAIR = []
def flights(name, p, w, z0, z1, fl, **k):
    """fl: (start, end, steps) along the path; level in between"""
    n = sum(f[2] for f in fl); r = (z1 - z0) / n; t = []; d = 0; z = z0; L = LineString(p).length
    for a, b, m in fl:
        if a > d + .01: t.append((d, a, z, z))
        for i in range(m): z += r; t.append((a + (b - a) * i / m, a + (b - a) * (i + 1) / m, z, z))
        d = b
    if L > d + .01: t.append((d, L, z, z))
    STAIR.append(dict(name=name, p=[list(q) for q in p], w=w, t=[[round(v, 3) for v in q] for q in t], kind="grand", **k))
flights("116", [(316.35, -113.2), (316.35, -144.0)], 6.9, Z(116), 31.3, [(.6, 7.4, 19), (11.0, 18.8, 20), (22.8, 30.4, 20)])
flights("116n", [(324.5, -144.1), (324.5, -136.4)], 6.6, 31.3, dem1(324.5, -134.6) + .02, [(.2, 7.5, 21)])
flights("116s", [(324.5, -150.2), (324.5, -158.2)], 6.6, 31.3, dem1(324.5, -160.4) + .02, [(.3, 7.7, 21)])
za, zb = Z(118), dem1(316.2, 97.0); flights("118", [(316.1, 64.9), (316.1, 95.0)], 4.6, za, zb, [(.4, 7.6, 19), (10.6, 18.2, 19), (21.2, 28.8, 19)])
za, zb = Z(120), dem1(315.8, 192.2); p120 = [(307.0, 217.0), (307.4, 211.8), (308.4, 206.0), (311.0, 198.0), (313.2, 194.0)]; L = LineString(p120).length; flights("120", p120, 5.4, za, zb, [(.4, .4 + (L - 6.6) / 3, 16), (3.4 + (L - 6.6) / 3, 3.4 + 2 * (L - 6.6) / 3, 16), (6.3 + 2 * (L - 6.6) / 3, L - .2, 16)])
swpaths = U(g for g in sw if g.intersection(PARK).area > .3 * g.area and g.area < 60000).intersection(PARK)
def across(q, t):                                              # width of the path polygon at a point, and its middle
    n = np.array([-t[1], t[0]]); l = LineString([np.array(q) - n * 9, np.array(q) + n * 9]).intersection(PATH0); b = [g for g in getattr(l, "geoms", [l]) if g.geom_type == "LineString" and g.distance(Point(q)) < .8]
    if not b: return None
    a, c = np.array(b[0].coords[0]), np.array(b[0].coords[-1]); return (a + c) / 2, np.hypot(*(c - a))
path_o = U(g for g, p in layer("sidewalk") if g.intersects(PARK)).intersection(PARK.buffer(.5)); PATH0 = path_o
GRAND = [(315.8, -143.8), (314.6, 193.9), (315.7, 95.0), (324.4, -131.2), (324.4, -150.1), (411.5, -559.4)]
SOLID = {(338.2, -269.2): 8, (364.2, -351.5): 9}
for f in O["f"]:
    if f["t"].get("highway") != "steps": continue
    p = [tuple(q) for q in f["p"]]
    if any(math.hypot(p[0][0] - a, p[0][1] - b) < 1 for a, b in GRAND[:5]) or not Point(p[0]).within(PARK.buffer(4)) or LineString(p).length < 1.2: continue
    l = LineString(p); ws = []; mid = []
    m = max(2, int(l.length / 4) + 1)
    for s in np.linspace(0, l.length, m):
        a, b = l.interpolate(max(0, s - .3)), l.interpolate(min(l.length, s + .3)); q = l.interpolate(s); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t); r = across((q.x, q.y), t)
        if r and r[1] < 8: ws.append(r[1]); mid.append(tuple(r[0]) if np.hypot(*(r[0] - [q.x, q.y])) < 1.6 else (q.x, q.y))
        else: mid.append((q.x, q.y))
    w_ = float(np.median(ws)) if ws else 3.2; w_ = min(max(w_, 1.8), 6.5); l = LineString(mid).simplify(.12); L = l.length; n = f["t"].get("step_count"); n = int(n) if n else 0
    e0, e1 = l.interpolate(0), l.interpolate(L); t0 = np.array(l.coords[0]) - np.array(l.coords[1]); t0 /= np.hypot(*t0); t1 = np.array(l.coords[-1]) - np.array(l.coords[-2]); t1 /= np.hypot(*t1)
    z0, z1 = dem1(e0.x + t0[0] * .7, e0.y + t0[1] * .7), dem1(e1.x + t1[0] * .7, e1.y + t1[1] * .7); dz = z1 - z0; sg = 1 if dz > 0 else -1; run = .36
    if not n: n = max(2, int(round((abs(dz) - .045 * L * (L > 9)) / .152)))
    if n * run > L * .96: run = L * .96 / n
    if L < 14: g = [(L - n * run) / 2, L - (L - n * run) / 2, n]; r = dz / n; tr = [[0, g[0], z0, z0]] + [[g[0] + i * run, g[0] + (i + 1) * run, z0 + r * (i + 1), z0 + r * (i + 1)] for i in range(n)] + [[g[1], L, z1, z1]]
    else:                                                      # step-ramp: groups set where the slope has dropped by their height
        r = sg * .152; slope = (dz - n * r) / (L - n * run); gsize = 2 if n / L < .8 else 3 if n / L < 1.3 else 5; prof = lambda s: dem1(l.interpolate(s).x, l.interpolate(s).y); s = .4; z = z0; left = n; tr = [[0, .4, z0, z0]]
        while left > 0 and s < L - run:
            rest = L - s - left * run; k = min(gsize, left); want = abs(prof(min(L, s + k * run / 2)) - z) >= (k * .152) * .5
            if want or rest < .8:
                for i in range(k): z += r; tr.append([s, s + run, z, z]); s += run
                left -= k; a = min(1.0, max(0., L - s - left * run)); tr.append([s, s + a, z, z + slope * a]); z += slope * a; s += a
            else: a = min(.5, rest); tr.append([s, s + a, z, z + slope * a]); z += slope * a; s += a
        if s < L: tr.append([s, L, z, z + slope * (L - s)]); z += slope * (L - s)
        e = z1 - z; tr = [[a, b, c + e * a / L, d_ + e * b / L] for a, b, c, d_ in tr]      # what is left over goes evenly into the ramps
        m = []
        for q in tr:                                           # join pieces of one ramp
            if m and abs(m[-1][3] - q[2]) < 1e-3 and q[1] - q[0] != run and m[-1][1] - m[-1][0] > .37: m[-1][1] = q[1]; m[-1][3] = q[3]
            else: m.append(list(q))
        tr = m
    tr = [[round(float(v), 3) for v in q] for q in tr if q[1] - q[0] > .003]; long_ = L > 14
    STAIR.append(dict(name="", p=[[round(a, 2), round(b, 2)] for a, b in l.coords], w=round(w_, 2), t=tr, kind="ramp" if long_ else "steps", rail=int(f["t"].get("handrail") == "yes")))
stairg = U(LineString(s["p"]).buffer(s["w"] / 2, cap_style=2, join_style=2) for s in STAIR)
print("stairs", len(STAIR), "treads", sum(len(s["t"]) for s in STAIR))

# ------------------------------------------------------------------ surfaces read from the aerial (classes only)
I4 = np.load(f"{RAW}/ortho4.npy"); s4 = lambda sg: cv2.GaussianBlur(I4, (0, 0), sg).astype(np.float32)
def region(mask, amin, simp=.25):                              # mask on the 4 px/m picture -> polygons
    c, h = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for i, q in enumerate(c):
        if h[0][i][3] >= 0 or len(q) < 8: continue
        r = [q[:, 0]] + [c[j][:, 0] for j in range(len(c)) if h[0][j][3] == i and len(c[j]) > 20]; g = Polygon(*[[(230 + (a[0] + .5) / 4, 460 - (a[1] + .5) / 4) for a in e] for e in (r[0],)], [[(230 + (a[0] + .5) / 4, 460 - (a[1] + .5) / 4) for a in e] for e in r[1:]]).buffer(0)
        if g.area > amin: out.append(g.buffer(.6).buffer(-1.2).buffer(.6).simplify(simp))
    return U(out)
f = s4(7); S3 = f.sum(-1); green = (2 * f[..., 1] - f[..., 2] - f[..., 0]) / S3; lawn = region(green > .004, 40).intersection(PARK)
field = Polygon(pts("452,-370 440,-384 431,-405 426,-430 425,-452 427,-475 433,-496 442,-508 456,-517 470,-520 484,-518 497,-512 503,-503 504,-480 505,-450 506,-420 505,-396 499,-378 488,-368 466,-364")).buffer(4).buffer(-4)
f = s4(3); warm = (f[..., 2] - f[..., 0]) / f.sum(-1); lum = f.sum(-1) / 3; clay = region((lum > 168) & (warm > .02), 60, .15).intersection(field.buffer(1)); clay = U(max(polys(clay.intersection(b)), key=lambda g: g.area) for b in (box(425, -480, 466, -425), box(470, -425, 512, -384)))
print("lawn", round(lawn.area), "clay", round(clay.area))

# ------------------------------------------------------------------ our part of the plane
street_e = box(465, Y0, X1, Y1).difference(oldstreet)
park = parkpoly.difference(west).buffer(.02).buffer(-.02); park = U([park, U(q[1] for q in PLAT), wallg, stairg.intersection(PARK.buffer(3))]).difference(U([bldg.difference(PARK), box(200, 380, 239, 460)]))
oldkerb = oldpoly(["road", "paint", "median", "crosswalk", "curb"]).buffer(.03)
gap = U([U(LineString(w["c"]).buffer(-4, single_sided=True, cap_style=2) for w in W_ if w["kind"] == "main"), U(LineString(w["c"]).buffer(-10, single_sided=True, cap_style=2) for w in W_ if w["kind"] == "main" and "low" not in w).intersection(drive), *[Polygon([w["c"][0], (w["c"][0][0] - 9, w["c"][0][1]), (w["c"][-1][0] - 9, w["c"][-1][1]), w["c"][-1]]).buffer(.02).intersection(U([drive, Polygon(w["c"]).buffer(.6)])) for w in W_ if w["kind"] == "bay"]]).difference(U([oldkerb, park, bldg.buffer(.05)])); gap = gap.buffer(.45, join_style=2).buffer(-.45, join_style=2).difference(U([oldkerb, park, bldg.buffer(.05)])); gap = U(g for g in polys(gap.buffer(-.02).buffer(.02)) if g.area > .1); print("strip behind the wall", round(gap.area))
D = U([park, gap, street_e.difference(bldg.difference(PARK))]); D = U(g for g in polys(D) if g.area > 1.5)
oldroad = oldpoly(["road", "paint", "median"]); roadn = road_s.intersection(box(460, Y0, X1, Y1)).difference(park.buffer(.2)).difference(oldstreet); swe = U(sw).intersection(box(460, Y0, X1, Y1)).difference(park)
kerb = roadn.buffer(.18, join_style=2).difference(U([roadn, oldroad, med])); medn = med.intersection(box(460, Y0, X1, Y1))
paths = path_o.difference(U([stairg, wallg, *[q[1] for q in PLAT]])).simplify(.06); conc = U(LineString(f["p"]).buffer(5) for f in O["f"] if f["t"].get("highway") in ("footway", "steps") and f["t"].get("surface") == "concrete" and f["t"].get("footway") is None)
SE = box(506.2, -578.5, 527.2, -558.4); SW = Polygon(pts("409.6,-572.8 411.6,-577.4 417.6,-577.8 423.6,-574 424,-566.5 421.4,-561 416.6,-558.6 411.4,-559.2 407.8,-562.4")); PLAT.append(["rp_mhexd", SW.difference(U([wallg, stairg])), med_z(SW), -1])
# courts, playgrounds
CT = dict(rp_mblue=box(482.2, -383.4, 502.2, -369.6), rp_mcourt=U([Polygon(pts("361.6,123.4 384.6,122.8 384.1,76.1 361.5,76.8")), Polygon(pts("358.6,364.2 376.4,364.2 376.4,340.4 358.6,340.4"))]),
          rp_msafe=U([Polygon(pts("365.6,-70.9 365.3,-64.1 361.3,-57.4 361.3,-50.3 365.9,-40.4 369.9,-37.2 375.4,-36.1 381.0,-39.5 385.1,-48.2 385.7,-60.5 382.2,-69.2 385.4,-72.0 385.9,-76.3 382.9,-80.5 376.5,-81.0 368.0,-76.6")).buffer(1.5).buffer(-1.5), Polygon(pts("466.9,-526.1 463.6,-531.9 466.8,-538.5 477.7,-538.9 483.3,-535.7 484.0,-532.7 481.9,-524.0 468.1,-523.8")).buffer(2).buffer(-2),
                        Polygon(pts("339.8,436.3 333.9,433.3 329.6,436.0 319.4,435.1 312.9,429.3 310.1,418.2 313.3,396.1 319.7,378.9 325.8,381.6 327.6,387.3 347.6,387.5 347.5,402.1 331.1,402.4 328.8,400.2 327.1,401.4 326.0,420.8 334.4,422.9 341.1,421.6 348.5,423.0 349.4,435.8")).buffer(1).buffer(-1), Polygon(pts("352,424 376,427 376.5,400 372,381 360,379 352,384"))]),
          rp_mpad=U([box(366.4, 10.5, 387, 44.5), Polygon(pts("349.5,436 376,434 377,427 351,424")), Polygon(pts("347.8,424 352,424 352,384 347.7,386"))]))
CT["rp_mpad"] = CT["rp_mpad"].difference(CT["rp_msafe"])
cl = []                                                        # painted lines
def rect(x0, y0, x1, y1): cl.append(box(x0, y0, x1, y1).exterior.buffer(.03))
def arc(cx, cy, r, a0, a1): cl.append(LineString([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, 20)]).buffer(.03, cap_style=2))
def hoop(cx, cy, dx, dy, half):                                # basketball half court, basket line at (cx, cy), playing toward (dx, dy)
    nx, ny = -dy, dx; Q = lambda a, b: (cx + dx * a + nx * b, cy + dy * a + ny * b); ln = lambda a, b, c, d_: cl.append(LineString([Q(a, b), Q(c, d_)]).buffer(.03, cap_style=2)); ln(0, -1.83, 5.8, -1.83); ln(0, 1.83, 5.8, 1.83); ln(5.8, -1.83, 5.8, 1.83); a = math.atan2(dy, dx); q = Q(1.6, 0); arc(*q, min(6.0, half - .3), a - math.pi / 2, a + math.pi / 2); q = Q(5.8, 0); arc(*q, 1.83, a - math.pi / 2, a + math.pi / 2)
for x in (487.2, 497.2): rect(x - 4.4, -382.9, x + 4.4, -370.1); hoop(x, -382.9, 0, 1, 4.4); hoop(x, -370.1, 0, -1, 4.4)
for y0 in (78.2, 101.6): rect(364, y0, 382.4, y0 + 20.4); hoop(364, y0 + 10.2, 1, 0, 8.); hoop(382.4, y0 + 10.2, -1, 0, 8.); arc(373.2, y0 + 10.2, 1.8, 0, 6.283); cl.append(LineString([(373.2, y0), (373.2, y0 + 20.4)]).buffer(.03))
for x0 in (360.8, 368.8):
    for s in (1, -1): y = 352.6 + s * .25; cl += [LineString([(x0, y), (x0, y + s * 10.3), (x0 + 6.1, y + s * 10.3), (x0 + 6.1, y)]).buffer(.03), LineString([(x0, y + s * 4.9), (x0 + 6.1, y + s * 4.9)]).buffer(.03)]
cl = U(cl); bb = []                                          # foul lines of the two diamonds: home plate and direction of the axis
for hx, hy, a in ((437.6, -438.2, -52), (505.0, -390.2, 218)):
    for s in (-45, 45): t = math.radians(a + s); bb.append(LineString([(hx + .4 * math.cos(t), hy + .4 * math.sin(t)), (hx + 33 * math.cos(t), hy + 33 * math.sin(t))]).buffer(.045, cap_style=2))
bb = U(bb).intersection(field)

# ------------------------------------------------------------------ rock: ground steeper than a bank holds, away from the masonry
sm = gaussian_filter(H0, 1.4); gyy, gxx = np.gradient(sm, ST); slope = np.hypot(gxx, gyy); inpark = shapely.contains_xy(PARK.buffer(-1), gx, gy)
wd = shapely.distance(shapely.points(gx[inpark], gy[inpark]), unary_union([LineString(w["c"]) for w in W_ if "low" not in w])); ins = np.zeros(gx.shape); ins[inpark] = wd; 
SITES = [Polygon(pts("311.6,347.8 316.8,338.6 319.5,323.4 327.5,329.6 327.8,336.7 328.9,345.4 322.7,352.4")), Polygon(pts("406,-284 424,-287 424,-303 431,-318 432,-346 424,-352 416,-338 409,-318 404,-300"))]
mr = inpark & (ins > 3.6) & (slope > .80); mr = cv2.morphologyEx(mr.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); mr = cv2.morphologyEx(mr, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
c, h = cv2.findContours(mr, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); rk = [Polygon([(X0 + a[0] * ST, Y0 + a[1] * ST) for a in q[:, 0]]).buffer(.5) for q in c if len(q) > 6]
rock = U([g for g in rk if g.area > 7] + SITES).buffer(1.2).buffer(-.9).simplify(.2).difference(U([stairg.buffer(.05), paths.buffer(.15), wallg.buffer(1.0), pond.buffer(.1), stru.buffer(1), U(CT.values()), U(q[1] for q in PLAT).buffer(.8), field]))
rock = U(g for g in polys(rock) if g.area > 6); print("rock", len(polys(rock)), round(rock.area))

# ------------------------------------------------------------------ stack: first claims win
def rough(g, r):
    q = []
    for e in [r_ for p_ in polys(g) for r_ in (p_.exterior, *p_.interiors)]:
        n = max(6, int(e.length / 3.4)); t = [e.length * k / n for k in range(n)]; a = np.array([e.interpolate(k).coords[0] for k in t]); b = np.array([e.interpolate((k + .05) % e.length).coords[0] for k in t]); d_ = b - a; d_ /= np.maximum(1e-9, np.hypot(*d_.T))[:, None]
        sg = 1 if e.is_ccw else -1; w_ = r * rng.uniform(.15, 1.0, n) ** 1.6; o = a + np.c_[d_[:, 1], -d_[:, 0]] * (sg * w_)[:, None]; i_ = a - np.c_[d_[:, 1], -d_[:, 0]] * (sg * .05)
        for k in range(n):
            l = (k + 1) % n; z = Polygon([i_[k], i_[l], o[l], o[k]]); q.append(z if z.is_valid else z.convex_hull)
    return U(q)
ppl = paths.difference(U(CT.values()))
edge = ppl.buffer(.12, quad_segs=1).difference(U([ppl, stairg.buffer(.3), rock, wallg, pond])).intersection(PARK).difference(U([*CT.values(), stru]))
dirt = rough(ppl.simplify(.15).buffer(.12), 1.2); foot = pond.buffer(.75).difference(pond)
BAYS = U(q[1] for q in PLAT if q[3] > 0 and q[0] in ("rp_mbay", "rp_mbrick")); LIP = BAYS.buffer(1.6).intersection(gap.buffer(1.6)).difference(U([paths, drive]))      # the strip between the pavement of the Drive and the floor of a bay
STACK = [("", U([wallg, stairg, stru.buffer(-.02)]))] + [(q[0], q[1]) for q in PLAT] + [("rp_mline", cl), ("rp_mline", bb), ("road", roadn), ("curb", kerb), ("rp_mstrip", medn), ("sidewalk", swe), ("sidewalk", gap), ("rp_mlip", LIP), ("rp_mhexd", SE), ("rp_mpond", pond), ("rp_mbank", foot),
         *CT.items(), ("rp_mconc", ppl.intersection(conc)), ("rp_mpath", ppl), ("rp_medge", edge), ("rp_mclay", clay), ("rp_mfield", field), ("rp_mrock", rock), ("rp_mdirt", dirt), ("rp_mlawn", lawn), ("rp_mwood", park), ("rp_myard", D)]
left = D; LAY = []
for nm, g in STACK:
    q = set_precision(g.intersection(left), .002); q = U(a for a in polys(q) if a.area > .004); left = left.difference(q)
    if nm and not q.is_empty: LAY.append([nm, q])
print({n: round(g.area) for n, g in LAY}, "unclaimed", round(left.area, 2))

# ------------------------------------------------------------------ levelled surfaces
def level(Z, g, sig, fade):
    shapely.prepare(g); m = shapely.contains_xy(g, gx, gy).astype(float); s = sig / ST; w = gaussian_filter(m, s); q = gaussian_filter(Z * m, s) / np.maximum(w, 1e-4)
    dist, (iy, ix) = distance_transform_edt(m < .5, return_indices=True); q = q[iy, ix]; t = 1 - np.clip(dist * ST / fade, 0, 1); t = t * t * (3 - 2 * t); return Z * (1 - t) + (q + (Z - Z[iy, ix]) * .35) * t
H = H0.copy(); H = np.where(shapely.contains_xy(rock, gx, gy), H, gaussian_filter(H, .8))
inr = shapely.contains_xy(rock.buffer(-.3), gx, gy); H -= .55 * np.clip(gaussian_filter(inr.astype(float), 1.0), 0, 1)          # the soil dives under the outcrops, which are meshes of their own
H = level(H, paths, 1.2, 1.4); H = level(H, field, 6, 3)
for n in CT: H = level(H, CT[n], 5, 2)
H = level(H, U([SE]), 5, 2); H = level(H, U([roadn, swe, kerb]), 2.2, 2)
WL = 7.02                                                    # the pond's water level: lidar of its banks
mp = shapely.contains_xy(pond.buffer(4), gx, gy); dp = shapely.distance(shapely.points(gx[mp], gy[mp]), pond); inp = shapely.contains_xy(pond, gx[mp], gy[mp]); bz = H[mp]; WL = float(np.percentile(H0[mp][inp], 20)) if inp.any() else WL
H[mp] = np.where(inp, WL - .02, np.where(dp < 4, np.minimum(np.maximum(bz, WL + .12 + dp * .10), WL + .12 + dp * .8), bz)); print("water", round(WL, 2))
# meet the ground that is already there along every free border
kept = np.concatenate([OLD[n].reshape(-1, 3) for n in OLD if n in ("road", "sidewalk", "curb", "paint", "parkgrass", "parkpath", "median", "yard") and len(OLD[n])]).astype(float); kept = kept[~shapely.contains_xy(D.buffer(.02), kept[:, 0], kept[:, 1])]
bl = D.boundary.difference(U([LineString(w["c"]).buffer(1.2) for w in W_] + [box(X1 - 1, -900, X1 + 9, 900), box(0, Y0 - 9, 900, Y0 + 1), box(0, Y1 - 1, 900, Y1 + 9), bldg.buffer(.3)])); kt = cKDTree(kept[:, :2]); ed = []
for l in getattr(bl, "geoms", [bl]):
    for s in np.arange(0, l.length, .5):
        q = l.interpolate(s); d_, i_ = kt.query([q.x, q.y], k=3)
        if d_[0] < 1.6: ed.append((q.x, q.y, float((kept[i_, 2] / (d_ + .05)).sum() / (1 / (d_ + .05)).sum())))
ed = np.array(ed); print("border points", len(ed)); et = cKDTree(ed[:, :2]); m = shapely.contains_xy(D.buffer(1), gx, gy); q = np.c_[gx[m], gy[m]]; d_, i_ = et.query(q, k=4, distance_upper_bound=6.); v = np.isfinite(d_); w_ = np.where(v, 1 / (np.where(v, d_, 1) + .1), 0); offz = (np.where(v, ed[np.where(v, i_, 0), 2], 0) * w_).sum(1) / np.maximum(w_.sum(1), 1e-9); k = np.where(v[:, 0], np.clip(1 - d_[:, 0] / 5.5, 0, 1), 0); k = k * k * (3 - 2 * k); H[m] = H[m] * (1 - k) + offz * k
def bil(x, y): return map_coordinates(H, [(np.asarray(y, float) - Y0) / ST, (np.asarray(x, float) - X0) / ST], order=1, mode="nearest")

# ------------------------------------------------------------------ side-aware heights beside the walls (as cook_riverpark.py; here the higher side is always the right hand)
SEG = []
for k, w in enumerate(W_):
    if w["kind"] == "stair" or "low" in w: continue
    q = w["c"]
    for i in range(len(q) - 1): SEG.append((k, *q[i], *q[i + 1], w["top"][i], w["top"][i + 1], w["bot"][i], w["bot"][i + 1], -1, T / 2, i == 0, i == len(q) - 2))
SEG = np.array(SEG, float); RW = 3.0; stree = STRtree([LineString([(s[1], s[2]), (s[3], s[4])]) for s in SEG])
def heights(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); z = bil(x, y); P_ = shapely.points(x, y); pi, si = stree.query(P_, predicate="dwithin", distance=RW + .35)
    if len(pi):
        S = SEG[si]; px, py = x[pi], y[pi]; ax, ay, bx, by = S[:, 1], S[:, 2], S[:, 3], S[:, 4]; dx, dy = bx - ax, by - ay; L = np.hypot(dx, dy); dx, dy = dx / L, dy / L
        u = (px - ax) * dx + (py - ay) * dy; t = np.clip(u, 0, L); c = dx * (py - ay) - dy * (px - ax); qx, qy = ax + dx * t, ay + dy * t; dist = np.hypot(px - qx, py - qy); over = np.where((u < 0) & (S[:, 11] > 0), -u, np.where((u > L) & (S[:, 12] > 0), u - L, 0))
        order = np.lexsort((-np.abs(c), np.round(dist, 5), pi)); first = np.r_[True, pi[order][1:] != pi[order][:-1]]; o = order[first]; S, dist, t, L, c, over = S[o], dist[o], t[o], L[o], c[o], over[o]; qx, qy, dx, dy = qx[o], qy[o], dx[o], dy[o]; i = pi[o]
        f = t / L; up = np.sign(np.where(np.abs(c) < 1e-6, 1, c)) * S[:, 9] > 0; face = np.where(up, S[:, 5] + (S[:, 6] - S[:, 5]) * f, S[:, 7] + (S[:, 8] - S[:, 7]) * f)
        dw = np.maximum(0, dist - S[:, 10]); nx, ny = -dy * np.sign(c), dx * np.sign(c); far = bil(qx + nx * (RW + S[:, 10]), qy + ny * (RW + S[:, 10])); a = np.clip(dw / RW, 0, 1); a = a * a * (3 - 2 * a) * .5 + a * .5
        v = face + (far - face) * a; k = np.clip(1 - (over - .2) / 1.8, 0, 1); k = np.where(dw >= RW, 0, k); z[i] = z[i] * (1 - k) + v * k
    return z

# ------------------------------------------------------------------ adaptive cells
nearw = wallg.buffer(1.0); shapely.prepare(nearw); fine = U([paths, field]); shapely.prepare(fine); cells = []; shapely.prepare(D)
def split(x, y, s):
    b = box(x, y, x + s, y + s)
    if not D.intersects(b): return
    if s > 2:
        hit = nearw.intersects(b); n = int(s / ST); i, j = int(round((x - X0) / ST)), int(round((y - Y0) / ST)); Z_ = H[max(0, j):j + n + 1, max(0, i):i + n + 1]; err = 0
        if Z_.shape == (n + 1, n + 1) and i >= 0 and j >= 0:
            a = np.linspace(0, 1, n + 1); lin = (Z_[0, 0] * (1 - a) + Z_[0, -1] * a)[None] * (1 - a[:, None]) + (Z_[-1, 0] * (1 - a) + Z_[-1, -1] * a)[None] * a[:, None]; err = np.abs(Z_ - lin).max()
        tol = .06 if fine.intersects(b) else .14
        if hit or err > tol * (2.0 if s <= 4 else 1) or s > 16:
            h = s / 2
            for a in (0, h):
                for c in (0, h): split(x + a, y + c, h)
            return
    cells.append((x, y, s))
for i in range(int(X0 // 16), int(X1 // 16) + 1):
    for j in range(int(Y0 // 16), int(Y1 // 16) + 1): split(i * 16., j * 16., 16.)
corners = {(x + a, y + b) for x, y, s in cells for a in (0, s) for b in (0, s)}; print("cells", len(cells))
def ring(x, y, s):
    r = []; n = int(s // 2)
    for k in range(n): r.append((x + 2. * k, y))
    for k in range(n): r.append((x + s, y + 2. * k))
    for k in range(n): r.append((x + s - 2. * k, y + s))
    for k in range(n): r.append((x, y + s - 2. * k))
    return [q for q in r if q in corners]
CP = [Polygon(ring(*c)) for c in cells]; ctree = STRtree(CP); OUTM = {}; pz = []
def cut(nm, g, zfix=None):
    V, T_, base = OUTM.setdefault(nm, ([], [], [0]))
    for q in polys(g):
        shapely.prepare(q); idx = ctree.query(q, predicate="intersects"); ca = np.array(CP, dtype=object)[idx]; inside = shapely.contains_properly(q, ca)
        for c, ins_ in zip(ca, inside):
            for r in ([c] if ins_ else polys(q.intersection(c))):
                if r.area < 2e-3: continue
                v, t = earcut.triangulate(r); z = np.full(len(v), zfix) if zfix is not None else heights(v[:, 0], v[:, 1]); V.append(np.c_[v, z]); T_.append(t + base[0]); base[0] += len(v)
pl = {id(q[1]): q[2] for q in PLAT}; k = 0
for nm, g in LAY:
    z = PLAT[k][2] if k < len(PLAT) and nm == PLAT[k][0] else None; k += z is not None
    cut(nm, g if nm != "rp_mpond" else Polygon(), z)
data = {}
for n, (V, T_, b) in OUTM.items():
    if not V: continue
    v, t = np.concatenate(V), np.concatenate(T_)
    if n in ("sidewalk", "curb", "rp_mstrip", "rp_myard"): v[:, 2] += .13 * np.clip(1.1 - np.clip(shapely.distance(shapely.points(v[:, :2]), roadn) / 9, 0, 1), 0, 1) if n != "curb" else .13
    if n == "rp_mlip":
        P_ = shapely.points(v[:, :2]); gi = gap.buffer(-.15); ng = shapely.get_point(shapely.shortest_line(gi, P_), 0); zg = heights(shapely.get_x(ng), shapely.get_y(ng)); zg += .13 * np.clip(1.1 - np.clip(shapely.distance(ng, roadn) / 9, 0, 1), 0, 1); dg = shapely.distance(gap, P_); bp = [(q[1], q[2]) for q in PLAT if q[3] > 0]; dd = np.stack([shapely.distance(g, P_) for g, _ in bp]); j = dd.argmin(0); dp = dd.min(0); zp = np.array([z for _, z in bp])[j]; v[:, 2] = (zg * dp + zp * dg) / np.maximum(dp + dg, 1e-3)
    key = np.round(v * [200, 200, 100]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv[t]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); data[n] = (v[first].astype(np.float32), f[ok].astype(np.uint32))
print({n: len(t) for n, (v, t) in data.items()}, "triangles", sum(len(t) for v, t in data.values()))
faces = []; kz = U([kerb, medn]).buffer(.03); shapely.prepare(kz)
for g in polys(roadn):
    for r in [g.exterior, *g.interiors]:
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a)); m = (a + b) / 2
            if L < .01 or not shapely.contains_xy(kz, *m): continue
            n = max(1, int(L / 3)); s = [a + (b - a) * k / n for k in range(n + 1)]
            for u, w in zip(s, s[1:]): faces.append((*u, *w))
F = np.array(faces); za, zb = heights(F[:, 0], F[:, 1]), heights(F[:, 2], F[:, 3]); F = np.c_[F[:, :2], za - .02, za + .13, F[:, 2:], zb - .02, zb + .13].astype(np.float32)
DT = []
for g in polys(D.buffer(.004)):
    x0, y0, x1, y1 = g.bounds
    for i in range(math.floor(x0 / 20), math.ceil(x1 / 20)):
        for j in range(math.floor(y0 / 20), math.ceil(y1 / 20)):
            for q in polys(g.intersection(box(i * 20, j * 20, i * 20 + 20, j * 20 + 20))):
                if q.area > 1e-4: v, t = earcut.triangulate(q); DT.append(v[t].reshape(-1, 6))
DT = np.concatenate(DT).astype(np.float32)

# ------------------------------------------------------------------ trees: the city's inventory for the whole footprint
TR, cat = [], []; bad = U([roadn, paths.buffer(-.5), wallg.buffer(.4), stairg.buffer(.25), stru.buffer(.8), pond.buffer(-.5), field.buffer(-1.5), clay, *CT.values()]); shapely.prepare(bad); seen = []
for g, p in layer("trees", None):
    x, y = g.centroid.x, g.centroid.y; dbh = float(p.get("dbh") or 0); sp = (p.get("genusspecies") or "Unknown").split(" - ")
    if p.get("tpstructure") not in ("Full", None) or p.get("tpcondition") == "Dead" or dbh < 1 or not shapely.contains_xy(D, x, y) or shapely.contains_xy(bad, x, y): continue
    if any((x - a) ** 2 + (y - b) ** 2 < 1.0 for a, b in seen): continue
    seen.append((x, y)); s = sp[1] if len(sp) > 1 else sp[0]
    if s not in cat: cat.append(s)
    TR.append((x, y, dbh * .0254, cat.index(s), 0))
print("trees", len(TR))

# ------------------------------------------------------------------ furniture
R = {}; r2 = lambda v: round(float(v), 2); r3 = lambda v: round(float(v), 3)
R["walls"] = [dict(kind=w["kind"], n=w.get("n", 0), low=w.get("low", 0), p=[[r3(a), r3(b)] for a, b in w["c"]], top=[r2(v) for v in w["top"]], bot=[r2(v) for v in w["bot"]]) for w in W_]
R["stairs"] = STAIR; R["water"] = dict(z=r2(WL), rings=[[[r2(a), r2(b)] for a, b in r.coords] for r in (pond.exterior, *pond.interiors)])
def ways(kind): return [f for f in O["f"] if f["t"].get("barrier") == kind]
R["lamps"] = []; taken = U([stairg.buffer(1.0), wallg.buffer(.8)])
axes = [LineString(f["p"]) for f in O["f"] if f["t"].get("highway") in ("footway", "steps") and LineString(f["p"]).within(PARK.buffer(2)) and LineString(f["p"]).length > 3]; axes = shapely.line_merge(unary_union(axes)); got = []
for l in getattr(axes, "geoms", [axes]):
    n = max(1, int(round(l.length / 27)))
    for i in range(n):
        s = (i + .5) * l.length / n; a, b = l.interpolate(max(0, s - .5)), l.interpolate(min(l.length, s + .5)); q = np.array(l.interpolate(s).coords[0]); t = np.array([b.x - a.x, b.y - a.y]); t /= max(1e-6, np.hypot(*t)); nn = np.array([-t[1], t[0]]) * (1 if i % 2 else -1)
        for sgn in (1, -1):
            for o in np.arange(1., 7, .25):
                c = q + nn * o * sgn
                if not path_o.buffer(.55).contains(Point(c)): break
            else: continue
            if taken.contains(Point(c)) or rock.contains(Point(c)) or not PARK.contains(Point(c)) or any(np.hypot(*(c - g)) < 17 for g in got): continue
            got.append(c); break
R["lamps"] = [[r2(a), r2(b)] for a, b in got]
R["benches"] = [[r2(f["p"][0][0]), r2(f["p"][0][1])] for f in O["f"] if f["t"].get("amenity") == "bench"]
R["fences"] = [[[r2(a), r2(b)] for a, b in f["p"]] for f in ways("fence")]
R["rock"] = [[[[r2(a), r2(b)] for a, b in r.coords] for r in (g.exterior, *g.interiors)] for g in polys(rock)]
R["paths"] = [[[[r2(a), r2(b)] for a, b in r.coords] for r in (g.exterior, *g.interiors)] for g in polys(paths.simplify(.05))]
R["spots"] = {k: [[r2(f["p"][0][0]), r2(f["p"][0][1])] for f in O["f"] if f["t"].get("amenity") == k] for k in ("drinking_water", "waste_basket", "bbq")}
def ws(f, s): b = s.encode(); f.write(struct.pack("<B", len(b)) + b)
with open(f"{OUT}/morningpark.bin", "wb") as f:
    f.write(struct.pack("<i", len(data)))
    for n, (v, t) in data.items(): ws(f, n); f.write(struct.pack("<i", len(v)) + v.tobytes() + struct.pack("<i", t.size) + t.tobytes())
    f.write(struct.pack("<i", len(F)) + F.tobytes()); f.write(struct.pack("<i", len(DT)) + DT.tobytes()); f.write(struct.pack("<i", len(cat)))
    for c in cat: ws(f, c)
    f.write(struct.pack("<i", len(TR)) + np.array(TR, np.float32).tobytes()); G = H[::2, ::2]; f.write(struct.pack("<fffii", X0, Y0, ST * 2, G.shape[1], G.shape[0]) + np.round(np.clip(G, 0, 600) * 100).astype(np.uint16).tobytes())
json.dump(R, open(f"{OUT}/morningpark.json", "w"), separators=(",", ":")); np.savez_compressed(f"{RAW}/cooked.npz", H=H.astype(np.float32), H0=H0.astype(np.float32), rock=shapely.contains_xy(rock, gx, gy))
print("lamps", len(R["lamps"]), "KB", os.path.getsize(f"{OUT}/morningpark.bin") // 1024, os.path.getsize(f"{OUT}/morningpark.json") // 1024)
if len(sys.argv) > 3:
    COL = dict(road=(80, 80, 84), curb=(255, 0, 0), sidewalk=(200, 200, 200), median=(120, 140, 90), rp_myard=(140, 130, 120), rp_mbay=(230, 220, 180), rp_mbrick=(200, 150, 110), rp_mstone=(230, 230, 230), rp_mhexd=(150, 150, 190), rp_mline=(255, 255, 255), rp_mpath=(120, 120, 140), rp_mconc=(190, 190, 180), rp_medge=(255, 120, 0), rp_mclay=(220, 190, 140), rp_mfield=(90, 170, 70), rp_mlawn=(120, 190, 90), rp_mwood=(110, 85, 55), rp_mrock=(60, 60, 90), rp_mdirt=(170, 140, 100), rp_mbank=(90, 70, 60), rp_mblue=(60, 90, 190), rp_mcourt=(170, 90, 60), rp_msafe=(80, 150, 190), rp_mpad=(210, 205, 190))
    S = 6; im = np.full((int((Y1 - Y0) * S), int((X1 - X0) * S), 3), (255, 0, 255), np.uint8)
    for n, (v, t) in data.items():
        for a in v[t]: q = np.round([((x - X0) * S * 8, (Y1 - y) * S * 8) for x, y, _ in a]).astype(np.int32); cv2.fillConvexPoly(im, q, COL.get(n, (255, 255, 0))[::-1], cv2.LINE_8, 3); cv2.polylines(im, [q], True, tuple(int(c * .8) for c in COL.get(n, (255, 255, 0))[::-1]), 1, cv2.LINE_8, 3)
    for s in STAIR:
        l = LineString(s["p"])
        for a, b, *_ in s["t"]:
            q = l.interpolate(a); e = l.interpolate(min(l.length, a + .1)); e0 = l.interpolate(max(0, a - .1)); t = np.array([e.x - e0.x, e.y - e0.y]); t /= np.hypot(*t); h = s["w"] / 2; cv2.line(im, (int((q.x - t[1] * h - X0) * S), int((Y1 - q.y - t[0] * h) * S)), (int((q.x + t[1] * h - X0) * S), int((Y1 - q.y + t[0] * h) * S)), (0, 0, 0), 1)
    for x, y in R["lamps"]: cv2.circle(im, (int((x - X0) * S), int((Y1 - y) * S)), 5, (0, 255, 255), -1)
    for x, y, *_ in TR: cv2.circle(im, (int((x - X0) * S), int((Y1 - y) * S)), 3, (0, 90, 0), -1)
    cv2.imwrite(sys.argv[3], im, [1, 85])
