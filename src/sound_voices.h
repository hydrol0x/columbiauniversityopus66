// The voices of those who stand together and talk: a murmur whose words nobody can make out, and a laugh now and then. All of it is reckoned here, nobody was recorded: a pulse of the vocal cords, breath, and five
// resonances of a throat that glide from one vowel to the next. It says syllables, not words, and stays dark on purpose (sound_world.cpp takes its heights away): what is heard is that people speak, and where.
#pragma once
#include "core.h"
namespace voices {
constexpr int R = 16000;
#ifdef __EMSCRIPTEN__
constexpr int TALKS = 2, SECONDS = 9;      // of each kind; a page has less room
#else
constexpr int TALKS = 3, SECONDS = 14;
#endif
constexpr int LAUGHS = 3, ALL = 2 * (TALKS + LAUGHS);
struct Ring { float a = 0, b = 0, c = 0, y1 = 0, y2 = 0; void at(float f, float w) { const float r = std::exp(-PI * w / R); c = -r * r; b = 2 * r * std::cos(2 * PI * f / R); a = 1 - b - c; } float go(float x) { const float y = a * x + b * y1 + c * y2; y2 = y1; y1 = y; return y; } };      // one resonance
// What the mouth does, every five milliseconds
struct Mouth { float hz = 0, voice = 0, breath = 0, hiss = 0, f[3] = {500, 1500, 2500}; };
struct Throat {
    Rng g; float longer /* 1 a man, 1.17 a woman: her throat is shorter and all resonances lie higher */, hz; std::vector<Mouth> m;
    Throat(uint32_t seed, bool woman, float hz_) : g(seed), longer(woman ? 1.17f : 1.f), hz(hz_) {}
    void put(float sec, const Mouth& a, const Mouth& b) { const int n = std::max(1, int(sec * 200 + .5f)); for (int i = 0; i < n; i++) { const float u = (i + .5f) / n; Mouth q; q.hz = mixf(a.hz, b.hz, u); q.voice = mixf(a.voice, b.voice, u); q.breath = mixf(a.breath, b.breath, u); q.hiss = mixf(a.hiss, b.hiss, u); for (int k = 0; k < 3; k++) q.f[k] = mixf(a.f[k], b.f[k], u); m.push_back(q); } }
    // one breath of speech: some syllables, each with its onset and a vowel; the pitch sinks to the end and jumps where a syllable is stressed
    void phrase(int n) {
        static const float V[10][3] = {{300, 2200, 2900}, {400, 1950, 2550}, {550, 1780, 2480}, {680, 1650, 2420}, {720, 1120, 2450}, {600, 900, 2450}, {450, 1050, 2300}, {340, 950, 2250}, {620, 1230, 2400}, {500, 1450, 2480}};
        const float pace = g.range(.85f, 1.2f), top = hz * g.range(1.05f, 1.22f), end = hz * (g.f() < .2f ? 1.25f : .80f) /* now and then a question */; for (int k = 0; k < n; k++) {
            const float u = float(k) / std::max(1, n - 1); const bool stress = g.f() < .35f, last = k == n - 1; const float* v = V[g.f() < .4f ? 9 : g.i(10)]; const float* v2 = g.f() < .25f ? V[g.i(10)] : v; Mouth q; q.hz = mixf(top, end, u * u * .5f + u * .5f) * (stress ? g.range(1.08f, 1.26f) : g.range(.96f, 1.04f)); q.voice = (stress ? 1.f : g.range(.5f, .8f)) * mixf(1, .7f, u); q.breath = .10f * q.voice; for (int e = 0; e < 3; e++) q.f[e] = v[e] * longer;
            Mouth on = q; const int how = g.i(6); float t = .06f; on.hz *= .95f; if (how < 2) { on.voice = .02f; on.f[0] = 260 * longer; on.f[1] = (g.f() < .5f ? 1000.f : 1750.f) * longer; put(t = g.range(.035f, .065f), on, on); }      // p, t, k: shut, then open
            else if (how == 2) { on.voice *= .32f; on.f[0] = 270 * longer; on.f[1] = 1150 * longer; put(t = .06f, on, on); }      // m, n: hums through the nose
            else if (how == 3) { on.voice = g.f() < .5f ? .05f : .2f; on.hiss = g.range(.4f, .9f); on.breath = 0; put(t = g.range(.06f, .10f), on, on); }      // s, f, sh
            else if (how == 4) { on.voice *= .6f; on.f[0] = 320 * longer; on.f[1] = (g.f() < .5f ? 750.f : 1900.f) * longer; }      // w, y, l: glides
            const float len = pace * (stress ? .165f : .10f) * (last ? 1.7f : 1) * g.range(.8f, 1.25f); put(.045f, on, q); Mouth z = q; for (int e = 0; e < 3; e++) z.f[e] = v2[e] * longer; z.voice *= .8f; if (last) z.voice *= .35f, z.hz *= .92f; put(len, q, z); }
        rest(.05f);
    }
    void rest(float sec) { Mouth q = m.empty() ? Mouth() : m.back(); if (m.empty()) q.hz = hz; Mouth z = q; z.voice = z.breath = z.hiss = 0; put(.03f, q, z); put(sec, z, z); }
    // ha, ha, ha: breath, then a short high cry that sinks, each a little lower and weaker than the one before it, and at the end the air comes back
    void laugh() {
        const int n = 4 + g.i(4); const float top = hz * g.range(1.55f, 1.9f), beat = g.range(.185f, .225f), wide = longer * g.range(.95f, 1.05f); const float a[3] = {g.range(560, 700), g.range(1250, 1500), 2500}; Mouth h, v; for (int e = 0; e < 3; e++) h.f[e] = v.f[e] = a[e] * wide; h.hz = top;
        for (int k = 0; k < n; k++) { const float u = float(k) / n, loud = (k ? 1.f : .75f) * std::pow(1 - .75f * u, 1.2f); v.hz = top * (1 - .38f * u) * g.range(.96f, 1.05f); v.voice = loud; v.breath = .22f * loud; h.hz = v.hz * .92f; h.voice = 0; h.breath = .30f * loud; const float b = beat * (1 + .25f * u) * g.range(.93f, 1.07f); put(b * .12f, h, h); put(b * .16f, h, v); Mouth z = v; z.hz *= .86f; z.voice *= .55f; put(b * .34f, v, z); h.hz = z.hz; h.voice = 0; h.breath = .16f * loud; put(b * .38f, z, h); }
        h.breath = 0; put(.12f, h, h); Mouth in = h; in.breath = .10f; in.f[1] *= 1.15f; put(.16f, h, in); in.breath = 0; put(.14f, in, in);
    }
    std::vector<float> sing() {      // from what the mouth does to what is heard
        std::vector<float> o(m.size() * size_t(R / 200)); Ring r[5]; float ph = 0, was = 0, jit = 1, shim = 1, lo = 0, h1 = 0, h2 = 0, low = 0; Mouth q = m.empty() ? Mouth() : m[0]; const float s = 1 - std::exp(-1.f / (.011f * R)), sf = 1 - std::exp(-1.f / (.020f * R)); r[3].at(3400 * longer, 220); r[4].at(4500 * longer, 300); Ring sh; sh.at(3900, 1500);
        for (size_t i = 0; i < o.size(); i++) { const Mouth& w = m[i / size_t(R / 200)]; q.hz += (w.hz - q.hz) * sf; q.voice += (w.voice - q.voice) * s; q.breath += (w.breath - q.breath) * s; q.hiss += (w.hiss - q.hiss) * s; for (int e = 0; e < 3; e++) q.f[e] += (w.f[e] - q.f[e]) * sf; if (i % 32 == 0) { r[0].at(q.f[0], 75 + .04f * q.f[0]); r[1].at(q.f[1], 100); r[2].at(q.f[2], 150); }
            ph += q.hz * jit / R; if (ph >= 1) { ph -= 1; jit = g.range(.985f, 1.015f); shim = g.range(.94f, 1.05f); } const float flow = ph < .40f ? .5f - .5f * std::cos(PI * ph / .40f) : ph < .58f ? std::cos(PI * .5f * (ph - .40f) / .18f) : 0.f, d = (flow - was) * R / std::max(q.hz, 60.f) * .16f; was = flow; const float n = g.f() * 2 - 1; low += .5f * (n - low);
            lo += .85f * (d * shim * q.voice + low * q.breath * (.35f + flow) - lo); float x = lo; for (Ring& k : r) x = k.go(x); x += sh.go(n) * q.hiss * .10f; h1 += .036f * (x - h1); x -= h1; h2 += .018f * (x - h2); o[i] = x - h2; }
        return o;
    }
};
inline void level(std::vector<float>& x, float to, bool loudest) {      // to this root mean square, taken while there is something (what goes on) or in the loudest twentieth of a second (what is short)
    const size_t w = R / 20; std::vector<double> e; double top = 0; for (size_t i = 0; i + w <= x.size(); i += w) { double s = 0; for (size_t k = i; k < i + w; k++) s += double(x[k]) * x[k]; e.push_back(s / double(w)); top = std::max(top, e.back()); } double sum = 0; int n = 0; for (double v : e) if (v > top * 1e-3) sum += v, n++; const double was = std::sqrt(loudest ? top : sum / std::max(1, n)); if (was > 0) for (float& v : x) v *= float(to / was);
}
struct Made { const char* name; std::vector<float> x; bool loop; };
inline Made one(int k) {      // the k-th of ALL: men, women, then their laughs
    const bool woman = k % 2; const int n = k / 2; static const float LOW[2][3] = {{104, 122, 138}, {188, 208, 228}}; Throat t(uint32_t(900 + k * 17), woman, LOW[woman][n % 3]); if (n >= TALKS) { t.rest(.01f); t.laugh(); auto x = t.sing(); level(x, .1f, true); return {woman ? "laugh_f" : "laugh_m", std::move(x), false}; }
    t.rest(.05f); while (t.m.size() < size_t(200 * (SECONDS - 3))) { t.phrase(3 + t.g.i(9)); t.rest(t.g.f() < .3f ? t.g.range(.6f, 1.1f) : t.g.range(.15f, .45f)); } auto x = t.sing(); level(x, .05f, false); return {woman ? "talk_f" : "talk_m", std::move(x), true};      // begins and ends in silence, so its ends meet
}
}
