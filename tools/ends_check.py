#!/usr/bin/env python3
"""Ends of all flat stones of the campus: what does every divider, band and course run into? python3 tools/ends_check.py [--list] [folder of ground.bin and features.json]

Reads what the program itself reads (assets/world/ground.bin and features.json), not the plan, so it sees what is really laid. Brick borders have a check of their own: tools/paving_check.cpp, "runs".
For each end of a stone strip the ground just beyond is looked at, across its whole width:
  allowed      kerb, step, wall, bed, or the edge of the paving; another stone, its whole width against it (T, corner); the same stone going on
  open         stops in the middle of a field: the same paving beyond and on both sides, no stone within REACH in front
  short        stops up to REACH before the next stone, kerb or wall
  half         only part of its width meets the stone or kerb in front (a corner or a T out of line)
  under        passes under a kerb and comes out behind it
  over         two side by side over each other, or a scrap left where two cross
and of the low kerbs:
  gap          two kerbs end less than a metre from each other, soil behind both, and do not touch, nor does a third one lie between them
  inside       runs through a bed, soil on both sides
and of the fields between: sliver, narrower than 7 cm (a third of a brick)
Places that are meant so (seen in film) stand in tools/paving_kept.json: [x, y, why, kind, "", 0]."""
import sys, os, json, math, collections, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paving import load
REACH, AREA = .60, box(-126, -264, 120, 204)
FIELD = {"brick", "hex", "concrete", "aggregate", "greywalk", "courtslab", "plazabrick", "chapelwalk", "panel", "bluestone", "flagstone", "deckbrick", "pupinpav", "plaza", "sidewalk", "yard", "road", "sett", "platex", "platey", "deckew"}
STONE = {"palestone", "limestone", "granite", "pinkgranite", "bandx", "bandy", "bandr", "courtbrick"}

SOIL = {"lawn", "ivy", "mulch", "leafbed", "litter", "bedsoil", "gravel"}
def normal(l, s, d):      # across the line at s (0 to 1), d long
    a, b = (l.interpolate(min(max(s * l.length + o, 0), l.length)) for o in (-.02, .02)); u, v = b.x - a.x, b.y - a.y; q = math.hypot(u, v) or 1; return -v / q * d, u / q * d
def strip(e): p, w = e["p"], e["w"]; return LineString([p[:2], p[2:]]).buffer(w / 2, cap_style=2)
def side(p, q, w, o):      # band of width w on the left of p, q, o out
    d = np.subtract(q, p); d = d / max(np.hypot(*d), 1e-9); n = np.array([-d[1], d[0]]); return d, n
def read(W):
    F = json.load(open(W + "/features.json")); G = {k: np.asarray(t, float) for k, t in load(W + "/ground.bin").items() if len(t)}; L = {}
    for k, t in G.items():
        x, y = t[..., 0], t[..., 1]; t = t[(x.max(1) > -126) & (x.min(1) < 120) & (y.max(1) > -264) & (y.min(1) < 204)]
        if len(t): L[k] = shapely.union_all(shapely.polygons(t[..., :2]), grid_size=.001)
    return F, L
def houses(W):      # outlines of the buildings on the campus: all their roofs from above
    d = open(W + "/buildings.bin", "rb").read(); n = struct.unpack_from("<i", d, 0)[0]; p = 4; out = []
    for _ in range(n):
        cx, cy = struct.unpack_from("<ff", d, p + 20); z0 = struct.unpack_from("<f", d, p + 12)[0]; p += 28
        for k in range(4): p += 1 + d[p]
        m = struct.unpack_from("<i", d, p)[0]; p += 4; near = -200 < cx < 200 and -330 < cy < 270
        for i in range(m):
            t, q = d[p], d[p + 1]; p += 2
            if near and chr(t) == "R" and q > 2:
                a = np.frombuffer(d, "<i2", q * 3, p).reshape(-1, 3) / 100 + [cx, cy, z0]; g = Polygon(a[:, :2])
                if g.area > 2: out.append(shapely.make_valid(g).buffer(.02))
            p += q * 6
    return unary_union(out)
def main():
    a = [v for v in sys.argv[1:] if v[0] != "-"]; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = a[0] if a else root + "/assets/world"; F, L = read(W)
    E = [e for e in F["edging"] if e["k"] == "strip" and AREA.contains(Point(e["p"][:2])) and e["w"] > .1]; S = [strip(e) for e in E]; K = []
    for e in F["edging"]:
        if e["k"] == "kerb":
            p = e["p"] + (e["p"][:1] if e.get("closed") else []); K.append(LineString(p).buffer(e["w"], cap_style=2, join_style=2, single_sided=True))
    kerb = unary_union([k for k in K if k.intersects(AREA)]); steps = unary_union([box(*s["r"]) for s in F["stairs"]] + [LineString(w["p"]).buffer(w["t"] / 2, cap_style=2) for w in F["walls"]] + [LineString(w["p"] if "p" in w else w).buffer(.2) for w in F["retaining"] if isinstance(w, dict) and "p" in w])
    paved = unary_union([g for k, g in L.items() if k in FIELD]); stone = unary_union([g for k, g in L.items() if k in STONE] + S); house = houses(root + "/assets/world"); steps = unary_union([steps, house.buffer(.35)]); tree = shapely.STRtree(S); hard = unary_union([stone, kerb, steps]); void = AREA.difference(unary_union([paved, stone] + [g for k, g in L.items() if k not in FIELD and k not in STONE]))
    kept = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paving_kept.json"))); kept = [(k[0], k[1], .5, k[3]) for k in kept if k[3] in ("open", "short", "half", "under", "over", "sliver", "gap", "inside")]; n = collections.Counter(); out = []
    def say(kind, x, y, note=""):
        if any(math.dist((x, y), k[:2]) < k[2] and k[3] in (kind, "*") for k in kept): n["kept " + kind] += 1; return
        n[kind] += 1; out.append((kind, round(x, 2), round(y, 2), note))
    for i, e in enumerate(E):
        p, w = e["p"], e["w"]; q = [np.array(p[:2], float), np.array(p[2:], float)]
        if math.dist(*q) < .05: continue
        rest = unary_union([S[j] for j in tree.query(S[i].buffer(1)) if j != i]) if len(S) > 1 else Polygon()
        for k in (0, 1):
            P = q[k]; d = P - q[1 - k]; d = d / np.hypot(*d); m = np.array([-d[1], d[0]]); f = lambda u, v, s, t: Polygon([tuple(P + d * u + m * s), tuple(P + d * v + m * s), tuple(P + d * v + m * t), tuple(P + d * u + m * t)])
            B = f(.005, .045, -w / 2 + .004, w / 2 - .004); A = B.area; inner = f(-.12, -.005, -w / 2 + .02, w / 2 - .02)
            if inner.intersection(kerb).area / inner.area > .25: n["meets kerb or step"] += 1; continue      # its stones are cut at the kerb
            z = [g for g in shapely.get_parts(S[i].difference(kerb)) if g.area > 1e-4]
            if len(z) > 1:
                g = min(z, key=lambda g: g.distance(Point(P)))
                if g.area < w * .5: say("under", *P, "%.0f cm come out behind the kerb" % (100 * g.area / w)); continue
            other = B.intersection(rest).area / A; hk = B.intersection(unary_union([kerb, steps])).area / A; pv = B.intersection(paved.difference(kerb).difference(rest).difference(steps)).area / A; st = B.intersection(stone.difference(rest)).area / A
            if pv < .06: n["meets " + ("stone" if other + st > .5 else "kerb or step" if hk > .5 else "bed or edge")] += 1; continue
            if pv < .94: say("half", *P, "%.0f cm of %.0f open" % (pv * w * 100, w * 100)); continue
            # the corner of a frame: another stone comes in from the side and its outer edge is in line with this end
            if any(f(-min(w, .3), -.01, *o).intersection(stone.difference(S[i])).area > .6 * (min(w, .3) - .01) * .03 for o in ((w / 2 + .003, w / 2 + .033), (-w / 2 - .033, -w / 2 - .003))) and all(f(.02, .06, *o).intersection(stone).area < 2e-4 for o in ((w / 2 + .003, w / 2 + .033), (-w / 2 - .033, -w / 2 - .003))): n["corner of a frame"] += 1; continue
            if math.dist(*q) < 1.6 * max(w, .6): n["single slab"] += 1; continue
            R = f(.045, REACH, -w / 2 + .004, w / 2 - .004).intersection(unary_union([hard.difference(S[i]), void, *[g for k_, g in L.items() if k_ not in FIELD and k_ not in STONE]]))
            if R.area > .02 * w: say("short", *P, "%.0f cm" % (100 * R.distance(LineString([tuple(P - m * w / 2), tuple(P + m * w / 2)])))); continue
            say("open", *P, "%.1f m long, %.2f wide" % (math.dist(*q), w))
    for i in range(len(S)):
        for j in tree.query(S[i]):
            if j > i:
                x = S[i].intersection(S[j])      # the later stone is cut at the earlier one: a crossing is well, two side by side are not, nor a scrap that is left over
                if x.area < .004: continue
                u, v = (np.subtract(E[t]["p"][2:], E[t]["p"][:2]) for t in (i, j)); c = abs(np.dot(u, v)) / np.hypot(*u) / np.hypot(*v); r = [g for t in (S[i].difference(S[j]), S[j].difference(S[i])) for g in shapely.get_parts(t) if g.area > 1e-4 and 2 * g.area / g.length < .05 and g.area < .1]
                if c > .94 and x.area / max(x.length / 2, .01) > .02: say("over", x.centroid.x, x.centroid.y, "side by side, %.0f cm2" % (x.area * 1e4))
                elif len(r) and (S[i].difference(S[j]).geom_type == "MultiPolygon" or S[j].difference(S[i]).geom_type == "MultiPolygon"): say("over", x.centroid.x, x.centroid.y, "a scrap of %.0f cm2 left" % (min(g.area for g in r) * 1e4))
    for k, g in L.items():
        if k not in ("brick", "hex", "concrete", "aggregate", "greywalk", "plazabrick"): continue
        for h in shapely.get_parts(g.difference(unary_union(S)).difference(kerb).difference(steps).difference(house.buffer(.45))):      # the last centimetres before a house lie under its foot
            if h.geom_type != "Polygon": continue
            r = h.difference(h.buffer(-.035, join_style=2).buffer(.0352, join_style=2))
            for t in shapely.get_parts(r):
                if t.geom_type == "Polygon" and t.area > .003 and t.length / 2 > .15 and t.distance(house) > .47: c = t.representative_point(); say("sliver", c.x, c.y, "%s %.1f x %.0f cm" % (k, 200 * t.area / t.length, 50 * t.length))
    soil = unary_union([g for k, g in L.items() if k in SOIL]).buffer(.02).buffer(-.02); Q = [(e["p"] + e["p"][:1] if e.get("closed") else e["p"], e["w"]) for e in F["edging"] if e["k"] == "kerb"] + [(w["p"], w["t"]) for w in F["walls"] if w["h"] <= .125]
    flights = unary_union([box(*s["r"]) for s in F["stairs"]]); Q = [(LineString(p), w) for p, w in Q if len(p) > 1 and AREA.contains(Point(p[0]))]; body = [l.buffer(w / 2 + .01, cap_style=2, join_style=2) for l, w in Q]; tips = [(i, l.coords[k]) for i, (l, w) in enumerate(Q) if not l.is_ring for k in (0, -1)]
    for a, (i, u) in enumerate(tips):
        for j, v in tips[:a]:
            if i == j or not .03 < math.dist(u, v) < 1.2: continue
            l = LineString([u, v])
            if l.distance(flights) > .3 and body[i].distance(body[j]) > .10 and not any(k not in (i, j) and l.difference(b).length < .10 for k, b in enumerate(body)) and all(l.interpolate(k / 4, normalized=True).distance(soil) < .12 for k in range(5)): say("gap", (u[0] + v[0]) / 2, (u[1] + v[1]) / 2, "%.0f cm between two kerbs" % (100 * body[i].distance(body[j])))
    for l, w in Q:
        m = max(4, int(l.length / .25)); c = [l.interpolate((k + .5) / m, normalized=True) for k in range(m)]; o = [all(q.within(soil) for q in (Point(p.x + s * dx, p.y + s * dy) for s in (1, -1))) for p, dx, dy in ((p, *normal(l, (k + .5) / m, w + .12)) for k, p in enumerate(c))]
        if sum(o) > .6 * m: say("inside", c[m // 2].x, c[m // 2].y, "%.1f m of kerb with soil on both sides" % l.length)
    print("%d strips, %d ends: " % (len(E), 2 * len(E)) + ", ".join("%s %d" % v for v in sorted(n.items())))
    if "--list" in sys.argv:
        for v in sorted(out): print("%-7s %8.2f %8.2f  %s" % v)
    return out
if __name__ == "__main__": main()
