// A lighter mesh that nobody can tell from the full one (native only: distant.cpp makes the far squares with it). It is folded and thinned, then looked at from all sides beside the full one, as large as it can ever be seen, and
// wherever a pixel differs the corners there are held and the work is done again. So the measure is what a person sees and not what a formula says about distances.
#pragma once
#ifndef __EMSCRIPTEN__
#include "world.h"
#include <cstdint>
#include <vector>
struct Lookalike {
    std::vector<Vtx> v; std::vector<uint64_t> e /* metres to the sides of the face (edges.cpp), or none */; std::vector<uint32_t> i;
    std::vector<uint8_t> hold;                       // for each corner: 1 it stays where it is (squares that touch share it)
    float off = 0;                                   // after make(): share of the pixels that still differ
    void weld();                                     // corners that are alike become one
    size_t seen(float px, int sides);                // leaves out the triangles that are hidden by the mesh itself from everywhere; px: metres a pixel. How many went
    Lookalike make(float px, int rounds, const Lookalike* from = nullptr) const;      // for eyes to which a pixel is px metres wide here; from: begins with this one, made for a finer pixel, and still compares with the full one
};
#endif
