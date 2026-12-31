// The speed test's stopwatch (bench.cpp). render.cpp calls tick() after every pass; here that closes a GPU timer query, and with `sync` waits for the GPU instead, so that both ways can be compared.
#pragma once
#include "core.h"
#include <string>
#include <vector>
enum { SKIP_SHADOWS = 1, SKIP_GRASS = 2, SKIP_STATIC = 4, SKIP_INST = 8, SKIP_AO = 16, SKIP_SSR = 32, SKIP_LIGHT = 64, SKIP_MIRROR = 128, SKIP_GLASS = 256, SKIP_TAA = 512, SKIP_POST = 1024 };
struct Meter {
    bool on = false, time = false, sync = false, fill = false; bool count = false; int skip = 0;                 // skip: passes left out, to see what the frame takes without them; count: only say what would be drawn
    long tris = 0, draws = 0, calls = 0 /* of the still world and the things: what the driver was really asked */; double cull = 0, cullCpu = 0;                 // since the last tick; cull: seconds of choosing what to draw, cullCpu: what this thread itself worked on that
    struct Pass { std::string name; std::vector<float> gpu, wall; float tris = 0, draws = 0, fill = 0; int n = 0, nf = 0; };
    struct Run { std::vector<Pass> pass; std::vector<float> each /* time of a stretch of frames until the GPU has finished, shared among them */, frame, cull, cpu; } *run = nullptr;
    void mark(const char* name); void drain(bool wait); int bits() const;      // bits: how many the driver's timer has, 0 if it cannot time
};
struct Mark { std::string what; double at; long now, most; }; extern std::vector<Mark> gMarks; extern void (*gMarkTold)(const char* what), (*gPassTold)(const char* name) /* after every pass; none: a picture begins */; extern const char* volatile gPassNow; /* the last pass that was sent off */ extern const double gBegun; extern double gCost[24]; /* MB that each way of saving work (switches.h) holds, and after them the classes of materials */ long heldMB(long* most);      // memory.cpp
struct Renderer; std::string pictureFault(Renderer& r);      // fault.cpp: black, or numbers that are none
extern Meter gMeter; double cpuSeconds();      // what this thread itself has worked, without the time it waited
