p='src/b_chandler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n or (n==0 and c>0), (c,a[:90]); s=s.replace(a,b)
R('''//   stone base to 47.94 | recessed bays with windows 47.7-51.1, 52.7-55.8, 57.3-59.6, 60.9-63.0 and lozenges between them | string 63.2-63.95 |
//   windows 64.3-66.0 | stone cornice 66.3-67.2 with copper cresting to 68.1 | arcade of two storeys 68.2-73.6 | frieze 74.3-75 | eaves 75.7
// The upper storeys stand 30 cm back from the lower ones. North side and the court below 44 are not in any film.''','''//   stone base to 47.94 | recessed bays with windows 47.7-51.1, 52.7-55.8, 57.3-59.6, 60.9-63.0 and lozenges between them | string 63.3-63.8 |
//   windows 64.3-66.0 | stone cornice with dentils 66.3-67.2, copper cresting to 67.8 | arcade of two storeys 68.2-73.7 | architrave and frieze 74.4-75.1 | eaves 75.7
// The upper storeys stand 30 cm back from the lower ones. Bays, arcade, string, roof sheets and fans: two photographs by the owner (the Broadway front from above, the north end of the
// court side from the plaza), cameras solved on the lidar to a few pixels; the north front with its blind end bays from the second one. The court below 44 is in no picture.''')
R('const float AX = 118.25f, PITCH = 3.23f, PEND = 13.0f;','const float AX = 118.35f, PITCH = 3.27f, PEND = 13.10f;')
R('const Tint BK{214, 196, 200}, ST{232, 226, 218}, CU{236, 240, 238}, CUD{74, 86, 82}, SASH{52, 62, 58}, BLIND{126, 138, 132}, WHT{226, 230, 236};','const Tint BK{236, 218, 206}, ST{242, 238, 230}, CU{240, 250, 238}, CUD{74, 86, 82}, SASH{52, 62, 58}, BLIND{166, 178, 170}, WHT{214, 218, 224}, MINT{112, 156, 138}, SOOT{66, 60, 56};')
R('const float AH = .72f, AHH = 1.29f, ASP = .57f;','const float ZA = 73.72f, FR = 74.43f, IMP = 72.77f;                       // top of the arches, foot of the architrave, foot of the impost band\nconst float AH = .72f, AHH = 1.19f, ASP = .47f;')
R('const float rl = -.12f;','const float rl = -.06f;')
R('''b.quad({-r, .004f, .02f}, {r, .004f, .02f}, {r, .004f, ASP}, {-r, .004f, ASP}, M_PAINT); });''','''b.quad({-r, .004f, -.03f}, {r, .004f, -.03f}, {r, .004f, ASP}, {-r, .004f, ASP}, M_PAINT); });
    add("chd_archlow", 1, 1e9f, [](MeshBuilder& b, int) { const float r = AH - .105f; b.quad({-r, .028f, -.80f}, {r, .028f, -.80f}, {r, .028f, -.10f}, {-r, .028f, -.10f}, M_PAINT); });      // the same blind drawn down behind the lower sash''')
R('q.name == "chd_archshade") q.radius','q.name == "chd_archshade" || q.name == "chd_archlow") q.radius')
i=s.index('    h96::proto(w, "chd_stack"'); j=s.index('}, 60);\n',i)+7
s=s[:i]+'''    h96::proto(w, "chd_stack", [](MeshBuilder& b, int l) {                // exhaust fan: ringed neck, a barrel of two half shells with a lens-shaped gap towards the street and the court, dark ring, tapering hood
        int n = l ? 10 : 24; b.lathe({{.64f, 0}, {.64f, .10f}, {.60f, .12f}, {.60f, .42f}, {.66f, .43f}, {.66f, .52f}, {.60f, .54f}, {.60f, .86f}, {.64f, .88f}, {.64f, .98f}, {.58f, 1.0f}, {.58f, 1.10f}, {.86f, 1.24f}, {.90f, 1.30f}, {.935f, 1.75f}, {.945f, 2.2f}, {.93f, 2.62f}}, n, {0, 0, 0}, M_PAINT); b.lathe({{.955f, 2.68f}, {.92f, 2.86f}, {.84f, 3.22f}, {.81f, 3.31f}, {.76f, 3.31f}, {.73f, 3.0f}}, n, {0, 0, 0}, M_PAINT); b.lathe({{.925f, 2.60f}, {.925f, 2.72f}}, n, {0, 0, 0}, M_DARK); b.cyl({0, 0, 2.9f}, {0, 0, 3.05f}, .74f, .74f, n, M_DARK);
        for (int e = 0; e < 2; e++) { b.frame({0, 0, 0}, e * PI + PI / 2); const int m = l ? 3 : 7; for (int k = 0; k < m; k++) { auto P = [&](int q) { float f = float(q) / m; return vec3{.095f * std::sqrt(std::max(0.f, std::sin(PI * f))), -(.925f + .035f * std::sin(PI * clampf(f * .8f + .1f, 0, 1))), 1.34f + 1.26f * f}; }; vec3 p = P(k), q = P(k + 1); b.quad({-p.x, p.y, p.z}, {p.x, p.y, p.z}, {q.x, q.y, q.z}, {-q.x, q.y, q.z}, M_DARK); } }
        b.frame({0, 0, 0}); }, 60);
'''+s[j:]
# arcade
R('zs = tall ? 67.95f : 71.05f, zt = 73.58f,','zs = tall ? 67.95f : 71.36f, zt = ZA,')
R('{x + .20f, 74.30f}, {x - .20f, 74.30f}','{x + .20f, FR}, {x - .20f, FR}',2)
R('{x - .125f, zt - .02f}, {x + .125f, zt - .02f}','{x - .125f, zt + .06f}, {x + .125f, zt + .06f}',2)
R('fp(f, x, y, 73.58f - AHH)','fp(f, x, y, ZA - AHH)')
R('if (v < .62f) w.put("chd_archshade", p, f.yaw, AH, AHH, BLIND);','if (v < .85f) w.put("chd_archshade", p, f.yaw, AH, AHH, BLIND); if (v < .50f) w.put("chd_archlow", p, f.yaw, AH, AHH, mas::shade(BLIND, .92f));')
R('const float a = 69.60f, c = 71.02f, yy = y;','const float a = 69.75f, c = 71.34f, yy = y;')
R('int c = v < .30f ? 0 : v < .45f ? 1 : v < .70f ? 2 : v < .85f ? 3 : 4;','int c = v < .16f ? 0 : v < .30f ? 1 : v < .62f ? 2 : v < .80f ? 3 : 4;')
# side
R('int base; bool l, r, both = false; };','int base; bool l, r, both = false; std::vector<vec2> blind = {}; };')
R('drawn as whole corner piers)\nvoid side','''drawn as whole corner piers); blind: bays without a window
// the brick beside every window has a column of dark headers, one stretcher in from the jamb, in every other course: single bricks a few millimetres proud of the wall
void darkHeaders(MeshBuilder& b, const mas::Wall& W, float x, float z0, float z1, float y, int side) { const float hd = W.s.hd, H = W.courses(1), xa = side > 0 ? x + W.s.st : x - W.s.st - hd; int k = int(std::round(W.course(z0) / H)) + 1; if (k & 1) k++; for (float z = k * H; z + H < z1; z += 2 * H, k += 2) { float zz = W.course(z), id = float((k * 37 + int(x * 91)) & 1023); const float e = .004f; b.tint = mas::vary({92, 78, 80}, hash2(k, int(x * 77)), .16f); size_t v0 = b.v.size(); vec3 n{0, -1, 0}; uint32_t q[4] = {b.vert({xa + .003f, y - e, zz + .004f}, n, id, 1, B), b.vert({xa + hd - .003f, y - e, zz + .004f}, n, id + 1, 1, B), b.vert({xa + hd - .003f, y - e, zz + H - .003f}, n, id + 1, 2, B), b.vert({xa + .003f, y - e, zz + H - .003f}, n, id, 2, B)}; b.i.insert(b.i.end(), {q[0], q[1], q[2], q[0], q[2], q[3]}); for (size_t v = v0; v < b.v.size(); v++) { b.v[v].ex[1] = mas::mm(hd, .002f); b.v[v].ex[3] = mas::mm(H, .001f); } } b.tint = {}; }
void side''')
R('W.panel(e.x, e.y, z0, 63.36f, RD); W.panel(e.x, e.y, 63.95f, 66.35f, RD);','W.panel(e.x, e.y, z0, 63.27f, RD); W.panel(e.x, e.y, 63.80f, 66.35f, RD);')
R('W.soldiers(x - AH - .1f, x + AH + .1f, HZ[t], .22f); } } W.build();','W.soldiers(x - AH - .1f, x + AH + .1f, HZ[t], .22f); } }\n    for (auto& e : s.blind) { W.panel(e.x, e.y, z0, 63.27f, RD); W.panel(e.x, e.y, 63.80f, 66.35f, RD); } W.build();\n    for (float x : s.win) { vec2 e = ends(x); for (int t = 0; t < 5; t++) for (int g = -1; g <= 1; g += 2) { float j = x + g * AH, room = g > 0 ? e.y - j : j - e.x; if (room > W.s.st + W.s.hd + .02f) darkHeaders(b, W, j, SZ[t], HZ[t], RD, g); else { float q = g > 0 ? e.y : e.x; if (!inPil(q + g * .1f)) darkHeaders(b, W, q, SZ[t] - .2f, HZ[t] + .3f, 0, g); } } }\n    for (auto& e : s.blind) for (int t = 0; t < 5; t++) { float m = (e.x + e.y) / 2; b.tint = mas::vary(ST, uint32_t(m * 71 + t), .05f); if (t < 3) mas::block(b, e.x + .005f, e.y - .005f, HZ[t] + .06f, HZ[t] + .30f, RD, .045f, .006f, L); if (t) mas::block(b, e.x + .005f, e.y - .005f, SZ[t] - .20f, SZ[t], RD, .06f, .006f, L); if (t >= 1 && t <= 3) { float zc = (SZ[t] - .20f + HZ[t - 1] + .30f) / 2; mas::block(b, {{m - .375f, zc}, {m, zc - .205f}, {m + .375f, zc}, {m, zc + .205f}}, RD, .03f, .006f, L); } }')
R('for (float x : s.win) cut.push_back(ends(x)); std::sort(cut','for (float x : s.win) cut.push_back(ends(x)); for (auto& e : s.blind) cut.push_back(e); std::sort(cut')
R('mas::block(b, g.x, g.y, 63.20f, 63.46f, 0, .045f, .008f, L);','mas::block(b, g.x, g.y, 63.03f, 63.29f, 0, .045f, .008f, L);')
R('s.base ? z0 - .5f : s.zb, 63.46f, .456f, .04f); pier(a, c, 0, d, 63.9f, 66.45f, 0, .04f);','s.base ? z0 - .5f : s.zb, 63.29f, .456f, .04f); pier(a, c, 0, d, 63.73f, 66.45f, 0, .04f);')
R('U1 = 74.32f, d0 =','U1 = FR + .02f, d0 =')
R('V.rainZ = 74.3f; auto up','V.rainZ = FR; auto up')
R('arcade(w, V, f, x, s.base != 0, r);','arcade(w, V, f, x, true, r);')
R('for (float x : s.win) solid.push_back({x - AH - .01f, x + AH + .01f});','for (float x : s.win) solid.push_back({x - AH - .01f, x + AH + .01f}); for (auto& e : s.blind) solid.push_back(e);')
R('V.leave(a, c, 72.67f, 72.87f); b.tint = ST; mas::block(b, a, c, 72.67f, 72.87f, UP, .025f, .004f, L);','V.leave(a, c, IMP, IMP + .26f); b.tint = ST; mas::block(b, a, c, IMP, IMP + .26f, UP, .025f, .004f, L);')
R('73.72f + .35f * std::sin(i * PI / 12)','73.83f + .35f * std::sin(i * PI / 12)')
R('V.leave(c); b.tint = ST; mas::block(b, c, UP, .02f, .012f, L); }\n    V.build();','''V.leave(c); b.tint = ST; mas::block(b, c, UP, .02f, .012f, L); }
    for (auto& e : s.blind) { float m = (e.x + e.y) / 2; for (float z : {69.62f, 70.62f}) { V.leave(e.x, e.y, z, z + .20f); b.tint = ST; mas::block(b, e.x, e.y, z, z + .20f, UP, .025f, .004f, L); } std::vector<vec2> k{{m - .125f, ZA + .06f}, {m + .125f, ZA + .06f}, {m + .20f, FR}, {m - .20f, FR}}; V.leave(k); mas::block(b, k, UP + .02f, .11f, .012f, L); }
    V.build(); for (float x : s.win) for (int g = -1; g <= 1; g += 2) darkHeaders(b, V, x + g * AH, 68.0f, IMP - .02f, UP, g);''')
R('mas::run(b, path, false, cap, 73.83f, L); }','mas::run(b, path, false, cap, FR - .47f, L); }')
i=s.index('    std::vector<float> holes;'); j=s.index('\n}\n// ---- stone bases',i)
s=s[:i]+'''    std::vector<float> holes; for (float x : s.win) holes.push_back(x); for (auto& e : s.blind) holes.push_back((e.x + e.y) / 2); frieze(b, f, d0 - (s.l ? .13f : 0), f.len - d1 + (s.r ? .13f : 0), holes);'''+s[j:]
R('// ---- one side ---','''// architrave and frieze over the arcade: a flat band, a fillet, then smooth stone with the dark air holes; soot hangs from the eaves and round the holes
void frieze(MeshBuilder& b, const Face& f, float x0, float x1, const std::vector<float>& holes) {
    const float yf = UP - .13f; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = ST; b.box({x0, yf, FR}, {x1, yf + .2f, FR + .15f}, L, 1 | 2 | 8 | 32); mas::block(b, x0 - .03f, x1 + .03f, FR + .15f, FR + .20f, yf, .035f, .006f, L); std::vector<float> X{x0, x1}; for (float x : holes) for (float d : {-.62f, -.42f, .42f, .62f}) X.push_back(clampf(x + d, x0, x1)); for (float x = x0 + .6f; x < x1; x += .83f) X.push_back(x); std::sort(X.begin(), X.end());
    const float Z[5] = {FR + .20f, 74.68f, 74.82f, 74.95f, 75.08f}; auto in = [&](float x) { for (float h : holes) if (std::fabs(x - h) < .42f - .002f) return true; return false; }; auto dark = [&](float x, int j) { float near = 1e9f; for (float h : holes) near = std::min(near, std::max(0.f, std::fabs(x - h) - .42f)); float n = .5f + .5f * std::sin(x * 2.3f + f.yaw * 5) * std::sin(x * 5.1f + 1); float k = j == 4 ? 1.f : j == 3 ? .35f + .5f * n : j == 2 ? .30f * n : j == 1 ? .10f * n : 0; k = std::max(k, (j ? .75f : .3f) * std::exp(-near * 5)); return clampf(k, 0, 1); };
    for (size_t i = 0; i + 1 < X.size(); i++) { float a = X[i], c = X[i + 1]; if (c - a < .004f) continue; bool h = in((a + c) / 2); for (int j = 0; j < 4; j++) { if (h && (j == 1 || j == 2)) continue; size_t v0 = b.v.size(); b.tint = ST; b.quad({a, yf, Z[j]}, {c, yf, Z[j]}, {c, yf, Z[j + 1]}, {a, yf, Z[j + 1]}, L); const float k[4] = {dark(a, j), dark(c, j), dark(c, j + 1), dark(a, j + 1)}; if (b.v.size() == v0 + 4) for (int q = 0; q < 4; q++) { Tint t = mas::shade(ST, 1 - .80f * k[q]); b.v[v0 + size_t(q)].c[0] = t.r; b.v[v0 + size_t(q)].c[1] = t.g; b.v[v0 + size_t(q)].c[2] = t.b; } } }
    for (float x : holes) { b.tint = SOOT; b.quad({x - .42f, yf, 74.68f}, {x - .42f, yf + .16f, 74.68f}, {x - .42f, yf + .16f, 74.95f}, {x - .42f, yf, 74.95f}, L); b.quad({x + .42f, yf + .16f, 74.68f}, {x + .42f, yf, 74.68f}, {x + .42f, yf, 74.95f}, {x + .42f, yf + .16f, 74.95f}, L); b.quad({x - .42f, yf, 74.68f}, {x + .42f, yf, 74.68f}, {x + .42f, yf + .16f, 74.68f}, {x - .42f, yf + .16f, 74.68f}, L); b.tint = {}; b.quad({x - .42f, yf + .15f, 74.68f}, {x + .42f, yf + .15f, 74.68f}, {x + .42f, yf + .15f, 74.95f}, {x - .42f, yf + .15f, 74.95f}, M_DARK); } b.tint = {};
}
// ---- one side ---''')
# bands
i=s.index('    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = ST; mas::run(b, P, closed, mas::Mould().out(.05f).up(.30f)'); j=s.index('    b.tint = CU; mas::run(b, P, closed',i)
s=s[:i]+'''    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = ST; mas::run(b, P, closed, mas::Mould().out(.05f).up(.29f).out(.015f).up(.02f).cyma(.055f, .10f).up(.045f).slope(-.12f, .03f), 63.29f, L);
    mas::run(b, P, closed, mas::Mould().out(.02f).up(.05f).ovolo(.05f, .08f).back(), 66.33f, L); b.tint = SOOT; mas::run(b, P, closed, mas::Mould().to(.075f, 0).up(.25f).back(), 66.46f, L);      // the ground between the dentils is black
    b.tint = ST; mas::run(b, P, closed, mas::Mould().to(.165f, 0).ovolo(.03f, .03f).out(.27f).drip(.03f, .02f).out(.05f).up(.24f).out(.012f).up(.05f).ovolo(.045f, .06f).up(.05f).in(.12f), 66.70f, L);
    for (size_t k = 0; k + 1 < P.size(); k++) { vec2 a = P[k], d = P[k + 1] - a; float len = length(d); d = d * (1 / len); vec2 n{d.y, -d.x}; auto turn = [&](size_t i) { if (i == 0 || i + 1 == P.size()) return 0.f; vec2 p = P[i] - P[i - 1], q = P[i + 1] - P[i]; return p.x * q.y - p.y * q.x > 0 ? 1.f : -1.f; }; float e0 = turn(k) * .165f, e1 = turn(k + 1) * .165f; int m = std::max(1, int((len + e0 + e1) / .146f)); float p = (len + e0 + e1) / m; b.frame({a.x - d.x * e0, a.y - d.y * e0, 0}, std::atan2(d.y, d.x));
        for (int i = 0; i < m; i++) { uint32_t h = hash2(int(k) * 1000 + i, 7); float g = .55f + .5f * hashf(int(h), 3) * hashf(int(h) + i / 7, 5); b.tint = mas::shade(ST, g); b.box({p * i + .025f, -.165f, 66.50f}, {p * i + .025f + .095f, -.07f, 66.705f}, L, 8 | 32); } } b.frame({0, 0, 0});
'''+s[j:]
open(p,'w').write(s)
