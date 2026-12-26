// What the fronts between 120th and 123rd Street look like from afar (kit_p3_far.cpp): fewer triangles and fewer draws, nothing taken away close by.
#pragma once
#include <string>
#include <vector>
#include "world.h"
namespace p3 {
// One plain version for the last distance of several windows of tc_kit.h, stretched to the size of each. d: how far in the glass lies.
struct FarWin { Tint stone, frame; float jamb = 0, top = 0, bottom = 0, y = 0, d = .1f, fw = .05f; bool rail = true, lintel = false, pointed = false; Tint sill{0, 0, 0}, board{0, 0, 0}; float boardH = .8f; };      // sill, board (in the head): black for none
void farWin(World& w, const FarWin& f, const std::vector<std::string>& of);      // the first of them carries it and must stand somewhere
// Small models that are never seen apart (all copies made so far) become one model for each square of so many metres, version by version
void together(World& w, const std::string& name, const std::vector<std::string>& of, float cell);
void last(World& w, const char* name, float d);      // a thing that is less than a pixel beyond d is not drawn there
// Carving and letters in the still world since index i0 and vertex v0 (small pieces of many triangles) become models: beyond 45 m the smallest go, beyond 120 m all that is less than 30 cm
// occlude.cpp takes a building for solid only if no way leads in at head height, and doors that are models leave one. A strip round each of these parts of it (x0, y0, x1, y1), well behind every pane and below the floors of the rooms one can enter, closes it: what stands behind the building is not drawn any more
void core(World& w, const std::vector<vec4>& parts);
void carving(World& w, size_t i0, size_t v0, const std::string& name, float cell = 18);
}
