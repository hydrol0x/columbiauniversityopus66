// Round bins of moulded polyethylene with a lid, as they stand before Avery's skylight and at the foot of East Campus (tour 844, sept 890 to 894): a body that narrows downwards on a ring foot,
// a deep band under the rim that runs out into a grip on either side, the edge of a clear bag turned down over it, and a lid with a trough round its edge. .83 m high, .70 m over the grips.
#include "campus.h"
namespace {
// rings of points, one above the other, each closed; round where two bands meet at less than some 40 degrees, a hard edge elsewhere
void rings(MeshBuilder& m, const std::vector<std::vector<vec3>>& R, Mat mat, const std::vector<Tint>& t) {
    const int n = int(R[0].size()), J = int(R.size()) - 1; auto unit = [](vec3 v) { const float l = length(v); return l > 1e-9f ? v * (1 / l) : vec3{0, 0, 0}; };
    auto face = [&](int j, int k) { const auto &a = R[size_t(j)], &b = R[size_t(j) + 1]; const size_t p = size_t((k + 1) % n), q = size_t((k + n - 1) % n), o = size_t(k % n); return unit(cross((a[p] - a[q]) + (b[p] - b[q]), b[o] - a[o])); };
    for (int j = 0; j < J; j++) { std::vector<uint32_t> id[2]; for (int e = 0; e < 2; e++) for (int k = 0; k <= n; k++) { const vec3 N = face(j, k % n); vec3 M = N; const int o = e ? j + 1 : j - 1; if (o >= 0 && o < J) { const vec3 Q = face(o, k % n); if (dot(N, Q) > .76f) M = unit(N + Q); } const vec3 p = R[size_t(j + e)][size_t(k % n)]; m.tint = t[size_t(j + e)]; id[e].push_back(m.vert(p, M, float(k) / float(n) * 1.9f, p.z, mat)); }
        for (int k = 0; k < n; k++) m.i.insert(m.i.end(), {id[0][size_t(k)], id[0][size_t(k) + 1], id[1][size_t(k) + 1], id[0][size_t(k)], id[1][size_t(k) + 1], id[1][size_t(k)]}); }
}
Tint gray(float v) { const uint8_t q = uint8_t(clampf(v, 0, 1) * 255); return {q, q, q}; }
// how far the band stands out as a grip, by the way round (0 and pi: the two grips)
float grip(float a) { const float d = std::fabs(std::remainder(a, PI)); return std::exp(-(d / .30f) * (d / .30f)); }
void body(MeshBuilder& m, int l) {
    const int n = l == 0 ? 56 : l == 1 ? 24 : 12; struct P { float r, z, g /* share of the grip */, c /* light of the colour */; };
    static const P prof[] = {{0, .012f, 0, .5f}, {.236f, .012f, 0, .55f}, {.240f, 0, 0, .55f}, {.252f, .002f, 0, .62f}, {.257f, .012f, 0, .70f}, {.259f, .055f, 0, .84f}, {.2625f, .065f, 0, .90f}, {.271f, .300f, 0, .95f}, {.2735f, .305f, 0, .97f}, {.2765f, .315f, 0, .96f}, {.284f, .560f, 0, .96f}, {.2845f, .575f, 0, .72f}, {.296f, .585f, .10f, .90f}, {.3005f, .592f, .22f, 1}, {.3035f, .690f, .95f, 1}, {.3030f, .715f, 1, 1}, {.2985f, .728f, .92f, .92f}, {.2955f, .735f, .10f, .80f}, {.297f, .775f, .04f, .92f}, {.302f, .785f, 0, 1}, {.302f, .797f, 0, 1}, {.296f, .802f, 0, 1}, {.289f, .795f, 0, .8f}, {.279f, .560f, 0, .45f}, {.250f, .040f, 0, .16f}, {0, .035f, 0, .12f}};
    std::vector<std::vector<vec3>> R; std::vector<Tint> t; for (const P& p : prof) { std::vector<vec3> r; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, g = grip(a) * p.g, q = p.r + .047f * g, sag = l < 2 && p.r > .2f && p.z > .06f ? .0016f * std::sin(2 * a + 4 * p.z) + .0009f * std::sin(5 * a + 1) : 0; r.push_back({(q + sag) * std::cos(a), (q + sag) * std::sin(a), p.z}); } R.push_back(r); t.push_back(gray(p.c)); }
    rings(m, R, M_PAINT, t); for (auto& v : m.v) v.ex[1] = 255;      // in the colour of the copy
}
void lid(MeshBuilder& m, int l) {
    const int n = l == 0 ? 56 : l == 1 ? 24 : 12; struct P { float r, z, c; }; static const P prof[] = {{.309f, .782f, .55f}, {.316f, .772f, .75f}, {.3215f, .775f, .95f}, {.3225f, .806f, 1}, {.318f, .815f, 1}, {.310f, .818f, 1}, {.297f, .817f, .96f}, {.292f, .809f, .86f}, {.281f, .808f, .84f}, {.276f, .818f, .94f}, {.262f, .826f, 1}, {.150f, .838f, 1}, {.145f, .834f, .94f}, {.10f, .836f, .97f}, {0, .840f, .98f}};
    std::vector<std::vector<vec3>> R; std::vector<Tint> t; for (const P& p : prof) { std::vector<vec3> r; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, w = p.r > .27f ? .004f * std::sin(3 * a + 1) + .0025f * std::sin(5 * a) : .002f * std::sin(2 * a); r.push_back({p.r * std::cos(a), p.r * std::sin(a), p.z + w * (l < 2)}); } R.push_back(r); t.push_back(gray(p.c)); } rings(m, R, M_PAINT, t); for (auto& v : m.v) v.ex[1] = 255;
    // the bag: thin and cloudy, gathered in small folds, its edge uneven
    const size_t v0 = m.v.size(); const int q = l == 0 ? 120 : l == 1 ? 30 : 12; std::vector<std::vector<vec3>> B; std::vector<Tint> bt; const int J = l == 0 ? 5 : 2; for (int j = J; j >= 0; j--) { std::vector<vec3> r; const float d = float(j) / J; for (int k = 0; k < q; k++) { const float a = 2 * PI * k / q, len = .052f + .020f * std::sin(2 * a + .7f) + .012f * std::sin(5 * a + 2) + .006f * std::sin(13 * a), f = d * (.0045f * std::sin(23 * a + 3 * d) + .0030f * std::sin(41 * a + 1)); const float R0 = .3065f + .006f * d + .050f * grip(a) * smoothstep(.60f, 1.f, d * len / .06f) + f; r.push_back({R0 * std::cos(a), R0 * std::sin(a), .789f - d * len}); } B.push_back(r); bt.push_back(Tint{uint8_t(196 + 22 * (1 - d)), uint8_t(200 + 22 * (1 - d)), uint8_t(203 + 22 * (1 - d))}); }
    rings(m, B, M_FABRIC, bt); for (size_t v = v0; v < m.v.size(); v++) m.v[v].ex[1] = 0;
}
}
// called by whoever sets them down first
void lidBins(World& w) {
    if (w.proto("cart_bin") >= 0) return;
    for (int k = 0; k < 2; k++) { Proto p; p.name = k ? "cart_lid" : "cart_bin"; p.nlod = 3; p.dist[0] = 14; p.dist[1] = 45; p.dist[2] = 180; p.radius = .7f; p.collide = !k; for (int l = 0; l < 3; l++) { MeshBuilder m; (k ? lid : body)(m, l); p.lod[l].v = std::move(m.v); p.lod[l].i = std::move(m.i); } w.addProto(std::move(p)); }
}
void lidBin(World& w, vec3 at, float yaw, Tint body, Tint lid) { lidBins(w); w.put("cart_bin", at, yaw, 0, 0, body); w.put("cart_lid", at, yaw + .4f, 0, 0, lid); }
