// Carving in relief: leaves, stems and shields as heights over a sheet, made into a smooth net whose hollows are darker (kit_p3_relief.cpp)
#pragma once
#include <functional>
#include <vector>
#include "world.h"
namespace p3 {
struct Frond { vec2 at; float a, l, w, h; int lobes = 3; float bend = 0; };      // from its foot at `at` in the direction a (radians, 0 to the right), length, half width, height
struct Stem { std::vector<vec2> p; float r0, r1, h; };
struct Carve { std::vector<Frond> leaf; std::vector<Stem> stem; std::function<float(float, float)> base /* the ground swells */, body /* a solid shape on it */; float operator()(float x, float z) const; };
struct Sheet { vec3 o, x, z, n; float w, h; };      // middle of the sheet, its two directions, the way it looks, its size
// cell: size of a mesh of the net; deep: height at which the stone has its full tone; part: ex[3]; bare: leave out what does not stand up from the ground
void relief(MeshBuilder& b, const Sheet& s, const Carve& c, float cell, float deep, Mat m, Tint t, int part = 0, bool bare = false);
Carve capital(int seed, float w, float h);      // a block of leaves that sweep up and to both sides
Carve boss(int seed, float r);                  // square flower on a moulding
Carve vine(int seed, float w, float h);         // one length of a waving stem with a leaf in every bow; both ends meet the next
Carve tree(float w, float h);                   // a trunk with pairs of scrolls, each ending in a leaf
Carve arms(float w, float h);                   // a shield between leaves
}
