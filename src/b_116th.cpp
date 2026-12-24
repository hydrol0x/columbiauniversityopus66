// The narrow house of the years about 2000 between the apartment houses on the south side of 116th Street (BIN 1089760): a front of red panels with one tall window to a floor, a slot of glass
// beside it, and a set-back glazed lantern over the roofs. After the photograph of 116th Street from Morningside Drive (Commons); heights from the city's model, back and sides guessed.
#include "frontkit.h"
#include "blocks.h"
using namespace fk;
namespace {
const Tint RED{176, 112, 96}, SEAM{120, 66, 56}, CON{204, 202, 196}, MET{128, 134, 138}, DK{52, 56, 60}; const Mat PM = M_CONCRETE;
void lantern(Front& F, float z0, float z1, float x0, float x1) {      // glass in broad panes under thin metal shelves
    const int n = std::max(1, int((x1 - x0) / 1.25f + .5f)), m = std::max(1, int((z1 - z0) / 1.45f + .5f)); const float a = (x1 - x0) / n, h = (z1 - z0) / m; F.box(x0, x1, .02f, .08f, z0, z1, M_DARK, DK); for (int j = 0; j < m; j++) { for (int i = 0; i < n; i++) F.put("win_fixed", x0 + a * (i + .5f), -.02f, z0 + h * (j + .5f), a / 2, h / 2, MET); F.box(x0 - .04f, x1 + .04f, -.16f, 0, z0 + h * (j + 1) - .04f, z0 + h * (j + 1) + .03f, M_PAINT, {168, 174, 176}); }
}
void build(World& w) {
    Count cn(w, "116th infill"); Building* b = hero(w, 1089760); if (!b) return; b->hero = true; blockParts(w); MeshBuilder& m = w.st; const float D = .6f;
    for (auto& s : b->surf) if (s.t == 'R') { auto p = s.p; for (auto& q : p) q.z -= D; m.frame({0, 0, 0}); m.tint = {150, 148, 142}; m.poly(p, M_CITYROOF); } m.tint = {}; roofKit(w, *b, D, 40);
    for (auto& q : facesDown(*b, D)) { Front F(w, q); const float L = F.len(); const int s = sideOf(q.f); const vec3 c = F.at(L / 2, 0, 0);
        if (s == 2 && c.y > -121) { const float x = F.f.o.x; auto U = [&](float v) { return x - (239.5f - v); };      // the front; v from its eastern edge
            if (L < 2) { F.wall(0, L, q.z0, q.z1, {}, PM, RED, 0); continue; } const float g = F.ground(L / 2); std::vector<Op> o; for (int k = 0; k < 5; k++) o.push_back({U(3.35f), 1.72f, 64.4f - 3.9f * k - 2.55f, 64.4f - 3.9f * k}); o.push_back({U(3.35f), 1.72f, g + .25f, 45.3f}); const float a = U(5.75f), e = std::min(L, U(6.5f)); o.push_back({(a + e) / 2, (e - a) / 2, g + 3.2f, 64.4f}); o.push_back({(a + e) / 2, (e - a) / 2, g + .02f, g + 2.6f});
            F.wall(0, L, q.z0, q.z1, o, PM, RED, .22f); for (int k = 0; k < 6; k++) { F.win("win_fixed2", o[size_t(k)], .16f, DK); } for (int k = 0; k < 11; k++) { const float h = (64.4f - g - 3.2f) / 11; F.put("win_fixed", o[6].x, .14f, g + 3.2f + h * (k + .5f), o[6].hw, h / 2, MET); } F.put("win_fixed", o[7].x, .16f, g + 1.3f, o[7].hw, 1.28f, DK);
            for (int k = 0; k < 6; k++) { const float z = 65.35f - 3.9f * k; F.box(0, a, -.004f, .01f, z, z + .03f, M_PAINT, SEAM, 8 | 48); if (k < 5) F.box(U(1.60f), U(1.62f), -.004f, .01f, z - 3.9f, z, M_PAINT, SEAM, 8 | 48); } F.box(a - .10f, a + .02f, -.30f, .02f, g + 2.8f, q.z1 + .1f, M_PAINT, MET); F.box(a - .6f, L, -1.1f, .02f, g + 2.75f, g + 2.9f, M_PAINT, MET); F.box(-.02f, L + .02f, -.04f, .30f, q.z1 - .02f, q.z1 + .10f, M_PAINT, MET, 0); F.aged({}, q.z1, .3f, {120, 90, 80}); }
        else if (s == 2 && c.y < -124 && c.y > -126) { F.wall(0, L, q.z0, q.z1, {}, PM, CON, 0); lantern(F, q.z0 + .8f, q.z1 - .7f, .15f, L - .15f); }
        else { std::vector<Op> o; const bool lit = (s == 0 && q.z1 > 70 && L > 5) || (s == 1 && q.z1 < 60 && L > 5); if (lit) for (float z = q.z1 - 1.0f; z - 1.9f > std::max(q.z0, 42.f); z -= 3.5f) for (int k = 0; k < int(L / 2.4f); k++) o.push_back({L * (k + .5f) / int(L / 2.4f), .72f, z - 1.8f, z}); F.wall(0, L, q.z0, q.z1, o, PM, CON, .14f); for (auto& a : o) F.win("win_fixed2", a, .1f, DK); if (q.z1 > 70 && L > 6 && s == 1) lantern(F, 66.4f, q.z1 - .7f, L - 5.2f, L - .1f); F.aged(o, q.z1, .45f, {140, 136, 128}); }
        F.in(); m.tint = CON; if (L > 1) m.quad({L, .25f, q.z1 - D - .1f}, {0, .25f, q.z1 - D - .1f}, {0, .25f, q.z1}, {L, .25f, q.z1}, PM); F.out(); }
}
Own reg({1089760}, build);
}
