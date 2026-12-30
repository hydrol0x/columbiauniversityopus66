#include "same.h"
#include "shut.cpp"
void a_shut() { Rng g(7); for (int n = 0; n < MANY; n++) { gNear.clear(); for (int k = 0; k < 3; k++) { Box b{}; b.p = any(g, 6); const vec3 s{g.range(.1f, 2), g.range(.1f, 2), g.range(.1f, 2)}; const float a = g.range(0, 6); b.c = std::cos(a); b.n = std::sin(a); b.lo = vec3{0, 0, 0} - s; b.hi = s; b.slim = g.f() < .3f; gNear.push_back(b); } say("camera before", n, {shut::before({0, 0, 0}, normalize(any(g, 1)), 3.5f)}); say("shut in", n, {double(shut::in(any(g, 4)))}); } }
