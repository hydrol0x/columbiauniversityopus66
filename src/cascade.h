// What the waterfall of a park throws about: beads knocked up where it strikes and drops torn off its edges. Reckoned from the clock alone, drawn with the drops of the fountains (fountains.cpp).
#pragma once
#include <functional>
#include "world.h"
void addStrike(vec3 at, vec3 out, float fall, float wide);      // while the world is built: water strikes here after falling so many metres; out: the way it goes on, level
void cascadeDrops(vec3 eye, float time, float pixel /* metres in a pixel at one metre */, float open /* seconds of the shutter */, const std::function<void(vec3 p, float r, vec3 half, float share)>& put);
