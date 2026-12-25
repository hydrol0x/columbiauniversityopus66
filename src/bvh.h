// Binned-SAH triangle BVH used for walking collision and for the offline light bake.
#pragma once
#include "core.h"
struct Bvh {
    struct Node { vec3 lo; uint32_t first; vec3 hi; uint32_t count; };       // count == 0: inner node, children at first, first + 1
    struct Tri { vec3 a, e1, e2; uint32_t id; };
    struct Hit { float t = 1e30f; uint32_t id = 0; vec3 n; bool back = false; };
    std::vector<Node> nodes; std::vector<Tri> tris; const Bvh* also = nullptr;      // a second mesh that counts as part of this one: the interior one is in (inside.cpp)
    void build(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, uint32_t leaf = 3, std::vector<uint32_t>* order = nullptr);  // three vertices per triangle; so many of them share a box. order: which triangle of v stands where
    void fill(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, const std::vector<uint32_t>& order);      // triangles and boxes, when only the tree itself stands (first and count of the nodes) and the order: the end of build(), and all that a kept one needs (player.cpp)
    bool trace(vec3 o, vec3 d, float tmax, Hit& h) const;                      // closest hit
    bool occluded(vec3 o, vec3 d, float tmax) const; bool alone(vec3 o, vec3 d, float tmax, Hit& h) const;      // closest hit without `also`
    template <class F> void query(vec3 lo, vec3 hi, F fn) const {
        if (also) also->query(lo, hi, fn); if (nodes.empty()) return; uint32_t st[64]; int s = 0; st[s++] = 0;
        while (s) { const Node& n = nodes[st[--s]]; if (n.lo.x > hi.x || n.hi.x < lo.x || n.lo.y > hi.y || n.hi.y < lo.y || n.lo.z > hi.z || n.hi.z < lo.z) continue; if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) fn(tris[i]); } else { st[s++] = n.first; st[s++] = n.first + 1; } }
    }
};
