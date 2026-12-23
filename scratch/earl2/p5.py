p='src/b_earl.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:110]); s=s.replace(a,b)
# ---- drum
r("const float R0 = 7.88f, R1 = 8.02f;","const float R0 = 7.88f, R1 = 8.03f;"); r("const float ha = 3.1f * PI / 180;","const float ha = 2.25f * PI / 180;")
r("vec3 p{R0 * c - .02f * c, R0 * t - .02f * t, 66.55f}, q{R1 * c, R1 * t, 66.55f}, u{0, 0, 1.63f};","vec3 p{R0 * c - .02f * c, R0 * t - .02f * t, 66.55f}, q{R1 * c, R1 * t, 66.55f}, u{0, 0, 1.52f};")
r("b.lathe({{R1, 66.55f}, {R1, 68.18f}}, 2,","b.lathe({{R1, 66.55f}, {R1, 68.07f}}, 2,")
r("const float hf = ha + .010f, r1 = R1 + .04f;","const float hf = ha + .0025f, r1 = R1 + .025f;")
r("const float hc = ha + .006f; std::vector<vec2> cp{{R0 - .02f, 68.17f}, {R1 + .03f, 68.18f}, {R1 + .03f, 68.24f}, {R1 + .07f, 68.29f}, {R1 + .07f, 68.37f}};","const float hc = ha + .0085f; std::vector<vec2> cp{{R0 - .02f, 68.05f}, {R1 + .02f, 68.06f}, {R1 + .02f, 68.13f}, {R1 + .055f, 68.17f}, {R1 + .055f, 68.33f}, {R1 + .065f, 68.37f}};")
a=s.index("    k.at(COR); v0 = b.v.size(); b.lathe({{7.86f, 68.36f}"); e=s.index("    // the covering of today: four broad")
s=s[:a]+"""    k.at(COR); v0 = b.v.size(); b.lathe({{7.86f, 68.36f}, {8.05f, 68.36f}, {8.05f, 68.47f}, {8.07f, 68.48f}, {8.07f, 68.58f}, {8.11f, 68.61f}, {8.15f, 68.67f}, {8.17f, 68.69f}, {8.42f, 68.70f}, {8.42f, 68.83f}, {8.45f, 68.85f}, {8.50f, 68.92f}, {8.50f, 68.95f}, {8.46f, 68.97f}}, 96, {0, 0, 0}, L); k.joints(v0, 1.3f, 68.36f); k.at({150, 164, 150}); b.lathe({{8.46f, 68.97f}, {7.94f, 69.01f}}, 96, {0, 0, 0}, L);
    // the rim, true heights from the lidar, its order from the film of 2022 and the photograph of 1907: a plain copper band, a dark one of upright plates, a ledge with a drip, a low dark step, then a slope with seams up to the roll at the foot of the dome
    auto rim = [&](Tint t, std::initializer_list<vec2> q) { std::vector<vec2> z; for (vec2 a : q) z.push_back({a.x, down(a.y)}); k.at(t); b.lathe(z, 96, {0, 0, 0}, PC); }; auto seam = [&](Tint t, int n, vec2 u, vec2 v, float wd, float out) { k.at(t); for (int j = 0; j < n; j++) { const float a = (j + .5f) * 2 * PI / n, c = std::cos(a), q = std::sin(a); const vec3 e{-q * wd, c * wd, 0}, o{c * out, q * out, out * .5f}, f{u.x * c, u.x * q, down(u.y)}, g{v.x * c, v.x * q, down(v.y)}; b.quad(f - e + o, f + e + o, g + e + o, g - e + o, PC); } };
    rim(RIM, {{7.97f, 68.72f}, {7.93f, 69.00f}}); rim(RIMD, {{7.91f, 68.99f}, {7.88f, 69.25f}}); rim(RIM, {{7.90f, 69.235f}, {7.97f, 69.24f}, {7.97f, 69.275f}, {7.50f, 69.36f}}); rim(RIMD, {{7.49f, 69.355f}, {7.45f, 69.47f}}); rim(RIM, {{7.45f, 69.46f}, {7.52f, 69.465f}, {7.52f, 69.50f}}); rim({206, 224, 214}, {{7.52f, 69.50f}, {6.76f, 69.89f}});
    seam({150, 166, 156}, 144, {7.91f, 69.00f}, {7.88f, 69.235f}, .010f, .012f); seam({150, 168, 158}, 90, {7.94f, 69.285f}, {7.50f, 69.365f}, .010f, .012f); seam({150, 168, 158}, 90, {7.50f, 69.515f}, {6.78f, 69.885f}, .010f, .012f);
    k.at(DOME); { std::vector<vec2> r; for (int j = 0; j <= 8; j++) { float a = -.8f + j * (PI + .7f) / 8; r.push_back({6.70f + .075f * std::cos(a), down(69.93f) + .075f * std::sin(a)}); } b.lathe(r, 96, {0, 0, 0}, PC); }
    std::vector<vec2> pt; for (int j = 0; j <= 14; j++) { const float a = mixf(57.0f, 8.5f, j / 14.f) * PI / 180; pt.push_back({7.866f * std::sin(a), down(65.703f + 7.866f * std::cos(a))}); } b.lathe(pt, 80, {0, 0, 0}, PC);      // a part of a sphere of 7.87 m, as the lidar has it to within 5 cm
"""+s[e:]
r("DOME{226, 238, 236}, RIB{194, 208, 204}","DOME{222, 238, 228}, RIB{204, 220, 210}")
# ---- porch: steps from the feet of the columns
r("const float zg = std::min(w.groundZ(XC + 29.4f, YC), 46.6f), run = .362f; const int n = std::max(8, int((Z_FL - zg) / .152f + .5f)); const float rise = (Z_FL - zg) / n, xt = 22.2f;",
  "const float zg = std::min(ground(w, XC + 29.6f, YC), 46.6f), run = .463f; const int n = 22; const float rise = (Z_FL - zg) / n, xt = 19.50f;      // twenty-two risers: counted in the February film, spacing from the lidar")
r("k.box({xw, cy - Yo, Z0}, {xt, cy + Yo, Z_FL - .16f}, M_GRANITE_PALE, GR, 1 | 16 | 32, 1.1f, 48.40f); k.box({xw, cy - Yo - .05f, Z_FL - .18f}, {xt, cy + Yo + .05f, Z_FL}, L, CH, 1 | 2 | 32);",
  "k.box({xw, cy - Yo, Z0}, {xt, cy + Yo, Z_FL - .32f}, M_GRANITE_PALE, GR, 1 | 16 | 32, 1.1f, 48.20f); k.box({xw, cy - Yo - .025f, Z_FL - .33f}, {xt, cy + Yo + .025f, Z_FL}, M_GRANITE_PALE, GR, 1 | 2 | 32);")
a=s.index("    for (int j = 0; j < n; j++) { float x0 = xt + j * run, z = Z_FL - (j + 1) * rise;"); e=s.index("    const float xs[3] = {23.16f",a)
s=s[:a]+"""    // the steps: every one of four or five stones that differ in tone, the edge standing a little forward and worn pale, the riser below it brown with dirt
    for (int j = 0; j < n; j++) { const float x0 = xt + (j - 1) * run, x1 = xt + j * run, z = Z_FL - j * rise, ya = cy - Yi, yb = cy + Yi; const int c = 4 + (hashf(j, 7) > .5f); for (int q = 0; q < c; q++) { auto at = [&](int i) { return i == 0 ? ya : i == c ? yb : mixf(ya, yb, (i + .5f * (hashf(j * 9 + i, 57) - .5f) + (j & 1 ? .18f : -.18f)) / c); }; const float u0 = at(q) + (q ? .0025f : 0), u1 = at(q + 1) - (q + 1 < c ? .0025f : 0), h = hashf(j * 7 + q, 23), g = .90f + .22f * h, e = .022f, lip = .045f;
            const Tint tr = stoneTint({.250f * g, .222f * g, .186f * g}), re = stoneTint({.170f * g, .143f * g, .112f * g}), ed = stoneTint({.31f * g, .285f * g, .245f * g});
            k.at(tr); if (j) { b.quad({x0 - .03f, u0, z}, {x1 - .03f, u0, z}, {x1 - .03f, u1, z}, {x0 - .03f, u1, z}, M_STEP); k.at(ed); b.quad({x1 - .03f, u0, z}, {x1, u0, z - .003f}, {x1, u1, z - .003f}, {x1 - .03f, u1, z}, M_STEP); } k.at(ed); b.quad({x1, u0, z - lip}, {x1, u1, z - lip}, {x1, u1, z - .003f}, {x1, u0, z - .003f}, M_STEP);
            k.at(re); b.quad({x1 - e, u0, z - lip}, {x1 - e, u1, z - lip}, {x1, u1, z - lip}, {x1, u0, z - lip}, M_STEP); b.quad({x1 - e, u0, z - rise}, {x1 - e, u1, z - rise}, {x1 - e, u1, z - lip}, {x1 - e, u0, z - lip}, M_STEP); }
        k.at(stoneTint({.09f, .08f, .07f})); b.quad({x1 - e_, ya, z - rise}, {x1 - e_, yb, z - rise}, {x1 - e_, yb, z - .004f}, {x1 - e_, ya, z - .004f}, M_STEP); if (j) b.quad({x0 - .03f, ya, z - .004f}, {x1 - e_, ya, z - .004f}, {x1 - e_, yb, z - .004f}, {x0 - .03f, yb, z - .004f}, M_STEP); } b.tint = {};
"""+s[e:]
r("const Tint GR = stoneTint({.355f, .345f, .325f});","const float e_ = .026f; const Tint GR = stoneTint({.355f, .345f, .325f});")
r("const float xs[3] = {23.16f, 26.19f, 29.18f}, zs[3] = {Z_FL, 48.61f, 47.78f};","const float xs[3] = {23.10f, 26.12f, 29.12f}, zs[3] = {Z_FL, down(48.43f), down(47.55f)};")
r("k.box({xa - .05f, y0, Z0}, {xs[j], y1, zs[j] - .17f}, M_GRANITE_PALE, GR, 1 | 16 | 32, 1.05f, zs[j] - .17f); k.box({xa - (j ? .0f : .05f), y0 - .05f, zs[j] - .18f}, {xs[j] + .05f, y1 + .05f, zs[j]}, M_GRANITE_PALE, GR, 1); }",
  "k.box({xa - .05f, y0, Z0}, {xs[j], y1, zs[j] - .325f}, M_GRANITE_PALE, GR, 1 | 16 | 32); k.box({xa - (j ? .0f : .05f), y0 - .025f, zs[j] - .33f}, {xs[j] + .025f, y1 + .025f, zs[j]}, M_GRANITE_PALE, mas::shade(GR, 1.05f), 1); if (j == 2) k.box({xa - .3f, y0 - .22f, Z0}, {xs[j] + .30f, y1 + .22f, down(46.42f)}, M_GRANITE_PALE, mas::shade(GR, .8f), 16); }")
r("b.box({-a, px, z0}, {a, -out + .02f, z1}, L, 8);","b.box({-a, px, z0}, {a, -out + .02f, z1}, L, 8);")
# ---- things tied to the ground
r("const float zg = 45.76f;","const float zg = down(45.76f);"); r("const float zg2 = w.groundZ(XC + 1.5f, YC + BP + 1.6f);","const float zg2 = ground(w, XC + 1.5f, YC + BP + 1.6f);")
r("float H = PY + .58f;","float H = PY + OV;")
# ---- drawn out at the end
r("""    hero(w, 1084466)->hero = true; pieces(w); Kit k(w); body(k); roofs(k); ringDome(k); porch(k); extras(k); w.st.frame({0, 0, 0}); w.st.tint = {};""",
"""    hero(w, 1084466)->hero = true; pieces(w); const size_t v0 = w.st.v.size(), l0 = w.lights.size(); std::vector<size_t> i0; for (auto& q : w.inst) i0.push_back(q.size());
    Kit k(w); body(k); roofs(k); ringDome(k); porch(k); extras(k); w.st.frame({0, 0, 0}); w.st.tint = {};
    for (size_t i = v0; i < w.st.v.size(); i++) w.st.v[i].p.z = up(w.st.v[i].p.z); for (size_t i = l0; i < w.lights.size(); i++) w.lights[i].p.z = up(w.lights[i].p.z);
    for (size_t q = 0; q < w.inst.size(); q++) for (size_t i = q < i0.size() ? i0[q] : 0; i < w.inst[q].size(); i++) { Inst& n = w.inst[q][i]; if (n.p.z < 60.62f) n.hh *= 1.0153f; n.p.z = up(n.p.z); }""")
open(p,'w').write(s)
