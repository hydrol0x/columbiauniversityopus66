// Shrubs, hedges and beds farther off, lighter and yet the same: the leaf cards of each model, fewer and larger as they become smaller than some pixels, in three steps. They carry the numbers of the cards they stand for, so one set
// serves every season, hour and weather. (Pictures of plants from six sides were the first idea; they would have had to repeat all that the leaf shaders know of the year.)
#pragma once
#include "core.h"
#include "render.h"
#include <cstdint>
#include <string>
struct Renderer;
struct Plants {
    static bool load(Renderer& r, const std::string& file);      // false: there is none
    static bool on();                                            // it is there, and the switch "plants" is on
    static void look(Renderer& r, const Camera& c);
    static float from(uint32_t proto);                           // from this distance (as choose() measures it) the lighter version stands for the model; 1e9: there is none of it
    static void veil(Renderer& r, const Camera& c); static void draw(Renderer& r, const vec4 pl[6], const Camera& c);
    struct All; static int make(int argc, char** argv);
};
int plantsMake(int argc, char** argv);                           // --plants DIR3 OUT: writes OUT/plants.blk, the same for all tiers
