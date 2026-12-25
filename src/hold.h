// Holds a chosen frame rate by drawing fewer pixels when a view is heavy, and more again when it is light; taa.frag puts the picture together at full size either way. Off by default: it gives sharpness for speed.
#pragma once
#include <string>
struct Renderer;
namespace hold {
void choose(int k); int chosen();                            // 0 off, then 30, 40, 60 frames a second
float top(const Renderer& r);                                // the render scale that the player has set: never more than that
void before(Renderer& r); void after(Renderer& r, double interval, double worked = 0);      // round the drawing of one frame; interval: seconds since the last one, worked: of these the seconds that the program itself worked (browser)
std::string status(const Renderer& r);                       // one line for the panel
struct Look { float share; int work, goal; }; Look look(const Renderer& r);      // now: the share of the lines that the tier, or the player, allows at most; the work left out, 0 to 3; pictures a second it tries to hold
void begin(float share);                                     // browser: start with this share, because the device is known to be slow; pixels come back as usual when there is room
struct Plan { float scale; bool down, up; };                 // the decision alone, so that it can be tested
struct Mind { float gpu[8] = {}, wall[8] = {}; int n = 0; double since = 0; float next(float now, float top, float want /* ms a frame may take */, float gpuMs /* < 0: unknown */, float wallMs); bool held = false; };
// In a browser: on by itself, with a goal of 60, and mostly without a clock in the graphics card. Only the time from picture to picture and the time the page itself works are known then, and the first is always a whole number of beats
// of the screen. So a step up is a try: if pictures come late after it, it is taken back, and the next try waits twice as long. Fewer pixels help only where the card is what is slow: if the page is, or if fewer pixels changed
// nothing, other work is left out instead (ease in quality.h). What cannot hold 60 with all that shows an even 30, and gets its pixels back.
// What holds its goal with time to spare gets more than its tier has: pixels first, up to those of the screen, then the reach of the next tier. pix and work go below nought for that, one try at a time.
struct Auto {
    enum { FRAMES = 20 }; float wall[FRAMES] = {}, cpu[FRAMES] = {}, gpu[FRAMES] = {}; int n = 0; double since = 0; int pix = 0, work = 0, most = 6 /* steps down with the pixels, each an eighth fewer */, morePix = 0, moreWork = 0 /* and up from what the tier has */, goal = 60, top = 60, tried = 0; float wait = 5, before = 0; int took = 0;
    bool next(float cpuMs, float gpuMs /* < 0: unknown */, float wallMs);      // true: pix, work or goal has changed
};
bool rest(double now);                                       // 30 pictures a second are wanted and the last one is too young
int test();                                                  // --holdtest: against made-up devices
}
