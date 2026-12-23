// Furniture and planting of the Avery-Fayerweather court, the chapel's surroundings and the lawn between Buell, Philosophy and Kent.
// Ground levels and paving are authored in tools/campus_layout.py; sizes were read off the walk-through (seconds 288-345, 800-944, 1200-1240).
#include "campus.h"
#include "court_kit.h"
#include "railkit.h"
#include "masonry.h"
namespace {
const Tint STONE{226, 218, 200}, BLACK{26, 27, 28}, WALLT{188, 150, 150}, CLAY{250, 250, 250};
const vec3 WARM{1.f, .72f, .42f};
void tubSlat(World& w);
const float ZL = 46.1f, ZC = 46.85f, ZW = 47.43f, ZE = 47.20f, YC = 40.3f;      // walk, raised court, planter tops, axis of symmetry
void furniture(World& w) {
    { MeshBuilder m; m.tint = BLACK; m.box({-.42f, -.42f, 0}, {.42f, .42f, .08f}, M_IRON); m.box({-.40f, -.40f, .08f}, {.40f, .40f, .74f}, M_IRON); m.box({-.44f, -.44f, .74f}, {.44f, .44f, .82f}, M_IRON, 32); m.tint = {90, 72, 58}; m.quad({-.42f, -.42f, .78f}, {.42f, -.42f, .78f}, {.42f, .42f, .78f}, {-.42f, .42f, .78f}, M_LITTER); m.tint = BLACK; for (int s = 0; s < 4; s++) { m.frame({0, 0, 0}, s * PI / 2); m.box({-.34f, -.425f, .14f}, {.34f, -.40f, .68f}, M_IRON, 8); } m.frame({0, 0, 0});
      Proto p; p.name = "box_planter"; p.collide = true; p.radius = .8f; p.dist[0] = 200; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }
    { MeshBuilder m; m.tint = {255, 255, 255}; m.lathe({{.24f, 0}, {.29f, .82f}, {.31f, .84f}, {.31f, .88f}, {.22f, .95f}, {0, .97f}}, 18, {0, 0, 0}, M_PAINT); m.tint = {30, 30, 30}; m.box({-.16f, -.315f, .72f}, {.16f, -.20f, .80f}, M_IRON); for (auto& v : m.v) v.ex[1] = 255; Proto p; p.name = "cart_bin"; p.collide = true; p.radius = .7f; p.dist[0] = 160; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }
    tubSlat(w);
}
}
void plantRow(World& w, const char* species, vec2 a, vec2 b, float wd, float h, Tint t, float z);      // area_shrubs.cpp
namespace {
void light(World& w, vec3 p, float lm, float r) { w.lights.push_back({p, r, WARM, lm}); }
void lamp(World& w, float x, float y, bool bronze = true) { float z = w.groundZ(x, y); w.put(bronze ? "campus_lamp_bronze" : "campus_lamp", {x, y, z}, 0, 0, 0, {}, 1.f); light(w, {x, y, z + (bronze ? 3.20f : 3.95f)}, 2200, 14); }
std::vector<vec2> inset(const std::vector<vec2>& p, float d) { int n = int(p.size()); std::vector<vec2> r; for (int k = 0; k < n; k++) { vec2 a = p[(k + n - 1) % n], b = p[k], c = p[(k + 1) % n], u = normalize(b - a), v = normalize(c - b), nu{-u.y, u.x}, nv{-v.y, v.x}; vec2 m = nu + nv; float q = dot(m, nu); r.push_back(b + m * (d / std::max(.3f, q))); } return r; }
// brick planter: walls down to the lower walk, soil just under the rim, recessed step lights
void planter(World& w, const std::vector<vec2>& p, float zt, float zb) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = CLAY; const size_t v0 = m.v.size(); auto q = inset(p, .30f); int n = int(p.size()); for (int k = 0; k < n; k++) { vec2 a = p[k], b = p[(k + 1) % n], c = q[k], d = q[(k + 1) % n]; float L = length(b - a), yaw = std::atan2(b.y - a.y, b.x - a.x); m.frame({a.x, a.y, 0}, yaw); m.quad({0, 0, zb}, {L, 0, zb}, {L, 0, zt}, {0, 0, zt}, M_STACKBRICK); m.frame({0, 0, 0}); m.quad({d.x, d.y, zt - .25f}, {c.x, c.y, zt - .25f}, {c.x, c.y, zt}, {d.x, d.y, zt}, M_STACKBRICK); m.quad({a.x, a.y, zt}, {b.x, b.y, zt}, {d.x, d.y, zt}, {c.x, c.y, zt}, M_STACKBRICK); }
    for (size_t k = v0; k < m.v.size(); k++) m.v[k].ex[1] = uint8_t(std::lround(255 * (std::ceil((zt - .33f) / .2134f) - (zt - .33f) / .2134f)));      // the first joint lies a unit and a half below the rim
    std::vector<vec3> s; for (auto& c : q) s.push_back({c.x, c.y, zt - .09f}); m.tint = {150, 130, 112}; m.poly(s, M_LITTER); m.tint = {};
}
void stepLight(World& w, vec2 p, float z, float yaw) { MeshBuilder& m = w.st; m.frame({p.x, p.y, z}, yaw); m.tint = {200, 200, 196}; m.box({-.19f, -.035f, -.07f}, {.19f, .02f, .09f}, M_ALU, 8); m.tint = {120, 118, 112}; m.box({-.16f, -.04f, -.05f}, {.16f, -.03f, .03f}, M_ALU, 8); m.frame({0, 0, 0}); m.tint = {}; }
void rail(World& w, const std::vector<vec3>& p, float r = .022f) { MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = BLACK; const size_t v0 = m.v.size(); m.tint = {34, 35, 38}; rk::sweep(m, rk::fillet(p, .075f, 6), rk::tube(r, 12), M_SASH); rk::foot(m, p[0], .04f, M_SASH, 1); rk::foot(m, p.back(), .04f, M_SASH, 1); rk::quiet(m, v0); m.tint = {}; }
void stairRail(World& w, vec3 top, vec3 foot) { vec3 u{0, 0, .92f}; vec3 d = top - foot; d.z = 0; d = normalize(d); rail(w, {foot, foot + u, top + u, top + u + d * .30f, top + d * .30f}); rk::strip(w, {foot, top}, .9f); }
void chain(World& w, vec3 a, vec3 b, float sag) { vec3 d = b - a; d.z = 0; d = normalize(d) * .043f; rk::chain(w, a + d, b - d, sag); }
void posts(World& w, const std::vector<vec2>& p, bool lawn = false) {      // .82 m high round the lawn, short and stout by the court
    if (lawn) { rk::ChainPost c; c.h = .78f; rk::chainLoop(w, p, false, 1.80f, c); return; }
    const float k = 1.f, e = .575f; vec3 last; for (size_t i = 0; i < p.size(); i++) { vec3 q{p[i].x, p[i].y, w.groundZ(p[i].x, p[i].y)}; w.put(lawn ? "chain_post" : "chain_bollard", q, 0, 0, 0, {}, k); if (i) chain(w, last + vec3{0, 0, e}, q + vec3{0, 0, e}, lawn ? .22f : .26f); last = q; }
}
// sloping glass lantern over the library extension, set against a hall's wall
void skylight(World& w, float xw, float xf, float y0, float y1, float zb, float zt, bool) { ck::skylight(w, {xw, (y0 + y1) / 2}, xf > xw ? PI / 2 : -PI / 2, (y1 - y0) / 2, std::fabs(xf - xw), zb, 46.59f, zt, 1.37f); }
void railFence(World& w, vec2 a, vec2 b, float z, float h = 1.07f) { rk::Rail r = rk::pipe({34, 35, 38}, .0195f, M_SASH); r.h = h; r.ground = false; r.e0 = r.e1 = rk::FLUSH; r.pitch = 1.05f; r.footR = .05f; w.st.frame({0, 0, 0}); rk::rail(w, {{a.x, a.y, z}, {b.x, b.y, z}}, r); }      // one tube on posts bolted to the paving (834)
// wrought-iron arch on granite blocks at the head of the chapel steps
void ironArch(World& w, float xc, float y, float d) {      // wrought iron gate, its leaves standing open to the side d (+1 uptown); models from tools/blender/b_stpauls.py
    const float z = std::min(w.groundZ(xc - 1.41f, y), w.groundZ(xc + 1.41f, y)), t = d > 0 ? 0 : PI; for (int s = -1; s <= 1; s += 2) { w.put("sp_gatepost", {xc + s * 1.41f, y, z}, 0); w.put("sp_gateleaf", {xc + s * d * 1.34f, y + d * 1.13f, z + .08f}, t + (s < 0 ? -1.277f : -1.865f)); } w.put("sp_gatearch", {xc, y, z}, 0);
}
void court(World& w) {
    // the four planted corners; N/S pairs mirror about Avery's centre line, E/W about the court's own axis
    const std::vector<vec2> pw{{78.4f, 44.3f}, {83.2f, 44.3f}, {83.2f, 49.4f}, {85.5f, 49.4f}, {85.5f, 51.95f}, {81.5f, 51.95f}, {81.5f, 54.8f}, {78.4f, 54.8f}}, pe{{90.6f, 43.3f}, {94.4f, 43.3f}, {94.4f, 54.8f}, {90.2f, 54.8f}, {90.2f, 51.95f}, {87.1f, 51.95f}, {87.1f, 49.4f}, {90.6f, 49.4f}};
    auto south = [](std::vector<vec2> p) { for (auto& q : p) q.y = 2 * YC - q.y; std::reverse(p.begin(), p.end()); return p; }; for (auto& p : {pw, south(pw)}) planter(w, p, ZW, ZL - .2f); std::vector<vec2> ps = south(pe); for (auto& q : ps) { if (std::fabs(q.y - 37.3f) < .02f) q.y = 35.6f; if (std::fabs(q.y - 31.2f) < .02f) q.y = 31.8f; if (std::fabs(q.x - 90.6f) < .02f) q.x = 89.8f; } for (auto& p : {pe, ps}) planter(w, p, ZE, ZL - .2f);
    auto P = [&](const char* n, float x, float y, float r, float h, Tint t = {255, 255, 255}) { plant(w, n, x, y, r, h, t, (x > 86.3f ? ZE : ZW) - .1f); }; auto B = [&](float x0, float y0, float x1, float y1, float wd, float h) { plantRow(w, "block", {x0, y0}, {x1, y1}, wd, h, {250, 252, 235}, (x0 > 86.3f ? ZE : ZW) - .12f); };
    // the beds plant by plant, read off seconds 798, 800, 848, 850, 852 and 872: north-west, north-east, south-west, south-east
    const Tint STRAW{242, 230, 236}, RUST{222, 192, 204}, MAROON{198, 158, 178}, LEMON{238, 240, 216}, MAUVE{214, 200, 204}, DEEP{205, 215, 205}, LIME{255, 255, 205};
    B(78.9f, 54.0f, 81.1f, 54.0f, 1.15f, .85f); P("yew", 81.0f, 50.1f, 1.2f, 1.38f); P("yew", 79.2f, 51.8f, .8f, .95f, DEEP); P("hydrangea", 80.1f, 52.4f, .5f, .8f); P("fall", 83.1f, 50.6f, .75f, 1.45f, STRAW); P("fall", 84.4f, 51.0f, .42f, .72f, RUST); P("rhodo", 83.9f, 50.0f, .48f, .58f, {230, 225, 190}); P("strap", 85.0f, 50.4f, .52f, .52f, LIME); P("strap", 84.9f, 51.3f, .42f, .42f); P("haze", 81.5f, 47.8f, .75f, .55f, MAUVE); P("yew", 82.2f, 45.6f, .75f, .68f); P("yew", 80.3f, 47.0f, .85f, .95f); P("yew", 79.4f, 48.9f, .9f, 1.02f, DEEP); P("box", 79.7f, 45.3f, .8f, .72f); P("cover", 82.6f, 46.9f, .5f, .16f); P("strap", 82.7f, 48.4f, .4f, .4f); P("cover", 81.0f, 46.1f, .5f, .16f); P("canes", 80.2f, 50.9f, .4f, 1.05f);
    B(90.9f, 53.9f, 93.6f, 53.9f, 1.2f, .87f); P("juniper", 90.5f, 52.6f, .7f, .42f); P("yew", 91.3f, 49.9f, 1.4f, 1.92f, DEEP); P("box", 90.95f, 47.4f, 1.30f, 1.46f, LIME); P("yew", 94.0f, 46.9f, 1.05f, 1.44f); P("yew", 93.9f, 49.5f, 1.05f, 1.70f); B(91.5f, 44.7f, 94.1f, 44.7f, 1.2f, .88f); P("rhodo", 92.2f, 48.7f, .55f, 1.2f, {215, 209, 187}); P("canes", 91.9f, 46.2f, .3f, .8f); P("strap", 91.5f, 45.8f, .36f, .42f); P("strap", 91.0f, 45.6f, .34f, .36f, LIME); P("yew", 87.8f, 50.2f, .66f, .80f, DEEP); P("fall", 88.1f, 51.1f, .55f, 1.22f, STRAW); P("nandina", 89.1f, 50.9f, .5f, 1.28f, {176, 161, 144}); P("fall", 88.7f, 50.4f, .42f, .8f, LEMON); P("strap", 87.5f, 51.5f, .4f, .4f); P("open", 92.6f, 51.7f, .7f, 1.2f); P("laurel", 93.4f, 51.6f, .7f, .9f, {225, 230, 200});
    B(79.9f, 27.0f, 82.1f, 27.0f, 1.2f, 1.02f); P("spirea", 80.6f, 28.4f, .62f, .85f, RUST); P("azalea", 79.5f, 29.7f, .85f, 1.32f, {255, 225, 205}); P("haze", 81.8f, 31.6f, 1.2f, 1.75f, MAUVE); P("haze", 83.6f, 30.2f, .8f, 1.2f, {180, 156, 156}); P("yew", 79.6f, 32.3f, .9f, 1.1f, DEEP); P("azalea", 79.0f, 31.0f, .6f, .95f, {255, 215, 195}); P("yew", 82.2f, 34.9f, .8f, .72f); P("box", 79.7f, 35.2f, .8f, .8f); P("laurel", 80.7f, 33.8f, .7f, .95f, {240, 240, 200}); P("yew", 84.6f, 29.7f, .5f, .6f); P("strap", 84.9f, 30.7f, .42f, .45f, LIME); P("strap", 82.6f, 33.5f, .4f, .4f); P("cover", 81.2f, 35.4f, .5f, .16f); P("juniper", 82.9f, 29.0f, .55f, .35f);
    B(90.9f, 27.1f, 93.9f, 27.1f, 1.7f, 1.05f); B(92.5f, 35.0f, 95.0f, 35.15f, 1.2f, .94f); P("yew", 93.35f, 33.9f, 1.18f, 1.62f); P("canes", 91.5f, 34.45f, .40f, 1.12f, {200, 175, 159}); P("box", 90.5f, 34.2f, .76f, .72f, {225, 225, 195}); P("strap", 90.75f, 35.1f, .42f, .46f, LIME); P("strap", 90.1f, 33.1f, .42f, .46f, LIME); P("box", 91.8f, 33.5f, .60f, 1.0f, LIME); P("rhodo", 92.45f, 32.1f, 1.05f, 1.56f, {238, 240, 205}); P("spirea", 90.7f, 31.6f, .74f, .92f, LEMON); P("nandina", 92.3f, 30.0f, .52f, 1.36f, {176, 147, 143}); P("nandina", 91.2f, 29.7f, .42f, 1.2f, MAROON); P("fall", 89.3f, 30.2f, .92f, 1.5f, {186, 176, 144}); P("nandina", 89.7f, 29.6f, .6f, 1.62f, {168, 139, 126}); P("strap", 88.5f, 31.1f, .5f, .85f, {225, 240, 225}); P("yew", 88.0f, 30.6f, .6f, .56f, DEEP); P("juniper", 87.6f, 29.3f, .85f, .52f); P("yew", 88.9f, 29.3f, .62f, .85f, DEEP);
    // spreading yews on the low beds at the feet of the ends
    auto F = [&](const char* n, float x, float y, float r, float h, Tint t) { plant(w, n, x, y, r, h, t, ZL); }; F("yew", 80.1f, 56.1f, 1.42f, 1.38f, DEEP); F("yew", 78.3f, 55.9f, .95f, 1.45f, DEEP); F("yew", 92.8f, 56.1f, 1.4f, 1.2f, DEEP); F("yew", 91.0f, 56.0f, .8f, .8f, DEEP); F("yew", 93.0f, 24.6f, 1.45f, 1.72f, DEEP); F("yew", 91.1f, 24.7f, .8f, .8f, DEEP); F("azalea", 78.4f, 24.5f, 1.05f, 1.75f, {240, 225, 205}); F("azalea", 80.1f, 24.4f, .95f, 1.62f, {240, 240, 205});
    for (int s = -1; s <= 1; s += 2) { auto Y = [&](float y) { return s > 0 ? y : 2 * YC - y; };
        // low beds at the foot of the steps; every bench stands in area_benches.cpp
        for (float x : {79.7f, 92.6f}) { MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {150, 130, 112}; float a = Y(54.8f), b = Y(57.0f); m.box({x - 1.5f, std::min(a, b), ZL - .05f}, {x + 1.5f, std::max(a, b), ZL + .06f}, M_LITTER, 16); m.tint = {}; }
        for (int k = 0; k < 2; k++) { float z = ZW - .30f - k * .22f, yy = Y(51.0f + k * 1.9f); stepLight(w, {81.5f, yy}, z, PI / 2); stepLight(w, {90.2f, yy}, z - .2f, -PI / 2); } stepLight(w, {91.4f, Y(54.8f)}, 46.75f, s > 0 ? PI : 0); stepLight(w, {79.9f, Y(54.8f)}, 46.75f, s > 0 ? PI : 0);
        lamp(w, 96.45f, s > 0 ? 48.4f : 32.4f); lamp(w, 96.45f, Y(52.5f));
        // brick faces of the broad steps
        MeshBuilder& m = w.st; for (int k = 0; k < 5; k++) { float y = Y(k < 4 ? 57.2f - 1.25f * k : 52.2f), z = ZL + .15f * k; m.frame({s > 0 ? 90.8f : 81.0f, y + s * .012f, 0}, s > 0 ? PI : 0); m.tint = {150, 118, 118}; m.quad({0, 0, z - .02f}, {9.8f, 0, z - .02f}, {9.8f, 0, z + .148f}, {0, 0, z + .148f}, M_BRICK_HALL); } m.frame({0, 0, 0}); m.tint = {};
        // rails on the short flights along Avery's wall
        for (float x : {73.1f, 78.0f}) stairRail(w, {x, Y(44.3f), ZC}, {x, Y(45.8f), ZL});
    }
    w.put("cart_bin", {77.35f, 39.6f, ZC}, PI / 2, 0, 0, {12, 40, 24}); w.put("cart_bin", {77.35f, 40.35f, ZC}, PI / 2, 0, 0, {46, 50, 58}); w.put("cart_bin", {77.35f, 41.1f, ZC}, PI / 2, 0, 0, {12, 32, 90}); w.put("cart_bin", {89.6f, 45.4f + .0f, ZC}, 0, 0, 0, {24, 104, 56}, .95f);
    for (float y : {37.3f, 39.75f, 42.25f}) stairRail(w, {91.7f, y, ZC}, {93.35f, y, ZL});
    skylight(w, 99.7f, 96.53f, 37.72f, 43.80f, ZL - .1f, 49.67f, false); railFence(w, {96.40f, 37.6f}, {96.40f, 43.94f}, ZL); railFence(w, {96.42f, 43.94f}, {99.6f, 43.94f}, ZL); railFence(w, {99.6f, 37.6f}, {96.42f, 37.6f}, ZL); railFence(w, {99.55f, 32.5f}, {99.55f, 37.4f}, ZL); railFence(w, {99.55f, 44.1f}, {99.55f, 47.9f}, ZL);
    for (int k = 0; k < 3; k++) w.put("trash_campus", {97.0f + k * .82f, 44.26f, ZL}, PI);
    // south edge: chained posts on the pale kerb, brick steps down to the chapel, iron arch on the axis
    const float Y0 = 19.62f, zk = w.groundZ(80, Y0); auto toGate = [&](float xb, float xp) { chain(w, {xb, Y0 - .05f, zk + .50f}, {xp, Y0, zk + .575f}, .20f); }; posts(w, {{72.9f, Y0}, {74.2f, Y0}}); posts(w, {{78.9f, Y0}, {80.85f, Y0}, {82.6f, Y0}}); toGate(84.58f, 82.6f); posts(w, {{89.95f, Y0}, {92.0f, Y0}, {94.0f, Y0}}); toGate(88.02f, 89.95f); posts(w, {{97.9f, Y0}, {99.6f, Y0}}); ironArch(w, 86.3f, 19.9f, 1); for (float x : {74.35f, 78.7f, 93.85f, 97.5f}) stairRail(w, {x, 19.0f, ZL}, {x, 17.4f, 45.45f});      // where they stand at 860 to 868
    for (int r = 0; r < 2; r++) for (int k = 0; k < 262; k++) { const float x = 72.72f + k * .104f, y = 18.725f + r * .207f, z0 = w.groundZ(x, 18.9f) + .006f; w.st.frame({0, 0, 0}); w.st.tint = mas::vary({126, 108, 110}, uint32_t(k * 37 + r * 911), .16f); mas::brickFace(w.st, {x + .096f, y, z0}, {x + .096f, y + .199f, z0}, {x, y + .199f, z0}, {x, y, z0}, false, k * 7 + r * 1300, M_BRICK_CHAPEL); } w.st.tint = {};      // two rows of brown bricks along the head of the steps
    for (vec3 t : {vec3{91.6f, 47.4f, 7}, vec3{93.8f, 35.2f, 5}, vec3{80.8f, 32.2f, 6}}) w.trees.push_back({{t.x, t.y, ZW - .1f}, t.z * .0254f, "Yoshino Cherry"});
}
// a cone of clipped box in a slatted steel bin (880 to 886: rim .70 m across and .62 high, the box .55 more)
void topiary(World& w, float x, float y, float z, float turn) { w.put("tub_slat", {x, y, z}, turn); plant(w, "yewcone", x, y, .27f, .64f, {250, 246, 214}, z + .52f); }
void tubSlat(World& w) {
    Proto p; p.name = "tub_slat"; p.collide = true; p.radius = .8f; p.nlod = 2; p.dist[0] = 26; p.dist[1] = 170;
    for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = BLACK; const int n = l ? 16 : 32; m.lathe({{.23f, 0}, {.235f, .07f}, {.285f, .075f}, {.295f, .09f}, {.295f, .15f}, {.27f, .16f}, {.27f, .47f}, {.292f, .475f}, {.295f, .485f}, {.295f, .53f}, {.27f, .54f}, {.27f, .57f}, {0, .55f}}, n, {0, 0, 0}, M_IRON); m.lathe({{.325f, .595f}, {.352f, .60f}, {.356f, .612f}, {.350f, .625f}, {.322f, .625f}, {.318f, .61f}, {.325f, .595f}}, n, {0, 0, 0}, M_IRON); m.tint = {92, 80, 70}; m.lathe({{.31f, .560f}, {0, .585f}}, n, {0, 0, 0}, M_MULCH); m.tint = BLACK;
        for (int k = 0; k < 26; k++) { m.frame({0, 0, 0}, 2 * PI * k / 26); if (!l) { m.box({-.022f, -.297f, .15f}, {.022f, -.268f, .48f}, M_IRON, 48); m.quad({-.022f, -.297f, .52f}, {.022f, -.297f, .52f}, {.026f, -.340f, .60f}, {-.026f, -.340f, .60f}, M_IRON); m.quad({.022f, -.285f, .52f}, {-.022f, -.285f, .52f}, {-.026f, -.328f, .60f}, {.026f, -.328f, .60f}, M_IRON); } } if (l) { m.frame({0, 0, 0}); m.lathe({{.297f, .52f}, {.340f, .60f}}, n, {0, 0, 0}, M_IRON); } m.frame({0, 0, 0}); p.lod[l].v = m.v; p.lod[l].i = m.i; }
    w.addProto(std::move(p));
}
// The stoop and the areaway along Avery: a border of tan granite, gratings between cross pieces under each group of windows, and the long low ledge at the foot of the wall.
// Plan from the lidar points that fell through the gratings, heights and widths from seconds 336, 340 and 880 to 886.
void averyAreaway(World& w) {
    MeshBuilder& m = w.st; const Tint TAN{206, 184, 164}, TAN2{198, 172, 154}; Rng g(884);
    // u runs along the wall, d away from it: the front of the ledge is at d = 0
    struct Run { bool south; float u0, u1, top; }; const float C[3] = {64.0f, 25.75f, 54.85f};
    for (int k = 0; k < 3; k++) {
        const float c = C[k], top = k == 0 ? 46.25f : w.groundZ(52.3f, c) + .015f; auto P = [&](float u, float d) { return k ? vec2{54.32f - d, u} : vec2{u, 16.55f - d}; };
        auto slab = [&](float u0, float u1, float d0, float d1, float z0, float z1, Mat mat, int skip) { vec2 a = P(u0, d0), b = P(u1, d1); m.box({std::min(a.x, b.x), std::min(a.y, b.y), z0}, {std::max(a.x, b.x), std::max(a.y, b.y), z1}, mat, skip); };
        m.frame({0, 0, 0}); const float X[4][2] = {{-6.6f, -5.8f}, {-2.9f, -2.45f}, {2.45f, 2.9f}, {5.8f, 6.4f}};
        // the border in blocks with fine joints; the course below it shows at the low end
        for (float u = c - 6.6f; u < c + 6.39f;) { const float e = std::min(c + 6.4f, u + g.range(1.75f, 2.25f)), v = e > c + 5.6f ? c + 6.4f : e; m.tint = g.f() < .5f ? TAN : TAN2; slab(u + .002f, v - .002f, 1.13f, 1.72f, top - .19f, top + g.range(-.002f, .002f), M_GRANITE, 16); m.tint = {176, 164, 150}; if (!k) slab(u + .3f, std::min(c + 6.4f, v + .3f), 1.13f, 1.715f, 45.2f, top - .194f, M_GRANITE, 16 | 32); u = v; }
        for (auto& q : X) { m.tint = TAN; slab(c + q[0], c + q[1], -.02f, 1.128f, 45.2f, top - .002f, M_GRANITE, 16); }
        for (int j = 0; j < 3; j++) {
            const float a = c + X[j][1], b = c + X[j + 1][0]; m.tint = {30, 31, 34}; slab(a, b, 0, 1.13f, top - .075f, top - .055f, M_DARK, 0); m.tint = {74, 80, 92};
            const int n = int((b - a) / .034f); for (int i = 0; i <= n; i++) { const float u = mixf(a + .012f, b - .012f, float(i) / n); slab(u - .0035f, u + .0035f, .01f, 1.12f, top - .034f, top - .006f, M_SASH, 16); }
            for (float d = .05f; d < 1.12f; d += .104f) slab(a, b, d - .004f, d + .004f, top - .016f, top - .0085f, M_SASH, 16);
            const int parts = std::max(2, int((b - a) / 1.0f + .5f)); m.tint = {60, 64, 72}; for (int i = 0; i <= parts; i++) { const float u = mixf(a + .006f, b - .006f, float(i) / parts); slab(u - .006f, u + .006f, 0, 1.13f, top - .04f, top - .003f, M_SASH, 16); } for (float d : {.006f, 1.124f}) slab(a, b, d - .006f, d + .006f, top - .04f, top - .003f, M_SASH, 16);
        }
    }
    // the ledge: granite face, a rounded nose with a shadow under it, the top sloping gently up to the wall
    m.frame({0, 0, 0}); m.tint = TAN2; const std::vector<Prof> L{{1.16f, -1.0f}, {1.16f, .485f}, {1.13f, .49f}, {1.13f, .505f}, {1.18f, .515f}, {1.205f, .54f}, {1.21f, .575f}, {1.20f, .615f}, {1.17f, .645f}, {1.13f, .655f}, {.0f, .70f}};
    const float X0 = 55.5f, Y0 = 17.7f; m.sweep({{X0, 33.55f}, {X0, Y0}, {72.70f, Y0}}, false, L, 46.08f, M_GRANITE); m.sweep({{X0, 63.2f}, {X0, 47.05f}}, false, L, 46.08f, M_GRANITE);
    m.box({72.66f, Y0 - 1.19f, 45.1f}, {72.73f, Y0 + .1f, 46.745f}, M_GRANITE, 16); m.box({X0 - 1.19f, 63.18f, 45.6f}, {X0 + .1f, 63.24f, 46.745f}, M_GRANITE, 16); m.tint = {};
    // a gutter of odd slabs at the foot of the stoop, broken and patched with mortar (880)
    for (float x = 57.36f; x < 72.55f;) { const float e = std::min(72.6f, x + g.range(.28f, .95f)), z = w.groundZ((x + e) / 2, 14.6f) + g.range(.006f, .014f), dz = w.groundZ(e, 14.6f) - w.groundZ(x, 14.6f); const uint8_t t = uint8_t(150 + g.i(34)); m.tint = {t, uint8_t(t - 3), uint8_t(t - 9)}; if (e < 70.5f && g.f() < .20f) m.tint = {226, 226, 224}; m.quad({x + .006f, 14.485f, z - dz / 2}, {e - .006f, 14.485f, z + dz / 2}, {e - .006f, 14.828f, z + dz / 2}, {x + .006f, 14.828f, z - dz / 2}, M_GRANITE); x = e; } m.tint = {};
    for (float x : {58.1f, 61.8f, 66.3f, 69.8f}) topiary(w, x, 15.12f, 46.25f, x);
}
// the round granite footing that shows where a lamp stands in soil (876, 884)
void m0(World& w, float x, float y) { MeshBuilder& m = w.st; m.frame({x, y, w.groundZ(x, y)}); m.tint = {196, 194, 188}; m.lathe({{.33f, -.1f}, {.33f, .025f}, {.315f, .04f}, {0, .045f}}, 28, {0, 0, 0}, M_GRANITE); m.tint = {}; m.frame({0, 0, 0}); }
void lowSide(World& w) {
    Rng g(23); auto G = [&](float x, float y) { return w.groundZ(x, y); };
    // walk between the chapel and Avery: stone stoop with topiary tubs, planting under the chapel wall, magnolia at the corner
    averyAreaway(w);
    // the bed at the low end of the stoop: lilyturf under the bare stems of a dogwood (878, 880)
    lilyturf(w, {{70.55f, 15.1f}, {72.45f, 15.1f}, {72.45f, 16.5f}, {70.55f, 16.5f}}, .27f, {205, 225, 205}); plant(w, "open", 71.7f, 15.9f, 1.25f, 2.5f, {190, 142, 132});
    lilyturf(w, {{59.9f, 11.45f}, {61.6f, 11.4f}, {61.65f, 12.7f}, {59.85f, 12.65f}}, .27f, {205, 225, 205}); m0(w, 60.5f, 12.1f); m0(w, 74.6f, 12.65f);
    // under the chapel's north wall: the young magnolia of 860 and 866 with low evergreens round it
    { auto P = [&](const char* n, float x, float y, float r, float h, Tint t = {255, 255, 255}) { plant(w, n, x, y, r, h, t); }; P("magnolia", 73.7f, 11.0f, 1.55f, 4.7f); const char* sp[6] = {"yew", "box", "laurel", "yew", "rhodo", "canes"}; for (int k = 0; k < 14; k++) { float x = 62.95f + k * .92f + g.range(-.2f, .2f), y = 10.25f + (k % 3) * .75f; if (std::fabs(x - 73.7f) > 1.5f) P(sp[(k * 5) % 6], x, y, g.range(.5f, .78f), g.range(.5f, .92f), k & 1 ? Tint{240, 245, 215} : Tint{215, 225, 210}); } P("rhodo", 71.2f, 11.6f, .52f, .72f, {200, 215, 200}); P("rhodo", 70.0f, 11.8f, .50f, .68f, {200, 215, 200}); P("euonymus", 74.0f, 10.6f, .55f, .62f); P("euonymus", 69.0f, 11.0f, .7f, .85f); P("yewcone", 71.9f, 10.2f, .62f, 1.9f, {250, 245, 200}); for (int k = 0; k < 16; k++) P("juniper", 62.9f + k * .72f, 11.72f + g.range(-.2f, .1f), .55f, .24f, {250, 245, 175}); }
    ironArch(w, 60.08f, 8.78f, -1); ironArch(w, 60.08f, -9.38f, -1);      // across the walks at both ends of the forecourt (882 to 902)
    // black steel access ramp along the front of the north cheek, turning on to the porch
    { MeshBuilder& m = w.st; const float xa = 61.55f, xb = 62.55f, xe = 64.4f, y0 = 9.0f, y1 = 5.75f, y2 = 2.85f, za = G(62, 9.0f), zb = 46.68f; m.frame({0, 0, 0}); auto plate = [&](vec3 p0, vec3 p1, vec3 p2, vec3 p3) { m.tint = {78, 78, 80}; m.quad(p0, p1, p2, p3, M_ALU); }; plate({xa, y1, zb}, {xb, y1, zb}, {xb, y0, za + .02f}, {xa, y0, za + .02f}); plate({xa, y2, zb}, {xe, y2, zb}, {xe, y1 - .45f, zb}, {xa, y1 - .45f, zb}); plate({xa, y1 - .45f, zb}, {xb, y1 - .45f, zb}, {xb, y1, zb}, {xa, y1, zb});
      m.tint = BLACK; auto skirt = [&](vec3 p, vec3 q) { float g = std::min(p.z, q.z) - 1.0f; m.quad({p.x, p.y, g}, {q.x, q.y, g}, q, p, M_IRON); m.quad({q.x, q.y, g}, {p.x, p.y, g}, p, q, M_IRON); }; skirt({xa, y0, za + .02f}, {xa, y1, zb}); skirt({xa, y1, zb}, {xa, y2, zb}); skirt({xa, y2, zb}, {xe, y2, zb}); skirt({xb, y0, za + .02f}, {xb, y1, zb});
      auto run = [&](std::vector<vec3> p) { for (float h : {.42f, .92f}) { std::vector<vec3> t; for (auto q : p) t.push_back(q + vec3{0, 0, h}); m.tube(t, .023f, 6, M_IRON); } for (size_t k = 0; k + 1 < p.size(); k++) { int n = std::max(1, int(length(p[k + 1] - p[k]) / 1.1f + .5f)); for (int e = k ? 1 : 0; e <= n; e++) { vec3 q = mix(p[k], p[k + 1], float(e) / n); m.box({q.x - .022f, q.y - .022f, q.z}, {q.x + .022f, q.y + .022f, q.z + .92f}, M_IRON); } } }; run({{xa, y0, za}, {xa, y1, zb}, {xa, y2, zb}, {xe - .1f, y2, zb}}); run({{xb, y0, za}, {xb, y1, zb}}); m.tint = {}; }
    // ground cover and small shrubs about the fan-shaped trees
    for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 16; k++) { float x = g.range(56.9f, 58.2f), y = s * g.range(8.6f, 12.4f); w.put(k % 3 ? "shrub_low" : "shrub_strap", {x, y, G(x, y)}, g.f() * 6, 0, 0, {}, g.range(.4f, .7f), g.f()); }
    // the beds against Low's east front (276, 300, 312, 316): tan stems and russet flower heads in front, yellow-green evergreens behind, a little purple heather by the walk
    { auto P = [&](const char* n, float x, float y, float r, float h, Tint t = {255, 255, 255}) { plant(w, n, x, y, r, h, t); }; for (float s : {-1.f, 1.f}) {
        for (int k = 0; k < 5; k++) P(k & 1 ? "laurel" : "box", 33.4f + k * .58f + g.range(-.1f, .15f), s * (5.45f + (k & 1) * .25f), g.range(.52f, .66f), g.range(1.15f, 1.5f), {255, 255, 205}); for (int k = 0; k < 15; k++) P(k % 5 == 3 ? "canes" : "hydrangea", 34.1f + (k % 5) * .68f + g.range(-.14f, .14f), s * (6.05f + (k / 5) * .60f + g.range(-.1f, .1f)), g.range(.42f, .60f), g.range(1.1f, 1.5f), k % 5 == 3 ? Tint{205, 180, 180} : Tint{215, 195, 190});
        for (int k = 0; k < 4; k++) P("haze", 36.35f + g.range(-.1f, .1f), s * (5.8f + k * .45f), .34f, .42f, {196, 132, 163});  }
      for (int k = 0; k < 7; k++) P("pruned", 29.6f + k * 1.12f + g.range(-.2f, .2f), -21.0f + g.range(-.35f, .35f), g.range(.72f, .95f), g.range(1.30f, 1.60f), {250, 240, 232}); P("open", 28.2f, -20.8f, 1.45f, 2.7f, {225, 214, 208}); P("open", 37.0f, -20.6f, 1.3f, 2.5f, {225, 214, 208});
      // the bed south-east of Low, behind the bronze lamp (276): russet canes, clipped-back yews, lower russet stems at the corner
      for (int k = 0; k < 9; k++) P(k % 4 == 3 ? "haze" : "canes", 16.2f + (k % 5) * .52f + g.range(-.1f, .1f), -39.3f + (k / 5) * 1.25f + g.range(-.15f, .15f), g.range(.62f, .8f), g.range(1.3f, 1.6f), {168, 138, 134}); for (int k = 0; k < 5; k++) P(k == 3 ? "rhodo" : "yew", 19.2f + (k % 3) * 1.15f, -38.9f + (k / 3) * 1.3f, .85f, g.range(1.2f, 1.42f));
      for (int k = 0; k < 6; k++) P(k & 1 ? "canes" : "open", 21.9f + (k % 3) * .55f, -40.6f + (k / 3) * .9f, .48f, g.range(.8f, 1.05f), {214, 174, 153}); for (int k = 0; k < 9; k++) P("cover", g.range(16.6f, 20.5f), g.range(-40.3f, -39.6f), .55f, .16f, {200, 200, 190}); }
}
void lawnCourt(World& w) {
    Rng g(31); auto G = [&](float x, float y) { return w.groundZ(x, y); };
    // chained posts along the lawn's north and east edges
    std::vector<vec2> p; for (int k = -7; k <= 14; k++) p.push_back({71.1f + k * 1.5f, -16.75f}); p.push_back({93.15f, -17.0f}); p.push_back({93.85f, -18.45f}); posts(w, p, true);      // 914, 916, 924, 936
    { MeshBuilder& m = w.st; m.frame({0, 0, 0});
      for (float x : {93.05f, 93.80f}) w.put("trash_campus", {x, -13.30f, G(x, -13.6f)}, x);      // two bins behind the pier (936 to 940)
      m.tint = BLACK;      // the campus map and the blue sign beside the steps: area_lettering.cpp
      rk::hoops(w, {{94.62f, -35.7f}, {94.62f, -19.0f}}, .42f, .157f, 0); m.tint = {}; }      // hoops along the lawn
    for (int k = 0; k < 51; k++) g.f();      // the bed along Buell is in b_buell.cpp; these draws keep the plants below where they were
    // shrubs and benches below Philosophy, by the steps to the bridge; two small yews and a bare shrub at the lawn's corner (936)
    { MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {}; std::vector<vec2> q; for (int k = 0; k <= 14; k++) { const float a = .03f + (PI / 2 - .06f) * k / 14; q.push_back({94.6f - 3.15f * std::cos(a), std::min(-16.55f, -16.6f - 4.75f * std::sin(a))}); } for (vec2 e : {vec2{94.47f, -20.6f}, vec2{94.17f, -18.75f}, vec2{93.62f, -17.42f}, vec2{92.93f, -16.55f}}) q.push_back(e);
      std::vector<uint32_t> v{m.vert({93.1f, -18.6f, G(93.1f, -18.6f) + .02f}, {0, 0, 1}, 93.1f, -18.6f, M_SOIL)}; for (vec2 e : q) v.push_back(m.vert({e.x, e.y, G(std::min(e.x, 94.f), std::min(e.y, -16.9f)) + .02f}, {0, 0, 1}, e.x, e.y, M_SOIL)); for (size_t k = 1; k < v.size(); k++) m.i.insert(m.i.end(), {v[0], v[k], v[k + 1 < v.size() ? k + 1 : 1]}); }      // soil in the corner the white sheet leaves free (b_winter.cpp)
    lilyturf(w, {{91.3f, -16.72f}, {92.85f, -16.72f}, {93.45f, -17.5f}, {93.98f, -18.75f}, {94.25f, -20.3f}, {93.75f, -20.2f}, {93.3f, -18.5f}, {92.6f, -17.6f}, {91.6f, -17.45f}}, .31f, {255, 255, 235}, "goldturf");
    plant(w, "yew", 92.35f, -18.35f, .64f, .92f, {200, 214, 202}); plant(w, "open", 92.75f, -19.65f, 1.15f, 2.0f, {238, 226, 214}); plant(w, "yew", 93.3f, -20.45f, .56f, .80f, {200, 214, 202});
    // the bed round the lamp, between the stair and the steps to the court behind the church (938 to 944)
    lilyturf(w, {{97.75f, -13.15f}, {98.5f, -12.75f}, {99.15f, -12.0f}, {99.6f, -12.2f}, {99.0f, -13.1f}, {97.9f, -13.25f}}, .31f, {255, 255, 235}, "goldturf"); for (vec4 q : {vec4{99.95f, -11.55f, .45f, .40f}, {100.6f, -11.9f, .55f, .50f}, {101.3f, -11.6f, .5f, .55f}}) plant(w, "juniper", q.x, q.y, q.z, q.w); for (vec4 q : {vec4{99.95f, -12.75f, .55f, 1.35f}, {100.7f, -12.4f, .5f, 1.15f}, {102.1f, -11.7f, .8f, 1.7f}}) plant(w, "open", q.x, q.y, q.z, q.w, {214, 180, 150}); for (vec4 q : {vec4{101.5f, -12.75f, .75f, 2.7f}, {102.7f, -12.7f, .85f, 3.1f}, {104.0f, -12.6f, .8f, 2.9f}, {105.4f, -12.5f, .7f, 2.6f}}) plant(w, "arbor", q.x, q.y, q.z, q.w);
    for (int k = 0; k < 12; k++) for (int e = 0; e < 5; e++) g.f();      // draws of the plants that stood here before
    for (int k = 0; k < 16; k++) { g.gauss(); g.gauss(); g.f(); g.f(); } lilyturf(w, {{97.5f, -17.25f}, {96.98f, -17.33f}, {96.55f, -17.6f}, {96.22f, -18.1f}, {96.12f, -18.75f}, {97.2f, -18.75f}, {98.3f, -17.95f}, {99.7f, -17.55f}, {99.7f, -17.2f}}, .31f, {255, 255, 235}, "goldturf");      // the curved bed at the right of the steps: variegated strap leaves in front, dark yews along Philosophy (940, 944)
    lilyturf(w, {{96.05f, -22.0f}, {97.5f, -22.0f}, {97.5f, -25.0f}, {96.05f, -25.0f}}, .27f, {205, 225, 205}); lilyturf(w, {{96.05f, -28.2f}, {97.5f, -28.2f}, {97.5f, -31.3f}, {96.05f, -31.3f}}, .27f, {235, 246, 214}); lilyturf(w, {{96.05f, -34.45f}, {97.5f, -34.45f}, {97.5f, -35.4f}, {96.05f, -35.4f}}, .27f, {235, 246, 214});
    for (int k = 0; k < 9; k++) { g.gauss(); g.f(); g.f(); } { Rng h(938); for (int r = 0; r < 2; r++) for (float y = -18.35f - r * .45f; y > -35.3f; y -= h.range(.80f, 1.0f)) plant(w, "yew", (r ? 99.15f : 98.25f) + h.gauss() * .06f, y, h.range(.52f, .64f), h.range(.52f, .72f), {186, 204, 190}, G(98.4f, y)); }
    // Kent terrace: tables and planters along both sides, balustrades between stone piers at the lawn's corners, bins, ramp to the portico
    const float zk = 45.95f; for (int k = 0; k < 4; k++) g.f(); /* along the hedge: table, tub, table, tub (1230, 1236) */ for (int k = 0; k < 3; k++) { const float x = 58.3f + k * 5.4f, u = x + 2.7f; w.put("box_planter", {u, -62.45f, G(u, -62.45f)}); tubPlant(w, u, -62.45f, G(u, -62.45f), .42f, .74f, float(k)); } for (float x : {60.3f, 65.8f, 71.2f, 75.6f}) { w.put("box_planter", {x + 1.5f, -70.9f, G(x + 1.5f, -70.9f)}); tubPlant(w, x + 1.5f, -70.9f, G(x + 1.5f, -70.9f), .42f, .74f, x); }
    // balustrade and piers stand where the 2017 lidar has them; the piers of 1214 and 1230: spreading base, shaft with a sunk panel on every side, moulded cap, flat block
    MeshBuilder& m = w.st; const float yp = -61.42f; const Tint LS{206, 192, 170}, LD{188, 174, 152}; for (float x : {72.65f, 77.5f, 94.9f}) { const float zb = w.groundZ(x, yp - .9f); m.frame({x, yp, zb}); auto ring = [&](float a, float z0, float b, float z1, Tint t) { m.tint = t; for (int q = 0; q < 4; q++) { m.frame({x, yp, zb}, q * PI / 2); m.quad({-a, -a, z0}, {a, -a, z0}, {b, -b, z1}, {-b, -b, z1}, M_LIMESTONE); } m.frame({x, yp, zb}); };
        ring(.66f, -.9f, .66f, .11f, LD); ring(.66f, .11f, .64f, .12f, LS); ring(.64f, .12f, .59f, .17f, LS); ring(.59f, .17f, .535f, .28f, LS); ring(.535f, .28f, .50f, .31f, LS); ring(.50f, .31f, .50f, 1.00f, LS); ring(.50f, 1.00f, .53f, 1.02f, LS); ring(.53f, 1.02f, .53f, 1.05f, LS); ring(.53f, 1.05f, .60f, 1.13f, LS); ring(.60f, 1.13f, .65f, 1.14f, LS); ring(.65f, 1.14f, .65f, 1.20f, LS); ring(.65f, 1.20f, .56f, 1.215f, LS); ring(.56f, 1.215f, .56f, 1.31f, LS); m.quad({-.56f, -.56f, 1.31f}, {.56f, -.56f, 1.31f}, {.56f, .56f, 1.31f}, {-.56f, .56f, 1.31f}, M_LIMESTONE);
        for (int q = 0; q < 4; q++) { m.frame({x, yp, zb}, q * PI / 2); const float o = .36f, i = .33f, z0 = .41f, z1 = .92f, y = -.512f; m.tint = LS; auto bar = [&](vec2 a, vec2 b, vec2 c, vec2 d) { auto V = [&](vec2 p) { return vec3{p.x, std::max(std::fabs(p.x) / o, std::fabs(p.y - (z0 + z1) / 2) / ((z1 - z0) / 2)) > .99f ? y : -.501f, p.y}; }; m.quad(V(a), V(b), V(c), V(d), M_LIMESTONE); };      // proud at the rim, falling to the face within bar({-o, z0}, {o, z0}, {i, z0 + .03f}, {-i, z0 + .03f}); bar({-i, z1 - .03f}, {i, z1 - .03f}, {o, z1}, {-o, z1}); bar({-o, z0}, {-i, z0 + .03f}, {-i, z1 - .03f}, {-o, z1}); bar({i, z0 + .03f}, {o, z0}, {o, z1}, {i, z1 - .03f});
            m.tint = LD; m.quad({-o, y, z0}, {-o, -.50f, z0}, {o, -.50f, z0}, {o, y, z0}, M_LIMESTONE); m.quad({-o, y, z1}, {o, y, z1}, {o, -.50f, z1}, {-o, -.50f, z1}, M_LIMESTONE); m.quad({-o, y, z0}, {-o, y, z1}, {-o, -.50f, z1}, {-o, -.50f, z0}, M_LIMESTONE); m.quad({o, y, z0}, {o, -.50f, z0}, {o, -.50f, z1}, {o, y, z1}, M_LIMESTONE); } }
    m.frame({0, 0, 0}); m.tint = {200, 188, 170}; { const float a = w.groundZ(75.f, yp - .9f), b = w.groundZ(97.5f, yp - .9f); m.balustrade({73.2f, yp, a}, {77.0f, yp, a}, .98f, M_LIMESTONE); m.balustrade({95.4f, yp, b}, {99.9f, yp, b}, .98f, M_LIMESTONE); for (auto q : {vec3{73.2f, 77.0f, a}, vec3{95.4f, 99.9f, b}}) m.box({q.x, yp - .22f, q.z - 1.f}, {q.y, yp + .22f, q.z + .02f}, M_LIMESTONE, 16); } m.tint = {};
    for (int k = 0; k < 3; k++) { w.put("trash_campus", {74.6f + k * .72f, yp - .66f, G(75.f, yp - .9f)}, 0); w.put("trash_campus", {96.83f + k * .77f, yp - .66f, G(97.6f, yp - .9f)}, 0); } for (float y : {-64.0f, -70.7f}) { float x = y < -65 ? 105.0f : 105.4f; w.put("box_planter", {x, y, G(x, y)}); tubPlant(w, x, y, G(x, y), .42f, .74f, x + y); }
    m.frame({0, 0, 0}); m.tint = STONE; const float ya = -69.30f, yb = -67.77f, xa = 100.2f, xb = 93.8f, zt = KENT_PORTICO, zr = G(xa, -67.8f); m.box({89.4f, -70.6f, 45.3f}, {xb, yb + .15f, zt - .004f}, M_GRANITE, 8 | 16); m.box({78.25f, -59.75f, 45.2f}, {94.15f, -59.52f, 45.6f}, M_GRANITE); /* the bed of the steps down to the lawns */ m.quad({xb, ya, zt}, {xa, ya, zr + .01f}, {xa, yb, zr + .01f}, {xb, yb, zt}, M_CONCRETE); for (float y : {ya, yb}) { m.quad({xa, y + .15f, zr - .2f}, {xb, y + .15f, zr - .2f}, {xb, y + .15f, zt + .16f}, {xa, y + .15f, zr + .16f}, M_GRANITE); m.quad({xb, y - .15f, zr - .2f}, {xa, y - .15f, zr - .2f}, {xa, y - .15f, zr + .16f}, {xb, y - .15f, zt + .16f}, M_GRANITE); m.quad({xb, y - .15f, zt + .16f}, {xa, y - .15f, zr + .16f}, {xa, y + .15f, zr + .16f}, {xb, y + .15f, zt + .16f}, M_GRANITE); m.quad({xa, y - .15f, zr - .2f}, {xa, y + .15f, zr - .2f}, {xa, y + .15f, zr + .16f}, {xa, y - .15f, zr + .16f}, M_GRANITE);
        rk::Rail r = rk::iron(.19f); r.h = .75f; r.barHi = .735f; r.mids = {.07f}; r.barLo = .07f; r.pitch = .76f; r.collide = false; rk::rail(w, {{xa - .30f, y, mixf(zr, zt, .30f / (xa - xb)) + .16f}, {xb, y, zt + .16f}}, r); rk::strip(w, {{xa, y, zr}, {xb, y, zt}}, 1.f); m.frame({0, 0, 0}); /* a post, then three bars, .19 apart (1212) */ m.tint = STONE; }
    // the one pole at the end of the rail (1216): post and emergency telephone come from area_posts.cpp, here the arm with its two cameras
    { const bool post = w.proto("phone_pole") >= 0; const float x = post ? 91.7f : 90.7f, y = post ? -67.25f : -66.5f, z = post ? w.groundZ(x, y) - .20f : zk; m.tint = BLACK; if (!post) m.cyl({x, y, z}, {x, y, z + 2.75f}, .055f, .055f, 10, M_IRON);
      m.box({x - .03f, y - .30f, z + 2.55f}, {x + .03f, y + .30f, z + 2.61f}, M_IRON); for (int e = -1; e <= 1; e += 2) m.box({x - .07f, y + e * .36f - .09f, z + 2.50f}, {x + .07f, y + e * .36f + .09f, z + 2.67f}, M_IRON); }
    m.tint = {};
    // weeping evergreen on the south lawn
    plant(w, "weeping", 60.4f, -55.3f, 3.9f, 3.8f, {255, 255, 255});
}
}
// a square tub hung with ivy and the bare shrub standing in it
void tubPlant(World& w, float x, float y, float z, float half, float h, float seed) {
    Rng g(uint64_t(std::fabs(seed) * 131 + std::fabs(x) * 17 + std::fabs(y) * 29) + 5); ivyTub(w, {x, y, z + h}, 0, half - .05f, half - .05f, h * .78f, 11, uint64_t(g.i(100000)), .52f); plant(w, "open", x, y, .72f + .16f * g.f(), 1.75f + .5f * g.f(), {204, 192, 182}, z + h - .10f);
}
void chapelGrounds(World& w) {
    furniture(w);
    court(w); lowSide(w); lawnCourt(w);
}
