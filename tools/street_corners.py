#!/usr/bin/env python3
"""Look for faults where the streets of one cook meet those of another, and at every corner of a pavement.

  NOMEND=1 GROUNDDUMP=FILE ./build/morningside --walk tests/walks.txt ; street_corners.py FILE [x0 y0 x1 y1] [--mend assets/world/mend.bin]
--mend writes a patch for every hole, of the surface it touches along most of its rim and at that surface's height; src/world.cpp adds them to the ground.
Patches already in that file are laid in first and kept: delete it after a new cook, then run this twice, and a third time to see what is left.
Last, once, with --mend FILE --zip: closes the hairlines where a corner lies in the middle of a neighbour's edge.
Lists   hole   ground covered by nothing, enclosed by streets, wider than 4 mm
        thick  a kerb broader than a kerb is: two that overlap, or a spike at a corner
        bare   pavement that stands higher than the road beside it with no kerb between
        step   one surface that jumps between two neighbouring triangles
"""
import os, sys, struct, numpy as np, shapely
import earcut
from shapely import STRtree
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
def load(f):
    d = open(f, "rb").read(); o = 0; G = {}
    while o < len(d):
        e = d.index(b"\n", o); nm, n = d[o:e].decode().rsplit(" ", 1); n = int(n); o = e + 1; G[nm] = np.frombuffer(d, np.float32, n * 9, o).reshape(-1, 3, 3).astype(float); o += n * 36
    return G
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]
def flat(T): P = shapely.polygons(T[..., :2]); return shapely.union_all(P[shapely.area(P) > 1e-7], grid_size=1e-3)
def main():
    G = load(sys.argv[1]); a = sys.argv[2:]; mend = a.pop(a.index("--mend") + 1) if "--mend" in a else None; a = [q for q in a if q not in ("--mend", "--zip")]; M = {}; B = [float(q) for q in a[:4]] or [-420, -760, 420, 720]; out = []
    if mend and os.path.exists(mend):
        d = open(mend, "rb").read(); n, = struct.unpack_from("<i", d); o = 4
        for _ in range(n): e = o + 1 + d[o]; k = d[o + 1:e].decode(); c, = struct.unpack_from("<i", d, e); o = e + 4 + c * 36; q = np.frombuffer(d, np.float32, c * 9, e + 4).reshape(-1, 3, 3).astype(float); M[k] = q.tolist(); G[k] = np.concatenate([G[k], q]) if k in G else q
    if mend and "--zip" in sys.argv: zipper(G, M); write(mend, M); return
    street = [k for k in ("road", "curb", "sidewalk", "rp_mstrip", "rp_mlip", "median") if k in G]
    for i in range(int(B[0] // 60), int(B[2] // 60) + 1):
        for j in range(int(B[1] // 60), int(B[3] // 60) + 1):
            b = np.array([i * 60 - 12, j * 60 - 12, i * 60 + 72, j * 60 + 72.]); own = box(*(b + [12, 12, -12, -12])); T = {}
            for k, t in G.items():
                lo, hi = t[..., :2].min(1), t[..., :2].max(1); m = (hi[:, 0] > b[0]) & (lo[:, 0] < b[2]) & (hi[:, 1] > b[1]) & (lo[:, 1] < b[3]); T[k] = t[m]
            S = {k: flat(T[k]) for k in street if len(T[k])}
            if "road" not in S and "sidewalk" not in S: continue
            U = shapely.union_all([flat(t) for t in T.values() if len(t)], grid_size=1e-3); st = shapely.union_all(list(S.values()))
            for p in polys(U):
                for r in p.interiors:
                    q = Polygon(r); c = q.representative_point()
                    if q.area < 3 and own.contains(c) and st.distance(q) < .01 and not q.buffer(-.002).is_empty: out.append(("hole", c.x, c.y, q.area)); mend and patch(M, T, q)
            if "curb" in S:
                for p in polys(S["curb"].buffer(-.125)):
                    c = p.representative_point()
                    if own.contains(c): out.append(("thick", c.x, c.y, p.buffer(.125).area))
            if "road" in S and "sidewalk" in S:
                near = S["road"].buffer(.02).intersection(S["sidewalk"].buffer(.02))
                if "curb" in S: near = near.difference(S["curb"].buffer(.05))
                for p in polys(near.buffer(0)):
                    c = p.representative_point(); L = p.length / 2
                    if L > .15 and own.contains(c):
                        z = [height(T[k], c.x, c.y) for k in ("road", "sidewalk")]
                        if z[0] is not None and z[1] is not None and abs(z[1] - z[0]) > .04: out.append(("bare", c.x, c.y, L))
            for k in street:                                                  # edges that belong to one triangle only, against each other
                t = T[k]
                if not len(t): continue
                a, c = t.reshape(-1, 3), t[:, [1, 2, 0]].reshape(-1, 3); q = lambda v: np.round(v[:, :2] * 500).astype(np.int64); A, C = q(a), q(c); key = {}
                for e in range(len(a)):
                    s = tuple(sorted((tuple(A[e]), tuple(C[e])))); key.setdefault(s, []).append(e)
                op = [e[0] for e in key.values() if len(e) == 1]
                if len(op) < 2: continue
                L = shapely.linestrings(np.stack([a[op][:, :2], c[op][:, :2]], 1)); tr = STRtree(L); P = np.concatenate([a[op], c[op]]); pt = shapely.points(P[:, :2]); ii, kk = tr.query(pt, "dwithin", .003)
                E0, E1 = a[op][kk], c[op][kk]; d = E1 - E0; l2 = (d[:, :2] ** 2).sum(1); u = np.clip(((P[ii] - E0)[:, :2] * d[:, :2]).sum(1) / np.maximum(l2, 1e-9), 0, 1); dz = np.abs(E0[:, 2] + d[:, 2] * u - P[ii][:, 2])
                w = np.nonzero((dz > .006) & (dz < .5))[0]; seen = set()
                for e in w:
                    x, y = P[ii[e]][:2]; s = (round(x), round(y))
                    if s in seen or not own.contains(shapely.Point(x, y)): continue
                    seen.add(s); out.append(("step", x, y, dz[e]))
    if mend:
        write(mend, M)
    for q in sorted(out, key=lambda q: (q[0], -q[3])): print("%-6s %8.2f %8.2f %7.3f" % q)
    print(len(out), "faults:", ", ".join("%d %s" % (sum(q[0] == k for q in out), k) for k in ("hole", "thick", "bare", "step")))
def write(mend, M):
    with open(mend, "wb") as f:
        f.write(struct.pack("<i", len(M)))
        for k, t in M.items(): f.write(bytes([len(k)]) + k.encode() + struct.pack("<i", len(t)) + np.array(t, np.float32).tobytes())
    print("mended with", {k: len(t) for k, t in M.items()})
def patch(M, T, hole, last=False):
    best = None; broad = not hole.buffer(-.07).is_empty; rim = hole.exterior.buffer(.004)
    for k, t in T.items():
        if not len(t) or (k.startswith("rp_") and not last) or k in ("paint", "crosswalk") or (k == "curb" and broad and not last): continue                       # the parks draw their own surfaces: only their height is of use
        lo, hi = t[..., :2].min(1), t[..., :2].max(1); b = hole.bounds; n = t[(hi[:, 0] > b[0] - .01) & (lo[:, 0] < b[2] + .01) & (hi[:, 1] > b[1] - .01) & (lo[:, 1] < b[3] + .01)]
        if len(n):
            P = shapely.polygons(n[..., :2]); n = n[shapely.area(P) > 1e-7]
            if len(n): L = shapely.area(shapely.intersection(flat(n), rim)); best = max(best or (0,), (L, k, n), key=lambda q: q[0])
    if not best or best[0] == 0: return None if last else patch(M, T, hole, True)
    _, k, n = best; k = k if not k.startswith("rp_") else "parkgrass" if any(q in k for q in ("grass", "verge", "dirt", "lawn", "isl")) else "sidewalk"; g = hole.buffer(.003, join_style=2).simplify(.0005); tr = shapely.polygons(n[..., :2])
    for p in polys(g):
        V, I = earcut.triangulate(p); V = [np.array(v[:2], float) for v in V]; Z = []
        for v in V:
            q = shapely.Point(v); m = int(np.argmin(shapely.distance(tr, q))); c = shapely.shortest_line(tr[m], q).coords[0]; z = height(n[m:m + 1], *c); Z.append(float(np.clip(n[m, :, 2].mean() if z is None else z, n[m, :, 2].min(), n[m, :, 2].max())))
        for f in I:
            if abs(turn(V[f[0]], V[f[1]], V[f[2]])) > 1e-7: M.setdefault(k, []).append([[*V[e], Z[e]] for e in (f if turn(V[f[0]], V[f[1]], V[f[2]]) > 0 else f[::-1])])
def zipper(G, M):
    """Where a corner of one triangle lies in the middle of another's edge the two are rounded apart and the sky shows through as a white hairline: a triangle without breadth, on the same three corners, closes it."""
    N = ["road", "sidewalk", "curb", "yard"]; V = np.unique(np.concatenate([G[k].reshape(-1, 3) for k in N if k in G]), axis=0); pt = shapely.points(V[:, :2]); tree = STRtree(pt); n = 0
    for k in N:
        T = G[k]; a, c = T.reshape(-1, 3), T[:, [1, 2, 0]].reshape(-1, 3); A, C = (np.round(q[:, :2] * 1000).astype(np.int64) for q in (a, c)); f = (A[:, 0] < C[:, 0]) | ((A[:, 0] == C[:, 0]) & (A[:, 1] < C[:, 1])); K = np.where(f[:, None], np.concatenate([A, C], 1), np.concatenate([C, A], 1))
        _, i, m = np.unique(K, axis=0, return_inverse=True, return_counts=True); d = c - a; l = np.hypot(d[:, 0], d[:, 1]); o = np.nonzero((m[i.ravel()] == 1) & (l > .02))[0]
        e, v = tree.query(shapely.linestrings(np.stack([a[o][:, :2], c[o][:, :2]], 1)), "dwithin", .0015); e = o[e]; u = ((V[v] - a[e])[:, :2] * d[e][:, :2]).sum(1) / l[e] ** 2; g = (u * l[e] > .004) & ((1 - u) * l[e] > .004) & (np.abs(a[e][:, 2] + d[e][:, 2] * u - V[v][:, 2]) < .03); e, v, u = e[g], v[g], u[g]; s = np.lexsort((u, e)); e, v = e[s], v[s]
        for r in np.split(np.arange(len(e)), np.nonzero(np.diff(e))[0] + 1):
            if len(r): P = [a[e[r[0]]], *V[v[r]], c[e[r[0]]]]; q = [[P[0].tolist(), P[j].tolist(), P[j + 1].tolist()] for j in range(1, len(P) - 1)]; M.setdefault(k, []).extend(q); n += len(q)
    print("zipped", n)
def turn(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def height(T, x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; A = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); A = np.where(abs(A) < 1e-9, 1e-9, A)
    v = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / A; w = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / A; m = np.minimum(np.minimum(v, w), 1 - v - w); k = int(np.argmax(m))
    return float(a[k, 2] + v[k] * (b[k, 2] - a[k, 2]) + w[k] * (c[k, 2] - a[k, 2])) if m[k] > -.3 else None
if __name__ == "__main__": main()
