import re
p='src/b_earl.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
# --- constants
r("E = 17.52f, EP = 17.82f, W = -12.57f,","E = 17.52f, EP = 17.82f, W = -12.73f,")
r("AN = 5.16f, D = .15f, RD = .11f;","AN = 5.26f, AO = 5.46f, D = .15f, RD = .11f, OV = .90f;")
r("the pavilions, the antae and how far they stand out, depth of the recesses between the piers","the pavilions, the antae (AO: the strip of the entablature over them) and how far they stand out, depth of the recesses between the piers, how far the cornice stands out (lidar, and the shadow it throws in April)")
r("const float PX = 19.62f, PY = 5.137f, CX = 19.17f;","const float PX = 19.35f, PY = 5.137f, CX = 18.90f;")
r("const float SL = .44f, SW = .37f;                                                              // pitch of the gables, of the wider one towards Broadway",
"const float SL = .433f, SW = .426f, SR = .452f, GW = 5.15f;                                    // pitch of the gables, of the one towards Broadway, of the roofs; half width that one is set out from: it ends before the corners\n"
"// All heights in this file were read off photographs with a ruler that proved 1.5 % short when the 2017 lidar was laid beside it (eaves 60.61, platform 49.27, cheek walls 48.43 and 47.55, attic 65.09, drum 68.74, ball 79.15);\n"
"// both photographs of April 2026 fit better with the longer walls too. So the building is modelled on the old ruler and drawn out at the end: up() is where a height of the model comes to stand, down() the way back for things given in true heights.\n"
"const vec2 kUp[] = {{60.62f, 60.62f}, {65.40f, 65.09f}, {65.86f, 65.62f}, {69.01f, 68.74f}, {73.20f, 72.93f}, {73.85f, 73.51f}, {90.f, 89.66f}};\n"
"float up(float z) { if (z < 60.62f) return 60.62f + (z - 60.62f) * 1.0153f; for (size_t k = 0; k + 1 < std::size(kUp); k++) if (z < kUp[k + 1].x) return mixf(kUp[k].y, kUp[k + 1].y, (z - kUp[k].x) / (kUp[k + 1].x - kUp[k].x)); return z; }\n"
"float down(float z) { if (z < 60.62f) return 60.62f + (z - 60.62f) / 1.0153f; for (size_t k = 0; k + 1 < std::size(kUp); k++) if (z < kUp[k + 1].y) return mixf(kUp[k].x, kUp[k + 1].x, (z - kUp[k].y) / (kUp[k + 1].y - kUp[k].y)); return z; }\n"
"float ground(const World& w, float x, float y) { return down(w.groundZ(x, y)); }")
r("COR{204, 196, 180}, FRZ{202, 186, 160}","COR{186, 180, 166}, FRZ{198, 181, 150}")
r("ROOF{112, 131, 121}","ROOF{98, 124, 114}")
# plan: strip of the entablature beside the porch
r("if (porch) { a.push_back({E, -PY}); a.push_back({PX, -PY}); } else if (antae) for (vec2 q : Line{{E, -AN}, {17.745f, -AN}, {17.745f, -4.93f}, {EP + D, -4.93f}}) a.push_back(q);",
  "if (porch) { if (antae) for (vec2 q : Line{{E, -AO}, {17.745f, -AO}, {17.745f, -PY}}) a.push_back(q); else a.push_back({E, -PY}); a.push_back({PX, -PY}); } else if (antae) for (vec2 q : Line{{E, -AN}, {17.745f, -AN}, {17.745f, -5.04f}, {EP + D, -5.04f}}) a.push_back(q);")
# column: drawn out, flutes end under a flat ring
r("""proto(w, "earl_col", {38, 110, 1e9f}, 9.4f, true, column);""","""proto(w, "earl_col", {38, 110, 1e9f}, 9.4f, true, [&](MeshBuilder& m, int l) { column(m, l); for (auto& v : m.v) v.p.z *= 1.0153f; });""")
r("std::vector<vec2>{{.45f, 8.60f}, {.476f, 8.63f}, {.480f, 8.66f}","std::vector<vec2>{{.43f, 8.626f}, {.477f, 8.632f}, {.480f, 8.66f}")
# triglyph, mutule
a=s.index("""    proto(w, "earl_tri","""); b=s.index("""    proto(w, "earl_eye","""); s=s[:a]+"""    proto(w, "earl_tri", {45, 1e9f}, 1.f, false, [&](MeshBuilder& m, int l) {                    // triglyph from the taenia to the soffit: the three bars barely stand out of the frieze, an open joint at either side; its strip and six drops below
        const float h = Z_CO - Z_FR + .13f, a = .235f, y = -.022f, d = .014f; if (l) m.box({-a, y, 0}, {a, .01f, h}, L, 8 | 16 | 32);
        else { m.box({-a, y, h - .07f}, {a, .01f, h}, L, 8 | 32); for (int k = -1; k <= 1; k++) { float c = k * a * .667f, e = a * .20f, o = a * .333f; m.quad({c - e, y, 0}, {c + e, y, 0}, {c + e, y, h - .07f}, {c - e, y, h - .07f}, L); m.quad({c - o, d, 0}, {c - e, y, 0}, {c - e, y, h - .09f}, {c - o, d, h - .09f}, L); m.quad({c + e, y, 0}, {c + o, d, 0}, {c + o, d, h - .09f}, {c + e, y, h - .09f}, L); }
            m.tint = {104, 92, 74}; for (float s : {-1.f, 1.f}) m.quad({s * (a + .008f) - .005f, -.002f, 0}, {s * (a + .008f) + .005f, -.002f, 0}, {s * (a + .008f) + .005f, -.002f, h}, {s * (a + .008f) - .005f, -.002f, h}, L); m.tint = {}; }
        m.box({-a - .02f, -.075f, -.115f}, {a + .02f, .01f, -.055f}, L, 8 | 32); if (!l) for (int k = 0; k < 6; k++) { float x = -a + .02f + k * (2 * a - .04f) / 5; m.cyl({x, -.045f, -.165f}, {x, -.045f, -.115f}, .030f, .022f, 6, L); } });
    proto(w, "earl_mut", {40, 1e9f}, .7f, false, [&](MeshBuilder& m, int l) { m.box({-.235f, -.57f, -.038f}, {.235f, .0f, .01f}, L, 8 | 32); if (!l) for (int r = 0; r < 3; r++) for (int k = 0; k < 6; k++) { float x = -.19f + k * .076f, y = -.52f + r * .19f; m.cyl({x, y, -.072f}, {x, y, -.038f}, .026f, .020f, 6, L); } });      // a thin wide plate under the soffit with three rows of drops
"""+s[b:]
# discs of the drum: flat plates
a=s.index("""    proto(w, "earl_disc","""); b=s.index("\n",a)+1; s=s[:a]+"""    proto(w, "earl_disc", {40, 140, 1e9f}, 1.f, false, [&](MeshBuilder& m, int l) { int n = l == 0 ? 36 : l == 1 ? 18 : 10; m.tint = {}; disc(m, {{0, .012f}, {.555f, .012f}, {.562f, .004f}, {.562f, -.05f}}, n, L); m.tint = {96, 88, 80}; disc(m, {{.560f, .003f}, {.576f, .003f}}, n, L); m.tint = {}; });      // a plate flush with the brick
"""+s[b:]
r("std::vector<vec2>{{.42f, .02f}, {.46f, .13f}, {.66f, .13f}, {.68f, -.05f}} : std::vector<vec2>{{.40f, -.03f}, {.41f, .08f}, {.44f, .10f}, {.56f, .11f}, {.58f, .15f}, {.63f, .165f}, {.665f, .15f}, {.68f, .10f}, {.68f, -.05f}}",
  "std::vector<vec2>{{.42f, .02f}, {.46f, .10f}, {.70f, .10f}, {.72f, -.05f}} : std::vector<vec2>{{.42f, -.03f}, {.43f, .06f}, {.46f, .08f}, {.60f, .085f}, {.62f, .11f}, {.68f, .12f}, {.71f, .105f}, {.725f, .07f}, {.725f, -.05f}}")
# sashes of the front
r("""{"earl_w11t", .82f, 1.41f, 1, 1, 1, .20f, TE, 0, false},""","""{"earl_w11t", .82f, 1.41f, 1, 1, 1, .20f, TE, 0, false}, {"earl_w11g", .82f, 1.41f, 1, 1, 1, .80f, {132, 164, 146}, 0, false}, {"earl_w11s", .82f, 1.41f, 1, 1, 1, .95f, {150, 172, 156}, 0, false}, {"earl_w11b", .82f, 1.41f, 1, 1, 1, .60f, {126, 166, 184}, 0, false},""")
r("""    if (wide) return "earl_w11"; if (north""","""    if (wide && up && q.p.x > E) return q.p.y < -1 ? "earl_w11g" : q.p.y > 1 ? "earl_w11b" : "earl_w11s";      // the three over the porch: February 2021 and December 2022 agree
    if (wide) return "earl_w11"; if (north""")
# capitals: dedupe, true profile
r("""    for (auto& q : piers) k.sweep(q, false, {{-.01f, Z_CAP}, {.035f, Z_CAP + .005f}, {.035f, Z_CAP + .17f}, {.05f, Z_CAP + .19f}, {.05f, Z_CAP + .24f}, {.09f, Z_CAP + .32f}, {.125f, Z_CAP + .36f}, {.125f, Z_AR - .015f}, {.02f, Z_AR}}, L, ST);""",
"""    for (auto& q : piers) { q.erase(std::unique(q.begin(), q.end(), [](vec2 a, vec2 c) { return length(a - c) < .002f; }), q.end()); k.sweep(q, false, {{-.01f, Z_CAP}, {.030f, Z_CAP + .005f}, {.030f, Z_CAP + .175f}, {.042f, Z_CAP + .185f}, {.042f, Z_CAP + .215f}, {.105f, Z_CAP + .222f}, {.112f, Z_CAP + .255f}, {.128f, Z_CAP + .29f}, {.150f, Z_CAP + .312f}, {.150f, Z_CAP + .33f}, {.162f, Z_CAP + .334f}, {.162f, Z_AR - .055f}, {.172f, Z_AR - .045f}, {.172f, Z_AR - .012f}, {.02f, Z_AR}}, L, ST); }""")
# frieze rules
r("bool porch = c.x > EP + .1f || (c.x > E - .01f && std::fabs(c.y) < PY + .01f)","bool porch = c.x > E + .05f")
r("""k.put(f, "earl_mut", m + j * h / n * .985f, -.06f, 60.175f, 0, 0, COR);""","""k.put(f, "earl_mut", m + j * h / n * .985f, -.16f, Z_CO + .135f, 0, 0, {206, 199, 182});""")
r("0, 0, {208, 197, 176}","0, 0, {202, 186, 156}",2)
r("""const std::vector<Prof> bed{{0, Z_CO}, {.06f, Z_CO + .01f}, {.07f, Z_CO + .06f}, {.12f, Z_CO + .12f}, {.13f, Z_CO + .17f}, {.46f, Z_CO + .175f}, {.46f, Z_CR - .02f}, {.49f, Z_CR}, {-.3f, Z_CR + .03f}};""",
"""const std::vector<Prof> bed{{0, Z_CO + .02f}, {.05f, Z_CO + .03f}, {.06f, Z_CO + .07f}, {.10f, Z_CO + .11f}, {.11f, Z_CO + .13f}, {.72f, Z_CO + .135f}, {.725f, Z_CO + .112f}, {.765f, Z_CO + .112f}, {.765f, Z_CR - .055f}, {.785f, Z_CR - .05f}, {.79f, Z_CR - .015f}, {.81f, Z_CR}, {-.3f, Z_CR + .03f}};""")
r("mas::stones(b, Q, true, bed, L, 1.25f, .34f, 3);","mas::stones(b, Q, true, bed, L, 1.25f, .10f, 3);")
r("""const std::vector<Prof> sima{{.44f, Z_CR - .005f}, {.49f, Z_CR}, {.50f, Z_CR + .04f}, {.53f, Z_CR + .11f}, {.575f, Z_CR + .155f}, {.58f, Z_EV}, {.56f, Z_EV + .012f}, {-.24f, Z_EV + .06f}, {-.24f, Z_EV - .1f}}; const float O58 = .58f;""",
"""const std::vector<Prof> sima{{.74f, Z_CR - .005f}, {.80f, Z_CR}, {.81f, Z_CR + .04f}, {.84f, Z_CR + .11f}, {.885f, Z_CR + .155f}, {.90f, Z_CR + .17f}, {OV, Z_EV}, {OV - .02f, Z_EV + .012f}, {-.24f, Z_EV + .02f}, {-.24f, Z_EV - .1f}};""")
r("Line a{{W - O58, -A}, {-X1, -A}","Line a{{W, -GW - .5f}, {W, -A}, {-X1, -A}")
r("{-PV, -BP - O58}}, c{{PV, -BP - O58}","{-PV, -BP - OV}}, c{{PV, -BP - OV}"); r("{PX + O58, -PY}}","{PX + OV, -PY}}")
r("mas::stones(b, a, false, sima, L, 1.25f, .34f, 5); mas::stones(b, c, false, sima, L, 1.25f, .34f, 7);","mas::stones(b, a, false, sima, L, 1.25f, .10f, 5); mas::stones(b, c, false, sima, L, 1.25f, .10f, 7);")
# gables
r("const float H = hw + .58f, O = .58f;","const float H = hw + OV, O = OV;")
r("""{{0, Z_CO - .05f}, {.06f, Z_CO}, {.07f, Z_CO + .06f}, {.12f, Z_CO + .12f}, {.13f, Z_CO + .17f}, {.46f, Z_CO + .175f}, {.46f, Z_CR - .02f}, {.49f, Z_CR}, {.50f, Z_CR + .04f}, {.53f, Z_CR + .11f}, {.575f, Z_CR + .155f}, {.58f, Z_EV}, {.56f, Z_EV + .02f}, {-depth, Z_EV + .05f}, {-depth, Z_EV - .15f}};""",
"""{{0, Z_CO - .05f}, {.06f, Z_CO}, {.07f, Z_CO + .06f}, {.12f, Z_CO + .10f}, {.13f, Z_CO + .13f}, {.765f, Z_CO + .135f}, {.765f, Z_CR - .02f}, {.80f, Z_CR}, {.81f, Z_CR + .04f}, {.84f, Z_CR + .11f}, {.885f, Z_CR + .155f}, {OV, Z_EV}, {OV - .02f, Z_EV + .02f}, {-depth, Z_EV + .05f}, {-depth, Z_EV - .15f}};""")
r("float xu = hw + std::max(.46f, u.x), xv = hw + std::max(.46f, v.x);","float xu = hw + std::max(.765f, u.x), xv = hw + std::max(.765f, v.x);")
r("g = low * (n & 1 ? 1 - .06f * h : 1 - .34f * (.2f + .8f * h * h));","g = low * (n & 1 ? 1 - .05f * h : 1 - .16f * (.2f + .8f * h * h));")
r("{x - e2, -.555f, Z(x, Z_EV + .024f)}, {x + e2, -.555f, Z(x, Z_EV + .024f)}","{x - e2, -OV + .025f, Z(x, Z_EV + .024f)}, {x + e2, -OV + .025f, Z(x, Z_EV + .024f)}")
s=s.replace("-.464f, Z(x,","-.769f, Z(x,")
r("gable(k, {W, 0}, -PI / 2, A, .22f, SW, BK);","gable(k, {W, 0}, -PI / 2, GW, .22f, SW, BK);")
# roofs
r("const float zr = Z_RG - .06f, xa = X1 - .1f, xm = 17.75f, xb = PX - .22f, ye = A - .74f, ze = zr - ye * SL, yw = A - .26f, zw = zr - yw * SW;","const float zr = Z_RG - .01f, xa = X1 - .1f, xm = 17.75f, xb = PX - .22f, ye = A - .54f, ze = zr - ye * SR, yw = ye, zw = ze;")
r("slope(k, xm, xb, ye - .25f, zr, zr - (ye - .25f) * SL, s, .40f, 5.02f);","slope(k, xm, xb, ye - .25f, zr, zr - (ye - .25f) * SR, s, .40f, 5.02f);")
r("{ const float y = ye - .25f, z = zr - y * SL;","{ const float y = ye - .25f, z = zr - y * SR;")
r("z1 = zr - (.05f + q * .31f) * SL + .10f;","z1 = zr - (.05f + q * .31f) * SR + .10f;")
r("float y = 5.18f, z = zr - y * SL; vec3 u{16.58f, s * (y - .27f), z + .27f * SL}, v{16.58f, s * (y + .27f), z - .27f * SL}","float y = 5.18f, z = zr - y * SR; vec3 u{16.58f, s * (y - .27f), z + .27f * SR}, v{16.58f, s * (y + .27f), z - .27f * SR}")
# attic
r("{.15f, 64.93f}, {.42f, 64.94f}, {.42f, 65.13f}, {.44f, 65.15f}, {.46f, 65.18f}, {.50f, 65.26f}, {.53f, 65.31f}, {.53f, 65.35f}, {.51f, 65.365f}, {-.02f, 65.44f}}, L, 1.25f, .38f, 9);","{.15f, 64.93f}, {.73f, 64.94f}, {.73f, 65.13f}, {.75f, 65.15f}, {.77f, 65.18f}, {.81f, 65.26f}, {.84f, 65.31f}, {.84f, 65.35f}, {.82f, 65.365f}, {-.02f, 65.44f}}, L, 1.25f, .12f, 9);")
s=s.replace("65.76f}","65.83f}").replace("65.765f}","65.835f}")
r("w.headers(0, f.len, w.course(63.55f), 1, .008f);","for (int j = 0; j < 4; j++) w.headers(0, f.len, w.course(63.42f) + w.courses(2 * j), 1, .008f);")
open(p,'w').write(s)
