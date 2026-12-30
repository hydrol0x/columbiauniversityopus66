// Every bench on the campus, one table. The models come from tools/blender/benches.py (slabs, scrolls, straps and lettering measured from the 4K films);
// the places are fits of each model's box to the films through the solved cameras, the tour of December 2021 first. Yaw in degrees: 0 faces south, 90 east.
// The park and street benches stand where their own files put them (area_broadway.cpp, area_riverside.cpp, props.cpp).
#include "campus.h"
#include "bays.h"
#include <cstring>
#include "union_kit.h"
Tint stoneTint(vec3 albedo);      // stonework.cpp
namespace {
const float GZX = -38.2f, GZY = .2f;      // the Goetze bench: summer film 652 to 658 against Low's windows, laser scan and aerial
struct Bench { const char* n; float x, y, yaw, z = -1; };      // z: only where the paving the bench stands on is modelled apart from the ground
const Bench B[] = {
    // Low: the exedra of the class of 1886 and the Goetze bench, both with their circle's centre as origin (seconds 316, 472, 1012)
    {"exedra_bench", 38.1f, 0, 90}, {"exedra_paving", 38.1f, 0, 90}, {"goetze_bench", GZX, GZY, -90}, {"goetze_paving", GZX, GZY, -90},
    // by the great steps (276), before the hedges north of Low (376, 392 to 400), the walk by Buell (290, 296)
    {"cu_bench", 19.4f, -42.3f, 0}, {"cu_bench", -19.65f, -42.3f, 0}, {"cu_bench", 24.6f, -21.8f, -46}, {"cu_bench", 10.6f, 36.95f, 180}, {"cu_bench", -19.9f, 37.0f, 180}, {"cu_bench", 14.55f, 47.95f, -90}, {"cu_bench", 14.55f, 55.1f, -90}, {"cu_bench", -14.55f, 47.95f, 90}, {"cu_bench", -14.55f, 55.1f, 90}, {"cu_bench", 26.95f, 47.95f, -90}, {"cu_bench", 26.95f, 55.1f, -90}, {"cu_bench", -26.95f, 47.95f, 90}, {"cu_bench", -26.95f, 55.1f, 90},
    // Havemeyer's walk and the court of the Lion (436)
    {"cu_bench", -40.85f, 71.5f, -90}, {"cu_bench", -53.98f, 94.0f, 90}, {"cu_bench", -54.22f, 173.68f, -90}, {"cu_bench", -53.62f, 60.10f, 90}, {"cu_bench", -51.5f, 57.9f, 180}, {"cu_bench", -47.0f, 57.95f, 180}, {"cu_bench", -68.2f, 62.8f, 180}, {"cu_strap_bench", -54.8f, 82.3f, 90}, {"cu_strap_bench", -42.85f, 90.1f, -90}, {"cu_strap_bench", -42.85f, 93.6f, -90},
    // before the hedges either side of Earl Hall's steps, close to the walk (sept 1490 to 1500)
    {"cu_bench", -57.76f, 7.45f, 90}, {"cu_bench", -57.76f, -7.15f, 90},
    // the walk to Mathematics and the pair before its door (drone2 284, 302; photographs of 2026)
    {"cu_bench", -88.1f, 22.1f, 90}, {"cu_bench", -88.1f, 31.55f, 90}, {"cu_bench", -92.35f, 43.75f, 180}, {"cu_bench", -92.35f, 37.35f, 0},
    // before its west door and north-west corner (drone2 202)
    {"cu_bench", -100.75f, 4.1f, -90}, {"cu_bench", -100.75f, -3.3f, -90}, {"cu_bench", -98.4f, 8.6f, 180},
    // engineering terrace and Schapiro (566 to 704)
    {"cu_strap_bench", 43.4f, 145.75f, 0}, {"cu_strap_bench", 35.06f, 143.03f, 0}, {"cu_strap_bench", 43.15f, 159.8f, 180},
    // court behind the chapel (804, 844 to 872)
    {"cu_bench", 79.95f, 22.7f, 0}, {"cu_bench", 92.7f, 22.7f, 0}, {"cu_bench", 79.9f, 58.1f, 0}, {"cu_bench", 92.65f, 58.1f, 0}, {"cu_strap_long", 84.3f, 32.25f, 180, 46.85f}, {"cu_strap_long", 88.4f, 32.25f, 180, 46.85f}, {"cu_strap_long", 84.1f, 48.35f, 0, 46.85f}, {"cu_strap_long", 88.2f, 48.35f, 0, 46.85f},
    // Philosophy's walk (938), the lawns before Kent (kid 1724 to 1780) and the long three-legged slabs by the lawns of the lower plaza (1256, 1272)
    {"cu_bench", 96.5f, -20.35f, 90}, {"cu_bench", 96.5f, -26.6f, 90}, {"cu_bench", 96.45f, -32.95f, 90}, {"cu_bench", 84.45f, -51.9f, 90}, {"cu_bench", 87.93f, -51.9f, -90}, {"cu_bench", 91.25f, -46.42f, 180}, {"cu_bench3", -32.45f, -59.75f, 0}, {"cu_bench3", 31.6f, -59.4f, 0}, {"cu_bench3", 35.1f, -81.0f, 0}, {"cu_bench3", -36.0f, -81.0f, 0},
    // left of Avery's steps (sept 1178, 1184)
    {"cu_bench", 46.6f, 43.05f, 180},
    // on a pale slab in the lawn before the chapel (sept 1154 to 1158)
    {"cu_bench", 44.95f, 25.95f, -90},
    // by the walk before Avery, on a slab of its own (sept 1194 to 1200)
    {"cu_bench", 45.50f, 55.35f, -90},
    // Revson Plaza (sept 784 to 794)
    {"cu_slab_bench", 144.07f, -58.55f, 90}, {"cu_slab_bench", 144.07f, -53.50f, 90}, {"cu_slab_bench", 144.07f, -48.40f, 90}, {"cu_slab_bench", 144.07f, -43.35f, 90}, {"cu_slab_bench", 144.07f, -38.30f, 90}, {"cu_slab_bench", 144.07f, -33.25f, 90}, {"cu_slab_bench", 144.07f, -28.45f, 90}, {"cu_slab_bench", 144.07f, -23.15f, 90},
    // College Walk and the plaza's edges (100, 166, 1288, 1316); those in the beds stand in bays.h
    {"cu_bench", 47.0f, -97.9f, -90}, {"cu_bench", 47.0f, -111.3f, -90}, {"cu_bench", -48.6f, -97.6f, 90}, {"cu_bench", -27.4f, -119.95f, 180}, {"cu_bench", -37.3f, -120.1f, 180}, {"cu_bench", 36.8f, -120.1f, 180}, {"cu_bench", 25.1f, -120.1f, 180},
    {"cu_bench", -37.2f, -127.05f, 0}, {"cu_bench", -30.75f, -127.05f, 0}, {"cu_bench", -22.95f, -127.05f, 0}, {"cu_bench", 22.5f, -127.05f, 0}, {"cu_bench", 30.3f, -127.05f, 0}, {"cu_bench", 37.0f, -127.05f, 0},      /* three on either side, against the kerb (owner's film, 22 and 78 to 90) */
    // the middle walks of the south lawns
    {"cu_bench", -9.10f, -137.0f, 90}, {"cu_bench", 8.25f, -137.0f, -90}, {"cu_bench", -9.10f, -152.4f, 90}, {"cu_bench", 8.25f, -152.4f, -90}, {"cu_bench", -9.10f, -167.3f, 90}, {"cu_bench", 8.25f, -167.3f, -90}, {"cu_bench", -9.10f, -182.6f, 90}, {"cu_bench", 8.25f, -182.6f, -90},
    // Journalism and Furnald (1884 to 1912)
    {"cu_bench", -43.1f, -139.1f, 90}, {"cu_strap_bench", -56.55f, -145.55f, 180}, {"cu_strap_bench", -59.95f, -145.55f, 180}, {"cu_strap_bench", -63.6f, -145.55f, 180}, {"cu_strap_bench", -67.15f, -145.55f, 180}, {"cu_strap_bench", -70.65f, -145.55f, 180}, /* black, with their backs to the hedge, the five tubs of area_southwest.cpp between them (sept 108 to 118) */ {"cu_bench", -77.0f, -153.1f, 90}, {"cu_bench", -77.0f, -158.6f, 90}, {"cu_bench", -77.0f, -171.4f, 90}, {"cu_bench", -77.0f, -176.2f, 90}, {"cu_bench", -77.0f, -181.0f, 90}, {"cu_bench", -96.25f, -170.4f, 90}, {"cu_bench", -94.85f, -150.8f, 90}, {"cu_bench", -94.85f, -154.35f, 90}, /* two before the hedge under Furnald's wall (owner's film, 144) */
    // Hamilton, Hartley and John Jay (1356 to 1376, 1396, 1588)
    {"cu_bench", 66.45f, -137.85f, 0}, {"cu_bench", 76.6f, -144.7f, 0}, {"cu_bench", 96.3f, -144.6f, 0}, {"cu_bench", 59.6f, -228.95f, 0}, {"cu_bench", 63.6f, -228.95f, 0}, {"cu_bench", 67.7f, -228.95f, 0}, {"cu_bench", 72.0f, -229.0f, 0},
    {"cu_bench", 80.75f, -163.3f, 90}, {"cu_bench", 81.55f, -173.0f, 90}, {"cu_bench", 90.3f, -163.9f, 90}, {"cu_bench", 90.2f, -173.65f, 90}, {"cu_bench", 81.65f, -218.2f, 76} /* sept 350, 352 */, {"cu_bench", 80.95f, -208.5f, 90}, {"cu_bench", 90.35f, -218.9f, 90}, {"cu_bench", 90.4f, -208.9f, 90},
    // the two long seats that face the Van Amringe memorial (1514), the seat along Wallach's area, the polished slabs against Butler (1764)
    {"cu_pew_n", 85.9f, -183.0f, 0}, {"cu_pew_s", 85.75f, -198.9f, 180}, {"cu_wall_seat", 97.3f, -211.5f, -90}, {"cu_butler_bench", -4.1f, -209.65f, 180, 41.18f}, {"cu_butler_bench", 3.35f, -209.65f, 180, 41.18f},
};
// Weather on the marble of the Goetze bench (summer film 652 to 658): yellow where water stands, that is in the angle of seat and back, under the front edge and at the feet, grey-green clouds on the back
void weather(Proto& P) {
    for (auto& m : P.lod) for (auto& v : m.v) { if (v.mat != M_MARBLE || v.c[0] < 200) continue; const float a = std::atan2(v.p.x, v.p.y) * 2.8f, r = std::hypot(v.p.x, v.p.y) - 2.515f, z = v.p.z; auto n = [&](float f, float s) { return noise2(a * f + s, z * f * .8f + r * f + s * 1.7f); };
        const float angle = std::exp(-std::fabs(r - .36f) * 11 - std::fabs(z - .53f) * 9), front = std::exp(-std::max(0.f, r) * 14) * (z > .40f ? 1.f : 0), foot = z < .42f ? std::exp(-z * 16) : 0, end = std::exp(-std::max(0.f, 2.25f - std::fabs(a)) * 9);
        const float y = clampf((angle * .55f + front * .45f + foot * .8f + end * .35f) * clampf((n(3.1f, 2) - .34f) * 2.6f, .12f, 1) + .02f, 0, 1), g = (z > .55f ? 1.f : .4f) * clampf((n(2.3f, 11) - .52f) * 3.2f, 0, 1) * (.5f + n(9, 5));
        const vec3 k = vec3{1 - .10f * y - .13f * g, 1 - .17f * y - .12f * g, 1 - .36f * y - .17f * g}; v.c[0] = uint8_t(v.c[0] * k.x); v.c[1] = uint8_t(v.c[1] * k.y); v.c[2] = uint8_t(v.c[2] * k.z); }
}
void build(World& w) {
    if (const int id = w.proto("goetze_bench"); id >= 0) weather(w.protos[size_t(id)]);
    for (Proto& P : w.protos) if (P.name == "cu_bench3") for (auto& l : P.lod) for (auto& v : l.v) { v.mat = M_GRANITE_PALE; const Tint t = stoneTint(vec3{.60f, .575f, .52f} * (.62f + .38f * v.c[0] / 244.f)); v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.ex[1] = 255; }      /* new white stone, 2026 */ else if (P.name.compare(0, 8, "cu_bench") == 0) for (auto& l : P.lod) for (auto& v : l.v) { v.c[0] = uint8_t(v.c[0] * .860f); v.c[1] = uint8_t(v.c[1] * .862f); v.c[2] = uint8_t(v.c[2] * .805f); v.ex[2] = uint8_t(v.ex[2] + (255 - v.ex[2]) * 6 / 10); /* the legs stand in light thrown up by the paving (16 April 2026) */ }      // models take their colour from their corners alone
    for (const Bench& b : B) { if (w.proto(b.n) < 0) continue; w.put(b.n, {b.x, b.y, b.z > 0 ? b.z : w.groundZ(b.x + (b.x == GZX ? .4f : b.x == 38.1f ? -.4f : 0), b.y)}, b.yaw * PI / 180, 0, 0, {}); }      /* the slabs a shade darker and pinker: sept 1492 reads 245, 232, 231 in full sun, ours was pure white */
    for (float x : walkbay::X) for (int s = 0; s < 2; s++) { const float y = s ? walkbay::YS + walkbay::DEEP - .77f : walkbay::YN - walkbay::DEEP + .77f; if (w.proto("cu_bench4") >= 0) w.put("cu_bench4", {x, y, w.groundZ(x, y)}, s ? 0 : PI, 0, 0, {}); }      // in the middle of the bay, a hand and a half before the kerb behind it (16 April 2026)
    for (const vec4 R : {vec4{44.30f, 45.72f, 24.40f, 27.52f}, vec4{44.75f, 46.30f, 53.72f, 57.00f}}) { MeshBuilder& b = w.st; const size_t v0 = b.v.size(); const float x0 = R.x, x1 = R.y, y0 = R.z, y1 = R.w; auto z = [&](float x, float y) { return w.groundZ(x, y); }; for (int k = 0; k < 2; k++) { const float ya = mixf(y0, y1, k / 2.f) + .004f, yb = mixf(y0, y1, (k + 1) / 2.f) - .004f; b.tint = stoneTint(k ? vec3{.52f, .50f, .47f} : vec3{.48f, .465f, .435f}); const float t = .035f; const vec3 A{x0, ya, z(x0, ya)}, B{x1, ya, z(x1, ya)}, C{x1, yb, z(x1, yb)}, D{x0, yb, z(x0, yb)}, U{0, 0, t}, V{0, 0, -.1f}; b.quad(A + U, B + U, C + U, D + U, M_GRANITE_PALE); b.quad(A + V, B + V, B + U, A + U, M_GRANITE_PALE); b.quad(C + V, D + V, D + U, C + U, M_GRANITE_PALE); b.quad(D + V, A + V, A + U, D + U, M_GRANITE_PALE); b.quad(B + V, C + V, C + U, B + U, M_GRANITE_PALE); } for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[0] = 127; b.v[i].ex[1] = 255; } b.tint = {}; }
}
Own reg({}, build, 1);
}
// Both seats stand on floors of their own (exedra_paving, goetze_paving): the plain stone the survey has there becomes planted ground, and the floor is cut out of it.
void benchGround(World& w) {
    if (const int k = w.proto("cu_slab_bench"); k >= 0) for (auto& l : w.protos[size_t(k)].lod) for (auto& v : l.v) { if (v.mat == M_GRANITE) { v.mat = M_PINKGRANITE; v.c[0] = uint8_t(v.c[0] * 212 / 186); v.c[1] = uint8_t(v.c[1] * 196 / 182); v.c[2] = uint8_t(v.c[2] * 178 / 182); } else if (v.mat == M_CONCRETE) { v.c[1] = uint8_t(v.c[1] * 240 / 255); v.c[2] = uint8_t(v.c[2] * 214 / 255); } }      // coarse speckled rose-grey granite on blocks of tan stone (sept 774)
    auto& L = w.ground["limestone"];
    // the landing between the two lower flights of the great stair ends under the cap of the side wall: at the west it ran on through the wall and its edge stood before the sunk panel
    for (size_t k = 0; k < L.size();) { const vec3 c = (L[k].a + L[k].b + L[k].c) * (1 / 3.f); if (c.y > -56.8f && c.y < -54.3f && c.x < -17 && c.x > -22.1f && c.z > 45 && c.z < 45.2f) { for (vec3* v : {&L[k].a, &L[k].b, &L[k].c}) v->x = std::max(v->x, -20.98f); const vec3 u = L[k].b - L[k].a, q = L[k].c - L[k].a; if (std::fabs(u.x * q.y - u.y * q.x) < 1e-4f) { L[k] = L.back(); L.pop_back(); continue; } } k++; }
    std::vector<SurfTri> soil; for (size_t k = 0; k < L.size();) { const vec3 c = (L[k].a + L[k].b + L[k].c) * (1 / 3.f); if (std::fabs(c.y) < 4.5f && ((c.x > -38.7f && c.x < -33.5f) || (c.x > 33.5f && c.x < 38.7f))) { soil.push_back(L[k]); L[k] = L.back(); L.pop_back(); } else k++; }
    auto& B = w.ground["leafbed"]; for (size_t k = 0; k < B.size();) { const vec3 c = (B[k].a + B[k].b + B[k].c) * (1 / 3.f); if (std::fabs(c.y) < 6 && std::fabs(c.x) > 32 && std::fabs(c.x) < 38.7f) { soil.push_back(B[k]); B[k] = B.back(); B.pop_back(); } else k++; }
    for (auto& kv : w.feat.o) if (kv.first == "hedges") { auto& H = kv.second.a; for (size_t k = 0; k < H.size();) { const Json& p = H[k]["p"][0]; if (std::fabs(p[0].f() + 37.25f) < .1f && std::fabs(std::fabs(p[1].f()) - 5.43f) < .1f || (p[1].f() < -187.9f && p[1].f() > -188.6f && p[0].f() > -71 && p[0].f() < -54)) H.erase(H.begin() + long(k)); else k++; } }      // beside the Goetze bench grow loose shrubs (area_lowgrounds.cpp); the tall hedge before Lerner has gone, low balls of box stand in its place (area_sitwalls.cpp)
    for (auto& kv : w.feat.o) if (kv.first == "hedges") for (auto& q : kv.second.a) { const Json& p = q["p"]; if (p.size() == 3 && std::fabs(p[0][0].f() - 55.7f) < .1f && std::fabs(p[0][1].f() + 230.62f) < .1f) for (auto& m : q.o) { if (m.first == "p") m.second = Json::parse("[[55.7,-230.62],[73.68,-230.62],[73.68,-234.6]]"); else if (m.first == "h") m.second = Json::parse("1.3"); } }      // Butler's bed: up to the corner of its iron fence, whose tips just look out (sept 336)
    for (auto& kv : w.feat.o) if (kv.first == "hedges") { auto& H = kv.second.a; for (size_t k = 0; k < H.size(); k++) { const Json& p = H[k]["p"]; if (p.size() != 2 || std::fabs(p[0][0].f() - 75.2f) > .02f || std::fabs(p[1][1].f() + 184.6f) > .02f || std::fabs(p[0][1].f() + 149.4f) > .02f) continue; Json q = H[k]; for (auto& m : H[k].o) if (m.first == "p") m.second = Json::parse("[[75.2,-149.4],[75.2,-171.5]]"); for (auto& m : q.o) if (m.first == "p") m.second = Json::parse("[[75.2,-173.2],[75.2,-184.6]]"); H.push_back(q); break; } }      // a gap with a wire gate (sept 382 to 386; the gate: area_railings.cpp)
    for (auto& kv : w.feat.o) if (kv.first == "stairs") for (auto& q : kv.second.a) if (std::fabs(q["r"][1].f() + 54.35f) < .01f) for (auto& e : q.o) if (e.first == "b") for (auto& z : e.second.a) z.n = 46.362;      // the great stair ends level with the brick before Low (lidar; sept 1726), not a riser above it; the same line stands in campus_layout.py
    for (auto& r : w.stairR) if (std::fabs(r.r[1] + 54.35f) < .01f) r.b[0] = r.b[1] = 46.362f;
    for (auto& kv : w.feat.o) if (kv.first == "stairs") for (auto& q : kv.second.a) if (std::fabs(q["r"][1].f() + 43) < .01f && std::fabs(q["r"][0].f() + 15.8f) < .01f) for (auto& e : q.o) if (e.first == "a") for (auto& z : e.second.a) z.n = 46.378;      // the steps up to Low's portico start on the brick: 26 equal risers (counted in sept 1780); they began a hand higher, so that the first one stood twice as tall as the others
    for (auto& r : w.stairR) if (std::fabs(r.r[1] + 43) < .01f && std::fabs(r.r[0] + 15.8f) < .01f) r.a[0] = r.a[1] = 46.378f;
    for (auto& kv : w.feat.o) if (kv.first == "walls" || kv.first == "hedges") for (auto& q : kv.second.a) { if (q["p"].size() < 2) continue; const float x = q["p"][0][0].f(), y = q["p"][0][1].f(); if (std::fabs(x - 40.9f) < .02f && std::fabs(y + 134.05f) < .02f) for (auto& m : q.o) if (m.first == "h") m.second = Json::parse("1.22"); }      // the hedge by the east flagpole of South Lawn (sept 464 to 476)
    for (auto& kv : w.feat.o) if (kv.first == "hedges") for (auto& q : kv.second.a) { const Json& p = q["p"]; if (p.size() == 4 && std::fabs(p[0][0].f() - 23.f) < .05f && std::fabs(p[0][1].f() + 42.7f) < .05f) for (auto& m : q.o) if (m.first == "p") { m.second = Json::parse("[[23.0,-41.0],[23.0,-29.0],[22.2,-26.1],[20.6,-23.7]]"); break; } }      // its end stood as a dark block among the clipped balls before Low (sept 630)
    // what lies between two lines of x and of y goes over to another kind of ground
    auto turn = [&](const char* from, const char* to, float x0, float x1, float y0, float y1) { std::vector<SurfTri> in = std::move(w.ground[from]), out; const float N[4][3] = {{-1, 0, -x0}, {1, 0, x1}, {0, -1, -y0}, {0, 1, y1}}; for (auto& e : N) { const vec2 n{e[0], e[1]}; un::cutTris(in, n, e[2]); std::vector<SurfTri> keep; for (auto& t : in) { const vec3 m = (t.a + t.b + t.c) * (1 / 3.f); (n.x * m.x + n.y * m.y > e[2] ? out : keep).push_back(t); } in.swap(keep); } auto& C = w.ground[to]; C.insert(C.end(), in.begin(), in.end()); w.ground[from].swap(out); };
    // the flights on either side of Schapiro came without a colour and shone white: the same grey concrete as the walk and walls round them (drone2 326, 444)
    for (auto& kv : w.feat.o) if (kv.first == "stairs") for (auto& q : kv.second.a) if (q["mat"].s == "concrete" && !q.has("tint") && q["r"][1].f() > 180) q.o.push_back({"tint", Json::parse("[206,199,188]")});
    auto cut = [&](const std::vector<vec2>& p, float up) {      // convex, counter-clockwise
        std::vector<SurfTri> in = std::move(soil), out; soil.clear();
        for (size_t i = 0; i < p.size(); i++) { const vec2 a = p[i], d = normalize(p[(i + 1) % p.size()] - a), n{d.y, -d.x}; const float c = dot(n, a); un::cutTris(in, n, c); std::vector<SurfTri> keep; for (auto& t : in) { const vec3 m = (t.a + t.b + t.c) * (1 / 3.f); (n.x * m.x + n.y * m.y > c ? out : keep).push_back(t); } in.swap(keep); }
        soil.swap(out); auto& F = w.ground["rp_seat"]; L.insert(L.end(), in.begin(), in.end()); /* rp_seat is for heights only and is not drawn: the stone stays under the floor, which lies level while the ground falls 15 mm to its ends, or one sees the sky through that crack */ for (auto& t : in) { t.a.z += up; t.b.z += up; t.c.z += up; F.push_back(t); } };
    auto half = [&](float x, float y, float s, float r) { std::vector<vec2> p; for (int k = 0; k <= 24; k++) { const float a = PI * k / 24; p.push_back({x + s * r * std::sin(a), y - s * r * std::cos(a)}); } return p; };
    cut(half(GZX, GZY, 1, 2.735f), .012f); cut({{-38.6f, GZY - 2.98f}, {GZX, GZY - 2.98f}, {GZX, GZY + 2.98f}, {-38.6f, GZY + 2.98f}}, .012f);
    cut(half(38.1f, 0, -1, 3.275f), .012f); cut({{37.83f, -3.864f}, {38.57f, -3.864f}, {38.57f, 3.864f}, {37.83f, 3.864f}}, .012f);
    B.insert(B.end(), soil.begin(), soil.end());
    for (float y : {-6.2f, 3.87f}) turn("leafbed", "brick", 38.20f, 38.34f, y, y + 2.33f);
    turn("leafbed", "brick", -38.64f, -38.50f, -6.2f, -2.78f);      // the bed of leaves beside the curved seats reached a hand's breadth out under the kerb: the brick runs up to the stone
}
