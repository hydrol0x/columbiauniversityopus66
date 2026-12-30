"""New York sidewalk furniture.  blender -b --python tools/blender/street_nyc.py -- OUTDIR [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; GAL = ("SASH", (152, 157, 158)); YEL = ("SASH", (246, 178, 22)); BLK = ("SASH", (30, 30, 32)); WHT = "SIGN"

def octo(b, prof, m, tol=.6): b.lathe(prof, 8, m, a0=pi / 8, a1=2 * pi + pi / 8, exact=L.Q < 2, tol=tol)
def disc(b, r, n, m, z=.0015): b.face([(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)], m, z)
def quad(b, x0, y0, x1, y1, m, z=.0015): b.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)

# ---- street light -----------------------------------------------------------------------------------------------
ARM = [(0, 8.35), (.05, 8.9), (.14, 9.4), (.29, 9.84), (.46, 10.14), (.69, 10.39), (1., 10.63), (1.4, 10.82), (1.9, 10.91), (2.42, 10.92)]        # measured in the walking tour at 10 s
MAST = [(0, 9.95), (.35, 10.1), (.9, 10.24), (1.7, 10.33), (2.6, 10.32), (3.4, 10.24), (4.05, 10.15)]                                     # and at 2188 s
def luminaire(c, y, z, s=1, glow="LAMPGLOW"):
    """LED head: tapered pan, finned top, lens underneath; s -1 points it at the pavement"""
    o = [(-.055, .2), (-.06, .12), (-.12, .02), (-.135, -.1), (-.13, -.42), (-.1, -.5), (.1, -.5), (.13, -.42), (.135, -.1), (.12, .02), (.06, .12), (.055, .2)]; o = o if L.Q < 2 else [o[i] for i in (0, 3, 5, 6, 8, 11)]
    with c.at(0, y, z, rz=0 if s > 0 else 180):
        c.plate(o, .062, GAL, bev=.014)
        if L.Q == 0:
            for i in range(6): c.box((-.095 + i * .035, -.38, .06), (-.083 + i * .035, -.06, .082), GAL)
            c.lathe([(.026, .06), (.03, .066), (.03, .1), (.02, .11), (0, .112)], 10, ("SASH", (70, 72, 74)))
        with c.at(0, -.265, -.012): c.plate(rrect(.2, .36, .03, 2), .014, ("SASH", (60, 62, 64)), bev=0); c.box((-.082, -.155, -.004), (.082, .155, .002), glow)
def lamp_post(top=8.46, arm=ARM, back=0):
    """octagonal city post; the street is at -y; back: height of a second, short arm over the pavement"""
    b = B(30); c = B(42)
    octo(b, [(0, 0), (.225, 0), (.225, .03), (.2, .045), (.19, .06), (.176, .48), (.165, .56), (.142, .61), (.135, .64), (.14, .66), (.135, .69), (.118, .705)], GAL)
    octo(b, [(.118, .7), (.112, 1.), (.066, top - .11), (.072, top - .1), (.072, top - .04), (.05, top - .01), (0, top)], GAL, tol=.3)
    if L.Q == 0:
        with b.at(0, -.176, .3, rx=88): b.plate(rrect(.11, .24, .012, 2), .012, GAL, bev=.003)
        for i in range(4):
            with b.at(rz=45 + 90 * i): b.cbox((.202, 0, .052), (.026, .03, .024), 'ALU', .005)
    a = arm if L.Q < 1 else arm[::2] + ([] if len(arm) % 2 else arm[-1:]) if L.Q < 2 else [arm[0], arm[len(arm) // 2], arm[-1]]; c.tube([(0, -y, z) for y, z in a], .034, 10, GAL, tol=0); c.lathe([(.075, arm[0][1] - .1), (.085, arm[0][1] - .08), (.085, arm[0][1] + .04), (.074, arm[0][1] + .06)], 12, GAL); luminaire(c, -arm[-1][0] - .16, arm[-1][1] - .03)
    if back: c.tube([(0, 0, back - .45), (0, .3, back - .12), (0, .7, back + .02), (0, 1.1, back + .02)], .026, 8, GAL, tol=0); c.lathe([(.1, back - .55), (.108, back - .53), (.108, back - .36), (.098, back - .34)], 12, GAL); luminaire(c, 1.24, back, -1)
    return [b, c]
def nyc_lamp(): return lamp_post()
def nyc_lamp2(): return lamp_post(back=6.95)
MED = [(0, 7.45), (.45, 7.8), (1., 8.2), (1.6, 8.5), (2.25, 8.62)]                                                                      # the posts on the median: 2292, 2344 s
def nyc_lamp_med(): return lamp_post(9.35, MED)
def nyc_mast(): return lamp_post(10.2, MAST, 8.1)

# ---- traffic signal ---------------------------------------------------------------------------------------------
def visor(b, r, d, m):
    """tunnel visor along +z, open below (local -y)"""
    n = (14, 7, 4)[L.Q]; v = []; a0, a1 = radians(-52), radians(232)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; k = .55 + .45 * max(0, sin(a)); 
        for q, z in ((r, 0), (r, d * k), (r - .004, d * k), (r - .004, 0)): v.append((q * cos(a), q * sin(a), z))
    f = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), tuple(n * 4 + j for j in (3, 2, 1, 0))]; b.add(v, f, m)
def head(b, lit=0, m=YEL):
    """three-section 8 inch vehicle head: local front +z, up +y, centred"""
    H = .29
    for i in range(3):
        y = (1 - i) * H; b.box((-.14, y - H / 2 + .003, -.19), (.14, y + H / 2 - .003, -.03), m, .012); b.box((-.135, y - H / 2 + .008, -.03), (.135, y + H / 2 - .008, -.012), m, .006)
        col = ((("SIGN", (255, 38, 26)), ("SASH", (92, 20, 16))), (("SIGN", (255, 190, 30)), ("SASH", (100, 66, 12))), (("SIGN", (40, 255, 150)), ("SASH", (14, 74, 52))))[i][0 if i == lit else 1]
        with b.at(0, y, -.012):
            b.lathe([(.106, -.004), (.112, 0), (.112, .012), (.104, .014), (.1, .006)], 18, BLK if L.Q == 0 else m, tol=.5) if L.Q < 2 else None; b.lathe([(.104, .001), (.07, .012), (.035, .017), (0, .019)], 16, col); visor(b, .113, .19, BLK if m != BLK else m)
    if L.Q < 2: pass
def walker(b, m, s=1.):
    """walking figure in the XY plane"""
    with b.at(sc=(s, s, 1)):
        b.face([(.018 + .022 * cos(a), .118 + .024 * sin(a)) for a in [2 * pi * i / 10 for i in range(10)]], m, .0015)
        for p in ([(-.022, .085), (-.03, .0), (.012, -.008), (.028, .03), (.026, .082), (.004, .094)], [(-.03, .006), (-.034, -.045), (-.07, -.118), (-.05, -.13), (-.012, -.055), (.004, -.004)], [(-.012, -.002), (.02, -.05), (.026, -.128), (.05, -.128), (.044, -.042), (.012, .006)], [(-.022, .085), (-.058, .05), (-.062, .008), (-.044, .006), (-.04, .04), (-.02, .056)], [(.022, .084), (.05, .044), (.074, .02), (.062, .006), (.034, .03), (.018, .056)]): b.face(p, m, .0017)
def nyc_signal():
    b = B(30); c = B(42)
    octo(b, [(0, 0), (.27, 0), (.27, .035), (.235, .06), (.225, .12), (.2, .62), (.188, .74), (.155, .8), (.142, .83), (.148, .85), (.142, .88), (.118, .9)], GAL); octo(b, [(.118, .9), (.112, 1.2), (.078, 5.9), (.084, 5.91), (.084, 5.97), (.05, 6.02), (0, 6.03)], GAL, tol=.3)
    if L.Q == 0:
        with b.at(0, -.212, .4, rx=87.3): b.plate(rrect(.17, .34, .015, 2), .014, GAL, bev=.004)
    # mast arm with tie rods
    c.tube([(0, 0, 5.45), (0, -1.2, 5.6), (0, -3, 5.72), (0, -5.05, 5.78)], [.055, .05, .042, .032], 10, GAL, tol=0); c.lathe([(.1, 5.3), (.112, 5.32), (.112, 5.58), (.098, 5.6)], 12, GAL); c.tube([(0, -.03, 5.93), (0, -2.9, 5.76)], .008, 5, GAL)
    with c.at(0, -5.05, 5.78, rx=90): c.ball((0, 0, 0), .034, 8, GAL)
    # back to back vehicle heads hanging from the arm; both approaches along x show red
    c.tube([(0, -4.72, 5.77), (0, -4.72, 5.02)], .024, 8, GAL)
    c.box((-.05, -4.78, 5.8), (.05, -4.66, 5.7), GAL, .008)
    for s in (1, -1):
        with c.at(s * .2, -4.72, 5.36 - .02, rx=90, rz=90 * s): head(c, 0)
    # pedestrian signal and its bracket, push button, no-turn style plate omitted
    with c.at(0, -.26, 2.75, rx=90):
        c.box((-.21, -.21, -.1), (.21, .21, .05), YEL, .014); c.box((-.185, -.185, .05), (.185, .185, .056), BLK)
        with c.at(0, 0, .056): walker(c, ("SIGN", (250, 250, 245)), 1.15)
        if L.Q < 2:
            for q in ((-.21, .19, .21, .21), (-.21, -.19, -.19, .19), (.19, -.19, .21, .19)): c.box((q[0], q[1], .05), (q[2], q[3], .16), YEL)
            if L.Q == 0:
                for i in range(1, 8): c.box((-.188, -.19 + i * .047, .06), (.188, -.188 + i * .047, .12), BLK)
    for z in (2.6, 2.9): c.tube([(0, -.05, z), (0, -.2, z)], .02, 6, GAL)
    if L.Q < 2:
        with c.at(0, -.108, 1.12, rx=90): c.box((-.05, -.08, -.02), (.05, .08, .04), YEL, .01); c.cyl(.024, .04, .055, 12, "CHROME", .003)
        with c.at(0, -.105, 1.36, rx=90): c.box((-.065, -.1, 0), (.065, .1, .006), "SIGN"); quad(c, -.05, -.02, .05, .085, BLK, .0075); quad(c, -.05, -.08, .05, -.04, ("SIGN", (30, 120, 60)), .0075)
    return [b, c]

def bracket(c, r, z, w=.022):
    c.tube([(0, 0, z), (0, -r, z)], w, 6, YEL); c.lathe([(.09, z - .03), (.1, z - .02), (.1, z + .02), (.09, z + .03)], 10, YEL) if L.Q < 2 else None
def sig_head(lit):
    """yellow three-section head on two brackets, for a post at the origin; faces -y, hangs to the left of it"""
    c = B(42)
    with c.at(rz=-32): bracket(c, .3, 5.15); bracket(c, .3, 6.12)
    c.box((-.18, -.275, 5.13), (-.14, -.235, 6.14), YEL, .006)
    with c.at(-.18, -.46, 5.64, rx=90): head(c, lit)
    return c
def sig_ped():
    c = B(42); bracket(c, .34, 3.0); bracket(c, .34, 3.62)
    with c.at(0, -.3, 3.31, rx=90):
        c.box((-.23, -.23, -.02), (.23, .23, .14), YEL, .014); c.box((-.2, -.2, .14), (.2, .2, .146), BLK)
        with c.at(0, 0, .146): c.face([(-.05, -.13), (.06, -.13), (.1, -.02), (.085, .0), (.055, -.03), (.055, .1), (.03, .1), (.025, .02), (.018, .13), (-.008, .13), (-.012, .02), (-.022, .12), (-.046, .12), (-.045, .0), (-.055, .06), (-.08, .055), (-.075, -.06)], ("SIGN", (255, 120, 40)), .002)
        if L.Q < 2:
            for q in ((-.23, .21, .23, .23), (-.23, -.21, -.21, .21), (.21, -.21, .23, .21)): c.box((q[0], q[1], .14), (q[2], q[3], .26), YEL)
    return c
def bus_pole():
    """city bus stop: round bus disc over the route panel"""
    b = B(42); BL = ("SIGN", (22, 76, 158)); b.cyl(.03, 0, 3.55, 10, GAL); b.lathe([(.03, 0), (.075, 0), (.075, .02), (.04, .05), (.03, .06)], 12, GAL); n = 24 if L.Q < 1 else 12
    for s in (1, -1):
        with b.at(0, 0, 3.4, rx=90, rz=0 if s > 0 else 180):
            disc(b, .235, n, ("SIGN", (240, 240, 238)), .032); disc(b, .215, n, BL, .034)
            if L.Q < 2: b.face([(-.11, -.07), (.11, -.07), (.11, .07), (.09, .09), (-.09, .09), (-.11, .07)], "SIGN", .036); quad(b, -.09, .0, .09, .06, BL, .038); [disc_at(b, x, -.07, .028) for x in (-.06, .06)]
        with b.at(-.28 * s, 0, 2.86, rx=90, rz=0 if s > 0 else 180):
            quad(b, -.25, -.2, .25, .2, BL, .012)
            for t, y in (("M4", .11), ("M60 SBS", .0), ("M104", -.11)) if L.Q < 2 else ():
                with b.at(-.2, y): b.text(t, .085, "SIGN", align="LEFT", bold=True, z=.014)
    b.box((-.54, -.011, 2.65), (0, .011, 3.07), GAL); return b
def disc_at(b, x, y, r):
    with b.at(x, y): disc(b, r, 10, "SIGN", .037)
# ---- signs ------------------------------------------------------------------------------------------------------
GRN = ("SIGN", (0, 98, 62))
def blade(b, t, w, h, m=GRN):
    b.box((-w / 2, -.0035, 0), (w / 2, .0035, h), m)
    for s in (0, 180):
        with b.at(rz=s):
            with b.at(0, -.0035, h / 2, rx=90):
                b.text(t, h * .78, "SIGN", bold=True, res=2)
                if L.Q == 0:
                    k = .006
                    for q in ((-w / 2 + k, -h / 2 + k, w / 2 - k, -h / 2 + k + .004), (-w / 2 + k, h / 2 - k - .004, w / 2 - k, h / 2 - k)): quad(b, *q, "SIGN")
def street_sign():
    b = B(42); b.cyl(.0365, 0, 3.02, 12, GAL); b.lathe([(.0365, 0), (.06, 0), (.06, .02), (.045, .06), (.0365, .07)], 12, GAL)
    b.box((-.05, -.05, 3.0), (.05, .05, 3.05), GAL, .008); 
    with b.at(0, 0, 3.05): blade(b, "Broadway", .92, .23)
    b.box((-.03, -.03, 3.28), (.03, .03, 3.32), GAL, .006)
    with b.at(0, 0, 3.32, rz=90): blade(b, "W 116 St", .92, .23)
    if L.Q == 0: b.lathe([(.03, 3.55), (.034, 3.553), (.03, 3.565), (0, 3.575)], 8, GAL)
    return b
def parking_sign():
    b = B(42); P = ("SASH", (120, 124, 122)); b.plate([(-.028, -.012), (-.02, -.012), (-.014, .014), (.014, .014), (.02, -.012), (.028, -.012), (.028, -.008), (.022, -.008), (.017, .018), (-.017, .018), (-.022, -.008), (-.028, -.008)], 3.0, P) if L.Q < 2 else b.box((-.025, -.012, 0), (.025, .016, 3.), P)
    for z, c, rows in ((2.42, ("SIGN", (196, 26, 40)), (("NO", .1, .1), ("STANDING", .052, .025), ("7AM-10AM", .036, -.045), ("EXCEPT SUNDAY", .027, -.095))), (1.9, ("SIGN", (0, 110, 70)), (("2 HOUR", .062, .125), ("METERED", .046, .055), ("PARKING", .046, 0), ("9AM-7PM", .04, -.075)))):
        b.box((-.152, -.018, z), (.152, -.0135, z + .457), "SIGN")
        with b.at(0, -.018, z + .2285, rx=90):
            for q in ((-.144, -.2205, .144, -.2155), (-.144, .2155, .144, .2205), (-.144, -.2155, -.139, .2155), (.139, -.2155, .144, .2155)): quad(b, *q, c) if L.Q < 2 else None
            for t, sz, y in rows if L.Q == 0 else ():
                with b.at(0, y): b.text(t, sz, c, bold=True, res=2)
            if L.Q == 1: quad(b, -.11, -.1, .11, .15, (c[0], tuple(int(255 - (255 - v) * .55) for v in c[1])))
            quad(b, -.1, -.182, .1, -.168, c); b.add([(.1, -.2, .0015), (.13, -.175, .0015), (.1, -.15, .0015)], [(0, 1, 2)], c)
        if L.Q == 0: [b.cbox((0, -.019, z + q), (.018, .006, .018), "ALU") for q in (.02, .437)]
    return b

# ---- hydrant, boxes, baskets --------------------------------------------------------------------------------------
def hydrant():
    """black barrel, dusty grey bonnet and base bands: profile taken off the one at 2256 s, .93 m high"""
    b = B(40); S = ("SASH", (134, 130, 130)); K = I
    b.lathe([(0, 0), (.112, 0), (.112, .055), (.105, .068)], 24, K); b.lathe([(.105, .068), (.114, .072), (.114, .088), (.106, .092)], 24, S, tol=0); b.lathe([(.106, .092), (.101, .1), (.101, .108), (.106, .112)], 24, K); b.lathe([(.106, .112), (.110, .115), (.110, .126), (.102, .131)], 24, S, tol=0)
    b.lathe([(.102, .131), (.099, .15), (.093, .59), (.094, .615), (.104, .632), (.128, .646), (.146, .652), (.149, .656)], 24, K)
    b.lathe([(.149, .656), (.149, .668), (.143, .674), (.118, .700), (.097, .735), (.086, .752), (.078, .756), (.074, .762), (.071, .784), (.074, .790), (.068, .812), (.060, .846), (.052, .858), (.049, .864), (.048, .884), (.050, .888), (.046, .898), (.030, .904), (0, .905)], 24, S)
    b.lathe([(.021, .904), (.019, .932), (0, .932)], 5, S, exact=True, tol=0)
    if L.Q < 2: b.lathe([(.0875, .7475), (.080, .7575), (.0755, .763), (.0725, .783)], 24, K, tol=0)
    n = (8, 4, 0)[L.Q]
    for i in range(n):          # bolts of the bonnet
        a = 2 * pi * (i + .5) / n
        with b.at(.131 * cos(a), .131 * sin(a)): b.lathe([(0, .636), (.0095, .636), (.0095, .692), (0, .692)], 6, K, exact=True, tol=0)
    if L.Q == 0:
        for i in range(8):      # ribs of the bonnet
            with b.at(rz=i * 45): b.tube([(.121, 0, .700), (.101, 0, .735), (.090, 0, .752)], 0, 4, S, flat=(.010, .007), tol=0)
    def nozzle(r, l, z, nut=.014):
        with b.at(0, 0, z, rx=90):
            b.lathe([(r * 1.30, .070), (r * 1.22, .100), (r * 1.02, .112), (r * 1.0, .100 + l * .4), (r * 1.14, .100 + l * .42), (r * 1.14, .100 + l * .60), (r * 1.06, .100 + l * .62), (r * 1.06, .100 + l * .9), (r * .9, .100 + l * .99), (nut, .100 + l), (0, .100 + l)], 18, K)
            b.lathe([(nut, .098 + l), (nut * .88, .130 + l), (0, .130 + l)], 5, K, exact=True, tol=0)
            if L.Q == 0:
                for i in range(8): a = 2 * pi * i / 8; b.cbox((r * 1.07 * cos(a), r * 1.07 * sin(a), .100 + l * .76), (.011, .011, l * .26), K)
    nozzle(.062, .085, .43)
    with b.at(rz=90): nozzle(.040, .080, .445, .012)
    if L.Q == 0: b.tube([(.075, -.062, .52), (.085, -.10, .47), (.075, -.14, .45), (.066, -.165, .45)], .004, 4, K)      # cap chain
    return b
def mailbox():
    b = B(44); C = ("SASH", (22, 62, 138)); W, D = .52, .56; z0, zs = .2, .98; r = D / 2
    def side(g=0, zb=z0): return [(-D / 2 + g, zb)] + [(D / 2 - g, zb)] + [((r - g) * cos(a), zs + (r - g) * .98 * sin(a)) for a in [pi * i / (18, 8, 4)[L.Q] for i in range((18, 8, 4)[L.Q] + 1)]]
    with b.at(-W / 2, 0, 0, rx=90, rz=90): b.plate(side(.006), W, C, bev=0)
    if L.Q < 2:                 # rolled seam around each end
        for s in (-1, 1): p = side(0); b.tube([(s * (W / 2 - .004), y, z) for y, z in p], 0, 4, C, flat=(.016, .02), closed=True, tol=0)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * (W / 2 - .03), sy * (D / 2 - .035); b.box((x - .022, y - .022, 0), (x + .022, y + .022, z0 + .01), C, .004); (b.box((x - .035, y - .035, 0), (x + .035, y + .035, .012), C, .003) if L.Q == 0 else None)
    # pull-down hopper door on the curved front, handle bar, collection plate, lower access door
    n = (7, 4, 2)[L.Q]; A = [pi - radians(4 + 58 * i / n) for i in range(n + 1)]; e = .016; P = [((r + e) * cos(a), zs + (r + e) * .98 * sin(a)) for a in A]; Pi = [((r - .01) * cos(a), zs + (r - .01) * .98 * sin(a)) for a in A]; b.add([(x, *q) for x in (-.215, .215) for q in P + Pi], [(i, i + 1, 2 * n + 3 + i, 2 * n + 2 + i) for i in range(n)] + [(n + 1 + i, 3 * n + 3 + i, 3 * n + 4 + i, n + 2 + i) for i in range(n)] + [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)] + [(2 * n + 2 + i, 2 * n + 3 + i, 3 * n + 4 + i, 3 * n + 3 + i) for i in range(n)] + [(0, 2 * n + 2, 3 * n + 3, n + 1), (n, 2 * n + 1, 4 * n + 3, 3 * n + 2)], C)
    if L.Q < 2:
        a = A[0]; y, z = P[0]; b.tube([(-.17, y - .002, z + .028), (-.17, y - .038, z + .03), (.17, y - .038, z + .03), (.17, y - .002, z + .028)], .009, 6, C)
        i = n // 2 + 1; (y0, z1), (y1, z2) = P[max(0, i - 1)], P[min(n, i + 1)]; d = math.degrees(atan2(z2 - z1, y1 - y0))
        with b.at(0, (y0 + y1) / 2 - .006, (z1 + z2) / 2 + .008, rx=d): b.box((-.14, -.045, 0), (.14, .045, .004), "SIGN"); b.text("U.S. MAIL", .05, ("SIGN", (22, 62, 138)), z=.0055, bold=True)
        b.box((-.2, -D / 2 - .008, .3), (.2, -D / 2 + .01, .88), C, .006); b.box((-.12, -D / 2 - .012, .62), (.12, -D / 2 - .007, .8), "SIGN")
        with b.at(0, -D / 2 - .012, .71, rx=90):
            for i in range(5): quad(b, -.1, .055 - i * .028, .1 - (i % 2) * .05, .064 - i * .028, ("SIGN", (40, 60, 110)))
        with b.at(.15, -D / 2 - .008, .52, rx=90): b.cyl(.014, 0, .008, 10, "CHROME", .002)
        for s in (1, -1):
            with b.at(s * W / 2 - s * .0, 0, .62, rx=90, rz=90 * s): quad(b, -.17, -.02, .17, .02, "SIGN", .004); quad(b, -.17, -.05, .17, -.03, ("SIGN", (190, 30, 40)), .004)
    return b
def trash_nyc():
    """flared wire basket, black, .55 m across the rim (2268 s)"""
    b = B(60); C = ("SASH", (30, 34, 33)); H = .95; r = lambda z: .195 + .07 * (z / H) ** 3; n = (40, 20, 0)[L.Q]; zs = [.03, .3, .6, H]
    for i in range(n):
        a = 2 * pi * i / n; b.tube([(r(z) * cos(a), r(z) * sin(a), z) for z in (zs if L.Q == 0 else (.03, H))], (.0032, .006, 0)[L.Q], 3, C, tol=0, caps=False)
    for i in range((13, 6, 0)[L.Q]):
        z = .06 + (H - .1) * i / (12, 5, 1)[L.Q]; b.tube([((r(z) + .003) * cos(t), (r(z) + .003) * sin(t), z) for t in [2 * pi * k / (24, 14, 1)[L.Q] for k in range((24, 14, 1)[L.Q])]], (.0032, .006, 0)[L.Q], 3, C, closed=True, tol=0)
    for z, w in ((H, .013), (.03, .011), (.5, .008)): b.lathe([(r(z) + .004 + w * cos(t), z + w * sin(t)) for t in [2 * pi * k / 6 for k in range(7)]], 26, C, tol=0) if L.Q < 2 else None
    if L.Q == 0:
        for i in range(8): a = pi / 8 + i * pi / 4; b.tube([(r(z) * 1.012 * cos(a), r(z) * 1.012 * sin(a), z) for z in (0, .03, .3, .6, .8, H)], 0, 4, C, flat=(.026, .005), tol=0)
    if L.Q == 2: b.lathe([(0, 0), (r(0), 0), (r(.44), .44), (r(H) + .01, H), (r(H) - .02, H), (0, .55)], 8, ("SASH", (26, 29, 28)), exact=True, tol=0); return b
    b.lathe([(0, .03), (r(.03), .03)], 16, C, exact=True, tol=0); b.lathe([(0, .30), (.12, .31), (r(.3) * .93, .26), (r(.1) * .93, .05)], 16, ("FABRIC", (60, 60, 62)), rf=lambda a, R, z: R * (1 + .06 * sin(5 * a)), exact=True, tol=0)
    if L.Q == 0:            # what has been thrown in
        for x, y, z, k, m in ((.05, .06, .33, .05, ("FABRIC", (230, 226, 214))), (-.08, .02, .33, .06, ("FABRIC", (150, 104, 62))), (.02, -.09, .32, .045, ("FABRIC", (205, 60, 50)))): b.ball((x, y, z), k, 7, m)
    return b

# ---- bus shelter ---------------------------------------------------------------------------------------------------
def bus_shelter():
    """steel frame shelter; the engine has no see-through material, so panes are drawn as their edges and frit bands"""
    b = B(42); S = ("SASH", (146, 150, 152)); DK = ("SASH", (62, 66, 68)); ED = ("SASH", (150, 196, 184)); W, D, H = 4.2, 1.5, 2.5; x0 = -W / 2; yb = D / 2 - .06
    for x in (x0 + .06, x0 + .06 + (W - .7) / 2, W / 2 - .6): b.box((x - .04, yb - .05, 0), (x + .04, yb + .05, H), S, .006); (b.box((x - .07, yb - .09, 0), (x + .07, yb + .09, .02), S, .004) if L.Q == 0 else None)
    b.box((x0, yb - .06, H - .14), (W / 2, yb + .06, H), S, .008); b.box((x0, -D / 2, H + .02), (W / 2, -D / 2 + .07, H + .16), S, .01); b.box((x0, D / 2 - .07, H - .02), (W / 2, D / 2, H + .12), S, .01)
    for x in ([x0 + .035, x0 + .06 + (W - .7) / 2, W / 2 - .6, W / 2 - .035] if L.Q < 2 else [x0 + .035, W / 2 - .035]):       # cantilevered roof ribs
        with b.at(x - .035, 0, 0, rx=90, rz=90): b.plate([(D / 2 - .05, H - .14), (D / 2 - .05, H + .1), (-D / 2 + .05, H + .14), (-D / 2 + .05, H + .04)], .07, S, bev=.006)
    b.add([(x0 + .02, -D / 2 + .03, H + .135), (W / 2 - .02, -D / 2 + .03, H + .135), (W / 2 - .02, D / 2 - .03, H + .095), (x0 + .02, D / 2 - .03, H + .095), (x0 + .02, -D / 2 + .03, H + .115), (W / 2 - .02, -D / 2 + .03, H + .115), (W / 2 - .02, D / 2 - .03, H + .075), (x0 + .02, D / 2 - .03, H + .075)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], ("SASH", (188, 200, 198)))
    # back panes: green glass edge, frit bands, clamps
    for a, c in ((x0 + .12, x0 + .06 + (W - .7) / 2 - .06), (x0 + .06 + (W - .7) / 2 + .06, W / 2 - .66)):
        if L.Q == 2: b.box((a, yb - .005, .9), (c, yb + .005, 1.0), ED); continue
        for q in ((a, .28, c, .294), (a, H - .2, c, H - .186), (a, .294, a + .012, H - .2), (c - .012, .294, c, H - .2)): b.box((q[0], yb - .006, q[1]), (q[2], yb + .006, q[3]), ED)
        for k, z in enumerate((.98, 1.035, 1.08, 1.12, 1.155)): b.box((a + .012, yb - .003, z), (c - .012, yb + .003, z + .03 - k * .005), ("SASH", (206, 214, 212)))
        if L.Q == 0:
            for x in (a + .03, c - .03):
                for z in (.3, H - .23): b.box((x - .03, yb - .014, z - .02), (x + .03, yb + .014, z + .045), S, .004)
    # end return pane
    if L.Q < 2:
        for q in ((-.25, .28, yb - .07, .294), (-.25, H - .2, yb - .07, H - .186), (-.25, .294, -.238, H - .2)): b.box((x0 + .055, q[0], q[1]), (x0 + .067, q[2], q[3]), ED)
        for k, z in enumerate((.98, 1.035, 1.08, 1.12, 1.155)): b.box((x0 + .058, -.238, z), (x0 + .064, yb - .07, z + .03 - k * .005), ("SASH", (206, 214, 212)))
        b.box((x0 + .03, -.29, 0), (x0 + .09, -.23, H + .05), S, .006)
    # illuminated poster case at the far end
    X = W / 2 - .2; b.box((X - .09, -.62, .12), (X + .09, .62, 2.36), DK, .02); b.box((X - .06, -.45, 0), (X + .06, .45, .12), DK)
    b.box((X - .05, -.09, 2.36), (X + .05, .09, H + .03), S)
    for s in (1, -1):
        with b.at(X + s * .09, 0, 1.25, rx=90, rz=90 * s):
            quad(b, -.55, -1.02, .55, 1.02, ("SIGN", (236, 234, 226)))
            if L.Q < 2:
                a = ((38, 92, 140), (240, 176, 60), (214, 70, 58)) if s > 0 else ((30, 70, 60), (232, 208, 150), (240, 120, 70)); quad(b, -.5, -.55, .5, .97, ("SIGN", a[0]), .003)
                with b.at(.12, .25): disc(b, .3, 18, ("SIGN", a[1]), .0045)
                b.face([(-.5, -.55), (.5, -.55), (.5, -.12), (.18, .05), (-.1, -.2), (-.5, .12)], ("SIGN", a[2]), .006)
                with b.at(0, -.7): b.text("SPRING SEASON" if s > 0 else "OPEN LATE", .11, ("SIGN", (30, 32, 36)), z=.0045, bold=True)
                quad(b, -.38, -.86, .38, -.835, ("SIGN", (90, 92, 98)), .003); quad(b, -.3, -.92, .3, -.9, ("SIGN", (90, 92, 98)), .003)
    # bench with dividers
    bx0, bx1 = x0 + .35, x0 + 2.35; b.box((bx0, yb - .5, .43), (bx1, yb - .14, .465), ("WOOD", (225, 205, 180)), .008); b.box((bx0, yb - .5, .4), (bx1, yb - .46, .43), S)
    for x in (bx0 + .2, bx1 - .2): b.box((x - .025, yb - .44, 0), (x + .025, yb - .04, .43), S, .005)
    for i in range(3 if L.Q < 2 else 0): x = bx0 + .5 + .5 * i; b.tube([(x, yb - .47, .46), (x, yb - .47, .62), (x, yb - .18, .62), (x, yb - .18, .46)], .013, 6, S)
    # fascia lettering
    for s in (-1, 1) if L.Q < 2 else ():
        with b.at(0, -D / 2 if s < 0 else D / 2, H + (.09 if s < 0 else .05), rx=90, rz=0 if s < 0 else 180): pass          # the name of the stop is a model of its own: stop_*
    if L.Q == 0: b.box((-.6, -.2, H - .02), (.5, -.1, H + .01), "LAMPGLOW", 0)
    return b

STOPS = {"Amsterdam Avenue & West %s Street" % n: "Amsterdam Av / W %s St" % n[:3] for n in ("109th", "112th", "114th", "116th", "118th", "119th", "120th", "123rd")} | {"Broadway & West %s" % n: "Broadway / W %s St" % n[:3] for n in ("112th Street", "113th Street", "114th St", "116th Street", "120th Street", "122nd Street")} | {"Riverside Drive & West %s Street" % n: "Riverside Dr / W %s St" % n[:3] for n in ("114th", "119th", "120th", "122nd")} | {
    "Broadway / Cathedral Parkway": "Broadway / Cathedral Pkwy", "Cathedral Parkway & Amsterdam Avenue": "Cathedral Pkwy / Amsterdam Av", "Cathedral Parkway & Broadway": "Cathedral Pkwy / Broadway", "Cathedral Parkway & Columbus Avenue": "Cathedral Pkwy / Columbus Av", "Cathedral Parkway & Morningside Drive": "Cathedral Pkwy / Morningside Dr",
    "Columbus Avenue & Cathedral Parkway": "Columbus Av / Cathedral Pkwy", "West 120 st/Amsterdam Avenue SB": "W 120 St / Amsterdam Av", "West 125th Street & Morningside Avenue": "W 125 St / Morningside Av"}
def slug(t): return "stop_" + "".join(ch.lower() if ch.isalnum() else "_" for ch in t)
def stop_name(t):
    def f():
        b = B(42)
        for s in (-1, 1):
            with b.at(0, s * .752, 2.5 + (.09 if s < 0 else .05), rx=90, rz=0 if s < 0 else 180): b.text(t, .085, "SIGN", bold=False)
        return b
    return f

# ---- subway entrance ------------------------------------------------------------------------------------------------
def subway_110():
    """the same stair at 110th Street under its own name"""
    return subway_entrance(("Cathedral Pkwy", "(110 St) Station"))
def subway_115():
    """the way out of the uptown platform by 115th Street: red globes, and nobody goes in here"""
    return subway_entrance(way_in=False)
def subway_entrance(name=("116 Street Station", "Columbia University"), way_in=True):
    """116 Street kiosk-less stair: opening 1.76 x 4.95 m (x -0.88..0.88, y -2.65..2.53); street end at -y; needs a hole in the pavement"""
    b = B(40); c = B(30); C = ("SASH", (31, 73, 63)); CB = ("SASH", (44, 44, 46)); W, D = 2.2, 5.5; xr = W / 2 - .11; y0, y1 = -D / 2 + .11, D / 2 - .11; q0 = L.Q == 0
    # dark stone curb on three sides
    for s in (-1, 1): b.box((s * (W / 2), -D / 2, 0), (s * (W / 2 - .22), D / 2, .2), CB, .015)
    b.box((-W / 2 + .22, D / 2 - .22, 0), (W / 2 - .22, D / 2, .2), CB, .015); b.box((-W / 2 + .22, -D / 2, -.02), (W / 2 - .22, -D / 2 + .104, .012), ("CONCRETE", (210, 210, 205)))
    def post(x, y, h=1.5, s=.075):
        b.box((x - s, y - s, .2), (x + s, y + s, h - .1), C, .01); b.box((x - s - .018, y - s - .018, .2), (x + s + .018, y + s + .018, .34), C, .008); b.box((x - s - .022, y - s - .022, h - .1), (x + s + .022, y + s + .022, h - .055), C, .01)
        if q0: c.lathe([(s * 1.45, h - .055), (s * 1.05, h - .02), (.03, h), (0, h)], 4, C, a0=pi / 4, a1=2 * pi + pi / 4, exact=True, tol=0); [b.box((x + a * (s - .001) - (.0 if a else s - .025), y + d * (s - .001) - (.0 if d else s - .025), .4), (x + a * (s + .006) + (.0 if a else s - .025), y + d * (s + .006) + (.0 if d else s - .025), h - .16), C, .003) for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    ys = [y0 + (y1 - y0) * i / 4 for i in range(5)]
    for s in (-1, 1):
        for y in ys: post(s * xr, y)
    # panels: moulded top rail, bottom rail, pickets
    def panel(p, d, n):
        L_ = hypot(d[0], d[1]); a = math.degrees(atan2(d[1], d[0]))
        with b.at(p[0], p[1], 0, rz=a):
            e = .09; b.box((e, -.06, 1.34), (L_ - e, .06, 1.4), C, .012); b.box((e, -.03, 1.25), (L_ - e, .03, 1.34), C, .004); b.box((e, -.035, .26), (L_ - e, .035, .34), C, .006)
            if q0 and L_ < 2:      # short teeth on the rail, so that nobody sits there
                for i in range(int(L_ / .115)): x = (i + .5) * L_ / int(L_ / .115); b.add([(x - .017, -.017, 1.4), (x + .017, -.017, 1.4), (x + .017, .017, 1.4), (x - .017, .017, 1.4), (x, 0, 1.437)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], C)
            for i in range(n): x = e + (L_ - 2 * e) * (i + .5) / n; b.box((x - .009, -.009, .33), (x + .009, .009, 1.26), C, skip="-z+z")
    for s in (-1, 1):
        for a, d in zip(ys, ys[1:]): panel((s * xr, a), (0, d - a), (10, 6, 3)[L.Q])
    panel((-xr, y1), (2 * xr, 0), (13, 7, 4)[L.Q])
    # station sign on the closed end, small plates on the sides
    def sign(w, h, z, rows, bullet=None):
        b.box((-w / 2, -.012, z), (w / 2, .012, z + h), ("SIGN", (22, 22, 24)), .003); quad_z = .0135
        with b.at(0, -.012, z + h / 2, rx=90):
            if L.Q < 2: quad(b, -w / 2 + .01, h / 2 - .05, w / 2 - .01, h / 2 - .042, "SIGN")
            for t, sz, x, y in rows if L.Q < 2 else ():
                with b.at(x, y): b.text(t, sz, "SIGN", align="LEFT")
            if bullet:
                with b.at(*bullet[:2]): disc(b, bullet[2], (22, 14, 8)[L.Q], ("SIGN", (238, 53, 46)), .0015); b.text("1", bullet[2] * 1.5, "SIGN", z=.003, bold=True)
    with b.at(0, D / 2 - .01, 0, rz=180): sign(1.72, .84, .42, ((name[0], .165, -.8, .2), (name[1], .165, -.8, .02)), (-.7, -.24, .105))
    if q0:      # paint has come off the edges down to the red primer, most of all round the closed end
        g = np.random.default_rng(116 if way_in else 115)
        def chip(x, z, r): n = 6; a = g.random() * 6; quads = [(x + r * (.5 + .8 * g.random()) * 1.7 * cos(a + i * 2 * pi / n), z + r * (.4 + .7 * g.random()) * sin(a + i * 2 * pi / n)) for i in range(n)]; b.face(quads, ("SASH", ((150, 66, 44), (126, 52, 40), (170, 172, 160))[int(g.random() * 2.3)]), .0012)
        with b.at(0, y1 + .06, 0, rz=180):
            with b.at(0, 0, 0, rx=90):
                for _ in range(34): chip(g.uniform(-.85, .85), 1.345 + .05 * g.random(), .006 + .016 * g.random() ** 2)
        with b.at(0, y1 + .035, 0, rz=180):
            with b.at(0, 0, 0, rx=90):
                for _ in range(26): chip(g.uniform(-.85, .85), .27 + .06 * g.random(), .005 + .014 * g.random() ** 2)
        for s in (-1, 1):
            with b.at(s * (xr + .06), 0, 0, rz=90 * s):
                with b.at(0, 0, 0, rx=90):
                    for _ in range(40): t = g.uniform(y0 + .15, y1 - .15) * s; near_post = min(abs(t * s - q) for q in ys) < .13; near_post or chip(t, 1.35 + .04 * g.random(), .004 + .012 * g.random() ** 2)
    if way_in:      # and the same on the inner side, for those who come down (film: read between the globes from the corner of 116th Street)
        with b.at(0, D / 2 - .19, 0): sign(1.72, .84, .42, ((name[0], .165, -.8, .2), (name[1], .165, -.8, .02)), (-.7, -.24, .105))
    if not way_in:      # to those who come from the street: not here
        with b.at(0, D / 2 - .19, 0):
            b.box((-.86, -.012, .42), (.86, .012, 1.24), ("SIGN", (22, 22, 24)), .003)
            with b.at(0, -.012, .83, rx=90):
                quad(b, -.84, .35, .84, .358, "SIGN")
                if L.Q < 2:
                    with b.at(-.62, .13): disc(b, .135, (24, 16, 8)[L.Q], ("SIGN", (238, 53, 46)), .0015); quad(b, -.095, -.024, .095, .024, "SIGN", .003)
                    for t, sz, x, y in (("No entry", .19, -.40, .10), ("Use entrance at", .125, -.40, -.09), ("116 St & Broadway", .125, -.40, -.23)):
                        with b.at(x, y): b.text(t, sz, "SIGN", align="LEFT")
    for s in (-1, 1):
        with b.at(s * (xr + .05), ys[2] + (ys[3] - ys[2]) / 2, 0, rz=90 * s): sign(.9, .3, .93, (("Subway", .17, -.36, -.012),))
    # globe standards at the street end
    for s in (-1, 1):
        with c.at(s * xr, y0, .24):
            k = B(40); k.T = c.T.copy(); k.lathe([(.07, 1.23), (.085, 1.25), (.085, 1.29), (.06, 1.33), (.052, 1.38), (.045, 1.42), (.04, 2.72), (.05, 2.735), (.062, 2.75), (.062, 2.775), (.05, 2.79), (.055, 2.83), (.088, 2.865), (.098, 2.88), (.098, 2.905), (.085, 2.915), (0, 2.915)], 18, C)
            globes.append(k); z, R = 3.105, .2
            k.ball((0, 0, z), R, 22, "GLOBE", z1=0); k.ball((0, 0, z), R, 22, ("SASH", (28, 92, 60) if way_in else (168, 40, 34)), z0=0); k.lathe([(R + .001, z - .012), (R + .007, z - .01), (R + .007, z + .01), (R + .001, z + .012)], 22, C)
            if q0: k.lathe([(.03, z + R - .004), (.034, z + R + .004), (.02, z + R + .02), (0, z + R + .035)], 10, C)
    # digital panel standing on the closed end
    with b.at(0, D / 2 - .16, 0):
        for x in (-.7, .7): b.box((x - .05, -.05, 1.4), (x + .05, .05, 1.64), C, .006)
        b.box((-1.1, -.15, 1.62), (1.1, .15, 2.74), ("SASH", (58, 50, 42)), .02)
        for s in (0, 180):
            with b.at(rz=s):
                with b.at(0, -.15, 2.18, rx=90):
                    quad(b, -1.04, -.52, 1.04, .52, ("SASH", (16, 16, 18)), .001); quad(b, -.92, -.49, .92, .49, ("SIGN", (250, 250, 246)), .002)
                    if L.Q < 2: b.face([(.2, .49), (.3, .3), (.55, .16), (.92, .08), (.92, .16), (.62, .24), (.42, .36), (.36, .49)], ("SIGN", (238, 190, 60)), .004); b.face([(.3, -.2), (.92, -.24), (.92, -.17), (.3, -.14)], ("SIGN", (232, 200, 80)), .004); quad(b, -.92, -.49, -.87, .49, ("SIGN", (238, 190, 60)), .004)
    # stairwell: tiled walls, treads with metal nosings, handrails
    n = 20; run_ = (4.75) / n; rise = .17; X = W / 2 - .22; yb = -D / 2 + .1; T = ("BRICK_PALE", (246, 244, 238)); zb = -n * rise
    for i in range(n if L.Q < 2 else 0):
        y = yb + i * run_; z = -(i + 1) * rise; b.add([(-X, y, z + rise), (X, y, z + rise), (X, y, z), (-X, y, z), (-X, y + run_, z), (X, y + run_, z)], [(0, 1, 2, 3), (3, 2, 5, 4)], ("CONCRETE", (110, 104, 94)))
        if q0: b.add([(-X, y + .001, z + rise + .0015), (X, y + .001, z + rise + .0015), (X, y - .04, z + rise + .0015), (-X, y - .04, z + rise + .0015)], [(3, 2, 1, 0)], ("SASH", (188, 160, 60) if i in (0, n - 1) else (132, 130, 124)))
    if L.Q == 2: b.add([(-X, yb, 0), (X, yb, 0), (X, yb + n * run_, zb), (-X, yb + n * run_, zb)], [(0, 1, 2, 3)], ("CONCRETE", (90, 90, 90)))
    ye = D / 2 - .22; zd = zb - .02
    zl = -1.30      # the ceiling of the passage begins here; below it one walks on into the station (src/in_subway.cpp)
    for s in (-1, 1):
        o = [(3, 2, 1, 0)] if s < 0 else [(0, 1, 2, 3)]; x = s * X
        b.add([(x, yb, -.34), (x, ye, -.34), (x, ye, zd), (x, yb, zd)], o, T); b.add([(x - s * .012, yb, 0), (x - s * .012, ye, 0), (x - s * .012, ye, -.34), (x - s * .012, yb, -.34)], o, CB); b.add([(x - s * .012, yb, -.34), (x - s * .012, ye, -.34), (x, ye, -.34), (x, yb, -.34)], [(3, 2, 1, 0)] if s > 0 else [(0, 1, 2, 3)], CB)
        if L.Q < 2: b.add([(x - s * .006, yb, .16), (x - s * .006, yb + n * run_, zb + .16), (x - s * .006, yb + n * run_, zb - .1), (x - s * .006, yb, -.1)], o, ("CONCRETE", (104, 100, 94)))
    b.add([(-X, ye, 0), (X, ye, 0), (X, ye, zl), (-X, ye, zl)], [(3, 2, 1, 0)], CB); b.box((-X, ye - .05, zl), (X, ye + .02, zl + .22), C, .006)
    b.box((-.62, ye - .13, -.30), (.62, ye - .01, -.17), ("SASH", (176, 178, 176)), .008); b.box((-.58, ye - .125, -.312), (.58, ye - .03, -.30), "LAMPGLOW")
    b.add([(-X, yb + n * run_, zb), (X, yb + n * run_, zb), (X, ye, zb), (-X, ye, zb)], [(0, 1, 2, 3)], ("CONCRETE", (120, 120, 118)))
    if L.Q < 2:
        for s in (-1, 1): b.tube([(s * (X - .07), yb - .02, .9), (s * (X - .07), yb + .25, .86), (s * (X - .07), yb + n * run_, zb + .92)], .021, 8, "CHROME"); [b.tube([(s * X, yb + n * run_ * u, zb * u + .82), (s * (X - .07), yb + n * run_ * u, zb * u + .9)], .009, 5, "CHROME") for u in (.12, .4, .7)]
    r = [b, c] + globes[:]; globes.clear(); return [x for x in r if x.f]
globes = []

# ---- small boxes and guards -----------------------------------------------------------------------------------------
def newsbox():
    b = B(42); C = ("CARPAINT", (255, 255, 255)); K = ("SASH", (36, 36, 38)); b.box((-.2, -.18, 0), (.2, .18, .035), K, .008); b.box((-.12, -.11, .035), (.12, .11, .42), C, .012); b.box((-.225, -.2, .42), (.225, .2, 1.02), C, .02)
    with b.at(-.225, 0, 0, rx=90, rz=90): b.plate([(-.2, 1.015), (.2, 1.015), (.2, 1.12), (.17, 1.15), (-.05, 1.15), (-.2, 1.05)], .45, C, bev=.008)
    b.box((-.185, -.209, .56), (.185, -.2, .985), C, .004); b.box((-.15, -.2115, .6), (.15, -.2085, .94), "CARGLASS")
    if L.Q < 2:
        with b.at(0, -.2115, .77, rx=90): quad(b, -.11, -.14, .11, .13, ("SIGN", (228, 224, 212))); quad(b, -.095, .06, .095, .112, ("SIGN", (30, 30, 34)), .003); quad(b, -.095, -.05, .02, .045, ("SIGN", (110, 116, 126)), .003); [quad(b, .03, .035 - i * .018, .095, .044 - i * .018, ("SIGN", (120, 120, 120)), .003) for i in range(5)]
        b.tube([(-.1, -.206, .575), (-.1, -.235, .575), (.1, -.235, .575), (.1, -.206, .575)], .008, 6, "CHROME")
        with b.at(0, -.2, .49, rx=90): b.text("CITY NEWS", .055, "SIGN", bold=True)
        for s in (1, -1):
            with b.at(s * .225, 0, .74, rx=90, rz=90 * s): b.text("NEWS", .11, "SIGN", bold=True)
        with b.at(0, 0, 1.1505): b.text("FREE", .07, "SIGN", bold=True)
    return b
def planter_tree_pit():
    b = B(44); W, D, H = 2.7, 1.5, .46; x, y = W / 2 - .02, D / 2 - .02
    b.box((-x, -y, .0), (x, y, .03), "LITTER"); [b.box(a, c, ("GRANITE", (215, 215, 212)), .006) for a, c in (((-W / 2, -D / 2, 0), (W / 2, -D / 2 + .05, .05)), ((-W / 2, D / 2 - .05, 0), (W / 2, D / 2, .05)), ((-W / 2, -D / 2 + .05, 0), (-W / 2 + .05, D / 2 - .05, .05)), ((W / 2 - .05, -D / 2 + .05, 0), (W / 2, D / 2 - .05, .05)))] if L.Q < 2 else None
    P = [(-x, -y), (x, -y), (x, y), (-x, y)]
    for z in (H, H - .11, .1): b.tube([(*p, z) for p in P], 0, 4, I, flat=(.02, .012) if z < H else (.03, .018), closed=True, tol=0)
    for p, n in ((0, 9), (1, 5), (2, 9), (3, 5)):
        a, c = P[p], P[(p + 1) % 4]; n = n if L.Q == 0 else max(2, n // 3)
        for i in range(n):
            u = i / n; q = (a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u); s = .014 if i == 0 else .007; b.box((q[0] - s, q[1] - s, 0), (q[0] + s, q[1] + s, H + (.05 if i == 0 else 0)), I)
            if L.Q == 0: 
                if i == 0: b.ball((q[0], q[1], H + .07), .026, 8, I)
    return b
def muni_meter():
    b = B(42); C = ("SASH", (52, 60, 74)); K = ("SASH", (34, 36, 40)); b.box((-.17, -.15, 0), (.17, .15, .05), K, .01)
    with b.at(-.155, 0, 0, rx=90, rz=90): b.plate([(-.13, .05), (.13, .05), (.13, 1.62), (.09, 1.68), (-.06, 1.68), (-.13, 1.58)], .31, C, bev=.012)
    b.box((-.13, -.138, .92), (.13, -.128, 1.5), "ALU", .004)
    if L.Q < 2:
        with b.at(0, -.138, 0, rx=90):
            quad(b, -.095, 1.36, .095, 1.46, ("SIGN", (120, 150, 130)), .003); quad(b, -.1, 1.355, .1, 1.465, K, .0008); [b.cbox((-.055 + .035 * (i % 4), 1.31 - .032 * (i // 4), .003), (.022, .02, .006), K) for i in range(12 if L.Q == 0 else 0)]; quad(b, .072, 1.2, .1, 1.225, ("SIGN", (30, 150, 80))); quad(b, -.08, 1.06, .08, 1.12, "DARK"); quad(b, -.1, .94, .1, 1.03, "DARK")
        with b.at(0, -.13, .7, rx=90): disc(b, .085, 20, ("SIGN", (0, 110, 70))); b.text("P", .12, "SIGN", z=.003, bold=True)
        for s in (1, -1):
            with b.at(s * .155, 0, 1.3, rx=90, rz=90 * s): disc(b, .1, 20, ("SIGN", (0, 110, 70))); b.text("P", .14, "SIGN", z=.003, bold=True)
    b.cyl(.022, 1.68, 1.8, 10, K)
    with b.at(0, 0, 1.83, rx=28): b.box((-.17, -.12, -.012), (.17, .12, .012), K, .005); quad(b, -.155, -.105, .155, .105, "CARGLASS", .0135); [quad(b, -.155 + .062 * i - .0012, -.105, -.155 + .062 * i + .0012, .105, "ALU", .0145) for i in range(1, 5)] if L.Q == 0 else None
    return b
def scaffold_bay():
    """sidewalk shed bay: x from -1.5 to 1.5 (posts on the left end only so bays tile), street side at -y"""
    b = B(42); W, D, H = 3.0, 2.44, 2.7; ST = ("SASH", (118, 122, 120)); GR = ("SASH", (18, 66, 48)); WD = ("WOOD", (200, 180, 150)); x = -W / 2 + .06
    for y in (-D / 2 + .1, D / 2 - .1):
        with b.at(x, y): b.cyl(.044, .03, H - .28, 12, ST); b.box((-.1, -.1, .02), (.1, .1, .032), ST); b.box((-.16, -.13, 0), (.16, .13, .02), WD); b.box((-.07, -.07, H - .29), (.07, .07, H - .275), ST)
        # I-beam girts along the shed
        for z0, z1, w in ((H - .275, H - .262, .05), (H - .262, H - .128, .004), (H - .128, H - .115, .05)): b.box((-W / 2, y - w, z0), (W / 2, y + w, z1), ST, skip="-x+x" if L.Q else "")
        b.tube([(-W / 2, y, 1.42), (W / 2, y, 1.42)], .021, 8, ST) if y > 0 else b.tube([(-W / 2, y, 2.02), (W / 2, y, 2.02)], .021, 8, ST)
        if L.Q < 2: b.tube([(x + .02, y + .03, 1.55 if y > 0 else 2.06), (x + .9, y + .03, H - .3)], .017, 6, ST); b.tube([(W / 2 + .04, y + .03, 1.55 if y > 0 else 2.06), (W / 2 - .84, y + .03, H - .3)], .017, 6, ST)
        if L.Q == 0: b.box((x - .06, y - .06, (1.42 if y > 0 else 2.02) - .04), (x + .06, y + .06, (1.42 if y > 0 else 2.02) + .04), ST, .012)
    b.tube([(x, -D / 2 + .1, 2.12), (x, D / 2 - .1, 2.12)], .021, 8, ST)
    n = (7, 4, 0)[L.Q]
    for i in range(n): q = -W / 2 + W * (i + .5) / n; b.box((q - .022, -D / 2 + .02, H - .115), (q + .022, D / 2 - .02, H - .02), WD, skip="+z")
    b.box((-W / 2, -D / 2 + .02, H - .02), (W / 2, D / 2 - .02, H + .02), WD, skip="-x+x")
    # plywood parapet, painted hunter green, with battens and joints
    for y, s in ((-D / 2, -1), (D / 2, 1)):
        h = 1.08 if s < 0 else .5; b.box((-W / 2, y, H - .16 if s < 0 else H - .02), (W / 2, y - s * .02, H + h), GR, skip="-x+x")
        if L.Q < 2:
            for i in range(3): q = -W / 2 + 1.22 * i; b.box((q + .002, y + s * .0015, H - .16 if s < 0 else H - .02), (q + .008, y + s * .001, H + h), "DARK") if L.Q == 0 else None
            b.box((-W / 2, y + s * .022, H + h - .09), (W / 2, y, H + h), GR, skip="-x+x"); b.box((-W / 2, y + s * .022, H - .16 if s < 0 else H - .02), (W / 2, y, H - .07 if s < 0 else H + .07), GR, skip="-x+x")
            for i in range(3): q = -W / 2 + .3 + i * 1.2; b.box((q - .045, y - s * .02, H), (q + .045, y - s * .06, H + h - .03), WD)
    if L.Q < 2:
        for y in (-.55, .55): b.box((-.6, y - .06, H - .175), (.6, y + .06, H - .115), ("SASH", (215, 215, 210)), .008); b.box((-.57, y - .05, H - .186), (.57, y + .05, H - .174), "LAMPGLOW", 0)
        with b.at(0, -D / 2 - .0015, H + .5, rx=90): quad(b, -.45, -.18, .45, .2, ("SIGN", (236, 236, 228))); [quad(b, -.4, .12 - i * .07, .4 - (i * 37 % 5) * .08, .145 - i * .07, ("SIGN", (40, 44, 60)), .003) for i in range(4)]
    return b
def halal_cart():
    """stainless push cart: long side with the serving window faces -y"""
    b = B(44); S = "ALU"; K = ("SASH", (34, 34, 36)); W, D = 2.5, 1.25; z0, z1 = .42, 2.12; x, y = W / 2, D / 2; R = ("SIGN", (205, 32, 30)); Y = ("SIGN", (252, 206, 40)); q0 = L.Q == 0
    b.box((-x, -y, z0), (x, y, 1.02), S, .015)            # lower body
    b.box((-x, y - .05, 1.02), (x, y, z1), S, .01)
    for s in (-1, 1): b.box((s * x, -y + .02, 1.02), (s * (x - .04), y - .05, z1), S, .008)
    b.box((-x - .05, -y - .1, z1), (x + .05, y + .05, z1 + .09), S, .02); b.box((-x + .04, -y, 1.86), (x - .04, -y + .05, z1), S, .006); b.box((-x + .04, -y + .02, 1.02), (x - .04, y - .05, 1.03), "ALU")
    b.box((-x - .02, -y - .28, .985), (x - .5, -y + .02, 1.015), S, .008)       # serving shelf
    for px in (-x + .25, .1, x - .75): b.tube([(px, -y, .78), (px, -y - .22, .98)], .012, 6, S) if L.Q < 2 else None
    for px in (-.42, .42) if L.Q < 2 else (): b.box((px - .02, -y + .0, 1.02), (px + .02, -y + .04, 1.87), S, .004)
    # inside: griddle, pans, counter, dark back
    b.box((-x + .05, y - .06, 1.04), (x - .05, y - .052, z1 - .02), ("SASH", (120, 122, 124)))
    if L.Q < 2:
        b.box((-x + .1, -.35, 1.03), (-.2, .42, 1.12), K, .01); b.box((-x + .15, -.3, 1.12), (-.25, .37, 1.128), ("SASH", (70, 60, 52)))
        for i in range(4): px = .02 + i * .27; b.box((px, -.3, 1.03), (px + .24, .3, 1.1), S, .006); quad(b, px + .015, -.285, px + .225, .285, ("SASH", ((188, 120, 40), (232, 196, 96), (80, 130, 50), (190, 60, 40))[i]), 1.1015)
        for i in range(9 if q0 else 4): a = i * 2.4; b.ball((-.75 + .3 * sin(a * 1.7), .02 + .2 * cos(a * 2.3), 1.14), .045, 6, ("SASH", (150, 84, 40)), rz=.02)
        for i in range(4 if q0 else 0):
            with b.at(-1.05 + .085 * i, -y - .12, 1.015): b.lathe([(0, 0), (.03, 0), (.032, .13), (.012, .16), (.006, .2), (0, .2)], 8, ("SASH", ((230, 226, 214), (196, 30, 26), (232, 196, 40), (230, 226, 214))[i]))
        b.box((.25, -y - .24, 1.015), (.55, -y - .06, 1.13), S, .006); b.box((.27, -y - .22, 1.13), (.53, -y - .08, 1.14), ("FABRIC", (236, 234, 228)))
    # graphics
    with b.at(0, -y, 0, rx=90):
        with b.at(0, .7, .001):
            quad(b, -x + .06, -.19, x - .06, .2, Y); quad(b, -x + .06, -.19, x - .06, -.13, R, .003); quad(b, -x + .06, .155, x - .06, .2, R, .003)
            if L.Q < 2:
                with b.at(0, .015): b.text("HALAL FOOD", .24, R, z=.003, bold=True)
                for i, col in enumerate(((190, 120, 50), (232, 190, 90), (150, 80, 40), (110, 140, 60))):      # plates of food
                    with b.at((-1.08, -.88, .88, 1.08)[i], .015): disc(b, .09, 14, ("SIGN", (245, 245, 240)), .003); b.face([(.065 * cos(a) * (1 + .15 * sin(3 * a + i)), .06 * sin(a)) for a in [2 * pi * k / 10 for k in range(10)]], ("SIGN", col), .0045); b.face([(.03 + .028 * cos(a), .015 + .03 * sin(a)) for a in [2 * pi * k / 8 for k in range(8)]], ("SIGN", (70, 130, 50) if i % 2 else (215, 60, 40)), .006)
    with b.at(0, -y - .1, z1 + .045, rx=90): b.text("CHICKEN & RICE    LAMB GYRO    FALAFEL", .062, R, bold=True)
    if L.Q < 2:
        for i in range(3):
            px = -1.02 + i * .3; 
            with b.at(px, -y - .0, 1.98, rx=90): quad(b, -.13, -.1, .13, .1, ("SIGN", (250, 246, 230)), .006); quad(b, -.11, .03, .11, .08, R, .0075); [quad(b, -.11, .0 - k * .03, .1 - k * .02, .012 - k * .03, ("SIGN", (50, 50, 54)), .0075) for k in range(3)]
        for s in (1, -1):
            with b.at(s * x, 0, 0, rx=90, rz=90 * s):
                quad(b, -.5, .55, .5, .95, Y, .0015); 
                with b.at(0, .75): b.text("GYRO", .24, R, z=.003, bold=True)
                quad(b, -.45, 1.2, .45, 1.95, ("SIGN", (178, 26, 26)), .0015); 
                with b.at(0, 1.72): b.text("HALAL", .22, Y, z=.003, bold=True)
                with b.at(0, 1.42): disc(b, .17, 18, ("SIGN", (245, 245, 238)), .003); b.face([(.13 * cos(a) * (1 + .12 * sin(4 * a)), .12 * sin(a)) for a in [2 * pi * k / 14 for k in range(14)]], ("SIGN", (206, 140, 60)), .0045)
    # running gear, tanks, tow bar
    b.box((-x + .1, -y + .1, .34), (x - .1, y - .1, z0), K)
    for sx in (-.62, .62):
        for sy in (-1, 1):
            with b.at(sx, sy * (y - .1), .23, rx=90): b.lathe([(0, -.05), (.12, -.05), (.13, -.06), (.21, -.06), (.23, -.045), (.23, .045), (.21, .06), (.13, .06), (.12, .05), (0, .05)], 20, "RUBBER"); b.cyl(.12, -.056, .056, 14, S)
    for px in (x - .25, x - .55) if L.Q < 2 else ():
        with b.at(px - .02, y + .16, .1): b.lathe([(0, 0), (.13, 0), (.15, .03), (.15, .36), (.12, .43), (.05, .46), (.05, .5), (0, .5)], 14, ("SASH", (222, 222, 216))); (b.lathe([(.085, .45), (.095, .45), (.095, .56), (.085, .56), (.085, .45)], 10, ("SASH", (222, 222, 216))) if q0 else None)
    b.box((x - .75, y, .08), (x - .1, y + .32, .1), S); b.tube([(-x, -.25, .4), (-x - .45, 0, .4), (-x, .25, .4)], .02, 6, K) if L.Q < 2 else None
    # exhaust hood and umbrella on the serving side
    b.box((-.9, -.1, z1 + .09), (-.35, .35, z1 + .3), S, .015); 
    with b.at(-.62, .12): b.cyl(.09, z1 + .3, z1 + .55, 14, S); b.lathe([(.15, z1 + .56), (.15, z1 + .6), (0, z1 + .66)], 14, S)
    ux, uy, uz = .55, -y - .18, 2.5; b.tube([(ux, uy, .98), (ux, uy, uz + .33)], .016, 8, ("SASH", (225, 225, 220))); n = 8; Ru = 1.05
    for i in range(n):
        a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; col = ("FABRIC", (226, 38, 34)) if i % 2 else ("FABRIC", (250, 206, 44)); P = lambda u, a, dz=0: (ux + Ru * u * cos(a), uy + Ru * u * sin(a), uz + .32 * (1 - u ** 1.7) + dz); am = (a0 + a1) / 2; m = 3 if L.Q == 0 else 1
        rows = [[P(k / m, a0), (lambda p: (p[0], p[1], p[2] - .02 * k / m))(P(k / m * .965, am)), P(k / m, a1)] for k in range(1, m + 1)]; v = [P(0, 0)] + sum(rows, []); f = [(0, 1, 2), (0, 2, 3)] + [(1 + 3 * k + j, 4 + 3 * k + j, 5 + 3 * k + j, 2 + 3 * k + j) for k in range(m - 1) for j in (0, 1)]
        o = rows[-1]; j = len(v); v += [(p[0], p[1], p[2] - .13) for p in o]; b0 = 1 + 3 * (m - 1); f += [(b0, j, j + 1, b0 + 1), (b0 + 1, j + 1, j + 2, b0 + 2)]
        b.add(v, f, col); b.add([(p[0] - (p[0] - ux) * .004, p[1] - (p[1] - uy) * .004, p[2] - .004) for p in v], [q[::-1] for q in f], col)
        if q0: b.tube([P(.02, a0, -.012), P(.5, a0, -.012), P(.99, a0, -.012)], .005, 4, ("SASH", (225, 225, 220)), tol=0)
    b.lathe([(0, uz + .32), (.03, uz + .32), (.02, uz + .37), (0, uz + .39)], 8, ("SASH", (225, 225, 220)))
    return b

T = dict(
    nyc_lamp=dict(fn=nyc_lamp, dist=(35, 110, 700), views=[{"d": (-1, -.35, .02)}, {"look": (0, -1.4, 10.4), "r": 1.5, "d": (-1, -.6, -.35)}, {"look": (0, 0, .5), "r": .7}]),
    nyc_signal=dict(fn=nyc_signal, dist=(30, 100, 500), views=[{"d": (1, -.45, .02)}, {"look": (0, -4.7, 5.4), "r": .75, "d": (1, -.5, -.1)}, {"look": (0, -.1, 2.7), "r": .5, "d": (.5, -1, 0)}, {"look": (0, 0, .6), "r": .9}]),
    street_sign=dict(fn=street_sign, dist=(30, 80, 260), views=[{}, {"look": (0, 0, 3.25), "r": .55, "d": (.45, -1, .05)}]),
    parking_sign=dict(fn=parking_sign, dist=(20, 60, 220), views=[{}, {"look": (0, 0, 2.35), "r": .55, "d": (-.3, -1, 0)}]),
    hydrant=dict(fn=hydrant, dist=(16, 50, 240), views=[{}, {"d": (.6, -1, .5)}]),
    mailbox=dict(fn=mailbox, dist=(18, 55, 260), views=[{}, {"d": (1, .4, .3)}]),
    trash_nyc=dict(fn=trash_nyc, dist=(14, 45, 240), views=[{}, {"d": (.4, -1, 1.)}]),
    bus_shelter=dict(fn=bus_shelter, dist=(30, 90, 400), views=[{}, {"d": (.7, -1, .1)}, {"d": (.8, .7, .2)}]),
    subway_entrance=dict(fn=subway_entrance, dist=(28, 85, 400), ao=2., views=[{"d": (-.8, -1, .5), "nog": True, "r": 3.6, "look": (0, 0, .9)}, {"d": (.6, 1, .3), "nog": True, "r": 3.2, "look": (0, .6, 1.)}, {"d": (0, -1, .9), "nog": True, "r": 2.6, "look": (0, -.6, .0)}]),
    subway_115=dict(fn=subway_115, dist=(28, 85, 400), ao=2., views=[{"d": (0, -1, .5), "nog": True, "r": 2.6, "look": (0, 0, .3)}, {"d": (.6, 1, .3), "nog": True, "r": 2.2, "look": (0, .6, 1.)}]),
    subway_110=dict(fn=subway_110, dist=(28, 85, 400), ao=2., views=[{}]),
    newsbox=dict(fn=newsbox, dist=(18, 50, 220), views=[{}, {"d": (.6, -1, .6)}]),
    planter_tree_pit=dict(fn=planter_tree_pit, dist=(20, 55, 260), views=[{}]),
    muni_meter=dict(fn=muni_meter, dist=(20, 55, 240), views=[{}, {"look": (0, 0, 1.4), "r": .5}]),
    scaffold_bay=dict(fn=scaffold_bay, dist=(28, 80, 420), views=[{}, {"d": (.3, -1, -.22)}, {"d": (.5, 1, .1)}]),
    halal_cart=dict(fn=halal_cart, dist=(25, 70, 320), views=[{}, {"d": (.7, -1, .25)}, {"look": (0, -.6, 1.3), "r": 1.0, "d": (-.3, -1, .1)}]))
T.update(nyc_lamp2=dict(fn=nyc_lamp2, dist=(35, 110, 700), views=[{"d": (-1, -.35, .02)}]), nyc_lamp_med=dict(fn=nyc_lamp_med, dist=(35, 110, 700), views=[{"d": (-1, -.35, .02)}]), nyc_mast=dict(fn=nyc_mast, dist=(35, 110, 700), views=[{"d": (-1, -.35, .02)}]), sig_red=dict(fn=lambda: sig_head(0), dist=(25, 80, 400), views=[{}]), sig_green=dict(fn=lambda: sig_head(2), dist=(25, 80, 400), views=[{}]),
    sig_ped=dict(fn=sig_ped, dist=(25, 80, 300), views=[{}]), bus_pole=dict(fn=bus_pole, dist=(20, 60, 260), views=[{}]))
T.update({slug(k): dict(fn=stop_name(v), lods=2, dist=(22, 90), views=[{}]) for k, v in STOPS.items()})
if __name__ == "__main__": run(T)
