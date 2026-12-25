// Banners and the cloths of umbrellas stir with the wind of the weather, the same that lifts the flags (area_flags.cpp; gbuffer.vert, stirred). Each corner of the cloth is told how loose it is there: nothing at rods,
// ribs and ropes, most in the middle between them. The cloth is cut finer first, since it was made of large flat pieces.
#include "campus.h"
#include "lettering.h"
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
// The banners of 114th Street (walking tour, 1638 and 1640 s): an old photograph in blue grey from edge to edge, below it a white foot with a small mark, two short lines and a thin magenta one. What they show cannot
// be made out there; ours is an invented one, the front of an old hospital between trees, as tones at the corners of a fine net, so that it goes with the cloth. u from left to right, v upwards, 0..1
float oldPhotograph(float u, float v) {
    auto in = [](float x, float a, float b, float e) { return smoothstep(a - e, a + e, x) * (1 - smoothstep(b - e, b + e, x)); }; auto blot = [](float x, float y) { return .5f + .25f * (std::sin(x * 7.1f + 2.3f * std::sin(y * 5.3f)) + std::sin(y * 9.7f + 1.9f * std::sin(x * 6.1f + 1.f))); };
    float t = .66f + .20f * v + .22f * (blot(u * 1.2f, v * 2.6f) - .5f);      // the sky of a glass plate, uneven
    const float roof = v - .62f, g = .13f * (1 - std::fabs(u - .50f) / .19f);      // the gable in the middle, lower wings on both sides
    const float mid = in(u, .31f, .69f, .012f) * (1 - smoothstep(-.012f, .012f, roof - std::max(0.f, g))), wing = 1 - smoothstep(.505f, .53f, v), up = in(u, .475f, .525f, .008f) * (1 - smoothstep(.83f, .85f, v));      // and a lantern on top
    t = mixf(t, .30f, wing); t = mixf(t, .40f, up); t = mixf(t, .62f, mid); if (wing > .5f && mid < .5f && v > .475f) t = .20f;
    auto panes = [&](float n, float a, float b, float rows, float lo, float hi, float d) { const float x = (u - a) / (b - a) * n, y = (v - lo) / (hi - lo) * rows; if (x < 0 || x > n || y < 0 || y > rows) return; const float fx = x - std::floor(x), fy = y - std::floor(y); t = mixf(t, d, .85f * in(fx, .30f, .70f, .10f) * in(fy, .22f, .78f, .10f)); };
    panes(4, .32f, .68f, 3, .30f, .60f, .16f); panes(3, .02f, .30f, 2, .30f, .47f, .10f); panes(3, .70f, .98f, 2, .30f, .47f, .10f); { const float r = std::hypot(u - .5f, (v - .665f) * 2.1f); t = mixf(t, .18f, 1 - smoothstep(.035f, .05f, r)); }
    t = mixf(t, .10f, in(u, .465f, .535f, .01f) * (1 - smoothstep(.285f, .30f, v)));      // the door, and the pale way up to it
     if (v < .235f) t = mixf(.36f, .24f, blot(u * 3, v * 9)); { const float half = .05f + .55f * std::max(0.f, .24f - v); t = mixf(t, .80f, (1 - smoothstep(half - .02f, half + .02f, std::fabs(u - .5f + .35f * std::max(0.f, .2f - v)))) * (1 - smoothstep(.225f, .24f, v))); }
    auto tree = [&](float x, float y, float r, float d) { const float q = std::hypot((u - x), (v - y) * 2.1f) / r + .22f * (blot(u * 4 + x, v * 8) - .5f); t = mixf(t, d + .10f * blot(u * 6, v * 13), 1 - smoothstep(.86f, 1.02f, q)); t = mixf(t, .08f, in(u, x - .012f, x + .012f, .006f) * (v < y ? 1 - smoothstep(y - .02f, y, v) : 0.f) * smoothstep(.12f, .14f, v)); };
    tree(.10f, .47f, .21f, .10f); tree(.93f, .43f, .24f, .08f); return clampf(t * (1 - .35f * smoothstep(.55f, .8f, std::hypot(u - .5f, (v - .5f) * .9f))), 0, 1);
}
void photograph(World& w) {
    const int id = w.proto("pole_banner"); if (id < 0) return; Proto& P = w.protos[size_t(id)];
    for (int l = 0; l < P.nlod; l++) {
        Mesh& m = P.lod[l]; std::vector<uint32_t> keep; for (size_t t = 0; t + 2 < m.i.size(); t += 3) if (m.v[m.i[t]].mat != M_SIGN) keep.insert(keep.end(), m.i.begin() + long(t), m.i.begin() + long(t) + 3);      // rods and their rings stay
        MeshBuilder b; const float y0 = -.94f, y1 = -.12f, z0 = 5.42f, zf = 5.76f, z1 = 7.50f, W = y1 - y0, st = l == 0 ? .0205f : l == 1 ? .0683f : .41f; const int nx = std::max(2, int(W / st + .5f)), nz = std::max(4, int((z1 - zf) / st + .5f)); const Tint WH{226, 230, 236}, DK{52, 56, 70}, MG{186, 38, 122};
        for (int f = 0; f < 2; f++) {
            const float e = f ? 1.f : -1.f, ym = (y0 + y1) / 2; auto at = [&](float u, float z, float d) { return vec3{e * (.003f + d), ym + e * (u - .5f) * W, z}; }; const vec3 n{e, 0, 0};
            auto sheet = [&](float a, float c, int k, bool pic) { const uint32_t o = uint32_t(b.v.size()); for (int j = 0; j <= k; j++) for (int i = 0; i <= nx; i++) { const float u = float(i) / float(nx), v = float(j) / float(k); if (pic) { const float t = oldPhotograph(u, v); b.tint = {uint8_t(20 + 108 * t), uint8_t(26 + 118 * t), uint8_t(38 + 130 * t)}; } else b.tint = WH; b.vert(at(u, a + (c - a) * v, 0), n, u * W, a + (c - a) * v, M_FABRIC); }
                for (int j = 0; j < k; j++) for (int i = 0; i < nx; i++) { const uint32_t q = o + uint32_t(j * (nx + 1) + i), r = q + uint32_t(nx) + 1; for (uint32_t x : {q, q + 1, r + 1, q, r + 1, r}) b.i.push_back(x); } };
            sheet(z0, zf, l == 2 ? 1 : std::max(2, int((zf - z0) / st / 3)), false); sheet(zf, z1, nz, true); if (l > 1) continue;
            auto bar = [&](float u0, float a, float u1, float c, Tint t) { b.tint = t; b.quad(at(u0, a, .003f), at(u1, a, .003f), at(u1, c, .003f), at(u0, c, .003f), M_FABRIC); };
            b.tint = {28, 92, 158}; b.tri(at(.10f, 5.625f, .003f), at(.20f, 5.625f, .003f), at(.10f, 5.707f, .003f), M_FABRIC); b.tint = {60, 160, 170}; b.tri(at(.20f, 5.625f, .003f), at(.20f, 5.707f, .003f), at(.10f, 5.707f, .003f), M_FABRIC);
            if (l) { bar(.10f, 5.587f, .26f, 5.596f, DK); bar(.10f, 5.565f, .21f, 5.574f, DK); bar(.53f, 5.635f, .87f, 5.643f, MG); continue; }
            auto line = [&](const char* s, float u, float z, float cap, Tint t) { Spot o; o.r = {0, e, 0}; o.u = {0, 0, 1}; o.n = n; o.o = at(u, z, .003f); Type q; q.face = T_HELV; q.cap = cap; q.ink = t; q.lod = 1; q.align = -1; q.m = M_FABRIC; type(b, o, s, q); };
            line("MORNINGSIDE", .10f, 5.590f, .014f, DK); line("HEIGHTS", .10f, 5.567f, .014f, DK); line("a hundred years next door", .53f, 5.636f, .016f, MG); }
        b.tint = {}; const uint32_t o = uint32_t(m.v.size()); m.v.insert(m.v.end(), b.v.begin(), b.v.end()); m.i = std::move(keep); for (uint32_t i : b.i) m.i.push_back(o + i); }
}
void build(World& w) {
    photograph(w);
    // held by a rod above and one below; the edge by the pole hangs a little quieter than the one outside
    auto hung = [](float z0, float z1, float side) { return [=](vec3 p, float out) { (void)side; const float t = clampf((p.z - z0) / (z1 - z0), 0, 1); return std::sin(PI * t) * mixf(.6f, 1, out); }; };
    { auto f = hung(5.42f, 7.50f, 1); loosen(w, "pole_banner", ALONG_X, .10f, .13f, .5f, [=](vec3 p) { return f(p, clampf((-p.y - .12f) / .82f, 0, 1)); }, .0043f); }
    { auto f = hung(4.36f, 6.40f, 1); loosen(w, "bw_banner", ALONG_Y, .10f, .10f, .5f, [=](vec3 p) { return f(p, clampf((p.x - .10f) / .70f, 0, 1)); }, .0045f); }
    for (int r = 0; r < 2; r++) { auto f = hung(0, r ? 1.66f : 2.2f, 1); loosen(w, r ? "bw_clothred" : "bw_cloth", ALONG_Y, .11f, .18f, .6f, [=](vec3 p) { return f(p, clampf((-p.x - .14f) / 1.1f, 0, 1)); }, .0034f); }
    { auto f = hung(0, 4.1f, 1); loosen(w, "bw_clothbar", ALONG_Y, .09f, .15f, .8f, [=](vec3 p) { return f(p, clampf((-p.x - .12f) / .84f, 0, 1)); }, .0034f); }
    { auto f = hung(.02f, 2.98f, 1); loosen(w, "bn_doorcloth", ALONG_Y, .12f, .25f, .8f, [=](vec3 p) { return std::fabs(p.x) > 1.08f || p.z > 2.99f || p.z < .01f ? 0.f : f(p, 1); }, .0034f); }
    { auto f = hung(-1.63f, 1.63f, 1); loosen(w, "txt_dg_banner", ALONG_Y, .10f, .12f, .5f, [=](vec3 p) { return f(p, 1); }, .002f); }
    // the printed cloths of the cathedral: ropes at the four corners
    for (int k = 0; k < 6; k++) loosen(w, ("cath_cloth" + std::to_string(k)).c_str(), BEFORE_WALL, .16f, .3f, 9, [](vec3 p) { const float u = p.x / .775f, v = p.z / .95f; return std::max(0.f, .7f * (1 - u * u * v * v) * (1 - .45f * std::max(u * u, v * v))); }, .096f);
    for (const char* n : {"cath_flag0", "cath_flag1"}) loosen(w, n, ALONG_Y, 9, 9, 9, [](vec3 p) { return smoothstep(.1f, 1.7f, 2.2f - p.z - 2.69f * (p.y + 1.70f)); });
    if (const int id = w.proto("tw_banner"); id >= 0) loosen(w, "tw_banner", ALONG_X, .16f, .3f, 9, [](vec3 p) { return smoothstep(43.3f - 42.4f, 41.42f - 42.4f, p.z); }, .061f);      // hangs free from its pole
    if (const int id = w.proto("sh_awn"); id >= 0) for (Mesh& m : w.protos[size_t(id)].lod) for (auto& v : m.v) if (v.mat == M_FABRIC && v.p.z < -1.10f) v.ex[3] = VALANCE;      // shops.cpp, cloth
    // umbrellas: taut on eight ribs, loose between them towards the edge; what hangs down there is loosest
    auto canopy = [](float R, float rim) { return [=](vec3 p) { const float r = length(vec2{p.x, p.y}), a = std::atan2(p.y, p.x) / (PI / 4), t = a - std::floor(a); return p.z < rim - .012f && r > R * .85f ? 1.f : 4 * t * (1 - t) * smoothstep(.05f, 1, r / R) * .8f; }; };
    loosen(w, "shade_open", CANOPY, 9, 9, 9, canopy(1.13f, 1.985f)); loosen(w, "shade_domed", CANOPY, 9, 9, 9, canopy(1.18f, 2.11f)); loosen(w, "dg_umbrella", CANOPY, .5f, 9, 9, canopy(1.22f, 2.10f)); loosen(w, "mc_parasol", CANOPY, .5f, 9, 9, canopy(1.32f, 1.99f));
    loosen(w, "shade_shut", FURLED, 9, 9, 9, [](vec3 p) { return smoothstep(1.70f, 1.36f, p.z); });
}
Own reg({}, build, 2);
}
