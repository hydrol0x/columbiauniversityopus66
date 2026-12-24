// Head of Riverside Drive at Manhattan Valley: the fence along the wooded bank, and the viaduct of 1900 (F. Stuart Williamson): masonry abutment with granite pedestals, then steel arches of
// 65 feet between pairs of columns. Deck heights and edges: bridge returns of the lidar of 2017 and the city's survey; the steel after a photograph of the Library of Congress (4a55288).
#include "campus.h"
#include "masonry.h"
#include "ninekit.h"
void riversideAdd(World& w, const char* name, const std::vector<SurfTri>& t);      // area_riverside.cpp
namespace {
const float XL = -427.4f, XR = -402.6f, RL = -424.6f, RR = -405.9f, Y0 = 862, Y1 = 881, YE = 1396, BAY = 19.81f; const Tint ST{112, 122, 116}; const Mat G = M_GRANITE;
float deck(float y) { return y < 880 ? 29.0f - (y - 860) * .0125f : 28.75f - (y - 880) * .0094f; }
void bar(MeshBuilder& b, vec3 p, vec3 q, vec3 side, float w, float h) { const vec3 d = normalize(q - p), u = normalize(cross(side, d)) * (h / 2), s = side * (w / 2); const vec3 A[4] = {p - s - u, p + s - u, p + s + u, p - s + u}, B[4] = {q - s - u, q + s - u, q + s + u, q - s + u}; for (int k = 0; k < 4; k++) { const int n = (k + 1) % 4; vec3 o = (A[k] + A[n]) * .5f - p, c = cross(A[n] - A[k], B[k] - A[k]); if (dot(c, o) > 0) b.quad(A[k], A[n], B[n], B[k], M_PAINT); else b.quad(A[n], A[k], B[k], B[n], M_PAINT); } }
void protos(World& w) {
    if (w.proto("dv_bay") >= 0) return;
    {   // one bay along y from column to column, origin under the deck's middle at the level of the steel's top; feet go 26 m down and stand in the ground
        Proto P; P.name = "dv_bay"; P.nlod = 3; P.dist[0] = 70; P.dist[1] = 260; P.dist[2] = 4000; P.radius = 26; P.shadow = true; P.collide = false;
        for (int l = 0; l < 3; l++) { MeshBuilder b; b.tint = ST; const float hx = 9.35f, H = BAY / 2, zs = -10.2f; const int S = l == 0 ? 14 : l == 1 ? 8 : 5; const vec3 X{1, 0, 0}, Y{0, 1, 0};
            for (float e : {-1.f, 1.f}) { const float x = e * hx; b.box({x - .10f, -H, -1.25f}, {x + .10f, H, 0}, M_PAINT, 4 | 8); if (l < 2) { b.box({x - .24f, -H, -.10f}, {x + .24f, H, -.0f}, M_PAINT, 4 | 8); b.box({x - .24f, -H, -1.30f}, {x + .24f, H, -1.20f}, M_PAINT, 4 | 8); }
                b.box({x - .45f, -H - .42f, -26}, {x + .45f, -H + .42f, -1.25f}, M_PAINT, 16 | 32);      // column, shared by two bays
                auto arc = [&](float r, int k) { const float t = PI * k / S; return vec3{x, -r * std::cos(t), zs + r * std::sin(t)}; }; const float r0 = H - .42f, r1 = r0 - .62f; for (int k = 0; k < S; k++) { bar(b, arc(r0, k), arc(r0, k + 1), X, .34f, .12f); if (l < 2) { bar(b, arc(r1, k), arc(r1, k + 1), X, .34f, .12f); bar(b, arc(k & 1 ? r0 : r1, k), arc(k & 1 ? r1 : r0, k + 1), X, .10f, .08f); } }
                for (int k = 1; k < S; k++) { const vec3 q = arc(r0, k); if (q.z < -1.7f) bar(b, q, {x, q.y, -1.25f}, X, l == 2 ? .30f : .20f, .20f); } }
            const int C = l == 0 ? 12 : l == 1 ? 7 : 4; const float r = hx - .45f; auto arc = [&](float q, int k) { const float t = PI * k / C; return vec3{-q * std::cos(t), -H, -11.0f + q * std::sin(t)}; }; for (int k = 0; k < C; k++) { bar(b, arc(r, k), arc(r, k + 1), Y, .34f, .12f); if (l < 2) bar(b, arc(r - .6f, k), arc(r - .6f, k + 1), Y, .34f, .12f); if (!l) bar(b, arc(k & 1 ? r : r - .6f, k), arc(k & 1 ? r - .6f : r, k + 1), Y, .10f, .08f); }      // arch across, between the two rows
            if (l < 2) for (int k = 0; k < 4; k++) { const float y = -H + BAY * k / 4; b.box({-hx, y - .12f, -1.1f}, {hx, y + .12f, 0}, M_PAINT, 1 | 2 | 32); } b.quad({-12.4f, H, 0}, {12.4f, H, 0}, {12.4f, -H, 0}, {-12.4f, -H, 0}, M_CONCRETE);
            P.lod[l].v = b.v; P.lod[l].i = b.i; } w.addProto(std::move(P)); }
    part(w, "dv_rail", 3, 28, 110, 700, [](Kit& k, int l) { k.useInst = 1; k.tint = {58, 66, 62}; k.bx({-1, 0}, {1, 0}, {0, 1.12f}, {0, 1.20f}, -.05f, .05f, M_IRON, 3); if (l == 2) { k.bx({-1, 0}, {1, 0}, {0, .10f}, {0, .16f}, -.02f, .02f, M_IRON, 3); k.bx({0, -.05f}, {0, .05f}, {0, 0}, {0, 1.12f}, -.05f, .05f, M_IRON, 12); return; } k.bx({-1, 0}, {1, 0}, {0, .10f}, {0, .15f}, -.02f, .02f, M_IRON, 3); k.bx({-1, 0}, {1, 0}, {0, .88f}, {0, .92f}, -.02f, .02f, M_IRON, 3);
        k.bx({-1, 0}, {-1, .12f}, {0, 0}, {0, 1.26f}, -.07f, .07f, M_IRON); const int n = l ? 7 : 15; for (int i = 1; i < n; i++) { const float a = -1 + 2.f * i / n; k.bx({a, l ? -.018f : -.010f}, {a, l ? .018f : .010f}, {0, .15f}, {0, .88f}, -.012f, .012f, M_IRON, 12); if (!l) k.bx({a, -.03f}, {a, .03f}, {0, .97f}, {0, 1.05f}, -.012f, .012f, M_IRON); } });
}
void curtain(World& w, vec3 A, vec3 B, float h) { const vec3 U{0, 0, h}; for (vec3 v : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(v); }
void build(World& w) {
    protos(w); auto& b = w.st; const size_t i0 = b.i.size(); b.frame({0, 0, 0}); auto gz = [&](float x, float y) { return w.terrain.at(x, y); };
    // the abutment: walls of coursed granite on both sides
    for (float e : {-1.f, 1.f}) { const float x = e < 0 ? XL : XR; for (float y = 846; y < Y1 - .1f; y += 1.25f) { const float ya = y, yb = std::min(Y1, y + 1.25f), zt = deck((ya + yb) / 2) - .02f, zb = std::min(gz(x + e * .6f, ya), gz(x + e * .6f, yb)) - .4f; const int n = std::max(1, int((zt - zb) / .52f + .5f)); if (zt - zb < .3f) continue; for (int c = 0; c < n; c++) { const float za = zb + (zt - zb) * c / n, zc = zb + (zt - zb) * (c + 1) / n; b.tint = stoneTint(vec3{.37f, .35f, .315f} * (1 + .22f * (hashf(int(y * 4) + (c & 1) * 7, c) - .5f))); const vec3 A{x, ya, za}, B{x, yb, za}, U{0, 0, zc - za}; if (e > 0) b.quad(A, B, B + U, A + U, M_ASHLAR); else b.quad(B, A, A + U, B + U, M_ASHLAR); } b.tint = stoneTint({.44f, .42f, .385f}); b.box({x - .32f, ya, zt}, {x + .32f, yb, zt + 1.02f}, G, 4 | 8 | 16); }
        curtain(w, {x, 846, deck(846) - 1}, {x, Y1, deck(Y1) - 1}, 2.1f);
        // pedestals: a big one where the steel begins, a small one where the walk of the park leaves
        for (vec2 q : {vec2{876, 2.1f}, vec2{846, 1.1f}}) { const float cx = x + e * (q.y > 2 ? 1.2f : .2f), h = q.y, zt = deck(q.x), zb = gz(cx, q.x) - .5f; const vec3 al{.45f, .43f, .395f}; b.tint = stoneTint(al * .92f); b.box({cx - h, q.x - h * 1.4f, zb}, {cx + h, q.x + h * 1.4f, zt + .15f}, M_ASHLAR, 16); b.tint = stoneTint(al); const float m = h * .92f; b.box({cx - m, q.x - m * 1.4f, zt + .15f}, {cx + m, q.x + m * 1.4f, zt + 1.55f}, G, 16 | 32); b.box({cx - h, q.x - h * 1.4f, zt + 1.55f}, {cx + h, q.x + h * 1.4f, zt + 1.85f}, G); b.box({cx - m * .8f, q.x - m * 1.12f, zt + 1.85f}, {cx + m * .8f, q.x + m * 1.12f, zt + 2.15f}, G, 16);
            const float X0 = cx - h, X1 = cx + h, A = q.x - h * 1.4f, B = q.x + h * 1.4f, z = zt - 1; curtain(w, {X0, A, z}, {X1, A, z}, 3); curtain(w, {X1, A, z}, {X1, B, z}, 3); curtain(w, {X1, B, z}, {X0, B, z}, 3); curtain(w, {X0, B, z}, {X0, A, z}, 3); } }
    { const float zb = gz(-415, Y1) - 1, zt = deck(Y1) - 1.2f; for (float x = XL; x < XR - .1f; x += 1.55f) for (float z = zb; z < zt - .05f; z += .52f) { const float zc = std::min(zt, z + .52f), X = std::min(XR, x + 1.55f); b.tint = stoneTint(vec3{.33f, .31f, .28f} * (1 + .2f * (hashf(int(x * 9 + 9000), int(z * 7)) - .5f))); b.quad({X, Y1, z}, {x, Y1, z}, {x, Y1, zc}, {X, Y1, zc}, M_ASHLAR); } }
    // the steel
    for (int k = 0; Y1 + BAY * (k + .5f) < YE; k++) { const float y = Y1 + BAY * (k + .5f); w.put("dv_bay", {-415, y, deck(y) - .42f}, 0, 0, 0, {}, 1, .5f); }
    // beyond the ground of the streets the deck is only seen from afar
    b.tint = {214, 212, 210}; for (float y = 1180; y < YE; y += 24) { const float e = std::min(YE, y + 24), a = deck(y), c = deck(e); b.quad({XL, y, a}, {XR, y, a}, {XR, e, c}, {XL, e, c}, M_ASPHALT); }
    b.tint = {150, 152, 148}; for (float y = Y1; y < YE; y += 24) { const float e = std::min(YE, y + 24), a = deck(y), c = deck(e); b.quad({XL, e, c - .55f}, {XL, y, a - .55f}, {XL, y, a + .16f}, {XL, e, c + .16f}, M_CONCRETE); b.quad({XR, y, a - .55f}, {XR, e, c - .55f}, {XR, e, c + .16f}, {XR, y, a + .16f}, M_CONCRETE); }
    for (float e : {-1.f, 1.f}) { const float x = e < 0 ? XL + .12f : XR - .12f; for (float y = 879.2f; y < YE - 1; y += 2.44f) w.put("dv_rail", {x, y + 1.22f, deck(y + 1.22f) + .15f}, PI / 2, 1.22f, 0, {}, 1, .5f); curtain(w, {x, 878, deck(878) - .2f}, {x, 1180, deck(1180) - .2f}, 1.6f); }
    curtain(w, {XL, 1172, deck(1172) - .2f}, {XR, 1172, deck(1172) - .2f}, 2.4f);      // nobody walks on where the ground stops
    // iron fence between the walk of the Drive and the wooded bank, on from where the park's survey ends
    const vec2 F[] = {{-332.2f, 700}, {-335.0f, 712}, {-339.6f, 730}, {-345.6f, 750}, {-352.6f, 770}, {-359.6f, 784.5f}, {-366.2f, 794.f}};
    for (int k = 0; k < 6; k++) { const vec2 a = F[k], c = F[k + 1], d = normalize(c - a); const float L = length(c - a); const int n = std::max(1, int(L / 2.44f + .5f)); const float s = L / n; for (int i = 0; i < n; i++) { const vec2 q = a + d * (s * (i + .5f)); const float z = w.groundZ(q.x, q.y); if (w.proto("rp_iron") >= 0) w.put("rp_iron", {q.x, q.y, z}, std::atan2(d.y, d.x), 0, 0, {}, s / 2.44f, .5f); curtain(w, {q.x - d.x * s / 2, q.y - d.y * s / 2, z - .1f}, {q.x + d.x * s / 2, q.y + d.y * s / 2, z - .1f}, 1.4f); } }
    b.tint = {}; fprintf(stderr, "Head of the Drive: %zuk static triangles\n", (b.i.size() - i0) / 3000);
}
Own reg({}, build, 1);
}
void driveGround(World& w) {      // called by loadWorld with the other streets: roadway and walks on the deck
    auto strip = [&](const char* n, float x0, float x1, float up) { auto& v = w.ground[n]; for (float y = Y0; y < 1180 - .1f; y += 6) { const float e = std::min(1180.f, y + 6), a = deck(y) + up, c = deck(e) + up; const vec3 A{x0, y, a}, B{x1, y, a}, C{x1, e, c}, D{x0, e, c}; v.push_back({A, B, C}); v.push_back({A, C, D}); } };
    strip("road", RL, RR, 0); strip("sidewalk", XL, RL - .18f, .15f); strip("sidewalk", RR + .18f, XR, .15f); strip("curb", RL - .18f, RL, .15f); strip("curb", RR, RR + .18f, .15f);
    std::vector<SurfTri> white, yel; auto line = [&](std::vector<SurfTri>& v, float x, float h, float a, float c) { const vec3 A{x - h, a, deck(a) + .012f}, B{x + h, a, deck(a) + .012f}, C{x + h, c, deck(c) + .012f}, D{x - h, c, deck(c) + .012f}; v.push_back({A, B, C}); v.push_back({A, C, D}); };
    for (float y = Y0; y < 1176; y += 6) { for (float x : {-421.9f, -408.4f}) line(white, x, .06f, y, y + 6); for (float x : {-415.25f, -414.95f}) line(yel, x, .05f, y, y + 6); if (int(y / 6) % 2) for (float x : {-418.5f, -411.7f}) line(white, x, .05f, y, y + 3); } riversideAdd(w, "rp_line", white); riversideAdd(w, "rp_yellow", yel);
    for (float y = Y0; y < 1180 - .1f; y += 6) { const float e = std::min(1180.f, y + 6), a = deck(y), c = deck(e); for (vec3 p : {vec3{RL, y, a}, vec3{RL, e, c}, vec3{RL, e, c + .15f}, vec3{RL, y, a + .15f}, vec3{RR, e, c}, vec3{RR, y, a}, vec3{RR, y, a + .15f}, vec3{RR, e, c + .15f}}) w.curbFaces.push_back(p); }
}
