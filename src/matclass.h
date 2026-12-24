// Which program draws a triangle of the still world: see matclass.cpp.
#pragma once
#include "world.h"
#include <string>
enum { NCLASS = 12, NBAND = 3 };      // bands: nearer than 45 m, nearer than 90 m, farther
int classAs(int c, int band);      // the class whose program draws c there: where two do the same work they share one
std::string classDefs(int c);      // what frame.glsl is told
const char* className(int c); size_t settleTies(const Mesh& m, const std::pair<uint64_t, uint32_t>* tri, size_t n, std::vector<uint8_t>& cls, std::vector<std::pair<uint32_t, uint32_t>>* ties = nullptr /* takes the pairs: later, earlier */);      // in one cell, tri[].second in the order they were built: what lies on something else stays on top
int stillOrder(int k);      // the k-th class to be drawn
std::vector<uint8_t> cornerBits(const std::vector<uint64_t>& ed);      // for each corner of a triangle: sides where an outside edge is near (bits 0 to 3), sides where something stands out (4 to 7)
std::vector<uint8_t> classify(const World& w, const std::vector<uint8_t>& bits);      // for each triangle
