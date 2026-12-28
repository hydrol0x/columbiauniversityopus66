// Holds a chosen frame rate by drawing fewer pixels when a view is heavy, and more again when it is light; taa.frag puts the picture together at full size either way. Off by default: it gives sharpness for speed.
#pragma once
#include <string>
#include <vector>
struct Renderer;
namespace hold {
void choose(int k); int chosen();                            // 0 off, then 30, 40, 60 frames a second
float least();                                               // the smallest share of the lines that are shown which is ever drawn, by hand or by itself
float top(const Renderer& r);                                // the render scale that the player has set: never more than that
void before(Renderer& r); void after(Renderer& r, double interval, double worked = 0);      // round the drawing of one frame; interval: seconds since the last one, worked: of these the seconds that the program itself worked (browser)
std::string status(const Renderer& r);                       // one line for the panel
struct Look { float share; int work, goal; bool slower = false; float hz = 60; }; Look look(const Renderer& r);      // now: the share of the lines that the tier, or the player, allows at most; the work left out, 0 to 3; pictures a second it tries to hold, whether that is fewer than it began with, and how many beats a second the screen has
void begin(float share);                                     // browser: start with this share, because the device is known to be slow; pixels come back as usual when there is room
void anew(bool all = false);                                 // browser: what held the pictures up is over (the world was still being put together): the full rate is tried again at once; all: every pixel and all detail too, as at the start
void full(Renderer& r, float share);                         // browser: for "Test this device": this share of the lines, nothing left out, no even 30, whatever comes of it; 0: as before
float card();                                                // ms the graphics card needed for one of the last pictures, -1 where the browser does not tell
struct Plan { float scale; bool down, up; };                 // the decision alone, so that it can be tested
struct Mind { float gpu[8] = {}, wall[8] = {}; int n = 0; double since = 0; float next(float now, float top, float want /* ms a frame may take */, float gpuMs /* < 0: unknown */, float wallMs); bool held = false; };
// In a browser: on by itself, with a goal of 60, and mostly without a clock in the graphics card. Only the time from picture to picture and the time the page itself works are known then, and the first is always a whole number of beats
// of the screen. So a step up is a try: if pictures come late after it, it is taken back, and the next try waits twice as long. Fewer pixels help only where the card is what is slow: if the page is, or if fewer pixels changed
// nothing, other work is left out instead (ease in quality.h), the pixels stay or come back at once, and what cannot hold 60 with all that shows an even 30 with as much detail as fits there.
// What holds its goal with time to spare gets more than its tier has: pixels first, up to those of the screen, then the reach of the next tier. pix and work go below nought for that, one try at a time.
struct Auto {
    enum { FRAMES = 20 }; float wall[FRAMES] = {}, cpu[FRAMES] = {}, gpu[FRAMES] = {}; int n = 0; double since = 0; int pix = 0, work = 0, most = 6 /* steps down with the pixels, each an eighth fewer */, morePix = 0, moreWork = 0 /* and up from what the tier has */, rung = 0, top = 0, tried = 0; float hurry = 12, wait = 2 /* seconds until the next try upwards: short at first, for what held up the first pictures is mostly over soon */, before = 0; int took = 0, asked = 0, lent = 1 /* steps that the last try gave back */; bool leap = true; bool moving = false /* told by after(): the camera is under way */, rested = true /* what a standstill allows has been done */; float calm = 1 /* seconds since it stands */, stood = 0 /* ms a picture took there before all pixels were tried */, cool = 0, shun = 0 /* and how long not again, because they were too many */, jam = 0 /* seconds that it has been late */; float own[FRAMES] = {}, prior = 0, gain[4] = {1, 1, 1, 1} /* how much longer the page worked before each step of work left out */, from = 0, less = 1, asks = 0, sure = 0, blocked = 0, liar = 0, clocked = 0, lies = 0, gave = 1e9f /* seconds since pixels came back because the page is what is slow */, shy = 0 /* and how long not again */, still = 0 /* seconds more in which no pixels are taken, because it was seen that they change nothing */;
    // The pace is a whole number of beats of the screen, a ladder of them from quick to 30: a screen of 60 beats has 60 and 30, one of 120 has 120, 60, 40 and 30, one of 75 has 75 and 37.5. What is quicker than some 100 a second takes nothing out of the picture, neither
    // pixels nor detail: it is there only while there is time for it. An even 40 or 50 comes before detail is left out
    std::vector<int> beats{1, 2}; float beat = 1000 / 60.f; int first = 0 /* the rung to begin with */; void screen(float ms, float least /* ms a picture stands at least, where 30 or 40 are wanted */); float due() const { return beat * float(beats[size_t(rung)]); } int goal() const { return int(1000 / due() + .5f); } bool last() const { return rung + 1 >= int(beats.size()); } bool free() const { return rung < first; }
    bool next(float cpuMs, float gpuMs /* < 0: unknown */, float wallMs);      // true: pix, work or goal has changed
};
void beat(double now, float worked);                         // browser: at every turn that the screen gives, drawn or not, with its time and the ms that the page worked before it: how long is the screen's beat?
bool rest(double now /* of the turn */);                                       // fewer pictures than the screen has beats are wanted and the last one is too young
int test();                                                  // --holdtest: against made-up devices
}
