// Which program draws a triangle of the still world: see matclass.cpp.
#pragma once
#include "world.h"
#include <bitset>
#include <string>
enum { NCLASS = 12, NBAND = 3 };      // bands: nearer than 45 m, nearer than 90 m, farther
int classAs(int c, int band);      // the class whose program draws c there: where two do the same work they share one
std::string classDefs(int c, bool known = true);      // what frame.glsl is told
const char* className(int c);
std::string kindDefs(int kind, bool plain = false); std::string kindLacks(const World& w, const std::vector<uint8_t>& kind, int k);      // the same for placed things; what a kind needs and its program does not know (matclass.cpp)
std::string stuffDefs(int sort);      // the same for placed kit parts of one sort (1 to 3), for the lesser devices, and for pieces cut out of shells (4)
int stuffOf(const std::bitset<128>& mats);      // which sort: 1 to 3, 0 if they mix them, 4 if there is something that kit parts are not made of
// Shares: on Windows the still world and the placed things of kind 0 are drawn by several programs each, one after the other; each knows a few materials and leaves out the pixels of all others.
enum { NSTILL = 18, NTHING = 11 }; uint32_t shareOf(bool thing, int m);      // the program that draws this material, as a bit
std::string shareDefs(bool thing, int g); std::string shareLacks(const World& w, const std::vector<uint8_t>& kind); extern const int kCreepShare;      // the share of what creeps over its neighbours
int stillOrder(int k);      // the k-th class to be drawn
std::vector<uint8_t> cornerBits(const std::vector<uint64_t>& ed);      // for each corner of a triangle: sides where an outside edge is near (bits 0 to 3), sides where something stands out (4 to 7)
std::vector<uint8_t> classify(const World& w, const std::vector<uint8_t>& bits);      // for each triangle
enum { LEVEL = 16, STRANGE = 32 };      // beside the class: level ground, whose borders may show a neighbour's material (not on a telephone); and there are grounds about that the class "ground" does not know
struct ClassIn { bool begun = false; std::vector<uint8_t> bits, out; uint8_t strange = 0; size_t at = 0; }; bool classBit(ClassIn& c, const std::vector<Vtx>& v, const std::vector<uint64_t>& ed, const std::vector<uint32_t>& i, uint32_t base, size_t most);      // bit by bit, so many triangles at a time; true: there is more
std::vector<uint8_t> classLater(const std::vector<Vtx>& v, const std::vector<uint64_t>& ed, const std::vector<uint32_t>& i, uint32_t base);      // the same for a square of a cooked world, without its lines of borders
int classNow(uint8_t c, int tier);      // which program draws it
