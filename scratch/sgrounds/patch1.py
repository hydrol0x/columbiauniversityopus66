f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# ---- south lawn, north strip and middle walks
i=s.index('add("limestone", "south", R(-23.2, -123.4, 21.4, -120))'); j=s.index('add("limestone", "land", R(-22.0, -56.76')
s=s[:i]+'''add("limestone", "south", R(-23.2, -123.55, 21.4, -119.85))
for x0, x1, y in ((-42.1, -23.6, -124.18), (21.8, 41.05, -124.48)): add("ivy", "south", R(x0, y, x1, -120.9)); add("limestone", "south", R(x0, y - .35, x1, y))      # the beds under College Walk's walls and the pale stone at their foot (aerial)
add("hex", "south", unary_union([R(-42.5, -128.6, 41.05, -124.5), R(-42.1, -124.6, -23.4, -124.53), R(-23.2, -124.9, 21.4, -123.55)])); add("palestone", "south", R(-42.55, -127.7, -42.1, -123.6))
add("hex", "south", R(-9.4, -204, 8.5, -123.8)); add("hex", "south", R(-11.9, -204, 9.8, -191.0))      # south of the beds the paving widens to the fences along the lawns (tour 1780)
# the planted strips along the middle walks and south of the walk under College Walk: raised beds behind granite kerbs 20 cm high, set back round each bench, open at the two gates, stepped back at the
# north corners for three bins. Places from the 2017 lidar and the aerial, shapes from seconds 150, 156, 158, 1316 and 1780
MIDBENCH = (-137.0, -152.3, -167.3, -182.6); MIDKERBS = []; MIDW, MIDE = -8.75, 7.85; MIR = lambda q: [(round(MIDW + MIDE - x, 3), y) for x, y in q][::-1]
for y0, y1 in ((-133.6, -132.0), (-161.2, -159.5)): add("concrete", "south", R(-10.8, y0, MIDW, y1)); add("concrete", "south", R(MIDE, y0, 10.3, y1))
for y0, y1 in ((-132.0, None), (-159.5, -133.6), (-191.2, -161.2)):
    c = [(-10.4, y0), (MIDW, y0)]
    for y in MIDBENCH[::-1]:
        if y0 < y < (y1 or -130): c += [(MIDW, y - 1.35), (-9.75, y - 1.35), (-9.75, y + 1.35), (MIDW, y + 1.35)]
    c += [(MIDW, y1), (-10.4, y1)] if y1 else [(MIDW, -130.2), (-9.15, -130.05), (-9.35, -129.4), (-9.9, -128.5), (-10.9, -127.7), (-11.9, -127.4), (-41.95, -127.4), (-41.95, -128.4)]
    for q in (c, MIR(c)):
        MIDKERBS.append(q); w = q[1][0] < 0; far = -10.55 if w else 10.1
        g = Polygon(q + [(far, q[-1][1]), (far, q[0][1])]) if y1 else Polygon(q + ([(-41.95, -129.35), (far, -129.35), (far, y0)] if w else [(far, y0), (far, -129.35), (41.05, -129.35)]))
        add("hex", "south", g); add("litter", "mwbed", g.buffer(-.1, join_style=2))
add("limestone", "south", R(-5.07, -190.5, 4.13, -130.0)); add("lawn", "south", R(-4.74, -190.2, 3.80, -130.35)); add("limestone", "south", R(MIDW, -130.35, MIDE, -130.0))
'''+s[j:]
rep('add("lawn", "south", unary_union([R(-45.5, -204.2, -10.6, -143.6), R(-42.5, -143.7, -10.6, -127.9)])); add("lawn", "south", R(9.6, -204.2, 41.0, -127.9)); add("lawn", "south", R(41.0, -203.4, 44.9, -142.6))',
 'add("lawn", "south", unary_union([R(-45.5, -204.2, -11.9, -143.2), R(-12.0, -191.2, -10.55, -143.2), R(-42.5, -143.3, -10.55, -129.3)])); add("lawn", "south", unary_union([R(9.8, -204.2, 41.05, -191.2), R(10.1, -191.3, 41.05, -129.3)])); add("lawn", "south", R(41.0, -203.4, 44.6, -142.75))\nadd("limestone", "south", R(41.05, -142.75, 41.4, -124.1)); add("limestone", "south", R(41.05, -142.75, 44.6, -142.4)); add("palestone", "south", R(39.9, -136.4, 41.05, -134.2)); add("mulch", "south", R(39.8, -136.4, 40.0, -134.2))      # pale border of the walk before Hamilton, sill of the gap in the hedge (tour 1316, 1320; aerial)')
# ---- walk east of the lawn
rep('''for x in (45.1, 49.2):                                          # pale borders of the walk, and the strips across it
    add(PB, "south", R(x - .2, -254.6, x + .2, -138.6))''','''for x, y in ((44.75, -142.4), (49.15, -138.6)):                 # pale borders of the walk, and the strips across it (tour 1696 and 1700; aerial)
    add(PB, "south", R(x - .2, -254.6, x + .2, y))''')
rep('add(PB, "south", R(46.35, -226.0, 47.85, -224.8))\nadd(PB, "south", R(44.9, -143.4, 75.6, -143.05)); add(PB, "south", R(49.0, -189.65, 75.6, -189.3)); add(PB, "south", R(49.0, -192.95, 75.6, -192.6))',
    'add(PB, "south", R(46.35, -226.6, 47.75, -225.2))\nadd(PB, "south", R(44.95, -143.7, 75.6, -143.35)); add(PB, "south", R(44.95, -189.43, 75.6, -189.08)); add(PB, "south", R(44.95, -192.83, 75.6, -192.48))\nfor y in (-229.2, -222.75, -208.14, -204.65): add(PB, "south", R(44.95, y - .2, 48.95, y + .2))\nfor y in (-206.35, -190.88): add("concrete", "south", R(46.33, y - .7, 47.67, y + .7))')
rep('add("concrete", "south", R(46.4, -250.6, 47.8, -249.5))','add("concrete", "south", R(46.33, -251.1, 47.67, -249.7))')
# ---- stairs from College Walk (2017 lidar: first and last risers; aerial)
rep('stair((-23.2, -123.4, 21.4, -120.3), "N", "south", "walk", "limestone")','stair((-23.2, -123.55, 21.4, -120.8), "N", "south", "walk", "limestone")')
rep('stair((-47.5, -122.6, -42.8, -120.1), "N", "south", "walk"); stair((41.6, -123.6, 47, -120.2), "N", "south", "walk")','stair((-47.5, -122.65, -42.8, -120.65), "N", "south", "walk"); STAIRS[-1]["tint"] = [214, 204, 194]; stair((41.4, -124.25, 47, -120.8), "N", "south", "walk"); STAIRS[-1]["tint"] = [214, 204, 194]')
rep('add("palestone", "walk", R(41.6, -120.26, 49.2, -118.95))','add("palestone", "walk", R(41.4, -120.8, 49.2, -119.7))')
# ---- hedges, from the 2017 lidar
rep('hedge([[-43.7, -203], [-43.7, -189.9], [-45.1, -189.0], [-45.1, -163.3]], 1.4, 1.15); hedge([[-45.1, -161.4], [-45.1, -144.1], [-42.25, -144.1], [-42.25, -135.5]], 1.4, 1.15); hedge([[-42.1, -134.3], [-42.1, -128.6], [-11.4, -128.6], [-11.4, -132.2]], 1.2, .95); hedge([[-11.4, -134.2], [-11.4, -159.1]], 1.2, .95); hedge([[-11.4, -161.1], [-11.4, -201.3]], 1.2, .95)',
 'hedge([[-43.75, -203], [-43.75, -189.9], [-44.8, -189.0], [-44.8, -163.75]], 1.4, 1.1); hedge([[-44.8, -161.1], [-44.8, -143.9], [-41.9, -143.9], [-41.9, -135.6]], 1.4, 1.12); hedge([[-41.9, -134.1], [-41.9, -128.05]], 1.4, 1.05); hedge([[-41.2, -128.72], [-9.98, -128.72], [-9.98, -132.0]], 1.05, .95); hedge([[-9.98, -133.7], [-9.98, -159.4]], 1.05, .95); hedge([[-9.98, -161.3], [-9.98, -191.2]], 1.05, .95)')
rep('hedge([[43.85, -203.0], [43.85, -160.3]], 1.7, 1.02); hedge([[43.85, -158.7], [43.85, -143.4], [40.4, -143.4], [40.4, -135.4]], 1.6, 1.0); hedge([[40.4, -133.9], [40.4, -128.6], [10.4, -128.6], [10.4, -132.2]], 1.2, .95); hedge([[10.4, -134.2], [10.4, -159.1]], 1.2, .95); hedge([[10.4, -161.1], [10.4, -201.3]], 1.2, .95)',
 'hedge([[43.78, -203.0], [43.78, -160.8]], 1.5, 1.02); hedge([[43.78, -158.95], [43.78, -143.55], [40.35, -143.55], [40.35, -136.5]], 1.35, 1.0); hedge([[40.35, -134.15], [40.35, -128.3]], 1.3, 1.0); hedge([[39.7, -128.9], [9.52, -128.9], [9.52, -132.0]], 1.08, .95); hedge([[9.52, -133.7], [9.52, -159.4]], 1.12, .95); hedge([[9.52, -161.3], [9.52, -191.2]], 1.12, .95)')
rep('hedge([[-51.1, -187.6], [-51.1, -164.1]], 1.35, 1.1); hedge([[-51.1, -162.9], [-51.1, -148.4]], 1.35, 1.08)','hedge([[-51.46, -187.6], [-51.46, -164.1]], 1.25, 1.1); hedge([[-51.46, -162.9], [-51.46, -148.4]], 1.25, 1.08)')
rep('hedge([[50.0, -188.9], [50.0, -160.3]], 1.2, 1.02); hedge([[50.0, -158.7], [50.0, -144.1], [72.9, -144.1]], 1.4, .97)','hedge([[49.95, -188.9], [49.95, -160.3]], 1.05, 1.02); hedge([[49.95, -158.7], [49.95, -144.1], [72.9, -144.1]], 1.2, .97)')
# ---- benches, bins, burlap
rep('for y in (-136.6, -152, -167.6, -182.6): pt("bench_stone", -10.0, y, 90); pt("bench_stone", 9.0, y, -90)\nfor x in (-37, -30, -23): pt("bench_stone", x, -127.2, 0)\nfor x in (22, 29, 36): pt("bench_stone", x, -127.2, 0)',
 'for y in MIDBENCH: pt("bench_stone", -9.35, y, 90); pt("bench_stone", 8.45, y, -90)\nfor x in (-37.1, -30.3, -23.2, 22.3, 29.1, 36.1): pt("bench_stone", x, -127.05, 0)      # before the kerb')
i=s.index('# low box between the benches of the middle walks, under burlap on the day of the tour'); j=s.index('# chain-and-post edging round the lawns')
s=s[:i]+'''for x, y in ((8.02, -129.1), (8.5, -128.55), (9.1, -128.1), (-8.95, -129.15), (-9.45, -128.55), (-10.05, -128.05), (8.16, -191.65), (8.8, -191.65), (9.42, -191.65), (-9.1, -191.65), (-9.74, -191.65), (-10.38, -191.65), (43.4, -142.05), (42.72, -142.05), (42.04, -142.05)): pt("trash", x, y)      # in threes at the corners of the middle walks and in the crook of the hedge before Hamilton (tour 158, 1326, 1780)
# low box between the benches of the middle walks, under burlap on the day of the tour
for x in (-9.28, 8.38):
    for y0, y1 in ((-191.0, -184.1), (-181.1, -168.8), (-165.8, -161.4), (-159.3, -153.8), (-150.8, -138.5), (-135.5, -133.8), (-131.9, -129.7)):
        n = max(1, round((y1 - y0) / 2.45))
        for i in range(n): pt("burlap", x, round(y0 + (y1 - y0) * (i + .5) / n, 2), 90, s=round((y1 - y0) / n / 2.6, 3))
'''+s[j:]
rep('for e in EDGING:      # broad flags between the ivy and the walk south of the lawn, and the drain in the mouth of the path (tour 1700)\n    if e["k"] == "strip" and e["p"][0] == e["p"][2] == 45.1 and -224 < min(e["p"][1], e["p"][3]) < -203: e["p"][0] = e["p"][2] = 44.98; e["w"] = .8; e["l"] = 1.35\niron("drain", 44.36, -206.3, .34, 3.4)','iron("drain", 44.32, -206.3, .34, 3.4)      # in the mouth of the path (tour 1700)')
rep('for q in MIDKERBS: kerb_(q, .19, .22, .03); EDGING[-1].update(taper=.5, t=[203, 199, 194])','for q in MIDKERBS: kerb_(q, .19, .20, .03); EDGING[-1].update(taper=.5, t=[203, 199, 194])')
open(f,'w').write(s)
