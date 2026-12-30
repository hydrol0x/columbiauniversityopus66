"""Hand-digitised plan of the Morningside campus in the local frame (metres).

Read off the 2025 NYS orthoimagery (0.5 ft/px) with NYC spot elevations. The plan
is symmetric about x = -0.5, so most features are authored once and mirrored.
Surfaces are listed in painter's order: later entries override earlier ones.
"""
import math, broadway
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity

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
    a = lerp(y, EWALK_Y, EWALK_Z) if x > 0 else lerp(y, [-262, -230, -200, -190, -157, -141, -125], [39.7, 39.8, 40.15, 40.25, 40.5, 40.75, 40.93]); c = lerp(y, [-230, -206, -196, -184, -141, -125], [39.8, 40.70, 40.70, 40.62, 40.72, 40.93])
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
    if y < -227: t += lerp(y, [-234, -233.5, -232.5, -231.5, -230.5, -229.5, -228.5, -227], [.27, .245, .185, .15, .10, .05, .02, 0]) * lerp(x, [77, 80, 91, 93], [.4, 1, 1, .4])      # up to John Jay's three doors (2017 lidar)
    z = lerp(y, QY, [lerp(x, QX, r) for r in QZ]) if y < -139 else lerp(y, [-139, -125], [40.71, 40.93])
    return z if x < 75.6 else z + (t - z) * lerp(x, [75.6, 77], [0, 1])
def z_vam(x, y):    # paved middle of the court and its beds, a kerb higher than the walks round it; the paving runs down to them at both ends
    z = lerp(y, [-226.2, -222.5, -191, -157.5, -152.4], [39.42, 39.59, 39.64, 39.65, 39.46]); d = min(x - 79.1, 92.85 - x, math.hypot(x - 85.95, y + 191.02) - 9.0)      # the beds slope down to their kerbs
    return min(z, z_south(x, y) + lerp(d, [0, .24, 1.3], [0, .035, .20]))
def z_jjb(x, y):    return lerp(y, [-212.27, -211.4], [z_jj(x, y) + .03, z_south(x, y)])      # soil between that walk and the lawn
def z_jj(x, y):     return lerp(x, [73, 75.65], [39.45, z_quad(75.65, y)])          # the lower walk before John Jay Hall
def z_jjlawn(x, y):
    d = min(x - 58.5, 73.7 - x, y + 225.2, -215.3 - y); return 39.63 if d < 0 else z_jj(x, y) + lerp(d, [0, .46, 1.6], [0, .015, .18])      # the lawn rises from its low kerb
def z_jjbed(x, y):  return lerp(x, [52.6, 53.2, 53.8, 54.4, 55.3, 55.62], [40.38, 40.22, 40.1, 39.92, 39.65, 39.5])      # bed that slopes down beside the forecourt steps
def z_gate114(x, y):return 38.0           # pavement level at the foot of the 114th Street gate
_z_south = z_south
def z_south(x, y):                                     # west of the middle the lawn lies almost level and only the side path falls to the south (2017 lidar)
    lawn = lerp(y, [-208, -200, -192, -186, -144, -132, -125], [40.15, 40.45, 40.72, 40.72, 40.75, 40.76, 40.82]); path = lerp(y, [-208, -190, -186, -182, -178, -174, -170, -162, -154, -146, -138, -132, -124], [40.06, 40.09, 40.27, 40.46, 40.58, 40.66, 40.73, 40.82, 40.82, 40.78, 40.75, 40.80, 40.84])
    k = lerp(x, [-58, -52, -45.3, -44.6], [0, 1, 1, 0]); w = lerp(x, [-58, -52, -14, -10], [0, 1, 1, 0]) * lerp(y, [-212, -206], [0, 1]); return _z_south(x, y) * (1 - w) + w * (path * k + lawn * (1 - k))
def z_butler(x, y): return 41.18                       # terrace in front of Butler Library
def z_apron(x, y):  return lerp(y, [-201.3, -196.0], [40.80, 40.71])                         # granite apron before its three steps (two drone frames, triangulated)
def z_ramp(x, y):   return lerp(abs(x - XC), [24.2, 42.6], [41.18, 40.36 if x > 0 else 40.2])       # brick ramps from the side paths up to that terrace
# East of Buell the lawns and walks between the chapel, Philosophy and Kent lie in a shallow bowl: medians of the ground points of the 2017 lidar on lines of equal y
BOWL = [(-12.6, [46.27, 46.14, 46.12, 46.01, 45.76, 45.61, 45.45, 45.40, 45.40, 45.42, 45.50]), (-22, [46.32, 46.22, 46.10, 46.05, 45.96, 45.65, 45.50, 45.43, 45.43, 45.50, 45.56]), (-36, [46.30, 46.22, 46.17, 46.12, 46.08, 45.88, 45.66, 45.57, 45.51, 45.50, 45.45]),
        (-48, [46.22, 46.12, 46.04, 45.86, 45.75, 45.66, 45.62, 45.59, 45.57, 45.55, 45.55]), (-59, [46.20, 46.10, 46.06, 45.98, 45.88, 45.80, 45.64, 45.52, 45.51, 45.50, 45.45])]
BOWLX = [56, 60, 64, 68, 72, 76, 80, 84, 88, 95, 101]
# and so does the lawn between Lewisohn and Dodge
WBOWL = [(-17.5, [45.76, 45.79, 45.89, 45.96, 46.04, 46.11, 46.19, 46.26]), (-26.5, [45.84, 45.84, 45.90, 45.96, 46.03, 46.12, 46.26, 46.32]), (-35.5, [45.61, 45.65, 45.74, 45.81, 45.88, 45.98, 46.11, 46.20]), (-44.5, [45.50, 45.51, 45.57, 45.64, 45.75, 45.86, 46.00, 46.10]),
         (-49, [45.52, 45.53, 45.54, 45.56, 45.56, 45.60, 45.78, 46.10]), (-57, [45.52, 45.53, 45.53, 45.54, 45.55, 45.58, 45.68, 46.02]), (-60, [45.60, 45.59, 45.59, 45.63, 45.69, 45.70, 45.84, 46.02])]
WBOWLX = [-84, -80, -76, -72, -68, -64, -60, -56]
# measured again nearer to Dodge, on both sides of the walk (class 2 points only, the steps left out): the lawn lies 1 m below the terrace
DBOWLX = [-98, -94, -90, -86.4, -84, -80, -76, -72, -68, -64, -60, -56]
DBOWL = [(-41.5, [45.54, 45.45, 45.42, 45.36, 45.36, 45.47, 45.58, 45.69, 45.76, 45.88, 45.98, 46.07]), (-44.5, [45.48, 45.50, 45.41, 45.33, 45.33, 45.43, 45.55, 45.62, 45.75, 45.88, 45.98, 46.09]), (-49, [45.42, 45.52, 45.50, 45.37, 45.20, 45.13, 45.22, 45.28, 45.39, 45.52, 45.72, 46.08]),
         (-53, [45.44, 45.49, 45.52, 45.40, 45.24, 45.12, 45.16, 45.19, 45.28, 45.40, 45.66, 46.03]), (-57, [45.45, 45.50, 45.47, 45.44, 45.42, 45.22, 45.15, 45.21, 45.28, 45.40, 45.63, 45.99]), (-59, [45.45, 45.56, 45.48, 45.47, 45.47, 45.45, 45.28, 45.31, 45.44, 45.55, 45.74, 45.98]), (-61, [45.45, 45.60, 45.50, 45.47, 45.50, 45.55, 45.50, 45.55, 45.60, 45.70, 45.85, 46.02])]
# Round Earl Hall the ground falls by a metre towards Broadway: medians of the ground points of the 2017 lidar (the plane used before stood up to 56 cm too high north-west of the hall)
EBOWLX = [-101, -97, -93, -89, -85, -81, -77, -73, -69, -65, -61, -57, -53, -49, -45]
EBOWL = [(-15, [45.44, 45.44, 45.43, 45.53, 45.63, 45.70, 45.80, 45.91, 45.98, 46.02, 46.08, 46.10, 46.12, 46.17, 46.21]), (-11, [45.36, 45.40, 45.46, 45.60, 45.68, 45.78, 45.88, 45.97, 46.04, 46.10, 46.12, 46.09, 46.22, 46.26, 46.28]),
         (-7, [45.34, 45.42, 45.46, 45.54, 45.62, 45.72, 45.85, 45.96, 46.05, 46.10, 46.12, 46.09, 46.24, 46.32, 46.36]), (0, [45.37, 45.40, 45.45, 45.52, 45.60, 45.70, 45.80, 45.92, 46.04, 46.12, 46.16, 46.17, 46.25, 46.32, 46.38]),
         (7, [45.36, 45.42, 45.46, 45.50, 45.54, 45.64, 45.76, 45.90, 46.04, 46.14, 46.17, 46.18, 46.32, 46.37, 46.37]), (12, [45.42, 45.46, 45.46, 45.46, 45.50, 45.62, 45.73, 45.87, 46.00, 46.12, 46.17, 46.20, 46.30, 46.35, 46.33]),
         (16, [45.40, 45.46, 45.50, 45.45, 45.47, 45.60, 45.71, 45.81, 45.96, 46.05, 46.14, 46.22, 46.28, 46.28, 46.26]), (22, [45.44, 45.44, 45.46, 45.43, 45.46, 45.55, 45.64, 45.69, 45.80, 45.93, 46.02, 46.14, 46.24, 46.27, 46.29]),
         (30, [45.42, 45.40, 45.43, 45.42, 45.45, 45.52, 45.62, 45.67, 45.74, 45.85, 45.96, 46.07, 46.18, 46.22, 46.24]), (40, [45.42, 45.42, 45.42, 45.42, 45.46, 45.58, 45.69, 45.80, 45.90, 45.97, 46.05, 46.13, 46.18, 46.18, 46.16]),
         (46, [45.42, 45.40, 45.42, 45.42, 45.48, 45.63, 45.73, 45.85, 45.98, 46.06, 46.10, 46.12, 46.14, 46.14, 46.11]), (54, [45.40, 45.40, 45.38, 45.42, 45.46, 45.60, 45.78, 45.91, 46.00, 46.07, 46.10, 46.10, 46.12, 46.15, 46.15])]
def z_mbank(x, y):     # the small lawn north of the court rises beside the ramp
    z = z_upper(x, y); return z if y < 47 else z + (z_mramp(x, y) - .03 - z) * lerp(x, [-91.0, -88.3], [0, 1])
def z_mramp(x, y): return lerp(y, [47.0, 62.2], [z_upper(-86, 47), z_upper(-86, 62.7)])      # bricks climbing one in twenty to the terrace before Havemeyer, laid over the three steps the lidar of 2017 still has
HLAND = 46.93                # the west door of Havemeyer: a landing up three steps, and a ramp to it from the east (autumn 2026, 1373 to 1375)
def z_hland(x, y): return HLAND
def z_hramp(x, y): return lerp(x, [-102.0, -93.66], [HLAND, z_upper(-93.6, 72)])
def z_hsta(x, y): return HLAND - .465
def z_hstb(x, y): return HLAND - .31
def z_hstc(x, y): return HLAND - .155
def z_mew(x, y): return z_upper(x, y) + .16      # behind its high kerb
def z_mbed(x, y): d = min(x + 87.05, -75.95 - x, y - 36.4, 44.85 - y); return z_upper(x, y) + lerp(d, [0, .3, 2.2], [.03, .12, .24])      # soil of the great plane's bed
# the court before Lewisohn's door dips by 40 cm between its two ends (medians of the 2017 lidar; it lay up to 36 cm too high)
LBOWLX = [-99, -96.5, -94, -91, -88, -85.5]
LBOWL = [(-14, [45.45, 45.41, 45.40, 45.49, 45.59, 45.65]), (-17.5, [45.47, 45.56, 45.65, 45.73, 45.72, 45.68]), (-20, [45.49, 45.59, 45.73, 45.84, 45.85, 45.78]), (-23, [45.49, 45.59, 45.72, 45.88, 45.91, 45.84]), (-26.5, [45.49, 45.58, 45.70, 45.83, 45.90, 45.87]), (-29, [45.48, 45.53, 45.63, 45.76, 45.79, 45.77]),
         (-32, [45.48, 45.53, 45.58, 45.65, 45.68, 45.69]), (-35.5, [45.50, 45.50, 45.49, 45.47, 45.51, 45.54]), (-38, [45.50, 45.50, 45.47, 45.45, 45.44, 45.48]), (-41, [45.50, 45.51, 45.48, 45.46, 45.39, 45.36]), (-44.5, [45.50, 45.52, 45.52, 45.48, 45.37, 45.33])]
def z_upper(x, y):
    z = z_upper0(x, y)
    if x < -41 and -24 < y < 63.5: k = min(1, (-41 - x) / 4) * min(1, (y + 24) / 9) * min(1, max(0, lerp(x, [-86, -80], [62.0, 63.5]) - y) / lerp(x, [-86, -80], [2.4, 6.5])); z += k * (lerp(y, [q[0] for q in EBOWL], [lerp(x, EBOWLX, q[1]) for q in EBOWL]) - z)
    if -101.5 < x < -82 and -46 < y < -14: k = min(1, (-82 - x) / 4) * min(1, (y + 46) / 3) * min(1, (-14 - y) / 3); z += k * (lerp(-y, [-q[0] for q in LBOWL], [lerp(x, LBOWLX, q[1]) for q in LBOWL]) - z)
    if x < -80 and y > 61.95: k = min(1, (-80 - x) / 1.5) * min(1, (y - 61.95) / .5); z += k * (46.25 - z)      # the terrace before Havemeyer is level right up to the balustrade (2017 lidar 46.23 to 46.33; sept 1360, 1374); it fell away by 32 cm there
    return z
EXACT = [(-118, 61.9, -80, 74), (-26.6, 148.2, -16, 149.7)]      # here the heights of this file count, not those of the ground as it was cooked before (tools/paving_plan.py)
def z_upper0(x, y):
    base = 46.55 - 0.012 * max(0, abs(x) - 42) - 0.004 * abs(y - 0)
    if x > 54 and -60.6 < y < -5: k = min(1, (x - 54) / 4) * min(1, (-5 - y) / 6); base += k * (lerp(-y, [-q[0] for q in BOWL], [lerp(x, BOWLX, q[1]) for q in BOWL]) - base)
    if x > 56 and -11.5 < y < 11: base += min(1, (x - 56) / 6.6) * min(1, (y + 11.5) / 3) * min(1, (11 - y) / 2.6) * (46.05 - base)      # falls to the foot of the chapel's four steps (892, 896)
    if -86.4 < x < -54 and -61.6 < y < -15: k = min(1, (x + 86.4) / 3) * min(1, (-54 - x) / 6) * min(1, (-15 - y) / 6, (y + 61.6) / 2); base += k * (lerp(-y, [-q[0] for q in WBOWL], [lerp(x, WBOWLX, q[1]) for q in WBOWL]) - base)
    if -101 < x < -54 and -62 < y < -40: k = min(1, (x + 101) / 1.5) * min(1, (-54 - x) / 3) * min(1, (-40 - y) / 4); base += k * (lerp(-y, [-q[0] for q in DBOWL], [lerp(x, DBOWLX, q[1]) for q in DBOWL]) - base)
    t = min(1, max(0, (y - 56) / 8))          # north of the walk behind Low the paving follows the 2017 lidar
    return max(45.05 if -101 < x < -54 and -62 < y < -40 else 45.4, base + (lerp(abs(x), [22, 40], [46.47, 46.25]) - base) * t)
def z_lsbed(x, y): return z_upper(x, y) + lerp(y, [-41.4, -39.2], [.21, .03])      # soil behind the high kerb at the ends of the great steps
def z_mwbed(x, y): return z_south(x, y) + .13      # soil of the kerbed beds along the middle walks
def z_dterr(x, y):                                     # the terrace before Dodge's north portico: level, 46.25 at the wall and 46.13 at its edge, dipping to 45.99 at the foot of the portico's steps (2017 lidar; the film of September agrees)
    z = lerp(y, [-71.5, -69, -66, -63.5, -61], [46.25, 46.23, 46.18, 46.15, 46.13]) - .22 * lerp(x, [-98, -95.5, -78.5, -75], [0, 1, 1, 0]) * lerp(y, [-68.4, -64], [1, 0])
    return z if x < -57.4 or y < -61.5 else mix_(z, z_upper(x, y), min(1, (y + 61.5) / 2))      # at the east end it runs on into the walk between the lawns
def mix_(a, b, t): return a + (b - a) * t
def z_kterr(x, y):  z = lerp(x, [54, 58, 96.5, 100, 108], [46.27, 46.2, 46.2, 46.29, 46.36]); return z + (z_upper(x, -61.2) - z) * lerp(x, [57, 59], [1, 0]) * lerp(y, [-65.5, -61.2], [0, 1])      # the terrace before Kent, level past its steps, then climbing a little to the east (seconds 1204 to 1212; lidar)
def z_kslope(x, y): return lerp(x, [75.6, 78.2], [lerp(y, [-61.1, -58.6, -57.2], [46.2, 46.2, z_upper(x, -57.2)]), z_upper(x, max(y, -59.5))])               # the bank behind its western balustrade (lidar)
def z_lowpath(x, y):return 46.72             # the raised walk along Low's basement, one low step above the beds (2017 lidar 46.67 to 46.75)
def z_neramp(x, y): return lerp((x + y - 41.8) / 2 ** .5, [0, 5.75], [46.74, z_upper(25, 25)])          # flagged slope to the basement door on the north-east diagonal
def z_earlw(x, y):  return lerp(x, [-118.4, -117.4, -114.5, -113, -112, -110, -108, -106, -104.4], [41.95, 42.25, 42.78, 43.23, 43.45, 43.80, 44.15, 44.70, 45.08])   # lawn climbing from Broadway to Earl Hall (lidar: the old slope lay up to 1.2 m too low)
def z_earlp(x, y):  return lerp(x, [-118.4, -116, -115.3], [41.68, 41.73, 41.78])      # the path from the gate to its steps
def z_earlt(x, y):  return lerp(x, [-104.4, -101.8], [45.28, z_upper(x, y)])   # the walk before its west door
def z_plaza(x, y):  return Z_PLAZA + .0156 * (y + 84.2)       # drains toward College Walk: 43.15 at the head of the steps, 43.5 at the foot of the great stair (seconds 204 and 210)
def z_land(x, y):   return Z_LAND - .015            # the broad landing half way up the great stair, where Alma Mater sits
def z_slope(x, y):  z = lerp(y, [-68, -60.5, -50], [43.42, 43.55, 44.0]); return z + lerp(abs(x), [41.6, 44.5, 48.8], [0, .3, 1]) * max(0, 44.08 - z)     # the sunken lawns, a bank before the walls (seconds 204 and 260)
# Furnald court from the 2017 lidar: brick court, crowned lawn, grass bank up to the upper lawn, bed by the steps, ivy mound, and the lane beside Lerner falling to Broadway
def z_furnald(x, y):return lerp(y, [-187, -178, -150], [39.37, 39.36, 39.49])
def z_flawn(x, y):  return 39.50 + .20 * max(0, 1 - ((x + 86.4) / 5) ** 2)
def z_fbank(x, y):
    z = lerp(x, [-76.6, -75.6, -74.9, -74.2, -73.5, -72.8, -71.4, -66, -60, -54], [39.48, 39.56, 39.73, 40.05, 40.30, 40.50, 40.65, 40.76, 40.86, 40.78]) - lerp(y, [-190, -170], [.14, 0]); return z + (z_south(x, y) + .04 - z) * min(1, max(0, (x + 56) / 4))
def z_fsteplo(x, y): return lerp(x, [-76.62, -74.6], [z_furnald(x, y), 39.49])          # flush with the walk; brick at the foot and at the head of the six steps from Furnald's walk to the lawn (owner's film, 154 to 162; aerial)
def z_fstephi(x, y): return lerp(x, [-72.55, -70.2], [40.46, z_fbank(-70.2, y) - .01])
def z_fubed(x, y):  return max(lerp(y, [-149.9, -145.6], [39.52, 40.76]), z_fbank(x, y) if x > -76.6 else 0)
def z_fivy(x, y):   return 39.47 + .16 * max(0, 1 - ((x + 86.35) / 5.6) ** 2) * max(0, 1 - ((y + 186.8) / 1.8) ** 2)      # nearly level, a hand above the walk (sept 176)
def z_flane(x, y):  return lerp(x, [-118.9, -107, -101.4, -97.8, -95.4, -93, -90.6, -87.5, -84.6, -82.2, -79.8, -77, -73, -70], [37.80, 37.93, 38.0, 38.19, 38.37, 38.56, 38.70, 38.76, 38.98, 39.2, 39.36, 39.42, 39.8, 40.2])
def z_hamilton(x, y): return lerp(y, [-215, -190, -145], [39.5, 39.6, 40.7])
# The timber deck before Pupin stands on the old paving like a stage: 13 cm above the slabs before Schapiro, 20 cm above the bricks at the head of the ramp, 11 cm above the bricks along Pupin,
# 10 cm above the concrete of the Northwest Corner Building, and all its edges slope down (one in 11 to one in 15) so that it can be walked on from every side.
# Medians of 33 000 ground points of the 2017 lidar in cells of .25 to 2 m; the deck itself has settled by a few centimetres here and there.
DECK = (-94.55, 129.6, -36.26, 173.2)                                  # west foot, head of the south ramp, east foot, north foot
DKX = (-92.9, -86, -78, -70, -63, -55, -48, -40, -38.1); DKY = (129.6, 134, 138, 142, 148, 154, 160, 166, 171.45)
DKZ = ((47.00, 47.00, 47.05, 47.07, 47.09, 47.10, 47.11, 47.11, 47.11), (46.98, 46.98, 47.02, 47.06, 47.06, 47.05, 47.07, 47.06, 47.05), (46.95, 46.95, 46.98, 47.02, 47.00, 46.99, 47.00, 47.03, 47.02),
       (46.94, 46.93, 46.96, 47.00, 47.01, 46.97, 46.97, 47.02, 47.01), (47.02, 47.02, 46.99, 46.99, 47.00, 46.96, 46.96, 47.00, 47.00), (47.09, 47.09, 47.05, 47.01, 47.04, 47.03, 47.00, 47.00, 46.99),
       (47.13, 47.12, 47.06, 47.03, 47.05, 47.04, 47.01, 46.985, 46.98), (47.08, 47.06, 47.02, 47.02, 47.03, 46.97, 46.97, 46.995, 46.99), (47.03, 47.02, 46.99, 47.00, 47.01, 46.965, 46.975, 47.00, 46.99))
def z_deck(x, y):  return lerp(y, DKY, [lerp(x, DKX, r) for r in DKZ])
def z_slabs(x, y): return lerp(y, [138, 144, 150, 156, 164, 169, 176, 182, 191], [46.90, 46.89, 46.875, 46.865, 46.865, 46.88, 46.885, 46.885, 46.25]) + lerp(x, [-30, -26], [0, .03])
def z_pwalk(x, y): return lerp(y, [173.2, 180.5], [lerp(x, [-94, -84, -70, -67.9, -57.6, -54, -44, -38], [46.92, 46.90, 46.89, 46.89, 46.86, 46.85, 46.87, 46.885]), 46.90])      # the bricks along Pupin
def z_pmat(x, y):  return lerp(max(-67.4 - x, x + 58.2, 0), [0, .55], [46.915, z_pwalk(x, y)])                                             # the red mat before its doors, a little higher, sloped at the sides
def z_nwcon(x, y): return lerp(x, [-98.4, -97.6, -95.2, -94.55], [47.05, 47.05, 46.96, 46.96])                       # the pale strip before the Northwest Corner Building falls towards the deck
def z_north(x, y):
    if x > -36.27: return z_slabs(x, y)
    d = z_deck(x, y); z = [d]
    if y < 129.6: z.append(lerp(y, [127.2, 129.6], [46.905, d]))
    if x > -38.1: z.append(lerp(x, [-38.1, -36.26], [d, z_slabs(-36.26, y)]))
    if x < -92.9: z.append(lerp(x, [-94.55, -92.9], [z_nwcon(-94.55, y), d]))
    n = (171.45, 173.2) if x > -83.3 else (175.7, 177.4)
    if y > n[0]: z.append(lerp(y, n, [d, z_pmat(x, y) if -68 < x < -57.6 else z_pwalk(x, y)]))
    return min(z)
def z_uramp(x, y):  return lerp(y, [98.0, 99, 103, 110, 116, 121, 123.5, 127.2], [46.23, 46.25, 46.39, 46.60, 46.77, 46.87, 46.91, 46.905])
def z_dodge(x, y):  return 43.25
def z_dodgel(x, y): return 44.82                      # landing of its stair
# The service yard behind Havemeyer and Chandler, level with the sidewalk of Broadway (2017 lidar, 480 ground points): a platform at 38.55 along Chandler and round the lecture wing, the bay for
# trucks at 37.7 and, before the south edge of the platform, at 37.35 (a loading dock 1.15 m high), and a slope between the two on the west side. Above it, behind the bed, the slab with the plant at 46.6.
def z_ypl(x, y):    return 38.55
def z_ybay(x, y):   return lerp(y, [115.9, 118.5], [37.35, 37.68])
def z_yslope(x, y): return lerp(x, [lerp(y, [116, 121, 125.5], [-87, -88, -88]), lerp(y, [116, 123.5, 125.5], [-82.6, -82.6, -85.2])], [38.55, z_ybay(x, y)])
def z_ygap(x, y):   return 37.65
def z_plant(x, y):  return lerp(x, [-73, -68.9], [46.62, z_north(-68.9, y)])
def z_void(x, y):   return 37.0
def z_sramp(x, y):  return lerp(abs(x), [25, 40.4], [47.76, 46.3])
def z_ring(x, y):   return 47.84
def z_cepsr(x, y):  return 47.2
def z_cbed(x, y):   return 47.38
def z_wramp(x, y):  return lerp(x, [-26.6, -16], [46.9, 47.2])
def z_eramp(x, y):  return lerp(x, [17.14, 31], [47.2, 46.3])      # from the brick band on, like the pale strips on either side of it (drone2 342)
def z_eland(x, y):  return 46.8
def z_eng(x, y):    return lerp(y, [117.0, 121.0], [46.25, 46.28])      # no step where it meets the terrace south of Fairchild
def z_lawnbed(x, y):return 46.66
def z_ebed(x, y):   return 46.74
def z_garden(x, y): return 47.26 - (.13 * min(1, max(0, (y - 148.3) / .7)) if x < 0 else 0)      # falls to the garden wall north of it, so that its bricks show under the coping (tour 534)
def z_fbed(x, y):   return 46.9
def z_sunk(x, y):   return 43.02
def z_nmid(x, y):   return 39.33
def z_nside(x, y):  return 44.94
def z_nwbed(x, y):  return 47.0
def z_nwterr(x, y): return 46.25
def z_nwbedl(x, y): return 43.52
def z_pbed(x, y):   p = Point(x, y); return 47.34 + lerp(max([g.exterior.distance(p) for g in PSOIL if g.covers(p)], default=0), [0, .8, 2.5], [0, .11, .17])      # soil just below the kerb, crowned
def z_wbed(x, y):   return 47.34 + min(lerp(WBED.exterior.distance(Point(x, y)), [0, .8, 2.5], [0, .20, .34]) + lerp(math.hypot((x + 60) / 1.6, y - 126.5), [0, 3, 5], [.42, .30, 0]), .9 * WBED.exterior.distance(Point(x, y)))
def z_pkerb(x, y):  return 47.36
def z_gwall(x, y):  return 47.20
def z_term(x, y):   return lerp(y, [185.7, 190], [46.28, 46.2])
def z_nterr(x, y):  return 47.1
def z_law(x, y):    return Z_LAW
def z_uris(x, y):   return 47.8
def z_avery(x, y):  return lerp(y, [20, 24, 32, 40.3, 48.6, 56.5, 58.6, 64.2], [46.0, 46.05, 46.14, 46.23, 46.14, 46.05, 46.09, 46.28])   # walks round the Avery-Fayerweather court, crowned at its middle (lidar)
def z_schm(x, y):   return 46.28             # before Schermerhorn, level in the lidar points
def z_court(x, y):  return 46.85             # its raised middle, five brick steps up
def z_ct1(x, y):    return 46.21
def z_ct2(x, y):    return 46.37
def z_ct3(x, y):    return 46.53
def z_ct4(x, y):    return 46.69
def z_avdoor(x, y): return 46.50             # the landings before Avery's two glazed doors, two risers above the walk
def z_chapn(x, y):  return lerp(x, [43, 57, 61, 64.5, 70.3, 75, 80], [46.47, 46.24, 46.17, 46.06, 45.80, 45.57, 45.45])   # the walk between the chapel and Avery, falling along the front of the long stoop (measured against it in seconds 880 and 884)
def z_chapw(x, y):  return lerp(y, [8.4, 12.7], [z_upper(x, 8.4), z_chapn(x, y)])      # from there to the bricks before the porch
def z_avpit(x, y):  return 45.45             # under the gratings along Avery
def z_lerner(x, y): return lerp(x, [-100, -50], [38.5, 40.2])

ZF = {k[2:]: v for k, v in list(globals().items()) if k.startswith("z_") and k != "z_upper0"}

S = []          # (surface, zone, geometry)
def add(surf, zone, g, both=False):
    S.append((surf, zone, g))
    if both: S.append((surf, zone, mir(g)))

# ---- base terraces ----------------------------------------------------------
UPPER = unary_union([R(-118.9, -70.6, -50.4, 135), R(-50.4, -49.6, 49.4, 135), R(49.4, -71, 117.9, 135), R(-55.04, -73, -50.05, -69), R(49.05, -73, 54.04, -69), R(49.9, -88.1, 55.2, -69)]).difference(R(-22.05, -50, 21.42, -48.5)).difference(R(-119.5, -71.4, -116.6, -61.35)).difference(R(72.5, 99, 99, 136)).difference(R(-120, 133.55, -101.6, 136))      # less a yard ten metres down between Schermerhorn and Fairchild, the joint between Chandler and the Northwest Corner Building (street level, b_noco.cpp), and the screen wall between Dodge and Lewisohn (b_dodge.cpp)
DROPKERB = [(-125.5, y) for y in (-107.4, -106.3, -105.2, -104.1, -103.0)]          # the drive crossing at the Broadway gate
BRICKWALK = broadway.BRICK
add("brick", "upper", UPPER)
add("brick", "upper", R(-55.04, -73, -51, -70.6)); add("brick", "upper", R(-116.6, -71.7, -51, -70.6))      # landing of the plaza stair, and up to Dodge's north wall
PAVE = unary_union([R(-119.4, -61.9, -117.0, -17.2), R(-119.4, -17.2, -117.0, -14.4), R(-119.4, -14.45, -118.35, 17.8), R(-119.4, -187.4, -117.0, -120.9)])   # Broadway's pavement reaches Lewisohn's base, the fence before Earl and the walls of Pulitzer, the café and Furnald
add("brick", "walk", R(-125.46, -120, 124, -89))
add("brick", "south", R(-118.9, -262, 117.9, -120))
add("brick", "walk", R(-118.9, -121.2, -54.9, -119.9))          # the walk's paving falls with it right up to the wall of Journalism
add("aggregate", "plaza", R(-51, -89, 50, -48.5)); add("palestone", "walk", R(-50.15, -89, 49.5, -87.9))
add("brick", "walk", R(-55.04, -89, -51, -88.3))
add("panel", "eng", unary_union([R(28, 117, 48, 199), R(26.5, 142, 28.5, 190), R(48, 146.9, 117, 173)]))
add("plaza", "north", unary_union([R(-99.5, 124.3, -28, 184), R(-79, 122.5, -54, 124.4), R(-28.5, 157, -25, 191)]))
add("mulch", "garden", R(-28.5, 123.4, -20, 157.5).difference(Point(.27, 125.8).buffer(26.9, 48)))

# ---- College Walk -----------------------------------------------------------
add("hex", "walk", R(-125.46, -108, 124, -101.5))
add("concrete", "walk", R(-125.46, -108.3, -117.0, -101.5)); GATE = lambda y: Point(-116.59, y).buffer(3.03, 32)      # drive crossing at the Broadway gate: within it the concrete goes as far as the leaves swing, two rounds about their hinges that meet in a point on the axis, with no hexagons between them (tour 30; measured on piers and leaves, hexagons begin at 2.9 to 3.2 m from the hinge)
add("concrete", "walk", unary_union([GATE(-102.55), GATE(-107.91), R(-117.0, -108.3, -115.18, -101.5)]).intersection(R(-117.0, -108.3, -113.0, -101.5)))
for y0, y1 in ((-113.0, -108.3), (-101.5, -96.9)): add("granite", "walk", R(-118.75, y0, -118.45, y1))      # along the fence, from the drive to the statues' piers; before the side gates the brick runs through to the houses (tour 4, 20; drone1 62)
CROSS = ((-49, -42.3), (41.2, 47.4), (-5.3, 4.3)); HEX_S, HEX_N = -114.6275, -94.8725      # the hexagons end in a flush granite strip, set back one brick from the outer face of the kerbs (tour 1290, 1304)
for x0, x1 in CROSS: add("hex", "walk", R(x0, HEX_S, x1, HEX_N))
for y0, y1 in ((-101.5, -94.5), (-115, -108)):
    add("ivy", "walk", R(-113, y0, -49, y1)); add("ivy", "walk", R(47.4, y0, 113, y1))
    for x in (-101.3, -89.6, -77.9, -66.2, -54.5, 52.9, 64.6, 76.3, 88.0, 99.7): add("brick", "walk", R(x - 1.95, y1 - 1.5, x + 1.95, y1) if y0 > -110 else R(x - 1.95, y0, x + 1.95, y0 + 1.5))      # floors of the benches (src/bays.h, src/area_patches.cpp)
    add("lawn", "walk", R(-42.3, y0, -5.3, y1)); add("lawn", "walk", R(4.3, y0, 41.2, y1))

# ---- Low Plaza --------------------------------------------------------------
FOUNT = Point(-23.55, -71.0)                                                     # everything here measured in the leaf-off aerial: ten squares of nested frames, 9.16 m apart
# The widths of the bands and the way the brick is laid come from the ground pictures of seconds 202 to 208 and of feb21 314 to 320; shaders/plaza.glsl finds every brick and slab from the same numbers.
add("aggregate", "plaza", R(-23.0, -81.4, 22.0, -61.7))
for cx in (-18.82, -9.66, -0.5, 8.66, 17.82):
    for cy in (-66.25, -76.35):
        for d, m in ((0, "plazabrick"), (1.16, "aggregate"), (1.95, "plazabrick"), (2.78, "limestone" if cx == -.5 and cy > -70 else "aggregate")):      # limestone: McKim's stone
            g = R(cx - 3.88 + d, cy - 4.35 + d, cx + 3.88 - d, cy + 4.35 - d)
            if abs(cx) > 15: g = g.difference((FOUNT if cx < 0 else Point(-1 - FOUNT.x, FOUNT.y)).buffer(3.73 + d, 48))
            add(m, "plaza", g)
W = []
BEND = (-41.75, -60.8)                                                           # the walk round the corner of the upper lawn is a quarter of a ring, 2.45 to 3.95 m from here (drone1 28, 30, 46 laid flat; the aerial)
def bend(r, a0, a1): return [(BEND[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / 16)), BEND[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / 16))) for k in range(17)]
add("lawn", "slope", Polygon([(-50.5, -50), (-22, -50), (-22, -60.3), (-39.25, -60.3)] + bend(2.45, 0, -90) + [(-41.8, -63.25), (-41.8, -68.78), (-50.5, -68.78)]), True)      # down to the cheek of the steps, no path between
ring = FOUNT.buffer(4.35, 32)
for q in (Polygon([(-32.8, -61.7)] + bend(3.95, -13.17, -73.07) + [(-40.6, -69), (-32.8, -69)]), R(-31.2, -69, -24.0, -61.7), R(-38.9, -80.2, -32.8, -73), R(-31.2, -80.2, -24.0, -73)):
    add("lawn", "plaza", q.difference(ring), True)
add("lawn", "plaza", R(-49.7, -81.3, -42, -73.9), True)
add("aggregate", "plaza", R(-34.9, -60.35, -30.55, -58.9), True)                 # under the benches at the head of the middle walks
BACK = unary_union([FOUNT.buffer(4.89, 48), R(-40.6, -71, -23.55, -69.0), R(-38.9, -73.0, -23.55, -71)]).difference(unary_union([FOUNT.buffer(3.73, 48), R(-41, -71.72, -23.55, -70.28), R(-32.8, -80, -31.2, -60), R(-24.0, -80, 0, -60)]))
add("aggregate", "plaza", FOUNT.buffer(3.73, 48).union(R(-24.0, -76.5, -22.7, -65.5)), True); add("plazabrick", "plaza", BACK, True)      # bricks round the back of the fountain and on both sides of the walk from it to the stair

# ---- upper campus: beds and lawns around Low --------------------------------
# Outlines from the hedges and walks in the 2017 lidar (.1 m), the leaf-off aerial and the tour's frames 278 to 404; the west side is the mirror image to .3 m.
def bed(*r, m="ivy", both=False): add(m, "upper", R(*r), both)
def curved(c, r): return Polygon(c).buffer(-r, join_style=2).buffer(r, 6)           # the same outline with rounded corners
def west(c): return [(round(-.3 - x, 2), y) for x, y in c][::-1]
BEDS_E = [[(15.0, -43.3), (23.75, -43.3), (23.75, -29.2), (23.0, -26.0), (20.4, -22.5), (18.9, -21.6), (15.0, -21.6)],                       # beside the great steps
          [(26.35, -42.9), (27.4, -43.9), (37.2, -43.9), (38.5, -42.6), (38.5, -26.75), (28.6, -26.75), (26.35, -29.0)],                                                      # the two with the old planes, south
          [(22.9, -18.9), (27.4, -24.0), (38.2, -24.0), (38.2, -4.7), (31.3, -4.7), (31.3, -18.9)], [(31.3, 4.7), (38.2, 4.7), (38.2, 23.8), (27.0, 23.8), (25.55, 24.65), (20.5, 19.6), (21.2, 18.9), (31.3, 18.9)],      # lawns either side of the exedra
          [(26.2, 28.8), (28.5, 26.4), (38.3, 26.4), (38.3, 38.2), (26.2, 38.2)],                                                              # and north
          [(-.15, 36.4), (-.15, 32.3), (19.0, 32.3), (19.0, 21.2), (19.6, 20.5), (24.65, 25.55), (23.9, 27.2), (23.9, 36.4)]]                 # along Low's north side, from the middle to the ramp
BEDS_W = [west(c) for c in BEDS_E]; BEDS_W[1] = [(-26.3, -44.0), (-26.3, -28.6), (-28.0, -26.4), (-38.75, -26.4), (-38.75, -42.7), (-37.4, -44.0)]; BEDS_W[3] = west([(31.3, 4.7), (38.4, 4.7), (38.4, 24.1), (28.2, 24.1), (23.0, 18.9), (31.3, 18.9)]); BEDS_W[5] = west([(-.15, 36.4), (-.15, 32.3), (19.0, 32.3), (19.0, 22.5), (23.9, 27.2), (23.9, 36.4)])      # no ramp on this side: brick runs up to the steps of the door
for k, (c, d) in enumerate(zip(BEDS_E, BEDS_W)):
    for q in (c, d): add("lawn" if k in (2, 3, 5) else "leafbed", "upper", curved(q, .35))                # "leafbed": fallen plane leaves (346 to 350, 410); grass by the near infrared of the lidar elsewhere
add("leafbed", "upper", curved(BEDS_E[5], .35).intersection(R(18, 19, 25, 32.3))); add("leafbed", "upper", curved(BEDS_W[5], .35).intersection(R(-25, 21, -18, 32.3)))
LOWPATH = unary_union([R(-31.7, -18.9, 31.4, 18.9), R(-19.2, -31.6, 19.0, 32.4), Polygon([(19.0, 22.2), (22.3, 18.9), (19, 18.5), (18.5, 19)]), Polygon([(-19.2, 22.2), (-22.5, 18.9), (-19, 18.5), (-18.5, 19)])]).difference(R(-20, -50, 20, -29.7))
add("concrete", "lowpath", LOWPATH)
# the front ends of the two beds beside the great steps, rebuilt since the tour: a pale granite kerb .30 high, set back round the bench, which stands on the brick; round the corner one stone of full height and
# one that slopes down to the old low kerb (autumn film, 626 to 632 and 1716 to 1722; the places from the 2024 aerial, which has the recess already)
LSREC = R(17.95, -44, 20.75, -41.75); LSFRONT = R(15.3, -43.3, 23.75, -39.2).difference(LSREC); LSKERB = [[(15.05, -43.3), (17.95, -43.3), (17.95, -41.75), (20.75, -41.75), (20.75, -43.3), (23.75, -43.3), (23.75, -42.4)], [(23.75, -42.4), (23.75, -41.2)]]
for f in (lambda q: q, west):
    g = Polygon(f(list(LSREC.exterior.coords)[:-1])); add("brick", "upper", g); add("leafbed", "lsbed", Polygon(f(list(LSFRONT.exterior.coords)[:-1])))
add("concrete", "upper", R(-23.6, 36.3, 23.3, 37.45))      # paved strip under the benches, between the wrapped hedge and the bricks
add("concrete", "neramp", Polygon([(20.3, 21.5), (21.5, 20.3), (25.55, 24.35), (24.35, 25.55)]))
bed(-55.3, -14.0, -43.9, 14.6, m="lawn")          # under a frost blanket in the drone films, with two round beds and the wellhead
for x, y, q in ((-49.2, 6.7, 2.1), (-49.6, -7.2, 2.15), (-49.35, .45, 1.55)): add("ivy", "upper", Point(x, y).buffer(q, 12))
add("mulch", "upper", R(-55.3, -15.45, -43.9, -13.9)); add("concrete", "upper", R(-57.6, -14.0, -57.2, 14.6)); add("greywalk", "upper", R(-57.3, -14.0, -55.3, 14.6))
for xc, s_ in ((38.3, 1), (-38.6, -1)): add("leafbed", "upper", R(min(xc, xc - s_ * 7.0), -5.9, max(xc, xc - s_ * 7.0), 5.9)); add("limestone", "upper", Point(xc, 0).buffer(4.35, 32).intersection(R(min(xc, xc - s_ * 4.8), -4.4, max(xc, xc - s_ * 4.8), 4.4)))      # low shrubs behind the curved seats
bed(-38.7, 43.3, -26.6, 60.6, m="lawn"); add("lawn", "upper", R(26.8, 43.3, 38, 60))
for s_ in (1, -1):      # the two bluestone courts before Uris; the yew hedges on both sides stand back a metre behind the benches (lidar, 370, 372, 396)
    M_ = lambda *r: R(min(s_ * r[0], s_ * r[2]), r[1], max(s_ * r[0], s_ * r[2]), r[3])
    add("courtslab", "upper", M_(13.9, 43.0, 27.65, 60)); add("mulch", "upper", M_(27.6, 43.3, 28.35, 60)); add("mulch", "upper", M_(26.5, 43.3, 27.5, 45.6)); add("mulch", "upper", M_(26.5, 57.3, 27.5, 60))
def _arc(cx, cy, r, a0, a1, n=8): return [(round(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 3), round(cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 3)) for k in range(n + 1)]
def _bow(x0, y0, x1, dy, n=6): return [(round(x0 + (x1 - x0) * k / n, 3), round(y0 + dy * (1 - (2 * k / n - 1) ** 2), 3)) for k in range(1, n)]
FBED = _arc(17.62, 45.85, 1.10, 90, 0) + _bow(18.72, 45.85, 22.88, -.27) + _arc(23.98, 45.85, 1.10, 180, 90) + _arc(23.98, 57.05, 1.10, 270, 180) + _bow(22.88, 57.05, 18.72, .27) + _arc(17.62, 57.05, 1.10, 0, -90)      # bowed ends and a quarter scooped out of every corner (370, 372, lidar); the wall on this line: urisLawn (area_uppercampus.cpp)
add("bedsoil", "fbed", Polygon(FBED)); add("bedsoil", "fbed", Polygon([(-x, y) for x, y in FBED]))
add("lawn", "upper", R(-13.1, 43.0, 13.1, 60)); add("mulch", "upper", unary_union([R(12.95, 43.0, 13.95, 60), R(-13.95, 43.0, -12.95, 60)] + [R(min(x, x + 1.1), y0, max(x, x + 1.1), y1) for x in (13.9, -15.0) for y0, y1 in ((43.0, 45.6), (57.3, 60))])); add("mulch", "upper", R(-3.5, 50.9, 3.5, 55.35)); add("concrete", "upper", R(-2.8, 51.6, 2.75, 54.7))      # Curl: a frame of lilyturf round a pale slab (drone2 312, 394)
# west upper quad
# before Mathematics (December films of 2021 and 2022, 2017 lidar, the court as it is in 2026): the path from the east stops at a ring of the same pale aggregate round the bed of the
# great plane; bricks run past it from Earl Hall to Havemeyer and up to the door; a strip of low evergreen with a rail divides the lawns from both
MX0, MX1, MY = -83.85, -73.5, 40.6      # west edge of the lawns, their edge towards the ring, axis of the court
add("bedsoil", "upper", unary_union([R(-85.0, 15.65, MX0, 34.5), R(-84.72, 33.55, MX1, 34.5), R(-74.1, 33.55, MX1, 39.55), R(-84.72, 46.75, MX0, 62.3), R(-84.72, 46.75, MX1, 47.65), R(-74.1, 41.65, MX1, 47.65)]))
add("lawn", "upper", pol((MX0, 15.65), (-43.5, 15.65), (-43.5, 39.55), (MX1, 39.55), (MX1, 33.55), (MX0, 33.55))); add("lawn", "upper", curved([(MX1, 41.65), (-43.55, 41.65), (-43.55, 57.88), (-54.68, 57.88), (-54.68, 62.45), (MX0, 62.45), (MX0, 47.65), (MX1, 47.65)], .12))
MRING = R(-84.72, 34.5, -74.1, 46.75); MBED = pol((-87.11, 36.79), (-84.72, 36.79), (-84.72, 36.45), (-75.95, 36.45), (-75.95, 44.51), (-84.72, 44.51), (-84.72, 44.17), (-87.11, 44.17))
add("greywalk", "upper", unary_union([MRING, R(-74.2, 39.55, -43.45, 41.65), R(-44.75, 36.85, -43.45, 39.6)]).difference(MBED)); add("ivy", "mbed", MBED)
add("brick", "mramp", R(-87.25, 47.0, -84.72, 62.7))
add("granite", "hsta", R(-105.3, 70.0, -99.12, 71.05)); add("granite", "hstb", R(-105.3, 70.35, -100.25, 71.05)); add("granite", "hstc", R(-105.3, 70.7, -101.6, 71.05)); add("concrete", "hland", R(-105.3, 71.05, -102.0, 73.6)); add("concrete", "hramp", R(-102.0, 71.05, -93.66, 73.55))
# court of the Scholars' Lion: slabs along its two hedges, the benches stand half on them; from their east end a band crosses the walk to the corner of the next lawn (tour 428 to 446, lidar)
add("palestone", "upper", R(-54.66, 57.84, -44.0, 58.48)); add("palestone", "upper", R(-54.66, 58.48, -53.96, 62.45)); add("palestone", "upper", R(-81.5, 62.45, -53.96, 63.1)); add("granite", "upper", R(-44.0, 57.84, -38.7, 58.48)); add("palestone", "upper", R(-72.27, 72.92, -54.2, 73.58))
# the stone band goes on along Havemeyer's foot: round the corner, across the bay of the four bicycle posts with dark paving behind them, and before the porch steps (walk with children 770 to 778, sept 1342, 1358)
add("palestone", "upper", R(-73.37, 72.92, -72.93, 74.0)); add("palestone", "upper", R(-78.62, 74.0, -72.27, 74.65)); add("flagstone", "upper", R(-78.62, 74.65, -72.27, 76.2)); add("palestone", "upper", R(-92.32, 72.17, -80.38, 72.97))
add("granite", "upper", R(26.65, 60.07, 27.28, 66.0)); add("granite", "upper", R(27.28, 60.07, 38.65, 60.70)); add("granite", "upper", R(38.02, 58.32, 38.65, 60.07)); add("granite", "upper", R(38.65, 58.32, 43.40, 58.95))      # one row of dark slabs parts the walks on edge from the flat brick east of Uris and turns round the lawn's corner (sept 1202, 1210, 1214)
add("concrete", "upper", R(-82.4, 14.05, -43.9, 15.65)); add("concrete", "upper", R(-85.6, -15.4, -55.3, -13.45)); add("concrete", "upper", R(-76.3, -13.5, -74.55, -5.2)); [add("concrete", "upper", Polygon([(x, -13.5), (x + o * .6, -13.5), (x + o * .30, -13.42), (x + o * .08, -13.2), (x, -12.9)])) for x, o in ((-76.3, -1), (-74.55, 1))]      # the branch to the south side of Earl Hall, both corners rounded by feet (aerial; film, 1530 to 1534)
# The court is one drawing about the axis y 40.48: a rectangle framed in pale stone (x -94.86 to -90.15, y 36.65 to 44.31), before the door a field between the slabs of the two lamps, at either end of the line x -90.15 a bay for three
# bins, 2.6 m square; one slab in the middle of each. The frame's stones run on as the edge of the lawns and across the walk. Read from the September film laid on the ground (1430 to 1438), with the cameras 14 cm lower than solved: at the
# feet of the two lamps the films stand that much too high, which had moved everything here by up to a metre (flag b11). Seen: all of the south side, the middle, the north edge of the frame. Mirrored: the northern bay and the stone along the bed's north side.
MCN = pol((-98.95, 43.5), (-94.72, 43.5), (-94.72, 44.17), (-90.01, 44.17), (-90.01, 46.62), (-87.25, 46.62), (-87.25, 62.3), (-98.95, 62.3)); MBAY = [R(-88.75, 20.5, -87.0, 23.7), R(-88.75, 29.9, -87.0, 33.2)]
MCS = pol((-98.95, 15.7), (-88.3, 15.7), (-87.11, 16.9), (-87.11, 34.24), (-90.01, 34.24), (-90.01, 36.79), (-94.72, 36.79), (-94.72, 37.5), (-98.95, 37.5)).difference(unary_union(MBAY))      # bays of brick for the two seats
add("lawn", "mbank", MCN); add("lawn", "upper", MCS)      # the two small lawns with the red maples: box along the wall, azaleas behind the benches, lilyturf along the bricks (owner's film of autumn 2026, 1376 to 1466)
MTREE = ((-92.35, 52.8), (-92.6, 26.9)); MDISC = [Point(*q).buffer(1.78, 16) for q in MTREE]; MMUL = [R(-98.95, 47.2, -96.9, 61.5), R(-98.95, 15.7, -96.9, 34.2), pol((-98.95, 43.5), (-90.9, 43.5), (-90.9, 45.3), (-94.4, 47.4), (-98.95, 47.4)), pol((-98.95, 37.5), (-90.9, 37.5), (-90.9, 35.7), (-94.4, 33.6), (-98.95, 33.6))]
MTURF = [R(-88.25, 47.3, -87.25, 62.3), R(-90.9, 44.17, -90.01, 47.5), R(-90.9, 46.62, -87.25, 47.5), R(-94.72, 44.17, -90.01, 45.0), R(-88.25, 16.5, -87.11, 34.24), R(-89.4, 20.0, -88.2, 24.2), R(-89.4, 29.4, -88.2, 34.0), R(-90.9, 33.4, -90.01, 36.79), R(-90.9, 33.4, -87.11, 34.24), R(-94.72, 35.95, -90.01, 36.79)]
for q in MMUL + MDISC + MTURF: add("bedsoil", "mbank" if q.centroid.y > MY else "upper", q.intersection(MCN if q.centroid.y > MY else MCS))
for x0, x1, y0, y1 in ((-95.02, -94.72, 37.5, 43.5), (-90.29, -90.01, 36.79, 44.17), (-87.39, -87.11, 34.24, 36.51), (-87.39, -87.11, 36.79, 44.17), (-87.39, -87.11, 44.45, 46.62), (-90.01, -84.72, 36.51, 36.79), (-90.01, -84.72, 44.17, 44.45), (-85.0, -84.72, 34.24, 36.51), (-85.0, -84.72, 44.45, 46.62), (-87.25, -84.72, 46.62, 46.9), (-98.95, -98.4, 38.85, 42.15), (-98.95, -95.02, 42.15, 43.5), (-98.95, -95.02, 37.5, 38.85)): add("palestone", "upper", R(x0, y0, x1, y1))      # flush pale stone: the frame, the bands across the walk, a slab under each lamp by the door
add("palestone", "upper", R(-100.58, 62.45, -81.5, 63.1))      # the edge of the terrace: the row of slabs from Havemeyer's porch runs on, with a slot drain between it and the balustrade (sept 1354, 1360, 1376)
MEW = curved([(-95.4, 7.0), (-84.95, 7.0), (-84.95, 14.05), (-95.4, 14.05)], .3); add("ivy", "mew", MEW); EOB = curved([(-99.5, -35.6), (-88.4, -35.6), (-88.4, -16.5), (-99.5, -16.5)], .25); add("lawn", "upper", EOB); DLAWN = Polygon([(-100, -60.75), (-89.55, -60.75), (-89.55, -58.6), (-88.55, -55.2), (-88.55, -43.4), (-100, -43.4)]); add("lawn", "upper", DLAWN)
add("lawn", "upper", R(-85.6, -43.4, -44.4, -15.4)); add("lawn", "upper", R(-84.5, -60.92, -55.5, -45.2)); add("palestone", "upper", R(-55.5, -60.92, -55.15, -45.2))      # hedge against stone on both sides: a flush pale strip runs along it and on to Dodge's corner (2024 aerial; drone2 406; sept 1652, 1664)
bed(-53.2, -43.4, -43.75, -15.4, m="mulch"); bed(-55.9, -43.4, -53.2, -41.9, m="mulch"); add("gravel", "upper", R(-58.3, -32.9, -54.1, -27.7))      # a thicket of bare twigs beside the walk; the gravel before the Great God Pan (alumni film, 5:10 to 5:16)
add("lawn", "earlw", R(-118.4, -14.4, -104.4, 17.8)); add("concrete", "earlp", R(-118.4, -.75, -115.3, 2.15)); add("brick", "earlt", R(-104.4, -16.9, -101.8, 17.8)); add("concrete", "earlt", R(-104.4, -8.6, -101.8, 10.2)); add("concrete", "upper", R(-101.8, -8.6, -99.4, 10.2)); add("ivy", "upper", curved([(-96, -13.5), (-76.9, -13.5), (-76.6, -13.42), (-76.38, -13.2), (-76.3, -12.9), (-76.3, -8.5), (-96, -8.5)], .3))
add("bedsoil", "upper", Polygon([(-57.6, -14.0), (-57.3, -13.7), (-57.3, -5.2), (-74.55, -5.2), (-74.55, -12.9), (-74.47, -13.3), (-74.25, -13.65), (-73.85, -14.0)])); bed(-82.4, 5.4, -57.3, 14.0); add("concrete", "upper", unary_union([R(-58.1, 5.4, -57.4, 9.0), R(-58.1, -8.75, -57.4, -5.2)]))      # a strip of flags under the bench before either hedge (sept 1490); the walk runs between the leaf bed and the hedge of the lawn (2017 lidar, drone2 284 and 302, April 2026)
for x in (-94, -80, -73.6, -55, -99.7):
    c = x + {-94: .80, -80: .5, -73.6: .45}.get(x, 0)      # the second pair from the west: aerial -93.72 and -92.65, film of September -93.97 and -92.95
    for u in (-.88, .22): add("palestone", "upper", R(c + u, 63.1, c + u + .66, 69.95 if x < -98 else 70.98 if x == -94 and u < 0 else 73.58 if x == -55 or x == -73.6 and u > 0 else 74))      # two rows of slabs, .66 wide, with .44 of brick between them; no course of bricks beside them, the herringbone is cut against the stone (kid 768 to 788, sept 1348 to 1374, tour 430, 432)
# east upper quad
# before the chapel's porch: flush pale strips along the brick, no hedge there any more; behind each lawn a planted bed under its tree with a low box edge, partly wrapped (320 to 330, 886 to 890; lidar)
CHAPEL_LAWNS = [[(43.4, 2.75), (56.95, 2.75), (56.95, 6.95), (54.6, 6.95), (54.6, 7.6), (53.2, 8.2), (53.2, 12.5), (45.2, 12.5), (44.6, 11.6), (43.4, 9.9)], [(43.4, -13.75), (43.95, -14.25), (45.1, -14.5), (52.6, -14.5), (52.6, -8.9), (54.8, -8.2), (56.95, -8.2), (56.95, -3.45), (43.4, -3.45)]]
CHAPEL_BEDS = [[(54.6, 6.95), (56.95, 6.95), (58.5, 7.4), (58.5, 12.5), (58.3, 12.1), (57.9, 12.5), (53.2, 12.5), (53.2, 8.2), (54.6, 7.6)], [(52.6, -14.5), (59.0, -14.5), (59.0, -10.7), (58.7, -10.2), (58.1, -9.8), (58.1, -8.6), (56.95, -8.2), (54.8, -8.2), (52.6, -8.9)]]
for c in CHAPEL_LAWNS: add("lawn", "upper", Polygon(c))
for c in CHAPEL_BEDS: add("ivy", "upper", Polygon(c))
bed(60.8, -13.6, 75, -9.6)
add("aggregate", "chapn", Polygon([(43.4, 9.9), (44.6, 11.6), (45.2, 12.5), (57.9, 12.5), (58.3, 12.1), (58.5, 12.5), (62.3, 12.6), (73, 12.6), (73, 14.8), (57.35, 14.8), (57.35, 15.1), (44.2, 15.1), (44.1, 16.7), (43.4, 17.4)])); add("aggregate", "chapw", R(58.5, 8.2, 61.8, 12.7)); add("aggregate", "upper", pol((58.1, -8.75), (62.0, -8.75), (62.0, -9.7), (61.2, -9.7), (61.2, -13.5), (59.0, -13.5), (59.0, -10.7), (58.7, -10.2), (58.1, -9.8))); add("aggregate", "upper", unary_union([R(43.25, -16.6, 59.2, -14.5), R(59.2, -16.6, 97.75, -13.4), Polygon([(43.25, -13.75), (43.4, -13.75), (43.95, -14.25), (45.1, -14.5), (43.25, -14.5)]), Polygon([(43.25, -15.8), (45.7, -15.8), (43.4, -18.35), (43.25, -18.35)])])); add("aggregate", "upper", R(76, -17.02, 103.3, -4.8)); add("mulch", "upper", pol((97.6, -13.3), (99.9, -11.0), (103.3, -11.0), (103.3, -13.6), (97.6, -13.6))); add("concrete", "upper", R(74.92, -13.63, 80.6, -4.8)); add("ivy", "upper", R(71.15, -9.7, 74.92, -7.9))      # poured field at the foot of the chapel, its edge in line with the kerb of the bed (feb21 982, 986)
AVERY_BEDS = [[(54.32, 33.6), (43.4, 33.6), (43.4, 17.4), (44.1, 16.7), (44.1, 15.4), (44.2, 15.12), (44.5, 15.0), (57.35, 15.0), (57.35, 16.6), (54.32, 16.6), (54.32, 19.25), (52.63, 19.25), (52.63, 32.25), (54.32, 32.25)],
              [(54.32, 42.1), (43.4, 42.1), (43.4, 58.4), (49.6, 63.6), (54.32, 63.6), (54.32, 61.3), (52.63, 61.3), (52.63, 48.4), (54.32, 48.4)], [(43.4, 35.1), (50.4, 35.1), (50.4, 37.5), (43.4, 37.5)]]      # the bed reaches round Avery's corner to the stoop; behind it lie the gratings of the areaway (336, 338, 886; lidar points below the pavement)
for c in AVERY_BEDS: add("lawn", "upper", Polygon(c))
PHI_LAWN = [(58.95, -43.42), (58.95, -16.6), (92.1, -16.6), (93.15, -17.35), (94.0, -18.7), (94.6, -20.6), (94.6, -43.42)]; PHI_LAWN = Polygon(PHI_LAWN)
# beds between Philosophy's wall and its walk, with paved recesses for three stone benches; the northern end curves round to the stair (seconds 916, 924, 938, 942)
PHI_KERB = [(97.56, -17.02)] + [(97.52 - 1.64 * math.sin(k * math.pi / 20), -18.6 + 1.56 * math.cos(k * math.pi / 20)) for k in range(1, 10)] + [(95.88, -18.6), (95.88, -18.95), (97.15, -18.95), (97.15, -21.8), (95.88, -21.8), (95.88, -25.2), (97.15, -25.2), (97.15, -28.0), (95.88, -28.0), (95.88, -31.5), (97.15, -31.5), (97.15, -34.3), (95.88, -34.3), (95.88, -35.68)]
add("aggregate", "upper", R(92, -44, 100.4, -16.5)); add("aggregate", "upper", R(59, -16.8, 92.3, -16.35)); add("mulch", "upper", Polygon(PHI_KERB + [(99.9, -35.68), (99.9, -17.45), (108, -17.45), (108, -16.95), (97.55, -16.95)])); add("lawn", "upper", PHI_LAWN); ivy_buell = pol((58.95, -28.5), (58.95, -17.3), (59.8, -17.3), (60.2, -25.4), (61.2, -26.0), (69.0, -26.2), (71.6, -26.9), (73.0, -29), (73.6, -32), (73.2, -35.6), (72.4, -36.4), (69.4, -36.4), (69.4, -28.5))      # one lawn before Philosophy and round Buell, with a planted edge along the ramp and the walls (908 to 930)
add("lawn", "upper", unary_union([R(54.75, -61.2, 72.4, -45.6), R(72.3, -59.6, 85.4, -45.6)])); add("lawn", "upper", unary_union([R(86.7, -59.6, 97.0, -45.6), R(94.2, -61.2, 97.0, -59)])); add("lawn", "upper", Polygon([(43.4, -43.4), (56.9, -43.4), (56.9, -15.9), (45.65, -15.9), (43.4, -18.35)])); add("concrete", "upper", R(56.9, -28.4, 58.95, -15.9)); add("lawn", "upper", R(56.9, -43.4, 69.4, -28.4)); add("ivy", "upper", ivy_buell); add("concrete", "upper", unary_union([R(73.8, -43.6, 75.4, -37), R(69, -38.4, 75.4, -37)]));
add("ivy", "upper", affinity.scale(Point(86.1, -40.0).buffer(1, 14), 2.25, 1.95))          # low evergreen planting round the foot of the Thinker (928, kid 1738)
KSTEPS = R(78.2, -61.1, 94.2, -59.5)      # four broad steps from the terrace down to the lawns, between the piers of the balustrade (both from the 2017 lidar)
add("brick", "kterr", unary_union([R(50, -88.1, 55.2, -72.9), R(50, -73, 117.9, -61.2)]).difference(KSTEPS)); add("palestone", "kterr", R(50.8, -74.5, 54.6, -74.0)); add("palestone", "kterr", R(50.8, -74.1, 52.0, -66.4));      # stone round the head of the plaza stair and along the fence by Kent, brick again behind it (1252)
add("lawn", "kslope", R(71.9, -61.2, 78.2, -57.2))
DSTEPS = R(-89.2, -60.92, -83.85, -59.3)      # and four before Dodge, down to the walk between the lawns (seconds 1612 and 1620 of the September film, lidar)
add("brick", "dterr", unary_union([R(-116.6, -71.7, -57.4, -60.92), R(-57.41, -71.7, -50.4, -60.92), R(-55.04, -73, -51, -69)]).difference(DSTEPS))
for x in (-83.45, -89.75, -78.07, -95.25): add("palestone", "dterr", R(x - .24, -68.4 if abs(x + 86.6) < 4 else -71.16 if x < -90 else -68.44, x + .24, -61.42))      # bands from the steps to the balustrade (1628, 1640, 1646; the leaf-off aerial shows two of them)
add("palestone", "dterr", R(-89.5, -68.44, -77.83, -68.05)); add("palestone", "dterr", R(-89.95, -61.42, -51.45, -60.92)); add("palestone", "dterr", R(-55.5, -71.7, -55.15, -61.42)); add("courtslab", "dterr", R(-55.15, -67.02, -51.45, -61.42)); add("palestone", "dterr", R(-55.15, -67.52, -51.45, -67.02))      # the band at the head of the steps is one line as far as the parapet, a field of slate south of it (2024 aerial, drone2 406); along the foot of the portico's steps and at the head of the lower ones
for x in (-80.85, -86.53, -92.5): add("palestone", "dterr", R(x - .32, -65.55, x + .32, -64.9))      # single square slabs in the middle of each field
add("palestone", "upper", R(-87.1, -58.15, -85.95, -57.05)); add("palestone", "upper", R(-89.2, -59.32, -83.85, -59.0))      # below the steps
add("palestone", "kterr", R(71.9, -62.45, 101.7, -61.1).difference(KSTEPS)); add("palestone", "kterr", R(76.95, -68.0, 89.4, -67.6)); add("palestone", "kterr", R(76.95, -71.1, 78.4, -67.6)); add("palestone", "kterr", R(54.0, -72.2, 78.4, -71.02)); add("palestone", "kterr", R(94.6, -72.2, 117.9, -71.02))
for x, w in ((72.6, 1.36), (78.2, .5), (83.3, .5), (88.65, .5), (94.1, .5), (101.0, 1.36)): add("palestone", "kterr", R(x - w / 2, -71.5, x + w / 2, -62))      # 1214, 1230: camera fitted to the piers
add("concrete", "upper", unary_union([R(69.4, -45.65, 94.62, -43.42), R(94.5, -45.65, 96.15, -44.0), R(96.1, -44.19, 100.4, -44.0), R(84.35, -59.45, 85.44, -58.85), R(86.69, -59.45, 87.75, -58.85)])); add("lawn", "upper", R(96.15, -61.1, 98.4, -44.19)); add("mulch", "upper", R(98.4, -61.1, 100.4, -44.19))      # slabs, not brick, up to the steps of Philosophy; south of them lawn as far as the bushes along its wall (kid 1744, 1750, tour 1218); 2.2 m from kerb to kerb (kid 1728, 1738, 1746, feb21 1102, 1134)
for x0, x1 in ((50.0, 50.80), (-51.45, -50.65)): add("limestone", "upper", R(x0, -70.6, x1, -48.95))      # under the broad step along the balustrade (sept 664, 668; the west like the east)
add("concrete", "upper", R(54.75, -45.6, 86.4, -43.42)); add("concrete", "upper", R(85.4, -59.6, 86.7, -44));
bed(108.6, 2, 116.6, 14.2); bed(109.6, -9, 116.6, -2)
add("concrete", "upper", R(-41.45, 66.88, -39.4, 67.34)); add("concrete", "upper", R(-41.45, 67.3, -40.75, 71.0))      # pale slabs round the corner of the terrace wall, and under the bicycle posts (424)
for x, y in ((-37.9, 66.84), (-36.5, 66.95), (-35.2, 67.0)): add("concrete", "upper", R(x - .28, y - .28, x + .28, y + .28))
add("concrete", "upper", R(100, 9, 108.6, 16))
# Avery / Fayerweather court: a raised middle (roof of the library extension) symmetrical about y = 40.3 and x = 86.3, with broad
# brick steps north and south, a landing to Avery on the west and steps down to Fayerweather's walk on the east
def ns(g):                                   # a shape and its mirror image across the court's east-west axis
    from shapely.affinity import scale
    return unary_union([g, scale(g, yfact=-1, origin=(0, 40.3))])
add("chapelwalk", "chapn", unary_union([R(70.4, 14.9, 73, 17.9), R(73, 12.7, 74, 17.9), R(74, 8, 100, 18.72), R(100, 8, 108.6, 19.4)])); add("concrete", "chapn", R(57.35, 14.8, 61.4, 17.9)); add("mulch", "chapn", R(70.4, 14.95, 72.6, 16.6))      # flags, a gutter of odd slabs, the stoop along Avery (area_chapelcourt_grounds.cpp), a small bed at its end
for q in (R(58.2, 15.42, 69.8, 16.6), R(53.22, 19.95, 54.4, 31.55), R(53.22, 49.05, 54.4, 60.65)): add("concrete", "avpit", q)
CHAPEL_NBED = [(61.75, 9.2), (65.7, 9.2), (65.7, 8.85), (70.85, 8.85), (70.85, 7.85), (76.15, 7.85), (75.3, 12.4), (75.15, 12.85), (74.8, 13.1), (74.3, 13.1), (63.0, 12.8), (62.3, 12.65), (61.85, 12.3), (61.75, 11.8)]; add("mulch", "chapn", Polygon(CHAPEL_NBED)); add("mulch", "chapw", pol((59.7, 12.75), (59.9, 11.4), (61.7, 11.3), (61.7, 12.1), (62.0, 12.6), (61.6, 12.88)))      # the second round the lamp in its lilyturf
add("chapelwalk", "avery", R(72.7, 18.72, 100, 20.05))      # poured kerb at the head of the steps; its two rows of brown brick are laid in area_chapelcourt_grounds.cpp (862, 864, 866)
add("courtbrick", "avery", R(72.6, 20.05, 100.4, 63.5)); add("palestone", "avery", unary_union([R(72.6, 19.4, 72.7, 20.05), R(100, 19.4, 100.4, 20.05)]))
for y in (23.1, 28.0, 32.5, 37.85, 42.75, 48.1, 52.6, 57.5): add("palestone", "avery", R(72.6, y - .24, 100.4, y + .24))
add("palestone", "avery", R(72.6, 60.42, 100.4, 61.38)); add("palestone", "avery", R(72.6, 63.62, 100.4, 64.58))      # each with a slot drain along its middle (tour 802, 806)
for x in (76.3, 96.5): add("palestone", "avery", R(x - .3, 20, x + .3, 60.2))
for x in (81.5, 91.1): add("palestone", "avery", unary_union([R(x - .25, 57.7, x + .25, 60.2), R(x - .25, 20, x + .25, 22.9)]))
# five risers 1.1 m apart; the two lowest treads run on in front of the planters' ends to the low beds (806, 828, lidar)
for k, z in enumerate(("ct1", "ct2", "ct3", "ct4")): h = 5.15 if k < 2 else 3.2; add("courtbrick", z, ns(R(86.3 - h, 52.8, 86.3 + h, 57.2 - 1.1 * k)))
add("courtbrick", "avdoor", ns(R(72.6, 43.0, 76.1, 46.4)))
add("courtbrick", "court", unary_union([R(81.3, 27.8, 91.3, 52.8), R(72.6, 37.6, 91.9, 43.0)]))
for y in (32.5, 48.1): add("palestone", "court", R(81.3, y - .24, 91.3, y + .24))
for y in (37.85, 42.75): add("palestone", "court", R(76.6, y - .25, 91.6, y + .25))
add("palestone", "court", R(91.05, 37.6, 91.55, 43.0)); add("palestone", "court", ns(R(83.1, 52.1, 89.5, 52.52)))      # a pale strip behind the nosing at the head of each flight (842, 856)
add("brick", "schm", R(72.6, 64.2, 118, 76.3)); add("palestone", "schm", R(72.6, 73.9, 101.3, 76.3)); add("palestone", "schm", R(82.7, 71.5, 91.35, 74))      # strip along the wall and round the steps (second 816)
for x in (72.95, 81.9, 91.05, 100.07, 108.55): add("palestone", "schm", R(x - .33, 64.2, x + .33, 74))
# ---- Uris, the round reading room and the plazas to the north (levels from the 2017 city lidar) ----
RC = Point(.27, 125.8)                     # centre of the reading room
def poly(*p): return Polygon(p)
add("brick", "uris", unary_union([R(-40.3, 69.9, -24.3, 76.4), R(-40.3, 76, -34.7, 123.5), R(-40.3, 117, -24, 123.5)]))
add("brick", "uris", unary_union([R(24.7, 69.9, 40.3, 76.4), R(35.1, 76, 40.3, 123.5), R(24, 117, 40.3, 123.5)]))
# pale strips of the terraces, one to a bay of the wings (squared up from drone2 312 and 332); the east side as its mirror image
for sg in (0, 1):
    XR = lambda x0, y0, x1, y1, sg=sg: R(.05 - x1, y0, .05 - x0, y1) if sg else R(x0, y0, x1, y1)
    for r in ((-39.05, 70, -38.4, 122.9), (-34.95, 76, -34.65, 117.4), (-39.05, 122.35, -24, 122.9), (-39.05, 70, -24.4, 70.4)): add("limestone", "uris", XR(*r))
    for i in range(16): y = 72.45 + 2.945 * i; add("limestone", "uris", XR(-38.4, y - .25, -24.4 if y < 76 else -34.8, y + .25))
    for y in (117.25, 119.9): add("limestone", "uris", XR(-38.4, y - .3, -24, y + .3))
    for x in (-34.1, -28.85, -23.9): add("limestone", "uris", XR(x - .26, 117, x + .26, 122.6)); add("limestone", "uris", XR(x - .26, 70, x + .26, 76))
add("brick", "uris", R(-24.3, 68.9, 24.7, 69.8))
add("concrete", "sramp", R(-40.3, 67.8, -24.3, 69.6)); add("concrete", "sramp", R(24.7, 67.8, 40.6, 69.6))
add("concrete", "void", R(-43.4, 98.6, -40.4, 124.4))                              # deep gap between the ramp and the terrace wall
add("concrete", "uramp", R(-53.6, 98.0, -43.4, 125.32)); add("bandy", "uramp", R(-53, 125.3, -43.6, 127.2))      # bricks in rows along the way, from the aerial and lidar (tour 498, 500); the grey slabs before them are laid by src/area_northplaza.cpp
add("concrete", "void", unary_union([R(-54.76, 98.5, -53.7, 105.9), R(-54.76, 107.6, -53.6, 124.2)])); add("concrete", "dodge", unary_union([R(-53.75, 105.9, -48.95, 122.3), R(-54.76, 105.9, -53.6, 107.6)])); add("concrete", "dodgel", R(-53.75, 99.2, -48.95, 105.9)); add("concrete", "ygap", R(-77.4, 122.9, -54.7, 124.2))
YW = [(-84.3, 134.6), (-75.9, 124.4)]                                        # wall along the edge of the plant's slab (2022 aerial, lidar)
add("concrete", "plant", Polygon([(-83.2, 141.6), (-98.4, 141.6), (-98.4, 135), YW[0], YW[1], (-67.4, 124.2), (-67.4, 134.0), (-68.9, 134.0), (-68.9, 138.5), (-83.2, 138.5)]))
add("concrete", "ybay", unary_union([Polygon([(-92, 111.9), (-76.9, 111.9), (-76.9, 118.5), (-92, 118.5)])])); add("concrete", "ybay", Polygon([(-92, 118.5), (-76.9, 118.5), (-76.9, 123.0), (-76.4, 124.4), YW[1], YW[0], (-92, 134.6)]))
add("concrete", "yslope", Polygon([(-87, 116), (-82.6, 116), (-82.6, 118.5), (-87.5, 118.5)])); add("concrete", "yslope", Polygon([(-87.5, 118.5), (-82.6, 118.5), (-82.6, 121), (-88, 121)])); add("concrete", "yslope", Polygon([(-88, 121), (-82.6, 121), (-82.6, 123.5), (-88, 123.5)])); add("concrete", "yslope", Polygon([(-88, 123.5), (-82.6, 123.5), (-85.2, 125.5), (-88, 125.5)]))
add("concrete", "ypl", unary_union([Polygon([(-102, 100.5), (-69.5, 100.5), (-69.5, 111.9), (-87, 111.9), (-87, 116), (-88, 121), (-88, 125.5), (-89.6, 130), (-89.9, 134.6), (-102, 134.6)])]))
for y, h, xb in ((68.7, .24, 55.1), (73.1, .27, 55.1), (81.9, .25, 55.1), (90.5, .25, 55.1), (99.1, .25, 72.4), (108.5, .30, 64.1), (116.3, .33, 72.4)):      # flattened frames of kid 1204 to 1218 and tour 708 to 718
    add("limestone", "upper", R(41.0, y - h, xb, y + h))
add("limestone", "upper", R(55.05, 64.2, 55.7, 117.0)); add("palestone", "upper", R(55.05, 63.0, 72.6, 64.2))      # and the strip along the north foot of Avery, which it runs into (kid 1490, tour 750)
add("limestone", "upper", R(55.05, 64.4, 55.7, 64.5)); add("limestone", "eng", R(55.05, 117.0, 55.7, 120.0)); add("limestone", "upper", R(64.0, 98.0, 64.65, 117.0)); add("limestone", "eng", R(64.0, 117.0, 64.65, 120.0)); add("limestone", "upper", R(40.85, 69.9, 41.35, 104));
add("limestone", "upper", R(-54.78, 73.58, -54.12, 98.6))      # no band goes on across the walk to Uris (kid 794, feb21 514)

# Pupin plaza: raised planting beds behind broad granite kerbs, levels and outlines from the lidar and the leaf-off aerial. The kerbs themselves are in src/area_northplaza.cpp
def kerbbed(x0, y0, x1, y1, a=.55, wide=0, m=1.2):       # soil inside the kerb; the kerb widens to `wide` along the middle of each side
    g = R(x0 + a, y0 + a, x1 - a, y1 - a)
    if wide: lx, ly = (x1 - x0) * .262, (y1 - y0) * .262; g = g.difference(unary_union([R(x0, y0 + ly, x0 + wide, y1 - ly), R(x1 - wide, y0 + ly, x1, y1 - ly), R(x0 + lx, y0, x1 - lx, y0 + wide), R(x0 + lx, y1 - wide, x1 - lx, y1)]))      # square notches (drone1:184, kid:938)
    return g
PBEDS = [((-83.2, 151.1, -68.0, 166.5), .55, 1.15, "lawn"), ((-57.65, 151.1, -42.28, 166.5), .55, 1.15, "lawn"), ((-83.2, 138.5, -68.0, 146.05), .55, 0, "lawn"), ((-50.2, 138.5, -42.28, 146.05), .55, 0, "mulch"), ((-83, 171.6, -72, 175.9), .5, 0, "lawn"), ((-53.8, 171.6, -42.3, 175.85), .5, 0, "lawn")]
PSOIL = [kerbbed(*b, a, wd) for b, a, wd, _ in PBEDS]
WBED = poly((-68.5, 124.4), (-53.1, 124.4), (-53.1, 127.2), (-56.95, 132.0), (-62.5, 132.0), (-62.5, 134.9), (-68.5, 134.9))
EBED = unary_union([R(-43.3, 125, -34.2, 129.5), R(-41.0, 129.4, -34.2, 132.0)])
for (b, a, wd, m), g in zip(PBEDS, PSOIL): add("granite", "pkerb", R(*b)); add(m, "pbed", g); add(m, "pbed", g.buffer(-.8)); add(m, "pbed", g.buffer(-2.5))
add("ivy", "wbed", WBED); add("ivy", "wbed", WBED.buffer(-.8)); add("ivy", "wbed", WBED.buffer(-1.8)); add("ivy", "pkerb", EBED)
# Schapiro walk and the engineering plaza: brick bands framing pale concrete panels, 3.6 m grid
WALK = R(-26.0, 141, 27.4, 164.6).difference(RC.buffer(27.0, 48))
# (src/area_patches.cpp, pupinDeck, lays the ground before Pupin anew after the films from 2021: boards up to the wall, bricks only before the doors; it reads the sheets made here)
# pale concrete along the foot of the Northwest Corner Building and round to Pupin, and the brick mat before Pupin's door, both edged with grey plates that src/area_northplaza.cpp lays (drone1:178 to 184)
PB_ = unary_union([R(*b[0]) for b in PBEDS] + [R(-43.65, 125, -34.1, 129.85)]); lay = lambda m, z, g: add(m, z, g.difference(PB_))
# the slopes at the edges of the deck, cut out so that their breaks are edges of the mesh: boards that follow the edge, and at the foot the grey ribbed plates, 55 cm wide (85 at the head of the ramp)
lay("plaza", "north", R(-38.1, 131, -36.26, 171.45)); lay("plaza", "north", R(-94.55, 139.4, -92.9, 175.7)); lay("plaza", "north", R(-83.3, 171.45, -36.26, 173.2)); lay("plaza", "north", R(-94.55, 175.7, -83, 177.4))
lay("deckew", "north", R(-83.3, 171.45, -36.81, 172.65)); lay("deckew", "north", R(-94.0, 175.7, -83, 176.85)); lay("deckew", "north", R(-53.2, 128.05, -43.4, 129.6)); lay("deckew", "north", R(-53.2, 129.6, -43.4, 129.86)); lay("platex", "north", R(-53.2, 127.2, -43.4, 128.05))
lay("platey", "north", R(-36.81, 139.2, -36.26, 171.45)); lay("platey", "north", R(-94.55, 139.4, -94.0, 175.7)); lay("platey", "north", R(-94.55, 175.7, -94.0, 177.4))
lay("pupinpav", "pwalk", unary_union([R(-88.42, 177.4, -72, 184), R(-83, 175.8, -72, 184), R(-72.05, 173.2, -53.75, 184), R(-53.8, 175.8, -42.3, 184), R(-42.35, 173.2, -36.17, 184)]))
lay("platex", "north", R(-72.05, 172.65, -53.75, 173.2)); lay("platex", "north", R(-42.35, 172.65, -36.26, 173.2)); lay("platey", "north", R(-36.81, 171.45, -36.26, 172.65)); lay("platey", "pwalk", R(-36.81, 173.2, -36.26, 181.3)); lay("platex", "north", R(-88.42, 176.85, -83, 177.4))
add("concrete", "nwcon", unary_union([R(-98.4, 139.4, -94.55, 177.4), R(-98.4, 177.4, -88.42, 180.6), R(-98.4, 177.4, -90.6, 184)]))
add("pupinpav", "pmat", R(-67.95, 173.2, -57.65, 176.6))      # one field of bricks from the deck to the wall, nothing marks off the doors (kid 948 to 958)
add("panel", "north", unary_union([R(-36.27, 139.2, -27.2, 181), R(-27.3, 171, -25, 191), R(-27.3, 149.6, -25.84, 161), R(-27.3, 161, -26.0, 171)]))
BW = 5 * .2065; bandc = lambda c: round((c - BW / 2) / .2065) * .2065 + BW / 2      # five bricks and their joints; edges on whole bricks of the bond that the shader lays
for x in (-33.35, -29.75): add("bandx", "north", R(bandc(x) - BW / 2, 139.3, bandc(x) + BW / 2, 178.45))      # bands five bricks wide, laid across: bandx has its bricks along x, bandy along y, bandr radial (552, 584, 650)
for y in (142.6, 146.15, 149.7, 156.8, 160.2, 163.75, 167.3, 170.85, 174.4, 177.95): add("bandy", "north", R(-36.17, bandc(y) - BW / 2, -26.15 if y > 160 else -26.6, bandc(y) + BW / 2))
add("panel", "north", Point(-33.35, 153.21).buffer(2.78, 32).union(R(-34, bandc(149.7) + BW / 2, -32.7, bandc(156.8) - BW / 2)).intersection(R(-36.17, 150.13, -30.21, 156.4))); add("bandr", "north", Point(-33.35, 153.21).buffer(2.52, 32)); add("panel", "north", Point(-33.35, 153.21).buffer(1.487, 24)); add("panel", "north", R(-36, 181, -27.5, 184.95))
add("panel", "cepsr", WALK)
for x in (-23, -19.3, -16, -12.2, -8.6, -5, -1.4, 2.2, 5.8, 9.4, 13, 16.6, 19.7, 23.2): add("bandx", "cepsr", R(bandc(x) - BW / 2, 148.4 if x > 17 else 147, bandc(x) + BW / 2, 156.3 if x > 17 else 157.35 if x < -17 else 160).intersection(WALK))
for y, xa, xb in ((156.75, -16.4, 17.1), (160.05, -16.4, 17.14), (153.2, -26.2, -17)): add("bandy", "cepsr", R(xa, bandc(y) - BW / 2, xb, bandc(y) + BW / 2).intersection(WALK)); add("limestone", "cepsr", R(-26.2, 156.4, -16.4, 157.35)); add("limestone", "cepsr", R(17.14, 156.4, 27.4, 157.35))
add("concrete", "wramp", R(-26.6, 157.35, -16, 159.6)); add("bandx", "wramp", R(-26.6, 157.35, -25.05, 159.6)); add("concrete", "eramp", R(17.14, 157.35, 31.2, 159.5)); add("panel", "eland", unary_union([R(27.9, 146.4, 31.1, 156.2), R(27.3, 147.2, 28, 149.8)]))
COPING_W = [(-22.6, 141), (-19.9, 145.0), (-17.4, 148.1), (-14.5, 150.3), (-11.5, 151.6), (-8, 152.7), (-5, 153.2), (-3.5, 153.3)]
COPING_E = [(4.1, 153.3), (5.5, 153.2), (8.6, 152.6), (11.9, 151.4), (14.6, 149.8), (17, 148.1), (19.2, 146.2), (21.6, 143.4)]
add("concrete", "cbed", Polygon(COPING_W + [(-3, 152), (-20, 140)]).difference(RC.buffer(27, 48))); add("concrete", "cbed", Polygon(COPING_E + [(20, 142), (4, 151)]).difference(RC.buffer(27, 48)))
add("mulch", "garden", poly((-36.6, 138.8), (-29.6, 138.8), (-29.6, 145.58), (-28.3, 146.2), (-26.8, 147.4), (-26.3, 149.5), (-16.2, 149.5), (-17.4, 148.1), (-22.6, 141), (-27, 136), (-34.2, 134.2), (-36.6, 134.2))); add("panel", "north", poly((-27.45, 146.88), (-26.8, 147.4), (-26.6, 148.24), (-26.6, 149.09), (-27.45, 149.09)))      # the corner beside the lamp pier lies outside the wall of the bed (flag 62)
add("lawn", "garden", poly((17.9, 147.4), (18.4, 148.1), (19.5, 148.7), (21.3, 148.9), (26.8, 148.7), (28.0, 147.6), (28.9, 146.3), (30.8, 145.6), (30.8, 142.2), (23.6, 142.2), (21.9, 143.9))); add("mulch", "garden", Point(24.44, 145.33).buffer(1.05))      # level stone border towards the walk, lawn with one small tree (564, 568, 578)
add("limestone", "cepsr", poly((26.85, 149.75), (23.9, 149.8), (21.0, 150.0), (18.8, 149.9), (17.3, 149.3), (16.4, 148.7), (17.9, 147.4), (18.4, 148.1), (19.5, 148.7), (21.3, 148.9), (26.85, 148.7)))
add("panel", "cepsr", R(-20.4, 164.3, -15.5, 165.9)); add("limestone", "cepsr", R(17.14, 159.5, 31.2, 162.6)); add("ivy", "cbed", unary_union([R(21, 161.7, 30.56, 164.4), R(27.6, 164.4, 30.56, 175.6)]))
EGRID = R(28, 117.5, 47.6, 191).union(R(47, 128, 51.5, 174))
EX = (34.13, 37.81, 41.20, 44.79, 48.6); EY = (128.0, 131.55, 135.1, 138.7, 142.25, 145.9, 149.5, 156.72, 160.0, 163.4, 167.0, 170.7, 174.3, 177.95, 181.6, 185.21)      # from 584, 650, 660 and 676 straightened, and the aerial
for x in EX: add("bandx", "eng", R(bandc(x) - BW / 2, 126.4 if x < 40 else 124.95, bandc(x) + BW / 2, 185.7 if x < 40 else 168))
for y in EY: add("bandy", "eng", R(31.2, bandc(y) - BW / 2, 52.4 if y < 172 else 37.5, bandc(y) + BW / 2))
DRUM = Point(42.41, 170.72); add("bandr", "eng", DRUM.buffer(6.81, 48).difference(R(47.9, 160, 60, 190))); add("brick", "eng", unary_union([R(41, 117, 51.7, 123.6), R(51.7, 117, 78, 126.4)]))
# the edge of the plaza at the passage below Fairchild: herringbone up to a row of pale slabs, a band of brick in line with the face of the pier, then at once a whole row of panels (tour 692, 696 and 700 solved together); and the
# slabs that run along the foot of the wall under Uris's outside stair (tour 710 to 720 laid flat)
add("bandy", "eng", R(41, 124.1, 51.7, 124.95)); add("limestone", "eng", R(41.6, 123.6, 51.7, 124.1)); add("panel", "eng", R(49.12, 124.95, 51.15, 127.45)); add("bandx", "eng", R(51.15, 124.95, 51.7, 127.45)); add("bandx", "eng", R(47.9, 124.95, 48.12, 126.4))
add("limestone", "upper", R(44.2, 99.35, 44.8, 117.0)); add("limestone", "eng", R(44.2, 117.0, 44.8, 123.6))
SEAL = R(34.64, 150.01, 40, 156.21).intersection(Point(35.2, 153).buffer(4.4, 32))
add("panel", "eng", SEAL)
add("lawn", "lawnbed", R(37.38, 146.7, 47.5, 159.42).difference(Point(36.30, 153.22).buffer(3.52, 32)))
add("lawn", "ebed", R(27, 127.7, 37.1, 142.3).difference(RC.buffer(32.3, 48))); add("concrete", "void", R(24, 123.5, 34, 141.6).intersection(RC.buffer(32.1, 48)).difference(RC.buffer(29, 48)))
add("bandx", "ring", RC.buffer(26.9, 48).difference(R(-40, 90, 40, 117)))
# terrace over 120th Street
T0 = 185.72
TERR = unary_union([R(30.6, T0, 37.5, 198.4), R(37.5, 195.3, 118, 198.4)])
add("flagstone", "term", TERR)      # the dark of the joints; the slabs, pink and cream, are laid one by one in src/area_northplaza.cpp
add("concrete", "nterr", R(-27.6, 190.4, -19, 195.2)); add("concrete", "nterr", R(20.2, 189.6, 28.2, 195.2))
# steps down from both sides of Schapiro to a landing over the street; along the street front two flights of 22 steps on either side with a landing between (2017 lidar, tour 626 to 632)
for z, g in (("sunk", (28.0, 193.4, 30.25, 199.05)), ("sunk", (23.3, 194.6, 28.2, 199.05)), ("nmid", (14.9, 194.6, 17.0, 198.1)), ("nside", (28.0, 187.7, 30.25, 189.75)), ("sunk", (-32.3, 193.4, -27.3, 199.05)), ("sunk", (-27.3, 194.6, -22.7, 199.05)), ("nmid", (-16.4, 194.6, -14.3, 198.1)), ("nside", (-29.05, 187.7, -27.3, 189.75))): add("concrete", z, R(*g))
# the corner by Pupin: a low bed, behind it a roof terrace a little lower, and at the foot a bed over the street (feb21 624, 2017 lidar)
add("mulch", "nwbed", R(-35.1, 185.05, -29.9, 187.5)); add("concrete", "nwterr", R(-35.1, 187.5, -30.1, 193.2)); add("mulch", "nwbedl", R(-35.1, 193.9, -32.3, 198.1))
add("lawn", "eng", R(82, 156.4, 98.4, 171.6)); add("concrete", "eng", R(78, 146.9, 105, 156))

# ---- south campus -----------------------------------------------------------
add("limestone", "south", R(-23.2, -123.55, 21.4, -120.7)); add("limestone", "walk", R(-23.2, -120.8, 21.4, -119.85))
for x0, x1, y in ((-42.1, -23.2, -124.18), (21.4, 41.05, -124.48)): add("ivy", "south", R(x0, y, x1, -120.9)); add("limestone", "south", R(x0, y - .35, x1, y))      # the beds under College Walk's walls and the pale stone at their foot (aerial)
add("hex", "south", unary_union([R(-42.5, -127.7, 41.05, -124.5), R(-41.85, -128.6, 41.05, -127.7), R(-42.1, -124.6, -23.4, -124.53), R(-23.2, -124.9, 21.4, -123.55)])); add("palestone", "south", R(-42.55, -127.7, -42.1, -123.6))
add("hex", "south", R(-9.4, -204, 8.5, -123.8)); add("hex", "south", R(-11.9, -204, 9.8, -191.0))      # south of the beds the paving widens to the fences along the lawns (tour 1780)
# the planted strips along the middle walks and south of the walk under College Walk: raised beds behind granite kerbs 20 cm high, set back round each bench, open at the two gates, stepped back at the
# north corners for three bins. Places from the 2017 lidar and the aerial, shapes from seconds 150, 156, 158, 1316 and 1780
MIDBENCH = (-137.0, -152.3, -167.3, -182.6); MIDKERBS = []; MIDW, MIDE = -8.75, 7.85; MIR = lambda q: [(round(MIDW + MIDE - x, 3), y) for x, y in q][::-1]
for y0, y1 in ((-133.6, -132.0), (-161.2, -159.5)): add("concrete", "south", R(-10.8, y0, MIDW, y1)); add("concrete", "south", R(MIDE, y0, 10.3, y1))
for y0, y1 in ((-132.0, None), (-159.5, -133.6), (-191.2, -161.2)):
    c = [(-10.4, y0), (MIDW, y0)]
    for y in MIDBENCH[::-1]:
        if y0 < y < (y1 or -130): c += [(MIDW, y - 1.35), (-9.75, y - 1.35), (-9.75, y + 1.35), (MIDW, y + 1.35)]
    c += [(MIDW, y1), (-10.4, y1)] if y1 else [(MIDW, -130.2), (-9.15, -130.05), (-9.35, -129.4), (-9.9, -128.5), (-10.9, -127.7), (-11.9, -127.4), (-41.95, -127.4), (-41.95, -128.4)]
    for q in (c, MIR(c)):
        MIDKERBS.append(q); w = q[1][0] < 0; far = -10.55 if w else 10.1
        g = Polygon(q + [(far, q[-1][1]), (far, q[0][1])]) if y1 else Polygon(q + ([(-41.95, -129.35), (far, -129.35), (far, y0)] if w else [(far, y0), (far, -129.35), (41.05, -129.35)]))
        add("hex", "south", g); add("litter", "mwbed", g.buffer(-.1, join_style=2))
add("limestone", "south", R(-5.07, -190.5, 4.13, -130.0)); add("lawn", "south", R(-4.74, -190.2, 3.80, -130.35)); add("limestone", "south", R(MIDW, -130.35, MIDE, -130.0))
add("limestone", "land", R(-22.0, -56.76, 21.0, -54.2)); add("limestone", "upper", R(-22.0, -49.77, 21.0, -48.45))                                          # landing right behind the top step of the plaza stairs
add("lawn", "south", unary_union([R(-45.1, -204.2, -11.9, -143.2), R(-12.0, -191.2, -10.4, -143.2), R(-42.5, -143.3, -10.4, -129.2)])); add("lawn", "south", unary_union([R(9.8, -204.2, 41.05, -191.2), R(9.95, -191.2, 41.05, -129.2)])); add("lawn", "south", R(41.0, -203.4, 44.6, -142.75))
add("limestone", "south", R(41.05, -142.75, 41.4, -124.1)); add("limestone", "south", R(41.05, -142.75, 44.6, -142.4)); add("palestone", "south", R(39.6, -136.42, 41.05, -134.12)); add("brick", "south", R(39.88, -136.12, 41.05, -134.4))      # pale border of the walk before Hamilton, sill of the gap in the hedge (tour 1316, 1320; aerial)
add("granite", "apron", R(-9.6, -201.3, 8.85, -196.0))                                        # Butler Library: apron, terrace, ramps with a planted bed against the wings
add("bluestone", "butler", unary_union([R(-24.36, -210.6, 23.65, -201.7), R(-5.75, -210.6, 5.0, -201.04)]))
add("ivy", "ramp", R(-45.32, -211.4, -43.3, -207.65))      # the bed goes on round the corner of Butler without a break (feb21 1588)
for x0, x1 in ((-43.4, -24.36), (23.65, 43.0)): add("brick", "ramp", R(x0, -207.35, x1, -204.4)); add("ivy" if x0 < 0 else "litter", "ramp", R(x0, -211.4, x1, -207.35))

# Furnald side
add("brick", "flane", R(-118.9, -198.6, -70, -185.9)); add("brick", "furnald", R(-99.3, -187.2, -76.6, -149.45)); add("brick", "furnald", R(-100.3, -166.9, -99.25, -164.4)); add("brick", "furnald", R(-80.6, -188.9, -76.6, -186))
add("lawn", "fbank", R(-76.62, -189.2, -51.45, -146.2)); add("mulch", "fbank", R(-76.42, -184.3, -75.72, -149.9)); add("mulch", "fbank", R(-75.72, -163.0, -70.3, -162.3)); add("mulch", "fbank", R(-75.72, -168.1, -70.3, -167.4)); add("brick", "fsteplo", R(-76.62, -167.0, -74.45, -163.4)); add("brick", "fstephi", R(-72.55, -167.4, -70.2, -163.0)); add("palestone", "fsteplo", R(-76.62, -168.35, -75.3, -167.0)); add("palestone", "fsteplo", R(-76.62, -163.4, -75.3, -162.5)); add("mulch", "south", R(-51.45, -189.2, -50.74, -148.3)); add("palestone", "south", R(-94.19, -145.4, -73, -144.45)); add("palestone", "south", R(-77, -146.0, -73, -145.4)); add("limestone", "south", R(-94.19, -144.95, -56.9, -144.5)); add("limestone", "south", R(-72.95, -144.5, -72.5, -136.88)); add("ivy", "south", R(-73, -148.0, -54.6, -146.7))
add("concrete", "south", R(-73, -146.8, -54.9, -144.95)); add("concrete", "south", R(-56.9, -144.95, -54.9, -138.3)); add("limestone", "south", R(-57.0, -144.5, -56.5, -137.05))      # flags under the benches before Journalism and the band that crosses to its corner (aerial, seconds 1884 to 1888)
add("palestone", "south", R(-54.9, -143.5, -45.4, -143.15)); add("palestone", "south", R(-46.75, -141.45, -45.2, -139.95)); add("palestone", "south", R(-54.9, -138.85, -50.4, -138.3)); add("mulch", "south", R(-54.95, -138.3, -49.65, -127.4)); add("palestone", "south", R(-50.75, -187.8, -50.45, -138.3))      # its last metre is the low wall round the raised bed: src/area_sitwalls.cpp
add("brick", "south", R(-50.75, -189.25, -50.45, -187.8)); add("palestone", "south", R(-50.45, -138.3, -49.25, -137.9)); add("palestone", "south", R(-49.65, -137.9, -49.25, -129.2)); add("palestone", "south", R(-45.4, -189.6, -45.08, -143.3)); add("palestone", "south", R(-45.4, -203.4, -45.0, -189.3))      # stone margins of the walk south
add("palestone", "south", R(-52.0, -164.1, -50.75, -162.9)); add("palestone", "south", R(-45.1, -163.7, -43.6, -161.1))      # sills of the two gaps in its hedges
add("brick", "south", unary_union([R(-53.9, -148.3, -50.8, -144.7), R(-53.2, -148.3, -50.8, -144.0), Point(-53.2, -144.7).buffer(.7)]))      # the cycle stand in the crook of the hedge
add("lawn", "flawn", Polygon([(-91.3, -155.4), (-89.6, -153.6), (-83.1, -153.6), (-81.6, -155.2), (-81.6, -180.0), (-83.2, -181.6), (-89.4, -181.6), (-91.3, -179.6)]))
add("limestone", "flawn", R(-90.1, -156.4, -88.8, -155.8))                                     # flat stone in the lawn beside the lamp
add("ivy", "fubed", R(-98.9, -149.8, -94.19, -145.4)); add("mulch", "furnald", R(-98.9, -157.4, -95.2, -149.8)); add("ivy", "fubed", R(-78.71, -149.8, -73, -145.44))
add("mulch", "fivy", Polygon([(-92.2, -188.7), (-92.2, -185.1), (-80.95, -184.85), (-80.5, -188.7)]))
# South-east quadrangle: Hamilton's lawn, the court of the Van Amringe memorial and the ground between Butler and John Jay (furniture and planting in src/area_southeast.cpp)
MEM = Point(85.95, -191.02); PB = "concrete"
def line(p, t=.32): return LineString(p).buffer(t / 2, cap_style=2, join_style=2)
HLAWN = Polygon([(50.6, -144.3), (74.9, -144.3), (74.9, -185.2), (71.6, -188.9), (50.6, -188.9)]); SLAWN = Polygon([(50.6, -193.1), (71.8, -193.1), (74.9, -196.6), (74.9, -207.9), (50.6, -207.9)])
add("ivy", "south", R(39.4, -254.7, 44.6, -211.4)); add("ivy", "south", R(39.4, -258.2, 43.9, -254.7)); add("ivy", "south", R(42.9, -211.5, 44.6, -208.1)); add("ivy", "south", R(49.2, -224.6, 55.0, -207.9)); add("litter", "south", R(49.2, -254.6, 55.0, -227.9)); add("litter", "south", R(39.3, -211.4, 44.6, -208.4)); add("litter", "south", R(39.4, -223.4, 44.6, -211.3))
add("concrete", "south", R(50.6, -254.6, 55.0, -248.6))
add("lawn", "south", HLAWN); add("lawn", "south", SLAWN); add("mulch", "south", R(49.2, -143.45, 73.3, -145.0)); add("mulch", "south", R(49.2, -189.4, 50.7, -143.4)); add("mulch", "south", R(49.2, -208.0, 50.7, -192.7))
add("mulch", "south", R(50.6, -189.4, 75.4, -188.2)); add("mulch", "south", R(50.6, -193.8, 75.4, -192.7)); add("mulch", "south", R(74.6, -185.2, 75.4, -149.0)); add("mulch", "south", R(74.6, -207.9, 75.4, -196.6))
add("mulch", "south", Polygon([(71.2, -189.4), (75.4, -189.4), (75.4, -184.6)])); add("mulch", "south", Polygon([(71.4, -192.8), (75.4, -192.8), (75.4, -197.4)]))      # beds of lilyturf at the mouth of the cross walk
add("litter", "south", R(48.8, -138.3, 54.4, -127.7)); add("palestone", "south", R(48.95, -138.55, 57.2, -138.3)); add("ivy", "south", R(72.0, -152.4, 76.6, -145.6))      # the beds before Hartley: b_hartley.cpp
add("ivy", "south", R(55.0, -211.4, 75.36, -207.9))
add("ivy", "south", R(99, -174, 103.8, -158)); add("ivy", "south", R(99, -225, 103.8, -208.6))
for x, y in ((44.75, -142.75), (49.15, -138.55)):                 # pale borders of the walk, and the strips across it (tour 1696 and 1700; aerial)
    add(PB, "south", R(x - .2, -254.6, x + .2, y))
add("brick", "south", R(48.9, -192.6, 49.5, -189.6)); add("brick", "south", R(48.9, -160.1, 50.7, -158.9)); add("brick", "south", R(49.35, -227.9, 55.4, -224.6)); add("brick", "south", R(41.2, -229.4, 44.55, -223.3))
add(PB, "south", unary_union([R(44.95, -142.75, 73.65, -142.4), R(73.3, -144.5, 73.65, -142.4)])); add(PB, "south", R(44.95, -189.43, 75.6, -189.08)); add(PB, "south", R(44.95, -192.83, 75.6, -192.48))
for y in (-229.2, -222.75, -208.14, -204.65): add(PB, "south", R(44.95, y - .2, 48.95, y + .2))
for y in (-206.35, -190.88): add("concrete", "south", R(46.33, y - .7, 47.67, y + .7))
for y0, y1 in ((-189.3, -152.4), (-262, -192.95)): add(PB, "south", R(75.35, max(y0, -211.4), 75.65, y1))
add("concrete", "south", R(46.33, -251.1, 47.67, -249.7))         # slab set in the brick (second 1616)
# the court: a paved oval of beds round two dark terraces, kerbed in pale stone, open to the memorial in the middle
def arc(r, a0, a1, n=14): return [(round(MEM.x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 3), round(MEM.y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 3)) for k in range(n + 1)]
NCOURT = Polygon([(79.1, -157.0), (83.45, -152.6), (90.1, -152.6), (92.85, -155.6), (92.85, -180.2)] + [(90.0, -183.5), (81.9, -183.5)] + [(79.1, -180.2)])
SCOURT = Polygon([(79.1, -201.8)] + [(81.9, -198.5), (90.0, -198.5)] + [(92.85, -201.8), (92.85, -223.7), (90.1, -226.7), (81.9, -226.7), (79.1, -223.7)])
NPAVE = Polygon([(83.7, -152.5), (87.9, -152.5), (90.1, -156.6), (90.7, -159), (90.7, -179.0), (89.5, -180.4), (82.4, -180.4), (81.25, -179.0), (81.25, -159), (81.8, -156.6)])
SPAVE = Polygon([(82.4, -201.7), (89.5, -201.7), (90.7, -203.2), (90.7, -220.5), (89.6, -223.6), (88.2, -226.8), (83.4, -226.8), (82.2, -223.6), (81.25, -220.5), (81.25, -203.2)])
add("litter", "vam", NCOURT); add("litter", "vam", SCOURT); add("litter", "vam", NCOURT.buffer(-1.3)); add("litter", "vam", SCOURT.buffer(-1.3)); [add("ivy", "vam", q.difference(q.buffer(-.70))) for q in (NCOURT, SCOURT)]; add("flagstone", "vam", NPAVE); add("flagstone", "vam", SPAVE)
add("brick", "south", R(78.9, -223.6, 79.3, -201.9)); add("brick", "south", R(78.9, -180.1, 79.3, -157.1))      # as far as the back of the courts' kerbs, or the earth of the beds creeps out before them
add("granite", "south", MEM.buffer(4.06, 48)); add("concrete", "south", R(81.0, -233.9, 90.9, -231.95))      # a strip of concrete before John Jay's three doors (sept 346)
add("brick", "gate114", R(41.4, -262, 55.0, -259.55)); add("brick", "south", R(43.5, -260.75, 44.9, -259.3)); add("brick", "south", R(48.7, -260.75, 50.1, -259.3))     # the two gate piers stand on the upper level
# before John Jay Hall
JJL = Polygon([(58.5, -215.3), (73.7, -215.3), (73.7, -225.2), (58.5, -225.2)])
add("brick", "jj", R(55.0, -262, 75.7, -211.4)); add("brick", "jj", R(54.5, -221.0, 55.1, -211.6)); add("litter", "jjbed", R(52.6, -224.2, 55.62, -221.0)); add("litter", "jjbed", R(53.7, -224.7, 55.62, -224.2)); add("mulch", "jjbed", R(53.7, -228.9, 55.62, -228.1)); add("lawn", "jjlawn", JJL.buffer(-.1, join_style=2)); add("lawn", "jjlawn", JJL.buffer(-1.6, join_style=2)); add("ivy", "jjlawn", R(55.0, -262, 73.9, -229.75)); add("mulch", "jjlawn", R(55.0, -231.4, 73.9, -229.75)); add("mulch", "jjlawn", R(55.0, -229.45, 55.62, -228.9)); add(PB, "jjlawn", R(55.0, -229.75, 74.2, -229.45)); add(PB, "jjlawn", R(73.9, -236, 74.2, -229.45))
add("ivy", "jjb", R(70.1, -212.3, 75.4, -211.35)); add(PB, "jj", unary_union([R(70.1, -212.6, 75.65, -212.27), R(75.35, -212.6, 75.65, -211.35)]))      # the bed ends flush with the front of the wall bench, its kerb turns the corner square (sept 352 to 356)
# Revson plaza over Amsterdam Avenue
# (Revson Plaza and the East Campus terrace are paved, planted and furnished in src/area_revson.cpp)

# ---- stairs: rect, direction of ascent, z at foot / head (function or const) -
STAIRS = []
def stair(r, d, z0, z1, mat="granite", tread=None, both=False):
    STAIRS.append(dict(r=list(r), d=d, z0=z0, z1=z1, mat=mat))
    if both: STAIRS.append(dict(r=[2 * XC - r[2], r[1], 2 * XC - r[0], r[3]], d=d.translate(str.maketrans("EW", "WE")), z0=z0, z1=z1, mat=mat))
stair((-50.15, -87.9, 49.5, -84.2), "N", "walk", Z_PLAZA, "limestone")
stair((-20.8, -61.7, 20.2, -56.75), "N", "plaza", Z_LAND, "limestone"); stair((-20.8, -54.35, 20.2, -49.76), "N", Z_LAND, 46.362, "limestone")   # 10 risers, landing, 9 risers (counted in seconds 206 and 226, lidar)
stair((-15.8, -43, 15, -32.6), "N", 46.378, Z_PORTICO, "limestone")   # 26 risers from the brick (sept 1780)
stair((-23.2, -123.55, 21.4, -120.8), "N", "south", "walk", "limestone"); STAIRS[-1]["tint"] = [255, 240, 224]
# no stair by Kent: the terrace runs on behind a fence to a wall along College Walk (kid 2096, feb21 1206, lidar)
stair((-51.1, -73.7, -41.25, -68.65), "W", "plaza", "dterr", "pinkgranite"); stair((41.0, -73.8, 50.85, -68.75), "E", "plaza", "kterr", "pinkgranite")      # granite stairs from the plaza lawns to the terraces beside Dodge and Kent: 22 risers between two piers at the head (2017 lidar; seconds 86, 202, 270 and 1252)
stair((53.95, -228.1, 55.75, -224.7), "W", "jj", "south", "limestone"); stair((44.38, -259.55, 49.37, -254.7), "N", 38.02, "south", "granite"); STAIRS[-1]["tint"] = [200, 194, 206]        # from the library's side down to John Jay's lawn; the 114th Street gate
stair((-47.5, -122.65, -42.8, -120.65), "N", "south", "walk"); STAIRS[-1]["tint"] = [214, 204, 194]; stair((41.4, -124.25, 47, -120.8), "N", "south", "walk"); STAIRS[-1]["tint"] = [214, 204, 194]
stair((78.2, -61.1, 94.2, -59.5), "S", 45.55, "kterr", "pinkgranite"); STAIRS[-1]["tint"] = [214, 200, 196]
stair((-89.2, -60.92, -83.85, -59.32), "S", "upper", "dterr", "granite"); STAIRS[-1]["tint"] = [214, 206, 198]
stair((72.7, 17.45, 100, 18.72), "N", 45.45, 46.0, "brick")
stair((76.4, 43.0, 78.88, 44.5), "S", "avery", 46.85, "brick"); stair((76.4, 36.1, 78.88, 37.6), "N", "avery", 46.85, "brick"); stair((91.9, 37.6, 93.45, 43.0), "W", "avery", 46.85, "brick")
stair((72.7, 46.4, 76.1, 47.0), "S", "avery", 46.50, "brick"); stair((72.7, 33.6, 76.1, 34.2), "N", "avery", 46.50, "brick")      # up to Avery's doors (800, 870)
stair((-24.3, 65.0, 24.7, 68.9), "N", "upper", "uris", "pinkgranite"); STAIRS[-1]["tint"] = [203, 178, 163]
stair((-53.15, 99.2, -49.12, 101.6), "S", 44.82, 46.24, "concrete"); stair((-53.15, 103.4, -49.12, 105.9), "S", 43.25, 44.82, "concrete")      # to the fitness centre: two flights and a landing
for a, b, z in ((28.0, 30.25, 46.28), (-29.05, -27.3, 46.72)): stair((a, 185, b, 187.7), "S", "nside", z, "concrete"); stair((a, 189.75, b, 193.4), "S", "sunk", "nside", "concrete")
for a, b, p, q in ((8.5, 14.9, 35.77, "nmid"), (17.0, 23.3, "nmid", "sunk")):
    for e in (0, 1): stair((.6 - b, 194.6, .6 - a, 198.1) if e else (a, 194.6, b, 198.1), "W" if e else "E", p, q, "concrete"); STAIRS[-1]["tint"] = [232, 222, 204]
stair((-26.66, 150.2, -25.84, 156.9), "E", "north", "cepsr", "limestone"); STAIRS[-1]["tint"] = [166, 164, 174]; stair((26.93, 149.5, 28.03, 156.2), "W", "eland", "cepsr", "limestone"); STAIRS[-1]["tint"] = [180, 170, 176]; stair((30.6, 146.6, 32.0, 156.2), "W", "eng", "eland", "limestone"); STAIRS[-1]["tint"] = [180, 170, 176]      # broad treads of pinkish stone (578, 580)
stair((-4.0, -201.05, 5.45, -200.1), "S", "apron", "butler", "granite"); STAIRS[-1]["tint"] = [246, 228, 219]
stair((-115.3, -.75, -110.1, 2.15), "E", 41.78, 43.55); stair((-110.1, -.75, -108.9, 2.15), "E", 43.55, 43.55); stair((-108.9, -.75, -104.4, 2.15), "E", 43.55, 45.28)   # from the Broadway gate to Earl Hall
stair((77.95, -149.75, 94.05, -145.55), "N", "south", "south", "limestone"); STAIRS[-1]["tint"] = [176, 169, 165]      # Hamilton Hall's front steps, darker and warmer than its walls
stair((-74.45, -166.95, -72.55, -163.45), "E", 39.49, 40.46, "limestone"); STAIRS[-1]["tint"] = [206, 206, 206]      # from Furnald's walk up to the lawn, between stone cheeks (src/area_southwest.cpp)
stair((-94.2, -149.45, -78.7, -145.4), "N", "furnald", 40.70, "limestone"); STAIRS[-1]["tint"] = [184, 176, 164]; stair((-97.2, -187.3, -92.3, -186.0), "N", 38.73, "furnald"); stair((-98.95, -184.2, -97.5, -180.9), "N", 36.66, "furnald")   # Furnald court: broad steps by Jefferson, steps to the lane, area steps

# ---- low walls: polyline, thickness, height above the higher side ------------
WALLS = []
def wall(pts, t, h, mat="granite", base=None, both=False, cap=0.12):
    WALLS.append(dict(p=pts, t=t, h=h, mat=mat, cap=cap))
    if both: WALLS.append(dict(p=[[2 * XC - x, y] for x, y in pts], t=t, h=h, mat=mat, cap=cap))
add("palestone", "walk", R(-42.3, -120.75, -23.6, -119.45))      # College Walk runs up to its balustraded walls, which are in src/area_southwest.cpp
add("palestone", "walk", R(41.4, -120.8, 47.0, -119.45)); add("palestone", "walk", R(47.0, -119.95, 49.2, -119.45)); add("palestone", "walk", R(22.6, -120.75, 41.6, -119.45))      # pale landing before the eastern steps and under the bins and seats by the wall (seconds 1304, 1308)
wall([[-16.6, -43], [-16.6, -31.6]], 1.5, 1.3, both=True)
for x0, x1 in ((-43.0, -24.4), (23.7, 42.6)): wall([[x0, -204.2], [x1, -204.2]], .40, .11, "granite", cap=.05); wall([[x0, -207.5], [x1, -207.5]], .30, .11, "granite", cap=.05)      # the walls and piers of the terrace itself are in src/b_butler.cpp
# pale stone kerbs round the beds beside Low, the chapel court lawns and the lawn between Buell, Philosophy and Kent
WALLS.append(dict(p=[list(q) for q in PHI_KERB], t=.11, h=.065, mat="limestone", cap=.1)); WALLS.append(dict(p=[[97.62, -13.27]] + [[round(97.62 + 2.31 * u, 3), round(-13.27 + 2.35 * u + .34 * math.sin(u * math.pi) * -.5, 3)] for u in (.15, .3, .45, .6, .75, .9, 1)], t=.15, h=.09, mat="limestone", cap=.1))
def kerb(c, t=.16, h=.10): c = [list(q) for q in c]; WALLS.append(dict(p=c + [c[0]], t=t, h=h, mat="limestone", cap=.1))
def inset(c, d): return [[round(x, 2), round(y, 2)] for x, y in Polygon(c).buffer(-d, join_style=2).exterior.coords]
def box4(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# the lawns before the chapel: flush strips and one low kerb after edges(); none along the walks where the wrapped hedge stands on the edge of the paving (312, 316, 338, 888)
for c, n in zip(AVERY_BEDS, (8, 5, 5)): WALLS.append(dict(p=[list(q) for q in (c + c[:1])[:n]], t=.16, h=.10, mat="limestone", cap=.1))      # only along the walks
for c in ([(26.58, 43.38), (38.12, 43.38), (38.12, 60)], [(-26.58, 43.38), (-38.62, 43.38), (-38.62, 60.6)]): WALLS.append(dict(p=[list(q) for q in c], t=.16, h=.10, mat="limestone", cap=.1))      # the lawns with the planes north of Low: only along the walks; on the north the turf meets the bricks, towards the bluestone stands a hedge (362, 404, 406, 416, 420, 424)
for c in BEDS_E + BEDS_W:              # none along the raised walk beside Low, the seats, the foot of the great steps
    from shapely.ops import linemerge
    g = curved(c, .35).buffer(-.08).exterior.difference(unary_union([LOWPATH.buffer(.7), R(31, -4.9, 38.2, 4.9), R(-38.5, -4.9, -31, 4.9), R(-16.5, -60, 16.3, 0), R(-24.2, -44, 24, -41.2), R(-2, 31, 2, 36.2), Polygon([(20.3, 21.5), (21.5, 20.3), (25.4, 24.2), (24.2, 25.4)]).buffer(.2)])); g = linemerge(g) if g.geom_type == "MultiLineString" else g
    for l in (g.geoms if hasattr(g, "geoms") else [g]):
        if l.length > .6: WALLS.append(dict(p=[[round(x, 2), round(y, 2)] for x, y in l.coords], t=.16, h=.115, mat="limestone", cap=.1))
for w in WALLS:      # beside the two marble seats the kerb of the walk runs on straight to the slab the seat stands on (tour 328)
    p = w["p"]
    for x, y in ((38.12, -4.22), (38.12, 4.22), (-38.42, -2.8), (-38.62, 3.2)):
        for k in (0, -1):
            if w["t"] == .16 and w["h"] == .115 and abs(p[k][0] - x) < .15 and abs(abs(p[k][1]) - 4.9) < .1 and p[k][1] * y > 0: p[:] = [[x, y]] + p[4 + (x < -38.5):] if k == 0 else p[:-4] + [[x, y]]
WALLS.append(dict(p=[[56.8, -15.95], [45.62, -15.95], [43.48, -18.3], [43.48, -43.32], [69.4, -43.32]], t=.16, h=.10, mat="limestone", cap=.1))      # Buell's bed, open where the ramp to its north door leaves the walk
WALLS.append(dict(p=[[59.0, -21], [59.0, -16.65], [92.07, -16.65], [93.11, -17.39], [93.95, -18.73], [94.55, -20.6], [94.55, -43.32], [69.4, -43.32]], t=.2, h=.09, mat="limestone", cap=.1)); WALLS.append(dict(p=[[54.86, -61.1], [54.86, -45.13], [85.32, -45.13], [85.32, -59.45]], t=.22, h=.21, mat="granite", cap=.1)); WALLS.append(dict(p=[[86.78, -59.45], [86.78, -45.08], [98.4, -45.08]], t=.16, h=.09, mat="limestone", cap=.1)); WALLS.append(dict(p=[list(q) for q in CHAPEL_NBED[5:]], t=.16, h=.11, mat="limestone", cap=.1)); WALLS.append(dict(p=[[75, -7.9], [75, -13.55], [60.85, -13.55], [60.85, -9.6]], t=.16, h=.10, mat="limestone", cap=.1))

# ---- clipped hedges: polyline, width, height ---------------------------------
HEDGES = []
def hedge(pts, w=1.1, h=1.0, both=False):
    HEDGES.append(dict(p=pts, w=w, h=h))
    if both: HEDGES.append(dict(p=[[2 * XC - x, y] for x, y in pts], w=w, h=h))
def hring(x0, y0, x1, y1, w=1.0, h=.95): hedge([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], w, h)
hedge([[-44.38, -203.1], [-44.38, -191.5]], 1.3, 1.1); hedge([[-44.6, -188.8], [-44.6, -163.75]], 1.25, 1.1); hedge([[-44.6, -161.1], [-44.6, -143.9], [-41.9, -143.9], [-41.9, -135.6]], 1.4, 1.12); hedge([[-41.9, -134.1], [-41.9, -128.05]], 1.4, 1.05); hedge([[-41.2, -128.72], [-9.98, -128.72], [-9.98, -132.0]], 1.05, .95); hedge([[-9.98, -133.7], [-9.98, -159.4]], 1.05, .95); hedge([[-9.98, -161.3], [-9.98, -191.2]], 1.05, .95)
hedge([[24.3, -203.36], [42.5, -203.36]], .8, .5); hedge([[43.78, -203.0], [43.78, -160.8]], 1.5, 1.02); hedge([[43.78, -158.95], [43.78, -143.55], [40.85, -143.55], [40.85, -136.5]], 1.35, 1.0); hedge([[40.9, -134.05], [40.9, -128.3]], 1.2, 1.22); hedge([[39.7, -128.9], [9.52, -128.9], [9.52, -132.0]], 1.08, .95); hedge([[9.52, -133.7], [9.52, -159.4]], 1.12, .95); hedge([[9.52, -161.3], [9.52, -191.2]], 1.12, .95)
hedge([[-23.9, -200.75], [-12.4, -200.75]], 1.1, 1.0); hedge([[11.4, -200.75], [22.9, -200.75]], 1.1, 1.0); hedge([[-42.6, -203.4], [-25.4, -203.4]], 1.0, .75)      # against the terrace wall of the library
hedge([[44.0, -230.6], [44.0, -254.2]], 1.2, 1.03)      # both sides of the walk between the library and John Jay Hall
hedge([[49.85, -230.6], [49.85, -247.7], [53.4, -247.7]], .85, 1.0); hedge([[53.9, -229.2], [55.0, -229.2]], .8, .9); hedge([[50.0, -223.9], [50.0, -209.0]], 1.0, 1.05); hedge([[51.0, -223.9], [53.6, -223.9]], .85, .98)
hedge([[55.7, -230.62], [73.35, -230.62], [73.35, -234.6]], .98, 1.14)
hedge([[-70.5, -187.95], [-55.0, -187.95]], 1.8, 1.2); hedge([[-54.5, -188.5], [-50.45, -188.5]], 1.9, 1.25); hedge([[-51.3, -187.6], [-51.3, -164.1]], 1.2, 1.1); hedge([[-51.3, -162.9], [-51.3, -148.4]], 1.2, 1.08);      # the hedges of this quarter: ends, widths and tops from the 2017 lidar
hedge([[-54.1, -137.4], [-52.0, -137.4]], 1.2, .8); hedge([[-54.35, -148.4], [-54.35, -145.1], [-53.6, -144.0], [-50.7, -144.0]], 1.4, .97); hedge([[-73.2, -147.8], [-55.0, -147.8]], 2.1, 1.05); hedge([[-96.5, -157.2], [-96.5, -149.9]], 2.5, .98); 
hedge([[49.95, -188.9], [49.95, -160.3]], 1.05, 1.02); hedge([[49.95, -158.7], [49.95, -144.1], [72.6, -144.1]], 1.2, .97)          # Hamilton's lawn, cut across at the corner by the cross walk
hedge([[75.2, -149.4], [75.2, -171.5]], .9, 1.05); hedge([[75.2, -173.2], [75.2, -184.6]], .9, 1.05); hedge([[74.95, -185.7], [71.75, -188.5]], .58, .5); hedge([[70.9, -188.95], [55.7, -188.95]], .55, .52); hedge([[53.4, -188.95], [51.9, -188.95]], .55, .52)      # knee high before the wire along the cross walk (photographs of 2 November 2026; until 2021 a tall hedge)
hedge([[50.0, -194.1], [50.0, -207.6]], 1.2, 1.02); hedge([[51.3, -193.0], [70.9, -193.0]], .6, .48); hedge([[71.75, -193.4], [74.95, -196.25]], .58, .5); hedge([[75.15, -197.4], [75.15, -207.7]], .9, 1.0); hedge([[51.0, -208.15], [74.5, -208.15]], .8, .98); hedge([[97.65, -195.1], [97.65, -205.9]], .95, .74)      # the last one before Wallach (1508)
# Upper campus: centre lines, widths and tops from the 2017 lidar (returns .45 to 1.75 m above the walks); where the tour of 2021 has open lawn instead, the tour wins
HU = len(HEDGES)
for c in (BEDS_E[1], BEDS_W[1]): hedge(inset(curved(c, .3).exterior.coords, .98), 1.2, 1.12)
for c in (BEDS_E[4], BEDS_W[4]): hedge(inset(curved(c, .5).exterior.coords, .88), .95, 1.05)
hedge([[-19.9, 23.8], [-22.0, 25.6], [-23.4, 27.6], [-23.4, 35.25], [-23.1, 35.55], [22.8, 35.55], [23.1, 35.25], [23.1, 28.4], [23.9, 26.5]], 1.15, 1.05)                 # along the north walk, 392 to 402, and round both corners to the doors
hedge([[23.0, -37.8], [23.0, -29.0], [22.2, -26.1], [20.6, -23.7]], .95, .92); hedge([[-23.3, -37.8], [-23.3, -29.0], [-22.5, -26.1], [-20.9, -23.7]], .95, .92)       # only the outer side of the beds by the great steps
hedge([[37.45, -6.2], [37.45, -23.25], [27.75, -23.25], [23.95, -19.5]], 1.15, 1.0); hedge([[37.45, 6.2], [37.45, 23.05], [27.3, 23.05], [26.2, 24.05]], 1.15, 1.02)
hedge([[-37.9, 6.4], [-37.9, 23.3], [-28.7, 23.3], [-24.3, 19.9]], 1.2, 1.02); hedge([[-37.9, -6.2], [-37.9, -23.2], [-28.1, -23.2], [-24.3, -19.5]], 1.2, 1.02)
for q in (1, -1): hedge([[round(-38.6 + 5.6 * math.cos(math.radians(a)), 2), round(q * 5.6 * math.sin(math.radians(a)), 2)] for a in (76, 62, 48, 36)], .9, .75)        # behind the western seat
add("bedsoil", "upper", R(-85.4, -16.75, -59.0, -15.4))
W_ = [[[-46.6, 42.3], [-44.95, 42.38], [-44.42, 43.0], [-44.42, 55.9], [-45.0, 56.55], [-54.9, 56.55], [-54.9, 61.8], [-81.0, 61.8]], [[-44.75, 38.85], [-44.75, 36.95], [-44.3, 36.45], [-44.3, 17.6], [-45.5, 16.65], [-60.0, 16.6], [-82.0, 16.3]],
      [[-54.7, 9.6], [-54.7, 13.2], [-54.0, 13.9], [-45.9, 13.9]], [[-44.6, 12.4], [-44.6, -12.4], [-45.5, -13.3], [-54.0, -13.3], [-54.7, -12.6], [-54.7, -10.8]], [[-46.6, -16.1], [-45.1, -16.1], [-44.45, -16.8], [-44.45, -42.1], [-45.0, -42.65], [-55.1, -42.65]]]
for q in W_: hedge(q, 1.25, 1.02)                    # along the west walk and round the lawns beside Earl Hall, Mathematics and Lewisohn; the lawn north of Earl Hall has a low rail on its west side and nothing on the south (drone2 300, April 2026), the one south of it round box bushes (both in src/area_earlcourt.cpp)
hedge([[-58.0, -9.2], [-58.0, -13.3], [-62.6, -13.3]], 1.1, 1.0); hedge([[-58.55, -5.35], [-58.55, -9.0]], 1.1, 1.15); hedge([[-58.55, 6.05], [-58.55, 9.95]], 1.1, 1.15)
for y in (-7.7, 8.35): hedge([[round(-60.15 + .68 * math.cos(k * math.pi / 6), 3), round(y + .70 * math.sin(k * math.pi / 6), 3)] for k in range(13)], 1.36, 1.68)      # clipped rings before the two stone lanterns (feb21 388, 392; lidar)
hedge([[-59.2, -16.15], [-84.9, -16.15]], 1.05, .98); hedge([[-85.1, -16.6], [-85.1, -42.8]], .95, .95);      # south of the walk before Earl Hall (autumn 2026, 1522 to 1546)
hedge([[-84.6, -45.7], [-84.6, -55.1]], 1.0, .98); hedge([[-79.0, -60.35], [-56.5, -60.35], [-56.05, -59.9], [-56.05, -46.3], [-56.55, -45.8], [-60.5, -45.8]], 1.08, 1.0)      # one hedge round the lawn's corner
hedge([[-89.0, 16.4], [-98.2, 16.4]], 1.05, 1.1); hedge([[-97.4, 62.35], [-90.9, 62.35]], .95, .95)      # April 2026: grass and one bench beside the brick path to Mathematics, the old high hedge along it is gone (drone2 300 of 2022 too)
for y_ in (3.2, -1.8): hedge([[-115.2, y_], [-104.7, y_]], .95, .85)      # beside the steps up from Broadway and along the top of the bank before the west door (drone2 202, lidar)
hedge([[-103.85, 3.2], [-103.85, 9.6]], 1.3, .95); hedge([[-103.85, 12.4], [-103.85, 16.8]], 1.3, .95); hedge([[-103.85, -1.8], [-103.85, -9.4]], 1.3, .95)
hedge([[43.98, -3.8], [43.98, -13.3], [44.75, -13.85], [58.6, -13.85]], .95, .84); hedge([[43.98, 2.95], [43.98, 9.95], [45.25, 12.02], [57.6, 12.02]], .95, .84); hedge([[53.55, 9.4], [53.55, 11.5]], .75, .5); hedge([[53.0, -9.1], [53.0, -13.3]], .85, .6)      # the ends by the gates are only wrapped, see b_winter.cpp
hedge([[44.1, 33.0], [44.1, 17.7], [44.85, 16.9], [44.9, 15.85], [56.7, 15.8]], 1.15, .92); hedge([[44.75, 36.3], [50.6, 36.3]], 1.9, 1.12); hedge([[44.75, 42.95], [44.75, 45.5]], 1.3, 1.1); hedge([[53.6, 38.2], [53.6, 33.6]], 1.1, .8); hedge([[49.4, 43.95], [51.7, 43.95]], .95, .9); hedge([[45.0, 58.9], [49.4, 62.6]], .9, .72); hedge([[45.15, 59.35], [47.9, 59.35]], .9, .72); hedge([[51.2, 62.8], [54.0, 62.8]], 1.3, .95)       # before Avery
hedge([[44.05, -36.0], [44.05, -42.4]], 1.15, 1.0)
hedge([[61.35, -9.8], [61.35, -13.05], [74.5, -13.05], [74.5, -9.9]], .55, .40)
hedge([[83.3, -46.4], [56.1, -46.4], [55.6, -46.9], [55.6, -60.0], [56.1, -60.5], [71.6, -60.5]], 1.1, 1.07); hedge([[95.9, -46.2], [95.9, -58.0]], 1.2, .8); hedge([[76.15, -42.3], [92.8, -42.3]], 1.45, 1.10)

for q in HEDGES[HU:]:      # the yew stands a sixth higher than its nominal height, and in 2021 they were clipped lower than in 2017 (286, 348: 1.2 and 1.1 m above the walk); f: height the black film is cut to, as before
    if q["h"] >= .8 and q["w"] < 1.3: q["f"] = q["h"]; q["h"] = round(q["h"] * (.94 if q["w"] == 1.25 else .84), 2)      # along the west walk they are taller (414)

# ---- point features ----------------------------------------------------------
P = []      # kind, x, y, heading (deg, 0 = facing -Y / south), zone
def pt(kind, x, y, h=0, zone=None, both=False, **k):
    P.append(dict(k=kind, x=x, y=y, h=h, **k))
    if both: P.append(dict(k=kind, x=2 * XC - x, y=y, h=-h, **k))
pt("alma_mater", XC, -52.645); pt("sundial", -.65, -120.7); pt("lion", -48.64, 60.98, 90)
pt("fountain", -23.75, -71.25, both=True); pt("jefferson", -86.32, -145.44, 0)
pt("tempietto", 85.95, -191.02); pt("urn", -22.6, -48.9, both=True); pt("flagpole", 41.2, -46.3); pt("flagpole", -41.2, -46.5)
pt("bronzelamp", -17.0, -42.0, both=True); pt("thinker", 86.54, -39.85, -90);
pt("reclining", -69.1, 58.3, 0)
# lamp posts along the walks (positions of the shadows in the aerial)
# Positions and heights from the city's lidar survey (every free-standing lamp leaves 1 to 14 returns at its top, 4.0 to 4.3 m above the ground), checked
# against the walk film; under the trees of College Walk and in the courts from the film and the shadows in the aerial alone. Two patterns, both 4.2 m: the default has a
# fluted casing with a collar at its foot (everywhere in the autumn film of 2026, the upper campus included); t="c" a vase foot (Schapiro). s: scale, top: level of the tip.
for x, y in ((-37.15, -100.35), (-23.45, -95.83), (-10.0, -100.0), (-37.25, -113.85), (-23.6, -109.3), (-9.95, -114.05), (9.4, -96.05), (23.0, -100.15), (9.32, -109.41), (23.28, -114.08), (36.6, -109.3)): pt("lamp", x, y)      # lawns of Low Plaza
pt("lamp", 36.6, -95.95, off=1)                      # dark at 1284 while all the others burn
for x, y in ((-54.0, -108.6), (-63.2, -114.3), (-67.8, -97.9), (-71.5, -102.3), (-81.4, -94.6), (-82.0, -114.7), (-93.0, -109.4), (-98.1, -94.6), (-98.6, -114.4), (-110.9, -101.2)): pt("lamp", x, y)      # the Broadway half, each measured
for x, y in ((67.3, -95.6), (74.3, -100.4), (81.5, -95.6), (88.6, -100.4), (96.0, -95.6), (103.2, -100.4), (55.0, -109.3), (67.3, -114.05), (82.0, -114.3), (96.3, -114.3), (103.2, -109.3)): pt("lamp", x, y)      # the Amsterdam half, from seconds 1290 to 1300 only
for x, y in ((-90.1, -58.15), (-82.95, -58.15), (-70.3, -61.75), (-115.3, -69.5)): pt("lamp", x, y)      # beside the steps to Dodge's terrace and on it (1612, 1620, 1640, 1646)
for x in (-31.93, -20.71, 20.27, 31.5): pt("lamp", x, -128.05)      # South Field: along the north hedge (1868, 1878)
for y in (-129.35, -144.5, -159.9, -175.1, -190.3): pt("lamp", -10.2, y); pt("lamp", 9.5, y)      # both sides of the middle walk, 15.3 m apart
pt("lamp", 49.9, -129.7)                             # in the bed at Hamilton's west end
for x, y in ((-51.24, -149.95), (-51.2, -162.3), (-51.25, -174.88), (-51.29, -187.66)): pt("lamp", x, y, s=.95)      # in the west hedge of the west walk
for x, y in ((50.7, -157.65), (50.88, -175.7), (50.72, -188.45), (50.35, -193.5)): pt("lamp", x, y)      # and of the east walk
pt("lamp", -51.6, -124.4)                    # between the two stone piers at the end of Journalism (1868 to 1878)
pt("lamp", 9.72, -200.95); pt("lamp", -10.48, -200.65)
for x, y in ((20.7, 35.0), (-21.1, 35.0), (28.0, 43.4), (11.0, 33.9), (-7.0, 36.0), (28.2, 58.9), (-28.7, 44.3), (-28.7, 59.3)): pt("lamp", x, y)      # north of Low (348, 352, 390 to 398)
for x, y in ((13.45, 58.7), (-13.55, 58.7)): pt("lamp", x, y)      # before Uris (372 to 382)
for x, y in ((-45.7, 38.7), (-45.7, 42.6)): pt("lamp", x, y, off=1)              # either side of the path to Mathematics, both dark at 412 and 436
for x, y in ((-36.9, 20.8), (-36.7, 4.5), (-36.7, -4.5), (-36.5, -22.0)): pt("lamp", x, y)      # west of Low (404 to 408); none north of these, see 418
for x, y in ((36.9, -7.36), (36.9, 7.26), (37.9, 21.6), (36.4, -23.2), (24.55, -19.85)): pt("lamp", x, y)
for x, y in ((-45.1, -16.87), (-45.14, -13.0), (-44.9, 13.2), (-45.2, -29.3), (-57.7, -13.0), (-57.5, 13.5), (-84.6, -16.9), (-58.45, -42.9), (-71.9, -42.7), (-84.65, -42.55), (-110.4, 4.3), (-109.6, -2.75), (-104.6, 10.9), (-98.4, 16.3), (-87.75, 23.9), (-84.0, -51.8), (-83.68, 17.40), (-87.9, 16.75), (-87.65, 29.7), (-87.6, 47.75), (-87.6, 55.1), (-73.42, 39.06), (-73.45, 42.3), (-88.35, 61.7), (56.45, -59.2)): pt("lamp", x, y)      # round Earl Hall, Lewisohn and Dodge
pt("lamp", -71.1, -16.8)
for x, y in ((98.95, -12.45), (61.4, -13.3), (60.5, 12.1), (74.6, 12.65), (104, 12), (84.2, -57.3), (84.25, -46.35), (69.2, -60.0), (69.1, -46.5)): pt("lamp", x, y)      # round the chapel; at the four corners of the lawn before Kent (868, 880, 924, 1216)
for x, y in ((-40.90, 132.02), (-36.83, 138.89), (-29.69, 146.06), (-26.2, 149.6), (-26.19, 160.30), (-26.08, 157.01), (30.80, 156.86), (30.82, 149.60), (30.92, 145.84), (30.82, 159.92), (31.0, 175.35)): pt("lamp", x, y, top=51.26)      # on the brick piers of the Pupin plaza (516, 528, 534)
for x, y in ((-15.8, 156.63), (16.62, 156.67), (36.92, 142.1)): pt("lamp", x, y, t="c", s=1.08)
pt("lamp", 30.83, 182.76, top=50.14)
for x, y in ((-76.3, -187.5), (-90.7, -178.0), (-90.0, -156.5)): pt("lamp", x, y, s=.95)      # Furnald's court (1890, 1912, 1934, 1958)
for x, y in ((-49.6, -216), (50.6, -207.7), (42.1, -203.85), (-26.3, -203.75), (26.0, -203.7), (89.1, -205.2), (82.0, -205.2), (89.0, -221.3), (82.1, -221.3),
             (74.1, -164.2), (74.1, -178.8), (74.4, -188.1), (74.4, -199.6), (74.0, -211.4), (86.1, -200.0), (86.0, -182.4)):      # courts and Hamilton's lawn: triangulated in seconds 1336 to 1576; the last two stand on either side of the tempietto (1510 to 1518)
    pt("lamp", x, y)
for x, y in ((88.8, -160.4), (81.5, -160.4), (89.4, -177.0), (82.0, -176.6)): pt("lamp", x, y, off=1)      # the paved court before Hartley: still unlit from 1390 to 1488
# benches: src/area_benches.cpp
for x, y in ((89, 164), (91, 168), (95, 162)):
    pt("cafetable", x, y)
for x, y in ((-92.05, -177.6), (-91.95, -176.6), (-91.8, -175.6), (25.61, -48.6), (26.4, -48.5), (27.2, -48.45), (43.4, 10.75), (43.85, 12.4), (-43.72, 37.5), (-43.62, 38.22), (-43.8, 38.92), (-44.3, 13.25), (-44.15, 14.0), (-44.05, 14.75), (-31.5, 66.95), (-30.65, 66.95), (-29.8, 66.95), (43.6, -17.5), (43.95, -16.75), (40.6, 62), (103, 14), (-101, 15.4), (-90.73, 44.93), (-90.70, 45.60), (-90.66, 46.24), (-90.73, 35.26), (-90.70, 35.94), (-90.72, 36.66), (-97.45, 64.4), (-98.6, 64.65)):
    pt("trash", x, y)
for y in (51.5, 52.55, 53.5): pt("trash", -25.75, y)      # before the western of the two bluestone beds (420)
for y in (50.75, 51.6, 52.45): pt("trash", 26.85, y)      # between the two benches behind the eastern one (370)
for x, y in ((92.15, -154.4), (91.7, -153.95), (91.25, -153.45), (79.75, -181.9), (80.35, -182.45), (92.25, -224.65), (91.7, -225.25), (90.58, -198.4), (91.03, -198.93), (91.49, -199.46), (80.15, -225.95), (79.62, -225.38)): pt("trash", x, y)      # Van Amringe court
for x in (16.7, 22.0, -17.0, -22.3): pt("burlap", x, -42.8)          # either side of the benches by the great steps (278)
for k in range(5): pt("burlap", round(63.45 + 2.42 * k, 2), round(12.28 + .045 * k, 2), 1)          # round the bed north of the chapel (866 to 884)
for k in range(6): pt("burlap", round(62.55 + 2.2 * k, 2), -13.02, 0)          # and south of it (906, 914)
for x, y, h in ((57.3, 7.62, 10), (56.1, 7.45, 2), (54.95, 8.3, 80), (57.2, -8.85, 172), (55.65, -8.7, 180), (61.35, -11.6, 90), (74.45, -11.5, 90), (62.15, 11.2, 92), (74.7, 11.75, 96), (75.0, 10.0, 98)): pt("burlap", x, y, h)
hedge([[62.2, 9.9], [62.2, 12.25], [74.7, 12.5], [75.1, 9.9]], .55, .40)
for x, y in ((8.02, -129.1), (8.5, -128.55), (9.1, -128.1), (-8.95, -129.15), (-9.45, -128.55), (-10.05, -128.05), (8.16, -191.65), (8.8, -191.65), (9.42, -191.65), (-9.1, -191.65), (-9.74, -191.65), (-10.38, -191.65), (43.4, -142.05), (42.72, -142.05), (42.04, -142.05)): pt("trash", x, y)      # in threes at the corners of the middle walks and in the crook of the hedge before Hamilton (tour 158, 1326, 1780)
# low box between the benches of the middle walks, under burlap on the day of the tour
for x in (-9.36, 8.5):
    for y0, y1 in ((-191.0, -184.1), (-181.1, -168.8), (-165.8, -161.4), (-159.3, -153.8), (-150.8, -138.5), (-135.5, -133.8), (-131.9, -129.7)):
        n = max(1, round((y1 - y0) / 2.45))
        for i in range(n): pt("burlap", x, round(y0 + (y1 - y0) * (i + .5) / n, 2), 90, s=round((y1 - y0) / n / 2.6, 3))
# College Walk: two rows in each ivy bed, trunks triangulated from the tour's frames 36 to 74 on the Broadway half (x, trunk diameter in inches);
# On the side of the walk only those by the gates are left: in 2026 benches and evergreens stand there (photographs of April, November and December). "old" are the dark, forked, twisted ones, "young" the slim ones with fine rising crowns planted between them. The Amsterdam half is only seen from far away and follows the same rhythm.
TREES = []
for y, row in ((-95.3, "-111.6 17, -106.6 15, -49.7 10y, 105.3 20, 110.9 16"),
               (-99.1, "-111.4 25, -105.5 24, -101.2 33, -94.6 13, -88.2 11y, -82.6 11y, -76.6 11y, -71.2 11y, -66.2 11y, -61.1 11y, -55.8 11y, -50.6 17, 52.8 11y, 57.2 10y, 61.7 11y, 67.8 10y, 73.9 11y, 80.4 10y, 86.7 11y, 93.1 13, 99.4 11y, 105.9 21, 111.2 24"),
               (-109.7, "-111.9 28, -105.6 17, -99.6 11y, -93.8 10y, -88 14, -82.7 10y, -76.7 13, -71.6 14, -67.2 10y, -62.8 12, -58.9 15, -52.6 11y, 50.8 10y, 56.6 14, 62.4 10y, 68.1 11y, 74 13, 80.3 10y, 86.2 13, 92.3 10y, 98.1 11y, 104.3 16, 110.3 24"),
               (-114.3, "-111.1 13, -105.5 23, 104.8 17")):
    for q in row.split(","): x, d = q.split(); TREES.append((float(x), y, int(d.rstrip("y")), "Young Walk tree" if d[-1] == "y" else "Old Walk tree"))
# specimen trees: trunks from the solved frames of the tour, checked against the ends of their shadows on the leaf-off aerial: x, y, trunk diameter (in), species
TREES += [(-65.6, -54.4, 37, "American Elm|=Late Oak"), (-56.5, -36.3, 49, "London Planetree"), (-58.2, -24.3, 48, "London Planetree"), (-90.0, -27.1, 42, "American Elm"), (-93.0, -50.5, 37, "Pin Oak"), (-97.2, -44.1, 9, "Dogwood|h5.2 =Norway Maple"), (-97.3, -34.2, 9, "Dogwood|h4.9 =Norway Maple"),      # lawn below Lewisohn, seen over the steps at 188 s
          (-32.6, -35.2, 32, "Old Planetree"), (32.35, -35.35, 33, "Old Planetree"), (-33, 34, 38, "Old Planetree"), (32.9, 32.3, 35, "Old Planetree"), (20.0, 25.8, 8, "Dogwood"), (-33, 47.8, 30, "Old Planetree"), (-33, 57.6, 30, "Old Planetree"), (32.8, 46.5, 32, "Old Planetree"), (32.4, 58, 27, "Old Planetree"),      # planes round Low and Uris
          (-16.9, 34.2, 19, "Spreading Elm"), (-21.0, 31.2, 5, "Dogwood"), (10.8, 34.2, 8, "Crabapple"),      # behind the hedge north of Low (390 to 400)
          (-19.7, -33.8, 11, "Fastigiate Hornbeam|=Late Hornbeam"), (19.6, -33.8, 11, "Fastigiate Hornbeam|=Late Hornbeam"), (36.55, 8.6, 6, "Dogwood|h5.1"), (32.95, -9.65, 5, "Columnar Pear|h6.0 =American Elm"), (47.2, -19, 13, "Dogwood|h8"), (20.1, 51, 12, "Purple Plum"), (-20.5, 52.4, 11, "Purple Plum"),
          (-81.9, 39.3, 38, "Old Planetree|h25 =Late Plane"), (-75.2, 55.6, 24, "American Elm"), (-61.2, 56.5, 36, "American Elm"), (-52.6, 47.7, 13, "American Elm|h7.7"), (-62.7, 25, 31, "Spreading Elm"), (-52.4, 30.5, 27, "Yoshino Cherry|h10.4"), (-92.35, 52.8, 16, "Japanese Maple|h7.4"), (-92.6, 26.9, 14, "Old Japanese Maple|h7.6"),
          (92, -27.2, 28, "American Elm"), (92.7, -52.7, 28, "Spreading Elm|=Honey Locust"), (82.7, -34, 25, "American Elm"), (65.5, -19.6, 24, "Spreading Elm"), (46.4, -41.2, 5, "Dogwood|h3.5"), (48.6, -38.6, 5, "Dogwood|h3.8"), (50.9, -35.2, 4, "Dogwood|h3.3"), (52.6, -31.0, 4, "Dogwood|h3.0"), (65.9, -47.9, 4, "Dogwood|h4.0"), (80.6, -50.0, 4, "Dogwood|h4.2"), (57.4, 10.9, 22, "Fan Hornbeam|h9.2"), (57.0, -12.2, 25, "Fan Hornbeam|h11.5"),
          (48.7, 18.6, 6, "Dogwood|h5.2"), (50.2, 55.9, 7, "Dwarf Maple|h3.0 =Japanese Maple"), (-49.6, -7.2, 19, "Spreading Elm"), (-49.2, 6.7, 19, "Spreading Elm"), (-110, 8, 10, "Dogwood")]
# before Hamilton, Hartley, Wallach and John Jay (frames 1336 to 1710), the court of Furnald and Journalism (1888 to 2016), the lawns
TREES += [(49.5, -96, 24, "Pin Oak"), (63.6, -148.7, 34, "Old Planetree"), (71.7, -156, 23, "Gnarled Elm"), (80.2, -159.6, 20, "American Elm"), (91.3, -159.2, 24, "American Elm"), (80.2, -168.1, 25, "American Elm"), (90.9, -168.6, 20, "American Elm"), (79.95, -178.2, 26, "American Elm"), (91.6, -178.9, 20, "American Elm"), (80.1, -204.3, 17, "American Elm"), (91.1, -204.1, 19, "American Elm"), (79.9, -214.2, 18, "American Elm"), (90.8, -213.6, 26, "Spreading Elm"), (91.5, -222.1, 17, "American Elm"), (80.6, -223, 18, "Lawn Maple|h14 =Norway Maple"), (72.2, -210.0, 11, "Crabapple|=Yellow"),
          (54.8, -195.6, 18, "Lawn Maple|h11 =Red Maple"), (53.5, -211.4, 10, "Dogwood|h5.1 =Late Hornbeam"), (68.2, -210.3, 9, "Dogwood|h4.1 =Late Elm"), (43.37, -212.1, 24, "Pin Oak|h21 =Honey Locust"), (52.4, -222.8, 11, "Old Japanese Maple|h5.8"), (52.7, -231.7, 11, "Japanese Maple|h6.4"), (51.8, -242.6, 22, "Spreading Elm"), (52.3, -239.2, 10, "Crabapple"),
          (-86.3, -165.7, 22, "American Elm|=Late Elm"), (-85.7, -183.6, 33, "American Elm"), (-86.9, -158.4, 15, "Japanese Maple"), (-57.5, -183, 17, "October Maple|h14"), (-57, -152.5, 16, "October Maple|h12"), (-71.4, -150.9, 9, "Yoshino Cherry|h4.7"), (-72.5, -185, 9, "Yoshino Cherry")]
# the court before Pupin (frames 500 to 524): grey cherries in the middle bed, a plum still dark red with leaves in the small one, two by the lift house
TREES += [(-54, 163.5, 13, "Yoshino Cherry"), (-54, 158.6, 11, "Yoshino Cherry"), (-54, 154.0, 11, "Yoshino Cherry"), (-46.0, 164.0, 13, "Yoshino Cherry"), (-46.3, 159.0, 11, "Yoshino Cherry"), (-46.8, 153.6, 12, "Yoshino Cherry"), (24.44, 145.33, 3, "Dogwood"), (-46.4, 142.2, 11, "Purple Plum|h5.2 =Japanese Maple"), (-76, 143, 11, "Yoshino Cherry"), (-76, 159, 9, "Yoshino Cherry"), (-57.6, 128.2, 12, "Crabapple"), (-64.2, 128.4, 12, "Crabapple")]
# evergreens: x, y, height, kind (without a kind a loose cone). The big evergreens by the statue of Jefferson are in b_furnald.cpp, those of Hamilton Hall in b_hamilton.cpp, of Hartley in b_hartley.cpp
CONIFERS = [(-41.05, -122.75, 3.6, "arbor"), (-24.5, -122.75, 3.6, "arbor"), (40.34, -122.7, 3.9, "arbor"), (23.5, -122.75, 3.6, "arbor"), (-24.1, 147.5, 2.95, "conifer_loose"), (-22.2, 147.35, 2.8, "conifer_loose"), (68.3, -27.6, 7.4, "hollytree")]      # the last: the dark spruce in the corner of Buell (916 to 920), clipped cones by its north door
TREES += [(-72.4, 10.4, 14, "Crabapple|h7.5 =Kwanzan Cherry"), (-70.05, -9.9, 4.5, "Laceleaf Maple|h2.8 =Late Hornbeam")] + [(x, 12.0, 7, "Columnar Pear|h%.1f =Chanticleer Pear" % h) for x, h in ((-87.4, 5.5), (-90.9, 6.1), (-93.2, 4.8), (-94.9, 4.5))] + [(x, -11.6, 7, "Columnar Pear|h%.1f =Chanticleer Pear" % h) for x, h in ((-78.45, 8.9), (-81.0, 8.0), (-83.8, 8.1), (-87.0, 8.2), (-90.3, 8.2), (-93.5, 7.0))]      # round Earl Hall, in flower in the photographs of 11 and 16 April 2026
TREES += [(-81, 173.5, 9, "Yoshino Cherry"), (-44.5, 174, 9, "Old Japanese Maple|h5.8")]
# the shrubs of the raised beds are planted in src/area_northplaza.cpp and src/area_uppercampus.cpp
for s_ in (1, -1): hedge([[13.5 * s_, 43.35], [13.5 * s_, 59.9]], .95, .62); hedge([[14.28 * s_, 43.35], [14.28 * s_, 45.4]], .85, .60); hedge([[14.28 * s_, 57.5], [14.28 * s_, 59.9]], .85, .60)
TREES += [(11.9, -199.4, 4, "Dogwood"), (-13.4, -199.4, 4, "Dogwood"), (-28.6, -209.3, 3, "Dogwood")]      # small bare trees before the library windows
add("litter", "south", R(40, -214.9, 44.2, -210.9))      # the bed at the library's corner runs on to the end of the walk
# a 20 inch oak on the Broadway median that the city survey of 2024 still lists, but where the film (2310, 2312) shows no trunk
STREET_GONE = [(-139.2, 8.88)]
# ---- court before Lewisohn -------------------------------------------------
# Owner's film of autumn 2026, 1544 to 1586 (cameras fitted to the kerbs and the pale strips), its scale from the aerial of 2024: bricks between two pockets that open the walk, a strip on either side of it,
# a square stone where strips cross north and south of the door, one in the middle and one before the door; beds with azalea and maple behind two benches; lawns beyond a row of box
LA = -39.16; LY = lambda d, e: round(LA + e * d, 3); LX = -87.5      # axis of the door, distance from it (e: 1 north, -1 south); outer face of the kerb of the lawns west of the walk
add("brick", "upper", R(-100, -60.4, -85.6, -16.35)); add("concrete", "upper", R(-100, LY(1.64, -1), -97.38, LY(1.64, 1)))      # the landing lies level with the bricks and reaches as far out as the feet of the columns (1566 to 1572 and the drone at 208 s in one fit; its scale is right by the porch roof in the 2017 lidar)
LBED = [(-99.95, 3.0), (-93.75, 3.0), (-93.75, 3.72), (-90.15, 3.72), (-90.15, 6.1), (LX, 6.1)]; LEWK = []; LB = lambda e: [(x, (3.90 if e > 0 else 3.74) if d == 3.72 else d) for x, d in LBED]      # the strip to the south goes on in the line of the path to Low (sept 1582)
LMOUTH = [(LX, -55.9), (-89.2, -55.9), (-89.2, -61), (-83.85, -61), (-83.85, -55.9), (-85.6, -55.9)]      # before the steps to Dodge's terrace the walk opens into a square landing as broad as they are (seconds 1612 to 1620 laid flat)
for e, y1 in ((-1, -60.4), (1, -15.4)):      # the lawn north of the door reaches to the walk from Earl Hall (1534 to 1542)
    add("concrete", "upper", Polygon([(x, LY(d, e)) for x, d in ((-93.9, 1.64), (-93.9, 3.0), (-99.95, 3.0), (-99.95, 1.64))]))      # pads of the two lamps
    add("bedsoil", "upper", Polygon([(x, LY(d, e)) for x, d in LB(e)[:-2] + [(-90.15, 6.15), (-99.95, 6.15)]])); add("lawn", "upper", R(-99.95, LY(6.1, e), LX, y1).difference(Polygon(LMOUTH))); add("bedsoil", "upper", R(-99.95, LY(6.1, e), LX - .2, LY(6.85, e))); add("bedsoil", "upper", R(-99.95, LY(6.85, e), -98.35, y1))
    c = [(x, LY(d, e)) for x, d in LB(e)] + ([(LX, y1)] if e > 0 else LMOUTH[:2] + [(-89.2, y1)]); LEWK.append((c if e > 0 else c[::-1], False, .30, .06, [196, 195, 187]))
    for d, w in (((4.05, .15), (6.25, .15)) if e > 0 else ((3.915, .175), (5.92, .175))): add("palestone", "upper", R(-90.15 if d < 5 else LX - .35, LY(d - w, e), -85.6, LY(d + w, e)))
add("palestone", "upper", R(LX - .35, LY(5.8, -1), LX, LY(5.8, 1))); add("palestone", "upper", R(-93.9, LY(3.0, -1), -93.55, LY(3.0, 1)))
add("mulch", "upper", R(-82.0, 15.65, -45.5, 16.3));      # bark between the kerb and the hedge north of the walk to Low (1486)
add("brick", "upper", R(-85.62, -45.2, -56.4, -43.25)); add("lawn", "upper", R(-85.6, -59.6, -84.4, -45.2).difference(Polygon(LMOUTH))); add("palestone", "upper", R(-85.6, -45.2, -85.25, -43.25))      # the path to Low is as wide as two men, the lawn south of it reaches as far west as the other
add("bedsoil", "upper", Polygon([(-99.7, -60.9), (-89.2, -60.9), (-89.2, -57.3), (-90.6, -57.5), (-92.0, -58.6), (-99.7, -58.6)])); add("bedsoil", "upper", Polygon([(-83.85, -60.9), (-77.6, -60.9), (-77.6, -58.6), (-81.05, -58.6), (-82.45, -57.5), (-83.85, -57.3)]))      # earth under the bushes before Dodge's balustrades (1603, 1612, 1620)
add("brick", "upper", R(LX, -55.9, -85.6, -53.5)); add("brick", "upper", R(-89.2, -59.32, -83.85, -55.9)); add("palestone", "upper", R(LX, -55.9, -85.6, -55.6)); add("palestone", "upper", R(-87.18, -58.12, -85.92, -56.75)); add("palestone", "upper", R(-89.2, -59.32, -83.85, -59.0))      # the landing, a strip of stone where the walk meets it, its square slab, the strip below the steps
add("palestone", "upper", R(-91.5, -18.55, -90.55, -17.95))      # a slab in the grass (1544)
for h in HEDGES:
    if h["p"][0] == [-85.1, -45.2]: h["p"][0] = [-85.1, -45.8]
P[:] = [q for q in P if not (q["k"] == "lamp" and abs(q["x"] + 84) < .1 and abs(q["y"] + 51.8) < .1)]      # gone in 2026 (1560, 1580)

for x, y, dbh in [t[:3] for t in TREES] + [(c[0], c[1], 12) for c in CONIFERS]:      # no tree grows out of paving: where a trunk meets it, an open pit of earth
    top = [(s, z) for s, z, g in S if g.intersects(R(x - .05, y - .05, x + .05, y + .05))][-1:]
    if top and top[0][0] in ("leafbed", "litter") and top[0][1] == "upper": add("mulch", top[0][1], Polygon([(x + q * math.cos(a / 14 * math.pi), y + q * math.sin(a / 14 * math.pi)) for a in range(28) for q in [(.55 + .036 * dbh) * (1 + .13 * math.sin(a * .9 + x) + .08 * math.sin(a * 2.1 + y))]]))      # bare earth round the planes, free of leaves (286, 346, 364)
    elif top and top[0][0] not in ("lawn", "ivy", "mulch", "gravel") and not (x < -86 and 14 < y < 63): add("mulch", top[0][1], R(x - .8, y - .8, x + .8, y + .8))

for e in (1, -1): add("bedsoil", "upper", R(-98.3, LY(4.09 if e < 0 else 3.895, e), -96.3, LY(6.0, e)))      # no pit round the two maples before Lewisohn, they stand in the bed
# ---- edges between surfaces -------------------------------------------------
# Laid by src/area_edging.cpp. k = "strip": flush granite slabs along the line p (x0, y0, x1, y1), w wide, slabs about l long, rows side by side; 
# k = "band": courses of brick (s stretcher, S soldier) centred on the line, or to its left (at = 1) or right (at = -1). The border of stretcher, soldier,
# stretcher along every strip and kerb that meets brick is added by the engine, and so are the kerbs (WALLS up to 12 cm high).
# Every narrow pale band of the plan above becomes such a strip, whoever moves it.
EDGING = []
def strip(x0, y0, x1, y1, w, l=1.25, rows=1, **k): EDGING.append(dict(k="strip", p=[round(q, 3) for q in (x0, y0, x1, y1)], w=round(w, 3), l=l, rows=rows, **k))
def band(x0, y0, x1, y1, c="sSssSs", **k): EDGING.append(dict(k="band", p=[round(q, 3) for q in (x0, y0, x1, y1)], c=c, **k))
def kerb_(p, w=.16, h=.11, r=.36, closed=False): EDGING.append(dict(k="kerb", p=[[round(q, 3) for q in c] for c in p], w=w, h=h, r=r, closed=closed))      # p: outer face, the bed on its left; h may be [first, last]
def iron(k, x, y, w=.6, d=.3): EDGING.append(dict(k=k, p=[round(q, 3) for q in (x - w / 2, y, x + w / 2, y)] if w >= d else [round(q, 3) for q in (x, y - d / 2, x, y + d / 2)], w=min(w, d)))      # grate, drain or cover: middle, size along x and y
SOFT, PAVED = ("lawn", "ivy", "mulch", "leafbed", "litter", "bedsoil"), ("brick", "courtbrick", "hex")
KERBS = [((-101, -62, -55, -43), .30, .05), ((-40, 26, -26, 40), .28, .20), ((-24, 26, 24, 37), .28, .15)]      # beds whose kerb is not the usual one: x0, y0, x1, y1, width, height (tour 402, 398)
RAISED = [((-45.6, -190.5, -44.9, -143.0), .30, ((-190, .34), (-186, .32), (-183.5, .27), (-180.5, .14), (-178, .08), (-174, .03)), [150, 148, 142]),
          ((44.6, -203.35, 45.6, -142.75), .30, ((-203.4, .10), (-143, .04)), [168, 166, 162])]      # flush strips of the plan that the film shows as kerbs growing out of the walk (tour 1848 to 1862, 1706): heights along y, south to north, flush beyond them; colour
GREYK = [170, 169, 166]; OWNKERBS = [([(-91.44, -179.66), (-89.46, -181.74), (-83.14, -181.74), (-81.46, -180.06), (-81.46, -155.14), (-83.04, -153.46), (-89.66, -153.46), (-91.44, -155.34)], True, .21, .08, [190, 190, 186]), ([(-80.47, -188.7), (-80.92, -184.80), (-92.2, -185.05)], False, .28, .15, [190, 189, 184]), ([(88.05, -152.6), (90.1, -152.6), (92.85, -155.6), (92.85, -180.2), (90.0, -183.5), (81.9, -183.5), (79.1, -180.2), (79.1, -157.0), (83.45, -152.65)][::-1], False, .22, .065, GREYK), ([(88.35, -226.7), (90.1, -226.7), (92.85, -223.7), (92.85, -201.8), (90.0, -198.5), (81.9, -198.5), (79.1, -201.8), (79.1, -223.7), (81.9, -226.7), (83.25, -226.7)], False, .22, .065, GREYK),
            ([(58.5, -225.2), (73.7, -225.2), (73.7, -215.3), (58.5, -215.3)], True, .45, .13, [230, 222, 208])]      # the court of the memorial, the lawn before John Jay, the ramp to the library
MK = [214, 209, 198]; _r = lambda g: [(round(x, 3), round(y, 3)) for x, y in polygon_ccw(g)]
def polygon_ccw(g):
    from shapely.geometry.polygon import orient
    return list(orient(g).exterior.coords)[:-1]
def _from(c, p): k = min(range(len(c)), key=lambda i: math.dist(c[i], p)); return c[k:] + c[:k]
OWNKERBS += [(_from(_r(MCN), (-98.95, 43.5))[:6], False, .28, .03, MK), ([(-87.25, 46.62), (-87.25, 62.3)], False, .28, .10, MK), (_from(_r(MCS), (-98.95, 15.7)), False, .28, .03, MK), ([(-84.72, 62.3), (-84.72, 46.8)], False, .28, .10, MK), ([(-85.0, 34.5), (-85.0, 15.65)], False, .28, .03, MK), ([(-82.4, 15.65), (-43.9, 15.65)], False, .14, .09, MK),
             ([(-57.3, 14.05), (-82.4, 14.05), (-82.4, 7.0)], False, .16, .09, MK), (_r(MEW), True, .28, .20, MK),
             ([(-88.0, -13.5), (-96.0, -13.5), (-96.0, -8.5)][::-1], False, .24, .26, MK), ([(-76.9, -13.5), (-88.0, -13.5)][::-1], False, .10, .04, MK)]      # before Mathematics and along the walk north of Earl Hall
# kerbs laid by hand: (outer face, closed, width, height, colour); no kerb of their own under them
def edges():
    polys = lambda g: [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]; lines = lambda g: [g] if g.geom_type == "LineString" else [p for q in getattr(g, "geoms", []) for p in lines(q)]
    seen = None; stairs = unary_union([box(*s["r"]) for s in STAIRS]); vis = []
    for surf, zone, g in reversed(S): vis.append((surf, zone, (g if seen is None else g.difference(seen)).difference(stairs))); seen = g if seen is None else seen.union(g)
    # every narrow pale band
    WIDE = dict(palestone=1.40, limestone=1.12, granite=1.12, concrete=1.12); laid = []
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
        for (x0, y0, x1, y1), kw, h, tint in RAISED:
            if x0 < min(m[0], n[0]) and max(m[0], n[0]) < x1 and y0 < y < y1 and L > 2 * w:
                if min(m[1], n[1]) < y0 - .5: e = (m[0], y0); strip(*(m if m[1] < n[1] else n), *e, w); m, n = e, (n if m[1] < n[1] else m)      # past the lawn it lies flush across the mouth of the path (tour 1700)
                a, b = min(m[1], n[1]), max(m[1], n[1]); o = w / 2 if x < 0 else -w / 2; H = [q for q in h if a < q[0] < b]; at = lambda y: next((p[1] + (q[1] - p[1]) * (y - p[0]) / (q[0] - p[0]) for p, q in zip(h, h[1:]) if p[0] <= y <= q[0]), h[0][1] if y < h[0][0] else h[-1][1]); ys = [a, *(q[0] for q in H), min(b, h[-1][0])]
                for u, v in zip(ys, ys[1:]):
                    if v - u > .05: kerb_([(x - o, v), (x - o, u)] if x < 0 else [(x - o, u), (x - o, v)], kw, [round(at(v if x < 0 else u), 3), round(at(u if x < 0 else v), 3)], .03); EDGING[-1]["t"] = tint
                if b > h[-1][0] + .3: strip(x, h[-1][0], x, b, w, t=tint)
                return
        strip(*m, *n, w, 1.25 if w < .75 else 1.0, 2 if w > .84 else 1)
    for surf, zone, g in vis:
        if surf not in WIDE or zone in ("void", "ygap", "ypl", "ybay", "yslope", "plant", "sunk", "nmid", "nside", "nwbed", "nwterr", "nwbedl", "dodge", "dodgel", "uramp", "wramp", "pkerb", "cbed", "cepsr"): continue      # the last seven: kerbs, ledges and ramps built in src/area_northplaza.cpp and src/area_uppercampus.cpp
        for p in polys(g):
            one(p, surf)
    # a kerb round every bed and lawn that meets brick or hexagons and has none in WALLS
    soft = unary_union([g for s_, z, g in vis if s_ in SOFT]).buffer(.004).buffer(-.004); soft = unary_union([p for p in polys(soft) if p.area > 5]); paved = unary_union([g for s_, z, g in vis if s_ in PAVED])
    from shapely.ops import linemerge
    have = unary_union([MBED.boundary.buffer(.7), LineString([(-77.4, -60.92), (-55.5, -60.92), (-55.5, -45.5)]).buffer(.2)] + [LineString(w["p"]).buffer(w["t"] / 2 + .30) for w in WALLS if len(w["p"]) > 1] + [LineString(q).buffer(.7) for q in MIDKERBS] + [LineString(f(q)).buffer(.3) for q in LSKERB for f in (lambda q: q, west)] + [LineString(q + q[:1] if c else q).buffer(.3) for q, c, *_ in OWNKERBS] + [R(-10.7, -191.4, -8, -129), R(7, -191.4, 10.3, -129), R(-43, -125, 42, -119), R(-99.5, -158, -95, -149.9), R(48.5, -138.7, 54.8, -127.4)] + [stairs.buffer(.2)] + [Polygon(c).buffer(.35) for c in CHAPEL_LAWNS + CHAPEL_BEDS] + [R(-113, -115, 113, -94.5), R(43.4, -223.6, 45.5, -208.0), R(-76.5, -189.7, -50.2, -187.5), R(65.6, 7.5, 76.0, 9.1), R(71, -8.6, 75.2, -7.4), R(-45.8, -212, -42.9, -207), R(-45.8, -212, -24, -210.5), R(-37.9, 42.9, -26.5, 43.9), R(-37.6, 60.2, -26.0, 61.3)]); edge = soft.boundary.intersection(paved.buffer(.012)); own = edge.difference(have)
    own = lines(linemerge(own)) if own.geom_type == "MultiLineString" else lines(own); done = []
    for l in own:
        l = l.simplify(.03)
        if l.length < .9: continue
        c = list(l.coords); closed = l.is_ring and len(c) > 3; c = c[:-1] if closed else c; k = max(range(len(c) - 1), key=lambda k: math.dist(c[k], c[k + 1])); a, b = c[k], c[k + 1]; d = math.dist(a, b); m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / d * .1, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * .1)
        if not soft.contains(Point(m)): c = c[::-1]
        w, h = next(((w, h) for (x0, y0, x1, y1), w, h in KERBS if x0 < l.centroid.x < x1 and y0 < l.centroid.y < y1), (.16, .11)); kerb_(c, w, h, .36 if w < .2 else .05, closed); done.append(l)
OWNKERBS += LEWK + [([(-85.6, -45.24), (-85.6, -55.9), (-83.85, -55.9), (-83.85, -59.32)], False, .30, .05, [196, 195, 187]), ([(LX - .3, -15.4), (-99.95, -15.4)], False, .18, .04, [205, 203, 195]), ([(-55.3, 14.0), (-55.3, -13.9)], False, .13, .02, [196, 195, 188])]      # the second: the flush stone edge between the walk along Earl Hall and the lawn (1492 to 1500)
edges()
for e in EDGING:      # the court before Lewisohn: pale grey granite, laid with its own colour ("slab"), courses of brick along the strips and round the panels, a lattice of single courses over the middle
    if e["k"] == "strip" and -95 < min(e["p"][0], e["p"][2]) and max(e["p"][0], e["p"][2]) < -85.2 and -46 < min(e["p"][1], e["p"][3]) and max(e["p"][1], e["p"][3]) < -17: e.update(k="slab", t=[188, 188, 180])
def flat_kerbs():      # beside the narrow walks between Lewisohn, Low and Earl Hall the kerbs are flat strips of grey granite as broad as a hand and a half, hardly proud of the brick (autumn film, 1550, 1582, 1598)
    for e in [e for e in EDGING if e["k"] == "kerb" and e["w"] == .16]:
        near = lambda q, r: abs(q[0] + 85.4) < .45 and r[0] < q[1] < r[1]; p = e["p"]
        if not (near(p[0], (-46, -34.9)) or near(p[-1], (-46, -34.9))): continue
        k = next((i for i in range(1, len(p)) if p[i][0] > -57 and p[i][1] > -43.3), None)      # past the head of the walk the usual kerb goes on
        if k and k < len(p) - 1: kerb_(p[k:], e["w"], e["h"], e["r"]); e["p"] = p = p[:k + 1]
        e.update(w=.26, h=.04, r=.03, t=[190, 190, 183])
flat_kerbs()
# the film looks straight down on this court (sept 1576, 1580, 1582, counted in bricks): square stones of 1.25 m with the usual three courses round them, a drain without a border beside the middle one,
# a band of three courses to the south of both, plain herringbone between; the band to the north and the size of the northern cell are assumed by symmetry, no film shows them from close by
for x, y, w, h in ((-86.55, -34.01, 1.25, 1.25), (-86.55, -44.225, 1.25, 1.25), (-91.13, LA, 1.25, 1.25), (-95.54, LA, 1.22, 1.26)): strip(x - w / 2, y, x + w / 2, y, h, 9, t=[202, 202, 194]); EDGING[-1]["k"] = "slab"
for e in (1, -1): band(-93.55, LY(1.45, e), -87.8, LY(1.45, e), "sSs"); band(-89.73, LY(.875, e), -89.73, LY(1.288, e), "S")
for e in (1, -1): band(-98.95, LY(1.88, e), -94.6, LY(1.88, e), "Ss", at=-e)
iron("drain", -89.73, LA, .17, 1.75); EDGING[-1]["bare"] = 1; iron("grate", -85.762, -39.85, .2065, .5); iron("grate", -84.81, -45.038, .28, .2065); iron("grate", -84.73, -43.452, .28, .2065); iron("grate", -87.338, -16.0, .2065, .28)      # 1542, 1582
strip(43.4, 2.83, 56.95, 2.83, .16); strip(43.4, -3.53, 56.95, -3.53, .16); strip(56.87, 2.91, 56.87, 7.0, .16); strip(56.87, -3.61, 56.87, -8.2, .16); strip(56.95, 7.03, 58.5, 7.48, .16); strip(56.95, -8.28, 58.1, -8.68, .16); kerb_([(43.4, -13.75), (43.95, -14.25), (45.1, -14.5), (59.0, -14.5), (59.0, -10.7), (58.7, -10.2), (58.1, -9.8)], .16, .10)      # 310, 322
def broad_kerbs():
    for q in [w for w in WALLS if w["t"] < .2 and w["h"] < .125 and len(w["p"]) > 2]:      # the ones of KERBS that the plan already gives as low walls
        P = Polygon(q["p"]); c = P.centroid; ring = math.dist(q["p"][0], q["p"][-1]) < .02
        for (x0, y0, x1, y1), w, h in KERBS:
            if not (x0 < c.x < x1 and y0 < c.y < y1): continue
            WALLS.remove(q)
            if ring: c = list(P.buffer(q["t"] / 2).simplify(.02).exterior.coords)[:-1]; ccw = Polygon(c).exterior.is_ccw
            else: ccw = P.exterior.is_ccw; g = LineString(q["p"]).simplify(.02).offset_curve(-q["t"] / 2 if ccw else q["t"] / 2, join_style=2); c = list(g.coords)
            c = c if ccw else c[::-1]
            if math.dist(c[0], (24.5, 25.41)) < .05: c = [(24.72, 25.38)] + c[3:]      # straight on to the pier of the path
            kerb_(c, w, h, .05, ring); EDGING[-1]["t"] = [208, 207, 206]; break
broad_kerbs()
for y0, y1 in ((43.0, 45.6), (57.3, 59.95)):      # low granite kerbs where the hedges before Uris come forward (372, 374, 396)
    f = y0 < 50
    for q in ([(15.0, y0), (15.0, y1), (13.95, y1)] if f else [(13.95, y0), (15.0, y0), (15.0, y1)], [(-13.95, y1), (-15.0, y1), (-15.0, y0)] if f else [(-15.0, y1), (-15.0, y0), (-13.95, y0)],
              [(27.4, y1), (26.5, y1), (26.5, 43.3)] if f else [(26.5, y1), (26.5, y0), (27.4, y0)], [(-26.5, 43.3), (-26.5, y1), (-27.4, y1)] if f else [(-27.4, y0), (-26.5, y0), (-26.5, y1)]): kerb_(q, .16, .12, .03); EDGING[-1]["t"] = [190, 190, 188]
for q, c, kw, h, t in OWNKERBS: kerb_(q, kw, h, .03, c); EDGING[-1]["t"] = t
for e in EDGING:      # the stones along the walk between Butler and John Jay are greyer than those of College Walk (tour 1616, 1696)
    if e["k"] == "strip" and "t" not in e and min(e["p"][0], e["p"][2]) > 44 and max(e["p"][0], e["p"][2]) < 76 and max(e["p"][1], e["p"][3]) < -143: e["t"] = [178, 177, 172] if max(e["p"][1], e["p"][3]) < -223 else [196, 195, 191]
    if e["k"] == "strip" and "t" not in e and -53 < e["p"][0] < -50 and max(e["p"][1], e["p"][3]) < -143 and abs(e["p"][0] - e["p"][2]) < .1: e["t"] = [184, 183, 178]      # beside Furnald's lawn (tour 1848)
for e in EDGING:      # Furnald's court: one pale band before the brick, then the brown top slab of the steps (tour 1904, 1920)
    if e["k"] == "strip" and e["p"][1] == e["p"][3] == -145.175 and e["p"][0] < -72: e.update(w=.45, l=1.6, t=[214, 204, 186])
    elif e["k"] == "strip" and e["p"][1] == e["p"][3] == -144.725 and e["p"][0] < -54: e.update(t=[222, 226, 230])
    elif e["k"] == "strip" and abs(e["p"][1] + 120.3) < .3 and abs(e["p"][3] + 120.3) < .3 and -24 < e["p"][0] < 22: e.update(t=[190, 182, 177], l=1.9, rows=1)
for f in (lambda q: q, west):
    a, b = (f(q) for q in LSKERB); kerb_(a, .22, .30, .025); EDGING[-1]["t"] = [214, 211, 204]; kerb_(b, .22, [.30, .115] if b[0][1] < b[1][1] else [.115, .30], .025); EDGING[-1]["t"] = [214, 211, 204]
for q in MIDKERBS: kerb_(q, .19, .20, .03); EDGING[-1].update(taper=.5, t=[203, 199, 194])
for e in EDGING:      # the stone of the south lawns is a pinker granite (tour 152, 156)
    if e["k"] == "strip" and "t" not in e and -206 < e["p"][1] < -123 and -46 < e["p"][0] < 45: e["t"] = [186, 182, 178]
    if e["k"] == "strip" and "t" not in e and -95 < e["p"][0] < -72 and -145.5 < e["p"][1] < -136: e["t"] = [236, 240, 238]      # before Journalism: bleached almost white (tour 1898)
    if e["k"] == "strip" and "t" not in e and 72 < e["p"][0] < 119 and 19 < e["p"][1] < 77: e["t"] = [240, 238, 232]
for e in EDGING:      # the band across the walk by the Scholars' Lion is a darker stone than the slabs of the court (tour 440 to 446)
    if e["k"] == "strip" and -44.2 < e["p"][0] < -38 and -44.2 < e["p"][2] < -38 and 57 < e["p"][1] < 59: e["t"] = [150, 152, 152]
    if e["k"] == "strip" and 26 < e["p"][0] < 43.6 and 26 < e["p"][2] < 43.6 and 58 < e["p"][1] < 66.7 and 58 < e["p"][3] < 66.7: e.update(t=[150, 152, 152], l=.63)      # nearly square slabs
for x in (-27.0, 26.1): iron("slot", x, -127.33, 28.9, .125)      # along the kerb of the planted strip south of College Walk (sept 86)
band(78.2, -144.93, 93.7, -144.93, "sSs", at=1); band(91.8, -140.91, 78.65, -140.91, "sSs", at=1)      # before Hamilton Hall: at the head of the front steps and at the foot of those to the doors (autumn film 414)
strip(75.5, -211.35, 75.5, -212.27, .30, 1.25, t=[196, 195, 191]); band(79.1, -223.65, 79.1, -201.95, "ssssssss", at=1)      # red courses along the kerb of John Jay's court, eight bricks on edge (sept 346 to 364); the gully at their end and the steel hatch are in src/area_clutter.cpp
band(LX, -59.0, LX, -55.9, "Ss", at=-1); band(-85.6, -59.0, -85.6, -55.9, "Ss", at=1)      # the border of the walk runs on over Dodge's landing
iron("drain", 44.32, -206.3, .34, 3.4)      # in the mouth of the path (tour 1700)
iron("slot", 56.02, -226.4, .30, 4.2); EDGING[-1]["dark"] = 1; iron("slot", 57.335, -224.45, 2.33, .30); EDGING[-1]["dark"] = 1      # blue-black bars at the foot of the steps to John Jay, turning to the kerb of its lawn (tour 1592)
for x0, x1 in ((1.90, .15), (.15, -1.33), (-1.33, -2.72)): strip(x0, -126.09, x1, -126.09, .70, 3.0, t=[238, 236, 233])      # the stone with letters south of the sundial, one slab to each word (sept 20 to 28); src/area_fittings.cpp letters it
for e in EDGING:      # the court of Mathematics: its stones are paler than the usual strips
    if e["k"] == "strip" and -99.5 < min(e["p"][0], e["p"][2]) and max(e["p"][0], e["p"][2]) < -84.6 and 34.4 < min(e["p"][1], e["p"][3]) and max(e["p"][1], e["p"][3]) < 47: e["t"] = [174, 174, 168] if .2 < e["w"] < .3 else [192, 186, 174]      # the two across the walk weathered to a plain light grey (1438)
for x, y, t in ((-97.0, 40.48, [172, 174, 172]), (-92.5, 40.48, [186, 185, 180]), (-88.70, 35.375, [172, 174, 172]), (-88.70, 45.585, [172, 174, 172])): strip(x - .67, y, x + .67, y, 1.34, 1.34, t=t)      # a slab in the middle of each field (1432, 1434)
# the bands of brick across the court, in line with the lamps' slabs: PANELS in src/paving.cpp
strip(-87.11, 34.10, -85.0, 34.10, .28, 1.27, t=[148, 150, 152])      # across the walk from Earl Hall: the steel drain, which film 1432 shows; laid as a stone of its colour
strip(LX, -15.49, -85.6, -15.49, .18, 1.4, t=[214, 210, 200]); iron("drain", -90.2, 62.45, 17.3, .12); iron("grate", -96.2, 75.2, 7.2, 1.5); iron("grate", -74.02, 40.3, .34, 1.45)      # where the path meets the ring round the plane
strip(-24.0, 36.95, 23.8, 36.95, 1.08, 1.5, t=[160, 155, 146])                         # flags between the beds north of Low and the brick walk; the benches stand on them (tour 394 to 398)
for x0, x1 in CROSS: strip(x0, HEX_N, x1, HEX_N, .32, 1.27); strip(x1, HEX_S, x0, HEX_S, .32, 1.27)
# Strips across the southern brick walk: along, across, along, a joint of dark metal 16 mm wide, and the same three mirrored. One in line with each corner of the hexagons, one on the axis (sept 1892), the
# others between them every 6.4 m by the steps (sept 52, 504, 506) and every 6 m beside the hedges (tour 1304, 1306). They start behind the first two courses along the kerb (border() in src/paving.cpp); at the hexagons two more follow those (sept 1888, 1892)
WALKX, WALKY = (-49, -42.3, -36.25, -30.2, -24.15, -18.1, -11.7, -5.3, -.5, 4.3, 10.7, 17.1, 23.1, 29.15, 35.2, 41.2, 47.4), -115.0
for x in WALKX: y1 = -119.92 if -24 < x < 23.05 else -119.45; EDGING.append(dict(k="joint", p=[x, WALKY, x, y1], w=.016)); band(x - .008, WALKY - .2655, x - .008, y1, "sSs", at=-1); band(x + .008, WALKY - .2655, x + .008, y1, "sSs", at=1)
for x0, x1 in CROSS:
    q = [x for x in WALKX if x0 <= x <= x1]
    for a, b in zip(q, q[1:]): band(a + .3325, WALKY - .2655, b - .3325, WALKY - .2655, "Ss", at=-1)
band(-49.3, -138.3, -42.55, -138.3, "S")      # one row across the walk before Journalism, from the corner of the bed to the hedge (sept 98 to 104)
band(-24.0, -119.86, 23.0, -119.86, "sSs", at=1)      # along the stone at the head of the steps; the round lights sit in its soldiers (sept 62)
for x in (-25.6, -14.32, -13.50): band(x, 37.3, x, 43.4, "sSs")                    # the walk north of Low (tour 394, 402)
for x in (-26.4, 26.35): iron("slot", x, 40.65, .12, 3.9)      # a slot drain across it at either end of the terrace (tour 402, drone2 390)
for y in (-14.2, -4.1, 3.05, 3.75, 14.2): band(38.0, y, 43.9, y, "sSs")               # the walk east of Low (tour 286-316, 328)
band(54, -66.35, 117, -66.35, "sSs"); band(65.28, -71.4, 65.28, -66.52, "sSs"); band(65.28, -66.18, 65.28, -60, "sSs")                                                 # along the terrace before Kent Hall, broken only by its cross bands (tour 1210, 1214, 1232, 1236; laid flat out of kid 2082, 2086)
for y, x1 in ((-138.85, 47.15), (-134.3, 45.9), (-129.6, 45.9)): strip(41.45, y, x1, y, .040, 4.0, t=[214, 204, 190])      # expansion joints filled with pale mastic, a border on either side (tour 1336, 1338)
for x, y in ((42, -103.3), (-42.6, -103.9), (-52, -107.7), (48.8, -189.3), (48.8, -194.9)): iron("grate", x, y)
for x, y, w, d in ((45.19, -241.9, .40, .38), (48.74, -241.95, .40, .38), (85.9, -227.25, .55, .4), (78.85, -157.9, .5, .6)): iron("grate", x, y, w, d)      # tour 1616, 1544; autumn 2026, 364 and 398
iron("cover", 39.0, -119.15, .66, .6)      # the narrow grating at the foot of the ramp beside Hamilton Hall belongs to the ramp (b_hamilton.cpp)
for x, y, w, d in ((43.8, -142.1, .6, .45), (80.83, -64.85, .66, .66), (86.02, -64.85, .66, .66), (91.3, -64.85, .66, .66)): iron("cover", x, y, w, d)
for x in (81.2, 86.37, 91.65): iron("grate", x, -63.7, .38, .38)      # before Kent (sept 690 to 698)
for y in (61.2, 64.1): iron("slot", 86.5, y, 27.4, .165)      # long steel bars (February film, 830)
for a, b in ((72.8, 81.0), (82.05, 84.0), (88.4, 90.65), (91.6, 99.9)): iron("drain", (a + b) / 2, 20.15, b - a, .19)                                               # inside the pale band at the south end of Avery court (tour 868)
# the pale bands of Revson Plaza (src/area_revson.cpp lays their ground): slabs with joints, no border of brick (tour 1160, 1186, 1194)
DECK = [(121.3, -70.2, 121.9, -14.65, 0), (121.9, -70.2, 144.4, -69.7, 0), (120.3, -14.65, 150, -14.15, 4), (121.9, -21.6, 144.4, -21.0, 0), (144.9, -21.0, 145.4, -14.65, 0),
    (127.6, -69.7, 128.2, -60.9, 0), (127.6, -21.0, 128.2, -14.65, 0), (138.4, -69.7, 139.0, -60.9, 0), (138.4, -21.0, 139.0, -14.65, 0), (144.4, -69.7, 145.0, -60.9, 0), (121.9, -61.5, 127.6, -60.9, 0), (139.0, -61.5, 144.4, -60.9, 0),
    (128.08, -60.9, 128.38, -21.6, 1), (128.01, -60.9, 128.08, -21.6, 2), (138.42, -60.9, 138.72, -21.6, 1), (138.72, -60.9, 138.79, -21.6, 2), (128.2, -61.50, 138.4, -61.22, 1), (128.2, -61.57, 138.4, -61.50, 2), (144.42, -60.9, 145.02, -21.6, 1)]      # the same table in src/area_revson.cpp (sept 726 to 784)
for y in (-31.3, -41.3, -51.2): DECK += [(121.9, y - .27, 128.01, y + .27, 3), (138.79, y - .27, 144.4, y + .27, 3)]
for x0, y0, x1, y1, k in DECK:
    c = ([246, 240, 226], [200, 194, 180], [255, 252, 244], [226, 219, 204], [232, 200, 152])[k]
    if x1 - x0 > y1 - y0: strip(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, y1 - y0, 1.35, t=c)
    else: strip((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, x1 - x0, 1.35, t=c)
# ---- last look over the edges (flags of 25 December 2026) ----
def tidy(p):      # a kerb whose line has hooks at its ends or a notch on its way (left over from the union of the beds) gets the straight line it stands for
    p = [tuple(q) for q in p]; ang = lambda u, v: abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))); vec = lambda i, j: (p[j][0] - p[i][0], p[j][1] - p[i][1])
    for _ in range(2):      # a hook: turns of more than 65 degrees within the last 35 cm
        s = t = cut = 0
        for k in range(1, len(p) - 1):
            s += math.dist(p[k - 1], p[k])
            if s > .35: break
            t += ang(vec(k - 1, k), vec(k, k + 1))
            if t > 65: cut = k
        p = p[cut:][::-1]
    i = 1
    while i < len(p) - 2:      # a notch: off the line and back on it within 45 cm
        for j in range(min(i + 4, len(p) - 2), i, -1):
            u, v = vec(i - 1, i), vec(j, j + 1); a = vec(i, j); L = math.hypot(*u)
            if L > .4 and math.hypot(*v) > .4 and ang(u, v) < 3 and abs(u[0] * a[1] - u[1] * a[0]) / L < .03 and sum(math.dist(p[k], p[k + 1]) for k in range(i, j)) < .45: del p[i:j + 1]; i -= 1; break
        i += 1
        if i < 1: i = 1
    return [list(q) for q in p]
def last_look():
    mid = lambda e, x, y: abs((e["p"][0] + e["p"][2]) / 2 - x) < .06 and abs((e["p"][1] + e["p"][3]) / 2 - y) < .06
    for e in EDGING:      # before Havemeyer the pale border follows the narrower steps round their corners (sept 1370)
        if e["k"] == "strip" and mid(e, -86.35, 72.57): e.update(p=[-91.51, 72.9, -81.0, 72.9], w=.7)
    for q, w in (((-91.185, 73.25, -91.185, 75.04), .65), ((-81.325, 73.25, -81.325, 75.04), .65), ((-92.32, 74.72, -91.51, 74.72), .64), ((-81.0, 74.72, -80.38, 74.72), .64)): strip(*q, w, 1.0)
    for e in EDGING:
        if e["k"] == "kerb":
            if e.get("closed"):
                p = e["p"]; e["dead"] = abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(p, p[1:] + p[:1]))) < .10      # a ring round nothing
            else: e["p"] = tidy(e["p"])
            if [-99.7, -60.9] in e["p"]: k = e["p"].index([-99.7, -60.9]); e["p"] = [[-99.95, -42.46], [-99.95, -60.9]] + e["p"][k + 1:]
            if e["p"][0] == [-81.504, 62.3]: e["p"][0] = [-81.5, 62.3]; e["taper0"] = .3
        elif e["k"] == "strip":
            # the slabs before Philosophy are cast concrete with single joints, no granite (kid 1736, 1746, 1750); across the walk before Mathematics lies one strip, not two (sept 1430)
            if any(x0 < (e["p"][0] + e["p"][2]) / 2 < x1 and y0 < (e["p"][1] + e["p"][3]) / 2 < y1 for x0, x1, y0, y1 in ((69, 100.5, -45.3, -42.9), (84.3, 87.8, -59.5, -58.8))): e["dead"] = True
            if mid(e, -52.697, -138.575): e["dead"] = True      # a raised kerb stands there (below)
            if mid(e, -50.0, -138.1): e.update(p=[-49.25, -137.905, -50.75, -137.905], w=.29)      # level with the bricks round the corner, a small grate before it (sept 102, tour 1882)
            if mid(e, 63.825, 63.6): e.update(rows=1, l=1.6)      # one row of slabs along the foot of Avery
            if mid(e, 86.5, 60.9): e.update(rows=1)      # and one row beside the drain along the court (feb21 830)
            if mid(e, 51.425, -70.25): e["p"] = [51.425, -66.4, 51.425, -68.75]      # as far as the landing slab of the stair (stonework.cpp)
            if mid(e, 52.725, -74.25): e.update(p=[50.85, -74.15, 54.6, -74.15], w=.7)      # and the row south of it up to that slab
            if e["p"][1] == 60.2 and e["p"][0] == e["p"][2]: e["p"][1] = 60.42      # up to the band across, no bricks between the two (feb21 832)
    EDGING[:] = [e for e in EDGING if not e.pop("dead", False)]
    strip(211.06, -82.3, 218.44, -82.3, .20, 1.25, t=[206, 192, 184])      # Wien court: the boards of the court end at a flush stone, not against the bricks (flag 134)
    # the walk from Kent's steps to the door of Philosophy (kid 1744 to 1782): poured concrete from kerb to kerb. The kerbs, a hand high, stop 60 cm before Kent's lowest step; there the concrete reaches a metre to either side, held by a short kerb at
    # each end. Beside the steps of Philosophy the walk ends in a corner with a kerb nearly level with it; beyond, along the wall, lie lawn and bushes without any kerb (kid 1750)
    WALLS[:] = [w for w in WALLS if list(w["p"][0]) not in ([54.86, -61.1], [86.78, -59.45])]
    # 1.95 m wide between x 85.2 and 87.15 (kid 1742, 1772, 1776 and the drone, drone2 362); each of its three marble benches stands on a pad of the same concrete with a low stone edge at its ends and back. src/area_patches.cpp lays the concrete
    for p, w, h, a in (([(85.2, -50.3), (85.2, -45.62), (54.75, -45.62), (54.75, -61.2), (71.9, -61.2)], .15, .13, .40), ([(84.3, -59.5), (84.3, -58.5)], .15, .12, .03), ([(85.2, -58.5), (85.2, -53.5)], .15, .12, .03), ([(85.2, -53.5), (83.85, -53.5), (83.85, -50.3), (85.2, -50.3)], .10, .07, .02),
                       ([(96.15, -44.0), (96.15, -45.62), (94.0, -45.62)], .15, .04, .03), ([(94.0, -45.62), (92.85, -45.62)], .15, [.04, .05], .03), ([(92.85, -45.62), (92.85, -46.9), (89.65, -46.9), (89.65, -45.62)], .10, .07, .02), ([(89.65, -45.62), (87.15, -45.62), (87.15, -50.3)], .15, [.09, .06], .40),
                       ([(87.15, -50.3), (88.45, -50.3), (88.45, -53.5), (87.15, -53.5)], .10, .07, .02), ([(87.15, -53.5), (87.15, -56.2), (87.6, -56.2), (87.6, -56.7), (87.15, -56.7), (87.15, -58.5)], .15, .11, .03), ([(87.95, -58.5), (87.95, -59.5)], .15, .12, .03)): kerb_(p, w, h, a); EDGING[-1]["t"] = [236, 232, 222]
    iron("grate", 87.36, -56.45, .36, .4)      # a gully in a niche of the kerb (kid 1782)
    for e in EDGING:
        if e["k"] == "kerb" and e["p"][0] == [-55.3, 14.0]: e["p"] = [[-55.3, 8.9], [-55.3, -13.9]]      # the hedge at the corner of the walk to Earl Hall stands behind a kerb (sept 1488)
        if e["k"] == "kerb" and abs(e["p"][0][0] + 76.608) < .05 and abs(e["p"][0][1] + 168.35) < .05 and e["p"][1][1] < -185.1: e["p"] = [[-76.608, -168.35], [-76.62, -185.1]]      # no kerb before the sitting wall
    kerb_([[-54.944, -138.74], [-50.39, -138.74]], w=.5, h=.11, r=.02); iron("grate", -50.045, -138.2, .41, .27)      # the bed south of Journalism (sept 102, tour 1882)
    kerb_([[-98.7, -157.4], [-95.2, -157.4], [-95.2, -149.61]], h=.07, r=.05)      # low stone edge under the hedge by Furnald's wall, its two benches before it (tour 1934, kid 2690)
    EDGING[:] = [e for e in EDGING if not (e["k"] == "kerb" and e["p"][0] == [55.608, -229.45])]      # John Jay's coping runs up to the cheek of the steps (sept 318)
    kerb_([(-43.95, 14.05), (-55.3, 14.05), (-55.3, 8.9)], .14, .09, .03); EDGING[-1]["t"] = [196, 195, 188]
last_look()
# ---- kerbs as a whole: every one ends at a corner, at another kerb or where the bed ends ----
def ground_seen():      # what is seen from above, joined: soil, and everything one walks on
    seen = None; soft = []; hard = []
    for surf, zone, g in reversed(S):
        v = g if seen is None else g.difference(seen); seen = g if seen is None else seen.union(g)
        (soft if surf in SOFT else hard).append(v)
    return unary_union(soft).buffer(.02).buffer(-.02), unary_union(hard)
def join_kerbs(say=None):
    soft, hard = ground_seen(); K = [e for e in EDGING if e["k"] == "kerb"]
    for e in K:      # a kerb with the same soil on both sides for most of its way holds nothing back
        if type(e["h"]) is list or "t" in e: continue
        l = LineString(e["p"] + e["p"][:1] if e.get("closed") else e["p"]); n = max(4, int(l.length / .25)); both = 0
        for i in range(n):
            a = l.interpolate((i + .5) / n, normalized=True); b = l.interpolate(min(l.length, (i + .5) / n * l.length + .02)); d = math.dist(a.coords[0], b.coords[0]) or 1; u = ((b.x - a.x) / d, (b.y - a.y) / d)
            both += all(soft.contains(Point(a.x - u[1] * s, a.y + u[0] * s)) for s in (.35, -.25))
        if both > .7 * n: e["dead"] = True; say and say("inside a bed", e["p"][0], e["p"][-1])
    EDGING[:] = [e for e in EDGING if not e.pop("dead", False)]
    ends = [(e, k) for e in EDGING if e["k"] == "kerb" and not e.get("closed") and len(e["p"]) > 1 for k in (0, -1)]
    def out(e, k): p, q = e["p"][k], e["p"][1 if k == 0 else -2]; d = math.dist(p, q) or 1; return p, ((p[0] - q[0]) / d, (p[1] - q[1]) / d)
    def straight(e, k):      # where the straight part of a kerb begins whose end is only the curl of a bed's corner
        p = e["p"] if k == 0 else e["p"][::-1]; far = 0
        for i in range(len(p) - 1):
            if math.dist(p[i], p[i + 1]) > .6: return i
            far += math.dist(p[i], p[i + 1])
            if far > .6: break
        return 0
    def cut(e, k, i):
        if i: e["p"] = e["p"][i:] if k == 0 else e["p"][:-i]
    for i, a in enumerate(ends):      # two beds side by side in one line: no curls between them
        for b in ends[:i]:
            if a[0] is b[0] or math.dist(a[0]["p"][a[1]], b[0]["p"][b[1]]) > .5: continue
            m, n = straight(*a), straight(*b)
            if not (m or n): continue
            A, B = (dict(p=(e["p"] if k == 0 else e["p"][::-1])[q:]) for (e, k), q in ((a, m), (b, n))); (u, d), (v, f) = out(A, 0), out(B, 0); g = (v[0] - u[0], v[1] - u[1])
            if d[0] * f[0] + d[1] * f[1] < -.985 and abs(d[0] * g[1] - d[1] * g[0]) < .12 and 0 < d[0] * g[0] + d[1] * g[1] < 1.6: cut(*a, m); cut(*b, n); a[0]["p"][a[1]] = list(v); say and say("one line", u, v)
    flights = unary_union([box(*s["r"]) for s in STAIRS]).buffer(.5)
    pairs = sorted((math.dist(a[0]["p"][a[1]], b[0]["p"][b[1]]), i, j) for i, a in enumerate(ends) for j, b in enumerate(ends[:i])); used = set()
    for d, i, j in pairs:
        if d > 1.2: break
        if d < .012 or i in used or j in used or ends[i][0] is ends[j][0]: continue
        (a, u), (b, v) = out(*ends[i]), out(*ends[j]); g = (b[0] - a[0], b[1] - a[1]); c = u[0] * v[1] - u[1] * v[0]
        if abs(c) < .17:      # in line: the one runs on to the other
            if u[0] * v[0] + u[1] * v[1] > 0 or abs(u[0] * g[1] - u[1] * g[0]) > .12 or u[0] * g[0] + u[1] * g[1] < 0: continue
            P = b
        else:      # round a corner: both run on to where their lines meet
            s = (g[0] * v[1] - g[1] * v[0]) / c; t = (g[0] * u[1] - g[1] * u[0]) / c
            if not (-.3 < s < 1.15 and -.3 < t < 1.15): continue
            P = [round(a[0] + u[0] * s, 3), round(a[1] + u[1] * s, 3)]
        if flights.contains(Point(P)): continue      # it ends at the cheek of a flight of steps
        way = LineString([a, P, b]); m = [way.interpolate((q + .5) / 6, normalized=True) for q in range(6)]
        if sum(q.distance(soft) < .10 for q in m) < 5: continue      # a way leads through between the two
        used |= {i, j}; say and say("joined, gap %.2f" % d, a, b, "at", P)
        for q in (i, j): e, k = ends[q]; e["p"][k] = list(P)
    for e, k in ends:      # and up to a low wall that goes on in its line
        a, u = out(e, k)
        for w in WALLS:
            if w["h"] > .125: continue
            for q in (w["p"][0], w["p"][-1]):
                g = (q[0] - a[0], q[1] - a[1]); s = u[0] * g[0] + u[1] * g[1]
                if .02 < s < .7 and abs(u[0] * g[1] - u[1] * g[0]) < w["t"] / 2 + .05: say and say("up to the wall", a, q); e["p"][k] = [round(a[0] + u[0] * s, 3), round(a[1] + u[1] * s, 3)]
if __name__ == "__main__": join_kerbs(print)
else: join_kerbs()
