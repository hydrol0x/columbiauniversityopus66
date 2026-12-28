// The map of the whole area, full screen, key M: assets/world/map.bin (tools/cook_map.py), drawn flat in the manner of a printed campus plan. Nothing is loaded, kept or done while it is shut.
#pragma once
#include "core.h"
#include "panel.h"
struct GLFWwindow;
namespace mapview {
enum Dot { FRIEND, WALKER }; struct Other { vec2 at; float yaw; std::string name; Dot kind = FRIEND; };      // somebody else on the map
bool open();                                      // it is there, or its keys are not let go yet: walking, menu and looking round wait
bool covers();                                    // it hides the whole picture: the world need not be drawn
void show(bool on); void you(vec2 at, float yaw); void others(std::vector<Other> all);      // radians, 0 = east
void poll(GLFWwindow* w, float dt, int fbw, int fbh);      // mouse, wheel, keys and gamepad
bool wheel(float clicks);                         // true: it was for the map
void fingers(float tall);                         // opened by a thumb: letters as large as on the page, which is so many of its pixels high
void finger(vec2 at, int down);                   // where it is, 0 to 1 from the upper left corner; 1 it lies there, 0 lifted, 2 it means something else
struct Goal { vec2 at, look; bool set = false /* at is a place found by hand: stand there */; std::string name; }; bool going(Goal& g);      // true once, after a place was chosen
bool built(vec2 p);                               // is there a building on the map here?
void draw(unsigned into, int w, int h, float dt, std::vector<float>& hud, panel::Text text);      // the flat colours into this framebuffer, names and marks as triangles for the HUD
int test(const std::string& list, const std::string& dir, int w, int h, GLFWwindow* win, panel::Text text);      // --map LIST DIR: "name x y pixels-per-metre [chosen place]" a line, pictures without the world
}
