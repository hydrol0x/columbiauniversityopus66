"""The wings of five butterflies that fly over the beds of the campus from May to September, drawn here from what field guides say of outline, size and marks; nothing is cut out of a photograph.
python3 tools/birds/wings.py -> assets/birds/wings.png: a column for each kind (cabbage white, monarch, tiger swallowtail, red admiral, painted lady), above the upper side, below the underside of the right pair of wings, spread as a
collector spreads them. x: from the body to 1.06 times the half span; y: from .47 half spans before the root of the wings backwards, 1.6 in all. src/aloft.cpp has the sizes."""
import os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
N, SS = 256, 3; M = N * SS; Y0 = -.47
yy, xx = np.mgrid[0:M, 0:M]; X = (xx + .5) / M * 1.06; Y = (yy + .5) / M * 1.6 + Y0; g = np.random.default_rng(7)
def spline(p, n=14):
    p = np.array(p, float); o = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def px(p): return [((x / 1.06) * M, (y - Y0) / 1.6 * M) for x, y in p]
def area(p, smooth=True):
    im = Image.new('L', (M, M)); ImageDraw.Draw(im).polygon(px(spline(p) if smooth else p), fill=255); return np.asarray(im) > 0
def line(m, a, b, w, bend=0):
    a, b = np.array(a, float), np.array(b, float); q = (a + b) / 2 + bend * np.array([-(b - a)[1], (b - a)[0]]); t = np.linspace(0, 1, 24)[:, None]; pts = (1 - t) ** 2 * a + 2 * t * (1 - t) * q + t * t * b
    im = Image.new('L', (M, M)); ImageDraw.Draw(im).line(px(pts), fill=255, width=max(1, int(w / 1.6 * M))); return m | (np.asarray(im) > 0)
def dot(c, r, e=1.): return ((X - c[0]) ** 2 + ((Y - c[1]) * e) ** 2) < r * r
def noise(s): return nd.zoom(g.random((max(2, M // s) + 2,) * 2), s, order=1)[:M, :M]
def inside(m): return nd.distance_transform_edt(m) / M * 1.6      # how far from the edge, in half spans
def rows(m, d, lo, hi, n, seed=0):      # marks along the outer edge
    pass
FORE = [(0, .02), (.30, -.20), (.70, -.34), (.95, -.36), (1.0, -.28), (.93, -.06), (.84, .16), (.74, .24), (.40, .20), (0, .16)]
HIND = [(0, .10), (.35, .12), (.62, .20), (.72, .38), (.66, .60), (.48, .74), (.28, .74), (.12, .62), (.02, .40)]
def veins(root, ends, w, bends=None):
    m = np.zeros((M, M), bool)
    for k, e in enumerate(ends): m = line(m, root, e, w, bends[k] if bends else 0)
    return m
FV = [((0, .06), (.97, -.33), .10), ((.40, -.12), (.99, -.24), .04), ((.42, -.08), (.96, -.12), 0), ((.44, -.03), (.91, 0), 0), ((.40, .03), (.87, .12), 0), ((.30, .07), (.77, .22), -.03), ((0, .10), (.55, .21), -.05), ((.40, -.12), (.44, .03), .1)]
HV = [((0, .14), (.62, .20), .08), ((.25, .26), (.71, .34), 0), ((.28, .30), (.70, .50), 0), ((.28, .34), (.60, .66), 0), ((.24, .36), (.44, .74), 0), ((.05, .24), (.26, .73), -.06), ((0, .18), (.28, .33), -.05), ((.25, .26), (.28, .36), .1)]
def lines(L, w):
    m = np.zeros((M, M), bool)
    for a, b, k in L: m = line(m, a, b, w, k)
    return m
def paint(rgb, m, c, soft=.006):
    a = nd.gaussian_filter(m.astype(np.float32), soft / 1.6 * M)[..., None] if soft else m[..., None].astype(np.float32); return rgb * (1 - a) + np.array(c, float) * a
def white(under):
    f = area([(x, y) for x, y in FORE]); h = area(HIND); c = np.ones((M, M, 3)) * (.93, .93, .88); c = paint(c, (X < .30) & (noise(5) > .45 + X * 1.6), (.62, .63, .60), .01)
    if not under: c = paint(c, f & (X * .8 - Y * .75 > .915 + .05 * noise(40)), (.16, .16, .17), .02); c = paint(c, dot((.63, -.05), .052), (.13, .13, .14), .008); c = paint(c, dot((.60, .13), .046), (.15, .15, .16), .008); c = paint(c, dot((.50, .17), .035) & h, (.2, .2, .2), .01)
    else: c = paint(c, dot((.63, -.05), .045), (.25, .25, .25), .01); c = paint(c, dot((.60, .13), .04), (.3, .3, .3), .01); c = paint(c, h, (.86, .85, .62), .004); c = paint(c, f & (X - Y > 1.12), (.85, .84, .62), .03); c = paint(c, h & (noise(4) > .86), (.55, .56, .45), 0)
    c = c * (1 - .10 * nd.gaussian_filter((lines(FV, .006) | lines(HV, .006)).astype(float), 1)[..., None]); return f, h, c
def monarch(under):
    f = area([(0, .02), (.30, -.22), (.70, -.38), (.95, -.40), (1.0, -.31), (.92, -.10), (.80, .10), (.70, .19), (.40, .18), (0, .16)]); h = area(HIND); og = (.86, .40, .05); c = np.ones((M, M, 3)) * og; c = c * (.92 + .14 * noise(60))[..., None]
    if under: c = paint(c, h, (.88, .66, .38), .003)
    K = (.045, .035, .03); c = paint(c, lines(FV, .016) | lines(HV, .015 if not under else .019), K, .003); df, dh = inside(f), inside(h); out = X * .75 + np.abs(Y - .1) * .5
    edge = (f & (df < .060) & (X > .25) & ~((Y > .13) & (X < .60))) | (h & (dh < .058) & (Y > .15) & (X > .14)); c = paint(c, edge, K, .004); tip = f & (X * .92 - Y * .9 > .93); c = paint(c, tip, K, .008)
    for q in [(.70, -.24), (.76, -.17), (.80, -.27)]: c = paint(c, dot(q, .036, 1.6), (.90, .56, .22), .004)
    for (m, d) in ((f, df), (h, dh)):      # two rows of white dots in the black margin
        for r, dd in ((.0085, .016), (.0095, .040)):
            band = m & (np.abs(d - dd) < .0045) & ((X > .5) if m is f else ((Y > .22) & (X > .16))); lab = np.argwhere(band); 
            if not len(lab): continue
            a = np.arctan2(lab[:, 0] - M * .3, lab[:, 1] - M * .3); used = []
            for i in np.argsort(a):
                q = lab[i]
                if all((q[0] - u[0]) ** 2 + (q[1] - u[1]) ** 2 > (.058 / 1.6 * M) ** 2 for u in used): used.append(q); c = paint(c, dot(((q[1] + .5) / M * 1.06, (q[0] + .5) / M * 1.6 + Y0), r * (1.25 if under else 1)), (.95, .94, .90), .002)
    if not under: c = paint(c, dot((.36, .47), .022), K, .004)      # the scent patch of a male
    return f, h, c
def tiger(under):
    f = area([(0, .02), (.32, -.24), (.70, -.40), (.94, -.42), (1.0, -.33), (.91, -.08), (.84, .12), (.76, .20), (.40, .20), (0, .16)]); h = area([(0, .10), (.35, .12), (.60, .20), (.68, .36), (.62, .52), (.56, .62), (.50, .72), (.475, .86), (.50, .97), (.455, 1.02), (.41, .95), (.405, .80), (.36, .70), (.22, .66), (.10, .60), (.02, .40)])
    c = np.ones((M, M, 3)) * ((.93, .78, .16) if not under else (.94, .86, .42)); K = (.05, .045, .04); c = c * (.95 + .08 * noise(50))[..., None]; df, dh = inside(f), inside(h)
    for a, b, w in [((.13, -.10), (.10, .17), .055), ((.34, -.23), (.27, .17), .050), ((.52, -.32), (.46, .02), .042), ((.66, -.37), (.62, -.12), .036), ((.77, -.40), (.76, -.26), .025)]: c = paint(c, line(np.zeros((M, M), bool), a, b, w) & f, K, .004)
    c = paint(c, h & line(np.zeros((M, M), bool), (.09, .10), (.16, .60), .05), K, .004); c = paint(c, (X < .055), K, .02); c = paint(c, lines(FV, .010) & (X > .45), K, .003); c = paint(c, lines(HV, .008) & h, K, .003)
    c = paint(c, (f & (df < .085) & (X > .70) & (Y < .22)) | (f & (df < .02)), K, .006); c = paint(c, h & (dh < .11) & (Y > .22 + .1 * (X < .3)) & (X > .22 - .2 * (Y - .5)), K, .008)
    for q in [(.93, -.26), (.905, -.19), (.885, -.12), (.865, -.05), (.845, .02), (.825, .09)]: c = paint(c, dot(q, .021, .8), (.93, .80, .25), .003)
    for q in [(.635, .33), (.615, .43), (.575, .52), (.525, .60)]: c = paint(c, dot(q, .024, .9), (.93, .72, .20), .003)
    for q in [(.55, .40), (.50, .485), (.44, .55), (.36, .60), (.28, .60)]: c = paint(c, dot(q, .034, 1.2), (.25, .42, .72) if not under else (.38, .55, .78), .012)
    c = paint(c, dot((.245, .635), .026, 1.4), (.86, .34, .08), .004); return f, h, c
def admiral(under):
    f = area([(0, .02), (.30, -.18), (.66, -.32), (.92, -.36), (.98, -.29), (.90, -.17), (.86, -.02), (.82, .14), (.72, .22), (.40, .20), (0, .16)]); h = area(HIND); dh = inside(h); n = noise(9)
    if under: c = (np.ones((M, M, 3)) * (.27, .20, .15)) * (.6 + .9 * n * noise(23) + .3 * noise(5))[..., None]; c = paint(c, f & (X > .3) & (X < .8) & (np.abs(Y + .08 - .55 * (X - .5)) < .05), (.74, .30, .20), .006)
    else: c = np.ones((M, M, 3)) * (.10, .075, .06); c = paint(c, X < .28, (.19, .13, .09), .08)
    red = (.80, .23, .07); c = c if under else paint(c, f & (np.abs(Y + .055 - .60 * (X - .52) - .06 * np.sin(X * 14)) < .048) & (X > .30), red, .006)
    if not under: c = paint(c, h & (dh < .085) & (Y > .30) & (X > .20), red, .005); c = paint(c, h & (dh < .014) & (Y > .3), (.12, .08, .06), .004)
    for q in ([(.56, .56), (.46, .62), (.64, .47), (.36, .645)] if not under else []): c = paint(c, dot(q, .014), (.08, .05, .04), .002)
    c = paint(c, dot((.665, -.215), .036, 2.1), (.93, .92, .88), .004)
    for q, r in [((.79, -.24), .022), ((.83, -.20), .020), ((.845, -.15), .015), ((.84, -.10), .015)]: c = paint(c, dot(q, r), (.93, .92, .88), .003)
    return f, h, c
def lady(under):
    f = area([(0, .02), (.30, -.18), (.66, -.33), (.92, -.37), (.98, -.30), (.89, -.16), (.85, -.02), (.80, .14), (.70, .21), (.40, .20), (0, .16)]); h = area(HIND); df, dh = inside(f), inside(h); n = noise(13)
    c = np.ones((M, M, 3)) * (.80, .46, .22); K = (.07, .05, .045); c = paint(c, X < .22, (.42, .30, .20), .08)
    if under: c = paint(c, f & (X < .65), (.84, .46, .34), .05); h2 = np.ones((M, M, 3)) * (.66, .57, .44) * (.72 + .5 * n)[..., None]; a = h[..., None]; c = c * (1 - a) + h2 * a
    c = paint(c, f & (X * .9 - Y * .9 > .86 + .03 * n), K if not under else (.40, .33, .26), .008)
    for q, r, e in [((.36, -.10), .038, 1), ((.48, -.13), .044, .9), ((.52, .01), .052, 1.1), ((.44, .08), .040, 1.3), ((.62, .04), .044, 1), ((.60, -.17), .045, .8)]: c = paint(c, dot(q, r, e) & f, K, .006)
    if not under:
        for q in [(.60, .36), (.585, .45), (.52, .55), (.42, .62)]: c = paint(c, dot(q, .024), K, .003)
        c = paint(c, (f & (df < .03) & (X > .6)) | (h & (np.abs(dh - .018) < .011) & (Y > .2)), K, .004)
    else:
        for q in [(.60, .36), (.585, .45), (.52, .55), (.42, .62)]: c = paint(c, dot(q, .032), (.20, .17, .13), .003); c = paint(c, dot(q, .015), (.30, .42, .52), .003)
    c = paint(c, dot((.70, -.225), .034, 1.9), (.94, .92, .88), .004)
    for q, r in [((.80, -.27), .020), ((.835, -.22), .021), ((.84, -.165), .015), ((.83, -.11), .014)]: c = paint(c, dot(q, r), (.94, .92, .88), .003)
    return f, h, paint(c, lines(HV, .006) & h, (.30, .20, .12), .003)
out = np.zeros((2 * N, 5 * N, 4), np.uint8)
for k, F in enumerate((white, monarch, tiger, admiral, lady)):
    for u in (0, 1):
        f, h, c = F(u); m = f | h; c = c * (.95 + .10 * noise(4))[..., None]; c = np.where((nd.binary_dilation(f, iterations=2) & ~f & h)[..., None], c * .55, c)      # the forewing lies over the hindwing
        i = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); c = c[i[0], i[1]]; im = np.dstack([np.clip(c, 0, 1) * 255, m * 255.]).astype(np.uint8)
        out[u * N:(u + 1) * N, k * N:(k + 1) * N] = np.asarray(Image.fromarray(im[..., :3]).resize((N, N), Image.BOX).convert('RGBA')); out[u * N:(u + 1) * N, k * N:(k + 1) * N, 3] = np.asarray(Image.fromarray(im[..., 3]).resize((N, N), Image.BOX))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/birds/wings.png'); Image.fromarray(out).save(p + '.new', 'PNG', optimize=True); os.replace(p + '.new', p); print(os.path.getsize(p) // 1024, 'kB')
