"""Posts of the campus, measured in the film and in the aerial photograph's shadows.  blender -b --python tools/blender/b_posts.py -- OUTDIR [names]
campus_lamp    4.20 m  College Walk, South Field, the courts (tops in the lidar 4.0 to 4.3 m): flanged foot, fluted casing 1.07 m high, collar, slim shaft, deep cup, ribbed glass acorn
campus_lamp_b  4.20 m  Low, Butler, the upper campus: two stacked mouldings, one stout shaft, the same cup and glass
campus_lamp_c  4.20 m  Uris and Schapiro: vase foot, slim shaft, shallow dish
campus_lamp_bronze  4.28 m (globe at 3.30)  green standards with an eagle: Mathematics, Philosophy, Schermerhorn, chapel court; _claw on lion's feet at Havemeyer, _ball without eagle at Lewisohn
avenue_pole    9.5 m   black street poles with bracket lamps at Amsterdam and 116th; avenue_pole_b the same with its signals on the pole, avenue_lamp the lamp alone, avenue_mast with a signal arm and no street names
plaza_lamp     3.75 m  the plaza before Pupin: square post, twin box lights
chain_post 1.0 m, bike_post .92 m, phone_box (emergency telephone with its strobe, strapped to a pole of radius .057), camera_pole 3.4 m, arrow_stand 1.5 m, access_post 1.76 m, map_stand 2.05 m, cone_sign 1.56 m"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; LI = ("IRON", (255, 255, 248)); BLK = ("PAINT", (34, 35, 37))

def far(n, k): return n if L.Q < 2 else int(k * 3.6 + .5)      # sides of the third version: seen from 25 m on, and the only one in the shadow maps
def flutes(n, depth, z0=-9, z1=99):
    def f(a, r, z):
        u = (a * n / (2 * pi)) % 1; k = max(0, 1 - (abs(u - .5) / .42) ** 2.2); return r - depth * k * (z0 <= z <= z1)
    return f
# glass from its seat in the cup, measured in a photograph of 4 Dec 2026: prism bowl widening to a rim a little over half way up; lid of clear glass with a rounded shoulder, a step, a hollow and a tall knob
BOWL = [(.108, -.012), (.119, .004), (.127, .022), (.132, .048), (.1375, .090), (.142, .135), (.146, .180), (.1485, .212), (.1525, .219), (.1545, .226), (.1545, .234), (.152, .239)]
LID = [(.152, .239), (.1495, .252), (.144, .264), (.136, .272), (.1275, .276), (.1255, .282), (.1245, .300), (.119, .311), (.106, .321), (.090, .331), (.075, .343), (.0645, .354), (.0585, .366), (.056, .378), (.053, .390), (.046, .402), (.034, .412), (.018, .418), (0, .420)]
ACORN = ("GLOBE", (255, 255, 245)); ACORN_C = ("GLOBE", (255, 255, 235))      # the blue tells shaders/lampglass.glsl where the glass sits: 3.78 m, and 3.7548 m in 1.06 times the size
def glass(b, z, k=1., m=ACORN):
    P = lambda l: [(r * k, z + h * k) for r, h in l]
    if L.Q < 2: b.lathe(P(BOWL), 40, m, tol=.4); b.lathe(P(LID), 40, m, tol=.4)
    else: b.lathe(P(BOWL + LID[1:]), 40, m, tol=.5)
def cup(b, z, h, r0):
    """fitter under the glass (4 Dec 2026): band with a bead, flaring fluted body with rounded lower edge, neck with bolts, two beads; r0 = radius of the shaft, z..z+h"""
    t = z + h; b.lathe([(0, t - .035), (.104, t - .03), (.109, t - .004), (.113, t), (.1165, t - .003), (.1165, t - .022), (.120, t - .026), (.1215, t - .034), (.120, t - .042), (.1155, t - .046), (.1145, t - .058)][::-1], 32, LI, tol=.5)
    f = [(.062, t - .262), (.074, t - .257), (.085, t - .249), (.0925, t - .236), (.0955, t - .220), (.0962, t - .200), (.0975, t - .175), (.1000, t - .145), (.1040, t - .112), (.1085, t - .084), (.1125, t - .066), (.1145, t - .058)]
    b.lathe(f, far(80, 10), LI, rf=(lambda a, r, zz: flutes(20, .0062, t - .226, t - .080)(a, r, zz)), exact=L.Q == 0, tol=2 if L.Q else 0)
    b.lathe([(r0, z - .03), (r0 + .002, z - .018), (r0 + .008, z - .014), (r0 + .010, z - .007), (r0 + .008, z), (r0 + .003, z + .003), (r0 + .008, z + .007), (r0 + .010, z + .013), (r0 + .008, z + .019), (.0555, z + .024), (.0565, t - .272), (.062, t - .262)], 28, LI, tol=.6)
    if L.Q == 0:
        for i in range(4):
            with b.at(0, 0, t - .285, rz=20 + i * 90): b.box((.054, -.0055, -.0055), (.0605, .0055, .0055), LI, .002)
        for i in range(3):
            with b.at(0, 0, t - .014, rz=50 + i * 120): b.box((.113, -.0045, -.0045), (.1205, .0045, .0045), LI, .0015)

def campus_lamp(H=4.20):
    b = B(40); zg = H - .42; hc = .32; zc = zg - hc
    b.lathe([(0, 0), (.149, 0), (.150, .066), (.156, .074), (.158, .088), (.155, .100), (.145, .106), (.143, .116), (.146, .124), (.143, .136), (.134, .146), (.127, .164), (.122, .182), (.1215, .195)], 28, LI)
    b.lathe([(.1215, .195), (.1215, .21), (.1165, 1.000), (.1165, 1.022)], far(72, 8), LI, rf=flutes(18, .0085, .205, 1.005), exact=L.Q == 0, tol=3)
    b.lathe([(.1165, 1.022), (.122, 1.034), (.137, 1.050), (.146, 1.064), (.149, 1.076), (.147, 1.086), (.140, 1.092), (.129, 1.094), (.127, 1.099), (.118, 1.110), (.108, 1.130), (.102, 1.155), (.1005, 1.175), (.102, 1.196), (.109, 1.207), (.117, 1.214), (.1195, 1.223), (.118, 1.232), (.111, 1.237), (.103, 1.238), (.102, 1.243), (.094, 1.254), (.085, 1.274), (.079, 1.296), (.0775, 1.310)], 32, LI)      # two dished rings .145 m apart, each under a lip and a groove, a hollow neck between them (measured in 1454 and 1486)
    b.lathe([(.0775, 1.310), (.077, 1.33), (.0505, zc - .06), (.050, zc - .03)], far(48, 8), LI, rf=flutes(12, .0060, 1.325, zc - .05), exact=L.Q == 0, tol=3); cup(b, zc, hc, .050)
    if L.Q == 0:
        with b.at(0, -.1195, .60, rx=90): b.plate(rrect(.10, .34, .018, 2), .006, LI, bev=.002)          # hand-hole cover
        for i in range(4):
            with b.at(rz=45 + i * 90): b.box((.128, -.012, .045), (.150, .012, .06), LI, .004)
    glass(b, zg); return b

def campus_lamp_b():
    b = B(40); H = 4.20; zg = H - .42; hc = .32; zc = zg - hc
    b.lathe([(0, 0), (.150, 0), (.153, .01), (.153, .035), (.147, .05), (.139, .058), (.137, .075), (.146, .088), (.150, .104), (.147, .122), (.136, .134), (.122, .146), (.113, .165), (.110, .19), (.113, .212), (.122, .222), (.128, .236), (.128, .254), (.121, .266), (.114, .272), (.119, .28), (.121, .292), (.117, .304), (.104, .314), (.094, .33), (.088, .35)], 28, LI)
    b.lathe([(.088, .35), (.0865, .38), (.060, zc - .06), (.0595, zc - .03)], far(64, 8), LI, rf=flutes(16, .0060, .37, zc - .05), exact=L.Q == 0, tol=3); cup(b, zc, hc, .0595)
    if L.Q == 0:
        for i in range(4):
            with b.at(rz=45 + i * 90): b.box((.126, -.012, .035), (.149, .012, .052), LI, .004)
    glass(b, zg); return b

def campus_lamp_c():
    b = B(40); H = 4.20; k = 1.06; zg = H - .42 * k; hc = .15; zc = zg - hc
    b.lathe([(0, 0), (.178, 0), (.182, .012), (.182, .055), (.176, .066), (.160, .074), (.146, .088), (.134, .115), (.127, .145), (.124, .165), (.130, .176), (.134, .19), (.131, .205), (.118, .215), (.103, .228), (.09, .25), (.081, .285), (.077, .33), (.075, .36)], 32, LI)
    b.lathe([(.075, .36), (.0745, .385), (.044, zc - .10), (.0435, zc - .07)], far(48, 8), LI, rf=flutes(12, .0050, .38, zc - .09), exact=L.Q == 0, tol=3)
    b.lathe([(.0435, zc - .07), (.053, zc - .064), (.058, zc - .054), (.056, zc - .042), (.047, zc - .03), (.047, zc - .005), (.06, zc + .02), (.085, zc + .05), (.103, zc + .078), (.112, zc + .105), (.120, zc + .112), (.123, zc + .122), (.123, zc + hc - .006), (.117, zc + hc), (.108, zc + hc), (0, zc + hc - .03)], 28, LI, tol=.6)
    glass(b, zg, k, ACORN_C); return b

def chain_post():
    """plain steel post; the chain (drawn by chainRun) hangs from the eyes at .93 m"""
    b = B(45); b.lathe([(0, 0), (.029, 0), (.029, .955), (.034, .957), (.0355, .964), (.0355, .984), (.033, .992), (.020, .999), (0, 1.0)], 18, I)
    if L.Q == 0:
        b.lathe([(0, 0), (.05, 0), (.05, .008), (.029, .016)], 16, I)
        for s in (-1, 1): b.tube([(s * .040 + .015 * cos(a), 0, .925 + .017 * sin(a)) for a in [2 * pi * i / 10 for i in range(10)]], .0045, 5, I, closed=True)
    return b

def bike_post():
    """steel bollard with a D-ring welded to each side"""
    b = B(42); b.lathe([(0, 0), (.108, 0), (.110, .004), (.110, .014), (.104, .018), (.064, .020), (.0585, .026), (.0575, .835), (.058, .858), (.055, .878), (.046, .896), (.031, .91), (.014, .918), (0, .92)], 26, I)
    for s in (-1, 1):
        b.tube([(s * .052, 0, .36), (s * .085, 0, .365)] + [(s * (.085 + .045 * sin(a)), 0, .41 - .045 * cos(a)) for a in [pi / 2 * i / 5 for i in range(1, 6)]] + [(s * (.085 + .045 * cos(a)), 0, .665 + .045 * sin(a)) for a in [pi / 2 * i / 5 for i in range(0, 5)]] + [(s * .085, 0, .71), (s * .052, 0, .715)], .0115, (14, 9, 6)[L.Q], ("IRON", (255, 206, 160)) if L.Q == 0 else I, tol=.7)      # a ring that has had locks on it for years
        if L.Q == 0:
            for z in (.36, .715): b.ball((s * .0585, 0, z), .0165, 10, I)          # weld
    if L.Q == 0:
        for i in range(4):
            a = pi / 4 + i * pi / 2
            with b.at(.085 * cos(a), .085 * sin(a), .014): b.cyl(.011, 0, .010, 6, "CHROME", .002)
    return b

def phone_box():
    """call box on the -Y side of a pole that stands at the origin, strobe on a short arm above it; the arm turns round the pole too"""
    b = B(40); W = ("SASH", (232, 234, 238)); BL = ("SIGN", (28, 74, 158)); RD = ("SIGN", (196, 44, 48)); w, d, z0, z1 = .13, .115, .80, 1.28; yb = -.075; yf = yb - 2 * d
    b.box((-w, yf, z0), (w, yb, z1), W, .006); b.box((-w - .018, yf - .022, z1), (w + .018, yb + .006, z1 + .035), W, .006); b.box((-w - .008, yf - .006, z0 - .012), (w + .008, yb, z0 + .006), W, .003)
    with b.at(0, (yf + yb) / 2, 0): b.lathe([(.058, z1 + .034), (.058, z1 + .046), (.050, z1 + .050), (.050, z1 + .080), (.043, z1 + .096), (.024, z1 + .108), (0, z1 + .110)], 16, ("SIGN", (250, 251, 255)))
    b.box((-w + .016, yf - .004, z0 + .025), (w - .016, yf + .004, z1 - .035), BL, .002)
    with b.at(0, yf - .0045, 0, rx=90):
        b.face([(-.052, z0 + .085), (.052, z0 + .085), (.052, z0 + .180), (-.052, z0 + .180)], ("SIGN", (246, 247, 250)), .001)
        if L.Q < 2:
            with b.at(0, z1 - .078): b.text("EMERGENCY", .034, ("SIGN", (250, 250, 250)), bold=True, z=.0015)
            with b.at(0, z1 - .122): b.text("PUSH FOR HELP", .021, ("SIGN", (250, 250, 250)), bold=True, z=.0015)
        if L.Q == 0:
            with b.at(0, z0 + .132, .001): b.cyl(.021, 0, .011, 18, ("SIGN", (206, 38, 34)), .003); b.lathe([(.024, 0), (.024, .004), (.028, .004), (.028, 0)], 18, "CHROME")
            for i in range(5):
                for j in range(9): x, y = -.040 + j * .010, z0 + .215 + i * .011; b.face([(x - .0028, y - .0028), (x + .0028, y - .0028), (x + .0028, y + .0028), (x - .0028, y + .0028)], "DARK", .0012)
    for s in (-1, 1):                               # red panel with the word running up the side
        with b.at(s * (w + .0005), (yf + yb) / 2, (z0 + z1) / 2 - .01, rz=90 * s, rx=0):
            with b.at(rx=90):
                b.face([(-.072, -.205), (.072, -.205), (.072, .205), (-.072, .205)], RD, .001)
                if L.Q < 2:
                    with b.at(rz=90): b.text("EMERGENCY", .066, ("SIGN", (250, 250, 250)), bold=True, z=.0022)
    for z in (z0 + .06, z1 - .06): b.lathe([(.0575, z - .012), (.061, z - .012), (.061, z + .012), (.0575, z + .012)], 16, "ALU"); b.box((-.03, yb, z - .02), (.03, -.05, z + .02), "ALU", .003)
    # strobe: black socket on an arm, blue lens
    z = 1.98; b.rod((0, -.05, z), (0, -.20, z), .016, 10, I); b.lathe([(.0575, z - .03), (.066, z - .03), (.066, z + .03), (.0575, z + .03)], 16, I)
    with b.at(0, -.225, 0):
        b.lathe([(0, z - .125), (.018, z - .125), (.02, z - .12), (.024, z - .05), (.036, z - .03), (.040, z - .02), (.040, z + .045), (.036, z + .05), (0, z + .05)], 16, I); b.lathe([(.033, z + .05), (.034, z + .055), (.034, z + .125), (.030, z + .138), (.016, z + .146), (0, z + .148)], 16, ("SIGN", (92, 150, 255)))
    if L.Q == 0: b.tube([(.03, -.10, z0 - .01), (.035, -.10, z0 - .06), (.03, -.085, z0 - .10), (0, -.066, z0 - .12), (0, -.063, z0 - .30)], .008, 6, I)
    return b

def phone_pole():
    """plain steel post that carries a phone_box: 2.5 m, near white so that the instance's tint gives its paint (black at Kent, grey by the library)"""
    b = B(42); PT = ("PAINT", (255, 255, 255)); H = 2.50; b.lathe([(0, 0), (.115, 0), (.115, .014), (.066, .018), (.057, .03), (.057, H - .012), (.05, H), (0, H + .004)], 18, PT)
    if L.Q == 0:
        for i in range(4):
            with b.at(.09 * cos(pi / 4 + i * pi / 2), .09 * sin(pi / 4 + i * pi / 2), .014): b.cyl(.011, 0, .012, 6, "CHROME", .002)
    return b

def camera_pole():
    """black steel post with a white dome camera and two hooded floodlights; phone_box fits it"""
    b = B(42); H = 3.45; b.lathe([(0, 0), (.13, 0), (.13, .018), (.07, .022), (.0585, .035), (.057, .05), (.057, H - .02), (.06, H - .016), (.05, H), (0, H + .006)], 20, I)
    if L.Q == 0:
        for i in range(4):
            with b.at(.1 * cos(pi / 4 + i * pi / 2), .1 * sin(pi / 4 + i * pi / 2), .018): b.cyl(.013, 0, .014, 6, "CHROME", .002)
    z = 2.62; b.rod((-.15, 0, z), (.15, 0, z), .02, 10, I); b.lathe([(.0575, z - .05), (.07, z - .05), (.07, z + .05), (.0575, z + .05)], 16, I)
    for s in (-1, 1):
        with b.at(s * .20, -.02, z - .005, rz=s * 18, rx=24):
            b.box((-.075, -.17, -.035), (.075, .06, .035), I, .012); b.box((-.085, -.20, .028), (.085, -.02, .042), I, .004); b.box((-.06, -.174, -.024), (.06, -.169, .024), "GLASS")
            if L.Q == 0: [b.box((-.07 + .02 * i, .058, -.028), (-.062 + .02 * i, .085, .028), I) for i in range(8)]
    z = 3.12; b.rod((0, -.05, z), (0, -.22, z), .019, 10, "SASH"); b.box((-.05, -.075, z - .07), (.05, -.05, z + .07), "SASH", .004)
    with b.at(0, -.24, 0): b.lathe([(0, z - .115), (.03, z - .108), (.055, z - .085), (.066, z - .05)], 18, "GLASS"); b.lathe([(.066, z - .05), (.085, z - .05), (.09, z - .04), (.09, z + .02), (.078, z + .045), (.04, z + .055), (0, z + .056)], 20, "SASH")
    return b

def camera_tree(low=True):
    """black post crowned with a ring of bullet cameras, two more a metre below (476 and 480 s: 3.35 m; 1318 s)"""
    b = B(42); H = 3.35; b.lathe([(0, 0), (.13, 0), (.13, .018), (.07, .022), (.0585, .035), (.057, .05), (.057, H - .20), (.068, H - .19), (.068, H - .07), (.05, H - .05), (.05, H - .02), (0, H)], 18, I)
    def cam(a, z, dn, l=.17, r0=.06, r1=.20):
        ca, sa = cos(a), sin(a); b.rod((r0 * ca, r0 * sa, z), (r1 * ca, r1 * sa, z + .02), .014, 8, I)
        with b.at(r1 * ca, r1 * sa, z + .005, rz=a * 180 / pi + 90):
            with b.at(rx=90 + dn): b.lathe([(0, -.05), (.036, -.05), (.043, -.04), (.043, l - .03), (.050, l - .03), (.050, l), (.040, l)], 12, I); b.lathe([(.040, l - .004), (0, l - .002)], 12, "GLASS")
            if L.Q < 2: b.box((-.052, -l - .03, .040), (.052, .02, .050), I, .003)
    for i, a in enumerate((20, 95, 160, 215, 290)): cam(radians(a), H - .13 - .03 * (i % 2), 18 + 9 * (i % 3))
    cam(radians(205), 2.62, 20); cam(radians(-20), 2.32, 32)
    if L.Q == 0:
        for i in range(4):
            with b.at(.1 * cos(pi / 4 + i * pi / 2), .1 * sin(pi / 4 + i * pi / 2), .018): b.cyl(.013, 0, .014, 6, "CHROME", .002)
    return b

def arrow_stand():
    """temporary direction board on a thin post in a pyramid foot (896 s: board .44 x .30, foot .33 wide)"""
    b = B(42); b.lathe([(0, 0), (.225, 0), (.225, .035), (.21, .055), (.072, .235), (.055, .262), (.022, .268)], 4, "RUBBER", exact=True); b.lathe([(.015, .26), (.015, 1.24), (0, 1.242)], 10, I); W = ("SIGN", (238, 241, 248)); BL = ("SIGN", (38, 88, 164))
    b.box((-.22, -.026, 1.20), (.22, -.014, 1.50), W, .002); b.box((-.03, -.014, 1.21), (.03, .016, 1.25), I)
    if L.Q < 2:
        for s in (0, 180):
            with b.at(0, -.02, 1.355, rz=s):
                with b.at(0, -.0065, 0, rx=90): b.face([(-.17, -.034), (.10, -.034), (.10, -.045), (.172, 0), (.10, .045), (.10, .034), (-.17, .034)], BL, .0012)
    return b

def access_post():
    """blue plate with the wheelchair and three short paragraphs on a black post (944 s: plate .35 x .38, post .075)"""
    b = B(42); b.lathe([(0, 0), (.036, 0), (.036, 1.37), (.032, 1.385), (0, 1.388)], 16, I); BL = ("SIGN", (26, 84, 176)); W = ("SIGN", (236, 242, 252)); zc = 1.57
    with b.at(0, -.040, zc, rx=90): b.plate(rrect(.35, .38, .012, 2), .004, BL)
    b.box((-.03, -.040, 1.30), (.03, -.030, 1.72), "ALU")
    if L.Q < 2:
        with b.at(.105, -.0445, zc + .105, rx=90):
            k = .62; b.face(arc(-.012 * k, .098 * k, .021 * k, 0, 2 * pi, 12)[:-1], W, .0012); PP = lambda l: [(x * k, y * k, .001) for x, y in l]
            b.tube(PP([(-.010, .068), (-.004, -.002), (.050, -.004), (.068, -.066), (.088, -.062)]), 0, 4, W, flat=(.018 * k, .002), tol=0); b.tube(PP([(-.007, .036), (.042, .034)]), 0, 4, W, flat=(.014 * k, .002), tol=0)
            b.tube(PP([(-.012 + .068 * cos(a), -.045 + .068 * sin(a)) for a in [radians(118 + 235 * i / 14) for i in range(15)]]), 0, 4, W, flat=(.014 * k, .002), tol=0)
        with b.at(0, -.0445, zc, rx=90):
            for i, (t, y, h) in enumerate((("ACCESS TO KENT", .135, .022), ("AND PHILOSOPHY", .108, .022), ("HALLS", .081, .022), ("USE THE RAMP AT THE NORTH SIDE", .020, .0135), ("OF THE BUILDING", 0, .0135), ("FOR ASSISTANCE CALL", -.075, .0135), ("PUBLIC SAFETY", -.095, .0135))):
                with b.at(-.155, y): b.text(t, h, W, bold=i < 3, z=.001, align="LEFT")
    return b

def map_stand():
    """campus direction board: black angle-steel frame, grey-brown panel, lattice of two crosses to a tier below it (680, 936, 984 s: 2.05 m, .84 wide)"""
    b = B(40); BK = ("PAINT", (26, 25, 27)); PN = ("SIGN", (58, 50, 52)); W = ("SIGN", (206, 204, 202)); H = 2.05; w = .42; zp = 1.22
    for s in (-1, 1): b.box((s * w - .030, -.030, 0), (s * w + .030, .030, H), BK, .004); b.box((s * w - .075, -.075, 0), (s * w + .075, .075, .012), BK, .003)
    for z in (H - .025, zp, .82, .42, .05): b.box((-w, -.022, z - .022), (w, .022, z + .022), BK, .003)
    b.box((-.013, -.013, .05), (.013, .013, zp), BK)
    for z0, z1 in ((.05, .42), (.42, .82), (.82, zp)):
        for x0 in (-w + .02, 0):
            x1 = x0 + w - .02; b.tube([(x0, -.004, z0), (x1, -.004, z1)], 0, 4, BK, flat=(.022, .007), tol=0); b.tube([(x1, .004, z0), (x0, .004, z1)], 0, 4, BK, flat=(.022, .007), tol=0)
    b.box((-w + .045, -.012, zp + .045), (w - .045, .012, H - .065), PN, .002)
    if L.Q < 2:
        for s in (0, 180):
            with b.at(rz=s):
                with b.at(0, -.0125, 0, rx=90):
                    with b.at(0, H - .165): b.text("C O L U M B I A", .058, W, z=.001, font="/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
                    for i, (t, a) in enumerate((("AVERY", 0), ("INTERNATIONAL AFFAIRS", 0), ("EAST CAMPUS", 0), ("FACULTY HOUSE", 1))):
                        y = H - .26 - .075 * i
                        with b.at(-.27, y): b.text(t, .034, W, z=.001, align="LEFT")
                        if not a: b.face([(-.335, y + .004), (-.310, y + .004), (-.310, y - .004), (-.292, y + .012), (-.310, y + .028), (-.310, y + .020), (-.335, y + .020)], W, .001)
    return b

def tree_spot():
    """little floodlight on a stake that lights a trunk from the bed (1292, 1300 s)"""
    b = B(42); GY = ("PAINT", (112, 122, 138)); b.cyl(.012, 0, .17, 8, I); b.lathe([(0, 0), (.05, 0), (.05, .015), (.014, .025)], 12, I)
    with b.at(0, 0, .22, rx=52):
        b.lathe([(0, -.10), (.052, -.10), (.062, -.085), (.066, .06), (.085, .075), (.085, .11), (.078, .115)], 16, GY); b.lathe([(.078, .108), (0, .112)], 16, "GLASS")
        if L.Q == 0: [b.box((-.064, -.006, -.09 + .028 * i), (.064, .078, -.082 + .028 * i), GY, .002) for i in range(5)]
    b.box((-.075, -.012, .15), (.075, .012, .17), I); [b.box((s * .072 - .004, -.012, .15), (s * .072 + .004, .012, .24), I) for s in (-1, 1)]
    return b

def cone_sign():
    """portable blue sign on a black conical rubber foot (1920 s)"""
    b = B(42); b.lathe([(0, 0), (.21, 0), (.21, .03), (.19, .045), (.06, .30), (.035, .34), (.025, .36)], 18, "RUBBER"); b.lathe([(.02, .34), (.02, 1.55), (.016, 1.56), (0, 1.562)], 12, I); BL = ("SIGN", (34, 92, 176)); W = ("SIGN", (246, 248, 252))
    b.box((-.19, -.032, 1.02), (.19, -.022, 1.56), BL, .002)
    if L.Q < 2:
        with b.at(0, -.0325, 0, rx=90):
            for i, (t, s) in enumerate((("COVID-19", .062), ("TESTING", .062), ("SITE", .062))):
                with b.at(0, 1.45 - .09 * i): b.text(t, s, W, bold=True)
            b.face([(-.11, 1.12), (.03, 1.12), (.03, 1.085), (.11, 1.14), (.03, 1.195), (.03, 1.16), (-.11, 1.16)], W, .0012)
    return b

def plaza_lamp():
    """twin box lights on a square dark bronze post, lamps of the plaza before Pupin (500, 508, 528 s and the shadows in the aerial; 3.65 m in the lidar, 1.74 m across)"""
    b = B(42); BZ = ("PAINT", (62, 56, 52)); H = 3.65; b.box((-.074, -.074, 0), (.074, .074, H - .04), BZ, .010); b.box((-.088, -.088, 0), (.088, .088, .05), BZ, .006)
    b.box((-.24, -.035, H - .165), (.24, .035, H - .085), BZ, .004)
    for s in (-1, 1):
        x0, x1 = sorted((s * .20, s * .87)); b.box((x0, -.28, H - .22), (x1, .28, H - .02), BZ, .014); b.box((x0 + .02, -.26, H - .025), (x1 - .02, .26, H), BZ, .010)
        b.box((x0 + .05, -.24, H - .226), (x1 - .05, .24, H - .218), ("GLOBE", (255, 255, 175)))
        if L.Q == 0: b.box((x0 + .03, -.262, H - .230), (x0 + .05, .262, H - .216), BZ); b.box((x1 - .05, -.262, H - .230), (x1 - .03, .262, H - .216), BZ)
    if L.Q == 0: b.box((-.045, -.078, .30), (.045, -.072, .52), BZ, .002)
    return b

def lobed(n, d, z0, z1, sharp=1.5):
    """n fat lobes with cuts d deep between them, fading out at z0 and z1"""
    zm = (z0 + z1) / 2; zh = (z1 - z0) / 2
    return lambda a, r, z: r - d * max(0, 1 - ((z - zm) / zh) ** 2) ** .7 * (1 - abs(cos(a * n / 2))) ** sharp
def eagle(b, z, m, k=1.):
    """little eagle on a ball, wings straight up: what looks like a fork from the path"""
    P = lambda *q: [(x * k, y * k, z + h * k) for x, y, h in q]
    with b.at(0, 0, z): b.ball((0, 0, .030 * k), .036 * k, 12, m)
    b.tube(P((0, .034, .050), (0, .022, .078), (0, .004, .112), (0, -.014, .140), (0, -.026, .158)), [.010 * k, .026 * k, .032 * k, .024 * k, .013 * k], 10, m, tol=.4)
    b.tube(P((0, -.022, .152), (0, -.034, .170), (0, -.048, .174), (0, -.060, .166)), [.014 * k, .017 * k, .012 * k, .003 * k], 8, m, tol=.4)
    b.tube(P((0, .030, .066), (0, .048, .030), (0, .056, .006)), 0, 4, m, flat=(.036 * k, .010 * k), tol=0)      # tail
    for s in (-1, 1):
        for i in range((6, 4, 2)[L.Q]):
            u = i / 5 if L.Q == 0 else i / 3 if L.Q == 1 else i; y = .000 + .030 * u; top = .335 - .125 * u; o = .098 - .030 * u
            b.tube(P((s * .016, y, .105 - .02 * u), (s * (.050 + .012 * u), y + .004, .150 - .02 * u), (s * (.066 + .008 * u), y + .010, .215 - .05 * u), (s * o, y + .012, top)), [.013 * k, .019 * k, .017 * k, .005 * k], 5, m, tol=.3)
def claw(b, a, m):
    """one of the four low feet at Havemeyer's door: a thick leafy knee from under the plate, a short shin, a broad lion's paw; half a garland with its rosette to the next foot"""
    with b.at(rz=a):
        T = lambda p, r, n=8, k=3: b.tube(bez(p, k), [r[min(i // k, len(r) - 1)] + (r[min(i // k + 1, len(r) - 1)] - r[min(i // k, len(r) - 1)]) * (i % k) / k for i in range(len(bez(p, k)))], n, m, tol=.3) if L.Q == 0 else b.tube(p, r, n, m, tol=.5)
        T([(.12, 0, .262), (.20, 0, .285), (.275, 0, .272), (.322, 0, .222), (.326, 0, .160), (.318, 0, .108), (.338, 0, .070), (.362, 0, .052)], [.060, .082, .088, .080, .064, .056, .058, .056], 12)
        b.ball((.380, 0, .046), .064, 12, m, rz=.046)
        for s_ in (-1, 1):                                                                              # garland: from the knee down to the middle between two feet
            c = .7071; q = [(.270, s_ * .060, .235), (.262, s_ * .115, .185), (.235, s_ * .165, .152), (.205 * c * 1.32, s_ * .205 * c * 1.32, .142)]; T(q, [.030, .036, .042, .044], 8)
        if L.Q < 2:
            for t in (-1.2, -.4, .4, 1.2): b.tube([(.376, t * .026, .070), (.414, t * .034, .056), (.438, t * .037, .018)], [.019, .024, .013], 7, m, tol=.4)
            for s_ in (-1, 1):                                                                      # acanthus on both cheeks, its tips curling out
                T([(.17, s_ * .055, .262), (.235, s_ * .085, .262), (.292, s_ * .108, .252), (.334, s_ * .126, .268), (.348, s_ * .132, .292), (.336, s_ * .126, .306)], [.034, .050, .048, .036, .022, .012])
                T([(.25, s_ * .066, .205), (.302, s_ * .092, .182), (.344, s_ * .110, .186), (.368, s_ * .116, .208), (.362, s_ * .112, .224)], [.028, .044, .036, .022, .010])
                T([(.290, s_ * .050, .142), (.330, s_ * .076, .112), (.366, s_ * .090, .114), (.386, s_ * .094, .132)], [.022, .034, .025, .010])
            T([(.325, 0, .262), (.368, 0, .258), (.398, 0, .232), (.398, 0, .206), (.380, 0, .198)], [.040, .040, .032, .022, .012])      # the scroll's own curl to the front
            with b.at(rz=45):                                                                       # rosette where two garlands meet
                b.ball((.300, 0, .150), .022, 7, m)
                for k in range(7 if L.Q == 0 else 5): t = 2 * pi * k / (7 if L.Q == 0 else 5); b.ball((.288, .043 * cos(t), .150 + .043 * sin(t)), .024, 6, m)
def fold(n, z0, z1):
    """bunch of n broad leaves folded over: a deep cut between two leaves that opens downwards, five ribs on each"""
    def f(a, r, z):
        u = (a * n / (2 * pi)) % 1; q = min(u, 1 - u) * 2; w = max(0, min(1, (z1 - z) / (z1 - z0))); return r - .055 * w * max(0, 1 - q / (.10 + .30 * w * w)) ** .8 - .0065 * min(1, w * 3) * (.5 + .5 * cos(u * 5 * 2 * pi)) * (q > .12)
    return f
def door_lamp(foot="bell", top=True, dark=False):
    """green bronze standards at the doors (September film 1362 to 1370, 1446, 1566; photographs of 4 Dec 2026): middle of the globe 3.30 m up, globe .46, 4.28 m in all with the eagle"""
    b = B(40); o = B(16); W = V = ("VERDIGRIS", (182, 252, 218)); G = ("VERDIGRIS", (150, 142, 124))
    if dark: V = ("VERDIGRIS", (170, 232, 250)); W = ("VERDIGRIS", (255, 188, 202))      # Lewisohn: grey shaft over a teal foot, holder nearly black
    f = .84 if dark else 1.; D = ("BRONZE", (150, 132, 120)) if dark else V; zg = 3.30; R = .23
    if foot == "bell":
        o.lathe([(r * f, z) for r, z in [(0, 0), (.485, 0), (.485, .034), (.476, .052), (.456, .066), (.446, .070), (.446, .090), (.436, .100), (.424, .104), (.396, .238), (.396, .246), (.408, .252), (.418, .266), (.418, .284), (.408, .298), (.396, .302), (.396, .314), (.386, .326), (.360, .330)]], 8, V, exact=True, tol=.2, a0=pi / 8, a1=2 * pi + pi / 8)      # eight-sided plinth in two steps
        b.lathe([(r * (1 + (f - 1) * min(1, max(0, (r - .20) / .15))), z) for r, z in [(.372, .322), (.366, .345), (.340, .372), (.300, .398), (.250, .418), (.195, .432), (.160, .446), (.150, .462), (.158, .474), (.190, .484), (.205, .498), (.207, .514), (.196, .528), (.165, .540), (.130, .552), (.108, .566), (.103, .580)]], 36, V)      # dome, waist, saucer
    else:
        b.lathe([(0, .120), (.075, .128), (.130, .165), (.165, .225), (.190, .285), (.205, .305), (.240, .312), (.258, .320), (.263, .331), (.261, .345), (.250, .354), (.238, .358), (.236, .370), (.222, .378), (.205, .392), (.186, .418), (.180, .426), (.168, .430), (.150, .442), (.134, .458), (.127, .470), (.123, .486), (.127, .498), (.122, .506)], 40, V)      # bowl between the feet, plate in two steps, waist (heights and widths from 1362 and 1366)
        [claw(b, a, V) for a in (0, 90, 180, 270)]
        b.lathe([(.122, .506), (.150, .508), (.176, .520), (.197, .545), (.208, .575), (.209, .600), (.199, .625), (.176, .647), (.145, .662), (.115, .671), (.094, .676)], 112, V, rf=fold(8, .506, .665), exact=L.Q == 0, tol=2)
    lo = foot != 'bell'; N = (lambda z: .675 + (z - .796) * .6) if lo else (lambda z: z); zs, zr = (N(1.014), 1.20) if lo else (1.014, 1.480)      # Havemeyer's stand lower: neck pressed together, ring of the shaft at 1.21 m
    if not lo: b.lathe([(.103, .580), (.128, .592), (.170, .612), (.206, .642), (.224, .676), (.226, .706), (.212, .738), (.184, .762), (.150, .778), (.112, .788), (.098, .796)], 90, V, rf=lobed(10, .040, .585, .800, 2.2), exact=L.Q == 0, tol=2)      # vase of ten fat lobes
    b.lathe([(r, N(z)) for r, z in [(.098, .796), (.108, .804), (.110, .816), (.100, .826), (.092, .834), (.092, .870), (.096, .882), (.096, .940), (.090, .950), (.092, .962), (.108, .972), (.112, .986), (.106, .998), (.094, 1.006), (.085, 1.014)]], 28, V)
    if L.Q == 0:                                                                                    # tongues round the neck
        for i in range(8):
            with b.at(rz=i * 45): b.tube([(.094, 0, N(.846)), (.104, 0, N(.890)), (.102, 0, N(.930)), (.092, 0, N(.945))], [.008, .013, .013, .004], 5, V, tol=0)
    b.lathe([(.085, zs), (.0835, zr)], 28, W, rf=(lambda a, r, z: r), exact=L.Q == 0, tol=1); b.lathe([(.0835, zr), (.090, zr + .006), (.0905, zr + .018), (.084, zr + .026)], 28, W)
    if L.Q == 0:                                                                                    # thin vine in relief winding round the lower drum
        for q in range(3): b.tube([(.0845 * cos(t), .0845 * sin(t), zs + .02 + (zr - zs - .04) * i / 22) for i in range(23) for t in [q * 2 * pi / 3 + 2.6 * i / 22 + .35 * sin(i * 1.4)]], .0055, 4, W, tol=0)
    b.lathe([(.0825, zr + .026), (.0815, zr + .05), (.0655, 2.655), (.0650, 2.675)], 80, W, rf=flutes(20, .0050, zr + .04, 2.66), exact=L.Q == 0, tol=3)
    b.lathe([(.0650, 2.675), (.078, 2.683), (.082, 2.696), (.076, 2.708), (.062, 2.716), (.060, 2.728), (.076, 2.738), (.084, 2.752), (.078, 2.766), (.062, 2.776), (.058, 2.790)], 28, W)
    b.lathe([(.058, 2.790), (.062, 2.830), (.074, 2.870), (.094, 2.900), (.100, 2.912), (.090, 2.920)], 48, V, rf=lobed(8, .020, 2.79, 2.93), exact=L.Q == 0, tol=2)      # leaf capital
    b.lathe([(.075, 2.914), (.110, 2.926), (.160, 2.938), (.196, 2.952), (.212, 2.968), (.213, 2.982), (.204, 2.992), (.160, 3.004), (.110, 3.012), (.094, 3.022), (.092, 3.034), (.106, 3.044), (.116, 3.058), (.112, 3.072), (.102, 3.080), (.104, 3.092), (.120, 3.104), (.120, 3.116), (.108, 3.120), (0, 3.120)], 40, D)      # drip dish, holder
    b.lathe([(R * sin(a), zg - R * cos(a)) for a in [pi * (.150 + .850 * i / 24) for i in range(25)]], 44, ("GLOBE", (255, 255, 225)), tol=.4)
    if not top: return [b, o]
    t = zg + R; b.lathe([(.140, t - .064), (.146, t - .058), (.146, t - .046), (.130, t - .036), (.136, t - .026), (.150, t - .016), (.152, t - .006), (.140, t + .004), (.090, t + .012), (.050, t + .022), (.032, t + .036)], 40, G, rf=lobed(20, .009, t - .036, t + .004), exact=L.Q == 0, tol=1)      # crown
    b.lathe([(.032, t + .036), (.034, t + .060), (.052, t + .078), (.058, t + .084), (.046, t + .090), (.027, t + .094), (.024, t + .110), (.0215, t + .300), (.026, t + .318), (.042, t + .332), (.046, t + .338), (.036, t + .344), (.022, t + .350)], 24, G, rf=lobed(6, .008, t + .060, t + .092), exact=L.Q == 0, tol=.6)
    eagle(b, t + .345, G, 1.16); return [b, o]
def campus_lamp_bronze(): return door_lamp()
def campus_lamp_claw(): return door_lamp("claw")
def campus_lamp_ball(): return door_lamp("bell", False, True)

def chain_bollard():
    """short stout post on the pale kerb south of the chapel court (860, 864, 868 s: .68 m high, .12 thick)"""
    b = B(45); b.lathe([(0, 0), (.060, 0), (.060, .655), (.056, .670), (.046, .679), (0, .681)], 22, I)
    if L.Q == 0:
        for s in (-1, 1): b.tube([(s * .068 + .015 * cos(a), 0, .575 + .017 * sin(a)) for a in [2 * pi * i / 10 for i in range(10)]], .0045, 5, I, closed=True)
    return b

def door_post():
    """black pedestal with the blue push plate that opens a door (1760 to 1768 s, right of Butler's entrance)"""
    b = B(42); H = 1.06; w = .105; b.box((-w, -.09, 0), (w, .09, H - .03), I, .008); b.box((-w - .006, -.096, H - .03), (w + .006, .096, H), I, .006); b.box((-.058, -.0955, H - .20), (.058, -.089, H - .085), ("SIGN", (34, 92, 186)), .002)
    if L.Q < 2:
        with b.at(-.016, -.0962, H - .118, rx=90): W = ("SIGN", (236, 242, 252)); b.face(arc(0, 0, .008, 0, 2 * pi, 12)[:-1], W, .001); b.tube([(0, -.012, .001), (.002, -.038, .001), (.022, -.040, .001), (.030, -.062, .001)], 0, 4, W, flat=(.006, .001), tol=0); b.tube([(-.002 + .024 * cos(a), -.046 + .024 * sin(a), .001) for a in [radians(118 + 235 * i / 12) for i in range(13)]], 0, 4, W, flat=(.005, .001), tol=0)
    return b

def pole_banner():
    """cloth banner on two arms, fits an nyc_lamp; hangs on its -y side from 5.4 to 7.5 m (1638, 1640 s)"""
    b = B(42); W = ("SIGN", (226, 230, 236)); D = ("SIGN", (84, 92, 106)); x0, x1 = -.94, -.12
    with b.at(rz=90):
        for z in (5.40, 7.52): b.rod((-.98, 0, z), (0, 0, z), .013, 8, "ALU"); b.lathe([(.082, z - .04), (.092, z - .04), (.092, z + .04), (.082, z + .04)], 12, "ALU")
        b.box((x0, -.004, 5.42), (x1, .004, 7.50), W, .001)
        for s in (0, 180):
            with b.at((x0 + x1) / 2, 0, 0, rz=s):
                with b.at(0, -.0045, 0, rx=90):
                    b.face([(-.385, 5.80), (.385, 5.80), (.385, 7.46), (-.385, 7.46)], D, .0005)
                    if L.Q < 2:
                        with b.at(0, 5.56): b.text("COLUMBIA", .085, ("SIGN", (60, 100, 170)), z=.001, font="/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")
    return b

def avenue_pole(arm=True, names=True, signals=True):
    """black ornamental street pole of W 116th Street and Amsterdam (1040 s: 9.5 m, lamp on a 3.1 m bracket at 8.7 m, foot .5 m); all arms on its -y side. arm: signal on a mast arm, else heads clamped to the pole"""
    from street_nyc import head, walker, octo, YEL, BLK as BK
    b = B(35); c = B(42)
    octo(b, [(0, 0), (.262, 0), (.262, .10), (.250, .125), (.232, .150), (.226, .20), (.196, .98), (.200, 1.02), (.200, 1.08), (.184, 1.12), (.160, 1.17), (.152, 1.22), (.158, 1.25), (.158, 1.29), (.140, 1.33), (.112, 1.38)], I)
    if L.Q == 0:
        for i in range(8):                                                                         # sunk panels of the casing
            with b.at(rz=i * 45 + 22.5): b.box((.188, -.052, .28), (.2015, .052, .30), I); b.box((.175, -.050, .86), (.1905, .050, .88), I)
        with b.at(0, -.198, .52, rx=87): b.plate(rrect(.12, .30, .012, 2), .012, I, bev=.003)
    b.lathe([(.110, 1.38), (.108, 1.42), (.076, 6.55)], 48, I, rf=flutes(16, .005, 1.46, 6.5), exact=L.Q == 0, tol=2)
    b.lathe([(.076, 6.55), (.092, 6.58), (.100, 6.62), (.092, 6.66), (.078, 6.70), (.074, 6.74), (.066, 8.50), (.082, 8.53), (.092, 8.57), (.092, 8.83), (.080, 8.87), (.060, 8.92), (.046, 8.98), (.050, 9.04), (.066, 9.10), (.070, 9.16), (.058, 9.23), (.030, 9.29), (.016, 9.36), (0, 9.50)], 20, I, tol=.5)
    # bracket: straight tube, brace below it, two scrolls
    b.tube([(0, 0, 8.70), (0, -3.10, 8.70)], .030, 10, I); b.tube(bez([(0, -.06, 7.72), (0, -.16, 8.10), (0, -.46, 8.42), (0, -.98, 8.68)], (8, 4, 1)[L.Q]), .017, 6, I)
    if L.Q < 2:
        for y, z, r, k in ((-.30, 8.555, .115, 1), (-.62, 8.60, .072, -1)): b.tube([(0, y + k * r * (1 - .72 * i / 16) * cos(1.2 + i * .52), z + r * (1 - .72 * i / 16) * sin(1.2 + i * .52)) for i in range(17)], .010, 5, I, tol=1)
    # pendent lantern: canopy, skirt, glass drop
    with b.at(0, -3.06, 8.70):
        b.lathe([(0, .16), (.022, .13), (.038, .08), (.050, .02), (.046, -.05), (.052, -.10), (.080, -.15), (.128, -.19), (.170, -.235), (.205, -.29), (.212, -.31), (.196, -.316), (0, -.316)], 24, I, tol=.5); b.lathe([(.186, -.312), (.190, -.36), (.180, -.43), (.150, -.505), (.100, -.565), (.045, -.595), (0, -.60)], 24, "GLOBE", tol=.5)
    if not signals: return b
    # walking figure in its box, push button
    with c.at(0, -.30, 2.85, rx=90):
        c.box((-.21, -.21, -.1), (.21, .21, .05), YEL, .014); c.box((-.185, -.185, .05), (.185, .185, .056), BK)
        with c.at(0, 0, .056): walker(c, ("SIGN", (250, 250, 245)), 1.15)
    for z in (2.7, 3.0): c.tube([(0, -.05, z), (0, -.24, z)], .02, 6, I)
    if L.Q == 0:
        with c.at(0, -.118, 1.62, rx=90): c.box((-.05, -.08, -.02), (.05, .08, .04), YEL, .01)
    GR = ("SIGN", (0, 98, 62)); W = ("SIGN", (240, 244, 240)); F = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    def name(t, w, h, size):
        for s in (90, -90):
            with c.at(rz=s):
                with c.at(0, -.006, 0, rx=90):
                    c.plate(rrect(w, h, .02, 2), .005, GR, bev=0)
                    if L.Q < 2: c.text(t, size, W, z=.0065, font=F)
    if arm:
        c.tube([(0, 0, 5.75), (0, -1.2, 5.92), (0, -4.1, 6.05)], .042, 10, I, tol=0); c.tube([(0, 0, 6.60), (0, -2.6, 6.02)], .009, 5, I); c.lathe([(.088, 5.6), (.100, 5.62), (.100, 5.88), (.088, 5.9)], 14, I); c.box((-.05, -3.86, 6.09), (.05, -3.74, 5.96), I, .008); c.tube([(0, -3.8, 6.03), (0, -3.8, 5.2)], .024, 8, I)
        for s in (1, -1):
            with c.at(s * .2, -3.8, 5.58, rx=90, rz=90 * s): head(c, 0)
        if not names: return [b, c]
        with c.at(0, -1.55, 5.62): name("W 116 St", 1.35, .36, .21)
        for y in (-1.05, -2.05): c.tube([(0, y, 5.80), (0, y, 5.95)], .008, 4, I)
    else:
        for z in (4.72, 5.42): c.tube([(0, 0, z), (0, -.30, z)], .02, 6, I)
        for s in (1, -1):
            with c.at(s * .2, -.32, 5.08, rx=90, rz=90 * s): head(c, 0)
        with c.at(0, -.62, 4.05): name("Amsterdam Av", 1.02, .23, .125)
        for z in (3.97, 4.13): c.tube([(0, -.05, z), (0, -.14, z)], .012, 5, I)
    return [b, c]

def crossing_sign():
    """yellow diamond with a walker for a pole of radius .1 (1040 s, north-west corner)"""
    from street_nyc import walker
    b = B(42); Y = ("SIGN", (250, 190, 20)); K = ("SIGN", (24, 24, 24))
    with b.at(0, -.115, 5.45, rx=90):
        with b.at(rz=45): b.plate(rrect(.76, .76, .04, 3), .003, Y, bev=0)
        with b.at(0, 0, .0035): walker(b, K, 2.3)
    for z in (5.3, 5.6): b.box((-.05, -.115, z - .015), (.05, -.05, z + .015), "ALU")
    return b

TOP = lambda z, r=.42: {"look": (0, 0, z), "r": r, "d": (-.5, -1, -.05)}
T = dict(
    campus_lamp=dict(fn=campus_lamp, dist=(16, 25, 420), views=[{"r": 2.7}, {"look": (0, 0, .65), "r": .78, "d": (-.5, -1, .25)}, TOP(3.82, .40)]),
    campus_lamp_b=dict(fn=campus_lamp_b, dist=(16, 25, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.82, .40)]),
    campus_lamp_c=dict(fn=campus_lamp_c, dist=(16, 25, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.82, .40)]),
    campus_lamp_bronze=dict(fn=campus_lamp_bronze, dist=(16, 48, 420), views=[{"r": 2.3}, {"look": (0, 0, .5), "r": .62, "d": (-.5, -1, .25)}, {"look": (0, 0, 3.55), "r": .85, "d": (-.5, -1, -.05)}]), campus_lamp_claw=dict(fn=campus_lamp_claw, dist=(16, 48, 420), views=[{"r": 2.3}, {"look": (0, 0, .5), "r": .62, "d": (-.5, -1, .25)}, {"look": (0, 0, 3.55), "r": .85, "d": (-.5, -1, -.05)}]), campus_lamp_ball=dict(fn=campus_lamp_ball, dist=(16, 48, 420), views=[{"r": 2.3}, {"look": (0, 0, .5), "r": .62, "d": (-.5, -1, .25)}, {"look": (0, 0, 3.55), "r": .85, "d": (-.5, -1, -.05)}]), chain_bollard=dict(fn=chain_bollard, dist=(9, 30, 200), views=[{}]), door_post=dict(fn=door_post, dist=(12, 40, 200), views=[{}]), pole_banner=dict(fn=pole_banner, dist=(25, 80, 300), collide=False, views=[{"look": (0, -.5, 6.4), "r": 1.4, "d": (-1, -.3, -.2)}]),
    plaza_lamp=dict(fn=plaza_lamp, dist=(20, 70, 420), views=[{}, {"look": (0, 0, 3.5), "r": .9, "d": (-.5, -1, -.2)}]),
    avenue_pole=dict(fn=avenue_pole, dist=(30, 100, 600), views=[{}, {"look": (0, -1.6, 8.6), "r": 1.9, "d": (1, -.3, -.1)}, {"look": (0, 0, .75), "r": 1.0}, {"look": (0, -2.4, 5.6), "r": 2.2, "d": (1, -.4, 0)}]),
    avenue_lamp=dict(fn=lambda: avenue_pole(signals=False), dist=(30, 100, 600), views=[{}]), avenue_mast=dict(fn=lambda: avenue_pole(names=False), dist=(30, 100, 600), views=[{}, {"look": (0, -2.4, 5.6), "r": 2.2, "d": (1, -.4, 0)}]),
    avenue_pole_b=dict(fn=lambda: avenue_pole(False), dist=(30, 100, 600), views=[{}, {"look": (0, -.2, 4.4), "r": 1.6, "d": (1, -.5, 0)}]), crossing_sign=dict(fn=crossing_sign, dist=(30, 90, 300), collide=False, views=[{"look": (0, -.1, 5.45), "r": .7}]),
    chain_post=dict(fn=chain_post, dist=(9, 30, 220), views=[{}, {"look": (0, 0, .93), "r": .15}]),
    bike_post=dict(fn=bike_post, dist=(12, 40, 240), views=[{}, {"look": (0, 0, .1), "r": .22}]),
    phone_box=dict(fn=phone_box, dist=(14, 45, 260), collide=False, views=[{"r": .85}, {"look": (0, -.15, 1.08), "r": .42, "d": (-.5, -1, .1)}, {"look": (0, -.2, 2.0), "r": .25, "d": (-.7, -1, .1)}]),
    camera_tree=dict(fn=camera_tree, dist=(16, 50, 300), views=[{}, {"look": (0, 0, 3.1), "r": .5, "d": (-.5, -1, -.1)}]),
    phone_pole=dict(fn=phone_pole, dist=(14, 45, 260), views=[{}]), camera_pole=dict(fn=camera_pole, dist=(16, 50, 300), views=[{}, {"look": (0, -.1, 2.9), "r": .5, "d": (-.5, -1, -.1)}]),
    map_stand=dict(fn=map_stand, dist=(16, 50, 280), views=[{}, {"look": (0, 0, 1.6), "r": .5, "d": (-.3, -1, .05)}]), tree_spot=dict(fn=tree_spot, dist=(9, 28, 90), collide=False, views=[{}]),
    arrow_stand=dict(fn=arrow_stand, dist=(14, 45, 200), views=[{}]), access_post=dict(fn=access_post, dist=(14, 45, 200), views=[{}, {"look": (0, 0, 1.5), "r": .22, "d": (-.2, -1, 0)}]), cone_sign=dict(fn=cone_sign, dist=(14, 45, 200), views=[{}]))
if __name__ == "__main__": run(T)
