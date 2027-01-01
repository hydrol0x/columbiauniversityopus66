// What of a cooked world (cook.cpp) is not there from the first moment. Everything that has corners lies in files of its own: the still world square by square, things in packs of those that stand together. Files come when somebody gets
// near, and on the card lies of each only what is seen or casts a shadow from here: a version of a thing that no distance asks for any more makes room for others. Everything far from the gate comes while one is walking already.
#pragma once
#include <cstdint>
#include <string>
#include <utility>
#include <vector>
struct Near {
    static constexpr float MORE = 26, GATE[2] = {-.5f, -98};                             // so many metres before a square is needed it is asked for (of things: MARGIN in nearby.cpp); where everybody comes in
    // One version of a square of 64 m. light: how it looks from afar, there from the start and for good, where no far square stands for it (distant.h); else it is there in full, for whoever is near. gate: the first picture shows it. from, to: its runs
    struct Square { uint32_t nv = 0, ni = 0; int32_t cell = 0, from = 0, to = 0; int32_t light = 0, gate = 0; }; std::vector<Square> square; float reach = 0;      // metres round the eye in which squares are there in full
    // Version l of a thing: where in the file of its pack it lies. always: it is light and stays; it stands in where a finer one has not come yet
    struct Thing { int32_t k = 0, l = 0, pack = 0, always = 0, gate = 0; uint32_t at = 0, size = 0, nv = 0, ni = 0; }; std::vector<Thing> thing;
    std::vector<std::pair<int32_t, int32_t>> pack;                               // its things, from and to
    std::vector<int32_t> serves;                                                 // three for each model: the thing that is drawn at that distance; -1: none, another model takes over
    std::string dir; static std::string name(int shelf, size_t k) { char b[32]; snprintf(b, sizeof b, shelf ? "pack%03d.blk" : "square%03d.blk", int(k)); return b; }
    void ark(struct Ark& a);
    // ---- on this device
    std::vector<uint8_t> have[2];                                                // squares and things that lie on the card
    std::vector<int32_t> full, light /* of each cell: its two squares, -1: none */, stands /* of each model: the one that takes over from it farther off, or -1 */, leads /* and the other way round */, bole /* of a near tree: the model of its lower trunk, or -1 */, treeOf /* and the other way round */, heavy /* models of which something comes and goes */;
    std::vector<double> lent;                                                    // of each thing: until when a picture from another place wants it (pictures.cpp)
    std::vector<float> away[2];                                                  // metres until each is needed; below zero: it is
    std::vector<float> from;                                                     // metres to the nearest thing for which each version is the right one; 1e9: there is none
    bool none() const { return square.empty() && thing.empty(); }
};
