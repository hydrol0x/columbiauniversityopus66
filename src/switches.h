// Ways of drawing the same picture with less work. Each can be put out by itself, to compare pictures (a line "set NAME 0" in a list of shots) and to time it on the machine that matters (bench.cpp).
#pragma once
struct Switch { const char* name; const char* what; int on; };
enum { SW_WEDGE, SW_FARSHADE, SW_STRIPS, SW_SLIM, SW_BLOCKERS, SW_TWIN, SW_SKYLINE, SW_NEARFIRST, SW_ORDER, SW_RUNS, SW_COARSE, SW_SEEN, SW_DISTANT, SW_PLANTS, SW_KEPT, SW_SLIMTAA, SW_STEP, SW_FARWORLD, SW_NEARBY, SW_FACES, SW_SITS, SW_WORN, SW_VEIL, SW_OPENSHADE, SW_EVENING, SW_COUNT };
static_assert(SW_COUNT < 32, "gCost in meter.h has a place for each and one more");
extern Switch gSwitch[SW_COUNT]; inline int sw(int k) { return gSwitch[k].on; } bool setSwitch(const char* name, int on);
