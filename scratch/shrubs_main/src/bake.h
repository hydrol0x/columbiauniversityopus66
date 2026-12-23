#pragma once
#include "render.h"
int bake(World& w, const std::string& preset);      // writes sky panorama and GI volumes for one preset, "all", or "sky" (the panoramas alone, no world needed) and "sky_<preset>"
