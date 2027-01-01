#include "stand.h"
#include "core.h"
#include "gesture.h"
#include "person.h"
namespace stances {
static const char* NAME[WAYS] = {"wait", "wait_lean", "wait_pocket", "wait_pockets", "wait_hip", "wait_clasp", "listen_folded", "listen_straps"};
int clip(uint8_t way) { static int C[WAYS]; static bool named = false; if (!named) { named = true; personLoad(); for (int k = 0; k < WAYS; k++) C[k] = personClip(NAME[k]); } return C[way < WAYS ? way : 0]; }
static uint8_t choose(int id, long beat, uint8_t was, bool hands, const PersonDraw& d, uint32_t taken) {
    static const float OFTEN[WAYS] = {.8f, 1.6f, 1.3f, 1.1f, .7f, .7f, 1.1f, 1.f}; float best = -1; uint8_t to = PLAIN;      // of all that are free the one with the highest throw
    for (int k = 0; k < WAYS; k++) { if ((!hands && k > LEAN) || (d.tote && k > LEAN && k != POCKET) /* a bag of cloth on the shoulder bursts through the shirt over such an arm: people.cpp */ || (k == STRAPS && !d.bag) || ((k == POCKET || k == POCKETS) && d.build > 3 && d.build < 7) /* their fingers come through the trousers there, passers-by have the same rule (people.cpp) */ || (k == CLASP && d.coat && d.build == 7) /* and these go under in the coat */) continue; float f = OFTEN[k] * (.25f + hashf(id * 53 + int(beat % 100000) * 7, 60 + k)); if (k == was) f *= .1f; if (taken >> k & 1) f *= .01f; if (f > best) best = f, to = uint8_t(k); } return to;
}
void step(Stance& s, int id, double t, float dt, bool hands, const PersonDraw& d, const std::function<uint32_t()>& taken) {
    const double P = 22 + 34 * hashf(id, 58), a = t / P + hashf(id, 59); const long beat = long(std::floor(a)); const double left = (1 - (a - double(beat))) * P; const bool stays = hands || s.way <= LEAN;
    if (s.beat != beat && (s.on < .06f || s.beat < 0)) s.way = choose(id, beat, s.beat < 0 ? uint8_t(WAYS) : s.way, hands, d, taken()), s.beat = beat; else if (!stays && s.on < .06f) s.way = PLAIN;
    const float to = s.beat == beat && left > .95 && (hands || s.way <= LEAN) ? 1.f : 0.f; s.on += clampf(to - s.on, -dt / .85f, dt / 1.2f);
}
bool elsewhere(Stance& s, float dt, bool here, float view, float pitch) {
    if (here || std::fabs(std::remainder(view - s.view, 2 * PI)) > .02f || std::fabs(pitch - s.pitch) > .02f) s.still = 0, s.view = view, s.pitch = pitch; else s.still += dt; return s.still > 90;
}
static uint8_t chooseSeat(int id, long beat, uint8_t was, bool step, const PersonDraw& d, uint32_t taken) {
    static const float OFTEN[SEATS] = {1.1f, .8f, 1, 1}; float best = -1; uint8_t to = THIGHS;
    for (int k = 0; k < SEATS; k++) { if ((k == LAP && step) /* that one holds a telephone */ || (k == BESIDE && d.sling) /* there the bag lies */ || (k == CROSSED && step && d.build > 3) /* their shoulders come through the pullover */) continue; float f = OFTEN[k] * (.25f + hashf(id * 59 + int(beat % 100000) * 7, 70 + k)); if (k == CROSSED && d.coat && d.build) f *= .3f; /* the coat stands off */ if (k == was) f *= .1f; if (taken >> k & 1) f *= .01f; if (f > best) best = f, to = uint8_t(k); } return to;
}
void sit(Stance& s, int id, double t, float dt, bool hands, bool step, bool gone, const PersonDraw& d, const std::function<uint32_t()>& taken) {
    const double P = 40 + 50 * hashf(id, 68), a = t / P + hashf(id, 69); const long beat = long(std::floor(a)); const double left = (1 - (a - double(beat))) * P; const bool phone = gone && step && hands, rests = s.way == THIGHS || s.on < .01f; if (rests) s.on = 0;
    if (phone) { if (rests) s.way = LAP; } else if (s.way == LAP && step) { if (rests) s.way = THIGHS; } else if (s.beat != beat && (rests || s.beat < 0)) s.way = chooseSeat(id, beat, s.beat < 0 ? uint8_t(SEATS) : s.way, step, d, taken()), s.beat = beat;
    const bool on = s.way != THIGHS && hands && (s.way == LAP && step ? phone : !phone && s.beat == beat && left > 1.2); s.on += clampf(float(on) - s.on, -dt / 1.1f, dt / 1.4f);
}
void seated(PersonIn in, const Stance& s, bool step, Bones& out) {
    static int C[2][SEATS]; static bool named = false; if (!named) { named = true; const char* N[2][SEATS] = {{"sit_bench_a", "sit_bench_b", "sit_bench_c", "sit_bench_d"}, {"sit_step_a", "sit_step_b", "sit_step_c", "sit_step_d"}}; personLoad(); for (int f = 0; f < 2; f++) for (int k = 0; k < SEATS; k++) C[f][k] = personClip(N[f][k]); }
    const auto pose = [&](int k, Bones& b) { in.clip = C[step][k]; if (in.clip < 0) in.clip = C[step][THIGHS]; in.phase = in.time / personClipTime(in.clip); personPose(in, b); };
    const float k = s.way == THIGHS || s.way >= SEATS || (s.beat < 0 && s.way != LAP) ? 0.f : s.on * s.on * s.on * (s.on * (s.on * 6 - 15) + 10); if (k < 1) pose(THIGHS, out); if (k >= 1) pose(s.way, out); else if (k > 0) { Bones b; pose(s.way, b); gesture::blend(out, b, in.build, k); }
}
}
