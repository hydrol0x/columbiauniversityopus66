"""Hand-digitised plan of the Morningside campus in the local frame (metres).

Read off the 2025 NYS orthoimagery (0.5 ft/px) with NYC spot elevations. The plan
is symmetric about x = -0.5, so most features are authored once and mirrored.
Surfaces are listed in painter's order: later entries override earlier ones.
"""
import math
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union

XC = -0.5
def mir(g):
    from shapely.affinity import scale
    return scale(g, xfact=-1, origin=(XC, 0))
def R(x0, y0, x1, y1): return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def pol(*c): return Polygon(c)
def lerp(x, xs, ys):
    if x <= xs[0]: return ys[0]
    for a, b, c, d in zip(xs, xs[1:], ys, ys[1:]):
        if x <= b: return c + (d - c) * (x - a) / (b - a)
    return ys[-1]

# ---- elevations -------------------------------------------------------------
Z_PLAZA, Z_UPPER, Z_PORTICO, Z_LAW, Z_NORTH = 43.15, 46.5, 50.35, 48.2, 46.7; Z_LAND = 45.24
def z_walk(x, y):   return lerp(x, [-127, -95, -47, -21, 0, 45, 122], [40.05, 40.55, 41.7, 41.97, 42.1, 42.38, 42.5])
def z_south(x, y):  return lerp(y, [-262, -230, -200, -190, -157, -141, -125], [39.7, 39.8, 40.15, 40.25, 40.5, 40.75, 40.93])
def z_upper(x, y):
    base = 46.55 - 0.012 * max(0, abs(x) - 42) - 0.004 * abs(y - 0)
    return max(45.6, base)
def z_plaza(x, y):  return Z_PLAZA + .0156 * (y + 84.2)       # drains toward College Walk: 43.15 at the head of the steps, 43.5 at the foot of the great stair (seconds 204 and 210)
def z_land(x, y):   return Z_LAND            # the broad landing half way up the great stair, where Alma Mater sits
def z_slope(x, y):  return lerp(y, [-68, -60.5, -50], [43.42, 43.55, 44.0])     # the sunken lawns
# Furnald court from the 2017 lidar: brick court, crowned lawn, grass bank up to the upper lawn, bed by the steps, ivy mound, and the lane beside Lerner falling to Broadway
def z_furnald(x, y):return lerp(y, [-187, -178, -150], [39.37, 39.36, 39.49])
def z_flawn(x, y):  return 39.50 + .20 * max(0, 1 - ((x + 86.4) / 5) ** 2)
def z_fbank(x, y):
    z = lerp(x, [-76.6, -75.6, -74.9, -74.2, -73.5, -72.8, -71.4, -66, -60, -54], [39.48, 39.56, 39.73, 40.05, 40.30, 40.50, 40.65, 40.76, 40.86, 40.78]) - lerp(y, [-190, -170], [.14, 0]); return z + (z_south(x, y) + .04 - z) * min(1, max(0, (x + 56) / 4))
def z_fbed(x, y):   return max(lerp(y, [-149.9, -145.6], [39.52, 40.76]), z_fbank(x, y) if x > -76.6 else 0)
def z_fivy(x, y):   return 39.44 + .44 * max(0, 1 - ((x + 85) / 6.6) ** 2) * max(0, 1 - ((y + 186.5) / 2.6) ** 2)
def z_flane(x, y):  return lerp(x, [-118.9, -107, -101.4, -97.8, -95.4, -93, -90.6, -87.5, -84.6, -82.2, -79.8, -77, -73, -70], [37.80, 37.93, 38.0, 38.19, 38.37, 38.56, 38.70, 38.76, 38.98, 39.2, 39.36, 39.42, 39.8, 40.2])
def z_hamilton(x, y): return lerp(y, [-215, -190, -145], [39.5, 39.6, 40.7])
def z_north(x, y):  return Z_NORTH
def z_law(x, y):    return Z_LAW
def z_uris(x, y):   return 48.4
def z_avery(x, y):  return lerp(y, [58.6, 64.2], [46.1, 45.96])   # walks round the Avery-Fayerweather court
def z_schm(x, y):   return lerp(x, [72.6, 80, 100, 118], [45.9, 45.96, 45.95, 45.55])   # before Schermerhorn
def z_court(x, y):  return 46.85             # its raised middle, five brick steps up
def z_ct1(x, y):    return 46.25
def z_ct2(x, y):    return 46.40
def z_ct3(x, y):    return 46.55
def z_ct4(x, y):    return 46.70
def z_chapn(x, y):  return lerp(x, [57, 66, 80, 108], [46.33, 46.05, 45.45, 45.45])   # terrace and walk north of the chapel
def z_lerner(x, y): return lerp(x, [-100, -50], [38.5, 40.2])

ZF = {k[2:]: v for k, v in list(globals().items()) if k.startswith("z_")}

S = []          # (surface, zone, geometry)
def add(surf, zone, g, both=False):
    S.append((surf, zone, g))
    if both: S.append((surf, zone, mir(g)))

# ---- base terraces ----------------------------------------------------------
UPPER = unary_union([R(-118.9, -70.6, -50.4, 135), R(-50.4, -49.6, 49.4, 135), R(49.4, -71, 117.9, 135), R(-55.04, -73, -50.05, -69), R(49.05, -73, 54.04, -69)]).difference(R(-22.05, -50, 21.05, -48.5)).difference(R(-119.5, -71.4, -116.6, -61.35))      # less the screen wall between Dodge and Lewisohn (b_dodge.cpp)
BRICKWALK = R(-140, -120, -116.6, -62.2)          # Broadway's pavement by the gate is red brick up to the north end of that wall
add("brick", "upper", UPPER)
add("brick", "upper", R(-55.04, -73, -51, -70.6)); add("brick", "upper", R(-116.6, -71.7, -51, -70.6))      # landing of the plaza stair, and up to Dodge's north wall
add("brick", "walk", R(-127, -120, 124, -89))
add("brick", "south", R(-118.9, -262, 117.9, -120))
add("limestone", "plaza", R(-51, -89, 50, -48.5))
add("brick", "walk", R(-55.04, -89, -51, -88.3))
add("pupinpav", "north", unary_union([R(-97.5, 124, -36.5, 181), R(-54, 99, -43.8, 135)]))
add("concrete", "north", R(-54, 99, -43.8, 128))
add("concrete", "north", unary_union([R(-36.5, 124, 48, 200), R(48, 146, 117, 173)]))

# ---- College Walk -----------------------------------------------------------
add("hex", "walk", R(-127, -108, 124, -101.5))
add("concrete", "walk", R(-127.2, -108.4, -113.2, -101.1))                      # drive crossing at the Broadway gate
for y0, y1 in ((-121, -108.4), (-101.1, -88.9)): add("granite", "walk", R(-118.75, y0, -118.45, y1))
add("hex", "walk", R(-49, -115, -42.3, -94.5)); add("hex", "walk", R(41.2, -115, 47.4, -94.5))
add("hex", "walk", R(-5.3, -115, 4.3, -94.5))
for y0, y1 in ((-101.5, -94.5), (-115, -108)):
    add("ivy", "walk", R(-116, y0, -49, y1)); add("ivy", "walk", R(47.4, y0, 113, y1))
    add("lawn", "walk", R(-42.3, y0, -5.3, y1)); add("lawn", "walk", R(4.3, y0, 41.2, y1))

# ---- Low Plaza --------------------------------------------------------------
FOUNT = Point(-23.75, -71.25)                                                    # everything here measured in the leaf-off aerial: ten squares of nested frames, 9.16 m apart
add("limestone", "plaza", R(-23.0, -81.4, 22.0, -61.7))
for cx in (-18.82, -9.66, -0.5, 8.66, 17.82):
    for cy in (-66.25, -76.35):
        for hx, hy, m in ((3.88, 4.35, "brick"), (2.72, 3.22, "limestone"), (1.85, 2.30, "brick"), (1.12, 1.62, "limestone")):
            g = R(cx - hx, cy - hy, cx + hx, cy + hy)
            if abs(cx) > 15:
                f = FOUNT if cx < 0 else mir(FOUNT)
                g = g.difference(f.buffer(4.35 + (3.88 - hx), 32))
            add(m, "plaza", g)
W = []
add("lawn", "slope", unary_union([R(-50.0, -60.5, -22.0, -50), R(-50.0, -68.7, -41.6, -60.5)]).difference(Point(-39.3, -62.9).buffer(2.4, 16)), True)
ring = FOUNT.buffer(4.35, 32)
for q in (R(-38.6, -69, -32.8, -61.6), R(-31.2, -69, -24.0, -61.6), R(-38.9, -80.2, -32.8, -73), R(-31.2, -80.2, -24.0, -73)):
    add("lawn", "plaza", q.difference(ring), True)
add("lawn", "plaza", R(-49.7, -81.3, -42, -73.9), True)
add("brick", "plaza", R(-41, -69.9, -28.6, -69.1), True); add("brick", "plaza", R(-41, -72.9, -28.6, -72.1), True)
add("brick", "plaza", FOUNT.buffer(4.35, 32).difference(R(-23.0, -90, 22.0, -60)), True)
add("limestone", "plaza", FOUNT.buffer(3.4, 32), True)

# ---- upper campus: beds and lawns around Low --------------------------------
def bed(*r, m="ivy", both=False): add(m, "upper", R(*r), both)
bed(-38.6, -42.6, -27.2, -26); bed(-23.6, -42.6, -16.2, -31); bed(-38.6, -21.8, -28.5, -5)
bed(-38.6, 5, -29, 38.6); bed(-56, -12.6, -44.2, 14.7)
BEDS_E = [[(15.8, -43), (23.6, -43), (23.6, -31.8), (18.2, -22.4), (15.8, -22.4)], [(26.3, -43), (38.3, -43), (38.3, -28.4), (37.0, -26.6), (28.4, -26.6), (26.3, -29.8)],
          [(23.4, -19.3), (28.0, -23.7), (38.2, -23.7), (38.2, -4.7), (31.9, -4.7), (31.9, -19.3)], [(31.9, 4.7), (38.2, 4.7), (38.2, 23.8), (27.6, 23.8), (24.4, 20.2), (31.9, 19.3)],
          [(26.0, 30.0), (28.9, 26.6), (38.2, 26.6), (38.2, 38.4), (26.0, 38.4)], [(17.4, 37.8), (17.4, 22.2), (23.4, 28.4), (23.4, 37.8)]]
for k, c in enumerate(BEDS_E): add("lawn" if k in (2, 3) else "ivy", "upper", Polygon(c))
add("concrete", "upper", unary_union([R(29.6, -19.3, 31.9, 19.3), R(16, -21, 30, -17.4)]))
add("limestone", "upper", Point(38.3, 0).buffer(4.35, 32).intersection(R(33.5, -4.4, 38.3, 4.4)))
bed(-38, 43.3, -27.5, 60, m="ivy"); bed(26.8, 43.3, 38.2, 60)
add("bluestone", "upper", R(-27.5, 44, -14, 60)); add("bluestone", "upper", R(14, 44, 26.8, 60))
bed(-23.8, 47, -18.2, 57); bed(18, 47, 23, 57)
add("lawn", "upper", R(-13.5, 43.5, 13.3, 60))
add("limestone", "upper", R(-26.3, 65, 27.5, 69.5))
# west upper quad
add("lawn", "upper", R(-84.7, 17.4, -44.4, 39.6)); add("lawn", "upper", R(-85, 41.2, -44.4, 58.2)); add("lawn", "upper", R(-85, 58, -53.6, 63))
add("concrete", "upper", R(-85, 39.6, -44.4, 41.2)); add("concrete", "upper", R(-100, 14.6, -44, 16.6)); add("concrete", "upper", R(-88, -15.6, -44, -14.2))
bed(-99, 45, -87.4, 63.2); bed(-99, 18.5, -87.6, 37); bed(-99.5, -42, -88.4, -16.5); bed(-100, -62, -86.4, -45, m="mulch")
add("gravel", "upper", R(-84.5, -42, -45, -16.5)); add("gravel", "upper", R(-84.5, -59.6, -56.4, -44.6))
bed(-50.5, -42.2, -44.8, -16.8)
add("lawn", "upper", R(-117.5, 1.5, -102, 14)); add("lawn", "upper", R(-117.5, -15.5, -104, -2)); add("lawn", "upper", R(-96, -13.5, -76.5, -8.5))
bed(-75, -13.4, -57, -6); bed(-75, 6.5, -57, 13.6)
for x in (-94, -80, -73.6, -55, -99.7): add("granite", "upper", R(x - .55, 63.4, x + .55, 74))
# east upper quad
CHAPEL_LAWNS = [[(43.4, 3.6), (56.3, 3.6), (56.3, 8), (59.2, 8), (59.2, 13.6), (43.4, 13.6)], [(43.4, -13.6), (59.2, -13.6), (59.2, -7.8), (56.3, -7.8), (56.3, -3.6), (43.4, -3.6)]]
for c in CHAPEL_LAWNS: add("lawn", "upper", Polygon(c))
bed(60.8, -13.6, 75, -9.6)
add("concrete", "upper", R(43, 13.9, 61, 15.5)); add("concrete", "upper", R(59.5, 8.2, 61, 15)); add("concrete", "upper", R(54, -16.6, 100.4, -13.4)); add("concrete", "upper", R(76, -15, 80.5, -9.5))
AVERY_BEDS = [[(42.3, 17.4), (43.9, 15.9), (54.9, 15.9), (54.9, 33.2), (42.3, 33.2)], [(42.3, 47.4), (54.9, 47.4), (54.9, 62), (42.3, 62)]]
for c in AVERY_BEDS: add("lawn", "upper", Polygon(c))
add("lawn", "upper", R(69.4, -43, 94.6, -16.6)); add("concrete", "upper", R(94.6, -44, 98.7, -16.5)); add("ivy", "upper", pol((69.4, -36.4), (69.4, -23.5), (72.6, -25), (73.8, -31), (72.4, -36.4)))
add("lawn", "upper", R(55.6, -58.9, 94.6, -45.3)); add("lawn", "upper", R(43.3, -42.7, 69.4, -17.2)); add("concrete", "upper", unary_union([R(73.8, -43.6, 75.4, -37), R(69, -38.4, 75.4, -37)]));
add("palestone", "upper", R(55.4, -60.6, 100.3, -58.9)); add("palestone", "upper", R(77.7, -67, 95.4, -66.0)); add("palestone", "upper", R(77.7, -72, 78.4, -66)); add("palestone", "upper", R(100.5, -66, 101.6, -58))
for x in (57.5, 62.9, 68.3, 73.7, 79.2, 86.5, 91.1, 95.5): add("palestone", "upper", R(x - .32, -71.5, x + .32, -60))
add("concrete", "upper", R(55, -45, 86.4, -43.6)); add("concrete", "upper", R(84.8, -54.5, 86.6, -44))
bed(108.6, 2, 116.6, 14.2); bed(109.6, -9, 116.6, -2)
add("concrete", "upper", R(100, 9, 108.6, 16))
# Avery / Fayerweather court: a raised middle (roof of the library extension) symmetrical about y = 40.3 and x = 86.3, with broad
# brick steps north and south, a landing to Avery on the west and steps down to Fayerweather's walk on the east
def ns(g):                                   # a shape and its mirror image across the court's east-west axis
    from shapely.affinity import scale
    return unary_union([g, scale(g, yfact=-1, origin=(0, 40.3))])
add("concrete", "chapn", unary_union([R(57.5, 13.2, 73, 17.9), R(72.4, 8, 108.6, 19.4), R(100, 9, 108.6, 17.6)]))
add("ivy", "chapn", pol((61, 9.2), (76.6, 9.2), (77.6, 10.2), (77.6, 12.4), (76.8, 13.2), (61, 13.2)))
add("brick", "chapn", R(72.7, 17.9, 100, 19.4))
add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5)); add("palestone", "avery", R(72.6, 19.4, 100.4, 20.05))
for y in (23.1, 28.0, 32.5, 48.1, 52.6, 57.5): add("palestone", "avery", R(72.6, y - .24, 100.4, y + .24))
add("palestone", "avery", R(72.6, 60.2, 100.4, 60.95)); add("granite", "avery", R(72.6, 63.0, 100.4, 63.35)); add("palestone", "avery", R(72.6, 63.35, 100.4, 64.2))
for x in (76.3, 96.3): add("palestone", "avery", R(x - .3, 20, x + .3, 60.2))
for x in (81.5, 91.1): add("palestone", "avery", unary_union([R(x - .25, 57.7, x + .25, 60.2), R(x - .25, 20, x + .25, 22.9)]))
for k, z in enumerate(("ct1", "ct2", "ct3", "ct4")): add("courtbrick", z, ns(R(81.0, 57.2 - 1.25 * k, 90.8, 45)))
add("palestone", "ct3", ns(R(81.0, 54.7 - .2, 90.8, 54.7)))
add("courtbrick", "court", R(78.4, 28.4, 93.2, 52.2)); add("courtbrick", "court", R(72.6, 36.4, 78.5, 44.2))
for y in (32.5, 48.1): add("palestone", "court", R(78.4, y - .24, 93.2, y + .24))
for y in (37.85, 42.75): add("palestone", "court", R(76.3, y - .27, 93.2, y + .27))
add("palestone", "court", ns(R(85, 51.95, 87.6, 52.2)))
add("courtbrick", "avery", R(91.6, 35.9, 93.3, 43.3))
add("brick", "schm", R(72.6, 64.2, 118, 76.3)); add("palestone", "schm", R(72.6, 68.6, 101, 69.3))
for x in (76.3, 81.5, 91.1, 96.3): add("palestone", "schm", R(x - .3, 64.2, x + .3, 74))
# Uris side terraces, 1.9 m above the walks
add("brick", "uris", R(-40, 70.6, -21, 118)); add("brick", "uris", R(21, 70.6, 39.6, 122))
for i in range(12):
    add("limestone", "uris", R(-39, 79 + i * 3.6, -35, 79.9 + i * 3.6)); add("limestone", "uris", R(34.6, 79 + i * 3.6, 39, 79.9 + i * 3.6))
# Pupin plaza planters and CEPSR walk grid
for r in ((-83.5, 151.6, -67.8, 166.4), (-57.9, 151.6, -42.4, 166.6), (-83.5, 140, -67.8, 146.2), (-50.3, 139, -42.4, 146.2), (-83.5, 172, -71.8, 176.2), (-54.5, 172, -42.4, 176.2)):
    add("granite", "north", R(*r)); add("lawn" if r[0] < -60 else "ivy", "north", R(r[0] + .9, r[1] + .9, r[2] - .9, r[3] - .9))
for x in range(-36, 48, 4): add("brick", "north", R(x, 124, x + .8, 180))
for y in range(126, 180, 4): add("brick", "north", R(-36.5, y, 48, y + .8))
add("lawn", "north", R(82, 156.4, 98.4, 171.6)); add("concrete", "north", R(78, 146, 105, 156))

# ---- south campus -----------------------------------------------------------
add("limestone", "south", R(-23.2, -123.6, 21.4, -120))
add("ivy", "south", R(-42, -123.9, -23.6, -120.9)); add("ivy", "south", R(21.8, -124.1, 41, -121.2))
add("hex", "south", R(-43, -128.6, 41, -123.8))
add("hex", "south", R(-12.2, -130.4, 11.2, -123.8)); add("hex", "south", R(-9.3, -204, -4.7, -127)); add("hex", "south", R(3.6, -204, 8.3, -127))
add("ivy", "south", R(-11.9, -201.8, -9.3, -130.4)); add("ivy", "south", R(8.3, -201.8, 10.9, -130.4))      # planted strips with benches, gaps at the two gates
for y0, y1 in ((-133.3, -131.6), (-161.0, -159.2)): add("concrete", "south", R(-12.2, y0, -9.3, y1)); add("concrete", "south", R(8.3, y0, 11.2, y1))
add("hex", "south", R(-9.3, -204, 8.3, -190))
add("limestone", "south", R(-4.95, -190.5, 3.85, -130.0)); add("lawn", "south", R(-4.65, -190.2, 3.55, -130.35)); add("limestone", "south", R(-9.4, -130.35, 8.4, -130.0))
for a, b in ((-131.6, -130.0), (-159.2, -133.3), (-201.8, -161.0)): add("limestone", "south", R(-9.5, a, -9.2, b)); add("limestone", "south", R(8.2, a, 8.5, b))
add("limestone", "land", R(-22.0, -57.0, 21.0, -54.2)); add("limestone", "upper", R(-22.0, -48.4, 21.0, -48.05))                                          # landing right behind the top step of the plaza stairs
add("limestone", "south", R(-3.0, -126.75, 2.1, -125.65))                                     # inscribed slab
add("lawn", "south", R(-44.6, -203.8, -10.6, -127.9)); add("lawn", "south", R(9.6, -203.8, 43.2, -127.9))
add("granite", "south", R(-41, -210.5, 40, -201.8)); add("concrete", "south", R(-24.8, -206.5, 23.6, -201.8))
# Furnald side
add("brick", "flane", R(-118.9, -198.6, -70, -185.9)); add("brick", "furnald", R(-99.3, -187.2, -76.6, -149.45)); add("brick", "furnald", R(-100.3, -166.9, -99.25, -164.4)); add("brick", "furnald", R(-80.6, -188.9, -76.6, -186))
add("lawn", "fbank", R(-76.62, -189.2, -51.6, -146)); add("limestone", "south", R(-94.19, -145.4, -77, -143.95)); add("limestone", "south", R(-77, -146.0, -53, -143.95)); add("limestone", "south", R(-74.85, -143.95, -74.6, -136.2)); add("ivy", "south", R(-73, -147.8, -52.4, -146.0))
add("lawn", "flawn", Polygon([(-91.3, -155.4), (-89.6, -153.6), (-83.1, -153.6), (-81.6, -155.2), (-81.6, -180.0), (-83.2, -181.6), (-89.4, -181.6), (-91.3, -179.6)]))
add("limestone", "flawn", R(-90.1, -156.4, -88.8, -155.8))                                     # flat stone in the lawn beside the lamp
add("ivy", "fbed", R(-98.9, -149.8, -94.19, -145.4)); add("mulch", "furnald", R(-98.9, -157.4, -95.2, -149.8)); add("ivy", "fbed", R(-78.71, -149.8, -73, -145.44))
add("ivy", "fivy", Polygon([(-92.2, -188.7), (-92.2, -185.1), (-82.2, -184.9), (-81.0, -185.5), (-80.5, -186.8), (-80.5, -188.7)]))
# Hamilton side
add("lawn", "south", R(50.6, -188.4, 74.6, -144.4)); add("lawn", "south", R(50.6, -207.8, 74.6, -193))
add("limestone", "south", R(77.6, -153, 88.8, -144.6)); add("ivy", "south", R(79.4, -183.4, 92.9, -153))
add("bluestone", "south", R(83, -178, 92, -158)); add("ivy", "south", R(82.6, -224, 92.9, -199))
add("bluestone", "south", R(85, -222.4, 91.2, -206))
add("lawn", "south", R(58.6, -225, 73, -215)); add("ivy", "south", R(51, -211.4, 74.6, -208.6))
add("ivy", "south", R(99, -174, 103.8, -158)); add("ivy", "south", R(99, -225, 103.8, -208.6))
add("granite", "south", Point(84.9, -191.4).buffer(3.6, 32))
# Revson plaza over Amsterdam Avenue
# (Revson Plaza and the East Campus terrace are paved, planted and furnished in src/area_revson.cpp)

# ---- stairs: rect, direction of ascent, z at foot / head (function or const) -
STAIRS = []
def stair(r, d, z0, z1, mat="granite", tread=None, both=False):
    STAIRS.append(dict(r=list(r), d=d, z0=z0, z1=z1, mat=mat))
    if both: STAIRS.append(dict(r=[2 * XC - r[2], r[1], 2 * XC - r[0], r[3]], d=d.translate(str.maketrans("EW", "WE")), z0=z0, z1=z1, mat=mat))
stair((-50, -89, 49, -84.2), "N", "walk", Z_PLAZA, "limestone")
stair((-20.8, -61.7, 19.8, -56.82), "N", "plaza", Z_LAND, "limestone"); stair((-20.8, -54.35, 19.8, -48.23), "N", Z_LAND, 46.52, "limestone")   # 13 risers, landing, 9 broad ones (measured in seconds 254 and 264)
stair((-15.8, -43, 15, -32.6), "N", 46.52, Z_PORTICO, "limestone")
stair((-23.2, -123.4, 21.4, -120.3), "N", "south", "walk", "limestone")
stair((50.2, -88.6, 53.4, -75.6), "N", "walk", 46.3)          # by Kent; Dodge's side has a door and sunken yards there
stair((-50.1, -73.0, -41.6, -69.0), "W", 43.38, 46.6, "brick", both=True)                    # brick stairs from the plaza lawns to the terraces beside Dodge and Kent
stair((-49, -123.6, -43.2, -120.2), "N", "south", "walk"); stair((41.6, -123.6, 47, -120.2), "N", "south", "walk")
stair((72.7, 18.1, 100, 19.4), "N", 45.45, 46.0, "brick")
stair((72.7, 44.2, 78.4, 45.9), "S", 46.1, 46.85, "brick"); stair((72.7, 34.7, 78.4, 36.4), "N", 46.1, 46.85, "brick"); stair((91.6, 35.9, 93.3, 43.3), "W", 46.1, 46.85, "brick")
stair((-26.3, 69.5, 27.5, 71.6), "N", 46.3, 47.2, "limestone")
stair((-9.3, -201.8, 8.3, -200.2), "S", "south", 40.95)
stair((-94.2, -149.45, -78.7, -145.4), "N", "furnald", 40.70, "limestone"); stair((-97.2, -187.3, -92.3, -186.0), "N", 38.73, "furnald"); stair((-98.95, -184.2, -97.5, -180.9), "N", 36.66, "furnald")   # Furnald court: broad steps by Jefferson, steps to the lane, area steps
stair((-43.6, 74, -40, 80), "E", 46.4, 48.4); stair((39.6, 77, 43.2, 83), "W", 46.4, 48.4)

# ---- low walls: polyline, thickness, height above the higher side ------------
WALLS = []
def wall(pts, t, h, mat="granite", base=None, both=False, cap=0.12):
    WALLS.append(dict(p=pts, t=t, h=h, mat=mat, cap=cap))
    if both: WALLS.append(dict(p=[[2 * XC - x, y] for x, y in pts], t=t, h=h, mat=mat, cap=cap))
wall([[-42.4, -120.4], [-23.4, -120.4]], .5, .55); wall([[21.6, -120.4], [41.4, -120.4]], .5, .55)
wall([[-16.6, -43], [-16.6, -31.6]], 1.5, 1.3, both=True)
wall([[-42.4, -202], [-25, -202]], .5, .9); wall([[24, -202], [41, -202]], .5, .9)
wall([[-25, -201.6], [-9.6, -201.6]], .6, .9); wall([[8.6, -201.6], [23.8, -201.6]], .6, .9)
wall([[-40.4, 70.2], [-21, 70.2]], .5, .9); wall([[21, 70.2], [40, 70.2]], .5, .9)
wall([[-40.4, 70.2], [-40.4, 73.6]], .5, .9); wall([[-40.4, 80.6], [-40.4, 118]], .5, .9)
wall([[40, 70.2], [40, 76.6]], .5, .9); wall([[40, 83.4], [40, 122]], .5, .9)
# pale stone kerbs round the beds beside Low, the chapel court lawns and the lawn between Buell, Philosophy and Kent
def kerb(c, t=.24, h=.09): c = [list(q) for q in c]; WALLS.append(dict(p=c + [c[0]], t=t, h=h, mat="limestone", cap=.1))
def inset(c, d): return [[round(x, 2), round(y, 2)] for x, y in Polygon(c).buffer(-d, join_style=2).exterior.coords]
def box4(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
for c in BEDS_E + CHAPEL_LAWNS + AVERY_BEDS + [box4(43.3, -42.7, 69.4, -17.2), box4(26.8, 43.3, 38.2, 60)]: kerb(c)
kerb(box4(69.4, -43, 94.6, -16.6), .3, .07); kerb(box4(55.6, -58.9, 94.6, -45.3)); kerb([(61, 9.2), (76.6, 9.2), (77.6, 10.2), (77.6, 12.4), (76.8, 13.2), (61, 13.2)]); kerb(box4(60.8, -13.6, 75, -9.6))

# ---- clipped hedges: polyline, width, height ---------------------------------
HEDGES = []
def hedge(pts, w=1.1, h=1.0, both=False):
    HEDGES.append(dict(p=pts, w=w, h=h))
    if both: HEDGES.append(dict(p=[[2 * XC - x, y] for x, y in pts], w=w, h=h))
def hring(x0, y0, x1, y1, w=1.0, h=.95): hedge([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], w, h)
hedge([[-44, -203], [-44, -128.6], [-11.4, -128.6], [-11.4, -131.5]], 1.2, .95); hedge([[-11.4, -133.4], [-11.4, -159.1]], 1.2, .95); hedge([[-11.4, -161.1], [-11.4, -203]], 1.2, .95)
hedge([[42.6, -203], [42.6, -128.6], [10.4, -128.6], [10.4, -131.5]], 1.2, .95); hedge([[10.4, -133.4], [10.4, -159.1]], 1.2, .95); hedge([[10.4, -161.1], [10.4, -203]], 1.2, .95)
hedge([[-41.6, -122.4], [-24, -122.4]], 1.6, 1.0); hedge([[22.2, -122.6], [40.6, -122.6]], 1.6, 1.0)
hedge([[-51.6, -188], [-51.6, -147.6]], 1.1, 1.0); hedge([[-76, -188], [-51.6, -188]], 1.1, 1.0); hedge([[-73, -147.2], [-52, -147.2]], 1.4, 1.0); hedge([[-97.15, -157.0], [-97.15, -149.9]], 1.9, .98); hedge([[-70.4, -187.4], [-70.4, -154.6]], 1.2, 1.2)
hedge([[50.4, -188.6], [50.4, -144.4], [74.8, -144.4], [74.8, -188.6], [50.4, -188.6]], 1.0, 1.0)
hring(50.4, -208, 74.8, -192.8)
hring(-38.4, -42.4, -27.4, -26.2); hring(-23.4, -42.4, -17.2, -32); hedge([[-38.3, -5.6], [-38.3, -21.6], [-28.8, -21.6]], 1.0, 1.0)
for k in (0, 1, 4, 5): hedge(inset(BEDS_E[k], .62), .82, .84)
hedge([[33.0, -5.35], [37.55, -5.35], [37.55, -23.05], [28.3, -23.05], [24.6, -19.9]], .82, .84); hedge([[33.0, 5.35], [37.55, 5.35], [37.55, 23.15], [28.1, 23.15]], .82, .84)
hedge(inset(box4(26.8, 43.3, 38.2, 60), .62), .82, .84)
hring(-37.8, 27.5, -28.5, 38.2)
hring(-55.8, -12.4, -44.6, 14.4)
hedge([[-84.4, 17.6], [-44.8, 17.6], [-44.8, 39.2]], 1.0, 1.0); hedge([[-44.8, 41.6], [-44.8, 57.6], [-53.2, 57.6]], 1.0, 1.0); hedge([[-84, 62.8], [-54.4, 62.8]], 1.4, 1.1); hedge([[-99, 62.8], [-87.8, 62.8]], 1.4, 1.1)
hring(-84.2, -41.8, -45, -16.8); hring(-84.4, -60, -56.2, -44.6)
for s in (1, -1): hedge([[44.0, s * 4.4], [44.0, s * 13.0], [58.6, s * 13.0], [58.6, s * 8.6]], .8, .8)
for c in AVERY_BEDS: q = inset(c, .6); hedge(q, .8, .8)
hedge([[43.9, -42], [43.9, -17.8], [58, -17.8]], .8, .8)
hedge([[61.4, -13], [74.4, -13]], 1.0, .9)
hedge([[84, -46], [56.3, -46], [56.3, -58], [71.4, -58]], .9, .95); hedge([[87.2, -46], [94, -46]], .9, .95); hedge([[73, -58], [77.2, -58]], .9, .95); hedge([[96, -58], [100, -58]], .9, .95)

# ---- point features ----------------------------------------------------------
P = []      # kind, x, y, heading (deg, 0 = facing -Y / south), zone
def pt(kind, x, y, h=0, zone=None, both=False, **k):
    P.append(dict(k=kind, x=x, y=y, h=h, **k))
    if both: P.append(dict(k=kind, x=2 * XC - x, y=y, h=-h, **k))
pt("alma_mater", XC, -53.4); pt("sundial", -.65, -120.7); pt("curl", XC, 52.3); pt("lion", -48.6, 61.4, 0)
pt("fountain", -23.75, -71.25, both=True); pt("hamilton", 84.6, -146.6, 0); pt("jefferson", -86.4, -145.4, 0)
pt("tempietto", 84.9, -191.4); pt("urn", -41.4, -46, both=True); pt("urn", -22.6, -48.9, both=True); pt("flagpole", 42.6, -46.6, both=True)
pt("bronzelamp", -17.0, -42.0, both=True); pt("thinker", 86.1, -39.9, 90);
pt("reclining", -72.6, 59.8, 0); pt("exedra", 36.2, 0, 90); pt("exedra", -37.4, 0, -90); pt("letrobe", -49.8, 0)
# lamp posts along the walks (positions of the shadows in the aerial)
for x in (-104, -90, -76, -62): pt("lamp", x, -94.2); pt("lamp", x, -115.3)
for x in (57, 71, 85, 99): pt("lamp", x, -94.2); pt("lamp", x, -115.3)
for x in (-30.5, -11, 10, 29.5): pt("lamp", x, -94.9); pt("lamp", x, -114.6)
for y in (-136, -152, -168, -184): pt("lamp", -45.6, y); pt("lamp", 44.0, y)
for y in (-138, -157, -176): pt("lamp", -12.4, y); pt("lamp", 11.6, y)                          # behind the hedges: positions measured in the video
for y in (-34, -8, 22, 47): pt("lamp", -39.2, y)
pt("lamp", 98.3, -12.85)                       # at the foot of the stair to Revson Plaza (second 944)
for x, y in ((37.9, -8), (37.9, 5.0), (37.9, 21.6), (37.9, 47), (36.4, -23.2), (24.9, -20.4), (61.4, -14.2)): pt("lamp", x, y)
for x, y in ((-86, -14), (-70, 16.8), (-86.6, 32), (-86.6, 52), (-60, 64), (-90, 64), (61.8, 12.9), (82, -17.6), (96.6, -18.4), (74.9, 12.4), (96.6, -46.5), (89.8, -57.2), (70.5, -58.0), (66.7, -43.3), (55.0, -46.4), (83.5, -43.1), (-52.6, 78), (-52.6, 92), (-88, 148), (-62, 148), (-62, 170), (-40, 156), (-34, 142), (34, 152), (34, 168), (46, 84), (46, 104), (104, 12), (-56.4, -46), (54.6, -46),
             (-90.0, -156.5), (-90.7, -178.0), (-75.5, -162.7), (-75.4, -150.0), (77, -156), (77, -176), (77, -200), (77, -216), (60, -142), (96, -142), (-49.6, -200), (-49.6, -216), (47, -216), (47, -236)):
    pt("lamp", x, y)
# benches: long granite/wood benches by the lawns and walks
for y in (-136.6, -152, -167.6, -182.6): pt("bench_stone", -10.0, y, 90); pt("bench_stone", 9.0, y, -90)
for x in (-37, -30, -23): pt("bench_stone", x, -127.2, 0)
for x in (22, 29, 36): pt("bench_stone", x, -127.2, 0)
for y in (-152, -160, -168, -176): pt("bench", 49.7, y, -90)
for x, y, h in ((-33.6, -60.4, 0), (32.6, -60.4, 0), (-14.2, 50, 90), (-14.2, 56, 90), (13.6, 50, -90), (13.6, 56, -90), (-72, 58.2, 0), (25.4, -22.4, 42), (-88.2, 22, 90)): pt("bench_stone", x, y, h)
for x, y in ((88, -165), (88, -172), (90, -212), (90, -220), (-28, 73), (-32, 76), (28, 73), (33, 75), (36, 90), (36, 104), (89, 164), (91, 168), (95, 162)):
    pt("cafetable", x, y)
for x, y in ((-49.6, -121), (47.6, -121), (-20, -92), (20, -92), (-41.8, -44), (41, -44), (-46, 60.5), (-43, 64), (40.6, 62), (-55, 66), (-64, 168), (-46, 136), (45, 88), (-49.2, -146), (48.6, -146), (47.8, -192), (-91.8, -175.6), (-91.95, -176.6), (-92.05, -177.6), (96, -143), (103, 14), (-101, 15.4), (-38, 74)):
    pt("trash", x, y)
for x in (-24.0, 23.0):                                                                            # rows of three at the lawn corners of Low Plaza (seconds 200 to 208, and the aerial)
    for y in (-78.0, -64.2):
        for k in (-.82, 0, .82): pt("trash", x, y + k, 90)
# low box between the benches of the middle walks, under burlap on the day of the tour
for x in (-10.95, 9.95):
    for i in range(31):
        y = -131.0 - i * 2.33
        if min(abs(y - b) for b in (-136.6, -152, -167.6, -182.6)) > 2.0 and not -134.2 < y < -131.2 and not -162 < y < -158.2: pt("burlap", x, round(y, 2), 90)
# chain-and-post edging round the lawns and beds: closed loops
CHAINS = [[(-42.0, y0), (-5.6, y0), (-5.6, y1), (-42.0, y1), (-42.0, y0)] for y0, y1 in ((-101.2, -94.8), (-114.7, -108.3))] + \
         [[(4.6, y0), (40.9, y0), (40.9, y1), (4.6, y1), (4.6, y0)] for y0, y1 in ((-101.2, -94.8), (-114.7, -108.3))] + \
         [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)] for x0, x1 in ((-115.7, -49.3), (47.7, 112.7)) for y0, y1 in ((-101.2, -94.8), (-114.7, -108.3))]
# College Walk tree rows (double rows of elm/plane/locust in the ivy beds)
TREES = []
for y in (-96.6, -99.9, -109.8, -113.1):
    off = 3.6 if y in (-99.9, -113.1) else 0
    for i in range(9): TREES.append((-112 + off + i * 7.2, y, 14, "Honeylocust" if y in (-96.6, -113.1) else "American Elm"))
    for i in range(9): TREES.append((51 + off + i * 7.2, y, 14, "Honeylocust" if y in (-96.6, -113.1) else "American Elm"))
# specimen trees seen in the aerial: x, y, trunk diameter (in), species
TREES += [(-67, -53.5, 38, "London Planetree"), (-61, -30, 34, "London Planetree"), (-33, 34, 36, "London Planetree"), (32.5, 33, 36, "Old Planetree"), (34.4, -33.8, 45, "Old Planetree"), (-33, -35, 22, "Magnolia"),
          (-79, 45, 22, "Japanese Zelkova"), (-74, 36, 26, "Japanese Zelkova"), (-80, 28, 18, "Honeylocust"), (-92, -30, 18, "Yoshino Cherry"), (-92, -54, 22, "Yoshino Cherry"), (-95, 52, 16, "Honeylocust"), (-94, 28, 16, "Saucer Magnolia"),
          (-33, 52, 26, "London Planetree"), (31, 56, 34, "Old Planetree"), (-45, 72, 20, "London Planetree"), (-84, 67, 18, "Honeylocust"), (-66, 68, 18, "Honeylocust"), (91.3, -26.9, 31, "Spreading Elm"), (92, -56.5, 24, "Spreading Elm"), (81.9, -32.8, 36, "Spreading Elm"),
          (-85.6, -166, 25, "Spreading Elm"), (-86.9, -185.8, 25, "Spreading Elm"), (-61, -178, 16, "Copper Beech"), (-86.6, -156.4, 12, "Yoshino Cherry"), (-91.83, -160.0, 4, "Dogwood"), (62, -148, 24, "American Elm"), (72, -152, 22, "American Elm"), (83, -160, 24, "American Elm"), (88, -170, 26, "American Elm"), (81, -176, 22, "American Elm"), (58, -196, 16, "Yoshino Cherry"), (77, -204, 18, "American Elm"), (90, -205, 22, "American Elm"), (88, -222, 24, "American Elm"),
          (38, -196, 24, "American Elm"), (43.4, -212, 10, "Yoshino Cherry"), (-46, -216, 12, "Callery Pear"), (-46, -226, 12, "Callery Pear"), (-46, -237, 12, "Callery Pear"), (-54, -210, 6, "Callery Pear"),
          (-76, 159, 12, "Yoshino Cherry"), (-50, 159, 16, "Honeylocust"), (-55, 155, 14, "Honeylocust"), (-46, 163, 14, "Honeylocust"), (-76, 143, 12, "Yoshino Cherry"), (-46, 142, 12, "Honeylocust"), (113, 8, 16, "Honeylocust"), (113, -6, 14, "Honeylocust"), (-50, -5, 12, "Saucer Magnolia"), (-50, 8, 12, "Saucer Magnolia"), (-110, 8, 10, "Dogwood")]
# second pass over the aerial
TREES += [(-37, 62.5, 30, 'London Planetree'), (-41, 45.5, 24, 'London Planetree'), (34.4, 47, 30, 'Old Planetree'), (38, 63, 26, 'London Planetree'), (68.5, -18.9, 28, 'Spreading Elm'), (89, -48.6, 26, 'Spreading Elm'), (57.4, 10.9, 24, 'Fan Hornbeam'), (57.4, -11.3, 24, 'Fan Hornbeam'), (48.6, 20.4, 12, 'Japanese Maple'), (48.8, 30.0, 11, 'Japanese Maple'), (48.6, 51.4, 12, 'Japanese Maple'), (48.8, 58.4, 11, 'Japanese Maple'), (33.4, -12.6, 8, 'Dogwood'), (33.6, 14, 8, 'Dogwood'), (-21, -34, 8, 'Saucer Magnolia'), (20.5, -34, 8, 'Saucer Magnolia'), (-57, -152, 14, 'Copper Beech'), (92, -154, 24, 'American Elm'), (93, -166, 22, 'American Elm'), (80, -168, 18, 'American Elm'), (66, -143, 26, 'American Elm'), (80, -196, 20, 'American Elm'), (95, -198, 22, 'American Elm'), (53, -206, 9, 'Yoshino Cherry'), (40, -190, 16, 'Yoshino Cherry'), (90, -215, 20, 'American Elm'), (-56, -184, 14, 'Yoshino Cherry')]
CONIFERS = [(76, -147.6, 5.5), (-68, -6, 5), (-42, 176, 6), (-43, 170, 5)]
