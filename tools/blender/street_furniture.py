"""Campus furniture: lamps, benches, bins, posts, gates, signs.  blender -b --python tools/blender/street_furniture.py -- OUTDIR [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; G = "GRANITE"

def flutes(n, depth, z0=-9, z1=99):
    """scalloped flutes with narrow fillets, faded out near z0 and z1"""
    def f(a, r, z):
        u = (a * n / (2 * pi)) % 1; k = max(0, 1 - (abs(u - .5) / .42) ** 2.2); return r - depth * k * (z0 <= z <= z1)
    return f
def globe(b, z, pts, n=36, m="GLOBE"):
    b.lathe([(r, z + h) for r, h in pts], n, m, rf=(lambda a, r, zz: r * (1 + (.011 if int(round(a / (2 * pi) * n)) % 2 else -.011))) if L.Q == 0 else None, exact=L.Q == 0, tol=.6)

ACORN = [(.075, 0), (.104, .012), (.128, .05), (.15, .105), (.166, .165), (.172, .215), (.168, .262), (.152, .306), (.124, .342), (.09, .367), (.055, .384), (.03, .395), (.026, .41), (.03, .425), (.019, .444), (0, .452)]
def campus_lamp():
    b = B(40)
    # cast base: drum, tapering fluted column section, collars
    b.lathe([(0, 0), (.19, 0), (.19, .012), (.182, .02), (.15, .024), (.147, .03), (.15, .05), (.145, .17), (.15, .18), (.156, .188), (.156, .204), (.148, .214), (.136, .222), (.133, .238), (.139, .246), (.139, .256), (.128, .268), (.121, .276)], 22, I)
    b.lathe([(.121, .276), (.121, .30), (.106, .96), (.106, .985)], 64, I, rf=flutes(16, .011, .29, .97), exact=L.Q == 0, tol=3)
    b.lathe([(.106, .985), (.112, .992), (.126, 1.0), (.133, 1.012), (.133, 1.026), (.124, 1.036), (.111, 1.044), (.103, 1.062), (.1, 1.085), (.103, 1.108), (.114, 1.118), (.12, 1.13), (.12, 1.142), (.112, 1.152), (.09, 1.164), (.078, 1.18), (.074, 1.2)], 22, I)
    b.lathe([(.074, 1.2), (.074, 1.24), (.05, 3.3), (.05, 3.33)], 48, I, rf=flutes(12, .0075, 1.22, 3.31), exact=L.Q == 0, tol=3)
    b.lathe([(.05, 3.33), (.056, 3.335), (.063, 3.345), (.063, 3.357), (.055, 3.366), (.052, 3.38), (.056, 3.42), (.07, 3.47), (.088, 3.515), (.097, 3.55), (.099, 3.585), (.108, 3.592), (.116, 3.603), (.116, 3.622), (.108, 3.632), (.104, 3.65), (.104, 3.715), (.112, 3.722), (.118, 3.734), (.118, 3.75), (.108, 3.757), (.075, 3.758), (0, 3.758)], 22, I)
    if L.Q == 0:
        for i in range(8):          # leaf brackets on the bell of the capital
            with b.at(rz=i * 45): b.tube([(.053, 0, 3.385), (.066, 0, 3.425), (.083, 0, 3.475), (.101, 0, 3.53), (.114, 0, 3.572), (.112, 0, 3.588)], 0, 4, I, flat=(.016, .012))
        with b.at(0, -.114, .62, rx=88.7): b.plate(rrect(.105, .42, .02, 2), .007, I, bev=.003)
        for i in range(4):
            with b.at(rz=45 + i * 90): b.box((.158, -.014, .012), (.186, .014, .03), I, .004)
    globe(b, 3.757, ACORN); return b

def campus_lamp_green():
    """patinated 1900s standard with a spherical globe beside St Paul's Chapel and Low Plaza; not exported unless asked for by name"""
    V = "VERDIGRIS"; b = B(40); oct_ = lambda p, m=V: b.lathe(p, 8, m, exact=True, tol=.5, a0=pi / 8, a1=2 * pi + pi / 8)
    o = B(30); o.lathe([(0, 0), (.36, 0), (.36, .05), (.345, .065), (.31, .10), (.3, .14), (.27, .2), (.262, .235), (.268, .25), (.262, .275), (.225, .31), (.205, .35), (.2, .4)], 8, V, exact=True, a0=pi / 8, a1=2 * pi + pi / 8)
    b.lathe([(.2, .4), (.15, .41), (.115, .43), (.105, .455), (.12, .475), (.16, .5), (.19, .535), (.198, .575), (.185, .615), (.15, .645), (.11, .66), (.098, .68), (.095, .76), (.105, .775), (.118, .785), (.118, .8), (.1, .815), (.086, .83)], 28, V)
    b.lathe([(.086, .83), (.086, .87), (.062, 2.72), (.062, 2.75)], 48, V, rf=flutes(12, .009, .85, 2.73), exact=L.Q == 0, tol=3)
    b.lathe([(.062, 2.75), (.075, 2.76), (.08, 2.775), (.07, 2.79), (.066, 2.82), (.08, 2.87), (.12, 2.91), (.165, 2.93), (.172, 2.945), (.165, 2.96), (.11, 2.97), (.1, 2.99), (0, 2.99)], 28, V); b.ball((0, 0, 3.165), .19, 24, "GLOBE"); b.lathe([(.055, 3.345), (.06, 3.35), (.055, 3.365), (.03, 3.385), (.02, 3.41), (0, 3.43)], 14, "BRONZE"); return [b, o]

def campus_bench():
    b = B(50); W = 1.8
    prof = [(.33, .872), (.305, .815), (.248, .575), (.218, .478), (.165, .43), (.08, .425), (-.15, .443), (-.205, .432), (-.232, .4), (-.228, .372)]     # (y, z): back top to seat nose
    n = (27, 12, 1)[L.Q]; w = (.042, .1, W - .12)[L.Q]; x0 = W / 2 - .085
    for i in range(n):
        x = -x0 + 2 * x0 * (i / (n - 1) if n > 1 else .5); p = prof if L.Q == 0 else [prof[j] for j in ((0, 2, 3, 4, 6, 9) if L.Q == 1 else (0, 4, 7))]; b.tube([(x, y, z) for y, z in p], 0, 4, I, flat=(w, .006) if True else None, tol=0)
    for y, z in ((.327, .838), (.222, .475), (-.214, .39)): b.tube([(-W / 2 + .05, y + .012, z), (W / 2 - .05, y + .012, z)], .016, 8, I)
    b.box((-W / 2 + .05, -.02, .392), (W / 2 - .05, .02, .43), I, .005); b.tube([(-W / 2 + .06, .03, .2), (W / 2 - .06, .03, .2)], .012, 6, I)
    for s in (-1, 1):
        for x in (s * (W / 2 - .045),):
            b.tube([(x, .43, .012), (x, .36, .12), (x, .30, .3), (x, .262, .47), (x, .3, .64), (x, .345, .86), (x, .352, .885)], [.024, .023, .022, .022, .02, .018, .014], 8, I, tol=0)
            b.tube(bez([(x, -.27, .012), (x, -.245, .14), (x, -.215, .29), (x, -.225, .43), (x, -.262, .56), (x, -.25, .635), (x, -.18, .66), (x, -.02, .655), (x, .14, .655), (x, .29, .69)], 3), .019, 8, I)
            b.tube([(x, -.22, .40), (x, 0, .385), (x, .27, .42)], .017, 8, I); b.tube([(x, -.225, .18), (x, .34, .18)], .013, 6, I)
            if L.Q < 2: b.tube([(x, .01 + .11 * cos(a), .522 + .122 * sin(a)) for a in [i * 2 * pi / 14 for i in range(14)]], .01, 5, I, closed=True); b.tube([(x, -.205, .5), (x, -.1, .522)], .009, 5, I); b.tube([(x, .12, .522), (x, .262, .53)], .009, 5, I)
            for y in (.43, -.27):
                with b.at(x, y, 0): b.cyl(.036, 0, .018, 12, I, .004)
    return b

def stone_bench():
    b = B(48); W, D = 2.2, .72
    if L.Q == 0: b.sweep([(-W / 2 + .03, -D / 2 + .03), (W / 2 - .03, -D / 2 + .03), (W / 2 - .03, D / 2 - .03), (-W / 2 + .03, D / 2 - .03)], [(-.2, .355), (-.012, .355), (0, .362), (.012, .372), (.024, .378), (.03, .388), (.03, .444), (.024, .452), (.012, .458), (-.2, .458)], G, closed=True); b.box((-W / 2 + .23, -D / 2 + .23, .355), (W / 2 - .23, D / 2 - .23, .458), G)
    else: b.box((-W / 2, -D / 2, .365), (W / 2, D / 2, .458), G)
    # console legs: volute under the slab, waisted middle, flared foot
    side = [(.31, 0), (.31, .062), (.302, .07), (.27, .078), (.238, .1), (.214, .14), (.206, .19), (.216, .225), (.236, .246), (.262, .252), (.284, .262), (.296, .285), (.294, .312), (.28, .332), (.262, .345), (.262, .356)]
    side = side if L.Q == 0 else [side[i] for i in (0, 2, 5, 9, 12, 15)] if L.Q == 1 else [side[i] for i in (0, 5, 15)]; out = side + [(-y, z) for y, z in reversed(side)]
    for s in (-1, 1):
        with b.at(s * .72 - .13, 0, 0, rx=90, rz=90): b.plate(out, .26, G, bev=.008)
        if L.Q == 0:
            for t in (-1, 1):
                with b.at(s * .72 - .137, t * .262, .3, ry=90): b.lathe([(0, 0), (.024, 0), (.03, .006), (.03, .268), (.024, .274), (0, .274)], 12, G)
            for e in (-.13, .13):
                with b.at(s * .72 + e, 0, .19, rx=90, rz=90 if e > 0 else -90): b.plate([(-.13, -.07), (.13, -.07), (.115, .06), (-.115, .06)], .01, G, bev=.004)
    return b

def exedra_bench():
    b = B(46); R = 5.; half = math.asin(2. / R); n = (18, 9, 4)[L.Q]; cy = R - .35; P = lambda a, r: (r * sin(a), r * cos(a) - cy)
    # concave side toward -y: radii grow toward the back
    sec = [(-.30, 0), (-.30, .075), (-.27, .085), (-.255, .11), (-.245, .30), (-.262, .335), (-.315, .36), (-.33, .375), (-.335, .42), (-.322, .445), (-.295, .452), (.02, .44), (.055, .452), (.075, .48), (.125, .80), (.135, .83), (.158, .846), (.27, .85), (.29, .838), (.30, .815), (.30, 0)]
    sec = sec if L.Q == 0 else [sec[i] for i in (0, 1, 4, 7, 9, 10, 11, 13, 14, 16, 17, 20)] if L.Q == 1 else [sec[i] for i in (0, 9, 11, 14, 17, 20)]
    k = 4; g = .004 if L.Q == 0 else 0            # four stones with open 8 mm joints on a recessed core
    for j in range(k):
        a0 = -half + 2 * half * j / k + g / R; a1 = -half + 2 * half * (j + 1) / k - g / R; m = max(1, round(n / k)); path = [P(a0 + (a1 - a0) * i / m, R) for i in range(m + 1)]; b.sweep([(p[0], p[1]) for p in path], [(-u, z) for u, z in reversed(sec)], G, tol=0)
    if L.Q == 0: b.sweep([P(-half * .99 + 2 * half * .99 * i / 8, R) for i in range(9)], [(.24, .01), (.24, .42), (-.1, .42), (-.13, .82), (-.28, .82), (-.28, .01)], G, tol=0)
    for s in (-1, 1):       # wing blocks closing the ends
        a = s * (half + .13 / R + .001); x, y = P(a, R)
        with b.at(x, y, 0, rz=-math.degrees(a)): b.box((-.13, -.36, 0), (.13, .32, .87), G, .018); (b.box((-.15, -.38, 0), (.15, .34, .1), G, .012) if L.Q < 2 else None)
    return b

def cafe_set():
    """round table on a strapped pedestal with four curved strap seats on tube loops, as on the Mudd and Avery plazas"""
    b = B(50); R = .56
    b.lathe([(0, .735), (R - .05, .735), (R - .005, .728), (R, .735), (R, .752), (R - .006, .76), (R - .03, .762), (R - .05, .757), (0, .757)], 40, I)
    if L.Q == 0:            # punched slots read as dark dashes in the top
        s = B(30)
        for r, n in ((.14, 10), (.23, 16), (.32, 22), (.41, 28)):
            for i in range(n):
                a = 2 * pi * (i + (.5 if n % 4 else 0)) / n; w = pi / n * .62; b.add([(q * cos(t), q * sin(t), .7578) for q, t in ((r - .011, a - w), (r + .011, a - w), (r + .011, a + w), (r - .011, a + w))], [(0, 1, 2, 3)], "DARK")
    b.cyl(.05, .1, .74, 12, I); n = (16, 8, 0)[L.Q]
    for i in range(n):
        a = 2 * pi * i / n
        with b.at(rz=math.degrees(a)): b.tube([(.2, 0, .73), (.125, 0, .66), (.115, 0, .5), (.115, 0, .25), (.135, 0, .13), (.2, 0, .1)], 0, 4, I, flat=(.028, .005), tol=0)
    if L.Q == 2: b.cyl(.12, .1, .735, 6, I)
    b.cyl(.21, .088, .1, 20, I); b.cyl(.19, .722, .735, 20, I)
    for k in range(4):
        with b.at(rz=45 + 90 * k):
            hw = radians(29); r0, r1 = .74, 1.04; m = (17, 8, 1)[L.Q]
            for i in range(m):
                a = -hw + 2 * hw * (i + .5) / m; w = 2 * hw * r0 / m * (.62 if L.Q < 2 else 1.1); c, s = cos(a), sin(a); p = [(r0 - .01, .432), (r0 + .012, .459), (r1 - .012, .459), (r1 + .01, .432)]; p = p if L.Q == 0 else [p[1], p[2]]; b.tube([(r * c, r * s, z) for r, z in p], 0, 4, I, flat=(w, .005), tol=0)
            for r in (r0 + .01, r1 - .01): b.tube([(r * cos(-hw + 2 * hw * i / 8), r * sin(-hw + 2 * hw * i / 8), .44) for i in range(9)], .011, 6, I)
            for s in (-1, 1):           # looped tube from foot ring under the seat back to the pedestal
                a = s * hw * .62; c, d = cos(a), sin(a); y = lambda r: d * r
                b.tube(bez([(.13, s * .05, .13), (.36, s * .14, .055), (.68, d * .76, .035), (.93, d * .95, .045), (1.07, d * 1.03, .14), (1.08, d * 1.03, .3), (1.0, d * 1.0, .425), (.86, d * .9, .44), (.76, d * .82, .43)], (2, 1, 1)[L.Q]), .017, 7, I)
    return b

def trash_campus():
    b = B(50); n = (30, 14, 0)[L.Q]; prof = [(.262, .045), (.292, .1), (.296, .3), (.296, .72), (.304, .8), (.335, .875), (.352, .885)]
    for i in range(n):
        a = 2 * pi * i / n
        with b.at(rz=math.degrees(a)): b.tube([(r, 0, z) for r, z in (prof if L.Q == 0 else [prof[j] for j in (0, 1, 3, 6)])], 0, 4, I, flat=((.036, .075)[L.Q], .006), tol=0)
    b.lathe([(0, .05), (.27, .05), (.284, .1), (.284, .80), (.27, .80), (.27, .55), (0, .55)] if L.Q < 2 else [(0, .0), (.29, .05), (.3, .8), (.35, .885), (.25, .8), (0, .5)], 24, "DARK" if L.Q < 2 else I)
    b.lathe([(.35, .876), (.362, .88), (.364, .892), (.352, .9), (.34, .893), (.342, .88), (.35, .876)], 30, I); b.lathe([(.298, .735), (.309, .735), (.312, .8), (.3, .8), (.298, .735)], 30, I)
    b.lathe([(.25, .02), (.272, .02), (.3, .04), (.302, .085), (.29, .095), (.25, .06), (.25, .02)], 28, I)
    for i in range(3):
        with b.at(rz=120 * i): b.box((.18, -.03, 0), (.25, .03, .03), I)
    if L.Q == 0:            # lettering wrapped round the band
        for k in range(2):
            for i, c in enumerate("TRASH"):
                with b.at(rz=-90 + 180 * k + (i - 2) * 9.5):
                    with b.at(.3105, 0, .768, rx=90, rz=90): b.text(c, .05, ("SIGN", (225, 225, 220)), z=.0015, bold=True, res=2)
    return b

def chain_post():
    b = B(45); b.lathe([(0, 0), (.045, 0), (.045, .012), (.034, .02), (.026, .03), (.0245, .05), (.023, .655), (.03, .66), (.032, .668), (.028, .676), (.02, .682), (.017, .69), (.024, .7), (.0305, .714), (.031, .724), (.026, .738), (.014, .748), (0, .75)], 16, I)
    if L.Q == 0:
        for s in (-1, 1): b.tube([(s * .036 + .016 * cos(a), 0, .64 + .016 * sin(a)) for a in [2 * pi * i / 10 for i in range(10)]], .0045, 5, I, closed=True)
    return b

def bike_rack():
    b = B(45); w, h, r = .42, .86, .2; p = [(-w, 0, .01), (-w, 0, h - r)] + [(-w + r + r * cos(a), 0, h - r + r * sin(a)) for a in [pi - pi / 2 * i / 7 for i in range(1, 8)]] + [(w - r + r * cos(a), 0, h - r + r * sin(a)) for a in [pi / 2 - pi / 2 * i / 7 for i in range(0, 8)]] + [(w, 0, .01)]
    b.tube(p, .025, 12, I, tol=1.5); b.tube([(-w, 0, .42), (w, 0, .42)], .019, 10, I)
    for s in (-1, 1):
        with b.at(s * w, 0, 0): b.cyl(.075, 0, .01, 18, I, .003); [b.cbox((.052 * cos(a), .052 * sin(a), .014), (.016, .016, .01), "CHROME", .003) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)] if L.Q == 0 else None
    return b

def flagpole():
    b = B(40); H = 24.; o = B(30)
    o.lathe([(0, 0), (.95, 0), (.95, .14), (.93, .16), (.74, .16), (.74, .3), (.72, .32), (.56, .32), (0, .32)], 8, G, exact=True, a0=pi / 8, a1=2 * pi + pi / 8, tol=0)
    Z = "VERDIGRIS"
    b.lathe([(0, .32), (.5, .32), (.5, .36), (.485, .375), (.44, .385), (.425, .41), (.43, .44), (.45, .465), (.44, .49), (.39, .505), (.36, .53), (.345, .57)], 32, Z)
    b.lathe([(.345, .57), (.355, .64), (.345, .74), (.31, .84), (.26, .92), (.225, .97), (.21, 1.01)], 64, Z, rf=lambda a, r, z: r * (1 + .055 * abs(sin(a * 8)) * sin(pi * min(1, max(0, (z - .57) / .44))) ** .5), exact=L.Q == 0, tol=2)   # gadrooned vase
    b.lathe([(.21, 1.01), (.225, 1.02), (.24, 1.04), (.24, 1.06), (.225, 1.08), (.2, 1.09), (.185, 1.12), (.18, 1.2)], 28, Z); b.lathe([(.18, 1.2), (.18, 1.24), (.15, 1.9), (.15, 1.95)], 48, Z, rf=flutes(12, .014, 1.22, 1.93), exact=L.Q == 0, tol=3)
    b.lathe([(.15, 1.95), (.165, 1.96), (.18, 1.98), (.18, 2.0), (.165, 2.02), (.145, 2.035), (.135, 2.07), (.13, 2.12)], 28, Z)
    b.lathe([(.122, 2.05), (.12, 5), (.112, 9), (.1, 13), (.083, 17), (.062, 21), (.048, H - .42), (.048, H - .4), (.075, H - .39), (.08, H - .37), (.07, H - .34), (.03, H - .325), (.022, H - .29)], 20, ("PAINT", (228, 228, 224))); b.ball((0, 0, H - .15), .145, 18, ("BRONZE", (255, 235, 150)))
    if L.Q < 2: b.tube([(0, -.142, 1.62), (.0, -.15, 2.3), (0, -.085, H - .36)], .006, 4, ("FABRIC", (200, 200, 195)))
    if L.Q == 0: b.box((-.012, -.165, 1.5), (.012, -.14, 1.56), Z, .003); b.tube([(0, -.165, 1.44), (0, -.17, 1.53), (0, -.165, 1.62)], .008, 6, Z)
    return [b, o]

def low_flagpole():
    """the two poles beside the steps of Low Library: octagonal step, round granite drum in two tiers with letters, bronze foot, white pole, gilded ball and
    crown (diameters and heights from the tour at 278 and 286 and drone1 158; the wording of the drum cannot be read and is only hinted at)"""
    b = B(40); o = B(30); Z = "VERDIGRIS"; GO = ("BRONZE", (255, 206, 120)); W = ("PAINT", (232, 234, 232)); GP = ("LIMESTONE", (226, 222, 220)); H = 25.4
    o.lathe([(1.46, -.1), (1.46, .018), (1.36, .02)], 8, ("LIMESTONE", (206, 196, 188)), exact=True, a0=pi / 8, a1=2 * pi + pi / 8, tol=0); o.lathe([(1.35, 0), (1.35, .415), (1.33, .435), (.70, .435)], 8, GP, exact=True, a0=pi / 8, a1=2 * pi + pi / 8, tol=0)
    b.lathe([(.80, .43), (.80, .50), (.795, .505), (.795, .925), (.80, .93), (.80, .955), (.785, .97), (.762, .972), (.762, 1.165), (.745, 1.18), (.60, 1.18)], 64, GP)
    b.lathe([(.70, 1.18), (.725, 1.20), (.752, 1.25), (.757, 1.30), (.745, 1.36), (.715, 1.395), (.70, 1.405), (.685, 1.41)], 48, Z); b.lathe([(.685, 1.41), (.60, 1.425), (.50, 1.455), (.42, 1.50), (.365, 1.56), (.33, 1.625), (.325, 1.66)], 72, Z, rf=lambda a, r, z: r * (1 + .018 * sin(a * 24) * min(1, max(0, (r - .33) / .2))), exact=L.Q == 0, tol=2)
    b.lathe([(.325, 1.66), (.35, 1.665), (.352, 1.69), (.36, 1.70), (.40, 1.715), (.46, 1.745), (.488, 1.79), (.49, 1.835), (.47, 1.875), (.425, 1.90), (.385, 1.91), (.34, 1.935), (.30, 1.98), (.283, 2.04), (.278, 2.12), (.283, 2.17), (.31, 2.185), (.315, 2.21), (.30, 2.22), (.302, 2.32), (.316, 2.335), (.316, 2.36), (.28, 2.37)], 48, Z)
    b.lathe([(.27, 2.36), (.285, 2.37), (.285, 2.40), (.265, 2.415), (.26, 2.45), (.27, 2.47), (.27, 2.50), (.235, 2.52), (.218, 2.56), (.215, 5), (.205, 9), (.185, 14), (.145, 19), (.095, H - 1.2), (.088, H - 1.10), (.12, H - 1.09), (.125, H - 1.06), (.12, H - 1.03), (.04, H - 1.02), (.035, H - .97)], 28, W)
    b.ball((0, 0, H - .79), .195, 24, GO); b.rod((0, 0, H - 1.0), (0, 0, H - .5), .028, 8, GO)
    b.lathe([(.0, H - .50), (.215, H - .50), (.225, H - .485), (.215, H - .465), (.205, H - .455), (.215, H - .39), (.232, H - .36), (.222, H - .35), (.0, H - .36)], 32, GO)      # band of the crown
    for k in range(8):                                                             # four leaves and four arches curling outward
        a = k * pi / 4; ca, sa = cos(a), sin(a); P = lambda r, z: (r * ca, r * sa, H - .36 + z); big = k % 2 == 0
        b.tube([P(.215, 0), P(.27, .10), P(.315, .20), P(.32, .29), P(.27, .345), P(.19, .33)] if big else [P(.215, 0), P(.255, .09), P(.285, .17), P(.27, .23)], .026 if big else .02, 6, GO)
        b.ball(P(.30, .27) if big else P(.27, .24), .045 if big else .036, 8, GO)
        if big and L.Q < 2: b.tube([P(.32, .20), P(.20, .30), P(.04, .335)], .016, 5, GO)
    b.ball((0, 0, H - .03), .035, 8, GO)
    if L.Q < 2: b.tube([(0, -.225, 3.4), (0, -.226, 8), (0, -.20, 14), (0, -.11, H - 1.1)], .009, 4, ("FABRIC", (214, 196, 176)))
    if L.Q == 0:
        b.box((-.02, -.25, 3.36), (.02, -.21, 3.44), Z, .003); b.tube([(0, -.245, 3.28), (0, -.262, 3.4), (0, -.245, 3.52)], .009, 6, Z)
        for zz, ww in ((.80, .30), (.745, .38), (.69, .46), (.635, .34), (.58, .40)):      # five lines of small capitals, worn
            n = int(ww / .034)
            for i in range(n):
                if (i * 7 + int(zz * 100)) % 5 == 0: continue
                a = -pi / 2 + (i - (n - 1) / 2) * .034 / .795
                with b.at(.7965 * cos(a), .7965 * sin(a), zz): b.box((-.010, -.010, -.016), (.010, .010, .016), ("PAINT", (118, 114, 110)), 0)
    a = -pi / 2; pl = [(.768 * cos(a + t), .768 * sin(a + t)) for t in (-.13, -.065, 0, .065, .13)]; b.add([(x, y, z) for z in (1.0, 1.15) for x, y in pl], [(i, i + 1, i + 6, i + 5) for i in range(4)], ("BRONZE", (70, 66, 62)))      # dark plate
    return [b, o]

def scroll(b, c, r, s0, turns=1.15, m=I, w=.018, t=.008, n=11, tail=None):
    """flat-bar spiral in the XZ plane; s0 start angle, sign of turns gives the hand"""
    p = []
    for i in range(n): u = i / (n - 1); a = s0 + 2 * pi * turns * u; q = r * (1 - .74 * u); p.append((c[0] + q * cos(a), 0, c[1] + q * sin(a)))
    b.tube((list(tail) if tail else []) + p, 0, 4, m, flat=(t, w), tol=.6)
def cscroll(b, x, z, h, d, m=I, n=9, w=.02, sx=1.):
    """C scroll of height h with volutes at both ends, opening toward d (+1/-1 in x)"""
    r = h * .2; p = []; n = (8, 4, 3)[L.Q]
    for i in range(n): u = (i / (n - 1)) ** .8; a = pi / 2 - 1.7 * pi * (1 - u); q = r * (.36 + .64 * u); p.append((q * cos(a) * d, h / 2 - r + q * sin(a)))
    mid = [(-r * .72 * d, h * .4), (-r * 1.1 * d, h * .2), (-r * 1.2 * d, 0), (-r * 1.1 * d, -h * .2), (-r * .72 * d, -h * .4)]; mid = mid if L.Q == 0 else [mid[2]]; b.tube([(x + a * sx, 0, z + c) for a, c in p + mid + [(x0, -z0) for x0, z0 in reversed(p)]], 0, 4, m, flat=(.0095, w), tol=0, caps=False)
def spear(b, x, z, h, m=I, r=.02, y=0):
    with b.at(x, y, z): b.lathe([(.009, 0), (.014, h * .08), (.014, h * .13), (.008, h * .2), (r, h * .42), (r * .82, h * .6), (0, h)] if L.Q == 0 else [(.008, 0), (r, h * .4), (0, h)], 6 if L.Q == 0 else 4, m, exact=True, tol=0)

def iron_gate_leaf():
    b = B(38); W = 1.6; H = 3.6; x0, x1 = -W / 2, W / 2; q0 = L.Q == 0
    top = lambda x: 3.02 + .36 * (.5 - .5 * math.tanh((x + .28) * 4.2)) + .10 * max(0, (x - .1) / .7) ** 2     # sweeps down from the hinge stile and lifts again at the meeting stile
    def bar(x, z0, z1, s=.02): b.box((x - s / 2, -s / 2, z0), (x + s / 2, s / 2, z1), I, .003 if q0 and s > .03 else 0)
    # stiles: pairs of posts carrying a column of scrolls
    for s, w in ((-1, .15), (1, .13)):
        a, c = (x0, x0 + w) if s < 0 else (x1 - w, x1); xo, xi = (a, c) if s < 0 else (c, a); hz = H - .22 if s < 0 else top(x1) + .08; bar(xo - s * .024, .03, hz, .048); bar(xi + s * .012, .06, top(xi) + .02, .026)
        if L.Q < 2:
            n = 8; z = [.36 + (hz - .5) * i / n for i in range(n + 1)]
            for i in range(n):
                if abs((z[i] + z[i + 1]) / 2 - 1.36) < .17: continue
                cscroll(b, (xo + xi) / 2 - s * .012, (z[i] + z[i + 1]) / 2, (z[1] - z[0]) * .97, 1 if i % 2 else -1, w=.024, sx=.66)
        with b.at(xo - s * .024, 0, hz): b.lathe([(.036, 0), (.04, .012), (.036, .025), (.018, .035), (.015, .05), (.028, .066), (.036, .09), (.03, .115), (.014, .135), (.012, .15), (0, .2)], 10, I)
    # rails
    for z in (.06, .30, 1.24, 1.46): b.box((x0 + .02, -.019, z - .014), (x1 - .02, .019, z + .014), I, .004)
    N = (18, 9, 4)[L.Q]; xs = [x0 + .04 + (W - .08) * i / N for i in range(N + 1)]
    for dz, w in ((-.16, .03), (-.0, .036)): b.tube([(x, 0, top(x) + dz) for x in xs], 0, 4, I, flat=(w, .024), tol=0)
    # pickets with spear heads above the swept rails
    n = 11; X = [x0 + .15 + (W - .28) * (i + .5) / n for i in range(n)]
    for i, x in enumerate(X):
        zt = top(x) + (.09 if i % 2 else .15); bar(x, .3, zt, .02 if L.Q < 2 else .03)
        if L.Q < 2: spear(b, x, zt, .15 if i % 2 else .19)
        if i < n - 1 and L.Q < 2:
            xm = (x + X[i + 1]) / 2; z = top(xm) - .08; r = .05; b.tube([(xm + r * cos(t), 0, z + r * sin(t)) for t in [2 * pi * k / (9 if q0 else 4) for k in range(9 if q0 else 4)]], 0, 4, I, flat=(.01, .02), closed=True, tol=0)
            if q0: bar(xm, 1.46, top(xm) - .16, .013); bar(xm, .3, .68, .013); spear(b, xm, .68, .11, r=.015)
    # scroll friezes in the bottom panel and the lock rail
    for z, h, k in ((.18, .215, 7), (1.35, .2, 7)):
        for i in range(k if L.Q < 2 else 0):
            x = x0 + .16 + (W - .32) * (i + .5) / k; cscroll(b, x + .012, z, h, 1 if i < k / 2 else -1)
            if q0: b.ball((x + .012 + (.03 if i < k / 2 else -.03), 0, z), .017, 6, I); bar(x + W * .4 / k, z - h / 2, z + h / 2, .014)
    b.box((x1 - .2, -.045, 1.27), (x1 - .035, .045, 1.43), I, .006)
    if q0: b.tube([(x1 - .1, -.05, 1.35), (x1 - .1, -.09, 1.35), (x1 - .19, -.095, 1.35)], .009, 6, "BRONZE"); [b.cbox((x0 - .012, 0, z), (.05, .06, .09), I, .008) for z in (.5, 1.9, 3.1)]
    return b

def fence_panel():
    b = B(38); W = 2.4; n = 16; p = W / n
    for z, w, h in ((.13, .045, .018), (1.13, .045, .018), (1.27, .045, .018)): b.box((-W / 2, -w / 2, z - h), (W / 2, w / 2, z + h), I, .0 if L.Q else 0)
    for i in range(n):
        x = -W / 2 + p * i
        if i == 0:      # post that starts each panel
            b.box((x - .028, -.028, 0), (x + .028, .028, 1.42), I, .005); b.box((x - .045, -.045, 0), (x + .045, .045, .03), I, .004)
            with b.at(x, 0, 1.42): b.lathe([(.034, 0), (.038, .008), (.034, .018), (.015, .026), (.014, .034), (.028, .05), (.032, .066), (.024, .086), (0, .1)], 12, I)
            continue
        s = .0095; b.box((x - s, -s, .06), (x + s, s, 1.36), I, skip="+z-z")
        if L.Q < 2: spear(b, x, 1.36, .14, r=.019)
    if L.Q == 0:
        for i in range(n):
            x = -W / 2 + p * (i + .5); r = .048; b.tube([(x + r * cos(t), 0, 1.2 + r * sin(t)) for t in [2 * pi * k / 10 for k in range(10)]], 0, 4, I, flat=(.008, .014), closed=True, tol=0)
    return b

def bollard():
    b = B(42); b.lathe([(0, 0), (.12, 0), (.12, .03), (.108, .045), (.095, .06), (.09, .1), (.082, .13)], 20, I); b.lathe([(.082, .13), (.08, .16), (.07, .7), (.07, .72)], 32, I, rf=flutes(8, .008, .15, .71), exact=L.Q == 0, tol=3); b.lathe([(.07, .72), (.082, .73), (.086, .745), (.08, .76), (.066, .772), (.066, .79), (.08, .81), (.084, .84), (.072, .872), (.044, .892), (0, .9)], 20, I); return b

def blue_light_phone():
    b = B(42); C = ("SASH", (26, 54, 120)); b.box((-.17, -.13, 0), (.17, .13, .05), I, .008); b.box((-.14, -.1, .05), (.14, .1, 2.35), C, .018); b.box((-.15, -.11, 2.35), (.15, .11, 2.39), I, .008)
    b.lathe([(0, 2.39), (.085, 2.39), (.085, 2.41), (.075, 2.415), (.075, 2.56), (.085, 2.565), (.085, 2.58), (.06, 2.62), (0, 2.63)], 20, I); b.lathe([(.077, 2.418), (.08, 2.43), (.08, 2.545), (.077, 2.557)], 20, ("SIGN", (30, 90, 255)))
    if L.Q == 0:
        for i in range(6): a = i * pi / 3; b.rod((.088 * cos(a), .088 * sin(a), 2.41), (.088 * cos(a), .088 * sin(a), 2.565), .004, 4, I)
    b.box((-.105, -.106, 1.02), (.105, -.098, 1.5), "ALU", .003); b.box((-.085, -.112, 1.28), (.085, -.104, 1.46), "DARK")
    if L.Q < 2:
        with b.at(0, -.108, 1.13, rx=90): b.cyl(.034, 0, .006, 16, "CHROME", .002); b.cyl(.024, 0, .014, 16, ("SIGN", (215, 25, 25)), .003)
        for i in range(5 if L.Q == 0 else 0): b.box((-.06, -.1135, 1.3 + i * .03), (.06, -.112, 1.312 + i * .03), "ALU")
        for s in (0, 180):
            with b.at(0, 0, 0, rz=s):
                with b.at(0, -.1, 1.95, rx=90, rz=0):
                    with b.at(rz=90): b.text("EMERGENCY", .15, "SIGN", bold=True, res=2)
        with b.at(0, -.106, 1.215, rx=90): b.text("PUSH FOR HELP", .021, "DARK", bold=True, res=2)
    return b

def notice_board():
    """dark panel on latticed posts, like the campus directory boards on Revson Plaza"""
    b = B(42); W, Z0, Z1 = 1.1, .78, 2.12; P = ("SASH", (46, 46, 52)); T = ("SIGN", (205, 205, 200))
    for s in (-1, 1): b.box((s * (W / 2 - .02) - .02, -.02, 0), (s * (W / 2 - .02) + .02, .02, Z1 + .02), I, .004); b.box((s * (W / 2 - .02) - .06, -.17, 0), (s * (W / 2 - .02) + .06, .17, .025), I, .005)
    for z in (.1, .74): b.box((-W / 2 + .02, -.014, z - .014), (W / 2 - .02, .014, z + .014), I)
    k = (4, 2, 0)[L.Q]; w = (W - .08) / 4
    for i in range(4 if L.Q < 2 else 0):
        x = -W / 2 + .04 + w * i
        for a, c in ((.11, .73), (.73, .11)): b.tube([(x, 0, a), (x + w, 0, c)], 0, 4, I, flat=(.018, .012))
        if i: b.box((x - .009, -.009, .1), (x + .009, .009, .74), I)
    b.box((-W / 2 + .02, -.035, Z0), (W / 2 - .02, .035, Z1), P, .008)
    if L.Q < 2:
        for s in (0, 180):
            with b.at(rz=s):
                with b.at(0, -.035, 0, rx=90):
                    with b.at(0, 1.98): b.text("MORNINGSIDE CAMPUS", .072, T, bold=True, res=2)
                    b.add([(-.45, 1.9, .0015), (.45, 1.9, .0015), (.45, 1.906, .0015), (-.45, 1.906, .0015)], [(0, 1, 2, 3)], T)
                    for i, t in enumerate(["Low Library", "Butler Library", "College Walk", "Lewisohn Hall", "Avery Hall"] if L.Q == 0 else []):
                        y = 1.79 - i * .145
                        with b.at(-.33, y): b.text(t, .066, T, align="LEFT", res=2)
                        b.add([(-.44 + u, y + v, .0015) for u, v in ((0, -.008), (.045, -.008), (.045, -.03), (.08, 0), (.045, .03), (.045, .008), (0, .008))], [(0, 1, 5, 6), (2, 3, 4)], T)
    return b

F = [{}, {"d": (-.5, -1, .12), "r": .55, "look": (0, 0, .6)}]
T = dict(
    campus_bench=dict(fn=campus_bench, dist=(18, 55, 260), views=[{}, {"d": (1, .55, .3)}, {"d": (.95, -.35, .2), "r": .6}]),
    stone_bench=dict(fn=stone_bench, dist=(25, 70, 320), views=[{}, {"d": (1, -.35, .2), "r": .7}]),
    exedra_bench=dict(fn=exedra_bench, dist=(30, 80, 320), views=[{}, {"d": (.6, -1, .5)}]),
    cafe_set=dict(fn=cafe_set, dist=(16, 45, 220), views=[{}, {"d": (.3, -1, .9)}]),
    trash_campus=dict(fn=trash_campus, dist=(18, 50, 240), views=[{}, {"d": (.4, -1, .7)}]),
    bike_rack=dict(fn=bike_rack, dist=(18, 50, 200), views=[{}]),
    low_flagpole=dict(fn=low_flagpole, dist=(40, 140, 1200), views=[{"look": (0, 0, 1.2), "r": 1.9}, {"look": (0, 0, 24.9), "r": .8}, {}]),
    flagpole=dict(fn=flagpole, dist=(40, 140, 1200), views=[{"look": (0, 0, 1.2), "r": 1.5}, {"look": (0, 0, 23.3), "r": .8}, {}]),
    iron_gate_leaf=dict(fn=iron_gate_leaf, dist=(20, 60, 320), views=[{"d": (-.15, -1, .02)}, {"d": (-.6, -1, .1), "look": (-.2, 0, 1), "r": 1.1}, {"d": (.4, -1, .1), "look": (0, 0, 3.0), "r": .8}]),
    fence_panel=dict(fn=fence_panel, dist=(20, 60, 320), views=[{}, {"look": (-.8, 0, 1.2), "r": .5}]),
    bollard=dict(fn=bollard, dist=(16, 50, 220), views=[{}]),
    blue_light_phone=dict(fn=blue_light_phone, dist=(20, 60, 320), views=[{}, {"look": (0, 0, 1.7), "r": .8, "d": (-.3, -1, .05)}]),
    notice_board=dict(fn=notice_board, dist=(22, 60, 260), views=[{}, {"d": (.2, -1, .02)}]))
if "campus_lamp_green" in sys.argv: T["campus_lamp_green"] = dict(fn=campus_lamp_green, dist=(22, 70, 400), views=[{}, {"look": (0, 0, .5), "r": .72}])
if __name__ == "__main__": run(T)
