"""Lays the poured slabs of every walk, terrace and sidewalk the way masons do, and checks the result.

    python3 tools/paving.py [assets/world] [--plan OUT.png x0 y0 x1 y1 ppm]

Reads ground.bin (tools/cook_world.py), writes paving.bin, which src/paving.cpp turns into the map the ground shader reads.
One owner for each piece of ground: a region (surface of one material, all in one piece) is first cut where masons put a joint in any case, across the mouth of
every arm at its re-entrant corners; what is left are plain strips and fields, and these are divided into equal panels. In a bend the joints point at the centre of
the bend, so the panels are wedges. Sidewalks take one grid of five foot flags for a whole block, stretched by a percent or less so that it starts at the kerb on all sides.
PLAN holds what the drone films and the aerial show for single places; everything else follows the rules.
"""
import math, os, re, struct, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, linemerge
from shapely import STRtree, union_all
from shapely.prepared import prep
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city_walks

KERB = None      # the kerbs, as a tree of triangles: only what lies against one is a pavement beside a street
RAMPS = ""      # ramps.bin of tools/city_walks.py, beside ground.bin
polys = city_walks.polys
CAMPUS = (-205, -275, 235, 215)
SLABS = ["concrete", "panel", "aggregate", "greywalk", "courtslab", "chapelwalk"]
FLAG = 1.524; MISS = .13      # joints of two pours that miss each other by less than this look like a mistake
# x0, y0, x1, y1 of the region's middle, surface; L panel length, W widest panel, ring (centre, joint angles), own: laid elsewhere
PLAN = []
# joints given by hand where several walks meet, and the places (x, y, radius) where the rule for corners is left out
SEAM = [LineString(q) for q in (
    ((58.5, 14.9), (58.5, 11.9)), ((61.4, 14.9), (61.72, 12.0)), ((58.4, 12.62), (59.9, 12.62)), ((58.4, 11.4), (59.95, 11.4)),      # the chapel's north walk past the beds
    ((58.9, -10.2), (62.1, -10.2)), ((61.2, -8.6), (61.2, -10.3)), ((59.0, -10.8), (59.0, -10.1)),                                    # and its south one
    ((93.9, -18.57), (94.18, -18.57)), ((93.15, -17.35), (94.18, -16.95)), ((94.18, -16.6), (94.18, -18.6)))]
BARE = [(-71.7, 12.2, 1.2), (-4.5, 152.4, 1.6), (3.6, 152.4, 1.6), (59.5, 12.4, 2.6), (59.2, -10.2, 2.2), (94.8, -18.2, 2.6)]
def plan(x, y, surf=None, **k): PLAN.append((x, y, surf, k))

# Low Plaza: the squares between the fountains, the flags at the head of the steps and the rings of the fountains are measured stone by stone (shaders/plaza.glsl, src/area_fountain.cpp)
plan(-31.6, -70, "aggregate", L=1.55, pre=[LineString([(s * x0 - .5, y0), (s * x1 - .5, y1)]) for s in (-1, 1) for x0, y0, x1, y1 in ((37.35, -60, 37.35, -62), (37.3, -61.72, 39.2, -61.72), (42, -64.58, 40.0, -64.58), (41.25, -60.8, 41.25 - 4.5 * math.sin(math.radians(30)), -60.8 - 4.5 * math.cos(math.radians(30))), (41.25, -60.8, 41.25 - 4.5 * math.sin(math.radians(60)), -60.8 - 4.5 * math.cos(math.radians(60))))], less=unary_union([box(-22.7, -80.7, 21.7, -61.7), box(-60, -90, 60, -80.7), Point(-23.55, -71).buffer(3.735, 48), Point(22.55, -71).buffer(3.735, 48)]))
for _x in (-18.82, -9.66, -.5, 8.66, 17.82):
    for _y in (-66.25, -76.35): plan(_x, _y, "aggregate", own=True); plan(_x + 2.3, _y + 2.9, "aggregate", own=True); plan(_x - 2.3, _y - 2.9, "aggregate", own=True); plan(_x + .5, _y + 1.1, "aggregate", own=True); plan(_x - .5, _y - 1.1, "aggregate", own=True)

plan(-56.3, 3, "greywalk", L=4.6)      # the walk along the steps of Earl Hall: long slabs of pebbled concrete, one across the whole width (autumn film 1492 to 1500)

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
    """re-entrant corners: point and the directions in which a joint may leave it. A sharp one continues its two edges; at a rounded one the joints run square to the sides, from where the round begins"""
    out = []
    for r in rings(P):
        n = len(r); e = np.roll(r, -1, 0) - r; L = np.hypot(*e.T); a = np.arctan2(e[:, 1], e[:, 0]); t = [math.remainder(a[i] - a[i - 1], 2 * math.pi) for i in range(n)]; soft = [-.55 < x < -.02 for x in t]; i0 = next((i for i in range(n) if not soft[i]), 0); run = []
        for i in range(n):
            if t[i] <= -.55 and t[i] > -1.2:                                      # a slanting one: square to its longer side
                f, g = e[i - 1] / L[i - 1], e[i] / L[i]; out.append((r[i], np.array([-f[1], f[0]]) if L[i - 1] > .45 else None, np.array([-g[1], g[0]]) if L[i] > .45 else None, 0.))
            elif t[i] <= -.55: out.append((r[i], e[i - 1] / L[i - 1] if L[i - 1] > .45 else None, -e[i] / L[i] if L[i] > .45 else None, -t[i]))                                                 # interior lies to the left: a right turn is re-entrant
        for k in range(1, n + 1):
            i = (i0 + k) % n
            if soft[i] and (not run or L[i - 1] < 1.3): run.append(i); continue
            if run and -sum(t[q] for q in run) > .75 and sum(L[q] for q in run[:-1]) < 4.2:
                for q, f in ((run[0], e[run[0] - 1] / L[run[0] - 1]), (run[-1], e[run[-1]] / L[run[-1]])): d = np.array([-f[1], f[0]]); out.append((r[q], d, None, 0.))
            run = [i] if soft[i] else []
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
    C = [c for c in corners(P) if all(math.hypot(c[0][0] - x, c[0][1] - y) > r for x, y, r in BARE)]; cuts = []; pts = np.array([c[0] for c in C]) if C else np.zeros((0, 2)); cand = []
    for p, u, v, t in C:
        for d in (u, v):
            if d is not None: cand.append((p, d, t))
    def snap(p, q):
        if len(pts):
            k = np.hypot(*(pts - q).T); i = int(k.argmin())
            if k[i] < .22 and np.hypot(*(pts[i] - p)) > .1: return pts[i]
        return q
    order = []; soft = {tuple(c[0]) for c in C if c[3] == 0.}
    for p, d, t in cand:
        h = ray(P, P.boundary, p, d)
        if h and (t > 0 or h[1] < mouth): order.append((h[1], tuple(p), tuple(d)))
    order.sort(); done = {}
    for L, p, d in order:
        have = done.get(p, 0); p, d = np.array(p), np.array(d)
        if have and (L > both or not both or tuple(p) in soft): continue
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
        if th.max() - th.min() < 5.5 and r.min() > .4 and r.max() - r.min() < 3.4:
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
YARDS = Polygon()
WALKS = (-752, -1312, 792, 1192)      # as far as the table of src/paving_slabs.cpp reaches
def askew(P, deg=1.6):
    """how much of the outline does not follow the two directions of the piece"""
    u, v, *_ = frame(P); a = b = 0.
    for r in rings(P):
        e = np.roll(r, -1, 0) - r; l = np.hypot(*e.T); m = np.minimum(np.abs(e @ u), np.abs(e @ v)) > math.sin(math.radians(deg)) * l; a += l[(l > .8) & m].sum() + l[(l <= .8)].sum() * .3; b += l.sum()
    return a / b
def blocks(P):
    """a walk that runs round several blocks, or turns: cut across at the corners of the blocks"""
    if askew(P) < .16 and max(P.bounds[2] - P.bounds[0], P.bounds[3] - P.bounds[1]) < 340: return [P]
    Q = P.simplify(.7); J = []
    if Q.geom_type != "Polygon": return [P]
    K = [(c[i], (c[(i + 1) % len(c)] - c[i])) for c in rings(P.simplify(.12)) for i in range(len(c))]; K = [(a, e / np.hypot(*e), np.hypot(*e)) for a, e in K if np.hypot(*e) > 14 and (KERB is None or len(KERB.query(Point(a + e / 2), 'dwithin', .5)))]
    def along(p, d):      # does a joint this way follow a kerb? A long edge 1.5 to 10 m to the side, beside the first metres of it
        for a, e, l in K:
            q = p + d * 2 - a; s = q @ e; o = abs(q[0] * e[1] - q[1] * e[0])
            if abs(d @ e) > .985 and 1.5 < o < 10 and 0 < s < l: return True
        return False
    # at the mouth of a path the pavement runs on straight along its kerb: the line of the wall goes on over the opening to where the wall begins again, and no joint crosses the pavement there
    def kerbward(p, f):      # from the wall to the kerb it follows
        n = np.array([-f[1], f[0]])
        return n if any(abs(f @ e) > .985 and 1.5 < (a - p) @ n < 10 for a, e, l in K) else -n
    V = []
    for c in rings(P.simplify(.25)):
        e = np.roll(c, -1, 0) - c; l = np.hypot(*e.T); n = len(c)
        for i in range(n):
            if l[i - 1] < .05 or l[i] < .05: continue
            f, g = e[i - 1] / l[i - 1], e[i] / l[i]
            if f[0] * g[1] - f[1] * g[0] < -.12: V += [(c[i], d) for d, m in ((f, l[i - 1]), (-g, l[i])) if m > 3 and along(c[i], d)]
    shut = []
    for p, d in V:
        far = [(float((q - p) @ d), q) for q, _ in V if .3 < (q - p) @ d < 25 and abs((q - p) @ np.array([-d[1], d[0]])) < .6]
        if far: h = min(far, key=lambda x: x[0])[1]; l = LineString([p, h])
        else:
            h = ray(P, P.boundary, p, d) or ray(P, P.boundary, p + d * .5, d); l = LineString([p - d * .8, h[0] + d * .05]) if h and h[1] < 25 else None
        if l is not None and P.buffer(.7).covers(l): J.append(l); shut.append((l, d))
    wall = unary_union([P.boundary] + [l for l, _ in shut])
    for p, u, v, t in corners(Q):
        if t < .9: continue
        for d in (u, v):
            if d is None or any(l.distance(Point(p)) < 2 and (abs(d @ f) > .9 or along(p + d * .5, f) and any(d @ x > .1 for x in (kerbward(p, f),))) for l, f in shut): continue
            h = ray(P, wall, p, d) or ray(P, wall, p + d * .5, d)
            if h and h[1] < 11: J.append(LineString([p - d * .8, h[0] + d * .05]))
    out = []
    for q in split(P, [g for j in J for g in segs(j.intersection(P))]) if J else [P]: out += clean(q)
    return out
def flags(P, E=None):
    """five foot flags from the kerb inwards; one grid for the whole block, fitted to P and laid over E. Whole flags as (i, j, count), the grid, cut ones as polygons"""
    u, v, *_ = frame(P); q = [np.array(r.coords) for r in [P.exterior, *P.interiors]]; al = np.concatenate(q)
    def sides(dirn):      # the places along it where long edges lie square to it: kerbs and walls
        H = {}
        for c in q:
            d = np.diff(c, axis=0); L = np.hypot(*d.T); a = c @ dirn; k = (np.abs(d @ dirn) < .03 * L + .002) & (L > .5)
            for i in np.nonzero(k)[0]: key = round(float((a[i] + a[i + 1]) / 2) / .05); H[key] = H.get(key, 0) + L[i]
        o = al @ np.array([-dirn[1], dirn[0]]); c = sorted(x * .05 for x, l in H.items() if l > .10 * (o.max() - o.min())); return (min(c), max(c)) if len(c) > 1 and max(c) - min(c) > 1 else ((al @ dirn).min(), (al @ dirn).max())
    s, t = al @ u, al @ v; (s0, s1), (t0, t1) = sides(u), sides(v); n, m = max(1, round((s1 - s0) / FLAG)), max(1, round((t1 - t0) / FLAG)); a, b = (s1 - s0) / n, (t1 - t0) / m
    if min(a, b) < 1.1 or max(a, b) > 2.1: a, b = min(max(a, 1.3), 1.9), min(max(b, 1.3), 1.9)
    if E is not None: P = E; al = np.concatenate([np.array(r.coords) for g in polys(P) for r in [g.exterior, *g.interiors]]); s, t = al @ u, al @ v
    out = []; pp = prep(P.buffer(.045)); full = {}      # a kerb that wavers by a thumb's breadth does not cut the flag
    for j in range(math.floor((t.min() - t0) / b), math.ceil((t.max() - t0) / b)):
        for i in range(math.floor((s.min() - s0) / a), math.ceil((s.max() - s0) / a)):
            c = Polygon([tuple(u * (s0 + a * (i + x)) + v * (t0 + b * (j + y))) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
            if pp.contains(c): full[(i, j)] = c
            elif pp.intersects(c): out += [g for g in getattr(c.intersection(P), "geoms", [c.intersection(P)]) if g.geom_type == "Polygon" and g.area > 1e-4]
    return full, (u * s0 + v * t0, math.atan2(u[1], u[0]), a, b), out
def bent(P):
    """flags along a kerb that curves: the joints stand square to it, the rows follow it"""
    c = rings(P.simplify(.05))[0]; e = np.roll(c, -1, 0) - c; l = np.hypot(*e.T); a = np.arctan2(e[:, 1], e[:, 0]); n = len(c); t = np.array([math.remainder(a[i] - a[i - 1], 2 * math.pi) for i in range(n)]); hard = [i for i in range(n) if abs(t[i]) > .40] or [0]; best = (0, None)
    for k, i in enumerate(hard):
        j = hard[(k + 1) % len(hard)]; idx = [(i + q) % n for q in range((j - i) % n or n)]; L = l[idx].sum()
        if L > best[0]: best = (L, [c[q] for q in idx] + [c[j]])
    line = LineString(best[1]).simplify(.12); m = max(1, round(line.length / FLAG)); st = np.linspace(0, line.length, m + 1); p = np.array([line.interpolate(x).coords[0] for x in st]); f = lambda x: np.array(line.interpolate(min(max(x, 0), line.length)).coords[0])
    d = np.array([f(x + 4) - f(x - 4) for x in st]); d /= np.hypot(*d.T)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); w = min(16, 2 * P.area / line.length + 4); out = []
    for i in range(m):
        for r in range(-1, int(w / FLAG) + 1):
            q = Polygon([p[i] + nn[i] * r * FLAG, p[i + 1] + nn[i + 1] * r * FLAG, p[i + 1] + nn[i + 1] * (r + 1) * FLAG, p[i] + nn[i] * (r + 1) * FLAG])
            if not q.is_valid or q.area < .2 or not q.intersects(P): continue
            for h in out:      # on the inside of a tight bend the rows run into each other
                if h.intersects(q) and h.intersection(q).area > 1e-5: q = q.difference(h.buffer(.0005, join_style=2))
            q = q.intersection(P); out += [g for g in getattr(q, "geoms", [q]) if g.geom_type == "Polygon" and g.area > 1e-3]
    u = unary_union([o.buffer(.001, join_style=2) for o in out]); rest = P.difference(u)
    rest = rest.buffer(-.004, join_style=2).buffer(.004, join_style=2); return out, [g for g in getattr(rest, "geoms", [rest]) if g.geom_type == "Polygon" and g.area > .01]
def courts(src="src/area_p3ground.cpp"):
    """yards that the program lays with flags to the back (p3Ground() turns them into pavement when it starts): there the grid of the street goes on through the passages. Read from the source, so that there is one list only"""
    try: t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", src)).read()
    except OSError: return Polygon()
    m = re.search(r"const vec4 R\[\] = \{(.*?)\};", t, re.S)
    return unary_union([box(*(float(v.strip().rstrip("f")) for v in q.split(","))) for q in re.findall(r"\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", m[1]))]) if m else Polygon()
def fronts(G, A, deep=9.0, thin=1.6):
    """the ground between the pavement and the houses. The survey keeps it as another surface; on the street it is one with the pavement. Strips narrower than `thin` that lie along it say where the house line is"""
    T = G.get("yard")
    if T is None or not len(T): return [], []
    tri = shapely.polygons(T[..., :2]); Y = regions(T[np.union1d(STRtree(A).query(tri, "dwithin", deep)[0], np.nonzero(shapely.intersects(tri, YARDS))[0])], WALKS); t = STRtree(A); slim = []; wide = []
    for p in Y:
        k = t.query(p, "dwithin", .05)
        if not len(k): wide += polys(p.intersection(YARDS)); continue
        near = unary_union([A[i].intersection(p.buffer(deep + 1)) for i in k]); q = p.intersection(near.buffer(deep, join_style=2).union(YARDS)); core = q.buffer(-thin / 2, join_style=2).buffer(thin / 2 + .01, join_style=2)
        for g in polys(q.difference(core)):
            (slim if g.area > .05 and g.buffer(.05).intersection(near).area / .05 > max(.5, .25 * g.length) else wide).append(g)
        wide += polys(q.intersection(core))
    return slim, [g for g in wide if g.area > .05]
def walks(G):
    """[(outline, whole flags, grid, cut flags)]"""
    R = []; W0 = regions(G["sidewalk"], WALKS); slim, wide = fronts(G, W0); A = []
    for g in polys(unary_union([p.buffer(.03, join_style=2) for p in W0 + slim]).buffer(-.03, join_style=2)): A += clean(g)
    J = [B for P in A for B in blocks(P) if B.area >= .3]
    # the deeper yards go to the block that shares the longest side with them and to its grid
    S = STRtree(J); todo = [(-g.buffer(.05).intersection(J[k]).area, int(k), i) for i, g in enumerate(wide) for k in S.query(g, "dwithin", .05)]; left = dict(enumerate(wide)); add = {}
    for _, k, i in sorted(todo):
        if i not in left: continue
        q = left[i].intersection(J[k].buffer(9.0, join_style=2).union(YARDS)); left[i] = left[i].difference(q.buffer(.001)); add.setdefault(k, []).append(q)
    for k, B in enumerate(J):
        E = unary_union([g.buffer(.02, join_style=2) for g in [B] + [p for q in add.get(k, ()) for p in polys(q) if p.area > .02]]).buffer(-.02, join_style=2) if k in add else None
        if askew(B) < .17: full, g, cut = flags(B, E); R.append((B if E is None else E, full, g, cut)); continue
        for B in clean(E or B):
            cut, rest = bent(B)
            for q in rest:
                if q.area > 6: R.append((q, *flags(q)))
                else: cut.append(q)
            if any(q.area > 6 for q in rest): B = B.difference(unary_union([q for q in rest if q.area > 6]).buffer(.002))
            R.append((B, {}, None, cut))
    for g in left.values():      # round a corner: on with the grid of the nearest block
        for q in polys(g):
            if q.area < .1: continue
            k = int(S.nearest(q)); full, w, cut = flags(J[k], q); R.append((q, full, w, cut))
    out = []; T = STRtree(A); own = []      # a ramp at a crossing is a pour of its own with a joint to either flare, whatever block it lies in; the grid ends at it
    for q in city_walks.read(RAMPS):
        for p in city_walks.slabs(*q):
            for k in T.query(p, "intersects"): own += polys(p.intersection(A[k]))
    O = STRtree(own) if own else None
    for i, q in enumerate(own):      # two ramps that meet at a tight corner share the ground between them
        for k in O.query(q, "intersects"):
            if k < i: q = q.difference(own[k])
        own[i] = max(polys(q), key=lambda p: p.area, default=Polygon())
    own = [q for q in own if q.area > .02]; O = STRtree(own) if own else None
    for B, full, g, cut in R:      # a scrap at the wall is poured in one with the whole flag before it
        k = O.query(B, "intersects") if own else []
        if len(k):
            U = unary_union([own[i] for i in k]).buffer(.001); B = B.difference(U); full = dict(full); cut = list(cut)
            for i in [i for i, f in full.items() if f.intersects(U) and f.intersection(U).area > .004]: cut.append(full.pop(i))
            cut = [p for c in cut for p in (polys(c.difference(U)) if c.intersects(U) else [c]) if p.area > .003]
        keys = list(full); n = len(cut); J = []; keep = {}
        for g_, q in join(cut + [full[k] for k in keys]):
            if len(g_) == 1 and g_[0] >= n: keep[keys[g_[0] - n]] = q
            else: J.append(q)
        out.append((B, keep, g, J))
    return out + [(q, {}, None, [q]) for q in own]
def join(S, small=.60):
    """cut flags narrower than a third are poured together with their neighbour: [(members, polygon)]"""
    if not S: return []
    T = STRtree(S); parent = list(range(len(S)))
    def root(i):
        while parent[i] != i: i = parent[i]
        return i
    for i, p in enumerate(S):
        if p.area > 1. or not (p.area < .35 or 2 * p.area / p.length < small * .62): continue
        best = (0, -1)
        for k in T.query(p.buffer(.01)):
            if k == i or root(k) == root(i): continue
            l = p.buffer(.004).intersection(S[k]).area / .004
            if l > best[0]: best = (l, k)
        if best[1] >= 0 and best[0] > .1: parent[root(i)] = root(best[1])
    G = {}; out = []
    for i in range(len(S)): G.setdefault(root(i), []).append(i)
    for g in G.values():
        q = S[g[0]] if len(g) == 1 else unary_union([S[i].buffer(.003, join_style=2) for i in g]).buffer(-.003, join_style=2)
        for h in getattr(q, "geoms", [q]): out.append((g, h))
    return out

# ---- everything ---------------------------------------------------------------------------------------------------------------
def build(G):
    R = []
    for s in SLABS:
        for P in regions(G.get(s, np.zeros((0, 3, 3))), CAMPUS):
            k = dict(L=2.9, W=2.9) if s == "panel" else {}                    # one slab to a square between the brick bands (drone2:346)
            for x, y, surf, q in PLAN:
                if (surf is None or surf == s) and P.covers(Point(x, y)): k = q; break
            if k.get("own"): continue
            q = [l for l in SEAM if l.intersection(P).length > .05]
            if q: k = dict(k, pre=list(k.get("pre", [])) + q)
            S = lay(P, **k); R.append((s, P.difference(k['less'].buffer(.03)) if 'less' in k else P, S))
    return R
def check(R, W=()):
    """slabs that overlap, gaps, scraps, joints that end in the middle of a slab"""
    bad = []
    for s, P, S in R + [("sidewalk", B.buffer(.05, join_style=2), list(f.values()) + c) for B, f, g, c in W]:
        a = sum(p.area for p in S); u = union_all([q.buffer(0) for q in S], grid_size=1e-4) if s == "sidewalk" else unary_union(S)
        if a - u.area > .005: bad.append(("overlap", s, P.representative_point(), a - u.area))
        if (P.area if s != "sidewalk" else P.buffer(-.10, join_style=2).area) - u.area > .02: bad.append(("gap", s, P.difference(u).representative_point(), P.area - u.area))
        if len(S) > 1:
            out = [q for g in getattr(P, 'geoms', [P]) for q in rings(g)]
            for p in S:
                if s == "sidewalk": continue
                if scrap(p, .40): bad.append(("scrap", s, p.representative_point(), p.area))
                c = rings(p)[0]; e = np.roll(c, -1, 0) - c; l = np.hypot(*e.T); b = np.roll(e, 1, 0)      # a point that would break off
                for i in range(len(c)):
                    if min(l[i], l[i - 1]) > .35 and -(e[i] @ b[i]) > .94 * l[i] * l[i - 1] and P.boundary.distance(Point(c[i])) > -1 and not any(np.hypot(*(q - c[i]).T).min() < .03 for q in out): bad.append(("point", s, Point(c[i]), math.degrees(math.acos(min(1, -(e[i] @ b[i]) / l[i] / l[i - 1])))))
    # joints on either side of a line that just miss each other (the coping of the round bench before Uris Hall is cut to its own curve)
    A = [p for s, P, S in R for p in S]; T = STRtree(A); seen = set()
    for k, p in enumerate(A):
        for c in rings(p)[0]:
            for h in T.query(Point(c).buffer(.01)):
                if h == k or A[h].distance(Point(c)) > .01: continue
                r = rings(A[h])[0]; e = np.roll(r, -1, 0) - r; l = np.maximum(np.hypot(*e.T), 1e-9); t = ((c - r) * e).sum(1) / l; o = np.abs((c - r)[:, 0] * e[:, 1] - (c - r)[:, 1] * e[:, 0]) / l
                for i in np.nonzero((o < .01) & (t > .03) & (t < l - .03))[0]:
                    d = min(t[i], l[i] - t[i]); q = r[i] if t[i] < l[i] / 2 else r[(i + 1) % len(r)]
                    if d < MISS and not (abs(c[0] + .5) < 33.5 and 120 < c[1] < 154) and np.hypot(*(rings(p)[0] - q).T).min() > .03 and (key := (round(c[0], 1), round(c[1], 1))) not in seen: seen.add(key); bad.append(("miss", "", Point(c), d))
    return bad
def write(path, R, W=()):
    """slabs as corners in millimetres, with a mark on every side that is a joint"""
    out = []; n = 0; g_ = []; m = 0; F_ = None
    own = [p for _, _, S in R for p in S] + [q[0] for q in W]; T = STRtree(own)
    def beyond(a, b):      # is there another slab on the far side? Against a lawn, a stair or bricks the line is theirs to draw
        d = (b - a) / max(1e-9, np.hypot(*(b - a))); return any(any(own[k].covers(Point(a + (b - a) * t + np.array([d[1], -d[0]]) * .03)) for k in T.query(Point(a + (b - a) * t + np.array([d[1], -d[0]]) * .03))) for t in (.2, .5, .8))
    def put(P, S):
        nonlocal n
        B = prep(P.boundary.buffer(.012))
        for p in S:
            c = np.array(p.simplify(.002).exterior.coords)[:-1]
            if len(c) > 250 or len(c) < 3: continue
            c = c if Polygon(c).exterior.is_ccw else c[::-1]; o = np.round(c[0] * 1000).astype(int); f = [int(beyond(c[i], c[(i + 1) % len(c)])) if S is not F_ or B.contains(LineString([c[i], c[(i + 1) % len(c)]])) else 1 for i in range(len(c))]      # where two blocks of a pavement meet, or a ramp and the flags, there is a joint
            out.append(struct.pack("<iiB", *o, len(c)) + b"".join(struct.pack("<hhB", *np.clip(np.round(q * 1000).astype(int) - o, -32767, 32767), e) for q, e in zip(c, f))); n += 1
    for s, P, S in R: put(P, S)
    for P, F, g, S in W:
        F_ = S; put(P, S)
        if not F: continue
        k = sorted(F, key=lambda q: (q[1], q[0])); runs = []
        for i, j in k:
            if runs and runs[-1][1] == j and runs[-1][0] + runs[-1][2] == i: runs[-1][2] += 1
            else: runs.append([i, j, 1])
        g_.append(struct.pack("<fffffi", g[0][0], g[0][1], *g[1:], len(runs)) + b"".join(struct.pack("<hhH", *q) for q in runs)); m += len(F)
    open(path, "wb").write(struct.pack("<4sii", b"SLB2", n, len(g_)) + b"".join(out) + b"".join(g_)); n += m
    return n
def draw(out, x0, y0, x1, y1, s, R, G, walk=()):
    import cv2
    H, W = int((y1 - y0) * s), int((x1 - x0) * s); im = np.zeros((H, W, 3), np.uint8); f = lambda c: np.round(np.stack([(np.asarray(c)[:, 0] - x0) * s, (y1 - np.asarray(c)[:, 1]) * s], 1) * 16).astype(int)
    for k, c in (("lawn", (60, 110, 60)), ("brick", (60, 60, 150)), ("plazabrick", (70, 70, 200)), ("hex", (110, 90, 90)), ("deckbrick", (50, 80, 120)), ("bandx", (50, 80, 140)), ("bandy", (50, 80, 140)), ("limestone", (170, 200, 215)), ("road", (50, 50, 50)), ("plaza", (80, 90, 80)), ("mulch", (40, 60, 80)), ("ivy", (40, 90, 40)), ("curb", (230, 230, 230))):
        for t in G.get(k, []): 
            if t[:, 0].max() > x0 and t[:, 0].min() < x1 and t[:, 1].max() > y0 and t[:, 1].min() < y1: cv2.fillConvexPoly(im, f(t[:, :2]), c, 4, 4)
    g = np.random.default_rng(3)
    for m, P, S in R + [(0, B, list(f_.values()) + c) for B, f_, g_, c in walk]:
        if P.intersects(box(x0, y0, x1, y1)):
            for p in S: v = g.integers(150, 235); cv2.fillPoly(im, [f(p.exterior.coords)], (int(v), int(v), int(v)), 4, 4); cv2.polylines(im, [f(p.exterior.coords)], True, (0, 0, 0), 1, 16, 4)
    cv2.imwrite(out, im)

if __name__ == "__main__":
    a = sys.argv[1:]; d = a.pop(0) if a and not a[0].startswith("--") else "assets/world"; G = load(d + "/ground.bin"); G.update({k: city_walks.surface(d, k) for k in ("sidewalk", "yard")}); G["sidewalk"] = np.concatenate([G["sidewalk"], city_walks.drive(d)]); G["curb"] = city_walks.surface(d, "curb"); KERB = STRtree(shapely.polygons(G["curb"][..., :2])); RAMPS = d + "/ramps.bin"; YARDS = courts(); R = build(G); W = walks(G); bad = check(R, W)
    for k, s, p, q in bad: print(f"{k:8s} {s:10s} at {p.x:8.2f} {p.y:8.2f}  {q:.3f} m2")
    print(f"{len(R)} regions, {sum(len(r[2]) for r in R)} slabs, {sum(len(w[1]) + len(w[3]) for w in W)} flags, {len(bad)} faults")
    if a and a[0] == "--plan": draw(a[1], *map(float, a[2:7]), R, G, W)
    else: print(write(d + "/paving.bin", R, W), "slabs written")
