// The map of the whole area, full screen, key M: assets/world/map.bin (tools/cook_map.py), drawn flat in the manner of a printed campus plan. Nothing is loaded, kept or done while it is shut.
#pragma once
#include "core.h"
#include "panel.h"
struct GLFWwindow;
namespace mapview {
enum Dot { FRIEND, WALKER }; struct Other { vec2 at; float yaw; std::string name; Dot kind = FRIEND; };      // somebody else on the map
bool open();                                      // it is there, or its keys are not let go yet: walking, menu and looking round wait
bool shown();                                     // it is on, whatever keys are still held
bool covers();                                    // it hides the whole picture: the world need not be drawn
void show(bool on); void you(vec2 at, float yaw, float body); void others(std::vector<Other> all);      // radians, 0 = east: where one looks, and where the body does
void poll(GLFWwindow* w, float dt, int fbw, int fbh);      // mouse, wheel, keys and gamepad
void hand(float tall, float top);                // fingers hold it: the height of the picture in the page's own measure, by which letters and buttons are made large enough, and how much of it is hidden at the top; 0: mouse and keys again
void drag(vec2 at, vec2 by, float nearer_); void tap(vec2 at); void home();      // by fingers, in heights of the picture from its middle: one or two that move (nearer_: how much farther apart), one that only touched; back to where one stands
bool wheel(float clicks);                         // true: it was for the map
struct Goal { vec2 at, look; bool set = false /* at is a place found by hand: stand there */; std::string name; }; bool going(Goal& g);      // true once, after a place was chosen
bool door(vec2 at, vec2& to, vec2& out);      // the main entrance of the building at that spot
std::vector<Goal> places();      // everything that has a name on the map, for --walk map
bool built(vec2 p);                               // is there a building on the map here?
void mini(unsigned into, int w, int h, float dt, vec2 mouse, std::vector<float>& hud, panel::Text text, float left = 0, bool low = true); bool overMini();      // the small round map at the lower left while one walks, at the top left (low = false) where the thumb has its stick below: translucent, whole under a free mouse (x < 0: it is caught); a click in the circle opens the sheet
bool& turns();                                    // the small map lies with what is ahead of the view at the top, else with the top of the sheet; at first as the browser says (prefers-reduced-motion)
bool where(vec3 at, std::string& name, std::string& sub);      // the hall or place at which somebody stands who looks as you() said, and whose it is; false: nowhere in particular, or the map was never read
int whereTest();      // part of PLACETEST=1; how many are wrong
void draw(unsigned into, int w, int h, float dt, std::vector<float>& hud, panel::Text text);      // the flat colours into this framebuffer, names and marks as triangles for the HUD
int test(const std::string& list, const std::string& dir, int w, int h, GLFWwindow* win, panel::Text text);      // --map LIST DIR: "name x y pixels-per-metre [chosen place]" a line, pictures without the world
}
