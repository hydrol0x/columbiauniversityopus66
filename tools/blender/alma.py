"""Alma Mater (after Daniel Chester French, 1903):  blender -b --python tools/blender/alma.py -- assets/models [--shot DIR] [--part body|head|all]
The front is laid out in a 2-D sheet of units ("u", 1u = 3.1 mm, x 603 = centre line, y 1075 = top of the bronze plinth, y down) read off by eye from a frontal
view; volumes give the depth, then ridges, valleys and undercuts of the drapery are drawn as strokes on that sheet and pressed into the volume."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figurelib import *
U = .0031; DARK = (74, 100, 168)                      # brown-black patina
SIZE = .664  # modelled large; the marble slab is 1.82 m wide (published size, and the cameras of two photographs, 1923 and 2010s, solved together from Low's columns and steps)
# The sheet below was traced as seen from the front, which squashes whatever lies deeper than the feet when the camera is low. ZMAP puts the heights right.
ZMAP = ((-1, 0, .92, 1.36, 1.72, 1.86, 2.35, 4), (-1.13, 0, 1.04, 1.53, 2.21, 2.40, 2.95, 4.80))
def true_shape(me):
    """figure only (above the plinth top)"""
    n = len(me.vertices); c = np.empty(n * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); k = c[:, 2] > 1e-4
    t = np.linspace(-.5, 3.5, 801); f = np.interp(t, *ZMAP); w = np.hanning(37); w /= w.sum(); f[18:-18] = np.convolve(f, w, 'valid')
    c[k, 0] *= 1.12 * np.interp(c[k, 2], (1.10, 1.62, 1.90), (.925, 1.03, 1.06)); c[k, 1] *= 1.08;       # throne narrower, arms wider apart than first drawn (seconds 254 and 256)
    c[k, 2] = np.interp(c[k, 2], t, f) * TALL; me.vertices.foreach_set("co", c.ravel()); me.update()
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
def LOW(px, py): return (px - 438) / 2.381 + 305 + np.interp(px, (438, 700, 960, 1200, 1400, 1500, 1857), (0, 12, 36, 30, 22, 8, 0)) + max(0, py - 850) * .05, (py - 400) / 2.5 + 764      # lap and skirts, laid out on a picture 1920 wide between the two lamps
def TOP(px, py): return 589 + (px - 850) / 1.72, 497 + (py - 560) / 2.6 + .07 * max(0, 850 - px)                                                                                         # breast and sleeves
def BACK(px, py): return 589 - (px - 950) / 2.05, 497 + (py - 660) / 3.6                                                                                                                   # seen from Low's door
def sheet(M, L): return [(w, h, [M(*p) for p in P]) for w, h, P in L]
RIDGES = sheet(LOW, [  # (half width, height, points)
    # viewer's left: the mantle gathered over the thigh and falling in one broad bright panel
    (22, .050, [(770, 185), (650, 240), (598, 340), (602, 460), (650, 600), (700, 740), (735, 880), (750, 1050)]), (30, .034, [(690, 260), (700, 420), (740, 600), (765, 760), (770, 940)]), (16, .040, [(700, 190), (590, 310), (545, 420), (520, 560), (530, 760), (560, 1000)]), (8, .034, [(600, 300), (556, 420), (548, 550), (575, 588), (598, 530), (590, 440)]), (13, .030, [(470, 620), (455, 800), (440, 960), (500, 1005)]), (11, .022, [(640, 640), (640, 820), (660, 1040)]),
    # the legs under the gown
    (26, .036, [(960, 95), (900, 220), (870, 420), (900, 620), (930, 800), (960, 960)]), (17, .050, [(1050, 55), (1030, 260), (1048, 470), (1020, 640), (985, 820), (950, 980)]), (10, .018, [(890, 110), (810, 290), (835, 430)]), (8, .014, [(930, 200), (850, 420), (840, 560)]), (18, .040, [(1110, 70), (1095, 300), (1100, 600), (1075, 870)]), (26, .034, [(1200, 60), (1200, 300), (1190, 520), (1210, 760)]), (13, .040, [(1290, 110), (1330, 350), (1350, 600), (1335, 800), (1365, 1000)]), (12, .022, [(1245, 130), (1285, 400), (1290, 700), (1250, 800)]), (16, .045, [(1310, 70), (1420, 190), (1478, 330), (1450, 640), (1375, 880)]),
    # hems round the feet
    (9, .036, [(1190, 870), (1080, 930), (990, 1000), (930, 1045)]), (8, .030, [(1190, 885), (1270, 945), (1345, 1020)]), (7, .026, [(1060, 960), (1150, 930), (1240, 965)]), (10, .040, [(850, 900), (880, 850), (935, 870), (930, 930)]), (8, .030, [(800, 860), (820, 950), (860, 1040)]), (7, .025, [(880, 940), (900, 1000), (850, 1050)]),
    # viewer's right: the mantle spread like a bell
    (15, .045, [(1505, 70), (1492, 220), (1512, 520), (1502, 860)]), (25, .036, [(1560, 110), (1640, 310), (1720, 500), (1790, 680), (1850, 800)]), (24, .024, [(1600, 260), (1630, 500), (1640, 720), (1630, 840)]), (12, .034, [(1600, 110), (1730, 330), (1800, 520), (1885, 800)]), (7, .040, [(1515, 190), (1532, 350), (1522, 515), (1556, 430), (1560, 250)]), (6.5, .024, [(1502, 872), (1640, 848), (1760, 838), (1878, 806)]), (5, .010, [(1520, 720), (1650, 705), (1780, 690)]), (5, .009, [(1520, 760), (1640, 752), (1800, 735)]), (11, .030, [(1560, 900), (1600, 980), (1700, 1050)]), (10, .028, [(1800, 850), (1820, 960), (1830, 1060)]), (8, .024, [(1700, 870), (1760, 960), (1750, 1060)])]) + sheet(TOP, [
    # the two bands of the mantle, the sleeves hanging open from the shoulder
    (9, .036, [(755, 548), (715, 640), (650, 760), (575, 880)]), (7, .030, [(735, 548), (690, 640), (620, 760), (545, 890)]), (5, .024, [(778, 560), (748, 660), (715, 780), (680, 880)]), (9, .036, [(918, 568), (985, 640), (1035, 750), (1062, 870)]), (5, .026, [(900, 570), (960, 650), (1000, 760), (1010, 880)]), (6, .024, [(945, 565), (1020, 640), (1075, 740), (1100, 860)]),
    (13, .040, [(425, 515), (520, 525), (620, 580), (640, 650)]), (10, .050, [(445, 560), (450, 690), (500, 775), (580, 760), (630, 660), (612, 580)]), (9, .030, [(500, 512), (600, 525), (690, 556)]), (7, .022, [(480, 640), (540, 690), (590, 660)]), (9, .032, [(430, 650), (460, 800), (530, 880), (600, 800)]), (6, .018, [(520, 560), (570, 610), (600, 650)]),
    (11, .038, [(1212, 640), (1130, 615), (1060, 605), (1000, 580)]), (9, .036, [(1212, 650), (1192, 740), (1150, 830), (1105, 860)]), (7, .026, [(1130, 640), (1120, 740), (1085, 840)]), (7, .024, [(1060, 620), (1070, 720), (1050, 810)]), (6, .020, [(1175, 690), (1130, 700), (1090, 690)]), (4, .018, [(752, 560), (800, 572), (850, 576), (905, 570)])])
VALLEYS = sheet(LOW, [(13, .045, [(808, 300), (806, 480), (830, 660), (900, 820)]), (10, .060, [(1068, 90), (1062, 300), (1070, 560), (1040, 740), (960, 930)]), (9, .040, [(1405, 300), (1400, 600), (1390, 860)]), (12, .060, [(1490, 300), (1470, 600), (1452, 900)])]) + sheet(TOP, [(7, .026, [(690, 560), (660, 640), (600, 740)]), (7, .026, [(985, 590), (1045, 660), (1090, 760)])])
CUTS = sheet(LOW, [(7, .13, [(806, 330), (804, 480), (828, 660), (900, 830), (920, 960)]), (6, .12, [(1069, 100), (1064, 300), (1072, 560), (1042, 740), (965, 930)]), (6.5, .13, [(1470, 420), (1462, 600), (1448, 780), (1440, 980)]), (6, .10, [(575, 640), (590, 800), (640, 1000)]), (4.5, .06, [(590, 380), (574, 480), (578, 556)]), (4.5, .06, [(1540, 280), (1541, 380), (1535, 470)]), (9, .10, [(1540, 900), (1680, 885), (1840, 850)])])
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
            a = PI / 2 * i; R_ = rot((0, 0, 1), math.degrees(a) - 45); a -= PI / 4; c = V(x + .078 * math.cos(a), y + .078 * math.sin(a), z(832)); G.ell(c, (.058, .088, .122), .003, R=R_); G.tube([V(x + .131 * math.cos(a + q * .74), y + .131 * math.sin(a + q * .74), z(822) - .105 * math.sqrt(max(0, 1 - q * q))) for q in np.linspace(-1, 1, 17)], .0085, .003, cut=True)
        G.ell((x, y, z(812)), (.118, .118, .05), .01); G.ell((x, y - .05, z(1056)), (.105, .125, .055), .02); G.tube([(x, y + .02, z(1058)), (x, y + .10, z(1062))], [.07, .05], .03)
        for i, (dx, dy) in enumerate([(-.082, -.105), (-.030, -.145), (.030, -.145), (.082, -.105)]): p = V(x + dx, y + dy, 0); G.tube([p + V(-dx * .2, .06, .072), p + V(0, .012, .066), p + V(dx * .05, -.030, .034)], [.034, .036, .024], .012, sp=3); G.tube([p + V(dx * .05, -.040, .042), p + V(dx * .08, -.066, .012)], [.012, .004], .004)
def body(G):
    """volumes: lap, legs, torso, sleeves, mantle"""
    t = lambda pts, r, k=.06, **q: G.tube([P(*p) for p in pts], r, k, **q)
    G.ell((X0, .14, 1.05), (.46, .36, .30), .1); G.box((0, .10, .45), (.62, .42, .52), .12, .08)
    t([(545, 715, .10), (562, 700, -.60)], [.20, .152], .10); t([(655, 715, .10), (653, 698, -.64)], [.20, .156], .10)
    t([(562, 700, -.60), (532, 830, -.665), (516, 950, -.66), (512, 1000, -.66)], [.150, .132, .085, .10], .08, sp=4); t([(653, 698, -.64), (654, 830, -.70), (648, 940, -.72), (645, 1005, -.74)], [.154, .140, .135, .15], .08, sp=4)
    t([(600, 760, -.42), (600, 900, -.50), (600, 1010, -.56)], [.20, .24, .27], .10, flat=((1, 0, 0), 1.5)); t([(655, 975, -.78), (645, 985, -.86)], [.12, .085], .08, flat=((1, 0, 0), 1.6)); t([(505, 960, -.68), (500, 1000, -.76)], [.075, .065], .05)
    t([(430, 716, -.40), (428, 800, -.49), (424, 900, -.51), (420, 1000, -.52), (418, 1062, -.54)], [.10, .125, .125, .125, .12], .07, sp=3); t([(372, 745, -.22), (366, 830, -.36), (364, 930, -.40), (366, 1050, -.42)], [.075, .105, .105, .115], .07, sp=3); t([(430, 712, -.36), (500, 700, -.36)], [.11, .16], .08); t([(404, 722, -.32), (398, 800, -.455), (392, 900, -.49), (390, 1064, -.51)], [.085, .105, .110, .115], .05, sp=4, flat=((1, 0, 0), 1.75)); t([(342, 870, -.38), (330, 930, -.42), (314, 974, -.44)], [.06, .050, .022], .03, sp=3); t([(340, 960, -.40), (338, 1000, -.42)], [.05, .03], .03)
    t([(735, 705, -.38), (730, 800, -.52), (726, 900, -.55), (724, 1000, -.57)], [.13, .115, .10, .10], .06, sp=3); t([(764, 706, -.34), (792, 780, -.475), (820, 870, -.555), (832, 990, -.62)], [.052, .070, .080, .084], .04, sp=5, flat=((1, 0, 0), 2.75)); t([(800, 730, -.20), (835, 800, -.32), (856, 880, -.40), (872, 935, -.43), (884, 962, -.44)], [.08, .10, .105, .085, .05], .06, sp=3); t([(752, 900, -.50), (756, 984, -.60)], [.05, .06], .05)
    G.box(P(836, 1030, -.50), (.36, .40, .1500), .0, .010, R=rot((0, 1, 0), 5), cut=True); t([(790, 940, -.34), (792, 1020, -.40), (792, 1066, -.44)], [.14, .145, .15], .05); t([(850, 940, -.34), (862, 1070, -.40)], [.10, .11], .05); t([(752, 985, -.54), (786, 1012, -.565), (822, 1040, -.56), (842, 1068, -.55)], [.040, .052, .055, .050], .035, sp=4); t([(838, 975, -.50), (850, 1020, -.52), (864, 1070, -.53)], [.05, .05, .05], .035, sp=3)
    for sx in (1, -1): G.tube([(sx * .62, .05, 1.0), (sx * .68, .02, .5), (sx * .70, .0, .06)], [.12, .16, .18], .08, flat=((0, 1, 0), 2.2))                                             # cloth down the chair sides
    G.tube([(X0, .12, 1.15), (X0, .08, 1.45), (X0, .09, 1.66)], [.27, .245, .25], .10, flat=((1, 0, 0), 1.25)); G.tube([(X0, .09, 1.575), (X0, .12, 1.655)], [.15, .085], .08); G.tube([(X0, .115, 1.58), (X0 + .002, .095, 1.72), (X0 + .004, .070, 1.925)], [.112, .092, .088], .05, sp=3); G.tube([(X0 - .055, -.060, 1.655), (X0 - .02, -.030, 1.72), (X0 - .070, .030, 1.86)], [.010, .013, .008], .03, sp=3); G.tube([(X0 + .055, -.060, 1.655), (X0 + .02, -.030, 1.72), (X0 + .070, .030, 1.86)], [.010, .013, .008], .03, sp=3)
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
    for r, dep, pts in CUTS:
        q = spline(np.asarray(pts, float), 6); o = np.stack([(q[:, 0] - 603) * U, np.full(len(q), -1.15), (1075 - q[:, 1]) * U], 1); h, ok = G.hit(o, (0, 1, 0), 2.); h = h[ok]; y = h[:, 1]; y = np.sort(np.stack([np.roll(np.pad(y, 4, "edge"), j) for j in range(-4, 5)]), 0)[4][4:-4]; y = np.convolve(np.pad(y, 6, "edge"), np.ones(13) / 13, "valid"); h[:, 1] = y; n = len(h); e = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .22), 0, 1) ** .7; rr = r * U * (.35 + .65 * e)
        for f in (0, .5, 1.): G.tube(h + V(0, 1, 0) * (dep * f * (.3 + .7 * e))[:, None], rr * (1 - .25 * f), .026, cut=True)
    D = np.full((640, 760), 0., np.float32); R = np.full_like(D, 0)
    rs = np.random.RandomState(2)
    for w, h, p in RIDGES:
        stroke(R, p, w, h * GAIN, sharp=1.8 if w > 12 else 1.55); q = np.asarray(p, float); ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        if ln > 90 and w > 14:                                                                       # a crease or two in the broad planes
            for _ in range(2): i = rs.randint(0, len(q) - 2); stroke(D, q[i:i + 3] + rs.uniform(-.6, .6) * w * V(1, 0) + rs.uniform(-6, 6, (len(q[i:i + 3]), 2)), rs.uniform(3, 5), .007, "v")
    for _ in range(26): x, y = rs.uniform(541, 640), rs.uniform(512, 560); stroke(R, [(x, y), (x + rs.uniform(-5, 5), y + 25), (x + rs.uniform(-8, 8), y + rs.uniform(45, 70))], rs.uniform(2.5, 4.5), rs.uniform(.006, .012))     # the thin gown crinkles over the breast
    for w, h, p in VALLEYS: stroke(D, p, w, h, "v")
    D = D + R
    for _ in range(3): pad = np.pad(D, 1, "edge"); D = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + 4 * D) / 8
    xs = G.lo[0] + G.h * np.arange(G.n[0]); zs = G.lo[2] + G.h * np.arange(G.n[2]); u = xs / U + 603 - OX; v = 1075 - zs / U - OY; iu = np.clip(u, 0, D.shape[1] - 1.01); iv = np.clip(v, 0, D.shape[0] - 1.01); a, b = iu.astype(int), iv.astype(int); fa, fb = (iu - a)[:, None], (iv - b)[None]; pick = lambda D: (D[b][:, a].T * (1 - fa) * (1 - fb) + D[b][:, a + 1].T * fa * (1 - fb) + D[b + 1][:, a].T * (1 - fa) * fb + D[b + 1][:, a + 1].T * fa * fb) * ((u >= 0) & (u < D.shape[1]))[:, None] * ((v >= 0) & (v < D.shape[0]))[None]
    S = pick(D); E = np.zeros_like(D); [stroke(E, p, w, h * 1.7, sharp=1.6) for w, h, p in REAR]
    for _ in range(46): x, y = rs.uniform(490, 700), rs.uniform(586, 632); stroke(E, [(x, y), (x + rs.uniform(-4, 4), y + rs.uniform(8, 16))], rs.uniform(2.5, 4.5), rs.uniform(.008, .016))
    for _ in range(3): pad = np.pad(E, 1, "edge"); E = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + 4 * E) / 8
    back = pick(E)
    ys = G.lo[1] + G.h * np.arange(G.n[1]); f = G.f; gy = np.zeros_like(f); gy[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2 * G.h); front = np.clip(-gy * 1.6 - .1, 0, 1); near = np.abs(f) < .12; f -= np.where(near, front * S[:, None, :].astype(np.float32), 0)
    Y, Z = np.meshgrid(ys, zs, indexing="ij"); side = .030 * (np.abs(np.sin(PI * (Y / .17 + .35 * np.sin(Z * 3.1) + .25 * Z))) ** .7 - .5) + .012 * np.abs(np.sin(PI * (Y / .075 + .6 * np.sin(Z * 4.3)))); gx = np.zeros_like(f); gx[1:-1] = (f[2:] - f[:-2]) / (2 * G.h)
    lowz = np.clip((1.45 - zs) / .2, 0, 1)[None, None]; f -= np.where(near, np.clip(np.abs(gx) * 1.5 - .5, 0, 1) * (1 - front) * side[None].astype(np.float32) * np.clip((ys + .34) / .2, .12, 1)[None, :, None].astype(np.float32) * lowz + np.clip(gy * 1.5 - .4, 0, 1) * back[:, None].astype(np.float32), 0)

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
    G.tube([(-.060, -.345, .184), (0, -.366, .180), (.060, -.345, .184)], [.012, .022, .012], .020, sp=3)
    headgear(G)
def leaf(b, p, d, n, l, w, lod):
    """laurel leaf: pointed ellipse folded along the midrib, slightly recurved"""
    d = unit(d); n = unit(L(n) - d * (L(n) @ d)); s = np.cross(d, n); t = np.linspace(0, 1, (6, 4, 3)[lod]); wd = w * np.sin(np.clip(.06 + .90 * t ** 1.15, 0, 1) * PI) ** .65 * .5; wd[-1] = .0008; c = [L(p) + d * l * q + n * l * .16 * math.sin(q * PI * .9) for q in t]; b.grid(A([[m + s * k + n * k * .30, m + n * .0045, m - s * k + n * k * .30, m - n * .0045] for m, k in zip(c, wd)]), cv=True)
def wreath(b, lod):
    """two laurel sprays fastened over the ears: they stand out from the hair, arch over the crown and stay a hand's breadth apart; long blunt leaves, the sky between them"""
    for s in (1, -1):
        T = lambda p: HR @ (L(p) * HK) + HT; C = spline([T((s * .360, .17, .50)), T((s * .420, .145, .66)), T((s * .440, .120, .82)), T((s * .400, .095, .97)), T((s * .320, .070, 1.10)), T((s * .225, .045, 1.18))], 5); b.tube(C, np.linspace(.008, .004, len(C)), (6, 4, 3)[lod]); rs = np.random.RandomState(5 if s > 0 else 6); cen = T((0, .08, .62)); Tn = np.gradient(C, axis=0); n = len(C)
        for i in range(1, n, 4):
            o = unit(C[i] - cen); tg = unit(Tn[i]); end = i >= n - 3; w = 1 - .22 * i / n
            for m, f, l in [(.85, -.10, .135), (.62, .62, .120), (.05, -.62, .098)][:(3, 2, 1)[lod]]:
                d = tg * 1.0 + o * (m + rs.uniform(-.15, .15)) * (.25 if end else 1) + V(0, f + rs.uniform(-.15, .15), 0); leaf(b, C[i], d, V(s * .2 * rs.uniform(-1, 1), -1 if f < 0 else 1, .1) + o * .2, l * w * rs.uniform(.88, 1.12), .031, lod)
def sceptre(b, lod):
    top = V(*P(265, 158, -.165)); mid = V(*P(287, 330, -.178)); d = unit(mid - top); bot = mid + d * ((mid[2] - .0) / -d[2]); R = frame(-d); b.at(R, top); s = (16, 9, 5)[lod]; z = lambda v: (208 - v) * U
    b.lathe([(.0195, -(np.linalg.norm(bot - top))), (.0175, z(300)), (.024, z(296)), (.024, z(292)), (.019, z(289)), (.022, z(284)), (.027, z(272)), (.026, z(264)), (.019, z(258)), (.021, z(254)), (.032, z(244)), (.040, z(228)), (.042, z(214)), (.036, z(211)), (.050, z(210)), (.052, z(204)), (.048, z(202)), (.030, z(200)), (.010, z(196))] if lod < 2 else [(.0195, -(np.linalg.norm(bot - top))), (.018, z(300)), (.026, z(270)), (.020, z(258)), (.042, z(214)), (.050, z(207)), (.02, z(199))], s, mod=(lambda a, r, q: r * (1 + .09 * np.cos(a * 8) * ((q > z(250)) & (q < z(216))))) if lod == 0 else None)
    k = (8, 6, 4)[lod]
    for i in range(k): a = 2 * PI * i / k; o = V(math.cos(a), math.sin(a), 0); b.tube(spline([o * .049 + V(0, 0, z(204)), o * .066 + V(0, 0, z(194)), o * .055 + V(0, 0, z(186)), o * .010 + V(0, 0, z(187))], (3, 2, 1)[lod]), .0075, (5, 4, 3)[lod]); lod < 2 and b.ball(o * .060 + V(0, 0, z(199)), .010, 6, 3)
    b.ball((0, 0, z(181)), .019, (10, 6, 4)[lod], (6, 4, 2)[lod]); b.box((-.006, -.006, z(177)), (.006, .006, z(170))); b.box((-.015, -.005, z(174.5)), (.015, .005, z(172.5))); b.at(); return mid
def book(b, lod):
    """open book lying on the lap, pages arching from the gutter; cover underneath"""
    n = (14, 7, 3)[lod]; F = V(X0 + .005, -.745, 1.325); B = V(X0 + .005, -.215, 1.415); q = B - F; up = unit(np.cross(V(1, 0, 0), q)); hw = .53; t = np.linspace(0, 1, n + 1); arch = lambda t: .012 + .085 * np.sin(np.clip(t * 1.05 + .02, 0, 1) * PI) ** .65 * (1 - .55 * t) + .014 * (1 - t); m = (5, 2, 1)[lod]
    for s in (1, -1):
        x = t * hw * s; sag = -.030 * t ** 2 * (1 if s > 0 else .4) - .018 * t * (s > 0); top = [[F + V(a, 0, 0) + q * (v / m) + up * (h + g - .006 * (v == 0 or v == m)) for v in range(m + 1)] for a, h, g in zip(x, arch(t), sag)]; bot = [[F + V(a, 0, 0) + q * (v / m) + up * (.004 + g) for v in range(m + 1)] for a, g in zip(x, sag)]; T_, B_ = A(top), A(bot); fl = s < 0; b.grid(T_, flip=fl); w = (5, 2, 1)[lod]
        lay = lambda e0, e1: A([[lerp(a, c, k / w) + (V(0, 0, 0) if k in (0, w) else d * .0035 * (k % 2)) for k in range(w + 1)] for a, c in zip(e0, e1) for d in [V(0, -1, 0)]]); b.grid(lay(B_[:, 0], T_[:, 0]), flip=fl); b.grid(lay(T_[:, -1], B_[:, -1]), flip=fl); b.grid(A([B_[-1], T_[-1]]), flip=not fl)
        cv = [[F + V(a * 1.035, 0, 0) + q * (v * 1.06 - .03) + up * (o + g) for v, o in ((0, -.004), (0, .006), (1, .006), (1, -.004))] for a, g in zip(x, sag)]; b.grid(A(cv), cv=True, flip=not fl); b.ngon(cv[-1], flip=fl)
def furniture(b, lod):
    """chair frame, curved back rest, footstool"""
    z = lambda v: (1075 - v) * U; n = (26, 14, 8)[lod]; a = np.radians(np.linspace(-6, 186, n + 1)); R = lambda q, zz, k=1.: np.stack([(q) * np.cos(a), .02 + (q - .10) * np.sin(a) * k, np.full(n + 1, zz)], 1); zz = [(z(726), -.004), (z(722), .012), (z(708), .014), (z(706), .0), (z(606), .0), (z(604), .014), (z(590), .014), (z(583), 0)]
    ring = np.stack([R(.80 - .036 - e, q) for q, e in zz] + [R(.80 + .036 + e, q) for q, e in zz[::-1]], 1); ring[:, :, 2] += .035 * np.sin(a)[:, None] * 1.0; b.grid(ring, cv=True, flip=False); b.ngon(ring[0], flip=True); b.ngon(ring[-1])
    for t in (4, 34, 62, 90, 118, 146, 176) if lod < 2 else (4, 90, 176): c = math.radians(t); o = V(math.cos(c), math.sin(c), 0); p = V(.80 * o[0], .02 + .70 * o[1], 0); w = .070 if t != 90 else .16; Q = np.stack([V(-o[1], o[0], 0), o, V(0, 0, 1)], 1); b.at(Q, p); b.box((-w, -.034, .95), (w, .034, 1.14), skip="td"); b.at()
    # the throne: one closed block with a flaring foot, plain panels and a moulded top on which the back and the two lamps stand (seen from Low's door and on the postcard)
    top = z(764); hx, y0, y1 = 1.045, -.52, .74; c = (0, (y0 + y1) / 2, 0); hy = (y1 - y0) / 2; full = [(.150, .0), (.150, .055), (.128, .062), (.128, .105), (.112, .112), (.084, .135), (.050, .180), (.022, .235), (.006, .290), (.0, .340), (.0, top - .170), (.010, top - .150), (.028, top - .132), (.030, top - .118), (.052, top - .104), (.056, top - .014), (.044, top)]
    b.rect(full if lod == 0 else full[::2] if lod == 1 else [full[0], full[3], full[8], full[10], full[-1]], hx, hy, c)
    if lod < 2: b.rect([(.004, .40), (.012, .405), (.012, .425), (.004, .43)], hx, hy, c, top=False); b.rect([(.004, top - .235), (.012, top - .23), (.012, top - .21), (.004, top - .205)], hx, hy, c, top=False)
    for s in (1, -1):                                                                          # the front posts end in a volute under the top slab
        if lod < 2:
            t = np.linspace(0, 1, (22, 10)[lod]); q = 1.6 * 2 * PI * t; rr = .115 * (1 - .82 * t); b.tube(np.stack([np.full(len(t), s * 1.075), -.545 + rr * np.cos(q + 1.2), top - .30 + rr * np.sin(q + 1.2)], 1), .016 * (1 - .4 * t), 6); b.ball((s * 1.070, -.545, top - .30), (.02, .026, .026), 8, 4)
    x0, x1 = P(463, 0, 0)[0], P(742, 0, 0)[0]; c = (x0 + x1) / 2; hx = (x1 - x0) / 2; b.rect([(-.03, 0), (-.03, .105), (-.012, .115), (0, .125), (0, .185), (-.008, .195)] if lod < 2 else [(-.03, 0), (0, .12), (0, .195)], hx, .30, (c, -.735, 0))
    for s in (1, -1):
        cx = c + s * (hx - .058); b.box((cx - .055, -1.040, .0), (cx + .055, -1.0, .118), skip="b"); lod < 2 and [b.tube([(cx - .05, -1.040, q), (cx + .05, -1.040, q)], .016, 8) for q in (.018, .098)]
    if lod < 2: b.box((c - hx * .72, -1.012, .025), (c + hx * .72, -.99, .095), skip="b")
MH, BH, TALL = .474, 1.24, 1.096     # marble slab, granite block (units of SIZE) and the figure's stretch: head 3.9 m above the landing in second 256 and 4.0 m in the lidar
def pedestal(b, lod):
    """bronze plinth, veined marble slab with faint letters, granite block on a wider step. z=0 is the plinth top. Returns depth below 0"""
    g = mat("LIMESTONE", BLOCK); mb = mat("MARBLE", MARBLE_TINT); br = mat("BRONZE", DARK); e = .012; b.mat(br); b.rect([(0, -.105), (.0, -.03), (-.02, -.018), (-.02, 0)], 1.31, 1.15); z = -.105
    b.mat(mb); slab(b, 1.37, 1.20, z - MH, z, lod); z -= MH; b.mat(g); m = (.22, .5, 9.)[lod]
    fine(b, 1.477, 1.40, z - BH, z, m); z -= BH; b.ngon([(x, y, z) for x, y in ((-2.12, -1.80), (2.12, -1.80), (2.12, 1.80), (-2.12, 1.80))]); fine(b, 2.12, 1.80, z - .68, z, m); bot = z - .68
    for s in (1, -1):                                                                                                       # sloping shoulders either side of the block
        q = lambda x, y, zz: V(s * x, y, zz); hi = z + .65; xo = 1.80; n = (6, 3, 1)[lod]; t = np.linspace(0, 1, n + 1); b.grid(A([[lerp(q(xo, y, z), q(1.47, y, hi), k) for y in np.linspace(-1.27, 1.27, n + 1)] for k in t]), flip=s > 0)
        for y in (-1.27, 1.27): b.grid(A([[lerp(q(1.47, y, z + h * .65), q(lerp(xo, 1.47, h), y, z + h * .65), u) for u in np.linspace(0, 1, n + 1)] for h in t]), flip=(s > 0) ^ (y > 0))
    if lod < 2:
        zc = -.105 - MH; b.mat(mat("LIMESTONE", tuple(int(v * .80) for v in BLOCK)))
        for s in (1, -1): b.box((s * 1.035 - .0035, -1.4010, zc - BH), (s * 1.035 + .0035, -1.39, zc), skip="bd")                                                                          # block joints
        b.mat(mat("BRONZE", (112, 118, 116))); [b.text(t, .30, (x, -1.40, zc - .598), .020, 1.10, dims=(w, .195), light=True, res=2) for t, x, w in (("ALMA", -.552, .765), ("MATER", .475, .840))]
        if lod == 0:
            b.mat(mat("MARBLE", (92, 86, 88)))
            for i, (t, w) in enumerate([("IN MEMORY OF", .82), ("ROBERT GOELET", .95), ("CLASS OF 1860", .82)]): b.text(t, .08, (0, -1.20, -.105 - .10 - .115 * i), .0045, 1.1, dims=(w * .92, .058), light=True, res=2)
    return -bot
MARBLE_TINT = (104, 94, 88); BLOCK = (226, 230, 238)
def fine(b, hx, hy, z0, z1, st):
    """four plain walls and a top cut into small fields, so that the light in the corners is not smeared over the whole face"""
    cs = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; m = max(1, int(round((z1 - z0) / st)))
    for i in range(4):
        p, q = V(*cs[i]), V(*cs[(i + 1) % 4]); n = max(1, int(round(np.linalg.norm(q - p) / st))); b.grid(A([[V(*lerp(p, q, k / n), zq) for zq in np.linspace(z0, z1, m + 1)] for k in range(n + 1)]))
    n = max(1, int(round(2 * hx / st))); b.grid(A([[V(x, y, z1) for y in np.linspace(-hy, hy, n + 1)] for x in np.linspace(-hx, hx, n + 1)]))
def slab(b, hx, hy, z0, z1, lod):
    """the slab is a breccia: broken pieces of dark violet, green-black and grey stone in a net of white veins (4K film, second 256). Each face is a Voronoi plan"""
    b.rect([(-.004, z0), (-.004, z1 - .008), (-.012, z1)], hx, hy); H = z1 - z0; rs = np.random.RandomState(41)
    if lod == 2: return
    pal = [(92, 74, 84), (74, 66, 72), (66, 70, 68), (112, 92, 102), (82, 66, 80), (58, 56, 60), (134, 118, 124), (100, 98, 98), (166, 154, 156)]; pr = A((.22, .17, .15, .13, .12, .09, .06, .04, .02)); vm = [mat("MARBLE", c) for c in ((236, 232, 232), (206, 198, 202), (176, 164, 172))]
    for u, o, half in [(V(1, 0, 0), V(0, -hy, 0), hx), (V(0, 1, 0), V(hx, 0, 0), hy), (V(-1, 0, 0), V(0, hy, 0), hx), (V(0, -1, 0), V(-hx, 0, 0), hy)]:
        n = int((52, 20)[lod] * half / 1.37); th = .5; S = np.stack([rs.uniform(-half, half, n), rs.uniform(0, H, n)], 1); R2 = A([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]) * A([[1.], [1.9]]); T_ = S @ R2.T; out = unit(o); edges = []
        at = lambda p, e: o + u * p[0] + V(0, 0, z0 + p[1]) + out * e
        for i in range(n):                                                                                          # cell = the face clipped by the bisectors, in a sheared measure so that the pieces are long and slanting
            poly = [(-half, 0.), (half, 0.), (half, H - .008), (-half, H - .008)]; tag = [-1] * 4
            for j in np.argsort(((T_ - T_[i]) ** 2).sum(1))[1:16]:
                d = T_[j] - T_[i]; c = (T_[j] @ T_[j] - T_[i] @ T_[i]) / 2; g = [(A(p) @ R2.T) @ d - c for p in poly]; new = []; nt = []
                for k in range(len(poly)):
                    a_, b_, ga, gb = poly[k], poly[(k + 1) % len(poly)], g[k], g[(k + 1) % len(poly)]
                    if ga <= 0: new.append(a_); nt.append(tag[k])
                    if ga * gb < 0: w = ga / (ga - gb); new.append((a_[0] + (b_[0] - a_[0]) * w, a_[1] + (b_[1] - a_[1]) * w)); nt.append(j if ga <= 0 else tag[k])
                poly, tag = new, nt
                if len(poly) < 3: break
            if len(poly) < 3: continue
            b.mat(mat("MARBLE", pal[rs.choice(9, p=pr)])); b.ngon([at(p, 0) for p in poly]); edges += [(poly[k], poly[(k + 1) % len(poly)]) for k in range(len(poly)) if tag[k] > i]
        def crack(p, q, w, e, m, col):
            p, q = A(p), A(q); L_ = np.linalg.norm(q - p); m = max(2, int(L_ / m)); t = np.linspace(0, 1, m + 1); nrm = V(-(q - p)[1], (q - p)[0]) / max(L_, 1e-6); c = p + (q - p) * t[:, None] + nrm * (np.r_[0, rs.normal(0, .10, m - 1), 0] * min(L_, .14))[:, None]; ww = w * rs.uniform(.35, 1.5, m + 1); b.mat(col)
            for k in range(m):
                f = [c[k] - nrm * ww[k], c[k + 1] - nrm * ww[k + 1], c[k + 1] + nrm * ww[k + 1], c[k] + nrm * ww[k]]
                if all(abs(x[0]) < half - .002 and .002 < x[1] < H - .009 for x in f): b.ngon([at(x, e) for x in f])
        for k, (p, q) in enumerate(edges):
            if rs.rand() < (.80, .6)[lod]: crack(p, q, min(.0085, rs.lognormal(-6.1, .55)), .0012 + k * 2e-6, .045 if lod == 0 else .3, vm[rs.choice(3, p=(.4, .35, .25))])
        if lod == 0:
            for k in range(int(46 * half / 1.37)): p = V(rs.uniform(-half, half), rs.uniform(0, H)); a_ = rs.choice((-1, 1)) * rs.uniform(.3, 1.3); crack(p, p + V(math.cos(a_), math.sin(a_)) * rs.uniform(.08, .42), rs.uniform(.0010, .0024), .0016 + k * 2e-6, .05, vm[rs.choice(3)])
def build(parts="all"):
    br = mat("BRONZE", DARK); T = lambda *a: list(a); out = [[], [], []]
    def put(l): [out[i].append(o) for i, o in enumerate(l)]
    if parts in ("all", "body"):
        G = Grid((-1.18, -1.12, -.02), (1.18, .96, 1.93), .0070); body(G); drape(G); foot(G, P(652, 966, -.74), P(636, 1001, -1.055), .37, 1); G.box(P(642, 1006, -.93), (.070, .100, .010), .01, .008, R=rot((0, 0, 1), 8)); put(G.mesh("body", br, T(24500, 6000, 1200), weight=lambda p: np.clip((-.05 - p[:, 1]) / .3, 0, 1) * .45 + .12)); G = Grid((-1.08, -.86, -.005), (1.08, -.40, .86), .006); throne_grid(G); put(G.mesh("legs", br, T(4000, 1100, 240)))
        for x in (.925, -.925): G = Grid((x - .11, -.71, 1.12), (x + .11, -.49, 1.36), .0045); flame(G, x, -.60); put(G.mesh("flame", br, T(650, 180, 50)))
        fg = Grid((-.45, -1.08, .17), (.45, -.40, .55), .0045); foot(fg, P(648, 955, -.70), (P(628, 0, 0)[0], -1.03, .20), .36, 1); foot(fg, P(512, 948, -.60), (P(498, 0, 0)[0], -.93, .20), .35, -1); put(fg.mesh("feet", br, T(1000, 300, 80)))
    if parts in ("all", "head"):
        c = HT; G = Grid(c + V(-.205, -.20, -.13), c + V(.205, .25, .42), .0024); alma_head(G); put(G.mesh("head", br, T(9800, 2300, 420), weight=lambda p: np.clip((.03 - p[:, 1]) / .10, 0, 1) * .5 + .15))
        # right arm and sceptre hand
        el, wr = V(*P(344, 546, -.05)), V(*P(283, 376, -.145)); G = Grid(np.minimum(el, wr) - V(.24, .24, .12), V(-.68, .14, wr[2] + .36), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.08, .084, .080, .056, .044], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(-.03, -.01, 0), lerp(el, wr, .35) + V(-.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
        hand(G, wr, unit(V(-.42, -.60, .68)), V(.92, -.10, .40), .32, curl=(.40, .62, .66, .70), spread=.05, thumb=(.15, .55), side=-1, wrist=.125, fat=1.06); put(G.mesh("armR", br, T(2600, 700, 150), weight=lambda p: (p[:, 2] > wr[2] - .02) * .7 + .1))
        el, wr = V(*P(856, 552, -.04)), V(*P(940, 394, -.10)); G = Grid((.66, -.30, 1.40), (1.42, .16, 2.36), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.078, .082, .078, .055, .043], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(.03, -.01, 0), lerp(el, wr, .35) + V(.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
        hand(G, wr, unit(V(.93, -.12, .30)), V(-.30, -.16, .94), .325, curl=(.30, .42, .50, .46), spread=.07, thumb=(.95, .05), side=1, wrist=.125, fat=1.08); put(G.mesh("armL", br, T(2600, 700, 150), weight=lambda p: (p[:, 2] > wr[2] - .02) * .7 + .1))
    for lod in range(3):
        b = Build(); b.mat(br)
        if parts in ("all", "body"): furniture(b, lod); [lathe_leg(b, s * .925, -.60, lod) for s in (1, -1)]; book(b, lod)
        if parts in ("all", "head"): wreath(b, lod); sceptre(b, lod)
        n0 = len(b.F)
        if parts == "all": Zp = pedestal(b, lod)
        print("INFO small parts", n0, "pedestal", len(b.F) - n0)
        out[lod].append(b.obj("parts", 40))
    if parts == "all":
        import mathutils
        for l in out:
            for o in l: true_shape(o.data); o.data.transform(mathutils.Matrix.Scale(SIZE, 4) @ mathutils.Matrix.Translation((0, 0, Zp)))
        print("INFO pedestal height", Zp)
    return out
if __name__ == "__main__":
    a, shot = args(); part = "all"
    if "--part" in a: part = a[a.index("--part") + 1]
    reset(); L_ = build(part)
    if part == "all":                                  # brown-black bronze with depth: bare metal on knees, breast and book, faint green runs, dull black folds
        import b_statues as bs
        def bronze(P, N, A):
            up = N[:, 2]; n = bs.fbm(P, 3.2, 4); v = bs.fbm(P, (30, 30, 2.4), 2, 5); fine = bs.fbm(P, (90, 90, 14), 2, 3); c = bs.mix(bs.rgb(62, 84, 142), bs.rgb(92, 116, 172), (n - .32) * 2.4); c = bs.mix(c, bs.rgb(78, 118, 146), np.clip((v - .54) * 5, 0, .40) * (A > .35)); c = bs.mix(c, bs.rgb(150, 158, 188), np.clip(A * 1.5 - .95, 0, .5) * np.clip(-N[:, 1] * .7 + up * .8, 0, 1)); c = bs.mix(c, bs.rgb(112, 160, 164), np.clip(up - .72, 0, .28) * 1.6 * (n > .5)); return np.clip(bs.mix(c * (.88 + .24 * fine[:, None]), bs.rgb(34, 42, 66), np.clip(.95 - A * 1.55, 0, .75)) * 1.55, 0, 1)
        bs.MARK.clear(); bs.MARK[DARK] = bronze; bs.ship2("alma_mater", L_, (28, 80, 1e9), ao=.9, stone=.28)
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
