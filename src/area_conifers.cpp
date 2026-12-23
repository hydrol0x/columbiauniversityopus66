// Evergreens with boughs: a trunk, boughs that leave it one by one, feathered sprays along every bough (pictures cedar, cedartip and seagreen of tools/cook_shrub_twigs.py).
// The sky shows between the boughs near the outline, the middle is brown and dark. Read off seconds 494 to 534 (loose cypresses in the garden by the kiosk), 832 (spreading
// juniper over the tiled wall), 920 (holly tree beside Buell), 1228 to 1240 (weeping hemlock), 1308 (narrow arborvitae at the steps of South Lawn).
#include "shrubkit.h"
using namespace shrub;
namespace {
struct Needles { int layer, tile, tip; float L, perM, droop, roll; C3 in, side, top; float taper = .80f; };      // spray, its picture for the ends of boughs, length, sprays to a metre of bough, sag, how far sprays turn about their axis; colours inside, outside, on top
const Needles CEDAR{L_CONIF, 0, 1, .40f, 13, .14f, .42f, {.62f, .52f, .40f}, {.80f, .86f, .84f}, {.98f, 1.f, .90f}}, ARBOR{L_CONIF, 1, 1, .22f, 26, .0f, 1.1f, {.50f, .46f, .34f}, {.62f, .70f, .60f}, {.80f, .86f, .66f}},
    SEA{L_CONIF, 2, 2, .25f, 24, .20f, .55f, {.60f, .50f, .38f}, {.86f, .96f, .82f}, {1.f, 1.f, .84f}}, HOLLYTWIG{L_EVER, 3, 3, .30f, 20, .10f, 1.0f, {.46f, .46f, .38f}, {.86f, .88f, .80f}, {1.f, 1.f, .94f}, .20f}, YEWTWIG{L_EVER, 0, 0, .21f, 22, .06f, .70f, {.50f, .48f, .44f}, {.78f, .80f, .76f}, {.98f, 1.f, .86f}}, HEMLOCK{L_CONIF, 0, 0, .30f, 17, .45f, .50f, {.50f, .46f, .36f}, {.66f, .70f, .58f}, {.84f, .84f, .66f}};
const float SC[3] = {1.f, 1.65f, 2.7f};
// one bough: t its points; open(p) says how much light reaches a place and how far out it lies
template <class Open> void bough(Mesh& m, Rng& g, int lod, const std::vector<vec3>& t, float r, const Needles& K, float from, const Open& open, float size = 1) {
    float len = 0; for (size_t k = 1; k < t.size(); k++) len += length(t[k] - t[k - 1]); const float sc = SC[lod] * size; if (r > 0 && lod < 2) stick(m, t, r, r * .3f, {.80f, .70f, .62f}, .16f, .5f); const int n = std::max(2, int(len * (1 - from) * K.perM / (SC[lod] * SC[lod] * .92f * std::sqrt(size)) + .5f)); int side = g.i(2);
    for (int i = 0; i <= n; i++) {
        const bool end = i == n; const float u = end ? .93f : from + (1 - from) * std::pow((i + g.f()) / n, .85f), f = u * float(t.size() - 1); const size_t j = std::min(t.size() - 2, size_t(f)); const vec3 p = mix(t[j], t[j + 1], f - float(j)), a = normalize(t[j + 1] - t[j]); side ^= 1;
        const vec3 out = normalize(cross(a, vec3{0, 0, 1})) * (side ? 1.f : -1.f), up = cross(normalize(cross(a, vec3{0, 0, 1})), a); const float q = end ? 0 : g.range(.35f, 1.0f) * (1.1f - .45f * u); vec3 d = normalize(a * std::cos(q) + out * std::sin(q) + up * (g.gauss() * .24f + .05f)); const vec3 s = normalize(cross(d, up + rnd3(g) * K.roll)); float w = 1, o = 1; vec3 nn{0, 0, 1}; const float L = K.L * sc * g.range(.72f, 1.18f) * (1 + .55f * K.taper - K.taper * u); open(p + d * (L * .6f), w, o, nn);
        const float ao = std::max(.035f, w * g.range(.78f, 1.08f)), lit = clampf(.35f + g.gauss() * .22f + .45f * (w - .5f), 0, 1); const C3 c = mixc(mixc(K.in, K.side, smoothstep(.15f, .65f, o)), K.top, lit * smoothstep(.45f, .95f, o)); const float b = g.range(.84f, 1.1f);
        spray(m, p - d * (L * .08f), d, s, normalize(nn + rnd3(g) * .22f), L, L, K.layer, end || u > .85f ? K.tip : K.tile, lod ? 1 : 2, K.droop * g.range(.4f, 1.5f), {c.r * b * .72f, c.g * b * .70f, c.b * b * .66f}, {c.r * b, c.g * b, c.b * b}, std::max(.03f, ao * .55f), ao, .10f); }
}
struct Fir { float H, R; int boughs; float up0, up1, bend, power, low, wild, trunk; };      // height, half width, boughs, their slope at the foot and at the top, how they curve, outline (1 a cone, less: fuller), height of the lowest, how uneven, trunk
void fir(Mesh& m, int lod, uint64_t seed, const Fir& F, const Needles& K) {
    Rng g(seed); { Rng h(seed + 9); std::vector<vec3> t; for (int k = 0; k <= 8; k++) t.push_back({h.gauss() * .012f * F.H * .2f, h.gauss() * .012f * F.H * .2f, F.H * .985f * k / 8 - (k ? 0 : .06f)}); stick(m, t, F.trunk, .006f, {.82f, .74f, .68f}, .30f, .7f); }
    auto width = [&](float z) { const float u = clampf((z / F.H - F.low) / (1 - F.low), 0, 1); const float body = F.power > 0 ? std::pow(1 - u, F.power) : .16f * std::pow(1 - u, .5f) + .84f * std::pow(1 - smoothstep(.12f, .98f, std::pow(u, .80f)), 1.15f); return F.R * body * mixf(.86f, 1.f, smoothstep(0, .14f, u)) + .05f; };
    auto open = [&](vec3 p, float& w, float& o, vec3& n) { const float r = std::sqrt(p.x * p.x + p.y * p.y), u = p.z / F.H; o = r / width(p.z); w = std::max(mixf(.12f, 1.f, smoothstep(.40f, 1.02f, o)) * mixf(.50f, 1.f, smoothstep(.0f, .55f, u)), .75f * smoothstep(.72f, 1.f, u)); n = normalize(vec3{p.x, p.y, 0} * (.85f / std::max(.05f, r)) + vec3{0, 0, .55f}); };
    for (int k = 0; k < F.boughs; k++) { const float u = 1 - std::sqrt(1 - (k + g.f()) / F.boughs) * .985f, z = F.H * (F.low + (1 - F.low) * u), a = k * 2.39996f + g.gauss() * .35f, el = mixf(F.up0, F.up1, u) + g.gauss() * .13f, reach = width(z) * (g.f() < .16f ? g.range(1.05f, 1.05f + F.wild) : g.range(1 - F.wild, 1.05f)); const vec3 o{std::cos(a), std::sin(a), 0}; std::vector<vec3> t; vec3 p = o * .01f + vec3{0, 0, z}; float e = el; const int N = 6; const float len = std::max(.10f, reach / std::max(.45f, std::cos(el + F.bend * .5f)) - K.L * .55f), lump = 1 + (F.power > 0 ? .06f : .16f) * std::sin(a * 2 + float(seed)) * std::sin(z * 2.1f + float(seed)); float turn = 0;
        for (int i = 0; i <= N; i++) { t.push_back(p); turn += g.gauss() * .09f; const vec3 q{std::cos(a + turn), std::sin(a + turn), 0}; p += (q * std::cos(e) + vec3{0, 0, std::sin(e)}) * (len * lump / N); e += F.bend / N; } Rng h(seed * 977 + uint64_t(k) * 7 + uint64_t(lod)); bough(m, h, lod, t, mixf(.004f, F.trunk * .30f, (1 - u) * std::min(1.f, len)), K, .10f, open, F.power > 0 ? 1.f : mixf(1.05f, .52f, smoothstep(.35f, .95f, u))); }
}
// boughs out of one stool that lean out and nod at the end, storey over storey: spreading juniper
void spread(Mesh& m, int lod, uint64_t seed, float R, float H, int boughs, const Needles& K, float rough) {
    Rng g(seed); auto open = [&](vec3 p, float& w, float& o, vec3& n) { const vec3 q{p.x / R, p.y / R, (p.z + .06f * H) / H}; o = std::sqrt(dot(q, q)); const float up = clampf(q.z / std::max(.2f, o), 0, 1); w = mixf(.05f, 1.f, smoothstep(.55f, 1.0f, o)) * mixf(.30f, 1.f, smoothstep(.05f, .75f, up)); n = normalize(vec3{p.x / R, p.y / R, .75f + q.z * .5f}); };
    for (int k = 0; k < boughs; k++) { const float v = (k + .5f) / boughs, a = k * 2.39996f + g.gauss() * .3f, el = mixf(.06f, 1.30f, std::pow(v, 1.25f)) + g.gauss() * .08f, k1 = 1 / std::sqrt(std::pow(std::cos(el) / R, 2) + std::pow(std::sin(el) / H, 2)), len = std::max(.12f, k1 * (1 + rough * g.gauss() * .6f) * (1 + rough * std::sin(a * 3 + float(seed))) - K.L * .45f); const vec3 o{std::cos(a), std::sin(a), 0}; std::vector<vec3> t; float e = el + .30f; vec3 p = o * (.05f * R) + vec3{0, 0, .03f}; const int N = 6; for (int i = 0; i <= N; i++) { t.push_back(p); p += (o * std::cos(e) + vec3{0, 0, std::sin(e)} + rnd3(g) * .05f) * (len / N); e -= (.62f - .1f * el) / N; if (p.z < .05f) p.z = .05f; } Rng h(seed * 977 + uint64_t(k) * 7 + uint64_t(lod)); bough(m, h, lod, t, .006f + .006f * R, K, .34f, open); }
}
}
void coniferProtos(World& w) {
    auto put = [&](const char* n, const Fir& F, const Needles& K, uint64_t seed, float d0) { add(w, n, false, d0, d0 * 3.f, 700, [&](Mesh& m, int l) { fir(m, l, seed, F, K); }); };
    put("conifer0", {5, 2.10f, 205, -.05f, .40f, .38f, -1, .015f, .30f, .055f}, CEDAR, 31, 20); put("conifer1", {5, 1.95f, 190, .02f, .45f, .36f, -1, .015f, .32f, .050f}, CEDAR, 37, 20);
    put("hollytree", {6.3f, 2.45f, 230, .22f, .80f, -.10f, .42f, .0f, .22f, .075f}, HOLLYTWIG, 43, 20);
}
void coniferSpecies(World& w) {
    const float R[3] = {.80f, 1.25f, 1.9f}, H[3] = {.45f, .75f, 1.15f}; const int n[3] = {60, 110, 190}; for (int k = 0; k < 3; k++) { const std::string id = "shrub_juniper_" + std::to_string(k); add(w, id, false, 12, 38, 420, [&](Mesh& m, int l) { spread(m, l, 61 + uint64_t(k), R[k], H[k], n[k], SEA, .13f); }); library("juniper", id, R[k], H[k]); }
    add(w, "shrub_arbor_0", false, 16, 50, 500, [&](Mesh& m, int l) { fir(m, l, 81, {3.5f, .66f, 260, .25f, 1.25f, .45f, .60f, .0f, .12f, .035f}, ARBOR); }); library("arbor", "shrub_arbor_0", .66f, 3.5f);
    for (int k = 0; k < 2; k++) { const std::string id = "shrub_yewloose_" + std::to_string(k); add(w, id, false, 12, 38, 420, [&](Mesh& m, int l) { spread(m, l, 87 + uint64_t(k), 1.15f, 1.35f, 170, YEWTWIG, .15f); }); library("yewloose", id, 1.18f, 1.38f); }      // yew that is never clipped (650)
    library("hollytree", "hollytree", 2.45f, 6.3f);
}
