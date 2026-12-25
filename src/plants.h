// Trees and shrubs that stand far off, as pictures: each model from six sides and from above, with depth, slope and which leaves fall first, so that one set serves every season, hour and weather. The light falls on them while drawing.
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
    static float from(uint32_t proto);                           // from this distance (as choose() measures it) the picture stands for the model; 1e9: there is no picture of it
    static void draw(Renderer& r, const vec4 pl[6], const Camera& c);
    static void cast(Renderer& r, const float* lvp, const vec4 pl[6]);      // into a shadow map: plants at any distance, as pictures turned to the sun
};
int plantsMake(int argc, char** argv);                           // --plants DIR3 OUT: writes OUT/plants.blk, the same for all tiers
