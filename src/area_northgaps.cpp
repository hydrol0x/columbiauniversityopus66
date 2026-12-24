// Ground and walls that close what stood open between the houses, walks and terraces north of 122nd Street: strips at the foot of the shelter of 1912, the plaza beside the pedestals of Grant's
// Tomb, the court of International House, the cheeks of Sakura Park's stairs, a terrace wall of Morningside Gardens, backs behind narrow slits.
#include "campus.h"
#include <functional>
bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
void riversideAdd(World& w, const char* name, const std::vector<SurfTri>& t);
namespace {
const float BOX[][4] = {{-442.5f, 437.5f, -427.5f, 463.5f}, {-270.f, 530.6f, -248.2f, 539.f}, {-73.f, 402.f, -57.f, 412.5f}, {-291.2f, 391.9f, -262.f, 396.6f}, {-257.7f, 391.9f, -252.9f, 396.6f}, {238.2f, 424.f, 250.f, 446.f}};      // here no plates of floors.txt lie
// lays the bare parts of a box: heights run from rim to rim, the nearest counting most; ground outside lo to hi belongs to another storey
void fill(World& w, const char* name, vec4 b, const std::function<bool(vec2)>& in, float lo = -1e6f, float hi = 1e6f) {
    const float S = .35f; const int W = int((b.z - b.x) / S) + 1, H = int((b.w - b.y) / S) + 1; auto at = [&](int i, int j) { return vec2{b.x + i * S, b.y + j * S}; };
    std::vector<float> z(size_t(W) * H); std::vector<uint8_t> has(z.size(), 0); for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { const vec2 p = at(i, j); float g; if (groundAt(w, p.x, p.y, g)) { z[size_t(j) * W + i] = g; has[size_t(j) * W + i] = g < lo || g > hi ? 2 : 1; } }
    std::vector<float> q = z; for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { if (has[size_t(j) * W + i] == 2) continue; if (has[size_t(j) * W + i]) { q[size_t(j) * W + i] -= .012f; continue; } double s = 0, n = 0; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (has[size_t(y) * W + x] == 1) { const double d = (x - i) * (x - i) + (y - j) * (y - j), k = 1 / (d * d); s += k * z[size_t(y) * W + x]; n += k; } q[size_t(j) * W + i] = n > 0 ? float(s / n) : -1e9f; }
    std::vector<SurfTri> v; for (int j = 0; j + 1 < H; j++) for (int i = 0; i + 1 < W; i++) { const size_t k = size_t(j) * W + i; if ((has[k] && has[k + 1] && has[k + W] && has[k + W + 1]) || has[k] == 2 || has[k + 1] == 2 || has[k + W] == 2 || has[k + W + 1] == 2 || !in(at(i, j) + vec2{S / 2, S / 2})) continue; const vec2 a = at(i, j), c = at(i + 1, j + 1); const vec3 A{a.x, a.y, q[k]}, B{c.x, a.y, q[k + 1]}, C{c.x, c.y, q[k + W + 1]}, D{a.x, c.y, q[k + W]}; if (std::min({A.z, B.z, C.z, D.z}) < -1e8f) continue; v.push_back({A, B, C}); v.push_back({A, C, D}); }
    fprintf(stderr, "north gaps: %s, %zu triangles\n", name, v.size()); if (!strncmp(name, "rp_", 3)) riversideAdd(w, name, v); else for (auto& t : v) w.ground[name].push_back(t);
}
void faces(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); auto face = [&](vec2 a, vec2 b, float z0, float za, float zb, Tint t, Mat k) { m.tint = t; m.quad({a.x, a.y, z0}, {b.x, b.y, z0}, {b.x, b.y, zb}, {a.x, a.y, za}, k); };
    for (float y = 424; y < 446; y += 1) {      // the brink of the bank in Morningside Gardens: where the ground jumps between x 238.1 and 239.4
        auto jump = [&](float v, float& lo, float& hi, float& x) { float a = 238.1f, b = 239.4f; if (!groundAt(w, a, v, lo) || !groundAt(w, b, v, hi) || hi - lo < .15f) return false; const float mid = (lo + hi) / 2; for (int k = 0; k < 9; k++) { const float c = (a + b) / 2; float g; (groundAt(w, c, v, g) && g > mid ? b : a) = c; } x = b; return true; };
        float l0, h0, x0, l1, h1, x1; if (jump(y, l0, h0, x0) && jump(y + 1, l1, h1, x1)) face({x0, y}, {x1, y + 1}, std::min(l0, l1) - .6f, h0 + .03f, h1 + .03f, {168, 162, 152}, M_CONCRETE); }
    for (float x : {-258.005f, -261.645f}) for (int k = 0; k < 22; k++) { const float d = 6.15f / 22, y = 394.3f + d * k, z = 35.42f + 3.38f / 22 * (k + 1) - .004f; face({x, y}, {x, y + d}, 34.3f, z, z, {176, 172, 164}, M_GRANITE); }      // the sides of the south-east stairs
    face({-384.80f, 829.7f}, {-384.80f, 831.9f}, 25.f, 30.f, 30.f, {150, 146, 136}, M_LIMESTONE);      // between the relief wall and the abutment
    face({-387.6f, 910.2f}, {-384.9f, 907.7f}, 1.f, 11.f, 11.f, {120, 112, 100}, M_LIMESTONE);      // a slit at the foot of 560 Riverside Drive
    { const vec2 a{-247.5f, 904.63f}, b{-271.f, 918.45f}, i{-.507f, -.862f}; const vec2 p = a + i * .75f, q = b + i * .75f; face(p, q, 3.4f, 9.f, 9.f, {46, 46, 44}, M_CONCRETE); const vec2 o = i * -.55f; m.quad({a.x + o.x, a.y + o.y, 7.42f}, {b.x + o.x, b.y + o.y, 6.80f}, {q.x, q.y, 6.80f}, {p.x, p.y, 7.42f}, M_CONCRETE); }      // behind the shop fronts of Prentis Hall
    face({-67.45f, 406.6f}, {-67.45f, 411.2f}, 28.f, 30.75f, 30.45f, {150, 146, 138}, M_CONCRETE);      // the edge of a light court by the Vandewater
    // International House: the court ends over the narrow stairs in a wall with a parapet
    m.tint = {226, 220, 206}; m.box({-268.9f, 532.72f, 27.5f}, {-259.02f, 533.04f, 38.62f}, M_LIMESTONE, 16); m.box({-268.95f, 532.66f, 38.62f}, {-259.02f, 533.10f, 38.80f}, M_LIMESTONE);
    m.tint = {};
}
Own reg({}, faces, 0);
}
bool ownFloor(float x0, float y0, float x1, float y1) { const float x = (x0 + x1) / 2, y = (y0 + y1) / 2; for (auto& b : BOX) if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) return true; return false; }
void northGaps(World& w) {      // called by loadWorld when the other ground lies
    const vec2 c{-435.22f, 450.88f}, X{std::cos(1.4537f), std::sin(1.4537f)}, Y{-X.y, X.x}; auto l = [&](vec2 p) { const vec2 d = p - c; return vec2{d.x * X.x + d.y * X.y, d.x * Y.x + d.y * Y.y}; }; const vec4 box{-442.4f, 437.6f, -427.6f, 463.4f};
    fill(w, "rp_hex", box, [&](vec2 p) { return l(p).y < -4.0f; }); fill(w, "rp_grass", box, [&](vec2 p) { const vec2 q = l(p); return q.y >= -4.0f && (std::fabs(q.x) > 9.6f || q.y > 4.0f); });
    fill(w, "rp_granite", {-362.4f, 446.2f, -358.3f, 452.f}, [](vec2) { return true; }, 42, 44); fill(w, "brick", {-269.9f, 532.8f, -258.6f, 536.f}, [](vec2) { return true; }); fill(w, "yard", {-250.1f, 530.4f, -248.1f, 535.3f}, [](vec2) { return true; }, 26, 30); fill(w, "yard", {-72.9f, 402.1f, -57.1f, 412.4f}, [](vec2) { return true; });
}
