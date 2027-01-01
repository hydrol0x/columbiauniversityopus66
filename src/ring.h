// The wheel: hold a key, move the mouse (stick, finger, arrows, 1 to 9) towards a field, let go. One ring for things to hold (Q) and one for gestures (G), any number of them; drawn as triangles and letters of the HUD, so alike natively and in the browser.
//     static const int things = ring::add("Things", GLFW_KEY_Q);
//     ring::row(things, {"Drone", "Fly it through its own camera", [](ring::Pen& p) { p.disc({0, 0}, .3f); }});
//     if (ring::Pick p; ring::taken(things, p)) ... p.row, p.kind; a short tap of the key is p.row -1: the last thing again, or put it away
#pragma once
#include "panel.h"
#include "core.h"
struct GLFWwindow;
namespace ring {
struct Pen {      // for the small pictures: x to the right, y down, the picture fills -1..1
    std::vector<float>& v; vec2 at; float size; vec4 col;
    void tri(vec2 a, vec2 b, vec2 c); void disc(vec2 m, float r); void loop(vec2 m, float r, float w); void line(vec2 a, vec2 b, float w); void path(std::initializer_list<vec2> p, float w, bool shut = false); void box(vec2 a, vec2 b, float round = 0); void arc(vec2 m, float r, float from, float to, float w);
};
struct Row { std::string name, line; std::function<void(Pen&)> draw; std::vector<std::string> kinds; std::function<std::string()> no; };      // kinds: sorts of the same thing, the mouse wheel turns through them; no: why it cannot be taken just now, empty when it can
struct Pick { int row = -1, kind = 0; };
int add(const char* name, int key, int padButton = -1); void row(int wheel, Row r);      // at most twelve rows
void poll(GLFWwindow* w, float dt, bool free);    // reads the keys; free: nothing else has the keys now (no menu, no map, on foot)
bool move(float dx, float dy);                    // true: the mouse was for the wheel, the view stands still
bool wheel(float clicks);                         // true: so was its wheel
void touch(int wheel, float dx, float dy, bool up);      // a finger from the middle of the button, in thirds of the wheel's radius; up: let go
void stays(int wheel);                            // a short tap of its key leaves it open, until a field is clicked, or 1 to 9, or Enter; its key again, Esc or the right button closes it. Else a tap is Pick -1
void show(int wheel);                             // so opened by a button of the page; once more: closed
bool click(bool left);                            // a button of the mouse went down: true if that was for the wheel
void at(float x, float y, bool up);               // a finger or a free mouse, from the middle of the picture in heights of it; up: takes the field, or closes it if that was beside the ring or in its middle
void cancel(); bool busy();                       // busy: open, or the key that closed it is still down
bool open(); float pace();                        // how fast the world goes meanwhile: natively a third, online as ever
bool taken(int wheel, Pick& p); void holds(int wheel, int row);      // true once; holds: what is in the hand gets a mark
void draw(std::vector<float>& v, int w, int h, float dt, panel::Text text);
extern bool (*keys)(int key);                     // tests press them here; else null
void larger(float k, bool fingers = false);                             // of the usual size, for small screens; it never becomes wider than the picture
void stage(int wheel, float dx, float dy);        // for stills: open, and pointing there
}
