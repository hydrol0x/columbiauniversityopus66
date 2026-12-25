"""Pictures of the wider clothes of the cast (boxy, crew, wide of garments.py): one cut, several kinds of it. The order is that of TopStyle in src/person.h.
Cloth is grey here, about .8, and takes its colour from who wears it; what is yellowish (more red than blue) is something else on it: print, stitches, buttons. The shader (kinds 4, 10, 11 of person.frag) gives that a colour of its own.
pictures(name, g, N) -> [(colour, roughness, height in metres)]: g as in tailor.py, pictures of the measures in metres on the body with its arms spread: rest x (ahead) y (left) z (up), distance from edges and seams"""
import numpy as np
line = lambda x, at, w: np.exp(-((x - at) / w) ** 2)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(n, s, seed): f = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); x = np.fft.ifft2(f * np.exp(-(k / s) ** 2)).real; return (x - x.mean()) / x.std()
def words(text, y, z, wide, high, arc=0., font='DejaVuSerif-Bold.ttf'):
    """1 where a letter is; y, z: where each point lies from the middle of the text, metres, y to the left of the wearer (to the right of who looks)"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('L', (1024, 200)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/' + font, 150); b = d.textbbox((0, 0), text, font=f); d.text((-b[0], -b[1]), text, 255, font=f); w, h = b[2] - b[0], b[3] - b[1]; a = np.asarray(im.crop((0, 0, min(w, 1024), h)).resize((512, 96)), float) / 255
    u, v = (y / wide + .5) * 511, (.5 - (z + arc * (y / wide * 2) ** 2) / high) * 95; ok = (u > 0) & (u < 510) & (v > 0) & (v < 94); i, j = np.clip(u, 0, 510).astype(int), np.clip(v, 0, 94).astype(int); return a[j, i] * ok
def pictures(name, g, N):
    x, y, z = [g['rest'][..., k] for k in range(3)]; nx, hem, top, cuff, seam, along = [g[k] for k in ('nx', 'ring_low', 'ring_top', 'ring_arm', 'seam', 'along')]; n1, n2, n3 = noise(N, 6, 1), noise(N, 40, 2), noise(N, 300, 3); front, back = nx > .08, nx < -.08; ay = np.abs(y); arm = step(.20, .23, ay); out = []
    def base(): return .80 * (1 + .012 * n2 + .016 * n3), np.zeros((N, N)), np.zeros((N, N))      # grey, height, how much of it is something else
    def done(c, H, m, rough): m = np.clip(m, 0, 1)[..., None]; out.append((np.clip(c[..., None] * (1 - m) + np.array([.80, .56, .12]) * m, 0, 1), np.full((N, N), rough) if np.isscalar(rough) else rough, H))
    def stitched(c, H, at, w=.0011, gap=.0055, far=9):      # a seam: a groove with a row of stitches beside it
        s = line(at, gap, w) * (np.sin(along * 2 * np.pi / .0042) > -.4); return c * (1 - .16 * line(at, 0, .0018)), H - .0011 * line(at, 0, .0022) + .0005 * step(.012, 0, at), s
    if name in ('boxy', 'crew'):      # loose tops: the sleeve is sewn on some way down the arm, not on the shoulder
        up = z > 1.18; at = np.median(ay[up & (seam < .003) & (ay > .10)]); seam = np.where(up, np.minimum(np.abs(ay - at - (.040 if name == 'crew' else .030)), np.where(np.abs(ay - at) < .05, 9., seam)), seam)
    ribs = np.sin(along * 2 * np.pi / .0062)
    if name == 'wide':
        for denim in (1, 0):
            c, H, m = base(); inner = ay < .02
            if denim:
                worn = .8 * np.exp(-((z - .66) / .13) ** 2) * step(.0, .07, x) + .6 * np.exp(-((z - .48) / .07) ** 2) * step(0, .06, x) + .55 * np.exp(-((z - .82) / .09) ** 2) * step(0, .06, -x); c = .60 * (1 + .26 * worn + .02 * n1 + .03 * n2 + .04 * n3) * (1 + .05 * np.clip(g['bump'], -1, 1))
                c, H, s = stitched(c, H, seam); m += s * .8; m += .8 * line(hem, .020, .0010); H += .0012 * (hem < .020) - .0008 * line(hem, .021, .002); c *= 1 + .10 * line(hem, .010, .008) * n1
            else: c = .80 * (1 + .010 * n2 + .012 * n3); c *= 1 - .10 * line(seam, 0, .0016); H -= .0008 * line(seam, 0, .0026); H -= .0009 * line(hem, .032, .0028); c *= 1 - .05 * line(hem, .032, .0024)
            H += .0014 * (top < .040); H -= .0010 * line(top, .0405, .0022); c *= 1 - .12 * line(top, .0405, .0018)
            for q in (0., .085, .150):      # loops for the belt
                k = step(.0062, .0050, np.abs(ay - q - (0 if q else 9 * front))) * (top < .044) * (top > .002); H += .0016 * k; c *= 1 - .20 * line(np.abs(ay - q - (0 if q else 9 * front)), .0062, .0012) * (top < .044); m += denim * .6 * k * line(np.abs(ay - q), .0036, .0008)
            if denim:      # the yoke behind; pale creases that fan out from the fly and lie across the back of the knee
                yk = z - .972 + .16 * (.13 - ay); k = back * (ay < .19); H -= .0012 * k * line(yk, 0, .0022); c *= 1 - .20 * k * line(yk, 0, .0018); m += .8 * k * (line(yk, -.005, .0010) + line(yk, -.011, .0010))
                an_ = np.arctan2(z - .845, ay + .012); rr = np.hypot(z - .845, ay + .012); fan = front * step(.05, .08, rr) * step(.20, .13, rr) * np.clip(np.sin(an_ * 13 + .8 * n1), 0, 1) ** 3; kn = step(-.02, -.05, x) * np.exp(-((z - .47) / .055) ** 2) * np.clip(np.sin((z + .22 * np.abs(ay - .11) + .012 * n1) * 2 * np.pi / .034 + 1.5 * n1) * (.55 + .45 * noise(N, 16, 9)), 0, 1) ** 2; c *= 1 + .13 * fan + .11 * kn; H += .0010 * fan + .0010 * kn
            for sg in (1, -1):
                u, v = (y * sg - .083) / .076, (z - .895) / .080; q = np.maximum(np.maximum(np.abs(u), v), -v - .22 * (1 - np.abs(u)))
                if denim: m += .8 * back * (line(q, .95, .014) + line(q, .88, .014) + .7 * back * line(v, .28 - .25 * (1 - np.abs(u)), .014) * (np.abs(u) < .85)); H += .0013 * back * (q < 1); c *= 1 - .14 * back * line(q, 1.02, .025); H -= .0012 * back * line(q, 1.03, .02)
                else: k = back * line(z, .925, .0016) * (np.abs(u) < .85); H -= .0016 * k; c *= 1 - .35 * k      # a cut with a flap of cloth
                r = np.hypot(y * sg - .150, z - 1.0) if denim else (y * sg - .118 + (z - .90) * .42) * 1.2 + .088; f = front * (z < .985) * (z > .865); k = f * line(r, .084, .0018) * (y * sg > .045); H -= .0016 * k; c *= 1 - .30 * k; m += denim * .8 * f * (line(r, .090, .0010) + line(r, .096, .0010)) * (y * sg > .045)
            f = nx > .3; k = f * line(y, 0, .0016) * (z > .85) * (z < .985); H -= .0014 * k; c *= 1 - .25 * k; m += denim * .8 * f * line(y, .036 - .036 * np.clip((.885 - z) / .035, 0, 1) ** 2, .0011) * (z > .85) * (z < .985); b = np.hypot(y, z - .995) < .0085; m = np.where(b & f, denim * 1., m); H += .0016 * (b & f); done(c, H, m, .84)
        return out
    if name == 'down':
        c, H, m = base(); e = g['quilt']; seam_ = line(e, 0, .0022); gather = noise(N, 34, 5) * np.exp(-(e / .013) ** 2); tuck = np.sin((y + .3 * x) * 2 * np.pi / .021 + 2.2 * n1) * (.6 + .4 * noise(N, 14, 8)); H += .0009 * gather + .0011 * tuck * np.exp(-(e / .013) ** 2) - .0022 * seam_ + .0005 * n2; c *= 1 - .42 * seam_ - .24 * np.exp(-(e / .009) ** 2); H -= .0008 * line(seam, 0, .003)
        t = (nx > .2) * (ay < .0046); fl = front * (ay < .016); H += .0016 * fl - .0014 * t * (np.sin(z * 2 * np.pi / .0036) > 0); c *= 1 - .55 * t; c *= 1 - .25 * front * line(ay, .0165, .0018)
        for r in (hem, cuff): k = r < .024; H += .0008 * k * (1 + .5 * np.sin(along * 2 * np.pi / .007)); c *= 1 - .18 * line(r, .0245, .0024)
        done(c, H, m, np.clip(.53 + .17 * np.exp(-(e / .010) ** 2) + .04 * n2, .38, .75)); return out
    if name == 'boxy':
        for kind in ('plain', 'print', 'stripes'):
            c, H, m = base(); H += .0010 * (top < .022)
            u_ = y + .10 * (1.3 - z) * np.sin(y * 9 + 2 * front) + .012 * n1; H += .0042 * (1 - arm) * step(1.24, 1.08, z) * np.sin(u_ * 2 * np.pi / .092 + 2.1 * front + 1.1 * np.sin(z * 9)) * (.65 + .35 * np.sin(y * 23 + 1)); H += .0016 * (1 - arm) * back * np.exp(-((z - 1.27 - .15 * y) / .05) ** 2) * np.sin((z + .10 * np.sin(y * 11 + .7) + .22 * y) * 2 * np.pi / .085 + .5 * n1)
            H -= .0008 * line(top, .0225, .0022); c *= 1 - .10 * line(top, .0225, .002)
            for r in (hem, cuff): H -= .0006 * line(r, .0220, .0022); c *= 1 - .06 * line(r, .0220, .0018)
            H -= .0007 * line(seam, 0, .0026); c *= 1 - .08 * line(seam, 0, .0016)
            if kind == 'print': m = np.maximum(m, front * (1 - arm) * words('COLUMBIA', y, z - 1.318, .255, .042))
            if kind == 'stripes': t = np.where(ay < .20, z, 1.38 - (ay - .20) * 1.3) / .036; k = step(.60, .66, t % 1) * step(1., .94, t % 1); c *= 1 - .58 * k * (top > .024)
            done(c, H, m, .90)
        return out
    # the sweatshirt and what is cut like it
    for kind in ('crew', 'letters', 'hoodie', 'denim', 'check', 'zip'):
        c, H, m = base(); knit = kind in ('crew', 'letters', 'hoodie'); rough = .93
        if knit:
            for r, w in ((hem, .058), (cuff, .062)): k = step(w + .001, w - .001, r); H += k * (.0006 * ribs - .0006) - .0014 * line(r, w, .0036); c *= 1 + k * (.05 * ribs - .05); c *= 1 - .14 * line(r, w, .0024)
            H -= .0009 * line(seam, 0, .0032); c *= 1 - .10 * line(seam, 0, .0020)
            if kind != 'hoodie': k = step(.026, .024, top); H += k * (.0008 + .0005 * np.sin(along * 2 * np.pi / .005)) - .0012 * line(top, .026, .0026); c *= 1 - .13 * line(top, .026, .002)
            if kind == 'crew': v = front * step(.0, .004, .046 - np.hypot(0, 0) - (top - .026) - ay * 1.4) * 0; H += v
            if kind == 'letters': m = np.maximum(m, front * (1 - arm) * words('COLUMBIA', y, z - 1.312, .290, .054, arc=.016))
            if kind == 'hoodie': b = z - .885; pk = np.maximum((ay - np.where(b < .09, .150, .150 - (b - .09) * .80)), np.maximum(b - .175, -b)); f = nx > .1; H += .0024 * f * step(.001, -.004, pk) - .0014 * f * line(pk, -.012, .0016); c *= 1 - .22 * f * line(pk, .001, .0024); c *= 1 - .08 * f * line(pk, -.012, .0014)
            fleck = noise(N, 260, 21) + .7 * noise(N, 120, 22); c *= 1 + .024 * fleck - .07 * (fleck > 2.1) - .03 * np.clip(n1, 0, 2); w_ = (1 - arm) * back; q_ = noise(N, 9, 23); H += .0026 * w_ * (np.exp(-((z - 1.24 + .2 * y) / .06) ** 2) * np.sin((z + .12 * np.sin(y * 10 + 1.) - .18 * y) * 2 * np.pi / .10 + .9 * q_) + np.exp(-((z - 1.0 - .15 * y) / .05) ** 2) * np.sin((z + .07 * np.sin(y * 13 + 2.) + .2 * y) * 2 * np.pi / .08 + .9 * q_))
        else:      # sewn of firm cloth: a waistband, cuffs with a button, a front that closes with buttons or a zip
            for r, w in ((hem, .044 if kind != 'check' else .012), (cuff, .052)): k = r < w; H += .0013 * k - .0011 * line(r, w, .0026); c *= 1 - .16 * line(r, w, .0020)
            flap = front * (ay < (.019 if kind != 'zip' else .012)); H += .0014 * flap; c *= 1 - .22 * front * line(ay, .020 if kind != 'zip' else .013, .0020)
            if kind == 'zip': t = front * (ay < .0042); c *= 1 - .55 * t; H -= .0016 * t * (np.sin(z * 2 * np.pi / .0036) > 0); rough = .72
            else:
                q = (z - .86) % .088 - .044; b = front * (np.hypot(y, q) < (.0085 if kind == 'denim' else .0052)); H += .0022 * b
                if kind == 'denim': m = np.where(b > 0, 1., m)
                else: c = np.where(b > 0, .95, c)
            H -= .0011 * line(seam, 0, .0026); c *= 1 - .18 * line(seam, 0, .0020)
            if kind == 'denim':
                c = c * .78 * (1 + .05 * n1 + .05 * n3 + .22 * np.clip(g['bump'], -.6, 1)); body = 1 - arm; rows = []
                yoke = np.abs(z - np.where(front, 1.305 + .10 * ay, 1.330)); rows.append(yoke + 9 * (ay > .19)); rows.append(np.abs(ay - (.070 + .10 * (z - 1.0))) + 9 * ((z > 1.305) | (z < .90) | ~front)); rows.append(np.abs(ay - (.095 + .12 * (z - 1.0))) + 9 * ((z > 1.33) | (z < .90) | ~back)); rows.append(seam); rows.append(np.abs(hem - .044)); rows.append(np.abs(cuff - .052)); rows.append(np.abs(ay - .024) + 9 * ~front)
                for r in rows: s = line(r, .0045, .0011) * (np.sin(along * 2 * np.pi / .0042) > -.5); m += .75 * s; H -= .0010 * line(r, 0, .0022); c *= 1 - .20 * line(r, 0, .0018); c *= 1 + .12 * line(r, .010, .005) * np.clip(1 + n1, 0, 2)
                u, v = (ay - .100) / .052, z - 1.300; f = front * (np.abs(u) < 1) * (v < .004) * (v > -.052 - .012 * (1 - np.abs(u))); H += .0022 * f; e = np.maximum((np.abs(u) - 1) * .052, -(v + .052 + .012 * (1 - np.abs(u)))); k = front * (v < .004) * (e < .004) * line(e, 0, .0022); c *= 1 - .30 * k; m += .7 * front * (v < 0) * line(e, -.0045, .0011) * (e < 0); m = np.where(front & (np.hypot((ay - .100), v + .050) < .0065), 1., m); rough = .84
            if kind == 'check':      # a plaid: broad bands both ways, dark where they cross, a thin pale line between
                p, q = (np.where(ay < .2, y, 1.37 - z) / .074) % 1, (np.where(ay < .2, z, ay) / .074) % 1; band = lambda t: step(.30, .34, t) * step(.80, .76, t); thin = lambda t: line(t, .10, .022); c *= (1 - .38 * band(p)) * (1 - .38 * band(q)) * (1 + .30 * np.maximum(thin(p), thin(q)))
                u, v = (ay - .095) / .055, z - 1.285; f = front * (np.abs(u) < 1) * (v < 0) * (v > -.115); e = np.maximum(np.maximum((np.abs(u) - 1) * .055, v), -v - .115); H += .0012 * f; c *= 1 - .20 * front * line(e, 0, .0018)
            if kind == 'zip':
                for r in (np.abs(z - 1.33 + .25 * np.maximum(ay - .05, 0)) + 9 * (ay > .20), ): H -= .0009 * line(r, 0, .0024); c *= 1 - .13 * line(r, 0, .002)
                k = front * line((ay - .118) + (z - .93) * .35, 0, .0024) * (z > .86) * (z < 1.0); H -= .0018 * k; c *= 1 - .4 * k
        done(c, H, m, rough)
    return out
