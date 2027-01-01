// The row of large waste containers at the kerb of 114th Street before the Scrymser Pavilion (Commons, Morningside_Heights_May_2026_45): grey plastic body that widens upwards, a darker band with the word on it,
// a domed lid, a white bar down the front, lugs at the sides for the lifting arm. Their number and order are those of the photograph, their size is judged by the windows behind them.
#include "kit_p4_cath.h"
#include <map>
#include "lettering.h"
#include "signkit.h"
namespace {
const Mat PL = M_PAINT;
void container(MeshBuilder& b, int l) {      // front to -y, origin on the ground in the middle
    const Tint BODY{92, 96, 102}, LID{84, 88, 94}, BAND{44, 46, 50}, STR{214, 216, 214}; const float H0 = .10f, H1 = 1.00f;
    auto ringAt = [&](float hx, float hy, float r, float z) { std::vector<vec3> p; const int n = l == 0 ? 8 : l == 1 ? 3 : 1; for (int c = 0; c < 4; c++) { const float sx = c == 0 || c == 3 ? 1.f : -1.f, sy = c < 2 ? 1.f : -1.f; for (int k = 0; k < n; k++) { const float a = c * PI / 2 + (n > 1 ? PI / 2 * k / (n - 1) : PI / 4); p.push_back({sx * (hx - r) + r * std::cos(a), sy * (hy - r) + r * std::sin(a), z}); } } return p; };
    auto skin = [&](const std::vector<vec3>& a, const std::vector<vec3>& c) { for (size_t k = 0; k < a.size(); k++) { const size_t e = (k + 1) % a.size(); b.quad(a[k], a[e], c[e], c[k], PL); } };
    auto lidOf = [&](const std::vector<vec3>& a, bool up) { for (size_t k = 1; k + 1 < a.size(); k++) if (up) b.tri(a[0], a[k], a[k + 1], PL); else b.tri(a[0], a[k + 1], a[k], PL); };
    const size_t v0 = b.v.size(); b.tint = BODY; skin(ringAt(.52f, .42f, .10f, H0), ringAt(.535f, .43f, .10f, H0 + .06f)); lidOf(ringAt(.52f, .42f, .10f, H0), false); skin(ringAt(.535f, .43f, .10f, H0 + .06f), ringAt(.60f, .50f, .11f, H1 - .13f)); skin(ringAt(.60f, .50f, .11f, H1 - .13f), ringAt(.62f, .52f, .11f, H1 - .13f));
    b.tint = BAND; skin(ringAt(.62f, .52f, .11f, H1 - .13f), ringAt(.625f, .525f, .11f, H1)); b.tint = LID; skin(ringAt(.625f, .525f, .11f, H1), ringAt(.665f, .57f, .12f, H1 + .005f)); skin(ringAt(.665f, .57f, .12f, H1 + .005f), ringAt(.665f, .57f, .12f, H1 + .055f));
    { const int n = l == 0 ? 20 : l == 1 ? 7 : 3; auto P = ringAt(.665f, .57f, .12f, H1 + .055f); for (int k = 1; k <= n; k++) { const float t = float(k) / n, s = std::pow(t, 1.9f); auto Q = ringAt(.665f - .15f * s, mixf(.57f, .16f, s), .12f, H1 + .055f + .37f * (1 - std::pow(std::max(0.f, 1 - t), 1.8f))); skin(P, Q); P = Q; } lidOf(P, true); }
    // the shell is one piece: its normals are shared where faces meet softly
    { std::map<std::array<int, 3>, std::vector<size_t>> at; for (size_t k = v0; k < b.v.size(); k++) at[{int(std::lround(b.v[k].p.x * 2000)), int(std::lround(b.v[k].p.y * 2000)), int(std::lround(b.v[k].p.z * 2000))}].push_back(k); std::vector<vec3> N(b.v.size() - v0); for (auto& [p, I] : at) for (size_t i : I) { const vec3 n = unpackN(b.v[i].n); vec3 s{0, 0, 0}; for (size_t j : I) if (const vec3 m = unpackN(b.v[j].n); dot(m, n) > .72f) s += m; N[i - v0] = normalize(s); } for (size_t k = v0; k < b.v.size(); k++) b.v[k].n = packN(N[k - v0]); }
    if (l < 2) {      // ribs of the body, the stepped field in its front, the bar, the lugs, the wheels
        b.tint = {82, 86, 92}; for (float e : {-1.f, 1.f}) { b.quad({e * .43f - .035f, -.452f, .20f}, {e * .43f + .035f, -.452f, .20f}, {e * .47f + .035f, -.510f, .84f}, {e * .47f - .035f, -.510f, .84f}, PL); b.box({e * .645f - .035f, -.16f, .74f}, {e * .645f + .035f, .16f, .98f}, PL); b.cyl({e * .62f, 0, .80f}, {e * .73f, 0, .80f}, .045f, .045f, l ? 6 : 12, M_ALU); b.box({e * .60f - .02f, -.38f, .30f}, {e * .60f + .008f, -.30f, .86f}, PL); b.box({e * .60f - .02f, .30f, .30f}, {e * .60f + .008f, .38f, .86f}, PL); }
        rbox(b, {-.30f, -.535f, .70f}, {.30f, -.44f, .80f}, .012f, PL, l); b.tint = STR; b.quad({-.016f, -.462f, .22f}, {.016f, -.462f, .22f}, {.016f, -.499f, .66f}, {-.016f, -.499f, .66f}, PL); b.tint = {24, 24, 26}; for (float x : {-.44f, .44f}) for (float y : {-.30f, .30f}) b.cyl({x - .03f, y, .075f}, {x + .03f, y, .075f}, .075f, .075f, l ? 7 : 14, M_PAINT);
        if (!l) { b.tint = {}; Type t; t.face = T_HELV; t.lod = 0; t.ink = {226, 228, 226}; t.cap = .034f; type(b, ahead(0, -.527f, H1 - .085f), "TRASH", t); b.tint = STR; for (float e : {-1.f, 1.f}) for (int k = 0; k < 2; k++) { const float x = e * (.30f + .05f * k); b.quad({x - .016f, -.527f, H1 - .088f}, {x + .016f, -.527f, H1 - .088f}, {x + .016f, -.527f, H1 - .050f}, {x - .016f, -.527f, H1 - .050f}, PL); } } }
    b.tint = {};
}
void build(World& w) {
    // three of the five differ: number and label in other places, a scraped corner, a lid that does not shut on a bag
    for (int v = 0; v < 3; v++) signProto(w, "p4_container" + std::to_string(v), {9, 34, 160}, [v](MeshBuilder& b, int l) { container(b, l); if (l > 1) return; b.tint = {58, 60, 64}; b.tube({{-.30f, -.585f, 1.03f}, {-.30f, -.635f, 1.04f}, {.30f, -.635f, 1.04f}, {.30f, -.585f, 1.03f}}, .013f, l ? 4 : 8, PL);      // the bar one lifts the lid by
        auto front = [&](float x, float z, float hw, float hh, Tint t, float d) { const float k = (z - .20f) / .64f, y = -.452f - .058f * k - d; b.tint = t; b.quad({x - hw, y + .091f * hh, z - hh}, {x + hw, y + .091f * hh, z - hh}, {x + hw, y - .091f * hh, z + hh}, {x - hw, y - .091f * hh, z + hh}, PL); };
        const float lx = v == 0 ? -.24f : v == 1 ? .22f : -.18f, lz = v == 1 ? .56f : .42f; front(lx, lz, .075f, .050f, {214, 206, 178}, .012f); front(lx, lz + .022f, .062f, .012f, {150, 40, 34}, .0135f); for (int k = 0; k < 3; k++) front(lx - .004f * k, lz - .004f - .013f * k, .058f - .006f * k, .0026f, {60, 60, 62}, .0135f);
        for (int k = 0; k < 9; k++) { const float x = -.42f + .84f * hashf(k, v * 7 + 1), z = .17f + .16f * hashf(k * 3, v + 2) * hashf(k, 5), q = .7f + .5f * hashf(k, v); front(x, z, .02f + .05f * hashf(k, 8), .010f + .03f * hashf(k, 9), {uint8_t(74 * q), uint8_t(72 * q), uint8_t(68 * q)}, .011f + .0002f * k); }
        if (!l) { b.tint = {}; Type t; t.face = T_HELV; t.lod = 0; t.m = M_PAINT; t.ink = {206, 208, 204}; t.cap = .075f; const char* N[3] = {"07", "12", "03"}; type(b, ahead(v == 1 ? -.24f : .25f, -.528f, .60f), N[v], t); }
        // the side towards the pavement: hinges of the lid, a sheet with print, the same number, scrapes
        auto back = [&](float x, float z, float hw, float hh, Tint t, float d) { const float k = (z - .20f) / .64f, y = .452f + .058f * k + d; b.tint = t; b.quad({x + hw, y - .091f * hh, z - hh}, {x - hw, y - .091f * hh, z - hh}, {x - hw, y + .091f * hh, z + hh}, {x + hw, y + .091f * hh, z + hh}, PL); };
        b.tint = {52, 54, 58}; for (float x : {-.40f, .40f}) { b.box({x - .045f, .50f, .93f}, {x + .045f, .60f, 1.05f}, PL); b.cyl({x - .06f, .60f, 1.05f}, {x + .06f, .60f, 1.05f}, .018f, .018f, l ? 5 : 10, M_ALU); }
        const float bx = v == 0 ? .20f : v == 1 ? -.24f : .02f; back(bx, .58f, .11f, .075f, {204, 200, 188}, .012f); back(bx, .625f, .095f, .016f, v == 2 ? Tint{34, 96, 62} : Tint{34, 62, 116}, .0135f); for (int k = 0; k < 4; k++) back(bx + .006f * k, .592f - .018f * k, .085f - .009f * k, .0032f, {70, 70, 72}, .0135f);
        for (int k = 0; k < 14; k++) { const float x = -.44f + .88f * hashf(k + 3, v * 5 + 2), z = .16f + .62f * hashf(k * 5, v + 7) * hashf(k, 15), q = .75f + .45f * hashf(k, v + 20); back(x, z, .012f + .06f * hashf(k, 18), .005f + .016f * hashf(k, 19), k % 3 ? Tint{uint8_t(72 * q), uint8_t(70 * q), uint8_t(66 * q)} : Tint{uint8_t(132 * q), uint8_t(134 * q), uint8_t(134 * q)}, .011f + .0002f * k); }
        if (v == 1) { b.tint = {24, 24, 26}; b.sphere({.20f, -.50f, 1.06f}, {.17f, .11f, .075f}, l ? 6 : 12, M_PLASTIC); b.sphere({.02f, -.52f, 1.04f}, {.12f, .08f, .05f}, l ? 6 : 10, M_PLASTIC); } b.tint = {}; }, true, true);
    static const vec4 Q[] = {{293.0f, .06f, .10f, .90f}, {295.4f, -.10f, -.05f, 1.f}, {297.05f, .04f, .02f, 1.10f}, {298.75f, .12f, .19f, .95f}, {300.65f, -.02f, -.09f, .86f}}; int nr = 0;
    for (vec4 q : Q) { float y = -276.f; while (y < -266 && w.streetZ(q.x, y + .05f) > w.streetZ(q.x, y) - .06f) y += .05f; y -= .88f + q.y; w.put("p4_container" + std::to_string(nr++ % 3), {q.x, y, w.groundZ(q.x, y)}, PI + q.z, 0, 0, {uint8_t(255 * q.w > 255 ? 255 : 255 * q.w), uint8_t(255 * q.w > 255 ? 255 : 255 * q.w), uint8_t(255 * q.w > 255 ? 255 : 255 * q.w)}); }
}
}
static Own reg({}, build, 2);
