// Small scenes among the passers-by, as the films of the campus show them (src/scenes.cpp): visitors round somebody who shows them the place, friends who take each other's picture before Alma Mater, two who meet and part again, the guard on College Walk.
#pragma once
#include <string>
#include <vector>
#include "core.h"
struct Nav; struct Camera; struct Moment; struct PersonDraw;
namespace scenes {
struct Body { vec3 p; vec2 v; float r; };      // somebody, or a whole ring of people who stand together: whom walkers go round
void build(const Nav& nav);                    // the ways of all parties; once, by the thread that makes the crowd
const std::vector<Body>& bodies();             // as they were drawn last
void draw(const Camera& cam, vec3 feet /* of the player: one makes room */, const Moment& m, int level /* People::OFF, FEW, FILMED */, bool still, std::vector<PersonDraw>& to);
bool line(const std::string& l);      // "scene NUMBER SECOND" in lists for --shots: this party as it is so long after its round began; "scene off"
int barred(const Nav& nav);      // the same on the map as the crowd has it, where beds and the feet of solid things are closed (--crowd); --scenes-test takes it from the file, without them
int test();      // --scenes-test: does anybody walk through somebody else, leave the ground, or jump
}
