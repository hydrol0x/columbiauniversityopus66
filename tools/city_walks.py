#!/usr/bin/env python3
"""The pavements of the city, by rule: a ramp at every crossing. (The flags, from the house line to the kerb in one grid, are laid by tools/paving.py.)

    python3 tools/city_walks.py [assets/world] [--write] [--list]

The survey only knows a point where the kerb is low; tools/cook_*.py made a soft hollow round it. Here every end of a crossing (src/markings_cross.inc) gets the ramp the city builds: the kerb
flush with the road over its width, a slab that climbs to the pavement in 1.7 m, a flare on either side, a studded mat behind the kerb (src/area_ramps.cpp draws it from ramps.bin).
Hollows that belong to no crossing stay as they are; medians too. Reads and writes ground.bin, north_ground.bin and south_ground.bin (sidewalk, curb, faces of the kerbs) and moves the patches of mend.bin with them; run it on a ground.bin without ramps (it refuses another), tools/paving.py after it.
"""
import math, os, re, struct, sys
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earcut
HERE = os.path.dirname(os.path.abspath(__file__))
W, DEEP, FLARE, LIP, UP = 1.83, 1.70, 1.10, .010, .15      # six feet wide; the lip left over the road, the height of a kerb
REACH = 3.4      # all round the middle the ground is laid anew

def load(path):
    d = open(path, "rb").read(); n, = struct.unpack_from("<i", d, 0); q = 4; G = {}
    for _ in range(n):
        l = d[q]; s = d[q + 1:q + 1 + l].decode(); q += 1 + l; t, = struct.unpack_from("<i", d, q); q += 4
        G[s] = np.frombuffer(d, "<f4", t * 9, q).reshape(-1, 3, 3).astype(float); q += t * 36
    m, = struct.unpack_from("<i", d, q); F = np.frombuffer(d, "<f4", m * 8, q + 4).reshape(m, 8).astype(float); return G, F, d[q + 4 + m * 32:]
def save(path, G, F, tail):
    o = [struct.pack("<i", len(G))]
    for s, T in G.items(): o += [bytes([len(s)]), s.encode(), struct.pack("<i", len(T)), np.asarray(T, "<f4").tobytes()]
    o += [struct.pack("<i", len(F)), np.asarray(F, "<f4").tobytes(), tail]
    with open(path + ".n", "wb") as f: f.write(b"".join(o))
    os.rename(path + ".n", path)
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-7]
class Sheet:      # a surface as triangles: height at a place
    def __init__(s, T): s.T = T; s.P = shapely.polygons(T[..., :2]); ok = shapely.area(s.P) > 1e-7; s.T, s.P = T[ok], s.P[ok]; s.tree = STRtree(s.P)
    def z(s, x, y, far=.3):
        p = Point(x, y); k = s.tree.query(p, "dwithin", far)
        if not len(k): return None
        k = k[np.argmin(shapely.distance(s.P[k], p))]; a, b, c = s.T[k]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d; v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
        return a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
    def near(s, g): return s.tree.query(g, "intersects")
def read(path):
    """[(middle on the edge of the road, direction into the pavement)] from ramps.bin"""
    if not os.path.exists(path): return []
    d = open(path, "rb").read(); return [(np.array(q[:2], float), np.array(q[2:], float)) for q in struct.iter_unpack("<4f", d[4:])]
def slabs(x, d):
    """the ramp's slab and its two flares on the plan, from the back of the kerb"""
    n = np.array([-d[1], d[0]]); a, b = W / 2, W / 2 + FLARE; Q = lambda s, t: tuple(x + d * s + n * t)
    return [Polygon([Q(-.1, u), Q(DEEP, u), Q(DEEP, v), Q(-.1, v)]) for u, v in ((-a, a), (a, b), (-b, -a))]
def crossings():
    for l in open(os.path.join(HERE, "..", "src", "markings_cross.inc")):
        if l.startswith("{"): q = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", l.replace("f", ""))]; a = np.array(q[2:4]); yield np.array(q[:2]), a / np.hypot(*a), q[4], q[7], int(q[9])

    for l in re.findall(r"slant\(\{([^}]*)\}, \{([^}]*)\}, [^,]*, ([\d.]+)f", open(os.path.join(HERE, "..", "src", "area_markings.cpp")).read()):      # under the elevated line
        p, q = (np.array([float(v.replace("f", "")) for v in k.split(",")]) for k in l[:2]); d = q - p; L = np.hypot(*d); yield (p + q) / 2, d / L, float(l[2]), L / 2, 0
def places(kerb):
    """[(middle on the edge of the road, end of the marks, direction into the pavement, id)]"""
    out = []
    def first(p, d, back, on):      # from p along d: the edge of the road
        l = LineString([p - d * back, p + d * on]); g = l.intersection(kerb)
        return None if g.is_empty else min(l.project(Point(c)) for q in getattr(g, "geoms", [g]) for c in q.coords) - back
    def seat(x, d):      # how far either side of the ramp lies from the edge
        n = np.array([-d[1], d[0]]); return [first(x + n * w, d, 2, 2) for w in (-W / 2, W / 2)]
    for m, a, half, s, ident in crossings():
        for e in (-1, 1):
            d = a * e; n = np.array([-d[1], d[0]]); end = m + d * s; got = None; back = min(s, 3.5); most = max(0, half - W / 2)
            for wide in (0, 2.4):      # within the marks, else a little beside them
                best = None
                for v in np.arange(-most - wide, most + wide + .01, .15):
                    t = first(end + n * v, d, back, 4.5)
                    if t is None: continue
                    x = end + n * v + d * t; q = seat(x, d)
                    if None in q: continue
                    skew = abs(q[0] - q[1]) + .5 * (abs(q[0]) + abs(q[1])); cost = skew * 3 + abs(v) * .25
                    if best is None or cost < best[0]: best = (cost, x, skew)
                if best and best[2] <= (1.1 if not wide else .5): got = (best[1], end, d, ident); break
            if got is None:      # the marks end at the round of a corner: square to it
                for v in (0, .5, -.5, 1, -1, 1.5, -1.5):
                    t = first(end + n * v, d, back, 3.5)
                    if t is None: continue
                    x = end + n * v + d * t; best = None
                    for w in np.radians(np.arange(-70, 71, 5)):
                        k = d * math.cos(w) + n * math.sin(w); q = seat(x, k)
                        if None in q or min(q) < -.35: continue
                        c = abs(q[0] - q[1])
                        if best is None or c < best[0]: best = (c, k, max(q))
                    if best and best[0] < .25 and best[2] < .5: got = (x, end, best[1], ident); break
            if got:      # square to the kerb, where that runs aslant
                x, _, d, _ = got; q = seat(x, d); w = math.atan2(q[0] - q[1], W) if None not in q else 0
                if .03 < abs(w) < .7:
                    k = d * math.cos(w) + np.array([-d[1], d[0]]) * math.sin(w); t = seat(x, k)
                    if None not in t and abs(t[0] - t[1]) < abs(q[0] - q[1]): got = (x, end, k, ident)
            out.append(got or (None, end, d, ident))
    return out

def build(G, F):
    walk, curb, road = Sheet(G["sidewalk"]), Sheet(G["curb"]), Sheet(G["road"]); K = unary_union(shapely.buffer(curb.P, .002)); L = [p for p in polys(unary_union(shapely.buffer(walk.P, .003)))]; big = STRtree(L)
    R = []; no = []
    for x, at, d, ident in places(K):
        if x is None: no.append((*at, "no straight edge")); continue
        q = Point(*(x + d * 1.2)); k = [i for i in big.query(q) if L[i].contains(q) and L[i].area > 260]
        if not k: no.append((*at, "no pavement behind (a median?)")); continue
        inside = LineString([x + d * .3, x + d * (DEEP + .5)])
        if L[k[0]].buffer(.05).intersection(inside).length < inside.length - .25: no.append((*at, "pavement too narrow")); continue
        if any(np.hypot(*(x - r[0])) < W + .5 for r in R): no.append((*at, "beside another ramp")); continue
        R.append((x, d, ident))
    return walk, curb, road, R, no

def lay(G, F, walk, curb, road, R):
    """the ground round every ramp, cut along its lines and laid at its new height"""
    dead = {"sidewalk": np.zeros(len(walk.T), bool), "curb": np.zeros(len(curb.T), bool)}; new = {"sidewalk": [], "curb": []}; done = []
    # places whose surroundings overlap are laid in one go
    P = [Point(*(x + d * .6)).buffer(REACH, 4) for x, d, _ in R]; T = STRtree(P); group = {}; seen = set(); by = {}
    for i in range(len(R)):      # two that share a triangle belong together as well
        for S in (walk, curb):
            for t in S.near(P[i]): by.setdefault((S is walk, int(t)), []).append(i)
    with_ = [set() for _ in R]
    for v in by.values():
        for i in v: with_[i].update(v)
    for i in range(len(R)):
        if i in seen: continue
        st, g = [i], []
        while st:
            k = st.pop()
            if k in seen: continue
            seen.add(k); g.append(k); st += [j for j in with_[k] | {int(j) for j in T.query(P[k], "intersects")} if j not in seen]
        group[i] = g
    def f(p, k):      # 1 where the kerb is flush, 0 on the pavement
        x, d, _ = R[k]; q = np.asarray(p) - x; s, t = q @ d, abs(q @ np.array([-d[1], d[0]])); return min(1, max(0, 1 - (s - .22) / (DEEP - .22))) * min(1, max(0, 1 - (t - W / 2) / FLARE)) if s < DEEP else 0.
    foot = []      # the foot of the kerbs every quarter of a metre: x, y, z of the road, height of the kerb
    for q in F:
        n = max(1, int(np.hypot(*(q[4:6] - q[:2])) / .25)); u = ((np.arange(n) + .5) / n)[:, None]; v = q[:4] + (q[4:] - q[:4]) * u; v[:, 3] -= v[:, 2]; foot.append(v)
    foot = np.concatenate(foot)
    for g in group.values():
        A = unary_union([P[k] for k in g]); cuts = []
        for k in g:
            x, d, _ = R[k]; n = np.array([-d[1], d[0]]); a, b = W / 2, W / 2 + FLARE; Q = lambda s, t: tuple(x + d * s + n * t)
            cuts += [LineString([Q(-1.5, t), Q(DEEP, t)]) for t in (-a, a)] + [LineString([Q(s, -b), Q(s, b)]) for s in (.22, DEEP)] + [LineString([Q(-1.5, t), Q(DEEP, t)]) for t in (-b, b, -(a + b) / 2, (a + b) / 2)] + [LineString([Q((.22 + DEEP) / 2, -b), Q((.22 + DEEP) / 2, b)])]
        cut = unary_union(cuts)
        # the ground without hollows: the pavement well away from the dropped kerbs, and a kerb's height over the foot of the kerb
        near = foot[shapely.dwithin(shapely.points(foot[:, :2]), A, .8)]; low = near[near[:, 3] < .125][:, :2]; pts = [near[:, :3] + (0, 0, UP)]
        B = A.buffer(.8); x0, y0, x1, y1 = B.bounds; X = np.stack(np.meshgrid(np.arange(x0, x1, .4), np.arange(y0, y1, .4)), -1).reshape(-1, 2); X = X[shapely.contains_xy(B, X[:, 0], X[:, 1])]
        X = X[np.min([np.hypot(*(X - R[k][0]).T) for k in g], 0) > 3.0]
        if len(low): X = X[np.hypot(X[:, None, 0] - low[None, :, 0], X[:, None, 1] - low[None, :, 1]).min(1) > 2.7]
        q = [(x, y, walk.z(x, y, .001)) for x, y in X]; q = [v for v in q if v[2] is not None]; pts = np.concatenate(pts + ([np.array(q)] if q else []))
        if len(near) < 6: print("no kerb found at", R[g[0]][0]); continue
        def base(x, y):
            w = np.hypot(pts[:, 0] - x, pts[:, 1] - y); o = np.argpartition(w, min(60, len(w) - 1))[:60]; w = 1 / (w[o] ** 2 + .06); X = np.stack([np.ones(len(o)), pts[o, 0] - x, pts[o, 1] - y], 1); M = X.T @ (X * w[:, None]) + np.diag([0, .3, .3]); return float(np.linalg.solve(M, X.T @ (pts[o, 2] * w))[0])
        O = {n: (S, S.near(A)) for n, S in (("sidewalk", walk), ("curb", curb))}
        B = A.buffer(1.5); E = shapely.union_all(np.concatenate([shapely.buffer(S.P[S.near(B)], .003) for S in (walk, curb, road)])).boundary.intersection(B.buffer(-.1)); shapely.prepare(E)      # house lines, yards and lawns: there the pavement keeps its height
        level = {}      # one height for each place: the largest triangle that reaches there says it
        for name, S, i in sorted(((n, S, i) for n, (S, idx) in O.items() for i in idx), key=lambda q: -q[1].P[q[2]].area):
            t = S.P[i]; inside = polys(shapely.intersection(t, A, grid_size=.0005)); outside = polys(shapely.difference(t, A, grid_size=.0005)); dead[name][i] = True; a, b, c = S.T[i]; D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            def z(x, y, inn):
                k = (round(x / .001), round(y / .001))
                for i in (0, 1, -1):
                    for j in (0, 1, -1):
                        if (k[0] + i, k[1] + j) in level: return level[k[0] + i, k[1] + j]
                u, v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / D, ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / D; o = min(max(a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]), min(a[2], b[2], c[2])), max(a[2], b[2], c[2]))
                if inn: p = Point(x, y); w = min(1., A.boundary.distance(p) / .5, max(0., E.distance(p) - .02) / .8 if not E.is_empty else 1.); h = base(x, y) - (UP - LIP) * max(f((x, y), q) for q in g); o += (h - o) * w
                level[k] = o; return o
            pcs = []
            for q in inside: pcs += [p for p in polys(shapely.GeometryCollection(list(polygonize(unary_union([q.exterior, *q.interiors, cut.intersection(q.buffer(.05))]))))) if q.contains(p.representative_point())]
            for q, inn in [(q, True) for q in pcs] + [(q, False) for q in outside]:
                for tri in cutup(q): new[name].append([[x, y, z(x, y, inn)] for x, y in tri])
        done.append((A, base, g, unary_union([cut, A.boundary, A.buffer(-.5).boundary])))
    out = {n: np.concatenate([S.T[~dead[n]], np.array(new[n]).reshape(-1, 3, 3)]) for n, S in (("sidewalk", walk), ("curb", curb))}
    # the faces of the kerbs follow
    A = [q[0] for q in done]; T = STRtree(A); FF = []; ch = 0
    for q in F:
        l = LineString([q[:2], q[4:6]]); k = [i for i in T.query(l, "intersects")] if l.length > 1e-6 else []
        if not k: FF.append(q); continue
        ab, base, g, cut = done[k[0]]; c = l.intersection(cut); U = [0., 1.] + [l.project(Point(v)) / l.length for e in getattr(c, "geoms", [c]) for v in e.coords]; U = sorted({round(u, 5) for u in U}); U = [u for i, u in enumerate(U) if u in (0., 1.) or (u - max(v for v in U if v < u)) * l.length > .02 and (1 - u) * l.length > .02]; n = len(U) - 1; p = [q[:2] + (q[4:6] - q[:2]) * u for u in U]; zs = []; ch += 1
        for i, v in enumerate(p):
            u = U[i]; lo = q[2] + (q[6] - q[2]) * u; o = q[3] + (q[7] - q[3]) * u - lo; pt = Point(*v); w = min(1., ab.boundary.distance(pt) / .5) if ab.contains(pt) else 0.; h = UP - (UP - LIP) * max(f(v, k) for k in g); zs.append((lo, lo + o + (h - o) * w))
        for i in range(n): FF.append(np.array([*p[i], *zs[i], *p[i + 1], *zs[i + 1]]))
    return out, np.array(FF), ch
def cutup(q):
    v, t = earcut.triangulate(q); return [[tuple(v[j]) for j in k] for k in t]

FILES = ("ground", "north_ground", "south_ground")
def surface(D, name):
    """one surface of all three files"""
    return np.concatenate([G[name] for G in (load("%s/%s.bin" % (D, f))[0] for f in FILES) if name in G])

def drive(D):
    """the houses' side of Riverside Drive north of 640: it came with the park, src/area_riverside.cpp lays it as pavement too"""
    d = open(D + "/riverpark.bin", "rb").read(); n, = struct.unpack_from("<i", d); q = 4; o = []
    for _ in range(n):
        l = d[q]; s = d[q + 1:q + 1 + l].decode(); v, = struct.unpack_from("<i", d, q + 1 + l); q += 5 + l; V = np.frombuffer(d, "<f4", v * 3, q).reshape(-1, 3); q += v * 12; m, = struct.unpack_from("<i", d, q); T = V[np.frombuffer(d, "<u4", m, q + 4).reshape(-1, 3)]; q += 4 + m * 4; c = T.mean(1)
        if s in ("rp_path", "rp_edge", "rp_grass"): o.append(T[(c[:, 0] > -311) & (c[:, 1] > 639.9) & (c[:, 1] < 700.1)])
    return np.concatenate(o)

def mend(D, old, R):
    """the patches of tools/street_corners.py (mend.bin) go down with the ground they lie in"""
    d = open(D + "/mend.bin", "rb").read(); n, = struct.unpack_from("<i", d); q = 4; o = [d[:4]]; P = STRtree([Point(*(x + e * .6)).buffer(REACH + .1) for x, e, _ in R]); names = ("curb", "sidewalk"); A = [Sheet(old[k]) for k in names]; B = [Sheet(surface(D, k)) for k in names]; m = 0
    for _ in range(n):
        l = d[q]; s = d[q + 1:q + 1 + l].decode(); t, = struct.unpack_from("<i", d, q + 1 + l); o.append(d[q:q + 5 + l]); q += 5 + l; T = np.frombuffer(d, "<f4", t * 9, q).reshape(-1, 3).copy(); q += t * 36
        if s in names:
            for i in np.unique(P.query(shapely.points(T[:, :2]), "intersects")[0]):
                x, y, z = map(float, T[i]); a = [v.z(x, y, .06) for v in A]; b = [v.z(x, y, .06) for v in B]; k = [b[j] - a[j] for j in (0, 1) if a[j] is not None and b[j] is not None and abs(a[j] - z) < .8]      # the engine lifts some of this ground when it loads it, the patches were made after that
                if k: T[i, 2] += k[0]; m += abs(k[0]) > .002
        o.append(T.astype("<f4").tobytes())
    with open(D + "/mend.bin.n", "wb") as f: f.write(b"".join(o))
    os.rename(D + "/mend.bin.n", D + "/mend.bin"); print(m, "corners of patches moved with the ground")

if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if not q.startswith("--")]; D = a[0] if a else os.path.join(HERE, "..", "assets", "world"); all_ = []; miss = None; old = {k: surface(D, k) for k in ("sidewalk", "curb")}
    if "--write" in sys.argv and os.path.exists(D + "/ramps.bin") and "--again" not in sys.argv: sys.exit("ramps.bin is there: these files have their ramps already (--again only with files from before)")
    for f in FILES:
        G, F, tail = load("%s/%s.bin" % (D, f)); n0 = {k: len(G[k]) for k in ("sidewalk", "curb")}; walk, curb, road, R, no = build(G, F); all_ += R; at = {q[:2]: q[2] for q in no}; miss = at if miss is None else {k: v if at.get(k) == "no straight edge" else at[k] for k, v in miss.items() if k in at}
        print("%s: %d ramps" % (f, len(R)))
        if "--write" in sys.argv: o, F, ch = lay(G, F, walk, curb, road, R); G.update(o); save("%s/%s.bin" % (D, f), G, F, tail); print("  triangles", n0, "->", {k: len(G[k]) for k in n0}, "; faces of kerbs", len(F))
    why = {}
    for v in miss.values(): why[v] = why.get(v, 0) + 1
    print(len(all_), "ramps; ends of crossings without one:", why)
    if "--list" in sys.argv:
        for x, d, i in all_: print("%9.2f %9.2f  %5.0f" % (*x, math.degrees(math.atan2(d[1], d[0]))))
        for (x, y), v in miss.items(): print("%9.2f %9.2f  %s" % (x, y, v))
    if "--write" in sys.argv:
        with open(D + "/ramps.bin.n", "wb") as f: f.write(struct.pack("<i", len(all_)) + b"".join(struct.pack("<4f", *x, *d) for x, d, _ in all_))
        os.rename(D + "/ramps.bin.n", D + "/ramps.bin")
        mend(D, old, all_)
