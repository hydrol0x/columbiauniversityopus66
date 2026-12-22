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
    c[k, 0] *= 1.12 * np.interp(c[k, 2], (1.30, 1.62, 1.90), (.95, 1.03, 1.045)); c[k, 1] *= 1.08;       # throne narrower, arms wider apart than first drawn (seconds 254 and 256)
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
RIDGES = [  # (half width, height, points)
    # viewer's left: mantle over the arm of the chair
    (4.5, .022, [(404, 700), (394, 740), (397, 782), (420, 840), (440, 895), (452, 950), (456, 1010), (453, 1050), (441, 1074)]), (17, .040, [(362, 730), (352, 820), (354, 900), (364, 980), (370, 1072)]), (5.5, .035, [(400, 703), (378, 752), (368, 805), (374, 836), (390, 838), (396, 800), (398, 770)]),
    (13, .030, [(386, 850), (396, 940), (388, 1050)]), (15, .030, [(368, 1062), (410, 1040), (446, 1005)]), (15, .016, [(425, 725), (432, 790), (448, 860)]), (6, .030, [(343, 870), (330, 930), (312, 978)]), 
    # viewer's left leg: cloth pulled from the knee outwards and wrapped under the calf
    (7, .014, [(556, 700), (530, 752), (492, 790)]), (7, .014, [(552, 760), (528, 806), (486, 832)]), (8, .014, [(548, 830), (522, 872), (490, 880)]),
    (7, .020, [(545, 659), (505, 688), (464, 722)]), (9, .022, [(462, 728), (478, 744), (500, 742)]), (6, .040, [(497, 888), (484, 935), (473, 985), (478, 1005)]), (8, .055, [(597, 655), (589, 710), (591, 760), (598, 800)]), (9, .040, [(604, 770), (598, 802), (584, 815)]),
    (9.5, .062, [(588, 806), (589, 860), (576, 920), (560, 968), (543, 1006)]), (15, .035, [(527, 935), (510, 955), (500, 985), (515, 1008)]), (6, .010, [(540, 690), (532, 760), (510, 800)]), (7, .012, [(548, 720), (545, 800), (536, 880)]), (8, .012, [(500, 850), (512, 900), (530, 935)]),
    # viewer's right leg
    (15, .024, [(630, 690), (632, 780), (640, 880), (656, 906)]), (14, .020, [(664, 680), (669, 780), (668, 900)]), (8, .016, [(613, 720), (614, 800), (612, 880), (606, 950)]), (9.5, .055, [(690, 688), (706, 750), (716, 830), (722, 900), (729, 950), (726, 1008)]), (8, .034, [(688, 890), (696, 955), (703, 1010)]),
    (13, .052, [(700, 680), (729, 722), (749, 765), (754, 796), (744, 830), (733, 860)]), (7.5, .048, [(752, 688), (766, 740), (771, 790), (767, 848)]), (6, .020, [(718, 690), (742, 716), (756, 724)]),
    (6, .030, [(598, 988), (640, 966), (670, 986), (692, 1010)]), (6, .028, [(604, 968), (648, 942), (676, 962), (702, 1008)]), (5, .022, [(600, 1002), (636, 984), (662, 998)]), (7, .018, [(600, 940), (640, 915), (670, 890)]),
    # viewer's right: mantle falling over the chair
    (9, .020, [(752, 683), (800, 725), (846, 790), (866, 870), (896, 955)]), (9, .022, [(790, 775), (786, 860), (772, 930), (757, 975)]), (13, .014, [(806, 745), (822, 840), (820, 940)]), (12, .012, [(842, 800), (858, 880), (872, 950)]), (5, .016, [(902, 962), (872, 972), (840, 976), (800, 972), (756, 982)]), (5, .010, [(780, 905), (810, 902), (845, 908)]), (5, .009, [(778, 925), (812, 920), (840, 928)]),
    (7, .022, [(757, 1006), (796, 1024), (828, 1056)]), (6, .018, [(752, 1026), (786, 1044), (812, 1070)]), (6, .020, [(862, 990), (872, 1030), (878, 1072)]), (5, .016, [(842, 992), (848, 1030), (856, 1070)]),
    (9, .020, [(766, 730), (776, 790), (772, 860)]), (8, .016, [(828, 780), (850, 860), (884, 948)]), (7, .012, [(800, 860), (808, 910), (800, 960)]),
    # mantle bands and sleeves
    (6, .034, [(541, 497), (523, 520), (517, 560), (515, 616)]), (5, .026, [(528, 497), (506, 530), (502, 575), (500, 616)]), (5, .026, [(514, 498), (492, 535), (489, 575), (486, 614)]), (5, .024, [(498, 500), (478, 540), (474, 580), (470, 612)]), (6, .034, [(631, 497), (648, 520), (656, 560), (660, 614)]), (5, .026, [(646, 497), (666, 530), (671, 575), (675, 612)]), (5, .026, [(660, 498), (683, 535), (688, 575), (692, 608)]), (5, .024, [(676, 500), (698, 540), (706, 580), (712, 610)]),
    (10, .036, [(356, 511), (398, 516), (438, 540), (465, 572)]), (9, .045, [(360, 524), (386, 560), (392, 600), (402, 632), (426, 638), (449, 616), (462, 584)]), (9, .030, [(484, 497), (456, 515), (440, 506), (400, 500)]), (7, .022, [(474, 520), (468, 552), (452, 570)]), (7, .020, [(390, 545), (418, 562), (440, 582)]), (7, .024, [(392, 640), (420, 662), (452, 640)]),
    (9, .032, [(676, 498), (704, 506), (736, 520), (764, 545)]), (9, .045, [(826, 516), (792, 511), (767, 540), (758, 585), (768, 624), (788, 637), (803, 612), (800, 588)]), (8, .030, [(702, 562), (730, 552), (760, 530), (788, 512)]), (7, .024, [(728, 566), (742, 600), (752, 640)]), (7, .020, [(708, 590), (726, 620), (742, 660)]), (6, .022, [(778, 560), (784, 590), (778, 616)]),
    # gown over the breast
    (5, .022, [(541, 512), (572, 509), (592, 515), (612, 509), (631, 507)]), (4, .012, [(566, 516), (560, 545), (566, 610)]), (4, .012, [(578, 520), (580, 560), (578, 612)]), (4, .012, [(606, 518), (602, 560), (600, 612)]), (4, .012, [(618, 514), (616, 548), (616, 612)]), (4, .014, [(545, 560), (552, 590), (558, 612)]), (4, .014, [(634, 562), (630, 590), (626, 612)]), (4, .010, [(536, 530), (548, 525), (560, 530)]), (4, .010, [(618, 530), (632, 525), (642, 532)])]
VALLEYS = [(8, .045, [(346, 875), (350, 960), (352, 1060)]), (6, .012, [(650, 700), (645, 800), (650, 880)]), (4, .009, [(621, 700), (622, 800), (626, 900)]), (6, .020, [(680, 720), (690, 780), (692, 850)]), (5, .010, [(815, 780), (836, 850), (840, 940)]), (7, .030, [(471, 505), (463, 540), (468, 562)]), (7, .030, [(716, 545), (736, 585), (746, 625)]), (4, .012, [(515, 505), (511, 560), (508, 612)]), (4, .012, [(658, 505), (663, 560), (667, 612)])]
CUTS = [    # undercut gaps: (radius u, depth m, points)
    (8, .10, [(404, 812), (418, 868), (430, 930), (436, 968)]), (4.5, .06, [(384, 748), (377, 790), (381, 826)]), (9, .19, [(470, 706), (473, 800), (474, 900), (463, 985), (470, 1008)]), (8, .12, [(570, 695), (571, 800), (566, 895), (548, 975)]), (5.5, .11, [(606, 668), (611, 720), (610, 800), (604, 900), (592, 1004)]),
    (6, .14, [(689, 742), (701, 800), (704, 900), (705, 1005)]), (7.5, .13, [(736, 875), (740, 940), (740, 1006)]), (5, .11, [(747, 745), (757, 792), (752, 860), (748, 940)]), (4.5, .08, [(774, 725), (784, 772), (781, 812), (774, 838)])]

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
    G.tube([(X0, .30, 1.70), (X0, .34, 1.35), (X0, .30, 1.0)], [.20, .24, .28], .10, flat=((1, 0, 0), 1.7))
    G.ell(P(424, 614, -.165), (.075, .10, .055), .015, cut=True); G.ell(P(784, 604, -.14), (.050, .09, .070), .015, cut=True); t([(352, 548, -.03), (326, 552, -.04)], [.098, .11], .015, cut=True); t([(826, 550, -.03), (850, 555, -.04)], [.092, .105], .015, cut=True)
def drape(G):
    """strokes -> undercuts (3-D tubes along the visible surface) and relief on forward-facing cloth; soft procedural folds on the sides and back"""
    for r, dep, pts in CUTS:
        q = spline(np.asarray(pts, float), 6); o = np.stack([(q[:, 0] - 603) * U, np.full(len(q), -1.15), (1075 - q[:, 1]) * U], 1); h, ok = G.hit(o, (0, 1, 0), 2.); h = h[ok]; y = h[:, 1]; y = np.sort(np.stack([np.roll(np.pad(y, 4, "edge"), j) for j in range(-4, 5)]), 0)[4][4:-4]; y = np.convolve(np.pad(y, 6, "edge"), np.ones(13) / 13, "valid"); h[:, 1] = y; n = len(h); e = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .22), 0, 1) ** .7; rr = r * U * (.35 + .65 * e)
        for f in (0, .5, 1.): G.tube(h + V(0, 1, 0) * (dep * f * (.3 + .7 * e))[:, None], rr * (1 - .25 * f), .026, cut=True)
    D = np.full((640, 760), 0., np.float32); R = np.full_like(D, 0)
    rs = np.random.RandomState(2)
    for w, h, p in RIDGES:
        g = GAIN * (1 if p[0][1] < 520 or w < 4.6 else 1.15); stroke(R, p, w, h * g, sharp=1.45); q = np.asarray(p, float); ln = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
        if ln > 90 and w > 5.5:                                                                      # smaller folds running alongside
            T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(-1, 1, len(q))[:, None]
            for sd in (1, -1): stroke(R, q + N * sd * w * (rs.uniform(1.15, 1.45) + rs.uniform(-.35, .35) * t), w * rs.uniform(.38, .55), h * g * rs.uniform(.25, .42), sharp=1.6)
    for w, h, p in VALLEYS: stroke(D, p, w, h, "v")
    D = D + R
    for _ in range(3): pad = np.pad(D, 1, "edge"); D = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:] + 4 * D) / 8
    xs = G.lo[0] + G.h * np.arange(G.n[0]); zs = G.lo[2] + G.h * np.arange(G.n[2]); u = xs / U + 603 - OX; v = 1075 - zs / U - OY; iu = np.clip(u, 0, D.shape[1] - 1.01); iv = np.clip(v, 0, D.shape[0] - 1.01); a, b = iu.astype(int), iv.astype(int); fa, fb = (iu - a)[:, None], (iv - b)[None]; S = (D[b][:, a].T * (1 - fa) * (1 - fb) + D[b][:, a + 1].T * fa * (1 - fb) + D[b + 1][:, a].T * (1 - fa) * fb + D[b + 1][:, a + 1].T * fa * fb) * ((u >= 0) & (u < D.shape[1]))[:, None] * ((v >= 0) & (v < D.shape[0]))[None]
    ys = G.lo[1] + G.h * np.arange(G.n[1]); f = G.f; gy = np.zeros_like(f); gy[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2 * G.h); front = np.clip(-gy * 1.6 - .1, 0, 1); near = np.abs(f) < .12; f -= np.where(near, front * S[:, None, :].astype(np.float32), 0)
    Y, Z = np.meshgrid(ys, zs, indexing="ij"); side = .030 * (np.abs(np.sin(PI * (Y / .17 + .35 * np.sin(Z * 3.1) + .25 * Z))) ** .7 - .5) + .012 * np.abs(np.sin(PI * (Y / .075 + .6 * np.sin(Z * 4.3)))); gx = np.zeros_like(f); gx[1:-1] = (f[2:] - f[:-2]) / (2 * G.h); X, Z2 = np.meshgrid(xs, zs, indexing="ij"); back = .026 * (np.abs(np.sin(PI * (X / .15 + .4 * np.sin(Z2 * 2.7 + X * 2)))) ** .7 - .5)
    lowz = np.clip((1.45 - zs) / .2, 0, 1)[None, None]; f -= np.where(near, np.clip(np.abs(gx) * 1.5 - .5, 0, 1) * (1 - front) * side[None].astype(np.float32) * np.clip((ys + .34) / .2, .12, 1)[None, :, None].astype(np.float32) * lowz + np.clip(gy * 1.5 - .4, 0, 1) * back[:, None].astype(np.float32), 0)

HK = .36; HT = V((588 - 603) * U, .050, 1.930); HR = rot((1, 0, 0), -4)
def headgear(G):
    """hair parted in the middle, swept in waves low over the ears to a knot at the nape; every lock is scored with strands"""
    G.local(HR, HT, HK); cen = L((0, .08, .62)); rs = np.random.RandomState(4)
    LOCK = [([(.012, -.285, .885), (.14, -.275, .825), (.275, -.195, .680), (.345, -.085, .520), (.342, .030, .400), (.250, .190, .315)], [.030, .058, .068, .072, .070, .050]), ([(.012, -.235, .970), (.17, -.200, .915), (.345, -.085, .750), (.415, .040, .560), (.390, .160, .430), (.245, .310, .350)], [.035, .070, .082, .085, .080, .060]),
            ([(.012, -.130, 1.030), (.20, -.080, .985), (.390, .050, .800), (.440, .160, .590), (.380, .280, .430), (.200, .390, .380)], [.040, .078, .090, .090, .080, .060]), ([(.012, .010, 1.055), (.21, .070, 1.010), (.380, .180, .820), (.400, .290, .610), (.260, .400, .480)], [.045, .085, .095, .090, .070]), ([(.012, .160, 1.030), (.20, .220, .970), (.340, .320, .770), (.250, .430, .560)], [.050, .090, .095, .070])]
    G.ell((0, .10, .70), (.36, .37, .335), .03)
    for s in (1, -1):
        for pts, r in LOCK:
            q = spline(np.column_stack([L(pts), r]), 6); w = 1 + .10 * np.sin(np.arange(len(q)) * .75)[:, None]; c, rr = q[:, :3] * V(s, 1, 1), q[:, 3] * w[:, 0]; G.tube(c, rr, .012)
            T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = c - cen; O -= T * (O * T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); N = np.cross(T, O)
            for ph in (-62, -30, 2, 34, 64): ph = math.radians(ph + rs.uniform(-6, 6)); m = len(c); wob = .10 * np.sin(np.arange(m) * .5 + rs.uniform(0, 6)); d = O * np.cos(ph + wob)[:, None] + N * np.sin(ph + wob)[:, None]; e = c + d * (rr * 1.0)[:, None]; G.tube(e[1:-1], .0075 + .0035 * rs.rand(), .010, cut=True)
    G.ell((0, .46, .43), (.150, .13, .13), .03)
    for a in range(6): t = math.radians(a * 30 + 15); G.tube([(.16 * math.cos(t), .42, .43 + .13 * math.sin(t)), (.11 * math.cos(t), .57, .43 + .09 * math.sin(t)), (-.02, .60, .43)], [.025, .036, .018], .010, sp=4)
    G.world()
def leaf(b, p, d, n, l, w, lod):
    """laurel leaf: pointed ellipse folded along the midrib, slightly recurved"""
    d = unit(d); n = unit(L(n) - d * (L(n) @ d)); s = np.cross(d, n); t = np.linspace(0, 1, (6, 4, 3)[lod]); wd = w * np.sin(np.clip(.10 + .90 * t ** .85, 0, 1) * PI) ** .8 * .5; wd[-1] = .0008; c = [L(p) + d * l * q + n * l * .16 * math.sin(q * PI * .9) for q in t]; b.grid(A([[m + s * k + n * k * .30, m + n * .0045, m - s * k + n * k * .30, m - n * .0045] for m, k in zip(c, wd)]), cv=True)
def wreath(b, lod):
    """two laurel sprays springing from behind the ears and arching over the crown, open in the middle"""
    for s in (1, -1):
        T = lambda p: HR @ (L(p) * HK) + HT; C = spline([T((s * .36, .25, .44)), T((s * .465, .14, .66)), T((s * .455, .07, .90)), T((s * .385, .03, 1.08)), T((s * .285, .0, 1.20))], 5); b.tube(C, np.linspace(.0075, .004, len(C)), (6, 4, 3)[lod]); rs = np.random.RandomState(5 if s > 0 else 6); cen = T((0, .08, .62)); Tn = np.gradient(C, axis=0); n = len(C)
        for i in range(3, n, (5, 5, 5)[lod]):                                       # leaves stand apart: the sky shows between them
            o = unit(C[i] - cen); tg = unit(Tn[i]); end = i >= n - 2
            for k, (m, f, l) in enumerate([(1.05, -.05, .100), (-.75, -.30, .084), (.35, -.62, .088)][:(3, 2, 2)[lod]]): d = tg + o * (m + rs.uniform(-.15, .15)) * (.4 if end else 1) + V(0, f + rs.uniform(-.12, .12), 0); leaf(b, C[i] + V(0, -.004 * k, 0), d, V(s * .25 * rs.uniform(-1, 1), -1, .15) + o * .25, l * rs.uniform(.92, 1.08) * (.82 if end else 1), .054, lod)
            if lod == 0: b.ball(C[i - 1] + o * .012 - V(0, .014, 0), .010, 6, 4)
def sceptre(b, lod):
    top = V(*P(271, 208, -.165)); mid = V(*P(292, 356, -.178)); d = unit(mid - top); bot = mid + d * ((mid[2] - .0) / -d[2]); R = frame(-d); b.at(R, top); s = (16, 9, 5)[lod]; z = lambda v: (208 - v) * U
    b.lathe([(.0195, -(np.linalg.norm(bot - top))), (.0175, z(300)), (.024, z(296)), (.024, z(292)), (.019, z(289)), (.022, z(284)), (.027, z(272)), (.026, z(264)), (.019, z(258)), (.021, z(254)), (.032, z(244)), (.040, z(228)), (.042, z(214)), (.036, z(211)), (.050, z(210)), (.052, z(204)), (.048, z(202)), (.030, z(200)), (.010, z(196))] if lod < 2 else [(.0195, -(np.linalg.norm(bot - top))), (.018, z(300)), (.026, z(270)), (.020, z(258)), (.042, z(214)), (.050, z(207)), (.02, z(199))], s, mod=(lambda a, r, q: r * (1 + .09 * np.cos(a * 8) * ((q > z(250)) & (q < z(216))))) if lod == 0 else None)
    k = (8, 6, 4)[lod]
    for i in range(k): a = 2 * PI * i / k; o = V(math.cos(a), math.sin(a), 0); b.tube(spline([o * .049 + V(0, 0, z(204)), o * .066 + V(0, 0, z(194)), o * .055 + V(0, 0, z(186)), o * .010 + V(0, 0, z(187))], (3, 2, 1)[lod]), .0075, (5, 4, 3)[lod]); lod < 2 and b.ball(o * .060 + V(0, 0, z(199)), .010, 6, 3)
    b.ball((0, 0, z(181)), .019, (10, 6, 4)[lod], (6, 4, 2)[lod]); b.box((-.006, -.006, z(177)), (.006, .006, z(170))); b.box((-.015, -.005, z(174.5)), (.015, .005, z(172.5))); b.at(); return mid
def book(b, lod):
    """open book lying on the lap, pages arching from the gutter; cover underneath"""
    n = (14, 7, 3)[lod]; F = V(X0 + .005, -.47, 1.300); B = V(X0 + .005, -.07, 1.435); q = B - F; up = unit(np.cross(V(1, 0, 0), q)); hw = .475; t = np.linspace(0, 1, n + 1); arch = lambda t: .012 + .085 * np.sin(np.clip(t * 1.05 + .02, 0, 1) * PI) ** .65 * (1 - .55 * t) + .014 * (1 - t); m = (5, 2, 1)[lod]
    for s in (1, -1):
        x = t * hw * s; sag = -.030 * t ** 2 * (1 if s > 0 else .4) - .018 * t * (s > 0); top = [[F + V(a, 0, 0) + q * (v / m) + up * (h + g - .006 * (v == 0 or v == m)) for v in range(m + 1)] for a, h, g in zip(x, arch(t), sag)]; bot = [[F + V(a, 0, 0) + q * (v / m) + up * (.004 + g) for v in range(m + 1)] for a, g in zip(x, sag)]; T_, B_ = A(top), A(bot); fl = s < 0; b.grid(T_, flip=fl); w = (5, 2, 1)[lod]
        lay = lambda e0, e1: A([[lerp(a, c, k / w) + (V(0, 0, 0) if k in (0, w) else d * .0035 * (k % 2)) for k in range(w + 1)] for a, c in zip(e0, e1) for d in [V(0, -1, 0)]]); b.grid(lay(B_[:, 0], T_[:, 0]), flip=fl); b.grid(lay(T_[:, -1], B_[:, -1]), flip=fl); b.grid(A([B_[-1], T_[-1]]), flip=not fl)
        cv = [[F + V(a * 1.035, 0, 0) + q * (v * 1.06 - .03) + up * (o + g) for v, o in ((0, -.004), (0, .006), (1, .006), (1, -.004))] for a, g in zip(x, sag)]; b.grid(A(cv), cv=True, flip=not fl); b.ngon(cv[-1], flip=fl)
def furniture(b, lod):
    """chair frame, curved back rest, footstool"""
    z = lambda v: (1075 - v) * U; n = (26, 14, 8)[lod]; a = np.radians(np.linspace(-6, 186, n + 1)); R = lambda q, zz, k=1.: np.stack([(q) * np.cos(a), .02 + (q - .10) * np.sin(a) * k, np.full(n + 1, zz)], 1); zz = [(z(726), -.004), (z(722), .012), (z(708), .014), (z(706), .0), (z(606), .0), (z(604), .014), (z(590), .014), (z(583), 0)]
    ring = np.stack([R(.80 - .036 - e, q) for q, e in zz] + [R(.80 + .036 + e, q) for q, e in zz[::-1]], 1); ring[:, :, 2] += .035 * np.sin(a)[:, None] * 1.0; b.grid(ring, cv=True, flip=False); b.ngon(ring[0], flip=True); b.ngon(ring[-1])
    for t in (28, 62, 90, 118, 152) if lod < 2 else (40, 140): c = math.radians(t); o = V(math.cos(c), math.sin(c), 0); p = V(.80 * o[0], .02 + .70 * o[1], 0); w = .060 if t != 90 else .16; Q = np.stack([V(-o[1], o[0], 0), o, V(0, 0, 1)], 1); b.at(Q, p); b.box((-w, -.028, .80), (w, .028, 1.14), skip="td"); b.at()
    b.rect([(0, .78), (.02, .80), (.02, .90), (0, .92)], .86, .60, (0, .12, 0), bottom=True)
    for s in (1, -1):
        b.tube(spline([(s * .80, .62, .84), (s * .81, .68, .50), (s * .84, .80, .20), (s * .86, .88, .0)], (4, 2, 1)[lod]), np.linspace(.085, .055, 3 * (4, 2, 1)[lod] + 1), (10, 6, 4)[lod]); b.box((s * .82 - .02, -.50, .40), (s * .82 + .02, .66, .46))
    x0, x1 = P(463, 0, 0)[0], P(742, 0, 0)[0]; c = (x0 + x1) / 2; hx = (x1 - x0) / 2; b.rect([(-.03, 0), (-.03, .105), (-.012, .115), (0, .125), (0, .185), (-.008, .195)] if lod < 2 else [(-.03, 0), (0, .12), (0, .195)], hx, .30, (c, -.735, 0))
    for s in (1, -1):
        cx = c + s * (hx - .058); b.box((cx - .055, -1.040, .0), (cx + .055, -1.0, .118), skip="b"); lod < 2 and [b.tube([(cx - .05, -1.040, q), (cx + .05, -1.040, q)], .016, 8) for q in (.018, .098)]
    if lod < 2: b.box((c - hx * .72, -1.012, .025), (c + hx * .72, -.99, .095), skip="b")
MH, BH, TALL = .46, 1.36, 1.07     # marble slab, granite block (units of SIZE) and the figure's stretch: head 3.9 m above the landing in second 256 and 4.0 m in the lidar
def pedestal(b, lod):
    """bronze plinth, veined marble slab with faint letters, granite block on a wider step. z=0 is the plinth top. Returns depth below 0"""
    g = mat("GRANITE"); mb = mat("MARBLE", MARBLE_TINT); br = mat("BRONZE", DARK); e = .012; b.mat(br); b.rect([(0, -.105), (.0, -.03), (-.02, -.018), (-.02, 0)], 1.31, 1.15); z = -.105
    b.mat(mb); b.rect([(0, z - MH), (0, z - .008), (-.008, z)], 1.37, 1.20); lod < 2 and veins(b, 1.37, 1.20, z - MH, z, lod); z -= MH; b.mat(g); b.rect([(0, z - BH), (0, z - e), (-e, z)], 1.52, 1.40); z -= BH; b.rect([(0, z - .70), (0, z - e), (-e, z)], 2.25, 1.80); bot = z - .70
    for s in (1, -1):                                                                                                       # sloping shoulders either side of the block
        P0, P1, P2 = [[V(s * x, y, zz) for y in (-1.33, 1.33)] for x, zz in ((1.51, z), (2.00, z), (1.51, z + .92))]
        b.grid(A([P1, P2]), flip=s < 0); b.ngon(A([P0[0], P1[0], P2[0]]), flip=s < 0); b.ngon(A([P0[1], P1[1], P2[1]]), flip=s > 0)
    if lod < 2:
        zc = -.105 - MH; b.mat(mat("GRANITE", (150, 146, 140)))
        for s in (1, -1): b.box((s * 1.035 - .008, -1.4025, zc - BH), (s * 1.035 + .008, -1.39, zc), skip="bd")                                                                          # block joints
        b.mat(mat("BRONZE", (120, 128, 118))); b.text("ALMA MATER", .30, (0, -1.40, zc - .69), .022, 1.10, dims=(1.98, .235), light=True, res=2)
        if lod == 0:
            b.mat(mat("BRONZE", (120, 150, 130)))
            for i, (t, w) in enumerate([("IN MEMORY OF", .82), ("ROBERT GOELET", .95), ("CLASS OF 1860", .82)]): b.text(t, .08, (0, -1.20, -.105 - .10 - .115 * i), .0065, 1.1, dims=(w * .92, .058), light=True, res=2)
    return -bot
MARBLE_TINT = (104, 94, 88)
OFF = [.0014]
def veins(b, hx, hy, z0, z1, lod):
    """white and grey-green branching veins laid 2 mm proud of the slab's four faces and top edge band"""
    rs = np.random.RandomState(23); H = z1 - z0; OFF[0] = .0014
    faces = [(V(1, 0, 0), V(0, -hy, 0), hx), (V(0, 1, 0), V(hx, 0, 0), hy), (V(-1, 0, 0), V(0, hy, 0), hx), (V(0, -1, 0), V(-hx, 0, 0), hy)]; cols = [mat("MARBLE", c) for c in ((236, 238, 228), (170, 178, 164), (130, 132, 118), (104, 92, 88))]
    def ribbon(u, o, half, p, ang, l, w, depth):
        n = unit(o); pts = [L(p)]; a = ang; m = max(4, int(l / .055)); ws = []
        for i in range(m): a += rs.normal(0, .34); pts.append(pts[-1] + V(math.cos(a), math.sin(a)) * l / m)
        OFF[0] += .00002; pts = A(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); t = np.linspace(0, 1, m + 1); ws = w * (.35 + .65 * rs.rand(m + 1)) * np.minimum(1, np.minimum(t, 1 - t) * 6 + .12); q = np.stack([pts + N * ws[:, None], pts - N * ws[:, None]], 1); ok = (np.abs(q[:, :, 0]) < half - .004).all(1) & (q[:, :, 1] > .004).all(1) & (q[:, :, 1] < H - .010).all(1)
        for i in range(m):
            if ok[i] and ok[i + 1]: e = [o + u * a_ + V(0, 0, z0 + b_) + n * OFF[0] for a_, b_ in (q[i, 0], q[i + 1, 0], q[i + 1, 1], q[i, 1])]; b.ngon(e, flip=np.cross(e[1] - e[0], e[3] - e[0]) @ n < 0)
        if depth < 2:
            for _ in range(rs.randint(1, 4)): j = rs.randint(1, m); ribbon(u, o, half, pts[j], a + rs.choice((-1, 1)) * rs.uniform(.4, 1.1), l * rs.uniform(.3, .6), w * .5, depth + 1)
    for u, o, half in faces:
        for i in range((18, 10)[lod]): b.mat(cols[(0, 0, 1, 0, 2)[i % 5]]); ribbon(u, o, half, (lerp(-half, half, (i + rs.rand()) / (18, 10)[lod]), H * rs.uniform(.1, .9)), rs.choice((-1, 1)) * rs.uniform(.2, 1.2) + (PI if rs.rand() < .5 else 0), rs.uniform(.4, 1.2), rs.uniform(.003, .011), 0)

def build(parts="all"):
    br = mat("BRONZE", DARK); T = lambda *a: list(a); out = [[], [], []]
    def put(l): [out[i].append(o) for i, o in enumerate(l)]
    if parts in ("all", "body"):
        G = Grid((-1.12, -1.12, -.02), (1.10, .72, 1.93), .0068); body(G); drape(G); foot(G, P(652, 966, -.74), P(636, 1001, -1.055), .37, 1); G.box(P(642, 1006, -.93), (.070, .100, .010), .01, .008, R=rot((0, 0, 1), 8)); put(G.mesh("body", br, T(27500, 6000, 1200), weight=lambda p: np.clip((-.05 - p[:, 1]) / .3, 0, 1) * .45 + .12)); G = Grid((-1.08, -.86, -.005), (1.08, -.40, .86), .006); throne_grid(G); put(G.mesh("legs", br, T(4000, 1100, 240)))
        for x in (.925, -.925): G = Grid((x - .11, -.71, 1.12), (x + .11, -.49, 1.36), .0045); flame(G, x, -.60); put(G.mesh("flame", br, T(650, 180, 50)))
        fg = Grid((-.45, -1.08, .17), (.45, -.40, .55), .0045); foot(fg, P(648, 955, -.70), (P(628, 0, 0)[0], -1.03, .20), .36, 1); foot(fg, P(512, 948, -.60), (P(498, 0, 0)[0], -.93, .20), .35, -1); put(fg.mesh("feet", br, T(1000, 300, 80)))
    if parts in ("all", "head"):
        c = HT; G = Grid(c + V(-.205, -.20, -.13), c + V(.205, .25, .42), .0024); head(G, HR, HT, HK, fem=1., eyes=2, ears=False, es=1.22, mw=1.20, bl=.018); G.local(HR, HT, HK)
        for s in (1, -1): G.ell((s * .155, -.12, .33), (.090, .165, .165), .10); G.ell((s * .255, .02, .30), (.02, .03, .045), .01)
        for s in (1, -1):                                              # deep-set eyes under straight brows, planed sides of the nose, hollow below the cheekbone
            G.tube([(s * .026, -.350, .556), (s * .105, -.352, .572), (s * .190, -.300, .562), (s * .243, -.205, .525)], [.022, .021, .019, .014], .030, sp=3); G.ell((s * .122, -.368, .540), (.074, .040, .016), .020, cut=True); G.tube([(s * .056, -.398, .505), (s * .066, -.418, .430), (s * .074, -.424, .375)], [.020, .023, .014], .022, cut=True); G.ell((s * .175, -.318, .285), (.050, .055, .070), .06, cut=True)
        G.tube([(0, -.346, .590), (0, -.368, .520), (0, -.408, .445), (0, -.450, .362)], [.020, .016, .0165, .021], .014, sp=3); G.tube([(-.085, -.338, .211), (-.045, -.386, .211), (0, -.402, .213), (.045, -.386, .211), (.085, -.338, .211)], [.004, .0065, .007, .0065, .004], .008, cut=True, sp=3); G.tube([(-.055, -.366, .150), (0, -.386, .152), (.055, -.366, .150)], .015, .035, cut=True)
        headgear(G); put(G.mesh("head", br, T(9800, 2300, 420), weight=lambda p: np.clip((.03 - p[:, 1]) / .10, 0, 1) * .5 + .15))
        # right arm and sceptre hand
        el, wr = V(*P(347, 546, -.05)), V(*P(288, 402, -.145)); G = Grid(np.minimum(el, wr) - V(.24, .24, .12), V(-.70, .14, wr[2] + .36), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.08, .084, .080, .056, .044], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(-.03, -.01, 0), lerp(el, wr, .35) + V(-.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
        hand(G, wr, unit(V(-.42, -.60, .68)), V(.92, -.10, .40), .32, curl=(.40, .62, .66, .70), spread=.05, thumb=(.15, .55), side=-1, wrist=.125, fat=1.06); put(G.mesh("armR", br, T(2600, 700, 150), weight=lambda p: (p[:, 2] > wr[2] - .02) * .7 + .1))
        el, wr = V(*P(845, 552, -.04)), V(*P(903, 412, -.10)); G = Grid((.66, -.30, 1.40), (1.24, .16, 2.30), .0042); G.tube([el + (el - wr) * .12, el, lerp(el, wr, .28), lerp(el, wr, .7), wr], [.078, .082, .078, .055, .043], .03, sp=4); G.tube([lerp(el, wr, -.05) + V(.03, -.01, 0), lerp(el, wr, .35) + V(.02, -.01, 0), lerp(el, wr, .7)], [.055, .05, .03], .04, sp=3)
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
            up = N[:, 2]; n = bs.fbm(P, 3.2, 4); v = bs.fbm(P, (30, 30, 2.4), 2, 5); fine = bs.fbm(P, (90, 90, 14), 2, 3); c = bs.mix(bs.rgb(62, 84, 142), bs.rgb(92, 116, 172), (n - .32) * 2.4); c = bs.mix(c, bs.rgb(70, 124, 142), np.clip((v - .54) * 5, 0, .55) * (A > .35)); c = bs.mix(c, bs.rgb(150, 158, 188), np.clip(A * 1.5 - .95, 0, .5) * np.clip(-N[:, 1] * .7 + up * .8, 0, 1)); c = bs.mix(c, bs.rgb(112, 160, 164), np.clip(up - .72, 0, .28) * 1.6 * (n > .5)); return np.clip(bs.mix(c * (.88 + .24 * fine[:, None]), bs.rgb(34, 42, 66), np.clip(.95 - A * 1.55, 0, .75)) * 1.32, 0, 1)
        bs.MARK.clear(); bs.MARK[DARK] = bronze; bs.ship2("alma_mater", L_, (28, 80, 1e9), ao=.9)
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
