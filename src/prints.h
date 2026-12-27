// Footprints in lying snow (prints.cpp): fresh snow is smooth, and whoever treads on it leaves a print that stays until it has snowed in or melted. Costs nothing while no snow lies.
#pragma once
#include "core.h"
#include <string>
#include <vector>
// Somebody treads: the middle of the sole, where the shoe points (radians), 0 the left foot, 1 the right one (and two bits more, 2 and 4, for another pattern of sole), how hard (1 walking, more for running and landing). For passers-by and other players too; does nothing without snow or far from the eye. Gives a number for snowLift(), -1: no print.
int snowStep(vec3 at, float yaw, int foot, float weight);
void snowGroove(vec3 mid, float yaw, float length, float width);      // something was drawn over the snow, a runner: a groove as long as that
void snowLift(int print, float toward);            // that foot leaves again, this way (radians): in deep snow the toe drags out a furrow
float snowUnder(float x, float y, float ground);    // how high over the ground a shoe comes to stand there: snow that is pressed together under it. 0 on paving and in thin snow
float snowSink(float x, float y, float ground);     // and how far it goes in for that, from the untouched top
bool trailLine(const std::string& l, const struct World& w);      // "trail X Y YAW STEPS [walk|run|jump]" in a list of --shots: somebody has walked there; "trail off": smooth again
namespace prints {      // for falling.cpp
void ground(const std::vector<float>& t, int w, int h, vec4 r);      // the map of lying.vert, kept on this side too: height of the lawns, thickness of what lies on them
void step(vec3 eye, vec4 fall, bool web, double now, bool whole);      // once a frame while something falls or lies: writes what is new into the textures, at most half a millisecond long or (whole: stills) all of it
bool any(); extern unsigned tex, mask, vao; extern int cells; extern vec4 at, side;      // the pressed heights (three layers), which squares of 60 cm have prints, these squares to draw; uPrintAt and uPrintS of prints.glsl
}
