"""Posts of the campus, measured in the film and in the aerial photograph's shadows.  blender -b --python tools/blender/b_posts.py -- OUTDIR [names]
campus_lamp    5.10 m  College Walk and South Field: flanged foot, fluted casing 1.07 m high, collar, slim shaft, deep cup, ribbed glass acorn
campus_lamp_b  4.20 m  Low, Butler, the upper campus: two stacked mouldings, one stout shaft, the same cup and glass
campus_lamp_c  4.20 m  Uris and the Pupin plaza: vase foot, slim shaft, shallow dish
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

def campus_lamp():
    b = B(40); H = 5.10; zg = H - .42; hc = .41; zc = zg - hc
    b.lathe([(0, 0), (.150, 0), (.153, .012), (.153, .045), (.146, .058), (.140, .066), (.142, .085), (.139, .105), (.130, .122), (.1235, .135), (.1215, .15)], 28, I)
    b.lathe([(.1215, .15), (.1215, .175), (.1185, 1.0), (.1185, 1.03)], 72, I, rf=flutes(18, .0085, .165, 1.01), exact=L.Q == 0, tol=3)
    b.lathe([(.1185, 1.03), (.125, 1.036), (.130, 1.046), (.130, 1.062), (.124, 1.072), (.108, 1.082), (.094, 1.098), (.087, 1.12), (.085, 1.16), (.088, 1.195), (.098, 1.21), (.104, 1.222), (.104, 1.24), (.097, 1.252), (.084, 1.262), (.078, 1.28)], 28, I)
    b.lathe([(.078, 1.28), (.0775, 1.31), (.0505, zc - .06), (.050, zc - .03)], 48, I, rf=flutes(12, .0035, 1.30, zc - .05), exact=L.Q == 0, tol=3); cup(b, zc, hc, .050)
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

TOP = lambda z, r=.42: {"look": (0, 0, z), "r": r, "d": (-.5, -1, -.05)}
T = dict(
    campus_lamp=dict(fn=campus_lamp, dist=(16, 48, 420), views=[{"r": 2.7}, {"look": (0, 0, .65), "r": .78, "d": (-.5, -1, .25)}, TOP(4.72)]),
    campus_lamp_b=dict(fn=campus_lamp_b, dist=(16, 48, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.4)]),
    campus_lamp_c=dict(fn=campus_lamp_c, dist=(16, 48, 420), views=[{"r": 2.0}, {"look": (0, 0, .3), "r": .5, "d": (-.5, -1, .25)}, TOP(3.4)]),
    chain_post=dict(fn=chain_post, dist=(9, 30, 220), views=[{}, {"look": (0, 0, .93), "r": .15}]),
    bike_post=dict(fn=bike_post, dist=(12, 40, 240), views=[{}, {"look": (0, 0, .1), "r": .22}]),
    phone_box=dict(fn=phone_box, dist=(14, 45, 260), collide=False, views=[{"r": .85}, {"look": (0, -.15, 1.08), "r": .42, "d": (-.5, -1, .1)}, {"look": (0, -.2, 2.0), "r": .25, "d": (-.7, -1, .1)}]),
    camera_tree=dict(fn=camera_tree, dist=(16, 50, 300), views=[{}, {"look": (0, 0, 3.1), "r": .5, "d": (-.5, -1, -.1)}]),
    phone_pole=dict(fn=phone_pole, dist=(14, 45, 260), views=[{}]), camera_pole=dict(fn=camera_pole, dist=(16, 50, 300), views=[{}, {"look": (0, -.1, 2.9), "r": .5, "d": (-.5, -1, -.1)}]),
    map_stand=dict(fn=map_stand, dist=(16, 50, 280), views=[{}, {"look": (0, 0, 1.6), "r": .5, "d": (-.3, -1, .05)}]), tree_spot=dict(fn=tree_spot, dist=(9, 28, 90), collide=False, views=[{}]), lawn_light=dict(fn=lawn_light, dist=(12, 40, 160), collide=False, views=[{}]),
    arrow_stand=dict(fn=arrow_stand, dist=(14, 45, 200), views=[{}]), access_post=dict(fn=access_post, dist=(14, 45, 200), views=[{}, {"look": (0, 0, 1.5), "r": .22, "d": (-.2, -1, 0)}]), cone_sign=dict(fn=cone_sign, dist=(14, 45, 200), views=[{}]))
if __name__ == "__main__": run(T)
