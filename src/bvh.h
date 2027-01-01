// Binned-SAH triangle BVH used for walking collision and for the offline light bake.
#pragma once
#include "core.h"
struct Bvh {
    struct Node { vec3 lo; uint32_t first; vec3 hi; uint32_t count; };       // count == 0: inner node, children at first, first + 1
    struct Tri { vec3 a, e1, e2; uint32_t id; vec3 nearest(vec3 c) const /* its place nearest to c */; };
    struct Hit { float t = 1e30f; uint32_t id = 0; vec3 n; bool back = false; float top = 0 /* how high the triangle reaches */; };
    std::vector<Node> nodes; std::vector<Tri> tris;
    // The same triangles in a third of the room, to the last bit: every BLOCK of them has its corners once each. For the walker's tree, which is made once and has millions (player.cpp); ids go up to 255 there
    static const uint32_t BLOCK = 16384; bool slim = false /* what is built from now on is kept so */; std::vector<uint32_t> base; std::vector<vec3> at; std::vector<uint16_t> of; std::vector<uint8_t> made;
    Tri slimTri(uint32_t k) const { const vec3* p = &at[base[k / BLOCK]]; const uint16_t* q = &of[size_t(k) * 3]; const vec3 a = p[q[0]]; Tri t{a, p[q[1]] - a, p[q[2]] - a, made[k]};
        __asm__("" : "+m"(t)); return t; }      // the edges are rounded here, as they are where whole triangles are kept: with -ffast-math the compiler would otherwise work on with the corners, and one ray in two answers differently in the last places (three seats of 778 were gone)
    const Bvh* also = nullptr;      // a second mesh that counts as part of this one: the interior one is in (inside.cpp)
    // A finished tree in less than half the room, for a cooked world (walkArk in cook.cpp): places as whole steps, each once, boxes in 65535ths of the whole, rounded outwards. Such trees stand side by side, and beside the one above
    struct Light {
        struct Knot { uint16_t lo[3], hi[3]; uint32_t first; };                  // first: sixteen times the number of the first triangle or child, and how many triangles, 0 for a knot with two children
        int part = -1 /* which of the parts below */; vec3 base, step; float unit = 1; std::vector<Knot> knots; std::vector<uint64_t> places /* 22 bits each along x and y, 20 of height, in units */; std::vector<uint32_t> of /* three for each triangle; the highest eight bits of the first say what it is made of */;
        Node node(uint32_t k) const { const Knot& q = knots[k]; return {{base.x + step.x * q.lo[0], base.y + step.y * q.lo[1], base.z + step.z * q.lo[2]}, q.first >> 4, {base.x + step.x * q.hi[0], base.y + step.y * q.hi[1], base.z + step.z * q.hi[2]}, q.first & 15}; }
        vec3 place(uint32_t k) const { const uint64_t q = places[k]; return {float(int32_t(q & 0x3fffff) - (1 << 21)) * unit, float(int32_t(q >> 22 & 0x3fffff) - (1 << 21)) * unit, float(int32_t(q >> 44) - (1 << 19)) * unit}; }
        Tri tri(uint32_t k) const { const uint32_t* q = &of[size_t(k) * 3]; const vec3 a = place(q[0] & 0xffffff); return {a, place(q[1]) - a, place(q[2]) - a, q[0] >> 24}; }
        bool make(const std::vector<int32_t>& p /* three for each place */, float steps, std::vector<uint32_t>& i, const std::vector<uint8_t>& id, const std::vector<uint32_t>& first, const std::vector<uint8_t>& count);      // false: it does not fit
        struct Making { int step = 0; size_t k = 0; bool good = true; std::vector<std::array<int32_t, 6>> box; }; bool bit(Making& m, const std::vector<int32_t>& p, float steps, std::vector<uint32_t>& i, const std::vector<uint8_t>& id, const std::vector<uint32_t>& first, const std::vector<uint8_t>& count, double until /* nowSeconds() */);      // the same bit by bit; true: there is more. m.good: it fits, so far
    private: bool put(const std::vector<int32_t>& p, size_t k);
    }; std::vector<Light> light;
    // What lies farther from the gate stays packed, in parts of some fifty thousand triangles each, and is there as a tree only round the walker (walkNear in cook.cpp): nobody asks for more, and all of it took eighty to a hundred megabytes of the page
    struct Part { vec2 lo, hi; uint32_t at, size; bool in = false; }; std::vector<Part> parts; std::vector<uint8_t> packed;
    bool empty() const { return nodes.empty() && light.empty(); } size_t bytes() const; size_t many() const;
    void build(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, uint32_t leaf = 3, std::vector<uint32_t>* order = nullptr);  // three vertices per triangle; so many of them share a box. order: which triangle of v stands where
    void pressTris(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, const std::vector<uint32_t>& order);
    void fill(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, const std::vector<uint32_t>& order);      // triangles and boxes, when only the tree itself stands (first and count of the nodes) and the order: the end of build(), and all that a kept one needs (player.cpp)
    bool trace(vec3 o, vec3 d, float tmax, Hit& h) const;                      // closest hit
    bool occluded(vec3 o, vec3 d, float tmax) const; bool alone(vec3 o, vec3 d, float tmax, Hit& h) const;      // closest hit without `also`
    template <class F> void query(vec3 lo, vec3 hi, F fn) const {
        for (auto& l : light) walk(l.knots.size(), [&](uint32_t k) { return l.node(k); }, [&](uint32_t k) { return l.tri(k); }, lo, hi, fn);
        if (also) also->query(lo, hi, fn); if (slim) { walk(nodes.size(), [&](uint32_t k) -> const Node& { return nodes[k]; }, [&](uint32_t k) { return slimTri(k); }, lo, hi, fn); return; } walk(nodes.size(), [&](uint32_t k) -> const Node& { return nodes[k]; }, [&](uint32_t k) -> const Tri& { return tris[k]; }, lo, hi, fn); }
private:
    template <class N, class T, class F> static void walk(size_t many, N node, T tri, vec3 lo, vec3 hi, F& fn) {
        if (!many) return; uint32_t st[64]; int s = 0; st[s++] = 0;
        while (s) { const Node& n = node(st[--s]); if (n.lo.x > hi.x || n.hi.x < lo.x || n.lo.y > hi.y || n.hi.y < lo.y || n.lo.z > hi.z || n.hi.z < lo.z) continue; if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) fn(tri(i)); } else { st[s++] = n.first; st[s++] = n.first + 1; } }
    }
};
inline vec3 Bvh::Tri::nearest(vec3 c) const {
    const vec3 ab = e1, ac = e2, n = cross(ab, ac), b = a + ab, e = a + ac; const float l1 = dot(ab, ab), l2 = dot(ac, ac);
    // The light walls (cook.cpp) have some forty thousand triangles with two equal corners: below they end in 0 / 0, and with -ffast-math the browser's walker took the NaN for his place. They count as the line they are
    if (dot(n, n) <= 1e-10f * l1 * l2) { const bool amid = dot(ab, ac) < 0; const vec3 o = amid ? b : a, l = amid ? ac - ab : l1 > l2 ? ab : ac; return o + l * clampf(dot(c - o, l) / std::max(dot(l, l), 1e-12f), 0, 1); }
    const vec3 ap = c - a, bp = c - b, ep = c - e; const float d1 = dot(ab, ap), d2 = dot(ac, ap), d3 = dot(ab, bp), d4 = dot(ac, bp), d5 = dot(ab, ep), d6 = dot(ac, ep), vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
    if (d1 <= 0 && d2 <= 0) return a; if (d3 >= 0 && d4 <= d3) return b; if (vc <= 0 && d1 >= 0 && d3 <= 0) return a + ab * (d1 / (d1 - d3)); if (d6 >= 0 && d5 <= d6) return e; if (vb <= 0 && d2 >= 0 && d6 <= 0) return a + ac * (d2 / (d2 - d6));
    if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return b + (e - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6))); const float dn = 1 / (va + vb + vc); return a + ab * (vb * dn) + ac * (vc * dn);
}
