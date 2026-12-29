// Posts of the campus that belong to no building: emergency telephones, camera poles, bicycle bollards, direction boards, small signs, floodlights in the beds.
// Models: tools/blender/b_posts.py. Places and heights were triangulated in the walking tour (the second stands beside each).
#include "campus.h"
#include "bays.h"
#include <algorithm>
namespace {
bool has(World& w, const char* n) { return w.proto(n) >= 0; }
void put(World& w, const char* n, float x, float y, float deg = 0, Tint t = {}, float s = 1) { if (has(w, n)) w.put(n, {x, y, w.groundZ(x, y)}, deg * PI / 180, 0, 0, t, s); }
const Tint BLACK{34, 35, 37}, GREY{118, 124, 126};
// the box hangs on the -Y side of its pole; the blue strobe throws a little light once it is dark
void phone(World& w, float x, float y, float deg, const Tint* pole, float dz = 0, bool lamp = true) { if (pole) put(w, "phone_pole", x, y, deg, *pole); if (has(w, "phone_box")) w.put("phone_box", {x, y, w.groundZ(x, y) + dz}, deg * PI / 180, 0, 0, {}, 1.1f); if (lamp && has(w, "phone_lamp")) w.put("phone_lamp", {x, y, w.groundZ(x, y) + dz}, deg * PI / 180, 0, 0, {}, 1.1f); }      // body .53 x .29
// street poles that the film corrects, after streets() of props.cpp has set them out by rule
void avenue(World& w) {
    const int id = w.proto("nyc_lamp"); if (id < 0) return; auto& I = w.inst[size_t(id)]; vec3 arm{0, -2.1f, 8.8f}; float lm = 0; Light keep{};
    auto drop = [&](auto test) { for (size_t k = 0; k < I.size();) { const Inst q = I[k]; if (!test(q.p)) { k++; continue; } for (size_t j = 0; j < w.lights.size(); j++) { vec3 d = w.lights[j].p - q.p; if (length(vec2{d.x, d.y}) < 4 && d.z > 7 && d.z < 12) { keep = w.lights[j]; lm = keep.lumens; const float c = std::cos(q.yaw), s = std::sin(q.yaw); arm = {d.x * c + d.y * s, -d.x * s + d.y * c, d.z}; w.lights.erase(w.lights.begin() + long(j)); break; } } I.erase(I.begin() + long(k)); } };
    drop([](vec3 p) { return p.x > 140 && p.x < 147 && p.y > -84 && p.y < -74; });               // 1040: no lamp beside the bus shelter
    // 1040: at Amsterdam and 116th black ornamental poles on three corners carry the lamps and the signals, 9.0 m in the lidar
    if (int sg = w.proto("nyc_signal"); sg >= 0 && has(w, "avenue_pole") && has(w, "avenue_pole_b")) {
        auto corner = [](vec3 p) { return p.x > 118 && p.x < 156 && std::fabs(p.y + 104.7f) < 16; }; drop(corner); auto& G = w.inst[size_t(sg)]; auto south = [](vec3 p) { return p.x < 130 && p.y < -104.7f; };
        G.erase(std::remove_if(G.begin(), G.end(), [&](const Inst& q) { return corner(q.p) && !south(q.p); }), G.end());
        for (Inst& q : G) if (corner(q.p)) { q.p = {123.35f, -117.85f, w.groundZ(123.35f, -117.85f)}; q.scale *= .85f; }      // the south-west corner has only a signal of 5 m (lidar)
        auto pole = [&](const char* n, float x, float y, float s) { w.put(n, {x, y, w.groundZ(x, y)}, s * PI / 2, 0, 0, {}, .95f); if (lm > 0) { Light l = keep; l.p = {x + s * 2.9f, y, w.groundZ(x, y) + 7.6f}; l.from = .02f; w.lights.push_back(l); } };      // s: 1 reaches east, -1 west; still dark at 1040
        pole("avenue_pole", 123.5f, -97.5f, 1); pole("avenue_pole", 143.4f, -114.1f, -1); pole("avenue_pole_b", 142.9f, -91.1f, -1); put(w, "crossing_sign", 123.5f, -97.5f, 180);
    }
    w.trees.erase(std::remove_if(w.trees.begin(), w.trees.end(), [](const Tree& t) { return t.p.x > 162 && t.p.x < 195 && t.p.y > -118 && t.p.y < -114; }), w.trees.end());      // of the five ginkgos in the census only the first is left before the corner house (September, 736 s)
    // the film of September (736 to 804 s): the same black standards all along the avenue beside the campus; north of the bridge two of them carry signals over the lanes
    if (int al = w.proto("avenue_lamp"); al >= 0 && has(w, "avenue_mast") && w.proto("nyc_lamp") >= 0) {
        auto black = [&](const char* n, float x, float y, float s) { w.put(n, {x, y, w.groundZ(x, y)}, s * PI / 2, 0, 0, {}, .95f); if (lm > 0) { Light l = keep; l.p = {x + s * 2.9f, y, w.groundZ(x, y) + 7.6f}; w.lights.push_back(l); } };
        auto row = [](vec3 p) { return p.x > 118 && p.x < 156 && p.y > -470 && p.y < 212 /* black down to 112th (oct23 540, 612) */ && std::fabs(p.y + 104.7f) > 17; }; std::vector<vec3> at; for (auto& q : w.inst[size_t(w.proto("nyc_lamp"))]) if (row(q.p)) at.push_back(q.p); drop(row);
        for (vec3 p : at) if (p.y < -24 || p.y > 24) black("avenue_lamp", p.x, p.y, p.x < 133 ? 1.f : -1.f);
        black("avenue_mast", 143.6f, -4.7f, -1); put(w, "sign_speed", 143.6f, -4.84f, 0, {}, .9f); if (int k = w.proto("sign_speed"); k >= 0 && !w.inst[size_t(k)].empty()) w.inst[size_t(k)].back().p.z = w.groundZ(143.6f, -4.84f) + 3.5f; /* sept 804: the speed limit faces the traffic from the bridge */ black("avenue_mast", 123.4f, -7.f, 1); black("avenue_lamp", 123.4f, 4.5f, 1);
    }
    drop([](vec3 p) { return std::fabs(p.x) < 118 && p.y < -270 && p.y > -281; });                // 1638: 114th Street has its lamps on the library's side, with banners
    for (int k = -2; k <= 2; k++) { const float x = 40.1f + 34 * k, y = -264.75f; if (has(w, "pole_banner")) put(w, "pole_banner", x, y); put(w, "nyc_lamp", x, y); if (lm > 0) { keep.p = vec3{x, y, w.groundZ(x, y)} + arm; w.lights.push_back(keep); } }
}
void build(World& w) {
    if (int id = w.proto("phone_pole"); id >= 0) for (auto& l : w.protos[size_t(id)].lod) for (auto& v : l.v) if (v.mat == M_PAINT) v.ex[1] = 255;      // takes the paint of the instance
    avenue(w);
    phone(w, -55.6f, 132.5f, 58, nullptr, .10f);                                                      // 508: strapped to a lamp of the Pupin plaza
    phone(w, -10.2f, -129.35f, 140, nullptr);                                                     // 1854 to 1880: on the lamp at the corner of the west South Lawn, behind the bins
    phone(w, 43.2f, -234.5f, 105, &GREY);                                                        // 1608: behind the hedge at the library's side
    put(w, "call_post", 91.7f, -67.25f, 180); phone(w, 91.7f, -67.25f, 180, nullptr, 0, false);                // 1216, sept 700: at the end of Kent's area rail, cameras and lamp on the post's head
    put(w, "camera_pole", -97.45f, -185.35f, 90); phone(w, -97.45f, -185.35f, 90, nullptr, -.05f);    // 1964: Furnald's south-east corner
    if (has(w, "camera_tree")) { w.put("camera_tree", {-54.46f, 99.97f, 46.2f}, 40 * PI / 180); MeshBuilder& b = w.st; b.tint = {52, 54, 58}; b.cyl({-54.46f, 99.97f, 43.9f}, {-54.46f, 99.97f, 46.25f}, .055f, .055f, 12, M_IRON); b.tint = {}; } put(w, "camera_tree", 38.3f, -122.8f, 100);       // 476: beside the stair down to the loading way; 1318: in the bed below the Low Plaza wall
    { MeshBuilder& b = w.st; const vec2 q{12.05f, 59.0f}; const float z = w.groundZ(q.x, q.y); b.tint = {24, 26, 28}; b.lathe({{.057f, -.10f}, {.057f, .715f}, {.050f, .742f}, {.030f, .757f}, {.0f, .762f}}, 20, {q.x, q.y, z}, M_PAINT); b.tint = {}; }      // one short round post of black steel in the lawn before Uris (sept 1224, 1226)
    // bicycle bollards
    for (float x : {-22.35f, -21.23f, -20.12f, -19.0f, 18.3f, 19.35f, 20.4f, 21.45f}) put(w, "bike_post", x, -202.94f, 0);      // 236, 274; kid 2270, 2588: close along the parapet of the library's terrace, at both its ends
    for (float y : {80.15f, 78.8f, 77.5f, 76.2f}) { MeshBuilder& b = w.st; const float z = w.groundZ(-42.1f, y); b.tint = {214, 212, 204}; b.box({-42.42f, y - .30f, z - .05f}, {-41.82f, y + .30f, z + .012f}, M_CONCRETE, 16); b.tint = {}; put(w, "bike_post", -42.1f, y, 90); w.inst[size_t(w.proto("bike_post"))].back().p.z = z + .012f; }      // 464, 466: on small pads of new concrete before the door in Uris's west wall
    put(w, "bike_post", 42.50f, 124.55f, 90);      // 700: one, beside the pier under the bridge between Mudd and Fairchild
    for (float x : {-73.3f, -74.65f, -75.95f, -77.25f}) put(w, "bike_post", x, 74.32f, 90);      // kid 770: Havemeyer, on the stone band
    put(w, "bike_post", 77.2f, 74.75f, 45);      // 792: Schermerhorn
    for (float y : {-172.3f, -173.1f, -173.9f, -174.7f}) put(w, "bike_post", -95.6f, y, 0);      // kid 2670, 2720: Furnald, south of the steps
    for (float x : {-101.7f, -103.5f, -105.3f, -107.1f, -108.9f}) put(w, "bike_post", x, -189.86f, 90);      // kid 2740: lane between Furnald and Lerner, by the granite wall
    for (float y : {-217.4f, -219.3f}) put(w, "bike_post", -53.75f, y, 0);      // kid 2610: Lerner's wall; how far south is a guess
    for (float x : {-71.3f, -70.1f}) put(w, "bike_post", x, 180.9f, 90);      // kid 960: Pupin's south wall
    for (float x : {58.3f, 60.7f, 63.3f, 64.55f, 68.65f}) put(w, "bike_post", x, -138.25f, 90);                                      // 1356: on Hamilton's south pads
    // direction boards and signs
    if (has(w, "map_stand")) { w.put("map_stand", {130.25f, -24.2f, 48.52f}, -PI / 2); w.put("map_stand", {93.0f, -18.8f, 45.2f}, -87 * PI / 180); } put(w, "map_stand", -44.0f, 151.9f, 45, {}, .78f); put(w, "map_stand", 35.95f, 44.45f, 27);      // 984, 516, 362, 936
    put(w, "arrow_stand", 87.75f, -139.95f, -20); put(w, "arrow_stand", 92.7f, -141.9f, -12); put(w, "cone_sign", -96.2f, -143.65f, 37);      // 944, 896, 1410, 1920; the posts that open the doors: pushplates.cpp
    for (auto& P : w.protos) if (P.name == "bus_shelter") for (auto& l : P.lod) for (auto& v : l.v) if (v.c[0] == 188 && v.p.z > 2.6f) v.ex[2] = unpackN(v.n).z < -.5f ? 170 : 250;      // frosted glass of the roof: its baked shade was that of the closed box
    // black floodlights on stakes at every second tree of College Walk's beds (photographs of November and December 2026)
    { std::vector<vec3> t[4]; for (auto& q : w.trees) if (std::fabs(q.p.x) > 47 && std::fabs(q.p.x) < 113 && (std::fabs(q.p.y + 98) < 3.6f || std::fabs(q.p.y + 111.5f) < 3.6f)) t[(q.p.x > 0) + 2 * (q.p.y > -104.7f)].push_back(q.p);
      for (int k = 0; k < 4; k++) { std::sort(t[k].begin(), t[k].end(), [](const vec3& a, const vec3& b) { return a.x < b.x; }); for (size_t i = 0; i < t[k].size(); i += 2) { const float s = k > 1 ? 1.f : -1.f, x = t[k][i].x + .35f, y = t[k][i].y + s * 1.05f; if (!walkbay::in(x, y, .5f)) put(w, "tree_spot", x, y, s > 0 ? 180.f : 0.f); } } }      // on the side of the walk
}
static Own reg({}, build, 1);
}  // namespace
