R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/'
F=R0+'src/b_furnald.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:140]); s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# window: broad white frame
R("const float zs = 1 - 2 * BL[v], b = .058f, t = .042f;","const float zs = 1 - 2 * BL[v], b = .100f, t = .066f;")
R("{1, -b - .04f}, {1, -b}, -.028f","{1, -b - .055f}, {1, -b}, -.028f"); R("{-1, 0}, {-1, .10f}, .004f","{-1, 0}, {-1, .125f}, .004f")
R("BRF{230, 170, 186}","BRF{236, 186, 200}")
R("Tint{74, 90, 90} : Tint{uint8_t(96 * t), uint8_t(122 * t), uint8_t(134 * t)}","Tint{76, 90, 88} : Tint{uint8_t(102 * t), uint8_t(123 * t), uint8_t(128 * t)}")
# attic ornaments
i=s.index("    // attic: dark brick panels between the windows"); j=s.index("addP(w, N[k], L, 90, 1e9f, .8f); }",i)+len("addP(w, N[k], L, 90, 1e9f, .8f); }")
s=s[:i]+"""    // attic: sunk strips of brick between the windows, each in a thin raised border and with a bar of stone in it: lozenges (broad one on the axis of a wing), ovals, long spindles in the court; k 4 is the larger field with a pale centre
    for (int k = 0; k < 5; k++) { static const char* const N[5] = {"fu_oval_s", "fu_loz", "fu_lozc", "fu_spin", "fu_pale"}; static const float A[5] = {.155f, .20f, .26f, .13f, .39f}; const float a = A[k], h = .545f; std::vector<MeshBuilder> L; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {206, 158, 160}; m.quad({-a, -.014f, -h}, {a, -.014f, -h}, {a, -.014f, h}, {-a, -.014f, h}, M_BRICK_HALL); m.tint = WHT;
            { const float e = .042f, y = -.034f; for (int s = -1; s <= 1; s += 2) { m.box({s < 0 ? -a - e : a, y, -h - e}, {s < 0 ? -a : a + e, .0f, h + e}, M_LIMESTONE, 8 | 16 | 32); m.box({-a, y, s < 0 ? -h - e : h}, {a, .0f, s < 0 ? -h : h + e}, M_LIMESTONE, 8); } }
            if (k == 4) { m.box({-.23f, -.05f, -.38f}, {.23f, .0f, .38f}, M_LIMESTONE, 8); L.push_back(m); continue; }
            std::vector<vec2> o; if (k == 0) { const int n = l ? 8 : 16; for (int q = 0; q < n; q++) o.push_back({.10f * std::cos(2 * PI * q / n), .33f * std::sin(2 * PI * q / n)}); } else { const float rx = k == 1 ? .125f : k == 2 ? .155f : .085f, rz = k == 3 ? .40f : .335f, c = k == 3 ? .13f : .03f; o = {{rx, -c}, {rx, c}, {.018f, rz}, {-.018f, rz}, {-rx, c}, {-rx, -c}, {-.018f, -rz}, {.018f, -rz}}; }
            const float y0 = -.045f, y1 = -.062f; for (size_t q = 0; q < o.size(); q++) { const vec2 p = o[q], r = o[(q + 1) % o.size()]; m.quad({p.x, 0, p.y}, {r.x, 0, r.y}, {r.x, y0, r.y}, {p.x, y0, p.y}, M_LIMESTONE); m.quad({p.x, y0, p.y}, {r.x, y0, r.y}, {r.x * .72f, y1, r.y * .86f}, {p.x * .72f, y1, p.y * .86f}, M_LIMESTONE); } std::vector<vec3> f; for (vec2 p : o) f.push_back({p.x * .72f, y1, p.y * .86f}); m.poly(f, M_LIMESTONE); L.push_back(m); }
        addP(w, N[k], L, 90, 1e9f, .8f); }"""+s[j:]
cut("void attic(World& w","// ---- roof","""void attic(World& w, const Face& f, const std::vector<Win>& W, const std::vector<std::pair<float, const char*>>& orn, const std::vector<vec2>& fields = {}) {
    zone(w, f, ZT0 + .1f, ZE + .5f, M_LIMESTONE, STN, .16f, W, CS); for (auto& o : orn) w.put(o.second, fp(f, o.first, 0, 65.66f), f.yaw, 0, 0, STN);
    for (const vec2& q : fields) { zone(w, sub(f, q.x, q.y, -.014f, 0), 65.03f, 66.36f, M_BRICK_HALL, BRF, .15f, {}); }      // plain fields of brick from the sill course to the architrave
}
void wingAttic(World& w, const Face& f, float c) {       // large, small, large, large, small, large window with ornaments between
    attic(w, f, {{c - 3.85f, 1.04f, F9}, {c - 2.27f, .62f, F9}, {c - .94f, 1.04f, F9}, {c + .94f, 1.04f, F9}, {c + 2.27f, .62f, F9}, {c + 3.85f, 1.04f, F9}}, {{c - 4.72f, "fu_loz"}, {c - 2.92f, "fu_oval_s"}, {c - 1.73f, "fu_oval_s"}, {c, "fu_lozc"}, {c + 1.73f, "fu_oval_s"}, {c + 2.92f, "fu_oval_s"}, {c + 4.72f, "fu_loz"}}); }
void recessAttic(World& w, const Face& f, float c) {     // nine windows; seen square on from the air (drone1 146 s)
    std::vector<Win> W; std::vector<std::pair<float, const char*>> O; W.push_back({c, .98f, F9}); std::vector<vec2> B; for (int s = -1; s <= 1; s += 2) { for (float x : {2.88f, 4.91f, 6.36f, 7.82f}) W.push_back({c + s * x, .98f, F9}); for (float x : {.73f, 2.17f, 5.635f, 7.09f, 8.55f}) O.push_back({c + s * x, "fu_spin"}); O.push_back({c + s * 3.895f, "fu_pale"}); B.push_back({c + s * 1.45f - .45f, c + s * 1.45f + .45f}); } std::sort(W.begin(), W.end(), [](const Win& a, const Win& b) { return a.x < b.x; }); attic(w, f, W, O, B); }
""")
R('attic(w, retN(), {{1.43f, 1.10f, F9}}, {{2.6f, "fu_oval_s"}, {4.2f, "fu_oval_l"}, {5.7f, "fu_oval_l"}}); attic(w, retS(), {{5.14f, 1.10f, F9}}, {{4.05f, "fu_oval_s"}, {2.5f, "fu_oval_l"}, {1.0f, "fu_oval_l"}});',
  'attic(w, retN(), {{1.43f, 1.02f, F9}}, {{.62f, "fu_spin"}, {2.26f, "fu_spin"}, {5.62f, "fu_spin"}}, {{2.50f, 5.38f}}); attic(w, retS(), {{5.14f, 1.02f, F9}}, {{5.95f, "fu_spin"}, {4.31f, "fu_spin"}, {.98f, "fu_spin"}}, {{1.22f, 4.07f}});')
R("Q.push_back({x, 1.10f, F9});","Q.push_back({x, 1.04f, F9});")
R("upper(w, retN(), {1.43f}, .30f, .84f); upper(w, retS(), {5.14f}, .84f, .30f);","upper(w, retN(), {1.43f}, .30f, .69f); upper(w, retS(), {5.14f}, .69f, .30f);")
# attic course and architrave
R("prof(w, U, {{0, 0}, {.05f, 0}, {.05f, .12f}, {.09f, .15f}, {.15f, .22f}, {.17f, .26f}, {.17f, .33f}, {0, .40f}}, ZT0, M_LIMESTONE, STN);",
  "prof(w, U, {{0, -.05f}, {.05f, -.05f}, {.05f, .08f}, {.075f, .11f}, {.15f, .175f}, {.20f, .19f}, {.20f, .40f}, {.17f, .44f}, {.05f, .46f}, {.05f, .505f}, {.085f, .51f}, {.085f, .55f}, {0, .565f}}, ZT0, M_LIMESTONE, STN); prof(w, U, {{0, 66.365f - ZT0}, {.035f, 66.365f - ZT0}, {.045f, 66.40f - ZT0}, {.045f, 66.42f - ZT0}, {0, 66.435f - ZT0}}, ZT0, M_LIMESTONE, STN);")
# rolls: broad, grey-blue, with real cheeks; every sheet a little different
cut("void copper(World& w, std::vector<vec3> p) {","void roof(World& w) {","""void copper(World& w, std::vector<vec3> p) {             // one roof plane of old sheet copper: strips .60 m wide between batten rolls (width .08, height .05, greyer than the sheets); cross-locks come from the shader, which gets the width in ex[3]
    const float P = .60f; MeshBuilder& s = w.st; s.frame({0, 0, 0}); vec3 n{0, 0, 0}; for (size_t k = 0; k < p.size(); k++) n += cross(p[k], p[(k + 1) % p.size()]); n = normalize(n); const vec3 dn = normalize(vec3{n.x * n.z, n.y * n.z, -(n.x * n.x + n.y * n.y)}), al = cross(dn, n); float a0 = 1e9f, a1 = -1e9f; for (auto& q : p) { a0 = std::min(a0, dot(q, al)); a1 = std::max(a1, dot(q, al)); }
    auto half = [&](const std::vector<vec3>& q, float a, float sg) { std::vector<vec3> o; for (size_t k = 0; k < q.size(); k++) { const vec3 u = q[k], v = q[(k + 1) % q.size()]; const float da = sg * (dot(u, al) - a), db = sg * (dot(v, al) - a); if (da >= 0) o.push_back(u); if ((da > 0 && db < 0) || (da < 0 && db > 0)) o.push_back(mix(u, v, da / (da - db))); } return o; };
    const size_t v0 = s.v.size(); std::vector<vec3> rest = p; const int k0 = int(std::floor(a0 / P)), k1 = int(std::ceil(a1 / P)); for (int k = k0; k < k1; k++) { std::vector<vec3> q = half(half(p, k * P, 1), (k + 1) * P, -1); if (q.size() < 3) continue; const float t = .915f + .17f * h11(k * 7.31f + n.x * 13 + n.y * 29); s.tint = mas::shade(CU, std::min(1.f, t)); s.poly(q, M_COPPER); } (void)rest;
    const Tint ROLL{206, 216, 210}; const size_t v1 = s.v.size(); for (int k = k0 + 1; k < k1; k++) { const float a = k * P; std::vector<vec3> h; for (size_t e = 0; e < p.size(); e++) { const vec3 u = p[e], v = p[(e + 1) % p.size()]; const float da = dot(u, al) - a, db = dot(v, al) - a; if (da * db < 0) h.push_back(mix(u, v, da / (da - db))); } if (h.size() < 2) continue; std::sort(h.begin(), h.end(), [&](vec3 x, vec3 y) { return dot(x, dn) < dot(y, dn); });
        const vec3 A = h[0], B = h.back(), u = n * .052f, d = al * .042f, e = al * .030f; s.tint = ROLL; s.quad(A - e + u, B - e + u, B + e + u, A + e + u, M_COPPER); s.tint = mas::shade(ROLL, .62f); s.quad(A - d, B - d, B - e + u, A - e + u, M_COPPER); s.quad(B + d, A + d, A + e + u, B + e + u, M_COPPER); }
    for (size_t k = v0; k < s.v.size(); k++) { s.v[k].ex[3] = uint8_t(P * 100 + .5f); if (k < v1) s.v[k].ex[1] = 0; } s.tint = {};
}
""")
# old pale copper on upright work
R("void shade(MeshBuilder& b, size_t v0, float ao) {","void washed(MeshBuilder& b, size_t v0) { for (size_t k = v0; k < b.v.size(); k++) if (b.v[k].mat == M_COPPER) b.v[k].ex[1] = 200; }      // copper that has gone almost white (shaders/metal.glsl)\nvoid shade(MeshBuilder& b, size_t v0, float ao) {")
R("const Tint BODY{214, 222, 200};","const Tint BODY{216, 214, 205};"); R("m.tint = {}; L.push_back(m); }\n        addP(w, \"fu_dormer\"","m.tint = {}; washed(m, 0); L.push_back(m); }\n        addP(w, \"fu_dormer\"")
R("m.tint = {}; L.push_back(m); }\n        addP(w, \"fu_cowl\"","m.tint = {}; washed(m, 0); L.push_back(m); }\n        addP(w, \"fu_cowl\"")
R("m.tint = {}; L.push_back(m); }\n        addP(w, side < 0","m.tint = {}; washed(m, 0); L.push_back(m); }\n        addP(w, side < 0")
R("v.c[2] = CU.b; v.ex[1] = 0; }","v.c[2] = CU.b; v.ex[1] = 200; }")
R("{.60f, .84f}, {.10f, .78f}, {-.34f, .70f}}, ZE, M_COPPER, CU);","{.60f, .84f}, {.10f, .78f}, {-.34f, .70f}}, ZE, M_COPPER, CU); washed(b, vg);"); R("    prof(w, U, {{.55f, .49f}, {.62f, .49f}","    const size_t vg = b.v.size(); prof(w, U, {{.55f, .49f}, {.62f, .49f}")
# scrolls flatter
R("C(a, .018f, .006f), C(a, -.018f, .030f), C(b, -.018f, .030f), C(b, .018f, .006f)","C(a, .016f, .004f), C(a, -.016f, .016f), C(b, -.016f, .016f), C(b, .016f, .004f)"); R("C(b, .018f, .006f), C(b, -.018f, .030f), C(a, -.018f, .030f), C(a, .018f, .006f)","C(b, .016f, .004f), C(b, -.016f, .016f), C(a, -.016f, .016f), C(a, .016f, .004f)")
R("strip(side < 0 ? -W : W - .055f, side < 0 ? -W + .055f : W, -H + .05f, H - .05f, .035f);","strip(side < 0 ? -W : W - .07f, side < 0 ? -W + .07f : W, -H + .05f, H - .05f, .04f);")
# upright parts of the vents and stair heads
R("    b.frame({0, 0, 0}); const Tint PAN{222, 230, 208}, RIB{250, 250, 232};","    const size_t vp = b.v.size(); b.frame({0, 0, 0}); const Tint PAN{208, 218, 200}, RIB{236, 238, 224};"); R("71.93f}, .22f, CU); }\n    b.tint = {};","71.93f}, .22f, CU); }\n    b.tint = {}; washed(b, vp);")
R("b.tint = {255, 96, 200}; b.tri(a, c, g","b.tint = {255, 84, 128}; b.tri(a, c, g")
open(F,'w').write(s); print('ok')
