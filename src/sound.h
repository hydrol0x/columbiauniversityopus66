// What the campus sounds like. soundStart once, when world and collision stand; soundFrame once a frame, after the walker has moved: it only counts and gives orders, all mixing happens on the sound card's thread.
#pragma once
#include <string>
#include "moment.h"
#include "core.h"
struct Bvh; struct Walker; struct World;
void soundStart(World& w, const Bvh& walls, bool device = true);      // before the plans of the world are dropped (roads); returns at once: recordings and loudspeaker are fetched behind its back
void soundFrame(const Walker& s, vec3 eye, float yaw, const Moment& m, float dt);
void soundAt(const char* name, vec3 at, float spl);      // one short sound of that family at a place, so loud (dB(A) at a metre): things that are used, hands
void soundHush(float level);      // 1 as it is, 0 nothing: fades there in a third of a second (menu open, window not in front)
void soundStop();
void soundRotors(float turns, float push);      // the drone one flies: turns a second of its motors, share of their strength; 0, 0 when it is not in the air
void soundLoop(const char* clip, float level, float rate, float cut);      // a sound of the bank that goes on at the walker while its level is over 0 (board.cpp); rate 1 as recorded, cut: corner in Hz
void soundHit(const char* clip, float level, float rate);
float birdVoice(int id);      // how loud the bird of this number (birds.h) is at this moment, 0 silent .. 1: its beak and throat follow
enum { SND_MASTER, SND_STEPS, SND_BIRDS, SND_CITY, SND_WEATHER, SND_THINGS, SND_MUTE, SND_ROWS };      // the sliders 0..1, .7 being as recorded; footsteps start at SND_FEET; mute 0 or 1
#ifdef __EMSCRIPTEN__
constexpr float SND_FEET = .7f;      // where that slider stands at the start: on the page as recorded, as its owner likes it
#else
constexpr float SND_FEET = .3f;      // in the program quieter, as its owner does
#endif
float soundGet(int row); void soundSet(int row, float v); const char* soundRowName(int row);
int soundListen(World& w, const std::string& script, const std::string& wav);      // --listen: a scripted walk written to a .wav and, beside it, a list of all that was heard
