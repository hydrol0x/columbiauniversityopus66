// Copies of what is strewn on the ground, in 16 bytes instead of 40, for telephones (small.cpp)
#pragma once
#include <cmath>
#include <cstring>
#include <vector>
#include "world.h"
struct SmallRow {      // all copies of one model; x and y in 24 bits of its whole breadth (a fifth to half a millimetre), height in 16 (under a millimetre)
    struct One { uint32_t x_s, y_r; uint16_t z, yaw, seed; uint8_t g, b; }; static_assert(sizeof(One) == 16, "one strewn copy");      // in the lowest 8 bits of the first two: size, red
    std::vector<One> v; vec3 lo{0, 0, 0}, step{0, 0, 0}; float s0 = 0, s1 = 0; Inst same{}; /* what is the same for all */
    void open(size_t j, Inst& i) const { const One& o = v[j]; i = same; i.p = {lo.x + float(o.x_s >> 8) * step.x, lo.y + float(o.y_r >> 8) * step.y, lo.z + float(o.z) * step.z}; i.scale = s0 + float(o.x_s & 255) * s1; i.yaw = float(o.yaw) * (2 * PI / 65536); i.seed = float(o.seed) / 65536; i.c[0] = uint8_t(o.y_r); i.c[1] = o.g; i.c[2] = o.b; }
    bool close(const std::vector<Inst>& I);      // false: these do not fit, nothing has changed
};
bool strewn(const std::string& name);      // models of which nothing but the lists of the pictures reads the copies once they lie
