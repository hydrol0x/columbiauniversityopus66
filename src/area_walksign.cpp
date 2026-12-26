// Walk signals of the whole map. The models (tools/blender/street_nyc.py) carried one figure each, the one on the mast the walker, the one on a post the hand, so that either stood black while the other should have shown.
// Both get both: a hand and a walking man made of small lamps on the black panel. Which one burns area_traffic.cpp writes into the copy, one at a time in step with the lights (gbuffer.vert: 4 the hand, 5 the walker).
#include "campus.h"
namespace {
struct Seg { vec2 a, b; float r; };
const Seg HAND[] = {{{-.004f, -.075f}, {-.004f, -.020f}, .060f}, {{-.004f, -.128f}, {-.004f, -.09f}, .044f}, {{-.056f, .0f}, {-.066f, .082f}, .0155f}, {{-.021f, .02f}, {-.025f, .122f}, .0160f}, {{.016f, .02f}, {.018f, .120f}, .0160f}, {{.049f, .0f}, {.058f, .090f}, .0150f}, {{.045f, -.070f}, {.104f, -.006f}, .0170f}};
const Seg MAN[] = {{{.004f, .131f}, {.004f, .131f}, .0265f}, {{.0f, .080f}, {-.006f, .004f}, .0270f}, {{.004f, .082f}, {.050f, .036f}, .0125f}, {{.050f, .036f}, {.079f, .050f}, .0110f}, {{-.004f, .080f}, {-.048f, .042f}, .0125f}, {{-.048f, .042f}, {-.058f, .002f}, .0110f}, {{.0f, .0f}, {.036f, -.064f}, .0170f}, {{.036f, -.064f}, {.057f, -.138f}, .0140f}, {{.057f, -.140f}, {.082f, -.134f}, .0100f}, {{-.008f, .0f}, {-.026f, -.070f}, .0170f}, {{-.026f, -.070f}, {-.070f, -.126f}, .0140f}, {{-.070f, -.128f}, {-.054f, -.143f}, .0100f}};
template <size_t N> bool in(const Seg (&S)[N], vec2 p, float grow) { for (auto& s : S) { const vec2 d = s.b - s.a; const float l = dot(d, d), t = l > 0 ? clampf(dot(p - s.a, d) / l, 0, 1) : 0; if (length(p - s.a - d * t) < s.r + grow) return true; } return false; }
void figure(MeshBuilder& b, int l, bool man, vec3 o, float k) {      // o: middle of the panel, front to -y; near by single lamps, farther off cells that close up to the figure
    const float pitch = l == 0 ? .0125f : l == 1 ? .018f : .030f; const int n = int(.17f / pitch); b.tint = man ? Tint{236, 240, 255} : Tint{255, 104, 28}; const size_t v0 = b.v.size();
    for (int i = -n; i <= n; i++) for (int j = -n; j <= n; j++) { const vec2 p{pitch * (i + (l == 0 && (j & 1) ? .5f : 0)), pitch * j}; if (!(man ? in(MAN, p, l == 0 ? -.003f : 0) : in(HAND, p, l == 0 ? -.003f : 0))) continue; const vec3 c = o + vec3{p.x * k, 0, p.y * k};
        if (l) { const float h = pitch * k * .5f; b.quad(c + vec3{-h, 0, -h}, c + vec3{h, 0, -h}, c + vec3{h, 0, h}, c + vec3{-h, 0, h}, M_SIGN); continue; } const float r = pitch * k * .44f; const uint32_t m = uint32_t(b.v.size()); for (int q = 0; q < 6; q++) b.vert(c + vec3{r * std::cos(q * PI / 3), 0, r * std::sin(q * PI / 3)}, {0, -1, 0}, 0, 0, M_SIGN); for (uint32_t q = 1; q < 5; q++) b.i.insert(b.i.end(), {m, m + q, m + q + 1}); }
    for (size_t q = v0; q < b.v.size(); q++) { Vtx& v = b.v[q]; v.mat = M_SIGN; v.ex[0] = man ? 5 : 4; v.ex[1] = v.ex[2] = 255; v.ex[3] = 240; } b.tint = {};
}
void build(World& w) {
    int done = 0; for (const char* name : {"nyc_signal", "sig_ped"}) { const int id = w.proto(name); if (id < 0) continue; Proto& P = w.protos[size_t(id)]; const bool mast = name[0] == 'n';
        for (int l = 0; l < P.nlod; l++) { auto& M = P.lod[l]; std::vector<uint32_t> keep; keep.reserve(M.i.size()); for (size_t k = 0; k + 2 < M.i.size(); k += 3) { const Vtx& v = M.v[M.i[k]]; if (v.mat == M_SIGN && v.ex[3] == 240 && (v.ex[0] == 4 || v.ex[0] == 5)) continue; if (mast) { bool slat = true; for (size_t q = k; q < k + 3; q++) { const vec3 p = M.v[M.i[q]].p; slat = slat && p.y > -.386f && p.y < -.3185f && std::fabs(p.x) < .1895f && p.z > 2.555f && p.z < 2.945f; } if (slat) continue; }      // seven slats 6 cm deep hid the figure from everybody below it
                keep.insert(keep.end(), {M.i[k], M.i[k + 1], M.i[k + 2]}); } M.i.swap(keep);      // the single figure goes
            MeshBuilder b; for (bool man : {false, true}) figure(b, l, man, mast ? vec3{0, -.3195f, 2.75f} : vec3{0, -.4495f, 3.31f}, mast ? 1.02f : 1.12f); const uint32_t v0 = uint32_t(M.v.size()); M.v.insert(M.v.end(), b.v.begin(), b.v.end()); for (uint32_t i : b.i) M.i.push_back(v0 + i); }
        done++; }
    fprintf(stderr, "walk signals: %d models with hand and walker\n", done);
}
}
static Own reg({}, build, 2);
