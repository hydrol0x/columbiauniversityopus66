// load.cpp: the start. What is shown while the world is being made, who is asked to wait for what, and where the time goes (--start-times).
#pragma once
#include <functional>
#include <string>
#include <vector>
struct GLFWwindow;
namespace load {
typedef float (*Pen)(std::vector<float>& o, float x, float y, float px, const std::string& s, const float c[4], bool measure);
struct Step { explicit Step(const char* words); ~Step(); int id; const char* was; }; const char* words(); /* of the step this thread is in, or "" */      // a piece of the start, from here to the end of the block: its words stand under the picture while it lasts, and its times in the table
void screen(GLFWwindow* w, Pen pen);                      // from now on the picture is shown; without this call everything below does as good as nothing
void pump();                                              // the window's own thread only: every 60 ms it draws the picture anew and listens to the window; Esc and closing end the program
void tell(const std::string& words, float part);           // behind the words of the step ("program 7 of 18"; "" for nothing), and how far the start has come, 0 to 1: from the first call on the line shows this and no guess
extern void (*too)();                                     // done along with it: the driver gets its next programs (render.cpp)
void away(const std::function<void()>& f);                // f on a thread of its own, while this one draws and listens; without a picture: right here
void sideBySide(const std::vector<std::function<void()>>& f);      // the same for several that do not touch each other's things
void beside(const std::function<void()>& f, const std::function<void()>& g);      // f on a thread of its own, g meanwhile on this one, which has to pump() now and then
void busyBeside(bool on); bool driverLocks();      // another thread has the driver make programs; some drivers let nobody else in meanwhile: true once that was noticed. The picture then stands still, and only the window is listened to
extern const char* aside;      // a sentence for the player behind the words of the step: the headset sleeps
void message(const std::string& words);      // after the start: the same picture with these words, in the window
struct Stage { double t, mb, s, n; Stage(); void end(const std::string& what); };      // what a stage of the start took, as a line for the log (rss): seconds, what was read meanwhile, and how long the threads were at reading, all of them together
std::string slow();      // the steps that took more than two seconds, as one line
extern std::function<void(const std::function<void(unsigned fbo, int w, int h)>& paint)> also;      // a second place where the picture is shown, called after the window has it: the headset
void done();                                              // the first frame of the walk stands
void over(int w, int h, float dt, unsigned fbo);          // the picture fades away over the first second of the walk
extern bool table;                                        // --start-times
std::string startTable();                                 // the times so far, a few lines of at most 100 characters
double began();                                           // when the program started, on the clock of nowSeconds()
}
