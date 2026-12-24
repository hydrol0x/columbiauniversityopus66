"""Posts of the campus, measured in the film and in the aerial photograph's shadows.  blender -b --python tools/blender/b_posts.py -- OUTDIR [names]
campus_lamp    4.20 m  College Walk, South Field, the courts (tops in the lidar 4.0 to 4.3 m): flanged foot, fluted casing 1.07 m high, collar, slim shaft, deep cup, ribbed glass acorn
campus_lamp_b  4.20 m  Low, Butler, the upper campus: two stacked mouldings, one stout shaft, the same cup and glass
campus_lamp_c  4.20 m  Uris and Schapiro: vase foot, slim shaft, shallow dish
campus_lamp_bronze  4.1 m (globe at 3.20)  green standards of the chapel court, Schermerhorn, Philosophy
avenue_pole    9.5 m   black street poles with bracket lamps at Amsterdam and 116th; avenue_pole_b the same with its signals on the pole, avenue_lamp the lamp alone, avenue_mast with a signal arm and no street names
plaza_lamp     3.75 m  the plaza before Pupin: square post, twin box lights
chain_post 1.0 m, bike_post .92 m, phone_box (emergency telephone with its strobe, strapped to a pole of radius .057), camera_pole 3.4 m, arrow_stand 1.5 m, access_post 1.76 m, map_stand 2.05 m, lawn_light .62 m, cone_sign 1.56 m"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; BLK = ("PAINT", (34, 35, 37))

def flutes(n, depth, z0=-9, z1=99):
    def f(a, r, z):
        u = (a * n / (2 * pi)) % 1; k = max(0, 1 - (abs(u - .5) / .42) ** 2.2); return r - depth * k * (z0 <= z <= z1)
    return f
# glass from its seat in the cup: bowl spreading to a shoulder a little over half way up, domed lid, finial (Vergara 21281r; film at 124 s and 388 s)
GLASS = [(.112, -.012), (.118, .03), (.129, .09), (.141, .15), (.150, .20), (.154, .222), (.153, .236), (.146, .246), (.139, .262), (.124, .292), (.101, .318), (.074, .336), (.05, .345), (.036, .351), (.032, .358), (.038, .368), (.041, .38), (.036, .393), (.022, .403), (.013, .412), (0, .42)]
def glass(b, z, k=1.):
    n = 40; b.lathe([(r * k, z + h * k) for r, h in GLASS], n, "GLOBE", rf=(lambda a, r, zz: r * (1 + (.018 if int(round(a / (2 * pi) * n)) % 2 else -.018) * (zz < z + .33 * k))) if L.Q == 0 else None, exact=L.Q == 0, tol=.5)
def cup(b, z, h, r0):
    """tapering fitter, rim up; r0 = radius of the shaft it stands on"""
    p = [(r0, z - .03), (r0 + .012, z - .022), (r0 + .015, z - .010), (r0 + .012, z), (r0 + .004, z + .012), (r0 + .006, z + .05 * h / .4), (r0 + .020, z + .12 * h / .4), (r0 + .040, z + .20 * h / .4), (.103, z + .285 * h / .4), (.112, z + h - .075), (.114, z + h - .06), (.123, z + h - .052), (.127, z + h - .04), (.127, z + h - .008), (.122, z + h), (.114, z + h), (.108, z + h - .02), (.10, z + h - .05), (0, z + h - .055)]
    b.lathe(p, 28, I, tol=.5)

def campus_lamp(H=4.20):
    b = B(40); zg = H - .42; hc = .41; zc = zg - hc
    b.lathe([(0, 0), (.150, 0), (.153, .012), (.153, .045), (.146, .058), (.140, .066), (.142, .085), (.139, .105), (.130, .122), (.1235, .135), (.1215, .15)], 28, I)
    b.lathe([(.1215, .15), (.1215, .175), (.1125, .915), (.1125, .935)], 72, I, rf=flutes(18, .0105, .165, .925), exact=L.Q == 0, tol=3)
    b.lathe([(.1125, .935), (.121, .942), (.128, .952), (.130, .964), (.128, .976), (.120, .985), (.102, 1.000), (.086, 1.022), (.076, 1.050), (.073, 1.072), (.079, 1.080), (.094, 1.086), (.101, 1.094), (.103, 1.104), (.101, 1.114), (.092, 1.121), (.077, 1.136), (.067, 1.158), (.063, 1.18)], 32, I)      # two dished rings, .14 m apart, each with a hollow neck over it (autumn 2026: 1454, 1462, 1486, 1526, 1582)
    b.lathe([(.063, 1.18), (.0625, 1.20), (.0490, zc - .06), (.0485, zc - .03)], 60, I, rf=flutes(12, .0068, 1.19, zc - .05), exact=L.Q == 0, tol=3); cup(b, zc, hc, .0485)
    if L.Q == 0:
        with b.at(0, -.1195, .60, rx=90): b.plate(rrect(.10, .34, .018, 2), .006, I, bev=.002)          # hand-hole cover
        for i in range(4):
            with b.at(rz=45 + i * 90): b.box((.128, -.012, .045), (.150, .012, .06), I, .004)
    glass(b, zg); return b

def campus_lamp_b():
    b = B(40); H = 4.20; zg = H - .42; hc = .39; zc = zg - hc
    b.lathe([(0, 0), (.150, 0), (.153, .01), (.153, .035), (.147, .05), (.139, .058), (.137, .075), (.146, .088), (.150, .104), (.147, .122), (.136, .134), (.122, .146), (.113, .165), (.110, .19), (.113, .212), (.122, .222), (.128, .236), (.128, .254), (.121, .266), (.114, .272), (.119, .28), (.121, .292), (.117, .304), (.104, .314), (.094, .33), (.088, .35)], 28, I)
    b.lathe([(.088, .35), (.0865, .38), (.060, zc - .06), (.0595, zc - .03)], 64, I, rf=flutes(16, .004, .37, zc - .05), exact=L.Q == 0, tol=3); cup(b, zc, hc, .0595)
    if L.Q == 0:
        for i in range(4):
            with b.at(rz=45 + i * 90): b.box((.126, -.012, .035), (.149, .012, .052), I, .004)
    glass(b, zg); return b

def campus_lamp_c():
    b = B(40); H = 4.20; k = 1.06; zg = H - .42 * k; hc = .15; zc = zg - hc
    b.lathe([(0, 0), (.178, 0), (.182, .012), (.182, .055), (.176, .066), (.160, .074), (.146, .088), (.134, .115), (.127, .145), (.124, .165), (.130, .176), (.134, .19), (.131, .205), (.118, .215), (.103, .228), (.09, .25), (.081, .285), (.077, .33), (.075, .36)], 32, I)
    b.lathe([(.075, .36), (.0745, .385), (.044, zc - .10), (.0435, zc - .07)], 48, I, rf=flutes(12, .0035, .38, zc - .09), exact=L.Q == 0, tol=3)
    b.lathe([(.0435, zc - .07), (.053, zc - .064), (.058, zc - .054), (.056, zc - .042), (.047, zc - .03), (.047, zc - .005), (.06, zc + .02), (.085, zc + .05), (.103, zc + .078), (.112, zc + .105), (.120, zc + .112), (.123, zc + .122), (.123, zc + hc - .006), (.117, zc + hc), (.108, zc + hc), (0, zc + hc - .03)], 28, I, tol=.6)
    glass(b, zg, k); return b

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
        b.tube([(s * .052, 0, .36), (s * .085, 0, .365)] + [(s * (.085 + .045 * sin(a)), 0, .41 - .045 * cos(a)) for a in [pi / 2 * i / 5 for i in range(1, 6)]] + [(s * (.085 + .045 * cos(a)), 0, .665 + .045 * sin(a)) for a in [pi / 2 * i / 5 for i in range(0, 5)]] + [(s * .085, 0, .71), (s * .052, 0, .715)], .0115, 9, I, tol=.7)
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

def lawn_light():
    """small dark bollard light with a slanting cap at a lawn's corner (684 s)"""
    b = B(42); b.lathe([(0, 0), (.055, 0), (.055, .47), (.056, .475)], 16, BLK); b.lathe([(.047, .475), (.047, .535)], 16, "GLASS"); b.lathe([(.058, .535), (.058, .60), (.05, .612), (0, .615)], 16, BLK)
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
        b.box((x0 + .05, -.24, H - .226), (x1 - .05, .24, H - .218), "GLOBE")
        if L.Q == 0: b.box((x0 + .03, -.262, H - .230), (x0 + .05, .262, H - .216), BZ); b.box((x1 - .05, -.262, H - .230), (x1 - .03, .262, H - .216), BZ)
    if L.Q == 0: b.box((-.045, -.078, .30), (.045, -.072, .52), BZ, .002)
    return b

def campus_lamp_bronze():
    """green bronze standard with a round globe under a forked finial, by Schermerhorn, the chapel court, Philosophy and Butler's east door (810, 830, 840, 1604 s: middle of the globe 3.2 m, globe .42, foot .62, in all 4.1 m)"""
    b = B(40); V = "VERDIGRIS"; G = ("VERDIGRIS", (150, 142, 124)); zg = 3.20; R = .21; K = .83; Q = .98
    def P(l): return [(r * K, z * Q) for r, z in l]
    b.lathe(P([(0, 0), (.400, 0), (.400, .055), (.380, .075), (.355, .135), (.335, .150), (.335, .163), (.25, .170)]), 8, V, exact=True, tol=.2)                                              # eight-sided plinth
    b.lathe(P([(.320, .160), (.314, .185), (.290, .200), (.278, .235), (.252, .268), (.240, .275), (.244, .290), (.240, .306), (.205, .318), (.180, .335), (.150, .352), (.138, .372)]), 32, V)
    def lobes(a, r, z): k = max(0, 1 - ((z / Q - .455) / .085) ** 2); return r - .017 * k * (1 - abs(cos(a * 6))) ** 1.5
    b.lathe(P([(.138, .372), (.172, .385), (.200, .410), (.214, .440), (.215, .468), (.200, .500), (.172, .525), (.136, .540)]), 72, V, rf=lobes, exact=L.Q == 0, tol=2)         # swelling with twelve lobes
    b.lathe(P([(.136, .540), (.110, .552), (.102, .575), (.100, .66), (.112, .672), (.118, .688), (.108, .700), (.104, .715), (.122, .728), (.126, .742), (.120, .756), (.098, .766), (.094, .79)]), 28, V)
    b.lathe(P([(.094, .79), (.0945, 1.38), (.097, 1.385), (.097, 1.40), (.0935, 1.405), (.074, 2.63), (.081, 2.64), (.083, 2.655), (.076, 2.67), (.074, 2.69)]), 28, V, tol=.4)
    b.lathe(P([(.074, 2.69), (.084, 2.72), (.096, 2.76), (.118, 2.80), (.150, 2.830), (.205, 2.846), (.222, 2.856), (.224, 2.874), (.214, 2.886), (.128, 2.892), (.118, 2.905), (.108, 2.95), (.112, 3.00), (.138, 3.04), (.146, 3.062), (.138, 3.075), (0, 3.075)]), 32, V)      # bell, flat dish, neck
    if L.Q == 0:
        for i in range(8):                                                                         # leaves of the bell
            with b.at(rz=i * 45): b.tube([(r * K, 0, z * Q) for r, z in ((.080, 2.70), (.088, 2.745), (.108, 2.785), (.140, 2.810), (.150, 2.795))], 0, 4, V, flat=(.026, .007), tol=0)
    b.lathe([(R * sin(a), zg - R * cos(a)) for a in [pi * (.16 + .84 * i / 20) for i in range(21)]], 36, "GLOBE", tol=.4)
    zt = zg + R; b.lathe([(.118, zt - .040), (.124, zt - .034), (.124, zt - .006), (.112, zt + .002), (.08, zt + .014), (.04, zt + .03), (.022, zt + .045), (.019, zt + .075), (.034, zt + .088), (.040, zt + .105), (.034, zt + .122), (.016, zt + .135), (.012, zt + .15)], 24, G)      # cap and knob
    b.lathe([(.012, zt + .15), (.011, zt + .40)], 10, G)
    for i in range(3):                                                                             # fork of leaf-shaped blades, a pair of short ones below it
        a = 2 * pi * i / 3 + .5; c, d = cos(a), sin(a); b.tube([(0, 0, zt + .36), (.022 * c, .022 * d, zt + .44), (.050 * c, .050 * d, zt + .53), (.064 * c, .064 * d, zt + .60), (.100 * c, .100 * d, zt + .69)], .0105, 6, G, tol=1)
        if L.Q < 2: a += pi / 3; c, d = cos(a), sin(a); b.tube([(0, 0, zt + .25), (.022 * c, .022 * d, zt + .29), (.045 * c, .045 * d, zt + .31), (.052 * c, .052 * d, zt + .29)], .007, 5, G, tol=1)
    return b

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
    campus_lamp=dict(fn=campus_lamp, dist=(16, 48, 420), views=[{"r": 2.7}, {"look": (0, 0, .65), "r": .78, "d": (-.5, -1, .25)}, TOP(4.72)]),
    campus_lamp_b=dict(fn=campus_lamp_b, dist=(16, 48, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.4)]),
    campus_lamp_c=dict(fn=campus_lamp_c, dist=(16, 48, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.4)]),
    campus_lamp_bronze=dict(fn=campus_lamp_bronze, dist=(16, 48, 420), views=[{"r": 2.3}, {"look": (0, 0, .4), "r": .6, "d": (-.5, -1, .25)}, {"look": (0, 0, 3.4), "r": .85, "d": (-.5, -1, -.05)}]), chain_bollard=dict(fn=chain_bollard, dist=(9, 30, 200), views=[{}]), door_post=dict(fn=door_post, dist=(12, 40, 200), views=[{}]), pole_banner=dict(fn=pole_banner, dist=(25, 80, 300), collide=False, views=[{"look": (0, -.5, 6.4), "r": 1.4, "d": (-1, -.3, -.2)}]),
    plaza_lamp=dict(fn=plaza_lamp, dist=(20, 70, 420), views=[{}, {"look": (0, 0, 3.5), "r": .9, "d": (-.5, -1, -.2)}]),
    avenue_pole=dict(fn=avenue_pole, dist=(30, 100, 600), views=[{}, {"look": (0, -1.6, 8.6), "r": 1.9, "d": (1, -.3, -.1)}, {"look": (0, 0, .75), "r": 1.0}, {"look": (0, -2.4, 5.6), "r": 2.2, "d": (1, -.4, 0)}]),
    avenue_lamp=dict(fn=lambda: avenue_pole(signals=False), dist=(30, 100, 600), views=[{}]), avenue_mast=dict(fn=lambda: avenue_pole(names=False), dist=(30, 100, 600), views=[{}, {"look": (0, -2.4, 5.6), "r": 2.2, "d": (1, -.4, 0)}]),
    avenue_pole_b=dict(fn=lambda: avenue_pole(False), dist=(30, 100, 600), views=[{}, {"look": (0, -.2, 4.4), "r": 1.6, "d": (1, -.5, 0)}]), crossing_sign=dict(fn=crossing_sign, dist=(30, 90, 300), collide=False, views=[{"look": (0, -.1, 5.45), "r": .7}]),
    chain_post=dict(fn=chain_post, dist=(9, 30, 220), views=[{}, {"look": (0, 0, .93), "r": .15}]),
    bike_post=dict(fn=bike_post, dist=(12, 40, 240), views=[{}, {"look": (0, 0, .1), "r": .22}]),
    phone_box=dict(fn=phone_box, dist=(14, 45, 260), collide=False, views=[{"r": .85}, {"look": (0, -.15, 1.08), "r": .42, "d": (-.5, -1, .1)}, {"look": (0, -.2, 2.0), "r": .25, "d": (-.7, -1, .1)}]),
    camera_tree=dict(fn=camera_tree, dist=(16, 50, 300), views=[{}, {"look": (0, 0, 3.1), "r": .5, "d": (-.5, -1, -.1)}]),
    phone_pole=dict(fn=phone_pole, dist=(14, 45, 260), views=[{}]), camera_pole=dict(fn=camera_pole, dist=(16, 50, 300), views=[{}, {"look": (0, -.1, 2.9), "r": .5, "d": (-.5, -1, -.1)}]),
    map_stand=dict(fn=map_stand, dist=(16, 50, 280), views=[{}, {"look": (0, 0, 1.6), "r": .5, "d": (-.3, -1, .05)}]), tree_spot=dict(fn=tree_spot, dist=(9, 28, 90), collide=False, views=[{}]), lawn_light=dict(fn=lawn_light, dist=(12, 40, 160), collide=False, views=[{}]),
    arrow_stand=dict(fn=arrow_stand, dist=(14, 45, 200), views=[{}]), access_post=dict(fn=access_post, dist=(14, 45, 200), views=[{}, {"look": (0, 0, 1.5), "r": .22, "d": (-.2, -1, 0)}]), cone_sign=dict(fn=cone_sign, dist=(14, 45, 200), views=[{}]))
if __name__ == "__main__": run(T)
