// The sun's bounce under Revson Plaza, where Amsterdam Avenue passes below it (used by bounce.cpp). That light is stored for 21 places of the sun and blended between them. Under the bridge that is wrong at most hours:
// it comes from patches of sun on Philosophy Hall's east wall, on the strip of ground in the gap before it and on the road at the two mouths, and those come and go within minutes, while the blend lets them fade over hours
// (18 October, 14:30: the near piers had .107 where a traced picture has .008; 24 October, 14:19: .178 traced). Here the patches are worked out for the sun as it stands and for the four stored places round it, with the
// houses as boxes; how much more or less of them there is now than in the blend is the factor for the stored light. At a stored place it is one, away from the bridge too.
// Tried on the stored places themselves, each left out in turn and blended from its neighbours (twice as far apart as in use): the error at the west piers falls from .0096 to .0043, farther east from .0027 to .0022.
#pragma once
#include "core.h"
#include <vector>
namespace underpass {
const int NX = 17, NY = 21, NZ = 5;                                 // places the factor is given for
const vec3 LO{116.5f, -76, 38.2f}, HI{150.5f, -8, 48.6f};           // corners of the volume, half a step outside the first and last of them
std::vector<float> patches(vec3 toSun);                             // light thrown back from the patches of sun, one number for each place; without a scale
std::vector<float> factor(const std::vector<float>& now, const std::vector<float> (&stored)[4], const float (&share)[4]);
}
