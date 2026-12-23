import re
p='tools/blender/b_schermerhorn.py'; s=open(p).read(); a=s.index('def crest(l):'); b=s.index('def brk(l):')
new='''def crest(l):
    """middle of a bowl at x = 0, half a period to either side; z = 0 is the top of the stone cornice, y = 0 its outer edge. Drawn after 4K drone frames: shallow bowls with a small bud, and between them a disc in a sunk panel between two strips under one long cap"""
    P = 1.362; h = P / 2; b = Build(); C = mat("COPPER", COPPER); D = mat("COPPER", (150, 158, 146)); yf = .10
    b.mat(D); b.box((-h, yf, .05), (h, yf + .05, .50)); b.mat(C); b.box((-h, yf - .045, 0), (h, yf, .13), "bd"); b.box((-h, yf - .060, .115), (h, yf, .145), "b")      # sheet, plain foot, its bead
    for e in (1, -1):
        x0, x1 = sorted((e * .375, e * h)); b.box((x0, yf - .085, .505), (x1, yf + .07, .560)); b.box((x0, yf - .055, .465), (x1, yf + .05, .505), "")
        for u0, u1 in ((.385, .455),) + (((.500, .525),) if l < 2 else ()): x0, x1 = sorted((e * u0, e * u1)); b.box((x0, yf - (.055 if u1 < .47 else .028), .145), (x1, yf, .465), "b")
        if l == 0: x0, x1 = sorted((e * .525, e * h)); b.box((x0, yf - .028, .44), (x1, yf, .465), "b"); b.box((x0, yf - .028, .145), (x1, yf, .17), "b"); b.ball((e * .372, yf - .03, .545), (.045, .045, .045), 8, 5)      # curl where the cap drops to the bowl
    m = (18, 9, 5)[l]; t = np.linspace(PI, 2 * PI, m + 1)
    for r0, r1, y0, y1 in (((.350, .275, yf - .03, yf - .10), (.235, .19, yf - .01, yf - .055)) if l < 2 else ((.350, .26, yf - .02, yf - .08),)): b.grid(A([[(q * math.cos(g), y, .475 + q * .92 * math.sin(g)) for q, y in ((r0, yf), (r0, (y0 + y1) / 2), ((r0 + r1) / 2, y1), (r1, (y0 + y1) / 2), (r1, yf))] for g in t]), flip=False)
    b.box((-.045, yf - .035, .40), (.045, yf + .05, .50)); b.ball((0, yf + .005, .525), (.070, .070, .035), (10, 6, 4)[l], (4, 3, 2)[l]); b.ball((0, yf + .005, .595), (.052, .052, .062), (10, 6, 4)[l], (6, 4, 3)[l])
    if l < 2:
        for i in range(5 if l == 0 else 3): lobe(b, (0, .33), 90 + (i - (2 if l == 0 else 1)) * (30 if l == 0 else 50), .15, .055, .030, 0, 4, yf)
        n = (14, 8)[l]
        for r0, r1, y1 in ((.115, .085, yf - .035), (.055, .0, yf - .045)): b.grid(A([[(h + q * math.cos(g), y, .305 + q * math.sin(g)) for q, y in ((r0, yf), ((r0 + r1) / 2 if r1 else r0 * .7, y1), (max(r1, .001), yf if r1 else y1 - .01))] for g in 2 * PI * np.arange(n) / n]), cu=True, flip=True)
        b.mat(C); k = 22
        for i in range(k): x = -h + P * (i + .5) / k; b.ball((x, .045, -.075), (.022, .036, .044), (6, 4)[l], (4, 3)[l])
    return b.obj("crest", 40)

'''
open(p,'w').write(s[:a]+new+s[b:])
