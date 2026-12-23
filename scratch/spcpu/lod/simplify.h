// Coarser versions of a mesh by collapsing edges onto vertices that are there already, each with a bound on how far any surface moves (simplify.cpp).
#pragma once
#include "world.h"
struct Simplifier {
    enum Mode { DEPTH /* only where the surface is: for shadows; indices are places */, SURFACE /* with material, colour, normal and texture place */, KIT /* the same for parts that are stretched when they are placed */, TREE /* limbs that the vertex shader never lets get thinner than a pixel */ };
    // tris: vertex numbers, three a triangle; lock(vertex): must stay where it is
    Simplifier(const Vtx* v, const uint32_t* tris, size_t n, Mode mode, const std::function<bool(uint32_t)>& lock = nullptr);
    size_t level(float err);      // go on until nothing more can go without moving a surface by more than err metres; triangles left
    void write(std::vector<uint32_t>& idx, std::vector<Vtx>& extra, uint32_t extraBase);      // vertex numbers, made-up corners are appended to extra; in DEPTH mode numbers of places (see place)
    std::vector<vec3> place; vec3 org;       // DEPTH: welded positions, without org
private:
    struct Q { double a[10] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}; void plane(vec3 n, double d) { const double x = n.x, y = n.y, z = n.z; const double k[10] = {x * x, y * y, z * z, x * y, x * z, y * z, x * d, y * d, z * d, d * d}; for (int j = 0; j < 10; j++) a[j] += k[j]; } double at(vec3 p) const { const double x = p.x, y = p.y, z = p.z; return a[0] * x * x + a[1] * y * y + a[2] * z * z + 2 * (a[3] * x * y + a[4] * x * z + a[5] * y * z + a[6] * x + a[7] * y + a[8] * z) + a[9]; } };
    const Vtx* V; Mode mode; std::vector<Vtx> made; std::vector<uint32_t> pid, vid; std::vector<int> next, head, tail; std::vector<uint8_t> dead, fix, open; std::vector<Q> q; std::vector<uint32_t> anchor; size_t live = 0; std::vector<uint32_t> sent;
    const Vtx& vx(uint32_t i) const { return i & 0x80000000u ? made[i & 0x7fffffffu] : V[i]; } bool alike(const Vtx& a, const Vtx& b) const; void quadrics(); int pass(double lim); bool collapse(uint32_t u, uint32_t v); void prune(float d); void squeeze();
};
void cacheOrder(uint32_t* idx, size_t n);      // sorts triangles so that corners are used again while the chip still remembers them
