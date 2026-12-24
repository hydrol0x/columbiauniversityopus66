# The rooms behind the windows, seen from the street through a front wall that is left out: blender -b -P tools/blender/rooms.py -- OUTDIR NAME ... (SAMPLES=96, SIZE=1024)
# For each room OUTDIR/NAME.{lamp,day,alb,nrm,z,mat}0001.exr: light of its own lamps, light that falls in at the front, colour, slope, distance, material; tools/cook_rooms.py makes the texture of them.
# The eye stands 1.25 room depths before the middle of the front, which fills the picture exactly; the program follows its own ray through the distances (shaders/rooms.glsl). All of it is invented; nothing is taken from pictures.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roomkit import *
import bpy
def ceil_(c=(.74, .73, .70)): return mat(c, .9, 'plaster')
CARPET = lambda c: cloth(c)
def office2():
    W, D, H = 6.4, 5.6, 3.2; shell(W, D, H, paint((.66, .65, .61)), CARPET((.10, .11, .13)), tiles())
    for x in (1.1, 3.2, 5.3): [troffer(x, y, H) for y in (1.3, 3.9)]
    for k, x in enumerate((.35, 1.4)):
        with at(x, D - .34): bookcase(1.0, 2.0, .3, wood(WALNUT) if k else wood(OAK))
    door(5.55, D - .02, m=wood(OAK)); board(3.75, D, 1.0, 1.7, 1.15, chalk=False, c=(.78, .79, .78), frame=metal()); cabinet(2.75, D); cabinet(4.85 + 1.35, D - .02, h=1.0)
    for s, x, a in ((0, .72, 90), (1, 5.68, -90)):
        with at(x, 1.1 if s else 2.7, 0, a): desk(1.6, .75); monitor(.6, .52, a=180); monitor(1.2, .55, a=165) if s else None; clutter(1.6, .7, n=9)
        with at(x + (.75 if not s else -.75), 1.9, 0): taskchair(a=100 if not s else -80)
    with at(1.9, .55, 0, 0): table(1.2, .6, .74); clutter(1.0, .4, n=0)
    with at(3.3, 2.7): table(1.1, 1.1, .74); [chair(a=q) if 0 else None for q in (0,)]
    for a, dx, dy in ((0, 0, -.75), (180, 0, .75), (90, -.75, 0)):
        with at(3.3 + dx, 2.7 + dy, 0, a): chair(seat=cloth((.25, .06, .05)))
    with at(3.0, 2.4, .74): clutter(.7, .7, 0, 5)
    with at(.45, .5): plant(1.35, n=34)
    picture(.02, 4.2, 1.35, .8, .6, 90); pinboard(6.38, 3.7, 1.1, 1.2, .9, -90); return W, D, H
def prof():
    W, D, H = 6.4, 5.2, 3.2; shell(W, D, H, paint((.60, .56, .46)), wood((.24, .14, .07)) and mat((.26, .15, .08), .4, 'planks'), ceil_(), .2, .07)
    for k in range(5):
        with at(.05 + k * .97, D - .32): bookcase(.96, 2.5, .3, wood(WALNUT), 7, .97, .08)
    door(5.65, D - .02, m=wood(WALNUT))
    for k in range(3):
        with at(.32, 1.6 + k * .98, 0, 90): bookcase(.96, 2.1, .3, wood(WALNUT), 6, .93)
    rug(1.6, 5.0, 1.2, 3.8, (.25, .05, .05), (.08, .08, .16))
    with at(2.3, 1.9): desk(1.8, .9, wood(MAHOG)); monitor(1.35, .3, a=20); clutter(1.8, .85, n=14); tablelamp(.25, .6, .74, 14)
    with at(3.1, 3.3): taskchair((.06, .045, .035), 180)
    for x in (2.6, 4.0):
        with at(x, 1.0, 0, 10 if x < 3 else -14): chair(wood(MAHOG), cloth((.10, .16, .10)))
    with at(5.65, 2.2, 0, -90): sofa(.95, (.18, .08, .05), 0, .85, 1)
    floorlamp(6.05, 1.35, 1.65, 13); picture(6.38, 3.6, 1.4, .7, .9, -90, metal((.5, .38, .15))); [tube(x, 2.6, H - .55, 1.3, 13, NEUT, 'x', H) for x in (2.0, 4.4)]
    with at(6.0, .5): plant(1.0, blade=True)
    return W, D, H
def classroom():
    W, D, H = 7.4, 7.6, 3.7; shell(W, D, H, paint((.68, .66, .58)), mat((.36, .22, .12), .35, 'planks'), ceil_(), .18)
    box(0, W, D - .03, D, .95, 1.02, wood(OAK)); box(0, .03, 0, D, .95, 1.02, wood(OAK)); board(.03, 3.6, 1.05, 4.4, 1.25, 90); door(6.6, D - .02, h=2.2, glass=True)
    with at(1.3, 3.3, 0, 90): desk(1.5, .7, drawers=False)
    with at(1.0, 5.6): cbox(0, 0, 0, .55, .5, 1.1, wood(OAK)); cbox(0, 0, 1.1, .6, .55, .04, wood(OAK))
    for i in range(6):
        for j in range(7):
            if R.random() < .06: continue
            with at(2.8 + i * .82 + R.uniform(-.06, .06), .75 + j * .92 + R.uniform(-.06, .06), 0, 90 + R.uniform(-14, 14)): tabletchair()
    for y in (1.5, 3.8, 6.1): [tube(x, y, H - .75, 1.5, 19, COOL, 'x', H) for x in (1.5, 3.7, 5.9)]
    cyl(0, 0, 0, .001, .001, mat(WHITE)); pinboard(3.4, D, 1.2, 1.8, 1.1, n=12)
    with at(5.0, D - .03, 2.7, 0): rod((0, 0, 0), (0, -.04, 0), .17, mat(BLACK), 24); rod((0, -.04, 0), (0, -.045, 0), .155, mat(WHITE), 24)
    with at(1.4, D - .03): cabinet(0, 0, .9, 1.9, c=(.40, .34, .24), n=1)
    return W, D, H
def seminar():
    W, D, H = 6.4, 6.0, 3.2; shell(W, D, H, paint((.70, .69, .66)), CARPET((.16, .13, .11)), tiles())
    with at(3.2, 2.9): table(3.9, 1.35, .74, wood(OAK), metal((.1, .1, .1)))
    for k in range(5):
        for s in (-1, 1):
            with at(1.6 + k * .8, 2.9 + s * 1.05, 0, (0 if s < 0 else 180) + R.uniform(-20, 20)): taskchair((.05, .06, .10))
    for x, a in ((.85, -90), (5.55, 90)):
        with at(x, 2.9, 0, a): taskchair((.05, .06, .10))
    with at(1.4, 2.3, .74): clutter(3.4, 1.1, 0, 12)
    board(2.6, D, .95, 3.0, 1.25, chalk=False, c=(.80, .81, .80), frame=metal()); door(5.6, D - .02, glass=True); box(3.0, 3.4, 2.0, 2.4, H - .5, H - .33, mat(WHITE, .4), .02); rod((3.2, 2.2, H - .33), (3.2, 2.2, H), .02, metal())
    for x in (1.6, 4.8): [troffer(x, y, H, .6, 1.2, 17, NEUT) for y in (1.4, 4.2)]
    with at(.02, 1.4, 1.0, 90): box(-.75, .75, -.06, 0, 0, .86, mat(BLACK, .25), .01)
    picture(6.38, 2.0, 1.2, 1.0, .75, -90); picture(6.38, 3.8, 1.2, 1.0, .75, -90)
    with at(.5, D - .5): plant(1.5, (.6, .6, .58), n=30)
    return W, D, H
def lab():
    W, D, H = 6.8, 6.2, 3.4; shell(W, D, H, paint((.72, .73, .71)), mat((.42, .44, .43), .3, 'tile', scale=.3), tiles((.72, .72, .70)))
    top = mat((.025, .025, .03), .3); body = mat((.70, .69, .64), .4)
    for x in (1.5, 4.6):
        box(x - .75, x + .75, .7, 5.0, .08, .88, body); box(x - .8, x + .8, .65, 5.05, .88, .92, top, .004); [box(x + s * .755 - .005, x + s * .755 + .005, .75 + k * .6, 1.3 + k * .6, .14, .84, mat((.62, .61, .56), .4), .003) for s in (-1, 1) for k in range(7)]
        [cyl(x, y, .92, 2.05, .02, metal()) for y in (.8, 2.8, 4.9)]
        for z in (1.38, 1.80): box(x - .17, x + .17, .75, 4.95, z, z + .02, mat((.6, .7, .7), .15))
        for z in (.92, 1.40, 1.82):
            for k in range(26 if z > 1 else 16):
                y = R.uniform(.85, 4.85); u = x + R.uniform(-.12, .12) + (0 if z > 1 else R.choice((-.45, .45))); r = R.uniform(.025, .07); h = R.uniform(.1, .28); c = R.choice([(.30, .13, .03), (.75, .75, .72), (.65, .7, .72), (.1, .25, .5), (.6, .1, .08), (.7, .68, .6), (.06, .2, .1)])
                with at(u, y, z + .001): lathe([(r, 0), (r, h * .72), (r * .45, h * .84), (r * .45, h)], mat(c, .15), 12) if R.random() < .7 else cbox(0, 0, 0, r * 4, r * 3, h, mat(R.choice([(.6, .6, .58), (.2, .3, .45), (.08, .08, .09)]), .4), .006)
    for x in (2.7, 3.35, 5.8):
        with at(x, R.uniform(1, 4)): k = mat(BLACK, .4); cyl(0, 0, .1, .6, .02, metal()); cyl(0, 0, .6, .66, .18, k); [rod((0, 0, .1), (.25 * math.cos(q * 1.257), .25 * math.sin(q * 1.257), .02), .015, k) for q in range(5)]
    hood = mat((.62, .64, .64), .35); box(.4, 2.3, D - .85, D, 0, .9, body); box(.4, 2.3, D - .85, D, .9, .94, top); box(.4, .52, D - .85, D, .94, 2.5, hood); box(2.18, 2.3, D - .85, D, .94, 2.5, hood); box(.4, 2.3, D - .85, D, 1.9, 2.7, hood); box(.52, 2.18, D - .05, D, .94, 1.9, hood); box(.52, 2.18, D - .6, D - .3, 1.88, 1.9, lamp(COOL, 9)); box(.52, 2.18, D - .83, D - .82, 1.5, 1.9, mat((.35, .4, .4), .1)); cyl(1.35, D - .4, 2.7, H, .15, metal())
    [box(2.6 + k * .85, 3.4 + k * .85, D - .38, D, 1.45, 2.35, body, .004) for k in range(3)]; box(2.55, 5.2, D - .65, D, 0, .9, body); box(2.55, 5.2, D - .68, D, .9, .94, top); [monitor(3.1 + k * 1.1, D - .4, .94) for k in range(2)]; door(6.1, D - .02, glass=True, m=mat((.55, .6, .6), .4))
    for x in (1.5, 4.6): [troffer(x + s, y, H, .3, 1.2, 26, COOL, 1) for s in (-.95, .95) for y in (1.3, 3.0, 4.7)]
    [rod((.1, .1, H - .1 - k * .12), (.1, D, H - .1 - k * .12), .035, mat(c, .4)) for k, c in enumerate([(.6, .6, .6), (.7, .55, .1), (.1, .3, .5)])]; return W, D, H
def studio():
    W, D, H = 7.6, 8.0, 3.8; shell(W, D, H, paint((.72, .71, .68)), mat((.30, .29, .27), .5, 'plaster'), mat((.40, .39, .37), .9, 'plaster'), .1)
    white = mat((.76, .75, .72), .5); legs = metal((.2, .2, .2))
    for i in range(3):
        for j in range(4):
            x, y = 1.35 + i * 2.45, 1.0 + j * 1.75
            with at(x, y): table(1.9, .9, .92, white, legs); box(-.95, .95, -.02, .02, .92, 1.35, wood(PINE))
            with at(x - .85, y - .4, .92): clutter(1.7, .8, 0, 9); monitor(R.uniform(.4, 1.3), .25, 0, R.uniform(-20, 20)) if R.random() < .6 else None
            if R.random() < .7:      # a model of a building
                with at(x + R.uniform(-.4, .4), y + .22, .93): cbox(0, 0, 0, .5, .36, .012, wood(PINE)); [cbox(R.uniform(-.17, .17), R.uniform(-.1, .1), .012, R.uniform(.05, .14), R.uniform(.05, .12), R.uniform(.05, .34), mat((.78, .76, .70), .7)) for _ in range(8)]
            with at(x + R.uniform(-.3, .3), y - .75): cyl(0, 0, 0, .66, .02, legs); cyl(0, 0, .66, .70, .17, wood(OAK)); cyl(0, 0, 0, .03, .2, legs)
            rod((x - .9, y + .4, .92), (x - .9, y + .4, 1.5), .012, legs); rod((x - .9, y + .4, 1.5), (x - .5, y + .1, 1.62), .010, legs)
            with at(x - .5, y + .1, 1.55): lathe([(.08, 0), (.03, .1)], mat(R.choice([BLACK, (.5, .05, .04), WHITE]), .4)); lathe([(.06, .004), (.06, .006)], lamp(WARM, 30)) if R.random() < .4 else None
    pinboard(2.5, D, .7, 4.6, 2.0, n=46, back=(.70, .69, .66)); door(6.7, D - .02, glass=True, m=mat((.3, .32, .34), .4)); pinboard(.0, 4.2, .8, 4.0, 1.7, 90, 26, (.70, .69, .66))
    for x in (1.35, 3.8, 6.25): [tube(x, y, H - .75, 1.5, 17, NEUT, 'y', H) for y in (1.3, 3.6, 5.9)]
    [rod((0, y, H - .3), (W, y, H - .3), .12, metal((.6, .6, .6), .45), 16) for y in (2.4, 5.0)]; return W, D, H
def openoffice():
    W, D, H = 7.0, 8.0, 3.0; shell(W, D, H, paint((.72, .72, .70)), CARPET((.13, .14, .16)), tiles((.74, .74, .73)))
    part = cloth((.34, .37, .40)); top = mat((.68, .66, .61), .4); fr = metal()
    for j in range(3):
        y = 1.2 + j * 2.3
        for i in range(3):
            x = .5 + i * 2.05
            box(x, x + 1.95, y - .03, y + .03, .1, 1.25, part); box(x - .03, x + .03, y - .95, y + .95, .1, 1.25, part); box(x, x + 1.95, y - .03, y + .03, 1.25, 1.27, fr)
            for s in (-1, 1): box(x + .05, x + 1.9, min(y + s * .05, y + s * .75), max(y + s * .05, y + s * .75), .71, .74, top, .004); monitor(x + .7, y + s * .3, a=0 if s < 0 else 180); monitor(x + 1.3, y + s * .32, a=-12 if s < 0 else 192) if R.random() < .6 else None; [cbox(x + R.uniform(.2, 1.7), y + s * R.uniform(.3, .6), .74, .21, .28, R.choice((.003, .02, .06)), mat(R.choice([WHITE, WHITE, (.2, .3, .5), (.5, .2, .1)]), .7)) for _ in range(5)]
            for s in (-1, 1):
                with at(x + 1 + R.uniform(-.3, .3), y + s * 1.05, 0, (0 if s < 0 else 180) + R.uniform(-40, 40)): taskchair(R.choice([(.05, .05, .06), (.05, .08, .14)]))
    gl = mat((.10, .13, .14), .06); box(.3, 4.6, D - .05, D, .0, 2.5, gl); [box(.3 + k * 1.08 - .025, .3 + k * 1.08 + .025, D - .07, D, 0, 2.5, fr) for k in range(5)]; box(.3, 4.6, D - .07, D, 2.46, 2.52, fr); door(5.6, D - .02, m=wood(OAK))
    for x in (1.2, 3.5, 5.8): [troffer(x, y, H, .6, .6, 24, (1, .97, .90), 1) for y in (1.0, 3.0, 5.0, 7.0)]
    with at(6.5, .6): plant(1.4, (.7, .7, .7), n=34)
    return W, D, H
def stacks():
    W, D, H = 6.4, 7.0, 3.2; shell(W, D, H, paint((.66, .62, .52)), mat((.22, .19, .15), .4, 'tile', scale=.3), ceil_((.70, .68, .62)))
    m = mat((.26, .24, .20), .45); b = 0
    for x in (.35, 1.75, 3.2, 4.65, 6.05):      # ranges end on, books to both sides
        for s in (-1, 1):
            if (x < .5 and s < 0) or (x > 6 and s > 0): continue
            for k in range(5):
                with at(x, .8 + (k + (1 if s < 0 else 0)) * 1.02, 0, 90 if s < 0 else -90):
                    with at(0 if s < 0 else -1.0, -.27): bookcase(1.0, 2.28, .27, m, 7, .94, .04)
        box(x - .28, x + .28, .76, .80, 0, 2.3, wood(OAK)); cbox(x, .75, 1.5, .16, .01, .1, mat(WHITE, .7))
    for x in (1.05, 2.47, 3.92, 5.35): [tube(x, y, H - .35, 1.2, 17, NEUT, 'y', H) for y in (1.4, 3.2, 5.0, 6.5)]
    [pinboard(x, D, 1.0, .5, .7, n=3) for x in (1.05,)]; exitsign(3.92, D, 2.5); door(3.92, D - .02, w=.85); return W, D, H
def reading():
    W, D, H = 8.4, 8.0, 4.2; shell(W, D, H, paint((.66, .60, .46)), mat((.30, .18, .10), .35, 'planks'), ceil_((.72, .69, .60)), .2, .16)
    for k in range(8):
        if k == 6: continue
        with at(.1 + k * 1.03, D - .36): bookcase(1.02, 2.6, .34, wood(MAHOG), 7, .97, .02)
    door(6.8, D - .02, w=.95, h=2.3, m=wood(MAHOG)); [picture(x, D, 2.85, .8, .95, 0, metal((.5, .38, .15)), [(.10, .06, .04), (.2, .12, .08), (.45, .33, .24)]) for x in (1.6, 3.7, 5.8)]
    for y in (1.7, 4.3):
        for x in (2.2, 6.2):
            with at(x, y): table(3.0, 1.15, .76, wood(OAK), None, .05); [tablelamp(q, 0, .76, 16, WARM, .95) for q in (-.8, .8)]
            for k in range(4):
                for s in (-1, 1):
                    with at(x - 1.1 + k * .73, y + s * (.75 + R.uniform(0, .15)), 0, (0 if s < 0 else 180) + R.uniform(-15, 15)): chair(wood(OAK))
            with at(x - 1.3, y - .5, .76): clutter(2.6, 1.0, 0, 9)
    [globe(x, y, H - 1.25, .19, 12, SOFT, H) for x in (2.2, 6.2) for y in (2.0, 5.4)]
    for k in range(3):
        for s in (0, 1):
            with at(.36 if not s else W - .36, 2.6 + k * 1.03 + s * 1.02, 0, 90 if not s else -90): bookcase(1.02, 2.2, .34, wood(MAHOG), 6, .95, .03)
    return W, D, H
def corridor():
    W, D, H = 6.4, 2.6, 3.2; shell(W, D, H, paint((.66, .63, .54)), mat((.34, .31, .26), .25, 'tile', scale=.3), tiles((.70, .69, .66)), .15)
    door(1.0, D - .02, h=2.15, glass=True); door(4.7, D - .02, h=2.15, glass=True); pinboard(2.85, D, .95, 1.9, 1.2, n=17); [cbox(5.55 + k * .31, D - .2, .05, .3, .38, 1.8, mat((.20, .27, .30), .4), .004) for k in range(3)]; extinguisher(3.98, D - .1)
    [troffer(x, 1.2, H, 1.2, .3, 22, COOL, 1) for x in (1.2, 3.4, 5.6)]; exitsign(4.7, D, 2.55); box(2.1, 3.6, D - .5, D - .1, .40, .45, wood(OAK), .01); [cbox(x, D - .3, 0, .06, .34, .4, metal()) for x in (2.25, 3.45)]; box(0, W, D - .025, D, .15, 1.0, mat((.40, .36, .28), .5)) ; return W, D, H
def lounge():
    W, D, H = 8.4, 7.0, 4.2; oak = wood((.30, .17, .08)); shell(W, D, H, oak, mat((.30, .18, .10), .3, 'planks'), ceil_((.74, .71, .62)), .25, .22, oak)
    for k in range(10): x = .1 + k * .84; box(x, x + .05, D - .05, D, .25, 3.0, oak, .008)
    box(0, W, D - .07, D, 3.0, 3.12, oak, .01); box(0, W, D - .06, D, 1.0, 1.08, oak, .01); box(0, W, D - .012, D, 3.12, H, paint((.66, .58, .42)))
    st = mat((.58, .54, .46), .6, 'stone'); box(3.2, 5.2, D - .45, D, 0, 1.5, st, .02); box(3.05, 5.35, D - .5, D, 1.5, 1.62, st, .02); box(3.65, 4.75, D - .47, D - .44, .12, 1.05, mat((.01, .01, .01), .9)); picture(4.2, D - .06, 1.85, 1.1, .95, 0, metal((.5, .38, .15)))
    rug(1.6, 6.8, 1.0, 5.0, (.24, .05, .05), (.07, .09, .18))
    with at(2.1, 3.2, 0, 90): sofa(2.1, (.30, .06, .05), 0, .9, 3)
    with at(6.3, 3.2, 0, -90): sofa(2.1, (.30, .06, .05), 0, .9, 3)
    with at(4.2, 3.1): table(1.3, .75, .42, wood(MAHOG)); clutter(.01, .01, .42, 0)
    with at(3.75, 2.9, .42): clutter(.9, .5, 0, 5)
    for x, a in ((3.3, 160), (5.1, 200)):
        with at(x, 1.0, 0, a): sofa(.85, (.10, .16, .11), 0, .8, 1)
    for x in (1.2, 7.2):
        with at(x, 5.2): table(.6, .6, .62, wood(MAHOG)); tablelamp(0, 0, .62, 16, WARM, 1.3)
    chandelier(2.6, 3.2, H - 1.35, .5, 8, 14, H); chandelier(5.8, 3.2, H - 1.35, .5, 8, 14, H); door(.95, D - .06, 1.0, 2.4, m=oak, frame=oak); [cbox(6.6, D - .3, 0, 1.4, .45, .95, wood(MAHOG), .01)]
    with at(6.0, D - .5, .95): clutter(1.1, .35, 0, 4)
    with at(7.8, 6.2): plant(1.7, n=36)
    return W, D, H
def stonelobby():
    W, D, H = 9.6, 8.5, 4.8; st = mat((.64, .59, .50), .5, 'stone', scale=3.5); shell(W, D, H, st, mat((.60, .57, .52), .18, 'check', scale=.6), ceil_((.74, .70, .60)), .3, .3, mat((.30, .27, .23), .3, 'stone'))
    [box(0, W, D - .008, D - .004, z, z + .012, mat((.35, .31, .26), .8)) for z in (.9, 1.5, 2.1, 2.7, 3.3)]
    for x in (1.0, 3.55, 6.05, 8.6): box(x - .22, x + .22, D - .14, D, .3, H - .3, st, .01); box(x - .3, x + .3, D - .2, D, H - .72, H - .3, st, .03)
    br = metal((.42, .30, .14), .3)
    for x in (2.27, 7.33): box(x - .75, x + .75, D - .10, D, 0, 2.75, wood(MAHOG)); [box(x + s * .37 - .33, x + s * .37 + .33, D - .13, D - .10, .05, 2.3, br, .01) for s in (-1, 1)]; box(x - .7, x + .7, D - .13, D - .1, 2.4, 2.7, mat((.5, .42, .28), .3))      # lifts
    box(4.0, 5.6, D - .06, D, 0, 2.6, wood(MAHOG)); [box(x, x + .66, D - .09, D - .06, .1, 2.45, mat((.10, .09, .07), .1)) for x in (4.1, 4.84)]; pinboard(4.8, D - .1, 2.85, 1.3, .5, n=0, back=(.02, .02, .02))
    with at(1.7, 3.8, 0, 0): box(0, 2.4, 0, .75, 0, 1.08, wood(MAHOG), .02); box(-.05, 2.45, -.06, .8, 1.08, 1.13, mat((.12, .12, .11), .2, 'stone'), .01); monitor(1.7, .5, 1.13, 180, .4); tablelamp(.35, .4, 1.13, 14, WARM, .9); clutter(2.2, .6, 1.13, 5)
    with at(2.8, 5.1): taskchair(a=180)
    for x in (6.2, 7.6):      # gates one passes with a card
        with at(x, 4.2): box(-.12, .12, -.7, .7, 0, 1.0, metal((.55, .56, .57), .3), .04); box(-.10, .10, -.68, -.5, 1.0, 1.02, mat((.02, .1, .04), .3)); box(-.02, .5, -.01, .01, .35, .95, mat((.3, .36, .36), .08))
    [globe(x, y, H - 1.5, .24, 13, SOFT, H) for x in (2.4, 7.2) for y in (2.2, 5.4)]
    with at(8.9, 1.3, 0, -90): box(-.9, .9, -.4, 0, .4, .48, wood(OAK), .01); [cbox(s * .75, -.2, 0, .08, .36, .4, wood(OAK)) for s in (-1, 1)]
    box(3.4, 6.2, .1, 2.4, .001, .015, cloth((.045, .05, .055))); exitsign(4.8, D - .06, 2.62)
    with at(.7, 7.6): plant(1.9, (.3, .3, .3), n=36)
    return W, D, H
def passage(x0, x1, z0, z1, y):      # a pane one sees a corridor through, with one lamp far down it
    box(x0, x1, y, y + .006, z0, z1, mat((.16, .145, .115), .3)); w, h = x1 - x0, z1 - z0; box(x0 + w * .22, x1 - w * .22, y - .001, y, z0, z0 + h * .62, mat((.09, .08, .065), .5)); box(x0 + w * .34, x1 - w * .34, y - .002, y - .001, z0 + h * .1, z0 + h * .5, mat((.22, .19, .14), .5)); box(x0, x1, y - .0015, y - .0005, z0, z0 + h * .10, mat((.10, .085, .065), .2)); box(x0 + w * .4, x0 + w * .6, y - .003, y - .001, z0 + h * .80, z0 + h * .83, mat((.8, .8, .74), .5))
def vestibule():
    W, D, H = 6.4, 4.2, 3.2; cr = paint((.74, .66, .42)); shell(W, D, H, cr, mat((.36, .33, .27), .3, 'tile', scale=.3), ceil_((.76, .72, .56)), .15, 0, mat((.30, .24, .16), .5))
    wh = mat((.72, .69, .58), .45); box(1.55, 4.05, D - .06, D, 0, 2.75, wh); [box(1.65 + k * 1.18, 2.77 + k * 1.18, D - .09, D - .06, .04, 2.12, wh, .01) for k in range(2)]; [passage(1.83 + k * 1.18, 2.59 + k * 1.18, .95, 1.98, D - .097) for k in range(2)]; [box(2.66 + k * .28 - .02, 2.66 + k * .28 + .02, D - .16, D - .13, .85, 1.2, metal()) for k in range(2)]; passage(1.65, 3.95, 2.2, 2.66, D - .07); [box(x - .02, x + .02, D - .11, D - .06, 2.2, 2.66, wh) for x in (2.4, 3.2)]
    pinboard(5.2, D, 1.05, 1.2, 1.05, n=10); extinguisher(4.45, D - .1); box(1.3, 4.3, .3, 3.2, .001, .02, cloth((.05, .05, .05))); radiator(.95, D, .8)
    pinboard(.0, 2.0, 1.1, 1.3, 1.0, 90, 8); [troffer(x, y, H, .6, 1.2, 22, (1, .93, .70)) for x in (1.6, 4.8) for y in (1.1, 3.1)]
    with at(5.9, 1.4): lathe([(.17, 0), (.2, .7), (.21, .72), (.17, .74)], mat((.08, .08, .08), .4))
    door(6.38, 2.6, a=-90, m=wood(OAK)); exitsign(2.8, D - .06, 2.78); return W, D, H
def goldlobby():
    W, D, H = 8.0, 8.0, 4.0; go = paint((.74, .60, .34)); shell(W, D, H, go, mat((.42, .36, .28), .25, 'tile', scale=.6), ceil_((.78, .74, .64)), .1)
    [cyl(x, 5.2, 0, H, .34, mat((.70, .60, .40), .6), 32) for x in (2.4, 6.2)]; [downlight(x, y, H, 75, (1, .80, .50)) for x in (1.0, 2.7, 4.4, 6.1, 7.4) for y in (1.0, 3.0, 5.0, 7.2)]
    wd = wood((.20, .11, .06)); box(5.0, 7.0, D - .06, D, 0, 2.7, wd); [box(5.08 + k * .96, 5.96 + k * .96, D - .09, D - .06, .02, 2.6, wd, .01) for k in range(2)]; box(.6, 1.7, D - .06, D, 0, 2.5, wd)
    with at(2.6, 4.0): box(0, 2.5, 0, .7, 0, 1.02, mat((.36, .52, .47), .35), .02); box(-.05, 2.55, -.05, .75, 1.02, 1.07, wood(WALNUT), .01); monitor(1.6, .45, 1.07, 180, .42); clutter(2.4, .6, 1.07, 6)
    with at(3.8, 5.3): taskchair(a=180)
    for k in range(3):
        with at(.75, 1.5 + k * 1.1, 0, 90): sofa(.9, (.34, .03, .06), 0, .8, 1)
    with at(1.9, 2.6): table(.8, .8, .4, wood(WALNUT)); clutter(.01, .01, .4, 0)
    [rod((6.9 + s * .3, 2.4, 0), (6.9, 2.6, 1.9), .015, wood(OAK)) for s in (-1, 1)]; box(6.5, 7.3, 2.38, 2.41, .9, 1.7, mat((.75, .74, .70), .6)); box(6.62, 7.18, 2.375, 2.379, 1.35, 1.6, mat((.05, .06, .15), .6)); picture(3.6, D, 1.3, 1.2, 1.2, 0, metal((.4, .3, .15)))
    with at(7.4, 6.8): plant(1.8, (.5, .5, .48), n=36)
    return W, D, H
def cafe():
    W, D, H = 7.4, 7.0, 3.7; shell(W, D, H, mat((.42, .17, .11), .8, 'brick'), mat((.30, .22, .15), .4, 'planks'), mat((.16, .15, .15), .8), .1, wall2=paint((.52, .50, .45)))
    box(.4, 5.0, D - 1.7, D - 1.05, 0, 1.0, wood(OAK)); box(.3, 5.1, D - 1.78, D - .98, 1.0, 1.06, mat((.55, .53, .49), .2, 'stone'), .01); box(.5, 2.0, D - 1.7, D - 1.1, 1.06, 1.42, mat((.35, .38, .38), .08), .02)
    for k in range(14): cbox(.6 + R.uniform(0, 1.3), D - 1.42 + R.uniform(-.15, .15), 1.1, .12, .1, .06, mat(R.choice([(.45, .24, .08), (.6, .4, .18), (.25, .1, .05)]), .7), .02)
    box(3.0, 3.9, D - 1.6, D - 1.15, 1.06, 1.5, metal((.6, .6, .6), .25), .03); [box(.4 + k * 1.55, 1.8 + k * 1.55, D - .06, D - .03, 2.1, 2.95, mat((.02, .02, .022), .7)) for k in range(3)]
    ink = mat((.8, .78, .7), .8)
    for k in range(3):
        for r in range(7): x = .5 + k * 1.55; box(x, x + R.uniform(.5, .85), D - .064, D - .06, 2.85 - r * .10, 2.88 - r * .10, ink); box(x + 1.05, x + 1.2, D - .064, D - .06, 2.85 - r * .10, 2.88 - r * .10, ink)
    for z in (1.35, 1.7): box(.4, 5.0, D - .3, D - .02, z, z + .03, wood(PINE)); [(lambda u, r, h, c: cyl(u, D - .16, z + .03, z + .03 + h, r, mat(c, .3), 12))(R.uniform(.5, 4.9), R.uniform(.03, .06), R.uniform(.08, .24), R.choice([WHITE, WHITE, (.35, .15, .05), (.05, .2, .12), (.6, .5, .3)])) for _ in range(34)]
    for x, y in ((1.2, 1.2), (3.1, 1.4), (5.0, 1.1), (6.5, 2.4), (1.6, 3.0), (3.8, 3.3), (6.4, 4.4)):
        with at(x, y): cyl(0, 0, .72, .75, .36, wood(WALNUT), 28); cyl(0, 0, 0, .72, .03, mat(BLACK)); cyl(0, 0, 0, .02, .22, mat(BLACK)); [lathe([(.034, .75), (.04, .84)], mat(WHITE, .3), 12) if R.random() < .5 else None]
        for a in R.sample((0, 90, 180, 270), 2):
            with at(x + .62 * math.sin(math.radians(a)), y - .62 * math.cos(math.radians(a)), 0, a): chair(mat(BLACK, .4) if y > 2 else wood(OAK))
    for x in (1.0, 2.6, 4.2): rod((x, D - 1.4, 2.35), (x, D - 1.4, H), .005, mat(BLACK))
    for x, y in ((1.0, D - 1.4), (2.6, D - 1.4), (4.2, D - 1.4), (1.6, 2.2), (3.8, 2.2), (6.0, 2.6)):
        rod((x, y, 2.35), (x, y, H), .005, mat(BLACK))
        with at(x, y, 2.12): lathe([(.17, 0), (.05, .16), (.03, .22)], mat((.05, .05, .055), .4)); ball(0, 0, .01, .075, lamp(SOFT, 60))
    [globe(x, y, 2.35, .13, 26, SOFT, H) for x, y in ((2.7, 1.4), (4.9, 1.4), (2.7, 3.6), (4.9, 3.6))]; [downlight(x, D - .9, H, 90, SOFT) for x in (.9, 2.1, 3.3, 4.5)]
    picture(7.38, 4.0, 1.4, .8, 1.0, -90); door(6.4, D - .02, m=mat((.12, .12, .13), .5)); return W, D, H
def greathall():      # Butler's reading room by its photographs: coffers, book-lined walls, hanging lamps, long tables
    W, D, H = 14.6, 11.0, 7.3; pl = mat((.60, .44, .33), .85, 'plaster', paint=True); beam = mat((.40, .26, .18), .7, 'wood', scale=.5); shell(W, D, H, pl, mat((.20, .13, .08), .4, 'planks'), mat((.62, .42, .32), .9, 'plaster'), .3, .35, beam)
    for k in range(5): x = k * 3.65; box(x - .24, x + .24, 0, D, H - .55, H, beam, .03)
    for k in range(5): y = k * 2.75; box(0, W, y - .2, y + .2, H - .42, H, beam, .03)
    for k in range(8): x = k * 1.825; box(x - .05, x + .05, 0, D, H - .2, H, beam, .02)
    dk = wood(MAHOG)
    for k in range(13):
        if k in (3, 9): continue
        with at(.2 + k * 1.1, D - .45): bookcase(1.08, 3.0, .4, dk, 8, .98, .01)
    box(0, W, D - .5, D, 3.0, 3.2, dk, .03)
    for k in range(5): x = k * 3.65; box(x - .3, x + .3, D - .25, D, 3.2, H - .5, pl, .02)
    for x in (4.05, 10.65): door(x, D - .3, 1.1, 2.7, m=dk, frame=dk)
    for i in range(4):
        for j in range(3):
            x, y = 1.83 + i * 3.65, 2.0 + j * 2.9
            with at(x, y): table(2.7, 1.2, .76, wood(OAK), None, .06); [tablelamp(q, 0, .76, 11, WARM, .9) for q in (-.7, .7)]
            for k in range(3):
                for s in (-1, 1):
                    with at(x - .85 + k * .85, y + s * .85, 0, 0 if s < 0 else 180): chair(wood(OAK))
    for i in range(4):
        for y in (3.4, 7.6): x = 1.0 + i * 3.65 + .83; chandelier(x, y, H - 2.6, .42, 6, 9, H - .4, SOFT); ball(x, y, H - 2.75, .26, lamp(SOFT, 13))
    return W, D, H
# ---- small rooms: two to a picture
def dorm(v):
    W, D, H = 3.3, 4.6, 2.9; shell(W, D, H, paint([(.68, .67, .62), (.62, .63, .60), (.66, .60, .50)][v]), mat((.34, .22, .12), .4, 'planks') if v != 1 else CARPET((.12, .14, .18)), ceil_(), .1)
    q = [(.30, .38, .52), (.45, .12, .10), (.22, .30, .22)][v]
    with at(.62 if v != 1 else W - .62, D - .1): bed(.95, 2.0, q)
    dx = W - .72 if v != 1 else .72
    with at(dx + (.33 if v != 1 else -.33), 1.0 if v != 1 else 2.35, 0, 90 if v != 1 else -90):      # desk against the side wall
        with at(0, 0): desk(1.2, .62, wood(PINE)); monitor(.45, .42, a=0, w=.42) if v else cbox(.5, .3, .74, .33, .23, .02, metal((.4, .4, .42))); clutter(1.2, .6, n=9); tablelamp(1.02, .42, .74, 24, WARM, .85)
        for z in (1.25, 1.6): box(0, 1.2, .40, .62, z, z + .025, wood(PINE)); books(.05, 1.0, .43, z + .026, .28, .18, .8)
    with at(dx - (.45 if v != 1 else -.45), 1.7, 0, -90 if v != 1 else 90): chair(wood(PINE))
    with at(2.5 if v != 1 else .15, D - .32): (box(0, .7, -.25, .3, 0, 1.95, wood(PINE), .006), rod((.3, -.27, .9), (.3, -.27, 1.1), .008, metal()), rod((.4, -.27, .9), (.4, -.27, 1.1), .008, metal()))
    for _ in range(6 + v * 3): w = R.uniform(.25, .6); picture(*((.0, R.uniform(1.2, 4), R.uniform(1.15, 1.75), w, w * R.uniform(.8, 1.4), 90) if R.random() < .6 else (W, R.uniform(1.2, 4), R.uniform(1.75, 2.0), w, w * .7, -90)), mat(R.choice([BLACK, WHITE]), .5))
    if v == 0: [ball(.02 + k * .0, .5 + k * .24, 2.55 - .09 * math.sin(k * 1.0), .018, lamp(WARM, 60)) for k in range(17)]; [ball(.15 + k * .24, D - .03, 2.55 - .09 * math.sin(k), .018, lamp(WARM, 60)) for k in range(13)]
    if v == 1:
        with at(1.65, 2.2, H - .12): lathe([(.17, 0), (.2, .06), (.2, .12)], lamp(NEUT, 9))
    else: floorlamp(W - .3 if v == 2 else .3, .5, 1.7, 16)
    rug(.9, 2.4, 1.0, 2.6, q, tuple(min(1, c * 1.8 + .1) for c in q)); 
    if v == 2:
        with at(2.0, D - .4): cbox(0, .1, 0, .55, .55, .85, mat(WHITE, .4), .02)      # a small refrigerator, things on it
        with at(1.75, D - .6, .85): clutter(.5, .5, 0, 4)
    cbox(1.5, 3.0, 0, .45, .3, .25, mat((.15, .16, .2), .8), .08); return W, D, H
def cell(v):      # an office of one window
    W, D, H = 3.4, 4.8, 3.1; shell(W, D, H, paint([(.68, .67, .62), (.64, .60, .50)][v]), CARPET((.12, .13, .15)) if v == 0 else mat((.28, .17, .09), .4, 'planks'), tiles() if v == 0 else ceil_(), .15)
    if v == 0:
        with at(.05, D - .33): bookcase(1.0, 2.05, .31, mat((.55, .54, .50), .4), 6, .85, .3)
        with at(1.1, D - .33): bookcase(1.0, 2.05, .31, mat((.55, .54, .50), .4), 6, .85, .3)
        with at(W - .08, 1.0, 0, 90): desk(1.7, .75, mat((.52, .50, .46), .45), .74, metal((.2, .2, .2))); monitor(.55, .48); monitor(1.12, .48, a=-12); clutter(1.7, .7, n=12)
        with at(1.95, 1.9, 0, -85): taskchair()
        with at(.75, 2.9, 0, -120): chair(metal((.2, .2, .2)), cloth((.10, .14, .28)))
        door(2.75, D - .02, m=wood(OAK)); board(0, 2.5, 1.05, 1.6, 1.0, 90, (.78, .79, .78), False, metal()); [troffer(1.7, y, H, .6, 1.2, 17, COOL) for y in (1.3, 3.5)]; cabinet(.35, .75, .46, 1.0, 90)
        with at(W - .45, 3.3): plant(1.2, (.5, .5, .5), n=30)
        picture(W, 2.0, 1.5, .9, .6, -90)
    else:
        for k in range(3):
            with at(.32, 1.0 + k * 1.0, 0, 90): bookcase(.98, 2.4, .3, wood(WALNUT), 7, .96, .06)
        with at(.4, D - .33): bookcase(1.0, 2.4, .31, wood(WALNUT), 7, .96, .06)
        with at(1.5, D - .33): bookcase(1.0, 2.4, .31, wood(WALNUT), 7, .92, .1)
        with at(1.35, 1.5): desk(1.6, .8, wood(MAHOG)); clutter(1.6, .75, n=16); monitor(1.2, .3, a=30, w=.46); tablelamp(.2, .55, .74, 18, WARM)
        with at(2.0, 2.75): taskchair((.05, .04, .03), 175)
        with at(2.0, .8, 0, 15): chair(wood(MAHOG), cloth((.20, .06, .05)))
        door(2.95, D - .02, w=.8, m=wood(WALNUT)); tube(1.7, 1.5, H - .5, 1.25, 13, NEUT, 'x', H); tube(1.7, 3.4, H - .5, 1.25, 13, NEUT, 'x', H); picture(W, 2.6, 1.4, .8, 1.0, -90, metal((.45, .33, .13))); pinboard(W, 1.3, 1.2, .9, .7, -90, 9)
        with at(W - .35, 3.9): cbox(0, 0, 0, .45, .45, .5, wood(OAK)); clutter(.01, .01, .5, 0)
    return W, D, H
def living(v):
    W, D, H = 3.9, 5.2, 2.9; shell(W, D, H, paint([(.68, .65, .57), (.40, .47, .44), (.70, .69, .66)][v]), mat((.36, .22, .11), .35, 'planks'), ceil_(), .16, .06)
    c = [(.40, .37, .30), (.10, .14, .22), (.30, .11, .06)][v]
    if v != 1:
        with at(.05, 2.6, 0, 90): sofa(2.0, c, 0, .9, 3)
        with at(W - .06, 2.5, 0, -90): box(-.8, .8, -.42, 0, 0, .5, wood(WALNUT), .01); box(-.62, .62, -.22, -.17, .58, 1.28, mat((.012, .012, .014), .15), .01); cbox(0, -.2, .5, .3, .2, .08, mat(BLACK))
    else:
        with at(W / 2, D - .1): sofa(2.0, c, 0, .9, 3)
        with at(.06, 2.4, 0, 90):
            for k in range(3):
                with at(-1.5 + k * 1.0, -.32): bookcase(1.0, 2.25, .3, mat(WHITE, .5), 6, .85, .25)
    rug(1.0, 3.0, 1.4, 3.6, [(.45, .40, .32), (.35, .10, .07), (.10, .13, .2)][v], [(.2, .25, .3), (.5, .4, .25), (.5, .42, .3)][v])
    with at(2.0, 2.5): table(1.0, .55, .42, wood(WALNUT))
    with at(1.6, 2.3, .42): clutter(.8, .4, 0, 5)
    if v == 1:
        with at(3.3, 1.7, 0, -120): sofa(.85, (.5, .36, .12), 0, .8, 1)
    if v != 1:
        with at(.25, D - .35): bookcase(.95, 2.1, .3, wood(OAK), 6, .85, .25)
        door(3.1, D - .02, m=mat(WHITE, .5)); picture(1.95, D, 1.3, .9, 1.1)
        [picture(0, 1.9 + k * .75, 1.45, .55, .7, 90) for k in range(3)]
    else: [picture(W / 2 - .7 + k * .7, D, 1.3, .55, .75) for k in range(3)]
    with at([.45, 3.5, 3.4][v], [.9, D - .5, .8][v]): plant([1.5, 1.2, 1.7][v], n=34, blade=v == 2)
    floorlamp([.45, .45, .5][v], [4.1, D - .5, 1.1][v], 1.65, 15); 
    with at([3.3, 3.35, 3.4][v], [.7, D - .9, D - .5][v]) if v != 1 else at(3.35, 3.4): table(.5, .5, .55, wood(WALNUT)); tablelamp(0, 0, .55, 14, WARM, 1.1)
    if v == 2: chandelier(W / 2, 2.6, H - .7, .33, 5, 9, H)
    return W, D, H
def bedroom():
    W, D, H = 3.7, 4.4, 2.9; shell(W, D, H, paint((.52, .56, .60)), mat((.34, .21, .11), .35, 'planks'), ceil_(), .14, .05)
    with at(1.85, D - .08): bed(1.5, 2.0, (.60, .57, .50), 0, wood(WALNUT))
    for x in (.62, 3.08):
        with at(x, D - .32): cbox(0, 0, 0, .48, .42, .55, wood(WALNUT), .01); tablelamp(0, 0, .55, 15, WARM, 1.05)
    [picture(1.85 + s * .5, D, 1.35, .6, .8) for s in (-1, 1)]; box(W - .55, W, .9, 2.4, 0, .85, wood(WALNUT), .01); [box(W - .565, W - .55, .93 + a * .73, 1.62 + a * .73, .06 + b * .26, .30 + b * .26, wood(WALNUT), .004) for a in (0, 1) for b in range(3)]
    with at(W - .02, 1.65, .95, -90): box(-.45, .45, -.04, 0, 0, 1.0, wood(WALNUT), .01); box(-.40, .40, -.045, -.04, .05, .95, mat((.8, .82, .83), .03, None, 1))
    with at(.02, 1.6, 0, 90): box(-.9, .9, -.6, 0, 0, 2.2, mat(WHITE, .5), .006); [box(-.005 + s * .45 - .43, s * .45 + .43, -.615, -.6, .05, 2.15, mat((.76, .75, .72), .5), .004) for s in (-1, 1)]
    rug(1.0, 2.7, .8, 2.6, (.42, .38, .32), (.25, .28, .33)); return W, D, H
def kitchen():
    W, D, H = 3.5, 4.2, 2.8; cab = mat((.74, .72, .66), .4); shell(W, D, H, paint((.70, .64, .46)), mat((.52, .48, .42), .3, 'check', scale=.3), ceil_(), .1)
    box(0, W, D - .62, D, .08, .88, cab); box(0, W, D - .65, D, .88, .92, mat((.10, .10, .10), .2, 'stone')); [box(.06 + k * .56, .58 + k * .56, D - .635, D - .62, .14, .84, cab, .006) for k in range(6)]; [box(.02 + k * .5, .50 + k * .5, D - .35, D, 1.48, 2.3, cab, .006) for k in range(7) if k not in (3,)]; box(1.5, 2.05, D - .02, D, .92, 1.48, mat((.68, .70, .68), .2, 'tile', scale=.1)); box(0, W, D - .012, D, .92, 1.48, mat((.70, .71, .69), .2))
    st = metal((.55, .55, .55), .3); box(1.42, 2.02, D - .68, D - .02, .0, .93, st, .01); [cyl(1.57 + a * .3, D - .5 + b * .3, .93, .945, .1, mat(BLACK)) for a in (0, 1) for b in (0, 1)]; lathe([(.001, 0)] * 2, st); box(1.45, 1.99, D - .4, D, 1.55, 1.75, st, .01); 
    with at(1.57, D - .5, .95): lathe([(.09, 0), (.1, .12), (.085, .13)], metal((.5, .1, .06), .3))
    box(.02, .72, 1.6, 2.35, 0, 1.75, mat((.76, .76, .74), .3), .02); box(.72, .735, 1.62, 2.33, .62, .63, mat(BLACK)); [box(.72, .75, 1.68, 1.70, a, b, st) for a, b in ((.2, .55), (.72, 1.2))]
    with at(.4, D - .5, .92): clutter(.9, .35, 0, 5)
    with at(2.3, D - .5, .92): clutter(1.0, .35, 0, 6)
    with at(2.4, 1.6): cyl(0, 0, .72, .75, .5, wood(PINE), 32); cyl(0, 0, 0, .72, .04, wood(PINE)); lathe([(.1, .75), (.15, .82), (.14, .82)], mat((.2, .35, .5), .3)); [ball(R.uniform(-.06, .06), R.uniform(-.06, .06), .84, .04, mat(c, .4)) for c in ((.6, .3, .03), (.5, .05, .03), (.6, .5, .05))]
    for a in (0, 120, 240):
        with at(2.4 + .7 * math.sin(math.radians(a)), 1.6 - .7 * math.cos(math.radians(a)), 0, a): chair(wood(PINE))
    rod((2.4, 1.6, 1.85), (2.4, 1.6, H), .006, mat(BLACK)); shade(2.4, 1.6, 1.62, .23, .2, 15, SOFT, .4); troffer(1.75, 2.6, H, 1.2, .3, 12, NEUT, 1); return W, D, H
def dining():
    W, D, H = 3.9, 4.8, 2.9; shell(W, D, H, paint((.50, .24, .16)), mat((.30, .18, .09), .35, 'planks'), ceil_(), .18, .08); box(0, W, D - .02, D, .18, .95, mat(WHITE, .5)); [box(.1 + k * .63, .15 + k * .63, D - .035, D - .02, .18, .95, mat(WHITE, .5)) for k in range(7)]
    rug(.7, 3.2, 1.0, 3.6, (.14, .16, .24), (.45, .30, .16))
    with at(1.95, 2.3): table(1.0, 1.8, .75, wood(MAHOG)); lathe([(.05, .75), (.09, .85), (.04, .98), (.05, 1.0)], mat((.15, .3, .35), .2)); [rod((0, 0, .95), (R.uniform(-.2, .2), R.uniform(-.2, .2), 1.35), .004, mat((.08, .16, .05))) for _ in range(9)]
    for x, y, a in ((1.15, 1.8, -90), (1.15, 2.8, -90), (2.75, 1.8, 90), (2.75, 2.8, 90), (1.95, 3.6, 180), (1.95, 1.05, 0)):
        with at(x, y, 0, a): chair(wood(MAHOG), cloth((.5, .45, .35)))
    chandelier(1.95, 2.3, 1.85, .36, 6, 16, H); cbox(1.2, D - .28, 0, 1.6, .45, .9, wood(MAHOG), .01); tablelamp(.7, D - .3, .9, 11, WARM); 
    with at(1.0, D - .45, .9): clutter(.9, .3, 0, 5)
    picture(1.3, D, 1.4, 1.2, .8, 0, metal((.5, .38, .15))); door(3.2, D - .02, m=mat(WHITE, .5)); return W, D, H
def study():
    W, D, H = 3.6, 4.4, 2.9; shell(W, D, H, paint((.34, .42, .36)), mat((.34, .21, .11), .35, 'planks'), ceil_(), .16, .06)
    for k in range(3):
        with at(.3 + k * 1.0, D - .33): bookcase(.98, 2.4, .31, mat(WHITE, .5), 7, .95, .1)
    with at(.75, 1.5, 0, 90): desk(1.5, .7, wood(WALNUT)); monitor(.75, .5, a=0); clutter(1.5, .65, n=11); tablelamp(.2, .45, .74, 18, WARM)
    with at(1.2, 2.2, 0, 90): taskchair()
    with at(3.1, 2.4, 0, -80): sofa(.9, (.36, .20, .10), 0, .85, 1)
    floorlamp(3.25, 3.3, 1.65, 14); picture(W, 1.5, 1.3, .7, .9, -90); [picture(0, 1.8 + k * .7, 1.55, .5, .65, 90) for k in range(2)]; rug(1.3, 3.0, 1.2, 3.3, (.30, .07, .05), (.10, .10, .17))
    with at(3.2, .7): plant(1.3, n=30)
    return W, D, H
def stairs():
    W, D, H = 3.6, 3.6, 3.6; shell(W, D, H, paint((.66, .63, .54)), mat((.34, .32, .28), .4, 'tile', scale=.3), ceil_((.70, .69, .66)), 0); s = mat((.45, .44, .42), .5, 'stone'); ir = mat((.05, .06, .055), .4); n = 11
    for k in range(n): box(.5 + k * .24, .5 + (k + 1) * .24 + .02, 2.2, 3.5, k * .164, (k + 1) * .164, s); box(.5 + k * .24, .5 + (k + 1) * .24 + .03, .75, 2.0, H - (k + 1) * .164 - .04, H - k * .164 - .04, s)
    box(3.1, W, .75, 3.6, 1.62, 1.80, s); box(0, .5, .75, 3.6, H - .2, H, s); box(.5, 3.15, .73, .78, 1.66, 1.70, ir) if 0 else None
    for k in range(0, n): rod((.62 + k * .24, 2.2, (k + 1) * .164), (.62 + k * .24, 2.2, (k + 1) * .164 + .9), .010, ir); rod((.62 + k * .24, .78, H - (k + .5) * .164), (.62 + k * .24, .78, min(H, H - (k + .5) * .164 + .9)), .010, ir)
    rod((.5, 2.2, 1.05), (3.2, 2.2, 1.05 + n * .164), .028, wood(MAHOG)); rod((3.2, .78, 2.72), (1.9, .78, H), .028, wood(MAHOG)); rod((.5, 3.56, 1.05), (3.2, 3.56, 1.05 + n * .164), .022, wood(MAHOG)); box(1.2, 2.4, 3.45, 3.6, 3.2, 3.32, lamp(NEUT, 16), .02); box(W - .12, W, 1.2, 2.4, 2.9, 3.0, lamp(NEUT, 16), .02); return W, D, H
def houselobby():
    W, D, H = 4.0, 5.6, 3.3; st = mat((.60, .54, .44), .4, 'stone'); shell(W, D, H, paint((.70, .63, .46)), mat((.58, .55, .50), .2, 'check', scale=.4), ceil_((.74, .70, .58)), .2, .14, mat((.25, .22, .18), .3, 'stone')); box(0, W, D - .02, D, .2, 1.2, st); box(0, .02, 0, D, .2, 1.2, st); box(W - .02, W, 0, D, .2, 1.2, st)
    br = metal((.45, .33, .15), .3); box(2.3, 3.5, D - .08, D, 0, 2.4, st, .01); box(2.42, 3.38, D - .1, D - .08, 0, 2.2, br, .01); door(1.1, D - .02, 1.0, 2.2, m=wood(MAHOG), glass=True)
    with at(0, 3.2, 1.0, 90): [box(-.8 + a * .2, -.62 + a * .2, -.03, 0, b * .15, .135 + b * .15, br, .003) for a in range(8) for b in range(5)]
    with at(3.95, 2.6, 0, -90): sofa(1.5, (.16, .22, .16), 0, .7, 2)
    picture(W, 2.6, 1.5, 1.0, .8, -90, br); chandelier(2.0, 2.4, H - .95, .4, 8, 13, H); [shade(x, D - .16, 1.75, .09, .16, 16, SOFT) for x in (.28, 1.95)]; rug(1.2, 2.8, .4, 4.4, (.28, .05, .05), (.12, .09, .08))
    with at(.5, 1.0): plant(1.6, (.4, .3, .2), n=34)
    return W, D, H
def marblehall():      # Low: the white marble vestibule with its bust and the brass signs in the floor; between green columns one sees across the walk into the rotunda, its ring of tall green columns under gilt capitals, the gallery and a gilded wall
    W, D, H = 8.6, 18.0, 6.2; m = mat((.62, .60, .55), .28, 'marble', scale=1.1); dk = mat((.010, .034, .021), .24, 'verd', scale=1.5); br = metal((.46, .34, .15), .3); au = metal((.62, .44, .17), .35); gold = mat((.62, .49, .27), .6, 'plaster'); shell(W, D, H, m, mat((.52, .49, .44), .62, 'marble', scale=.9), ceil_((.74, .72, .66)), .35, .34, m); Y = 6.4
    box(0, 2.30, Y - .30, Y + .30, 0, H, m, .02); box(6.30, W, Y - .30, Y + .30, 0, H, m, .02); box(2.30, 6.30, Y - .30, Y + .30, 4.75, H, m, .02); box(2.1, 6.5, Y - .44, Y - .28, 4.98, 5.12, m, .01)
    def column(x, y, h, r): cyl(x, y, .32, h - .42, r, dk, 32); cyl(x, y, .10, .22, r * 1.36, m, 32); cyl(x, y, .22, .32, r * 1.18, m, 32); cbox(x, y, 0, r * 2.9, r * 2.9, .10, m); cyl(x, y, h - .42, h - .30, r * 1.05, au, 32); cbox(x, y, h - .30, r * 2.7, r * 2.0, .20, au, .03); [cyl(x + s * r * 1.12, y - r * .9, h - .36, h - .13, .10, au, 14) for s in (-1, 1)]; cbox(x, y, h - .10, r * 2.8, r * 2.6, .10, au)
    for x in (2.75, 5.85): column(x, Y - .02, 4.75, .24)
    with at(4.3, 3.7): box(-.34, .34, -.34, .34, 0, .16, dk, .02); box(-.26, .26, -.26, .26, .16, 1.34, dk, .015); box(-.32, .32, -.32, .32, 1.34, 1.42, m, .01); bust(0, 0, 1.42, mat((.50, .455, .38), .42, 'marble', scale=3.), 1.12)
    for r in (1.55, 1.05): add([((r + e) * math.cos(a * math.pi / 24) + 4.3, (r + e) * math.sin(a * math.pi / 24) + 3.7, .004) for a in range(48) for e in (0, .035)], [(2 * a, 2 * a + 1, (2 * a + 3) % 96, (2 * a + 2) % 96) for a in range(48)], br)
    for a in range(12): cyl(4.3 + 1.31 * math.cos(a * math.pi / 6), 3.7 + 1.31 * math.sin(a * math.pi / 6), .001, .006, .15, br, 20)
    for x, a in ((.02, 90), (W - .02, -90)):
        with at(x, 3.7, 0, a): box(-.95, .95, -.06, 0, .35, 3.0, m, .02); box(-.8, .8, -.075, -.06, .5, 2.85, mat((.60, .58, .53), .3, 'stone')); [box(-.6, .6, -.08, -.075, 2.4 - .16 * k, 2.44 - .16 * k, br) for k in range(9)]
    # the walk round the rotunda, then the great room: columns along its near and far side, a gallery with a balustrade, gilded walls and arched openings
    box(0, W, 9.55, 9.95, H - .75, H, au, .02); [column(x, 9.75, H - .75, .30) for x in (1.05, 7.55)]
    y = 15.6; [column(x, y, 5.0, .30) for x in (.75, 3.0, 5.6, 7.85)]; box(0, W, y - .36, y + .36, 5.0, 5.42, m, .02); box(0, W, y - .42, y - .30, 5.42, 5.50, au); [cyl(.15 + k * .24, y - .3, 5.52, 5.98, .045, m, 8) for k in range(36)]; box(0, W, y - .40, y - .22, 5.98, 6.08, m)
    box(0, W, D - .06, D, .35, H, gold); [box(x - .62, x + .62, D - .10, D - .05, 0, 3.5, wood((.16, .08, .04)), .02) for x in (1.9, 6.7)]; box(3.35, 5.25, D - .10, D - .05, 0, 4.0, m, .02); box(3.55, 5.05, D - .12, D - .10, .05, 3.2, wood((.10, .05, .025)), .01); [box(3.65 + k * .68, 4.27 + k * .68, D - .14, D - .12, .2, 3.05, wood((.17, .085, .04)), .02) for k in range(2)]; box(3.45, 5.15, D - .16, D - .10, 3.25, 3.42, au, .02); lathe([(0, 0)], au) if 0 else None; cyl(4.3, D - .13, 3.42, 3.44, .3, au); [box(x - .5, x + .5, D - .09, D - .05, 3.8, 4.7, mat((.34, .20, .10), .6), .02) for x in (1.9, 6.7)]
    for r, c in ((1.7, dk), (1.35, m), (.9, dk)): cyl(4.3, 12.6, .0005 * (3 - r), .002 + .004 * (2 - r), r, c, 40)
    for x in (1.35, 7.25): globe(x, 2.6, 3.9, .22, 2.6, WARM, H, True)
    downlight(4.3, 2.5, 4.9, 26, (1, .74, .46))      # on the bust
    for x in (1.7, 4.3, 6.9): globe(x, 8.0, 4.3, .2, 6, WARM, H, True)
    for x, yy in ((2.0, 14.9), (6.6, 14.9)): rod((x, yy, 0), (x, yy, 2.4), .04, br); cyl(x, yy, 0, .06, .24, br); [ball(x + .22 * math.cos(q), yy + .22 * math.sin(q), 2.55, .12, lamp(SOFT, 13)) for q in (0, 2.1, 4.2)]
    for x in (1.8, 4.3, 6.8): [downlight(x, yy, H, 150, (1, .70, .40)) for yy in (11.6, 13.6)]; downlight(x, 17.0, H, 150, (1, .70, .40))
    q = bpy.data.lights.new('eye', 'AREA'); q.size = 5; q.energy = 900; q.color = (.90, .95, 1.); o = bpy.data.objects.new('eye', q); o.location = (4.3, 12.4, H - .05); bpy.context.scene.collection.objects.link(o); o.lightgroup = 'day'; o.visible_camera = o.visible_glossy = False      # by day from the great windows under the dome
    box(3.2, 5.4, .1, 2.2, .001, .015, cloth((.05, .055, .06))); return W, D, H
def caged(x, y, z, r, top, e=9, c=(1, .70, .38)):      # a great globe of milk glass on a chain; the program draws the globe itself with its hoops of bronze and the band of figures
    g = metal((.10, .075, .045), .4); [rod((x, y, z + r * 1.1 + k * .09), (x, y, min(top, z + r * 1.1 + k * .09 + .07)), .016 - .006 * (k % 2), g) for k in range(max(1, int((top - z - r * 1.1) / .09) + 1))]; cyl(x, y, top - .05, top, .16, g); unseen(ball(x, y, z, r, lamp(c, e)))
def libraryhall():      # the hall of Butler: rosy marble under a painted ceiling of dark beams on amber, great globes, the desk between the gates where one shows a card, a wide painting over the inner doors
    W, D, H = 10.4, 8.4, 5.2; t = mat((.55, .42, .32), .30, 'marble', scale=1.4); dkm = mat((.17, .095, .065), .22, 'marble', scale=1.6); shell(W, D, H, t, mat((.38, .29, .21), .16, 'check', scale=.75), mat((.74, .43, .12), .55, 'plaster'), .45, .3, dkm); br = metal((.44, .32, .15), .3); bm = wood((.13, .065, .03)); au = metal((.66, .42, .12), .4)
    for y in (1.0, 2.5, 4.0, 5.5, 7.0): box(0, W, y - .13, y + .13, H - .36, H, bm); box(0, W, y - .135, y + .135, H - .24, H - .20, au)
    for x in (1.3, 3.25, 7.15, 9.1): box(x - .08, x + .08, 0, D, H - .22, H, bm); box(x - .085, x + .085, 0, D, H - .13, H - .10, au)
    for x in (.02, W - .02): [box(min(x, x + (.16 if x < 1 else -.16)), max(x, x + (.16 if x < 1 else -.16)), y - .3, y + .3, .45, H - .4, dkm, .01) for y in (.7, 3.4, 6.1)]
    y = D - .05; box(2.3, 8.1, D - .05, D, 2.72, 4.55, br, .01); pal = [(.13, .20, .30), (.40, .24, .13), (.55, .45, .28), (.24, .30, .24), (.50, .52, .50), (.32, .13, .10), (.68, .60, .44)]      # our own painting: a hill, pillars of light, a crowd as patches
    box(2.4, 8.0, y - .01, y, 2.82, 4.45, mat((.30, .36, .40), .7)); [box(2.4 + k * .28, 2.4 + (k + 1) * .28, y - .014, y - .01, 2.82, 3.12 + .32 * math.sin(k * .33) + R.uniform(0, .12), mat(R.choice(pal), .7)) for k in range(20)]; [add([(5.2 - .10, y - .012, 4.45), (5.2 + .10, y - .012, 4.45), (5.2 + a + .16, y - .012, 3.2), (5.2 + a - .16, y - .012, 3.2)], [(3, 2, 1, 0)], mat((.62, .56, .40), .7)) for a in (-1.5, -.75, 0, .75, 1.5)]
    for k in range(46): x = R.uniform(2.5, 7.9); h = R.uniform(.25, .58); w = R.uniform(.05, .10); z = 2.82 + R.uniform(0, .34) * (1 - abs(x - 5.2) / 4); q = y - .016 - k * .0002; box(x - w, x + w, q, q + .001, z, z + h, mat(R.choice(pal), .7)); box(x - .035, x + .035, q, q + .001, z + h, z + h + .085, mat((.50, .33, .22), .7))
    for x in (2.9, 5.2, 7.5): box(x - .95, x + .95, D - .10, D, 0, 2.62, dkm, .01); box(x - .82, x + .82, D - .13, D - .09, 0, 2.5, bm, .01); [passage(x + s * .40 - .33, x + s * .40 + .33, .12, 2.36, D - .14) for s in (-1, 1)]; [rod((x + s * .40 + a * .11, D - .155, .12), (x + s * .40 + a * .11, D - .155, 2.36), .008, br) for s in (-1, 1) for a in (-2, -1, 0, 1, 2)]
    with at(4.15, 4.9): box(0, 2.1, 0, .85, 0, 1.06, wood(MAHOG), .02); [box(.08 + k * .50, .52 + k * .50, -.02, 0, .16, .92, wood((.21, .09, .045)), .015) for k in range(4)]; box(-.05, 2.15, -.07, .92, 1.06, 1.12, wood((.12, .055, .03)), .01); monitor(.55, .52, 1.12, 180, .44); monitor(1.55, .52, 1.12, 180, .44); tablelamp(1.05, .45, 1.12, 10, WARM, .9)
    with at(5.2, 6.4): taskchair(a=180)
    for x in (2.05, 2.95, 3.85, 6.55, 7.45, 8.35):
        with at(x, 5.2): box(-.10, .10, -.75, .75, 0, 1.0, metal((.50, .51, .52), .3), .04); box(-.08, .08, -.72, -.50, 1.0, 1.02, mat((.02, .13, .045), .3)); box(.10, .46, -.01, .01, .3, .95, mat((.24, .31, .31), .08))
    for x in (1.45, 5.2, 8.95): caged(x, 2.0, 3.15, .29, H - .3)
    caged(5.2, 6.2, 3.15, .29, H - .3); [shade(x, D - .2, 2.9, .12, .22, 14, WARM) for x in (1.3, 9.1)]
    with at(9.9, 3.4, 0, -90): box(-1.0, 1.0, -.5, 0, .40, .48, wood(OAK), .01); [cbox(s * .8, -.25, 0, .08, .44, .4, wood(OAK)) for s in (-1, 1)]
    picture(W - .19, 1.9, 1.5, 1.0, 1.4, -90, br); box(3.3, 7.1, .1, 3.6, .001, .015, cloth((.022, .045, .11))); exitsign(5.2, D - .16, 2.60)
    with at(1.0, .9): plant(1.3, (.10, .08, .06), n=34)
    return W, D, H
def glasswindow(w, h, cols, e=1.1):      # a tall window of coloured glass in lead, lit from behind; stands in the plane y = 0 and looks towards -y. Our own pattern: a robed shape of folds before a bay of columns
    led = mat((.02, .02, .02), .6); box(-w / 2 - .12, w / 2 + .12, 0, .10, -.12, h + .12, wood((.16, .08, .04)), .02); n, m = 9, 22
    for i in range(n):
        for j in range(m):
            u, v = (i + .5) / n - .5, (j + .5) / m; k = R.uniform(-.03, .03); robe = abs(u + k) < .16 + .17 * (1 - v) ** 1.3 and v < .74; head = abs(u) < .10 and .74 <= v < .86; col = abs(u) > .38 or v < .05 or v > .95
            c = (.50, .30, .15) if head else cols[(i * 3 + j) % len(cols)] if robe else (.55, .40, .16) if col else ((.10, .22, .34) if v > .55 else (.12, .28, .16)) if (i + j) % 3 else (.30, .38, .30); f = R.uniform(.55, 1.25); x0 = -w / 2 + w * i / n; z0 = h * j / m; box(x0 + .006, x0 + w / n - .006, -.012, -.004, z0 + .006, z0 + h / m - .006, aglow(tuple(round(q * f, 2) for q in c), e))
    box(-w / 2, w / 2, -.006, 0, 0, h, led)
def hamhall():      # the lobby of Hamilton behind its three doors: pale marble walls and floor, two coloured windows that face each other, square piers, a few steps up to the oak doors and the stairs on either side
    W, D, H = 13.0, 8.4, 4.75; m = mat((.62, .58, .50), .30, 'marble', scale=1.0); g = mat((.12, .15, .125), .2, 'marble', scale=1.6); shell(W, D, H, m, mat((.50, .46, .39), .26, 'tile', scale=.9), ceil_((.77, .74, .66)), .30, .30, m); box(.7, 12.3, .5, 5.7, .0005, .002, mat((.10, .13, .11), .14, 'marble', scale=1.6)); box(.95, 12.05, .75, 5.45, .002, .003, mat((.50, .46, .39), .26, 'tile', scale=.9)); ok = wood((.27, .14, .065), .38); br = metal((.46, .34, .15), .3); st = mat((.58, .55, .48), .28, 'marble', scale=.8)
    for y in (2.8, 5.6): box(0, W, y - .22, y + .22, H - .42, H, m, .02); box(0, W, y - .26, y + .26, H - .50, H - .42, m, .02)
    for x in (3.75, 9.25):
        for y in (2.8, 5.6): box(x - .24, x + .24, y - .24, y + .24, .30, H - .72, m, .02); box(x - .30, x + .30, y - .30, y + .30, 0, .30, g, .015); box(x - .31, x + .31, y - .31, y + .31, H - .72, H - .50, m, .03)
    for x, a, c in ((.05, 90, [(.12, .24, .42), (.10, .18, .34), (.34, .42, .50)]), (W - .05, -90, [(.42, .16, .10), (.50, .30, .12), (.22, .10, .10)])):
        with at(x, 4.15, .85, a): glasswindow(1.15, 2.45, c)
        with at(x, 4.15, 0, a): box(-.85, .85, -.10, 0, .30, .72, m, .02)
    for k in range(5): box(4.05, 8.95, 5.85 + k * .30, D, k * .155, (k + 1) * .155, st, .01)
    z = .775; [box(x - .10, x + .10, 5.85, 7.4, 0, 1.05, m, .02) for x in (4.0, 9.0)]; [rod((x, 5.8, .95), (x, 7.35, .95 + z), .025, br) for x in (6.5,)]; [rod((6.5, 5.95 + k * .62, .155 + k * .32), (6.5, 5.95 + k * .62, .98 + k * .32), .016, br) for k in range(3)]
    box(5.15, 7.85, D - .10, D, z, z + 2.75, ok, .01); [box(5.28 + k * 1.24, 6.48 + k * 1.24, D - .13, D - .10, z + .03, z + 2.12, wood((.32, .17, .08), .35), .01) for k in range(2)]; [passage(5.48 + k * 1.24, 6.28 + k * 1.24, z + .90, z + 1.98, D - .14) for k in range(2)]; passage(5.28, 7.72, z + 2.22, z + 2.66, D - .11); exitsign(6.5, D - .15, z + 2.45)
    for s, x0, x1 in ((0, .9, 3.1), (1, 9.9, 12.1)):      # the stairs that climb away left and right
        for k in range(9): box(x0, x1, 5.95 + k * .27, D, k * .165, (k + 1) * .165, st, .008)
        box(x0, x1, D - .02, D, 1.5, 3.6, mat((.10, .09, .075), .5)); x = x1 if not s else x0; [rod((x, 6.0 + k * .27, .1 + k * .165), (x, 6.0 + k * .27, 1.0 + k * .165), .012, mat((.02, .02, .02), .4)) for k in range(9)]; rod((x, 5.9, .98), (x, 8.3, 2.45), .032, ok)
    for x, y in ((2.12, 1.9), (6.5, 1.9), (10.88, 1.9), (6.5, 4.3)): zc = 3.45; rod((x, y, zc + .1), (x, y, H), .014, br); unseen(ball(x, y, zc - .06, .24, lamp((1, .78, .50), 8))); cyl(x, y, zc + .10, zc + .16, .20, br, 28)
    for x, a in ((.03, 90), (W - .03, -90)):
        with at(x, 1.5, 0, a): box(-.62, .62, -.05, 0, 1.0, 2.2, br, .01); box(-.56, .56, -.055, -.05, 1.06, 2.14, mat((.035, .05, .045), .4)); [box(-.48, .1 + R.uniform(0, .35), -.058, -.055, 2.02 - .09 * k, 2.045 - .09 * k, mat((.78, .77, .70), .5)) for k in range(10)]
    with at(12.4, 2.6, 0, -90): box(-.7, .7, -.42, 0, .40, .47, ok, .01); [cbox(q * .55, -.2, 0, .08, .36, .40, ok) for q in (-1, 1)]
    [box(x - .95, x + .95, .1, 2.0, .003, .015, cloth((.055, .05, .05))) for x in (2.12, 6.5, 10.88)]; return W, D, H
def oakhall():      # the entrance of an old hall: oak to the shoulder, a stair that climbs out of sight, a glass case with notices
    W, D, H = 7.0, 7.4, 4.0; ok = wood((.30, .17, .08), .4); dk = wood((.17, .09, .045)); shell(W, D, H, paint((.70, .68, .60)), mat((.46, .43, .37), .22, 'stone', scale=.35), ceil_((.76, .75, .70)), .2, .16, ok)
    box(0, W, D - .04, D, .2, 1.5, ok); box(0, W, D - .06, D, 1.5, 1.56, dk, .01)
    for x, a in ((0, 90), (W, -90)):
        with at(x, D / 2, 0, a): box(-D / 2, D / 2, -.04, 0, .2, 1.5, ok); box(-D / 2, D / 2, -.06, 0, 1.5, 1.56, dk, .01); [box(-D / 2 + .1 + k * .72, -D / 2 + .72 + k * .72, -.055, -.04, .32, 1.38, ok, .02) for k in range(10)]
    st = mat((.50, .47, .42), .35, 'stone', scale=.5); n = 11      # the stair, right, climbs away from us
    for k in range(n): box(4.0, 6.4, 3.2 + k * .30, D, k * .165, (k + 1) * .165, st, .008)
    box(3.9, 4.0, 3.2, D, 0, .2, dk); [rod((3.96, 3.35 + k * .30, k * .165 + .1), (3.96, 3.35 + k * .30, k * .165 + 1.08), .013, mat((.03, .03, .03), .4)) for k in range(n + 2)]; rod((3.96, 3.2, 1.02), (3.96, 7.3, 1.02 + 4.1 * .55), .035, dk); cbox(3.96, 3.15, 0, .14, .14, 1.22, dk, .02)
    box(4.0, 6.4, D - .05, D, 1.9, 3.7, dk); passage(4.15, 6.25, 2.0, 3.55, D - .06)
    box(1.0, 2.5, D - .08, D, 0, 2.6, dk, .01); [box(1.08 + k * .69, 1.73 + k * .69, D - .10, D - .08, .04, 2.2, ok, .01) for k in range(2)]; [passage(1.17 + k * .69, 1.64 + k * .69, 1.05, 2.05, D - .11) for k in range(2)]; exitsign(1.75, D - .1, 2.36)
    pinboard(.045, 4.6, 1.1, 2.0, 1.1, 90, 14); [globe(2.3, y, H - 1.0, .19, 15, SOFT, H, True) for y in (1.7, 4.6)]; globe(5.3, 2.0, H - 1.0, .19, 15, SOFT, H, True)
    with at(W - .05, 1.7, 0, -90): box(-.7, .7, -.42, 0, .42, .48, dk, .01); [cbox(s * .58, -.2, 0, .07, .36, .42, dk) for s in (-1, 1)]; picture(0, 0, 1.75, .8, .95, 0, metal((.45, .33, .15), .3))
    with at(.4, 2.2): lathe([(.17, 0), (.2, .7), (.21, .72), (.17, .74)], mat((.10, .11, .10), .4))
    box(1.4, 3.4, .1, 2.6, .001, .015, cloth((.06, .06, .065))); return W, D, H
def whitelobby():      # a hall of the last twenty years: white wall and wood, a long desk, lines of light, lifts
    W, D, H = 9.0, 7.6, 3.6; gr = mat((.46, .46, .45), .2, 'tile', scale=.9); shell(W, D, H, paint((.76, .76, .74)), gr, ceil_((.80, .80, .79)), .06); wd = wood((.42, .27, .14)); st = metal((.56, .57, .58), .3)
    box(0, 4.6, D - .05, D, 0, H, wd); [box(k * .22 - .006, k * .22 + .006, D - .056, D - .05, 0, H, mat((.05, .035, .02), .8)) for k in range(1, 21)]
    for x in (5.6, 7.5): box(x - .72, x + .72, D - .04, D, 0, 2.45, st, .01); [box(x + s * .30 - .295, x + s * .30 + .295, D - .06, D - .04, .02, 2.2, st, .004) for s in (-1, 1)]; box(x - .15, x + .15, D - .062, D - .04, 2.27, 2.38, mat((.35, .05, .03), .4)); box(x + .95 - .05, x + .95 + .05, D - .015, D, 1.0, 1.25, st)
    [troffer(x, 3.8, H, .10, 6.8, 26, (1, .97, .90)) for x in (1.6, 4.5, 7.4)]
    with at(1.0, 4.6): box(0, 3.0, 0, .75, 0, 1.05, mat((.78, .78, .77), .2), .02); box(.0, 3.0, -.012, 0, .1, .7, wd); [monitor(x, .5, 1.05, 180, .46) for x in (.9, 2.1)]; clutter(2.8, .5, 1.05, 4)
    with at(2.2, 6.0): taskchair(a=180)
    with at(.35, 1.9, 0, 90): sofa(2.0, (.16, .24, .34), 0, .8, 3)
    with at(1.6, 1.9): table(.6, 1.0, .38, mat((.75, .75, .74), .3)); clutter(.4, .5, .38, 2)
    box(W - .05, W, 2.0, 4.2, 1.0, 2.3, mat((.02, .02, .022), .15)); box(W - .054, W - .05, 2.08, 4.12, 1.08, 2.22, mat((.10, .22, .42), .4)); box(W - .057, W - .054, 2.25, 3.2, 1.5, 1.58, mat((.8, .8, .8), .4)); box(W - .057, W - .054, 2.25, 3.7, 1.32, 1.36, mat((.7, .7, .7), .4))
    for x in (5.0, 6.2, 7.4):
        with at(x, 3.8): box(-.08, .08, -.65, .65, 0, .98, mat((.20, .21, .22), .25), .03); box(.08, .52, -.008, .008, .25, .95, mat((.32, .38, .38), .08))
    with at(8.4, 6.6): plant(1.7, (.75, .75, .74), n=34)
    box(3.2, 6.0, .1, 2.0, .001, .012, cloth((.09, .09, .10))); return W, D, H
def slate(x, y, z, w, h, a=0, c=(.030, .034, .036), full=.8, ink=(.62, .63, .60)):      # a wall of old slate in panels, wiped many times and written full; the writing is one mesh of short strokes
    with at(x, y, z, a):
        f = wood((.20, .11, .055)); box(-w / 2 - .07, w / 2 + .07, -.02, 0, -.07, h + .07, f, .004); n = max(1, round(w / 1.25)); [box(-w / 2 + w * k / n + .004, -w / 2 + w * (k + 1) / n - .004, -.024, -.018, 0, h, mat([q * R.uniform(.85, 1.35) for q in c], .6, 'plaster', scale=2.2)) for k in range(n)]
        box(-w / 2, w / 2, -.10, -.015, -.085, -.065, f); v = []; q = []
        def st(ax, az, bx, bz, t=.0042): d = math.hypot(bx - ax, bz - az) + 1e-6; nx, nz = -(bz - az) / d * t, (bx - ax) / d * t; b = len(v); v.extend([(ax - nx, -.0255, az - nz), (bx - nx, -.0255, bz - nz), (bx + nx, -.0255, bz + nz), (ax + nx, -.0255, az + nz)]); q.append((b, b + 1, b + 2, b + 3))
        drawn = False; shape = R.randint(2, 5)
        for k in range(n):
            x0 = -w / 2 + w * k / n + .06; x1 = -w / 2 + w * (k + 1) / n - .06; zt = h - .12
            if R.random() > full: continue
            if not drawn and R.random() < .4:      # a drawing: axes, a curve, a circle
                drawn = True; cx, cz, r = (x0 + x1) / 2 + R.uniform(-.12, .12), h * R.uniform(.45, .62), min(.30, h * .28) * R.uniform(.75, 1.1); st(cx - r * 1.3, cz, cx + r * 1.3, cz); st(cx, cz - r * 1.2, cx, cz + r * 1.2); [st(cx + r * (-1.2 + .1 * t), cz + r * .6 * math.sin(t * .13 * shape) * math.exp(-t * .03 * (shape % 3)), cx + r * (-1.1 + .1 * t), cz + r * .6 * math.sin((t + 1) * .13 * shape) * math.exp(-(t + 1) * .03 * (shape % 3))) for t in range(24)]; [st(cx + r * .55 * math.cos(6.283 * t / shape + .3), cz + r * .55 * math.sin(6.283 * t / shape + .3), cx + r * .55 * math.cos(6.283 * (t + 1) / shape + .3), cz + r * .55 * math.sin(6.283 * (t + 1) / shape + .3)) for t in range(shape if shape > 2 else 0)]; continue
            while zt > .12:
                u = x0 + (R.uniform(0, .25) if R.random() < .4 else 0); end = x1 - R.uniform(0, .5)
                while u < end:
                    for _ in range(R.randint(1, 5)):
                        g = R.uniform(.030, .055); k2 = R.random(); st(u, zt, u + g * .5, zt + g) if k2 < .35 else (st(u, zt, u, zt + g * 1.3), st(u, zt + g * .6, u + g * .6, zt + g * .6)) if k2 < .6 else (st(u, zt + g * .4, u + g * .7, zt + g * .4), st(u, zt + g * .7, u + g * .7, zt + g * .7)) if k2 < .75 else [st(u + g * .3 + g * .3 * math.cos(t), zt + g * .4 + g * .4 * math.sin(t), u + g * .3 + g * .3 * math.cos(t + 1.05), zt + g * .4 + g * .4 * math.sin(t + 1.05)) for t in (0, 1.05, 2.1, 3.15, 4.2)]; u += g * .9
                        if u > end: break
                    u += .05
                zt -= R.uniform(.095, .15)
        if v: add(v, q, mat(ink, .9))
def armchair(a=0, m=None):      # an old oak lecture chair with a broad writing arm, looks towards +y
    m = m or wood((.30, .165, .075))
    with at(0, 0, 0, a): [cbox(sx * .19, sy * .19, 0, .035, .035, .44 if sy > 0 else .86, m) for sx in (-1, 1) for sy in (-1, 1)]; box(-.22, .22, -.21, .22, .43, .46, m, .008); [box(-.19, .19, -.205, -.185, z, z + .07, m) for z in (.56, .68, .79)]; box(.17, .42, -.12, .36, .67, .69, m, .008); cbox(.24, .17, .44, .03, .03, .23, m)
def bowl(x, y, z, r, top, e=9, c=SOFT): g = metal((.30, .20, .09), .4); [rod((x + r * .8 * math.cos(q), y + r * .8 * math.sin(q), z + .02), (x, y, z + r * 1.6), .006, g) for q in (0, 2.1, 4.2)]; rod((x, y, z + r * 1.6), (x, y, top), .010, g); lathe_at(x, y, z, [(.01, -r * .42), (r * .5, -r * .36), (r * .85, -r * .16), (r, .03)], lamp(c, e))
def lathe_at(x, y, z, prof, m):
    with at(x, y, z): lathe(prof, m, 24)
def wainscot(W, D, h, m, back=True, sides=True):      # oak panels round the room
    def run(L):
        box(0, L, -.03, 0, 0, h, m); box(0, L, -.06, 0, h, h + .05, m, .008); box(0, L, -.05, 0, 0, .16, m, .006); n = max(2, round(L / .62)); [box(L * k / n + .07, L * (k + 1) / n - .07, -.040, -.029, .26, h - .10, m, .010) for k in range(n)]
    if back:
        with at(0, D): run(W)
    if sides:
        with at(0, 0, 0, 90): run(D)
        with at(W, D, 0, -90): run(D)
def pile(x, y, z, n=9, w=.24):      # books and papers heaped up
    for k in range(n): t = R.uniform(.015, .05); cc = R.choice(((.62, .60, .54), (.30, .07, .05), (.07, .12, .22), (.10, .18, .11), (.42, .33, .18), (.70, .69, .65))); [None for _ in (0,)]; cb = R.uniform(-14, 14); \
        _heap(x, y, z, w, t, cb, cc); z += t
def _heap(x, y, z, w, t, a, c):
    with at(x + R.uniform(-.02, .02), y + R.uniform(-.02, .02), z, a): cbox(0, 0, 0, w * R.uniform(.8, 1.1), w * .72, t, mat(c, .75))
def mathroom():      # Mathematics: slate on two walls, written full, oak chairs with writing arms, bowls of milk glass
    W, D, H = 7.2, 7.0, 3.9; oak = wood((.27, .145, .065)); shell(W, D, H, paint((.63, .58, .46)), mat((.24, .14, .07), .4, 'planks'), ceil_((.72, .69, .62)), .22, .08, oak)
    slate(2.9, D, .95, 5.0, 1.45); slate(W, 3.3, .95, 4.4, 1.45, -90, full=.6); door(6.45, D - .02, h=2.25, m=oak, glass=True); radiator(.12, 2.2, 1.3, .8, 90)
    with at(2.9, 5.55): desk(1.9, .75, oak); pile(-.0 + .3, .3, .74, 4); clutter(1.8, .6, n=5)
    for j in range(4):
        for i in range(5):
            if R.random() < .1: continue
            with at(1.0 + i * 1.08 + R.uniform(-.1, .1), .85 + j * 1.02 + R.uniform(-.09, .09)): armchair(R.uniform(-15, 15))
    [bowl(x, y, H - 1.05, .24, H, 9, SOFT) for x in (2.0, 5.2) for y in (1.8, 4.9)]
    with at(6.1, D - .03, 2.75): rod((0, 0, 0), (0, -.05, 0), .19, oak, 24); rod((0, -.05, 0), (0, -.055, 0), .16, mat(WHITE), 24)
    with at(6.75, 5.9): cyl(0, 0, 0, .55, .14, mat((.12, .13, .13), .5), 16)
    return W, D, H
def oldclass():      # Hamilton: oak to shoulder height, green boards, rows of chairs that look to the side, a map drawn down before the board
    W, D, H = 8.2, 6.6, 3.9; oak = wood((.33, .18, .08)); shell(W, D, H, paint((.60, .63, .52)), mat((.30, .18, .09), .38, 'planks'), ceil_((.74, .73, .67)), .2, .08); wainscot(W, D, 1.15, oak)
    slate(W, 3.0, 1.22, 4.2, 1.25, -90, (.022, .060, .042), .7, (.70, .71, .66)); door(1.2, D - .05, h=2.25, m=oak, glass=True)
    with at(4.6, D - .04, 1.45):      # a map of coasts of our own making on its roller
        box(-1.05, 1.05, -.03, -.02, 0, 1.55, mat((.66, .60, .44), .8)); rod((-1.12, -.03, 1.56), (1.12, -.03, 1.56), .03, oak); rod((-1.1, -.03, 0), (1.1, -.03, 0), .018, oak)
        for cx, cz, r, c in ((-.45, .95, .36, (.42, .50, .28)), (.42, .80, .44, (.62, .42, .24)), (.1, .35, .22, (.48, .30, .26)), (-.62, .35, .20, (.55, .52, .26))): n = 28; ph = R.random() * 9; v = [(cx, -.032, cz)] + [(cx + r * (1 + .35 * noise.noise((3 * math.cos(6.283 * k / n) + ph, 3 * math.sin(6.283 * k / n), 1))) * math.cos(6.283 * k / n), -.032, cz + .8 * r * (1 + .35 * noise.noise((3 * math.cos(6.283 * k / n) + ph, 3 * math.sin(6.283 * k / n), 1))) * math.sin(6.283 * k / n)) for k in range(n)]; add(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat(c, .8))
    pinboard(6.9, D - .04, 1.35, 1.1, .9, n=9)
    for i in range(5):
        for j in range(6):
            if R.random() < .12: continue
            with at(.95 + i * .98 + R.uniform(-.07, .07), .7 + j * .92 + R.uniform(-.06, .06)): armchair(-90 + R.uniform(-13, 13), oak)
    with at(6.75, 3.0, 0, 90): desk(1.5, .75, oak); clutter(1.4, .6, n=6)
    with at(6.75, 5.0): cbox(0, 0, 0, .5, .55, 1.12, oak, .01); cbox(0, 0, 1.12, .56, .62, .03, oak)
    [bowl(x, y, H - 1.0, .27, H, 8, (1, .82, .60)) for x in (1.8, 4.2, 6.6) for y in (1.6, 4.6)]
    return W, D, H
def scholar():      # Kent: a study crammed with books, a low lamp, scrolls between the cases
    W, D, H = 5.6, 5.4, 3.4; dk = wood((.12, .055, .028)); shell(W, D, H, paint((.52, .45, .32)), mat((.18, .10, .05), .4, 'planks'), ceil_((.66, .62, .54)), .2, .07, dk)
    for k in range(4):
        with at(.08 + k * .98, D - .34): bookcase(.96, 2.75, .32, dk, 8, .99, .03)
    for k in range(4):
        with at(W - .34, 4.75 - k * .98, 0, -90): bookcase(.96, 2.45, .32, dk, 7, .97, .05)
    door(4.55, D - .02, m=dk)
    for y, pal in ((3.9, ((.10, .10, .09), (.52, .20, .12))), (3.0, ((.14, .18, .17), (.36, .34, .28)))):      # hanging scrolls: washes of ink, our own
        with at(.02, y, .95, 90):
            box(-.30, .30, -.012, 0, 0, 1.75, mat((.50, .44, .30), .8, 'cloth')); box(-.22, .22, -.016, -.010, .28, 1.45, mat((.70, .66, .55), .85)); rod((-.34, -.02, 0), (.34, -.02, 0), .02, dk); rod((-.32, -.02, 1.75), (.32, -.02, 1.75), .012, dk); [box(-.18 + R.uniform(0, .12), .02 + R.uniform(0, .16), -.018, -.015, .36 + k * .10, .36 + k * .10 + R.uniform(.012, .07), mat(pal[k > 6], .9)) for k in range(10)]
    rug(1.0, 4.4, .9, 3.7, (.16, .045, .035), (.05, .07, .11))
    with at(1.75, 2.0): desk(1.75, .85, dk); clutter(1.7, .8, n=8); pile(.32, .3, .74, 9); pile(1.45, .5, .74, 12); pile(1.1, .66, .74, 6); tablelamp(.80, .55, .74, 16, (1, .70, .38))
    with at(2.6, 3.2): taskchair((.07, .035, .02), 180)
    with at(.75, 1.2, 0, -120): chair(dk, cloth((.10, .13, .17)))
    for x, y, n in ((.45, 2.1, 14), (.42, 4.4, 17), (4.75, .55, 16), (4.35, .5, 9), (3.95, 4.55, 12)): pile(x, y, 0, n, .28)
    floorlamp(4.7, 1.05, 1.7, 12, (1, .68, .36)); bowl(2.8, 2.7, H - .75, .2, H, 2.2, WARM)
    return W, D, H
def dept():      # an office where one asks: a counter, pigeonholes full of post, cabinets, notices
    W, D, H = 6.8, 5.4, 3.3; oak = wood((.36, .20, .09)); shell(W, D, H, paint((.66, .60, .48)), CARPET((.16, .10, .08)), ceil_((.72, .70, .64)), .16)
    box(.9, 5.0, 2.05, 2.55, 0, 1.02, oak, .01); box(.82, 5.08, 1.95, 2.65, 1.02, 1.06, mat((.10, .09, .08), .3), .008); [box(.98 + k * .8, 1.66 + k * .8, 2.035, 2.05, .12, .92, oak, .012) for k in range(5)]
    with at(1.2, 2.05, 1.06): pile(0, .2, 0, 5); clutter(3.4, .4, 0, 9)
    with at(4.4, 2.3, 1.06): plant(.45, n=16)
    x0, z0, cw, ch, nx, nz = 1.2, .95, .27, .15, 9, 9; box(x0 - .03, x0 + nx * cw + .03, D - .34, D - .32 + .32, z0 - .03, z0 + nz * ch + .03, wood((.22, .12, .05)))      # the wall of pigeonholes
    [box(x0 + i * cw + .012, x0 + (i + 1) * cw - .012, D - .345, D - .338, z0 + j * ch + .012, z0 + (j + 1) * ch - .012, mat((.035, .022, .014), .9)) for i in range(nx) for j in range(nz)]
    [box(x0 + i * cw + .03, x0 + (i + 1) * cw - .03, D - .36, D - .34, z0 + j * ch + .014, z0 + j * ch + .014 + R.uniform(.012, .09), mat(R.choice(((.72, .71, .66), (.66, .58, .40), (.60, .62, .66), (.55, .20, .14))), .8)) for i in range(nx) for j in range(nz) if R.random() < .72]
    door(4.6, D - .02, m=oak, glass=True); [cabinet(5.35 + k * .47, D - .02, h=1.35, c=(.30, .31, .25)) for k in range(3)]; pile(5.6, D - .3, 1.35, 6)
    with at(6.4, 1.6): cbox(0, 0, 0, .65, .7, .95, mat((.62, .62, .60), .5), .02); cbox(0, 0, .95, .67, .72, .13, mat((.16, .17, .18), .4), .02)      # copier
    pinboard(.03, 2.5, 1.1, 2.6, 1.2, 90, 22)
    with at(.75, 3.9, 0, 0): desk(1.5, .75, oak); monitor(.7, .4, a=180); clutter(1.4, .6, n=6); tablelamp(1.35, .55, .74, 9)
    with at(1.5, 4.95 - .3): taskchair((.10, .05, .04), 180)
    with at(3.6, 1.0, 0, 160): chair(oak, cloth((.30, .10, .07)))
    with at(4.4, .9, 0, 200): chair(oak, cloth((.30, .10, .07)))
    [tube(x, y, H - .5, 1.3, 11, (1, .90, .70), 'x', H) for x in (1.9, 4.9) for y in (1.3, 3.7)]
    return W, D, H
def narrow():      # one deep narrow office: shelves up one wall, a desk down the other, a coat on its hook
    W, D, H = 3.6, 5.6, 3.5; oak = wood((.40, .24, .11)); shell(W, D, H, paint((.60, .60, .50)), mat((.10, .13, .11), .6, 'tile', scale=.3), ceil_((.72, .70, .64)), .18)
    for k in range(5):
        with at(.32, .75 + k * .98, 0, 90): bookcase(.96, 2.55, .3, oak, 7, .92, .16)
    door(2.6, D - .02, h=2.2, m=oak, glass=True); slate(1.25, D, 1.15, 1.35, 1.0, full=1)
    with at(W - .05, 1.0, 0, 90): desk(2.6, .75, oak); monitor(1.2, .5, a=190); clutter(2.5, .6, n=12); pile(.3, .4, .74, 10); pile(2.35, .45, .74, 7); tablelamp(1.9, .5, .74, 12)
    with at(2.1, 2.4): taskchair((.05, .10, .08), -60)
    with at(1.6, .75, 0, 30): chair(oak, cloth((.12, .16, .28)))
    pinboard(W - .02, 2.4, 1.35, 1.7, .9, -90, 13); rod((W - .02, 4.5, 1.75), (W - .12, 4.5, 1.75), .012, metal())
    with at(W - .14, 4.5, .85): lathe([(.16, 0), (.17, .35), (.14, .75), (.05, .88)], cloth((.05, .06, .09)), 14)
    pile(1.1, 4.9, 0, 13, .28); bowl(1.8, 2.8, H - .7, .22, H, 8, SOFT); return W, D, H
def gradroom():      # four desks, one board, a sofa somebody found
    W, D, H = 6.6, 6.4, 3.6; pine = wood((.46, .30, .15)); shell(W, D, H, paint((.64, .55, .40)), mat((.20, .19, .17), .6, 'tile', scale=.3), ceil_((.70, .68, .62)), .16)
    slate(2.3, D, 1.0, 3.4, 1.3, full=1); door(5.55, D - .02, m=pine)
    for s, y in ((0, .8), (0, 3.1), (1, .8), (1, 2.9)):
        with at(.80 if not s else W - .80, y + (1.5 if s else 0), 0, 90 if not s else -90): desk(1.5, .72, pine, drawers=R.random() < .5); monitor(.75, .5, a=180); clutter(1.4, .6, n=9); pile(.18, .5, .74, R.randint(3, 11)); tablelamp(1.3, .55, .74, R.choice((5, 9, 13)), WARM) if R.random() < .7 else None
        with at(1.25 if not s else W - 1.25, y + .75): taskchair(R.choice(((.05, .05, .06), (.14, .05, .04), (.05, .09, .13))), R.uniform(50, 120) * (1 if s else -1))
    with at(2.4, D - .12): sofa(1.9, (.20, .16, .07))
    with at(3.0, 4.3): cbox(0, 0, .30, .9, .5, .04, pine, .01); [cbox(q * .4, p * .2, 0, .04, .04, .3, pine) for q in (-1, 1) for p in (-1, 1)]; pile(.1, 0, .34, 5); cyl(-.25, .08, .34, .43, .04, mat((.60, .16, .10), .4))
    with at(5.0, 5.75): cbox(0, 0, 0, .55, .55, .82, mat((.68, .68, .66), .4), .03); cyl(.05, 0, .82, 1.08, .09, mat(BLACK, .3)); cyl(-.17, .05, .82, .91, .04, mat(WHITE, .4))
    [picture(.02, y, 1.45, .55, .75, 90) for y in (2.55, 5.2)]; pinboard(W - .02, 3.0, 1.3, 1.5, 1.0, -90, 15); plant_at(6.1, 5.7); [bowl(x, 2.9, H - .8, .22, H, 7, SOFT) for x in (2.0, 4.6)]
    return W, D, H
def plant_at(x, y):
    with at(x, y): plant(1.3, n=26)
ROOMS = {f.__name__: f for f in (office2, prof, classroom, seminar, lab, studio, openoffice, stacks, reading, corridor, lounge, stonelobby, vestibule, goldlobby, cafe, greathall, marblehall, libraryhall, oakhall, whitelobby, hamhall, mathroom, oldclass, scholar, dept, narrow, gradroom)}
SMALL = {'cell0': lambda: cell(0), 'cell1': lambda: cell(1), 'dorm0': lambda: dorm(0), 'dorm1': lambda: dorm(1), 'dorm2': lambda: dorm(2), 'living0': lambda: living(0), 'living1': lambda: living(1), 'living2': lambda: living(2), 'bedroom': bedroom, 'kitchen': kitchen, 'dining': dining, 'study': study, 'stairs': stairs, 'houselobby': houselobby}
try:
    import roomshops; ROOMS.update(roomshops.SHOPS)
except ImportError: pass
def gpu():      # the graphics card where there is one
    if os.environ.get('CPU'): return 'CPU'
    try: P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in P.devices]; 
    except Exception as e: print('no card:', e, flush=True); P = None
    if P and any(d.use for d in P.devices): return 'GPU'
    if os.environ.get('GPU'): print('FAILED the card does not answer', [(d.name, d.type) for d in P.devices] if P else '', flush=True); sys.exit(3)
    return 'CPU'
def render(name, out):
    reset(sum(ord(c) * (k + 3) for k, c in enumerate(name))); small = name in SMALL; W, D, H = (SMALL if small else ROOMS)[name](); S = bpy.context.scene; size = int(os.environ.get('SIZE', 1024)); rx, ry = (size // 2 if small else size), size // 2
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); f = 1.25 * D; co.location = (W / 2, -f, H / 2); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * f / W; cam.clip_end = 200; S.camera = co
    S.render.resolution_x, S.render.resolution_y = rx, ry; ay = (H / ry) / (W / rx); S.render.pixel_aspect_x, S.render.pixel_aspect_y = (1, ay) if ay >= 1 else (1 / ay, 1)
    L = bpy.data.lights.new('sky', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = W * .92, H * .62; L.energy = 10 * W * H; L.color = (.92, .97, 1.); lo = bpy.data.objects.new('sky', L); lo.location = (W / 2, .004, H * .56); lo.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(lo); lo.lightgroup = 'day'; lo.visible_camera = lo.visible_glossy = False      # the lamp shines along +y
    V = S.view_layers[0]; [V.lightgroups.add(name=n) for n in ('lamp', 'day') if n not in V.lightgroups]; V.use_pass_z = V.use_pass_material_index = True; V.cycles.denoising_store_passes = True; w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; S.world = w
    S.render.engine = 'CYCLES'; S.cycles.device = gpu(); S.cycles.samples = int(os.environ.get('SAMPLES', 96)); S.cycles.use_adaptive_sampling = False; S.cycles.use_denoising = False; S.cycles.max_bounces = 7; S.cycles.sample_clamp_indirect = 6; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('THREADS', 2)); S.render.use_persistent_data = False
    S.use_nodes = True; T = S.node_tree; T.nodes.clear(); rl = T.nodes.new('CompositorNodeRLayers'); fo = T.nodes.new('CompositorNodeOutputFile'); fo.base_path = out; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '16'; fo.format.color_mode = 'RGB'; fo.file_slots.clear()
    for n, p in (('lamp', 'Combined_lamp'), ('day', 'Combined_day'), ('alb', 'Denoising Albedo'), ('nrm', 'Denoising Normal'), ('z', 'Depth'), ('mat', 'IndexMA')): fo.file_slots.new(f'{name}.{n}'); T.links.new(rl.outputs[p], fo.inputs[-1])
    co2 = T.nodes.new('CompositorNodeComposite'); T.links.new(rl.outputs['Image'], co2.inputs[0]); S.render.filepath = '/tmp/x'; print('ROOM', S.cycles.device, os.cpu_count(), name, W, D, H, len(bpy.data.objects), flush=True); bpy.ops.render.render(); open(f'{out}/{name}.txt', 'w').write(f'{W} {D} {H}\n')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; os.environ.update(x.split('=') for x in a if '=' in x); a = [x for x in a if '=' not in x]; os.makedirs(a[0], exist_ok=True); names = a[1:] or list(ROOMS) + list(SMALL)
    for n in names:
        if os.environ.get('MISSING') and os.path.exists(f'{a[0]}/{n}.txt'): continue
        try: render(n, a[0])
        except RuntimeError as e: print('FAILED', n, str(e)[:90].replace('\n', ' '), flush=True); sys.exit(3 if 'CUDA' in str(e) or 'OptiX' in str(e) else 1)
        except Exception: import traceback; traceback.print_exc(); print('FAILED', n, flush=True)
    print('ALL DONE', flush=True)
