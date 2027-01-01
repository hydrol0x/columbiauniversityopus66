// Where somebody is, in the words one would say on the telephone: "Butler 301", "Low steps", "Broadway at 116th Street" (docs/INTERACT.md, 81).
#pragma once
#include "core.h"
std::string placeName(vec3 feet, std::string* house = nullptr);      // house: the building in whose rooms or at whose door that is
int placeTest();      // PLACETEST=1; how many are wrong
