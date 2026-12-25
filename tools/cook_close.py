#!/usr/bin/env python3
"""Ground of the cathedral close (Amsterdam Avenue to Morningside Drive, 110th to 113th Street) -> assets/world/close_ground.bin.
The plan was measured on the city's 2022 orthophoto, the heights are the bare earth of the city's lidar (assets/world/close_z.bin). Streets and pavements stay as they are in ground.bin;
the program (src/b_close.cpp) drops the yard of ground.bin inside this block and takes these surfaces instead. Run after a change of ground.bin: python3 tools/cook_close.py"""
import struct, sys, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from earcut import triangulate
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'world')
d = open(A + '/ground.bin', 'rb').read(); p = 4; G = {}
for _ in range(struct.unpack_from('<i', d, 0)[0]):
    L = d[p]; nm = d[p + 1:p + 1 + L].decode(); p += 1 + L; t = struct.unpack_from('<i', d, p)[0]; p += 4; G[nm] = np.frombuffer(d, '<f4', t * 9, p).reshape(-1, 3, 3); p += t * 36
def flat(nm, x0, y0, x1, y1):
    T = G.get(nm, np.zeros((0, 3, 3))); c = T.mean(1); q = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)
    P = [Polygon(t[:, :2]) for t in T[q]]; return unary_union([a.buffer(.004, join_style=2) for a in P if a.area > 1e-6]) if P else Polygon()
# ground.bin is cut into tiles of 4 m; the tiles of the close are taken out whole, so nothing has to be cut (the same test stands in closeTile() of b_close.cpp)
def tile(cx, cy): return cx > (144 if -552 < cy < -484 else 148) and -416 > cy > (-576 if cx < 290 else -552) and cx < 338 - (cy + 386) * .25
drivepave = lambda n, x, y: n == 'sidewalk' and x > 335.9 - (y + 386) * .25 and y < -386      # the pavement of Morningside Drive stays whole, also in the tiles that go
ins = lambda x, y: x > 146.45 and -583 < y < -386 and x < 345.5 - (y + 386) * .25       # inClose() of b_close.cpp: yard outside the tiles
yard = [Polygon(t[:, :2]).buffer(.004, join_style=2) for t in G['yard'] if ins(*t.mean(0)[:2]) and Polygon(t[:, :2]).area > 1e-6]
tiles = unary_union([box(i, j, i + 4, j + 4) for i in range(144, 400, 4) for j in range(-580, -380, 4) if tile(i + 2, j + 2)])
def flat(nm):
    T = G.get(nm, np.zeros((0, 3, 3))); return [Polygon(t[:, :2]).buffer(.002, join_style=2) for t in T if 140 < t[:, 0].mean() < 400 and -600 < t[:, 1].mean() < -376 and Polygon(t[:, :2]).area > 1e-6 and not tile(*(np.floor(t[:, :2].mean(0) / 4) * 4 + 2))]
pave = unary_union([Polygon(t[:, :2]).buffer(.002, join_style=2) for t in G['sidewalk'] if 330 < t[:, 0].mean() < 400 and -600 < t[:, 1].mean() < -376 and Polygon(t[:, :2]).area > 1e-6 and drivepave('sidewalk', *t.mean(0)[:2])])
# mouth of a drive that is no longer there (orthophoto 2022): b_close.cpp closes the pavement and its kerb over it
mouth = Polygon([(358.86, -472.56), (359.5, -472), (360, -471.57), (362.61, -469.29), (362.82, -469.35), (363.94, -473.73), (363.82, -474), (363.48, -474.17), (362.97, -474.48), (362.49, -474.86), (362.04, -475.27), (361.63, -475.73), (361.26, -476.21), (360.93, -476.74), (360.65, -477.30), (360.48, -477.76), (360.43, -477.89), (360.39, -478.01)])
street = unary_union([a for n in ('road', 'sidewalk', 'curb', 'median', 'parkgrass', 'parkpath') for a in flat(n)]).difference(tiles).union(pave).union(mouth)
block = Polygon([(144, -386.5), (345.6, -386.5), (394.5, -582), (394.5, -583), (144, -583)])
foot = unary_union([box(158, -459.5, 236, -401), box(236, -463, 342, -399), box(278, -537, 328, -497.5), box(324, -517, 354.5, -470), box(238, -485, 280, -450), box(164.6, -577, 215, -556), box(233, -574, 272, -553)])      # the hollow left under the old shells
area = unary_union([tiles, foot.intersection(block)] + yard).difference(street)
inner = unary_union([box(166, -450.4, 240, -410.7), box(250, -448, 312, -413.4), Point(309, -430.4).buffer(16), box(262, -482, 277, -459), box(240, -479, 247.6, -461.5), box(247.5, -475, 260, -466), box(172, -572, 211, -560), box(236, -569, 268, -561), box(279, -532, 288, -503), box(309, -531, 325, -517), box(337, -512, 346, -473)])      # inside the houses nobody sees the ground
# what no surface of the city covers here either: strips beside the old shells
kept = unary_union([street] + [Polygon(t[:, :2]).buffer(.004, join_style=2) for n, T in G.items() for t in T if 140 < t[:, 0].mean() < 400 and -600 < t[:, 1].mean() < -376 and Polygon(t[:, :2]).area > 1e-6 and not (n == 'yard' and ins(*t.mean(0)[:2])) and not tile(*(np.floor(t[:, :2].mean(0) / 4) * 4 + 2))]).difference(tiles).union(pave).union(mouth)
bare = block.buffer(2.6, join_style=2).difference(unary_union([kept, area, box(290, -583, 372, -551.9)])); bare = [g for g in (bare.geoms if hasattr(bare, 'geoms') else [bare]) if .05 < g.area < 420 and g.representative_point().x < 300 + 60 * (g.representative_point().y < -390)]
print('bare', [(round(g.area, 1), [round(q, 1) for q in g.bounds]) for g in bare if g.area > .5], file=sys.stderr); area = unary_union([area] + [g.buffer(.004, join_style=2) for g in bare])
area = area.difference(inner)
# the bank between the Cathedral School and Morningside Drive: a terrace along the school behind a wall, a path from the gate below it, a shelf under trees and the slope to the pavement
EDGE = [(400, 340.48), (405, 341.77), (420, 345.63), (440, 350.77), (460, 355.71), (485, 362.23), (500, 366.19), (520, 371.58), (548, 379.02)]
xs = lambda y: float(np.interp(-y, *zip(*EDGE)))      # inner edge of the pavement
side = Polygon([(xs(-404) - 5.5, -404), (xs(-462) - 5.5, -462), (350.4, -461.6), (347.4, -461.6), (347.5, -506.2), (354.2, -506.2), (354.2, -516.6), (354.6, -520), (354.9, -529), (352.4, -533), (352, -546), (xs(-546) + 3, -546), (xs(-404) + 3, -404)]).difference(street).buffer(0)
side = max(side.geoms, key=lambda g: g.area) if hasattr(side, 'geoms') else side; area = area.difference(side)
P = lambda *a: Polygon(a).buffer(0)
kerbside = unary_union([box(140, -484.6, 150.3, -541.8), box(140, -471, 150.3, -380), box(140, -580, 150.3, -549.3)])
drive = unary_union([
    P((140, -471), (196, -474), (222, -476), (232.5, -476.5), (237.5, -484), (239, -482.6), (258.5, -482.6), (259, -486), (279.8, -486), (279.8, -466), (293.5, -466), (293.5, -482), (300, -484.6), (326, -484.6), (328.5, -481), (334, -481), (334, -506), (329.5, -506), (329.5, -517), (354.4, -517), (356.5, -530), (352, -534), (339, -541), (330, -549.3), (140, -549.3), (140, -541.8), (262, -541.6), (266.4, -535), (265, -515), (266, -500), (262, -492.5), (240, -490.4), (212, -487.4), (170, -484.6), (140, -482.6)),
]).difference(unary_union([P((275, -497), (292, -497), (298, -491.4), (305, -488.7), (317, -490.6), (324, -496), (327.5, -505), (326.5, -519), (324, -535), (318, -541.8), (278.5, -541.6), (275, -536), (272.4, -500))]))
fc = Point(163.8, -510); plaza = unary_union([fc.buffer(14.2, 48), P((148, -505.4), (152, -504), (152, -516), (148, -514.6)), Point(187, -508).buffer(4.4, 24), P((176, -505), (187, -504), (187, -512), (176, -516))])
bowl = fc.buffer(7.1, 48)
paths = unary_union([box(150.3, -485.9, 238, -484.6).difference(plaza), P((264.6, -490), (270.6, -490), (271.4, -541.8), (265.4, -541.8)), LineString([(238.6, -484), (238.6, -541.9)]).buffer(.85, cap_style=2), LineString([(300.6, -494.4), (307.4, -505)]).buffer(.55, cap_style=2), LineString([(309, -507.4), (312, -513.6)]).buffer(.5, cap_style=2), Point(308.2, -506.4).buffer(1.5, 24), LineString([(301, -520), (301, -541.8)]).buffer(1.1, cap_style=2), LineString([(314.2, -534.5), (314.2, -541.8)]).buffer(1.2, cap_style=2), LineString([(292.5, -465), (296, -464.6), (300.5, -475), (300.5, -484.8)]).buffer(.8, cap_style=2),
    P((222.4, -470), (225.4, -470), (225.4, -476.6), (222.4, -476.6)), LineString([(272, -553), (272, -577)]).buffer(.9, cap_style=2)])
g = Point(310.4, -475.2); knot = unary_union([g.buffer(5.6, 32).difference(g.buffer(4.4, 32)), LineString([(301, -475.2), (319.8, -475.2)]).buffer(.5, cap_style=2), LineString([(310.4, -484.8), (310.4, -466)]).buffer(.5, cap_style=2)])
garden = box(301.2, -484.6, 321.4, -465); turf = box(181.4, -467.6, 228, -451.4); play = P((183, -453.4), (210.6, -453.4), (211, -467.6), (181.4, -467.6), (181.4, -462))      # green court of the school
court = unary_union([box(140, -471, 162.5, -384), P((162.5, -458.5), (166, -459.8), (180, -461.5), (180.5, -467), (164, -470.6), (162.5, -470.8)), box(232, -466.6, 262, -440), box(279, -466.4, 294, -440), box(140, -412, 260, -380), P((290, -408), (290, -380), (352, -380), (352, -478), (347.6, -481), (347.6, -470.4), (333, -462), (333, -440))])
beds = unary_union([box(148, -541.8, 262, -537.6), fc.buffer(20, 48).difference(fc.buffer(14.2, 48)).difference(P((172, -504), (192, -504), (192, -514), (172, -520))), box(164, -471.6, 236, -467.6), box(266, -497.6, 300, -490), Point(309, -497).buffer(8.5, 24).intersection(box(300, -496, 325, -488)), P((347.6, -470), (357, -470), (372, -540), (354.4, -517)), box(215, -578, 233, -549.3), box(214, -578, 276, -571.5), garden])
SHELF = box(236, -390.1, 337, -378)      # behind the flats of 113th Street the ground keeps the level of their yard; one straight wall stands along it
LAY = [('shelf', SHELF), ('sidewalk', kerbside), ('brick', plaza), ('concrete', paths), ('closedrive', drive), ('brick', knot), ('playcourt', play), ('lawn', turf), ('yard', court), ('leafbed', beds), ('lawn', block.buffer(3, join_style=2))]      # the first one wins
g0 = np.frombuffer(open(A + '/close_z.bin', 'rb').read(), '<f4', 3); zd = open(A + '/close_z.bin', 'rb').read(); W, H = struct.unpack_from('<ii', zd, 12); Z = np.frombuffer(zd, '<i2', W * H, 20).reshape(H, W) * .01
def soft(a, r):                                             # the survey is ragged in the alley between the nave and the houses of 113th Street: smoothed there
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum(); q = np.pad(a, 3 * r, mode='edge'); q = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, q); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, q)
yy = g0[1] + g0[2] * np.arange(H); m = np.clip((yy + 419) / 5, 0, 1)[:, None] * np.clip((g0[0] + g0[2] * np.arange(W) - 172) / 10, 0, 1)[None]; Z = Z * (1 - m) + soft(Z, 3) * m
m = np.clip((151 - (g0[0] + g0[2] * np.arange(W))) / 3, 0, 1)[None]; Z = Z * (1 - m) + soft(Z, 2) * m      # and the pavement of the avenue lies in an even plane
def z(x, y):
    u = min(max((x - g0[0]) / g0[2], 0), W - 1.001); v = min(max((y - g0[1]) / g0[2], 0), H - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return (Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b
out = {}; done = bowl; piece = []; st = 4.0
import shapely
for nm, a in LAY:
    a = a.intersection(area).difference(done); done = unary_union([done, a]).buffer(.0005); a = shapely.set_precision(a, .002); x0, y0, x1, y1 = a.bounds
    for i in range(int(x0 // st), int(x1 // st) + 1):
        for j in range(int(y0 // st), int(y1 // st) + 1):
            c = a.intersection(box(i * st, j * st, (i + 1) * st, (j + 1) * st)); piece += [(nm, i, j, r) for r in getattr(c, 'geoms', [c]) if r.geom_type == 'Polygon' and r.area > .004]
near = {}                                                   # every corner of a neighbour that lies on an edge becomes a corner of this piece too: no cracks where the ground is uneven
for nm, i, j, r in piece: near.setdefault((i, j), []).extend(q for g in (r.exterior, *r.interiors) for q in g.coords[:-1])
def ring(g, P):
    o = []
    for a, b in zip(g.coords[:-1], g.coords[1:]):
        a = np.array(a); d = np.array(b) - a; L = np.hypot(*d); o.append(tuple(a))
        if L < .01: continue
        t = (P - a) @ d / L; e = np.abs((P - a) @ np.array([-d[1], d[0]]) / L); k = (t > .008) & (t < L - .008) & (e < .008); m = sorted(zip(t[k], map(tuple, P[k])))
        for n, (u, q) in enumerate(m):
            if n == 0 or u - m[n - 1][0] > .008: o.append(q)
    return o
# along its rim the new ground meets the old at the old height
KEEP = np.concatenate([t[[not (tile(*(np.floor(c[:2] / 4) * 4 + 2)) or (n == 'yard' and ins(*c[:2]))) for c in t.mean(1)]] for n, t in ((n, t[(t[:, :, 0].max(1) > 140) & (t[:, :, 0].min(1) < 400) & (t[:, :, 1].max(1) > -590) & (t[:, :, 1].min(1) < -376)]) for n, t in G.items()) if len(t)]).astype(float)
KA, KB, KC = KEEP[:, 0], KEEP[:, 1], KEEP[:, 2]; KD = (KB[:, 0] - KA[:, 0]) * (KC[:, 1] - KA[:, 1]) - (KB[:, 1] - KA[:, 1]) * (KC[:, 0] - KA[:, 0]); good = np.abs(KD) > 1e-6; KA, KB, KC, KD = KA[good], KB[good], KC[good], KD[good]
memo = {}
def rim(x, y):
    q = (round(x, 3), round(y, 3))
    if q not in memo:
        u = ((KB[:, 0] - x) * (KC[:, 1] - y) - (KB[:, 1] - y) * (KC[:, 0] - x)) / KD; v = ((KC[:, 0] - x) * (KA[:, 1] - y) - (KC[:, 1] - y) * (KA[:, 0] - x)) / KD; k = np.minimum(np.minimum(u, v), 1 - u - v); m = int(np.argmax(k)); memo[q] = float(u[m] * KA[m, 2] + v[m] * KB[m, 2] + (1 - u[m] - v[m]) * KC[m, 2]) if k[m] > -.02 else None
    return memo[q]
rows = KEEP[KEEP[:, :, 1].mean(1) > -386.5].reshape(-1, 3); rows = rows[(rows[:, 0] > 232) & (rows[:, 0] < 341) & (rows[:, 1] < -382)]; fit = np.polyfit(rows[:, 0], rows[:, 2], 3); print('shelf: worst miss', round(float(np.abs(np.polyval(fit, rows[:, 0]) - rows[:, 2]).max()), 2), file=sys.stderr)
def height(nm, x, y):
    o = rim(x, y)
    if nm == 'shelf': return o if o is not None else float(np.polyval(fit, x))
    return o if o is not None and abs(o - z(x, y)) < 1.6 else z(x, y) - (.06 if nm == 'yard' and x < 166 and -459 < y < -397 else 0)
for nm, i, j, r in piece:
    P = np.array([q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in near.get((i + a, j + b), ())]); V, t = triangulate(Polygon(ring(r.exterior, P), [ring(g, P) for g in r.interiors]))
    for k in t: out.setdefault('yard' if nm == 'shelf' else nm, []).append([(V[m][0], V[m][1], height(nm, *V[m])) for m in k])
    for g in (r.exterior, *r.interiors):      # where the two differ by more than a step, a low wall holds the higher ground
        Q = ring(g, P)
        for (ax, ay), (bx, by) in zip(Q, Q[1:] + Q[:1]):
            oa, ob = rim(ax, ay), rim(bx, by)
            if nm == 'shelf' and (max(abs(ay + 390.1), abs(by + 390.1)) < .01 or max(abs(ax - 236), abs(bx - 236)) < .01 or max(abs(ax - 337), abs(bx - 337)) < .01): oa, ob = (oa if oa is not None and abs(oa - z(ax, ay)) < 1.6 else z(ax, ay)), (ob if ob is not None and abs(ob - z(bx, by)) < 1.6 else z(bx, by))
            if oa is None or ob is None or max(abs(oa - height(nm, ax, ay)), abs(ob - height(nm, bx, by))) < .1: continue
            out.setdefault('closewall', []).append([(ax, ay, min(oa, height(nm, ax, ay))), (bx, by, min(ob, height(nm, bx, by))), (.5, max(oa, height(nm, ax, ay)), max(ob, height(nm, bx, by)))])
def smooth(a): a = min(max(a, 0), 1); return a * a * (3 - 2 * a)
walk = LineString([(359, -470.6), (357, -471.8), (352.3, -478.4), (352.6, -488), (353.6, -500), (355.5, -508), (355.7, -516), (356.1, -529), (354.4, -533), (351, -536)]).buffer(1.1, join_style=1); terrace = box(347.3, -506.3, 350.7, -461.5)
def zs(x, y): q = rim(x, y); return q if q is not None else rim(xs(y) + .12, y)
pave_z = {k: zs(xs(k), k) for k in range(-546, -403)}; last = 34.6
for k in sorted(pave_z, reverse=True): last = pave_z[k] = pave_z[k] if pave_z[k] is not None else last - .06
def zpave(y): k = min(max(y, -545.9), -404.1); i = int(np.floor(k)); return pave_z[i] + (pave_z[i + 1] - pave_z[i]) * (k - i)
def bank(x, y):
    if abs(x - xs(y)) < .12 and rim(x, y) is not None: return rim(x, y)
    zp = float(np.interp(-y, [471, 478, 496, 508, 516, 524, 532, 540], [31.85, 31.7, 31.75, 32.15, 32.6, 33.1, 33.55, 33.8])); q = Point(x, y); d = xs(y) - x; foot = zpave(y)
    if y > -479:      # behind the court: one slope from its edge to the pavement, or to the path below the gate
        up = z(xs(y) - 5.5, y) if y > -461.6 else 34.65 - .9 * min(max((-y - 466.2) / 11.8, 0), 1)
        if x < 350.72 and y < -461.6: return up
        a = min(d / 4.6, walk.distance(q) / 2.6 if y < -466 else 9); return foot + (up - foot) * smooth(a) if y > -470 else zp + (up - zp) * smooth(walk.distance(q) / 2.6) * smooth((353.5 - x) / 2) + (foot - zp) * smooth(1 - d / 2)
    if x < 350.72 and y > -506.3: return 33.75
    w = float(np.interp(-y, [479, 490, 500, 516, 530, 546], [.8, 2.6, 3.6, 4.8, 6.4, 9])); h = zp + .12 * np.sin(x * 1.3 + y * .7) * min(walk.distance(q), 1)
    h += (z(x, y) - h) * smooth((-538 - y) / 7)
    return foot + (h - foot) * (1 - (1 - max(d, 0) / w) ** 1.6) if d < w else h
cells = []
for nm, a in (('concrete', walk), ('concrete', terrace), ('leafbed', side)):
    a = shapely.set_precision(a.intersection(side), .002); side = side.difference(a.buffer(.0005)); x0, y0, x1, y1 = a.bounds
    for i in range(int(x0 // 1.4), int(x1 // 1.4) + 1):
        for j in range(int(y0 // 1.4), int(y1 // 1.4) + 1):
            c = a.intersection(box(i * 1.4, j * 1.4, (i + 1) * 1.4, (j + 1) * 1.4)); cells += [(nm, i, j, r) for r in getattr(c, 'geoms', [c]) if r.geom_type == 'Polygon' and r.area > .002]
near = {}
for nm, i, j, r in cells: near.setdefault((i, j), []).extend(q for g in (r.exterior, *r.interiors) for q in g.coords[:-1])
for nm, i, j, r in cells:
    P = np.array([q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in near.get((i + a, j + b), ())]); V, t = triangulate(Polygon(ring(r.exterior, P), [ring(g, P) for g in r.interiors])); C = r.representative_point()
    def lift(x, y): return bank(x, y) if nm != 'leafbed' or abs(x - 350.7) > .05 or not -506.4 < y < -479 else bank(x + .1, y)      # the wall stands between the terrace and what lies below it
    for k in t: out.setdefault(nm, []).append([(V[m][0], V[m][1], lift(*V[m])) for m in k])
print('bank', len(cells), 'cells')
with open(A + '/close_ground.bin', 'wb') as f:
    f.write(struct.pack('<i', len(out)))
    for nm, t in out.items(): f.write(struct.pack('<B', len(nm)) + nm.encode() + struct.pack('<i', len(t)) + np.array(t, '<f4').tobytes()); print(nm, len(t), 'triangles')
for q in ((163.8, -510), (150.5, -477), (150.5, -545), (150.5, -512), (164, -566), (160, -566), (168, -575), (190, -577), (269, -486), (307, -506)): print(q, round(z(*q), 2))
