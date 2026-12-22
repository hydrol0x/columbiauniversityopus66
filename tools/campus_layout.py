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
def z_furnald(x, y):return 39.6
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
add("lawn", "south", R(-76, -187.8, -51.6, -147.6)); add("gravel", "south", R(-91.6, -181.4, -81.6, -153.6))
add("limestone", "south", R(-96, -149.8, -78.6, -144.8)); add("limestone", "south", R(-98.6, -165.6, -95, -162.4))
add("brick", "south", R(-76.5, -167, -70.4, -163)); add("ivy", "south", R(-73, -147.4, -56.8, -144.6))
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
hedge([[-51.6, -188], [-51.6, -147.6]], 1.1, 1.0); hedge([[-76, -188], [-51.6, -188]], 1.1, 1.0); hedge([[-76.4, -147.4], [-57, -147.4]], 1.2, 1.0)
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
pt("fountain", -23.75, -71.25, both=True); pt("hamilton", 84.6, -146.6, 0); pt("jefferson", -86.8, -146.6, 0)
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
             (-79, -152), (-79, -170), (-94, -142), (-60, -142), (77, -156), (77, -176), (77, -200), (77, -216), (60, -142), (96, -142), (-49.6, -200), (-49.6, -216), (-49.6, -236), (47, -216), (47, -236)):
    pt("lamp", x, y)
# benches: long granite/wood benches by the lawns and walks
for y in (-136.6, -152, -167.6, -182.6): pt("bench_stone", -10.0, y, 90); pt("bench_stone", 9.0, y, -90)
for x in (-37, -30, -23): pt("bench_stone", x, -127.2, 0)
for x in (22, 29, 36): pt("bench_stone", x, -127.2, 0)
for y in (-152.6, -159, -165, -171, -178): pt("bench", -77.6, y, 90)
for y in (-152, -160, -168, -176): pt("bench", 49.7, y, -90)
for x, y, h in ((-33.6, -60.4, 0), (32.6, -60.4, 0), (-14.2, 50, 90), (-14.2, 56, 90), (13.6, 50, -90), (13.6, 56, -90), (-72, 58.2, 0), (25.4, -22.4, 42), (-88.2, 22, 90)): pt("bench_stone", x, y, h)
for x, y in ((88, -165), (88, -172), (90, -212), (90, -220), (-88, -158), (-88, -166), (-88, -174), (-28, 73), (-32, 76), (28, 73), (33, 75), (36, 90), (36, 104), (89, 164), (91, 168), (95, 162)):
    pt("cafetable", x, y)
for x, y in ((-49.6, -121), (47.6, -121), (-20, -92), (20, -92), (-41.8, -44), (41, -44), (-46, 60.5), (-43, 64), (40.6, 62), (-55, 66), (-64, 168), (-46, 136), (45, 88), (-49.2, -146), (48.6, -146), (-49.2, -192), (47.8, -192), (-96.5, -144), (96, -143), (103, 14), (-101, 15.4), (-38, 74)):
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
# College Walk: two rows in each ivy bed, trunks triangulated from the tour's frames 36 to 74 on the Broadway half (x, trunk diameter in inches);
# "old" are the dark, forked, twisted ones, "young" the slim ones with fine rising crowns planted between them. The Amsterdam half is only seen from far away and follows the same rhythm.
TREES = []
for y, row in ((-95.5, "-110.8 29, -106 20, -95.7 17, -89.8 17, -83.9 16, -77.4 15, -73.6 18, -66.8 16, -60.2 15, -53.4 15, 52.2 16, 58.9 17, 65.4 15, 72.1 18, 78.6 16, 85.3 17, 92 15, 98.8 18, 105.3 20, 110.9 16"),
               (-98.7, "-101.1 29, -94.1 13y, -87.1 11y, -78.6 17, -70.5 19, -65 11y, -59.6 10y, -53.9 9y, 50.4 9y, 55.9 10y, 61.7 11y, 67.8 9y, 73.9 16, 80.4 10y, 86.7 11y, 93.1 17, 99.4 10y, 105.9 12y, 111.2 18"),
               (-111.0, "-105.7 20, -99.6 11y, -93.9 9y, -88.4 11y, -83 10y, -78.8 10y, -73.8 10y, -68.4 11y, -62.9 10y, -56.8 16, -51 9y, 50.8 10y, 56.6 15, 62.4 10y, 68.1 9y, 74 11y, 80.3 10y, 86.2 17, 92.3 10y, 98.1 11y, 104.3 10y, 110.3 20"),
               (-114.1, "-111.3 13, -106 24, -100.6 6y, -95.9 18, -90.1 16, -84.6 21, -79.4 8y, -74.4 16, -68 16, -61.8 17, -55.2 15, 53.4 16, 59.8 15, 66.2 18, 72.5 16, 79 17, 85.4 15, 91.8 18, 98.5 16, 104.8 17")):
    for q in row.split(","): x, d = q.split(); TREES.append((float(x), y, int(d.rstrip("y")), "Young Walk tree" if d[-1] == "y" else "Old Walk tree"))
TREES += [(-112.3, -109.9, 26, "Old Walk tree"), (-112.6, -113.2, 37, "Old Walk tree")]      # the two giants behind the south lantern pier
# specimen trees: trunks from the solved frames of the tour, checked against the ends of their shadows on the leaf-off aerial: x, y, trunk diameter (in), species
TREES += [(-57.2, -49.3, 37, "American Elm"), (-65.6, -54.4, 37, "American Elm"), (-55.7, -36.4, 49, "London Planetree"), (-58.2, -24.3, 48, "London Planetree"), (-89, -27.1, 34, "American Elm"), (-87.5, -58, 36, "American Elm"),      # lawn below Lewisohn, seen over the steps at 188 s
          (-34.1, -32.9, 45, "Old Planetree"), (34.4, -33.8, 45, "Old Planetree"), (-33, 34, 38, "Old Planetree"), (32.5, 33, 36, "Old Planetree"), (-33, 47.8, 30, "Old Planetree"), (-33, 57.6, 30, "Old Planetree"), (32.8, 46.5, 34, "Old Planetree"), (30.6, 57.3, 32, "Old Planetree"),      # planes round Low and Uris
          (-19.7, -33.8, 11, "Fastigiate Hornbeam"), (19.6, -33.8, 14.5, "Fastigiate Hornbeam"), (33.4, -12.6, 8, "Dogwood"), (33.6, 14, 8, "Dogwood"), (33.7, -6.6, 6, "Dogwood"), (50.8, -17.9, 13, "Dogwood"), (20.1, 51, 12, "Purple Plum"), (-20.5, 52.4, 11, "Purple Plum"),
          (-79, 45, 24, "Japanese Zelkova"), (-74, 36, 26, "Japanese Zelkova"), (-72.1, 53, 22, "Honeylocust"), (-59, 51.2, 24, "American Elm"), (-62.7, 25, 31, "Spreading Elm"), (-53.6, 31.5, 9, "Yoshino Cherry"), (-95, 52, 16, "Honeylocust"), (-94, 28, 14, "Saucer Magnolia"),
          (91.3, -26.9, 30, "Gnarled Elm"), (92, -56.5, 24, "Spreading Elm"), (82, -33.4, 29, "American Elm"), (68.5, -18.9, 28, "Spreading Elm"), (89, -48.6, 26, "Spreading Elm"), (57.4, 10.9, 24, "Fan Hornbeam"), (57.0, -12.2, 25, "Fan Hornbeam"),
          (48.6, 20.4, 16, "Japanese Maple"), (48.8, 30.0, 14, "Japanese Maple"), (48.6, 51.4, 15, "Japanese Maple"), (48.8, 58.4, 15, "Japanese Maple"), (113, 8, 16, "Honeylocust"), (113, -6, 14, "Honeylocust"), (-50, -5, 12, "Saucer Magnolia"), (-50, 8, 12, "Saucer Magnolia"), (-110, 8, 10, "Dogwood")]
# before Hamilton, Hartley, Wallach and John Jay (frames 1336 to 1710), the court of Furnald and Journalism (1888 to 2016), the lawns
TREES += [(66.5, -149.3, 40, "London Planetree"), (82.4, -158.6, 22, "American Elm"), (91, -159.2, 28, "Spreading Elm"), (83, -168, 24, "American Elm"), (94.3, -171.9, 24, "Spreading Elm"), (89.5, -180.6, 22, "American Elm"), (80, -204.5, 17, "American Elm"), (91, -203.9, 24, "American Elm"), (90, -216.8, 30, "Spreading Elm"), (92.3, -221, 24, "American Elm"), (79.6, -222.2, 9, "Callery Pear"),
          (53.6, -196.5, 13, "Honeylocust"), (58.5, -211, 11, "Crabapple"), (40.4, -207.4, 16, "Honeylocust"), (46.5, -214.3, 17, "American Elm"), (51.6, -222.8, 9, "Crabapple"), (51.6, -233.6, 10, "Crabapple"), (54, -237.2, 22, "Spreading Elm"), (52.3, -241.6, 10, "Crabapple"),
          (-86.3, -165.7, 22, "American Elm"), (-86.6, -185.6, 26, "American Elm"), (-87.7, -154.6, 15, "Japanese Maple"), (-57.5, -183, 17, "Copper Beech"), (-57, -152.5, 16, "Copper Beech"), (-73, -151.4, 9, "Yoshino Cherry"), (-72.5, -185, 9, "Yoshino Cherry")]
# the court before Pupin (frames 500 to 524): grey cherries in the middle bed, a plum still dark red with leaves in the small one, two by the lift house
TREES += [(-54.6, 163, 13, "Yoshino Cherry"), (-54.4, 154.6, 11, "Yoshino Cherry"), (-46, 162.4, 13, "Yoshino Cherry"), (-46.2, 154.4, 12, "Yoshino Cherry"), (-50.2, 158.6, 11, "Yoshino Cherry"), (-46, 143, 11, "Purple Plum"), (-76, 143, 11, "Yoshino Cherry"), (-76, 159, 9, "Yoshino Cherry"), (-60.2, 125.4, 11, "Crabapple"), (-61, 130.4, 12, "Crabapple")]
# evergreens: x, y, height, kind (without a kind a loose cone). The big hollies by the statues of Hamilton and Jefferson, a pair at John Jay's archway (frame 1504)
CONIFERS = [(75.2, -147, 4.9, "holly"), (-76.2, -146.7, 5.0, "holly"), (-96.2, -146.6, 4.7, "holly"), (-98, -156, 4), (-68, -6, 5), (-23, 160.5, 5.6, "holly"), (68.3, -27.6, 6.3)]      # the last: the dark spruce in the corner of Buell (916 to 920)
