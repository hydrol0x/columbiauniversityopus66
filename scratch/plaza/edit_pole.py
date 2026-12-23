import re
p='src/area_lowplaza.cpp'; s=open(p).read()
new='''// ---- flagpoles ---------------------------------------------------------------------------
// The bronze foot, from feb21 344 s (12.7 m away, 269 pixels to the metre) and tour 286: a torus covered with running scrolls, a fluted neck that spreads into a frilled lip, bead and reel, a row of
// open tongues, a garland of laurel tied by four crossed ribbons, a smooth hollow and a collar of twelve acanthus leaves. Everything carved is height above the turned body, metres.
float smooth01(float x) { return smoothstep(0, 1, x); }
float dome(float d, float r) { d /= r; return d < 1 ? std::sqrt(1 - d * d) : 0.f; }
float segDist(vec2 p, vec2 a, vec2 b) { vec2 d = b - a; float t = clampf(dot(p - a, d) / std::max(1e-9f, dot(d, d)), 0, 1); return length(p - a - d * t); }
// the running scrolls, one pattern .083 m wide and .30 m high kept as a grid of heights
const std::vector<float>& scrollMap() {
    static std::vector<float> H; if (!H.empty()) return H; const float P = .083f, T = .30f; std::vector<std::vector<vec2>> L;
    auto volute = [&](vec2 c, float r, float a0, float dir, vec2 from, vec2 bend) { std::vector<vec2> l; vec2 q = c + vec2{std::cos(a0), std::sin(a0)} * r; for (int k = 0; k <= 8; k++) { float t = k / 8.f; l.push_back(from * ((1 - t) * (1 - t)) + bend * (2 * t * (1 - t)) + q * (t * t)); } for (int k = 1; k <= 26; k++) { float t = k / 26.f, a = a0 + dir * t * 3.3f * PI; l.push_back(c + vec2{std::cos(a), std::sin(a)} * (r * (1 - .86f * t))); } L.push_back(l); };
    volute({.050f, .238f}, .019f, PI * .95f, -1, {-.020f, .150f}, {.022f, .195f}); volute({.012f, .150f}, .019f, PI * .10f, 1, {.070f, .215f}, {.038f, .190f}); volute({.055f, .062f}, .017f, PI * .95f, -1, {-.010f, .000f}, {.026f, .030f});
    L.push_back({{.030f, .140f}, {.044f, .118f}, {.050f, .094f}}); L.push_back({{.012f, .131f}, {.006f, .100f}, {.012f, .070f}, {.030f, .045f}}); L.push_back({{-.012f, .205f}, {.004f, .232f}, {.012f, .262f}}); L.push_back({{.060f, .038f}, {.070f, .018f}, {.076f, .0f}});
    const int nu = 32, nv = 96; H.resize(size_t(nu * nv)); for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { vec2 p{P * i / nu, T * j / (nv - 1)}; float h = 0; for (auto& l : L) for (int s = -1; s <= 1; s++) { float d = 1; for (size_t k = 0; k + 1 < l.size(); k++) d = std::min(d, segDist(p, l[k] + vec2{P * s, 0}, l[k + 1] + vec2{P * s, 0})); h = std::max(h, .0095f * dome(d, .0068f)); } H[size_t(j * nu + i)] = h; }
    return H;
}
float scrolls(float u, float v) { auto& H = scrollMap(); const int nu = 32, nv = 96; float x = (u - std::floor(u)) * nu, y = clampf(v, 0, 1) * (nv - 1); int i = int(x), j = std::min(nv - 2, int(y)); float fx = x - i, fy = y - j; auto at = [&](int a, int b) { return H[size_t(b * nu + a % nu)]; }; return mixf(mixf(at(i, j), at(i + 1, j), fx), mixf(at(i, j + 1), at(i + 1, j + 1), fx), fy); }
// scales of laurel pointing to +x, `n` rows over the height; x and q in metres along and across
float laurel(float x, float v, float len, int rows, float high) {
    float h = 0; const float wd = high / rows * .62f; for (int r = -1; r <= rows; r++) { float dq = (v * rows - (r + .5f)) * high / rows; if (std::fabs(dq) > wd) continue; float sx = x / len + (r & 1 ? .5f : 0.f); for (int k = 0; k < 2; k++) { float t = (sx - std::floor(sx) + k) / 1.45f; if (t >= 1) continue; float w = wd * std::pow(std::sin(PI * std::min(1.f, .30f + .70f * t)), .7f), a = std::fabs(dq) / std::max(1e-4f, w); if (a < 1) h = std::max(h, .003f + .010f * t + .003f * (1 - a * a) - .0025f * (a < .14f) - .002f * (a > .80f)); } }
    return h;
}
// leaf seen from the front: s from -1 to 1 across, t from 0 at the foot to 1 at the curled tip; cut lobes, veins to every lobe, the dark eyes between them
float acanthus(float s, float t) {
    const float a = std::fabs(s), f = t * 4.2f - a * 1.1f, lobe = f - std::floor(f), w = (.66f + .22f * t) * (1 - .24f * std::pow(std::fabs(lobe - .55f) * 2, 3.f)); if (a > w) { float r = (a - w) / std::max(.02f, 1 - w); return a > .93f ? .010f : .001f + .004f * r; }
    float h = .010f + .005f * (1 - a / w) + .009f * dome(a, .13f) * (1 - .5f * t), vein = std::fabs(lobe - .55f); h -= .0055f * (1 - smooth01(vein / .16f + 0)) * smooth01(a / .2f); for (float e : {.24f, .52f, .80f}) { float d = length(vec2{(a - .20f) * .085f, (t - e) * .15f}); h -= .020f * (1 - smooth01(d / .011f)); }
    return h;
}
void flagFoot(World& w) {
    if (w.proto("flag_foot") >= 0) return; Proto P; P.name = "flag_foot"; P.nlod = 3; P.dist[0] = 9; P.dist[1] = 32; P.dist[2] = 600; P.radius = 1.6f; const Tint VB{150, 204, 180}; using Rel = std::function<float(float a, float v)>;
    for (int l = 0; l < 3; l++) {
        MeshBuilder b; b.frame({0, 0, 0});
        // the turned line p, cut into nv steps of equal length, raised by f along its normal; hollows are dark, ridges rubbed pale
        auto band = [&](std::vector<vec2> p, int nu, int nv, float deep, const Rel& f, float dark = 1) {
            const int cut = l == 0 ? 1 : l == 1 ? 2 : 0; if (cut) { nu /= cut; nv = std::max(int(p.size()) - 1, nv / cut); } else { nu = 40; nv = int(p.size()) - 1; }
            std::vector<float> L{0}; for (size_t k = 1; k < p.size(); k++) L.push_back(L.back() + length(p[k] - p[k - 1])); auto at = [&](float v) { float q = v * L.back(); size_t k = 1; while (k + 1 < p.size() && L[k] < q) k++; float t = (q - L[k - 1]) / std::max(1e-6f, L[k] - L[k - 1]); return p[k - 1] + (p[k] - p[k - 1]) * t; };
            const uint32_t base = uint32_t(b.v.size()); std::vector<vec3> Q; std::vector<float> D; for (int j = 0; j <= nv; j++) { float v = float(j) / nv; vec2 o = at(v), d = normalize(at(std::min(1.f, v + .02f)) - at(std::max(0.f, v - .02f))), n{d.y, -d.x}; for (int i = 0; i <= nu; i++) { float a = 2 * PI * (i % nu) / nu, h = f && l < 2 ? f(a, v) : 0; vec2 q = o + n * h; Q.push_back({q.x * std::cos(a), q.x * std::sin(a), q.y}); D.push_back(h); } }
            for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { auto q = [&](int c, int r) { return Q[size_t(clampf(float(r), 0, float(nv))) * size_t(nu + 1) + size_t((c + nu) % nu)]; }; float k = f && l < 2 && deep > 0 ? .50f + .62f * clampf(D[size_t(j * (nu + 1) + i)] / deep, 0, 1) : f && l == 2 ? .80f : 1.f; b.tint = mul(VB, k * dark); b.vert(q(i, j), normalize(cross(q(i + 1, j) - q(i - 1, j), q(i, j + 1) - q(i, j - 1))), 2 * PI * i / nu * .5f, L.back() * j / nv, V); }
            for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t a = base + uint32_t(j * (nu + 1) + i), c = a + uint32_t(nu) + 1; b.i.insert(b.i.end(), {a, a + 1, c + 1, a, c + 1, c}); }
        };
        auto cell = [](float a, int n) { float u = a * n / (2 * PI); return u - std::floor(u); };
        band({{.60f, 1.215f}, {.735f, 1.222f}, {.765f, 1.245f}, {.788f, 1.285f}, {.793f, 1.325f}, {.780f, 1.368f}, {.748f, 1.402f}, {.722f, 1.412f}}, 58 * 14, 34, .0085f, [](float a, float v) { return scrolls(a * 58 / (2 * PI), (v - .30f) / .70f) * smooth01((v - .26f) / .06f); });
        band({{.722f, 1.408f}, {.714f, 1.418f}, {.700f, 1.424f}, {.672f, 1.444f}, {.640f, 1.452f}}, 96, 4, 0, nullptr, .96f);
        { auto lip = [&](float a) { return .012f * std::fabs(std::cos(a * 20)); };                                                                                                   // the edge of the lip hangs in forty small waves
          band({{.62f, 1.452f}, {.660f, 1.462f}, {.664f, 1.472f}, {.655f, 1.481f}}, 40 * 8, 4, 0, [=](float a, float v) { return v > .3f && v < 1 ? lip(a) : 0.f; }, .82f); }
        band({{.655f, 1.480f}, {.600f, 1.488f}, {.520f, 1.503f}, {.452f, 1.532f}, {.402f, 1.572f}, {.368f, 1.612f}, {.348f, 1.650f}, {.338f, 1.694f}}, 40 * 10, 14, .014f, [=](float a, float v) { float u = std::fabs(cell(a, 40) - .5f) * 2; return u > .84f ? .015f : u > .70f ? .006f : .001f + .012f * (u / .70f) * (u / .70f); });
        band({{.338f, 1.690f}, {.352f, 1.700f}, {.368f, 1.706f}, {.374f, 1.728f}, {.368f, 1.750f}, {.352f, 1.756f}, {.345f, 1.760f}}, 40 * 12, 10, .020f, [=](float a, float v) { float u = cell(a, 40), q = (v - .5f) * 2.0f; if (std::fabs(q) > .86f) return 0.f; if (u < .60f) return .024f * dome(length(vec2{(u - .30f) / .30f, q / .86f}), 1); for (float c : {.70f, .88f}) if (std::fabs(u - c) < .062f) return .022f * dome(q, .86f); return 0.f; });
        band({{.345f, 1.758f}, {.350f, 1.775f}, {.356f, 1.800f}, {.374f, 1.822f}, {.440f, 1.828f}}, 24 * 14, 12, .030f, [=](float a, float v) { if (v > .80f) return .004f; float u = std::fabs(cell(a, 24) - .5f) * 2, r = .50f + .16f * v; return u < r ? .010f + .016f * dome(u, r) : u > .93f ? .010f : -.022f * smooth01((u - r) / .08f) * smooth01((.93f - u) / .06f); }, .92f);
        band({{.430f, 1.827f}, {.468f, 1.838f}, {.498f, 1.866f}, {.513f, 1.902f}, {.515f, 1.935f}, {.502f, 1.972f}, {.476f, 2.003f}, {.448f, 2.016f}}, 480, 34, .015f, [](float a, float v) {
            float q = a + 15 * PI / 180, c = std::floor(q / (PI / 2) + .5f) * PI / 2, x = (q - c) * .51f, y = (v - .5f) * .26f, d1 = std::fabs(x - .62f * y) * .85f, d2 = std::fabs(x + .62f * y) * .85f, d = std::min(d1, d2); if (v < .04f || v > .96f) return .002f; if (d < .026f) return .017f - (d > .015f && d < .019f ? .004f : 0.f) + (d1 < .026f ? .003f : 0.f);
            if (std::fabs(x) < .10f && std::fabs(y) > std::fabs(x) * 1.6f) return .001f; float s = x > 0 ? x : -x; return laurel(.80f - s, v, .112f, 6, .26f); });
        band({{.448f, 2.012f}, {.455f, 2.018f}, {.455f, 2.028f}, {.440f, 2.036f}, {.428f, 2.038f}, {.428f, 2.048f}, {.412f, 2.054f}, {.350f, 2.078f}, {.306f, 2.104f}, {.286f, 2.132f}, {.276f, 2.168f}, {.276f, 2.194f}, {.292f, 2.198f}, {.292f, 2.206f}, {.318f, 2.210f}, {.330f, 2.216f}, {.335f, 2.228f}, {.330f, 2.242f}, {.316f, 2.248f}, {.316f, 2.262f}}, 96, 38, 0, nullptr);
        band({{.322f, 2.262f}, {.324f, 2.300f}, {.330f, 2.345f}, {.342f, 2.382f}, {.362f, 2.408f}, {.384f, 2.420f}, {.392f, 2.424f}}, 12 * 34, 26, .016f, [=](float a, float v) { float s = cell(a + PI / 12, 12) * 2 - 1, cut = v > .86f ? .012f * std::fabs(std::sin(s * PI * 2.5f)) * smooth01((v - .86f) / .1f) : 0; return acanthus(s, v) + cut; });
        band({{.392f, 2.424f}, {.394f, 2.434f}, {.384f, 2.442f}, {.355f, 2.436f}, {.24f, 2.428f}}, 12 * 20, 6, .012f, [=](float a, float v) { float s = cell(a + PI / 12, 12) * 2 - 1; return v < .45f ? .012f * std::fabs(std::sin(s * PI * 2.5f)) + .003f : .004f; });
        b.tint = {}; P.lod[l] = std::move(static_cast<Mesh&>(b));
    }
    w.addProto(std::move(P));
    // the die's east side (west pole) and west side (east pole). West: read from the film but for its last line, too small there and filled in from the giver's full name. East: only the number of lines and their widths can be seen; the words are put together from what is known of the gift (Class of 1881, 1906)
    auto cut = [&](const char* n, std::vector<std::pair<const char*, vec3>> L) { signProto(w, n, {7, 20, 70}, [=](MeshBuilder& b, int k) { for (auto& q : L) { Type t; t.face = T_ROMAN; t.cap = q.second.x; t.ink = {168, 164, 154}; t.m = G; t.cut = INCISED; t.lod = k; t.fit = q.second.z; t.depth = .006f; type(b, {{0, -.002f, q.second.y}}, q.first, t); } }); };
    cut("txt_flag_w", {{"·PRESENTED·TO·", {.030f, .785f, .235f}}, {"COLUMBIA·UNIVERSITY", {.041f, .722f, .47f}}, {"BY", {.026f, .688f, .036f}}, {"LAFAYETTE·POST", {.038f, .645f, .385f}}, {"NO·140·DEPT·OF·N·Y", {.034f, .588f, .40f}}, {"GRAND·ARMY·OF·THE·REPUBLIC", {.028f, .544f, .475f}}});
    cut("txt_flag_e", {{"PRESENTED·TO", {.032f, .822f, .24f}}, {"THE·UNIVERSITY", {.036f, .755f, .31f}}, {"BY·THE·CLASS·OF·1881", {.036f, .688f, .39f}}, {"ON·ITS·TWENTY·FIFTH", {.030f, .624f, .30f}}, {"ANNIVERSARY·1906", {.030f, .562f, .31f}}});
}
void flagpole(World& w, vec2 c, bool east) {                              // 25 m: octagonal bench and die, bronze foot, white pole; gilt eagle (west) or the King's Crown (east)
    flagFoot(w); MeshBuilder& b = w.st; const float z = w.groundZ(c.x, c.y); b.frame({c.x, c.y, z}, PI / 8); const float q = 1 / std::cos(PI / 8); auto oct = [&](std::vector<vec2> p, Tint t, float k = 1) { for (auto& a : p) a.x *= q; b.tint = mul(t, k); size_t v0 = b.v.size(); b.lathe(p, 8, {0, 0, 0}, G, 0, 2 * PI, false); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; };
    const Tint BN{244, 214, 196}, DI{226, 234, 226}; const float A = .875f, B = .818f, T = std::tan(PI / 8);
    oct({{1.27f, -.1f}, {1.29f, .02f}, {1.375f, .335f}, {1.38f, .352f}, {1.372f, .362f}, {1.36f, .365f}, {.7f, .372f}}, BN); oct({{A, .36f}, {A, .972f}, {A - .013f, .985f}, {.66f, .985f}}, DI); oct({{B, .985f}, {B, 1.208f}, {B - .010f, 1.218f}, {.4f, 1.220f}}, DI, .98f);
    auto put = [&](float x0, float x1, float z0, float z1, float y, Tint t, Mat m) { b.tint = t; size_t v0 = b.v.size(); b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, m); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; };
    for (int k = 0; k < 8; k++) { b.frame({c.x, c.y, z}, k * PI / 4); const bool text = k == (east ? 6 : 2);
        // two steps down into the field of each side, drawn as what is seen of them: the shaded cut above and the lit one below
        for (int s = 0; s < 2; s++) { const float hw = s ? .268f : .308f, z0 = s ? .472f : .436f, z1 = s ? .885f : .932f, e = .0065f, y = -A - .0012f; const Tint dk = mul(DI, .42f), md = mul(DI, .62f), lt = mul(DI, 1.10f); put(-hw, hw, z1 - e, z1, y, dk, G); put(-hw, hw, z0, z0 + e, y, md, G); put(-hw, hw, z0 - e * .7f, z0, y, lt, G); put(-hw, -hw + e, z0, z1, y, md, G); put(hw - e, hw, z0, z1, y, md, G); }
        if (!(k & 1)) if (!text) put(-.012f, 0, .985f, 1.212f, -B - .0012f, mul(DI, .22f), G);      // the open joints of the upper block, black with what runs out of the bronze
        const Tint GR{150, 200, 176}; for (int j = 0; j < 7; j++) { const uint32_t h = hash2(k * 31 + j, east ? 77 : 41); const float x = (h % 1000 / 999.f - .5f) * 2 * B * T * .92f, wd = .010f + .035f * (h / 1000 % 100 / 99.f), dn = .05f + .17f * (h / 100000 % 100 / 99.f); if (text && std::fabs(x) < .14f) continue; put(x - wd / 2, x + wd / 2, 1.206f - dn, 1.206f, -B - .0006f, mul({uint8_t((GR.r + DI.r) / 2), uint8_t((GR.g + DI.g) / 2), uint8_t((GR.b + DI.b) / 2)}, .97f), G); }
        if (text) { b.tint = {92, 100, 98}; for (float z0 : {.996f, 1.106f}) { b.box({-.094f, -B - .016f, z0}, {.094f, -B + .01f, z0 + .100f}, M_BRONZE); b.tint = {52, 58, 60}; b.box({-.080f, -B - .019f, z0 + .013f}, {.080f, -B - .010f, z0 + .087f}, M_BRONZE); b.tint = {92, 100, 98}; } const float a = k * PI / 4; w.put(east ? "txt_flag_e" : "txt_flag_w", {c.x + A * std::sin(a), c.y - A * std::cos(a), z}, a); } }
    b.frame({c.x, c.y, z}); w.put("flag_foot", {c.x, c.y, z}, 0);
'''
i=s.index('// ---- flagpoles ---'); j=s.index('    b.tint = {232, 234, 236}; b.lathe({{.245f, 2.42f}'); s=s[:i]+new+s[j:]
s=s.replace('b.lathe({{.245f, 2.42f}, {.258f, 2.45f}, {.258f, 2.485f}, {.245f, 2.51f}, {.225f, 2.54f}, {.221f, 2.65f},','b.lathe({{.254f, 2.42f}, {.254f, 2.500f}, {.268f, 2.508f}, {.290f, 2.518f}, {.294f, 2.537f}, {.288f, 2.553f}, {.262f, 2.562f}, {.250f, 2.575f}, {.240f, 2.60f}, {.236f, 2.635f}, {.228f, 2.655f}, {.221f, 2.70f},')
open(p,'w').write(s)
