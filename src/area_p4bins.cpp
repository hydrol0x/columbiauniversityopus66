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
    { const int n = l == 0 ? 20 : l == 1 ? 7 : 3; auto P = ringAt(.665f, .57f, .12f, H1 + .055f); for (int k = 1; k <= n; k++) { const float t = float(k) / n, s = std::pow(t, 1.9f); auto Q = ringAt(.665f - .15f * s, mixf(.57f, .16f, s), .12f, H1 + .055f + .37f * (1 - std::pow(1 - t, 1.8f))); skin(P, Q); P = Q; } lidOf(P, true); }
    // the shell is one piece: its normals are shared where faces meet softly
    { std::map<std::array<int, 3>, std::vector<size_t>> at; for (size_t k = v0; k < b.v.size(); k++) at[{int(std::lround(b.v[k].p.x * 2000)), int(std::lround(b.v[k].p.y * 2000)), int(std::lround(b.v[k].p.z * 2000))}].push_back(k); std::vector<vec3> N(b.v.size() - v0); for (auto& [p, I] : at) for (size_t i : I) { const vec3 n = unpackN(b.v[i].n); vec3 s{0, 0, 0}; for (size_t j : I) if (const vec3 m = unpackN(b.v[j].n); dot(m, n) > .72f) s += m; N[i - v0] = normalize(s); } for (size_t k = v0; k < b.v.size(); k++) b.v[k].n = packN(N[k - v0]); }
    if (l < 2) {      // ribs of the body, the stepped field in its front, the bar, the lugs, the wheels
        b.tint = {82, 86, 92}; for (float e : {-1.f, 1.f}) { b.quad({e * .43f - .035f, -.452f, .20f}, {e * .43f + .035f, -.452f, .20f}, {e * .47f + .035f, -.510f, .84f}, {e * .47f - .035f, -.510f, .84f}, PL); b.box({e * .645f - .035f, -.16f, .74f}, {e * .645f + .035f, .16f, .98f}, PL); b.cyl({e * .62f, 0, .80f}, {e * .73f, 0, .80f}, .045f, .045f, l ? 6 : 12, M_ALU); b.box({e * .60f - .02f, -.38f, .30f}, {e * .60f + .008f, -.30f, .86f}, PL); b.box({e * .60f - .02f, .30f, .30f}, {e * .60f + .008f, .38f, .86f}, PL); }
        rbox(b, {-.30f, -.535f, .70f}, {.30f, -.44f, .80f}, .012f, PL, l); b.tint = STR; b.quad({-.016f, -.462f, .22f}, {.016f, -.462f, .22f}, {.016f, -.499f, .66f}, {-.016f, -.499f, .66f}, PL); b.tint = {24, 24, 26}; for (float x : {-.44f, .44f}) for (float y : {-.30f, .30f}) b.cyl({x - .03f, y, .075f}, {x + .03f, y, .075f}, .075f, .075f, l ? 7 : 14, M_PAINT);
        if (!l) { b.tint = {}; Type t; t.face = T_HELV; t.lod = 0; t.ink = {226, 228, 226}; t.cap = .034f; type(b, ahead(0, -.527f, H1 - .085f), "TRASH", t); b.tint = STR; for (float e : {-1.f, 1.f}) for (int k = 0; k < 2; k++) { const float x = e * (.30f + .05f * k); b.quad({x - .016f, -.527f, H1 - .088f}, {x + .016f, -.527f, H1 - .088f}, {x + .016f, -.527f, H1 - .050f}, {x - .016f, -.527f, H1 - .050f}, PL); } } }
    b.tint = {};
}
void build(World& w) {
    signProto(w, "p4_container", {9, 34, 160}, container, true, true); static const vec4 Q[] = {{293.1f, .02f, .05f, .96f}, {295.35f, -.03f, -.04f, 1.f}, {297.15f, .0f, .03f, 1.04f}, {298.9f, .05f, .09f, .98f}, {300.5f, .02f, -.05f, .94f}};
    for (vec4 q : Q) { float y = -276.f; while (y < -266 && w.streetZ(q.x, y + .05f) > w.streetZ(q.x, y) - .06f) y += .05f; y -= .88f + q.y; w.put("p4_container", {q.x, y, w.groundZ(q.x, y)}, PI + q.z, 0, 0, {uint8_t(255 * q.w > 255 ? 255 : 255 * q.w), uint8_t(255 * q.w > 255 ? 255 : 255 * q.w), uint8_t(255 * q.w > 255 ? 255 : 255 * q.w)}); }
}
}
static Own reg({}, build, 2);
