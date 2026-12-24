// A patch of short blades (grass0 to grass2) laid along the ground it grows on: 70 cm across and only a finger high, it would half float and half sink on any slope if it stayed level.
#pragma once
#include "world.h"

inline void tuft(World& w, int id, vec3 p, vec3 n /* of the ground, not normalised, upwards or downwards */, Tint t, float scale, float yaw, float seed) {
    w.put(id, p, yaw, 0, 0, t, scale, seed); if (std::fabs(n.z) < 1e-6f || w.inst[size_t(id)].empty()) return;
    auto& e = w.inst[size_t(id)].back().ex; auto code = [&](float s) { return uint8_t(clampf(std::round(128 - s / n.z * 100), 1, 255)); }; e[2] = code(n.x); e[3] = code(n.y);      // gbuffer.vert shears everything of this kind by them
}
inline vec3 lieOf(const World& w, float x, float y) { const float r = .3f; return {w.groundZ(x - r, y) - w.groundZ(x + r, y), w.groundZ(x, y - r) - w.groundZ(x, y + r), 2 * r}; }
