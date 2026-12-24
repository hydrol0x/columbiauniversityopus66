// The black campus posts do not burn alike (photographs of 9 Sep, 3 to 5 Dec 2026): one is orange-white, its neighbour neutral. The seed of the post says which; shaders/lampglass.glsl (lampTone) colours its glass by the same rule.
#pragma once
#include "world.h"
inline float lampSeed(float x, float y) { const float v = std::sin(std::floor(x * 2 + .5f) * 12.9898f + std::floor(y * 2 + .5f) * 78.233f) * 437.585f; return v - std::floor(v); }
inline float lampToneOf(float seed) { return .02f + .98f * (.5f - .5f * std::cos(seed * 31.4159f)); }      // for Light::tone; what the post throws on the ground follows its glass, a step warmer (lamps.glsl)
