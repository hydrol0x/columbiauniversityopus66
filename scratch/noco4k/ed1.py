p='src/b_noco.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:90]); assert n==0 or s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R("ZT = 104.49f, ZR = 105.39f","ZT = 104.34f, ZR = 105.64f")
R("const Tint ALU{194, 196, 201}, SHADE{76, 102, 96}, PALE{118, 162, 154}, GRAN{208, 238, 218}, MUL{176, 190, 192}","const Tint ALU{204, 204, 202}, SHADE{92, 124, 122}, FRIT{104, 138, 135}, GRAN{216, 190, 174}, MUL{228, 232, 231}")
R("f.panels(q[1], q[2], -.02f, .75f, ZT, 105.07f, 3.25f, ALU, NOB); f.panels(q[1], q[2], .16f, .6f, 105.07f, ZR, 6.5f, mul(ALU, .92f), 0);","f.panels(q[1], q[2], -.02f, .75f, ZT, 105.08f, 1.62f, ALU, NOB); f.panels(q[1], q[2], .06f, .6f, 105.08f, ZR, 1.62f, mul(ALU, .97f), 0);")
# fins
R("const float FS = .204f, BR = .235f;","const float FS = .204f, BR = .175f;")
R("b0 = .021f * m / D, b1 = .008f * m / D;","b0 = .046f * m / D, b1 = .040f * m / D;")
R("{0, -1, 0}, 246, 214, 214); if (m == 1)","{0, -1, 0}, 200, 120, 120); if (m == 1)")
R("ridge(q, b0, b1, base, tip, 255, open ? 200 : 186, m < 3);","ridge(q, b0, b1, base, tip, 240, open ? 170 : 120, m < 3);")
R("(BR + FS * .62f + .02f * (m - 1)) / D","(BR + FS * .72f + .02f * (m - 1)) / D")
R("q.dist[0] = 65; q.dist[1] = 170;","q.dist[0] = 125; q.dist[1] = 260;")
# louvres
R("k.post(u, u * u > .9f ? .05f : .035f, -.10f, .30f, 2.95f, 5.46f, 168, 170);","k.post(u, .035f, -.285f, .30f, 2.95f, 5.46f, 214, 210);")
R("{.05f, 1.55f}, {0, -1, 0}, 190, 90);","{.05f, 1.55f}, {0, -1, 0}, 225, 150);"); R("blade(z, -.10f, -.03f, .10f * m, 252, false);","blade(z, -.10f, -.03f, .135f * m, 255, false);")
# frame: joints beside every column and at both edges of every ledge
R("if (k == 'L' && r + 1 < R && !blank(at(r + 1, c))) f.panels(a, b,","if (k == 'L' && r + 1 < R && !blank(at(r + 1, c))) f.panels(a + .007f, b - .007f,")
R("f.panels(a, b, 0, .75f, zb - (r == 8","f.panels(a + .007f, b - .007f, 0, .75f, zb - (r == 8")
R("f.box(a1, b, 0, .75f, zb, zm - .006f, M_SASH, ALU, sk); f.box(a1, b, 0, .75f, zm + .006f, zt, M_SASH, mul(ALU, g.range(.975f, 1.015f)), sk);","const float zl = zb + (zb < 53.05f && r == 8 ? .72f : .42f); f.box(a1, b, 0, .75f, zb + .006f, zl - .006f, M_SASH, mul(ALU, g.range(.98f, 1.01f)), sk); f.box(a1, b, 0, .75f, zl + .006f, zm - .006f, M_SASH, ALU, sk); f.box(a1, b, 0, .75f, zm + .006f, zt - (r ? 0 : .006f), M_SASH, mul(ALU, g.range(.975f, 1.015f)), sk);")
# open bays on Broadway: dark glazing in four behind the fins
R("ALU); continue; }\n            const float s = (zt","ALU); if (f.yaw < 0) { const float p = (b - a) / 4, z0 = zb + lo + .01f, z1 = zt - .01f; for (int i = 0; i < 4; i++) f.put(\"nc_dim\", a + p * i, a + p * (i + 1), z0, z1, .40f, W1); for (int i = 0; i <= 4; i++) { const float u = clampf(a + p * i, a + .05f, b - .05f); f.box(u - .045f, u + .045f, .24f, .42f, z0, z1, M_SASH, ALU, NOB | 48); } } continue; }\n            const float s = (zt")
R('"ZZZNNNNZZ", "ZNZ      "}, 12','"ZZZNNNNOO", "ZNZ      "}, 12')
# strip windows: shades of one grey green, drawn bay by bay
R("int lamp = g.f() < .3f ? int(g.range(0, 3.99f)) : -1;","int lamp = g.f() < .2f ? int(g.range(0, 3.99f)) : -1; const float drawn = g.f() < .45f ? 1.f : g.f() < .5f ? .7f : .12f;")
R("float q = g.range(.85f, 1.1f), u = a + p * i;","float q = g.range(.95f, 1.04f), u = a + p * i;")
R("else if (g.f() < .42f) f.put(\"nc_tint\", u, u + p, z0, z1, .16f, mul({82, 94, 92}, q)); else f.put(\"nc_dim\", u, u + p, z0, z1, .16f, W1);","else if (g.f() < drawn) f.put(\"nc_tint\", u, u + p, z0, z1, .16f, mul({96, 108, 100}, q)); else { const float zs = z1 - g.range(.1f, .5f) * (z1 - z0); f.put(\"nc_tint\", u, u + p, zs, z1, .16f, mul({96, 108, 100}, q)); f.put(\"nc_dim\", u, u + p, z0, zs, .16f, W1); }")
# glass wall
i=s.index("// ---- the glass wall: 14 rows"); j=s.index("void glassWall(World& w) {")
s=s[:i]+'''// ---- the glass wall: 14 rows of panes (from the foot), 21 columns (from the south). s: bare glass before the stair; 0..9: tenths of the pane left open below a drawn shade.
// Rows 5 to 8 after a photograph from the plaza, the others after drone film; all shades are of one cloth, so that the wall is one even pale aqua
const char* OPEN[14] = {"sssss0355677055566644", "sssss0522433534433541", "sssss0000006022510000", "sssss0010003102473200", "sssss0002200601000000", "ssssssss5310060000000", "000040000057002228888",
                        "333110781780061623936", "289999990669977000355", "866619010011126888934", "488817522672200000873", "840321292801456634334", "000009112993202473722", "547722555555443383712"};
const char* OPENS[14] = {"sssss", "sssss", "sssss", "sssss", "sssss", "sssss", "ss6ss", "ss6s7", "s8555", "ss54s", "ss46s", "sssss", "ss8ss", "s7s1s"};
'''+s[j:]
i=s.index("    auto real = [](int r, int k)"); j=s.index("    for (int r = 0; r < 14; r++) { for (int k = 0; k < 21; k++) pane(")
s=s[:i]+'''    auto pane = [&](Fr& f, float a, float b, int r, char c) {     // a fritted band under the floor, the shade, bare glass below it
        const float z0 = TR(r) + .03f, z1 = TR(r + 1) - .03f, zh = z1 - .22f, op = c == 's' ? 1.f : (c - '0') / 10.f, z = op > .85f ? zh : z0 + op * (zh - z0);
        f.put("nc_tint", a, b, zh, z1, 0, FRIT); if (z < zh - .01f) f.put("nc_tint", a, b, z, zh, 0, mul(SHADE, g.range(.985f, 1.015f))); if (op > 0) f.clear(a, b, z0, z, 0, {180, 202, 195}, false); };
'''+s[j:]
R("pane(e, k ? c0 + pe * (k - 1) : 0, c0 + pe * k, r, k, OPEN[r][k], real(r, k));","pane(e, k ? c0 + pe * (k - 1) : 0, c0 + pe * k, r, OPEN[r][k]);")
R("pane(s, a, b, r, k, OPENS[r][k], true);","pane(s, a, b, r, OPENS[r][k]);")
R("// grid: slim caps, a second fine line under each head","// grid: white caps, a finer line at the foot of the fritted band")
R("f.box(x[k] - .025f, x[k] + .025f, -.075f, .02f, T0, TR(14), M_SASH, MUL, NOB | 16 | 32);","f.box(x[k] - .040f, x[k] + .040f, -.085f, .02f, T0, TR(14), M_SASH, MUL, NOB | 16 | 32);")
R("f.box(0, len, -.055f, .02f, TR(r) - .03f, TR(r) + .03f, M_SASH, MUL, NOB | 1 | 2); f.box(0, len, -.012f, .02f, TR(r) - .280f, TR(r) - .262f, M_SASH, mul(MUL, .66f), NOB | 1 | 2);","f.box(0, len, -.065f, .02f, TR(r) - .042f, TR(r) + .042f, M_SASH, MUL, NOB | 1 | 2); f.box(0, len, -.014f, .02f, TR(r) - .262f, TR(r) - .240f, M_SASH, mul(MUL, .9f), NOB | 1 | 2);")
R("s.box(-.05f, 0, -.04f, .95f, T0, TR(14), M_SASH, mul(ALU, .8f), NOB);",'''{ Fr v(w, XC, YS, -PI / 2); const float d = YS - YG; v.clear(.03f, d - .02f, T0, TR(14), 0, {180, 202, 195}, false); for (float u : {.04f, d - .04f}) v.box(u - .04f, u + .04f, -.05f, .02f, T0, TR(14), M_SASH, MUL, NOB | 48); for (int r = 1; r < 14; r++) v.box(0, d, -.045f, .02f, TR(r) - .042f, TR(r) + .042f, M_SASH, MUL, NOB | 3); }''')
R("r.hollow({x0, y0, z0}, {x1, yn, z1}, 1 | 2 | 4 | 32, {120, 122, 118}, {206, 210, 206}, {194, 200, 192});","r.hollow({x0, y0, z0}, {x1, yn, z1}, 1 | 2 | 32, {120, 122, 118}, {206, 210, 206}, {194, 200, 192}); r.quad({x0, 139.7f, z0}, {x0, yn, z0}, {x0, yn, z1}, {x0, 139.7f, z1}, M_SASH, {194, 200, 192}); r.quad({x0 - .4f, y0, z0}, {x0, y0, z0}, {x0, 139.7f, z0}, {x0 - .4f, 139.7f, z0}, M_SASH, {120, 122, 118}); r.quad({x0 - .4f, 139.7f, z1}, {x0, 139.7f, z1}, {x0, y0, z1}, {x0 - .4f, y0, z1}, M_SASH, {206, 210, 206});")
# offices on every floor behind the rest of the wall
R('''}
// ---- top corner on 120th Street''','''    // offices on fourteen floors behind the rest of the wall: columns and braces of the truss, round lamps, white desks and cases along the glass
    const char* BRACE[7] = {"    Z", " N   ", "  Z  ", "     ", " N Z ", "  N  ", " N  Z"}; Rng q(515);
    for (int k = 0; k < 14; k++) {
        Room r(w); r.win = {XG, 0, 0}; r.day = .66f; r.amb = .004f; const float z0 = TR(k) + .045f, z1 = TR(k + 1) - .27f, ya = k >= 2 && k <= 5 ? 153.4f : 146.9f, yb = 172.6f, xb = -102.2f, xf = XG - .12f; for (float y = ya + 1.2f; y < yb; y += 3.2f) r.lamps.push_back({-99.6f, y, z1 - .1f, .035f});
        r.quad({xb, ya, z0}, {xf, ya, z0}, {xf, yb, z0}, {xb, yb, z0}, M_SASH, {124, 128, 124}, 2.6f); r.quad({xb, yb, z1}, {xf, yb, z1}, {xf, ya, z1}, {xb, ya, z1}, M_SASH, {186, 192, 190}, 2.6f); r.quad({xb, ya, z0}, {xb, yb, z0}, {xb, yb, z1}, {xb, ya, z1}, M_SASH, {178, 184, 180}, 2.6f); r.quad({xf, ya - .5f, z1}, {xf, yb, z1}, {xf, yb, z1 + .33f}, {xf, ya - .5f, z1 + .33f}, M_SASH, {150, 160, 158}, 30);
        r.quad({xb, yb, z0}, {xf, yb, z0}, {xf, yb, z1}, {xb, yb, z1}, M_SASH, {178, 184, 180}); r.box({xb, ya - .42f, z0}, {xf - .1f, ya, z1}, M_SASH, {184, 190, 186}, 1 | 48);
        for (size_t c = 2; c < 6; c++) if (PE[c] > ya + .4f) r.box({-98.85f, PE[c] - .22f, z0}, {-98.35f, PE[c] + .22f, z1}, M_SASH, STEEL, 48);
        if (k % 2 == 0) for (size_t c = 1; c < 5; c++) { const char b = BRACE[k / 2][c]; const float ta = TR(k) + .1f, tb = TR(k + 2) - .1f; if (b != ' ') r.bar(e, {PE[c] - YG + .1f, b == 'Z' ? ta : tb}, {PE[c + 1] - YG - .1f, b == 'Z' ? tb : ta}, .21f, .92f, 1.25f, STEEL); }
        for (float y = ya + .8f + 1.2f * (k & 1); y < yb - .4f; y += 2.4f) for (float x : {-98.8f, -100.9f}) if (q.f() < .8f) r.glow({x - .07f, y - .07f, z1 - .03f}, {x + .07f, y + .07f, z1 - .005f}, {255, 246, 226});
        for (float y = ya + .3f; y < yb - 1.6f; y += 1.645f) { const float t = q.f(); const Tint c = mul({206, 210, 206}, q.range(.86f, 1.06f)); if (t < .52f) { r.box({-98.40f, y, z0 + .70f}, {-97.70f, y + 1.45f, z0 + .74f}, M_SASH, c, 32); r.box({-98.3f, y + .05f, z0}, {-97.8f, y + .50f, z0 + .66f}, M_SASH, mul(c, .9f), 48); const float u = y + q.range(.55f, 1.0f); r.box({-98.0f, u, z0 + .76f}, {-97.95f, u + .42f, z0 + 1.1f}, M_SASH, q.f() < .5f ? c : Tint{52, 60, 64}, 32); } else if (t < .66f) r.box({-98.5f, y + .2f, z0}, {-97.9f, y + .2f + q.range(.45f, .9f), z0 + q.range(.9f, 1.9f)}, M_SASH, c, 32); }
    }
}
// ---- top corner on 120th Street''')
R("dark({XC - .1f, 153.3f, 59.4f}, {XE - .8f, 186, 104.4f}); dark({XC - .1f, YS + .8f, 99.2f}, {XE - .8f, 153.3f, 104.4f});","dark({XC - .1f, 153.3f, 59.4f}, {-102.3f, 186, 104.3f}); dark({-102.3f, 172.9f, 59.4f}, {XE - .8f, 186, 104.3f}); dark({XC - .1f, YS + .8f, 99.2f}, {XE - .8f, 153.3f, 104.3f}); dark({-102.3f, 153.3f, 99.2f}, {XE - .8f, 172.9f, 104.3f});")
R("dark({XW + .8f, YS + .8f, 59.4f}, {XC - .1f, 186, 104.4f});","dark({XW + .8f, YS + .8f, 59.4f}, {XC - .1f, 186, 104.3f});")
# stone
s=s.replace("M_PINKGRANITE","M_PALESTONE")
# double steel door on the plaza
R("reveal(e, d0, d1, ZF - .02f, 49.45f, .42f, GRAN, M_SASH, {206, 200, 190}); e.box(d1 - .52f, d1 - .5f, .40f, .43f, ZF, 49.4f, M_SASH, {120, 118, 114}); e.box(d0 + .16f, d0 + .19f, .34f, .42f, ZF + .95f, ZF + 1.15f, M_CHROME);",
 "const float dm = d0 + (d1 - d0) * .67f; const Tint DS{176, 182, 186}; reveal(e, d0, d1, ZF - .02f, 49.45f, .30f, GRAN, M_SASH, {70, 74, 78}); for (vec2 q : {vec2{d0 + .05f, dm - .004f}, vec2{dm + .004f, d1 - .05f}}) { e.box(q.x, q.y, .235f, .30f, ZF, 49.40f, M_SASH, DS); e.box(q.x + .04f, q.y - .04f, .228f, .24f, ZF + .02f, ZF + .27f, M_CHROME, {}, NOB); } for (vec2 q : {vec2{d0, d0 + .05f}, vec2{d1 - .05f, d1}}) e.box(q.x, q.y, .20f, .30f, ZF, 49.45f, M_SASH, DS, NOB); e.box(d0, d1, .20f, .30f, 49.40f, 49.45f, M_SASH, DS, NOB); for (float q : {dm - .10f, dm + .10f}) { e.box(q - .011f, q + .011f, .17f, .192f, ZF + .85f, ZF + 1.25f, M_CHROME); for (float z : {ZF + .89f, ZF + 1.19f}) e.box(q - .009f, q + .009f, .19f, .236f, z, z + .02f, M_CHROME); }")
open(p,'w').write(s)
