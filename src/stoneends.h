// The ends of the kerbs that area_edging.cpp lays as runs, kept for the check of stonecheck.cpp (`--stone`)
#pragma once
#include <string>
#include <vector>
#include "core.h"
struct StoneEnd { vec2 p, in, d; float w, h; std::string what; };      // outer corner, inwards across the kerb, outwards along it; breadth, height over the ground
std::vector<StoneEnd>& stoneEnds();
