"""Hand-digitised plan of the Morningside campus in the local frame (metres).

Read off the 2025 NYS orthoimagery (0.5 ft/px) with NYC spot elevations. The plan
is symmetric about x = -0.5, so most features are authored once and mirrored.
Surfaces are listed in painter's order: later entries override earlier ones.
"""
import math, broadway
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
Z_PLAZA, Z_UPPER, Z_PORTICO, Z_LAW, Z_NORTH = 43.15, 46.5, 50.35, 48.2, 46.7; Z_LAND = 45.09
def z_walk(x, y):          # 2017 lidar, which the riser counts of the film bear out: the lane in the middle, and the brick on either side up to 12 cm higher
    c = lambda x: lerp(x, [-119, -105, -90, -80, -70, -60, -50, -40, -21, 0, 20, 45, 65, 95, 115, 120], [39.80, 40.08, 40.36, 40.57, 40.76, 40.99, 41.20, 41.30, 41.46, 41.64, 41.79, 42.00, 42.18, 42.46, 42.66, 42.64])
    z = c(x) + min(.12, max(0, abs(y + 104.75) - 3) * .0095)
    if x < -119.3:         # Broadway's pavement: from the gate's threshold down to the kerb, whose heights are the lidar's; the kerb is dropped at the drive
        d = min(math.hypot(q[0] - x, q[1] - y) for q in DROPKERB + [(-126.6, -115.44), (-126.26, -91.96)])           # and at both crosswalks, with the slope cook_world.py gives its kerbs
        k = lerp(y, [-121, -116, -110, -104, -98, -92, -88.5], [39.27, 39.40, 39.55, 39.69, 39.81, 39.93, 40.0]) - .15 * (1 - min(1, max(.1, (d - 1) / 1.4))) * lerp(x, [-125.0, -123.6], [1, 0])
        t = min(1, (x + 119.3) / -6.1); return lerp(y, [-120.5, -114.9, -95.0, -88.9], [39.42, z, z, 40.02]) * (1 - t) + k * t
    if x > 118.2: t = min(1, (x - 118.2) / 5.8); return z * (1 - t) + lerp(y, [-121, -116, -110, -104, -98, -88.5], [42.24, 42.41, 42.57, 42.70, 42.77, 42.82]) * t      # and Amsterdam Avenue's
    return z
def z_south(x, y):                                     # the middle walks stay nearly level up to the library, the lawns beside them drain to the side paths (city spot heights)
    if x > 48: return z_quad(x, y)
    a = lerp(y, EWALK_Y, EWALK_Z) if x > 0 else lerp(y, [-262, -230, -200, -190, -157, -141, -125], [39.7, 39.8, 40.15, 40.25, 40.5, 40.75, 40.93]); c = lerp(y, [-230, -206, -193, -141, -125], [39.8, 40.58, 40.60, 40.72, 40.93])
    return a + (c - a) * lerp(abs(x - XC), [10, 40], [1, 0])
# South-east quadrangle, all from the 2017 lidar: the walk east of South Field, and the ground falling from it to the court of the Van Amringe memorial
EWALK_Y = [-262, -254, -251, -246, -242, -236, -231, -223, -215, -210, -205, -200, -188, -180, -175, -170, -165, -157, -150, -145, -141, -125]
EWALK_Z = [40.28, 40.27, 40.23, 40.15, 40.09, 40.12, 40.18, 40.20, 40.28, 40.33, 40.37, 40.35, 40.30, 40.36, 40.42, 40.47, 40.55, 40.62, 40.69, 40.74, 40.75, 40.93]
QX = [48, 51, 54, 57, 60, 63, 66, 69, 72, 74.6, 75.6]
QY = [-260, -248, -236, -232, -228, -224, -220, -216, -212, -208, -200, -196, -192.8, -189.4, -188, -184, -176, -168, -160, -152, -148, -145.5, -143, -139]
QZ = [[40.20, 40.24, 40.20, 40.20, 40.20, 40.2, 40.2, 39.8, 39.5, 39.45, 39.42], [40.15, 40.23, 40.12, 40.1, 40.1, 40.1, 40.1, 39.8, 39.5, 39.45, 39.42], [40.11, 40.17, 40.08, 40.0, 40.0, 40.0, 40.0, 39.8, 39.5, 39.45, 39.42], [40.15, 40.20, 40.12, 40.0, 40.0, 40.0, 40.0, 39.8, 39.5, 39.45, 39.42],
      [40.17, 40.20, 40.17, 40.1, 40.0, 40.0, 40.0, 39.8, 39.5, 39.45, 39.40], [40.18, 40.25, 40.22, 40.2, 40.1, 40.1, 40.0, 39.8, 39.5, 39.44, 39.40], [40.19, 40.32, 40.40, 40.4, 40.3, 40.2, 40.1, 39.8, 39.5, 39.45, 39.40], [40.25, 40.35, 40.41, 40.4, 40.3, 40.2, 40.1, 39.8, 39.5, 39.45, 39.40],
      [40.30, 40.36, 40.40, 40.42, 40.42, 40.40, 40.36, 40.0, 39.6, 39.47, 39.42], [40.36, 40.41, 40.42, 40.42, 40.42, 40.40, 40.38, 40.28, 39.93, 39.55, 39.42], [40.32, 40.42, 40.46, 40.42, 40.38, 40.35, 40.30, 40.20, 39.88, 39.55, 39.42], [40.28, 40.43, 40.46, 40.36, 40.29, 40.21, 40.15, 40.06, 39.86, 39.52, 39.45],
      [40.30, 40.26, 40.14, 40.04, 39.94, 39.85, 39.75, 39.67, 39.57, 39.49, 39.47], [40.30, 40.28, 40.15, 40.05, 39.96, 39.87, 39.77, 39.69, 39.59, 39.50, 39.47], [40.29, 40.40, 40.42, 40.36, 40.27, 40.16, 40.08, 39.99, 39.84, 39.55, 39.47], [40.32, 40.55, 40.64, 40.65, 40.61, 40.55, 40.49, 40.24, 39.83, 39.56, 39.46],
      [40.41, 40.57, 40.62, 40.68, 40.73, 40.68, 40.53, 40.27, 39.83, 39.58, 39.45], [40.50, 40.58, 40.62, 40.70, 40.75, 40.71, 40.56, 40.25, 39.83, 39.58, 39.45], [40.59, 40.58, 40.62, 40.72, 40.78, 40.75, 40.63, 40.29, 39.89, 39.58, 39.45], [40.67, 40.62, 40.63, 40.68, 40.75, 40.74, 40.66, 40.38, 39.95, 39.62, 39.48],
      [40.71, 40.67, 40.66, 40.66, 40.68, 40.70, 40.69, 40.52, 40.30, 40.05, 39.95], [40.73, 40.72, 40.70, 40.70, 40.70, 40.71, 40.71, 40.71, 40.70, 40.68, 40.66], [40.74, 40.73, 40.71, 40.70, 40.70, 40.71, 40.71, 40.71, 40.71, 40.71, 40.71], [40.74, 40.73, 40.71, 40.70, 40.70, 40.70, 40.70, 40.70, 40.70, 40.70, 40.70]]
def z_quad(x, y):
    t = 40.72 if y > -145.5 else lerp(y, [-226, -212, -200, -149.75, -145.5], [39.38, 39.40, 39.46, 39.47, 40.70])
    z = lerp(y, QY, [lerp(x, QX, r) for r in QZ]) if y < -139 else lerp(y, [-139, -125], [40.71, 40.93])
    return z if x < 75.6 else z + (t - z) * lerp(x, [75.6, 77], [0, 1])
def z_vam(x, y):    # paved middle of the court and its beds, a kerb higher than the walks round it; the paving runs down to them at both ends
    z = lerp(y, [-226.2, -222.5, -191, -157.5, -152.4], [39.42, 39.59, 39.64, 39.65, 39.46]); d = min(x - 79.1, 92.85 - x, math.hypot(x - 85.95, y + 191.02) - 9.0)      # the beds slope down to their kerbs
    return min(z, z_south(x, y) + lerp(d, [0, 1.3], [.06, .24]))
def z_jj(x, y):     return lerp(x, [73, 75.65], [39.45, z_quad(75.65, y)])          # the lower walk before John Jay Hall
def z_jjlawn(x, y):
    d = min(x - 58.5, 72.9 - x, y + 225.2, -215.3 - y); return 39.63 if d < 0 else z_jj(x, y) + lerp(d, [0, .46, 1.6], [0, .015, .18])      # the lawn rises from its low kerb
def z_jjbed(x, y):  return lerp(x, [52.6, 53.2, 53.8, 54.4, 55.3, 55.62], [40.38, 40.22, 40.1, 39.92, 39.65, 39.5])      # bed that slopes down beside the forecourt steps
def z_gate114(x, y):return 38.0           # pavement level at the foot of the 114th Street gate
_z_south = z_south
def z_south(x, y):                                     # west of the middle the lawn lies almost level and only the side path falls to the south (2017 lidar)
    lawn = lerp(y, [-208, -200, -192, -186, -144, -132, -125], [40.15, 40.45, 40.72, 40.72, 40.75, 40.76, 40.82]); path = lerp(y, [-208, -190, -186, -182, -178, -174, -170, -162, -154, -146, -138, -132, -124], [40.06, 40.09, 40.27, 40.46, 40.58, 40.66, 40.73, 40.82, 40.82, 40.78, 40.75, 40.80, 40.84])
    k = lerp(x, [-58, -52, -45.3, -44.6], [0, 1, 1, 0]); w = lerp(x, [-58, -52, -14, -10], [0, 1, 1, 0]) * lerp(y, [-212, -206], [0, 1]); return _z_south(x, y) * (1 - w) + w * (path * k + lawn * (1 - k))
def z_butler(x, y): return 41.18                       # terrace in front of Butler Library
def z_ramp(x, y):   return lerp(abs(x - XC), [24.2, 42.6], [41.18, 40.36 if x > 0 else 40.2])       # brick ramps from the side paths up to that terrace
def z_upper(x, y):
    base = 46.55 - 0.012 * max(0, abs(x) - 42) - 0.004 * abs(y - 0)
    if x > 78 and y < -46: k = min(1, (-46 - y) / 13); base += k * (lerp(x, [78, 88, 101, 108], [45.95, 45.95, 46.22, 46.36]) - base) * min(1, (x - 78) / 8)      # the terrace between Kent and Philosophy climbs a little to the east (seconds 1204 to 1212)
    t = min(1, max(0, (y - 56) / 8))          # north of the walk behind Low the paving follows the 2017 lidar
    return max(45.6, base + (lerp(abs(x), [22, 40], [46.47, 46.25]) - base) * t)
def z_earlw(x, y):  return lerp(x, [-118.4, -114.4, -110, -104.4], [41.35, 41.85, 43.0, 45.05])   # lawn and path climbing from Broadway to Earl Hall
def z_earlt(x, y):  return lerp(x, [-104.4, -101.8], [45.5, max(45.76, z_upper(x, y))])   # the walk before its west door
def z_plaza(x, y):  return Z_PLAZA + .0156 * (y + 84.2)       # drains toward College Walk: 43.15 at the head of the steps, 43.5 at the foot of the great stair (seconds 204 and 210)
def z_land(x, y):   return Z_LAND            # the broad landing half way up the great stair, where Alma Mater sits
def z_slope(x, y):  return lerp(y, [-68, -60.5, -50], [43.42, 43.55, 44.0])     # the sunken lawns
# Furnald court from the 2017 lidar: brick court, crowned lawn, grass bank up to the upper lawn, bed by the steps, ivy mound, and the lane beside Lerner falling to Broadway
def z_furnald(x, y):return lerp(y, [-187, -178, -150], [39.37, 39.36, 39.49])
def z_flawn(x, y):  return 39.50 + .20 * max(0, 1 - ((x + 86.4) / 5) ** 2)
def z_fbank(x, y):
    z = lerp(x, [-76.6, -75.6, -74.9, -74.2, -73.5, -72.8, -71.4, -66, -60, -54], [39.48, 39.56, 39.73, 40.05, 40.30, 40.50, 40.65, 40.76, 40.86, 40.78]) - lerp(y, [-190, -170], [.14, 0]); return z + (z_south(x, y) + .04 - z) * min(1, max(0, (x + 56) / 4))
def z_fubed(x, y):  return max(lerp(y, [-149.9, -145.6], [39.52, 40.76]), z_fbank(x, y) if x > -76.6 else 0)
def z_fivy(x, y):   return 39.44 + .44 * max(0, 1 - ((x + 85) / 6.6) ** 2) * max(0, 1 - ((y + 186.5) / 2.6) ** 2)
def z_flane(x, y):  return lerp(x, [-118.9, -107, -101.4, -97.8, -95.4, -93, -90.6, -87.5, -84.6, -82.2, -79.8, -77, -73, -70], [37.80, 37.93, 38.0, 38.19, 38.37, 38.56, 38.70, 38.76, 38.98, 39.2, 39.36, 39.42, 39.8, 40.2])
def z_hamilton(x, y): return lerp(y, [-215, -190, -145], [39.5, 39.6, 40.7])
def z_north(x, y):  return lerp(y, [182, 191], [lerp(x, [-60, -44, -36, -28], [47.02, 47.0, 46.95, 46.9]), 46.25]) if x > -36 else lerp(x, [-60, -44, -36], [47.02, 47.0, 46.95])
def z_uramp(x, y):  return lerp(y, [97.8, 103, 110, 116, 122, 124.6], [46.22, 46.4, 46.6, 46.8, 46.95, 46.99])
def z_dodge(x, y):  return 43.9
def z_pit(x, y):    return 38.3
def z_void(x, y):   return 37.0
def z_sramp(x, y):  return lerp(abs(x), [25, 40.4], [47.76, 46.3])
def z_ring(x, y):   return 47.84
def z_cepsr(x, y):  return 47.2
def z_cbed(x, y):   return 47.38
def z_wramp(x, y):  return lerp(x, [-27.3, -16], [46.92, 47.2])
def z_eramp(x, y):  return lerp(x, [17.6, 31], [47.2, 46.3])
def z_eland(x, y):  return 46.8
def z_eng(x, y):    return 46.28
def z_lawnbed(x, y):return 46.66
def z_ebed(x, y):   return 46.74
def z_garden(x, y): return 47.04
def z_fbed(x, y):   return 46.9
def z_sunk(x, y):   return 43.02
def z_nramp(x, y):  return lerp(abs(x - .3), [8.3, 16.2, 22.2], [36.3, 39.4, 43.02])
def z_pbed(x, y):   return 47.4
def z_term(x, y):   return lerp(y, [187.6, 191], [46.28, 46.2])
def z_nterr(x, y):  return 47.1
def z_law(x, y):    return Z_LAW
def z_uris(x, y):   return 47.8
def z_avery(x, y):  return lerp(y, [58.6, 64.2], [46.1, 46.28])   # walks round the Avery-Fayerweather court
def z_schm(x, y):   return 46.28             # before Schermerhorn, level in the lidar points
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
UPPER = unary_union([R(-118.9, -70.6, -50.4, 135), R(-50.4, -49.6, 49.4, 135), R(49.4, -71, 117.9, 135), R(-55.04, -73, -50.05, -69), R(49.05, -73, 54.04, -69)]).difference(R(-22.05, -50, 21.05, -48.5)).difference(R(-119.5, -71.4, -116.6, -61.35)).difference(R(72.5, 99, 99, 136))      # less a yard ten metres down between Schermerhorn and Fairchild, and the screen wall between Dodge and Lewisohn (b_dodge.cpp)
DROPKERB = [(-125.5, y) for y in (-107.4, -106.3, -105.2, -104.1, -103.0)]          # the drive crossing at the Broadway gate
BRICKWALK = broadway.BRICK
add("brick", "upper", UPPER)
add("brick", "upper", R(-55.04, -73, -51, -70.6)); add("brick", "upper", R(-116.6, -71.7, -51, -70.6))      # landing of the plaza stair, and up to Dodge's north wall
PAVE = unary_union([R(-119.4, -61.9, -117.0, -17.2), R(-119.4, -17.2, -117.0, -14.45), R(-119.4, -14.45, -118.35, 17.8), R(-119.4, -187.4, -117.0, -120.9)])   # Broadway's pavement reaches Lewisohn's base, the fence before Earl and the walls of Pulitzer, the café and Furnald
add("brick", "walk", R(-125.46, -120, 124, -89))
add("brick", "south", R(-118.9, -262, 117.9, -120))
add("brick", "walk", R(-118.9, -121.2, -54.9, -119.9))          # the walk's paving falls with it right up to the wall of Journalism
add("limestone", "plaza", R(-51, -89, 50, -48.5))
add("brick", "walk", R(-55.04, -89, -51, -88.3))
add("panel", "eng", unary_union([R(28, 117, 48, 199), R(26.5, 142, 28.5, 190), R(48, 146.9, 117, 173)]))
add("plaza", "north", unary_union([R(-99.5, 124.3, -28, 184), R(-79, 122.5, -54, 124.4), R(-28.5, 157, -25, 191)]))
add("ivy", "garden", R(-28.5, 123.4, -20, 157.5).difference(Point(.27, 125.8).buffer(26.9, 48)))

# ---- College Walk -----------------------------------------------------------
add("hex", "walk", R(-125.46, -108, 124, -101.5))
add("concrete", "walk", R(-125.46, -108.3, -114.8, -101.9))                      # drive crossing at the Broadway gate
for y0, y1 in ((-121, -108.3), (-101.9, -88.9)): add("granite", "walk", R(-118.75, y0, -118.45, y1))
CROSS = ((-49, -42.3), (41.2, 47.4), (-5.3, 4.3)); HEX_S, HEX_N = -114.6275, -94.8725      # the hexagons end in a flush granite strip, set back one brick from the outer face of the kerbs (tour 1290, 1304)
for x0, x1 in CROSS: add("hex", "walk", R(x0, HEX_S, x1, HEX_N))
for y0, y1 in ((-101.5, -94.5), (-115, -108)):
    add("ivy", "walk", R(-113, y0, -49, y1)); add("ivy", "walk", R(47.4, y0, 113, y1))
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
bed(-38, 43.3, -27.5, 60, m="ivy"); add("lawn", "upper", R(26.8, 43.3, 38, 60))
add("concrete", "upper", R(-27.5, 43.6, -13.6, 60)); add("concrete", "upper", R(13.0, 43.6, 26.9, 60))
FBED = [(17.4, 46.4), (18.6, 45.0), (20.2, 44.7), (23.0, 45.0), (24.3, 46.6), (24.6, 51.5), (24.3, 56.2), (23.0, 57.6), (20.6, 57.9), (18.4, 57.2), (17.5, 55.6), (17.9, 53.6), (18.3, 51.4), (17.8, 48.6)]
add("ivy", "fbed", Polygon(FBED)); add("ivy", "fbed", Polygon([(-.6 - x, y) for x, y in FBED]))
add("lawn", "upper", R(-13.5, 43.5, 13.0, 60)); add("ivy", "upper", Polygon([(-.6 + 4.6 * math.cos(a * math.pi / 12), 52.9 + 1.9 * math.sin(a * math.pi / 12) + 1.4 * math.cos(a * math.pi / 12)) for a in range(24)]))
# west upper quad
add("lawn", "upper", R(-84.7, 17.4, -44.4, 39.6)); add("lawn", "upper", R(-85, 41.2, -44.4, 58.2)); add("lawn", "upper", R(-85, 58, -53.6, 63))
add("concrete", "upper", R(-85, 39.6, -44.4, 41.2)); add("concrete", "upper", R(-100, 14.6, -44, 16.6)); add("concrete", "upper", R(-88, -15.6, -44, -14.2))
bed(-99, 45, -87.4, 63.2); bed(-99, 18.5, -87.6, 37); bed(-99.5, -35.6, -88.4, -16.5); bed(-100, -62, -86.4, -43.4, m="mulch")
add("gravel", "upper", R(-84.5, -42, -45, -16.5)); add("gravel", "upper", R(-84.5, -59.6, -56.4, -44.6))
bed(-50.5, -42.2, -44.8, -16.8)
add("lawn", "earlw", R(-118.4, -14.4, -104.4, 17.8)); add("concrete", "earlw", R(-118.4, -.75, -114.4, 2.15)); add("brick", "earlt", R(-104.4, -16.9, -101.8, 17.8)); add("concrete", "earlt", R(-104.4, -8.6, -101.8, 10.2)); add("concrete", "upper", R(-101.8, -8.6, -99.4, 10.2)); add("lawn", "upper", R(-96, -13.5, -76.5, -8.5))
bed(-75, -13.4, -57, -6); bed(-75, 6.5, -57, 13.6)
for x in (-94, -80, -73.6, -55.9, -99.7):
    for u in (-1.04, .34): add("palestone", "upper", R(x + u, 63.4, x + u + .7, 74))      # two bands of slabs with a border of brick between them (tour 432)
# east upper quad
CHAPEL_LAWNS = [[(43.4, 3.6), (56.3, 3.6), (56.3, 8), (59.2, 8), (59.2, 13.6), (43.4, 13.6)], [(43.4, -13.6), (59.2, -13.6), (59.2, -7.8), (56.3, -7.8), (56.3, -3.6), (43.4, -3.6)]]
for c in CHAPEL_LAWNS: add("lawn", "upper", Polygon(c))
bed(60.8, -13.6, 75, -9.6)
add("concrete", "upper", R(43, 13.9, 61, 15.5)); add("concrete", "upper", R(59.5, 8.2, 61, 15)); add("concrete", "upper", R(54, -16.6, 100.4, -13.4)); add("concrete", "upper", R(76, -15, 80.5, -9.5))
AVERY_BEDS = [[(42.3, 17.4), (43.9, 15.9), (54.9, 15.9), (54.9, 33.2), (42.3, 33.2)], [(42.3, 47.4), (54.9, 47.4), (54.9, 62), (42.3, 62)]]
for c in AVERY_BEDS: add("lawn", "upper", Polygon(c))
add("lawn", "upper", R(69.4, -43, 94.6, -16.6)); add("concrete", "upper", R(94.6, -44, 98.7, -16.5)); add("ivy", "upper", pol((69.4, -36.4), (69.4, -23.5), (72.6, -25), (73.8, -31), (72.4, -36.4)))
add("lawn", "upper", R(55.6, -58.9, 94.6, -45.3)); add("lawn", "upper", R(43.3, -42.7, 69.4, -17.2)); add("concrete", "upper", unary_union([R(73.8, -43.6, 75.4, -37), R(69, -38.4, 75.4, -37)]));
add("palestone", "upper", R(55.4, -60.6, 100.3, -58.9)); add("palestone", "upper", R(77.7, -67, 89.4, -66.0)); add("palestone", "upper", R(77.7, -72, 78.4, -66)); add("palestone", "upper", R(54.0, -72.2, 78.4, -71.02)); add("palestone", "upper", R(94.6, -72.2, 117.9, -71.02)); add("palestone", "upper", R(100.5, -71.7, 101.6, -58))
for x, w in ((73.4, 1.1), (80.2, .5), (88.6, .5), (92.3, .5), (96.4, .5)): add("palestone", "upper", R(x - w / 2, -71.5, x + w / 2, -60))      # tour 1204, 1214, 1232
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
for y in (24.2, 28.0, 32.5, 39.3, 44.6, 48.7, 58.1): add("palestone", "avery", R(72.6, y - .24, 100.4, y + .24))
add("palestone", "avery", R(72.6, 60.42, 100.4, 61.38)); add("palestone", "avery", R(72.6, 63.62, 100.4, 64.58))      # each with a slot drain along its middle (tour 802, 806)
for x in (76.3, 96.3): add("palestone", "avery", R(x - .3, 20, x + .3, 60.2))
for x in (81.5, 91.1): add("palestone", "avery", unary_union([R(x - .25, 57.7, x + .25, 60.2), R(x - .25, 20, x + .25, 22.9)]))
for k, z in enumerate(("ct1", "ct2", "ct3", "ct4")): add("courtbrick", z, ns(R(81.0, 57.2 - 1.25 * k, 90.8, 45)))
add("palestone", "ct3", ns(R(81.0, 54.7 - .2, 90.8, 54.7)))
add("courtbrick", "court", R(78.4, 28.4, 93.2, 52.2)); add("courtbrick", "court", R(72.6, 36.4, 78.5, 44.2))
for y in (32.5, 48.1): add("palestone", "court", R(78.4, y - .24, 93.2, y + .24))
for y in (37.85, 42.75): add("palestone", "court", R(76.3, y - .27, 93.2, y + .27))
add("palestone", "court", ns(R(85, 51.95, 87.6, 52.2)))
add("courtbrick", "avery", R(91.6, 35.9, 93.3, 43.3))
add("brick", "schm", R(72.6, 64.2, 118, 76.3)); add("palestone", "schm", R(72.6, 73.9, 101.3, 76.3)); add("palestone", "schm", R(82.7, 71.5, 91.35, 74))      # strip along the wall and round the steps (second 816)
for x in (72.95, 81.9, 91.05, 99.9, 108.55): add("palestone", "schm", R(x - .33, 64.2, x + .33, 74))
# ---- Uris, the round reading room and the plazas to the north (levels from the 2017 city lidar) ----
RC = Point(.27, 125.8)                     # centre of the reading room
def poly(*p): return Polygon(p)
add("brick", "uris", unary_union([R(-40.3, 69.9, -24.3, 76.4), R(-40.3, 76, -34.7, 123.5), R(-40.3, 117, -24, 123.5)]))
add("brick", "uris", unary_union([R(24.7, 69.9, 40.3, 76.4), R(35.1, 76, 40.3, 123.5), R(24, 117, 40.3, 123.5)]))
for y in (72.9, 75.7): add("limestone", "uris", R(-40, y - .22, -24.4, y + .22)); add("limestone", "uris", R(24.8, y - .22, 40, y + .22))
for x in (-34.4, -29.2): add("limestone", "uris", R(x - .22, 70, x + .22, 76)); add("limestone", "uris", R(-x + .4 - .22, 70, -x + .4 + .22, 76))
for i in range(8): add("limestone", "uris", R(-40, 80 + i * 5.4, -34.8, 80.45 + i * 5.4)); add("limestone", "uris", R(35.2, 80 + i * 5.4, 40, 80.45 + i * 5.4))
add("brick", "uris", R(-24.3, 68.9, 24.7, 69.8))
add("concrete", "sramp", R(-40.3, 67.8, -24.3, 69.6)); add("concrete", "sramp", R(24.7, 67.8, 40.6, 69.6))
add("ivy", "north", R(-42.6, 97, -40.4, 124.3))                                   # planting between the ramp and the terrace wall
add("concrete", "uramp", R(-48.4, 97.8, -44.0, 122.4)); add("brick", "uramp", R(-54.7, 122.4, -42.6, 124.3)); add("concrete", "uramp", R(-54.7, 119.0, -48.3, 122.4))
add("concrete", "dodge", R(-54.7, 99, -48.9, 118.9)); add("concrete", "pit", Polygon([(-98.4, 104), (-78, 104), (-78, 122.8), (-84.5, 133), (-98.4, 133)]))
for y, h, xb in ((68.7, .24, 54.6), (73.1, .27, 54.6), (81.9, .25, 54.6), (90.5, .25, 54.6), (99.1, .25, 54.6), (108.3, .25, 54.6), (115.5, .26, 55)): add("limestone", "upper", R(41.0, y - h, xb, y + h))
add("limestone", "upper", R(54.45, 64.4, 55.0, 115.4)); add("limestone", "upper", R(40.85, 69.9, 41.35, 104));
add("limestone", "upper", R(-54.7, 74, -54.1, 98.6)); add("limestone", "upper", R(-55, 73, -45, 73.5))
# Pupin plaza: raised planting beds
PBEDS = ((-83.5, 151, -67.5, 166.5, "lawn"), (-57.5, 151, -42.5, 166.5, "lawn"), (-83.5, 138.5, -67.5, 146, "lawn"), (-50.5, 138.5, -42.5, 146, "ivy"), (-80, 171.5, -72, 176, "ivy"), (-54.5, 171.5, -42.5, 176, "ivy"), (-68.5, 125.2, -57.2, 132.6, "ivy"), (-43.6, 125.3, -34.2, 132.6, "ivy"))
for x0, y0, x1, y1, m in PBEDS: add(m, "pbed", R(x0, y0, x1, y1))
# Schapiro walk and the engineering plaza: brick bands framing pale concrete panels, 3.6 m grid
WALK = R(-26.2, 141, 27.4, 164.6).difference(RC.buffer(27.0, 48))
add("panel", "north", R(-36.6, 139.2, -27.2, 181))
for x in (-36.3, -33.4, -29.8): add("brick", "north", R(x - .4, 139.3, x + .4, 181))
for y in (142.5, 146.2, 149.8, 156.8, 160.2, 163.8, 167.3, 171, 174.5, 178): add("brick", "north", R(-36.6, y - .38, -27.2, y + .38))
add("brick", "north", Point(-33.5, 153.2).buffer(2.4, 24)); add("panel", "north", Point(-33.5, 153.2).buffer(1.55, 24)); add("panel", "north", R(-36, 181, -27.5, 198.3))
add("panel", "cepsr", WALK)
for x in (-23, -19.3, -16, -12.2, -8.6, -5, -1.4, 2.2, 5.8, 9.4, 13, 16.6, 20.2, 23.8): add("brick", "cepsr", R(x - .4, 147, x + .4, 159.7).intersection(WALK))
for y, xa, xb in ((156.7, -16.4, 17), (153.2, 17, 27.4), (149.6, 17, 27.4), (153.2, -26.2, -17)): add("brick", "cepsr", R(xa, y - .4, xb, y + .4).intersection(WALK))
add("brick", "cepsr", R(-26.2, 159.55, 27.4, 160.0).intersection(WALK)); add("limestone", "cepsr", R(-26.2, 156.4, -16.4, 157.35)); add("limestone", "cepsr", R(17, 156.4, 27.4, 157.35))
add("concrete", "wramp", R(-27.3, 157.35, -16, 159.6)); add("concrete", "eramp", R(17.6, 157.35, 31.6, 159.45)); add("panel", "eland", unary_union([R(27.9, 146.4, 31.1, 156.3), R(27.3, 147.2, 28, 149.8)]))
COPING_W = [(-22.6, 141), (-19.9, 145.0), (-17.4, 148.1), (-14.5, 150.3), (-11.5, 151.6), (-8, 152.7), (-5, 153.2), (-3.5, 153.3)]
COPING_E = [(4.1, 153.3), (5.5, 153.2), (8.6, 152.6), (11.9, 151.4), (14.6, 149.8), (17, 148.1), (19.2, 146.2), (21.6, 143.4)]
add("ivy", "cbed", Polygon(COPING_W + [(-3, 152), (-20, 140)]).difference(RC.buffer(27, 48))); add("ivy", "cbed", Polygon(COPING_E + [(20, 142), (4, 151)]).difference(RC.buffer(27, 48)))
add("mulch", "garden", poly((-37.6, 139.1), (-30.2, 139.1), (-30.2, 146), (-26.3, 149.5), (-16.2, 149.5), (-17.4, 148.1), (-22.6, 141), (-27, 136), (-34.2, 132.6), (-37.6, 132.6)))
add("ivy", "garden", poly((19.0, 147.4), (22.4, 148.3), (26.6, 148.1), (28.2, 146.6), (30.8, 146.2), (30.8, 142.6), (24.2, 142.6), (22.6, 143.6)))
add("panel", "cepsr", R(-20.4, 164.3, -15.5, 165.9)); add("ivy", "cbed", R(-26.9, 159.8, -20.3, 165.9)); add("limestone", "cepsr", R(17.3, 159.5, 31.2, 162.6)); add("ivy", "cbed", unary_union([R(21, 162.6, 31.4, 164.4), R(27.9, 164.4, 31.4, 175.2)]))
EGRID = R(28, 117.5, 47.6, 191).union(R(47, 128, 51.5, 174))
for x in (31.75, 34.05, 37.9, 41.15, 44.7, 48.2): add("brick", "eng", R(x - .47, 126.4, x + .47, 190.4 if x < 48 else 168))
for y in (128.2, 131.8, 135.4, 139, 142.6, 146.1, 149.7, 156.7, 160.2, 163.7, 167.3, 170.9, 174.5, 178.1, 181.7, 185.3, 189.9): add("brick", "eng", R(31.4, y - .42, 52.4 if y < 172 else 37.5, y + .42))
add("brick", "eng", Point(44, 172.5).buffer(8.9, 32).difference(R(20, 172.5, 70, 190))); add("brick", "eng", R(41, 117, 78, 126.4)); add("brick", "eng", R(36.8, 178, 37.5, 190.4))
SEAL = R(31.4, 150.3, 40, 156.2).intersection(Point(35.2, 153).buffer(4.4, 32).union(R(31, 150.3, 35.2, 156.2)))
add("panel", "eng", SEAL); add("brick", "eng", Polygon([(31.35, 150.0), (34.9, 150.0), (34.9, 150.35), (31.35, 150.35)])); add("brick", "eng", R(31.0, 146, 31.9, 160))
add("lawn", "lawnbed", R(37.5, 146.5, 47.5, 159.4).difference(Point(35.2, 153).buffer(5.3, 32)))
add("lawn", "ebed", R(27, 127.7, 37.1, 142.3).difference(RC.buffer(32.3, 48))); add("concrete", "void", R(24, 123.4, 34, 141.6).intersection(RC.buffer(32.1, 48)).difference(RC.buffer(29, 48)))
add("concrete", "ring", RC.buffer(27.0, 48).difference(R(-40, 90, 40, 117)))
# terrace over 120th Street: square slabs, grey-white with scattered pink
T0 = 187.655
TERR = unary_union([R(30.6, T0, 37.5, 198.4), R(37.5, 195.3, 118, 198.4)])
add("panel", "term", TERR)
def slab(x, y):                             # which 2 ft slabs are pink: a border, then pale fields of three or four by five
    r = int((198.4 - y) / .61)
    if x < 37.5: i = int((x - 31.2) / .61); return x < 31.2 or i in (0, 5, 6, 10, 11) or r in (0, 3, 9, 15, 16, 17)
    return r == 0 or r > 3 or int((x - 37.5) / .61) % 6 == 5
add("pinkgranite", "term", unary_union([R(x, y, x + .611, y + .611) for x in [31.2 - .61 + k * .61 for k in range(144)] for y in [198.4 - .61 * (r + 1) for r in range(18)] if slab(x + .3, y + .3)]).intersection(TERR))
add("concrete", "nterr", R(-27.6, 190.4, -19, 195.2)); add("concrete", "nterr", R(20.2, 189.6, 28.2, 195.2))
# steps down from both sides of Schapiro to a landing and the ramps along its street front
for s in (0, 1):
    X = lambda a, b: (.6 - b, .6 - a) if s else (a, b)
    for x0, y0, x1, y1, z in ((28.2, 185, 30.25, 199, "sunk"), (22.5, 195.2, 28.2, 199, "sunk"), (8.6, 194.5, 22.5, 197.4, "nramp")): a, b = X(x0, x1); add("concrete", z, R(a, y0, b, y1))
add("lawn", "eng", R(82, 156.4, 98.4, 171.6)); add("concrete", "eng", R(78, 146.9, 105, 156))

# ---- south campus -----------------------------------------------------------
add("limestone", "south", R(-23.2, -123.6, 21.4, -120))
add("ivy", "south", R(-42, -123.9, -23.6, -120.9)); add("ivy", "south", R(21.8, -124.1, 41, -121.2))
add("hex", "south", R(-42.5, -128.6, 41, -123.8)); add("palestone", "south", R(-42.55, -127.7, -42.1, -123.6))
add("hex", "south", R(-12.2, -130.4, 11.2, -123.8)); add("hex", "south", R(-9.3, -204, -4.7, -127)); add("hex", "south", R(3.6, -204, 8.3, -127))
add("ivy", "south", R(-11.9, -201.8, -9.3, -130.4)); add("ivy", "south", R(8.3, -201.8, 10.9, -130.4))      # planted strips with benches, gaps at the two gates
for y0, y1 in ((-133.3, -131.6), (-161.0, -159.2)): add("concrete", "south", R(-12.2, y0, -9.3, y1)); add("concrete", "south", R(8.3, y0, 11.2, y1))
add("hex", "south", R(-9.3, -204, 8.3, -190))
add("limestone", "south", R(-4.95, -190.5, 3.85, -130.0)); add("lawn", "south", R(-4.65, -190.2, 3.55, -130.35)); add("limestone", "south", R(-9.4, -130.35, 8.4, -130.0))
for a, b in ((-131.6, -130.0), (-159.2, -133.3), (-201.8, -161.0)): add("limestone", "south", R(-9.5, a, -9.2, b)); add("limestone", "south", R(8.2, a, 8.5, b))
add("limestone", "land", R(-22.0, -56.76, 21.0, -54.2)); add("limestone", "upper", R(-22.0, -49.77, 21.0, -48.45))                                          # landing right behind the top step of the plaza stairs
add("limestone", "south", R(-3.0, -126.75, 2.1, -125.65))                                     # inscribed slab
add("lawn", "south", unary_union([R(-45.5, -204.2, -10.6, -143.6), R(-42.5, -143.7, -10.6, -127.9)])); add("lawn", "south", R(9.6, -204.2, 41.0, -127.9)); add("lawn", "south", R(41.0, -203.4, 44.9, -142.6))
add("granite", "south", R(-9.9, -201.95, 8.5, -195.8))                                        # Butler Library: apron, terrace, ramps with a planted bed against the wings
add("bluestone", "butler", R(-24.7, -210.6, 23.5, -201.9))
for x0, x1 in ((-43.4, -24.7), (23.5, 43.0)): add("brick", "ramp", R(x0, -208.1, x1, -204.4)); add("ivy", "ramp", R(x0, -211.4, x1, -208.1))

# Furnald side
add("brick", "flane", R(-118.9, -198.6, -70, -185.9)); add("brick", "furnald", R(-99.3, -187.2, -76.6, -149.45)); add("brick", "furnald", R(-100.3, -166.9, -99.25, -164.4)); add("brick", "furnald", R(-80.6, -188.9, -76.6, -186))
add("lawn", "fbank", R(-76.62, -189.2, -51.45, -146.2)); add("mulch", "south", R(-51.45, -189.2, -50.8, -148.3)); add("palestone", "south", R(-94.19, -145.4, -73, -144.45)); add("palestone", "south", R(-77, -146.0, -73, -145.4)); add("limestone", "south", R(-94.19, -144.95, -56.9, -144.5)); add("limestone", "south", R(-74.85, -144.5, -74.6, -136.2)); add("ivy", "south", R(-73, -148.0, -54.6, -146.7))
add("concrete", "south", R(-73, -146.8, -54.9, -144.95)); add("concrete", "south", R(-56.9, -144.95, -54.9, -138.3)); add("limestone", "south", R(-57.0, -144.5, -56.5, -137.05))      # flags under the benches before Journalism and the band that crosses to its corner (aerial, seconds 1884 to 1888)
add("palestone", "south", R(-54.9, -143.5, -45.7, -143.15)); add("palestone", "south", R(-46.75, -141.45, -45.2, -139.95)); add("palestone", "south", R(-54.9, -138.85, -50.3, -138.3)); add("mulch", "south", R(-54.95, -138.3, -49.65, -127.4)); add("palestone", "south", R(-50.8, -190.0, -50.35, -138.3)); add("palestone", "south", R(-50.35, -138.3, -49.25, -137.9)); add("palestone", "south", R(-49.65, -137.9, -49.25, -129.2)); add("palestone", "south", R(-45.9, -189.6, -45.5, -143.3)); add("palestone", "south", R(-45.9, -203.4, -44.3, -189.3))      # stone margins of the walk south
add("palestone", "south", R(-52.0, -164.1, -50.8, -162.9)); add("palestone", "south", R(-45.5, -163.3, -43.4, -161.4))      # sills of the two gaps in its hedges
add("brick", "south", unary_union([R(-53.9, -148.3, -50.8, -144.7), R(-53.2, -148.3, -50.8, -144.0), Point(-53.2, -144.7).buffer(.7)]))      # the cycle stand in the crook of the hedge
add("lawn", "flawn", Polygon([(-91.3, -155.4), (-89.6, -153.6), (-83.1, -153.6), (-81.6, -155.2), (-81.6, -180.0), (-83.2, -181.6), (-89.4, -181.6), (-91.3, -179.6)]))
add("limestone", "flawn", R(-90.1, -156.4, -88.8, -155.8))                                     # flat stone in the lawn beside the lamp
add("ivy", "fubed", R(-98.9, -149.8, -94.19, -145.4)); add("mulch", "furnald", R(-98.9, -157.4, -95.2, -149.8)); add("ivy", "fubed", R(-78.71, -149.8, -73, -145.44))
add("mulch", "fivy", Polygon([(-92.2, -188.7), (-92.2, -185.1), (-82.2, -184.9), (-81.0, -185.5), (-80.5, -186.8), (-80.5, -188.7)]))
# South-east quadrangle: Hamilton's lawn, the court of the Van Amringe memorial and the ground between Butler and John Jay (furniture and planting in src/area_southeast.cpp)
MEM = Point(85.95, -191.02); PB = "concrete"
def line(p, t=.32): return LineString(p).buffer(t / 2, cap_style=2, join_style=2)
HLAWN = Polygon([(50.6, -144.3), (74.9, -144.3), (74.9, -185.2), (71.6, -188.9), (50.6, -188.9)]); SLAWN = Polygon([(50.6, -193.1), (71.8, -193.1), (74.9, -196.6), (74.9, -207.9), (50.6, -207.9)])
add("ivy", "south", R(39.4, -258.2, 44.6, -211.4)); add("ivy", "south", R(49.4, -224.2, 55.0, -207.9)); add("ivy", "south", R(49.4, -254.4, 55.4, -228.9))
add("concrete", "south", R(50.6, -254.6, 55.4, -248.6))
add("lawn", "south", HLAWN); add("lawn", "south", SLAWN); add("mulch", "south", R(49.4, -143.4, 75.7, -145.0)); add("mulch", "south", R(49.4, -189.4, 50.7, -143.4)); add("mulch", "south", R(49.4, -207.9, 50.7, -192.9))
add("mulch", "south", R(50.6, -189.4, 75.4, -188.2)); add("mulch", "south", R(50.6, -193.8, 75.4, -192.8)); add("mulch", "south", R(74.6, -185.2, 75.4, -149.0)); add("mulch", "south", R(74.6, -207.9, 75.4, -196.6))
add("mulch", "south", Polygon([(71.2, -189.4), (75.4, -189.4), (75.4, -184.6)])); add("mulch", "south", Polygon([(71.4, -192.8), (75.4, -192.8), (75.4, -197.4)]))      # beds of lilyturf at the mouth of the cross walk
add("ivy", "south", R(48.8, -138, 54.4, -127.7)); add("ivy", "south", R(72.0, -152.4, 76.6, -145.6)); add("ivy", "south", R(95.6, -152.8, 98.5, -146))
add("ivy", "south", R(55.0, -211.4, 74.9, -207.9))
add("ivy", "south", R(99, -174, 103.8, -158)); add("ivy", "south", R(99, -225, 103.8, -208.6))
for x in (45.1, 49.2):                                          # pale borders of the walk, and the strips across it
    add(PB, "south", R(x - .2, -254.6, x + .2, -138.6))
add("brick", "south", R(48.9, -192.6, 49.5, -189.6)); add("brick", "south", R(48.9, -160.1, 50.7, -158.9)); add("brick", "south", R(48.9, -227.9, 55.4, -224.6)); add("brick", "south", R(41.2, -229.4, 45.4, -223.3)); add(PB, "south", R(46.35, -226.0, 47.85, -224.8))
add(PB, "south", R(44.9, -143.4, 75.6, -143.05)); add(PB, "south", R(44.9, -139.35, 54.6, -139.0)); add(PB, "south", R(49.0, -189.65, 75.6, -189.3)); add(PB, "south", R(49.0, -192.95, 75.6, -192.6))
for y0, y1 in ((-189.3, -145.6), (-262, -192.95)): add(PB, "south", R(75.35, max(y0, -207.9), 75.65, y1))
add("concrete", "south", R(46.4, -250.6, 47.8, -249.5))         # slab set in the brick (second 1616)
# the court: a paved oval of beds round two dark terraces, kerbed in pale stone, open to the memorial in the middle
def arc(r, a0, a1, n=14): return [(round(MEM.x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 3), round(MEM.y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 3)) for k in range(n + 1)]
NCOURT = Polygon([(79.1, -155.6), (81.9, -152.6), (90.1, -152.6), (92.85, -155.6), (92.85, -180.2)] + arc(9.0, 63, 117) + [(79.1, -180.2)])
SCOURT = Polygon([(79.1, -201.8)] + arc(9.0, 243, 297) + [(92.85, -201.8), (92.85, -223.2), (90.1, -226.2), (81.9, -226.2), (79.1, -223.2)])
NPAVE = Polygon([(83.7, -152.5), (87.9, -152.5), (90.1, -156.6), (90.7, -159), (90.7, -179.0), (89.5, -180.4), (82.4, -180.4), (81.25, -179.0), (81.25, -159), (81.8, -156.6)])
SPAVE = Polygon([(82.4, -201.7), (89.5, -201.7), (90.7, -203.2), (90.7, -220.5), (89.6, -223.2), (88.2, -226.3), (83.4, -226.3), (82.2, -223.2), (81.25, -220.5), (81.25, -203.2)])
add("ivy", "vam", NCOURT); add("ivy", "vam", SCOURT); add("ivy", "vam", NCOURT.buffer(-1.3)); add("ivy", "vam", SCOURT.buffer(-1.3)); add("flagstone", "vam", NPAVE); add("flagstone", "vam", SPAVE)
add("granite", "south", MEM.buffer(4.06, 48))
add("brick", "gate114", R(41.4, -262, 55.0, -259.55)); add("brick", "south", R(43.5, -260.75, 44.9, -259.3)); add("brick", "south", R(48.7, -260.75, 50.1, -259.3))     # the two gate piers stand on the upper level
# before John Jay Hall
JJL = Polygon([(58.5, -215.3), (72.9, -215.3), (72.9, -225.2), (58.5, -225.2)])
add("brick", "jj", R(55.0, -262, 75.7, -211.4)); add("brick", "jj", R(54.5, -221.0, 55.1, -211.6)); add("mulch", "jjbed", R(52.6, -224.2, 55.62, -221.0)); add(PB, "jjlawn", JJL); add("lawn", "jjlawn", JJL.buffer(-.45, join_style=2)); add("lawn", "jjlawn", JJL.buffer(-1.6, join_style=2)); add("ivy", "jjlawn", R(55.4, -262, 73.9, -229.75)); add("mulch", "jjlawn", R(55.4, -231.4, 73.9, -229.75)); add(PB, "jjlawn", R(55.4, -229.75, 74.2, -229.45)); add(PB, "jjlawn", R(73.9, -236, 74.2, -229.45))
# Revson plaza over Amsterdam Avenue
# (Revson Plaza and the East Campus terrace are paved, planted and furnished in src/area_revson.cpp)

# ---- stairs: rect, direction of ascent, z at foot / head (function or const) -
STAIRS = []
def stair(r, d, z0, z1, mat="granite", tread=None, both=False):
    STAIRS.append(dict(r=list(r), d=d, z0=z0, z1=z1, mat=mat))
    if both: STAIRS.append(dict(r=[2 * XC - r[2], r[1], 2 * XC - r[0], r[3]], d=d.translate(str.maketrans("EW", "WE")), z0=z0, z1=z1, mat=mat))
stair((-50, -89, 49, -84.2), "N", "walk", Z_PLAZA, "limestone")
stair((-20.8, -61.7, 19.8, -56.75), "N", "plaza", Z_LAND, "limestone"); stair((-20.8, -54.35, 19.8, -49.76), "N", Z_LAND, 46.52, "limestone")   # 10 risers, landing, 9 risers (counted in seconds 206 and 226, lidar)
stair((-15.8, -43, 15, -32.6), "N", 46.52, Z_PORTICO, "limestone")
stair((-23.2, -123.4, 21.4, -120.3), "N", "south", "walk", "limestone"); STAIRS[-1]["tint"] = [255, 240, 224]
stair((50.2, -88.6, 53.4, -75.6), "N", "walk", 46.3)          # by Kent; Dodge's side has a door and sunken yards there
stair((-50.1, -73.0, -41.6, -69.0), "W", 43.38, 46.6, "brick", both=True)                    # brick stairs from the plaza lawns to the terraces beside Dodge and Kent
stair((53.95, -228.1, 55.75, -224.7), "W", "jj", "south", "limestone"); stair((45.3, -259.55, 49.0, -254.7), "N", 38.02, "south", "granite"); STAIRS[-1]["tint"] = [200, 194, 206]        # from the library's side down to John Jay's lawn; the 114th Street gate
stair((-47.5, -122.6, -42.8, -120.1), "N", "south", "walk"); stair((41.6, -123.6, 47, -120.2), "N", "south", "walk")
stair((72.7, 18.1, 100, 19.4), "N", 45.45, 46.0, "brick")
stair((72.7, 44.2, 78.4, 45.9), "S", 46.1, 46.85, "brick"); stair((72.7, 34.7, 78.4, 36.4), "N", 46.1, 46.85, "brick"); stair((91.6, 35.9, 93.3, 43.3), "W", 46.1, 46.85, "brick")
stair((-24.3, 65.0, 24.7, 68.9), "N", "upper", "uris", "pinkgranite"); STAIRS[-1]["tint"] = [206, 190, 188]
stair((-53.9, 99.0, -48.9, 106.4), "S", "dodge", 46.2, "concrete")
stair((28.2, 185, 30.25, 194.6), "S", "sunk", "eng", "concrete"); stair((-29.65, 185, -27.6, 194.6), "S", "sunk", "north", "concrete")
stair((-27.2, 150.0, -26.2, 156.3), "E", "north", "cepsr", "limestone"); stair((27.4, 149.6, 27.9, 156.3), "W", "eland", "cepsr", "limestone"); stair((31.1, 146.6, 32.0, 156.3), "W", "eng", "eland", "limestone")
stair((-4.4, -201.95, 4.95, -200.6), "S", "south", "butler", "limestone")
stair((-114.4, -.75, -110.9, 2.15), "E", 41.85, 43.3); stair((-110.9, -.75, -109.8, 2.15), "E", 43.3, 43.3); stair((-109.8, -.75, -104.4, 2.15), "E", 43.3, 45.5)   # from the Broadway gate to Earl Hall
stair((77.1, -149.75, 94.7, -145.55), "N", "south", "south", "limestone"); STAIRS[-1]["tint"] = [176, 169, 165]      # Hamilton Hall's front steps, darker and warmer than its walls
stair((-94.2, -149.45, -78.7, -145.4), "N", "furnald", 40.70, "limestone"); STAIRS[-1]["tint"] = [214, 202, 182]; stair((-97.2, -187.3, -92.3, -186.0), "N", 38.73, "furnald"); stair((-98.95, -184.2, -97.5, -180.9), "N", 36.66, "furnald")   # Furnald court: broad steps by Jefferson, steps to the lane, area steps

# ---- low walls: polyline, thickness, height above the higher side ------------
WALLS = []
def wall(pts, t, h, mat="granite", base=None, both=False, cap=0.12):
    WALLS.append(dict(p=pts, t=t, h=h, mat=mat, cap=cap))
    if both: WALLS.append(dict(p=[[2 * XC - x, y] for x, y in pts], t=t, h=h, mat=mat, cap=cap))
for x0, x1 in ((-42.3, -23.6), (22.6, 41.6)): add("brick", "walk", R(x0, -120.8, x1, -119.95))      # College Walk runs up to its balustraded walls, which are in src/area_southwest.cpp
add("palestone", "walk", R(41.6, -120.26, 49.2, -118.95)); add("palestone", "walk", R(22.6, -119.95, 41.6, -119.45))      # pale landing before the eastern steps and under the bins and seats by the wall (seconds 1304, 1308)
wall([[-16.6, -43], [-16.6, -31.6]], 1.5, 1.3, both=True)
for x0, x1 in ((-43.0, -24.9), (23.7, 42.6)): wall([[x0, -204.2], [x1, -204.2]], .40, .11, "granite", cap=.05); wall([[x0, -208.25], [x1, -208.25]], .34, .11, "granite", cap=.05)
wall([[-24.6, -203.4], [-24.6, -202.0], [-6.8, -202.0]], .5, 1.30, "granite", cap=.05); wall([[6.1, -202.0], [23.4, -202.0], [23.4, -203.4]], .5, 1.30, "granite", cap=.05)
for x in (-6.225, 5.525): wall([[x, -202.67], [x, -202.28]], 1.15, 1.42, "granite", cap=.05)                     # piers at the head of the steps and of the ramps
for x in (-24.6, 23.4): wall([[x, -203.88], [x, -203.82]], .95, 1.42, "granite", cap=.05); wall([[x, -208.73], [x, -208.67]], .95, 1.42, "granite", cap=.05); wall([[x, -210.5], [x, -209.2]], .5, 1.30, "granite", cap=.05)
# pale stone kerbs round the beds beside Low, the chapel court lawns and the lawn between Buell, Philosophy and Kent
def kerb(c, t=.24, h=.09): c = [list(q) for q in c]; WALLS.append(dict(p=c + [c[0]], t=t, h=h, mat="limestone", cap=.1))
def inset(c, d): return [[round(x, 2), round(y, 2)] for x, y in Polygon(c).buffer(-d, join_style=2).exterior.coords]
def box4(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
for c in BEDS_E + CHAPEL_LAWNS + AVERY_BEDS + [box4(26.8, 43.3, 38.2, 60)]: kerb(c)
WALLS.append(dict(p=[[56.8, -17.2], [43.3, -17.2], [43.3, -42.7], [69.4, -42.7], [69.4, -17.2], [58.95, -17.2]], t=.24, h=.09, mat="limestone", cap=.1))      # Buell's bed, open where the ramp to its north door leaves the walk
kerb(box4(69.4, -43, 94.6, -16.6), .3, .07); kerb(box4(55.6, -58.9, 94.6, -45.3)); kerb([(61, 9.2), (76.6, 9.2), (77.6, 10.2), (77.6, 12.4), (76.8, 13.2), (61, 13.2)]); kerb(box4(60.8, -13.6, 75, -9.6))

# ---- clipped hedges: polyline, width, height ---------------------------------
HEDGES = []
def hedge(pts, w=1.1, h=1.0, both=False):
    HEDGES.append(dict(p=pts, w=w, h=h))
    if both: HEDGES.append(dict(p=[[2 * XC - x, y] for x, y in pts], w=w, h=h))
def hring(x0, y0, x1, y1, w=1.0, h=.95): hedge([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], w, h)
hedge([[-43.7, -203], [-43.7, -189.9], [-45.1, -189.0], [-45.1, -163.3]], 1.4, 1.15); hedge([[-45.1, -161.4], [-45.1, -144.1], [-42.25, -144.1], [-42.25, -135.5]], 1.4, 1.15); hedge([[-42.1, -134.3], [-42.1, -128.6], [-11.4, -128.6], [-11.4, -131.5]], 1.2, .95); hedge([[-11.4, -133.4], [-11.4, -159.1]], 1.2, .95); hedge([[-11.4, -161.1], [-11.4, -202.2]], 1.2, .95)
hedge([[43.85, -203.0], [43.85, -160.3]], 1.7, 1.02); hedge([[43.85, -158.7], [43.85, -143.4], [40.4, -143.4], [40.4, -135.4]], 1.6, 1.0); hedge([[40.4, -133.9], [40.4, -128.6], [10.4, -128.6], [10.4, -131.5]], 1.2, .95); hedge([[10.4, -133.4], [10.4, -159.1]], 1.2, .95); hedge([[10.4, -161.1], [10.4, -202.2]], 1.2, .95)
hedge([[-23.9, -201.1], [-12.4, -201.1]], 1.1, 1.0); hedge([[11.4, -201.1], [22.9, -201.1]], 1.1, 1.0); hedge([[-42.6, -203.4], [-25.4, -203.4]], 1.0, .75); hedge([[24.2, -203.4], [42.2, -203.4]], 1.0, .75)      # against the terrace wall of the library
hedge([[44.0, -230.6], [44.0, -254.2]], 1.2, 1.03); hedge([[44.0, -213.0], [44.0, -222.4]], 1.2, 1.03)      # both sides of the walk between the library and John Jay Hall
hedge([[49.85, -230.6], [49.85, -247.7], [53.4, -247.7]], .85, 1.0); hedge([[50.0, -229.0], [55.0, -229.0]], .9, .98); hedge([[50.0, -223.9], [50.0, -209.0]], 1.0, 1.05); hedge([[51.0, -223.9], [53.6, -223.9]], .85, .98)
hedge([[55.6, -230.75], [73.6, -230.75], [73.6, -234.6]], .8, 1.2)
hedge([[-70.5, -187.95], [-55.0, -187.95]], 1.8, 1.2); hedge([[-54.5, -188.5], [-50.45, -188.5]], 1.9, 1.25); hedge([[-51.1, -187.6], [-51.1, -164.1]], 1.35, 1.1); hedge([[-51.1, -162.9], [-51.1, -148.4]], 1.35, 1.08);      # the hedges of this quarter: ends, widths and tops from the 2017 lidar
hedge([[-54.1, -137.4], [-52.0, -137.4]], 1.2, .8); hedge([[-54.35, -148.4], [-54.35, -145.1], [-53.6, -144.0], [-50.7, -144.0]], 1.4, .97); hedge([[-73.2, -147.8], [-55.0, -147.8]], 2.1, 1.05); hedge([[-97.15, -157.0], [-97.15, -149.9]], 1.9, .98); hedge([[-70.8, -187.0], [-70.8, -168.2], [-70.55, -167.6], [-70.55, -153.8]], 1.9, 1.1)
hedge([[50.0, -188.9], [50.0, -160.3]], 1.2, 1.02); hedge([[50.0, -158.7], [50.0, -144.1], [72.9, -144.1]], 1.4, .97)          # Hamilton's lawn, cut across at the corner by the cross walk
hedge([[75.2, -149.4], [75.2, -184.6]], .9, 1.05); hedge([[74.75, -185.0], [71.9, -188.3]], .95, 1.0); hedge([[70.8, -188.85], [51.2, -188.85]], .85, .97)
hedge([[50.0, -193.4], [50.0, -207.6]], 1.2, 1.02); hedge([[51.2, -193.2], [70.9, -193.2]], .8, .95); hedge([[72.0, -193.6], [74.75, -196.9]], .95, 1.0); hedge([[75.15, -197.4], [75.15, -207.7]], .9, 1.0)
hring(-38.4, -42.4, -27.4, -26.2); hring(-23.4, -42.4, -17.2, -32); hedge([[-38.3, -5.6], [-38.3, -21.6], [-28.8, -21.6]], 1.0, 1.0)
for k in (0, 1, 4, 5): hedge(inset(BEDS_E[k], .62), .82, .84)
hedge([[33.0, -5.35], [37.55, -5.35], [37.55, -23.05], [28.3, -23.05], [24.6, -19.9]], .82, .84); hedge([[33.0, 5.35], [37.55, 5.35], [37.55, 23.15], [28.1, 23.15]], .82, .84)
hedge(inset(box4(26.8, 43.3, 38.2, 60), .62), .82, .84)
hedge([[-28.5, 27.5], [-37.8, 27.5], [-37.8, 38.2], [-28.5, 38.2], [-28.5, 27.5]], 1.0, .55)
hedge([[52.9, 63.2], [50.4, 62.4], [47.6, 60.7], [45.6, 58.9], [44.4, 57.1], [43.4, 54.6], [43.1, 52], [43.1, 43.2]], .95, .85); hedge([[45, 39.9], [45, 17]], .9, .85)
hring(-55.8, -12.4, -44.6, 14.4)
hedge([[-84.4, 17.6], [-44.8, 17.6], [-44.8, 39.2]], 1.0, 1.0); hedge([[-44.8, 41.6], [-44.8, 57.6], [-53.2, 57.6]], 1.0, 1.0); hedge([[-84, 62.8], [-54.4, 62.8]], 1.4, 1.1); hedge([[-99, 62.8], [-87.8, 62.8]], 1.4, 1.1)
hring(-84.2, -41.8, -45, -16.8); hring(-84.4, -60, -56.2, -44.6)
for s in (1, -1): hedge([[44.0, s * 4.4], [44.0, s * 13.0], [58.6, s * 13.0], [58.6, s * 8.6]], .8, .8)
for c in AVERY_BEDS: q = inset(c, .6); hedge(q, .8, .8)
hedge([[43.9, -42], [43.9, -17.8], [56.2, -17.8]], .8, .8)
hedge([[61.4, -13], [74.4, -13]], 1.0, .9)
hedge([[84, -46], [56.3, -46], [56.3, -58], [71.4, -58]], .9, .95); hedge([[87.2, -46], [94, -46]], .9, .95); hedge([[73, -58], [77.2, -58]], .9, .95); hedge([[96, -58], [100, -58]], .9, .95)

# ---- point features ----------------------------------------------------------
P = []      # kind, x, y, heading (deg, 0 = facing -Y / south), zone
def pt(kind, x, y, h=0, zone=None, both=False, **k):
    P.append(dict(k=kind, x=x, y=y, h=h, **k))
    if both: P.append(dict(k=kind, x=2 * XC - x, y=y, h=-h, **k))
pt("alma_mater", XC, -53.4); pt("sundial", -.65, -120.7); pt("lion", -48.6, 61.4, 90)
pt("fountain", -23.75, -71.25, both=True); pt("jefferson", -86.32, -145.44, 0)
pt("tempietto", 85.95, -191.02); pt("urn", -22.6, -48.9, both=True); pt("flagpole", 41.2, -46.3); pt("flagpole", -41.2, -46.5)
pt("bronzelamp", -17.0, -42.0, both=True); pt("thinker", 86.2, -39.8, -90);
pt("reclining", -72.6, 59.8, 0); pt("exedra", 36.2, 0, 90); pt("exedra", -37.4, 0, -90); pt("letrobe", -49.8, 0)
# lamp posts along the walks (positions of the shadows in the aerial)
# Positions and heights from the city's lidar survey (every free-standing lamp leaves 1 to 14 returns at its top, 4.0 to 4.3 m above the ground), checked
# against the walk film; under the trees of College Walk and in the courts from the film and the shadows in the aerial alone. Three patterns, all 4.2 m: the default has a
# fluted casing at its foot (College Walk, South Field, the courts); t="b" two stacked mouldings (Low, Butler, the upper campus); t="c" a vase foot (Schapiro). s: scale, top: level of the tip.
for x, y in ((-37.15, -100.35), (-23.45, -95.83), (-10.0, -100.0), (-37.25, -113.85), (-23.6, -109.3), (-9.95, -114.05), (9.4, -96.05), (23.0, -100.15), (9.32, -109.41), (23.28, -114.08), (36.6, -109.3)): pt("lamp", x, y)      # lawns of Low Plaza
pt("lamp", 36.6, -95.95, off=1)                      # dark at 1284 while all the others burn
for x in (-65.3, -78.1, -90.9, -103.7): pt("lamp", x, -100.4); pt("lamp", x, -109.3)          # the Broadway half zigzags between the road and the walls (seconds 40 to 160 and 2112 to 2176)
for x in (-59.0, -71.8, -84.6, -97.5, -110.0): pt("lamp", x, -95.6); pt("lamp", x, -114.3)
pt("lamp", -55.3, -109.1)
for x, y in ((67.0, -95.6), (74.3, -100.4), (81.5, -95.6), (88.6, -100.4), (96.0, -95.6), (103.2, -100.4), (55.0, -109.3), (67.1, -114.05), (82.0, -114.3), (96.3, -114.3), (103.2, -109.3)): pt("lamp", x, y)      # the Amsterdam half, from seconds 1290 to 1300 only
for x in (-31.93, -20.71, 20.27, 31.5): pt("lamp", x, -128.05)      # South Field: along the north hedge (1868, 1878)
for y in (-129.35, -144.5, -159.9, -175.1, -190.3): pt("lamp", -10.2, y); pt("lamp", 9.5, y)      # both sides of the middle walk, 15.3 m apart
pt("lamp", 49.9, -129.7)                             # in the bed at Hamilton's west end
for x, y in ((-51.24, -149.95), (-51.2, -162.3), (-51.25, -174.88), (-51.29, -187.66)): pt("lamp", x, y, s=.95)      # in the west hedge of the west walk
for x, y in ((50.7, -157.65), (50.88, -175.7), (50.72, -188.45)): pt("lamp", x, y)      # and of the east walk
pt("lamp", -51.6, -124.4, t="b")                    # between the two stone piers at the end of Journalism (1868 to 1878)
pt("lamp", 9.05, -201.1, t="b"); pt("lamp", -10.4, -201.0, t="b")
for x, y in ((20.7, 35.0), (-21.1, 35.0), (28.0, 43.4), (11.0, 33.9), (-7.0, 36.0), (28.2, 58.9)): pt("lamp", x, y, t="b")      # north of Low (348, 352, 390 to 398)
for x, y in ((13.45, 58.7), (-13.55, 58.7)): pt("lamp", x, y)      # before Uris (372 to 382)
for x, y in ((-45.7, 38.7), (-45.7, 42.6)): pt("lamp", x, y, off=1)              # either side of the path to Mathematics, both dark at 412 and 436
for x, y in ((-36.9, 20.8), (-36.7, 4.5), (-36.7, -4.5), (-36.5, -22.0)): pt("lamp", x, y, t="b")      # west of Low (404 to 408); none north of these, see 418
for x, y in ((37.72, -7.5), (37.74, 6.5), (37.9, 21.6), (36.4, -23.2), (24.55, -19.85)): pt("lamp", x, y, t="b")
for x, y in ((-45.1, -16.87), (-45.14, -13.0), (-45.2, -29.3), (-57.7, -13.0), (-57.5, 13.5), (-71.1, -16.8), (-58.1, -42.9), (-70.9, -42.7), (-84.3, -42.55), (-84.0, -51.8), (-75.9, 24.0), (-86.6, 32), (-86.6, 52), (-90, 64), (54.0, -46.4)): pt("lamp", x, y, t="b")      # round Earl Hall, Lewisohn and Dodge
for x, y in ((98.3, -12.85), (61.4, -13.3), (61.8, 12.9), (74.6, 12.6), (104, 12), (84.2, -57.3), (84.25, -46.35), (69.2, -60.0), (69.1, -46.5)): pt("lamp", x, y)      # round the chapel; at the four corners of the lawn before Kent (868, 880, 924, 1216)
for x, y in ((-40.48, 131.77), (-36.83, 138.89), (-29.69, 146.06), (-26.2, 149.6), (-26.16, 160.2), (-26.04, 156.67)): pt("lamp", x, y, top=51.92)      # on the brick piers of the Pupin plaza (516, 528, 534)
for x, y in ((-15.8, 156.63), (16.62, 156.67), (30.92, 156.52), (30.94, 149.45), (30.92, 145.84), (30.95, 159.95), (30.83, 182.76), (36.92, 142.1)): pt("lamp", x, y, t="c", s=1.08)
for x, y in ((-75.46, -150.0), (-75.46, -162.3), (-75.44, -174.9), (-76.3, -187.5), (-90.7, -178.0), (-90.0, -156.5)): pt("lamp", x, y, s=.95)      # Furnald's court (1890, 1912, 1934, 1958)
for x, y in ((-49.6, -216), (51.0, -213.4), (89.1, -205.2), (82.0, -205.2), (89.0, -221.3), (82.1, -221.3),
             (74.1, -164.2), (74.1, -178.8), (74.4, -188.1), (74.0, -201.0), (74.2, -212.4), (86.1, -200.0), (86.0, -182.4)):      # courts and Hamilton's lawn: triangulated in seconds 1336 to 1576; the last two stand on either side of the tempietto (1510 to 1518)
    pt("lamp", x, y)
for x, y in ((88.8, -160.4), (81.5, -160.4), (89.4, -177.0), (82.0, -176.6)): pt("lamp", x, y, off=1)      # the paved court before Hartley: still unlit from 1390 to 1488
# benches: long granite/wood benches by the lawns and walks
for y in (-136.6, -152, -167.6, -182.6): pt("bench_stone", -10.0, y, 90); pt("bench_stone", 9.0, y, -90)
for x in (-37, -30, -23): pt("bench_stone", x, -127.2, 0)
for x in (22, 29, 36): pt("bench_stone", x, -127.2, 0)
for x, y, h in ((-33.6, -60.4, 0), (32.6, -60.4, 0), (-14.2, 50, 90), (-14.2, 56, 90), (13.6, 50, -90), (13.6, 56, -90), (-72, 58.2, 0), (25.4, -22.4, 42), (-88.2, 22, 90)): pt("bench_stone", x, y, h)
for x, y in ((89, 164), (91, 168), (95, 162)):
    pt("cafetable", x, y)
for x, y in ((-92.05, -177.6), (-91.95, -176.6), (-91.8, -175.6), (-20, -92), (20, -92), (-41.8, -44), (41, -44), (-46, 60.5), (-43, 64), (40.6, 62), (-55, 66), (103, 14), (-101, 15.4)):
    pt("trash", x, y)
for x, y in ((79.3, -153.6), (79.9, -153.0), (80.5, -152.4), (92.6, -153.6), (92.0, -153.0), (91.4, -152.4), (79.75, -181.9), (80.35, -182.45), (92.25, -224.65), (91.7, -225.25), (74.6, -210.4), (47.9, -196)): pt("trash", x, y)      # Van Amringe court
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
         [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)] for x0, x1 in ((-112.7, -49.3), (47.7, 112.7)) for y0, y1 in ((-101.2, -94.8), (-114.7, -108.3))]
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
          (-19.7, -33.8, 11, "Fastigiate Hornbeam"), (19.6, -33.8, 11, "Fastigiate Hornbeam"), (33.4, -12.6, 8, "Dogwood"), (33.6, 14, 8, "Dogwood"), (33.7, -6.6, 6, "Dogwood"), (50.8, -17.9, 13, "Dogwood"), (20.1, 51, 12, "Purple Plum"), (-20.5, 52.4, 11, "Purple Plum"),
          (-79, 45, 24, "Japanese Zelkova"), (-74, 36, 26, "Japanese Zelkova"), (-72.1, 53, 22, "Honeylocust"), (-59, 51.2, 24, "American Elm"), (-62.7, 25, 31, "Spreading Elm"), (-53.6, 31.5, 9, "Yoshino Cherry"), (-95, 52, 16, "Honeylocust"), (-94, 28, 14, "Saucer Magnolia"),
          (91.3, -26.9, 30, "Gnarled Elm"), (92, -56.5, 24, "Spreading Elm"), (82, -33.4, 29, "American Elm"), (68.5, -18.9, 28, "Spreading Elm"), (89, -48.6, 26, "Spreading Elm"), (57.4, 10.9, 24, "Fan Hornbeam"), (57.0, -12.2, 25, "Fan Hornbeam"),
          (48.6, 20.4, 16, "Japanese Maple"), (48.8, 30.0, 14, "Japanese Maple"), (48.6, 51.4, 15, "Japanese Maple"), (48.8, 58.4, 15, "Japanese Maple"), (113, 8, 16, "Honeylocust"), (113, -6, 14, "Honeylocust"), (-50, -5, 12, "Saucer Magnolia"), (-50, 8, 12, "Saucer Magnolia"), (-110, 8, 10, "Dogwood")]
# before Hamilton, Hartley, Wallach and John Jay (frames 1336 to 1710), the court of Furnald and Journalism (1888 to 2016), the lawns
TREES += [(66.5, -149.3, 40, "Gnarled Elm"), (80.4, -156.6, 22, "American Elm"), (91.6, -158.8, 28, "Spreading Elm"), (80.2, -165.6, 22, "American Elm"), (92.0, -168.9, 24, "Spreading Elm"), (79.95, -178.2, 22, "American Elm"), (91.6, -178.9, 20, "American Elm"), (80.1, -204.3, 17, "American Elm"), (91.1, -204.1, 24, "American Elm"), (79.9, -214.2, 18, "American Elm"), (90.9, -213.8, 26, "Spreading Elm"), (91.5, -222.1, 17, "American Elm"), (80.0, -222.2, 9, "Callery Pear"), (72.2, -210.0, 11, "Crabapple"),
          (53.6, -196.5, 13, "Honeylocust"), (58.5, -211, 11, "Crabapple"), (43.3, -212.3, 15, "American Elm"), (51.8, -222, 9, "Crabapple"), (53, -234.6, 11, "Crabapple"), (51.8, -242.6, 22, "Spreading Elm"), (52.3, -239.2, 10, "Crabapple"),
          (-86.3, -165.7, 22, "American Elm"), (-86.6, -185.6, 26, "American Elm"), (-86.6, -156.4, 15, "Japanese Maple"), (-57.5, -183, 17, "Copper Beech"), (-57, -152.5, 16, "Copper Beech"), (-73, -151.4, 9, "Yoshino Cherry"), (-72.5, -185, 9, "Yoshino Cherry")]
# the court before Pupin (frames 500 to 524): grey cherries in the middle bed, a plum still dark red with leaves in the small one, two by the lift house
TREES += [(-54.6, 163, 13, "Yoshino Cherry"), (-54.4, 154.6, 11, "Yoshino Cherry"), (-46, 162.4, 13, "Yoshino Cherry"), (-46.2, 154.4, 12, "Yoshino Cherry"), (-50.2, 158.6, 11, "Yoshino Cherry"), (-46, 143, 11, "Purple Plum"), (-76, 143, 11, "Yoshino Cherry"), (-76, 159, 9, "Yoshino Cherry"), (-60.2, 125.4, 11, "Crabapple"), (-61, 130.4, 12, "Crabapple")]
# evergreens: x, y, height, kind (without a kind a loose cone). The big evergreens by the statue of Jefferson are in b_furnald.cpp, those of Hamilton Hall in b_hamilton.cpp, of Hartley in b_hartley.cpp
CONIFERS = [(-41.05, -122.75, 3.05), (-24.5, -122.75, 3.05), (40.34, -122.7, 3.6), (23.5, -122.75, 3.05), (-68, -6, 5), (-24.6, 147, 4.6), (-23, 160.5, 5.6, "holly"), (68.3, -27.6, 6.3), (60.35, -22.75, 1.2), (55.5, -22.7, 1.3)]      # the last: the dark spruce in the corner of Buell (916 to 920), clipped cones by its north door
TREES += [(-81, 173.5, 9, "Yoshino Cherry"), (-44.5, 174, 9, "Yoshino Cherry"), (29.6, 172.6, 4, "Saucer Magnolia")]
# clipped evergreens and loose shrubs in the raised beds
hedge([[29.4, 164], [29.4, 175]], 1.7, .95); hedge([[22.5, 163.6], [28, 163.6]], 1.3, .7); hedge([[-25.6, 161.2], [-22, 161.2]], 1.2, .55)
hedge([[round(35.2 + 6.3 * math.cos(a), 2), round(153 + 6.3 * math.sin(a), 2)] for a in (-1.02, -.7, -.35, 0, .35, .7, 1.02)], 1.3, .62)
hedge([[38.2, 147.2], [46.9, 147.2]], .8, .22); hedge([[46.9, 147.2], [46.9, 158.7]], .8, .22); hedge([[39.4, 158.7], [46.9, 158.7]], .8, .22); hedge([[38.6, 157.6], [40.8, 157.6]], 1.6, .75); hedge([[44.1, 152.3], [46.1, 152.3]], .45, .22); hedge([[44.1, 154.1], [46.1, 154.1]], .45, .22); hedge([[44.1, 152.3], [44.1, 154.1]], .45, .22)
for x, y, h in ((-45, 139.6, .8), (-47.4, 140.2, .6), (-49, 144, .7), (-44.2, 143.6, .9), (-39.5, 131.6, .8), (-37.6, 131.4, .7), (-59, 131.4, .8), (-61.6, 131.2, .7), (-52, 175, .7), (-48.4, 175, .8), (-78, 175, .7), (-74, 175, .7), (-22, 142.8, .6), (-20.2, 145.6, .55), (-15.8, 148.6, .5), (20.6, 147, .6), (28.5, 144, .6)): hedge([[x - .55, y], [x + .55, y]], 1.0, h)
hedge([[-13.0, 45.2], [-13.0, 59.6]], 1.1, .75); hedge([[12.5, 44.4], [12.5, 59.6]], 1.1, .75); hedge([[18.6, 46.5], [19.9, 46.5]], 1.3, 1.05); hedge([[-20.5, 46.5], [-19.2, 46.5]], 1.3, 1.05)
TREES += [(11.9, -199.4, 4, "Dogwood"), (-13.4, -199.4, 4, "Dogwood"), (28.4, -209.3, 3, "Dogwood"), (-28.6, -209.3, 3, "Dogwood")]      # small bare trees before the library windows
add("ivy", "south", R(40, -214.9, 44.2, -210.9))      # the bed at the library's corner runs on to the end of the walk
for x, y in [t[:2] for t in TREES] + [c[:2] for c in CONIFERS]:      # no tree grows out of paving: where a trunk meets it, an open pit of earth
    top = [(s, z) for s, z, g in S if g.intersects(R(x - .05, y - .05, x + .05, y + .05))][-1:]
    if top and top[0][0] not in ("lawn", "ivy", "mulch", "gravel"): add("mulch", top[0][1], R(x - .8, y - .8, x + .8, y + .8))

# ---- edges between surfaces -------------------------------------------------
# Laid by src/area_edging.cpp. k = "strip": flush granite slabs along the line p (x0, y0, x1, y1), w wide, slabs about l long, rows side by side; nb: no brick border
# beside it. k = "band": courses of brick (s stretcher, S soldier) centred on the line, or to its left (at = 1) or right (at = -1). The border of stretcher, soldier,
# stretcher along every strip and kerb that meets brick is added by the engine, and so are the kerbs (WALLS up to 12 cm high).
# Every narrow pale band of the plan above becomes such a strip, whoever moves it.
EDGING = []
def strip(x0, y0, x1, y1, w, l=1.25, rows=1, **k): EDGING.append(dict(k="strip", p=[round(q, 3) for q in (x0, y0, x1, y1)], w=round(w, 3), l=l, rows=rows, **k))
def band(x0, y0, x1, y1, c="sSssSs", **k): EDGING.append(dict(k="band", p=[round(q, 3) for q in (x0, y0, x1, y1)], c=c, **k))
def kerb_(p, w=.16, h=.11, r=.36, closed=False): EDGING.append(dict(k="kerb", p=[[round(q, 3) for q in c] for c in p], w=w, h=h, r=r, closed=closed))      # p: outer face, the bed on its left; h may be [first, last]
def iron(k, x, y, w=.6, d=.3): EDGING.append(dict(k=k, p=[round(q, 3) for q in (x - w / 2, y, x + w / 2, y)] if w >= d else [round(q, 3) for q in (x, y - d / 2, x, y + d / 2)], w=min(w, d)))      # grate, drain or cover: middle, size along x and y
SOFT, PAVED = ("lawn", "ivy", "mulch"), ("brick", "courtbrick", "hex")
KERBS = [((-40, 26, -26, 40), .28, .20)]      # beds whose kerb is not the usual one: x0, y0, x1, y1, width, height (tour 402)
RAISED = [((-46.2, -190.5, -45.2, -143.0), .30, (.05, .30)), ((44.6, -190.2, 45.6, -143.0), .30, (.04, .10))]      # flush strips of the plan that the film shows as kerbs growing out of the walk (tour 1850, 1706): heights at the north and the south end
def edges():
    polys = lambda g: [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]; lines = lambda g: [g] if g.geom_type == "LineString" else [p for q in getattr(g, "geoms", []) for p in lines(q)]
    seen = None; stairs = unary_union([box(*s["r"]) for s in STAIRS]); vis = []
    for surf, zone, g in reversed(S): vis.append((surf, zone, (g if seen is None else g.difference(seen)).difference(stairs))); seen = g if seen is None else seen.union(g)
    # every narrow pale band
    WIDE = dict(palestone=1.36, limestone=1.12, granite=1.12, concrete=1.12); laid = []
    def one(p, surf):
        q = p.minimum_rotated_rectangle
        if q.geom_type != "Polygon" or q.is_empty or q.area < .05: return
        c = list(q.exterior.coords); a = math.dist(c[0], c[1]); b = math.dist(c[1], c[2]); mid = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2); w, L, (m, n) = (a, b, (mid(c[0], c[1]), mid(c[2], c[3]))) if a < b else (b, a, (mid(c[1], c[2]), mid(c[3], c[0])))
        if p.area < .93 * q.area:      # a frame, an angle, a comb: take the longest straight arms out of it one after the other
            c = [*p.exterior.coords, *(v for i in p.interiors for v in i.coords)]; xs, ys = sorted({round(v[0], 3) for v in c}), sorted({round(v[1], 3) for v in c})
            if len(xs) > 40 or len(ys) > 40 or sum(abs(a[0] - b[0]) > .01 and abs(a[1] - b[1]) > .01 for k in [p.exterior, *p.interiors] for a, b in zip(k.coords, k.coords[1:])) > 0: return
            while True:
                best = None; P = p.buffer(.004)
                for v, u, f in ((xs, ys, 0), (ys, xs, 1)):
                    for i in range(len(v)):
                        for j in range(i + 1, len(v)):
                            if not .16 < v[j] - v[i] < WIDE[surf]: continue
                            k = 0
                            while k < len(u) - 1:
                                m = k
                                while m < len(u) - 1 and P.contains(box(v[i], u[m], v[j], u[m + 1]) if not f else box(u[m], v[i], u[m + 1], v[j])): m += 1
                                if m > k and u[m] - u[k] > max(1., 1.5 * (v[j] - v[i])) and (best is None or (u[m] - u[k], v[j] - v[i]) > best[0]): best = (u[m] - u[k], v[j] - v[i]), box(v[i], u[k], v[j], u[m]) if not f else box(u[k], v[i], u[m], v[j])
                                k = max(m, k + 1)
                if best is None: return
                one(best[1], surf); p = p.difference(best[1].buffer(.002, join_style=2))
                if p.geom_type != "Polygon": [one(h, surf) for h in polys(p) if h.area > .1]; return
        if not .16 < w < WIDE[surf] or L < max(1.0, 1.5 * w): return
        laid.append(q); x, y = (m[0] + n[0]) / 2, (m[1] + n[1]) / 2
        for (x0, y0, x1, y1), kw, h in RAISED:
            if x0 < min(m[0], n[0]) and max(m[0], n[0]) < x1 and y0 < y < y1 and L > 2 * w:
                if (m[1] < n[1]) == (x < 0): m, n = n, m      # the bed lies on the left: walk west of it at x < 0, east of it at x > 0
                H = lambda y: h[0] + (h[1] - h[0]) * (-143 - y) / 47; o = w / 2 if x < 0 else -w / 2; kerb_([(x - o, m[1]), (x - o, n[1])], kw, [round(H(m[1]), 3), round(H(n[1]), 3)], .03); return
        strip(*m, *n, w, 1.25 if w < .75 else 1.0, 2 if w > .84 else 1)
    for surf, zone, g in vis:
        if surf not in WIDE or zone in ("void", "pit", "sunk", "nramp"): continue
        for p in polys(g):
            one(p, surf)
    # a kerb round every bed and lawn that meets brick or hexagons and has none in WALLS
    soft = unary_union([g for s_, z, g in vis if s_ in SOFT]).buffer(.004).buffer(-.004); soft = unary_union([p for p in polys(soft) if p.area > 5]); paved = unary_union([g for s_, z, g in vis if s_ in PAVED])
    from shapely.ops import linemerge
    have = unary_union([LineString(w["p"]).buffer(w["t"] / 2 + .30) for w in WALLS if len(w["p"]) > 1] + [stairs.buffer(.2)] + [R(-113, -115, 113, -94.5)]); edge = soft.boundary.intersection(paved.buffer(.012)); own = edge.difference(have)
    own = lines(linemerge(own)) if own.geom_type == "MultiLineString" else lines(own); done = []
    for l in own:
        l = l.simplify(.03)
        if l.length < .9: continue
        c = list(l.coords); closed = l.is_ring and len(c) > 3; c = c[:-1] if closed else c; k = max(range(len(c) - 1), key=lambda k: math.dist(c[k], c[k + 1])); a, b = c[k], c[k + 1]; d = math.dist(a, b); m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / d * .1, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * .1)
        if not soft.contains(Point(m)): c = c[::-1]
        w, h = next(((w, h) for (x0, y0, x1, y1), w, h in KERBS if x0 < l.centroid.x < x1 and y0 < l.centroid.y < y1), (.16, .11)); kerb_(c, w, h, .36 if w < .2 else .05, closed); done.append(l)
    # herringbone ends in its border of stretcher, soldier, stretcher against slabs and concrete too
    brick = unary_union([g for s_, z, g in vis if s_ == "brick" and z in ("upper", "south", "walk", "plaza", "avery", "furnald", "ramp", "vam")]); hard = unary_union([g for s_, z, g in vis if s_ in ("concrete", "flagstone", "palestone", "limestone", "granite", "bluestone", "plaza", "courtbrick") and z not in ("eng", "term", "cepsr", "north", "pit", "ring")]).difference(unary_union(laid).buffer(.02))
    e = brick.boundary.intersection(hard.buffer(.01)).difference(stairs.buffer(.1)).difference(unary_union([LineString(w["p"]).buffer(w["t"] / 2 + .10) for w in WALLS if len(w["p"]) > 1])).simplify(.02)
    for l in lines(linemerge(e)) if e.geom_type == "MultiLineString" else lines(e):
        for a, b in zip(l.coords, l.coords[1:]):
            d = math.dist(a, b)
            if d > .7: x, y = (a[0] + b[0]) / 2 - (b[1] - a[1]) / d * .06, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * .06; EDGING.append(dict(k="border", p=[round(q, 3) for q in ((*a, *b) if brick.contains(Point(x, y)) else (*b, *a))]))
    # where turf, ground cover or mulch meets anything without a kerb, the edge is not a line: it creeps and crumbles over its neighbour by up to a hand's breadth
    import random
    rnd = random.Random(1330); firm = unary_union([have] + [l.buffer(.25) for l in done] + [q.buffer(.0) for q in []]); order = {"lawn": 2, "ivy": 3, "mulch": 1}; soft_all = {k: unary_union([g for s_, z, g in vis if s_ == k]) for k in SOFT}
    for surf, zone, g in vis:
        if surf not in SOFT or g.is_empty: continue
        other = unary_union([soft_all[k] for k in SOFT if k == surf or order[k] > order[surf]]); e = g.boundary.intersection(seen.difference(other).buffer(.004)).difference(firm); parts = []
        for l in lines(linemerge(e)) if e.geom_type == "MultiLineString" else lines(e):
            if l.length < .5: continue
            A = {"lawn": .055, "ivy": .10, "mulch": .06}[surf]; n = max(4, int(l.length / .13)); f = [rnd.random() for _ in range(n + 8)]; q = []; P = [l.interpolate(i / n, True) for i in range(n + 1)]
            for i in range(n + 1):
                a, b = P[max(0, i - 1)], P[min(n, i + 1)]; d = math.dist((a.x, a.y), (b.x, b.y)) or 1; ax, ay = -(b.y - a.y) / d, (b.x - a.x) / d
                if i == n // 2: side = 1 if not g.contains(Point(P[i].x + ax * .03, P[i].y + ay * .03)) else -1
                q.append((P[i].x, P[i].y, ax, ay, 0 if (i in (0, n) and not l.is_ring) else A * (.12 + 1.1 * f[i] ** 2 + .9 * max(0, (f[i // 5] + f[i // 5 + 1]) / 2 - .35))))
            out = [(x + ax * side * o, y + ay * side * o) for x, y, ax, ay, o in q]; back = [(x - ax * side * .012, y - ay * side * .012) for x, y, ax, ay, o in q][::-1]
            for i in range(n): parts.append(Polygon([out[i], out[i + 1], back[n - 1 - i], back[n - i]]).convex_hull)
        if parts: add(surf, zone, unary_union(parts).intersection(seen).difference(stairs).difference(unary_union(laid)).buffer(0))
edges()
for x0, x1 in CROSS: strip(x0, HEX_N, x1, HEX_N, .32, 1.27, b="SsSs"); strip(x1, HEX_S, x0, HEX_S, .32, 1.27, b="SsSs")
for x in (-49, -42.3, -5.3, 4.3, 41.2, 47.4): band(x, -115.34, x, -119.92)      # double band across the southern brick walk, in line with the corners of the beds (tour 1304)
for x in (-26.45, -14.32, -13.50): band(x, 37.3, x, 43.4, "sSs")                    # the walk north of Low (tour 394, 402)
for y in (-14.2, -4.1, 4.9, 7.0, 14.2): band(38.0, y, 43.9, y, "sSs")               # the walk east of Low (tour 286-316)
band(57.6, -66.6, 72.8, -66.6, "sSs"); band(74.0, -66.6, 79.9, -66.6, "sSs")          # along the terrace before Kent Hall (tour 1232)
band(41.6, -137.3, 45.0, -137.3)                                                    # tour 1332
for x, y in ((42, -103.3), (-42.6, -103.9), (-52, -107.7), (-22.9, 37.2), (-23.4, 42.2), (-39, 37.2), (-44.4, 37.3), (42.7, -13.2), (43.1, -1), (22, -48), (48.8, -189.3), (48.8, -194.9)): iron("grate", x, y)
for x, y in ((42.2, 4.2), (43.6, -9.4), (43.5, 18.9), (43.6, -17)): iron("grate", x, y, .3, .6)
for x, y, w, d in ((-27.4, 39.8, .13, 4.4), (-24.4, 36.72, 2.1, .13), (38.3, -25.5, .13, 3.8)): iron("drain", x, y, w, d)      # slot drains (tour 400, 402, 300)
iron("grate", 47.9, -139.1, 1.2, .45)                                               # at the foot of the ramp beside Hamilton Hall (tour 1336)
for x, y, w, d in ((41.6, -115.72, .44, .37), (43.8, -142.1, .6, .45), (53.3, -143, .6, .45), (-2.9, -115.35, .4, .35), (86.4, -66.3, 1.0, .8), (90.2, -67.4, .9, .6), (83.6, -67.2, .8, .5)): iron("cover", x, y, w, d)
strip(-36.5, 139.3, -36.5, 181, 1.0, 1.5, 1, t=[112, 124, 140], nb=1)                 # bluestone between the brown pavers and the panels before Pupin (tour 522)
for y in (60.9, 64.1): iron("drain", 86.5, y, 27.4, .13)
