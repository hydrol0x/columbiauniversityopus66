// The dark inside of the houses (cores.cpp).
#pragma once
#include "render.h"
struct Cores { static void load(const Occluder& o); static void draw(Renderer& r, const vec4 pl[6]); };
