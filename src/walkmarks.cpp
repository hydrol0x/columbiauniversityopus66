// What lies on the flags of the sidewalks off the campus: cracks, single flags cast anew or worn dark, patches of asphalt and cement, covers, broken corners, stains, gum where people wait, and the flags that roots have
// moved. Every mark is set by what is known of the place (the flags of paving.bin, trees, doors, stops, hydrants) and the rest is drawn by lot from the flag's own place; shaders/marks.glsl draws them.
// Measures: flags of five feet with tooled joints (City standard), about one in twelve cracked, one in forty mended.
#include "markings.h"
#include "core.h"
#include <cmath>
void eachFlag(const std::function<void(const std::vector<vec2>&)>& f);      // paving_slabs.cpp
namespace {
enum { COVER = 3, PATCH = 5, CRACK = 6, GUM = 7, ROOTS = 8, STAIN = 9, CORNER = 10 };
struct Lot { uint32_t h; explicit Lot(vec2 p, uint32_t n = 0) { h = uint32_t(int(std::floor(p.x * 8 + .5f)) * 73856093) ^ uint32_t(int(std::floor(p.y * 8 + .5f)) * 19349663) ^ (n * 83492791u); next(); next(); }
    uint32_t next() { h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 2654435761u; h ^= h >> 16; return h; } float f() { return float(next() >> 8) / 16777216.f; } float range(float a, float b) { return a + (b - a) * f(); } };
vec2 around(float a) { return {std::cos(a), std::sin(a)}; }
bool street(vec2 p) { return !(p.x > -117.5f && p.x < 118.5f && p.y > -262.5f && p.y < 200.5f) && p.x > -540 && p.x < 460 && p.y > -930 && p.y < 975; }      // the campus is swept and mended: shaders/gbuffer.frag, wear()
}
void walkMarks(World& w, const WalkPut& out) {
    int n[8] = {}; auto put = [&](vec2 o, vec2 d, float hu, float hv, int kind, vec4 a, vec4 b, int layer) { b.w = 1; out(o, d, hu, hv, kind, a, b, layer); };
    auto stain = [&](vec2 c, float a, float r, float s, float tone, int type) { put(c, around(a), r, r * s, STAIN, {tone, float(type), 0, 0}, {}, 3); n[4]++; };
    auto gum = [&](vec2 c, vec2 along, float hx, float hy, float many) { if (street(c)) { put(c, along, hx, hy, GUM, {many, 0, 0, 0}, {}, 1); n[5]++; } };
    // flags moved by roots: under old trees more often and more
    std::vector<vec3> roots; for (auto& t : w.trees) { const vec2 p{t.p.x, t.p.y}; if (!street(p) || t.dbh < .16f) continue; Lot l(p, 5); const float old = clampf((t.dbh - .15f) / .45f, 0, 1); if (l.f() > .30f + .55f * old) continue; const float R = 2.3f + 1.5f * old, k = clampf(l.range(.35f, .8f) + .4f * old, 0, 1); put(p, {0, 1}, R, R, ROOTS, {k, 0, 0, 0}, {}, 1); roots.push_back({p.x, p.y, R * .75f}); n[6]++; }
    auto lifted = [&](vec2 c) { for (auto& r : roots) if (length(vec2{r.x, r.y} - c) < r.z) return true; return false; };
    eachFlag([&](const std::vector<vec2>& P) {
        if (P.size() != 4) return; const vec2 c = (P[0] + P[1] + P[2] + P[3]) * .25f; if (!street(c)) return; const vec2 e = P[1] - P[0], v = P[3] - P[0]; const float A = length(e), B = length(v); if (A < .7f || B < .7f || A > 2.6f || B > 2.6f || std::fabs(dot(e, v)) > .06f * A * B) return;
        const vec2 u = e * (1 / A), q{-u.y, u.x}; const float sg = dot(v, q) < 0 ? -1.f : 1.f; const float hx = A / 2, hy = B / 2; auto at = [&](float x, float y) { return c + u * x + q * y; }; Lot l(c); (void)sg; const bool root = lifted(c);
        // one flag alone in another mix or of another age. The mark covers it up to its joints
        const float age = l.f(); bool fresh = false; if (age < .030f) { fresh = true; put(c, q, hx - .009f, hy - .009f, PATCH, {l.range(1.14f, 1.36f), 0, 0, 0}, {.0010f, 0, 0, 0}, 0); n[1]++; } else if (age < .105f) { put(c, q, hx - .007f, hy - .007f, PATCH, {l.range(.66f, .84f), 0, 0, 0}, {-.0012f, 0, 0, 0}, 0); n[1]++; }
        // cracks: from joint to joint, across a corner, or two that meet
        auto crack = [&](vec2 a, vec2 b) { const vec2 d = b - a; const float L = length(d); if (L < .15f) return; put((a + b) * .5f, d * (1 / L), l.range(.030f, .062f), L / 2 + .004f, CRACK, {l.range(.0034f, .0075f), 0, 0, 0}, {}, 2); };
        const float ck = l.f(), how = l.f(); if (!fresh && ck < (root ? .16f : .047f)) { n[0]++; const bool turn = l.f() < .5f; auto T = [&](float x, float y) { return turn ? at(y / hy * hx, x / hx * hy) : at(x, y); };
            if (how < .55f) { const float a = l.range(-.55f, .55f) * hx, b = a + l.range(-.30f, .30f) * hx; crack(T(a, -hy), T(b, hy)); if (how < .14f) { const float t = l.range(-.4f, .4f), s = l.f() < .5f ? -1.f : 1.f; crack(T(mixf(a, b, t * .5f + .5f), t * hy), T(s * hx, clampf(t + l.range(-.5f, .5f), -.9f, .9f) * hy)); } }
            else { const float s = l.f() < .5f ? -1.f : 1.f, r = l.f() < .5f ? -1.f : 1.f; crack(at(s * hx, r * hy * l.range(-.1f, .55f)), at(s * hx * l.range(-.1f, .55f), r * hy)); } }
        // a corner gone
        if (!fresh && l.f() < (root ? .07f : .022f)) { const float s = l.f() < .5f ? -1.f : 1.f, r = l.f() < .5f ? -1.f : 1.f; const vec2 d = u * (-s) /* into the flag */, o = at(s * hx, r * hy); /* the frame of a mark is right-handed: x = (d.y, -d.x) */ const vec2 x{d.y, -d.x}; if (dot(x, c - o) > 0) { put(o, d, l.range(.05f, .17f), l.range(.05f, .19f), CORNER, {}, {}, 2); n[2]++; } else { const vec2 d2 = q * (-r), x2{d2.y, -d2.x}; if (dot(x2, c - o) > 0) { put(o, d2, l.range(.05f, .17f), l.range(.05f, .19f), CORNER, {}, {}, 2); n[2]++; } } }
        // mended: cement smeared over a hole or a joint, asphalt where a pole or a pipe was dug for
        const float pt = l.f(); if (pt < .020f) { const vec2 o = at(l.range(-.9f, .9f) * hx, l.range(-.9f, .9f) * hy); const float a = l.range(.10f, .42f), b = l.range(.12f, .48f); put(o, around(std::atan2(u.y, u.x) + l.range(-.12f, .12f)), a, b, PATCH, {l.f() < .5f ? l.range(1.08f, 1.30f) : l.range(.62f, .84f), .004f, .16f * std::min(a, b) + .012f, 0}, {.0015f, 0, 0, 0}, 1); n[3]++; }
        else if (pt < .031f) { const vec2 o = at(l.range(-.8f, .8f) * hx, l.range(-.8f, .8f) * hy); const float a = l.range(.16f, .46f), b = l.range(.18f, .60f); put(o, around(std::atan2(u.y, u.x) + l.range(-.06f, .06f)), a, b, PATCH, {l.range(.26f, .42f), .010f, .05f, 0}, {.002f, 0, 0, 0}, 1); n[3]++; }
        // covers: valve boxes of water and gas, seldom a larger one, some in a square of newer cement
        const float cv = l.f(); if (cv < .016f) { const bool small = cv < .0105f; const float r = small ? l.range(.070f, .115f) : l.range(.20f, .31f), col = l.f() < (small ? .35f : .5f) ? -(r + l.range(.07f, .16f)) : 0; put(at(l.range(-.55f, .55f) * hx, l.range(-.55f, .55f) * hy), q, std::max(r, -col), std::max(r, -col), COVER, {r, small ? 1.f : l.f() < .6f ? 0.f : 2.f, col, l.range(.84f, 1.22f)}, {}, 4); n[7]++; }
        // stains ask nothing of the joints
        if (l.f() < .11f) { const float r = .07f + .42f * l.f() * l.f(); stain(at(l.range(-1, 1) * hx, l.range(-1, 1) * hy), 6.28f * l.f(), r, l.range(.8f, 1.6f), l.range(.66f, .90f), l.f() < .30f ? 1 : 0); }
    });
    // where people stand and wait, and where bags of refuse and dripping things stand
    for (const char* q : {"door_wood", "door_bronze", "sh_door"}) { const int id = w.proto(q); if (id < 0) continue; const bool shop = q[0] == 's'; for (auto& i : w.inst[size_t(id)]) { const vec2 p{i.p.x, i.p.y}, u = around(i.yaw), o{u.y, -u.x}; if (!street(p)) continue; Lot l(p, 9); gum(p + o * 1.3f, u, shop ? l.range(2.0f, 3.4f) : 1.7f, shop ? 2.6f : 1.8f, shop ? l.range(.40f, .85f) : l.range(.10f, .35f));
        if (shop && l.f() < .5f) for (int k = 0; k < 3; k++) stain(p + o * l.range(2.2f, 4.2f) + u * l.range(-1.4f, 1.4f), 6.28f * l.f(), l.range(.18f, .55f), l.range(.7f, 1.4f), l.range(.62f, .82f), k == 2 ? 1 : 0); if (l.f() < .22f) { const float s = l.range(1.2f, 3.0f), x = l.range(-2.5f, 2.5f); put(p + o * (.3f + s) + u * x, o, l.range(.05f, .13f), s, STAIN, {l.range(.66f, .85f), 3, 0, 0}, {}, 3); n[4]++; } } }
    for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) { const std::string& s = w.protos[k].name; const bool stop = s == "bus_shelter" || s == "bus_pole", stair = s.rfind("subway", 0) == 0, bin = s.find("litter_b") != std::string::npos || s.find("trash") != std::string::npos || s.find("bin_") == 0 || s == "bin", iron = s == "hydrant" || s.rfind("parking_", 0) == 0 || s == "street_pole";
        if (stop || stair || bin || iron) for (auto& i : w.inst[k]) { const vec2 p{i.p.x, i.p.y}; if (!street(p)) continue; Lot l(p, 13); if (stop) gum(p, {0, 1}, 3.2f, 4.6f, .85f); else if (stair) gum(p, {0, 1}, 4.0f, 4.0f, .8f); else if (bin) { gum(p, {0, 1}, 1.3f, 1.3f, .55f); stain(p + around(6.28f * l.f()) * .45f, 0, .32f, 1.2f, .70f, 0); } else if (l.f() < .45f) stain(p + around(6.28f * l.f()) * .10f, 6.28f * l.f(), l.range(.10f, .22f), 1.3f, .7f, 2); } }
    fprintf(stderr, "sidewalks: %d flags cracked, %d cast anew or worn, %d corners, %d patches, %d stains, %d places with gum, %d trees that lift the flags, %d covers\n", n[0], n[1], n[2], n[3], n[4], n[5], n[6], n[7]);
}
