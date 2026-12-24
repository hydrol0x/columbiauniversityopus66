// Small things in the air near the eye: leaves that come down one by one, bees and butterflies at the beds (aloft.cpp). birds.cpp lets them live along with the birds.
#pragma once
#include "moment.h"
struct Renderer; struct Camera; struct Bvh; struct World;
void aloftBuild(const World& w, const Bvh& col);      // before the meshes are given away: which trees there are, and where in their crowns the leaves hang
void aloftStep(const Moment& m, vec3 eye, float dt, bool alive /* bees and butterflies too */); void aloftStill(); void aloftFresh(); void aloftStage(const Moment& m, vec3 eye);      // once a frame; still: nothing moves between two pictures; stage: half a minute at once, always the same for the same place and moment
void aloftShow(bool on); int aloftCount(); void aloftRing(int what);      // to look at them: 1 sixty leaves in a circle of a metre round the eye, 2 the bees and butterflies closer still, 0 neither
void aloftLoad(Renderer& r); void aloftSee(Renderer& r, const Camera& c, const vec4 pl[6]);      // called by the renderer
