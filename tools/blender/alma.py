"""Alma Mater (after Daniel Chester French, 1903):  blender -b --python tools/blender/alma.py -- assets/models [--shot DIR] [--part body|head|all]
The front is laid out in a 2-D sheet of units ("u", 1u = 3.1 mm, x 603 = centre line, y 1075 = top of the bronze plinth, y down) read off by eye from a frontal
view; volumes give the depth, then ridges, valleys and undercuts of the drapery are drawn as strokes on that sheet and pressed into the volume."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figurelib import *
U = .0031; DARK = (74, 100, 168); FLAT = (74, 100, 167); LEAF = (74, 100, 166)            # keys of the colouring in bronze(): figure, plain blocks, laurel
SIZE = .664  # modelled large; the marble slab is 1.82 m wide (published size, and the cameras of two photographs, 1923 and 2010s, solved together from Low's columns and steps)
# The sheet below was traced as seen from the front, which squashes whatever lies deeper than the feet when the camera is low. ZMAP puts the heights right.
ZMAP = ((-1, 0, .92, 1.36, 1.72, 1.86, 2.35, 4), (-1.13, 0, 1.04, 1.53, 2.21, 2.40, 2.95, 4.80))
# The depth was a guess as long as only front views were known. Seconds 234 (from the west), 256 (front) and 266 (from the east) of the tour and 206 of the other walk
# were solved from the corners of the pedestal (3 to 5 pixels of 4K) and give points of the bronze to a few centimetres. They are kept in metres here: x east, y back from
# the face of the block, z up from the top of the block; B() takes such a point to model units.
Y0, Z0 = 1.40 * SIZE, .385
def B(x, y, z): return V(x / SIZE, (y - Y0) / SIZE, (z - Z0) / SIZE)
EYE = V(0, -3.9, .054)                                # second 256: what was right in the front view stays right when a part is moved in depth along the rays of this camera
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def heights(z):
    t = np.linspace(-.5, 3.5, 801); f = np.interp(t, *ZMAP); w = np.hanning(37); w /= w.sum(); f[18:-18] = np.convolve(f, w, 'valid'); return np.interp(z, t, f) * TALL
def shaped(c):
    """drawing units -> metres as in B, still with the guessed depth"""
    c = np.atleast_2d(np.asarray(c, float)).copy(); c[:, 0] *= 1.12 * np.interp(c[:, 2], (1.10, 1.62, 1.90), (.925, 1.03, 1.06)); c[:, 1] *= 1.08; c[:, 2] = heights(c[:, 2]); return c * SIZE + V(0, Y0, Z0)
def rays(p, y): k = (y - EYE[1]) / (p[:, 1] - EYE[1]); q = EYE + (p - EYE) * k[:, None]; q[:, 1] = y; return q
def seated(p):
    """gown, mantle and feet: hems and knees stay where they were, the body sits half a metre further back"""
    x, y, z = p.T; lap = np.interp(y, (-.1, .30, .356, .385, .485, .564, .614, .686, .745, .81, 1.0, 1.6), (-.10, .30, .357, .385, .585, .667, .74, .885, 1.12, 1.38, 1.572, 1.66)); up = ss(1.44, 1.60, z); t = np.interp(y, (.4, 1.0, 1.2, 1.6), (.936, 1.560, 1.63, 1.72)) - .17 * ss(.30, .62, np.abs(x)) * (1 - ss(1.0, 1.2, y))
    v = lap + (t - lap) * up; v = np.where((z < 1.27) & (np.abs(x) < .78), np.minimum(v, 1.44), v); q = rays(p, v); q[:, 2] = z + (q[:, 2] - z) * ss(.385, .80, z); q[:, 0] += .035 * up * (1 - ss(.30, .60, np.abs(x)))
    sack = ss(1.08, 1.22, y) * ss(1.30, 1.45, z); q[:, 2] += (np.interp(q[:, 2], (1.5, 1.6, 2.4), (1.70, 1.80, 2.32)) - q[:, 2]) * sack; q[:, 0] *= 1 - .15 * sack; q[:, 2] -= (.070 + .055 * (1 - ss(.12, .30, np.abs(x)))) * ss(1.85, 2.25, q[:, 2]) * (1 - sack); return q
def headed(p): c = V(-.037, .966, 2.40); d = p - c; q = c + d * V(1.20, 1.14, 1.24); q[:, 0] = c[0] + d[:, 0] * (1.02 + .18 * ss(.010, .060, np.abs(d[:, 0]))); q[:, 2] += .012 * ss(2.30, 2.20, q[:, 2]); return q + V(.030, .572, .205)
def armed(p, src, dst):
    """elbow, wrist and finger tips to the places measured, the arm a little thicker (it is further away than it was drawn); the hand turns as one piece"""
    a, b = np.array(src), np.array(dst); d = unit(a[1] - a[0]); s = (p - a[0]) @ d; l = np.linalg.norm(a[1] - a[0]); e = unit(b[1] - b[0]); q = b[0] + ((s / l) * np.linalg.norm(b[1] - b[0]))[:, None] * e; f = p - a[0] - s[:, None] * d
    def turn(u, v): c = np.cross(u, v); k = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + k + k @ k / (1 + u @ v)
    q = q + (f @ turn(d, e).T) * 1.10; h = b[1] + ((p - a[1]) @ turn(unit(a[2] - a[1]), unit(b[2] - b[1])).T) * (np.linalg.norm(b[2] - b[1]) / np.linalg.norm(a[2] - a[1])); w = ss(-.045, .035, s - l)[:, None]; return q * (1 - w) + h * w
def lamped(c):
    """lion posts with their lamps: drawn round (+-.925, -.60)"""
    c = np.asarray(c, float); s = np.sign(c[:, 0]); return np.stack([s * .718 + (c[:, 0] - s * .925) * .846, .86 + (c[:, 1] + .60) * .846, Z0 + heights(c[:, 2]) * SIZE * 1.17], 1)
def settle(o):
    """moves the points of one object from the drawing to their place; "fixed" is drawn there already"""
    k = o.get("kind", "fixed")
    if k == "fixed": return
    me = o.data; n = len(me.vertices); c = np.empty(n * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); F = lamped if k == "lamp" else lambda c: seated(shaped(c)) if k == "body" else headed(shaped(c)) if k == "head" else armed(shaped(c), *ARM[k])
    N = None
    if me.has_custom_normals:                         # the normals of the volume follow the change of shape
        me.calc_normals_split(); l = np.empty(len(me.loops) * 3, np.float32); me.loops.foreach_get("normal", l); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); N = np.zeros((n, 3)); N[vi] = l.reshape(-1, 3); e = 2e-3
        J = np.stack([(F(c + e * np.eye(3)[a]) - F(c - e * np.eye(3)[a])) / (2 * e) for a in range(3)], 1); d = np.linalg.det(J); ok = d > 1e-4; J[~ok] = np.eye(3); N = np.linalg.solve(J, N[..., None])[..., 0]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    q = (F(c) - V(0, Y0, Z0)) / SIZE; me.vertices.foreach_set("co", q.ravel()); me.update()
    if N is not None: me.normals_split_custom_set_from_vertices(N.tolist())
def P(x, y, d): return ((x - 603) * U, d, (1075 - y) * U)
X0 = (589 - 603) * U
def stroke(D, pts, w, h, mode="r", sharp=1.6):
    """press a stroke into the height sheet D[z,x] (metres); w half-width in u; round ridge that runs out at both ends; ridges combine by max so the valleys between stay crisp"""
    q = spline(np.asarray(pts, float), 8); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .2]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s /= s[-1]; lo = np.floor(q.min(0) - w * 1.3 - 2).astype(int); hi = np.ceil(q.max(0) + w * 1.3 + 2).astype(int); lo = np.maximum(lo, (OX, OY)); hi = np.minimum(hi, (OX + D.shape[1] - 1, OY + D.shape[0] - 1)); xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); best = np.full(xs.shape, 1e9); T = np.zeros(xs.shape)
    for i in range(len(q) - 1):
        a, b = q[i], q[i + 1]; ab = b - a; t = np.clip(((xs - a[0]) * ab[0] + (ys - a[1]) * ab[1]) / max(ab @ ab, 1e-9), 0, 1); d = np.hypot(xs - a[0] - ab[0] * t, ys - a[1] - ab[1] * t); m = d < best; best[m] = d[m]; T[m] = (s[i] + (s[i + 1] - s[i]) * t)[m]
    end = np.clip(np.minimum(T, 1 - T) / .16, 0, 1) ** .6 * .85 + .15; u = best / (w * (.55 + .45 * end)); v = h * end * np.clip(1 - u ** sharp, 0, 1) ** 1.05; r = (slice(lo[1] - OY, hi[1] - OY + 1), slice(lo[0] - OX, hi[0] - OX + 1))
    if mode == "r": D[r] = np.maximum(D[r], np.where(v > 0, v + np.minimum(D[r], 0) * 0, -9))
    else: D[r] = D[r] - v
OX, OY = 200, 440; GAIN = 1.2
def BACK(px, py): return 589 - (px - 950) / 2.05, 497 + (py - 660) / 3.6                                                                                                                   # seen from Low's door
def sheet(M, L): return [(w, h, [M(*p) for p in P]) for w, h, P in L]
# The folds as they are seen in the walk of February 2021, second 248: (half width, height or depth in drawing metres, points in the pixels of the 4K frame without lens
# distortion), read off by eye. SEEN is its camera (x, y, z in metres as in B, yaw, pitch, field of view, roll), which fits fourteen measured points to six pixels.
SEEN = (.185, -4.0147, .2287, 90.7148, 22.8142, 37.4983, 1.0468)
def seen(p):
    p = np.asarray(p, float) - SEEN[:3]; a, b, q = np.radians(SEEN[3:5] + (-SEEN[6],)); f = V(math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)); R = V(math.sin(a), -math.cos(a), 0); U_ = np.cross(R, f); R, U_ = R * math.cos(q) + U_ * math.sin(q), U_ * math.cos(q) - R * math.sin(q); k = 1080 / math.tan(math.radians(SEEN[5] / 2)) / (p @ f); return np.stack([1920 + k * (p @ R), 1080 - k * (p @ U_)], 1)
RIDGES = [
    # viewer's left: the mantle over the arm of the throne, its hem running down as a thin bright edge, one long loop
    (5, .020, [(1605, 1545), (1545, 1575), (1520, 1640), (1525, 1710), (1545, 1790), (1575, 1880), (1597, 1950), (1603, 2050), (1603, 2150)]), (32, .040, [(1590, 1570), (1585, 1680), (1595, 1800), (1615, 1900), (1622, 2000), (1625, 2110)]), (6, .030, [(1545, 1560), (1505, 1600), (1482, 1690), (1478, 1760), (1492, 1797), (1508, 1790), (1513, 1740), (1512, 1660), (1525, 1600)]),
    (17, .040, [(1470, 1640), (1455, 1720), (1450, 1850), (1458, 2000), (1470, 2150)]), (12, .028, [(1545, 1800), (1540, 1900), (1545, 2000), (1570, 2080), (1560, 2150)]), (9, .022, [(1480, 1810), (1472, 1900), (1478, 2050), (1490, 2150)]), (10, .030, [(1430, 1880), (1412, 1960), (1395, 2050)]),
    # the leg on the viewer's left, the cloth sweeping round the shin; the fold that hangs between the knees and splits like a Y
    (38, .036, [(1775, 1480), (1760, 1600), (1745, 1700), (1740, 1800), (1755, 1950), (1765, 2000)]), (6, .024, [(1815, 1510), (1830, 1560), (1832, 1650), (1830, 1750)]), (8, .014, [(1778, 1500), (1778, 1600), (1755, 1700)]), (9, .026, [(1650, 1590), (1690, 1540), (1730, 1500)]), (14, .032, [(1660, 1700), (1655, 1780), (1675, 1880), (1710, 1950), (1750, 1995)]), (5, .010, [(1680, 1760), (1690, 1860), (1730, 1960)]), (4, .008, [(1700, 1740), (1712, 1840), (1745, 1950)]), (5, .010, [(1712, 1580), (1705, 1660), (1715, 1720)]),
    (7, .036, [(1860, 1500), (1862, 1600), (1868, 1680), (1850, 1740), (1838, 1760)]), (10, .046, [(1836, 1740), (1828, 1850), (1815, 1930), (1790, 2010), (1770, 2080), (1755, 2110)]), (8, .032, [(1690, 1930), (1660, 1970), (1640, 2050), (1650, 2110)]), (15, .034, [(1660, 2040), (1700, 2030), (1712, 2050), (1700, 2110)]),
    # the other leg, straight down to the foot
    (30, .030, [(1910, 1490), (1905, 1700), (1900, 1850), (1885, 1950), (1865, 2040)]), (8, .024, [(1930, 1540), (1935, 1650), (1940, 1760), (1948, 1860), (1946, 1915), (1950, 1945), (1925, 1985), (1885, 2015), (1850, 2045)]), (5, .010, [(1890, 1520), (1885, 1650), (1882, 1800), (1870, 1920)]), (4, .008, [(1912, 1560), (1914, 1700), (1922, 1840)]), (11, .036, [(1985, 1540), (2005, 1620), (2020, 1720), (2030, 1820), (2035, 1920), (2030, 1965)]), (8, .026, [(1975, 1560), (1990, 1700), (1995, 1850), (2000, 1980), (2008, 2080), (2020, 2120), (2070, 2138)]),
    (12, .032, [(2010, 1510), (2060, 1560), (2100, 1590)]), (13, .024, [(2030, 1560), (2070, 1620), (2095, 1680), (2097, 1720), (2075, 1760), (2050, 1830)]), (5, .022, [(1840, 2062), (1880, 2050), (1920, 2040), (1932, 2028)]), (5, .024, [(1840, 2110), (1875, 2075), (1910, 2065), (1950, 2070), (1962, 2095)]), (5, .022, [(1845, 2125), (1890, 2095), (1940, 2095), (1980, 2110), (2010, 2130)]),
    # viewer's right: the mantle spread like a bell, and the gown under it
    (38, .034, [(2130, 1530), (2165, 1650), (2190, 1760), (2195, 1880), (2185, 1990)]), (8, .034, [(2110, 1560), (2130, 1640), (2145, 1700), (2130, 1780), (2118, 1805)]), (9, .030, [(2155, 1700), (2152, 1740), (2140, 1790), (2145, 1850), (2130, 1920), (2120, 1990), (2105, 2035)]), (13, .030, [(2200, 1620), (2220, 1700), (2245, 1770), (2262, 1850), (2285, 1930), (2315, 1995)]), (5, .024, [(2105, 2040), (2140, 2022), (2200, 2005), (2250, 2015), (2300, 2012), (2335, 1998)]),
    (14, .034, [(2150, 2060), (2190, 2075), (2215, 2120), (2235, 2150)]), (6, .034, [(2105, 2090), (2150, 2110), (2200, 2135)]), (14, .030, [(2255, 2060), (2270, 2110), (2290, 2150)]),
    # breast: the two bands of the mantle with fine folds beside them, the clasp in the middle
    (6, .030, [(1778, 1200), (1760, 1235), (1742, 1290), (1737, 1350), (1730, 1405)]), (5, .018, [(1695, 1230), (1680, 1290), (1670, 1350), (1655, 1405)]), (4, .015, [(1712, 1235), (1698, 1300), (1685, 1360), (1668, 1408)]), (6, .015, [(1725, 1290), (1712, 1350), (1700, 1405)]), (6, .030, [(1910, 1198), (1932, 1240), (1945, 1290), (1952, 1350), (1960, 1400)]), (6, .020, [(1980, 1215), (1995, 1270), (2010, 1340), (2030, 1400)]), (5, .020, [(1995, 1205), (2015, 1260), (2035, 1330), (2055, 1410)]), (6, .015, [(1965, 1230), (1985, 1300), (1995, 1380)]), (5, .014, [(1815, 1226), (1850, 1214), (1890, 1224)]), (5, .010, [(1800, 1245), (1850, 1234), (1905, 1246)]), (4, .018, [(1845, 1240), (1835, 1290), (1838, 1340)]), (4, .016, [(1862, 1240), (1872, 1290), (1868, 1350)]),
    # sleeves: wide, gathered at the shoulder, the opening rolled back
    (8, .038, [(1500, 1235), (1560, 1235), (1605, 1262), (1640, 1300), (1655, 1340)]), (6, .030, [(1515, 1245), (1535, 1275), (1545, 1310), (1550, 1350), (1555, 1400), (1570, 1430)]), (6, .032, [(1560, 1400), (1575, 1432), (1605, 1425), (1630, 1395), (1632, 1370), (1600, 1350), (1570, 1345)]), (21, .030, [(1590, 1275), (1605, 1320), (1610, 1345)]), (10, .022, [(1600, 1225), (1650, 1205), (1700, 1200)]), (8, .032, [(1705, 1205), (1685, 1240), (1670, 1290), (1660, 1312)]),
    (10, .020, [(1985, 1200), (2050, 1210), (2120, 1215)]), (9, .034, [(2200, 1225), (2165, 1225), (2140, 1245), (2125, 1290), (2115, 1350), (2120, 1400)]), (10, .032, [(2195, 1240), (2175, 1290), (2160, 1350), (2165, 1410)]), (8, .024, [(2075, 1290), (2065, 1350), (2075, 1410)]), (6, .022, [(2100, 1240), (2085, 1290), (2090, 1360), (2105, 1400)]), (6, .020, [(2010, 1215), (2030, 1270), (2050, 1290)])]
VALLEYS = [(7, .050, [(1500, 1620), (1492, 1700), (1490, 1760)]), (6, .034, [(1520, 1750), (1515, 1850), (1505, 1950)]), (5, .030, [(1585, 1900), (1580, 1980)]), (7, .036, [(1800, 1800), (1790, 1900), (1775, 1990)]), (8, .050, [(1730, 2000), (1725, 2100)]), (7, .030, [(1965, 1600), (1980, 1750), (1985, 1900)]), (3, .010, [(2155, 1905), (2200, 1901), (2240, 1905)]), (3, .010, [(2150, 1935), (2190, 1938), (2230, 1937)]), (3, .008, [(2158, 1920), (2210, 1919)]), (5, .034, [(2125, 1600), (2140, 1680), (2125, 1760)]),
    (4, .034, [(1770, 1225), (1752, 1290), (1747, 1350), (1742, 1400)]), (4, .034, [(1922, 1230), (1936, 1320), (1945, 1400)]), (4, .020, [(1845, 1245), (1865, 1232), (1885, 1228)]), (6, .034, [(2142, 1300), (2137, 1380)])]
CUTS = [(9, .12, [(1640, 1580), (1645, 1700), (1652, 1800), (1650, 1950), (1640, 2100)]), (6, .10, [(1845, 1530), (1842, 1640), (1842, 1720)]), (8, .11, [(1862, 1800), (1847, 1900), (1822, 2000), (1800, 2060)]), (13, .12, [(2060, 1800), (2075, 1900), (2080, 2050)]), (7, .11, [(2100, 1640), (2103, 1750), (2093, 1900), (2095, 1990)]), (11, .07, [(1962, 2010), (1977, 2050), (1990, 2100)]), (6, .06, [(1650, 1345), (1648, 1400)]), (6, .06, [(2058, 1340), (2055, 1400)])]
PXU = 1.7                                             # pixels of that frame to a unit of the drawing, near the knees
def traced(G):
    """a function from pixels of that frame to units of the drawing: the front of the volume is sampled, put in its final place and looked at through the camera"""
    X, Y = np.meshgrid(np.arange(215., 990, 3), np.arange(470., 1078, 3)); o = np.stack([(X.ravel() - 603) * U, np.full(X.size, -1.15), (1075 - Y.ravel()) * U], 1); h, ok = G.hit(o, (0, 1, 0), 2.); q = seen(seated(shaped(h[ok]))); uv = np.stack([X.ravel(), Y.ravel()], 1)[ok]
    def f(pts):
        out = []
        for p in np.asarray(pts, float): d = ((q - p) ** 2).sum(1); i = np.argsort(d)[:6]; w = 1 / (d[i] + 2.); out.append((uv[i] * w[:, None]).sum(0) / w.sum())
        return out
    return f
REAR = sheet(BACK, [(13, .050, [(770, 690), (690, 668), (600, 700), (510, 770), (420, 920)]), (13, .050, [(1130, 690), (1215, 665), (1310, 710), (1400, 790), (1490, 940)]), (9, .036, [(780, 730), (690, 745), (600, 840), (560, 1010)]), (9, .036, [(1120, 730), (1210, 745), (1300, 840), (1350, 1010)]), (8, .028, [(785, 780), (720, 840), (690, 980)]), (8, .028, [(1115, 780), (1190, 850), (1230, 985)]), (8, .028, [(520, 740), (410, 830), (365, 990)]), (8, .028, [(1410, 750), (1500, 850), (1530, 1000)]), (4, .012, [(955, 700), (957, 770), (955, 835)]), (5, .016, [(700, 1000), (830, 1012), (960, 1015), (1090, 1010), (1200, 995)])])

def lathe_leg(b, x, y, lod):
    """lion monopodium with petal collar, block and flaming lamp"""
    s = (22, 12, 7)[lod]; at = lambda pr, seg=s: b.lathe(pr, seg, (x, y, 0)); z = lambda v: (1075 - v) * U
    b.rect([(-.012, z(800)), (0, z(796)), (0, z(768)), (-.012, z(764))] if lod < 2 else [(0, z(798)), (0, z(764))], .142, .142, (x, y, 0), bottom=True); at([(.10, z(808)), (.125, z(802)), (.122, z(794))])
    at([(.075, z(765)), (.078, z(760)), (.060, z(755)), (.066, z(749)), (.105, z(744)), (.140, z(733)), (.146, z(727)), (.140, z(720)), (.118, z(716)), (.112, z(711)), (.118, z(707)), (.108, z(703)), (.070, z(700)), (.0, z(700))] if lod < 2 else [(.075, z(765)), (.146, z(728)), (.110, z(703)), (.0, z(700))]); n = (9, 6, 3)[lod]
def flame(G, x, y):
    """lamp flame: a fat drop wound with three twisting tongues, the tip curling over"""
    z0 = (1075 - 703) * U; G.ell((x, y, z0 + .030), (.056, .056, .050), .01); G.tube([(x, y, z0 + .03), (x, y, z0 + .075), (x + .012, y, z0 + .115)], [.052, .038, .018], .02)
    for i in range(4):
        P_ = []; r_ = []
        for t in np.linspace(0, 1, 12): a = i * PI / 2 + t * 4.2; q = .048 * (1 - t) ** .8 * (1 + .5 * t); P_.append((x + q * math.cos(a) + .020 * t * t, y + q * math.sin(a), z0 + .008 + t * .138)); r_.append(.021 * (1 - t) ** .7 + .005)
        G.tube(P_, r_, .005, sp=3)
    G.tube([(x + .016, y, z0 + .130), (x + .030, y - .004, z0 + .152), (x + .026, y - .012, z0 + .170)], [.014, .010, .004], .012, sp=4)
def throne_grid(G):
    for s in (1, -1):
        x = .925 * s; y = -.60; z = lambda v: (1075 - v) * U; G.tube([(x, y, z(855)), (x, y, z(905)), (x, y + .015, z(965)), (x, y + .02, z(1018)), (x, y + .0, z(1045))], [.118, .112, .090, .074, .080], .03, sp=4); G.tube([(x, y - .02, z(870)), (x, y - .035, z(940)), (x, y - .005, z(1015))], [.07, .05, .03], .03, sp=4); G.tube([(x, y + .07, z(900)), (x, y + .09, z(980)), (x, y + .08, z(1030))], [.05, .035, .03], .04)
        for i in range(4):                                                                                                                                             # calyx of broad petals, notched in front
            R_ = rot((0, 0, 1), 90 * i); [G.box(V(x, y, z(845)) + R_ @ V(e * .0600, -.086, 0), (.0592, .040, .098), .020, .004, R=R_) for e in (1, -1)]
        G.ell((x, y, z(812)), (.118, .118, .05), .01); G.ell((x, y + .01, z(1050)), (.108, .110, .070), .03); G.tube([(x, y + .02, z(1058)), (x, y + .10, z(1062))], [.07, .05], .03)
        for dx, dy in ((-.087, -.095), (-.030, -.135), (.030, -.135), (.087, -.095)): p = V(x + dx, y + dy, 0); G.tube([p + V(-dx * .25, .085, .100), p + V(0, .020, .098), p + V(dx * .05, -.030, .052)], [.034, .037, .031], .004, sp=4); G.tube([p + V(dx * .05, -.050, .058), p + V(dx * .08, -.078, .030), p + V(dx * .08, -.084, .010)], [.015, .010, .004], .004, sp=3)
        for dx in (-.058, 0, .058): G.tube([(x + dx, y - .03, .140), (x + dx * 1.05, y - .11, .110), (x + dx * 1.1, y - .19, .02)], [.006, .010, .013], .006, cut=True, sp=3)
def body(G):
    """volumes: lap, legs, torso, sleeves, mantle"""
    t = lambda pts, r, k=.06, **q: G.tube([P(*p) for p in pts], r, k, **q)
    G.ell((X0, .14, 1.05), (.46, .36, .30), .1); G.box((0, .10, .45), (.62, .42, .52), .12, .08)
    t([(545, 715, .10), (562, 700, -.60)], [.20, .152], .10); t([(655, 715, .10), (653, 698, -.64)], [.20, .156], .10)
    t([(562, 700, -.60), (532, 830, -.665), (516, 950, -.66), (512, 1000, -.66)], [.150, .132, .085, .10], .08, sp=4); t([(653, 698, -.64), (654, 830, -.70), (648, 940, -.72), (645, 1005, -.74)], [.154, .140, .135, .15], .08, sp=4)
    t([(600, 760, -.42), (600, 900, -.50), (600, 1010, -.56)], [.20, .24, .27], .10, flat=((1, 0, 0), 1.5)); t([(655, 975, -.78), (645, 985, -.86)], [.12, .085], .08, flat=((1, 0, 0), 1.6)); t([(505, 960, -.68), (500, 1000, -.76)], [.075, .065], .05)
    t([(430, 716, -.40), (428, 800, -.49), (424, 900, -.51), (420, 1000, -.52), (418, 1062, -.54)], [.10, .125, .125, .125, .12], .07, sp=3); t([(372, 745, -.22), (366, 830, -.36), (364, 930, -.40), (366, 1050, -.42)], [.075, .105, .105, .115], .07, sp=3); t([(430, 712, -.36), (500, 700, -.36)], [.11, .16], .08); t([(404, 722, -.32), (398, 800, -.455), (392, 900, -.49), (390, 1064, -.51)], [.085, .105, .110, .115], .05, sp=12, flat=((1, 0, 0), 1.75)); t([(342, 870, -.38), (330, 930, -.42), (314, 974, -.44)], [.06, .050, .022], .03, sp=3); t([(340, 960, -.40), (338, 1000, -.42)], [.05, .03], .03)
    t([(735, 705, -.38), (730, 800, -.52), (726, 900, -.55), (724, 1000, -.57)], [.13, .115, .10, .10], .06, sp=3); t([(764, 706, -.34), (792, 780, -.475), (820, 870, -.555), (832, 990, -.62)], [.052, .070, .080, .084], .04, sp=16, flat=((1, 0, 0), 2.75)); t([(800, 730, -.20), (835, 800, -.32), (856, 880, -.40), (872, 935, -.43), (884, 962, -.44)], [.08, .10, .105, .085, .05], .06, sp=3); t([(752, 900, -.50), (756, 984, -.60)], [.05, .06], .05)
    G.box(P(836, 1030, -.50), (.36, .40, .1500), .0, .010, R=rot((0, 1, 0), 5), cut=True); t([(806, 985, -.36), (838, 1030, -.42), (868, 1076, -.45)], [.075, .070, .075], .05, sp=3); t([(850, 975, -.34), (872, 1030, -.38), (886, 1076, -.40)], [.06, .055, .06], .035, sp=3); t([(775, 990, -.33), (782, 1030, -.38), (776, 1076, -.40)], [.075, .075, .085], .05, sp=3); t([(756, 1000, -.40), (788, 1016, -.47), (820, 1034, -.49), (836, 1060, -.47), (820, 1076, -.44)], [.022, .030, .034, .030, .022], .030, sp=4)
    t([(838, 975, -.50), (850, 1020, -.52), (864, 1070, -.53)], [.05, .05, .05], .035, sp=3)
    for sx in (1, -1): G.tube([(sx * .62, .05, 1.0), (sx * .68, .02, .5), (sx * .70, .0, .06)], [.12, .16, .18], .08, flat=((0, 1, 0), 2.2))                                             # cloth down the chair sides
    G.tube([(X0, .12, 1.15), (X0, .08, 1.45), (X0, .09, 1.66)], [.27, .245, .25], .10, flat=((1, 0, 0), 1.25)); G.tube([(X0, .115, 1.56), (X0 + .002, .095, 1.72), (X0 + .004, .070, 1.925)], [.112, .098, .096], .035, sp=3); [G.tube([(X0 + s * .035, .115, 1.74), (X0 + s * .10, .12, 1.655), (X0 + s * .24, .12, 1.600)], [.060, .070, .075], .06, sp=3) for s in (1, -1)]; G.tube([(X0 - .055, -.060, 1.655), (X0 - .02, -.030, 1.72), (X0 - .070, .030, 1.86)], [.010, .013, .008], .03, sp=3); G.tube([(X0 + .055, -.060, 1.655), (X0 + .02, -.030, 1.72), (X0 + .070, .030, 1.86)], [.010, .013, .008], .03, sp=3)
    for bx in (549, 629): G.ell(P(bx, 549, -.125), (.108, .105, .115), .07)
    t([(478, 548, .08), (589, 548, .11), (700, 548, .08)], [.128, .135, .128], .10); t([(500, 515, -.02), (497, 570, -.09), (490, 625, -.12)], [.08, .075, .08], .05, flat=((1, 0, 0), 1.5)); t([(678, 515, -.02), (684, 570, -.09), (692, 625, -.12)], [.08, .075, .08], .05, flat=((1, 0, 0), 1.5))
    t([(480, 540, .06), (415, 548, .01), (366, 541, -.02)], [.145, .15, .118], .08); t([(698, 540, .06), (770, 548, .01), (816, 546, -.02)], [.145, .15, .118], .08)
    t([(436, 560, .0), (422, 610, -.05), (420, 646, -.05)], [.13, .115, .06], .06, flat=((1, 0, 0), 1.15)); t([(755, 560, .0), (775, 610, -.04), (784, 645, -.04)], [.13, .105, .05], .06); t([(470, 600, .0), (450, 680, -.10), (425, 700, -.25)], [.13, .12, .09], .07); t([(708, 600, .0), (725, 680, -.10), (750, 700, -.25)], [.13, .12, .09], .07)
    G.tube([(X0, .17, 1.64), (X0, .26, 1.38), (X0, .27, 1.0)], [.13, .20, .27], .10, flat=((1, 0, 0), 1.7))
    for s in (1, -1):                                                                          # the wide sleeves are thrown back over the chair and hang down behind it like sacks
        C = spline([(s * .34, .22, 1.60), (s * .52, .38, 1.625), (s * .70, .54, 1.565), (s * .80, .60, 1.44), (s * .76, .62, 1.34)], 5); rr = np.interp(np.linspace(0, 1, len(C)), (0, .25, .55, .8, 1), (.12, .165, .195, .185, .11)); G.tube(C, rr, .08, sp=0); G.tube([(s * .44, .42, 1.60), (s * .52, .66, 1.46), (s * .50, .68, 1.34)], [.14, .14, .10], .10, sp=3); G.tube([(s * .74, .12, 1.60), (s * .83, .26, 1.52), (s * .85, .40, 1.42)], [.12, .14, .12], .08, sp=3)
        Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); A1 = np.cross(Tn, V(0, 1, .4)); A1 /= np.linalg.norm(A1, axis=1, keepdims=True); A2 = np.cross(Tn, A1); rs = np.random.RandomState(31 if s > 0 else 32); n = len(C); tt = np.linspace(0, 1, n)
        for j in range(11):                                                                    # gathers running from the shoulder clasp round the sack
            ph = 2 * PI * (j + rs.uniform(-.3, .3)) / 11 + .5 * np.sin(tt * rs.uniform(2, 5) + j) * tt; k0 = rs.randint(0, n // 3); q = C + (A1 * np.cos(ph)[:, None] + A2 * np.sin(ph)[:, None]) * (rr * 1.06)[:, None]; G.tube(q[k0:], rs.uniform(.034, .056) * np.sin(np.linspace(.35, PI - .15, n - k0)) ** .7, .016, sp=0)
    for x in np.linspace(-.42, .42, 9): G.tube([(x * .9, .28, 1.64 - .10 * abs(x)), (x, .52, 1.555), (x * 1.05, .70, 1.505), (x * 1.08, .750, 1.40), (x * 1.08, .745, 1.30)], [.10, .11, .095, .075, .065], .06, sp=3)          # the gown closes over the rim of the back rest
    t([(352, 548, -.03), (326, 552, -.04)], [.098, .11], .015, cut=True); t([(826, 550, -.03), (850, 555, -.04)], [.092, .105], .015, cut=True)
def drape(G):
    """strokes -> undercuts (3-D tubes along the visible surface) and relief on forward-facing cloth; soft procedural folds on the sides and back"""
    T_ = traced(G); seen_ = lambda L: [(w / PXU, h, T_(p)) for w, h, p in L]
    for r, dep, pts in seen_(CUTS):
        q = spline(np.asarray(pts, float), 6); o = np.stack([(q[:, 0] - 603) * U, np.full(len(q), -1.15), (1075 - q[:, 1]) * U], 1); h, ok = G.hit(o, (0, 1, 0), 2.); h = h[ok]; y = h[:, 1]; y = np.sort(np.stack([np.roll(np.pad(y, 4, "edge"), j) for j in range(-4, 5)]), 0)[4][4:-4]; y = np.convolve(np.pad(y, 6, "edge"), np.ones(13) / 13, "valid"); h[:, 1] = y; n = len(h); e = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .22), 0, 1) ** .7; rr = r * U * (.35 + .65 * e)
        for f in (0, .5, 1.): G.tube(h + V(0, 1, 0) * (dep * f * (.3 + .7 * e))[:, None], rr * (1 - .25 * f), .026, cut=True)
    D = np.full((640, 760), 0., np.float32); R = np.full_like(D, 0)
    rs = np.random.RandomState(2)
    for w, h, p in seen_(RIDGES):
        stroke(R, p, w, h * GAIN, sharp=1.8 if w > 12 else 1.55); q = np.asarray(p, float); ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        if ln > 90 and w > 11:                                                                       # a crease or two in the broad planes
            for _ in range(2): i = rs.randint(0, len(q) - 2); stroke(D, q[i:i + 3] + rs.uniform(-.6, .6) * w * V(1, 0) + rs.uniform(-6, 6, (len(q[i:i + 3]), 2)), rs.uniform(3, 5), .007, "v")
    for _ in range(26): x, y = rs.uniform(541, 640), rs.uniform(512, 560); stroke(R, [(x, y), (x + rs.uniform(-5, 5), y + 25), (x + rs.uniform(-8, 8), y + rs.uniform(45, 70))], rs.uniform(2.5, 4.5), rs.uniform(.010, .020))     # the thin gown crinkles over the breast
    for x in np.linspace(549, 632, 15): x = x + rs.uniform(-3, 3); stroke(R, [(x, 556), (x + rs.uniform(-3, 3), 590), (x + rs.uniform(-4, 4), 640)], rs.uniform(2., 3.4), rs.uniform(.014, .026))          # and hangs in fine pleats under it
    for w, h, p in seen_(VALLEYS): stroke(D, p, w, h, "v")
    D = D + R
    for _ in range(3): pad = np.pad(D, 1, "edge"); D = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + 4 * D) / 8
    xs = G.lo[0] + G.h * np.arange(G.n[0]); zs = G.lo[2] + G.h * np.arange(G.n[2]); u = xs / U + 603 - OX; v = 1075 - zs / U - OY; iu = np.clip(u, 0, D.shape[1] - 1.01); iv = np.clip(v, 0, D.shape[0] - 1.01); a, b = iu.astype(int), iv.astype(int); fa, fb = (iu - a)[:, None], (iv - b)[None]; pick = lambda D: (D[b][:, a].T * (1 - fa) * (1 - fb) + D[b][:, a + 1].T * fa * (1 - fb) + D[b + 1][:, a].T * (1 - fa) * fb + D[b + 1][:, a + 1].T * fa * fb) * ((u >= 0) & (u < D.shape[1]))[:, None] * ((v >= 0) & (v < D.shape[0]))[None]
    S = pick(D); E = np.zeros_like(D); [stroke(E, p, w, h * 1.7, sharp=1.6) for w, h, p in REAR]
    for _ in range(46): x, y = rs.uniform(490, 700), rs.uniform(586, 632); stroke(E, [(x, y), (x + rs.uniform(-4, 4), y + rs.uniform(8, 16))], rs.uniform(2.5, 4.5), rs.uniform(.008, .016))
    for _ in range(3): pad = np.pad(E, 1, "edge"); E = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + 4 * E) / 8
    back = pick(E)
    ys = G.lo[1] + G.h * np.arange(G.n[1]); f = G.f; gy = np.zeros_like(f); gy[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2 * G.h); front = np.clip(-gy * 1.9 - .45, 0, 1); near = np.abs(f) < .12; f -= np.where(near, front * S[:, None, :].astype(np.float32), 0)
    Y, Z = np.meshgrid(ys, zs, indexing="ij"); side = .030 * (np.abs(np.sin(PI * (Y / .17 + .35 * np.sin(Z * 3.1) + .25 * Z))) ** .7 - .5) + .012 * np.abs(np.sin(PI * (Y / .075 + .6 * np.sin(Z * 4.3)))); gx = np.zeros_like(f); gx[1:-1] = (f[2:] - f[:-2]) / (2 * G.h)
    lowz = np.clip((1.45 - zs) / .2, 0, 1)[None, None]; f -= np.where(near, np.clip(np.abs(gx) * 1.5 - .5, 0, 1) * (1 - front) * side[None].astype(np.float32) * np.clip((ys + .12) / .2, 0, 1)[None, :, None].astype(np.float32) * lowz + np.clip(gy * 1.5 - .4, 0, 1) * back[:, None].astype(np.float32), 0)

HK = .36; HT = V((588 - 603) * U, .050, 1.955); HR = rot((1, 0, 0), -4)
HAIR = A([  # guide curves of the left half, from the parting over the temple and the ear to the back; first the line round the face, last the one over the crown
    [(.004, -.335, .862), (.110, -.338, .802), (.222, -.270, .680), (.305, -.140, .560), (.332, .010, .455), (.292, .170, .375), (.160, .300, .345), (.010, .340, .350)],
    [(.004, -.290, .945), (.140, -.280, .900), (.285, -.180, .780), (.372, -.030, .640), (.378, .120, .510), (.305, .275, .425), (.160, .385, .400), (.010, .420, .405)],
    [(.004, -.165, 1.020), (.170, -.140, .985), (.325, -.020, .865), (.385, .110, .710), (.350, .255, .585), (.250, .370, .500), (.130, .445, .470), (.010, .465, .470)],
    [(.004, -.010, 1.058), (.150, .010, 1.030), (.270, .100, .940), (.315, .220, .805), (.255, .345, .690), (.165, .425, .610), (.080, .465, .575), (.010, .480, .570)]])
def hair_path(u, n=30):
    v = np.clip(u, 0, 1) * 3; i = min(int(v), 2); g = lerp(HAIR[i], HAIR[i + 1], v - i); return spline(g, max(2, n // 7))
def headgear(G):
    """hair parted in the middle, combed back in broad waves over the tips of the ears, rolled up at the nape, a knot high at the back"""
    G.local(HR, HT, HK); rs = np.random.RandomState(4); cen = L((0, .08, .62)); G.ell((0, .10, .70), (.345, .375, .335), .03); G.ell((0, .27, .50), (.250, .17, .14), .05)
    for s in (1, -1):
        n = 21
        for j in range(n):
            u = (j + rs.uniform(-.35, .35)) / (n - 1); q = hair_path(u); m = len(q); t = np.linspace(0, 1, m); O = q - cen; O /= np.linalg.norm(O, axis=1, keepdims=True); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, O); amp = np.clip(t / .12, 0, 1) * np.clip((1 - t) / .15, 0, 1)
            ph = 2 * PI * (t * 3.1 + .7 * u) + .6 * (s > 0); q = q + W * (.024 * amp * np.sin(ph))[:, None] + O * (.017 * amp * np.cos(ph + 1.0) + rs.uniform(-.014, .014) + .004)[:, None]
            r = rs.uniform(.024, .042) * (.50 + .60 * np.sin(PI * np.clip(.12 + .80 * t, 0, 1)) ** .6); G.tube(q * V(s, 1, 1), r, .006)
            for _ in range(2):                                         # looser strands riding on the lock
                k0 = rs.randint(0, m // 2); k1 = min(m, k0 + rs.randint(m // 4, m // 2 + 2)); d = rs.uniform(-.8, .8); e = O * (r * (1 - .25 * d * d))[:, None] + W * (d * r)[:, None]; z = np.sin(np.linspace(0, PI, k1 - k0)) ** .5; G.tube((q + e * .92)[k0:k1] * V(s, 1, 1), .003 + rs.uniform(.007, .012) * z, .005)
    for i in range(16):                                                # the back of the head: waves gathered up to the knot
        x = lerp(-.30, .30, i / 15) + rs.uniform(-.01, .01); q = spline([(x * .98, .36 - .6 * abs(x) ** 1.6, .50), (x * 1.0, .478 - 1.1 * x * x, .64 + .02 * rs.randn()), (x * .66, .487 - .5 * x * x, .77), (x * .30, .45, .87)], 5); G.tube(q + V(0, .010, 0) * np.sin(np.arange(len(q)) * .9 + i * .8)[:, None], rs.uniform(.020, .034), .007)
    for f, z, r in ((1.0, .345, .030), (1.09, .375, .040), (1.05, .425, .034)):                                      # the roll at the nape
        a = np.linspace(.12, PI - .12, 15); G.tube(np.stack([.262 * f * np.cos(a), .150 + .225 * f * np.sin(a) ** .8, z + .016 * np.sin(a * 6 + 9 * f)], 1), r * (1 + .18 * np.sin(a * 5 + 4 * f)), .008)
    G.ell((0, .365, .905), (.160, .130, .110), .02)                    # the knot: a coil laid flat
    for j, (rx, y, z, r) in enumerate(((.150, .345, .890, .046), (.115, .430, .900, .044), (.055, .480, .915, .042))):
        a = np.linspace(0, 2 * PI, 17); G.tube(np.stack([rx * np.cos(a), y + .02 * np.sin(a * 2 + j), z + rx * .72 * np.sin(a)], 1), r * (1 + .16 * np.sin(3 * a + j)), .008)
    G.world()
def alma_head(G):
    """a broad quiet classical face: straight nose out of the forehead, deep-set eyes under level brows, full mouth, strong round chin"""
    head(G, HR, HT, HK, fem=.9, eyes=1, ears=True, es=1.0, mw=1.04, bl=.010, deep=.016, jaw=.84); G.local(HR, HT, HK)
    for s in (1, -1):
        G.ell((s * .125, -.150, .345), (.125, .155, .150), .08); G.ell((s * .068, -.235, .255), (.075, .075, .080), .06)                                             # full cheeks, no furrow beside the mouth
        G.tube([(s * .040, -.350, .572), (s * .105, -.353, .580), (s * .185, -.306, .572), (s * .242, -.205, .532)], [.012, .020, .021, .015], .030, sp=3); G.ell((s * .058, -.322, .520), (.022, .03, .04), .03)
        G.tube([(s * .070, -.302, .507), (s * .098, -.320, .529), (s * .135, -.321, .535), (s * .170, -.296, .522), (s * .194, -.262, .496)], [.005, .0075, .0085, .0075, .004], .006, sp=3)       # heavy upper lid
    G.tube([(0, -.350, .600), (0, -.376, .525), (0, -.413, .445), (0, -.449, .365)], [.022, .0185, .0195, .024], .014, sp=3)
    G.tube([(-.060, -.345, .184), (0, -.366, .180), (.060, -.345, .184)], [.012, .022, .012], .020, sp=3); G.ell((0, -.300, .130), (.075, .050, .060), .06)
    headgear(G)
def leaf(b, p, d, n, l, w, lod):
    """laurel leaf: pointed ellipse folded along the midrib, slightly recurved"""
    d = unit(d); n = unit(L(n) - d * (L(n) @ d)); s = np.cross(d, n); t = np.linspace(0, 1, (6, 4, 3)[lod]); wd = w * np.sin(np.clip(.06 + .90 * t ** 1.15, 0, 1) * PI) ** .65 * .5; wd[-1] = .0008; c = [L(p) + d * l * q + n * l * .16 * math.sin(q * PI * .9) for q in t]; b.grid(A([[m + s * k + n * k * .30, m + n * .0045, m - s * k + n * k * .30, m - n * .0045] for m, k in zip(c, wd)]), cv=True)
def wreath(b, lod):
    """two laurel sprays fastened over the ears: they stand out from the hair, arch over the crown and stay a hand's breadth apart; long blunt leaves, the sky between them"""
    for s in (1, -1):
        T = lambda p: HR @ (L(p) * HK) + HT; C = spline([T((s * .335, .17, .54)), T((s * .385, .145, .68)), T((s * .395, .120, .82)), T((s * .370, .095, .96)), T((s * .315, .070, 1.08)), T((s * .245, .045, 1.17))], 5); b.tube(C, np.linspace(.008, .004, len(C)), (6, 4, 3)[lod]); rs = np.random.RandomState(5 if s > 0 else 6); cen = T((0, .08, .62)); Tn = np.gradient(C, axis=0); n = len(C)
        for i in range(1, n, (3, 4, 5)[lod]):
            o = unit(C[i] - cen); tg = unit(Tn[i]); end = i >= n - 3; w = 1 - .22 * i / n
            for m, f, l in [(1.05, -.10, .122), (.80, .62, .104), (.05, -.62, .090)][:(3, 2, 1)[lod]]:
                d = tg * .85 + o * (m + rs.uniform(-.15, .15)) * (.25 if end else 1) + V(0, f + rs.uniform(-.15, .15), 0); leaf(b, C[i], d, V(s * .2 * rs.uniform(-1, 1), -1 if f < 0 else 1, .1) + o * .2, l * w * rs.uniform(.88, 1.12), .036, lod)
def sceptre(b, lod):
    g = 1.38; e = B(-.840, .892, 3.031); mid = B(-.821, .989, 2.632); d = unit(mid - e); top = e + d * .118 * 1.22; bot = top + d * ((top[2] - B(0, 0, 1.27)[2]) / -d[2]); L0 = np.linalg.norm(bot - top) / g; R = frame(-d) * g; b.at(R, top); s = (16, 9, 5)[lod]; z = lambda v: (208 - v) * U
    b.lathe([(.0225, -L0), (.0205, z(300)), (.026, z(296)), (.024, z(292)), (.019, z(289)), (.022, z(284)), (.027, z(272)), (.026, z(264)), (.019, z(258)), (.021, z(254)), (.032, z(244)), (.040, z(228)), (.042, z(214)), (.036, z(211)), (.050, z(210)), (.052, z(204)), (.048, z(202)), (.030, z(200)), (.010, z(196))] if lod < 2 else [(.0195, -L0), (.018, z(300)), (.026, z(270)), (.020, z(258)), (.042, z(214)), (.050, z(207)), (.02, z(199))], s, mod=(lambda a, r, q: r * (1 + .09 * np.cos(a * 8) * ((q > z(250)) & (q < z(216))))) if lod == 0 else None)
    k = (8, 6, 4)[lod]
    for i in range(k): a = 2 * PI * i / k; o = V(math.cos(a), math.sin(a), 0); b.tube(spline([o * .049 + V(0, 0, z(204)), o * .066 + V(0, 0, z(194)), o * .055 + V(0, 0, z(186)), o * .010 + V(0, 0, z(187))], (3, 2, 1)[lod]), .0075, (5, 4, 3)[lod]); lod < 2 and b.ball(o * .060 + V(0, 0, z(199)), .010, 6, 3)
    b.ball((0, 0, z(181)), .019, (10, 6, 4)[lod], (6, 4, 2)[lod]); b.box((-.006, -.006, z(177)), (.006, .006, z(170))); b.box((-.015, -.005, z(174.5)), (.015, .005, z(172.5))); b.at(); return mid
def book(b, lod):
    """open book lying on the lap, pages arching from the gutter; cover underneath"""
    n = (14, 7, 3)[lod]; F = B(.004, .575, 1.524); q = B(.004, .92, 1.612) - F; up = unit(np.cross(V(1, 0, 0), q)); hw = .385 / SIZE; t = (np.linspace(0, 1, n + 1) if lod else np.r_[0, .04, .09, .15, .22, .32, .44, .57, .70, .80, .88, .915, .95, .975, 1]); arch = lambda t: np.interp(t, (0, .05, .13, .26, .45, .70, .88, .95, 1), (.050, .098, .126, .136, .128, .112, .094, .040, .014)); m = (5, 2, 1)[lod]
    for s in (1, -1):
        x = t * hw * s; sag = -.030 * t ** 2 * (1 if s > 0 else .4) - .018 * t * (s > 0); top = [[F + V(a, 0, 0) + q * (v / m) + up * (h + g - .006 * (v == 0 or v == m)) for v in range(m + 1)] for a, h, g in zip(x, arch(t), sag)]; bot = [[F + V(a, 0, 0) + q * (v / m) + up * (.004 + g) for v in range(m + 1)] for a, g in zip(x, sag)]; T_, B_ = A(top), A(bot); fl = s < 0; b.grid(T_, flip=fl); w = (11, 3, 1)[lod]
        lay = lambda e0, e1: A([[lerp(a, c, k / w) + (V(0, 0, 0) if k in (0, w) else d * .0050 * (k % 2)) for k in range(w + 1)] for a, c in zip(e0, e1) for d in [V(0, -1, 0)]]); b.grid(lay(B_[:, 0], T_[:, 0]), flip=fl); b.grid(lay(T_[:, -1], B_[:, -1]), flip=fl); b.grid(A([B_[-1], T_[-1]]), flip=not fl)
        cv = [[F + V(a * 1.035, 0, 0) + q * (v * 1.06 - .03) + up * (o + g) for v, o in ((0, -.022), (0, .006), (1, .006), (1, -.022))] for a, g in zip(x, sag)]; b.grid(A(cv), cv=True, flip=not fl); b.ngon(cv[-1], flip=fl)
def furniture(b, lod):
    """throne, curved back rest and footstool, drawn in metres at the places measured (see B)"""
    M = lambda q: (np.asarray(q, float) - V(0, Y0, Z0)) / SIZE
    # the throne is one plain block between the lion posts and the back; it stands on a moulded plate that runs out behind, the sides are nearly upright
    full = [(.215, .385), (.215, .400), (.190, .406), (.190, .414), (.222, .421), (.222, .447), (.205, .456), (.112, .470), (.094, .492), (.076, .545), (.060, .62), (.040, .76), (.020, .94), (.005, 1.08), (.0, 1.14), (.0, 1.168), (.007, 1.184), (.026, 1.200), (.034, 1.206), (.034, 1.262), (.026, 1.274)]
    pr = full if lod == 0 else full[::2] if lod == 1 else [full[0], full[6], full[8], full[14], full[-1]]; R_ = np.stack([M([(s * (.768 + e * .40), y1 if back else .925 - min(e, .05), z) for (e, z) in pr for y1 in (1.50 + e,)]) for s, back in ((1, 0), (1, 1), (-1, 1), (-1, 0))], 1)
    for i in range(4): b.grid(np.stack([R_[:, i], R_[:, (i + 1) % 4]]))
    b.ngon(R_[-1])
    for s in (1, -1): plate(b, s, lod)
    # back rest: a flat curved band whose two ends face the front like slabs, one at each elbow; it stands on short blocks
    n = (24, 12, 6)[lod]; a = np.radians(np.linspace(0, 180, n + 1)); ring = []
    for q, z, k in ((-.052, 1.618, 0), (-.052, 1.990, 1), (-.044, 2.000, 1), (.044, 2.000, 1), (.052, 1.990, 1), (.052, 1.618, 0)): ax, ay = .625 + .040 * k + q, .270 + .030 * k + q; ring.append(M(np.stack([ax * np.cos(a), 1.312 + ay * np.sin(a) + .02 * (np.abs(np.cos(a)) < .999), np.full(n + 1, z)], 1)))
    ring = np.stack(ring, 1); b.grid(ring, cv=True, flip=True); b.ngon(ring[0]); b.ngon(ring[-1], flip=True)
    for t in (12, 50, 90, 130, 168): c = math.radians(t); x, y = .625 * math.cos(c), min(1.312 + .27 * math.sin(c), 1.46); w = .05; lo, hi = M((x - w, y - .035, 1.27)), M((x + w, y + .035, 1.63)); b.box(tuple(lo), tuple(hi), skip="td")
    # footstool: a slab on two scrolled feet
    x0, x1, y0, y1 = -.300, .292, .115, .62; bx = lambda lo, hi, sk="": b.box(tuple(M(lo)), tuple(M(hi)), skip=sk); bx((x0, y0, .476), (x1, y1, .540)); bx((x0 + .012, y0 + .012, .452), (x1 - .012, y1, .476), "t"); bx((x0 + .06, y0 + .050, .385), (x1 - .06, y1, .452), "td")
    if lod < 2: bx((x0 + .07, y0 + .038, .397), (x1 - .07, y0 + .050, .440), "b")
    for u in (x0 + .010, x1 - .078):
        if lod == 2: bx((u, y0 + .01, .385), (u + .068, y0 + .09, .452), "d"); continue
        for z, q, r_ in ((.404, .000, .021), (.436, .012, .015)): b.tube([M((u, y0 + .026 + q, z)), M((u + .068, y0 + .026 + q, z))], r_ / SIZE, 10)
        bx((u, y0 + .03, .385), (u + .068, y0 + .12, .452), "d")
def plate(b, s, lod):
    """moulded plate under the paws of a lion post"""
    c = B(s * .718, 0, 0); h = .098 / SIZE; pr = [(0, .385), (0, .402), (-.012, .408), (-.012, .416), (.004, .422), (.004, .452), (-.008, .462)] if lod < 2 else [(0, .385), (0, .462)]; y = (.625, .90); b.rect([(e / SIZE, (z - Z0) / SIZE) for e, z in pr], h, (y[1] - y[0]) / 2 / SIZE, (c[0], ((y[0] + y[1]) / 2 - Y0) / SIZE, 0))
MH, BH, TALL = .474, 1.24, 1.096     # marble slab, granite block (units of SIZE) and the figure's stretch: head 3.9 m above the landing in second 256 and 4.0 m in the lidar
def pedestal(b, lod):
    """bronze plinth, veined marble slab with faint letters, granite block on a wider step. z=0 is the plinth top. Returns depth below 0"""
    g = mat("GRANITE", BLOCK); mb = mat("MARBLE", MARBLE_TINT); br = mat("BRONZE", FLAT); e = .012; b.mat(br); b.rect([(0, -.105), (0, -.050), (-.010, -.046), (-.010, -.038), (0, -.034), (.0, -.014), (-.008, -.004), (-.02, 0)] if lod < 2 else [(0, -.105), (0, 0)], 1.297, 1.437, (0, .123, 0)); z = -.105
    b.mat(mb); slab(b, 1.364, 1.407, z - MH, z, lod, .183); z -= MH; b.mat(g); m = (.22, .5, 9.)[lod]
    fine(b, 1.477, 1.521, z - BH, z, m, .121); z -= BH; b.ngon([(x, y, z) for x, y in ((-2.03, -1.95), (2.03, -1.95), (2.03, 1.95), (-2.03, 1.95))]); fine(b, 2.03, 1.95, z - .68, z, m); bot = z - .68
    if lod < 2:
        zc = -.105 - MH; b.mat(mat("GRANITE", (90, 110, 100)))
        for s in (1, -1): b.box((s * 1.006 - .008, -1.4012, zc - BH), (s * 1.006 + .008, -1.39, zc), skip="bd")                                                                          # joints of the three blocks, green from the bronze
        b.mat(mat("BRONZE", (112, 118, 116))); [b.text(t, .30, (x, -1.40, zc - .586), .020, 1.10, dims=(w, .196), light=True, res=2) for t, x, w in (("ALMA", -.532, .821), ("MATER", .4985, .895))]
        if lod == 0:
            b.mat(mat("MARBLE", (92, 86, 88)))
            for i, (t, w) in enumerate([("IN MEMORY OF", .82), ("ROBERT GOELET", .95), ("CLASS OF 1860", .82)]): b.text(t, .08, (0, -1.224, -.105 - .10 - .115 * i), .0045, 1.1, dims=(w * .92, .058), light=True, res=2)
    return -bot
MARBLE_TINT = (104, 94, 88); BLOCK = (226, 230, 238)
def fine(b, hx, hy, z0, z1, st, cy=0.):
    """four plain walls and a top cut into small fields, so that the light in the corners is not smeared over the whole face"""
    cs = [(-hx, cy - hy), (hx, cy - hy), (hx, cy + hy), (-hx, cy + hy)]; m = max(1, int(round((z1 - z0) / st)))
    for i in range(4):
        p, q = V(*cs[i]), V(*cs[(i + 1) % 4]); n = max(1, int(round(np.linalg.norm(q - p) / st))); b.grid(A([[V(*lerp(p, q, k / n), zq) for zq in np.linspace(z0, z1, m + 1)] for k in range(n + 1)]))
    n = max(1, int(round(2 * hx / st))); b.grid(A([[V(x, y, z1) for y in np.linspace(cy - hy, cy + hy, n + 1)] for x in np.linspace(-hx, hx, n + 1)]))
def marble(P, N, A):
    """the ground of the breccia (4K film, seconds 240 and 256): dark maroon, green-black and grey, clouded, with a few flesh-coloured lumps"""
    import b_statues as bs
    q = P / SIZE; u = np.where(np.abs(N[:, 1]) > np.abs(N[:, 0]), q[:, 0], q[:, 1] + 3.7); z = q[:, 2] - q[:, 2].min(); a = np.stack([u * .85 + z * .55, z * 1.5 - u * .45, 0 * u], 1); n = bs.fbm(a, 3.1, 4, 3); k = bs.fbm(a, 4.3, 4, 21); g = bs.fbm(a, 26, 2, 9); w = bs.fbm(a, 9, 3, 33)
    c = bs.mix(bs.rgb(94, 74, 78), bs.rgb(70, 71, 69), (n - .40) * 6); c = bs.mix(c, bs.rgb(134, 130, 131), np.clip((k - .53) * 7, 0, .7)); c = bs.mix(c, bs.rgb(48, 45, 46), np.clip((w - .52) * 7, 0, .8)); f = (N[:, 1] < -.5) & (P[:, 1] < 0)
    for x, y, rx, ry in ((-1.02, .13, .09, .11), (-.16, .05, .11, .045), (.06, .05, .12, .04), (.52, .33, .16, .05), (.80, .38, .15, .06)): c = bs.mix(c, bs.rgb(176, 134, 136) if x < .7 else bs.rgb(140, 134, 142), np.clip(1.6 - 1.6 * np.hypot((u - x) / rx, (z - y) / ry) + (w - .5) * 3, 0, .75) * f)
    return np.clip(c * (.72 + .86 * g[:, None]), 0, 1)
VEINS = [  # the front face in the film: width, points (x from the middle, height; units of SIZE); drawn by eye
    (.019, [(-.145, .47), (-.128, .36), (-.122, .26), (-.100, .14), (-.092, .0)]), (.017, [(-.38, .03), (-.29, .10), (-.23, .16), (-.12, .21)]), (.010, [(-.90, .02), (-.78, .08), (-.60, .09), (-.42, .06), (-.36, .08)]), (.018, [(.25, .01), (.42, .09), (.62, .19), (.78, .28), (.95, .34), (1.03, .45)]), (.012, [(.97, .46), (1.08, .33), (1.20, .20), (1.34, .10)]), (.009, [(.75, .0), (.86, .13), (.93, .25), (1.03, .34)]),
    (.008, [(-1.33, .16), (-1.16, .29), (-.90, .36), (-.66, .43)]), (.009, [(-1.36, .33), (-1.10, .27), (-.90, .20), (-.74, .0)]), (.007, [(-.07, .30), (.12, .36), (.28, .40), (.42, .46)]), (.012, [(-1.05, .46), (-.90, .44), (-.76, .46)]), (.007, [(1.36, .40), (1.18, .30), (1.02, .22), (.90, .10)]), (.006, [(-.60, .45), (-.46, .34), (-.30, .30), (-.13, .33)]), (.006, [(.05, .02), (.14, .16), (.13, .30), (.30, .45)]), (.007, [(-.80, .10), (-.60, .25), (-.44, .40), (-.36, .47)]), (.006, [(.45, .46), (.60, .36), (.80, .30), (.92, .18)])]
def slab(b, hx, hy, z0, z1, lod, cy=0.):
    """the slab under the plinth: a clouded dark breccia in a net of soft white and greenish veins; two or three broad ones, then finer and finer, all branching and wandering"""
    b.rect([(-.004, z0), (-.004, z1 - .008), (-.012, z1)], hx, hy, (0, cy, 0)); H = z1 - z0; rs = np.random.RandomState(41)
    if lod == 2: return
    vm = [mat("MARBLE", c) for c in ((214, 220, 214), (168, 166, 168), (122, 114, 120), (182, 206, 190))]; bs_ = __import__("b_statues"); gm = bs_.mark("MARBLE", 9, marble)
    for f_, (u, o, half) in enumerate([(V(1, 0, 0), V(0, -hy, 0), hx), (V(0, 1, 0), V(hx, 0, 0), hy), (V(-1, 0, 0), V(0, hy, 0), hx), (V(0, -1, 0), V(-hx, 0, 0), hy)]):
        out = unit(o); at = lambda p, e: o + V(0, cy, 0) + u * p[0] + V(0, 0, z0 + p[1]) + out * e; st = (.040, .12)[lod]; n = int(2 * half / st); m = max(3, int(H / st)); b.mat(gm); b.grid(A([[at((x, z), 0) for z in np.linspace(0, H - .008, m + 1)] for x in np.linspace(-half, half, n + 1)])); cnt = [0]
        def vein(P_, w, col, kids):
            P_ = spline(A(P_, float), 9); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; k = max(8, int(L_[-1] / (.022, .07)[lod])); t = np.linspace(0, L_[-1], k); p = np.stack([np.interp(t, L_, P_[:, 0]), np.interp(t, L_, P_[:, 1])], 1); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); nr = np.stack([-d[:, 1], d[:, 0]], 1)
            j = rs.normal(0, 1, k); j = np.convolve(j, (.25, .5, .25), "same") * .011 + np.convolve(rs.normal(0, 1, k), np.ones(7) / 7, "same") * .028; j[0] *= .3; j[-1] *= .3; p = p + nr * j[:, None]; W = w * np.exp(np.convolve(rs.normal(0, .8, k), (.3, .4, .3), "same")) * np.interp(np.arange(k), (0, 2, k - 3, k - 1), (.3, 1, 1, .15)); cnt[0] += 1; e = .0010 + cnt[0] * 4e-6; ok = (np.abs(p[:, 0]) < half - W - .002) & (p[:, 1] > W + .002) & (p[:, 1] < H - W - .010); b.mat(vm[col])
            for i in range(k - 1):
                if ok[i] and ok[i + 1]: b.ngon([at(p[i] - nr[i] * W[i], e), at(p[i + 1] - nr[i + 1] * W[i + 1], e), at(p[i + 1] + nr[i + 1] * W[i + 1], e), at(p[i] + nr[i] * W[i], e)])
            for _ in range(kids):
                i = rs.randint(1, k - 1); a = math.atan2(d[i, 1], d[i, 0]) + rs.choice((-1, 1)) * rs.uniform(.25, .9) + (PI if rs.rand() < .4 else 0); l = rs.uniform(.08, .32); q = p[i] + l * V(math.cos(a), math.sin(a), 0)[:2]; vein([p[i], (p[i] + q) / 2 + rs.normal(0, .015, 2), q], max(w * rs.uniform(.18, .5), .0011), min(col % 3 + rs.randint(0, 2), 2), 1 if kids > 2 and rs.rand() < .6 else 0)
        big = VEINS if f_ == 0 else [(w, [(half / hx * x * (1 if f_ == 2 else -1), z) for x, z in q]) for w, q in VEINS]; big = big[::1 if lod == 0 else 2]
        for w, q in big: vein(q, w * .5, 3 if w > .015 else 0 if w > .008 else 1, (4, 0)[lod])
        for _ in range(int((170, 12)[lod] * half / 1.37)): c = V(rs.uniform(-half, half), rs.uniform(0, H), 0)[:2]; a = rs.choice((-1, 1)) * rs.uniform(.2, 1.1); l = rs.uniform(.10, .45); v = V(math.cos(a), math.sin(a), 0)[:2] * l / 2; vein([c - v, c + rs.normal(0, .02, 2), c + v], rs.uniform(.0007, .0021), rs.choice(3, p=(.5, .35, .15)), (1, 0)[lod])
ARM = {}
def build(parts="all"):
    br = mat("BRONZE", DARK); T = lambda *a: list(a); out = [[], [], []]; arms = {}
    def put(l, kind="body"):
        for i, o in enumerate(l): o["kind"] = kind; out[i].append(o)
    if parts in ("all", "body"):
        G = Grid((-1.18, -1.12, -.02), (1.18, .96, 1.93), .0070); body(G); drape(G); G.rough(.0016, 34, 7)
        put(G.mesh("body", br, T(24500, 6000, 1200), weight=lambda p: np.clip((-.05 - p[:, 1]) / .3, 0, 1) * .45 + .12)); G = Grid((-1.08, -.86, -.005), (1.08, -.40, .86), .006); throne_grid(G); put(G.mesh("legs", mat("BRONZE", FLAT), T(4000, 1100, 240)), "lamp")
        for x in (.925, -.925): G = Grid((x - .11, -.71, 1.12), (x + .11, -.49, 1.36), .0045); flame(G, x, -.60); put(G.mesh("flame", mat("BRONZE", FLAT), T(650, 180, 50)), "lamp")
        q = lambda x, y, z: tuple(B(x, y, z)); m = lambda *r_: [k / SIZE for k in r_]; fg = Grid(B(-.14, .14, .530), B(.34, .52, .86), .0045)                                         # the foot that shows: sandal, five toes, the hem gathered over it in a fan of folds
        fg.tube([q(.105, .245, .552), q(.112, .32, .556), q(.115, .44, .560)], m(.058, .062, .060), .01, flat=((0, 0, 1), .22)); fg.tube([q(.108, .270, .582), q(.112, .34, .605), q(.115, .44, .65)], m(.050, .060, .072), .02, flat=((0, 0, 1), .62))
        for x, y, r_ in ((.054, .212, .0200), (.089, .205, .0155), (.115, .210, .0145), (.139, .220, .0135), (.160, .234, .0125)): fg.tube([q(x + (.11 - x) * .25, y + .060, .588), q(x, y + .022, .584), q(x, y, .574)], m(r_ * .85, r_ * .95, r_), .004, sp=3)
        for i in range(6): k = i / 5; fg.tube([q(-.115 + .055 * k, .262 - .012 * k, .550), q(-.040 + .030 * k, .250 - .008 * k, .588 + .004 * k), q(.070 + .020 * k, .262 - .012 * k, .660 - .042 * k), q(.150 + .010 * k, .270 - .012 * k, .640 - .030 * k), q(.215 - .012 * k, .295 - .02 * k, .550)], m(.009, .013, .015, .013, .009), .003, sp=5)
        fg.tube([q(-.07, .32, .56), q(.05, .315, .59), q(.12, .315, .60), q(.19, .325, .57)], m(.035, .046, .046, .035), .015, sp=4); fg.tube([q(.07, .385, .60), q(.10, .43, .72), q(.11, .47, .80)], m(.05, .07, .07), .03); put(fg.mesh("feet", br, T(2600, 700, 120)), "fixed")
    if parts in ("all", "head"):
        c = HT; G = Grid(c + V(-.205, -.20, -.13), c + V(.205, .25, .42), .0024); alma_head(G); front = lambda p: np.minimum(np.minimum(c[1] - .035 - p[:, 1], .098 - np.abs(p[:, 0] - c[0])), np.minimum(p[:, 2] - c[2] + .035, c[2] + .315 - p[:, 2])); put(G.coarse("face", br, [.0045, .0095, .022], part=lambda p: front(p) + .004), "head"); put(G.mesh("head", br, T(8500, 2000, 360), part=lambda p: .004 - front(p)), "head")
        # right arm and sceptre hand
        el, wr = V(*P(344, 546, -.05)), V(*P(283, 376, -.145)); G = Grid(np.minimum(el, wr) - V(.24, .24, .12), V(-.68, .14, wr[2] + .36), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.08, .084, .080, .056, .044], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(-.03, -.01, 0), lerp(el, wr, .35) + V(-.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
        hand(G, wr, unit(V(-.42, -.60, .68)), V(.92, -.10, .40), .32, curl=(.40, .62, .66, .70), spread=.05, thumb=(.15, .55), side=-1, wrist=.125, fat=1.06); put(G.mesh("armR", br, T(2600, 700, 150), weight=lambda p: (p[:, 2] > wr[2] - .02) * .7 + .1), "armR"); arms["armR"] = ([el, wr, V(*P(287, 330, -.178))], [(-.672, 1.255, 2.110), (-.790, 1.080, 2.455), (-.8175, 1.007, 2.558)])
        el, wr = V(*P(856, 552, -.04)), V(*P(940, 394, -.10)); G = Grid((.66, -.30, 1.40), (1.42, .16, 2.36), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.078, .082, .078, .055, .043], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(.03, -.01, 0), lerp(el, wr, .35) + V(.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
        hand(G, wr, unit(V(.93, -.12, .30)), V(-.30, -.16, .94), .325, curl=(.30, .42, .50, .46), spread=.07, thumb=(.95, .05), side=1, wrist=.125, fat=1.08); put(G.mesh("armL", br, T(2600, 700, 150), weight=lambda p: (p[:, 2] > wr[2] - .02) * .7 + .1), "armL"); arms["armL"] = ([el, wr, wr + unit(V(.93, -.12, .30)) * .325], [(.668, 1.235, 2.070), (.862, 1.125, 2.415), (1.032, 1.020, 2.540)])
    for k, (a, c) in arms.items(): ARM[k] = ([shaped(p)[0] for p in a], [V(*p) for p in c])
    for lod in range(3):
        for kind, draw, w in (("lamp", lambda b, l: [lathe_leg(b, s * .925, -.60, l) for s in (1, -1)], "body"), ("fixed", book, "body"), ("head", wreath, "head")):
            if parts in ("all", w): b = Build(); b.mat(mat("BRONZE", LEAF if draw is wreath else FLAT if kind == "lamp" else DARK)); draw(b, lod); o = b.obj(kind, 40); o["kind"] = kind; out[lod].append(o)
        b = Build(); b.mat(mat("BRONZE", FLAT))
        if parts in ("all", "body"): furniture(b, lod)
        if parts in ("all", "head"): sceptre(b, lod)
        n0 = len(b.F)
        if parts == "all": Zp = pedestal(b, lod)
        print("INFO small parts", n0, "pedestal", len(b.F) - n0)
        out[lod].append(b.obj("parts", 40))
    if parts == "all":
        import mathutils
        for l in out:
            for o in l: settle(o); o.data.transform(mathutils.Matrix.Scale(SIZE, 4) @ mathutils.Matrix.Translation((0, 0, Zp)))
        print("INFO pedestal height", Zp)
    return out
if __name__ == "__main__":
    a, shot = args(); part = "all"
    if "--part" in a: part = a[a.index("--part") + 1]
    reset(); L_ = build(part)
    if part == "all":                                  # brown-black bronze with depth: bare metal on knees, breast and book, faint green runs, dull black folds
        import b_statues as bs
        def bulge(P, N, r=.030):
            """-1 in the folds .. +1 on their ridges, from the points of the mesh within r metres"""
            q = np.unique(np.round(P, 4), axis=0); K = mathutils.kdtree.KDTree(len(q)); [K.insert(p, i) for i, p in enumerate(q)]; K.balance(); u, i = np.unique(np.round(np.concatenate([P, N], 1), 3), axis=0, return_inverse=True); o = np.zeros(len(u))
            for k, a in enumerate(u):
                f = K.find_range(a[:3], r)
                if len(f) > 4: m = np.mean([c[0] for c in f], 0); o[k] = (a[:3] - m) @ a[3:]
            return np.clip(o[i.ravel()] / r * 4., -1, 1)
        def bronze(P, N, A):
            # measured at second 256: blue-black slate, 4 to 7 % where it faces the camera, 1.5 % in the lap; paler streaks down the cloth, a little olive in the hollows
            up = N[:, 2]; n = bs.fbm(P, 3.2, 4); v = bs.fbm(P, (30, 30, 2.4), 2, 5); fine = bs.fbm(P, (90, 90, 14), 2, 3); o = bs.fbm(P, 2.1, 3, 17); st = 1 - np.abs(up); hd = np.clip((P[:, 2] - P[:, 2].max() + .70) / .05, 0, 1) * (np.abs(P[:, 0] + .008) < .19) * (P[:, 1] > .30); k = np.where(hd > .5, 0, bulge(P, N)); q = hd > .5; k[q] = np.minimum(bulge(P[q], N[q], .012), 0) * .5 if q.sum() > 200 else 0
            c = bs.mix(bs.rgb(52, 57, 66), bs.rgb(76, 84, 96), (n - .32) * 2.6); c = bs.mix(c, bs.rgb(56, 54, 46), np.clip((o - .50) * 5, 0, .8)); c = bs.mix(c, bs.rgb(94, 106, 116), np.clip((v - .54) * 5, 0, .30) * st); c = bs.mix(c, bs.rgb(34, 36, 40), np.clip((.44 - v) * 5, 0, .35) * st)
            c = bs.mix(c, bs.rgb(118, 128, 136), np.clip(k * 1.6 - .42, 0, .70)); c = bs.mix(c, bs.rgb(24, 24, 24), np.clip(-k * 1.8 - .05, 0, .85)); zb = P[:, 2] - P[:, 2].max() + 3.031; c = c * ((.72 + .56 * fine) * np.interp(zb, (.4, .70, .85, 1.0, 1.7, 2.1, 2.4), (.76, .80, 1.14, 1.14, .96, .80, .82)))[:, None]; c = c * (1 - .42 * np.clip(up * 1.4 - .3, 0, 1))[:, None]; return bs.mix(c, bs.rgb(20, 20, 21), np.clip(1.10 - A * 1.55, 0, .94))
        def plain(P, N, A):
            n = bs.fbm(P, 3.2, 4); v = bs.fbm(P, (30, 30, 2.4), 2, 5); c = bs.mix(bs.rgb(40, 41, 46), bs.rgb(58, 61, 68), (n - .32) * 2.6); c = bs.mix(c, bs.rgb(70, 76, 80), np.clip((v - .55) * 5, 0, .5) * (1 - np.abs(N[:, 2]))); c = c * (1 - .30 * np.clip(N[:, 2] * 1.4 - .3, 0, 1))[:, None]; return bs.mix(c, bs.rgb(20, 20, 21), np.clip(1.0 - A * 1.4, 0, .9))
        import mathutils.kdtree
        slate = bs.painted
        bs.MARK[FLAT] = slate(plain); bs.MARK[LEAF] = slate(lambda P, N, A: np.repeat(bs.rgb(30, 32, 34), len(P), 0) * (.8 + .5 * bs.fbm(P, 30, 2, 3))[:, None])
        bs.MARK[DARK] = slate(bronze); bs.ship2("alma_mater", L_, (28, 80, 1e9), ao=.9, stone=.28, soft=lambda P: .6 * np.clip((P[:, 2] - P[:, 2].max() + .70) / .05, 0, 1) * (np.abs(P[:, 0] + .008) < .19) * (P[:, 1] > .30))
    else: print("INFO tris", [sum(len(o.data.polygons) for o in l) for l in L_])
    if shot:
        for m in bpy.data.materials:
            if m.name.startswith('BRONZE'): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value = (.20, .19, .18, 1); q['Metallic'].default_value = 0; q['Roughness'].default_value = .38
        for i in (1, 2): [setattr(o, "hide_render", True) for o in L_[i]]
        if part == "body": preview(f"{shot}/al_f.png", L_[0], cam=(0, -8.5, .75), look=(0, 0, .82), res=(820, 800), samples=24, lens=110); preview(f"{shot}/al_q.png", L_[0], cam=(-5, -6, 1.6), look=(0, 0, .82), res=(640, 640), samples=16, lens=85)
        if part == "body": preview(f"{shot}/al_g.png", L_[0], cam=(1.2, -7, 1.3), look=(.05, -.4, .72), res=(820, 640), samples=24, lens=150)
        if part == "head": preview(f"{shot}/al_h.png", L_[0], cam=(-.04, -5, 1.7), look=(-.04, 0, 2.08), res=(600, 700), samples=24, lens=230); preview(f"{shot}/al_h2.png", L_[0], cam=(-2.6, -3.2, 1.9), look=(-.04, 0, 2.08), res=(560, 700), samples=20, lens=200); preview(f"{shot}/al_h3.png", L_[0], cam=(-1.0, -5, 1.7), look=(-1.0, -.1, 2.2), res=(480, 700), samples=16, lens=230); preview(f"{shot}/al_h4.png", L_[0], cam=(1.02, -5, 1.7), look=(1.02, -.1, 2.12), res=(480, 700), samples=16, lens=230)
        if part == "all" and "--photo" in sys.argv:                                                                          # the camera of Highsmith's photograph (loc.gov highsm.12463), solved from Low's columns
            preview(f"{shot}/al_photo.png", L_[0], cam=(-.01, -5.69, .60), look=(-.01, 0, .60), res=(924, 1150), samples=24, lens=70.4, shift=.671); sys.exit()
        if part == "all": preview(f"{shot}/al_d.png", L_[0], cam=(-.55, -4.2, 2.6), look=(-.02, -.3, 3.05), res=(820, 760), samples=28, lens=58); preview(f"{shot}/al_e.png", L_[0], cam=(1.3, -4.6, 2.2), look=(.45, -.6, 2.10), res=(820, 760), samples=24, lens=62)
        if part == "all": preview(f"{shot}/al_a.png", L_[0], cam=(0, -14, 1.4), look=(0, 0, 2.62), res=(730, 900), samples=28, lens=104); preview(f"{shot}/al_b.png", L_[0], cam=(-5.5, -6.5, 2.2), look=(0, 0, 2.45), res=(720, 900), samples=20, lens=70); preview(f"{shot}/al_c.png", L_[0], cam=(5, 6.5, 3.2), look=(0, 0, 2.6), res=(720, 900), samples=16, lens=70)
