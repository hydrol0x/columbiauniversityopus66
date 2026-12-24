# Shops as seen through their windows, by trade (rooms.py renders them). Invented wares: boxes, tins and bottles in plain colours, no brands.
from roomkit import *
PACK = [(.62, .06, .05), (.75, .48, .06), (.08, .22, .48), (.10, .34, .14), (.80, .78, .72), (.80, .78, .72), (.55, .30, .10), (.35, .08, .26), (.08, .42, .46), (.72, .20, .08), (.12, .12, .13), (.70, .62, .42)]
def pale(k): return mat(k, .55)
def wares(x0, x1, y, z, h, pal=PACK, depth=.16, fill=.93, w=(.06, .2), run=(2, 6), band=True):      # goods in rows of the same packet, faces towards -y; one mesh for each colour
    x = x0; by = {}
    while x < x1 - .05:
        a = R.uniform(*w); c = R.choice(pal); hh = h * R.uniform(.5, .94); c2 = R.choice(pal)
        for _ in range(R.randint(*run)):
            if x + a > x1: break
            if R.random() < fill:
                by.setdefault(c, []).append((x + .004, x + a - .004, y, y + depth, z, z + hh))
                if band: by.setdefault(c2, []).append((x + .012, x + a - .012, y - .003, y, z + hh * .45, z + hh * .75))
            x += a
        x += R.uniform(0, .03)
    for c, L in by.items():
        v = []; f = []
        for a, b, p, q, r, s in L: n = len(v); v += [(a, p, r), (b, p, r), (b, q, r), (a, q, r), (a, p, s), (b, p, s), (b, q, s), (a, q, s)]; f += [tuple(n + i for i in t) for t in F6]
        add(v, f, mat(c, .45))
def bottles(x0, x1, y, z, pal, h=.31, r=.038, step=.095, fill=.92):      # upright bottles in runs of a kind
    x = x0 + step / 2; n = 0
    while x < x1:
        if n <= 0: n = R.randint(3, 7); c = R.choice(pal); lab = R.choice([(.78, .74, .64), (.70, .66, .60), (.10, .09, .09), (.55, .12, .08)])
        if R.random() < fill:
            with at(x, y, z): lathe([(r, 0), (r, h * .60), (r * .36, h * .76), (r * .34, h)], mat(c, .12), 10); cyl(0, 0, h * .18, h * .46, r * 1.03, mat(lab, .7), 10)
        x += step; n -= 1
def rack(w, h, m, n=5, d=.36, pal=PACK, **k):      # shelving, its back at y = d, open towards -y
    box(0, w, d - .02, d, 0, h, m); box(-.012, .012, 0, d, 0, h, m); box(w - .012, w + .012, 0, d, 0, h, m); s = (h - .14) / n; tag = pale((.75, .74, .68))
    for i in range(n): z = .14 + i * s; box(0, w, 0, d, z - .03, z, m); box(.02, w - .02, -.004, 0, z - .032, z - .004, tag); wares(.03, w - .03, .03, z, s - .06, pal, **k)
def gondola(x, y0, y1, h=1.45, m=None, pal=PACK):      # a double rack that runs into the shop, wares to both sides and at its end
    m = m or mat((.62, .61, .57), .5); l = y1 - y0
    with at(x - .39, y1, 0, -90): rack(l, h, m, 4, pal=pal)
    with at(x + .39, y0, 0, 90): rack(l, h, m, 4, pal=pal)
    with at(x - .40, y0 - .30): rack(.8, h * .92, m, 4, .28, pal=pal)
def till(x, y, w=1.7, d=.65, front=None, top=None, h=1.0):      # where one pays
    box(x, x + w, y, y + d, 0, h, front or wood(OAK)); box(x - .04, x + w + .04, y - .05, y + d + .03, h, h + .04, top or mat((.12, .12, .12), .25), .006); monitor(x + w * .7, y + d * .55, h + .04, 180, .36); cbox(x + w * .35, y + .22, h + .04, .09, .16, .05, mat(BLACK, .4))
def lightline(x, y0, y1, z, c=NEUT, e=22, w=.06): box(x - w / 2 - .012, x + w / 2 + .012, y0, y1, z, z + .05, mat((.15, .15, .155), .5)); box(x - w / 2, x + w / 2, y0 + .02, y1 - .02, z - .006, z, lamp(c, e))
def track(x0, x1, y, z, n, c=NEUT, e=120):
    k = mat((.06, .06, .065), .5); box(x0, x1, y - .015, y + .015, z - .03, z, k)
    for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; rod((x, y, z - .04), (x, y + .05, z - .20), .04, k, 12); ball(x, y + .055, z - .215, .034, lamp(c, e))
def pendant(x, y, z, H, r=.17, c=SOFT, e=60, col=(.05, .05, .055)):
    rod((x, y, z + .2), (x, y, H), .005, mat(BLACK))
    with at(x, y, z): lathe([(r, 0), (r * .85, .07), (r * .3, .17), (.03, .22)], mat(col, .4)); ball(0, 0, .02, .06, lamp(c, e))
def fruit(x, y, w=1.1, d=.8, h=.75):      # a slanted stand with crates
    cr = wood(PINE); box(x, x + w, y + .1, y + d, 0, h * .7, mat((.10, .16, .10), .7))
    for i in range(3):
        for k in range(2):
            a = x + i * w / 3 + .01; b = a + w / 3 - .02; p = y + k * d / 2; z = h * (.66 + .24 * k); box(a, b, p, p + d / 2 - .02, z, z + .10, cr); c = R.choice([(.65, .05, .03), (.80, .30, .03), (.75, .62, .06), (.22, .42, .06), (.35, .06, .12), (.55, .62, .16)])
            for q in range(4):
                for s in range(4): ball(a + .04 + q * (b - a - .08) / 3, p + .04 + s * (d / 2 - .1) / 3, z + .12 + R.uniform(-.012, .012), .042, mat(tuple(min(1, t * R.choice((.85, 1, 1.15))) for t in c), .35))
def menuboards(x0, x1, y, z, n, h=.72, glow=2.2):      # lit boards over a counter: a dish in blots, lines of writing
    w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w + .02; b = a + w - .04; dark = R.random() < .5; box(a, b, y, y + .06, z, z + h, mat((.03, .03, .032), .5)); box(a + .02, b - .02, y - .004, y, z + .02, z + h - .02, lamp((.10, .10, .11) if dark else (.92, .86, .72), glow * (.5 if dark else 1)))
        ink = lamp((.95, .90, .75), glow * 1.1) if dark else mat((.08, .06, .05), .6); u = a + .07; e = b - .07; hot = R.random() < .6; top = z + h - .12
        box(u, u + (e - u) * .6, y - .008, y - .004, top, top + .05, lamp((.95, .30, .08), glow) if dark else mat((.55, .05, .03), .6))
        if hot: cx = e - .13; [cyl_front(cx, y - .008, z + .16 + .19 * q, .075, R.choice([(.65, .30, .08), (.55, .12, .05), (.30, .40, .08), (.75, .55, .20)]), glow * .5) for q in range(2)]; e -= .30
        for q in range(int((h - .26) / .062)): box(u, u + (e - u) * R.uniform(.45, .78), y - .008, y - .004, top - .06 - q * .062, top - .035 - q * .062, ink); box(e - .07, e, y - .008, y - .004, top - .06 - q * .062, top - .035 - q * .062, ink)
def cyl_front(x, y, z, r, c, e): add([(x + r * math.cos(k * math.pi / 9), y, z + r * math.sin(k * math.pi / 9)) for k in range(18)], [tuple(range(18))], lamp(c, e))
def steel_line(x0, x1, y, h=2.0):      # what stands behind a counter: worktop, hood, shelves with pans
    s = metal((.62, .62, .62), .3); box(x0, x1, y - .6, y, .1, .92, s); box(x0, x1, y - .62, y, .92, .96, s); box(x0, x1, y - .35, y, 1.5, 1.53, s)
    for _ in range(int((x1 - x0) * 5)): x = R.uniform(x0 + .1, x1 - .1); q = R.uniform(.05, .11); cyl(x, y - .18, 1.53, 1.53 + R.uniform(.08, .28), q, R.choice([s, s, mat(WHITE, .4), mat((.5, .1, .06), .5)]), 12)
    for _ in range(int((x1 - x0) * 2)): cbox(R.uniform(x0 + .2, x1 - .2), y - .3, .96, R.uniform(.2, .45), .35, R.uniform(.15, .38), R.choice([s, mat(BLACK, .4)]), .01)
# ---- the shops
def quickmeal():      # one orders under lit boards and eats at small tables
    W, D, H = 7.4, 7.6, 3.5; shell(W, D, H, mat((.60, .58, .53), .5, 'tile', scale=.15), mat((.26, .25, .24), .5, 'tile', scale=.45), mat((.30, .29, .28), .9), .1, wall2=wood(OAK))
    y = D - 2.3; box(.5, 5.9, y, y + .7, 0, 1.02, wood(PINE)); box(.45, 5.95, y - .06, y + .74, 1.02, 1.07, mat((.75, .74, .70), .2), .01); box(.9, 3.0, y + .02, y + .5, 1.07, 1.45, mat((.40, .44, .44), .06), .01); monitor(3.8, y + .35, 1.07, 180, .36); monitor(5.0, y + .35, 1.07, 180, .36)
    for _ in range(16): cbox(R.uniform(1.0, 2.9), y + .28, 1.09, .16, .2, .07, mat(R.choice([(.55, .30, .10), (.30, .40, .08), (.60, .12, .06), (.75, .65, .4)]), .6), .02)
    menuboards(.7, 5.7, y + .75, 2.15, 5); steel_line(.4, 5.9, D - .02); box(6.1, 7.2, D - .1, D - .02, 0, 2.1, metal((.55, .55, .55), .35))
    for x, yy in ((1.1, 1.3), (1.1, 3.2), (3.4, 1.5), (3.3, 3.5), (6.4, 1.2), (6.4, 3.0)):
        with at(x, yy): table(.7, .7, m=wood(PINE), leg=mat(BLACK))
        for a in (90, -90):
            with at(x + (.55 if a > 0 else -.55), yy, 0, a): chair(mat((.09, .09, .095), .4) if yy < 3 else metal((.5, .5, .5), .35))
    [pendant(x, yy, 2.25, H, .15, NEUT, 60, (.45, .10, .05)) for x in (1.1, 3.4, 6.4) for yy in (1.4, 3.3)]; [downlight(x, y - .5, H, 110, NEUT) for x in (1, 2.4, 3.8, 5.2)]; lightline(3.1, D - 1.6, D - 1.4, H - .1); cbox(6.9, 4.9, 0, .5, .5, 1.15, wood(PINE)); picture(.03, 2.6, 1.4, 1.2, .8, 90); return W, D, H
def bistro():      # a restaurant in the evening: dark walls, a bar with bottles, small lamps low over the tables
    W, D, H = 7.4, 8.4, 3.5; shell(W, D, H, mat((.20, .10, .06), .7, 'brick'), mat((.20, .12, .07), .4, 'planks'), mat((.12, .10, .09), .9), .14, wall2=wood(WALNUT))
    y = D - 2.0; box(2.6, 7.2, y, y + .6, 0, 1.08, wood(WALNUT)); box(2.5, 7.3, y - .12, y + .62, 1.08, 1.13, mat((.30, .16, .08), .2), .01); back = [(.10, .16, .05), (.25, .10, .03), (.45, .42, .36), (.30, .04, .03), (.55, .34, .08)]
    for z in (1.15, 1.6, 2.05): box(2.7, 7.1, D - .3, D - .03, z - .03, z, wood(WALNUT)); bottles(2.75, 7.05, D - .16, z, back, .30, .038, .1)
    box(2.7, 7.1, D - .03, D - .02, 1.1, 2.5, mat((.35, .33, .30), .05, None, 1)); box(2.7, 7.1, D - .06, D - .04, 2.46, 2.49, lamp(SOFT, 18)); box(2.7, 7.1, D - .33, D - .31, 1.105, 1.12, lamp(SOFT, 9))
    for x in (3.1, 3.9, 4.7, 5.5, 6.3): cyl(x, y - .45, 0, .02, .18, mat(BLACK)); cyl(x, y - .45, 0, .72, .025, mat(BLACK)); cyl(x, y - .45, .72, .79, .18, cloth((.30, .06, .04)), 18)
    box(0, .5, .5, D - 1.2, .0, .46, wood(WALNUT)); soft(.02, .52, .5, D - 1.2, .44, .54, cloth((.32, .07, .05)), .04); soft(0, .12, .5, D - 1.2, .54, 1.1, cloth((.32, .07, .05)), .04)
    spots = [(1.05, 1.2), (1.05, 2.7), (1.05, 4.2), (1.05, 5.7), (3.6, 1.4), (3.6, 3.4), (6.1, 1.2), (6.1, 3.1), (4.9, 4.9)]
    for x, yy in spots:
        with at(x, yy):
            table(.72, .72, m=mat((.62, .60, .55), .8) if x > 3 else wood(WALNUT), leg=mat(BLACK)); [cyl(q, .16 * s, .75, .87, .03, mat((.50, .52, .52), .08), 12) for q, s in ((.1, 1), (-.1, -1))]
            [cyl(.0, .22 * s, .75, .76, .11, mat(WHITE, .25), 20) for s in (1, -1)]; cyl(0, 0, .75, .80, .03, lamp(WARM, 10), 12)
        for a in ((-90,) if x < 2 else (90, -90)):
            with at(x + (-.58 if a > 0 else .58), yy, 0, -a): chair(wood(WALNUT))
    [pendant(x, yy, 1.95, H, .16, WARM, 55, (.30, .20, .08)) for x, yy in spots]; [picture(.03, yy, 1.5, .6, .8, 90) for yy in (1.6, 3.1, 4.6)]; [globe(x, y + .2, 2.4, .10, 20, WARM, H) for x in (3.3, 4.9, 6.5)]; door(1.3, D - .02, m=wood(WALNUT)); return W, D, H
def diner():      # bright, booths along the wall, a long counter with stools
    W, D, H = 7.4, 8.0, 3.5; shell(W, D, H, paint((.66, .60, .48)), mat((.60, .58, .54), .35, 'check', scale=.33), tiles((.64, .63, .60), .6), .12, wall2=mat((.70, .69, .65), .3, 'tile', scale=.1)); red = mat((.42, .05, .04), .4); st = metal((.6, .6, .6), .25)
    box(4.7, 5.35, 1.2, D - 1.6, 0, 1.0, st); box(4.6, 5.45, 1.15, D - 1.55, 1.0, 1.05, mat((.68, .66, .60), .2), .01)
    for k in range(6): y = 1.6 + k * .8; cyl(4.25, y, 0, .7, .03, st); cyl(4.25, y, .70, .80, .18, red, 18); cyl(4.25, y, 0, .02, .2, st)
    for k in range(4):
        y = .9 + k * 1.75
        for s in (0, 1.15): box(0, 1.35, y + s, y + s + .42, 0, .42, red, .03); box(0, 1.35, y + s + (0 if s == 0 else .34), y + s + (.08 if s == 0 else .42), .42, 1.08, red, .03)
        box(.05, 1.3, y + .50, y + 1.07, .72, .76, mat((.72, .70, .64), .25), .01); cyl(.7, y + .78, 0, .72, .04, st); cyl(.25, y + .78, .76, .92, .03, red, 10); cyl(.36, y + .78, .76, .90, .03, mat((.7, .5, .05), .4), 10); picture(.03, y + .8, 1.5, .8, .6, 90); pendant(.7, y + .78, 2.0, H, .17, SOFT, 55, (.50, .08, .05))
    steel_line(5.6, 7.35, D - .02); box(2.0, 5.3, D - .06, D - .02, 1.05, 1.9, mat((.10, .10, .10), .5)); menuboards(1.8, 5.4, D - .1, 2.1, 3, .7, 1.8); [troffer(x, yy, H, .6, 1.2, 14, NEUT) for x in (2.6, 5.8) for yy in (1.5, 4.0, 6.5)]
    for yy in (2.0, 3.4, 4.8): cyl(5.05, yy, 1.05, 1.22, .13, mat((.55, .58, .58), .06), 20); cyl(5.05, yy, 1.06, 1.14, .10, mat((.60, .32, .10), .6), 16)
    return W, D, H
def grocery():      # fruit by the window, racks into the depth, cold cases along the wall
    W, D, H = 7.4, 9.0, 3.5; shell(W, D, H, paint((.62, .61, .56)), mat((.50, .49, .46), .4, 'tile', scale=.3), tiles((.62, .62, .60), .6), .1); fruit(.4, .35); fruit(1.6, .35); fruit(5.6, .35, 1.3)
    gondola(2.35, 2.2, 7.4); gondola(4.35, 2.2, 7.4)
    for k in range(5):      # cold cases on the right wall, lit inside
        y = 1.9 + k * 1.3; box(6.65, 7.4, y, y + 1.28, 0, 2.2, mat((.09, .09, .095), .4)); box(6.655, 6.66, y + .06, y + 1.22, .2, 2.05, lamp((.75, .85, .90), .35))
        with at(6.60, y + 1.25, 0, -90): [wares(.04, 1.2, .0, .22 + q * .36, .30, w=(.06, .1), depth=.05) for q in range(5)]
        box(6.58, 6.6, y, y + .04, .1, 2.15, metal((.6, .6, .6)))
    for k in range(4):
        with at(.36, 2.0 + k * 1.5, 0, 90): rack(1.48, 2.2, mat((.62, .61, .57), .5), 6)
    with at(.3, D - .40): rack(3.2, 2.3, mat((.62, .61, .57), .5), 6)
    box(3.7, 6.5, D - 1.4, D - .8, 0, 1.15, mat((.45, .49, .50), .08)); box(3.7, 6.5, D - 1.42, D - .78, 1.15, 1.19, metal()); menuboards(3.7, 6.5, D - .1, 2.1, 3, .6, 1.6); till(3.2, .9, 1.5, .6)
    with at(3.25, .8, 0): wares(0, 1.4, 0, .15, .28, w=(.05, .1)); wares(0, 1.4, 0, .5, .28, w=(.05, .1))
    [tube(x, yy, H - .12, 1.2, 20, COOL, 'y') for x in (1.3, 3.35, 5.5) for yy in (1.2, 3.4, 5.6, 7.8)]; exitsign(5.8, D - .04, 2.8); return W, D, H
def drugstore():      # wide white aisles, signs over them, a counter at the back
    W, D, H = 8.4, 9.0, 3.5; p = [(.80, .79, .76), (.80, .79, .76), (.10, .28, .55), (.60, .08, .08), (.16, .45, .30), (.78, .55, .12), (.55, .70, .78), (.60, .35, .52)]; shell(W, D, H, paint((.72, .72, .70)), mat((.66, .65, .62), .3, 'tile', scale=.45), tiles((.70, .70, .68), .6), .1)
    [gondola(x, 1.9, 6.9, 1.5, mat((.72, .72, .70), .45), p) for x in (2.0, 4.2, 6.4)]
    for k in range(3):
        with at(.36, 1.4 + k * 1.95, 0, 90): rack(1.9, 2.1, mat((.72, .72, .70), .45), 6, pal=p)
        with at(8.04, 3.3 + k * 1.95, 0, -90): rack(1.9, 2.1, mat((.72, .72, .70), .45), 6, pal=p)
        x = 1.0 + 2.15 * k; box(x, x + .95, 2.6, 2.63, 2.45, 2.75, mat((.08, .20, .42), .5)); box(x + .12, x + .8, 2.595, 2.6, 2.56, 2.64, mat((.8, .8, .78), .6)); [rod((x + q, 2.615, 2.75), (x + q, 2.615, H), .004, mat(BLACK)) for q in (.1, .85)]
    box(1.4, 7.0, D - 1.4, D - .9, 0, 1.1, mat((.72, .72, .70), .4)); box(1.4, 7.0, D - 1.45, D - .85, 1.1, 1.14, mat((.10, .26, .46), .3)); [box(1.4, 7.0, D - .34, D - .03, z - .02, z, mat((.72, .72, .70), .45)) for z in (.9, 1.3, 1.7, 2.1)]; [wares(1.45, 6.95, D - .3, z, .3, p, w=(.05, .12)) for z in (.9, 1.3, 1.7, 2.1)]
    box(2.4, 6.0, D - .12, D - .04, 2.55, 2.95, lamp((.62, .78, .92), 2)); till(5.6, .6, 1.8, .6, mat((.72, .72, .70), .4)); 
    for k in range(3):
        with at(.5 + k * 1.35, .3): rack(1.2, 1.0, mat((.72, .72, .70), .45), 2, .3, p)
   
    [troffer(x, yy, H, .6, 1.2, 17, COOL) for x in (1.0, 3.1, 5.3, 7.4) for yy in (1.3, 3.7, 6.1, 8.2)]; return W, D, H
def boutique():      # clothes on rails and folded on tables, two dress stands by the window
    W, D, H = 7.4, 7.6, 3.5; shell(W, D, H, paint((.70, .68, .63)), mat((.36, .25, .15), .4, 'planks'), mat((.66, .65, .62), .9), .12, wall2=mat((.30, .36, .34), .8)); C = [(.10, .11, .14), (.55, .50, .42), (.30, .06, .06), (.14, .20, .32), (.60, .58, .54), (.24, .27, .18), (.42, .30, .18), (.05, .05, .05), (.62, .42, .36)]; bl = mat((.05, .05, .055), .4)
    def rail(l, h=1.5):
        [rod((q, 0, 0), (q, 0, h), .014, bl) for q in (0, l)]; rod((0, 0, h), (l, 0, h), .014, bl); x = .08
        while x < l - .06:
            c = R.choice(C); m = mat(c, .95)
            for _ in range(R.randint(1, 4)):
                if x > l - .06: break
                b = R.uniform(.62, .95); t = R.uniform(-.02, .02); add([(x, -.21, h - .09), (x, .21, h - .09), (x + t, .23, h - b), (x + t, -.23, h - b), (x + .03, -.21, h - .09), (x + .03, .21, h - .09), (x + .04 + t, .23, h - b), (x + .04 + t, -.23, h - b)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7)], m); x += R.uniform(.045, .07)
    for y in (1.6, 3.5, 5.4):
        with at(.38, y, 0, 90): rail(1.6)
        with at(7.02, y, 0, 90): rail(1.6)
        [box(a, a + .34, y, y + 1.6, 1.95, 1.98, wood(OAK)) for a in (.02, 7.04)]
        for a in (.2, 7.2): [cbox(a, y + .25 + q * .36, 1.98, .26, .3, R.uniform(.1, .28), mat(R.choice(C), .95), .02) for q in range(4)]
    for x, y in ((2.6, 2.3), (4.7, 3.6)):
        with at(x, y): table(1.5, .85, .82, wood(OAK)); [[cbox(-.55 + i * .36, -.2 + j * .4, .82 + q * .035, .28, .32, .032, mat(R.choice(C), .95), .01) for q in range(R.randint(2, 6))] for i in range(4) for j in range(2)]
    for x, c in ((1.3, (.32, .07, .08)), (2.1, (.12, .16, .24)), (5.9, (.58, .52, .42))):      # dress stands: a trunk on a pole, no figure
        with at(x, .55): cyl(0, 0, 0, .02, .17, bl); cyl(0, 0, 0, .95, .014, bl); lathe([(.05, .86), (.21, .70), (.20, .95), (.15, 1.12), (.20, 1.32), (.19, 1.42), (.06, 1.52), (.05, 1.6), (0, 1.62)], mat(c, .95), 24); lathe([(.34, .42), (.21, .95)], mat(c, .95), 24)
    with at(3.0, D - 1.2): till(0, 0, 2.0, .6, wood(WALNUT))
    box(2.7, 5.3, D - .04, D - .02, 1.7, 2.5, mat((.55, .52, .45), .7)); [track(1, 6.4, y, H, 6) for y in (1.0, 3.0, 5.0, 6.6)]; with_mirror(5.7, 6.6, D - .03); return W, D, H
def with_mirror(x0, x1, y): box(x0 - .04, x1 + .04, y - .02, y, .2, 2.1, wood(OAK)); box(x0, x1, y - .025, y - .02, .24, 2.06, mat((.7, .72, .72), .03, None, 1))
def bookshop():
    W, D, H = 7.4, 8.4, 3.5; m = wood(OAK); shell(W, D, H, paint((.62, .57, .46)), mat((.30, .19, .11), .45, 'planks'), mat((.68, .66, .61), .9), .12)
    for k in range(7):
        with at(.33, .9 + k * 1.02, 0, 90): bookcase(1.0, 2.5, .3, m, 7)
        with at(7.07, 1.92 + k * 1.02, 0, -90): bookcase(1.0, 2.5, .3, m, 7)
    for k in range(5):
        with at(.7 + k * 1.02, D - .33): bookcase(1.0, 2.5, .3, m, 7)
    for x, y in ((2.2, 1.9), (4.8, 2.1), (2.4, 4.2), (4.9, 4.6)):
        with at(x, y):
            table(1.6, .95, .74, m)
            for i in range(6):
                for j in range(3): n = R.randint(1, 7); c = R.choice(BOOKS); [cbox(-.65 + i * .26, -.30 + j * .30, .74 + q * .03, .17, .24, .028, mat(c, .5)) for q in range(n)]
    for x in (2.9, 4.6):
        with at(x, 6.0): bookcase(1.2, 1.4, .3, m, 4)
    for k in range(9): x = .5 + k * .8; cbox(x, .32, .30, .2, .03, .28, mat(R.choice(BOOKS), .5)); cbox(x + .3, .42, .30, .2, .22, R.uniform(.04, .2), mat(R.choice(BOOKS), .5))
    box(.2, 7.2, .15, .62, 0, .30, m); till(5.9, 6.8, 1.0, .6); [pendant(x, y, 2.5, H, .20, SOFT, 75, (.10, .20, .16)) for x in (2.2, 4.9) for y in (1.9, 4.4, 6.6)]; [track(.9, 6.5, y, H, 5, SOFT, 90) for y in (1.2, 3.4, 5.8)]; return W, D, H
def wineshop():
    W, D, H = 7.4, 7.4, 3.5; m = wood(WALNUT); p = [(.03, .07, .025), (.03, .07, .025), (.05, .10, .03), (.10, .03, .02), (.42, .40, .22), (.50, .22, .16)]; shell(W, D, H, paint((.55, .47, .35)), mat((.34, .22, .13), .45, 'planks'), mat((.30, .25, .20), .9), .1)
    def wall(l):
        box(0, l, .28, .30, 0, 2.3, m)
        for k in range(6): z = .08 + k * .38; box(0, l, 0, .3, z - .03, z, m); bottles(.04, l - .04, .13, z, p)
        [box(q - .015, q + .015, 0, .3, 0, 2.3, m) for q in (0, l)]
    for k in range(3):
        with at(.32, 1.0 + k * 2.0, 0, 90): wall(1.98)
        with at(7.08, 2.98 + k * 2.0, 0, -90): wall(1.98)
        with at(.7 + k * 2.0, D - .32): wall(1.98)
    for x, y in ((2.5, 2.0), (4.9, 2.4), (3.6, 4.4)):
        for i in range(3): 
            z = [.0, .32, .0][i]; box(x - .75 + i * .5, x - .28 + i * .5, y, y + .5, 0, .62 + z * .6, wood(PINE)); [bottles(x - .73 + i * .5, x - .30 + i * .5, y + .12 + j * .16, .62 + z * .6, p, fill=.85) for j in range(3)]
    for k in range(5): x = .7 + k * 1.4; cbox(x, .45, 0, .5, .35, .34, wood(PINE)); bottles(x - .22, x + .22, .45, .34, p, step=.12)
    till(5.4, 5.3, 1.2, .6, m); [track(.7, 6.7, y, H, 6, SOFT, 110) for y in (.9, 2.6, 4.3, 6.2)]; [pendant(x, 5.6, 2.2, H, .15, SOFT, 50, (.3, .2, .08)) for x in (5.7, 6.3)]; return W, D, H
def bankhall():      # three machines in a lit wall, a carpet, desks behind
    W, D, H = 8.0, 7.0, 3.5; shell(W, D, H, paint((.70, .69, .66)), mat((.48, .47, .45), .25, 'tile', scale=.6), tiles((.72, .72, .70), .6), .1, wall2=mat((.18, .25, .36), .6)); g = mat((.32, .33, .35), .4)
    box(.3, 4.3, D - 1.3, D - .05, 0, 2.5, mat((.62, .62, .61), .5)); box(.3, 4.3, D - 1.33, D - 1.3, 2.05, 2.4, lamp((.35, .52, .80), 2.2))
    for k in range(3): x = .75 + k * 1.25; box(x, x + .85, D - 1.42, D - 1.3, .3, 1.95, g, .02); box(x + .12, x + .6, D - 1.43, D - 1.42, 1.25, 1.6, lamp((.45, .65, .85), 1.6)); box(x + .1, x + .75, D - 1.6, D - 1.42, .95, 1.0, metal()); box(x + .2, x + .5, D - 1.62, D - 1.45, 1.0, 1.02, mat(BLACK, .4))
    box(5.0, 7.7, D - .06, D - .03, .9, 2.4, mat((.40, .44, .46), .08))
    for x, y in ((5.6, 3.4), (5.6, 5.2)):
        with at(x, y): desk(1.5, .75, mat((.66, .65, .62), .4), leg=g); monitor(.5, .4, .74, 150)
        with at(x + .7, y + 1.1, 0, 180): taskchair()
        with at(x + .5, y - .5): taskchair((.12, .20, .32))
    rug(2.6, 5.0, .5, 3.6, (.12, .18, .28), (.20, .27, .38)); [troffer(x, y, H, .6, .6, 18, COOL) for x in (1.2, 3.2, 5.2, 7.0) for y in (1.0, 2.8, 4.6)]
    with at(.6, 1.0): plant(1.2)
    for k in range(3): x = 2.0 + k * 1.0; cyl(x, 4.4, 0, .98, .025, metal()); cyl(x, 4.4, 0, .02, .16, metal())
    box(2.0, 4.0, 4.395, 4.405, .86, .91, mat((.08, .12, .30), .6)); return W, D, H
def salon():      # a row of chairs before mirrors, a bench to wait on
    W, D, H = 7.4, 7.6, 3.5; shell(W, D, H, paint((.68, .67, .64)), mat((.40, .39, .37), .35, 'tile', scale=.4), mat((.62, .61, .59), .9), .1); k = mat((.05, .05, .052), .35); st = metal((.6, .6, .6), .25); glass = mat((.46, .49, .50), .08)
    for i in range(4):
        y = 1.3 + i * 1.45
        for s in (0, 1):
            x = .02 if s == 0 else W - .02; d = 1 if s == 0 else -1; a, b = sorted((x, x + d * .03)); box(a, b, y - .42, y + .42, .95, 2.15, glass); a, b = sorted((x + d * .03, x + d * .04)); [box(a, b, y + q - .02, y + q + .02, 1.0, 2.1, lamp(NEUT, 9)) for q in (-.46, .46)]; a, b = sorted((x, x + d * .34)); box(a, b, y - .5, y + .5, .78, .82, wood(OAK), .004)
            for _ in range(5): cyl(x + d * R.uniform(.08, .28), y + R.uniform(-.42, .42), .82, .82 + R.uniform(.08, .22), R.uniform(.02, .04), mat(R.choice(PACK), .4), 10)
            if s == 1 and i == 3: continue
            with at(x + d * 1.05, y, 0, -90 * d): cyl(0, 0, 0, .04, .30, st, 24); cyl(0, 0, .04, .42, .04, st); soft(-.27, .27, -.25, .27, .42, .56, k, .04); soft(-.26, .26, -.33, -.22, .56, 1.02, k, .04); [box(q - .03, q + .03, -.2, .2, .66, .71, k, .01) for q in (-.30, .30)]; box(-.18, .18, .42, .60, .16, .19, st)
    till(2.9, 1.1, 1.5, .55, mat((.70, .69, .66), .4)); box(2.6, 4.8, D - .4, D - .02, 0, .85, wood(WALNUT)); [box(2.6, 4.8, D - .26, D - .02, z, z + .03, wood(WALNUT)) for z in (1.3, 1.65, 2.0)]; [wares(2.65, 4.75, D - .22, z + .03, .28, [(.75, .74, .70), (.10, .10, .11), (.45, .30, .16), (.16, .34, .34)], w=(.05, .08), depth=.07) for z in (1.3, 1.65, 2.0)]
    door(5.6, D - .02, m=wood(WALNUT)); [lightline(x, .8, 6.6, H - .06, NEUT, 14, .07) for x in (1.3, 3.7, 6.1)]
    with at(.45, .5): plant(1.1)
    return W, D, H
SHOPS = {f.__name__: f for f in (quickmeal, bistro, diner, grocery, drugstore, boutique, bookshop, wineshop, bankhall, salon)}
