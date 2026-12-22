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
    phone(w, -55.6f, 133.6f, 58, nullptr);                                                       // 508: strapped to a lamp of the Pupin plaza
    phone(w, 43.2f, -234.5f, 105, &GREY);                                                        // 1608: behind the hedge at the library's side
    phone(w, 94.7f, -65.4f, 180, &BLACK);                                                        // 1216: at the end of Kent's area rail
    put(w, "camera_pole", -97.45f, -185.35f, 90); put(w, "phone_box", -97.45f, -185.35f, 90);    // 1964: Furnald's south-east corner
    // bicycle bollards
    for (float x : {-23.4f, -22.3f, -21.2f, -20.2f, -19.1f, -18.0f}) put(w, "bike_post", x, -205.0f, 90);      // 1740 and 1800: along the library's terrace wall
    for (float y : {-145.45f, -146.13f, -146.81f}) put(w, "bike_post", -51.72f, y);                            // 1880
    for (float x : {65.1f, 70.25f}) put(w, "bike_post", x, -137.56f, 90);                                      // 1360: on Hamilton's south pads
    // direction boards and signs
    put(w, "map_stand", 129.0f, -20.3f, 0); put(w, "map_stand", -44.0f, 151.9f, 45); put(w, "map_stand", 38.0f, 44.4f, 12); put(w, "map_stand", 95.2f, -18.5f, -87);      // 984, 516, 362, 936
    put(w, "access_post", 96.6f, -17.3f, -89); put(w, "arrow_stand", 65.9f, -1.0f, -126); put(w, "cone_sign", -96.3f, -143.2f, 37); put(w, "lawn_light", 47.3f, 150.6f);      // 944, 896, 1920, 684
    // floodlights on stakes at the feet of the old trees of College Walk (1290 to 1300)
    for (auto& t : w.trees) if (t.dbh > .33f && std::fabs(t.p.x) > 47 && std::fabs(t.p.x) < 113 && (std::fabs(t.p.y + 98) < 3.6f || std::fabs(t.p.y + 111.5f) < 3.6f)) { const float s = t.p.y > -104.7f ? -1.f : 1.f, y = t.p.y + s * 1.25f; put(w, "tree_spot", t.p.x + .35f, y, s > 0 ? 0.f : 180.f); }
}
static Own reg({}, build, 1);
}  // namespace
