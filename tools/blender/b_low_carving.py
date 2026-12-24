"""Second set of carved parts for Low Memorial Library, drawn after the 4K films (October 2023, December 2021): candelabrum, urn, wreath, leaf bands, hood console,
door and its case, wall lamp and the cut inscriptions. Wall pieces have their back plane at y = 0, face -Y and sit on z = 0 unless noted. Used by b_low.py."""
from sculptlib import *
from mathutils import Vector
import ornaments as orn, bpy, mathutils, glyphs
from ornaments import lobe, spiral_relief, strip as leafstrip, leafring
LIME = "LIMESTONE"; UP = V(0, 0, 1); FONTF = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
def copies(o, places):
    """link copies of o: places [(rotation about z, location)]"""
    out = []
    for r, t in places: q = bpy.data.objects.new("c", o.data); bpy.context.scene.collection.objects.link(q); q.rotation_euler[2] = r; q.location = t; out.append(q)
    bpy.data.objects.remove(o); return out

# ---- column of the porch: 10.77 high, .62 / .565 in radius, on a round white base without a plinth --------------------------------------------------------
def column(l, H=10.77, r0=.62, r1=.565):
    import columns as col
    b = Build(); sh = mat(LIME, (247, 246, 251)); b.mat(mat("MARBLE", (238, 242, 255))); arc = lambda r, z, h, n: [(r - h * .5 + h * .5 * math.cos(a), z + h * .5 + h * .5 * math.sin(a)) for a in np.linspace(-PI / 2, PI / 2, n)]; n = (9, 5, 3)[l]
    b.lathe([(.0, 0), (.72, 0)] + arc(.805, .01, .175, n) + [(.725, .19), (.725, .205), (.690, .22), (.668, .25), (.675, .28), (.700, .292), (.700, .305)] + arc(.745, .305, .115, n) + [(.680, .425), (.680, .445), (.652, .455), (.632, .475), (r0, .50)], (64, 28, 12)[l])
    probe = Build(); probe.mat(sh); zc = H - col.ionic_capital(probe, r1, 0, 2); b.mat(sh); col.shaft(b, r0, r1, .50, zc + .13 * r1, True, l); b.mat(mat(LIME)); col.ionic_capital(b, r1, zc, l, (40, 14, 8), (40, 16, 8), .485)
    b.lathe([(r1 * .93, zc + .05 * r1), (r1 * .97, zc + .16 * r1), (r1 * .97, H - .06)], (32, 16, 8)[l]); return b.obj("low_column", 40)          # the core of the capital, else one looks through it

# ---- candelabrum: 3.3 m high, dish 1.13 across -------------------------------------------------------------------------------------------------
def figure(m, tris):
    """robed woman in low relief holding a torch and a serpent; back plane y = 0, feet at z = 0, .52 high"""
    G = Grid((-.20, -.075, -.02), (.20, .02, .56), .0045)
    G.ell((0, 0, .475), (.030, .040, .036), .006); G.ell((0, -.004, .505), (.034, .030, .016), .008); G.tube([(0, -.01, .44), (0, -.012, .41)], [.016, .020], .01); G.tube([(-.002, -.012, .39), (.0, -.018, .33), (.004, -.012, .27)], [.048, .042, .050], .015, sp=4, flat=((0, 1, 0), .6))
    for x0, x1, w in ((-.045, -.095, .020), (-.025, -.055, .022), (-.005, -.018, .024), (.018, .022, .024), (.038, .058, .020), (.050, .088, .016)): G.tube([(x0, -.018, .29), ((x0 + x1) / 2 - .006, -.030, .16), (x1, -.016, .0)], [w * .75, w, w], .006, sp=5)
    G.tube([(-.040, -.020, .385), (-.095, -.024, .345), (-.085, -.030, .285), (-.030, -.034, .270)], [.017, .017, .014, .010], .008, sp=5); G.tube([(.042, -.020, .385), (.090, -.026, .345), (.135, -.026, .385), (.160, -.020, .43)], [.017, .017, .013, .010], .008, sp=5)
    G.tube([(-.055, -.040, .265), (.02, -.046, .235), (.075, -.040, .20), (.060, -.036, .15), (.0, -.044, .145), (-.055, -.036, .19), (-.085, -.026, .15)], [.008, .012, .013, .013, .012, .010, .004], .006, sp=6)
    G.tube([(.150, -.018, .36), (.165, -.020, .47)], [.007, .012], .004); G.ell((.168, -.018, .495), (.017, .014, .028), .006); G.apply((-.14, -.03, -.02), (.14, .02, .012), .004, lambda P: np.maximum(np.maximum(np.abs(P[0]) - .125, np.abs(P[1]) - .022), np.abs(P[2] + .002) - .010)); return G.mesh("fig", m, tris)
def acanthus(b, n, prof, wid, ph, nu, wave, c=(110, 168, 150)):
    """big leaves whose edges are lobed: prof [(r,z)] root to tip, resampled along a smooth curve"""
    pr = spline(np.asarray(prof, float), wave[0]); t = np.linspace(0, 1, len(pr)); w = np.interp(t, np.linspace(0, 1, len(wid)), wid) * (1 - wave[1] * (.5 + .5 * np.cos(t * wave[2] * 2 * PI))); w[-1] = .02; leafring(b, n, pr, w, ph, .012, .022, .014, nu)
def candelabrum(l):
    s = (40, 22, 12)[l]; vg = mat("VERDIGRIS", (206, 200, 200)); md = mat("VERDIGRIS", (200, 196, 194)); dk = mat("VERDIGRIS", (112, 104, 100)); lt = mat("VERDIGRIS", (252, 244, 244)); b = Build(); b.mat(vg); nu = (5, 3, 3)[l]
    # pedestal: leafy foot, battered die, cove and carved cap; half width of the die .465 at the foot, .38 under the cap
    H = .465; foot = [(.135, 0), (.135, .045), (.115, .055), (.12, .075), (.10, .115), (.055, .150), (.03, .158), (.03, .172), (.0, .18)] if l < 2 else [(.135, 0), (.135, .05), (.0, .18)]
    b.rect(foot, H, H, top=False); b.rect([(.0, .18), (-.085, .86)], H, H, top=False); b.rect([(-.085, .86), (-.075, .868), (-.075, .885), (-.055, .892), (-.045, .93), (-.005, .965), (.0, .975), (.0, .985)] if l < 2 else [(-.085, .86), (0, .985)], H, H, top=False); b.rect([(.0, .985), (.012, .99), (.012, 1.0), (-.002, 1.005), (-.002, 1.10), (.022, 1.108), (.028, 1.13), (.0, 1.145), (-.16, 1.15)] if l < 2 else [(0, .985), (0, 1.10), (.025, 1.13), (-.16, 1.15)], H, H)
    out = []
    if l < 2:
        y = lambda z: -H + .085 * (z - .18) / .68; an = math.degrees(math.atan2(.085, .68))
        for i in range(4):
            b.at(rot((0, 0, 1), 90 * i)); b.mat(vg); fr = [(-.375, .235), (.375, .235), (.315, .80), (-.315, .80)]; P = []                 # frame of the panel
            for k in range(4):
                x, z = fr[k]; sx, sz = math.copysign(1, x), 1 if z > .5 else -1; P.append([(x + sx * dx, y(z + sz * dx) - d, z + sz * dx) for dx, d in ((.022, .001), (.018, .016), (.004, .018), (-.004, .006), (-.012, .012), (-.022, .001))])
            b.grid(A(P), cu=True)
            if l == 0:
                for sx in (1, -1):
                    for k in range(17): z = .21 + .62 * k / 16; b.ball((sx * (H - .012 - .085 * (z - .18) / .68), y(z) + .008, z), .0155, 6, 4)         # beads down the corners
                for k in range(9): x = (k - 4) * .118; lobe(b, (x, .062), 90, .088, .088, .030, 0, 4, -H - .112); lobe(b, (x + .059, .066), 90, .070, .050, .022, 0, 3, -H - .108)       # leaves of the foot
                for k in range(7):                                                                                                                        # palmettes and scrolls of the cap
                    x = (k - 3) * .118
                    for a in (90, 52, 128): lobe(b, (x, 1.012), a, .080 if a == 90 else .062, .030, .016, 0, 3, -H + .001)
                    for sx in (1, -1): spiral_relief(b, (x + sx * .038, 1.030), .020, 1.0, .011, .013, 7, 90, -sx, -H + .001, False)
            for sx in (1,):                                                                                                                               # rolled leaf at every corner of the cap
                c = V(H + .012, -H - .012, 1.055); o = unit(V(1, -1, 0)); orn.scroll(b, c + o * .012, o, UP, .066, .016, 1.25, .040, .010, (18, 9)[l], math.radians(80)); b.ball(c + V(-.035, .0, .028), (.05, .04, .036), 7, 4); b.ball(c + V(0, .035, .028), (.04, .05, .036), 7, 4); b.ball(c - o * .01 + UP * -.045, (.05, .05, .028), 7, 4)
        b.at(); f = figure(vg, [900, 160][l]); f = f if isinstance(f, list) else [f]
        for q in f: q.data.transform(mathutils.Matrix.Rotation(-math.atan2(.085, .68), 4, "X"))
        for q in f: out += copies(q, [(i * PI / 2, V(math.sin(i * PI / 2) * (H - .018), -math.cos(i * PI / 2) * (H - .018), .255)) for i in range(4)])
    # standard: leafed dome, torus, calyx, stem
    b.mat(vg); c = slice(None, None, (1, 1, 2)[l]); b.lathe([(.335, 1.145), (.335, 1.165), (.315, 1.175), (.285, 1.215), (.235, 1.245), (.215, 1.25)][c], s); b.lathe([(.205, 1.25), (.228, 1.262), (.232, 1.28), (.215, 1.295), (.195, 1.30), (.185, 1.315)], s); b.mat(md); b.lathe([(.185, 1.30), (.195, 1.37), (.215, 1.45), (.225, 1.50), (.16, 1.52), (.13, 1.55), (.125, 1.66), (.15, 1.74), (.17, 1.86), (.16, 1.90)][c], s)
    b.mat(dk); b.lathe([(.16, 1.90), (.13, 1.99), (.125, 2.05), (.16, 2.10), (.25, 2.155), (.345, 2.185)][c], s); b.mat(vg); b.lathe([(.345, 2.185), (.372, 2.19), (.380, 2.205), (.374, 2.225), (.345, 2.245), (.26, 2.25), (.20, 2.255)][c] if l < 2 else [(.345, 2.185), (.38, 2.205), (.345, 2.245), (.2, 2.255)], s)       # first collar
    b.mat(dk); b.lathe([(.20, 2.25), (.175, 2.29), (.18, 2.36), (.215, 2.44), (.28, 2.52), (.37, 2.565)][c], s); b.mat(vg); b.lathe([(.37, 2.565), (.405, 2.57), (.418, 2.59), (.410, 2.615), (.375, 2.64), (.32, 2.645)] if l < 2 else [(.37, 2.565), (.418, 2.59), (.375, 2.64), (.32, 2.645)], s)      # second collar
    # dish: thirty-six gadroons under a rolled rim
    ng = 36; g = [(.31, 2.645), (.375, 2.665), (.45, 2.71), (.505, 2.765), (.525, 2.80)]; b.mat(mat("VERDIGRIS", (156, 100, 86))); b.lathe(g if l < 2 else g[::2], (ng * 6, ng * 2, 14)[l], mod=(lambda a, r, z: r * (1 - .10 * (1 - np.sqrt(np.abs(np.cos(a * ng / 2)) + .02)) * smooth((z - 2.645) / .03))) if l == 0 else (lambda a, r, z: r * (1 - .05 * (np.cos(a * ng) < 0) * (z > 2.65))) if l == 1 else None)
    b.mat(vg); b.lathe([(.50, 2.80), (.535, 2.802), (.560, 2.815), (.568, 2.835), (.560, 2.855), (.535, 2.862), (.50, 2.85), (.42, 2.835), (.0, 2.83)] if l < 2 else [(.50, 2.80), (.565, 2.825), (.535, 2.862), (.0, 2.83)], s)
    if l < 2:
        b.mat(vg); f = lambda n: (n, max(6, n * 2 // 3))[l]
        for z, r, n in ((2.215, .376, 54), (2.60, .413, 60)):                                                                                              # cut eggs on the two collars
            if l == 0:
                for i in range(n): a = 2 * PI * i / n; b.ball((r * math.cos(a), r * math.sin(a), z), (.016, .016, .021), 5, 3)
        leafring(b, f(14), [(.24, 1.248), (.29, 1.222), (.335, 1.18), (.352, 1.155)], [.05, .10, .10, .02], 0, .008, .012, .010, nu if l else 5)                 # leaves lying on the dome
        b.mat(md); acanthus(b, 12, [(.185, 1.31), (.205, 1.40), (.250, 1.49), (.305, 1.535), (.335, 1.520), (.330, 1.495)], [.075, .10, .115, .09, .05, .015], 0, (5, 3)[l], ((3, 1)[l], 0, 0)); acanthus(b, 12, [(.180, 1.31), (.195, 1.41), (.222, 1.50), (.268, 1.555), (.29, 1.55)], [.07, .09, .09, .06, .015], .5, (5, 3)[l], ((3, 1)[l], 0, 0))        # calyx
        big = [(.15, 1.80), (.24, 1.868), (.36, 1.875), (.445, 1.80), (.470, 1.69), (.440, 1.585), (.385, 1.535), (.345, 1.545)]; b.mat(lt); acanthus(b, 8, big, [.10, .15, .19, .20, .19, .16, .11, .03], .5, nu, ((4, 2)[l], .10 * (l == 0), 6))      # the great drooping leaves ...
        pr = spline(A(big), 4); dr = np.gradient(pr, axis=0); dr /= np.linalg.norm(dr, axis=1, keepdims=True)
        for i in range(8):                                                                                                                                 # ... with leaflets fanning out on both sides
            a = 2 * PI * (i + .5) / 8; o = V(math.cos(a), math.sin(a), 0); sd = V(-o[1], o[0], 0)
            for j, (k, L) in enumerate(((5, .125), (8, .150), (11, .160), (14, .155), (17, .140), (20, .115), (23, .09))[::(1, 2)[l]]):
                r, z = pr[k]; T = o * dr[k][0] + UP * dr[k][1]; N = o * dr[k][1] - UP * dr[k][0]; N = N if N @ (o * (r - .25) + UP * (z - 1.70)) > 0 else -N
                for q in (1, -1): D = unit(T * .75 + sd * q); u = np.linspace(0, 1, (5, 3)[l]); leafstrip(b, [o * r + UP * z + sd * q * .035 + N * (.012 + .030 * math.sin(v * 2.2) - .035 * v * v) + D * L * v for v in u], np.repeat(N[None], len(u), 0), .078 * np.sin(np.clip(.25 + .75 * u, 0, 1) * PI) ** .7 + .003, .012, .010, .010, 3)
        b.mat(dk); b.lathe([(.14, 1.60), (.27, 1.62), (.30, 1.70), (.27, 1.80), (.14, 1.84)], s // 2)
        b.mat(vg); acanthus(b, 8, [(.13, 1.88), (.165, 1.955), (.225, 2.005), (.265, 1.985), (.262, 1.945)], [.09, .13, .14, .10, .02], 0, (5, 3)[l], ((3, 1)[l], 0, 0)); b.mat(md); acanthus(b, 8, [(.13, 1.88), (.155, 1.97), (.195, 2.035), (.225, 2.025)], [.08, .10, .09, .02], .5, (5, 3)[l], ((3, 1)[l], 0, 0))
        b.mat(vg)
        for z, r, n, k in ((2.165, .335, 8, 1.), (2.545, .355, 8, .9), (2.42, .235, 8, .7)):                                                               # drops that hang below the collars, leaves on their stems
            for i in range(n): a = 2 * PI * (i + .5 * (z < 2.3)) / n; o = V(math.cos(a), math.sin(a), 0); b.ball(o * r + UP * (z - .03 * k), (.036 * k, .036 * k, .042 * k), 7, 4); b.ball(o * r + UP * (z - .075 * k), (.018 * k, .018 * k, .022 * k), 6, 3)
        b.mat(dk); leafring(b, 8, [(.13, 2.04), (.18, 2.11), (.27, 2.165), (.33, 2.165), (.355, 2.13)], [.05, .10, .13, .09, .02], 0, .008, .01, .010, 3); leafring(b, 8, [(.18, 2.33), (.215, 2.44), (.285, 2.525), (.36, 2.555), (.395, 2.52)], [.05, .10, .13, .10, .02], .5, .008, .01, .010, 3)
    else: b.lathe([(.2, 1.35), (.32, 1.53), (.2, 1.52)], s); b.lathe([(.36, 1.54), (.46, 1.70), (.36, 1.86), (.16, 1.83)], s); b.lathe([(.13, 1.9), (.25, 1.99), (.14, 2.0)], s)
    # seven opal globes, six round the dish and a larger one raised in the middle
    # measured in December 2021 (216 s): the pedestal is as wide as the bulb of leaves, the dish a fifth wider
    wide = lambda z: np.interp(z, [1.15, 1.25, 2.62, 2.75], [.69, .80, .80, .92]); k = .69
    for q in range(len(b.P)): P = np.asarray(b.P[q], float); b.P[q] = P * np.stack([wide(P[..., 2]), wide(P[..., 2]), np.ones_like(P[..., 2])], -1)
    for q in out: q.data.transform(mathutils.Matrix.Diagonal((k, k, 1, 1))) if q.data.users == 1 or not q.data.get("slim") else None; q.data["slim"] = 1; q.location.x *= k; q.location.y *= k
    for i in range(7):
        a = PI / 6 + i * PI / 3; x, y, z, r = (.365 * math.cos(a), .365 * math.sin(a), 2.975, .104) if i < 6 else (0, 0, 3.165, .136); b.mat(dk)
        if l < 2: b.lathe([(r * .8, 2.835), (r * .5, 2.85), (r * .42, z - r * 1.10), (r * .66, z - r * .98), (r * .72, z - r * .84), (r * .62, z - r * .76)], (12, 7)[l], (x, y, 0))
        b.mat(mat("GLOBE")); b.ball((x, y, z), r, (20, 11, 7)[l], (12, 6, 4)[l], -.86 if l < 2 else -1)
    return out + [b.obj("cand", 45)]

# ---- terrace urn: one lion's head with a bronze handle, facing +X ---------------------------------------------------------------------------------
def lion(m, tris):
    """lion's head in the round, .50 high, looking along -Y with the chin at z = -.10; back plane y = 0"""
    G = Grid((-.31, -.33, -.30), (.31, .06, .30), .0065); G.ell((0, .0, .04), (.20, .12, .20), .02); G.ell((0, -.10, .05), (.125, .12, .15), .04); G.ell((0, -.175, .0), (.085, .09, .075), .04); G.tube([(0, -.17, .13), (0, -.225, .06), (0, -.265, .01)], [.045, .036, .040], .03); G.ell((0, -.285, .0), (.040, .020, .022), .008)
    for s in (1, -1):
        G.ell((s * .045, -.245, -.035), (.055, .050, .042), .014); G.tube([(s * .016, -.185, .135), (s * .060, -.190, .140), (s * .115, -.145, .110)], [.022, .030, .018], .016); G.ell((s * .064, -.200, .088), (.030, .030, .018), .010, cut=True); G.ell((s * .063, -.172, .086), .021, .002); G.ell((s * .10, -.135, .02), (.050, .05, .055), .03); G.ell((s * .017, -.297, -.006), (.009, .012, .008), .003, cut=True)
        G.ell((s * .165, -.075, .195), (.050, .035, .050), .012); G.ell((s * .165, -.105, .190), (.026, .020, .030), .008, cut=True)
        for k, (r0, r1, y, w, n) in enumerate([(.13, .26, -.035, .040, 8), (.11, .20, -.085, .036, 7)]):
            for i in range(n):
                a = math.radians((38 if k == 0 else 20) + (i + .3 * k) * (112 if k == 0 else 118) / n); d = V(s * math.sin(a), 0, math.cos(a)); dn = V(0, 0, -.075 * (i / n)); G.tube([d * r0 + V(0, y - .01, .05), d * lerp(r0, r1, .5) + V(0, y - .025, .05) + dn, d * lerp(r0, r1, .85) + V(0, y - .012, .05) + dn * 2, d * r1 + V(0, y + .012, .04) + dn * 3], [w * .7, w, w * .75, .010], .006, sp=4, flat=((0, 1, 0), .8))
    for i in range(7): x = (i - 3) * .042; G.tube([(x * .6, -.16, .17), (x, -.175 + abs(x) * .3, .215), (x * 1.25, -.12, .245)], [.020, .026, .014], .006, sp=4)
    G.ell((0, -.20, -.095), (.055, .10, .030), .010, cut=True); G.ell((0, -.13, -.13), (.05, .07, .022), .012); return G.mesh("lion", m, tris)
def urn(l):
    """2.06 high, 1.88 across the lip: gadrooned bowl, bell body, stone festoons with grapes, leafed collar on the foot, bronze handle rising from a lion's head"""
    st = mat(LIME); gr = mat("VERDIGRIS", (186, 184, 183)); dk = mat(LIME, (118, 96, 74)); so = mat(LIME, (120, 112, 104)); b = Build(); b.mat(st); seg = (56, 30, 14)[l]; ng = 28; c = slice(None, None, (1, 1, 2)[l])
    b.lathe([(.66, 0), (.67, .03), (.655, .075), (.60, .10), (.575, .115), (.55, .13), (.50, .165), (.40, .205), (.31, .25), (.265, .30), (.245, .335), (.270, .35), (.282, .375), (.270, .40), (.235, .412), (.228, .43), (.235, .48), (.265, .54), (.315, .575), (.352, .585), (.362, .605), (.350, .628), (.30, .645), (.262, .665), (.250, .69), (.262, .715), (.25, .725)][c], seg)
    g = [(.24, .72), (.38, .755), (.51, .83), (.60, .93), (.648, 1.04), (.655, 1.12), (.635, 1.18), (.60, 1.205)][c]; b.lathe(g, (ng * 5, ng * 2, 14)[l], mod=(lambda a, r, z: r * (1 - .075 * (1 - np.sqrt(np.abs(np.cos(a * ng / 2)) + .02)) * 1.3 * (z < 1.2) * smooth((z - .72) / .06))) if l == 0 else (lambda a, r, z: r * (1 - .035 * (np.cos(a * ng) < 0) * (z < 1.19) * (z > .74))) if l == 1 else None)
    b.lathe([(.60, 1.205), (.572, 1.212), (.560, 1.235), (.556, 1.30), (.556, 1.45), (.568, 1.60)][c], seg); b.lathe([(.568, 1.60), (.60, 1.74), (.66, 1.86)], seg); b.mat(so); b.lathe([(.66, 1.86), (.75, 1.945), (.845, 1.975)], seg); b.mat(st)
    lip = [(.84, 1.965), (.90, 1.965), (.945, 1.985), (.955, 2.015), (.935, 2.045), (.90, 2.06), (.84, 2.05), (.70, 1.93), (.60, 1.74)]; b.lathe(lip, (128, 48, 14)[l], mod=(lambda a, r, z: r * (1 + .022 * (np.sqrt(np.abs(np.cos(a * 24))) - .6) * (r > .86))) if l == 0 else None); b.mat(mat(LIME, (170, 166, 160))); b.lathe([(.60, 1.74), (.53, 1.55), (.50, 1.35), (.0, 1.30)], max(seg // 2, 10))
    if l < 2:
        b.mat(st); leafring(b, (10, 8)[l], [(.232, .425), (.245, .49), (.285, .555), (.335, .585), (.348, .570)], [.09, .13, .15, .12, .03], 0, .006, .012, .010, (5, 3)[l]); b.mat(so)
        for i in range((24, 0)[l]): a = 2 * PI * i / 24; b.ball((.272 * math.cos(a), .272 * math.sin(a), .375), (.024, .024, .026), 5, 3)
    out = [b.obj("urn", 40)]; gt, ht = ((700, 2200), (170, 420), (40, 70))[l]; o = orn.garland(dk, gt, 2 * PI / 8, .60, 1.80, .15); o = o[0] if isinstance(o, list) else o; out += copies(o, [(2 * PI * (i + .5) / 8, (0, 0, 0)) for i in range(8)])
    hd = lion(gr, ht); hd = hd[0] if isinstance(hd, list) else hd; hb = Build(); hb.mat(gr); k = (6, 3, 1)[l]; W = .285
    hb.tube(spline([(-.105, -.10, .20), (-.135, -.12, .31), (-W + .045, -.135, .455), (-W, -.14, .565), (-W + .06, -.14, .640), (-.10, -.14, .632), (0, -.14, .618), (.10, -.14, .632), (W - .06, -.14, .640), (W, -.14, .565), (W - .045, -.135, .455), (.135, -.12, .31), (.105, -.10, .20)], k), (.036, .036, .034)[l], (9, 6, 4)[l]); hh = hb.obj("hn", 60)
    if l < 2: kb = Build(); kb.mat(mat(LIME, (54, 48, 42))); kb.ball((0, -.03, -.17), (.13, .05, .17), 10, 6); hk = kb.obj("k", 50); out += copies(hk, [(PI / 2, (.60, 0, 1.12))])
    out += copies(hd, [(PI / 2, (.575, 0, 1.10))]) + copies(hh, [(PI / 2, (.525, 0, 1.10))]); bpy.context.view_layer.update(); return out

# ---- wreath on the frieze: a thick horseshoe of laurel, open at the top where a ribbon crosses; centre at the origin, .96 high -----------------------
def wreath(l):
    b = Build(); b.mat(mat(LIME)); rs = np.random.RandomState(4); R, Z = .33, .39; q = math.radians(38); n = (11, 8, 0)[l]; path = lambda t: V(R * math.sin(t), 0, -Z * math.cos(t))                     # t = 0 at the bottom
    m = (22, 14, 9)[l]; t = np.linspace(-(PI - q), PI - q, m + 1); P = A([path(a) + V(0, -.035, 0) for a in t]); b.tube(P, .055 if l < 2 else .085, (8, 5, 5)[l], True)
    for s in (1, -1):
        for i in range(n):
            a = (i + .15) / n * (PI - q) * .97; c = path(s * a); T = unit(path(s * (a + .02)) - path(s * (a - .02))); N = V(c[0], 0, c[2]); N = unit(N - T * (N @ T))
            for off, tl, h, L in ((.062, 24, .030, .165), (-.055, -24, .030, .15), (.0, 0, .075, .17)):
                d = unit(T * math.cos(math.radians(tl)) + N * math.sin(math.radians(tl))); u = np.linspace(0, 1, (5, 3)[l]); L *= rs.uniform(.92, 1.08); base = c + N * off * .75; pts = [base + d * L * v + V(0, -h - .030 * math.sin(v * 2.4), 0) for v in u]
                leafstrip(b, pts, np.repeat(V(0, -1, 0)[None], len(u), 0), .092 * np.sin(np.clip(.22 + .78 * u, 0, 1) * PI) ** .7 + .002, .014, .006, .012, 3)
    if l < 2:
        orn.rosette_ = None; [lobe(b, (.02 * math.cos(math.radians(a)), -Z + .02 * math.sin(math.radians(a))), a, .075, .05, .035, 0, 3, -.085) for a in range(0, 360, 60)]; b.ball((0, -.11, -Z), (.022, .02, .022), 7, 4)
        for s in (1, -1):                                                                                                                                 # ribbon tied across the gap, its ends fluttering
            e = path(s * (PI - q)); p = spline([V(s * .02, -.06, .335), V(s * .09, -.085, .375), V(s * .16, -.06, .335), e + V(s * .02, -.09, .03), e + V(s * .085, -.05, -.01)], (5, 3)[l]); leafstrip(b, p, np.repeat(V(0, -1, 0)[None], len(p), 0), .055 + .012 * np.sin(np.arange(len(p))), .010, .004, .0, 3)
    return b.obj("wreath", 45)

# ---- leaf bands ---------------------------------------------------------------------------------------------------------------------------------------
def leafband(u, v, p=.1667, h=.034):
    """acanthus tips standing over a row of small eggs (crown of the architrave)"""
    q = ((u / p) % 1 - .5) * 2; k = np.clip((v - .30) / .70, 0, 1); lob = .5 + .5 * np.cos(k * 5 * PI); w = (.62 + .30 * np.sin(k * PI)) * (1 - .22 * lob) * np.clip((1 - k) / .12, 0, 1) ** .5; e = np.clip(1 - (np.abs(q) / np.maximum(w, .02)) ** 2.4, 0, 1) ** .6 * (1 - .45 * np.exp(-(q / .10) ** 2)) * (1 - .35 * np.clip(np.cos((np.abs(q) * 2.2 + k * 3.2) * 2 * PI), 0, 1))
    q2 = ((u / (p / 2)) % 1 - .5) * 2; egg = np.sqrt(np.clip(1 - (q2 / .72) ** 2 - ((v - .14) / .12) ** 2, 0, None)); return h * np.where(v < .28, egg * .8 - .55, e * (.55 + .65 * k) - .62) * (v > .01)
def bedband(u, v, p=.25, h=.040):
    """tall pointed leaves, each with a smaller leaf and an eye inside, small darts between (bed of the great cornice)"""
    q = np.abs(((u / p) % 1 - .5) * 2); e = 1 - np.sqrt((q / .93) ** 2 + (np.clip(v - .10, 0, None) / .86) ** 2.6); g = lambda c, w: np.exp(-((e - c) / w) ** 2); f = 1.0 * g(.13, .11) + .95 * g(.50, .13) + 1.0 * np.clip((e - .74) / .10, 0, 1) - .9 * np.exp(-(q / .05) ** 2 - ((v - .20) / .06) ** 2)
    d = np.clip(1 - ((1 - q) / np.maximum(.42 * np.clip(v - .2, 0, 1), .01)) ** 2, 0, 1) ** .5 * (e < 0); return h * (np.maximum(f * (e > -.12), .85 * d) - .70) * (v > .01) * (v < .99)

# ---- hood console: 1.55 high, .30 wide; origin at the foot of the leaf drop, wall plane y = 0 ----------------------------------------------------------------
def console(l, w=.30, foliage=False):
    b = Build(); b.mat(mat(LIME)); n = (16, 8, 4)[l]; c1, r1, c2, r2 = V(-.245, 1.245), .185, V(-.150, .375), .095
    f = [(-.02, 1.50), (-.30, 1.50), (-.335, 1.44)] if False else [(.0, 1.46), (-.20, 1.46)]; f += [(c1[0] - r1 * math.sin(a), c1[1] + r1 * math.cos(a) + .03 * (1 - a / PI)) for a in np.linspace(.15, 2.25, n)]                # over the top and round the great roll
    e = f[-1]; s = (c2[0] - r2 * .55, c2[1] + r2 * 1.15); k = max(3, n // 2)
    for t in np.linspace(0, 1, k + 2)[1:-1]: f.append((lerp(e[0], s[0], t) + .072 * math.sin(t * PI) * (1.15 - .5 * t), lerp(e[1], s[1], t)))
    f += [(c2[0] - r2 * math.sin(a), c2[1] + r2 * math.cos(a)) for a in np.linspace(.55, PI * 1.15, n)]; f.append((0, c2[1] - r2 * 1.0)); P = A(f); d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nr = np.stack([d[:, 1], -d[:, 0]], 1); nr *= np.where((nr @ V(-1, 0))[:, None] < -.2, -1, 1); hw = w / 2
    tap = lambda z: 1 - .16 * np.clip((1.46 - z) / 1.2, 0, 1); us = [(-1, 0), (-.90, .012), (-.80, .0)] + [(-.8 + 1.6 * (i + q) / 3, -.030 * math.sin(q * PI)) for i in range(3) for q in ((.12, .5, .88) if l == 0 else (.5,))] + [(.80, .0), (.90, .012), (1, 0)] if l < 2 else [(-1, 0), (1, 0)]
    R = A([[(x * hw * tap(p[1]), p[0] + q[0] * o, p[1] + q[1] * o) for x, o in us] for p, q in zip(P, nr)]); b.grid(R)
    for x in (-1, 1): b.ngon([(x * hw * tap(z), y, z) for y, z in P], flip=x > 0)
    b.box((-hw - .035, -.44, 1.455), (hw + .035, .0, 1.55), "b"); b.box((-hw - .018, -.42, 1.425), (hw + .018, .0, 1.456), "b")
    if l < 2:
        for sx in (-1, 1):
            for c, r, tn, g in ((c1, r1, 1.7, 1), (c2, r2, 1.3, 1)): b.at(A([[0, -sx * 1., 0], [1, 0, 0], [0, 0, 1.]]), (sx * hw * tap(c[1]), c[0], c[1])); spiral_relief(b, (0, 0), r * .92, tn, r * .26, .024, (22, 11)[l], 80, 1, .004, l == 0)
            b.at(A([[0, -sx * 1., 0], [1, 0, 0], [0, 0, 1.]]), (sx * hw * .92, 0, 0))
            for y, z, a, L in ((-.12, 1.02, 250, .30), (-.10, .95, 100, .17), (-.14, .74, 265, .22), (-.07, .62, 95, .15)): lobe(b, (y, z), a, L, .07, .022, 12, (5, 3)[l], .004)
        b.at(); m = (5, 3)[l]                                                                                                                                    # acanthus drop below the lower roll
        for x, L, a in ((0, .34, 0), (.055, .27, 12), (-.055, .27, -12), (.095, .19, 26), (-.095, .19, -26)): t = np.linspace(0, 1, m); leafstrip(b, [V(x * .8 + math.sin(math.radians(a)) * L * q, -.055 - .045 * math.sin(q * PI) - .02 * (a == 0), .325 - L * q) for q in t], np.repeat(V(0, -1, 0)[None], m, 0), .085 * np.sin(np.clip(.25 + .75 * t, 0, 1) * PI) ** .7 + .002, .016, .006, .012, 3)
        b.box((-.10, -.045, .06), (.10, 0, .30), "b")
        if foliage:
            for i in range(6): z = 1.16 - .125 * i; y = np.interp(z, P[::-1, 1], P[::-1, 0]) if False else -.40 + .27 * (1.16 - z) / .75; [lobe(b, (s * .015, z), 90 - s * 62, .125, .08, .035, 0, 3, y - .004) for s in (1, -1)]
    else: b.extrude([(-.10, .30), (0, 0), (.10, .30)], -.09, 0)
    return b.obj("co", 42)

def worn(w):      # brass rubbed bright (1) down to its brown coat (0); the same scale as src/doorware.h
    return mat("BRONZE", (255, 255, int(120 * (1 - min(1, max(0, w))) + .5)))
def grip(b, pts, r, n, f):      # a tube whose polish changes along it: f(point) in 0..1
    if n > 6: pts = [tuple(lerp(x, y, i / 4) for x, y in zip(p, q)) for p, q in zip(pts, pts[1:]) for i in range(4)] + [tuple(pts[-1])]      # short steps, so that the wear has no seams
    for p, q in zip(pts, pts[1:]): b.mat(worn(f([(x + y) / 2 for x, y in zip(p, q)]))); b.tube([p, q], r, n)
# ---- door: origin in the middle of the threshold, opening 2.8 x 6.5, glass plane y = 0 ------------------------------------------------------------------------
def door(l):
    """tall leaves painted dark grey, each with a moulded panel, a square window and a small panel under it; below the transom a pair of glazed bronze doors"""
    pt = mat("PAINT", (57, 54, 54)); lt = mat("PAINT", (52, 49, 50)); br = mat("BRONZE", (120, 104, 84)); b = Build(); b.mat(pt); W, H, zt = 1.40, 6.50, 2.66
    for s in (1, -1): x0, x1 = (W - .11, W) if s > 0 else (-W, -W + .11); b.box((x0, -.13, 0), (x1, .10, H), "bd")
    b.box((-W, -.13, H - .11), (W, .10, H), "b"); b.box((-W, -.17, zt), (W, .10, zt + .10)); b.box((-W, -.12, zt + .10), (W, .10, zt + .24))
    def panel(x0, x1, z0, z1, y, d, w=.05):
        if l == 2: return
        b.grid(A([[(x0 + sx * q * (1 if sx else 1), y - e, z0 + q) if False else (lerp(x0 + q, x1 - q, i), y - e, lerp(z0 + q, z1 - q, j)) for q, e in ((0, 0), (w * .25, d), (w * .7, d), (w, -.010))] for i, j, sx in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))]), cu=True)
    z0, z1 = zt + .24, H - .11
    for s in (1, -1):
        a, c = (.012, W - .11) if s > 0 else (-W + .11, -.012); b.mat(pt); wx0, wx1, wz0, wz1 = (a + c) / 2 - .27, (a + c) / 2 + .27, z0 + 1.10, z0 + 2.22
        for q in ((a, wx0, z0, z1), (wx1, c, z0, z1), (wx0, wx1, z0, wz0), (wx0, wx1, wz1, z1)): b.box((q[0], -.05, q[2]), (q[1], .05, q[3]), "b")
        b.mat(lt); panel(wx0 - .16, wx1 + .16, wz0 - .16, wz1 + .16, -.05, .022, .07); panel(wx0 - .03, wx1 + .03, wz0 - .03, wz1 + .03, -.05, .016, .035); panel(a + .16, c - .16, z0 + .12, z0 + .72, -.05, .02, .06); panel(a + .16, c - .16, wz1 + .34, z1 - .12, -.05, .02, .06)
        b.mat(mat("DARK")); b.ngon([(wx0, .02, wz0), (wx1, .02, wz0), (wx1, .02, wz1), (wx0, .02, wz1)])
        b.mat(br)                                                                                                                                                  # bronze doors
        for x0, x1 in ((a, a + .10), (c - .10, c)): b.box((x0, -.02, 0), (x1, .06, zt), "b")
        b.box((a, -.02, 0), (c, .06, .24), "b"); b.box((a, -.02, zt - .12), (c, .06, zt), "b"); b.box((a, -.015, 1.00), (c, .05, 1.07), "b"); x = a + (.05 if s > 0 else c - a - .05)
        if l == 0:                                                                                                                                                # pull, bright in the grip; kick plate and hinges
            grip(b, [(x, -.02, .92), (x, -.050, .922), (x, -.068, .932), (x, -.075, .955)] + [(x, -.077, z) for z in (1.0, 1.05, 1.1, 1.17, 1.24, 1.29)] + [(x, -.075, 1.315), (x, -.068, 1.338), (x, -.050, 1.348), (x, -.02, 1.35)], .013, 12, lambda p: .08 + .92 * math.exp(-((p[2] - 1.145) / .13) ** 4))
            b.mat(worn(.30)); [b.tube([(x, -.02, z), (x, -.026, z)], .024, 16) for z in (.92, 1.35)]
            n = 9
            for i in range(n): u = (i + .5) / n; w = u if s < 0 else 1 - u; b.mat(worn(.18 + .34 * w)); xx0, xx1 = lerp(a + .012, c - .012, i / n), lerp(a + .012, c - .012, (i + 1) / n); b.box((xx0, -.0225, .012), (xx1, -.02, .225), "b")
            b.mat(worn(.10)); hx = c - .004 if s > 0 else a + .004
            for z in (.30, 1.32, 2.28): [b.tube([(hx, -.027, z + .024 * k), (hx, -.027, z + .0225 + .024 * k)], .010, 10) for k in range(5)]; [b.ball((hx, -.027, z + e), .0095, 8, 5) for e in (-.008, .128)]
        b.mat(mat("GLASS")); b.ngon([(a + .1, .03, .24), (c - .1, .03, .24), (c - .1, .03, zt - .12), (a + .1, .03, zt - .12)])
    return b.obj("door", 30)
def doorcase(l):
    """pale marble architrave with rosettes and a bead, plain frieze, dentils and a hood carried by foliage consoles. Same origin as the door, wall plane y = 0"""
    b = Build(); b.mat(mat(LIME)); W, H = 1.40, 6.50; pr = [(0, .30), (0, -.05), (.03, -.075), (.05, -.075), (.07, -.055), (.095, -.055), (.10, -.045), (.335, -.045), (.345, -.075), (.375, -.085), (.385, -.12), (.44, -.15), (.455, -.15), (.455, 0)] if l < 2 else [(0, .1), (0, -.06), (.34, -.05), (.455, -.15), (.455, 0)]
    for s in (1, -1): b.grid(A([[(s * (W + d), y, 0), (s * (W + d), y, H + d)] for d, y in pr]), flip=s < 0)
    b.grid(A([[(-(W + d), y, H + d), (W + d, y, H + d)] for d, y in pr]), flip=True)
    if l < 2:
        import b_low
        ro = lambda x, z: b_low.rosette(b, (x, z), .092, .030, (9, 6)[l], -.046, l)
        for x in (-1.54, -.77, 0, .77, 1.54): ro(x, H + .21)
        for s in (1, -1): [ro(s * (W + .21), .62 + i * .84) for i in range(7)]
        if l == 0:
            for s in (1, -1):
                for i in range(84): b.ball((s * (W + .325), -.046, .06 + i * .0792), (.013, .013, .016), 5, 2, 0.)
            for i in range(38): b.ball(((i - 18.5) * .0792, -.046, H + .325), (.016, .013, .013), 5, 2, 0.)
    for s in (1, -1): b.box((s * 2.02 - .15, -.06, 0), (s * 2.02 + .15, 0, H + .62), "b")
    b.box((-2.17, -.05, H + .46), (2.17, 0, H + 1.10), "b"); h0 = H + 1.06
    hood = [(.0, 0), (.03, .01), (.05, .06), (.07, .075), (.09, .075), (.09, .245), (.12, .25), (.15, .29), (.22, .325), (.235, .335), (.40, .345), (.40, .52), (.42, .535), (.45, .56), (.50, .645), (.52, .66), (.52, .70), (.0, .74)] if l < 2 else [(0, 0), (.09, .075), (.09, .245), (.23, .335), (.40, .345), (.40, .52), (.52, .66), (.52, .70), (0, .74)]
    b.grid(A([[(-2.17 - o, 0, h0 + z), (-2.17 - o, -.05 - o, h0 + z), (2.17 + o, -.05 - o, h0 + z), (2.17 + o, 0, h0 + z)] for o, z in hood]).transpose(1, 0, 2))
    if l < 2: n = 40; [b.box((lerp(-2.2, 2.2, (i + .5) / n) - .034, -.205, h0 + .085), (lerp(-2.2, 2.2, (i + .5) / n) + .034, -.13, h0 + .235), "b") for i in range(n)]
    out = [b.obj("dc", 35)]
    for s in (1, -1): o = console(l, .27, True); o.data.transform(mathutils.Matrix.Diagonal((1, .92, 1.24, 1))); o.location = (s * 2.02, -.05, h0 + .33 - 1.55 * 1.24); out.append(o)
    bpy.context.view_layer.update(); return out
def cresting(l):
    """stone scrolls and palmette that stand on the hood; origin in the middle of the hood's top, 4.3 long"""
    b = Build(); b.mat(mat(LIME)); top = [(2.10, .05), (1.95, .16), (1.72, .24), (1.45, .24), (1.28, .34), (1.05, .38), (.80, .33), (.62, .46), (.36, .56), (.16, .50), (.0, .56)]; pts = [(-2.15, 0), (2.15, 0)] + top + [(-x, z) for x, z in top[-2::-1]]; b.extrude(pts, -.02, .12)
    if l < 2:
        for s in (1, -1):
            for x, z, r, g, ph in ((.34, .28, .25, 1, 90), (.98, .20, .18, 1, 90), (1.55, .13, .115, 1, 90)): spiral_relief(b, (s * x, z), r, 1.8 if l == 0 else 1.2, r * .30, .055, (24, 11)[l], 90 + 60 * s, -s * g, -.02, l == 0)
            for p in ([(.40, .05), (.62, .10), (.80, .30), (1.0, .36)], [(1.06, .04), (1.24, .07), (1.40, .20), (1.58, .235)], [(1.60, .03), (1.80, .06), (1.95, .14), (2.10, .06)]): b.tube(spline([(s * x, -.045, z) for x, z in p], (5, 3)[l]), .028, (6, 4)[l], False)
            for x, z, a, L in ((.68, .33, 50, .16), (.66, .10, -30, .15), (1.27, .24, 50, .13), (1.30, .07, -30, .12), (1.80, .14, 40, .12)): lobe(b, (s * x, z), a if s > 0 else 180 - a, L, .08, .04, 20 * s, 4, -.02)
        for i in range(9): t = (i - 4) * 21; lobe(b, (.05 * math.sin(math.radians(t)), .47), 90 - t, .36 - .045 * abs(i - 4), .085, .045, -t * .15, (5, 3)[l], -.02)
        b.extrude([(-.20, .44), (.20, .44), (.21, .60), (.10, .74), (0, .80), (-.10, .74), (-.21, .60)], -.01, .08)
    else: b.extrude([(-.2, .44), (.2, .44), (0, .8)], -.03, .08)
    return b.obj("cr", 40)
def sconce(l):
    """bronze S-scroll bracket with an opal globe; origin on the wall at the foot of the bracket"""
    dk = mat("BRONZE", (64, 74, 66)); b = Build(); b.mat(dk); k = (5, 3, 1)[l]; s = (9, 6, 4)[l]; b.extrude([(-.055, .02), (0, -.05), (.055, .02), (.09, .14), (.055, .30), (.07, .40), (0, .50), (-.07, .40), (-.055, .30), (-.09, .14)], -.035, 0)
    b.tube(spline([(0, -.03, .10), (0, -.13, .02), (0, -.25, .06), (0, -.28, .20), (0, -.27, .33), (0, -.34, .46), (0, -.46, .50), (0, -.50, .60)], k), np.interp(np.linspace(0, 1, 7 * k + 1), (0, .3, .6, 1), (.026, .042, .038, .026)), s)
    if l < 2:
        for c, r, g, ph in (((-.15, .13), .10, 1, 0), ((-.37, .37), .085, -1, 180)):
            t = np.linspace(0, 1, (16, 8)[l]); q = r * (1 - t) ** .8 + r * .12; a = math.radians(ph) + g * t * 1.4 * 2 * PI; b.tube(np.stack([0 * t, c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1), .022 * (1 - .4 * t), (6, 4)[l])
        for y, z, d, L in ((-.30, .28, V(0, -.8, .5), .17), (-.27, .16, V(0, -.9, -.3), .15), (-.20, .03, V(0, -.4, -.9), .13), (-.40, .52, V(0, .3, .95), .13)):
            for x in (-.03, .03): u = np.linspace(0, 1, 4); d1 = unit(d + V(x * 9, 0, 0)); leafstrip(b, [V(x, y, z) + d1 * L * q + UP * -.03 * q * q for q in u], np.repeat(unit(np.cross(d1, V(1, 0, 0)))[None], 4, 0), .06 * np.sin(np.clip(.25 + .75 * u, 0, 1) * PI) + .003, .008, .006, .006, 3)
    b.lathe([(.028, .58), (.05, .61), (.11, .635), (.155, .66), (.165, .68), (.15, .70), (.11, .72)] if l < 2 else [(.03, .58), (.16, .67), (.11, .72)], (16, 9, 6)[l], (0, -.50, 0)); b.mat(mat("GLOBE")); b.ball((0, -.50, .895), .205, (20, 12, 8)[l], (12, 7, 4)[l], -.86); return b.obj("sc", 45)

# ---- inscriptions: V-cut letters read as darker shapes, so only their faces are kept ------------------------------------------------------------------------------
def text(lines, res, dot=.16, thin=0.):
    res = max(1, res)
    """lines [(string, cap height, total width, height above the origin)] centred on x = 0; '·' becomes a small triangle, a space a gap"""
    b = Build(); b.mat(mat(LIME)); hv = glyphs.text_mesh("H", FONTF, 1., 3)[0][:, 1]; ch = hv.max() - hv.min()
    for s, cap, wide, zc in lines:
        P, T, x, n = [], [], 0., 0
        for w in s.replace("·", " · ").split():
            if w == "·": d = dot; v = np.array([(x, ch * .5 - d * .5), (x + d, ch * .5 - d * .1), (x + d * .15, ch * .5 + d * .55)]); t = np.array([[0, 1, 2]]); adv = d + .17
            else: v, t, _ = glyphs.text_mesh(w, FONTF, 1.04, res); lo = v[:, 0].min(); v = v - [lo - x, 0]; adv = v[:, 0].max() - x + .17
            P.append(v); T.append(t + n); n += len(v); x += adv
        P = np.concatenate(P); T = np.concatenate(T); lo, hi = P[:, 0].min(), P[:, 0].max(); X = (P[:, 0] - (lo + hi) / 2) * wide / (hi - lo); Z = P[:, 1] / ch * cap - cap / 2 + zc; k = b.verts(np.stack([X, 0 * X, Z], 1))
        for t in T: b.face(*[k + i for i in t])
    return b.obj("txt", 30)

# ---- every shell of a model turned to face the eye: a shell is a set of faces wound alike; rays from both of its sides tell which one is seen --------------------
def outward(objs, wall=True):
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in objs:
        k = len(V); mw = o.matrix_world if o.parent else o.matrix_basis; V += [mw @ v.co for v in o.data.vertices]; F += [[k + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(V, F); dirs = [Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) for b in (-.9, -.3, .3, .9) for a in np.arange(12) * PI / 6 + .13]
    if wall: dirs = [d for d in dirs if d.y < .12]                                   # what hangs on a wall is never seen from inside it
    seen, turned = set(), 0
    for o in objs:
        if o.data.name in seen: continue
        seen.add(o.data.name); me = o.data; mw = o.matrix_world if o.parent else o.matrix_basis; R = mw.to_3x3(); key = [tuple(round(c, 5) for c in v.co) for v in me.vertices]; ed = {}
        for q in me.polygons:
            w = [key[i] for i in q.vertices]
            for a, b in zip(w, w[1:] + w[:1]):
                if a != b: ed.setdefault((a, b), []).append(q.index)
        up = list(range(len(me.polygons)))
        def root(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for (a, b), l in ed.items():
            for i in l:
                for j in ed.get((b, a), ()): up[root(i)] = root(j)
        G = {}; me.calc_loop_triangles(); mid = {}                                       # the middle of a hollow polygon may lie outside it: take its largest triangle
        for t in me.loop_triangles:
            if t.area > mid.get(t.polygon_index, (0, 0))[0]: mid[t.polygon_index] = (t.area, t.center.copy())
        for q in me.polygons:
            if q.area > 1e-9: G.setdefault(root(q.index), []).append(q)
        for g in G.values():
            f = b = 0
            for q in sorted(g, key=lambda q: -q.area)[::max(1, len(g) // 60)][:80]:
                c = mw @ (mid[q.index][1] if q.index in mid else q.center); n = (R @ q.normal).normalized()
                for d in dirs:
                    s = d.dot(n)
                    if abs(s) < .15: continue
                    if tree.ray_cast(c + n * (2e-4 if s > 0 else -2e-4), d)[0] is None:
                        if s > 0: f += q.area
                        else: b += q.area
            if b > f * 1.15:
                for q in g: q.flip()
                turned += len(g)
        me.update()
    print("turned", turned, "of", len(F), "faces")
