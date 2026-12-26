// Which program draws a triangle of the still world: see matclass.cpp.
#pragma once
#include "world.h"
#include <string>
enum { NCLASS = 12, NBAND = 3 };      // bands: nearer than 45 m, nearer than 90 m, farther
int classAs(int c, int band);      // the class whose program draws c there: where two do the same work they share one
std::string classDefs(int c, bool known = true);      // what frame.glsl is told
const char* className(int c);
std::string kindDefs(int kind, bool plain = false); std::string kindLacks(const World& w, const std::vector<uint8_t>& kind, int k);      // the same for placed things; what a kind needs and its program does not know (matclass.cpp)
// Shares: on Windows the still world and the placed things of kind 0 are drawn by several programs each, one after the other; each knows a few materials and leaves out the pixels of all others.
enum { NSTILL = 18, NTHING = 8 }; uint32_t shareOf(bool thing, int m);      // the program that draws this material, as a bit
std::string shareDefs(bool thing, int g); extern const int kCreepShare;      // the share of what creeps over its neighbours
int stillOrder(int k);      // the k-th class to be drawn
std::vector<uint8_t> cornerBits(const std::vector<uint64_t>& ed);      // for each corner of a triangle: sides where an outside edge is near (bits 0 to 3), sides where something stands out (4 to 7)
std::vector<uint8_t> classify(const World& w, const std::vector<uint8_t>& bits);      // for each triangle
