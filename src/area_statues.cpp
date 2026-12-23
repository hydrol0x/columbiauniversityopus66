// The bronzes along the walk and what stands round them: the paved court of the Scholar's Lion with its stone benches, tubs and kerbs.
// Places were triangulated from the walking tour (seconds 426 to 446) against the campus model; the figures come from tools/blender/b_statues.py.
#include "campus.h"
namespace {
const Tint PALE{250, 248, 246}, KERBS{232, 226, 222};
void addProto(World& w, const char* name, MeshBuilder& m, float dist, bool collide) {
    Proto p; p.name = name; p.nlod = 1; p.dist[0] = dist; p.collide = collide; p.radius = 0; for (auto& v : m.v) { p.radius = std::max(p.radius, length(v.p)); v.ex[0] = 128; v.ex[2] = 255; v.ex[3] = 0; v.ex[1] = 0; } p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p));
}
void stretched(World& w, const char* from, const char* to, vec3 k) {       // a copy of a model with other proportions
    int id = w.proto(from); if (id < 0) return; Proto p = w.protos[size_t(id)]; p.name = to; p.radius *= std::max(k.x, std::max(k.y, k.z));
    for (auto& l : p.lod) for (auto& v : l.v) { v.p = {v.p.x * k.x, v.p.y * k.y, v.p.z * k.z}; vec3 n = unpackN(v.n); v.n = packN(normalize(vec3{n.x / k.x, n.y / k.y, n.z / k.z})); } w.addProto(std::move(p));
}
void put(World& w, const char* n, float x, float y, float yaw = 0, Tint t = {}, float s = 1) { w.put(n, {x, y, w.groundZ(x, y)}, yaw * PI / 180, 0, 0, t, s); }
void slab(World& w, vec3 a, vec3 b, Mat m, Tint t) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box(a, b, m, 16); w.st.tint = {}; }
// round tub of cast stone with a rolled, slightly wavy rim, and the clipped box ball in it
void tub(World& w, float x, float y, uint32_t seed) {
    const float z = w.groundZ(x, y); put(w, "st_tub", x, y, float(seed % 360)); const int card = w.proto("hedge_card"); if (card < 0) return; Rng g(seed);
    for (int k = 0; k < 520; k++) { float a = g.f() * 6.283f, h = g.range(-.35f, 1.f), c = std::sqrt(1 - h * h); w.put(card, {x + .43f * c * std::cos(a), y + .43f * c * std::sin(a), z + .84f + .39f * h}, a + PI / 2 + g.gauss() * .4f, 0, 0, {uint8_t(126 + g.range(0, 40)), uint8_t(136 + g.range(0, 34)), 104}, g.range(.42f, .62f), g.f()); }
}
void lionCourt(World& w) {
    for (float x : {-46.70f, -51.45f}) put(w, "st_slabbench", x, 58.38f, 0, PALE); put(w, "st_slabbench", -54.10f, 60.75f, 90, PALE);
    tub(w, -53.75f, 58.30f, 11); tub(w, -53.80f, 63.05f, 23);
    const float z = w.groundZ(-50, 58.0f); slab(w, {-54.75f, 57.62f, z - .1f}, {-44.35f, 57.86f, z + .045f}, M_LIMESTONE, KERBS); slab(w, {-54.75f, 57.86f, z - .1f}, {-54.55f, 63.6f, z + .045f}, M_LIMESTONE, KERBS);
}
// ---- the stones under Alma Mater (shaders/pedestal.glsl) ---------------------------------------------------------------------------------
// Veins of the breccia as the 4K film shows them at second 254, read by eye: half the width in tenths of a millimetre, drawn by add(); green or not, points in mm from the middle and the foot of the slab.
struct Vein { int w, green; std::vector<int> p; };
const std::vector<Vein> VEINS = {
    {170, 1, {-116, 311, -101, 262, -84, 207, -74, 152, -69, 97, -64, 41, -57, 4}}, {38, 0, {-99, 207, -94, 152, -82, 106}}, {151, 1, {-251, 39, -209, 63, -178, 95, -144, 118, -111, 137, -89, 152}},
    {94, 0, {-376, 37, -357, 24, -326, 34, -292, 42, -251, 46, -227, 54}}, {57, 0, {-366, 14, -333, 24, -291, 19}}, {94, 0, {-581, 5, -563, 30, -536, 49, -500, 63, -466, 71, -434, 68, -415, 51, -386, 33}},
    {94, 0, {-584, 4, -551, 49, -520, 87, -484, 129, -448, 170, -421, 204, -400, 232, -380, 257, -343, 270, -302, 298, -268, 311}}, {57, 0, {-685, 28, -638, 29, -592, 37, -559, 43}},
    {38, 0, {-649, 55, -593, 54, -537, 57, -490, 67}}, {47, 0, {-876, 76, -838, 67, -800, 62, -752, 50, -714, 35, -676, 28}}, {66, 0, {-882, 112, -851, 117, -819, 124, -786, 140, -750, 156, -728, 175, -705, 197}},
    {57, 0, {-787, 151, -761, 178, -725, 209, -679, 228, -642, 255, -596, 277, -549, 293}}, {47, 0, {-881, 139, -834, 143, -796, 144, -768, 148}}, {38, 0, {-882, 112, -875, 143, -855, 171, -829, 200, -814, 210}},
    {28, 0, {-882, 112, -867, 82, -836, 49, -796, 15}}, {188, 1, {-751, 308, -721, 295, -683, 292, -635, 290, -588, 296, -540, 300, -493, 311}}, {38, 0, {-894, 307, -818, 310, -751, 306}},
    {75, 0, {-662, 262, -606, 283, -559, 296}}, {57, 0, {-677, 192, -647, 179, -618, 155, -579, 133, -554, 105, -538, 81}}, {28, 0, {-768, 144, -722, 160, -675, 173, -647, 172}}, {25, 0, {-662, 164, -666, 117}},
    {38, 0, {-537, 240, -498, 213, -468, 185, -444, 166}}, {41, 0, {-444, 166, -391, 154, -353, 160, -316, 164}}, {28, 0, {-442, 157, -431, 129, -432, 101}}, {23, 0, {-466, 138, -444, 77}},
    {47, 0, {-415, 62, -368, 59, -312, 62, -256, 66}}, {28, 0, {-515, 5, -489, 31, -471, 50}}, {28, 0, {-488, 16, -465, 17}}, {57, 0, {-295, 278, -263, 278, -234, 276, -206, 265}},
    {41, 0, {-209, 265, -186, 234, -165, 197, -149, 160}}, {151, 1, {-216, 310, -197, 295, -172, 290, -150, 310}}, {57, 0, {-196, 265, -158, 277, -126, 281}}, {75, 0, {-253, 157, -237, 172, -207, 184, -175, 199}},
    {38, 0, {-173, 147, -136, 170, -108, 176}}, {38, 0, {-367, 251, -327, 214, -307, 190}}, {28, 0, {-355, 195, -316, 168, -286, 122}}, {38, 0, {-327, 65, -294, 94, -276, 103}}, {28, 0, {-129, 111, -106, 78}},
    {75, 0, {-4, 193, 33, 205, 71, 212, 105, 224, 137, 237, 166, 246}}, {151, 1, {133, 246, 166, 255, 194, 268}}, {41, 0, {122, 227, 141, 182, 157, 136, 165, 103}}, {38, 0, {185, 246, 191, 201, 200, 146, 210, 82}},
    {41, 0, {114, 311, 122, 279}}, {28, 0, {165, 308, 171, 264}}, {41, 0, {240, 311, 251, 269}}, {66, 0, {213, 246, 242, 228, 280, 216, 317, 202, 361, 188, 403, 188, 450, 187}}, {47, 0, {213, 272, 261, 274, 299, 284}},
    {28, 0, {203, 290, 261, 298, 318, 307}}, {28, 0, {308, 211, 323, 238}}, {28, 0, {312, 196, 308, 147, 317, 111}}, {28, 0, {270, 201, 280, 156, 308, 120}},
    {132, 0, {92, 11, 139, 26, 186, 36, 233, 49, 270, 61, 317, 83, 355, 106, 393, 133, 431, 154, 469, 176, 507, 198, 536, 216}}, {66, 0, {280, 74, 336, 93, 383, 117, 421, 130, 478, 144, 534, 150, 591, 156, 648, 162}},
    {132, 0, {459, 187, 488, 212, 517, 231}}, {75, 1, {92, 40, 111, 22, 139, 11}}, {85, 1, {210, 78, 229, 55, 251, 13}}, {47, 0, {176, 82, 214, 55, 242, 19}}, {28, 0, {28, 199, 81, 172, 129, 136, 176, 96, 210, 73}},
    {47, 0, {70, 154, 44, 113, 33, 89}}, {28, 0, {33, 199, 29, 135, 37, 80}}, {57, 0, {536, 213, 564, 206, 592, 213, 621, 221, 668, 223, 735, 229}}, {94, 0, {432, 275, 461, 299, 499, 307, 527, 289}},
    {113, 0, {536, 249, 556, 285, 594, 304}}, {38, 0, {556, 271, 603, 282, 632, 286}}, {104, 0, {633, 307, 670, 290, 698, 265, 735, 242, 773, 215, 800, 183, 837, 153, 864, 126, 911, 123}},
    {170, 1, {680, 283, 708, 277, 745, 251}}, {113, 1, {669, 232, 716, 236}}, {85, 1, {881, 307, 851, 291, 818, 266, 792, 233}}, {57, 0, {908, 279, 868, 243, 830, 219, 801, 206}}, {38, 0, {747, 305, 794, 278, 840, 251}},
    {66, 0, {809, 162, 854, 117, 891, 91, 909, 70}}, {38, 0, {752, 152, 788, 116, 815, 81}}, {28, 0, {733, 161, 770, 125}}, {104, 1, {700, 187, 682, 151, 656, 109, 627, 73, 598, 42, 573, 15}},
    {47, 0, {685, 133, 731, 89, 767, 57}}, {38, 0, {676, 133, 713, 139}}, {38, 0, {658, 178, 686, 157}}, {85, 0, {747, 17, 758, 50, 787, 68, 815, 81}}, {57, 0, {775, 14, 814, 45, 843, 69}}, {28, 0, {814, 54, 841, 19}},
    {47, 0, {534, 141, 543, 95, 533, 59, 526, 14}}, {38, 0, {448, 58, 476, 31, 491, 13}}};
struct Slab { Mesh& m; vec3 o, u, n; float half, H; uint32_t seed;
    // one vein: ribbons twice as wide as the vein, the shader (almaBreccia) draws its ragged edges, gaps and second strands
    void add(std::vector<vec2> p, float w, bool green, float st, Rng& g) {
        std::vector<vec2> q; for (size_t i = 0; i + 1 < p.size(); i++) { vec2 a = p[i ? i - 1 : 0], b = p[i], c = p[i + 1], d = p[std::min(i + 2, p.size() - 1)]; int n = std::max(1, int(length(c - b) / st + .5f)); for (int k = 0; k < n; k++) { float t = float(k) / n; q.push_back((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * (t * t) + (b * 3 - a - c * 3 + d) * (t * t * t)) * .5f); } } q.push_back(p.back());
        for (size_t i = 1; i + 1 < q.size(); i++) { vec2 d = normalize(q[i + 1] - q[i - 1]); q[i] = q[i] + vec2{-d.y, d.x} * (g.gauss() * std::min(.0022f, st * .10f)); }
        float s = g.range(0, 40), l = float(seed++ % 211) * 2.e-6f + .0004f; uint32_t v0 = uint32_t(m.v.size()); const size_t nq = q.size();
        for (size_t i = 0; i < nq; i++) { vec2 d = normalize(q[std::min(i + 1, nq - 1)] - q[i ? i - 1 : 0]), c{-d.y, d.x}; if (i) s += length(q[i] - q[i - 1]); float k = std::min(1.f, .35f + .5f * std::min(float(i), float(nq - 1 - i))), hw = w * .5f * k; for (int e = -1; e <= 1; e += 2) { float y = 2.f * hw * e; vec2 r = q[i] + c * y; r = {clampf(r.x, -half, half), clampf(r.y, .0005f, H - .009f)}; vec3 P = o + u * r.x + vec3{0, 0, r.y} + n * l; Vtx v{}; v.p = P; v.n = packN(n); v.u = s; v.v = y; v.c[0] = v.c[1] = v.c[2] = 150; v.mat = M_ALMASTONE; v.ex[0] = green ? 48 : 32; v.ex[1] = uint8_t(std::min(254.f, hw / .05f * 255 + .5f)); v.ex[2] = 235; m.v.push_back(v); } }
        for (uint32_t i = 0; i + 1 < nq; i++) { uint32_t a = v0 + 2 * i; for (uint32_t k : {a, a + 2, a + 3, a, a + 3, a + 1}) m.i.push_back(k); } for (size_t k = m.i.size() - 6 * (nq - 1); k + 2 < m.i.size(); k += 3) { vec3 a = m.v[m.i[k]].p, b = m.v[m.i[k + 1]].p, c = m.v[m.i[k + 2]].p; if (dot(cross(b - a, c - a), n) < 0) std::swap(m.i[k + 1], m.i[k + 2]); }
    }
};
void pedestal(Proto& p) {
    for (int l = 0; l < p.nlod; l++) {
        Mesh& m = p.lod[l]; for (auto& v : m.v) if (v.mat == M_GRANITE || v.mat == M_MARBLE) { const bool slab = v.mat == M_MARBLE; Tint t = slab ? Tint{78, 66, 68} : Tint{146, 141, 140}; if (slab && v.ex[1] == 254) v.ex[0] = 64; else v.ex[0] = l == 2 && slab ? 16 : 0; v.ex[1] = 0; v.mat = M_ALMASTONE; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.ex[2] = uint8_t(120 + v.ex[2] * 135 / 255); }
        if (l == 2) continue; const float X = .9076f, y0 = -.8157f, y1 = 1.0576f, z = 1.2749f, H = .3147f, ym = (y0 + y1) / 2, Y = (y1 - y0) / 2; Rng g(41);
        Slab f[4] = {{m, {0, y0, z}, {1, 0, 0}, {0, -1, 0}, X, H, 1}, {m, {X, ym, z}, {0, 1, 0}, {1, 0, 0}, Y, H, 1}, {m, {0, y1, z}, {-1, 0, 0}, {0, 1, 0}, X, H, 1}, {m, {-X, ym, z}, {0, -1, 0}, {-1, 0, 0}, Y, H, 1}};
        for (int k = 0; k < 4; k++) {
            for (auto& e : VEINS) { if (l == 1 && e.w < 50) continue; std::vector<vec2> q; for (size_t i = 0; i + 1 < e.p.size(); i += 2) { float x = e.p[i] * .001f * f[k].half / X, h = e.p[i + 1] * .001f; if (k == 1) x = -x; if (k == 2) { h = H - h; } if (k == 3) { x = -x; h = H - h; } q.push_back({x, h}); } f[k].add(q, e.w * .0001f, e.green, l ? .05f : .017f, g); }
            for (int i = 0; i < (l ? 0 : 100); i++) { vec2 c{g.range(-f[k].half, f[k].half), g.range(0, H)}; float a = (g.f() < .5f ? 1 : -1) * g.range(.2f, 1.2f), L = g.range(.05f, .16f); vec2 d{std::cos(a) * L, std::sin(a) * L}, e{-d.y, d.x}; f[k].add({c - d, c - d * .3f + e * (.25f * g.gauss()), c + d * .35f + e * (.25f * g.gauss()), c + d}, g.range(.0009f, .0026f), false, .022f, g); }
        }
    }
}
void build(World& w) {
    stretched(w, "stone_bench", "st_slabbench", {1.227f, 1.03f, 1.03f});
    { MeshBuilder m; m.tint = {236, 226, 208}; m.lathe({{.26f, 0}, {.27f, .03f}, {.265f, .05f}, {.345f, .47f}, {.36f, .475f}, {.365f, .50f}, {.352f, .515f}, {.372f, .60f}, {.40f, .605f}, {.42f, .625f}, {.42f, .655f}, {.40f, .672f}, {.365f, .67f}, {.34f, .60f}}, 28, {0, 0, 0}, M_LIMESTONE);
      for (auto& v : m.v) { float a = std::atan2(v.p.y, v.p.x); if (v.p.z > .59f) v.p.z += .008f * std::sin(a * 11); } m.tint = {60, 52, 44}; m.lathe({{.36f, .61f}, {.02f, .63f}}, 20, {0, 0, 0}, M_LITTER);
      size_t v0 = m.v.size(); m.tint = {86, 98, 70}; m.sphere({0, 0, .84f}, {.40f, .40f, .37f}, 20, M_HEDGE, -.6f); for (size_t i = v0; i < m.v.size(); i++) { auto& p = m.v[i].p; float n = 1 + .035f * std::sin(p.x * 23 + 1.3f) * std::sin(p.y * 19) * std::sin(p.z * 21); p.x *= n; p.y *= n; } addProto(w, "st_tub", m, 180, true); }
    lionCourt(w);
    if (w.proto("great_pan") >= 0) w.put("great_pan", {-55.0f, -30.35f, w.groundZ(-55.0f, -30.35f)}, -PI / 2);      // Barnard's Great God Pan west of Low, looking towards Lewisohn: base 2.9 x 1.15 m and knee 1.95 m high in the 2017 lidar
    { const float g = w.groundZ(-58.6f, -30.3f); slab(w, {-58.65f, -32.9f, g - .1f}, {-58.3f, -27.7f, g + .03f}, M_SETT, {200, 190, 176}); }      // rim of cobbles along the gravel
    if (w.proto("marteleur") >= 0) w.put("marteleur", {45.21f, 152.99f, 46.68f}, -PI / 2);      // Meunier's hammerman on the lawn before the computer science floor
}
}  // namespace
void almaPedestal(World& w) { int k = w.proto("alma_mater"); if (k >= 0) pedestal(w.protos[size_t(k)]); }
static Own reg({}, build, 2);
