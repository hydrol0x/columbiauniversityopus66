#pragma once
float servesBy(bool shadow);      // lists.cpp: how far a version of a thing serves, as a share of what it was made for; who asks for versions (nearby.cpp) has to ask as they are chosen
#include "core.h"
// boxes against planes and points
inline void frustum(const mat4& m, vec4 p[6]) { for (int k = 0; k < 6; k++) { int r = k / 2; float s = k & 1 ? -1.f : 1.f; p[k] = {m.at(3, 0) + s * m.at(r, 0), m.at(3, 1) + s * m.at(r, 1), m.at(3, 2) + s * m.at(r, 2), m.at(3, 3) + s * m.at(r, 3)}; } }
inline bool seen(const vec4 p[6], vec3 lo, vec3 hi, int skip = -1) { for (int k = 0; k < 6; k++) { if (k == skip) continue; float d = p[k].x * (p[k].x > 0 ? hi.x : lo.x) + p[k].y * (p[k].y > 0 ? hi.y : lo.y) + p[k].z * (p[k].z > 0 ? hi.z : lo.z) + p[k].w; if (d < 0) return false; } return true; }
void vtxLayout();      // render.cpp: how the corners of all meshes lie in memory
inline float boxDist(vec3 e, vec3 lo, vec3 hi) { vec3 d{std::max(0.f, std::max(lo.x - e.x, e.x - hi.x)), std::max(0.f, std::max(lo.y - e.y, e.y - hi.y)), std::max(0.f, std::max(lo.z - e.z, e.z - hi.z))}; return length(d); }
