#pragma once
#include "world.h"
const float LEDGE = 1.25f;      // metres; a walker stops before a deeper drop (player.cpp, step)
struct RobotMove { std::function<float(vec3, float, float)> floor; std::function<vec3(vec3, vec3)> slide; std::function<float(vec3)> over; std::function<bool(vec3)> shell; std::function<bool(vec3, vec3, vec3&)> climb; };    // the player's own ground probe and wall sliding
int robotFlood(World& w, const RobotMove& mv, const std::vector<vec2>& starts, const std::string& csv);
float roofAt(vec2 q, int skip);
