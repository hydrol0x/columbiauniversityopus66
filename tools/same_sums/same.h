// Prints every number that a function of the engine gives for the same inputs: once built by g++, once by em++ with the page's flags (run.sh), then compare.py
#pragma once
#include <cstdio>
#include <string>
#include "core.h"
#include "world.h"
inline void say(const char* what, int k, std::initializer_list<double> v) { printf("%s %d", what, k); for (double x : v) printf(" %.9g", x); printf("\n"); }
inline void say(const char* what, int k, const vec3& p) { say(what, k, {p.x, p.y, p.z}); }
inline vec3 any(Rng& g, float r) { const float x = g.range(-r, r), y = g.range(-r, r), z = g.range(-r, r); return {x, y, z}; }
constexpr int MANY = 10000;
