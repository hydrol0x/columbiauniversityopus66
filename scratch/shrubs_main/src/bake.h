#pragma once
#include "render.h"
int bake(World& w, const std::string& preset);      // writes sky panorama and GI volumes for one preset, or "all"
