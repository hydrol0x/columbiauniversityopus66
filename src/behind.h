// What the last pictures hid, whatever it was that hid it: terraces, hedges, walls, the trunk before one's eyes (behind.cpp). occlude.cpp knows only the roofs of houses, and at the gate half of all triangles of placed things lay in draws without one pixel.
#pragma once
#include "core.h"
#include <cstdint>
struct Renderer;
struct Behind {
    struct Seen { uint16_t no = 0; uint8_t runs = 0; };             // of one thing: the picture it was last asked about, and in how many of them one after the other it was hidden
    static void look(Renderer& r, const mat4& vp, vec3 eye);        // before all lists: what has come back from the card
    static void take(Renderer& r, const mat4& vp, vec3 eye);        // after all that stands: its depth, sixty-four pixels as one, on its way back
    static bool on();                                               // there is something to ask
    static bool hides(Seen& s, vec3 lo, vec3 hi);                   // nothing of this box can show. Each thing is asked by one thread only
    template <class F> static bool hides(Seen& s, const F& box) { if (!known(s)) { vec3 lo, hi; box(lo, hi); return hides(s, lo, hi); } return s.runs >= AGAIN; }      // the same, where the box costs more than the question: most are asked once in some pictures
    static bool known(const Seen& s); static const int AGAIN = 5;      // so many times hidden
    static void sift(Renderer& r);                                  // takes out of the picture's list what nobody sees
};
