// A headset: two pictures of one world, one for each eye (Renderer::frameEyes), through OpenXR (docs/VR.md). Built in with -DMORNINGSIDE_VR=ON, started with --vr. With VRFAKE=folder a made-up headset takes its place on any
// machine: its head moves by a script and what it saw is written into the folder.
#pragma once
#include "render.h"
#include <string>
struct GLFWwindow; struct GLFWgamepadstate;
namespace vr {
extern const char* const VERSION;
void memory(const char* what);      // a line in the log: what the program holds, and what machine and card still have
bool ready(std::string& why);      // before anything is loaded: is there a headset, or the sentence that tells the player what to do
bool start(GLFWwindow* w, std::string& why);      // the window's OpenGL is current; until walk() the headset shows the picture of the loading (load.cpp)
void walk();      // the loading is over: on() is true from here
bool on(); bool focused(); bool over();      // over: the headset has asked for the end, or is gone
std::string ended();      // after over(): what to tell the player; empty where the player has ended it in the headset
void stop();
bool begin(float& yaw, float& pitch);      // waits for the headset's next frame. yaw goes in as the game has changed it since (a stick, a place chosen on the map) and comes out as where the head looks. False: nothing to do in this turn
float passed();      // after begin(): seconds from the last picture to this one as the eyes will see them, evenly, where the clock of the PC trembles; 0: not known
float wide();      // degrees from top to bottom of the one view that holds what both eyes see (Renderer::frameEyes)
void eyeSize(int& w, int& h); void sheetSize(int& w, int& h);      // pixels of one eye; of the sheet in the air that carries the menu
void mark(int k, float pieces = 0);      // where the time of a picture goes: 0 the headset let us begin, 1 before the drawing, 2 after it (and how many ms of it new scenery took)
bool eyes(vec3 at /* the walker's eyes */, EyeView e[2], Camera& head, GLuint out[2]);      // false: nobody looks, nothing is drawn
GLuint sheet();      // to draw the menu into, emptied
void end(bool shown /* the sheet has something on it */);
void window();      // shows what has been drawn into the window of the PC, and takes the time
void centre();      // what is straight ahead now is ahead
void touch(GLFWgamepadstate& g);      // the headset's own controllers, added to what the gamepads say
void sorry(const std::string& why);      // tells the player why it did not start, in a window of its own
void settings(Renderer& r);      // the page of the menu
void say(const char* form, ...);      // into the log file and the terminal
}
struct Held { int kind = 0 /* 0 none seen yet, 1 Nintendo, 2 PlayStation, 3 others, 4 the headset's own */; std::string name; }; extern Held gHeld;      // pad.cpp: the controller that was moved last
bool padState(GLFWgamepadstate& g);      // pad.cpp: all controllers together, as one
