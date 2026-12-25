// What stands on the roofs west of Broadway and shows over the halls from the lawns: tanks on steel frames, the machinery over 600 West 116th Street, the tank and the
// lift house of the Luxor, the corner turret of the Paterno. Places and heights from the drone films of December 2022 (drone1 at 104, 106, 114, 146 and 286 s, drone2 at 166,
// 174 and 564 s), plan from the state's orthophoto of 2022. The simpler tanks are in the list of area_roofs.cpp.
#include "campus.h"
#include "blocks.h"
namespace {
Tint mul(Tint t, float k) { auto f = [&](float c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }
const Tint STEEL{44, 48, 50}, CEDAR{112, 113, 108}, PLY{158, 136, 104} /* new in 2022, grown grey by September 2025 */, ZINC{186, 194, 198}, TARRED{70, 62, 66};
// a round tank from z0 to z1 with hoops and a flat cone, on beams
void tank(MeshBuilder& m, float x, float y, float z0, float z1, float r, Mat M, Tint t, Mat R, Tint rt, float cone) {
    m.tint = STEEL; for (int k = -2; k <= 2; k++) { const float h = r * .46f * float(k), l = std::sqrt(std::max(.2f, r * r * 1.1f - h * h)); m.box({x - l, y + h - .07f, z0 - .26f}, {x + l, y + h + .07f, z0}, M_PAINT); }
    m.tint = {40, 40, 40}; m.cyl({x, y, z0}, {x, y, z1}, r * .985f, r * .955f, 24, M_PAINT); for (int k = 0; k < 32; k++) { const float a = 2 * PI * k / 32, b = 2 * PI * (k + .93f) / 32, q = r * .97f; m.tint = mul(t, M == M_ALU ? 1 : .84f + .28f * float(k * 7919 % 17) / 16); m.quad({x + r * std::cos(a), y + r * std::sin(a), z0}, {x + r * std::cos(b), y + r * std::sin(b), z0}, {x + q * std::cos(b), y + q * std::sin(b), z1}, {x + q * std::cos(a), y + q * std::sin(a), z1}, M); } m.tint = mul(t, .7f); for (int k = 0; k < 9; k++) { const float z = z0 + .12f + (z1 - z0 - .3f) * std::pow(k / 8.f, 1.25f); m.cyl({x, y, z}, {x, y, z + .024f}, r + .012f, r + .012f, 24, M_IRON, false); }
    m.tint = rt; m.cyl({x, y, z1}, {x, y, z1 + cone}, r + .13f, .05f, 16, R); m.cyl({x, y, z1 - .06f}, {x, y, z1}, r + .10f, r + .13f, 16, R, false); m.tint = STEEL; m.cyl({x, y, z1 + cone - .05f}, {x, y, z1 + cone + .45f}, .05f, .03f, 5, M_IRON);
}
// the frame under it: posts, a ring of beams at the top and halfway, crossed rods on every side
void stand(MeshBuilder& m, float x, float y, float hx, float hy, float z0, float z1) {
    m.tint = STEEL; const vec2 c[4] = {{x - hx, y - hy}, {x + hx, y - hy}, {x + hx, y + hy}, {x - hx, y + hy}}; for (int k = 0; k < 4; k++) { const vec2 a = c[k], b = c[(k + 1) % 4]; m.box({a.x - .11f, a.y - .11f, z0}, {a.x + .11f, a.y + .11f, z1}, M_PAINT, 16);
        for (int j = 0; j < 2; j++) { const float z = j ? z1 : mixf(z0, z1, .38f), h = j ? .17f : .08f; m.box({std::min(a.x, b.x) - .09f, std::min(a.y, b.y) - .09f, z - h}, {std::max(a.x, b.x) + .09f, std::max(a.y, b.y) + .09f, z + h}, M_PAINT); }
        m.cyl({a.x, a.y, z0 + .15f}, {b.x, b.y, z1 - .2f}, .045f, .045f, 5, M_PAINT, false); m.cyl({b.x, b.y, z0 + .15f}, {a.x, a.y, z1 - .2f}, .045f, .045f, 5, M_PAINT, false); }
    for (float e : {-.4f, .4f}) m.box({x - hx, y + hy * e - .08f, z1 - .12f}, {x + hx, y + hy * e + .08f, z1 + .10f}, M_PAINT);
}
// a low hipped cap over a box
void hip(MeshBuilder& m, vec3 lo, vec3 hi, float in, Mat M) { const vec3 p[4] = {{lo.x, lo.y, lo.z}, {hi.x, lo.y, lo.z}, {hi.x, hi.y, lo.z}, {lo.x, hi.y, lo.z}}, q[4] = {{lo.x + in, lo.y + in, hi.z}, {hi.x - in, lo.y + in, hi.z}, {hi.x - in, hi.y - in, hi.z}, {lo.x + in, hi.y - in, hi.z}}; for (int k = 0; k < 4; k++) m.quad(p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k], M); m.quad(q[0], q[1], q[2], q[3], M); }
void turret(World& w) {      // local x along the wall's normal to the north-east, -y out over the street
    auto& m = w.st; const float yaw = 26.5f * PI / 180; m.frame({-278.55f, -82.45f, 0}, yaw); const Tint SL{212, 190, 180}, CU{112, 128, 124}, VG{170, 208, 190}, DK{74, 66, 66};
    struct Ring { float z, s, f; }; const Ring R[] = {{77.2f, 4.5f, 3.4f}, {78.4f, 4.15f, 3.3f}, {80.6f, 3.55f, 3.1f}, {83.4f, 2.98f, 2.8f}, {87.3f, 2.35f, 2.35f}}; auto pt = [&](const Ring& r, int k) { return vec3{k == 0 || k == 3 ? -r.s : r.s, k < 2 ? -r.f : r.s, r.z}; };
    m.tint = SL; for (int i = 0; i < 4; i++) for (int k = 0; k < 4; k++) m.quad(pt(R[i], k), pt(R[i], (k + 1) % 4), pt(R[i + 1], (k + 1) % 4), pt(R[i + 1], k), M_SLATE);
    m.tint = {92, 84, 88}; for (int k = 0; k < 4; k++) for (int j = 1; j < 9; j++) for (int i = 0; i < 4; i++) { const float t = j / 9.f; m.cyl(mix(pt(R[i], k), pt(R[i], (k + 1) % 4), t), mix(pt(R[i + 1], k), pt(R[i + 1], (k + 1) % 4), t), .028f, .028f, 4, M_PAINT, false); }
    m.tint = CU; m.box({-2.48f, -2.48f, 87.2f}, {2.48f, 2.48f, 87.95f}, M_PAINT, 32); hip(m, {-2.55f, -2.55f, 87.95f}, {2.55f, 2.55f, 88.45f}, 1.9f, M_PAINT); m.box({-.45f, -.4f, 88.4f}, {.45f, .4f, 88.75f}, M_PAINT, 16);
    // dark entablature over the pavilion, the dormer of green copper on it
    m.frame({-278.55f, -82.45f, -1.25f}, yaw); m.tint = DK; m.box({-3.3f, -3.75f, 77.9f}, {3.3f, -2.6f, 78.35f}, M_PAINT); m.box({-3.1f, -3.5f, 78.35f}, {3.1f, -2.6f, 79.15f}, M_PAINT); m.box({-3.45f, -3.95f, 78.95f}, {3.45f, -2.6f, 79.2f}, M_PAINT);
    m.frame({-278.82f, -81.91f, -17.09f}, yaw, 1.2f); m.tint = VG; m.box({-1.45f, -3.45f, 79.2f}, {1.45f, -2.6f, 82.5f}, M_PAINT, 16); m.box({-1.9f, -3.5f, 79.2f}, {1.9f, -3.0f, 79.75f}, M_PAINT, 16); for (float s : {-1.f, 1.f}) { m.box({s * 1.2f - .22f, -3.6f, 79.75f}, {s * 1.2f + .22f, -3.4f, 82.3f}, M_PAINT, 48); } m.box({-.85f, -3.55f, 79.95f}, {.85f, -3.4f, 80.1f}, M_PAINT);
    { std::vector<vec3> a, b; for (int e = 0; e < 2; e++) { auto& q = e ? b : a; const float r = e ? .48f : .66f, y = e ? -3.50f : -3.48f; q = {{-r, y, 80.1f}, {r, y, 80.1f}}; for (int k = 0; k <= 10; k++) q.push_back({r * std::cos(PI * k / 10), y, 81.5f + r * std::sin(PI * k / 10)}); } m.tint = {200, 226, 212}; m.poly(a, M_PAINT); m.tint = {40, 62, 54}; m.poly(b, M_PAINT); }
    m.tint = DK; const float g0 = 82.35f, g1 = 84.1f, gw = 2.05f, y0 = -3.95f; m.poly({{-gw, -3.6f, g0}, {gw, -3.6f, g0}, {0, -3.6f, g1}}, M_PAINT); for (float s : {-1.f, 1.f}) { const vec3 A{s * gw, y0, g0}, B{s * gw, -1.2f, g0}, C{0, -1.2f, g1}, D{0, y0, g1}; if (s > 0) m.quad(A, B, C, D, M_PAINT); else m.quad(D, C, B, A, M_PAINT); const vec3 u{0, 0, -.22f}; if (s > 0) { m.quad(A + u, A, D, D + u, M_PAINT); m.quad(D + u, C + u, B + u, A + u, M_PAINT); } else { m.quad(D + u, D, A, A + u, M_PAINT); m.quad(A + u, B + u, C + u, D + u, M_PAINT); } }
    m.frame({0, 0, 0}); m.tint = {150, 150, 150}; m.cyl({-282.0f, -78.4f, 75.6f}, {-282.0f, -78.4f, 86.0f}, .30f, .30f, 12, M_PAINT); m.tint = {224, 224, 220}; m.cyl({-282.0f, -78.4f, 86.0f}, {-282.0f, -78.4f, 88.9f}, .33f, .33f, 12, M_PAINT); m.tint = {};
}
void works(World& w) {
    auto& m = w.st; const size_t t0 = m.i.size(); turret(w);
    // 600 West 116th Street: a cedar tank under a new cone of plywood on a tall frame, its pipes wrapped in bright metal, a tarred tank on the brick lift house among aerials
    stand(m, -182.2f, -140.6f, 2.45f, 2.45f, 79.8f, 84.5f); tank(m, -182.2f, -140.6f, 84.85f, 88.3f, 1.62f, M_PAINT, CEDAR, M_PAINT, PLY, 1.35f); m.tint = {214, 218, 220}; for (float d : {-.5f, .1f, .65f}) m.cyl({-180.3f, -140.6f + d, 80}, {-180.3f, -140.6f + d, d > .5f ? 88.0f : 86.0f}, .11f, .11f, 8, M_ALU); m.cyl({-180.3f, -140.2f, 81.5f}, {-180.3f, -133.6f, 81.9f}, .16f, .16f, 8, M_ALU);
    { const Tint BK{222, 200, 160}; boxW(w, {-182.0f, -134.4f, 79.8f}, {-173.6f, -126.4f, 83.1f}, M_BRICK_BUFF, BK, 16); boxW(w, {-182.1f, -134.5f, 83.1f}, {-173.5f, -126.3f, 83.3f}, M_LIMESTONE, {226, 220, 206}); tank(m, -178.2f, -131.4f, 83.7f, 86.4f, 1.65f, M_PAINT, TARRED, M_PAINT, {58, 62, 66}, .95f); m.tint = {58, 60, 64};
      for (int k = 0; k < 11; k++) { const float a = 2 * PI * (k + .3f) / 11, r = k % 3 ? 3.3f : 2.6f, x = clampf(-177.9f + r * std::cos(a) * 1.15f, -181.7f, -173.9f), y = clampf(-130.4f + r * std::sin(a) * 1.15f, -134.2f, -126.6f), h = 1.7f + .5f * float(k * 7 % 4); m.tint = {92, 96, 100}; m.cyl({x, y, 83.2f}, {x, y, 83.3f + h}, .045f, .045f, 6, M_IRON); m.tint = {226, 228, 228}; const float dx = std::cos(a) * .16f, dy = std::sin(a) * .16f; m.box({x + dx - .14f, y + dy - .14f, 83.3f + h - 1.5f}, {x + dx + .14f, y + dy + .14f, 83.3f + h + .15f}, M_PAINT); if (k % 2) { m.tint = {120, 124, 126}; m.box({x - dx - .15f, y - dy - .12f, 83.5f}, {x - dx + .15f, y - dy + .12f, 84.1f}, M_PAINT); } }
      m.tint = {210, 212, 212}; for (float z : {80.6f, 81.4f}) m.cyl({-173.4f, -133.5f, z}, {-173.4f, -127.2f, z}, .07f, .07f, 6, M_ALU); }
    // Regnor Court beside it: a cedar tank high on its frame, the lift house in rose render behind a red one on a white base
    stand(m, -192.9f, -153.5f, 2.3f, 2.4f, 78.7f, 83.4f); tank(m, -192.9f, -153.5f, 83.75f, 87.1f, 1.72f, M_PAINT, CEDAR, M_PAINT, {46, 50, 52}, 1.25f); boxW(w, {-182.4f, -165.6f, 78.7f}, {-178.1f, -158.8f, 85.9f}, M_CONCRETE, {226, 196, 188}, 16); boxW(w, {-182.5f, -165.7f, 85.9f}, {-178.0f, -158.7f, 86.25f}, M_PAINT, {128, 76, 72}); boxW(w, {-178.3f, -164.2f, 78.7f}, {-173.2f, -155.1f, 82.6f}, M_PAINT, {222, 226, 230}, 16); boxW(w, {-178.3f, -170.8f, 78.7f}, {-173.6f, -164.2f, 82.3f}, M_BRICK_RED, {190, 130, 126}, 16);
    boxW(w, {-178.35f, -163.8f, 82.6f}, {-173.1f, -160.6f, 85.0f}, M_PAINT, {118, 74, 76}, 16); m.tint = {104, 70, 70}; hip(m, {-178.4f, -163.9f, 85.0f}, {-173.0f, -160.5f, 85.75f}, 1.6f, M_PAINT); boxW(w, {-173.22f, -159.4f, 80.2f}, {-173.17f, -158.4f, 81.4f}, M_DARK, {70, 74, 80});
    // the Luxor: a cedar tank on a frame; the lift house beside it with a low hip
    stand(m, -178.5f, -221.6f, 2.1f, 2.1f, 79.1f, 82.7f); tank(m, -178.5f, -221.6f, 83.0f, 86.7f, 1.62f, M_PAINT, CEDAR, M_PAINT, {46, 50, 52}, 1.0f); boxW(w, {-175.8f, -215.6f, 79.1f}, {-172.4f, -212.0f, 85.2f}, M_CONCRETE, {199, 190, 174}, 16); m.tint = {92, 94, 92}; hip(m, {-176.0f, -215.8f, 85.2f}, {-172.2f, -211.8f, 86.1f}, 1.5f, M_PAINT);
    // the Colosseum at the bend of Riverside Drive and the house beside it: two tanks of zinc on frames, one tarred on a rendered base
    stand(m, -297.0f, -135.0f, 2.6f, 2.0f, 73.0f, 75.6f); tank(m, -297.0f, -135.0f, 75.9f, 79.2f, 1.62f, M_ALU, ZINC, M_ALU, mul(ZINC, .92f), 1.0f); boxW(w, {-294.3f, -129.8f, 73}, {-288.8f, -124.6f, 76.3f}, M_CONCRETE, {226, 216, 192}, 16); tank(m, -291.5f, -127.3f, 76.6f, 79.2f, 1.6f, M_PAINT, TARRED, M_PAINT, {60, 64, 66}, .8f); stand(m, -277.5f, -132.4f, 1.9f, 1.9f, 66.3f, 68.7f); tank(m, -277.5f, -132.4f, 69.0f, 72.6f, 1.68f, M_ALU, ZINC, M_ALU, mul(ZINC, .92f), 1.05f);
    // the Paterno's lift house, clad in green boards, a white one beside the turret
    { const Tint GN{66, 142, 122}, WH{214, 220, 226}; boxW(w, {-277.5f, -70.1f, 75.6f}, {-271.8f, -65.8f, 78.55f}, M_PAINT, GN, 16); boxW(w, {-277.6f, -70.2f, 78.55f}, {-271.7f, -65.7f, 78.75f}, M_PAINT, WH); boxW(w, {-279.6f, -66.9f, 75.6f}, {-276.4f, -64.0f, 82.35f}, M_PAINT, GN, 16); boxW(w, {-279.7f, -67.0f, 80.7f}, {-276.3f, -63.9f, 80.85f}, M_PAINT, WH); boxW(w, {-289.4f, -78.4f, 75.6f}, {-286.5f, -70.7f, 79.5f}, M_PAINT, WH, 16); }
    // the tanks of the two apartment houses above 119th Street that show from the bridge over Amsterdam Avenue (sept 802 s, tour 1008 s)
    stand(m, 172.6f, 168.0f, 1.9f, 1.9f, 73.4f, 76.1f); tank(m, 172.6f, 168.0f, 76.4f, 80.0f, 1.66f, M_PAINT, CEDAR, M_PAINT, {92, 90, 84}, 1.1f); stand(m, 172.6f, 179.1f, 1.8f, 1.8f, 70.2f, 75.8f); tank(m, 172.6f, 179.1f, 76.1f, 79.0f, 1.55f, M_PAINT, {112, 80, 72}, M_PAINT, {96, 78, 72}, 1.0f);
    m.tint = {}; fprintf(stderr, "skyworks: %zu triangles\n", (m.i.size() - t0) / 3);
}
Own reg({}, works, 1);
}
