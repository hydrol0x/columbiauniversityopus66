import re
p='src/b_lerner.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:100]); assert n==0 or s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
# heights of the glass hall: head of the wall and ridge from 1968, 1960 and 144 s; ramps from 1968, 1992 and 1994 s
R("float ztop(float x) { return 55.1f + .1f * (x + 70); }     // head of the glass wall: it drops to the west, and the glazed roof behind it steepens to make up the difference","const float YR = -200.2f;                                  // ridge of the glazed roof strip\nfloat ztop(float x) { return 52.95f + .093f * (x + 99.3f); }     // head of the glass wall: it drops to the west\nfloat zridge(float x) { return 56.f + .034f * (XB - x); }        // while the ridge behind it climbs")
R("static float ru(int k, float x) { return 41.34f + 3.5f * k + .061f * (-97 - x); }","static float ru(int k, float x) { return 41.36f + 3.3f * k + .061f * (-97 - x); }")
R("static float fd(int k, float x) { return 42.24f + 3.66f * k + .046f * (x + 99); }","static float fd(int k, float x) { return 42.56f + 3.8f * k + (.05f + .01f * k) * (x + 99.3f); }")
s=s.replace("{x1, -199.1f, 55.45f}, {x0, -199.1f, 55.45f}","{x1, YR, zridge(x1) - .34f}, {x0, YR, zridge(x0) - .34f}").replace("{x + .014f, -199.1f, 55.456f}, {x - .014f, -199.1f, 55.456f}","{x + .014f, YR, zridge(x) - .33f}, {x - .014f, YR, zridge(x) - .33f}")
R("stone({XG, -201.0f, 54.9f}, {XB, -199.1f, ZP}, SG, .7f, 1 | 2 | 16); m.tint = {226, 226, 222}; m.quad({XG, -211.66f, 55.35f}, {XB, -211.66f, 55.35f}, {XB, -201.f, 55.35f}, {XG, -201.f, 55.35f}, M_CONCRETE);",
"""{ const float a = zridge(XB), b = zridge(XG); m.tint = {214, 226, 234}; m.quad({XB, YR, a - .34f}, {XG, YR, b - .34f}, {XG, YR, b}, {XB, YR, a}, M_SASH); m.quad({XB, YR, a}, {XG, YR, b}, {XG, YR - .5f, b}, {XB, YR - .5f, a}, M_SASH); m.quad({XG, YR - .5f, 55.3f}, {XB, YR - .5f, 55.3f}, {XB, YR - .5f, a}, {XG, YR - .5f, b}, M_SASH); m.tint = {226, 226, 222}; m.quad({XG, -211.66f, 55.35f}, {XB, -211.66f, 55.35f}, {XB, YR - .5f, 55.35f}, {XG, YR - .5f, 55.35f}, M_CONCRETE);
          iquad({XB, YR, 54.5f}, {XG, YR, 54.5f}, {XG, YR, b - .34f}, {XB, YR, a - .34f}, M_SASH, {60, 64, 70}, -1, .01f, .10f, 5); iquad({XG, YR - .6f, 54.5f}, {XB, YR - .6f, 54.5f}, {XB, YR, 54.5f}, {XG, YR, 54.5f}, M_SASH, {60, 64, 70}, -1, .01f, .08f, 5); }""")
R("{XB, -199.1f, 54.7f}, {XB, yR1, 54.7f}, M_SASH, {176, 182, 182}, 3, .02f, .22f, 2.4f)","{XB, YR, 54.7f}, {XB, yR1, 54.7f}, M_SASH, {150, 150, 150}, 3, .02f, .12f, 2.4f)"); R("{XG, -199.1f, 54.7f}, ","{XG, YR, 54.7f}, ")
R("itube({{x, YG - .1f, ztop(x) - .12f}, {x, -197.9f, mixf(ztop(x), 55.45f, .55f) - .1f}, {x, -199.1f, 55.3f}}, .05f, 5, TEAL, -1, .45f); }","for (float q : {0.f, .11f}) itube({{x, YG - .06f, ztop(x) - .12f - q}, {x, YR, zridge(x) - .48f - q}}, .062f, 4, {44, 58, 60}, -1, .16f); if (rail(4, x) < ztop(x) - .4f) itube({{x, -197.2f, rail(4, x)}, {x, -197.2f, mixf(ztop(x), zridge(x), .23f) - .2f}}, .035f, 5, {158, 182, 180}, -1, .42f); }\n        for (float q : {.33f, .66f}) itube({{XB, mixf(YG, YR, q), mixf(ztop(XB), zridge(XB), q) - .07f}, {XG, mixf(YG, YR, q), mixf(ztop(XG), zridge(XG), q) - .07f}}, .03f, 4, {44, 58, 60}, -1, .2f); itube({{XB, -197.2f, rail(4, XB)}, {XG, -197.2f, rail(4, XG)}}, .075f, 8, {158, 182, 180}, -1, .42f);")
R("{x, ym, mixf(ztop(x), 55.45f, .3f) - .15f}}, .11f, 9","{x, ym, rail(4, x)}}, .11f, 9")
R("{x, ym, std::min(54.f, ztop(x) - .2f)}}","{x, ym, rail(4, x)}}")
# walls and light
R("M_SASH, k ? YW : Tint{240, 206, 140}, k, .05f, .12f, .75f)","M_SASH, k ? YW : Tint{242, 212, 150}, k, k ? .10f : .11f, .08f, .75f)")
R("k ? .28f : .34f, k}); lamps.push_back({{x + 1, -207.1f, zc - .45f}, k == 3 ? .3f : k ? .62f : .36f, k});","k ? .5f : .5f, k}); lamps.push_back({{x + 1, -207.1f, zc - .45f}, k == 3 ? .5f : k ? 1.7f : .6f, k});")
R("U(xb) + .84f}, M_SASH, {100, 128, 128}, k, .015f, .34f, 1.8f)","U(xb) + .95f}, M_SASH, {138, 170, 172}, k, .02f, .30f, 1.8f)"); s=s.replace("U(xa) + .84f}","U(xa) + .95f}").replace("U(xb) + .84f}","U(xb) + .95f}")
s=s.replace("M_SASH, {92, 130, 130}, 0, 16 | 32, .05f, .5f)","M_SASH, {104, 134, 138}, 0, 16 | 32, .04f, .28f)")
R("M_SASH, {168, 192, 180}, -1, 1 | 16 | 32, .02f, .42f)","M_SASH, {128, 172, 160}, -1, 1 | 16 | 32, .02f, .34f)")
R("M_SASH, {214, 196, 160}, k, .035f, .26f, 1.6f)","M_SASH, {224, 206, 166}, k, .08f, .22f, 1.6f)"); R("M_SASH, {180, 172, 150}, k, .03f, .3f, 1.6f)","M_SASH, {196, 184, 156}, k, .07f, .22f, 1.6f)")
# things that stand against the south wall show their north faces
s=s.replace("M_WOOD, {112, 72, 52}, k, 8 | 16 | 32, .02f, .10f)","M_WOOD, {112, 72, 52}, k, 4 | 16 | 32, .02f, .10f)")
R("M_WOOD, {120, 84, 64}, k, 8 | 16, .04f, .2f)","M_WOOD, {120, 84, 64}, k, 4 | 16, .04f, .2f)")
R("m.box({x - .64f, yR1 + .02f, 39.25f}, {x + .64f, yR1 + .10f, 40.50f}, M_SASH, 8);","m.box({x - .64f, yR1 + .02f, 39.15f}, {x + .64f, yR1 + .10f, 40.35f}, M_SASH, 4);")
R("m.box({a, yR1 + .10f, z}, {a + r.range(.12f, .3f), yR1 + .12f, z + r.range(.1f, .3f)}, M_SASH, 8);","m.box({a, yR1 + .10f, z}, {a + r.range(.12f, .3f), yR1 + .12f, z + r.range(.1f, .3f)}, M_SASH, 4);"); R("z = 39.42f + r.range(0, .75f)","z = 39.24f + r.range(0, .8f)")
R("ibox({-98.3f, yR1 + .25f, 37.95f}, {-88.4f, yR1 + 1.0f, 39.0f}, M_SASH, {214, 176, 108}, 0, 16 | 8, .05f, .12f);","ibox({-98.3f, yR1 + .25f, 37.95f}, {-90.2f, yR1 + 1.0f, 38.85f}, M_SASH, {250, 214, 120}, 0, 16 | 4, .42f, .1f); { size_t v1 = m.v.size(); m.tint = {120, 60, 48}; m.cyl({-98.55f, -203.6f, 39.2f}, {-98.55f, -203.6f, 39.95f}, .24f, .24f, 20, M_SASH, false); m.tint = {}; lightFrom(v1, 0, .05f, .1f); }")
R("ibox({-98.9f, yR1 + .02f, 37.95f}, {-97.9f, yR1 + .08f, 40.1f}, M_WOOD, {70, 52, 44}, 0, 8 | 16); ibox({XG + .02f, -204.f, 37.95f}, {XG + .08f, -202.9f, 40.1f}, M_WOOD, {70, 52, 44}, 0, 1 | 16); fixture({XG + .05f, -200.9f, 40.35f}, {XG + .1f, -200.4f, 40.6f});",
"""// the lobby runs on westward behind the stone pier: brown doors under a screen, downlights, a glazed end towards Broadway
        { const float xa = -108.5f, zc = 41.25f, yn = -197.4f; lamps.push_back({{-102.f, -203.f, 40.9f}, .5f, 0}); lamps.push_back({{-105.5f, -203.f, 40.9f}, .5f, 0}); iquad({XG, yR1, 37.95f}, {xa, yR1, 37.95f}, {xa, yR1, zc}, {XG, yR1, zc}, M_SASH, {190, 182, 150}, 0, .05f, .08f, 1.6f); iquad({xa, yR1, 37.951f}, {XG, yR1, 37.951f}, {XG, yn, 37.951f}, {xa, yn, 37.951f}, M_SASH, {92, 72, 60}, 0, .03f, .2f, 2.2f); iquad({xa, yn, zc}, {XG, yn, zc}, {XG, yR1, zc}, {xa, yR1, zc}, M_SASH, {196, 180, 150}, 0, .05f, .1f, 2.2f);
          iquad({xa, yn, 37.95f}, {xa, yn, zc}, {xa, yR1, zc}, {xa, yR1, 37.95f}, M_SASH, {190, 200, 150}, 0, .10f, .3f, 1.2f); for (float y = yR1 + 1.2f; y < yn; y += 1.2f) ibox({xa, y - .03f, 37.95f}, {xa + .06f, y + .03f, zc}, M_SASH, {90, 96, 90}, 0, 1 | 16 | 32); for (float x : {-103.4f, -105.7f}) ibox({x - .5f, yR1 + .01f, 37.95f}, {x + .5f, yR1 + .06f, 40.05f}, M_SASH, {104, 70, 54}, 0, 4 | 16, .04f, .05f); { size_t v1 = m.v.size(); m.tint = {214, 246, 232}; m.box({-104.9f, yR1 + .05f, 40.25f}, {-104.1f, yR1 + .1f, 40.7f}, M_SASH, 4); m.tint = {}; for (size_t i = v1; i < m.v.size(); i++) { m.v[i].ex[0] = 170; m.v[i].ex[1] = 200; m.v[i].ex[2] = 0; m.v[i].ex[3] = 0; } }
          for (float x = -107.4f; x < -99; x += 1.9f) for (float y : {-199.6f, -202.6f, -205.6f}) fixture({x - .07f, y - .07f, zc - .025f}, {x + .07f, y + .07f, zc - .005f}); }""")
R("iquad({XG, YG, 37.95f}, {XG, YG, 54.9f}, {XG, yR1, 54.9f}, {XG, yR1, 37.95f}, M_SASH, {96, 72, 62}, -1, .012f, .16f, 2.4f);","iquad({XG, YG, 41.25f}, {XG, YG, 54.9f}, {XG, yR1, 54.9f}, {XG, yR1, 41.25f}, M_SASH, {96, 72, 62}, -1, .02f, .12f, 2.4f); iquad({XG, YG, 37.95f}, {XG, YG, 41.25f}, {XG, -197.4f, 41.25f}, {XG, -197.4f, 37.95f}, M_SASH, {128, 172, 160}, -1, .02f, .3f, 2.4f);")
R("for (int k = 0; k < 4; k++) { const float z = 38.6f + 3.55f * k, xs","for (int k = 1; k < 4; k++) { const float z = 38.6f + 3.55f * k, xs")
# lattice ramps: chord tubes, light strip, deeper trusses
R("            for (int i = 0; i <= nb; i += 4) { float x = xa + i * bw;","            for (float y : {ya + .03f, yb - .03f}) { itube({{xa, y, D(xa) + .05f}, {xb, y, D(xb) + .05f}}, .055f, 6, {150, 176, 174}, -1, .34f); itube({{xa, y, D(xa) - .42f}, {xb, y, D(xb) - .42f}}, .05f, 6, {96, 122, 122}, -1, .3f); } { size_t v0 = m.v.size(); m.tint = {120, 236, 240}; m.tube({{-98.2f, yb + .25f, D(-98.2f) - .30f}, {-86.f, yb + .25f, D(-86.f) - .30f}}, .018f, 4, M_SASH); m.tint = {}; for (size_t i = v0; i < m.v.size(); i++) { m.v[i].ex[0] = 60; m.v[i].ex[1] = 250; m.v[i].ex[2] = 0; m.v[i].ex[3] = 0; } }\n            for (int i = 0; i <= nb; i += 4) { float x = xa + i * bw;")
# glass block: even glow, darker bands
R("return std::exp(-sqr((u - .5f - .16f * std::sin(k * 1.7f)) / .36f) - sqr((q - .40f) / .38f)); };","return .30f + .62f * std::exp(-sqr((u - .5f - .16f * std::sin(k * 1.7f)) / .62f) - sqr((q - .42f - .1f * std::sin(k * 2.3f)) / .46f)); };")
R("Tint{132, 164, 176}, Tint{250, 222, 150}, clampf(.1f + e, 0, 1)","Tint{120, 146, 160}, Tint{246, 226, 172}, clampf(e * 1.05f, 0, 1)")
R("(.01f + .13f * e) * kl","(.012f + .085f * e) * kl")
R("m.tint = {166, 182, 196}; m.box({x0, yw - .05f, b}","m.tint = {120, 142, 166}; m.box({x0, yw - .05f, b}"); R("m.tint = {120, 134, 146}; m.box({x0, yw - .06f, b - .02f}","m.tint = {74, 88, 104}; m.box({x0, yw - .06f, b - .02f}"); R("g.tint = {238, 246, 246}","g.tint = {238, 244, 248}")
# loggia lights: fewer, shorter
R("for (float x : {-57.6f, -60.4f, -63.2f}) for (float y = -208.4f; y < -197.4f; y += 1.62f) fixture({x - .05f, y, hi - .10f}, {x + .05f, y + 1.15f, hi - .05f});","for (float x : {-58.4f, -62.6f}) for (float y = -208.0f; y < -197.6f; y += k ? 3.1f : 2.05f) fixture({x - .035f, y, hi - .10f}, {x + .035f, y + .75f, hi - .06f});")
R("z, .012f, .035f, 2.2f); iquad({xb, ya, lo}","z, .008f, .02f, 2.2f); iquad({xb, ya, lo}")
# tints
R("ST{243, 249, 255}","ST{232, 243, 255}"); R("PL{208, 201, 203}","PL{214, 210, 214}")
R("lum = k >= 12 ? .07f : k >= 9 ? .16f : .42f;","lum = k >= 12 ? .035f : k >= 9 ? .11f : .26f;")
# double-hung windows of the brick storeys: dark panes, pale bars at thirds
R("for (float dz : {.55f, 1.55f}) m.box({y - .50f, .11f, z + dz - .02f}, {y + .50f, .16f, z + dz + .02f}, M_SASH, 8 | 1 | 2);","{ const float a = y - .52f, b = y + .52f, t = .055f; pane({a, .13f, z}, {b, .13f, z}, {b, .13f, z + 2.1f}, {a, .13f, z + 2.1f}); m.tint = {206, 202, 194}; for (float x : {a + t / 2, b - t / 2}) m.box({x - t / 2, .06f, z}, {x + t / 2, .15f, z + 2.1f}, M_SASH, 8 | 16 | 32); for (float q : {t / 2, .69f, 1.40f, 2.1f - t / 2}) m.box({a, .07f, z + q - t / 2}, {b, .15f, z + q + t / 2}, M_SASH, 8 | 1 | 2); }")
# low wall on the bed side, one sloping piece
a=s.index("{ const vec2 a{-89.6f, -189.92f}, b{-77.2f, -189.0f};"); b=s.index("world(); }",a)+len("world(); }")
s=s[:a]+"{ const vec2 a{-90.7f, -190.34f}, b{-77.2f, -189.0f}; m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); const float L = length(b - a), za = 39.88f, zb = 40.42f, t = .44f; m.tint = {226, 226, 222}; for (int q = 0; q < 5; q++) { const float x0 = L * q / 5 + .004f, x1 = L * (q + 1) / 5 - .004f, h0 = mixf(za, zb, x0 / L), h1 = mixf(za, zb, x1 / L); m.quad({x0, 0, 38.9f}, {x1, 0, 38.9f}, {x1, 0, h1}, {x0, 0, h0}, M_LIMESTONE); m.quad({x1, t, 38.9f}, {x0, t, 38.9f}, {x0, t, h0}, {x1, t, h1}, M_LIMESTONE); m.quad({x0, 0, h0}, {x1, 0, h1}, {x1, t, h1}, {x0, t, h0}, M_LIMESTONE); m.quad({x0, t, 38.9f}, {x0, 0, 38.9f}, {x0, 0, h0}, {x0, t, h0}, M_LIMESTONE); m.quad({x1, 0, 38.9f}, {x1, t, 38.9f}, {x1, t, h1}, {x1, 0, h1}, M_LIMESTONE); } m.tint = {}; world(); }"+s[b:]
R("kerb({{-92.7f, -191.2f}, {-89.5f, -189.85f}, {-76.6f, -188.95f}","kerb({{-92.7f, -191.2f}, {-90.7f, -190.1f}, {-76.6f, -188.7f}")
R("vec2 b[5] = {{-92.6f, -191.1f}, {-89.5f, -189.75f}, {-76.7f, -188.85f}","vec2 b[5] = {{-92.6f, -191.05f}, {-90.7f, -190.05f}, {-76.7f, -188.7f}")
open(p,'w').write(s)
p='src/world.cpp'; w=open(p).read(); w=w.replace('{"flagstone", M_BLUESTONE}','{"flagstone", M_ASPHALT}'); open(p,'w').write(w)
p='shaders/glass.frag'; f=open(p).read()
def F(a,b):
    global f
    assert f.count(a)==1,a[:80]; f=f.replace(a,b)
F("float F = .24 + .76 * pow(1. - nv, 5.);","bool coat = vC.g > vC.b; float F = (coat ? .17 : .07); F += (1. - F) * pow(1. - nv, 5.);     // the hall's glass is coated and green, other panes are plain")
F("mix(vec3(.55, 1.02, 1.), vec3(1.)","mix(coat ? vec3(.55, 1.02, 1.) : vec3(.86, .92, 1.), vec3(1.)")
F("hc = skyE(n) * .20 *","hc = skyE(n) * .10 *"); F("smoothstep(.05, .20,","smoothstep(.07, .15,")
open(p,'w').write(f)
