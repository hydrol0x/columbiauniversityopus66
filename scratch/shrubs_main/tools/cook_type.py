#!/usr/bin/env python3
"""Typefaces for signs and inscriptions, cut into triangles once so that the program can set any text (src/lettering.cpp).
  python3 tools/cook_type.py [fonts folder] [assets/type/type.bin]
Every glyph is stored three times, with the height of a capital H as the unit: fine outline (faces and edges), coarse outline for the distance, and a V-shaped cut whose
inner points lie on the ridge of the letter and carry its depth (each face with the direction it slopes in), for carved inscriptions. Needs fontTools, shapely, scipy, mapbox_earcut."""
import os, struct, sys, zlib
import numpy as np, mapbox_earcut as ear
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from scipy.spatial import Delaunay
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools/fonts"); OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "assets/type/type.bin")
FACES = ["Cinzel-SemiBold.ttf", "Overpass-Bold.woff2", "Arimo-SemiBold.woff2", "Montserrat-ExtraBold.woff2", "Montserrat-Light.woff2", "Cabin-Regular.woff2", "Cabin-Bold.woff2", "EBGaramond-Medium.woff2"]   # the order is that of enum Face in lettering.h
CHARS = "".join(map(chr, range(33, 127))) + "’‘“”–—·é"

def flat(p0, seg, tol):                                              # one curve to points, start excluded
    P = np.array([p0] + list(seg), float); n = max(1, int(np.ceil(np.sqrt(np.abs(np.diff(P, 2, axis=0)).sum(1).max() / (4 if len(P) == 3 else 2) / tol)))) if len(P) > 2 else 1; t = np.linspace(0, 1, n + 1)[1:, None]
    return P[1:] if len(P) == 2 else (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2] if len(P) == 3 else (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
def shape(gs, name, k, tol):
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen); C, c = [], []
    for op, a in pen.value:
        a = [None if q is None else (q[0] * k, q[1] * k) for q in a]
        if op == "moveTo": c = [np.array(a[0])]
        elif op == "lineTo": c.append(np.array(a[0]))
        elif op == "curveTo": c += list(flat(c[-1], a, tol))
        elif op == "qCurveTo":
            if a[-1] is None: q = a[:-1]; s = (np.array(q[-1]) + q[0]) / 2; c = [s]; a = q + [tuple(s)]
            for i in range(len(a) - 1): e = a[-1] if i == len(a) - 2 else tuple((np.array(a[i]) + a[i + 1]) / 2); c += list(flat(c[-1], [a[i], e], tol))
        elif op in ("closePath", "endPath") and len(c) > 2: C.append(np.array(c)); c = []
    if not C: return None
    area = [np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) for q in C]; s = np.sign(area[int(np.argmax(np.abs(area)))])
    solid = unary_union([Polygon(q).buffer(0) for q, a in zip(C, area) if a * s > 0]); hole = [Polygon(q).buffer(0) for q, a in zip(C, area) if a * s < 0]; g = solid.difference(unary_union(hole)) if hole else solid
    return g.simplify(tol * .5)
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-5]
def rings(p): return [np.array(r.coords)[:-1] for r in [p.exterior] + list(p.interiors)]
def faces(g):
    V, T, E = [], [], []; n = 0
    for p in polys(g):
        p = p if p.exterior.is_ccw else Polygon(p.exterior.coords[::-1], [r.coords for r in p.interiors]); R = [q if (i == 0) == (np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0) else q[::-1] for i, q in enumerate(rings(p))]; v = np.concatenate(R); t = ear.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3).astype(int)
        cr = np.cross(np.c_[v[t[:, 1]] - v[t[:, 0]], np.zeros(len(t))], np.c_[v[t[:, 2]] - v[t[:, 0]], np.zeros(len(t))])[:, 2]; t[cr < 0] = t[cr < 0][:, ::-1]; V.append(v); T.append(t + n); m = n
        for r in R: E += [(m + i, m + (i + 1) % len(r)) for i in range(len(r))]; m += len(r)
        n += len(v)
    return np.concatenate(V), np.concatenate(T), np.array(E)
def groove(g, step=.075):
    V, T, D = [], [], []; n = 0
    for p in polys(g):
        B = []
        for r in rings(p):
            for a, b in zip(r, np.roll(r, -1, 0)): m = max(1, int(np.ceil(np.hypot(*(b - a)) / step))); B += [a + (b - a) * i / m for i in range(m)]
        B = np.array(B); d = Delaunay(B); M = []
        for s in d.simplices:
            a, b, c = B[s]; q = 2 * np.cross(np.r_[b - a, 0], np.r_[c - a, 0])[2]
            if abs(q) < 1e-9: continue
            u, w = b - a, c - a; o = a + np.array([w[1] * (u @ u) - u[1] * (w @ w), u[0] * (w @ w) - w[0] * (u @ u)]) / q
            if p.contains(Point(o)): M.append((p.boundary.distance(Point(o)), *o))
        M.sort(reverse=True); K = []
        for h, x, y in M:
            if h > .02 and all((x - k[1]) ** 2 + (y - k[2]) ** 2 > min(.05, max(.03, h * .8)) ** 2 for k in K): K.append((h, x, y))
        P = np.concatenate([B, np.array([(x, y) for _, x, y in K]).reshape(-1, 2)]); H = np.r_[np.zeros(len(B)), [k[0] for k in K]]; t = Delaunay(P).simplices; e = p.buffer(1e-4); t = np.array([s for s in t if e.contains(Point(P[s].mean(0)))]).reshape(-1, 3)
        cr = np.cross(np.c_[P[t[:, 1]] - P[t[:, 0]], np.zeros(len(t))], np.c_[P[t[:, 2]] - P[t[:, 0]], np.zeros(len(t))])[:, 2]; t = t[np.abs(cr) > 1e-7]; cr = cr[np.abs(cr) > 1e-7]; t[cr < 0] = t[cr < 0][:, ::-1]
        V.append(np.c_[P, H]); T.append(t + n); n += len(P)
        for s in t: c = Point(P[s].mean(0)); q = p.boundary.interpolate(p.boundary.project(c)); w = np.array([q.x - c.x, q.y - c.y]); D.append(w / max(np.hypot(*w), 1e-6))      # towards the nearest edge: the slope of the cut
    return np.concatenate(V), np.concatenate(T), np.array(D)
def kerning(f, names):
    out = {}; inv = {}; [inv.setdefault(n, []).append(c) for c, n in names.items()]
    if "GPOS" not in f: return out
    t = f["GPOS"].table; ids = {i for r in t.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex}
    for i in sorted(ids):
        for s in t.LookupList.Lookup[i].SubTable:
            s = getattr(s, "ExtSubTable", s)
            if s.LookupType != 2: continue
            cov = [g for g in s.Coverage.glyphs]
            if s.Format == 1:
                for g, ps in zip(cov, s.PairSet):
                    for r in ps.PairValueRecord:
                        for a in inv.get(g, []):
                            for b in inv.get(r.SecondGlyph, []): out.setdefault((a, b), (r.Value1.XAdvance if r.Value1 and hasattr(r.Value1, "XAdvance") else 0))
            else:
                c1, c2 = s.ClassDef1.classDefs, s.ClassDef2.classDefs; cs = set(cov)
                for g in inv:
                    if g not in cs: continue
                    rec = s.Class1Record[c1.get(g, 0)].Class2Record
                    for h in inv:
                        v = rec[c2.get(h, 0)].Value1; v = getattr(v, "XAdvance", 0) if v else 0
                        for a in inv[g]:
                            for b in inv[h]: out.setdefault((a, b), v)
    return {k: v for k, v in out.items() if v}
if __name__ == "__main__":
    body = struct.pack("<I", len(FACES)); total = 0
    for fn in FACES:
        f = TTFont(os.path.join(SRC, fn)); gs = f.getGlyphSet(); cm = f.getBestCmap(); names = {c: cm[ord(c)] for c in CHARS if ord(c) in cm}; H = gs[cm[ord("H")]]; from fontTools.pens.boundsPen import BoundsPen; bp = BoundsPen(gs); H.draw(bp); cap = bp.bounds[3]; k = 1 / cap
        kern = kerning(f, names); body += struct.pack("<fII", gs[cm[32]].width * k, len(names), len(kern))
        for (a, b), v in sorted(kern.items()): body += struct.pack("<HHf", ord(a), ord(b), v * k)
        for c, n in names.items():
            g = shape(gs, n, k, .0035); lo = shape(gs, n, k, .03); v, t, e = faces(g); lv, lt, _ = faces(lo if lo is not None and polys(lo) else g); gv, gt, gd = groove(g) if fn.startswith("Cinzel") else (np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 2)))
            q = lambda x: np.round(np.asarray(x) * 8192).astype("<i2").tobytes(); u = lambda x: np.asarray(x).astype("<u2").tobytes()
            body += struct.pack("<Hf7H", ord(c), gs[n].width * k, len(v), len(t), len(e), len(lv), len(lt), len(gv), len(gt)) + q(v) + u(t) + u(e) + q(lv) + u(lt) + q(gv) + u(gt) + q(gd); total += len(t)
            if abs(sum(abs(np.cross(np.r_[gv[b][:2] - gv[a][:2], 0], np.r_[gv[d][:2] - gv[a][:2], 0])[2]) / 2 for a, b, d in gt) - g.area) > .02 * g.area and len(gt): print("cut", c, "misses area")
        print(fn, len(names), "glyphs", len(kern), "pairs")
    os.makedirs(os.path.dirname(OUT), exist_ok=True); body += b"\0" * (len(body) % 2); a = np.frombuffer(body, np.uint8).reshape(-1, 2); d = np.diff(a.astype(np.int16), axis=0, prepend=np.zeros((1, 2), np.int16)).astype(np.uint8)   # the packing that packRead() undoes
    open(OUT, "wb").write(struct.pack("<II", len(body), 2) + zlib.compress(d.T.tobytes(), 9)); print(OUT, len(body) // 1024, "KB raw", os.path.getsize(OUT) // 1024, "KB")
