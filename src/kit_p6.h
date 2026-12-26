// Parts of the streets south of the campus (area P6): fences of areaways that follow the slope of the pavement, their newels and gates, cellar windows and guards let into the wall, lamps, bell panels and letter boxes at house doors.
// Seen from outside like every wall: x to the right, y into the wall, z up. Sizes after photographs of 113th and 114th Street (docs/flags/P6.md says which) and the usual sizes of the trade where it says "guess".
#pragma once
#include "world.h"
namespace p6 {
enum Lamp { COACH /* lantern of four panes on a scroll */, JAR /* caged glass under a lintel, hangs */, PACK /* small box with ribbed glass */, SWAN /* enamelled shade on a bent arm */, GLOBE /* white glass ball on a scrolled bracket */ };
enum Fence { SPEAR /* bars with cast heads */, PIPE /* two round rails between posts with balls */ };
void parts(World& w);
void fence(World& w, const std::vector<vec3>& line /* its foot on the pavement, corner to corner */, Tint kerb, int gate = -1 /* the length that has a gate in it */, bool wall0 = true, bool wall1 = true /* its ends stand at a wall: no newel */, int kind = SPEAR);
void lamp(World& w, vec3 p, float yaw, int kind, Tint t = {30, 31, 32}, float lm = 520);      // with its light, which burns by the evening only
void bells(World& w, vec3 p, float yaw, int names);      // plate of a door telephone: a grille and one button (0) or rows of them
void letterbox(World& w, vec3 p, float yaw, Tint t);
void drain(World& w, vec3 p);
inline std::vector<vec2>& laid() { static std::vector<vec2> v; return v; }      // cellar hatches let into the pavement of these streets (area_p6_courts.cpp)
inline bool hatchNear(const World& w, vec2 c) { for (vec2 q : laid()) if (length(q - c) < 2.4f) return true; const int k = w.proto("sh_hatch"); if (k >= 0) for (auto& i : w.inst[size_t(k)]) if (length(vec2{i.p.x - c.x, i.p.y - c.y}) < 2.4f) return true; return false; }
}
