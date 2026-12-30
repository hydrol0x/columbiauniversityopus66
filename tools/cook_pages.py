#!/usr/bin/env python3
"""The printed pages of the rooms (F_PAPER in shaders/inside.frag) -> assets/type/pages.png, 2048 x 2560: 5 by 5 sheets of letter format, 408 by 512 texels each, 396 of them printed.
Two inks and no paper: red is how much of the black one covers, green how much of the coloured one; paper and colours come from the shader, so one drawing hangs in many colours. The twentieth sheet holds eight labels, the one after it twelve for bottles; four are free.
Everything is our own and plain: what is true of any house (how to use an extinguisher, what goes into which bin), talks and clubs without names of people, no mark of anybody. Fonts: tools/fonts.
  python3 tools/cook_pages.py [--look FILE]      the second form also writes a picture with colours, to look at"""
import math, os, random, sys, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 3; W, H = 396, 512
F = {'a': 'Arimo-SemiBold.woff2', 'c': 'Cabin-Regular.woff2', 'C': 'Cabin-Bold.woff2', 'g': 'EBGaramond-Medium.woff2', 'M': 'Montserrat-ExtraBold.woff2', 'm': 'Montserrat-Light.woff2', 'o': 'Oswald-Medium.ttf', 'v': 'Overpass-Bold.woff2', 'z': 'Cinzel-SemiBold.ttf'}
_f = {}
def font(f, s):
    k = (f, round(s * K));
    if k not in _f: _f[k] = ImageFont.truetype(f'{R}/tools/fonts/{F[f]}', k[1])
    return _f[k]
class Page:
    def __init__(s, w=W, h=H): s.w, s.h = w, h; s.im = [Image.new('L', (w * K, h * K), 0) for _ in range(2)]; s.d = [ImageDraw.Draw(i) for i in s.im]; s.rnd = random.Random(w * 7 + h)
    def box(s, x0, y0, x1, y1, ink=0, v=255, r=0, line=0):
        b = [x0 * K, y0 * K, x1 * K - 1, y1 * K - 1]
        if line: s.d[ink].rounded_rectangle(b, r * K, outline=v, width=max(1, round(line * K)))
        else: s.d[ink].rounded_rectangle(b, r * K, fill=v)
    def line(s, p, w=1, ink=0, v=255): s.d[ink].line([(x * K, y * K) for x, y in p], fill=v, width=max(1, round(w * K)), joint='curve')
    def poly(s, p, ink=0, v=255): s.d[ink].polygon([(x * K, y * K) for x, y in p], fill=v)
    def disc(s, x, y, r, ink=0, v=255, line=0):
        b = [(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K]
        if line: s.d[ink].ellipse(b, outline=v, width=max(1, round(line * K)))
        else: s.d[ink].ellipse(b, fill=v)
    def wide(s, t, f, z): return font(f, z).getlength(t) / K
    def text(s, x, y, t, f='c', z=12, ink=0, v=255, al='l', fit=0, cut=False):      # cut: taken out of both inks, white on colour
        if fit:
            while s.wide(t, f, z) > fit: z *= .97
        for i in ((0, 1) if cut else (ink,)): s.d[i].text((x * K, y * K), t, font=font(f, z), fill=0 if cut else v, anchor={'l': 'ls', 'c': 'ms', 'r': 'rs'}[al])
        return z
    def para(s, x, y, w, t, f='c', z=11, lead=1.32, ink=0, v=255, just=False):
        for part in t.split('\n'):
            ln = ''
            for q in part.split(' ') + [None]:
                if q is not None and s.wide((ln + ' ' + q).strip(), f, z) <= w: ln = (ln + ' ' + q).strip(); continue
                if just and q is not None and ' ' in ln:
                    ws = ln.split(' '); gap = (w - sum(s.wide(a, f, z) for a in ws)) / (len(ws) - 1); X = x
                    for a in ws: s.text(X, y, a, f, z, ink, v); X += s.wide(a, f, z) + gap
                else: s.text(x, y, ln, f, z, ink, v)
                y += z * lead; ln = q or ''
            y += z * .35
        return y
    def hand(s, x, y, t, z=14, ink=0, tilt=0):      # written with a ballpoint: the thin face, slanted and uneven
        X = x
        for c in t:
            q = Image.new('L', (int(z * 2 * K), int(z * 2.4 * K)), 0); ImageDraw.Draw(q).text((z * .5 * K, z * 1.7 * K), c, font=font('m', z * s.rnd.uniform(.94, 1.08)), fill=255, anchor='ls'); q = q.filter(ImageFilter.MaxFilter(3)); q = q.transform(q.size, Image.AFFINE, (1, .22, -.22 * z * 1.7 * K, 0, 1, 0), Image.BILINEAR).rotate(s.rnd.uniform(-4, 4), Image.BILINEAR)
            at = (int((X - z * .5) * K), int((y - z * 1.7 + s.rnd.uniform(-.5, .5) + tilt * (X - x)) * K)); s.im[ink].paste(255, at, q); X += s.wide(c, 'm', z) * .98
        return X
    def out(s): return [i.resize((s.w, s.h), Image.LANCZOS) for i in s.im]
def lines(s, x0, y0, x1, n, step, v=150, ink=0):
    for k in range(n): s.line([(x0, y0 + k * step), (x1, y0 + k * step)], .7, ink, v)
def head(p, a, b=None, f='M', h=74, z=34):
    p.box(0, 0, W, h, 1); p.text(24, h * (.52 if b else .66), a, f, z, cut=True, fit=W - 48)
    if b: p.text(24, h * .84, b, 'c', 15, cut=True, fit=W - 48)
def foot(p, t): p.line([(24, H - 34), (W - 24, H - 34)], .8, 0, 160); p.text(24, H - 18, t, 'c', 10.5, fit=W - 48)
def table(p, x, y, cols, rows, z=11.5, step=19, top=True):
    for j, r in enumerate(rows):
        if top and j == 0: p.box(x - 5, y - step * .72, x + sum(cols) + 5, y + step * .28, 1, 90)
        X = x
        for c, t in zip(cols, r): p.text(X, y, t, 'C' if top and j == 0 else 'c', z, fit=c - 5); X += c
        p.line([(x - 5, y + step * .28), (x + sum(cols) + 5, y + step * .28)], .6, 0, 130); y += step
    return y
def man(p, x, y, s, a=0, ink=0):      # a figure of signs, a: how far the arm is lifted
    p.disc(x, y - 50 * s, 7 * s, ink); p.line([(x, y - 40 * s), (x, y - 18 * s)], 13 * s, ink); p.line([(x - 3 * s, y - 20 * s), (x - 5 * s, y)], 5.5 * s, ink); p.line([(x + 3 * s, y - 20 * s), (x + 6 * s, y)], 5.5 * s, ink); p.line([(x + 4 * s, y - 38 * s), (x + 13 * s, y - (28 + 12 * a) * s), (x + 24 * s, y - (28 + 8 * a) * s)], 4.5 * s, ink)
def extinguisher():
    p = Page(); head(p, 'FIRE EXTINGUISHER', 'how to use it')
    T = [('P', 'Pull the pin', 'Twist it once, the seal breaks.'), ('A', 'Aim low', 'At the foot of the fire, not at the flames.'), ('S', 'Squeeze the lever', 'Stand two metres away and keep your back to the door.'), ('S', 'Sweep from side to side', 'Until nothing glows. Then watch it for a while.')]
    for k, (a, b, c) in enumerate(T):
        y = 92 + k * 82; p.box(24, y, 88, y + 68, 1, r=6); p.text(56, y + 52, a, 'M', 50, cut=True, al='c'); p.text(104, y + 26, b, 'C', 20); p.para(104, y + 44, 196, c, 'c', 12.5)
        X, Y = 336, y + 62; p.box(X - 9, Y - 34, X + 9, Y, 0, 255, 5); p.box(X - 4, Y - 42, X + 4, Y - 33, 0); p.line([(X - 2, Y - 44), (X + 16, Y - 47)], 3)
        if k == 0: p.disc(X - 12, Y - 42, 4, 1, line=2); p.line([(X - 8, Y - 42), (X, Y - 42)], 2, 1)
        else: p.line([(X + 4, Y - 38), (X + 14, Y - 30), (X + 12, Y - 14)], 3)
        if k >= 1:
            for e in range(-1, 2): p.poly([(364 + e * 8, Y), (368 + e * 8 + (k == 3) * 2, Y - 14 - 6 * (e == 0)), (373 + e * 8, Y)], 1)
        if k >= 2: p.line([(X + 13, Y - 12), (360, Y - 5)], 1.5, 0, 170); p.line([(X + 13, Y - 10), (360, Y - 1)], 1.5, 0, 170)
    p.box(24, 424, W - 24, 466, 0, line=1.4, r=4); p.text(W / 2, 442, 'Is it larger than a waste basket? Leave it.', 'C', 14, al='c'); p.text(W / 2, 459, 'Shut the door, pull the alarm, take the stairs.', 'c', 13, al='c'); foot(p, 'Checked every month. Please leave the space before it free.'); return p
def exitplan():
    p = Page(); head(p, 'IN CASE OF FIRE', 'use the stairs, not the lift')
    ox, oy = 34, 98; p.box(ox, oy, ox + 328, oy + 170, 0, line=3.2)
    for x in (66, 118, 170, 222, 274): p.line([(ox + x, oy), (ox + x, oy + 62)], 2)
    p.line([(ox, oy + 62), (ox + 328, oy + 62)], 2); p.line([(ox, oy + 100), (ox + 200, oy + 100)], 2); p.line([(ox + 246, oy + 100), (ox + 328, oy + 100)], 2)
    for x in (90, 150, 200): p.line([(ox + x, oy + 100), (ox + x, oy + 170)], 2)
    for x in (24, 84, 136, 188, 240, 292, 40, 112, 166): y = oy + (62 if x not in (40, 112, 166) else 100); p.box(ox + x, y - 3, ox + x + 14, y + 3, 0, 0)
    for k in range(7): p.line([(ox + 252 + k * 10, oy + 106), (ox + 252 + k * 10, oy + 166)], 1.2)
    p.line([(ox + 60, oy + 81), (ox + 226, oy + 81), (ox + 226, oy + 136), (ox + 246, oy + 136)], 4, 1); p.poly([(ox + 244, oy + 127), (ox + 262, oy + 136), (ox + 244, oy + 145)], 1); p.disc(ox + 52, oy + 81, 7, 1); p.text(ox + 66, oy + 95, 'you are here', 'C', 11)
    for k, t in enumerate(('101', '102', '103', '104', '105', '106')): p.text(ox + (33, 92, 144, 196, 248, 301)[k], oy + 36, t, 'a', 11, al='c')
    for x, t in ((45, '107'), (120, '108'), (175, 'WC')): p.text(ox + x, oy + 142, t, 'a', 11, al='c')
    y = 300
    for k, t in enumerate(('Pull the alarm on your way.', 'Shut doors behind you, do not lock them.', 'Walk down. Help those who cannot.', 'Meet on the lawn, away from the doors.', 'Go back in when somebody in charge says so.')): p.disc(38, y - 5, 10, 1); p.text(38, y, str(k + 1), 'C', 13, cut=True, al='c'); p.text(58, y, t, 'c', 15.5); y += 30
    foot(p, 'A plan of this kind hangs on every storey. Look for the second stair, too.'); return p
def hands():
    p = Page(); head(p, 'WASH YOUR HANDS', 'twenty seconds are enough')
    T = ['Wet them', 'Take soap', 'Palms', 'Backs', 'Between fingers', 'Rinse and dry']
    for k, t in enumerate(T):
        x, y = 36 + (k % 2) * 170, 94 + (k // 2) * 122; p.box(x, y, x + 154, y + 108, 1, 60, 8); p.disc(x + 20, y + 20, 11, 1); p.text(x + 20, y + 25, str(k + 1), 'C', 15, cut=True, al='c'); p.text(x + 77, y + 100, t, 'C', 14, al='c'); cx, cy = x + 82, y + 54
        for e in range(4): p.line([(cx - 26 + e * 9, cy + 8), (cx - 14 + e * 10, cy - 22 + abs(e - 1.5) * 4)], 8, 0)
        p.box(cx - 32, cy + 2, cx + 14, cy + 28, 0, r=9); p.line([(cx + 10, cy + 18), (cx + 28, cy + 2)], 8, 0)
        if k in (0, 5): [p.line([(cx - 20 + e * 13, cy - 36), (cx - 23 + e * 13, cy - 26)], 2.4, 1) for e in range(5)]
        if k in (1, 2, 3, 4): [p.disc(cx + 30 + 7 * math.sin(e * 2.1), cy - 18 + e * 7, 3 + e % 3, 1, line=1.4) for e in range(5)]
    foot(p, 'Paper towels go into the small bin, not into the bowl.'); return p
def quiet():
    p = Page(); p.box(18, 18, W - 18, H - 18, 0, line=3); p.text(W / 2, 120, 'QUIET', 'o', 92, al='c'); p.text(W / 2, 158, 'PLEASE', 'o', 34, al='c'); p.box(90, 178, W - 90, 182, 1)
    p.text(W / 2, 222, 'Examination in progress', 'g', 27, al='c'); y = 262
    for a, b in (('Room', '305'), ('From', '9:10'), ('Until', '12:00')): p.text(110, y, a, 'g', 20); p.line([(170, y + 3), (290, y + 3)], .8, 0, 150); p.hand(182, y - 2, b, 21, 1); y += 34
    p.para(52, 390, W - 104, 'Please talk on the stairs or outside, and let the door close slowly behind you. Lifts are louder than one thinks.', 'g', 15.5); p.text(W / 2, 470, 'Thank you.', 'g', 18, al='c'); return p
def recycle():
    p = Page(); head(p, 'WHAT GOES WHERE'); C = [('PAPER', ['Letters, books', 'Cardboard, flat', 'Clean cups', 'No napkins']), ('BOTTLES', ['Glass, tins', 'Plastic 1 to 7', 'Emptied first', 'No film']), ('FOOD', ['Peel and crumbs', 'Coffee, filters', 'Napkins', 'No plastic']), ('THE REST', ['Wrappers', 'Broken cups', 'Foam', 'No batteries'])]
    for k, (a, b) in enumerate(C):
        x, y = 26 + (k % 2) * 178, 92 + (k // 2) * 186; p.box(x, y, x + 166, y + 176, 0, line=1.6, r=6); p.box(x, y, x + 166, y + 30, 1, 255, 6); p.text(x + 83, y + 22, a, 'M', 17, cut=True, al='c'); cx, cy = x + 40, y + 92
        p.poly([(cx - 20, cy - 26), (cx + 20, cy - 26), (cx + 15, cy + 30), (cx - 15, cy + 30)], 0, 210); p.box(cx - 23, cy - 33, cx + 23, cy - 26, 0)
        for e, t in enumerate(b): p.text(x + 74, y + 60 + e * 25, t, 'C' if t.startswith('No') else 'c', 13, 1 if t.startswith('No') else 0, fit=84)
    foot(p, 'Batteries and lamps: take them to the box beside the porter.'); return p
def hours():
    p = Page(); p.text(W / 2, 54, 'OPENING HOURS', 'z', 31, al='c'); p.text(W / 2, 78, 'reading rooms and desk', 'g', 17, al='c'); p.box(60, 90, W - 60, 92, 1)
    y = table(p, 42, 122, [130, 100, 82], [('', 'Rooms', 'Desk'), ('Monday', '8 am to 11 pm', '9 to 9'), ('Tuesday', '8 am to 11 pm', '9 to 9'), ('Wednesday', '8 am to 11 pm', '9 to 9'), ('Thursday', '8 am to 11 pm', '9 to 9'), ('Friday', '8 am to 9 pm', '9 to 5'), ('Saturday', '10 am to 6 pm', 'closed'), ('Sunday', '12 to 10 pm', '1 to 5')], 14.5, 27)
    p.para(42, y + 12, W - 84, 'In the weeks of examinations the rooms stay open until two in the morning. Books are given out until a quarter of an hour before the desk closes.\nBags stay where you can see them. Drinks need a lid.', 'g', 14.5); foot(p, 'Holidays: see the sheet at the door.'); return p
def booking():
    p = Page(); p.box(0, 0, 14, H, 1); p.text(34, 52, 'Rooms for groups', 'C', 31); p.text(34, 74, 'two hours at a time, four to eight people', 'c', 15); y = 108
    for k, (a, b) in enumerate((('Choose', 'Look for a free line in the list below.'), ('Write', 'Room, hour and how many you are.'), ('Come', 'After a quarter of an hour it is free again.'), ('Leave it', 'Board wiped, chairs at the table, light off.'))): p.text(34, y, a, 'C', 15, 1); p.text(108, y, b, 'c', 14, fit=262); y += 23
    p.line([(34, y - 6), (W - 24, y - 6)], 1); y += 14; r = [('Hour', 'Room 4', 'Room 5', 'Room 6')] + [(f'{h}:00', '', '', '') for h in range(9, 21)]; table(p, 40, y, [66, 90, 90, 84], r, 12.5, 21.5)
    for c in range(3): p.line([(102 + c * 90, y - 14), (102 + c * 90, y + 12 * 21.5 + 6)], .6, 0, 130)
    for h, c, t in ((0, 0, 'for 5'), (1, 0, 'for 5'), (2, 1, '6 people'), (4, 2, 'reading grp'), (5, 0, 'chem set 3'), (5, 1, 'four'), (7, 2, 'for 8'), (8, 1, 'maths'), (8, 2, 'for 8')): p.hand(107 + c * 90, y + 21.5 * (h + 1), t, 12.5, 1 if c == 1 else 0)
    return p
def concert():
    p = Page(); p.box(0, 0, W, H, 1)
    for k in range(9): r = 34 + k * 21; p.d[1].arc([(W / 2 - r) * K, (236 - r) * K, (W / 2 + r) * K, (236 + r) * K], 180 + k * 9, 372 - k * 6, fill=0, width=int((9 - k * .5) * K))
    p.disc(W / 2, 236, 16, 1, 0); p.text(24, 392, 'STRINGS', 'M', 58, cut=True, fit=W - 48); p.text(24, 428, 'AT NOON', 'M', 40, cut=True, fit=W - 48); p.text(24, 456, 'Four players, forty minutes', 'c', 17, cut=True); p.text(24, 478, 'Every other Thursday, free, come as you are', 'c', 14.5, cut=True); return p
def film():
    p = Page(); p.box(0, 0, W, 300, 0, 235); p.disc(278, 96, 48, 0, 20); p.poly([(0, 300), (0, 214), (52, 214), (52, 168), (88, 168), (88, 230), (130, 230), (130, 130), (156, 112), (182, 130), (182, 246), (236, 246), (236, 190), (290, 190), (290, 262), (W, 262), (W, 300)], 1)
    for x, y in [(x, y) for x in range(138, 180, 11) for y in range(142, 240, 17)] + [(x, y) for x in range(242, 288, 11) for y in range(202, 256, 16)] + [(x, y) for x in range(8, 50, 11) for y in range(226, 290, 17)]:
        if (x * 7 + y * 13) % 5: p.box(x, y, x + 5, y + 8, 1, 0); p.box(x, y, x + 5, y + 8, 0, 0)
    p.text(24, 348, 'NIGHT', 'o', 56); p.text(166, 348, 'WINDOWS', 'o', 56, 1, fit=W - 190); p.text(24, 374, 'six films in which nobody sleeps', 'g', 20); p.line([(24, 388), (W - 24, 388)], 1.2); y = 410
    for a, b in (('Tuesdays, 7 pm', 'Room 511'), ('Black and white, with subtitles', 'one hour thirty'), ('Bring a cushion, the seats are old', 'free')): p.text(24, y, a, 'c', 14.5); p.text(W - 24, y, b, 'C', 14.5, al='r'); y += 23
    foot(p, 'After the last one we choose what comes in spring.'); return p
def tutor():
    p = Page(); p.text(W / 2, 66, 'STUCK ON', 'M', 40, al='c'); p.text(W / 2, 112, 'CALCULUS?', 'M', 47, 1, al='c'); X = [60 + t for t in range(0, 276, 3)]; p.line([(50, 240), (346, 240)], 1.6); p.line([(66, 262), (66, 136)], 1.6); p.line([(x, 206 - 52 * math.sin((x - 60) * .034) - (x - 60) * .10) for x in X], 3, 1); p.line([(110, 118 + 40), (230, 196)], 1.6)
    p.para(38, 292, W - 76, 'We sit down with the sheet of the week and do not get up before it is done. Limits, series, integrals, also from the beginning. Mondays and Wednesdays from six to eight, in the room at the end of the corridor.', 'c', 16); p.text(W / 2, 404, 'Nothing to pay, nothing to sign.', 'C', 17, al='c'); p.line([(0, 430), (W, 430)], .8, 0, 120)
    for k in range(9):
        x = k * W / 9; p.line([(x, 430), (x, H)], .8, 0, 120); q = Image.new('L', (80 * K, 40 * K), 0); d = ImageDraw.Draw(q); d.text((3 * K, 16 * K), 'calculus', font=font('C', 13), fill=255, anchor='ls'); d.text((3 * K, 31 * K), 'Mon Wed 6 pm', font=font('c', 10.5), fill=255, anchor='ls'); p.im[0].paste(255, (int((x + 3) * K), 432 * K), q.rotate(90, expand=True))
    return p
def lost():
    p = Page(); p.text(30, 58, 'Found', 'g', 50); p.text(30, 82, 'ask for it at the desk and say what it looks like', 'g', 16.5, fit=W - 60); p.box(30, 94, W - 30, 96, 1); y = 128
    for a, b in (('Umbrella, black, wooden handle', 'stairs'), ('One glove, grey, left', '3rd floor'), ('Charger with a long white cord', 'Room 402'), ('Water bottle, green, stickers', 'lounge'), ('Glasses in a brown case', 'reading room'), ('Scarf, red and blue', 'Room 210'), ('Set of keys, four, blue tag', 'lift'), ('Notebook, squared, half full', 'Room 402'), ('Another umbrella', 'stairs')): p.hand(34, y, a, 14.5, 0, .003); p.hand(280, y, b, 12, 1); p.line([(30, y + 7), (W - 30, y + 7)], .6, 0, 120); y += 32
    foot(p, 'What nobody has asked for by the end of term is given away.'); return p
def talks():
    p = Page(); p.box(24, 24, 78, 30, 1); p.text(24, 66, 'Talks this term', 'g', 40); p.text(24, 90, 'Thursdays at ten past four, tea from half past three', 'g', 17, fit=W - 48); y = 124
    for a, b, c in (('Sep 17', 'What rivers remember', '301'), ('Oct 1', 'A short history of the index card', '301'), ('Oct 15', 'Counting birds from the roof', '614'), ('Oct 29', 'Glass, sand and patience', '301'), ('Nov 12', 'Why maps lie, and when they should', '301'), ('Dec 3', 'Small numbers, large mistakes', '614'), ('Dec 10', 'Open evening: bring a question', '301')): p.text(24, y, a, 'C', 14.5, 1); p.text(88, y, b, 'g', 17.5, fit=242); p.text(W - 24, y, c, 'C', 14, al='r'); p.line([(24, y + 11), (W - 24, y + 11)], .6, 0, 120); y += 36
    p.para(24, y + 8, W - 48, 'Forty minutes, then questions. Everybody is welcome, also those who only want the tea. The rooms can be reached without a step from the north side.', 'g', 15); foot(p, 'Papers and slides: at the office, second door on the left.'); return p
def tandem():
    p = Page(); p.box(28, 30, 230, 128, 1, r=22); p.poly([(70, 120), (60, 158), (108, 124)], 1); p.text(129, 92, 'Hola?', 'M', 42, cut=True, al='c'); p.box(176, 142, 368, 234, 0, line=3, r=22); p.poly([(306, 230), (330, 262), (276, 232)], 0); p.text(272, 202, 'Hello!', 'M', 42, al='c'); p.text(28, 306, 'Half an hour each way', 'C', 29, fit=W - 56)
    p.para(28, 336, W - 56, 'You help me with my Spanish, I help you with your English. Also French, Mandarin, Arabic, Korean and Portuguese. We meet on Fridays at five by the tables in the lounge. No books, only coffee.', 'c', 16.5); foot(p, 'Beginners are the best partners.'); return p
def calendar():
    p = Page(); p.box(0, 0, W, 190, 1); p.d[1].ellipse([250 * K, 30 * K, 330 * K, 110 * K], fill=0); p.poly([(0, 190), (0, 150), (70, 84), (130, 140), (190, 98), (280, 160), (330, 128), (W, 170), (W, 190)], 0, 200); p.text(24, 232, 'OCTOBER', 'M', 34); X = [30 + k * 50 for k in range(7)]
    for x, t in zip(X, 'MTWTFSS'): p.text(x + 18, 262, t, 'C', 15, 1, al='c')
    for d in range(1, 32):
        k = d + 2; x, y = X[k % 7], 270 + (k // 7) * 44; p.box(x, y, x + 46, y + 40, 0, 130, 0, .8); p.text(x + 5, y + 16, str(d), 'c', 14.5)
    for d, t in ((6, 'quiz'), (14, 'dentist'), (20, 'rent'), (27, 'quiz')): k = d + 2; p.hand(X[k % 7] + 3, 270 + (k // 7) * 44 + 34, t, 11, 0)
    k = 16 + 2; p.disc(X[k % 7] + 13, 270 + (k // 7) * 44 + 11, 13, 1, line=2.4); return p
def printing():
    p = Page(); head(p, 'PRINTER', 'second try, then ask', 'o', 74, 38); y = 104; T = [('Nothing comes out', 'Tray 2 is empty. Paper stands under the table, letter size, print side down.'), ('It asks for your card', 'Hold it to the left of the screen until it chirps, then choose your job.'), ('It eats the paper', 'Open the flap at the back. Pull slowly, with both hands, in the direction of the arrow.'), ('It is pale', 'Shake nothing. Write the hour on this sheet and use the one on the next floor.')]
    for a, b in T: p.text(28, y, a, 'C', 17.5, 1); y = p.para(28, y + 20, W - 56, b, 'c', 14.5) + 12
    p.box(28, y - 4, W - 28, H - 44, 0, 160, 0, .9)
    for k, t in enumerate(('Mo 14:20 pale', 'Tu 9:05 pale again', 'Tu 16:40 new drum, thanks!')): p.hand(38, y + 16 + k * 20, t, 13.5, 1)
    foot(p, 'Two sides, black: the first hundred each month are free.'); return p
def door():
    p = Page(); p.box(26, 26, W - 26, H - 26, 1, r=16); p.box(38, 38, W - 38, H - 38, 1, 0, 10); p.text(W / 2, 128, 'PLEASE', 'o', 56, al='c'); p.text(W / 2, 214, 'USE THE', 'o', 56, al='c'); p.text(W / 2, 300, 'OTHER DOOR', 'o', 62, 1, al='c'); p.line([(100, 372), (286, 372)], 17); p.poly([(268, 338), (322, 372), (268, 406)]); p.text(W / 2, 448, 'This one is being repaired. Thank you.', 'c', 17, al='c'); return p
def measured():      # a measured drawing for the walls of architects and historians: a small gate of our own invention, elevation above, plan below
    p = Page(); L, G = W / 2, 292
    def ln(q, w=1., v=235): p.line(q, w, 0, v)
    for k in range(4): ln([(40 - k * 4, G + k * 6), (W - 40 + k * 4, G + k * 6)], 1.1)
    for x in (72, 128, W - 128, W - 72):      # columns: drums that swell a little, base, neck, capital
        for q in (-1, 1): ln([(x + q * (11 - 2.2 * (t / 10) ** 1.8), G - 12 - t * 14.4) for t in range(11)], 1.3)
        for q in range(-3, 4): u = math.sin(q * .42); ln([(x + u * 11, G - 13), (x + u * 8.6, G - 154)], .55, 120 + 45 * max(0, q))
        for e, (r, h) in enumerate(((14.5, 0), (14.5, 5), (12.5, 6), (12.5, 11))): ln([(x - r, G - h), (x + r, G - h)], 1)
        for r, h in ((9.6, 158), (9.6, 163), (13, 170), (15, 171), (15, 176)): ln([(x - r, G - h), (x + r, G - h)], 1)
        ln([(x - 9.6, G - 163), (x - 13, G - 170)]); ln([(x + 9.6, G - 163), (x + 13, G - 170)])
    for h, a in ((177, 58), (187, 58), (197, 58), (199, 56), (216, 56), (219, 50), (223, 46), (228, 44)): ln([(a, G - h), (W - a, G - h)], 1.1)
    for k in range(32): x = 64 + k * (W - 128) / 31; ln([(x, G - 213), (x, G - 203)], .8, 170)
    for d in (0, 6, 9): ln([(44 + d * 2.6, G - 228 - d * .3), (L, G - 268 + d * 1.1), (W - 44 - d * 2.6, G - 228 - d * .3)], 1.2)
    p.disc(L, G - 243, 8, 0, 235, 1.2); p.disc(L, G - 243, 4.5, 0, 160, .8)
    ln([(L - 42, G), (L - 42, G - 100)] + [(L - 42 * math.cos(a), G - 100 - 42 * math.sin(a)) for a in [k * math.pi / 24 for k in range(25)]] + [(L + 42, G)], 1.5); ln([(L - 49, G), (L - 49, G - 100)] + [(L - 49 * math.cos(a), G - 100 - 49 * math.sin(a)) for a in [k * math.pi / 24 for k in range(25)]] + [(L + 49, G)], .9)
    for k in range(1, 12): a = k * math.pi / 12; ln([(L - 42 * math.cos(a), G - 100 - 42 * math.sin(a)), (L - 49 * math.cos(a), G - 100 - 49 * math.sin(a))], .8)
    for r in range(13): y = G - r * 13; [ln([(a, y), (b, y)], .5, 105) for a, b in ((86, 114), (142, L - 49), (L + 49, W - 142), (W - 114, W - 86)) if b > a]
    y0 = 352; q = []      # plan: walls cut and filled, columns round
    for a, b in ((60, L - 42), (L + 42, W - 60)): p.box(a, y0, b, y0 + 34, 0, 205)
    for x in (72, 128, W - 128, W - 72): p.disc(x, y0 + 60, 11, 0, 205); p.box(x - 14.5, y0 + 45.5, x + 14.5, y0 + 74.5, 0, 220, 0, 1)
    for k in range(4): p.box(50 - k * 5, y0 - 8, W - 50 + k * 5, y0 + 82 + k * 7, 0, 200, 0, .9)
    ln([(L, 14), (L, 470)], .6, 95)
    y = 484
    ln([(72, y), (W - 72, y)], .8)
    for x, t in ((72, None), (128, '1.90'), (W - 128, '4.80'), (W - 72, '1.90')): ln([(x - 4, y + 4), (x + 4, y - 4)], 1.2); ln([(x, y - 12), (x, y + 5)], .6)
    for x, t in ((100, '1.90'), (L, '4.80'), (W - 100, '1.90')): p.text(x, y - 3, t, 'g', 10.5, al='c')
    ln([(24, G), (24, G - 228)], .8); [ln([(20, h), (28, h)], 1.1) for h in (G, G - 177, G - 228)]; p.text(30, G - 84, '6.02', 'g', 10); p.text(30, G - 206, '1.73', 'g', 10)
    p.text(W - 24, 505, 'A garden gate, elevation and plan. One to fifty.', 'g', 13, al='r'); return p
def prose():      # columns of a scientific poster and of reports, read at the scale of a letter
    p = Page(); T = ['Methods', 'Samples were taken every six hours for eleven days and kept at four degrees. We weighed each twice and used the mean; where the two differed by more than one per cent both were set aside and taken again. The bath was stirred by hand for the first run and by motor afterwards, which made no difference that we could find.', 'Results', 'The curve rises quickly, bends near the third day and is flat from the seventh. Doubling the amount moves the bend by half a day, not more. Below twelve degrees nothing happened at all, for as long as we had the patience to look.', 'What it means', 'If the slow step is at the surface, a finer powder should help, and it does. If it were in the middle, stirring would matter, and it does not. We think the simple model is enough, and list three ways in which it could be wrong.', 'Next', 'Longer runs, a second instrument, and somebody else who tries it from the text alone.']
    y = 24
    for k, t in enumerate(T): y = (p.text(12, y + 4, t, 'C', 15.5, 1), y + 22)[1] if k % 2 == 0 else p.para(12, y, W - 24, t, 'c', 13.4, 1.3, just=True) + 8
    # below: names for the backs of books, eight in cells of 198 by 17 from 418 on, and twelve pieces of shelf marks, 33 by 17
    for k, (t, f) in enumerate((('THE TIDAL YEAR', 'z'), ('Letters from the Coast', 'g'), ('ON GLASS AND SALT', 'o'), ('A Short History of Roads', 'C'), ('TEN LECTURES ON FORM', 'z'), ('Rivers and Their Towns', 'g'), ('NUMBER AND PATTERN', 'o'), ('The Winter Garden', 'g'))): x, y = 99 + (k % 2) * 198, 418 + (k // 2) * 17; z = 15.5 if f in 'gC' else 13; p.text(x, y + 13, t, f, z, al='c', fit=186)
    for k, t in enumerate(('QA', 'PR', 'HC', 'DS', '76.3', '2831', '106', '740', 'B41', 'L58', 'M2', '1964')): p.text(16.5 + k * 33, 418 + 68 + 13, t, 'C', 13.5, al='c', fit=30)
    return p
def plots():      # eight drawings for posters, 190 by 125 each: growth, bars, points, waves, a histogram, a map of heights, a lattice, an instrument
    p = Page(); T = ('Growth at three temperatures', 'Yield by batch, two instruments', 'Each point is one sample', 'The signal after the pulse', 'Sizes of four hundred grains', 'Height of the surface, in microns', 'Where the atoms sit', 'The instrument, not to scale')
    for k in range(8):
        x, y = 6 + (k % 2) * 195, 4 + (k // 2) * 127; B, R = y + 96, x + 184
        if k not in (5, 6, 7):
            p.line([(x + 20, y + 3), (x + 20, B), (R, B)], 1.4)
            for e in range(5): p.line([(x + 17, y + 8 + e * 20), (x + 20, y + 8 + e * 20)], 1); p.text(x + 15, y + 11 + e * 20, str((8, 80, 12, 4, 60)[k] * (4 - e) // 4), 'c', 8.5, al='r')
            for e in range(6): p.text(x + 32 + e * 28, B + 10, str(e * (3, 1, 2, 5, 10)[k] + (k == 1)), 'c', 8.5, al='c')
        if k == 0: [p.line([(x + 20 + t, B - (84 - 14 * c) * (1 - math.exp(-t / (26 + 24 * c)))) for t in range(0, 162, 3)], 1.9, c % 2) for c in range(3)]
        if k == 1: [p.box(x + 25 + b * 27 + q * 10, B - v * (1 - .22 * q), x + 34 + b * 27 + q * 10, B, 1 - q, 255 - 75 * q) for b, v in enumerate((38, 57, 80, 72, 88, 50)) for q in (0, 1)]
        if k == 2: [p.disc(x + 27 + r * 3.7, B - 8 - r * 1.85 + p.rnd.gauss(0, 7), 2.1, r % 2) for r in range(41)]; p.line([(x + 24, B - 6), (R - 4, B - 86)], 1, 0, 170)
        if k == 3: [p.line([(x + 20 + t, y + 22 + 27 * c + 15 * math.sin(t * .13 + c) * math.exp(-t / 120)) for t in range(0, 162, 2)], 1.6, c % 2) for c in range(3)]
        if k == 4:
            for b in range(18): v = 82 * math.exp(-((b - 6.4) / 3.7) ** 2) * (1 + p.rnd.uniform(-.13, .13)) + 2; p.box(x + 24 + b * 8.7, B - v, x + 31.4 + b * 8.7, B, 1, 215)
            p.line([(x + 24 + t, B - 82 * math.exp(-((t / 8.7 - 6.9) / 3.8) ** 2) - 2) for t in range(0, 158, 3)], 1.5)
        if k == 5:      # lines of equal height round two summits
            hf = lambda u, v: math.exp(-((u - .32) ** 2 * 9 + (v - .46) ** 2 * 11)) + .74 * math.exp(-((u - .74) ** 2 * 16 + (v - .60) ** 2 * 9)) + .10 * math.sin(u * 7 + 1) * math.cos(v * 5)
            n = np.array([[hf(a / (176 * K), b / (98 * K)) for a in range(176 * K)] for b in range(98 * K)]); q = n * 11; g = np.hypot(*np.gradient(q)) + 1e-6; line_ = np.clip(1.6 - np.abs(q - np.round(q)) / g, 0, 1)
            p.im[1].paste(Image.fromarray((np.clip(n, 0, 1) ** 1.3 * 190).astype(np.uint8)), (int((x + 6) * K), int((y + 3) * K))); p.im[0].paste(Image.fromarray((line_ * 210).astype(np.uint8)), (int((x + 6) * K), int((y + 3) * K))); p.box(x + 6, y + 3, x + 182, y + 101, 0, 255, 0, 1.2)
        if k == 6:
            at = [(x + 16 + a * 22 + (b % 2) * 11, y + 14 + b * 19) for b in range(5) for a in range(8) if x + 16 + a * 22 + (b % 2) * 11 < R - 6]
            for a in at:
                for c in at:
                    if a < c and math.hypot(a[0] - c[0], a[1] - c[1]) < 23: p.line([a, c], 1.1, 0, 170)
            for e, a in enumerate(at): p.disc(*a, 6.2 if e % 3 else 4.2, 0, 0 if e % 3 else 255); p.disc(*a, 6.2 if e % 3 else 4.2, 1, 255 if e % 3 else 0)
            p.disc(*at[19], 11, 0, 255, 1.4)
        if k == 7:
            p.box(x + 8, y + 40, x + 40, y + 62, 1); p.line([(x + 40, y + 51), (x + 128, y + 51)], 1.4); p.line([(x + 74, y + 36), (x + 92, y + 66)], 3); p.line([(x + 83, y + 51), (x + 83, y + 12)], 1.4, 1); p.box(x + 70, y + 4, x + 96, y + 14, 0, 215); p.disc(x + 112, y + 51, 12, 0, 255, 1.4); p.box(x + 128, y + 34, x + 146, y + 68, 0, 200); p.line([(x + 146, y + 51), (x + 158, y + 51), (x + 158, y + 78)], 1.4); p.box(x + 144, y + 78, x + 176, y + 98, 1, 255, 3)
            for t, a, b in (('lamp', 24, 76), ('mirror', 104, 32), ('lens', 112, 78), ('sample', 137, 28), ('counter', 120, 94), ('second path', 124, 13)): p.text(x + a, y + b, t, 'c', 9.5, al='c')
        p.text(x + 6, y + 119, T[k] + '.', 'C', 10.5, fit=176)
    return p
def labels():      # eight at 198 by 128: 0 band of an extinguisher, 1 its tag, 2 fire alarm, 3 lift, 4 paper, 5 bottles, 6 rest, 7 push to open
    S = Page()
    def sub(k, f): q = Page(198, 128); f(q); [S.im[i].paste(q.im[i], ((k % 2) * 198 * K, (k // 2) * 128 * K)) for i in range(2)]
    def a(q): q.box(0, 0, 198, 26, 0); q.text(99, 19, 'ABC  DRY POWDER', 'v', 16, al='c', v=0); [(q.disc(26 + e * 49, 47, 13, 0, line=2), q.text(26 + e * 49, 52, 'PASS'[e], 'M', 16, al='c'), q.text(26 + e * 49, 71, ('pull', 'aim', 'squeeze', 'sweep')[e], 'C', 9.5, al='c')) for e in range(4)]; q.para(8, 85, 182, 'Two to three metres away. Good for wood, liquids and live wires. Recharge after any use. Keep between -40 and 49 degrees.', 'c', 8.6, 1.2)
    def b(q): q.box(3, 3, 195, 125, 0, line=1.6, r=6); q.disc(14, 64, 4, 0, line=1.6); q.text(28, 22, 'INSPECTED', 'v', 14); [q.text(30 + (e % 6) * 27, 44 + (e // 6) * 20, ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')[e], 'c', 11.5) for e in range(12)]; [q.hand(33 + (e % 6) * 27, 46 + (e // 6) * 20, 'x', 17, 1) for e in range(10)]; q.line([(28, 98), (186, 98)], .7, 0, 150); q.hand(30, 95, 'ok, needle green', 12, 1); q.text(28, 116, 'Do not remove', 'c', 10.5)
    def c(q): q.box(0, 0, 198, 128, 1); q.text(99, 50, 'FIRE', 'v', 46, cut=True, al='c'); q.box(18, 62, 180, 96, 1, 0, 4); q.text(99, 87, 'PULL DOWN', 'v', 24, 1, al='c'); q.text(99, 116, 'then leave by the stairs', 'C', 13, cut=True, al='c')
    def d(q): q.text(99, 28, 'LIFT', 'v', 24, al='c'); q.text(99, 48, '12 persons, 900 kg', 'c', 15, al='c'); q.line([(20, 58), (178, 58)], 1); q.text(99, 78, 'In case of fire use the stairs', 'C', 12.5, al='c'); q.text(99, 98, 'Stuck? Press the bell and wait.', 'c', 12, al='c'); q.text(99, 114, 'Somebody will answer.', 'c', 12, al='c')
    def bin_(t, u):
        def f(q): q.box(0, 0, 198, 128, 1); q.text(99, 62, t, 'M', 34, cut=True, al='c', fit=182); q.text(99, 88, u, 'C', 14, cut=True, al='c', fit=182); [q.d[1].arc([(99 - 9) * K, (106 - 9) * K, (99 + 9) * K, (106 + 9) * K], s, s + 88, fill=0, width=3 * K) for s in (0, 120, 240)]
        return f
    def h(q): q.box(0, 0, 198, 128, 1, r=10); q.disc(46, 58, 28, 1, 0, line=4); q.disc(50, 32, 6, 1, 0); q.line([(50, 40), (51, 58), (66, 58), (74, 78)], 6, 1, 0); q.text(130, 54, 'PUSH', 'v', 27, cut=True, al='c'); q.text(130, 78, 'TO OPEN', 'v', 20, cut=True, al='c'); q.text(99, 114, 'the door opens by itself', 'C', 13, cut=True, al='c')
    for k, f in enumerate((a, b, c, d, bin_('PAPER', 'and flat cardboard'), bin_('BOTTLES', 'glass, tins, plastic'), bin_('THE REST', 'what fits nowhere else'), h)): sub(k, f)
    return S
def bottles():      # twelve at 132 by 128, what is in the bottle and no maker: 0 red, 1 white, 2 sparkling, 3 port, 4 whiskey, 5 gin, 6 rum, 7 vodka, 8 vermouth, 9 orange liqueur, 10 tequila, 11 cordial
    S = Page()
    def frame(q, line=1.2, twice=True, r=0): q.box(5, 5, 127, 123, 1, line=line, r=r); twice and q.box(9, 9, 123, 119, 1, line=.6, r=r)
    def vine(q, y): q.line([(34 + e * 2, y + 3 * math.sin(e * .42)) for e in range(33)], 1, 1); [q.disc(38 + e * 9.4, y + (5 if e % 2 else -5), 2.6, 1) for e in range(7)]
    def hill(q, y): [q.line([(20 + e * 2, y - h * math.exp(-((e - c) / w) ** 2)) for e in range(47)], 1, 1) for h, c, w in ((26, 14, 9), (19, 31, 11), (8, 24, 20))]; [q.line([(22 + e * 11, y + 8), (30 + e * 9.2, y)], .7, 1) for e in range(9)]; q.line([(20, y), (112, y)], .9, 1)
    def small(q, a, b='750 ml', y=114): q.text(16, y, a, 'c', 8.6); q.text(116, y, b, 'c', 8.6, al='r')
    def red(q): frame(q); hill(q, 46); q.text(66, 72, 'RED WINE', 'z', 17, al='c', fit=104); q.text(66, 88, 'dry, from old vines', 'g', 12, al='c'); q.line([(40, 96), (92, 96)], .8, 1); small(q, '13% vol')
    def white(q): q.box(0, 0, 132, 12, 1); q.box(0, 116, 132, 128, 1); vine(q, 30); q.text(66, 66, 'White Wine', 'g', 24, al='c', fit=112); q.text(66, 84, 'cool slopes, picked late', 'g', 11, al='c'); small(q, '12% vol', y=108)
    def spark(q): q.disc(66, 60, 50, 1, line=1.6); q.disc(66, 60, 45, 1, line=.7); q.text(66, 58, 'BRUT', 'z', 27, al='c'); q.text(66, 74, 'sparkling wine', 'g', 13, al='c'); [q.disc(46 + e * 8, 22 + 4 * ((e * 7) % 3), 1.2 + .5 * (e % 3), 1) for e in range(6)]; q.text(66, 90, '12% vol', 'c', 8.6, al='c'); q.text(66, 122, '750 ml', 'c', 9, al='c')
    def port(q): q.box(0, 0, 132, 128, 1); q.box(7, 7, 125, 121, 1, 0, line=1.2); q.text(66, 56, 'TAWNY', 'z', 27, cut=True, al='c', fit=108); q.text(66, 78, 'PORT', 'z', 20, cut=True, al='c'); q.text(66, 98, 'ten years in wood', 'g', 13, cut=True, al='c'); q.text(66, 114, '20% vol  750 ml', 'c', 8.6, cut=True, al='c')
    def rye(q): frame(q, 2, True, 6); q.text(66, 30, 'STRAIGHT', 'v', 11, 1, al='c'); q.box(5, 38, 127, 74, 0); q.text(66, 65, 'RYE', 'M', 30, cut=True, al='c'); q.text(66, 90, 'WHISKEY', 'v', 17, al='c'); q.text(66, 103, 'four years in new oak', 'g', 10.5, al='c'); small(q, '45% vol', y=115)
    def gin(q): [q.line([(66, 40), (66 + 30 * math.cos(a * math.pi / 8), 40 + 30 * math.sin(a * math.pi / 8))], 1, 1) for a in range(16)]; q.disc(66, 40, 17, 1); q.disc(66, 40, 14, 1, 0); q.text(66, 45, 'dry', 'g', 16, al='c'); q.text(66, 101, 'GIN', 'o', 34, al='c'); small(q, '43% vol', y=118)
    def rum(q): q.box(0, 0, 132, 128, 0); q.box(6, 6, 126, 122, 0, 0, line=1); q.text(66, 48, 'DARK', 'v', 23, cut=True, al='c'); q.box(16, 57, 116, 60, 0, 0); q.text(66, 96, 'RUM', 'M', 38, cut=True, al='c'); q.text(66, 114, 'of molasses, 40% vol', 'c', 9.5, cut=True, al='c')
    def vodka(q): q.text(66, 62, 'VODKA', 'm', 31, al='c', fit=112); q.box(12, 72, 120, 76, 1); q.text(66, 92, 'of wheat, filtered twice', 'c', 10, al='c'); small(q, '40% vol', '1 l')
    def verm(q): q.box(0, 0, 132, 40, 1); q.text(66, 29, 'Vermouth', 'g', 25, cut=True, al='c'); [q.line([(66 + (e - 2.5) * 6, 89), (66 + (e - 2.5) * 15, 58 - 4 * (e % 2))], 1.2, 1) for e in range(6)]; [q.disc(66 + (e - 2.5) * 15, 56 - 4 * (e % 2), 4, e % 2) for e in range(6)]; q.text(66, 103, 'EXTRA DRY', 'v', 14, al='c'); small(q, '18% vol', y=118)
    def orange(q): q.disc(66, 46, 32, 1); q.disc(66, 46, 28, 1, 0, 1.4); [q.line([(66, 46), (66 + 26 * math.cos(a * math.pi / 5), 46 + 26 * math.sin(a * math.pi / 5))], 1.6, 1, 0) for a in range(10)]; q.text(66, 98, 'ORANGE', 'M', 20, al='c', fit=112); q.text(66, 113, 'liqueur of the peel, 40% vol', 'c', 8.6, al='c')
    def tequila(q): [q.poly([(66 + 4 * math.sin(a), 66), (66 + 44 * math.sin(a), 66 - 52 * math.cos(a)), (66 + 9 * math.sin(a + .5), 66)], e % 2 if e % 2 == 0 else 1) for e, a in enumerate([-1.25, -.85, -.45, 0, .45, .85, 1.25])]; q.text(66, 91, 'TEQUILA', 'v', 21, al='c'); q.text(66, 104, 'rested, all agave', 'g', 11, al='c'); small(q, '40% vol', y=118)
    def cordial(q): frame(q, 1.6, False, 10); vine(q, 28); q.text(66, 60, 'Elderflower', 'g', 20, 1, al='c', fit=104); q.text(66, 76, 'CORDIAL', 'v', 13, al='c'); vine(q, 92); small(q, 'no alcohol', '500 ml', 114)
    for k, f in enumerate((red, white, spark, port, rye, gin, rum, vodka, verm, orange, tequila, cordial)): q = Page(132, 128); f(q); [S.im[i].paste(q.im[i], ((k % 3) * 132 * K, (k // 3) * 128 * K)) for i in range(2)]
    return S
SHEETS = [extinguisher, exitplan, hands, quiet, recycle, hours, booking, concert, film, tutor, lost, talks, tandem, calendar, printing, door, measured, prose, plots, labels, bottles]
def main():
    o = np.zeros((2560, 2048, 3), np.uint8)
    for k, f in enumerate(SHEETS): x, y = (k % 5) * 408 + 6, (k // 5) * 512; q = f().out(); o[y:y + H, x:x + W, 0], o[y:y + H, x:x + W, 1] = np.asarray(q[0]), np.asarray(q[1])
    Image.fromarray(o).save(f'{R}/assets/type/pages.png', optimize=True); print('pages.png', os.path.getsize(f'{R}/assets/type/pages.png') / 1e6, 'MB')
    if '--look' in sys.argv:
        a, b = o[..., 0:1] / 255., o[..., 1:2] / 255.; C = np.zeros((2560, 2048, 3)); P = [(30, 70, 140), (170, 40, 36), (30, 110, 84), (190, 110, 20), (90, 50, 120)]
        for k in range(25): C[(k // 5) * 512:(k // 5) * 512 + 512, (k % 5) * 408:(k % 5) * 408 + 408] = P[(k * 3) % 5]
        c = 246 * (1 - b) + C * b; c = c * (1 - a) + 24 * a; Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(sys.argv[sys.argv.index('--look') + 1])
main()
