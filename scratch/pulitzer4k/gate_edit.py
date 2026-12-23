p='src/gate.cpp'; t=open(p).read()
def rep(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# ---- pickets of the real gate fence
a=t.index('// one picket of the tall fence from its foot'); b=t.index('void gateFence(World& w, vec2 a')
t=t[:a]+r'''// one picket of a tall fence from its foot on the kerb to its point; three levels, since a gate has some 250 of them. Two patterns: `claw` is the fence of the two main gates (October 2023, 400 px a metre):
// a long tapering blade out of a crescent, a turned neck, one rail and a square sleeve under it; the other one has spears and balls between two rails
static std::string picket(World& w, float zk, float zr, float zt, bool claw) {
    char nm[48]; snprintf(nm, sizeof nm, claw ? "gate_claw_%d_%d_%d" : "gate_picket_%d_%d_%d", int(zk * 100 + .5f), int(zr * 100 + .5f), int(zt * 100 + .5f)); wk::proto(w, nm, 9, 34, 2.2f, [&](MeshBuilder& m, int l) { const float q = claw ? .016f : .0125f, L = zt - .556f; m.tint = IRONT;
        if (claw) { m.box({-q, -q, zk}, {q, q, l == 2 ? zt - .3f : L}, M_IRON, 48); if (l == 2) { m.box({-.026f, -.022f, L - .22f}, {.026f, .022f, L - .10f}, M_IRON, 48); m.lathe({{.050f, -.39f}, {.026f, -.32f}, {0, 0}}, 3, {0, 0, zt}, M_IRON); return; }
            const int n = l ? 4 : 8; m.box({-.046f, -.040f, L - .225f}, {.046f, .040f, L - .110f}, M_IRON); m.lathe({{.030f, -.110f}, {.042f, -.085f}, {.022f, -.050f}, {.036f, -.024f}}, n, {0, 0, L}, M_IRON); m.lathe({{.026f, .024f}, {.018f, .060f}, {.034f, .095f}, {.024f, .125f}, {.036f, .155f}, {.030f, .175f}}, n, {0, 0, L}, M_IRON); m.lathe({{.027f, -.39f}, {.024f, -.30f}, {.013f, -.10f}, {0, 0}}, 4, {0, 0, zt}, M_IRON, PI / 4, 2 * PI + PI / 4, false);
            if (l) m.box({-.056f, -.012f, zt - .395f}, {.056f, .012f, zt - .360f}, M_IRON); else for (float e : {-1.f, 1.f}) m.tube({{0, 0, zt - .392f}, {e * .034f, 0, zt - .384f}, {e * .054f, 0, zt - .355f}, {e * .060f, 0, zt - .318f}, {e * .050f, 0, zt - .335f}}, .011f, 5, M_IRON); if (!l) m.lathe({{.034f, 0}, {.034f, .05f}, {.020f, .075f}}, 7, {0, 0, zk}, M_IRON); return; }
        m.box({-q, -q, zk}, {q, q, l == 2 ? zt : zt - .14f}, M_IRON, 48); if (l == 2) { m.box({-.030f, -.022f, zr + .07f}, {.030f, .022f, zr + .15f}, M_IRON, 48); return; }
        const int n = l ? 4 : 7; m.lathe({{.030f, -.17f}, {.012f, -.145f}, {.030f, -.10f}, {0, 0}}, l ? 4 : 6, {0, 0, zt}, M_IRON); m.lathe({{.018f, -.05f}, {.034f, -.02f}, {.034f, .02f}, {.018f, .05f}}, n, {0, 0, zr + .11f}, M_IRON);
        for (float h : {zr - .10f, zr - .30f}) m.lathe({{.016f, -.045f}, {.036f, 0}, {.016f, .045f}}, n, {0, 0, h}, M_IRON); if (!l) m.lathe({{.034f, 0}, {.034f, .05f}, {.016f, .075f}, {.036f, .125f}, {.016f, .175f}}, 7, {0, 0, zk}, M_IRON); }, true, false); return nm;
}
// tall fence on a stone kerb from a to b
static void tallFence(World& w, vec2 a, vec2 b, float z, float zk, float zr, float zt, bool claw = true) {
    auto& m = w.st; float L = length(b - a), yaw = std::atan2(b.y - a.y, b.x - a.x); m.frame({a.x, a.y, z}, yaw); m.tint = {214, 204, 194}; m.box({0, -.19f, -.7f}, {L, .19f, zk}, M_GRANITE, 16); m.tint = IRONT;
    m.box({0, -.022f, zk + .05f}, {L, .022f, zk + .085f}, M_IRON, 1 | 2); if (claw) m.box({0, -.032f, zt - .580f}, {L, .032f, zt - .532f}, M_IRON, 1 | 2); else for (float h : {zr, zr - .20f}) m.box({0, -.030f, h - .022f}, {L, .030f, h + .022f}, M_IRON, 1 | 2);
    const std::string nm = picket(w, zk, zr, zt, claw); const vec2 d = (b - a) * (1 / L); int n = std::max(1, int(L / .148f + .5f)); for (int k = 0; k <= n; k++) { vec2 p = a + d * clampf(L * k / n, .02f, L - .02f); w.put(nm, {p.x, p.y, z}, yaw); }
    w.st.frame({0, 0, 0}); w.st.tint = {}; vec3 A{a.x, a.y, z}, B{b.x, b.y, z}, U{0, 0, zt}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q);
}
'''+t[b:]
rep('{ tallFence(w, a, b, z, zk, zr, zt); }','{ tallFence(w, a, b, z, zk, zr, zt, false); }')
rep('z, .34f, 3.30f, 3.72f, true); tallFence(w, P(p1 + .17f), P(L), z, .34f, 3.30f, 3.72f, true);','z, .34f, 3.30f, 3.72f); tallFence(w, P(p1 + .17f), P(L), z, .34f, 3.30f, 3.72f);')
# wicket top row
a=t.index('    for (float h : {3.30f, 3.10f}) m.box({p0, -.03f'); b=t.index('    m.box({p0 + .16f, -.03f, 2.88f}')
t=t[:a]+'''    m.box({p0, -.032f, 3.140f}, {p1, .032f, 3.188f}, M_IRON); { const std::string nm = picket(w, 2.90f, 3.30f, 3.72f, true); const int n = 18; for (int k = 1; k < n; k++) { vec2 q = P(mixf(p0 + .10f, p1 - .10f, float(k) / n)); w.put(nm, {q.x, q.y, z}, yaw); } }
'''+t[b:]
# wicket capital: solid with the scroll on it
a=t.index('for (int f = 0; f < 4; f++) { vec3 e{std::cos(f * PI / 2)'); b=t.index('        m.box({u - .20f, -.20f, 3.90f}')
t=t[:a]+'''m.box({u - .150f, -.150f, 3.455f}, {u + .150f, .150f, 3.90f}, M_IRON, 48); for (int f = 0; f < 4; f++) { vec3 e{std::cos(f * PI / 2), std::sin(f * PI / 2), 0}, o{e.y, -e.x, 0}; o = vec3{u, 0, 0} + o * .162f; auto V = [&](float x, float h) { return o + e * x + vec3{0, 0, h}; };      // a crescent whose horns roll outwards at the top and in below them
            std::vector<vec3> q; for (int i = 0; i <= 12; i++) { float a = PI + PI * i / 12; q.push_back(V(.105f * std::cos(a), 3.66f + .105f * std::sin(a))); } m.tube(q, .015f, 5, M_IRON); for (float s : {-1.f, 1.f}) { m.tube({V(s * .105f, 3.66f), V(s * .100f, 3.70f), V(s * .072f, 3.725f), V(s * .044f, 3.71f), V(s * .040f, 3.68f), V(s * .064f, 3.67f)}, .013f, 5, M_IRON); m.tube({V(0, 3.70f), V(s * .03f, 3.76f), V(s * .075f, 3.80f), V(s * .115f, 3.81f), V(s * .130f, 3.785f), V(s * .112f, 3.765f)}, .013f, 5, M_IRON); } }
'''+t[b:]
# ---- crown: bigger cross
rep('b.box(o + vec3{-.008f, -.008f, .27f} * s, o + vec3{.008f, .008f, .35f} * s, M_ALU, 16); b.box(o + vec3{-.028f, -.007f, .305f} * s, o + vec3{.028f, .007f, .320f} * s, M_ALU);','b.box(o + vec3{-.013f, -.010f, .27f} * s, o + vec3{.013f, .010f, .385f} * s, M_ALU, 16); b.box(o + vec3{-.044f, -.009f, .318f} * s, o + vec3{.044f, .009f, .344f} * s, M_ALU);')
# ---- scrolls with bowed backs
rep('at(R - r * std::cos(g), -hh + R - r * std::sin(g)); } for (int k = n;','at(R - r * std::cos(g) + bow, -hh + R - r * std::sin(g)); } for (float q : {-.5f, 0.f, .5f}) at(bow * q * q, q * (hh - R)); for (int k = n;')
rep('at(R - r * std::cos(g), hh - R + r * std::sin(g)); } m.tube(p, t, seg, M_IRON);','at(R - r * std::cos(g) + bow, hh - R + r * std::sin(g)); } m.tube(p, t, seg, M_IRON);')
rep('static void sBar(MeshBuilder& m, vec3 o, vec3 u, float R, float hh, float e, float t, int n, int seg) {','static void sBar(MeshBuilder& m, vec3 o, vec3 u, float R, float hh, float e, float t, int n, int seg, float bow = 0) {')
rep('sBar(m, o + u * (xc + e * .008f) + Z * zc, u, .068f, hh, e, .0105f, l ? 6 : 12, l ? 3 : 5); if (!l) m.box(o + u * xc + Z * zc - vec3{.022f, .022f, .02f}, o + u * xc + Z * zc + vec3{.022f, .022f, .02f}, M_IRON);','sBar(m, o + u * (xc + e * .008f) + Z * zc, u, .056f, hh, e, .0105f, l ? 6 : 12, l ? 3 : 5, .030f); if (!l) { m.box(o + u * xc + Z * zc - vec3{.022f, .022f, .02f}, o + u * xc + Z * zc + vec3{.022f, .022f, .02f}, M_IRON); m.lathe({{.012f, 0}, {.022f, .05f}, {0, .15f}}, 4, o + u * xc + Z * (zc + .02f), M_IRON); m.lathe({{0, -.15f}, {.022f, -.05f}, {.012f, 0}}, 4, o + u * xc + Z * (zc - .02f), M_IRON); }')
# ---- lantern mount and lantern
a=t.index("        m.lathe({{.17f, .05f}, {.12f, .09f}, {.10f, .30f}"); b=t.index('    w.put("gate_lamppier", {c.x, c.y, z}, 0);')
t=t[:a]+'''        // the lantern stands .60 m over the pier on a stem between four sets of wrought scrolls: a coil at the foot, a wide strap that springs from the edge, a curl under the lantern (October 2023, 370 px a metre)
        m.lathe({{.09f, .05f}, {.055f, .09f}, {.050f, .30f}, {.085f, .36f}, {.060f, .42f}, {.075f, .52f}, {.15f, .575f}, {.17f, .59f}}, n, {0, 0, H}, M_IRON);
        for (int k = 0; k < 4; k++) { vec3 d{std::cos(k * PI / 2), std::sin(k * PI / 2), 0}; auto P = [&](float R, float h) { return d * R + Z * (H + h); }; if (l) { m.tube({P(.36f, .05f), P(.43f, .15f), P(.36f, .29f), P(.08f, .37f)}, .022f, 3, M_IRON); m.tube({P(.10f, .22f), P(.05f, .12f), P(.16f, .05f), P(.27f, .13f), P(.10f, .30f)}, .022f, 3, M_IRON); m.tube({P(.07f, .39f), P(.21f, .47f), P(.11f, .55f)}, .020f, 3, M_IRON); continue; }
            m.tube({P(.365f, .06f), P(.415f, .10f), P(.435f, .165f), P(.415f, .235f), P(.355f, .285f), P(.27f, .315f), P(.18f, .335f), P(.08f, .370f)}, .021f, 6, M_IRON); std::vector<vec3> p; for (int i = 0; i <= 18; i++) { float q = i / 18.f, a = -2.2f + 6.6f * q, R = .030f + .095f * q; p.push_back(P(.165f - R * std::cos(a), .160f + R * std::sin(a) * .95f)); } p.push_back(P(.10f, .30f)); p.push_back(P(.06f, .345f)); m.tube(p, .019f, 6, M_IRON);
            p.clear(); p.push_back(P(.06f, .385f)); for (int i = 0; i <= 14; i++) { float q = 1 - i / 14.f, a = -1.5f + 5.4f * (1 - q), R = .022f + .062f * q; p.push_back(P(.145f + R * std::cos(a), .465f + R * std::sin(a))); } m.tube(p, .017f, 6, M_IRON); }
        const vec3 G{0, 0, H + .60f}; m.tint = {255, 196, 92}; m.lathe({{.170f, 0}, {.242f, .335f}}, 8, G, M_LAMPGLOW, PI / 8, 2 * PI + PI / 8, false); m.tint = IRONT; for (int k = 0; k < 8; k++) { float a = PI / 8 + k * PI / 4; vec3 d{std::cos(a), std::sin(a), 0}; m.tube({d * .173f + G, d * .246f + G + Z * .335f}, l == 2 ? .014f : .012f, l ? 3 : 4, M_IRON); }
        m.lathe({{.17f, -.03f}, {.195f, -.012f}, {.195f, .006f}, {.165f, .012f}}, 8, G, M_IRON, PI / 8, 2 * PI + PI / 8, false); m.lathe({{.235f, .325f}, {.272f, .330f}, {.276f, .352f}, {.235f, .378f}, {.155f, .415f}, {.105f, .455f}, {.088f, .500f}, {.120f, .520f}, {.120f, .530f}, {0, .530f}}, 8, G, M_IRON, PI / 8, 2 * PI + PI / 8, false); crown(m, G + Z * .53f, 1.10f, l); });
'''+t[b:]
rep('{{c.x, c.y, z + 5.7f}, 14,','{{c.x, c.y, z + 5.95f}, 14,')
rep('{0, 0, 5.75f}, .032f, .026f','{0, 0, 5.95f}, .038f, .034f')
# ---- wing finial of the leaf
rep('m.box({L - .05f, -.035f, .06f}, {L, .035f, 3.92f}, M_IRON); m.lathe({{.04f, 0}, {.02f, .04f}, {.045f, .09f}, {0, .20f}}, 6, {L - .025f, 0, 3.92f}, M_IRON);','''m.box({L - .05f, -.035f, .06f}, {L, .035f, 3.66f}, M_IRON); { const vec2 W[7] = {{L - .135f, 3.64f}, {L, 3.64f}, {L + .004f, 3.90f}, {L - .010f, 4.17f}, {L - .040f, 4.05f}, {L - .080f, 3.93f}, {L - .125f, 3.80f}}; for (int s0 = -1; s0 <= 1; s0 += 2) for (int k = 1; k < 6; k++) { vec3 A{W[0].x, s0 * .018f, W[0].y}, B{W[k].x, s0 * .018f, W[k].y}, C{W[k + 1].x, s0 * .018f, W[k + 1].y}; if (s0 > 0) std::swap(B, C); m.quad(A, B, C, C, M_IRON); } for (int k = 1; k < 7; k++) { vec2 A = W[k], B = W[(k + 1) % 7]; m.quad({A.x, -.018f, A.y}, {A.x, .018f, A.y}, {B.x, .018f, B.y}, {B.x, -.018f, B.y}, M_IRON); } if (!l) for (int e = -1; e <= 1; e += 2) for (int k = 0; k < 4; k++) m.tube({{L - .020f - .026f * k, e * .020f, 3.67f}, {L - .018f - .024f * k, e * .022f, 3.84f - .02f * k}, {L - .026f - .018f * k, e * .018f, 4.05f - .075f * k}}, .007f, 3, M_IRON); }      // feathered wing on the free stile
''
''')
# ---- urn: narrower rim, heights from October 2023
a=t.index('        { const vec2 q[6] = {{r + .195f, .665f}'); b=t.index('        if (!l) for (int f = 0; f < 4; f++) { m.frame(vec3{std::sin(f * PI / 2)')
t=t[:a]+'''        { const vec2 q[6] = {{r + .195f, .665f}, {r + .060f, .690f}, {r - .080f, .740f}, {r - .185f, .820f}, {r - .225f, .880f}, {r - .230f, 1.030f}}; if (l == 2) { ramp(q[0].x, q[0].y, q[2].x, q[2].y); ramp(q[2].x, q[2].y, q[5].x, q[5].y); } else for (int k = 0; k < 5; k++) ramp(q[k].x, q[k].y, q[k + 1].x, q[k + 1].y); m.quad({-q[5].x, -q[5].x, q[5].y}, {q[5].x, -q[5].x, q[5].y}, {q[5].x, q[5].x, q[5].y}, {-q[5].x, q[5].x, q[5].y}, M_LIMESTONE); }
'''+t[b:]
a=t.index('        const vec3 o{0, 0, 1.16f};'); b=t.index('            auto nrm = [&](int k, int j)')
t=t[:a]+'''        const vec3 o{0, 0, .665f}; const int n = l == 0 ? 48 : l == 1 ? 20 : 10; m.tint = W; m.lathe({{.410f, .365f}, {.400f, .385f}, {.330f, .415f}, {.230f, .475f}, {.165f, .560f}, {.158f, .610f}}, n, o, M_LIMESTONE); m.lathe({{.158f, .610f}, {.225f, .640f}, {.245f, .680f}, {.215f, .720f}, {.165f, .760f}, {.160f, .810f}, {.180f, .850f}, {.180f, .870f}}, n, o, M_LIMESTONE);
        // the belly: gadroons grow from the foot and end in round tops under the neck
        const vec2 bel[8] = {{.170f, .870f}, {.250f, .885f}, {.315f, .925f}, {.355f, .985f}, {.376f, 1.050f}, {.384f, 1.110f}, {.376f, 1.150f}, {.350f, 1.170f}}; if (l) m.lathe({bel[0], bel[2], bel[4], bel[5], bel[7]}, n, o, M_LIMESTONE);
        else { const int G = 20, q = 6, N = G * q; m.tint = W; auto R = [&](float k, float j) { int i = std::min(6, int(k)); float r0 = mixf(bel[i].x, bel[i + 1].x, k - i), dep = .026f * std::sin(PI * clampf((k + .3f) / 6.9f, 0, 1)), c = std::fabs(std::sin(PI * j / q)); return r0 - dep * (1 - std::pow(c, .7f)); }; auto P = [&](float k, float j) { float a = 2 * PI * j / N, c = R(k, j); int i = std::min(6, int(k)); return vec3{c * std::cos(a), c * std::sin(a), mixf(bel[i].y, bel[i + 1].y, k - i)}; };
'''+t[b:]
a=t.index('        m.tint = W; m.lathe({{.420f, .86f}'); b=t.index('        if (l < 2) for (float s : {-1.f, 1.f}) { m.frame(o + vec3{0, s * .425f, 0}')
t=t[:a]+'''        const std::vector<vec2> nk{{.350f, 1.170f}, {.338f, 1.200f}, {.338f, 1.320f}, {.350f, 1.430f}, {.385f, 1.530f}, {.445f, 1.610f}, {.520f, 1.665f}, {.575f, 1.690f}}; m.tint = W; if (l) m.lathe(nk, n, o, M_LIMESTONE); else for (int k = 0; k + 1 < int(nk.size()); k++) for (int j = 0; j < 60; j++) { auto P = [&](int K, int J) { float a = 2 * PI * J / 60, c = nk[K].x - (J % 3 == 0 ? .013f * std::sin(PI * K / 7.f) : 0); return o + vec3{c * std::cos(a), c * std::sin(a), nk[K].y}; }; m.quad(P(k, j), P(k, j + 1), P(k + 1, j + 1), P(k + 1, j), M_LIMESTONE); vec3 du = nk[k + 1].x > nk[k].x ? vec3{0, 0, 0} : vec3{0, 0, 0}; (void)du; for (int c = 0; c < 4; c++) { int J = j + (c == 1 || c == 2), K = k + (c > 1); float a = 2 * PI * J / 60; vec2 t0 = nk[std::min(7, K + 1)] - nk[std::max(0, K - 1)]; vec3 nn = normalize(vec3{std::cos(a) * t0.y, std::sin(a) * t0.y, -t0.x}); m.v[m.v.size() - 4 + c].n = packN(m.xn(nn)); if (J % 3 == 0) m.v[m.v.size() - 4 + c].ex[2] = 170; } }      // shallow flutes up the neck
        m.tint = mas::shade(URN, .86f); m.lathe({{.575f, 1.690f}, {.590f, 1.720f}, {.590f, 1.765f}, {.570f, 1.800f}, {.53f, 1.80f}, {.44f, 1.72f}, {.34f, 1.55f}, {.30f, 1.40f}, {0, 1.36f}}, n, o, M_LIMESTONE);
'''+t[b:]
# handles: lower and closer
i=t.index('        if (l < 2) for (float s : {-1.f, 1.f}) { m.frame(o + vec3{0, s * .425f, 0}'); j=t.index('// pink-grey granite pylon, plain but for its sunk corners, with'); h=t[i:j]
h=h.replace('s * .425f, 0}','s * .345f, .345f}').replace('s * (.425f + .035f), 0}','s * (.345f + .035f), .345f}')
import re
# horn heights: top was 1.12, now .985 (=1.33-.345); keep legs at .80
h=h.replace('P(-.09f, .02f, .84f), P(-.085f, .12f, 1.06f), P(0, .16f, 1.12f), P(.085f, .12f, 1.06f), P(.09f, .02f, .84f)','P(-.08f, .02f, .80f), P(-.08f, .11f, .94f), P(0, .135f, .985f), P(.08f, .11f, .94f), P(.08f, .02f, .80f)')
h=h.replace('P(-.075f, .02f, .84f), P(-.100f, .055f, .92f), P(-.105f, .100f, 1.01f), P(-.080f, .140f, 1.085f), P(-.030f, .160f, 1.120f), P(.030f, .160f, 1.120f), P(.080f, .140f, 1.085f), P(.105f, .100f, 1.01f), P(.100f, .055f, .92f), P(.075f, .02f, .84f)}, .037f','P(-.070f, .02f, .79f), P(-.088f, .055f, .84f), P(-.092f, .095f, .90f), P(-.075f, .125f, .955f), P(-.030f, .140f, .985f), P(.030f, .140f, .985f), P(.075f, .125f, .955f), P(.092f, .095f, .90f), P(.088f, .055f, .84f), P(.070f, .02f, .79f)}, .038f')
h=re.sub(r'(?<![\d.])\.(785|775|735|782|826|770|802|736|744)f', lambda m:'%sf'%(('%.3f'%(float('.'+m.group(1))-.10)).lstrip('0')), h)
t=t[:i]+h+t[j:]
open(p,'w').write(t)