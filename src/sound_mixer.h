// What turns voices into two channels: clips read at any speed, both ears with their delay and shadow, echoes of near walls, the tail of courts and porches. It knows nothing of the campus (sound_world.cpp).
// One thread asks for things (the game), one renders (the sound card's). Between them stands a ring of short orders and a few atomics; neither ever waits for the other.
#pragma once
#include "core.h"
#include <functional>
struct Clip { int file = -1, first = 0, count = 0; bool loop = false; float add = 0; };                 // one sound in a file; add: decibels it lies under the level of its kind
struct SoundFile { std::string name; std::vector<int16_t> s; int rate = 44100; std::atomic<bool> ready{false}; bool want = false, made = false /* worked out here, in no file */, gone = false; double last = -1e9; /* when it was last asked for */ };
struct Bank {                                                                                         // assets/sound, read bit by bit
    std::vector<Clip> clips; std::map<std::string, std::vector<int>> fam; std::vector<std::unique_ptr<SoundFile>> files; size_t next = 0; bool open(); bool windsBit(int samples) /* after open() with `later`: so much of the sounds that are worked out here; true: there is more */; bool later = false; bool voicesBit(); /* and after that the voices of people who talk, one with each call; true: there is more */ bool step(double seconds);      // false when all is read
    // Unpacked, all recordings take 174 megabytes. In a browser only so much of them is held: what is asked for is unpacked within a second or so, and what nobody has asked for longest and no voice is playing goes. 0: all are kept
    size_t limit = 0, held = 0; std::function<bool(int file)> playing;
    const std::vector<int>& of(const std::string& n) const { static const std::vector<int> none; auto it = fam.find(n); return it == fam.end() ? none : it->second; }
    bool ready(int clip) const { if (clip < 0) return false; SoundFile& f = *files[size_t(clips[size_t(clip)].file)]; if (limit) f.last = nowSeconds(); if (f.ready.load(std::memory_order_acquire)) return true; if (limit) f.want = true; return false; }
private:
    std::vector<uint8_t> raw; void* dec = nullptr; std::vector<int16_t> part; size_t at = 0, small = 0; bool pick(); void made(const char* n, std::vector<float> x, int rate, float add, bool loop = true);
};
struct Ears { float gl = 0, gr = 0, dl = 0, dr = 0 /* seconds */, cl = 20000, cr = 20000 /* what the air, a wall or the head leaves: corner in Hz */, send = 0 /* into the tail */, rate = 1; };
struct Tap { float delay = 0, gl = 0, gr = 0, cut = 8000; };      // one echo of the walker's own sounds
struct Mixer {
    static constexpr int FS = 48000, B = 128, H = 64, NV = 56, NT = 10; Bank bank;
    // the game's side
    int play(int clip, const Ears& e, float fadeIn = 0, double start = 0, bool own = false, float cutAfter = 0 /* seconds, then a short fade */);      // start: seconds into the sound; less than 0: so long to wait first. -1: no voice free. What it gives back is a ticket: the voice in the lowest eight bits, above them the how manieth sound of that voice, so that who held it before has no say over the next one
    void set(int t, const Ears& e); void stop(int t, float fade = .3f); static int voice(int t) { return t & 255; } bool mine(int t) const { return t >= 0 && (asked[t & 255] & 0x7fffff) == uint32_t(t >> 8); }
    bool busy(int t) const { const int v = t & 255; return mine(t) && (gen[v].load(std::memory_order_acquire) != asked[v] || live[v].load(std::memory_order_acquire)); }
    bool plays(int f) const { for (int v = 0; v < NV; v++) if (file[v] == f && (gen[v].load(std::memory_order_acquire) != asked[v] || live[v].load(std::memory_order_acquire))) return true; return false; }      // a voice still reads this file
    void gain(float master); void room(float rt, float damp, float wet, float pre, const Tap* t, float small = 0);      // rt: seconds until the tail has fallen by 60 dB; wet: its level against the sound itself; small: 0 a court .. 1 a stair or porch, whose echoes come close together
    // the sound card's side: n frames of two channels
    void process(float* out, int n); std::atomic<float> load{0}, peak{0}; std::atomic<int> voices{0};      // share of one core, loudest sample lately, voices at work
private:
    struct Order { uint8_t what = 0, own = 0; int16_t v = 0; int clip = 0; uint32_t g = 0; float a = 0, b = 0; double start = 0; Ears e; Tap t[NT]; };
    static constexpr int RING = 512; Order ring[RING]; std::atomic<uint32_t> head{0}, tail{0}; bool push(const Order& o);
    int file[NV] = {0}; /* what each voice was last given */ uint32_t asked[NV] = {0}; std::atomic<uint32_t> gen[NV] = {}; std::atomic<bool> live[NV] = {};
    struct Voice { bool on = false, own = false, end = false; const int16_t* s = nullptr; int n = 0; bool loop = false; double pos = 0, inc = 1; Ears now, to; float fade = 1, dfade = 0; int left = 0; float h[H] = {0}, zl[2] = {0}, zr[2] = {0}; } vo[NV];
    void block(float* out, int n); void add(Voice& v, float* L, float* R, float* S, float* O, int n);
    float mg = 0, mgTo = 1, lim = 1, awake = 0; int quiet = 1 << 30;      // awake: rises over a second when the game begins to speak, falls when it falls silent (hidden page, stalled frame)
    float ownLine[1 << 15] = {0}; int ow = 0; Tap tap[2][NT]; float tz[2][NT] = {{0}}, tx = 1; int tnow = 0;
    struct Tank { float l[8][8192] = {{0}}, z[8] = {0}, ap[2][1024] = {{0}}, g[8] = {0}, gTo[8] = {0}, wet = 0, to = 0; bool idle = true; } tank[2]; void answer(Tank& t, int which, const float* in, float* L, float* R, int n);
    float preL[8192] = {0}; int fw = 0; float fd = .3f; int pre = 500; float hpL = 0, hpR = 0; double busySec = 0, realSec = 0;
};
Mixer& mixer();
bool deviceOpen(); void deviceClose();      // sound_device.cpp
