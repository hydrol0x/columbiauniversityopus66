// Holds a chosen frame rate by drawing fewer pixels when a view is heavy, and more again when it is light; taa.frag puts the picture together at full size either way. Off by default: it gives sharpness for speed.
#pragma once
#include <string>
struct Renderer;
namespace hold {
void choose(int k); int chosen();                            // 0 off, then 30, 40, 60 frames a second
float top(const Renderer& r);                                // the render scale that the player has set: never more than that
void before(Renderer& r); void after(Renderer& r, double interval);      // round the drawing of one frame; interval: seconds since the last one
std::string status(const Renderer& r);                       // one line for the panel
struct Plan { float scale; bool down, up; };                 // the decision alone, so that it can be tested
struct Mind { float gpu[8] = {}, wall[8] = {}; int n = 0; double since = 0; float next(float now, float top, float want /* ms a frame may take */, float gpuMs /* < 0: unknown */, float wallMs); bool held = false; };
int test();                                                  // --holdtest: against a made-up GPU
}
