// "Test this device": a walk of 40 seconds past the heavy places of the campus with a dozen people in it, the same for everybody, and how long each picture took. The page (web/check.js) starts it and shows what came out; the functions it calls stand at the end of
// check.cpp and are described in docs/ONLINE.md. Natively `--check DIR` goes the same way and counts what is drawn.
#pragma once
#include "core.h"
#include <string>
struct Player; struct Camera; struct Renderer; struct World;
namespace check {
bool on();                                                              // the camera follows the path; the player does not steer
void step(Player& me, Camera& aim, Camera& shown, Renderer& r, float dt);      // puts the camera, the walker below it and the dozen in their places for the next picture
void note(const Renderer& r, double worked);                            // after every picture; worked: seconds the program itself needed for it
void heads(const uint8_t* file, size_t n);                              // a head of somebody's own (docs/OWNHEADS.md): the test goes on with twenty people near by, of whom none, eight and all wear it
int run(Player& me, Renderer& r, World& w, const std::string& dir, float each);      // without a window: a few pictures every `each` seconds of the walk, one of them into DIR in every third second, and a table of triangles, draws and the time that choosing them takes
bool full(Player& me, Camera& aim, Camera& shown, Renderer& r, float dt);       // behind the way, when the page asks for it (check_full): two seconds at each place with nothing left out and every pixel, then at the slowest with a quarter of them; false: not wanted
bool busy();                                                            // full() has the camera
}
