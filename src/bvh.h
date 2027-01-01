// Binned-SAH triangle BVH used for walking collision and for the offline light bake.
#pragma once
#include "core.h"
struct Bvh {
    struct Node { vec3 lo; uint32_t first; vec3 hi; uint32_t count; };       // count == 0: inner node, children at first, first + 1
    struct Tri { vec3 a, e1, e2; uint32_t id; };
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
