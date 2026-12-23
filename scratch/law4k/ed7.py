p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# clear glass before lounge and library on the whole plaza side
r("const float a = g, b = L - g, split = LY1 + 55.7f; if (e == 0) { m.quad({a, g, FL}, {split, g, FL}, {split, g, SOF}, {a, g, SOF}, M_GLASS); m.quad({split, g, FL}, {b, g, FL}, {b, g, SOF}, {split, g, SOF}, M_LITROOM); } else m.quad({a, g, FL}, {b, g, FL}, {b, g, SOF}, {a, g, SOF}, e == 3 ? M_LITROOM : M_GLASS);","const float a = g, b = L - g; m.quad({a, g, FL}, {b, g, FL}, {b, g, SOF}, {a, g, SOF}, e == 2 ? M_GLASS : M_LITROOM);")
# spandrels: back-painted glass, one pane a bay
r("m.tint = SPAN; m.quad({-a, 0, h}, {a, 0, h}, {a, 0, STOREY}, {-a, 0, STOREY}, M_SASH); m.tint = SILL;","m.tint = SILL;")
r("m.quad({a, yb, SOF}, {b, yb, SOF}, {b, yb, BAND}, {a, yb, BAND}, M_SASH); m.tint = FRAME;","for (int k = 0; k <= s.n; k++) { const float u = k ? s.first + (k - 1) * s.pitch : a, v = k < s.n ? s.first + k * s.pitch : b; if (v - u > .05f) w.put(\"law_shade\", s.f.at((u + v) / 2, yb, (SOF + BAND) / 2), s.f.yaw, (v - u) / 2, (BAND - SOF) / 2, SPANDREL); } m.tint = FRAME;")
r('w.put("law_bay", s.f.at(x, GLS, z), yaw);','w.put("law_bay", s.f.at(x, GLS, z), yaw); w.put("law_shade", s.f.at(x, GLS, z + (2.34f + STOREY) / 2), yaw, .535f, (STOREY - 2.34f) / 2, SPANDREL);')
r("SPAN{27, 48, 53},","SPAN{27, 48, 53}, SPANDREL{50, 92, 94},")
r("BLIND[6] = {{118, 116, 84}, {72, 112, 98}, {64, 104, 92}, {80, 120, 104}, {70, 106, 100}, {98, 116, 102}}","BLIND[6] = {{118, 116, 84}, {84, 134, 124}, {74, 124, 118}, {94, 142, 131}, {80, 128, 124}, {102, 136, 126}}")
r("g.f() < .3f ? g.range(.85f, 1.05f) : g.range(.50f, .78f)","g.f() < .4f ? g.range(.90f, 1.08f) : g.range(.62f, .88f)")
# step-free entrance between the last pier and the wing
r("trough({{tx, ENT - 3.35f}, {tx, -77.28f}}); m.tint = {120, 118, 112}; m.quad({161.2f, -78.4f, D - .02f}, {165.5f, -78.4f, D - .02f}, {165.5f, -75.6f, D - .02f}, {161.2f, -75.6f, D - .02f}, M_CONCRETE); m.tint = {};","""const float yd = ENT - 9.75f; trough({{tx, ENT - 3.35f}, {tx, yd}}); m.tint = {150, 148, 142}; m.quad({tx + .14f, yd, D + .55f}, {gx, yd, D + .55f}, {gx, yd, D + 1.62f}, {tx, yd, D + 1.62f}, M_CONCRETE); m.tint = {120, 118, 112}; m.quad({161.2f, -78.4f, D - .02f}, {165.5f, -78.4f, D - .02f}, {165.5f, yd + .02f, D - .02f}, {161.2f, yd + .02f, D - .02f}, M_CONCRETE); m.tint = {};
    // where the trough ends: a grey panel, frosted panes with the light of the hall behind them, a glass door at the level of the plaza with the wheelchair sign (1052)
    { const Frame& F = SIDE[0].f; const float a = LY1 - yd + .10f, b = LY1 + 77.42f, y = GRD - .07f, zt = 50.82f, mid = a + (b - a) * .50f, e = mid + .98f; F.on(m, {176, 178, 180}); m.quad({a, y, zt + .06f}, {b, y, zt + .06f}, {b, y, SOF}, {a, y, SOF}, M_PAINT); m.tint = {92, 96, 104}; m.box({a, y - .04f, zt}, {b, y + .02f, zt + .07f}, M_SASH, 8); for (float x : {a + .03f, mid, e}) m.box({x - .03f, y - .04f, D}, {x + .03f, y + .02f, zt}, M_SASH, 8 | 16); m.quad({a, y + .02f, D - .02f}, {b, y + .02f, D - .02f}, {b, y + .02f, zt}, {a, y + .02f, zt}, M_LITROOM);
      m.tint = {214, 176, 92}; const float h = (zt - D) / 3; for (int k = 0; k < 3; k++) for (int q = 0; q < 2; q++) { const float u = q ? e + .03f : a + .06f, v = q ? b : mid - .03f; if (v - u > .06f) m.quad({u, y, D + k * h + .012f}, {v, y, D + k * h + .012f}, {v, y, D + (k + 1) * h - .012f}, {u, y, D + (k + 1) * h - .012f}, M_SIGN); }
      m.tint = {150, 154, 160}; const float u = mid + .04f, v = e - .04f; m.box({u, y - .05f, D + .02f}, {u + .07f, y, zt - .02f}, M_SASH, 8 | 16); m.box({v - .07f, y - .05f, D + .02f}, {v, y, zt - .02f}, M_SASH, 8 | 16); m.box({u + .07f, y - .05f, D + .02f}, {v - .07f, y, D + .16f}, M_SASH, 1 | 2 | 8 | 16); m.box({u + .07f, y - .05f, zt - .11f}, {v - .07f, y, zt - .02f}, M_SASH, 1 | 2 | 8); m.box({u + .07f, y - .06f, D + .92f}, {v - .07f, y - .03f, D + .97f}, M_SASH, 1 | 2 | 8); m.tint = {226, 230, 234}; m.quad({(u + v) / 2 - .14f, y - .008f, D + 1.32f}, {(u + v) / 2 + .14f, y - .008f, D + 1.32f}, {(u + v) / 2 + .14f, y - .008f, D + 1.70f}, {(u + v) / 2 - .14f, y - .008f, D + 1.70f}, M_PAINT); m.tint = {36, 86, 160}; m.quad({(u + v) / 2 - .08f, y - .011f, D + 1.40f}, {(u + v) / 2 + .08f, y - .011f, D + 1.40f}, {(u + v) / 2 + .08f, y - .011f, D + 1.60f}, {(u + v) / 2 - .08f, y - .011f, D + 1.60f}, M_PAINT); off(m); w.lights.push_back({F.at((a + b) / 2, .3f, 50.6f), 4, {1.f, .82f, .50f}, 90}); }""")
r("m.quad({tx + .2f, -76.9f, soil}, {gx, -76.9f, soil},","m.quad({tx + .2f, ENT - 9.75f, soil}, {gx, ENT - 9.75f, soil},")
open(p,'w').write(s)
p='src/area_revson.cpp'; s=open(p).read()
r("float k = g.range(1.0f, 1.14f), yaw = g.f() * 6.28f, sd = g.f(); std::string n = \"cherry\"","float k = g.range(1.0f, 1.14f) * (q.y < -53 ? .60f : q.y < -48 ? .84f : 1.f), yaw = g.f() * 6.28f, sd = g.f(); std::string n = \"cherry\"")
r("// eight spreading crab-apples in the long bed","// eight spreading crab-apples in the long bed; the two before the entrance are half as old (5.5 m, 1052)")
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
r("kind = abs(N0.x) > .7 && vP.y < -54. ? 3 : 1;","kind = abs(N0.x) > .7 && vP.y < -43.4 ? 3 : 1;")
open(p,'w').write(s)
