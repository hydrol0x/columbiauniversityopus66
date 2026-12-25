#pragma once
#include "render.h"
int bake(World& w, const std::string& preset);      // writes sky panorama and GI volumes for one preset, "all", or "sky" (the panoramas alone, no world needed) and "sky_<preset>"
void truthInit(World& w, const std::vector<vec2>& at); void truth(const Preset& P, const Camera& c, int W, int H, int spp, std::vector<float>& out, const SkyMap* now = nullptr, float day = 361);      // path-traced daylight per pixel, to check the renderer against
