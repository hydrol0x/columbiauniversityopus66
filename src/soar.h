#pragma once
#include "birds.h"
// Birds that one sees only on the wing: a red-tailed hawk that circles over the Heights now and then, gulls over the Hudson. Called by aloft.cpp.
void soarBuild(const World& w, const Bvh& col); void soarStep(const Moment& m, vec3 eye, float dt, bool alive); void soarStill(); void soarFresh();
void soarLoad(Renderer& r); void soarCast(const mat4& m, int map); void soarSee(Renderer& r, const Camera& c, const vec4 pl[6]); void soarList(const Moment& m);
void soarShow(int form /* 0 hawk 1 gull 2 young gull, -1 none */, vec3 p, float yaw, float bank, float beat /* 0: gliding */);
