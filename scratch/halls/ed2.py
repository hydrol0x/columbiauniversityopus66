p='src/halls_kit.h'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:90],s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# glass out of the proto into static geometry
a=s.index('    const float g0 = .462f'); b=s.index('    b.tint = IR; for (int k = 0; k < 8; k++) { float a = O + k * PI / 4, wd')
s=s[:a]+'    const float g0 = .462f, g1 = .975f, r0 = .172f, r1 = .222f;             // panes: corner radius below and above\n'+s[b:]
R('{.236f, .960f}, {.250f, .985f}, {.262f, 1.0f}, {.292f, 1.022f}, {.316f, 1.043f}, {.320f, 1.050f}, {.320f, 1.072f}, {.296f, 1.086f}, {.268f, 1.096f}','{.230f, .960f}, {.240f, .985f}, {.250f, 1.0f}, {.276f, 1.022f}, {.298f, 1.043f}, {.302f, 1.050f}, {.302f, 1.072f}, {.282f, 1.086f}, {.262f, 1.096f}')
R('at(.285f, a, 1.085f), q = at(.285f, a + PI / 4, 1.085f)','at(.272f, a, 1.085f), q = at(.272f, a + PI / 4, 1.085f)')
R('inline Mesh lanternMesh(int l, int kind) {','inline Mesh lanternMesh(int l) {')
R('for (int k = 0; k < 3; k++) { Proto p; p.name = "hl_lantern" + std::to_string(k); p.nlod = 3; for (int l = 0; l < 3; l++) p.lod[l] = lanternMesh(l, k);','{ Proto p; p.name = "hl_lantern"; p.nlod = 3; for (int l = 0; l < 3; l++) p.lod[l] = lanternMesh(l);')
R('if (w.proto("hl_lantern0") >= 0)','if (w.proto("hl_lantern") >= 0)')
R('// f: the wall; x, z: where the top','''// the panes carry their own light (gbuffer.frag does that for standing geometry only): brightest a third of the way up, dull at the edges. kind as above
inline void lanternGlass(World& w, const Face& f, float x, float y, float z, int kind, float k) {
    MeshBuilder& b = w.st; b.frame(fp(f, x, y, z), f.yaw, k); const float AY = -.50f, O = PI / 8, g0 = .462f, g1 = .975f, r0 = .170f, r1 = .220f; auto at = [&](float r, float a, float zz) { return vec3{r * std::cos(a), AY + r * std::sin(a), zz}; };
    b.tint = kind == 1 ? Tint{255, 238, 206} : kind == 2 ? Tint{206, 198, 178} : Tint{255, 250, 236}; const int nu = 3, nv = 8; for (int q = 0; q < 8; q++) { float a = O + q * PI / 4, c = a + PI / 4; vec3 n = normalize(vec3{std::cos(a + PI / 8), std::sin(a + PI / 8), -.11f}); std::vector<uint32_t> Q;
        for (int v = 0; v <= nv; v++) for (int u = 0; u <= nu; u++) { float t = float(v) / nv, s = float(u) / nu, R = mixf(r0, r1, t), zz = mixf(g0, g1, t); uint32_t i = b.vert(mix(at(R, a, zz), at(R, c, zz), s), n, 0, 0, M_SASH); float d = (t - .37f) / (t < .37f ? .36f : .32f), m = 2 * s - 1, core = std::exp(-d * d) * (1 - .5f * m * m), e = kind == 2 ? .0f : kind == 1 ? .15f + .25f * core : .27f + .60f * core; b.v[i].ex[0] = uint8_t(255 * e); b.v[i].ex[1] = kind == 2 ? 130 : 96; b.v[i].ex[2] = b.v[i].ex[3] = 0; Q.push_back(i); }
        for (int v = 0; v < nv; v++) for (int u = 0; u < nu; u++) { uint32_t A = Q[v * (nu + 1) + u], B = A + 1, D = A + nu + 1, C = D + 1; b.i.insert(b.i.end(), {A, B, C, A, C, D}); } }
    if (kind == 1) { b.tint = {255, 236, 196}; for (int e = -1; e <= 1; e += 2) { size_t v0 = b.v.size(); vec3 c{e * .172f * .28f, AY - .235f + e * .02f, .66f + e * .04f}; c = at(.196f, -PI / 2 + e * .22f, .67f + e * .05f); b.lathe({{0, -.040f}, {.026f, -.026f}, {.034f, 0}, {.026f, .026f}, {0, .040f}}, 8, c, M_SASH); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[0] = 255; b.v[i].ex[1] = b.v[i].ex[2] = 0; b.v[i].ex[3] = 255; } } }
    b.tint = {}; b.frame({0, 0, 0});
}
// f: the wall; x, z: where the top''')
R('w.put("hl_lantern" + std::to_string(kind), fp(f, x, y, z), f.yaw, 0, 0, {}, k);','w.put("hl_lantern", fp(f, x, y, z), f.yaw, 0, 0, {}, k); lanternGlass(w, f, x, y, z, kind, k);')
# carved Roman capitals
R('// ---- wrought-iron bracket lantern','''// ---- Roman capitals cut into stone: thin dark strokes with serifs. P(x, z) places a point of the line (x from its middle, z from the middle of the letters) ----------
struct Stroke { float w; bool serif; std::vector<vec2> p; };
inline float glyph(char c, std::vector<Stroke>& s) {
    const float K = .115f, H = .052f, M = .085f; const std::vector<vec2> bowl{{.12f, 1}, {.34f, 1}, {.48f, .93f}, {.53f, .77f}, {.48f, .60f}, {.34f, .52f}, {.12f, .52f}}; switch (c) {
    case 'A': s = {{H, true, {{.07f, 0}, {.40f, 1}}}, {K, true, {{.40f, 1}, {.77f, 0}}}, {H, false, {{.19f, .36f}, {.62f, .36f}}}}; return .84f;
    case 'B': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, bowl}, {M, false, {{.34f, .52f}, {.52f, .45f}, {.58f, .27f}, {.52f, .08f}, {.36f, 0}, {.12f, 0}}}}; return .66f;
    case 'C': s = {{M, false, {{.76f, .82f}, {.62f, .95f}, {.44f, 1}, {.24f, .93f}, {.10f, .73f}, {.06f, .5f}, {.10f, .27f}, {.24f, .07f}, {.44f, 0}, {.62f, .05f}, {.77f, .19f}}}}; return .84f;
    case 'D': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, {{.12f, 1}, {.40f, 1}, {.60f, .91f}, {.72f, .72f}, {.75f, .5f}, {.72f, .28f}, {.60f, .09f}, {.40f, 0}, {.12f, 0}}}}; return .84f;
    case 'E': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {H, false, {{.12f, .97f}, {.52f, .97f}, {.52f, .87f}}}, {H, false, {{.12f, .52f}, {.44f, .52f}}}, {H, false, {{.12f, .03f}, {.54f, .03f}, {.56f, .14f}}}}; return .62f;
    case 'H': s = {{K, true, {{.13f, 0}, {.13f, 1}}}, {K, true, {{.71f, 0}, {.71f, 1}}}, {H, false, {{.13f, .52f}, {.71f, .52f}}}}; return .86f;
    case 'I': s = {{K, true, {{.15f, 0}, {.15f, 1}}}}; return .32f;
    case 'J': s = {{K, true, {{.20f, 1}, {.20f, .10f}, {.13f, -.12f}, {.0f, -.20f}}}}; return .36f;
    case 'L': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {H, false, {{.12f, .03f}, {.53f, .03f}, {.56f, .15f}}}}; return .60f;
    case 'M': s = {{H, true, {{.09f, 0}, {.16f, 1}}}, {K, false, {{.16f, 1}, {.49f, .06f}}}, {H, false, {{.49f, .06f}, {.82f, 1}}}, {K, true, {{.82f, 1}, {.90f, 0}}}}; return 1.f;
    case 'N': s = {{H, true, {{.12f, 0}, {.12f, 1}}}, {K, false, {{.12f, 1}, {.74f, 0}}}, {H, true, {{.74f, 0}, {.74f, 1}}}}; return .88f;
    case 'O': s = {{M, false, {{.46f, 1}, {.26f, .94f}, {.11f, .75f}, {.06f, .5f}, {.11f, .25f}, {.26f, .06f}, {.46f, 0}, {.66f, .06f}, {.81f, .25f}, {.86f, .5f}, {.81f, .75f}, {.66f, .94f}, {.46f, 1}}}}; return .92f;
    case 'R': s = {{K, true, {{.12f, 0}, {.12f, 1}}}, {M, false, bowl}, {K, true, {{.34f, .52f}, {.68f, 0}}}}; return .72f;
    case 'S': s = {{M, false, {{.47f, .85f}, {.36f, .97f}, {.22f, .98f}, {.11f, .87f}, {.12f, .69f}, {.27f, .56f}, {.42f, .43f}, {.48f, .27f}, {.43f, .09f}, {.29f, .0f}, {.15f, .03f}, {.06f, .16f}}}}; return .56f;
    case 'T': s = {{K, true, {{.35f, 0}, {.35f, 1}}}, {H, false, {{.04f, .86f}, {.05f, .97f}, {.65f, .97f}, {.66f, .86f}}}}; return .70f;
    case 'V': s = {{K, true, {{.07f, 1}, {.42f, 0}}}, {H, true, {{.42f, 0}, {.75f, 1}}}}; return .82f;
    case 'W': s = {{K, true, {{.07f, 1}, {.36f, 0}}}, {H, false, {{.36f, 0}, {.60f, .96f}}}, {K, false, {{.60f, .96f}, {.86f, 0}}}, {H, true, {{.86f, 0}, {1.12f, 1}}}}; return 1.18f;
    case 'Y': s = {{K, true, {{.07f, 1}, {.38f, .46f}}}, {H, true, {{.70f, 1}, {.38f, .46f}}}, {K, true, {{.38f, .47f}, {.38f, 0}}}}; return .76f; default: s.clear(); return .38f; }
}
inline void carve(MeshBuilder& b, const char* t, float cap, float gap, Tint c, const std::function<vec3(float, float)>& P, Mat m = M_LIMESTONE) {
    std::vector<Stroke> s; float W = 0; for (const char* q = t; *q; q++) W += (glyph(*q, s) + gap) * cap; W -= gap * cap; float x = -W / 2; const Tint t0 = b.tint; b.tint = c; auto strip = [&](vec2 a, vec2 e, float w) { vec2 d = e - a; float L = length(d); if (L < 1e-5f) return; vec2 n{-d.y / L * w / 2, d.x / L * w / 2}; auto Q = [&](vec2 v) { return P(x + v.x * cap, (v.y - .5f) * cap); }; vec3 A = Q(a - n), B = Q(e - n), C = Q(e + n), D = Q(a + n); b.quad(A, B, C, D, m); };
    for (const char* q = t; *q; q++) { float adv = glyph(*q, s); for (auto& k : s) { for (size_t i = 0; i + 1 < k.p.size(); i++) { vec2 d = k.p[i + 1] - k.p[i]; float L = length(d), e = k.p.size() > 2 ? k.w * .22f : 0; strip(k.p[i] - d * (e / L), k.p[i + 1] + d * (e / L), k.w); } if (k.serif) for (vec2 v : {k.p.front(), k.p.back()}) if (v.y < .01f || v.y > .99f) { float z = v.y < .5f ? .018f : .982f, hw = k.w * .5f + .085f; strip({v.x - hw, z}, {v.x + hw, z}, .036f); } } x += (adv + gap) * cap; } b.tint = t0;
}

// ---- wrought-iron bracket lantern''')
open(p,'w').write(s)

p='src/b_hartley.cpp'; s=open(p).read()
R('DP = .13f;','DP = 0;'); R('{{-.02f, -.56f}, {-.02f, -.47f}, {.0f, -.45f}, {.075f, -.215f}, {.082f, -.205f}','{{-.02f, -.43f}, {-.02f, -.36f}, {.0f, -.345f}, {.058f, -.222f}, {.072f, -.208f}')
R('PAINT{176, 176, 182}','PAINT{158, 159, 163}')
R('b.tint = {}; text3d(w, name, fp(f, xc, y0 - .001f, zt + .355f), f.yaw, {70, 68, 64}, 1.95f); (void)t0;','b.tint = t0; halls::carve(b, name, .225f, .34f, {112, 108, 100}, [&](float x, float z) { return vec3{xc + x, y0 - .003f, zt + .36f + z}; }); b.tint = {};')
R('BLT + BLTH - .02f, h.name);','BLT + BLTH - .02f, h.dy < 0 ? "WALLACH" : "HARTLEY");')
R('r.gain = 8; r.day = .20f;','r.gain = 2.0f; r.day = .10f;')
R('LG{222, 223, 220}','LG{214, 212, 207}'); R('ST{238, 240, 238}','ST{250, 250, 248}')
# reveal stones: courses down the jamb and round the arch
R('// joints of the arch stones: every second','''// the same stones inside the reveal: thin dark joints across the splay and the hollow
void revealJoints(MeshBuilder& b, float xc, float z0, float zs, float r) { const Tint t = b.tint; b.tint = {uint8_t(t.r * .62f), uint8_t(t.g * .60f), uint8_t(t.b * .56f)}; const float w = .0028f; auto run = [&](std::function<vec3(vec2, float)> P, bool flip) { for (size_t q = 2; q + 6 < ARC.size(); q++) { vec2 A = ARC[q], B = ARC[q + 1]; vec2 e = normalize(B - A), n{-e.y * -.0016f, e.x * -.0016f}; A = A + n; B = B + n; if (flip) b.quad(P(B, -w), P(B, w), P(A, w), P(A, -w), M_LIMESTONE); else b.quad(P(A, -w), P(A, w), P(B, w), P(B, -w), M_LIMESTONE); } };
    for (float z = z0 + .5f; z < zs + .01f; z += .5f) for (int s = -1; s <= 1; s += 2) run([&](vec2 p, float d) { return vec3{xc + s * (r + p.x), -p.y, z + d}; }, s > 0); for (int k = 1; k < 11; k++) { float a = PI * k / 11; run([&](vec2 p, float d) { float c = a + d / r; return vec3{xc + (r + p.x) * std::cos(c), -p.y, zs + (r + p.x) * std::sin(c)}; }, true); } b.tint = t; }
// joints of the arch stones: every second''')
R('voussoirs(b, cx[k], AZS, AW + .02f, k + (h.dy < 0 ? 5 : 1)); }','voussoirs(b, cx[k], AZS, AW + .02f, k + (h.dy < 0 ? 5 : 1)); revealJoints(b, cx[k], z0, AZS, AW + .02f); }')
open(p,'w').write(s)
