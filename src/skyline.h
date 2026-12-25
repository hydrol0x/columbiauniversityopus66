// The city beyond the detailed blocks, out to the horizon (skyline.cpp, shaders/skyline.*, tools/cook_skyline.py).
#pragma once
#include "world.h"
struct Renderer; struct Camera;
struct Skyline {
    static bool ready();                          // the cooked city is there: city.cpp and horizon.cpp then leave everything outside the near blocks to it
    static bool tone(int bin, vec3& albedo);     // of a wall, where the drone films show it
    static bool brick(int bin, Mat& m, Tint& t);      // the brick (or, if m is limestone, the shade of it) and the tint that give this tone
    static bool mine(vec2 c) { return ready() && !(c.x > -640 && c.x < 620 && c.y > -950 && c.y < 980); }      // the same rectangle as NEAR in tools/cook_skyline.py
    static void load(Renderer& r, World& w);
    static void draw(Renderer& r, const vec4 pl[6], const Camera& c);
};
