import re
p='src/b_fayerweather.cpp'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert a in t,a[:100]; t=t.replace(a,b,n)
R('for (float z : {50.60f - ZF, 56.68f - ZF}) put(w, s, "fw_garland", x, y, z);','put(w, s, "fw_garland", x, y, 50.0f - ZF, ST, .93f); put(w, s, "fw_garland", x, y, 56.12f - ZF, ST, .88f);')
i=t.index('    proto(w, "fw_stair"'); t=t[:i]+t[t.index('\n',i)+1:]
R('if (st == 0) ac = 0; else if','if (st == 0 || st == 5) ac = 0; else if')
R('    S.w = {{3.50f, 3,','''    E.w = {{3.47f, 3, sky, 0, 1}, {7.81f, 3, sky, 0, 1}, {3.47f, 2, sky, 0, 1}, {7.81f, 2, sky, 0, 1}, {3.47f, 1, dark, 0, 1}, {7.81f, 1, room, 2, 1}, {3.47f, 0, dark, 0, 4}, {7.81f, 0, dark, 0, 4}, {13.12f, 3, sky, 0, 0}, {33.33f, 3, sky, 0, 0},
           {18.40f, 3, sky, 0, 1}, {20.62f, 3, sky, 0, 1}, {25.82f, 3, sky, 0, 1}, {28.04f, 3, sky, 0, 1}, {18.30f, 2, sky, 0, 1}, {23.22f, 2, room, 0, 0}, {28.13f, 2, sky, 0, 1}, {18.30f, 1, dark, 0, 1}, {23.22f, 1, dark, 0, 1}, {28.13f, 1, dark, 0, 1}, {18.30f, 0, dark, 0, 2}, {23.22f, 0, dark, 0, 2}, {28.13f, 0, dark, 0, 16},
           {38.57f, 3, sky, 0, 1}, {42.87f, 3, sky, 0, 0}, {38.57f, 2, sky, 0, 1}, {42.87f, 2, sky, 0, 1}, {38.57f, 1, dark, 0, 1}, {42.87f, 1, dark, 0, 2}, {38.57f, 0, dark, 0, 16}, {42.87f, 0, dark, 0, 16}};
    S.w = {{3.50f, 3,''')
i=t.index('void belts(World& w)'); j=t.index('    for (size_t k = 0; k < O.size(); k++) { vec2 a = O[k]',i)
t=t[:i]+'''void belts(World& w) {      // two flat bands, a cornice in stones over them, black in its soffit
    MeshBuilder& b = w.st; b.frame({0, 0, ZF}); b.tint = ST; mas::stones(b, around(), true, {{0, 15.98f}, {.055f, 16.0f}, {.06f, 16.20f}, {.085f, 16.215f}, {.09f, 16.39f}}, L, 1.6f, .12f, 3); b.tint = {120, 111, 102}; run(b, around(), true, {{.09f, 16.39f}, {.115f, 16.405f}, {.12f, 16.52f}, {.15f, 16.56f}, {.20f, 16.60f}}, 0, L); b.tint = ST; mas::stones(b, around(), true, {{.20f, 16.60f}, {.225f, 16.63f}, {.24f, 16.67f}, {.24f, 16.75f}, {.21f, 16.775f}, {0, 16.81f}}, L, 1.5f, .55f, 5); off(w); }
void top(World& w) {
    MeshBuilder& b = w.st; auto O = around(); Path p{O, true}; const float e = EAVE; b.frame({0, 0, ZF}); b.tint = {168, 158, 144}; run(b, O, true, {{0, e}, {.035f, e + .01f}, {.045f, e + .08f}, {.09f, e + .13f}, {.10f, e + .16f}}, 0, L); b.tint = {58, 54, 52}; run(b, O, true, {{.10f, e + .16f}, {.10f, e + .42f}, {.54f, e + .425f}}, 0, L);      // soot between the modillions
    b.tint = {226, 220, 206}; mas::stones(b, O, true, {{.54f, e + .425f}, {.545f, e + .62f}, {.57f, e + .635f}, {.58f, e + .68f}, {.63f, e + .76f}, {.665f, e + .84f}, {.67f, e + .87f}}, L, 1.4f, .6f, 7);
    along(p, .69f, .10f, [&](vec2 q, float yaw) { w.put("fw_block", {q.x, q.y, ZF + e + .145f}, yaw, 0, 0, ST); });
    b.tint = CU; run(b, O, true, {{.67f, e + .87f}, {.70f, e + .875f}, {.73f, e + .895f}, {.742f, e + .93f}, {.73f, e + .965f}, {.70f, e + .985f}, {.69f, e + 1.0f}, {.45f, e + 1.03f}, {.10f, e + 1.06f}}, 0, C);
'''+t[j:]
R('PI); acro(XC - o, Y1 - o','PI); acro(XC - o, Y1 - o'); R('{}, .96f); }; const float o = .67f;','{}, .74f); }; const float o = .64f;')
R('hipRoof(w, rectPath(XW, YS, XE, YN), ze, .55f, (XE - XW) / 2 - .06f, 71.55f - ze, C, C, CU, CU);','copperHip(w, rectPath(XW, YS, XE, YN), ze, .55f, (XE - XW) / 2 - .06f, 71.55f - ze, .706f, CU);')
open(p,'w').write(t)
