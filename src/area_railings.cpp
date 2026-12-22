// Railings that belong to the grounds rather than to one building: the chained posts round the lawns of Low Plaza and College Walk. Lines from the leaf-off
// aerial, spacing and heights from seconds 100, 108, 120, 162, 1254 and 1266 of the walking tour. The kit is in railkit.h.
#include "campus.h"
#include "railkit.h"
namespace {
void lawns(World& w) {
    using V = std::vector<vec2>; auto mir = [](V p) { for (auto& q : p) q.x = -1 - q.x; return p; };
    // College Walk: four lawns by the plaza and the four long tree beds
    for (float y : {-101.14f, -114.64f}) for (auto e : {vec2{-41.94f, -5.66f}, vec2{4.66f, 40.84f}, vec2{-112.64f, -49.36f}, vec2{47.76f, 112.64f}}) rk::chainLoop(w, {{e.x, y}, {e.y, y}, {e.y, y + 6.28f}, {e.x, y + 6.28f}}, true, 1.86f);      // just inside the kerbs of gate.cpp
    // Low Plaza: the lawns between the fountains and the stairs to Dodge and Kent
    const V L[] = {{{-40.35f, -69.0f}, {-33.05f, -69.0f}, {-33.05f, -61.85f}, {-37.85f, -61.85f}, {-38.35f, -64.1f}, {-39.4f, -64.72f}, {-40.35f, -64.8f}}, {{-31.35f, -69.0f}, {-27.62f, -69.0f}, {-26.25f, -67.6f}, {-23.95f, -66.75f}, {-23.95f, -61.85f}, {-31.35f, -61.85f}},
                   {{-38.85f, -80.4f}, {-33.05f, -80.4f}, {-33.05f, -73.35f}, {-38.85f, -73.35f}}, {{-31.35f, -80.4f}, {-23.95f, -80.4f}, {-23.95f, -75.75f}, {-26.25f, -74.9f}, {-27.62f, -73.35f}, {-31.35f, -73.35f}}, {{-49.6f, -81.5f}, {-42.25f, -81.5f}, {-42.25f, -73.9f}, {-49.6f, -73.9f}}};
    for (auto& p : L) { rk::chainLoop(w, p, true, 1.80f); rk::chainLoop(w, mir(p), true, 1.80f); }
}
void build(World& w) { lawns(w); }
}  // namespace
static Own reg({}, build, 1);
