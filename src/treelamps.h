// The strings of small lamps wound round the trees along the kerbs of College Walk from late November to the end of February (src/treelamps.cpp).
// One winding gives both the wire that is seen by day and the lamps that burn in the evening, so no lamp hangs in the air.
#pragma once
#include "world.h"
#include <functional>
struct StringLimb { std::vector<vec3> p; std::vector<float> r; int level = 0, id = 0; float grow = 0; /* metres of wood between its foot and the ground, for the wind */ };
bool wearsStrings(vec3 p);      // the rows along the kerbs; the tall trees behind them stand bare
void windStrings(World& w, const std::string& tree, const std::vector<StringLimb>& limbs, float top, float bare /* of a shoot's end */, const std::function<float(int, vec3, vec3, float)>& reach);      // reach: how far the bark stands out from the axis c towards e
float stringLight();      // lumens to a metre of each row
void bendStrings(const std::function<float(vec3)>& of); void hangStrings(const std::string& tree, vec3 p, float yaw, float scale, float seed);
