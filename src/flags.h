// Flags: P marks what the middle of the picture points at as wrong. A line can be typed about it; the picture, the exact view, day, hour and weather and the point itself go into one zip a walk (flags/ beside bench.txt), which
// whoever mends it can render again: flags.txt in it is a list for --shots.
#pragma once
#include "moment.h"
#include "render.h"
#include <string>
struct GLFWwindow;
namespace flags {
void ask();                 // take one with the next picture that is drawn
void take(Renderer& R, const World& w, const Camera& c, const std::string& light, int W, int H, unsigned framebuffer);      // after the picture, before the letters over it
bool writing();             // a line is being typed: the keys belong to it, the view stands still
void drop();                // without keeping it
void step(GLFWwindow* win, float dt); void letter(unsigned c);
std::string news();         // once: what to tell the player
std::string line(); int number(); void show();      // the line so far; which flag; open the folder
}
