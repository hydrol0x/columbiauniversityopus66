// Posts of the campus that belong to no building: emergency telephones, camera poles, bicycle bollards, direction boards, small signs, floodlights in the beds.
// Models: tools/blender/b_posts.py. Places and heights were triangulated in the walking tour (the second stands beside each).
#include "campus.h"
namespace {
bool has(World& w, const char* n) { return w.proto(n) >= 0; }
void put(World& w, const char* n, float x, float y, float deg = 0, Tint t = {}, float s = 1) { if (has(w, n)) w.put(n, {x, y, w.groundZ(x, y)}, deg * PI / 180, 0, 0, t, s); }
const Tint BLACK{34, 35, 37}, GREY{118, 124, 126};
// the box hangs on the -Y side of its pole; the blue strobe throws a little light once it is dark
void phone(World& w, float x, float y, float deg, const Tint* pole) { if (pole) put(w, "phone_pole", x, y, deg, *pole); put(w, "phone_box", x, y, deg); }
void build(World& w) {
    if (int id = w.proto("phone_pole"); id >= 0) for (auto& l : w.protos[size_t(id)].lod) for (auto& v : l.v) if (v.mat == M_PAINT) v.ex[1] = 255;      // takes the paint of the instance
    phone(w, -55.6f, 133.6f, 58, nullptr);                                                       // 508: strapped to a lamp of the Pupin plaza
    phone(w, 43.2f, -234.5f, 105, &GREY);                                                        // 1608: behind the hedge at the library's side
    phone(w, 94.7f, -65.4f, 180, &BLACK);                                                        // 1216: at the end of Kent's area rail
    put(w, "camera_pole", -97.45f, -185.35f, 90); put(w, "phone_box", -97.45f, -185.35f, 90);    // 1964: Furnald's south-east corner
    put(w, "camera_tree", -53.9f, 98.9f, 40); put(w, "camera_tree", 38.3f, -122.8f, 100);       // 476: beside the stair down to the loading way; 1318: in the bed below the Low Plaza wall
    // bicycle bollards
    for (float x : {-23.4f, -22.3f, -21.2f, -20.2f, -19.1f, -18.0f}) put(w, "bike_post", x, -205.0f, 90);      // 1740 and 1800: along the library's terrace wall
    for (float y : {-145.45f, -146.2f, -146.93f, -147.65f}) put(w, "bike_post", -52.0f, y);                            // 1880
    for (float x : {65.1f, 70.25f}) put(w, "bike_post", x, -137.56f, 90);                                      // 1360: on Hamilton's south pads
    // white tapering flagpole at Journalism's south-east corner (1876 to 1880; its shadow in the aerial), twin of the two in area_southeast.cpp
    { MeshBuilder& m = w.st; const float x = -52.8f, y = -143.4f; m.frame({x, y, w.groundZ(x, y)}); m.tint = {236, 238, 240}; m.lathe({{.16f, -.05f}, {.16f, .04f}, {.12f, .10f}, {.085f, .12f}, {.082f, 2.6f}, {.045f, 7.62f}, {.06f, 7.64f}, {.03f, 7.68f}}, 16, {0, 0, 0}, M_PAINT); m.sphere({0, 0, 7.76f}, {.085f, .085f, .085f}, 12, M_PAINT); m.tint = {150, 152, 154}; m.box({-.03f, -.12f, 1.15f}, {.03f, -.06f, 1.30f}, M_IRON); m.tint = {}; m.frame({0, 0, 0}); }
    // direction boards and signs
    put(w, "map_stand", 129.0f, -20.3f, 0); put(w, "map_stand", -44.0f, 151.9f, 45); put(w, "map_stand", 38.0f, 44.4f, 12); put(w, "map_stand", 95.2f, -18.5f, -87);      // 984, 516, 362, 936
    put(w, "access_post", 96.6f, -17.3f, -89); put(w, "arrow_stand", 65.9f, -1.0f, -126); put(w, "arrow_stand", 87.75f, -139.95f, -20); put(w, "arrow_stand", 92.7f, -141.9f, -12); put(w, "cone_sign", -96.3f, -143.2f, 37); put(w, "lawn_light", 47.3f, 150.6f);      // 944, 896, 1410, 1920, 684
    // floodlights on stakes at the feet of the old trees of College Walk (1290 to 1300)
    for (auto& t : w.trees) if (t.dbh > .33f && std::fabs(t.p.x) > 47 && std::fabs(t.p.x) < 113 && (std::fabs(t.p.y + 98) < 3.6f || std::fabs(t.p.y + 111.5f) < 3.6f)) { const float s = t.p.y > -104.7f ? -1.f : 1.f, y = t.p.y + s * 1.25f; put(w, "tree_spot", t.p.x + .35f, y, s > 0 ? 0.f : 180.f); }
}
static Own reg({}, build, 1);
}  // namespace
