import re
p='src/b_lerner.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# brick walk + bed as one relaid area
R("const float bx0 = -45.32f, bx1 = -40.6f, by0 = -248.f, by1 = -208.45f;","const float bx0 = -45.32f, bx1 = -40.6f, wx = -51.2f, by0 = -256.f, by1 = -208.45f;")
R("""bool in = std::max({t.a.x, t.b.x, t.c.x}) > bx0 &&""","""bool in = std::max({t.a.x, t.b.x, t.c.x}) > wx &&""")
R("for (float c : {bx0, bx1}) cut(q, {1, 0}, c); for (float c : {by0, by1}) cut(q, {0, 1}, c);","for (float c : {wx, -48.7f, bx0, bx1}) cut(q, {1, 0}, c); for (float c : {by0, -211.f, by1}) cut(q, {0, 1}, c);")
R("if (c.x < bx0 || c.x > bx1 || c.y < by0 || c.y > by1) o.push_back(t);","if (c.x < (c.y < -211 ? wx : -48.7f) || c.x > bx1 || c.y < by0 || c.y > by1) o.push_back(t);")
R("v.push_back({A, B, C}); v.push_back({A, C, D}); } }\n    // trees and lamps","v.push_back({A, B, C}); v.push_back({A, C, D}); }\n      auto& u = w.ground[\"brick\"]; for (int k = 0; k < 31; k++) { float a = k < 30 ? mixf(by0, -211.f, k / 30.f) : -211.f, b = k < 30 ? mixf(by0, -211.f, (k + 1) / 30.f) : by1, x0 = k < 30 ? wx : -48.7f, za = w.groundZ(-47.5f, a), zb = w.groundZ(-47.5f, b); vec3 A{x0, a, za}, B{bx0, a, za}, C{bx0, b, zb}, D{x0, b, zb}; u.push_back({A, B, C}); u.push_back({A, C, D}); } }\n    // trees and lamps")
R("{-45.32f, -248.f}, {-40.7f, -248.f}}, false);","{-45.32f, -256.f}, {-40.7f, -256.f}}, false);"); R("y > -246; y -= 2.3f","y > -254.5f; y -= 2.3f")
R("dk{84, 104, 72}, md{116, 132, 78}, yl{190, 178, 92}, rd{150, 74, 62}","dk{128, 150, 96}, md{168, 180, 104}, yl{250, 226, 120}, rd{214, 96, 76}")
# interior: brighter upper walls, no toy blocks, one teal column fewer, open cafe floor
R("k, k ? .10f : .11f, .08f, .75f)","k, k ? .17f : .12f, .08f, .75f)")
R("M_WOOD, {112, 72, 52}, k, 4 | 16 | 32, .02f, .10f)","M_SASH, k ? Tint{214, 168, 100} : Tint{226, 192, 130}, k, 4 | 16 | 32, k ? .10f : .08f, .08f)")
R("if (k) ibox({x + 1.2f, yR1 + .02f, lo(x) + .1f}, {x + 2.2f, yR1 + .07f, lo(x) + 2.2f}, M_WOOD, {120, 84, 64}, k, 4 | 16, .04f, .2f);","if (k && x < -84 && x > -92) ibox({x + 1.2f, yR1 + .02f, lo(x) + .1f}, {x + 2.2f, yR1 + .07f, lo(x) + 2.2f}, M_WOOD, {190, 140, 96}, k, 4 | 16, .06f, .1f);")
R("for (float x : {-98.9f, -91.25f, -83.6f, -76.f}) ibox({x - .21f","for (float x : {-91.25f, -83.6f, -76.f}) ibox({x - .21f")
R("m.tint = {uint8_t(70 + r.i(130)), uint8_t(70 + r.i(90)), uint8_t(40 + r.i(60))}; float a = x - .58f","{ int u = 96 + r.i(96); m.tint = {uint8_t(u), uint8_t(u * .86f), uint8_t(u * .62f)}; } float a = x - .58f")
R("M_SASH, {250, 214, 120}, 0, 16 | 4, .42f, .1f)","M_SASH, {226, 178, 92}, 0, 16 | 4, .20f, .1f)")
R("for (int k = 0; k < 9; k++) { float x = -96.4f + 2.1f * (k % 5), y = k < 5 ? -201.6f : -204.4f; if (k > 4) x += .9f;","for (int k = 0; k < 5; k++) { float x = k < 3 ? -86.6f + 2.4f * k : -93.6f + 3.1f * (k - 3), y = k < 3 ? -202.2f : -200.9f;")
R("uint8_t(150 - 34 * ((i - v0) / 4))","uint8_t(196 - 34 * ((i - v0) / 4))")
R("m.v[i].ex[0] = 60; m.v[i].ex[1] = 250; m.v[i].ex[2] = 0; m.v[i].ex[3] = 0;","m.v[i].ex[0] = 40; m.v[i].ex[1] = 165; m.v[i].ex[2] = 0; m.v[i].ex[3] = 0;")
# glass block, plinth, soffit
R("Tint{120, 146, 160}, Tint{246, 226, 172}, clampf(e * 1.05f, 0, 1)","Tint{126, 148, 160}, Tint{236, 222, 186}, clampf(e * .95f, 0, 1)")
R("m.tint = {120, 142, 166}; m.box({x0, yw - .05f, b}","m.tint = {118, 136, 150}; m.box({x0, yw - .05f, b}")
R("PL{214, 210, 214}","PL{200, 208, 222}")
open(p,'w').write(s)
p='shaders/glass.frag'; f=open(p).read(); a="float F = (coat ? .17 : .07);"; assert a in f; f=f.replace(a,"float F = (coat ? .11 : .07);"); open(p,'w').write(f)
s=open('src/b_lerner.cpp').read()
R("m.tint = {214, 226, 236}; m.quad({Y(yL), d + 1.6f, ZA}, {Y(YN), d + 1.6f, ZA}, {Y(YN), 0, ZA}, {Y(yL), 0, ZA}, M_LIMESTONE);","world(); iquad({XE - d - 1.6f, yL, ZA}, {XE - d - 1.6f, YN, ZA}, {XE, YN, ZA}, {XE, yL, ZA}, M_SASH, {206, 202, 198}, -1, .004f, .24f, 2.4f); east();")
R("m.tint = {238, 238, 234}; m.cyl({Y(-206.08f), .72f, ZB}","m.tint = {214, 224, 234}; m.cyl({Y(-206.08f), .72f, ZB}")
open('src/b_lerner.cpp','w').write(s)
