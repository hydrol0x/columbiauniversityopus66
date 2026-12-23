import re
f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# --- walk west of the lawn
rep('add("palestone", "south", R(-54.9, -143.5, -45.7, -143.15))','add("palestone", "south", R(-54.9, -143.5, -45.4, -143.15))')
rep('add("palestone", "south", R(-54.9, -138.85, -50.3, -138.3))','add("palestone", "south", R(-54.9, -138.85, -50.4, -138.3))')
rep('add("palestone", "south", R(-50.8, -190.0, -50.35, -138.3)); add("palestone", "south", R(-50.35, -138.3, -49.25, -137.9))','add("palestone", "south", R(-50.75, -190.0, -50.45, -138.3)); add("palestone", "south", R(-50.45, -138.3, -49.25, -137.9))')
rep('add("palestone", "south", R(-45.9, -189.6, -45.5, -143.3)); add("palestone", "south", R(-45.9, -203.4, -44.3, -189.3))','add("palestone", "south", R(-45.4, -189.6, -45.08, -143.3)); add("palestone", "south", R(-45.4, -203.4, -44.3, -189.3))')
rep('R(-52.0, -164.1, -50.8, -162.9)','R(-52.0, -164.1, -50.75, -162.9)'); rep('R(-45.5, -163.3, -43.4, -161.4)','R(-45.1, -163.7, -43.6, -161.1)')
rep('R(-51.45, -189.2, -50.8, -148.3)','R(-51.45, -189.2, -50.74, -148.3)')
rep('R(-45.5, -204.2, -11.9, -143.2)','R(-45.1, -204.2, -11.9, -143.2)')
rep('RAISED = [((-46.2, -190.5, -45.2, -143.0), .30, (.05, .30)), ((44.6, -203.35, 45.6, -143.0), .30, (.04, .10))]      # flush strips of the plan that the film shows as kerbs growing out of the walk (tour 1850, 1706): heights at the north and the south end',
 '''RAISED = [((-45.6, -190.5, -44.9, -143.0), .30, ((-190, .34), (-186, .32), (-183.5, .27), (-180.5, .14), (-178, .08), (-174, .03)), [150, 148, 142]),
          ((44.6, -203.35, 45.6, -143.0), .30, ((-203.4, .10), (-143, .04)), [168, 166, 162])]      # flush strips of the plan that the film shows as kerbs growing out of the walk (tour 1848 to 1862, 1706): heights along y, south to north, flush beyond them; colour
OWNKERBS = []      # kerbs laid by hand: (outer face, closed, width, height, colour); no kerb of their own under them''')
rep('for (x0, y0, x1, y1), kw, h in RAISED:','for (x0, y0, x1, y1), kw, h, tint in RAISED:')
i=s.index('                if (m[1] < n[1]) == (x < 0): m, n = n, m'); j=s.index('return\n',i)+7
s=s[:i]+'''                a, b = min(m[1], n[1]), max(m[1], n[1]); o = w / 2 if x < 0 else -w / 2; H = [q for q in h if a < q[0] < b]; at = lambda y: next((p[1] + (q[1] - p[1]) * (y - p[0]) / (q[0] - p[0]) for p, q in zip(h, h[1:]) if p[0] <= y <= q[0]), h[0][1] if y < h[0][0] else h[-1][1]); ys = [a, *(q[0] for q in H), min(b, h[-1][0])]
                for u, v in zip(ys, ys[1:]):
                    if v - u > .05: kerb_([(x - o, v), (x - o, u)] if x < 0 else [(x - o, u), (x - o, v)], kw, [round(at(v if x < 0 else u), 3), round(at(u if x < 0 else v), 3)], .03); EDGING[-1]["t"] = tint
                if b > h[-1][0] + .3: strip(x, h[-1][0], x, b, w, t=tint)
                return
'''+s[j:]
rep("[LineString(q).buffer(.7) for q in MIDKERBS] + [R(-10.7","[LineString(q).buffer(.7) for q in MIDKERBS] + [LineString(q + q[:1] if c else q).buffer(.3) for q, c, *_ in OWNKERBS] + [R(-10.7")
rep('for q in MIDKERBS: kerb_(q, .19','for q, c, kw, h, t in OWNKERBS: kerb_(q, kw, h, .03, c); EDGING[-1]["t"] = t\nfor e in EDGING:      # the stones along the walk between Butler and John Jay are greyer than those of College Walk (tour 1616, 1696)\n    if e["k"] == "strip" and "t" not in e and min(e["p"][0], e["p"][2]) > 44 and max(e["p"][0], e["p"][2]) < 76 and max(e["p"][1], e["p"][3]) < -143: e["t"] = [196, 195, 191]\nfor q in MIDKERBS: kerb_(q, .19')
# --- top of the steps before the sundial
rep('add("limestone", "south", R(-23.2, -123.55, 21.4, -119.85))','add("limestone", "south", R(-23.2, -123.55, 21.4, -120.7)); add("limestone", "walk", R(-23.2, -120.8, 21.4, -119.85))')
# --- east side
rep('add("mulch", "south", R(49.4, -143.4, 75.7, -145.0)); add("mulch", "south", R(49.4, -189.4, 50.7, -143.4)); add("mulch", "south", R(49.4, -207.9, 50.7, -192.9))','add("mulch", "south", R(49.2, -143.4, 75.7, -145.0)); add("mulch", "south", R(49.2, -189.4, 50.7, -143.4)); add("mulch", "south", R(49.2, -208.0, 50.7, -192.7))')
rep('add("mulch", "south", R(50.6, -193.8, 75.4, -192.8))','add("mulch", "south", R(50.6, -193.8, 75.4, -192.7))')
rep('add("ivy", "south", R(49.4, -224.2, 55.0, -207.9)); add("ivy", "south", R(49.4, -254.4, 55.4, -228.9))','add("ivy", "south", R(49.2, -224.6, 55.0, -207.9)); add("litter", "south", R(49.2, -254.6, 55.4, -227.9)); add("litter", "south", R(39.3, -211.4, 44.6, -208.4)); add("litter", "south", R(39.4, -223.4, 44.6, -211.3))')
rep(' + arc(9.0, 63, 117) + ',' + [(90.0, -183.5), (81.9, -183.5)] + '); rep(' + arc(9.0, 243, 297) + ',' + [(81.9, -198.5), (90.0, -198.5)] + ')
rep('(92.85, -223.2), (90.1, -226.2), (81.9, -226.2), (79.1, -223.2)])','(92.85, -223.7), (90.1, -226.7), (81.9, -226.7), (79.1, -223.7)])')
rep('(89.6, -223.2), (88.2, -226.3), (83.4, -226.3), (82.2, -223.2)','(89.6, -223.6), (88.2, -226.8), (83.4, -226.8), (82.2, -223.6)')
rep('add("granite", "south", MEM.buffer(4.06, 48))','add("granite", "south", MEM.buffer(4.06, 48)); add("concrete", "south", R(79.3, -227.9, 80.3, -226.85))')
rep('add(PB, "jjlawn", JJL); add("lawn", "jjlawn", JJL.buffer(-.45, join_style=2))','add("lawn", "jjlawn", JJL.buffer(-.1, join_style=2))')
rep('(74.6, -210.4), (47.9, -196)): pt("trash", x, y)','(74.6, -210.4), (90.58, -198.4), (91.03, -198.93), (91.49, -199.46)): pt("trash", x, y)')
rep('OWNKERBS = []      #','''GREYK = [170, 169, 166]; OWNKERBS = [([(92.85, -155.6), (92.85, -180.2), (90.0, -183.5), (81.9, -183.5), (79.1, -180.2), (79.1, -155.6), (81.9, -152.6), (83.55, -152.6)][::-1], False, .22, .05, GREYK), ([(88.35, -226.7), (90.1, -226.7), (92.85, -223.7), (92.85, -201.8), (90.0, -198.5), (81.9, -198.5), (79.1, -201.8), (79.1, -223.7), (81.9, -226.7), (83.25, -226.7)], False, .22, .05, GREYK),
            ([(58.5, -225.2), (72.9, -225.2), (72.9, -215.3), (58.5, -215.3)], True, .45, .13, [200, 188, 178]), ([(24.2, -204.1), (44.3, -204.1)], False, .32, [.10, .05], GREYK), ([(44.3, -208.4), (24.2, -208.4)], False, .32, [.05, .10], GREYK)]      # the court of the memorial, the lawn before John Jay, the ramp to the library
#''')
rep('iron("grate", 47.9, -139.1, 1.2, .45)','for x, y, w, d in ((45.3, -241.6, .6, .6), (48.55, -241.6, .6, .6), (85.9, -227.25, .55, .4)): iron("grate", x, y, w, d)      # tour 1616, 1544\niron("grate", 47.9, -139.1, 1.2, .45)')
# hedges west walk
rep('[-44.8, -189.0], [-44.8, -163.75]], 1.4, 1.1); hedge([[-44.8, -161.1], [-44.8, -143.9]','[-44.6, -189.0], [-44.6, -163.75]], 1.25, 1.1); hedge([[-44.6, -161.1], [-44.6, -143.9]')
rep('hedge([[-51.46, -187.6], [-51.46, -164.1]], 1.25, 1.1); hedge([[-51.46, -162.9], [-51.46, -148.4]], 1.25, 1.08)','hedge([[-51.3, -187.6], [-51.3, -164.1]], 1.2, 1.1); hedge([[-51.3, -162.9], [-51.3, -148.4]], 1.2, 1.08)')
rep('hedge([[75.15, -197.4], [75.15, -207.7]], .9, 1.0)','hedge([[75.15, -197.4], [75.15, -207.7]], .9, 1.0); hedge([[97.65, -195.1], [97.65, -205.9]], .95, .74)      # the last one before Wallach (1508)')
open(f,'w').write(s)
def ed(f,L):
    s=open(f).read()
    for a,b in L:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(f,'w').write(s)
ed('src/props.cpp',[('std::fabs(x) < 53 && y > -150 && y < -84 ? 3 : 1','std::fabs(x) < 53 && y > -119 && y < -84 ? 3 : 1')])
ed('src/b_winter.cpp',[('south = c.x > 47 && c.x < 77 && c.y > -212 && c.y < -140;','south = (c.x > 47 && c.x < 77 && c.y > -212 && c.y < -140) || (c.x > 97 && c.x < 98 && c.y > -207 && c.y < -194);')])
ed('src/area_southwest.cpp',[('vec2{-45.72f, -161.44f}, vec2{-44.48f, -161.44f}, vec2{-45.72f, -163.26f}, vec2{-44.48f, -163.26f}','vec2{-45.18f, -161.2f}, vec2{-44.05f, -161.2f}, vec2{-45.18f, -163.65f}, vec2{-44.05f, -163.65f}')])
ed('src/b_hartley.cpp',[
 ('{{98.8f, -192.45f}, {96.9f, -192.5f}, {95.9f, -193.0f}, {95.2f, -195.0f}, {95.2f, -203.5f}, {95.4f, -206.6f}, {96.4f, -207.2f}, {98.5f, -207.2f}}, 98.5f); hedgeRow(w, {97.65f, -195.1f}, {97.65f, -206.6f}, .95f, .72f);',
  '{{98.8f, -192.45f}, {96.9f, -192.5f}, {96.15f, -193.1f}, {95.65f, -195.0f}, {95.75f, -201.0f}, {96.05f, -206.1f}, {96.35f, -206.3f}, {98.5f, -206.3f}}, 98.5f, 0); lilyturf(w, {{95.9f, -195.0f}, {96.0f, -201.0f}, {96.25f, -206.1f}, {97.1f, -206.1f}, {97.1f, -194.6f}, {96.1f, -194.3f}}, .27f, {214, 226, 205});      // the hedge behind it is in the layout, for its winter film (1508)\n   '),
 ('m.tint = {214, 208, 200}; vec2 h = s * .06f;','m.tint = {182, 176, 166}; const float up = .08f; vec2 h = s * .06f;')])
s=open('src/b_hartley.cpp').read(); i=s.index('const float up = .08f; vec2 h'); j=s.index('\n',i); s=s[:i]+s[i:j].replace('.13f','up')+s[j:]; open('src/b_hartley.cpp','w').write(s)
