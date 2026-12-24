"""Lays the poured slabs of every walk, terrace and sidewalk the way masons do, and checks the result.

    python3 tools/paving.py [assets/world] [--plan OUT.png x0 y0 x1 y1 ppm]

Reads ground.bin (tools/cook_world.py), writes paving.bin, which src/paving.cpp turns into the map the ground shader reads.
One owner for each piece of ground: a region (surface of one material, all in one piece) is first cut where masons put a joint in any case, across the mouth of
every arm at its re-entrant corners; what is left are plain strips and fields, and these are divided into equal panels. In a bend the joints point at the centre of
the bend, so the panels are wedges. Sidewalks take one grid of five foot flags for a whole block, stretched by a percent or less so that it starts at the kerb on all sides.
PLAN holds what the drone films and the aerial show for single places; everything else follows the rules.
"""
import math, struct, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, linemerge
from shapely import STRtree
from shapely.prepared import prep

CAMPUS = (-205, -275, 235, 215)
SLABS = ["concrete", "panel", "aggregate", "greywalk", "courtslab", "chapelwalk", "bluestone"]
FLAG = 1.524
# x0, y0, x1, y1 of the region's middle, surface; L panel length, W widest panel, ring (centre, joint angles), own: laid elsewhere
PLAN = []
def plan(x, y, surf=None, **k): PLAN.append((x, y, surf, k))

# Low Plaza: the squares between the fountains, the flags at the head of the steps and the rings of the fountains are measured stone by stone (shaders/plaza.glsl, src/area_fountain.cpp)
plan(-31.6, -70, "aggregate", L=1.55, pre=[LineString([(s * x0 - .5, y0), (s * x1 - .5, y1)]) for s in (-1, 1) for x0, y0, x1, y1 in ((37.35, -60, 37.35, -62), (42, -64.58, 40.0, -64.58), (41.25, -60.8, 41.25 - 4.5 * math.sin(math.radians(30)), -60.8 - 4.5 * math.cos(math.radians(30))), (41.25, -60.8, 41.25 - 4.5 * math.sin(math.radians(60)), -60.8 - 4.5 * math.cos(math.radians(60))))], less=unary_union([box(-22.7, -80.7, 21.7, -61.7), box(-60, -90, 60, -80.7), Point(-23.55, -71).buffer(3.735, 48), Point(22.55, -71).buffer(3.735, 48)]))
for _x in (-18.82, -9.66, -.5, 8.66, 17.82):
    for _y in (-66.25, -76.35): plan(_x, _y, "aggregate", own=True); plan(_x + 2.3, _y + 2.9, "aggregate", own=True); plan(_x - 2.3, _y - 2.9, "aggregate", own=True); plan(_x + .5, _y + 1.1, "aggregate", own=True); plan(_x - .5, _y - 1.1, "aggregate", own=True)

def load(path):
    d = open(path, "rb").read(); n, = struct.unpack_from("<i", d, 0); q = 4; G = {}
    for _ in range(n):
        l = d[q]; s = d[q + 1:q + 1 + l].decode(); q += 1 + l; t, = struct.unpack_from("<i", d, q); q += 4
        G[s] = np.frombuffer(d, "<f4", t * 9, q).reshape(-1, 3, 3).astype(float); q += t * 36
    return G
def regions(T, lim=None):
    """outlines of a triangle soup: pieces that touch are one"""
    c = T.mean(1)
    if lim: T = T[(c[:, 0] > lim[0]) & (c[:, 0] < lim[2]) & (c[:, 1] > lim[1]) & (c[:, 1] < lim[3])]
    P = []
    for t in T:
        p = Polygon(np.round(t[:, :2], 3))
        if p.area > 1e-6: P.append(p.buffer(.006, join_style=2))
    u = unary_union(P).buffer(-.006, join_style=2); u = list(u.geoms) if u.geom_type == "MultiPolygon" else [u] if u.area else []
    return [r for r in (q.buffer(0) for g in u for q in clean(g)) if r.area > .05]
def clean(g):
    g = g.simplify(.006).buffer(-.02, join_style=2).buffer(.02, join_style=2)      # no hairs left between two sheets
    return list(g.geoms) if g.geom_type == "MultiPolygon" else [g] if not g.is_empty else []

# ---- one region ---------------------------------------------------------------------------------------------------------------
def rings(P): return [np.array(P.exterior.coords[:-1] if P.exterior.is_ccw else P.exterior.coords[:-1][::-1])] + [np.array(r.coords[:-1] if not r.is_ccw else r.coords[:-1][::-1]) for r in P.interiors]
def corners(P):
    """re-entrant corners: point, directions of its two edges continued into the paving; the short links of a drawn curve are no corners"""
    out = []
    for r in rings(P):
        n = len(r); e = np.roll(r, -1, 0) - r; L = np.hypot(*e.T); a = np.arctan2(e[:, 1], e[:, 0])
        for i in range(n):
            t = math.remainder(a[i] - a[i - 1], 2 * math.pi)
            if t > -.55: continue                                                 # interior lies to the left: a right turn is re-entrant
            out.append((r[i], e[i - 1] / L[i - 1], -e[i] / L[i], -t))
    return out
def ray(P, B, p, d, far=60):
    """from a corner across the paving to the first edge or joint"""
    s = LineString([p + d * .004, p + d * far]); h = s.intersection(B); best = far
    for g in getattr(h, "geoms", [h]):
        if g.is_empty: continue
        for q in g.coords: best = min(best, float(np.hypot(*(np.array(q) - p))))
    if best >= far or best < .03 or not P.contains(Point(p + d * min(.02, best / 2))): return None
    return p + d * best, best
def cutup(P, mouth, both):
    """joints at the re-entrant corners"""
    C = corners(P); cuts = []; pts = np.array([c[0] for c in C]) if C else np.zeros((0, 2)); cand = []
    for p, u, v, t in C:
        for d in (u, v): cand.append((p, d))
    def snap(p, q):
        if len(pts):
            k = np.hypot(*(pts - q).T); i = int(k.argmin())
            if k[i] < .22 and np.hypot(*(pts[i] - p)) > .1: return pts[i]
        return q
    order = []
    for p, d in cand:
        h = ray(P, P.boundary, p, d)
        if h: order.append((h[1], tuple(p), tuple(d)))
    order.sort(); done = {}
    for L, p, d in order:
        have = done.get(p, 0); p, d = np.array(p), np.array(d)
        if have and (L > both or not both): continue
        if L > mouth and have: continue
        B = unary_union([P.boundary] + cuts) if cuts else P.boundary; h = ray(P, B, p, d)
        if not h: done[tuple(p)] = have + 1; continue
        q = snap(p, h[0]); s = LineString([p, q])
        if any(s.buffer(.30).intersection(c).length > .55 * min(s.length, c.length) and parallel(s, c) for c in cuts): done[tuple(p)] = have + 1; continue      # there is a joint a hand away
        if s.length > .05: cuts.append(s); done[tuple(p)] = have + 1
    return cuts
def parallel(a, b):
    a, b = (np.subtract(q.coords[-1], q.coords[0]) for q in (a, b)); return abs(a[0] * b[1] - a[1] * b[0]) < .2 * np.hypot(*a) * np.hypot(*b)
def arc(Q):
    """centre of the bend a piece lies in, or None"""
    best = None
    for r in rings(Q):
        n = len(r); e = np.roll(r, -1, 0) - r; a = np.arctan2(e[:, 1], e[:, 0]); L = np.hypot(*e.T); t = np.array([math.remainder(a[i] - a[i - 1], 2 * math.pi) for i in range(n)]); on = (np.abs(t) > .015) & (np.abs(t) < .5)
        run = []; i0 = next((i for i in range(n) if not on[i]), 0)
        for k in range(1, n + 1):
            i = (i0 + k) % n
            if on[i]: run.append(i)
            if (not on[i] or k == n) and run:
                if len(run) >= 3 and abs(sum(t[j] for j in run)) > .3 and len({np.sign(t[j]) for j in run}) == 1:
                    q = np.array([r[(run[0] - 1) % n]] + [r[j] for j in run] + [r[(run[-1] + 1) % n]]) if False else np.array([r[j] for j in run]); A = np.c_[2 * q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; c = s[:2]; R = np.hypot(*(q - c).T); w = abs(sum(L[j] for j in run))
                    if R.std() < .04 * R.mean() + .01 and (best is None or w > best[1]): best = (c, w, R.mean())
                run = []
    return best
def frame(Q):
    """main direction of a piece: that of its longest straight sides"""
    H = {}
    for r in rings(Q):
        e = np.roll(r, -1, 0) - r
        for d in e:
            l = np.hypot(*d); a = math.atan2(d[1], d[0]) % (math.pi / 2); k = next((h for h in H if abs(math.remainder(h - a, math.pi / 2)) < .03), a); H[k] = H.get(k, 0) + l
    a = max(H, key=H.get); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); p = np.array(Q.exterior.coords); s, t = p @ u, p @ v
    if t.max() - t.min() > s.max() - s.min(): u, v = v, -u; s, t = p @ u, p @ v
    return u, v, s.min(), s.max(), t.min(), t.max()
def lines(Q, u, v, S, t0, t1): return [g for s in S for g in segs(LineString([u * s + v * (t0 - 1), u * s + v * (t1 + 1)]).intersection(Q))]
def segs(g): return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and q.length > .02]
def panels(Q, L, W, tries=(0, -1, 1)):
    """equal panels along a strip, or a field of them; fewer where that leaves scraps"""
    if Q.area < .55 * L * min(L, W): return []
    a = arc(Q)
    if a and a[1] > .2 * Q.length:
        c, w, R = a; p = np.array(Q.exterior.coords) - c; th = np.unwrap(np.arctan2(p[:, 1], p[:, 0])); r = np.hypot(*p.T); th -= 2 * math.pi * round(th.mean() / 2 / math.pi)
        if th.max() - th.min() < 5.5 and r.min() > .4:
            rm = Q.area / max(1e-6, (r.max() - r.min())) / (th.max() - th.min()) if r.max() - r.min() > .2 else r.mean(); rm = min(max(rm, r.min()), r.max()); n = max(1, round((th.max() - th.min()) * rm / L)); D = r.max() + 1
            return [g for i in range(1, n) for g in segs(LineString([c, c + D * np.array([math.cos(b), math.sin(b)])]).intersection(Q)) for b in [0]] if False else [g for i in range(1, n) for b in [th.min() + (th.max() - th.min()) * i / n] for g in segs(LineString([tuple(c), (c[0] + D * math.cos(b), c[1] + D * math.sin(b))]).intersection(Q))]
    u, v, s0, s1, t0, t1 = frame(Q); best = None
    for dn in tries:
        for dm in (0, -1):
            n = max(1, round((s1 - s0) / L) + dn); m = max(1, math.ceil((t1 - t0) / W - .25) + dm)
            if (t1 - t0) / m > W * 1.7 or (s1 - s0) / n > L * 1.9 or (s1 - s0) / n < L * .55: continue
            J = lines(Q, u, v, [s0 + (s1 - s0) * i / n for i in range(1, n)], t0, t1) + lines(Q, -v, u, [-(t0 + (t1 - t0) * i / m) for i in range(1, m)], s0, s1)
            A = [q.area for q in split(Q, J)]; nom = (s1 - s0) * (t1 - t0) / n / m; bad = sum(a < .33 * nom for a in A); key = (bad, abs(dn) + abs(dm))
            if best is None or key < best[0]: best = (key, J)
    if best and best[0][0]: best = (best[0], tidy(Q, best[1]))
    return best[1] if best else []
def split(Q, J):
    if not J: return [Q]
    return [p for p in polygonize(unary_union([Q.boundary] + [stretch(j, .003) for j in J])) if Q.contains(p.representative_point())]
def stretch(j, e): a, b = np.array(j.coords[0]), np.array(j.coords[-1]); d = (b - a) / max(1e-9, np.hypot(*(b - a))) * e; return LineString([a - d, b + d])
def tidy(Q, J, small=.45):
    """a scrap is not laid: the joint between it and its neighbour goes"""
    J = [k for j in J for k in pieces(j, J)]
    for _ in range(60):
        S = split(Q, J); bad = [p for p in S if scrap(p, small)]
        if not bad: break
        p = min(bad, key=lambda q: q.area); e = p.boundary.buffer(.004); on = [(p.boundary.intersection(j.buffer(.004)).length, k) for k, j in enumerate(J)]; on = [q for q in on if q[0] > .03]
        if not on: break
        J.pop(max(on)[1])
    return J
def pieces(j, J):
    x = [0., j.length]
    for k in J:
        if k is j: continue
        g = stretch(k, .01).intersection(j)
        if g.geom_type == "Point": x.append(j.project(g))
    x = sorted(set(round(q, 4) for q in x)); return [LineString([j.interpolate(a), j.interpolate(b)]) for a, b in zip(x, x[1:]) if b - a > .01]
def scrap(p, small=.45): return p.area < .20 or 2 * p.area / max(1e-6, p.length) < small * .5 and p.buffer(-.10).is_empty
def lay(P, L=FLAG, W=2.3, mouth=3.6, both=3.2, ring=None, joints=None, only=False, less=None, pre=()):
    """less: laid elsewhere; pre: seams, each part is then laid by itself"""
    J = []
    if less is not None or pre:
        Q = P.difference(less.buffer(.02)).buffer(.02, join_style=2) if less is not None else P; out = []; Q = [h for g in getattr(Q, "geoms", [Q]) if g.geom_type == "Polygon" for h in clean(g) if h.area > .02]
        for g in Q:
            for h in split(g, [k for c in pre for k in segs(c.intersection(g))]): out += [h] if pre and h.area < 1.3 * L * L else lay(h, L, W, mouth, both, ring, joints, only)
        return out
    if ring:
        (cx, cy), A = ring; J = [g for a in A for g in segs(LineString([(cx, cy), (cx + 60 * math.cos(math.radians(a)), cy + 60 * math.sin(math.radians(a)))]).intersection(P))]; return split(P, J)
    if joints: J += [g for j in joints for g in segs(LineString(j).intersection(P))]
    if only: return split(P, J)
    parts = split(P, J) if J else [P]; out = []
    for Q in parts:
        C = cutup(Q, mouth, both); D = list(C)
        for q in split(Q, C): D += panels(q, L, W)
        out += split(Q, tidy(Q, D))
    return out

# ---- sidewalks ----------------------------------------------------------------------------------------------------------------
def flags(P, holes=None):
    """five foot flags from the kerb inwards; one grid for the whole block"""
    u, v, *_ = frame(P); q = np.array(P.exterior.coords); s, t = q @ u, q @ v
    def sides(a, b, dirn):      # kerb lines: the places along a where long edges lie square to it
        d = np.diff(q, axis=0); L = np.hypot(*d.T); k = np.abs(d @ dirn) < .02 * L + .002; H = {}
        for i in np.nonzero(k & (L > .5))[0]: key = round(float((a[i] + a[i + 1]) / 2) / .05); H[key] = H.get(key, 0) + L[i]
        c = sorted(x * .05 for x, l in H.items() if l > .10 * (b.max() - b.min())); return (min(c), max(c)) if len(c) > 1 else (a.min(), a.max())
    (s0, s1), (t0, t1) = sides(s, t, u), sides(t, s, v); n, m = max(1, round((s1 - s0) / FLAG)), max(1, round((t1 - t0) / FLAG)); a, b = (s1 - s0) / n, (t1 - t0) / m; i0, i1, j0, j1 = math.floor((s.min() - s0) / a), math.ceil((s.max() - s0) / a), math.floor((t.min() - t0) / b), math.ceil((t.max() - t0) / b)
    out = []; pp = prep(P)
    for i in range(i0, i1):
        for j in range(j0, j1):
            c = Polygon([tuple(u * (s0 + a * (i + x)) + v * (t0 + b * (j + y))) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
            if pp.contains(c): out.append(c)
            elif pp.intersects(c): out += [g for g in getattr(c.intersection(P), "geoms", [c.intersection(P)]) if g.geom_type == "Polygon" and g.area > 1e-4]
    return join(out)
def join(S, small=.40):
    """cut flags narrower than a third are poured together with their neighbour"""
    T = STRtree(S); parent = list(range(len(S)))
    def root(i):
        while parent[i] != i: i = parent[i]
        return i
    for i, p in enumerate(S):
        if p.area > .9 or not (p.area < .35 or 2 * p.area / p.length < small * .62): continue
        best = (0, -1)
        for k in T.query(p.buffer(.01)):
            if k == i or root(k) == root(i): continue
            l = p.buffer(.004).intersection(S[k]).area / .004
            if l > best[0]: best = (l, k)
        if best[1] >= 0 and best[0] > .1: parent[root(i)] = root(best[1])
    G = {}
    for i in range(len(S)): G.setdefault(root(i), []).append(S[i])
    out = []
    for g in G.values():
        q = g[0] if len(g) == 1 else unary_union([p.buffer(.003, join_style=2) for p in g]).buffer(-.003, join_style=2); out += list(q.geoms) if q.geom_type == "MultiPolygon" else [q]
    return out

# ---- everything ---------------------------------------------------------------------------------------------------------------
def build(G):
    R = []
    for s in SLABS:
        for P in regions(G.get(s, np.zeros((0, 3, 3))), CAMPUS):
            k = {}
            for x, y, surf, q in PLAN:
                if (surf is None or surf == s) and P.covers(Point(x, y)): k = q; break
            if k.get("own"): continue
            S = lay(P, **k); R.append((s, P.difference(k['less'].buffer(.03)) if 'less' in k else P, S))
    return R
def check(R):
    """slabs that overlap, gaps, scraps, joints that end in the middle of a slab"""
    bad = []
    for s, P, S in R:
        a = sum(p.area for p in S); u = unary_union(S)
        if a - u.area > .002: bad.append(("overlap", s, P.representative_point(), a - u.area))
        if P.area - u.area > .02: bad.append(("gap", s, P.difference(u).representative_point(), P.area - u.area))
        if len(S) > 1:
            for p in S:
                if scrap(p, .40): bad.append(("scrap", s, p.representative_point(), p.area))
    return bad
def write(path, R):
    """slabs as corners in millimetres, with a mark on every side that is a joint"""
    out = [b""]; n = 0
    for s, P, S in R:
        B = P.boundary.buffer(.012)
        for p in S:
            c = np.array(p.simplify(.002).exterior.coords)[:-1]
            if len(c) > 250: continue
            o = np.round(c[0] * 1000).astype(int); f = [0 if B.contains(LineString([c[i], c[(i + 1) % len(c)]])) else 1 for i in range(len(c))]
            if not any(f) and len(S) == 1: pass
            out.append(struct.pack("<ii B", *o, len(c)) + b"".join(struct.pack("<hhB", *np.clip(np.round(q * 1000).astype(int) - o, -32767, 32767), e) for q, e in zip(c, f))); n += 1
    out[0] = struct.pack("<4si", b"SLB1", n); open(path, "wb").write(b"".join(out)); return n
def draw(out, x0, y0, x1, y1, s, R, G):
    import cv2
    H, W = int((y1 - y0) * s), int((x1 - x0) * s); im = np.zeros((H, W, 3), np.uint8); f = lambda c: np.round(np.stack([(np.asarray(c)[:, 0] - x0) * s, (y1 - np.asarray(c)[:, 1]) * s], 1) * 16).astype(int)
    for k, c in (("lawn", (60, 110, 60)), ("brick", (60, 60, 150)), ("plazabrick", (70, 70, 200)), ("hex", (110, 90, 90)), ("deckbrick", (50, 80, 120)), ("bandx", (50, 80, 140)), ("bandy", (50, 80, 140)), ("limestone", (170, 200, 215)), ("road", (50, 50, 50)), ("plaza", (80, 90, 80)), ("mulch", (40, 60, 80)), ("ivy", (40, 90, 40)), ("curb", (230, 230, 230))):
        for t in G.get(k, []): 
            if t[:, 0].max() > x0 and t[:, 0].min() < x1 and t[:, 1].max() > y0 and t[:, 1].min() < y1: cv2.fillConvexPoly(im, f(t[:, :2]), c, 4, 4)
    g = np.random.default_rng(3)
    for m, P, S in R:
        if P.intersects(box(x0, y0, x1, y1)):
            for p in S: v = g.integers(150, 235); cv2.fillPoly(im, [f(p.exterior.coords)], (int(v), int(v), int(v)), 4, 4); cv2.polylines(im, [f(p.exterior.coords)], True, (0, 0, 0), 1, 16, 4)
    cv2.imwrite(out, im)

if __name__ == "__main__":
    a = sys.argv[1:]; d = a.pop(0) if a and not a[0].startswith("--") else "assets/world"; G = load(d + "/ground.bin"); R = build(G); bad = check(R)
    for k, s, p, q in bad: print(f"{k:8s} {s:10s} at {p.x:8.2f} {p.y:8.2f}  {q:.3f} m2")
    print(f"{len(R)} regions, {sum(len(r[2]) for r in R)} slabs, {len(bad)} faults")
    if a and a[0] == "--plan": draw(a[1], *map(float, a[2:7]), R, G)
    else: print(write(d + "/paving.bin", R), "slabs written")
