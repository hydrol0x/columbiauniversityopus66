// Flat roofs of the halls north of 120th Street: laid with the coated-felt material and noted for area_unionroofs.cpp, which sets vents and ducts on them.
#pragma once
#include "world.h"
#include "gothic.h"
namespace un {
struct Deck { std::vector<vec2> p; float z; bool old; std::vector<vec4> keep; };      // keep: lift houses and plant already standing there, x0 y0 x1 y1
inline std::vector<Deck>& decks() { static std::vector<Deck> d; return d; }
const Tint COAT_SILVER{142, 145, 146}, COAT_WHITE{164, 163, 157}, COAT_GREY{112, 110, 106}, COAT_TAR{70, 68, 65};
inline void deck(World& w, const std::vector<vec2>& p, float z, Tint t, bool old = false, std::vector<vec4> keep = {}) {
    std::vector<int> id(p.size()), out; for (size_t k = 0; k < id.size(); k++) id[k] = int(k); gth::earcut(p, id, out); auto& b = w.st; b.frame({0, 0, 0}); b.tint = t;
    for (size_t k = 0; k + 2 < out.size(); k += 3) { vec2 q = p[size_t(out[k])], r = p[size_t(out[k + 1])], s = p[size_t(out[k + 2])]; if (cross(r - q, s - q) < 0) std::swap(r, s); b.tri({q.x, q.y, z}, {r.x, r.y, z}, {s.x, s.y, z}, M_CITYROOF); } b.tint = {}; decks().push_back({p, z, old, std::move(keep)}); }
inline void deck(World& w, float x0, float y0, float x1, float y1, float z, Tint t, bool old = false, std::vector<vec4> keep = {}) { deck(w, {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}, z, t, old, std::move(keep)); }
}
