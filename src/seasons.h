// What each kind of tree looks like on a given day of the year (src/seasons.cpp), drawn by shaders/season.glsl from four bytes of every tree and one table of colours.
#pragma once
#include "world.h"
struct Foliage { float leaf = 1 /* share of the leaves on the tree */, young = 0 /* 1 just out of the bud .. 0 full grown */, turned = 0 /* 0 green .. 1 autumn colour */, bloom = 0; };
int leafKind(const std::string& species);                    // row of the table; 0: never changes
int shrubKind(const char* name);                             // the row by its own name: shrub, spirea, forsythia, azalea, japanese maple
Foliage foliageOn(int kind, float day, float seed);          // seed 0..1: every tree has its own calendar, a few days early or late
const std::vector<vec4>& leafTable();                        // the colours, five to a row, for uLeafT
constexpr float kWinterDay = 361, kSummerDay = 172;          // the days of the old lights: 27 December and 21 June
constexpr bool kWalkCherries = true;                         // College Walk as it is since 2025: cherries, lindens only by the gates (src/area_walktoday.cpp). WALKCHERRIES=0: the tall lindens of the older films
inline bool walkCherries() { static const char* e = getenv("WALKCHERRIES"); static const bool on = e ? *e != '0' : kWalkCherries; return on; }
struct World; void putLeaves(World& w, const std::string& n, vec3 p, float yaw, Tint t, float k, float sd, int kind);      // the crown of a tree, near and far model (trees.cpp)
bool lightsUp(float day), wireUp(float day);                 // the strings of lights in the trees of College Walk: lit in the evening; hanging there by day
