// Banners and the cloths of umbrellas stir with the wind of the weather, the same that lifts the flags (area_flags.cpp; gbuffer.vert, stirred). Each corner of the cloth is told how loose it is there: nothing at rods,
// ribs and ropes, most in the middle between them. The cloth is cut finer first, since it was made of large flat pieces.
#include "campus.h"
#include <functional>
#include <map>
namespace {
enum { VALANCE = 220, ALONG_X = 229, ALONG_Y, CANOPY, FURLED, BEFORE_WALL, PRINT = -8 };      // Vtx::ex[3]: which way it gives. Upright cloth along x or along y, a canopy upwards, a furled one outwards, one that hangs before a wall only away from it; 8 less for what is printed on it
uint8_t mid(uint8_t a, uint8_t b) { return uint8_t((int(a) + b + 1) / 2); }
// Every edge longer than h is halved, seen from both its sides alike, so no gaps open
void finer(Mesh& m, float h) {
    for (int pass = 0; pass < 6; pass++) {
        std::map<std::pair<uint32_t, uint32_t>, uint32_t> half; std::vector<uint32_t> out; bool any = false;
        auto cut = [&](uint32_t a, uint32_t b) -> int64_t { if (length(m.v[a].p - m.v[b].p) <= h) return -1; auto k = std::minmax(a, b); auto f = half.find(k); if (f != half.end()) return f->second; const Vtx &p = m.v[a], &q = m.v[b]; Vtx r = p; r.p = (p.p + q.p) * .5f; r.n = (packN(normalize(unpackN(p.n) + unpackN(q.n))) & 0x3fffffffu) | (p.n & 0xc0000000u); r.u = (p.u + q.u) / 2; r.v = (p.v + q.v) / 2; for (int c = 0; c < 3; c++) r.c[c] = mid(p.c[c], q.c[c]); r.ex[2] = mid(p.ex[2], q.ex[2]); any = true; m.v.push_back(r); return half[k] = uint32_t(m.v.size() - 1); };
        for (size_t t = 0; t + 2 < m.i.size(); t += 3) {
            uint32_t a[3] = {m.i[t], m.i[t + 1], m.i[t + 2]}; if (m.v[a[0]].mat != M_FABRIC) { out.insert(out.end(), a, a + 3); continue; } int64_t e[3] = {cut(a[0], a[1]), cut(a[1], a[2]), cut(a[2], a[0])}; const int n = (e[0] >= 0) + (e[1] >= 0) + (e[2] >= 0); auto T = [&](int64_t x, int64_t y, int64_t z) { for (int64_t q : {x, y, z}) out.push_back(uint32_t(q)); };
            if (n == 0) T(a[0], a[1], a[2]); else if (n == 3) { T(a[0], e[0], e[2]); T(e[0], a[1], e[1]); T(e[2], e[1], a[2]); T(e[0], e[1], e[2]); }
            else { int k = 0; if (n == 1) { while (e[k] < 0) k++; const uint32_t x = a[k], y = a[(k + 1) % 3], z = a[(k + 2) % 3]; T(x, e[k], z); T(e[k], y, z); } else { while (e[k] >= 0) k++; const uint32_t x = a[k], y = a[(k + 1) % 3], z = a[(k + 2) % 3]; const int64_t p = e[(k + 1) % 3], q = e[(k + 2) % 3]; T(x, y, p); T(x, p, q); T(q, p, z); } } }
        m.i = std::move(out); if (!any) break;
    }
}
void loosen(World& w, const char* name, int way, float h0, float h1, float h2, const std::function<float(vec3)>& loose, float print = 1, int was = -1) {      // print: what lies farther out than this is printed on it (or the frame on that) and is kept clear of the cloth, whose bends the two follow with different corners
    const int id = w.proto(name); if (id < 0) return; Proto& P = w.protos[size_t(id)]; const float h[3] = {h0, h1, h2};
    for (int l = 0; l < P.nlod; l++) { Mesh& m = P.lod[l]; if (was >= 0) for (auto& v : m.v) if (v.mat == was) v.mat = M_FABRIC; finer(m, h[l]); for (auto& v : m.v) if (v.mat == M_FABRIC) { v.ex[0] = uint8_t(clampf(loose(v.p), 0, 1) * 255 + .5f); v.ex[3] = uint8_t(way + (std::fabs(way == ALONG_X ? v.p.x : v.p.y) > print ? PRINT : 0)); } }
}
void build(World& w) {
    // held by a rod above and one below; the edge by the pole hangs a little quieter than the one outside
    auto hung = [](float z0, float z1, float side) { return [=](vec3 p, float out) { (void)side; const float t = clampf((p.z - z0) / (z1 - z0), 0, 1); return std::sin(PI * t) * mixf(.6f, 1, out); }; };
    { auto f = hung(5.42f, 7.50f, 1); loosen(w, "pole_banner", ALONG_X, .10f, .13f, .5f, [=](vec3 p) { return f(p, clampf((-p.y - .12f) / .82f, 0, 1)); }, .0043f, M_SIGN); }
    { auto f = hung(4.36f, 6.40f, 1); loosen(w, "bw_banner", ALONG_Y, .10f, .10f, .5f, [=](vec3 p) { return f(p, clampf((p.x - .10f) / .70f, 0, 1)); }, .0045f); }
    for (int r = 0; r < 2; r++) { auto f = hung(0, r ? 1.66f : 2.2f, 1); loosen(w, r ? "bw_clothred" : "bw_cloth", ALONG_Y, .11f, .18f, .6f, [=](vec3 p) { return f(p, clampf((-p.x - .14f) / 1.1f, 0, 1)); }, .0034f); }
    { auto f = hung(0, 4.1f, 1); loosen(w, "bw_clothbar", ALONG_Y, .09f, .15f, .8f, [=](vec3 p) { return f(p, clampf((-p.x - .12f) / .84f, 0, 1)); }, .0034f); }
    { auto f = hung(-1.63f, 1.63f, 1); loosen(w, "txt_dg_banner", ALONG_Y, .10f, .12f, .5f, [=](vec3 p) { return f(p, 1); }, .002f); }
    // the printed cloths of the cathedral: ropes at the four corners
    for (int k = 0; k < 6; k++) loosen(w, ("cath_cloth" + std::to_string(k)).c_str(), BEFORE_WALL, .16f, .3f, 9, [](vec3 p) { const float u = p.x / .775f, v = p.z / .95f; return std::max(0.f, .7f * (1 - u * u * v * v) * (1 - .45f * std::max(u * u, v * v))); }, .096f);
    for (const char* n : {"cath_flag0", "cath_flag1"}) loosen(w, n, ALONG_Y, 9, 9, 9, [](vec3 p) { return smoothstep(.1f, 1.7f, 2.2f - p.z - 2.69f * (p.y + 1.70f)); });
    if (const int id = w.proto("tw_banner"); id >= 0) loosen(w, "tw_banner", ALONG_X, .16f, .3f, 9, [](vec3 p) { return smoothstep(43.3f - 42.4f, 41.42f - 42.4f, p.z); }, .061f);      // hangs free from its pole
    if (const int id = w.proto("sh_awn"); id >= 0) for (Mesh& m : w.protos[size_t(id)].lod) for (auto& v : m.v) if (v.mat == M_FABRIC && v.p.z < -1.10f) v.ex[3] = VALANCE;      // shops.cpp, cloth
    // umbrellas: taut on eight ribs, loose between them towards the edge; what hangs down there is loosest
    auto canopy = [](float R, float rim) { return [=](vec3 p) { const float r = length(vec2{p.x, p.y}), a = std::atan2(p.y, p.x) / (PI / 4), t = a - std::floor(a); return p.z < rim - .012f && r > R * .85f ? 1.f : 4 * t * (1 - t) * smoothstep(.05f, 1, r / R) * .8f; }; };
    loosen(w, "shade_open", CANOPY, 9, 9, 9, canopy(1.13f, 1.985f)); loosen(w, "dg_umbrella", CANOPY, .5f, 9, 9, canopy(1.22f, 2.10f)); loosen(w, "mc_parasol", CANOPY, .5f, 9, 9, canopy(1.32f, 1.99f));
    loosen(w, "shade_shut", FURLED, 9, 9, 9, [](vec3 p) { return smoothstep(1.70f, 1.36f, p.z); });
}
Own reg({}, build, 2);
}
