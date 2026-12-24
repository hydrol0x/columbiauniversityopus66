// Running water in the fountains (fountains.cpp): threads and drops that fall by themselves, waves in the bowls. Asleep when far off, out of sight or drained.
#pragma once
#include "render.h"
void addFountain(vec3 foot, float power);      // while the world is built; foot: on its axis, level with the paving. power: how high the outer jets stand
bool fountainsRun(float day);                  // drained from the middle of November to the end of April
struct Waters {
    static void step(Renderer& R, const Camera& cam, const vec4 pl[6], float dt);      // once a frame
    static void surface(Renderer& R);                                                  // the water in the bowls, into the G-buffer
    static void drops(Renderer& R, bool last);                                         // what falls and floats; last: over the finished picture (after taa.frag, which would wipe out half of anything so quick), else into the light, for stills
};
void fountainsOpen(uint8_t* px, int w, int h, const vec4& r);      // puts the open sky over the floors of the basins into the baked map of open sky
