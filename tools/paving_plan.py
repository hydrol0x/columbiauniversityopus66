"""Plans the ground of the campus: lines first, corners computed from lines, surfaces from one arrangement.

    python3 tools/paving_plan.py [--area x0 y0 x1 y1] [--plan OUT.png [ppm]] [--worst OUT.png]

campus_layout.py says what lies where, measured piece by piece: edges that are one line in life differ there by a hand's breadth. Here
 1. all edges, of surfaces, kerbs, strips, steps and walls, are grouped into LINES: same direction, less than REACH apart, side by side or end to end. Steps and walls stay, the rest
    moves to them, or else to the middle of its group, weighted by length;
 2. every CORNER is the meeting of two lines (or a round between them), so a jog shorter than REACH cannot be left over. Jogs that are there in life stand in REAL;
 3. the surfaces are painted again in their order, kerbs and strips over them as strokes of one width by RANK: each spot belongs to one cell, neighbours share their edge. What is thinner
    than THIN or smaller than SMALL goes to the neighbour it has most edge with;
 4. count() checks the result; every count must be 0 or stand in REAL with its reason.
"""
import math, re, sys, os, json, collections
import numpy as np
import shapely, shapely.prepared
from shapely import STRtree
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

REACH, JOIN, GAP, THIN, SMALL, EVEN = .36, .70, .62, .15, .10, .051      # EVEN: widths that differ by less are one width; more was measured (films: the band at 44.8, -230 is .36 to .40 wide, the kerb it goes on from .30)
PATTERN = {"plazabrick"}      # laid by coordinates in shaders/plaza.glsl
STONE = {"palestone", "limestone", "granite", "pinkgranite", "bandx", "bandy", "bandr", "platex", "platey", "deckew", "courtbrick"}      # narrow pieces of these are meant
SOFT = {"lawn", "ivy", "mulch", "bedsoil", "leafbed", "litter", "gravel"}
REAL = []      # x, y, why: a short jog that is there in life

def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
def grow(g, d):
    """buffer with square corners that is checked: with small distances the library now and then drops whole pieces"""
    out = []
    for p in polys(g):
        for f in (1, 1.013, .987, 1.031, .969, 1.1):
            q = p.buffer(d * f, join_style=2); a = p.length * abs(d) * f * 1.15 + 6 * d * d + 1e-6
            if d > 0 and p.area < q.area < p.area + a + .01 or d < 0 and p.area - a < q.area < p.area: break
        else: q = p.buffer(d, join_style=1)
        out.append(q)
    return shapely.union_all(out, grid_size=.0005) if out else Polygon()
def turn(a, b): return (math.degrees(math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])) + 180) % 360 - 180

class Edge:
    __slots__ = "side vis a b d L item fixed line o s t axis".split()
    def __init__(e, a, b, item, fixed=False):
        e.a, e.b, e.item, e.fixed = np.array(a, float), np.array(b, float), item, fixed; v = e.b - e.a; e.L = float(np.hypot(*v)); e.d = v / max(e.L, 1e-9); e.line = None; e.vis = e.L; e.side = 0
        k = 0 if abs(e.d[1]) * e.L < .05 + .017 * e.L and abs(e.d[1]) < .06 else 1 if abs(e.d[0]) * e.L < .05 + .017 * e.L and abs(e.d[0]) < .06 else -1; e.axis = k      # 0 along x, 1 along y, -1 neither
        if k >= 0: e.o = float((e.a[1 - k] + e.b[1 - k]) / 2); e.s, e.t = sorted((float(e.a[k]), float(e.b[k])))
class Line:      # through p along d
    __slots__ = "p d set".split()
    def __init__(l, p, d): l.set = False; l.p, l.d = np.array(p, float), np.array(d, float)
    def off(l, q): v = np.asarray(q) - l.p; return float(l.d[0] * v[1] - l.d[1] * v[0])
    def on(l, q): return l.p + l.d * float(np.dot(np.asarray(q) - l.p, l.d))
    def meet(l, m):
        c = l.d[0] * m.d[1] - l.d[1] * m.d[0]
        if abs(c) < .05: return None
        v = m.p - l.p; return l.p + l.d * ((v[0] * m.d[1] - v[1] * m.d[0]) / c)

# ---- a ring or an open course of points as straight edges and rounds --------------------------------------------------------
class Path:
    """parts: ("e", Edge) or ("c", points): a round, whose ends are the ends of its neighbours"""
    def __init__(p, pts, closed, item, fixed=False):
        q = [np.array(c[:2], float) for c in pts]
        if closed and np.hypot(*(q[0] - q[-1])) < 1e-6: q = q[:-1]
        if len(q) > 2: g = LineString(q + q[:1] if closed else q).simplify(.004); q = [np.array(c) for c in g.coords]; q = q[:-1] if closed else q
        n = len(q); m = n if closed else n - 1; p.closed, p.parts = closed, []; seg = [(q[i], q[(i + 1) % n]) for i in range(m)]; seg = [s for s in seg if np.hypot(*(s[1] - s[0])) > 1e-4]; m = len(seg)
        if closed and m > 2:      # begin at a proper corner or a long edge, never inside a round
            k = max(range(m), key=lambda i: np.hypot(*(seg[i][1] - seg[i][0]))); seg = seg[k:] + seg[:k]
        T = [turn(seg[i - 1][1] - seg[i - 1][0], seg[i][1] - seg[i][0]) if i or closed else 0 for i in range(m)] + [0]; ln = [float(np.hypot(*(s[1] - s[0]))) for s in seg]
        if closed: T[m] = T[0]
        rnd = [ln[i] < 4.5 and .9 < abs(T[i]) < 32 and .9 < abs(T[i + 1]) < 32 and T[i] * T[i + 1] > 0 for i in range(m)]      # turns a little at both ends, the same way
        i = 0
        while i < m:
            if rnd[i]:
                j = i
                while j < m and rnd[j] and T[j] * T[i] > 0: j += 1
                if j - i >= 2: p.parts.append(("c", [seg[k][0] for k in range(i, j)] + [seg[j - 1][1]])); i = j; continue
            e = Edge(*seg[i], item, fixed)
            if e.axis >= 0 and min(abs(e.d[0]), abs(e.d[1])) > .01 and any(.9 < abs(T[q]) < 32 for q in (i, i + 1)): e.axis = -1      # a chord of a curve that happens to lie nearly level
            p.parts.append(("e", e)); i += 1
        out = []
        for k, c in p.parts:
            pts = c if k == "c" else [c.a, c.b]; short = k == "c" or c.L < .45
            if out and short and out[-1][2] and np.hypot(*(out[-1][1][-1] - pts[0])) < 1e-6 and sum(np.hypot(*(b - a)) for a, b in zip(out[-1][1], out[-1][1][1:])) + np.hypot(*(pts[-1] - pts[0])) < 3:
                a = turn(out[-1][1][-1] - out[-1][1][-2], pts[1] - pts[0]); q = out[-1][1]; t = [turn(q[i + 1] - q[i], q[i + 2] - q[i + 1]) for i in range(len(q) - 2)] + [turn(pts[i + 1] - pts[i], pts[i + 2] - pts[i + 1]) for i in range(len(pts) - 2)]
                if .9 < abs(a) < 62 and all(v * a > 0 for v in t): out[-1] = ["c", q + list(pts[1:]), True, None]; continue
            out.append([k, list(pts), short, c])
        p.parts = [(k, c if c is not None and k == "e" else q) for k, q, _, c in out]
    def edges(p): return [e for k, e in p.parts if k == "e"]
    def rebuilt(p):
        """the same course on its lines"""
        P = [q for q in p.parts]; out = []; cut = {}
        # what stands between two edges of one line, and is short, was a notch or a hook
        def same(a, b): return a[0] == "e" and b[0] == "e" and a[1].line is b[1].line
        def length(q): return q[1].L if q[0] == "e" else sum(np.hypot(*(b - a)) for a, b in zip(q[1], q[1][1:]))
        again = True
        while again and len(P) > 2:
            again = False; n = len(P)
            for i in range(n if p.closed else n - 1):
                for r in range(1, 5):
                    j = i + r
                    if (j >= n and not p.closed) or r >= n - 1: break
                    if same(P[i], P[j % n]) and float(np.dot(P[i][1].d, P[j % n][1].d)) > 0 and sum(length(P[k % n]) for k in range(i + 1, j)) < (2.4 * REACH if r > 1 else 9):
                        a, b = P[i][1], P[j % n][1]; e = Edge(a.a, b.b, a.item, a.fixed or b.fixed); e.line = a.line; drop = {k % n for k in range(i + 1, j + 1)}; P = [("e", e) if k == i else q for k, q in enumerate(P) if k not in drop]; again = True; break
                if again: break
        i = 0
        while i < len(P) and len(P) > 3:      # a corner cut or rounded by less than REACH is a corner
            n = len(P); a, q, b = P[i - 1], P[i], P[(i + 1) % n]
            if (p.closed or 0 < i < n - 1) and a[0] == b[0] == "e" and length(q) < REACH and a[1].line is not b[1].line:
                x = a[1].line.meet(b[1].line)
                if x is not None and abs(turn(a[1].d, b[1].d)) > 25 and np.dot(x - a[1].a, a[1].d) > .02 and np.dot(b[1].b - x, b[1].d) > .02 and max(np.hypot(*(x - a[1].b)), np.hypot(*(x - b[1].a))) < 1.5 * REACH:
                    o = Line(a[1].a, a[1].d).meet(Line(b[1].a, b[1].d)); back = float(min(np.hypot(*(o - a[1].b)), np.hypot(*(o - b[1].a)))) if o is not None else 0      # how far before the corner it was cut or rounded
                    if back > .04: cut[id(a[1]), id(b[1])] = (back, q[0])
                    P.pop(i); continue
            i += 1
        if not p.closed:
            for k in (0, -1):      # a hook at an open end
                while len(P) > 1 and length(P[k]) < 1.3 * REACH and (P[k][0] == "c" or length(P[k]) < REACH) and length(P[1 if k == 0 else -2]) > 2 * REACH: P.pop(k)
        n = len(P)
        if p.closed and n < 2: return None if n and P[0][0] == "e" else [tuple(c) for c in P[0][1]] if n else None
        def corner(a, b):      # the point or points where a ends and b begins
            if a[0] == "e" and b[0] == "e":
                x = a[1].line.meet(b[1].line)
                if x is not None and np.hypot(*(x - a[1].b)) < 3 * REACH + .4 * min(a[1].L, b[1].L):
                    if (id(a[1]), id(b[1])) not in cut: return [x]
                    back, kind = cut[id(a[1]), id(b[1])]; u, v = x - a[1].d * back, x + b[1].d * back; w = turn(a[1].d, b[1].d)      # cut again, or rounded by the circle that touches both lines
                    if kind == "e": return [u, v]
                    R = back / math.tan(math.radians(abs(w) / 2)); c = u + np.array([-a[1].d[1], a[1].d[0]]) * R * np.sign(w); n = max(2, int(abs(w) / 20 + .5)); g = u - c; t = [math.radians(w * i / n) for i in range(n + 1)]; return [c + np.array([g[0] * math.cos(q) - g[1] * math.sin(q), g[0] * math.sin(q) + g[1] * math.cos(q)]) for q in t]
                if x is None and a[1].line is not b[1].line and np.dot(a[1].d, b[1].d) > 0: return [a[1].line.on(a[1].b), b[1].line.on(a[1].b)]
                return [a[1].line.on(a[1].b)] if x is None else [x] if np.hypot(*(x - a[1].b)) < 2 else [a[1].line.on(a[1].b), b[1].line.on(b[1].a)]
            return []
        for i, q in enumerate(P):
            nx = P[(i + 1) % n] if p.closed or i + 1 < n else None; pv = P[i - 1] if p.closed or i else None
            if q[0] == "e":
                if pv is None: out.append(q[1].line.on(q[1].a))
                if nx is None: out.append(q[1].line.on(q[1].b))
                elif nx[0] == "e": out += corner(q, nx)
            else:
                C = [np.array(c) for c in q[1]]; A = pv[1].line if pv and pv[0] == "e" else None; B = nx[1].line if nx and nx[0] == "e" else None; da = A.on(C[0]) - C[0] if A else None; db = B.on(C[-1]) - C[-1] if B else None; tot = abs(sum(turn(C[k] - C[k - 1], C[k + 1] - C[k]) for k in range(1, len(C) - 1)))
                x = A.meet(B) if A and B else None
                if (da is None or np.hypot(*da) < .003) and (db is None or np.hypot(*db) < .003): out += C      # nothing moved
                elif x is not None and tot > 25 and abs(turn(pv[1].d, C[1] - C[0])) < 40 and abs(turn(C[-1] - C[-2], nx[1].d)) < 40 and np.hypot(*(C[0] - C[-1])) < 3.2:      # a round corner between two lines: shift it whole, then make both ends lie on their lines
                    r = min(np.hypot(*(pv[1].line.on(C[0]) - x)), np.hypot(*(nx[1].line.on(C[-1]) - x))); a, b = -A.d * np.sign(np.dot(A.d, pv[1].d)), B.d * np.sign(np.dot(B.d, nx[1].d)); r = max(.02, float(r)); k = len(C); half = math.acos(max(-1, min(1, float(np.dot(a, b))))) / 2; R = r * math.tan(half)
                    m = a + b; m = m / max(1e-9, np.hypot(*m)); c = x + m * (r / math.cos(half)); u, v = x + a * r - c, x + b * r - c; w = turn(u, v); g = math.atan2(u[1], u[0]); out += [c + R * np.array([math.cos(g + math.radians(w * t / (k - 1))), math.sin(g + math.radians(w * t / (k - 1)))]) for t in range(k)]
                else:
                    L = [0]
                    for a, b in zip(C, C[1:]): L.append(L[-1] + float(np.hypot(*(b - a))))
                    zero = np.zeros(2); da = zero if da is None else da; db = zero if db is None else db; out += [c + da * (1 - l / L[-1]) + db * (l / L[-1]) for c, l in zip(C, L)]
        r = []
        for c in out:
            if not r or np.hypot(*(c - r[-1])) > 2e-3: r.append(c)
        return [tuple(c) for c in r]

# ---- lines --------------------------------------------------------------------------------------------------------------------
def bands(cells):
    """narrow pieces that are meant: (axis, lower side, upper side, from, to)"""
    out = []
    for mat, g in cells:
        if mat not in STONE: continue
        for P in polys(g):
            E = [e for r in [P.exterior, *P.interiors] for e in Path(r.coords, True, None).edges() if e.axis >= 0 and e.L > .25]
            for k in (0, 1):
                F = sorted((e for e in E if e.axis == k), key=lambda e: e.o)
                for i, e in enumerate(F):
                    for f in F[i + 1:]:
                        if f.o - e.o > REACH + .02: break
                        if f.o - e.o < .10 or np.dot(e.d, f.d) > 0: continue
                        s, t = max(e.s, f.s), min(e.t, f.t)
                        if t - s > max(.5, 1.6 * (f.o - e.o)): out.append((k, e.o, f.o, s, t))
    return out
def group(E, keep):
    """gives every edge its line"""
    idx = collections.defaultdict(list)
    for b in keep: idx[b[0]].append(b)
    for k in (0, 1):
        A = [e for e in E if e.axis == k]; hid = [e for e in A if e.vis < .05 and not e.fixed and not e.side]; F = sorted((e for e in A if e.vis >= .05 or e.fixed or e.side), key=lambda e: e.o); par = list(range(len(F))); lo = [e.o for e in F]; hi = [e.o for e in F]; fx = [e.o if e.fixed else None for e in F]; hard = [bool(e.fixed) and e.fixed != "step" for e in F]; mem = [[i] for i in range(len(F))]; K = idx[k]
        def root(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        def apart(e, f):      # do the two sides of a narrow piece that is meant lie between them?
            a, b = sorted((e.o, f.o)); s, t = max(e.s, f.s), min(e.t, f.t); s, t = min(s, t), max(s, t)
            return any(q[1] >= a - .03 and q[2] <= b + .03 and q[3] < t + .1 and q[4] > s - .1 for q in K)
        Q = []
        for i, e in enumerate(F):
            for j in range(i + 1, len(F)):
                f = F[j]
                if f.o - e.o > REACH: break
                gap = max(e.s, f.s) - min(e.t, f.t)
                if gap < JOIN and max(e.L, f.L) > .5: Q.append((round(f.o - e.o, 3), max(gap, 0), i, j, .25 * (e.side != f.side and e.item[1] == f.item[1] == "stroke" and gap > -.1)))
        Q.sort(key=lambda q: (not (F[q[2]].side and F[q[3]].side and q[4] == 0), q[0] + q[4], q[1]))      # first strokes among themselves: one goes on from the next with the same side
        for d, _, i, j, _ in Q:
            a, b = root(i), root(j)
            if a == b: continue
            if max(hi[a], hi[b]) - min(lo[a], lo[b]) > REACH or (fx[a] is not None and fx[b] is not None and abs(fx[a] - fx[b]) > (.02 if hard[a] and hard[b] else .06)): continue
            if (fx[a] is None) != (fx[b] is None):      # steps and walls hold what lies along them; they don't pull a long line over that only passes by. A low kerb of stone that ends where the line begins is one line with it (tour 402, sept 662)
                h, m = (fx[a], b) if fx[a] is not None else (fx[b], a); f = F[i] if F[i].fixed else F[j]
                if any(abs(F[x].o - h) > (.12 if f.fixed != "low" else .31) and max(0, min(F[x].t, f.t) - max(F[x].s, f.s)) < .5 * F[x].vis for x in mem[m]): continue
            if d > .004:
                n = [(x, y) for x in mem[a] for y in mem[b] if max(F[x].s, F[y].s) - min(F[x].t, F[y].t) < JOIN]
                if any(apart(F[x], F[y]) for x, y in n[:4000] if not (F[x].side and F[x].side == F[y].side and max(F[x].s, F[y].s) - min(F[x].t, F[y].t) > -.1)): continue
            par[b] = a; lo[a], hi[a] = min(lo[a], lo[b]), max(hi[a], hi[b]); fx[a] = fx[b] if fx[a] is None or fx[b] is not None and (hard[b], sum(F[x].L for x in mem[b])) > (hard[a], sum(F[x].L for x in mem[a])) else fx[a]; hard[a] = hard[a] or hard[b]; mem[a] += mem[b]
        for a in range(len(F)):
            if root(a) != a: continue
            M = [F[i] for i in mem[a]]; o = fx[a]
            if o is None:
                w = sorted((e.o, e.vis ** 1.5 * (8 if e.item and e.item[1] == "stroke" else 1)) for e in M); w = [(v, x + 1e-6) for v, x in w]; tot = sum(x[1] for x in w); c = 0
                for v, x in w:
                    c += x
                    if c >= tot / 2: o = v; break
            l = Line((o if k else 0, 0 if k else o), (0, 1) if k else (1, 0))
            for e in M: e.line = l
        for e in hid:      # an edge that lies under something else has no say; it goes with what is seen beside it
            n = [(abs(f.o - e.o) + .3 * max(0, max(e.s, f.s) - min(e.t, f.t)), f) for f in F if abs(f.o - e.o) < REACH and max(e.s, f.s) - min(e.t, f.t) < JOIN]; e.line = min(n, key=lambda q: q[0])[1].line if n else Line((e.o if k else 0, 0 if k else e.o), (0, 1) if k else (1, 0))
    F = sorted((e for e in E if e.axis < 0), key=lambda e: -e.L); reps = []
    for e in F:
        for r in reps:
            if abs(r.d[0] * e.d[1] - r.d[1] * e.d[0]) < .027 and max(abs(r.line.off(e.a)), abs(r.line.off(e.b))) < REACH / 2 and min(np.hypot(*(p - q)) for p in (e.a, e.b) for q in (r.a, r.b, (r.a + r.b) / 2)) < max(JOIN, r.L / 2): e.line = r.line; break
        else: e.line = Line(e.a, e.d); reps.append(e)

# ---- what there is ------------------------------------------------------------------------------------------------------------
PATCH = []      # floors the plan leaves out or lays at the wrong level, found with `--holes`: material, x0, y0, x1, y1, height(x, y, ground)
def clamp(v, a, b): return max(a, min(b, v))
def _patches():
    P = lambda m, x0, y0, x1, y1, z: PATCH.append((m, x0, y0, x1, y1, z)); north = lambda v: lambda x, y, g: g(clamp(x, -50.9, 49.9), v); flat = lambda v: lambda x, y, g: v
    # behind the walls of Low Plaza the brick stopped a metre short of the parapet
    P("brick", -51, -49.6, -22.4, -48.5, north(-48.45)); P("brick", 21.7, -49.6, 50, -48.5, north(-48.45)); P("brick", -51, -68.6, -50.55, -49.6, lambda x, y, g: g(x - .55, y))
    # Kent's terrace meets the walk past Buell without a step, a band of pale stone across it (sept 664 to 672)
    def kent(x, y, g): a = g(x, -65.6); b = min(a, g(x, -61.1)); return a + (b - a) * clamp((59 - x) / 2, 0, 1) * clamp((y + 65.5) / 4.3, 0, 1)
    P("brick", 50.8, -65.5, 59, -61.2, kent); P("palestone", 50.8, -61.75, 56, -61.2, kent)
    # earth, not grass, under the hedges by the walk before Earl Hall (sept 1488)
    P("mulch", -82.2, 15.72, -44.05, 17.25, lambda x, y, g: g(x, 17.3)); P("mulch", -55.23, 9, -53.98, 13.98, lambda x, y, g: g(-53.9, min(y, 13.9))); P("mulch", -53.98, 13.02, -44, 13.98, lambda x, y, g: g(x, 12.95))
    P("brick", 74.05, -173.25, 75.45, -171.45, lambda x, y, g: g(75.7, y))
    # Uris: between the landings of the two ramps and the terrace, and the slit along their parapets
    ramp = lambda x, y, g: 47.76 - 1.46 * clamp((abs(x) - 25) / 15.4, 0, 1)
    for a, b in ((-26.6, -24.3), (24.7, 26.8)): P("concrete", a, 69.6, b, 69.9, ramp)
    for a, b in ((-40.2, -24.3), (24.7, 40.5)): P("concrete", a, 67.7, b, 67.8, ramp)
    # the head of the steps before Butler's west side and the pockets beside the lights at both ends of its long flight
    P("brick", -48, -120.65, -42.3, -120, north(-119.95)); P("brick", -23.6, -120.8, -23.2, -120, north(-119.95)); P("brick", 21.4, -120.8, 22.6, -120, north(-119.95))
    P("brick", 35, 76.4, 35.1, 123.5, flat(47.785)); P("bandx", 47.9, 126.4, 48.115, 146.9, flat(46.28))      # joints between Uris's coping and its east terrace, and along the paving east of Fairchild
    # the walk below the overhang of Fairchild, a hole in the city's plan: the slabs and bands of the plaza go on to a band of brick along the wall (tour 688, 704, kid 1176)
    P("panel", 49.15, 127.41, 51.15, 161.2, flat(46.28)); P("bandx", 51.15, 127.41, 52.4, 161.2, flat(46.28))
    for a, b in ((127.41, 128.45), (131.13, 132.16), (134.64, 135.67), (138.15, 139.18), (141.66, 142.69), (145.38, 146.41), (148.88, 149.92), (156.12, 157.15), (159.42, 160.45)): P("bandy", 48, a, 52.4, b, flat(46.28))
    # the walk along the Northwest Corner Building goes on level into the passage under it, one concrete (54)
    def nwc(x, y, g): a = 47.05 - .09 * clamp((x + 97.6) / 2.4, 0, 1); return a + (47.02 - a) * clamp((y - 184) / 1.36, 0, 1)
    P("concrete", -98.4, 184, -90.6, 185.36, nwc); P("brick", -52.62, -73.74, -52.05, -72.98, lambda x, y, g: g(x, -72.9))
    # the way to the steps of Philosophy: cast slabs up to the first step, beside it lawn and bushes against the wall, no path (113 to 115; kid 1750)
    ph = lambda x, y, g: g(clamp(x, 94.7, 100.3), clamp(y, -45, -43.05)); P("concrete", 94.55, -44, 96.2, -42.98, ph); P("lawn", 96.15, -45.1, 98.4, -43.99, ph); P("mulch", 98.4, -45.1, 100.4, -43.99, ph)
_patches()
def patches(): return [(m, k, box(x0, y0, x1, y1)) for k, (m, x0, y0, x1, y1, _) in enumerate(PATCH)]
def stroke(p, w0, w1, closed=False):
    """the strip between the course p and the parallel to it: w0 to its left, w1 (negative: right)"""
    if len(p) > 3 and np.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) < .02: p, closed = p[:-1], True
    if closed:      # a ring: the bed lies on the left, so inside if it runs against the clock
        q = Polygon(p).buffer(0); r = q.buffer(-(max(w0, w1)) if Polygon(p).exterior.is_ccw else max(w0, w1), join_style=2, mitre_limit=3); return q.symmetric_difference(r)
    L = LineString(list(p)); a = polys(L.buffer(max(w0, w1), single_sided=True, join_style=2, mitre_limit=3)) if max(w0, w1) > 0 else []; b = polys(L.buffer(min(w0, w1), single_sided=True, join_style=2, mitre_limit=3)) if min(w0, w1) < 0 else []
    return unary_union(a + b).buffer(0)
def sources(C, area):
    """surfaces (material, zone, polygon) in painter's order, strokes, fixed edges"""
    A = box(*area).buffer(4); S = [(m, z, g) for m, z, g in C.S if g.intersects(A)]; K = []
    for e in C.EDGING:
        p = e["p"]; k = e["k"]
        if k in ("strip", "slab"):
            q = [p[:2], p[2:]]; w = e["w"]
            if LineString(q).intersects(A): K.append(dict(k=k, p=q, w=w, rows=e.get("rows", 1), e=e, closed=False, rank=2))
        elif k == "kerb" and LineString(p).intersects(A): K.append(dict(k=k, p=p, w=e["w"], e=e, closed=bool(e.get("closed")), rank=3))
    return S, K
def area_of(s):
    p = s["p"]
    if s.get("ends"):      # ends that are not square: they run on and are cut off there: {end: (how far on, what cuts)}
        p = [list(c) for c in p]
        for i, (d, _) in s["ends"].items(): a, b = np.array(s["p"][1 if i == 0 else -2], float), np.array(s["p"][i], float); p[i] = list(b + (b - a) / max(1e-9, np.hypot(*(b - a))) * d)
    g = stroke(p, s["w"], 0, s["closed"]) if s["k"] == "kerb" else stroke(p, s["w"] / 2, -s["w"] / 2)
    for _, c in s.get("ends", {}).values(): q = polys(shapely.difference(g, c, grid_size=.0005)); g = max(q, key=lambda v: v.area) if q else g
    return g
def beyond(l, w, a):
    """what lies behind a stroke of width w to the left of l, seen from the point a"""
    n = np.array([-l.d[1], l.d[0]]); o = l.p + n * (w if np.dot(np.array(a) - l.p, n) < w / 2 else 0); g = 1 if np.dot(np.array(a) - o, n) < 0 else -1; m = o + l.d * np.dot(np.array(a) - o, l.d)
    return Polygon([m - l.d * 40, m + l.d * 40, m + l.d * 40 + n * g * 6, m - l.d * 40 + n * g * 6])
def solid(g): return g if g.geom_type in ("Polygon", "MultiPolygon") else shapely.multipolygons(polys(g)) if polys(g) else Polygon()      # touching pieces leave lines and points behind
def cut(g, A, claimed): return solid(shapely.difference(solid(shapely.intersection(solid(g), A, grid_size=.001)), claimed, grid_size=.001))
def paint(S, K, area, stairs):
    A = box(*area).buffer(2); cells = []; claimed = solid(stairs.intersection(A))
    for s in sorted(K, key=lambda s: (-s["rank"], -LineString(s["p"]).length)):
        g = cut(area_of(s), A, claimed)
        if s["rank"] < 3 and len(polys(g)) > 1: g = unary_union([q for q in polys(g) if q.area > .6 * s["w"] or q.area > .4 * g.area])      # a stub beyond a kerb that comes across
        if g.area > 1e-4: cells.append(("kerb" if s["rank"] == 3 else "strip", s, g)); claimed = solid(shapely.union(claimed, g, grid_size=.001))
    for m, z, g in reversed(S):
        g = cut(g, A, claimed)
        if g.area > 1e-4: cells.append((m, z, g)); claimed = solid(shapely.union(claimed, g, grid_size=.001))
    return cells
def bars(q):
    """an angle of narrow strip as straight bars, cut along x at its inner corners"""
    if q.area > .7 * q.minimum_rotated_rectangle.area or any(min(abs(a[0] - b[0]), abs(a[1] - b[1])) > .01 for a, b in zip(q.exterior.coords, q.exterior.coords[1:])): return [q]
    x0, y0, x1, y1 = q.bounds; g = [q]
    c = list(q.exterior.coords)[:-1]; o = 1 if q.exterior.is_ccw else -1
    for k in range(len(c)):
        a, b, d = c[k - 1], c[k], c[(k + 1) % len(c)]
        if o * ((b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0])) < -1e-4: g = [p for h in g for w in (box(x0 - 1, y0 - 1, x1 + 1, b[1]), box(x0 - 1, b[1], x1 + 1, y1 + 1)) for p in polys(solid(h.intersection(w)))]
    return g
def pour(cells):
    """strips of panel narrower than .6 m between a brick band and a kerb are not poured: the band runs on to the kerb (drone2:346)"""
    out, thin = [], []
    for m, z, g in cells:
        if m == "panel":
            for q in (c for q in polys(g.difference(g.buffer(-.31, join_style=2).buffer(.32, join_style=2))) for c in bars(q)):
                if q.area > .02 and q.buffer(-.04).area > 0 and q.area > .7 * q.minimum_rotated_rectangle.area: x0, y0, x1, y1 = q.bounds; thin.append(("bandx" if y1 - y0 > x1 - x0 else "bandy", z, q)); g = solid(g.difference(q))
        out.append((m, z, g))
    # the bands that cross stop at the widened one: it runs through between them
    for w in ("bandx", "bandy"):
        t = [q for m, _, q in thin if m == w]
        if not t: continue
        u = unary_union(t); u = solid(u.buffer(.56, join_style=2).buffer(-.56, join_style=2).difference(u)); o = "bandy" if w == "bandx" else "bandx"
        for k, (m, z, g) in enumerate(out):
            if m == o and g.intersects(u): q = solid(g.intersection(u)); out[k] = (m, z, solid(g.difference(q))); thin += [(w, z, c) for c in polys(q) if c.area > .01]
    return [c for c in out if c[2].area > 1e-4] + thin
def by_material(cells):
    d = collections.defaultdict(list)
    for m, _, g in cells: d["stone" if m in ("kerb", "strip") else "soft" if m in SOFT else m].append(g)
    out = {}
    for m, g in d.items():
        u = shapely.union_all(g, grid_size=.001); out[m] = unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > .003]) for p in polys(u) if p.area > 1e-3]); s = sum(q.area for q in g)
        assert abs(out[m].area - s) < .5 + 1e-4 * s, (m, out[m].area, s)      # nothing may get lost in counting
    return out

# ---- the plan -----------------------------------------------------------------------------------------------------------------
WIDTH = []      # what got another width: length, kind, was, is, where
def snap(S, K, C, area, log=None):
    P = []; E = []; UNDER.clear()      # surfaces as paths
    U = unary_union([area_of(s) for s in K]); T = []      # stone drawn under a strip or a kerb is the same stone, drawn twice
    for m, z, g in S:
        if m in ("palestone", "limestone", "granite"):
            q = [p for p in polys(g) if p.intersection(U).area < .55 * p.area]; UNDER.extend((m, z, p) for p in polys(g) if p.intersection(U).area >= .55 * p.area); T += [(m, z, unary_union(q))] if q else []
        else: T.append((m, z, g))
    S0, S = S, T
    vis = collections.defaultdict(list); [vis[m].append(g) for m, _, g in paint(S, [], area, unary_union([box(*s["r"]) for s in C.STAIRS]))]; keep = bands([(m, unary_union(g)) for m, g in vis.items()])
    for i, (m, z, g) in enumerate(S):
        for q in polys(g): r = [Path(c.coords, True, (i, "surf")) for c in [q.exterior, *q.interiors]]; P.append((m, z, i, r)); E += [e for x in r for e in x.edges()]
    # all kerbs that run on in one line, or meet, have one width: that of most of their length
    K = [dict(s, p=[list(c) for c in s["p"]], len=LineString(s["p"]).length) if s["k"] == "kerb" else s for s in K]; K0 = [s for s in K if s["k"] == "kerb"]
    seg = []      # (axis, middle, from, to, width, stroke): straight pieces of all strokes
    def pieces(s):
        n = s["p"] + (s["p"][:1] if s["closed"] else [])
        for a, b in zip(n, n[1:]):
            e = Edge(a, b, None)
            if e.axis >= 0 and e.L > .3: side = 0 if s["k"] != "kerb" else (e.d[0] if e.axis == 0 else -e.d[1]); yield [e.axis, e.o + side * s["w"] / 2, e.s, e.t, s["w"], s]
    for s in K0: seg += pieces(s)
    def onward(a, b): return a[0] == b[0] and abs(a[1] - b[1]) < REACH and -.12 < max(a[2], b[2]) - min(a[3], b[3]) < (JOIN if abs(a[1] - b[1]) > .12 else 1.3) and abs(a[4] - b[4]) <= EVEN
    par = {id(s): id(s) for s in K0}
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for i, a in enumerate(seg):
        for b in seg[:i]:
            if a[5] is not b[5] and onward(a, b): par[root(id(a[5]))] = root(id(b[5]))
    fam = collections.defaultdict(list)
    for s in K0: fam[root(id(s))].append(s)
    for F in fam.values():
        w = sorted((s["w"], s["len"]) for s in F); c = 0; tot = sum(q[1] for q in w); mid = next(v for k, (v, _) in enumerate(w) if sum(q[1] for q in w[:k + 1]) >= tot / 2)
        for s in F:
            if .05 < abs(s["w"] - mid) <= EVEN: WIDTH.append((s["len"], "kerb", s["w"], mid, s["p"]))
            s["w"] = mid if abs(s["w"] - mid) <= EVEN else s["w"]
    far = []
    for s in K:
        if s["k"] == "kerb": s["path"] = Path(s["p"], s["closed"], (id(s), "stroke")); E += s["path"].edges()
        if s["k"] == "kerb":      # its other face: a line too, always one width from the first
            for e in s["path"].edges():
                if e.axis >= 0 and e.L > 2 * s["w"]: v = np.array([-e.d[1], e.d[0]]) * s["w"]; f = Edge(e.a + v, e.b + v, (id(s), "stroke")); e.side, f.side = (-1, 1) if f.o > e.o else (1, -1); far.append((e, f, s["w"])); keep.append((e.axis, min(e.o, f.o), max(e.o, f.o), e.s, e.t))
    E += [f for _, f, _ in far]
    FX = []
    for s in C.STAIRS:
        if box(*s["r"]).intersects(box(*area).buffer(4)): FX += Path(box(*s["r"]).exterior.coords, True, (0, "stair"), True).edges()
    # an edge weighs by what is to be seen of it: most rectangles run on under the next ones
    B = [LineString(q.coords[i:i + 2]) for m, _, g in paint(S, K, area, unary_union([box(*s["r"]) for s in C.STAIRS])) for p in polys(g) for q in [p.exterior, *p.interiors] for i in range(len(q.coords) - 1)]; T = STRtree(B)
    for e in E:
        if e.item[1] == "surf": l = LineString([e.a, e.b]); b = l.buffer(.012, cap_style=2); n = [B[i].intersection(b) for i in T.query(b)]; e.vis = min(e.L, unary_union(n).length) if n else 0
    # where the ground steps to another level there is a wall, whether the plan names it or not: that line stays where it is
    L0 = paint(S0, [], area, unary_union([box(*s["r"]) for s in C.STAIRS])); LT = STRtree([g for _, _, g in L0])
    def level(x, y):
        p = Point(x, y)
        for i in LT.query(p):
            if L0[i][2].contains(p): z = L0[i][1]; z = PATCH[z][5](x, y, lambda *q: np.nan) if isinstance(z, int) else C.ZF[z]; return float(z(x, y)) if callable(z) else float(z)
        return np.nan
    SB = unary_union([box(*s["r"]).boundary for s in C.STAIRS]).buffer(.012)
    # a floor whose pattern stands at fixed places in the shader keeps its outline to the millimetre: drawn on to the step beside it, the frames of Low Plaza had a black strip without a brick (the strip of slab there is real: kid 190, 194)
    PB = unary_union([g for m, _, g in L0 if m in PATTERN] or [Polygon()]).boundary; PB = PB.buffer(.012) if PB is not None else Polygon()
    for e in E:
        if e.item[1] == "surf" and e.axis >= 0 and LineString([e.a, e.b]).intersection(PB).length > .5 * e.L: e.fixed = True; continue
        if e.item[1] != "surf" or e.axis < 0 or e.L < .5 or e.vis < .3: continue
        if LineString([e.a, e.b]).intersection(SB).length > .3 + .024: e.fixed = "step"; STEPS.append(e); continue      # the foot or the side of a flight
        n = np.array([-e.d[1], e.d[0]]) * .12; q = [abs(level(*(e.a + (e.b - e.a) * t + n)) - level(*(e.a + (e.b - e.a) * t - n))) for t in np.linspace(.06, .94, max(5, min(25, int(e.L))))]; q = [v for v in q if v == v]
        if q and sum(v > .3 for v in q) > max(1, .15 * len(q)): e.fixed = "step"; STEPS.append(e)
    for w in C.WALLS:
        g = LineString(w["p"]).buffer(w["t"] / 2, cap_style=2, join_style=2)
        if g.intersects(box(*area).buffer(4)): FX += Path(g.exterior.coords, True, (0, "wall"), "low" if w["h"] <= .125 and w["t"] <= .41 else True).edges()
    for n, s in enumerate(K):
        if s["k"] == "kerb": continue
        e = Edge(*s["p"], None); s = K[n] = dict(s)
        if e.axis >= 0 and e.L > 2.2 * s["w"]:
            v = np.array([0, s["w"] / 2] if e.axis == 0 else [s["w"] / 2, 0]); s["sides"] = [Edge(e.a + q * v, e.b + q * v, (id(s), "stroke")) for q in (-1, 1)]; E += s["sides"]; keep.append((e.axis, e.o - s["w"] / 2, e.o + s["w"] / 2, e.s, e.t))
            s["sides"][0].side, s["sides"][1].side = -1, 1
    group(E + FX, keep); lines = {}
    for e in E + FX: lines.setdefault(id(e.line), [e.line, []])[1].append(e)
    W = collections.defaultdict(float)
    for e in E + FX: W[id(e.line)] += e.vis ** 1.5 * (1e6 if e.fixed else 1)
    def finger(gap):      # lines that came to lie a finger's breadth apart, side by side or end to end
        for k in (0, 1):
            M = sorted((q for q in lines.values() if q[1][0].axis == k), key=lambda q: q[0].p[1 - k])
            for i, (l, F) in enumerate(M):
                for m, H in M[i + 1:]:
                    d = abs(m.p[1 - k] - l.p[1 - k])
                    if d > EVEN: break
                    if d < 1e-6 or l.set and m.set or not any(max(e.s, f.s) - min(e.t, f.t) < gap for e in F for f in H): continue
                    a, b = (l, m) if l.set or (not m.set and W[id(l)] >= W[id(m)]) else (m, l)
                    if not any(e.fixed for e in lines[id(b)][1]): b.p[1 - k] = a.p[1 - k]
    finger(1.3)
    for e, f, w in sorted(far, key=lambda q: q[0].L):
        e.line.set = f.line.set = True
        if e.line is f.line: continue
        k = e.axis; hold = [any(q.fixed for q in lines[id(l)][1]) for l in (e.line, f.line)]; d = w if f.o > e.o else -w
        if hold[1] and not hold[0]: e.line.p[1 - k] = f.line.p[1 - k] - d      # a wall or a step does not give way to a kerb
        elif not hold[1]: f.line.p[1 - k] = e.line.p[1 - k] + d
    def face(l, a): return sum(e.L for e, _, _ in far if e.line is l and max(e.s, a.s) - min(e.t, a.t) < JOIN)      # does it carry on the face of a kerb there?
    for s in sorted((s for s in K if "sides" in s), key=lambda s: -s["sides"][0].L):      # a strip keeps its width: the side on the stronger line holds, the other line follows
        a, b = s["sides"]; k = a.axis; h = max((a, b), key=lambda e: (face(e.line, a), e.line.set, W[id(e.line)])); v = h.line.p[1 - k]; d = float(b.line.p[1 - k] - a.line.p[1 - k])
        if a.line.set and b.line.set and abs(d - s["w"]) <= EVEN: s["w"] = d      # between two lines that hold: a finger's breadth is no difference
        s["o"] = float(v + s["w"] / 2 if h is a else v - s["w"] / 2); g = b if h is a else a
        if not g.line.set and not any(e.fixed for e in lines[id(g.line)][1]): g.line.p[1 - k] = s["o"] + (s["w"] / 2 if g is b else -s["w"] / 2)
        a.line.set = b.line.set = True
    finger(.3)
    out = []
    for m, z, i, r in P:
        c = [x.rebuilt() for x in r]
        if not c[0] or len(c[0]) < 3: continue
        q = np.array([e.a for e in r[0].edges()]) if len(r) == 1 and len(r[0].parts) == 4 and all(e.axis >= 0 for e in r[0].edges()) else None
        if q is not None and max(np.ptp(q, 0)) < 2.2:      # a plate keeps its size: it moves with the nearer side
            lo, hi, a, b = q.min(0), q.max(0), np.min(c[0], 0), np.max(c[0], 0); d = [min(a[k] - lo[k], b[k] - hi[k], key=abs) for k in (0, 1)]; c = [[tuple(v + d) for v in q]]
        g = Polygon(c[0], [h for h in c[1:] if h and len(h) > 2]); g = g if g.is_valid else g.buffer(0)
        if g.area > .01: out.append((m, z, g))
    # strips: the side that lies next to a line goes on to it, the other follows; ends go on to the line across
    L2 = [(l, F) for l, F in lines.values() if F[0].axis >= 0]; K2 = []
    def near(axis, o, s, t, reach, over):      # the line next to o that runs beside s to t
        best = None
        for l, F in L2:
            if F[0].axis != axis: continue
            v = l.p[1 - axis]
            if abs(v - o) > reach: continue
            n = sum(max(0, min(t + over, f.t) - max(s - over, f.s)) for f in F if f.t > s - over and f.s < t + over)
            if n > .05 and (best is None or abs(v - o) - .02 * min(n, 3) < best[0]): best = (abs(v - o) - .02 * min(n, 3), v)
        return None if best is None else best[1]
    # kerbs first. All that run on in one line, or meet, have one width: that of most of their length
    KB = []
    for s in K:
        if s["k"] != "kerb": continue
        q = s["path"].rebuilt()
        if q and len(q) > 1: s["p"] = [list(c) for c in q]; KB.append(s)
    # open ends of kerbs: two in one line with a gap of less than GAP run on into each other; before a kerb that comes across an end stands on its side, at a corner on its far side
    def ends():
        for s in KB:
            if s["closed"]: continue
            for i, j in ((0, 1), (-1, -2)):
                e = Edge(s["p"][j], s["p"][i], None)      # towards the end
                if e.axis >= 0: yield s, i, e
    met = set()
    for s, i, e in list(ends()):
        k = e.axis; g = e.d[k] / abs(e.d[k]); best = None
        for t, j, f in list(ends()):
            if (t is s and i == j) or f.axis != k or abs(f.o - e.o) > .03 or e.d[k] * f.d[k] > 0: continue
            gap = (f.b[k] - e.b[k]) * g
            if -.02 < gap < GAP and (best is None or gap < best[0]): best = (gap, t, j)
        if best: s["p"][i][k] = float(best[1]["p"][best[2]][k]); met |= {(id(s), i), (id(best[1]), best[2])}
    for s, i, e in list(ends()):
        if (id(s), i) in met: continue
        k = e.axis; g = 1 if e.d[k] > 0 else -1; c = []
        side = e.d[0] if k == 0 else -e.d[1]; side = side if i == -1 else -side; mid = e.o + side * s["w"] / 2
        for d in (q for t in KB if t is not s for q in pieces(t)):
            if d[0] != 1 - k or not d[2] - s["w"] - .12 < mid < d[3] + s["w"] + .12: continue
            n, f = d[1] - g * d[4] / 2, d[1] + g * d[4] / 2; v = n if d[2] + .02 < mid < d[3] - .02 else f; q = (v - e.b[k]) * g
            if -REACH < q < GAP: c.append((abs(q), v))
        v = min(c)[1] if c else near(1 - k, float(e.b[k]), mid - s["w"] / 2, mid + s["w"] / 2, REACH, .35)
        if v is not None and (v - e.a[k]) * g > .1: s["p"][i][k] = float(v)
    # what is one course in life is one here: two ends that meet at an angle become a corner of one kerb
    again = True
    while again:
        again = False
        for a in KB:
            for b in KB:
                if a is b or a["closed"] or b["closed"]: continue
                e, f = Edge(a["p"][-2], a["p"][-1], None), Edge(b["p"][0], b["p"][1], None)
                if np.hypot(*(e.b - f.a)) > GAP: continue
                x = Line(e.a, e.d).meet(Line(f.a, f.d)); c = [x] if x is not None and max(np.hypot(*(x - e.b)), np.hypot(*(x - f.a))) < 1.6 * GAP and np.dot(x - e.a, e.d) > 0 and np.dot(f.b - x, f.d) > 0 else [e.b] if np.hypot(*(e.b - f.a)) < .06 and np.dot(e.d, f.d) > .98 else None
                if c is None: continue
                if abs(a["w"] - b["w"]) > .021 or isinstance(a["e"].get("h"), (list, tuple)) or isinstance(b["e"].get("h"), (list, tuple)):      # nor do a level and a sloping kerb become one
                    a["p"][-1] = [float(v) for v in c[0]]; b["p"][0] = [float(v) for v in c[0]]
                    if x is not None and abs(turn(e.d, f.d)) > 10: a.setdefault("ends", {})[-1] = (.6, beyond(Line(f.a, f.d), b["w"], e.a)); b.setdefault("ends", {})[0] = (.6, beyond(Line(e.a, e.d), a["w"], f.b))
                    continue
                a["p"] = a["p"][:-1] + [[float(v) for v in c[0]]] + b["p"][1:]; a.setdefault("more", []).append(b["e"]); KB = [q for q in KB if q is not b]; again = True
                n = a["p"]; e, f = Edge(n[-2], n[-1], None), Edge(n[0], n[1], None)      # and the last end may meet the first
                if len(n) > 3 and np.hypot(*(e.b - f.a)) < GAP:
                    x = Line(e.a, e.d).meet(Line(f.a, f.d))
                    if x is not None and max(np.hypot(*(x - e.b)), np.hypot(*(x - f.a))) < 1.6 * GAP: a["p"] = [[float(v) for v in x]] + n[1:-1]; a["closed"] = True
                    elif np.hypot(*(e.b - f.a)) < .06: a["p"] = n[:-1]; a["closed"] = True
                break
            if again: break
    done = [q for s in KB for q in pieces(s)]; K2 += KB; SP = []
    for s in sorted((s for s in K if s["k"] != "kerb"), key=lambda s: -LineString(s["p"]).length):
        s = dict(s); e = Edge(*s["p"], None); w = s["w"]
        k, o = e.axis, getattr(e, "o", 0)
        if "o" in s:      # a square plate stays where it is
            o = s["o"]
            q = [[e.s, o], [e.t, o]] if k == 0 else [[o, e.s], [o, e.t]]; s["p"] = q if e.d[k] > 0 else q[::-1]; s["w"] = w; done.append([k, o, e.s, e.t, w, s]); SP.append((s, done[-1]))
        elif k >= 0:      # but goes with a line that nearly touches it
            for ax, v0, v1, lo, hi in ((k, o - w / 2, o + w / 2, e.s, e.t), (1 - k, e.s, e.t, o - w / 2, o + w / 2)):
                c = [n - v for v in (v0, v1) for n in [near(ax, v, lo, hi, .12, .3)] if n is not None]
                c = [q for q in c if abs(q) > .001]
                if c: m = min(c, key=abs); s["p"] = [[q[0] + (m if ax else 0), q[1] + (0 if ax else m)] for q in s["p"]]
        K2.append(s)
    for _ in range(2):      # ends stand on the side of a stroke that comes across, at a corner on its far side, else on the line across
        for s, me in SP:
            k, o, a, b, w, _ = me; ends = []
            for v, g in ((a, -1), (b, 1)):
                c = []
                for d in done:
                    if d[0] != 1 - k or not d[2] - max(w, .1) - .12 < o < d[3] + max(w, .1) + .12: continue
                    n, f = d[1] - g * d[4] / 2, d[1] + g * d[4] / 2; through = d[2] + w / 2 + .02 < o < d[3] - w / 2 - .02
                    t = [n] if through and d[5]["rank"] >= 2 and abs(n - v) < abs(f - v) + d[4] else [f]
                    c += [(abs(q - v), q) for q in t if abs(q - v) < REACH + (d[4] if through else 0)]
                n = min(c)[1] if c else near(1 - k, v, o - w / 2, o + w / 2, REACH, .35); ends.append(v if n is None else n)
            if ends[1] - ends[0] > .1:
                me[2], me[3] = ends; q = [[ends[0], o], [ends[1], o]] if k == 0 else [[o, ends[0]], [o, ends[1]]]; s["p"] = q if (s["p"][1][k] > s["p"][0][k]) else q[::-1]
    T = [s for s in K2 if s["k"] == "strip" and len(s["p"]) == 2]      # two strips that meet at a slight angle are one course with a mitre
    for a in T:
        for b in T:
            if a is b or a.get("gone") or b.get("gone") or abs(a["w"] - b["w"]) > .08: continue
            for i in (0, -1):
                for j in (0, -1):
                    if len(a["p"]) != 2 or len(b["p"]) != 2 or b.get("gone") or np.hypot(a["p"][i][0] - b["p"][j][0], a["p"][i][1] - b["p"][j][1]) > .6: continue
                    q, t = a["p"] if i else a["p"][::-1], b["p"][::-1] if j else b["p"]; e, f = Edge(q[0], q[1], None), Edge(t[0], t[1], None); u = abs(turn(e.d, f.d))
                    if .5 < u < 40: x = Line(e.a, e.d).meet(Line(f.a, f.d)); x = (e.b + f.a) / 2 if x is None or np.hypot(*(x - e.b)) > .8 else x; a["p"] = [q[0], [float(v) for v in x], t[1]]; b["gone"] = True; a.setdefault("more", []).append(b["e"])
    K2 = [s for s in K2 if not s.get("gone")]
    T = STRtree([g for _, _, g in out]); U = unary_union([area_of(s) for s in K2])
    def on(q): n = [i for i in T.query(Point(q)) if out[i][2].contains(Point(q))]; return max(n) if n else -1
    cut_ = []      # an end that sticks out a little way behind the stone it crosses, into open paving, stops at that stone's far side; two in one line that overlap meet
    for s in K2:
        if s["k"] != "strip" or len(s["p"]) != 2: continue
        for i in (0, -1):
            p, q = np.array(s["p"][i], float), np.array(s["p"][-1 - i], float); L = np.hypot(*(p - q))
            if L < 1.5: continue
            d = (p - q) / L; n = np.array([-d[1], d[0]]); best = line = 0; X = {}
            for t in K2:
                if t is s or t["k"] != "strip" or len(t["p"]) != 2: continue
                a, b = np.array(t["p"][0], float), np.array(t["p"][1], float); m = b - a; l = np.hypot(*m)
                if l < .3: continue
                m /= l
                if abs(m @ d) < .02:      # across
                    u = sorted(((a - p) @ n, (b - p) @ n)); v = -((a - p) @ d) - t["w"] / 2      # how far its far side lies back from the end
                    if u[0] < s["w"] / 2 + .1 and u[1] > -s["w"] / 2 - .1 and .02 < v < .9: q_ = X.setdefault(round(v, 1), [9, -9, v]); q_[0] = min(q_[0], u[0]); q_[1] = max(q_[1], u[1])      # it may come in two pieces, one from either side
                elif abs(m @ d) > .9998 and abs((a - p) @ n) < .03 and abs(t["w"] - s["w"]) < .03:      # in line, the other one lies on it
                    v = sorted(-((e - p) @ d) for e in (a, b))
                    if v[0] < -.3 and .02 < v[1] < .9 and (l, tuple(t["p"][0])) > (L, tuple(s["p"][0])): line = max(line, v[1])
            best = max([best] + [v for lo, hi, v in X.values() if lo < -s["w"] / 2 - .1 and hi > s["w"] / 2 + .1])
            if not best and not line: continue
            side = [on(tuple(p - d * best * .5 + n * c * (s["w"] / 2 + .06))) for c in (-1, 1)] + [on(tuple(p + d * .06))]
            if any(j < 0 or out[j][0] in SOFT or out[j][0] in STONE for j in side) and best > .15: best = 0
            best = max(best, line)
            if not best: continue
            e = p - d * best; s["p"][i] = [float(e[0]), float(e[1])]; cut_.append((round(float(p[0]), 1), round(float(p[1]), 1), round(float(best), 2)))
    print("ends cut back to the stone they cross:", cut_)
    for s in K2:      # an end at the slanting or round edge of a surface is cut along it
        if s.get("closed") or s["k"] not in ("kerb", "strip"): continue
        for i, j in ((0, 1), (-1, -2)):
            if i in s.get("ends", {}): continue
            a, b = np.array(s["p"][j], float), np.array(s["p"][i], float); d = b - a; L = float(np.hypot(*d)); d = d / L; n = np.array([-d[1], d[0]]); sd = 1 if i == -1 else -1; lo, hi = (0, s["w"] * sd) if s["k"] == "kerb" else (-s["w"] / 2, s["w"] / 2); lo, hi = sorted((lo, hi))
            front = {on(b + d * .3 + n * (lo + (hi - lo) * q)) for q in (.1, .5, .9)}
            if len(front) != 1 or -1 in front or L < .5: continue
            e = front.pop(); g = out[e][2]; box_ = Polygon([b - d * .5 + n * lo, b + d * .4 + n * lo, b + d * .4 + n * hi, b - d * .5 + n * hi])
            if on(b - d * .5 + n * (lo - .12)) == e or on(b - d * .5 + n * (hi + .12)) == e: continue
            cutter = unary_union([g.intersection(box_.buffer(1)), box_.intersection(U.difference(area_of(s))).buffer(.001)])
            r = polys(box_.difference(g)); r = max(r, key=lambda q: q.area) if r else None
            if r is None: continue
            now = Polygon([b - d * .5 + n * lo, b + n * lo, b + n * hi, b - d * .5 + n * hi])
            if .004 < r.symmetric_difference(now).area < .8 * REACH * s["w"] + .03: s.setdefault("ends", {})[i] = (.4, g.intersection(box_.buffer(1)))
    if log is not None:
        for l, F in lines.values():
            if F[0].axis >= 0:
                for e in F: log.append((abs(l.p[1 - e.axis] - e.o), e, l))
    return out, K2
def clean(cells, keep=()):
    """what is too thin or too small goes to the neighbour it has most edge with"""
    C = [[m, z, g] for m, z, g in cells]; moved = 0; K = unary_union([g for m, _, g in cells if m in ("kerb", "strip")])
    for c in C:      # a narrow leftover all along a kerb or a strip: nobody lays a hand's breadth of concrete there
        if c[0] in ("kerb", "strip") or c[0] in STONE: continue
        o = grow(grow(c[2], -REACH / 2), REACH / 2 + .002); r = [q for q in polys(c[2].difference(o)) if q.area > .002]
        for q in r:
            b = q.buffer(.006, join_style=2); a = q.length / 2
            if K.boundary.intersection(b).length < .7 * a: continue
            best = (.3 * a, None)
            for d in C:
                if d is c or d[0] in ("kerb", "strip") or not d[2].intersects(b): continue
                n = d[2].intersection(b).area / .006
                if n > best[0]: best = (n, d)
            if best[1] is not None: best[1][2] = unary_union([best[1][2], q.buffer(.0008, join_style=2)]); c[2] = c[2].difference(q); moved += 1
    for c in C:      # no mason lays a strip of brick narrower than its border between two other floors: what lies beside it goes on
        if c[0] != "brick": continue
        for q in polys(c[2].difference(grow(grow(c[2], -.135), .137))):
            if q.area < .06 or q.length < 1.2 or q.area < .6 * q.minimum_rotated_rectangle.area: continue
            b = q.buffer(.006, join_style=2); n = [(d[2].intersection(b).area / .006, i) for i, d in enumerate(C) if d is not c and d[0] not in ("kerb", "strip") and d[2].intersects(b)]; n = max(n, default=(0, 0))
            if n[0] > .3 * q.length / 2: d = C[n[1]]; d[2] = unary_union([d[2], q.buffer(.0008, join_style=2)]); c[2] = c[2].difference(q); moved += 1; NARROW.append([round(v, 2) for v in q.centroid.coords[0]] + [d[0], round(q.area, 2)])
    for _ in range(3):
        bits = []
        for c in C:
            if c[0] in ("kerb", "strip"): continue
            keep = []
            for p in polys(c[2]):
                w = THIN * (.6 if c[0] in STONE else 1)
                if p.area < (SMALL if c[0] not in STONE else .05) or c[0] in STONE and p.area < .15 and p.buffer(-.065).is_empty: bits.append((c, p)); continue
                o = grow(grow(p, -w / 2), w / 2 + .002).intersection(p); r = [q for q in polys(p.difference(o)) if q.area > 2e-3 and q.buffer(-.004).area > 0 and max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) > .25 and q.area > .65 * q.minimum_rotated_rectangle.area]      # the tip of a wedge is no strip
                if r: bits += [(c, q) for q in r]; p = p.difference(unary_union(r))
                keep += polys(p)
            c[2] = unary_union(keep) if keep else Polygon()
        if not bits: break
        T = STRtree([c[2] for c in C])
        for c, q in bits:
            b = q.buffer(.006, join_style=2); best = (0, None)
            for i in T.query(b):
                if C[i][0] in ("kerb", "strip") and q.area > .02: continue
                n = C[i][2].intersection(b).area - (1e-5 if C[i] is c else 0)
                if n > best[0]: best = (n, C[i])
            if best[1] is not None: best[1][2] = unary_union([best[1][2], q.buffer(.0008, join_style=2)]); moved += best[1] is not c
            else: c[2] = unary_union([c[2], q])
    return [tuple(c) for c in C if not c[2].is_empty], moved
KINDS = ("pieces", "small", "thin", "corners", "jogs", "stubs", "slants")
ROUND = [None]
NARROW = []      # strips of brick that went to what lies beside them
def count(M, area, where=None, soft=False):
    """faults of the outlines, material by material"""
    A = box(*area); tot = dict.fromkeys(KINDS, 0); on = lambda P, a, b: any(k == "c" and LineString(c).buffer(.02).covers(Point((a + b) / 2)) for k, c in P.parts)
    for m, g in M.items():
        if (m == "soft") != soft: continue      # planting counts apart: its edges are soft in the game
        for p in polys(g):
            if not p.representative_point().within(A): continue
            tot["pieces"] += 1; small = p.area < .5 and m not in ("stone",); thin = p.area > .05 and m not in STONE and m != "stone" and p.buffer(-.15).is_empty; tot["small"] += small; tot["thin"] += thin
            if where is not None and (small or thin): where.append((*p.representative_point().coords[0], "small" if small else "thin", m, float(p.area) ** .5))
            for r in [p.exterior, *p.interiors]:
                q = np.array(LineString(r.coords).simplify(.01).coords)[:-1]; n = len(q)
                if n < 3: continue
                W = Path(r.coords, True, None); d = np.roll(q, -1, 0) - q; L = np.hypot(*d.T); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); t = (a - np.roll(a, 1) + 180) % 360 - 180; big = abs(t) > 25; tot["corners"] += int(big.sum())
                for i in range(n):
                    j = (i + 1) % n; f = abs((a[i] + 45) % 90 - 45); c = (q[i] + q[j]) / 2
                    if not A.contains(Point(c)): continue
                    round_ = .5 < f < 12 and L[i] > .3 and on(W, q[i], q[j])
                    for k, b in (("jogs", L[i] < REACH and big[i] and big[j] and t[i] * t[j] < 0), ("stubs", L[i] < .12 and (big[i] or big[j]) and not on(W, q[i], q[j])), ("slants", .5 < f < 12 and L[i] > .3 and not round_ and not (ROUND[0] is not None and ROUND[0].contains(Point(c))))):
                        if b:
                            tot[k] += 1
                            if where is not None: where.append((*c, k, m, float(L[i])))
    return tot
def holes(cells, area):
    A = box(*area); G = [g for _, _, g in cells]; u = unary_union([g.buffer(.0006, join_style=2) for g in G]); over = sum(g.area for g in G) - unary_union(G).area
    return len([1 for p in polys(u) for r in p.interiors if Polygon(r).area > 1e-3 and A.contains(Polygon(r).representative_point()) and Polygon(r).area < 2]), over
def areas(a, b, area):
    """what must not happen unseen: a stroke fatter than its width, and ground that changed by more than a hand's breadth from any edge"""
    out = []; A = box(*area)
    for m, s, g in b:
        if m in ("kerb", "strip"):
            n = LineString(s["p"] + (s["p"][:1] if s["closed"] else [])).length
            if g.area > 1.15 * s["w"] * n + .05: out.append(("fat", m, round(g.area, 2), round(s["w"] * n, 2), [round(float(v), 1) for v in s["p"][0]]))
    f = lambda c: {k: v.intersection(A) for k, v in by_material(c).items()}; a, b = f(a), f(b)
    for k in sorted(set(a) | set(b)):
        n = b.get(k, Polygon()).difference(a.get(k, Polygon()))
        for q in polys(grow(n, -.21)):
            c = q.representative_point().coords[0]; out.append(("new", k, round(q.area, 2), [round(v, 1) for v in c]))
    return out
COL = dict(bluestone=(112, 96, 84), brick=(74, 74, 178), hex=(160, 140, 140), plazabrick=(90, 90, 205), lawn=(70, 135, 75), ivy=(50, 105, 45), mulch=(45, 70, 95), bedsoil=(60, 90, 115), leafbed=(60, 100, 130), litter=(80, 110, 140), concrete=(196, 200, 200), panel=(200, 215, 205), aggregate=(170, 180, 195), greywalk=(180, 180, 180), courtslab=(205, 195, 170), palestone=(225, 190, 150), limestone=(215, 225, 235), granite=(190, 170, 200), strip=(150, 120, 90), kerb=(110, 90, 80), bandx=(60, 110, 200), bandy=(60, 130, 220), bandr=(60, 120, 210), plaza=(110, 110, 100), courtbrick=(80, 90, 150), deckew=(130, 130, 110), platex=(150, 150, 130), platey=(150, 150, 130), pupinpav=(70, 90, 170), flagstone=(120, 120, 120), chapelwalk=(185, 205, 215))
def draw(cells, area, ppm, where=()):
    import cv2
    x0, y0, x1, y1 = area; im = np.full((round((y1 - y0) * ppm), round((x1 - x0) * ppm), 3), 25, np.uint8); f = lambda r: np.round(np.stack([(np.asarray(r.coords)[:, 0] - x0) * ppm, (y1 - np.asarray(r.coords)[:, 1]) * ppm], 1) * 16).astype(np.int32)
    for m, _, g in cells:
        for p in polys(g): cv2.fillPoly(im, [f(r) for r in [p.exterior, *p.interiors]], COL.get(m, (255, 0, 255)), cv2.LINE_AA, 4)
    for m, _, g in cells:
        for p in polys(g):
            for r in [p.exterior, *p.interiors]: cv2.polylines(im, [f(r)], True, (20, 20, 20), 1, cv2.LINE_AA, 4)
    for x, y, k, m, _ in where: cv2.circle(im, (int((x - x0) * ppm), int((y1 - y) * ppm)), max(5, int(ppm * .35)), {"jogs": (0, 255, 255), "stubs": (255, 0, 255), "slants": (255, 255, 0), "small": (0, 140, 255), "thin": (0, 0, 255)}[k], 2, cv2.LINE_AA)
    for v in range(int(math.ceil(x0 / 5)) * 5, int(x1) + 1, 5): cv2.putText(im, str(v), (int((v - x0) * ppm) + 2, im.shape[0] - 4), 0, .4, (0, 255, 0), 1, cv2.LINE_AA); cv2.line(im, (int((v - x0) * ppm), im.shape[0] - 14), (int((v - x0) * ppm), im.shape[0]), (0, 255, 0), 1)
    for v in range(int(math.ceil(y0 / 5)) * 5, int(y1) + 1, 5): cv2.putText(im, str(v), (12, int((y1 - v) * ppm) + 4), 0, .4, (0, 255, 0), 1, cv2.LINE_AA); cv2.line(im, (0, int((y1 - v) * ppm)), (10, int((y1 - v) * ppm)), (0, 255, 0), 1)
    return im
def plan(area, log=None):
    import campus_layout as C
    st = unary_union([box(*s["r"]) for s in C.STAIRS]); S, K = sources(C, area); ROUND[0] = None; S = S + [q for q in patches() if q[2].intersects(box(*area))]; a = paint(S, K, area, st); R = [c for L in ([r for _, _, g in S for q in polys(g) for r in [q.exterior, *q.interiors]],) for r in L for k, c in Path(r.coords, True, None).parts if k == "c" or c.axis < 0 and c.L > 1.5]; R = [LineString(c) if isinstance(c, list) else LineString([c.a, c.b]) for c in R] + [LineString(q) for s in K for q in (lambda g: [x for y in polys(g) for x in zip(y.exterior.coords, y.exterior.coords[1:])])(area_of(s)) if Edge(*q, None).axis < 0 and Edge(*q, None).L > 1.5]; ROUND[0] = shapely.prepared.prep(unary_union(R).buffer(.03)) if R else None; S2, K2 = snap(S, K, C, area, log); b, n = clean(paint(S2, K2, area, st)); LAST[:] = [S2, K2]; BAD[:] = [q for q in areas(a, b, area) if q[0] == "fat" or q[2] > .1]; return C, pour(a), pour(b), n
LAST, BAD, UNDER, STEPS = [], [], [], []
def weld(new, soft=(), least=.003, most=.13):
    """One height where paved floors meet. Two floors of different zones follow two formulas and met with a crack of up to some centimetres along their border, into which one saw, and a kerb across it broke in two.
    Corners at one place with heights nearer than MOST get their mean; a corner on the edge of another triangle is laid onto that edge. Steps, walls and beds (further apart, or soft) stay."""
    N = [k for k in new if k not in soft and new[k]]; T = np.concatenate([np.array(new[k], float).reshape(-1, 3, 3) for k in N]); P = T.reshape(-1, 3); was = P[:, 2].copy(); pairs = laid = 0; big = []
    for turn in range(4):
        q = np.round(P[:, :2] / .002).astype(np.int64); _, at = np.unique(q, axis=0, return_inverse=True); at = at.ravel(); o = np.lexsort((P[:, 2], at)); z = P[o, 2]; a = at[o]
        cut = np.r_[True, (a[1:] != a[:-1]) | (z[1:] - z[:-1] > most)]; g = np.cumsum(cut) - 1; lo = np.full(g[-1] + 1, np.inf); hi = -lo; np.minimum.at(lo, g, z); np.maximum.at(hi, g, z); d = hi - lo; one = d > least
        if turn == 0: pairs = int(one.sum()); first = np.nonzero(cut)[0]; big += [(round(float(d[i]), 3), *np.round(P[o[first[i]], :2], 2).tolist()) for i in np.nonzero(d > .03)[0]]
        m = (lo + hi) / 2; P[o, 2] = np.where(one[g], m[g], z); rep_ = o[np.nonzero(cut)[0]]; group = np.empty(len(P), int); group[o] = g
        A = T[:, [0, 1, 2]].reshape(-1, 3); B = T[:, [1, 2, 0]].reshape(-1, 3); L = B[:, :2] - A[:, :2]; n = np.hypot(*L.T); tr = STRtree(shapely.linestrings(np.stack([A[:, :2], B[:, :2]], 1))); pt = P[rep_]
        i, e = tr.query(shapely.points(pt[:, :2]), "dwithin", distance=.0015); t = np.einsum("ij,ij->i", pt[i, :2] - A[e, :2], L[e]) / np.maximum(n[e], 1e-9) ** 2; k = (t * n[e] > .004) & ((1 - t) * n[e] > .004); i, e, t = i[k], e[k], t[k]
        h = A[e, 2] + (B[e, 2] - A[e, 2]) * t; d = h - pt[i, 2]; k = (abs(d) > least) & (abs(d) < most); i, h, d = i[k], h[k], d[k]; to = pt[:, 2].copy(); s_ = np.zeros(len(pt)); c = np.zeros(len(pt)); np.add.at(s_, i, h); np.add.at(c, i, 1); to[c > 0] = s_[c > 0] / c[c > 0]
        if turn == 0: laid = int((c > 0).sum()); big += [(round(float(abs(v)), 3), *np.round(pt[j, :2], 2).tolist()) for j, v in zip(i, d) if abs(v) > .03]
        if turn < 3: P[:, 2] = np.where((c > 0)[group], to[group], P[:, 2])
    i = 0
    for k in N: n = len(new[k]); new[k] = [tuple(v) for v in T[i:i + n].reshape(n, 9).tolist()]; i += n
    big.sort(reverse=True); seen = []
    for v in big:
        if all(math.dist(v[1:], w[1:]) > 2 for w in seen): seen.append(v)
    print("   most: ", seen[:24]); print("   moved by more than 5 cm: %d corners, most %.3f m" % ((abs(P[:, 2] - was) > .05).sum(), abs(P[:, 2] - was).max()))
    return pairs, laid, len(big), int((c > 0).sum())
def flush(new, soft, solid_, lo=.025, hi=.16):
    """Grass and earth beside paving without a kerb between lie level with it, a finger's breadth lower. Where a raised kerb had been struck out the ground behind it kept its low height, and the strip stood over a black slit."""
    N = [k for k in new if k not in soft and new[k]]; T = np.concatenate([np.array(new[k], float).reshape(-1, 3, 3) for k in N]); tr = STRtree(shapely.polygons(T[:, :, :2])); shapely.prepare(solid_); done = []
    for k in soft:
        if not new.get(k): continue
        P = np.array(new[k], float).reshape(-1, 3); pt = shapely.points(P[:, :2]); i, t = tr.query(pt, "dwithin", distance=.004); A, B, C_ = T[t, 0], T[t, 1], T[t, 2]; q = P[i]
        D = (B[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C_[:, 0] - A[:, 0]); ok = abs(D) > 1e-7; i, t, A, B, C_, q, D = i[ok], t[ok], A[ok], B[ok], C_[ok], q[ok], D[ok]
        u = ((q[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (q[:, 1] - A[:, 1]) * (C_[:, 0] - A[:, 0])) / D; v = ((B[:, 0] - A[:, 0]) * (q[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (q[:, 0] - A[:, 0])) / D; z = A[:, 2] + np.clip(u, 0, 1) * (B[:, 2] - A[:, 2]) + np.clip(v, 0, 1) * (C_[:, 2] - A[:, 2])
        top = np.full(len(P), np.inf); np.minimum.at(top, i, z); d = top - P[:, 2]; m = (d > lo) & (d < hi); m[m] &= ~shapely.intersects(solid_, pt[m]); done += [(round(float(a), 3), round(float(x), 1), round(float(y), 1)) for a, x, y in zip(d[m], P[m, 0], P[m, 1])]; P[m, 2] = top[m] - .015; new[k] = [tuple(r) for r in P.reshape(-1, 9).tolist()]
    done = sorted(set(done), reverse=True); seen = []
    for v in done:
        if all(math.dist(v[1:], w[1:]) > 4 for w in seen): seen.append(v)
    print("grass and earth brought up to paving without a kerb: %d corners in %d places" % (len(done), len(seen)), seen[:40])
def write(C, b, S2, K2, area):
    """the campus part of ground.bin and the edging of features.json, from the plan"""
    import struct, earcut
    W = os.path.join(HERE, "..", "assets", "world"); A = box(*area); st = unary_union([box(*s["r"]) for s in C.STAIRS]); T = STRtree([g for _, _, g in C.S])
    def z_at(zone, x, y): z = C.ZF[zone]; return float(z(x, y)) if callable(z) else float(z)
    def ground(x, y):
        p = Point(x, y); n = [i for i in T.query(p.buffer(.4)) if C.S[i][2].distance(p) < 1e-6] or [i for i in T.query(p.buffer(.4)) if C.S[i][2].distance(p) < .4]
        if not n: raise ValueError("no ground at %.2f %.2f" % (x, y))
        return z_at(C.S[max(n)][1], x, y)
    own = solid(shapely.intersection(shapely.union_all([solid(g) for _, z, g in C.S if z != "law"] + [g for _, _, g in patches()], grid_size=.001).difference(C.PAVE), A, grid_size=.001)); land = solid(own.difference(st))
    # what lies under strips and kerbs: the surface that reaches there; edgingGround() lays them and takes their ground away
    U = unary_union([g for m, _, g in b if m in ("kerb", "strip")]); cells = [(m, z, g) for m, z, g in b if m not in ("kerb", "strip")]; low = []
    for m, s, g in b:      # stone that was drawn under a strip keeps its level (at the foot of a wall that is another one)
        if m in ("kerb", "strip"):
            n = [k for k, (_, _, q) in enumerate(UNDER) if q.intersects(g) and q.intersection(g).area > .4 * g.area]; c = g.representative_point(); k = max((k for k in T.query(c) if C.S[k][2].contains(c)), default=None)
            if n and k is not None and C.S[k][1] != UNDER[max(n)][1]: n = []      # another floor was laid over it
            if n: low.append((*UNDER[max(n)][:2], g)); U = U.difference(g)
    cells += low + [(m, z, solid(shapely.intersection(g, U, grid_size=.001))) for m, z, g in pour(paint(S2, [], area, st))]
    cells = [(m, z, cut(g, land, Polygon())) for m, z, g in cells]; left = polys(shapely.difference(land, shapely.union_all([g for _, _, g in cells], grid_size=.001), grid_size=.001)); N = STRtree([g for _, _, g in cells]); lost = 0
    for q in left:      # the outline of the campus stays as it is: what a line has drawn back from goes to the neighbour with most edge
        n = [(cells[i][2].intersection(q.buffer(.004, join_style=2)).area, i) for i in N.query(q.buffer(.004))]; c = q.representative_point(); k = max((k for k in T.query(c) if C.S[k][2].contains(c)), default=None)
        if k is not None: w = z_at(C.S[k][1], c.x, c.y); n = [(v * (.02 if isinstance(cells[i][1], str) and abs(z_at(cells[i][1], c.x, c.y) - w) > .1 else 1), i) for v, i in n]      # on its own level
        n = max(n) if n else (0, 0)
        if n[0] > 0: i = n[1]; cells[i] = (*cells[i][:2], solid(shapely.union(cells[i][2], q, grid_size=.001)))
        elif q.area > .01: lost += q.area; print("nothing beside", [round(v, 2) for v in q.bounds], round(q.area, 3))
    d = open(W + "/ground.bin", "rb").read(); n, = struct.unpack_from("<i", d, 0); p = 4; G = []; old = []; of = []; gone = 0; shapely.prepare(own)
    for _ in range(n):
        L = d[p]; name = d[p + 1:p + 1 + L].decode(); p += 1 + L; c, = struct.unpack_from("<i", d, p); p += 4; t = np.frombuffer(d, np.float32, c * 9, p).reshape(-1, 9); p += c * 36
        m = t.reshape(-1, 3, 3).mean(1); k = shapely.contains_xy(own, m[:, 0], m[:, 1]); gone += int(k.sum()); rest = []
        for q in t[k].reshape(-1, 3, 3).astype(float) if name not in ("paint", "crosswalk") else ():      # what a triangle has beyond the plan stays
            tri = Polygon(q[:, :2])
            if tri.area < .02 or own.contains(tri): continue
            o = tri.difference(own.buffer(.002))
            if o.area < .05: continue
            e, f = q[1] - q[0], q[2] - q[0]; D = e[0] * f[1] - e[1] * f[0]; zz = lambda x, y: q[0][2] + ((x - q[0][0]) * f[1] - (y - q[0][1]) * f[0]) / D * e[2] + (e[0] * (y - q[0][1]) - e[1] * (x - q[0][0])) / D * f[2]
            for g in polys(o): V, X = earcut.triangulate(g); rest += [[c for i in w for c in (*V[i], zz(*V[i]))] for w in X]
        G.append([name, np.concatenate([t[~k], np.array(rest, np.float32).reshape(-1, 9)])]); old.append(t[k]); of += [name] * int(k.sum())
    new = collections.defaultdict(list); cache = {}; O = np.concatenate(old).reshape(-1, 3, 3).astype(float); solid_ = np.abs((O[:, 1, 0] - O[:, 0, 0]) * (O[:, 2, 1] - O[:, 0, 1]) - (O[:, 2, 0] - O[:, 0, 0]) * (O[:, 1, 1] - O[:, 0, 1])) > 1e-4; O = O[solid_]; of = np.array(of)[solid_]; OT = STRtree(shapely.polygons(np.concatenate([O[:, :, :2], O[:, :1, :2]], 1))); changed = [0, 0]
    def near(x, y, r):
        p = Point(x, y)
        for i in OT.query(p.buffer(r)):
            d = OT.geometries[i].distance(p)
            if d < r: a, u, v = O[i]; e, f = u - a, v - a; D = e[0] * f[1] - e[1] * f[0]; yield i, d, a[2] + ((x - a[0]) * f[1] - (y - a[1]) * f[0]) / D * e[2] + (e[0] * (y - a[1]) - e[1] * (x - a[0])) / D * f[2]
    def off(z, m, q):      # by how much the cooked ground lies beside the formula in the middle of a piece
        if isinstance(z, int): return 0
        c = q.representative_point(); w = z_at(z, c.x, c.y); n = [h - w for i, d, h in near(c.x, c.y, .001) if abs(h - w) < (.6 if of[i] == m else .25)]; return min(n, key=abs) if n else 0
    exact = lambda x, y: any(a <= x <= c and b <= y <= d_ for a, b, c, d_ in C.EXACT)
    def height(z, x, y, bias, m):      # the ground keeps the height it was cooked with: that of the old triangle there, on the level the plan names
        if isinstance(z, int): return PATCH[z][5](x, y, ground)
        if 91 < x < 94.06 and -145.57 < y < -144: return 40.72 - .02 * (-144 - y)      # before the stair of Hamilton: level with its top as far as the pier; the cooked ground fell away in a slanting line before the last step
        if m in ("lawn", "ivy") and -78.75 < x < -71.95 and -150.05 < y < -146.9:      # the bank beside Furnald's lawn is one slope (feb21 1756); the cooked ground had a step across it, up to half a metre high
            s, n = max(39.53, 40.59 + .28 * (x + 72)), min(40.65, 40.51 + .14 * (x + 77)); return s + (n - s) * min(1, max(0, (y + 149.64) / 2.64))
        want = z_at(z, x, y); best = None
        if exact(x, y): return want
        for i, d, h in near(x, y, .42):
            e = min(abs(h - want), abs(h - want - bias)); c = d + 4 * e + (of[i] != m) * .15      # its own ground before the neighbour's
            if e < .25 and (best is None or c < best[0]): best = (c, h)
        changed[best is None] += 1; return want + bias if best is None else best[1]
    def lay(m, z, q, x, y, s):      # squares of 3 m, smaller where the cooked ground is lumpy
        B = box(x, y, x + s, y + s)
        if not q.intersects(B): return
        for v in ([B] if q.contains(B) else polys(q.intersection(B))):
            if v.area < 2e-4: continue
            V, X = earcut.triangulate(v); H = []; bias = off(z, m, v); T3 = []
            for a, c in V:
                k = (z, m, round(a, 4), round(c, 4))
                if k not in cache: cache[k] = height(z, a, c, bias, m)
                H.append(cache[k])
            if s > .5 and not isinstance(z, int) and not exact(x + s / 2, y + s / 2):
                for w in X:
                    a, c = (sum(V[i][k] for i in w) / 3 for k in (0, 1)); h = sum(H[i] for i in w) / 3; n = [abs(o - h) for i, d, o in near(a, c, .001) if of[i] == m and abs(o - h) < .3]
                    if n and min(n) > .025:
                        for i in (0, 1):
                            for j in (0, 1): lay(m, z, v, x + i * s / 2, y + j * s / 2, s / 2)
                        break
                else: T3 = X
            else: T3 = X
            new[m] += [(*V[u], H[u], *V[v_], H[v_], *V[w], H[w]) for u, v_, w in T3]
    for m, z, g in cells:
        for q in polys(g):
            x0, y0, x1, y1 = q.bounds; shapely.prepare(q)
            for i in range(math.floor(x0 / 3), math.ceil(x1 / 3)):
                for j in range(math.floor(y0 / 3), math.ceil(y1 / 3)): lay(m, z, q, i * 3, j * 3, 3)
    print("one height where paved floors meet: %d corners drawn together, %d laid onto the neighbour's edge, %d of them by more than 3 cm; still open %s" % weld(new, soft=SOFT))
    flush(new, SOFT, unary_union([g.buffer(.06) for m, _, g in b if m == "kerb"] + [LineString(w["p"]).buffer(w.get("t", .3) / 2 + .1) for w in C.WALLS] + [box(*s["r"]).buffer(.1) for s in C.STAIRS]))
    names = [g[0] for g in G]; assert not set(new) - set(names), set(new) - set(names)
    with open(W + "/ground.bin.n", "wb") as f:
        f.write(struct.pack("<i", n))
        for name, t in G:
            t = np.concatenate([t, np.array(new[name], np.float32).reshape(-1, 9)]) if new.get(name) else t; q = name.encode(); f.write(struct.pack("<B", len(q)) + q + struct.pack("<i", len(t)) + t.astype(np.float32).tobytes())
        f.write(d[p:])
    os.replace(W + "/ground.bin.n", W + "/ground.bin")
    print("ground: %d triangles of the campus out, %d in; %.2f m2 without a neighbour; heights of %d corners from the old ground, %d from the plan" % (gone, sum(map(len, new.values())), lost, *changed))
    F = json.load(open(W + "/features.json")); out = []
    for s in K2:
        for a, b_ in zip(s["p"], s["p"][1:]) if s["k"] != "kerb" else [(None, None)]:
            e = {k: v for k, v in s["e"].items() if k not in ("p", "w")}; e["w"] = round(float(s["w"]), 3)
            if s["k"] == "kerb": e["p"] = [[round(float(v), 3) for v in c] for c in s["p"]]; e["closed"] = bool(s.get("closed"))
            else: e["p"] = [round(float(v), 3) for v in (*a, *b_)]
            out.append(e)
    # grates, drains, covers and bands as the layout has them; what lies beyond the campus stays
    same = lambda e: json.dumps([e["k"], e["p"], e["w"] if "w" in e else 0]); old = {same(json.loads(json.dumps(q))) for s in K2 for q in [s["e"], *s.get("more", [])]}; was = {same(e) for e in F["edging"]}
    miss = [q for q in old if q not in was]; keep = [e for e in F["edging"] if e["k"] not in ("strip", "slab", "kerb") or not LineString(e["p"] if e["k"] == "kerb" else [e["p"][:2], e["p"][2:]]).intersects(box(*area).buffer(4))]; IRON = ("grate", "drain", "cover", "slot", "band", "joint"); keep = [e for e in keep if not (e["k"] in IRON and box(*area).contains(Point(e["p"][:2])))] + [json.loads(json.dumps(e)) for e in C.EDGING if e["k"] in IRON and box(*area).contains(Point(e["p"][:2]))]; F["edging"] = keep + out
    here = {json.dumps([[round(float(c), 2) for c in q] for q in w["p"]]) for w in C.WALLS}; F["walls"] = [w for w in F["walls"] if json.dumps([[round(float(c), 2) for c in q] for q in w["p"]]) in here or not box(*area).contains(Point(w["p"][0]))]      # a wall the layout has struck out
    has = {json.dumps([[round(float(c), 2) for c in q] for q in w["p"]]) for w in F["walls"]}; new = [json.loads(json.dumps(w)) for w in C.WALLS if box(*area).contains(Point(w["p"][0])) and json.dumps([[round(float(c), 2) for c in q] for q in w["p"]]) not in has]; F["walls"] += new; print("walls: %d new or moved" % len(new), [[round(float(c), 1) for c in w["p"][0]] for w in new])
    F["hedges"] = json.loads(json.dumps(C.HEDGES))      # the beds move with the layout, so must what grows on their edge
    raised(F["edging"])
    json.dump(F, open(W + "/features.json.n", "w"), separators=(",", ":")); os.replace(W + "/features.json.n", W + "/features.json"); print("edging: %d kept as they were, %d from the plan" % (len(keep), len(out)))
RAISED = [(-81.46, -165), (79.1, -170), (73.894, -250)]      # kerbs before a lawn that lies higher than they do: the stone reaches up to the turf (area_edging.cpp, toBed). Named by a place on their line, so that laying anew never loses them: before Pulitzer and Furnald, by John Jay, between John Jay and Butler
def raised(E):
    for q in RAISED:
        n = [e for e in E if e["k"] == "kerb" and LineString(e["p"] + e["p"][:1] * bool(e.get("closed"))).distance(Point(q)) < .1]
        for e in n: e["bed"] = True
        if not n: print("FAULT raised lawn without its kerb", q)
if __name__ == "__main__":
    v = sys.argv; area = [float(q) for q in v[v.index("--area") + 1:v.index("--area") + 5]] if "--area" in v else [-126, -264, 120, 204]; log = []; C, a, b, n = plan(area, log); wa, wb = [], []
    for t, c, w in (("before", a, wa), ("after", b, wb)): print("%-7s" % t, count(by_material(c), area, w), "| planting", {k: v for k, v in count(by_material(c), area, w, True).items() if k in ("jogs", "stubs", "slants")}, "holes %d, twice %.3f m2" % holes(c, area))
    for q in BAD: print("FAULT", *q)
    for q in sorted(WIDTH, key=lambda q: -q[0]): print("width %5.1f m %-5s %.2f -> %.2f" % q[:4], [[round(float(v), 1) for v in c] for c in (q[4][0], q[4][-1])])
    print("scraps given to a neighbour:", n); log.sort(key=lambda q: -q[0]); print("moved: >5 cm %d, >15 cm %d, >25 cm %d of %d edges" % (*[sum(q[0] > l for q in log) for l in (.05, .15, .25)], len(log)))
    # every place that is left stands in paving_kept.json with its reason; a new one is a fault of the plan
    F = os.path.join(HERE, "paving_kept.json"); kept = json.load(open(F)) if os.path.exists(F) else []; ENDS = ("open", "short", "half", "under", "over", "sliver"); theirs = [q for q in kept if q[3] in ENDS]; kept = [q for q in kept if q[3] not in ENDS]; new = []; places = []      # what tools/ends_check.py keeps stands in the same file
    for x, y, k, m, _ in wb:
        if any(abs(x - q[0]) < .6 and abs(y - q[1]) < .6 for q in places): continue
        places.append((round(float(x), 1), round(float(y), 1)))
        if not any(abs(x - q[0]) < .8 and abs(y - q[1]) < .8 for q in kept): new.append((round(float(x), 1), round(float(y), 1), k, m))
    print("places left %d, of them known and kept %d, new: %s" % (len(places), len(places) - len(new), new))
    if "--keep" in v:
        ST = [box(*s["r"]) for s in C.STAIRS]; K2 = [(s, g) for m, s, g in b if m in ("kerb", "strip")]; out = []
        for x, y in places:
            p = Point(x, y); w = [s["w"] for s, g in K2 if g.distance(p) < .06]; near = [q for q in wb if abs(x - q[0]) < .6 and abs(y - q[1]) < .6]; size = max(q[4] for q in near)
            why = "not checked; a step begins or ends here" if any(q.distance(p) < .45 for q in ST) else "two courses of different width meet, each as measured by hand" if len(w) > 1 and max(w) - min(w) > EVEN else "not checked; panels of the northwest plaza" if y > 118 and -45 < x < 55 else "not checked"
            out.append([x, y, next((q[2] for q in kept if q[2] != "not checked" and abs(x - q[0]) < .8 and abs(y - q[1]) < .8), why)] + [near[0][2], near[0][3], round(size, 2)])
        open(F, "w").write("[\n" + ",\n".join(json.dumps(q) for q in sorted(out + theirs)) + "\n]\n")
    if "--plan" in v:
        import cv2
        o = v[v.index("--plan") + 1]; ppm = float(v[v.index("--plan") + 2]) if len(v) > v.index("--plan") + 2 and v[v.index("--plan") + 2][0].isdigit() else 14; q = [draw(c, area, ppm, w) for c, w in ((a, wa), (b, wb))]; cv2.imwrite(o, np.hstack([q[0], np.full((q[0].shape[0], 12, 3), 255, np.uint8), q[1]]) if area[2] - area[0] < 1.4 * (area[3] - area[1]) else np.vstack([q[0], np.full((12, q[0].shape[1], 3), 255, np.uint8), q[1]]), [1, 88])
    if "--write" in v and not BAD: write(C, b, *LAST, area)
    if BAD or new and "--keep" not in v and "--area" not in v: sys.exit("ground changed where nothing asked for it" if BAD else "new places")
