// When a bird speaks. Where each one sits or flies is known to birds.h; here is what its kind has to say, how often, in which season and at which hour. The voices themselves, recorded or computed: tools/cook_birds.py.
#pragma once
#if __has_include("birds.h")
#include "birds.h"
#else
enum BirdKind { BIRD_STARLING, BIRD_SPARROW, BIRD_PIGEON, BIRD_CROW, BIRD_CARDINAL, BIRD_JAY, BIRD_MOCKINGBIRD, BIRD_YELLOWTHROAT, BIRD_KINDS };
struct BirdNow { int id = 0, kind = 0; vec3 p, v; bool flying = false; int takeoffs = 0; bool male = true, wary = false; };
inline const std::vector<BirdNow>& birdsNow() { static const std::vector<BirdNow> none; return none; }
#endif
inline constexpr bool BIRD_CALLS = false;      // the voices of starling, sparrow, pigeon, crow, cardinal, jay, mockingbird, yellowthroat
// Decibels at a metre, song and call; song: how many in a row, seconds from one to the next (mockingbird: from the end of one phrase), seconds of silence after the row; then the same for calls, and how large their
// share is while the kind is in song. All of it at the soft and sparse end of what they do in life: one bird speaks, and then for a while none.
struct BirdHabit { const char *name, *song, *call, *off; float splSong, splCall; int n0, n1; float g0, g1, r0, r1; int c0, c1; float h0, h1, share; };
inline const BirdHabit& birdHabit(int kind) {
    static const BirdHabit H[BIRD_KINDS] = {
        {"starling", "bird_starling.song", "bird_starling.call", "bird_small.off", 73, 72, 1, 1, 1, 4, 40, 120, 1, 4, .7f, 3, .5f}, {"sparrow", "bird_sparrow.song", "bird_sparrow.song", "bird_small.off", 74, 72, 4, 12, .6f, 1.5f, 30, 110, 1, 1, 1, 2, .05f},
        {"pigeon", "bird_pigeon.song", "", "bird_pigeon.off", 64, 0, 1, 3, 4, 7, 60, 240, 0, 0, 1, 1, 0}, {"crow", "bird_crow.song", "bird_crow.song", "bird_crow.off", 92, 92, 2, 5, .52f, .95f, 60, 240, 2, 4, .5f, .9f, .5f},
        {"cardinal", "bird_cardinal.song", "bird_cardinal.call", "bird_small.off", 83, 73, 3, 9, 6, 11, 50, 180, 3, 8, .6f, 1.6f, .3f}, {"jay", "bird_jay.song", "bird_jay.song", "bird_small.off", 89, 82, 1, 4, .55f, 1, 60, 240, 1, 3, .9f, 1.7f, .25f},
        {"mockingbird", "bird_mockingbird.song", "bird_mockingbird.call", "bird_small.off", 82, 78, 8, 28, .3f, .9f, 25, 100, 2, 4, .3f, .8f, .04f}, {"yellowthroat", "bird_yellowthroat.song", "bird_yellowthroat.call", "bird_small.off", 81, 70, 2, 7, 10, 22, 50, 180, 2, 6, 1, 3, .25f}};
    return H[kind];
}
// how much a kind is in song, 0..1. up: 0 by night .. 1 by day; dawn: 0 .. 1 in the first two hours of light
inline float birdZeal(int kind, float up, float dawn, float (*season)(float, float, float, float), float d) {
    const float day = up * (.4f + .6f * dawn);
    switch (kind) {
    case BIRD_STARLING: return up * std::max(.2f, std::max(.6f * season(d, 20, 170, 12), .5f * season(d, 245, 340, 15))); case BIRD_SPARROW: return up * (.55f + .45f * season(d, 60, 220, 12)); case BIRD_PIGEON: return up * (.25f + .75f * season(d, 60, 270, 20));
    case BIRD_CROW: return up * .6f; case BIRD_CARDINAL: return day * season(d, 40, 235, 15); case BIRD_JAY: return up * (.35f + .65f * season(d, 235, 320, 15));      // it buries acorns then, and screams
    case BIRD_MOCKINGBIRD: return std::max(season(d, 60, 215, 12) * std::max(up, .7f * season(d, 105, 205, 8) * (1 - up)) /* one without a mate sings through nights of spring and early summer */, .6f * season(d, 245, 310, 12) * up); case BIRD_YELLOWTHROAT: return day * season(d, 115, 208, 6);      // end of April to July
    }
    return 0;
}
struct BirdTalk { double next = 0, since = -9; int left = 0, clip = -1, which = -1, same = 0, takeoffs = 0; float rate = 1; bool known = false, seen = false, song = true; };
