// The endless stacks behind the door in Butler's circulation hall (docs/INTERIORS.md, "Stacks"): the measures that the room (in_stacks.cpp), the running program (stacks.inl) and the walker share.
// One pattern of shelves, aisles and cross aisles repeats every PX metres east and PY metres north. Ranges run north and south; the numbers below are metres from the corner OX, OY of the middle repeat, which lies under a range and in the middle of a cross aisle.
#pragma once
#include <vector>
#include "core.h"
namespace stacks {
constexpr float DEEP = 200;      // so far under the hall
constexpr float PITCH = 1.36f, SEC = .915f, WAY = 1.2f /* breadth of a cross aisle */, PX = 12 * PITCH, PY = 14 * SEC + 2 * WAY, OX = 1.15f, OY = -237.6f, FL = 47.90f - DEEP, H = 2.25f;
constexpr float BY[4] = {WAY / 2, WAY / 2 + 8 * SEC, WAY * 1.5f + 8 * SEC, WAY * 1.5f + 14 * SEC};      // the ranges: from [0] to [1] and from [2] to [3]
constexpr float CROSSB = WAY + 8 * SEC;      // middle of the second cross aisle; the first is at 0
constexpr float DOORX = 5.5f * PITCH /* middle of the way in, OX + this = 8.63 */, COREX0 = DOORX - 1.0f, COREX1 = DOORX + 1.0f, COREY1 = WAY / 2 + 5 * SEC, DARKY = 4.5f /* the oak leaves at its end, north -233.10 */, PASS = .70f /* half its breadth */, MOUTH = .50f /* half the doorway into the stacks */;
struct Bulb { float x, y; bool cross; };
inline const std::vector<Bulb>& bulbs() {      // the lamps of one repeat
    static const std::vector<Bulb> L = [] { std::vector<Bulb> l; for (int i = 0; i < 12; i++) { const float x = (i + .5f) * PITCH; for (float y : {BY[0] + 2 * SEC, BY[0] + 6 * SEC, (BY[2] + BY[3]) / 2}) if (!(i == 5 && y < COREY1)) l.push_back({x, y, false}); if (i % 3 == 2) l.push_back({x, 0, true}), l.push_back({x, CROSSB, true}); } return l; }(); return L;
}
inline uint32_t hash(int a, int b, int c, int d = 0) { uint32_t h = uint32_t(a) * 0x9E3779B1u ^ uint32_t(b) * 0x85EBCA77u ^ uint32_t(c) * 0xC2B2AE3Du ^ uint32_t(d) * 0x27D4EB2Fu; h ^= h >> 15; h *= 0x2C1B3C6Du; h ^= h >> 12; h *= 0x297A2D39u; return h ^ h >> 15; }
inline float part(uint32_t h) { return float(h >> 8) * (1.f / 16777216.f); }
inline bool wayOut(int a, int b) { return (!a && !b) || part(hash(a, b, 77)) < .24f; }      // in which repeats the door leads back to the hall; in all others it is shut
}
namespace inside { vec3 stacksStep(vec3 feet, bool& seam); }      // once a picture: by how much the walker is to be put elsewhere; seam: everything that remembers where he was goes with him, and nobody sees it
