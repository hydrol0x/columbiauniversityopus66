// What the campus sounds like. soundStart once, when world and collision stand; soundFrame once a frame, after the walker has moved: it only counts and gives orders, all mixing happens on the sound card's thread.
#pragma once
#include <string>
#include "moment.h"
#include "core.h"
struct Bvh; struct Walker; struct World;
void soundStart(World& w, const Bvh& walls, bool device = true);      // before the plans of the world are dropped (roads); returns at once: recordings and loudspeaker are fetched behind its back
void soundFrame(const Walker& s, vec3 eye, float yaw, const Moment& m, float dt);
void soundAt(const char* name, vec3 at, float spl);      // one short sound of that family at a place, so loud (dB(A) at a metre): things that are used, hands
void soundWalks(uint32_t id, vec3 feet, float speed, int foot);      // somebody else walks near by; foot: which came down in this frame, 0 left, 1 right, -1 none. To be said in every frame. The people of people.h need not be told
void soundHush(float level);      // 1 as it is, 0 nothing: fades there in a third of a second (menu open, window not in front)
void soundVoice(float near);     // somebody speaks near by, 0 .. 1 how near and loud: the campus goes down a little meanwhile, five decibels at the most. To be said again as long as it lasts
struct SoundRoom { float tail = 0 /* seconds until an echo is gone, 0: nothing known yet */, wet = 0 /* its strength against the sound itself */, damp = 5000 /* Hz */, roof = 0 /* 0 open sky .. 1 indoors */; }; SoundRoom soundRoom();      // how the place round the walker answers, for voices, which the page plays itself (web/voice.js)
void soundStop();
void soundRotors(float turns, float push);      // the drone one flies: turns a second of its motors, share of their strength; 0, 0 when it is not in the air
void soundTalks(uint32_t id, vec3 mouth, bool woman, uint32_t party);      // somebody speaks who is not in people.h (scenes.cpp): to be said in every frame in which they do; party: the same number for all who stand together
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
void soundFilm(const std::string& wav, float dt);      // after soundFrame, for films made picture by picture (soundStart without a device): what sounds in these dt seconds goes behind the rest; dt 0 writes the file
int soundListen(World& w, const std::string& script, const std::string& wav);      // --listen: a scripted walk written to a .wav and, beside it, a list of all that was heard
