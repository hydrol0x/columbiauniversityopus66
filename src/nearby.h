// What of a cooked world (cook.cpp) is not there from the first moment: squares of the still world and things in full come when somebody gets near, everything far from the gate comes while one is walking already.
#pragma once
#include <cstdint>
#include <string>
#include <utility>
#include <vector>
struct Near {
    static constexpr float MORE[2] = {26, 10}, GATE[2] = {-.5f, -98};                     // so many metres before a square or a pack of things is needed it is asked for; where everybody comes in
    // a file of its own: a square of 64 m, or some things that stand together. a: its cell; or its things from a to b. fine0, fine1: the runs of the square in full
    struct Piece { uint32_t nv = 0, ni = 0, v0 = 0, i0 = 0; int a = 0, b = 0, fine0 = 0, fine1 = 0; int in = 0; };
    struct Shelf { std::vector<Piece> of; uint32_t vRoom = 0, iRoom = 0, vAt = 0, iAt = 0; } square, pack;      // and the room for them behind everything else in the buffers
    struct Thing { int k = 0, l = 0; uint32_t first = 0, count = 0; float range = 0; }; std::vector<Thing> thing;      // its version l is drawn within `range` metres
    float reach = 0;                                                             // of the squares
    static constexpr uint32_t NEVER = ~0u; struct Wait { uint32_t v = 0 /* NEVER: at this distance nothing is drawn, another thing takes over */, i = 0, a = 0, b = 0; }; std::vector<Wait> cell, lod;                         // a cell (runs a to b) or a version of a thing (first index, how many) may be drawn once the buffers hold so many corners and indices
    uint64_t have[4] = {}; std::vector<uint8_t> fullCell; struct Full { uint32_t first = 0, count = 0; }; std::vector<Full> full;      // what they hold; which cells stand there in full, and where the versions of each thing lie that have come, three for each
    std::string dir; std::string name(int shelf, size_t k) const { char b[32]; snprintf(b, sizeof b, shelf ? "pack%03d.blk" : "square%03d.blk", int(k)); return b; }
    struct Spot { float x, y, range; }; std::vector<std::vector<Spot>> spot;      // where the things of a pack stand, to 8 m
    std::vector<float> away[2];                                                  // metres until a piece is needed
};
