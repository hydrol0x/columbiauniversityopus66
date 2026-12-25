// The world farther off than some tens of metres: each square of 64 m of the still world with the parts that stand on it, melted into one coarse mesh in three steps. No sunlight in it: it goes through the same shaders as all else.
#pragma once
#include "core.h"
#include "render.h"
#include <cstdint>
#include <functional>
#include <string>
struct Renderer;
struct Distant {
    static bool load(Renderer& r, const std::string& file);      // false: there is none
    static bool on();                                            // it is there, and the switch "distant" is on
    static void look(Renderer& r, const Camera& c);              // once a frame, before all lists: which squares are far, with a few metres of slack so that none swings
    static bool takes(int cell);                                 // Renderer::cells: this square is drawn from here, neither its pieces nor its parts
    static bool has(uint32_t proto, uint32_t range);             // this group of parts is in the mesh of a square that is far now
    static void draw(Renderer& r, const vec4 pl[6], const Camera& c);                        // into the picture
    static void cast(Renderer& r, const float* lvp, const vec4 pl[6], int step);             // into a shadow map, all squares between the planes; step: 0 fine to 2 coarse
    struct All; static int make(int argc, char** argv); static bool read(const std::string& dir, World& w, struct Player& me, Renderer& r, const char* kind, struct Full& f, std::vector<Ink>* ink, const std::function<bool(size_t, int)>& want);
};
int farMake(int argc, char** argv);                              // --far DIR3 OUT: writes OUT/far.blk, the same for all tiers
