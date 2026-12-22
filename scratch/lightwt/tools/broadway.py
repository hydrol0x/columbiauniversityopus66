"""Broadway between W 113th and W 122nd Street: paint, median paving and brick, for cook_world.py.

Crosswalks, stop bars and lane lines are where the leaf-off aerial has them (bars found by brightness profile, good to about 5 cm);
the walking tour of December 2021 decides where the two differ: three broken lines on each side, the outer one along the parked cars."""
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

AREA = box(-164.5, -284.5, -117.5, 396.5)                       # every other marking in here is replaced
# crosswalks over the two carriageways: south and north edge
CROSS = [(-279.5, -275.4), (-264.7, -259.9), (-200.2, -195.4), (-185.6, -180.8), (-118.3, -113.5), (-95.5, -89.3), (-.9, 3.8), (51.0, 55.6), (65.6, 70.2),
         (132.1, 136.9), (144.7, 149.7), (200.0, 206.6), (224.4, 230.4), (290.5, 295.7), (305.7, 310.4), (368.8, 374.0), (387.0, 391.6)]
STOP_N = (-283.7, -203.8, -121.5, -7.2, 47.8, 128.8, 197.3, 287.7, 365.3)          # stop bars of the northbound side (east) ...
STOP_S = (-256.5, -177.5, -86.0, 9.7, 73.4, 152.6, 232.9, 313.6, 395.0)            # ... and of the southbound side
# crosswalks over the side streets: x0, x1, y0, y1, bars along x
LEGS = [(-163.6, -157.4, -101.9, -95.9), (-163.6, -157.4, -113.2, -106.9), (-161.6, -157.2, -194.8, -185.9), (-163.2, -157.7, -274.8, -264.9), (-125.3, -119.4, -274.6, -264.9),
        (-162.3, -156.7, 206.2, 224.2), (-124.4, -118.2, 207.2, 225.2), (-124.4, -119.3, 296.0, 300.4), (-162.4, -156.1, 374.6, 387.0), (-123.0, -118.2, 374.4, 387.0)]
PAVED = [(-284, -275), (-264.9, -252), (-210.5, -194), (-187, -180.3), (-142.3, -112), (-96, -87), (-7.7, 7.6), (50.8, 57.5), (65, 71.3), (129.8, 137.3), (144.5, 151.3), (199.8, 207), (224, 231.2), (289.8, 297), (304.5, 311.2), (367.5, 375), (386, 394)]
BRICK = unary_union([box(-128, -120, -116.6, -62.2), box(-126, -2.9, -118.35, 4.9)])      # red herringbone by the gate and before Earl Hall
# the ends of the median at W 116th Street reach further than the city's outline (aerial of 2024, tour at 10, 14 and 16 s)
NOSES = unary_union([Polygon([(-143.95, -92), (-144.35, -94.6), (-144.1, -95.1), (-143.2, -95.6), (-141.0, -95.8), (-138.8, -95.55), (-137.75, -94.8), (-137.6, -94.3), (-137.75, -92)]),
                     Polygon([(-144.22, -114.2), (-144.22, -113.0), (-143.5, -112.1), (-142.1, -111.6), (-139.8, -111.6), (-138.4, -112.1), (-137.5, -113.0), (-137.45, -114.2)])])

def shift(y): return -.45 + (y + 280) * (.9 / 480) if y < 200 else .45 + (y - 200) * .0035          # the whole street leans a little against the grid
def kerbs(road, y):
    """inner and outer kerb of each carriageway at y, as (west0, west1, east0, east1), or None in a junction"""
    from shapely.geometry import LineString
    g = LineString([(-159.5, y), (-121, y)]).intersection(road); s = sorted((p.bounds[0], p.bounds[2]) for p in getattr(g, "geoms", [g]) if p.length > 4)
    return (*s[0], *s[1]) if len(s) == 2 else None

def paint(road):
    R = []; near = lambda y, d: next((k for e in range(0, 13) for k in (kerbs(road, y + d * e * .5), kerbs(road, y - d * e * .5)) if k), None)
    for y0, y1 in CROSS:
        k = near((y0 + y1) / 2, 1)
        if not k: print("broadway: no kerbs at", y0); continue
        for a, d, end in ((k[3] - .72, -1, k[2] + .3), (k[1] - .72, -1, k[0] + .4)):
            while a * -d > end * -d: R.append(box(a - .165, y0, a + .165, y1)); a += d * .925
    for x0, x1, y0, y1 in LEGS:
        y = y0 + .4
        while y < y1 - .2: R.append(box(x0, y - .165, x1, y + .165)); y += .925
    for y in STOP_N: k = near(y, 1); R.append(box(k[2] + .12, y - .19, -127.95 + shift(y), y + .19))
    for y in STOP_S: k = near(y, 1); R.append(box(-153.75 + shift(y), y - .19, k[1] - .12, y + .19))
    def lines(xs, ends):
        for a, b in ends:                                       # a short solid run at either end, 2.9 m dashes every 9.5 m between
            n = max(1, round((b - a - 6.4) / 9.5)); seg = [(a, a + 3.2), (b - 3.2, b)] + [(a + 3.2 + (b - a - 6.4) * (i + .5) / n - 1.45, a + 3.2 + (b - a - 6.4) * (i + .5) / n + 1.45) for i in range(n)]
            for i, x in enumerate(xs):
                for c, d in seg: R.append(box(x + shift((c + d) / 2) - .055, c, x + shift((c + d) / 2) + .055, d))
    pair = [(CROSS[i][1], CROSS[i + 1][0]) for i in range(len(CROSS) - 1)]; block = [p for p in pair if p[1] - p[0] > 25]
    up = [(a, next(s for s in STOP_N if a < s < b + 1)) for a, b in block]; down = [(next(s for s in STOP_S if a - 1 < s < b), b) for a, b in block]
    lines((-134.4, -131.2, -127.95), up); lines((-153.75, -151.1, -147.8), down)
    return R
def paved(): return unary_union([box(-146.5, a, -133, b) for a, b in PAVED])
