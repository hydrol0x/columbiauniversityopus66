// Sidewalk chalk (from the wheel, key Q): thick sticks in eight colours, held in a drawing holder that slides out, so that one can draw standing. The left mouse button draws on stone, brick, concrete and asphalt within reach. Kept in the pictures of src/washed.cpp: the washer and the rain take it away.
#pragma once
#include "gear.h"
struct Camera;
namespace chalk {
struct Stroke { int cube[3] /* of 2 m, see washed.cpp */; int face, colour; std::vector<vec3> at; };      // one line without lifting, as it is told to others online: at most 48 points
int model(); void begin(); bool on(); void start(int colour); void end();
void step(Player& me, const Camera& view, bool draw, float dt);      // after the walker has moved and the camera has been set
void show(); int test();
extern std::function<void(const Stroke&)> gDrawn;      // called with each finished stroke; nobody listens yet
void replay(const Stroke& s, vec3 n);      // draws a stroke that somebody else has made
}
