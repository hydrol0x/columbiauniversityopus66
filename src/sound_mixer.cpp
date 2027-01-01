#include "sound_mixer.h"
#include "sound_steps.h"
#include "sound_voices.h"
#include <set>
#include <sstream>
#define STB_VORBIS_HEADER_ONLY
#include "stb_vorbis.c"
#if defined(__SSE__)
#include <xmmintrin.h>
#endif
Mixer& mixer() { static Mixer* m = new Mixer; return *m; }      // never destroyed: the sound card may still ask for a moment when the program ends

// ---- the bank ----------------------------------------------------------------------------------------------------------------------------------
bool Bank::open() {
    std::map<std::string, int> id; std::set<std::string> have; for (int other = VARIED_STEPS ? 1 : 0; other >= 0; other--) { std::istringstream in(readText(assetPath(other ? "assets/sound_varied/bank.txt" : "assets/sound/bank.txt"))); std::string l; while (std::getline(in, l)) {
        char f[64], n[64]; Clip c; int lp = 0; if (l.empty() || l[0] == '#' || sscanf(l.c_str(), "%63s %63s %d %d %d %f", f, n, &c.first, &c.count, &lp, &c.add) != 6) continue; if (other) { have.insert(f); const std::string v = std::string("../sound_varied/") + n; snprintf(n, sizeof n, "%s", v.c_str()); } else if (have.count(f)) continue;
        auto it = id.find(n); if (it == id.end()) { it = id.emplace(n, int(files.size())).first; files.emplace_back(new SoundFile); files.back()->name = n; } c.file = it->second; c.loop = lp; fam[f].push_back(int(clips.size())); clips.push_back(c);
    } }
    if (clips.empty()) return false; if (!later) { while (windsBit(1 << 30)) {} while (voicesBit()) {} } return true;
}
bool Bank::windsBit(int samples) {
    // computed here, because nobody can stand still enough to record them: wind in bare twigs, and what a wind does at the opening of the ear
    constexpr int R = 32000, N = 14 * R, X = R; struct Work { Rng g{5}; std::vector<float> a = std::vector<float>(size_t(N + X)), b = a; float y1 = 0, y2 = 0, z1 = 0, z2 = 0, p1 = 0, p2 = 0, w1 = 0, w2 = 0; int at = 0, stage = 0, i = 0; std::vector<float> c; float s1 = 0, s2 = 0, lo = 0; }; static std::unique_ptr<Work> W; if (!W) W = std::make_unique<Work>(); auto& [g, a, b, y1, y2, z1, z2, p1, p2, w1, w2, at, stage, wi, wc, ws1, ws2, wlo] = *W;
    if (at < N + X) { const int to = samples < N + X - at ? at + samples : N + X; for (int i = at; i < to; i++) {
        const float t = float(i) / R, n1 = g.f() * 2 - 1, n2 = g.f() * 2 - 1, f1 = 520 + 260 * (fbm2(t * .9f, 3.5f, 3) - .5f) * 2, f2 = 1250 + 500 * (fbm2(t * 1.3f, 9.5f, 3) - .5f) * 2;
        auto band = [&](float x, float f, float q, float& s1, float& s2) { const float k = 2 * std::sin(PI * f / R); s2 += k * s1; const float h = x - s2 - q * s1; s1 += k * h; return s1; };
        a[size_t(i)] = band(n1, f1, .9f, y1, y2) + .45f * band(n2, f2, 1.1f, z1, z2);
        p1 += .012f * (n1 - p1); p2 += .030f * (n2 - p2); w1 += .02f * (p1 + .5f * p2 - w1); w2 += .0045f * (w1 - w2); const float fl = fbm2(t * 5.f, 20.5f, 3); b[size_t(i)] = (w1 - w2) * (.25f + 2.2f * fl * fl);
    } at = to; return true; }
    if (!stage) {      // each of the following in a step of its own, the longest in several: the pictures go on meanwhile
    for (auto* x : {&a, &b}) { for (int i = 0; i < X; i++) { const float u = float(i) / X * PI / 2; (*x)[size_t(i)] = (*x)[size_t(i)] * std::sin(u) + (*x)[size_t(N + i)] * std::cos(u); } x->resize(size_t(N)); double e = 0; for (float v : *x) e += double(v) * v; const float k = float(.05 / std::sqrt(e / N)); for (float& v : *x) v *= k; }
    made("wind_twigs", std::move(a), R, 0); made("wind_ear", std::move(b), R, 0); stage = 1; return true; }
    // the drone (drone.cpp) at 100 turns a second: each of four motors a little out of tune with the others, three blades a turn, the hum of the motor's seven pairs of poles, and air torn at the tips in time with the blades
    if (stage == 1) { const int M = 3 * R; auto& c = wc; if (c.empty()) c.resize(size_t(M + X / 4)); const float hz[4] = {98.f, 99.f + 1 / 3.f, 101.f, 102.f + 1 / 3.f}; float &s1 = ws1, &s2 = ws2, &lo = wlo; for (const int to = int(std::min<long long>(int(c.size()), (long long)wi + samples)); wi < to; wi++) { const int i = wi; const double t = double(i) / R; float y = 0, wash = 0; for (int m = 0; m < 4; m++) { const double p = 2 * 3.14159265358979 * hz[m] * t + m * 1.7; y += .20f * float(std::sin(p)); for (int k = 1; k <= 7; k++) y += float(std::sin(p * 3 * k + k * k * .9 + m)) * .62f / std::pow(float(k), 1.25f); y += .10f * float(std::sin(p * 14 + m)) + .05f * float(std::sin(p * 42 + 2 * m)); wash += .5f + .5f * float(std::sin(p * 3)); }
        const float n = g.f() * 2 - 1, k = 2 * std::sin(PI * 2600 / R); s2 += k * s1; const float h = n - s2 - .9f * s1; s1 += k * h; lo += .05f * (n - lo); c[size_t(i)] = y + (s1 * .55f + lo * 1.6f) * (.35f + .3f * wash); } if (wi < int(c.size())) return true;
      for (int i = 0; i < X / 4; i++) { const float u = float(i) / (X / 4) * PI / 2; c[size_t(i)] = c[size_t(i)] * std::sin(u) * std::sin(u) + c[size_t(M + i)] * std::cos(u) * std::cos(u); } c.resize(size_t(M)); double e = 0; for (float v : c) e += double(v) * v; const float k = float(.12 / std::sqrt(e / M)); for (float& v : c) v *= k; made("rotors", std::move(c), R, 0); stage = 2; return true; }
    // the jet of the pressure washer (washer.cpp): air and water torn at the nozzle, its patter where it lands, and the pump's three pistons under it
    if (stage == 2) { const int M = 3 * R; std::vector<float> c(size_t(M + X / 4)); float s1 = 0, s2 = 0, t1 = 0, t2 = 0, lo = 0; for (int i = 0; i < int(c.size()); i++) { const float t = float(i) / R, n = g.f() * 2 - 1, k = 2 * std::sin(PI * 4300 / R), k2 = 2 * std::sin(PI * 1150 / R); s2 += k * s1; const float h = n - s2 - 1.1f * s1; s1 += k * h; t2 += k2 * t1; const float h2 = n - t2 - 1.3f * t1; t1 += k2 * h2; lo += .02f * (n - lo); const float pat = .75f + .5f * fbm2(t * 60, 1.5f, 2); float pump = 0; for (int q = 1; q <= 5; q++) pump += std::sin(2 * PI * 87 * q * t + q * q) / float(q); c[size_t(i)] = s1 * .55f + t1 * .75f * pat + lo * .9f + pump * .16f; }
      for (int i = 0; i < X / 4; i++) { const float u = float(i) / (X / 4) * PI / 2; c[size_t(i)] = c[size_t(i)] * std::sin(u) + c[size_t(M + i)] * std::cos(u); } c.resize(size_t(M)); double e = 0; for (float v : c) e += double(v) * v; const float k = float(.075 / std::sqrt(e / M)); for (float& v : c) v *= k; made("jet", std::move(c), R, 0); stage = 3; return true; }
    // the skateboard (board.cpp): four hard wheels over the grain of concrete with a deck that hums along, and a joint now and then; and its tail or its trucks knocking on stone
    { const int M = 4 * R; std::vector<float> c(size_t(M + X / 4)); float a1 = 0, a2 = 0, b1 = 0, b2 = 0, lo = 0, hum = 0, hum2 = 0; const auto band = [&](float x, float f, float q, float& s1, float& s2) { const float k = 2 * std::sin(PI * f / R); s2 += k * s1; const float h = x - s2 - q * s1; s1 += k * h; return s1; }; for (int i = 0; i < int(c.size()); i++) { const float n = g.f() * 2 - 1, grain = .55f + 1.1f * fbm2(float(i) / R * 34, 2.5f, 3); lo += .035f * (n - lo); c[size_t(i)] = (band(n, 340, .55f, a1, a2) * .55f + band(n, 1150, .9f, b1, b2) * .30f + band(lo * 2, 165, .30f, hum, hum2) * .8f) * grain; }
      for (int j = 0; j < 7; j++) for (int w = 0; w < 2; w++) { const int at = int((.23f + j * .55f + .11f * w + .03f * g.f()) * R); for (int i = 0; i < R / 25 && at + i < M; i++) { const float t = float(i) / R; c[size_t(at + i)] += 2.6f * std::exp(-t * 170) * (std::sin(2 * PI * 310 * t) + .5f * std::sin(2 * PI * 870 * t)) * (w ? .8f : 1.f); } }
      for (int i = 0; i < X / 4; i++) { const float u = float(i) / (X / 4) * PI / 2; c[size_t(i)] = c[size_t(i)] * std::sin(u) + c[size_t(M + i)] * std::cos(u); } c.resize(size_t(M)); double e = 0; for (float v : c) e += double(v) * v; const float k = float(.09 / std::sqrt(e / M)); for (float& v : c) v *= k; made("rolling", std::move(c), R, 0);
      std::vector<float> h(size_t(R / 3)); float z = 0; for (int i = 0; i < int(h.size()); i++) { const float t = float(i) / R, n = g.f() * 2 - 1; z += .35f * (n - z); h[size_t(i)] = z * std::exp(-t * 260) * 1.1f + .42f * std::exp(-t * 46) * std::sin(2 * PI * 412 * t) + .30f * std::exp(-t * 70) * std::sin(2 * PI * 957 * t + .6f) + .16f * std::exp(-t * 110) * std::sin(2 * PI * 2140 * t) + .22f * std::exp(-t * 30) * std::sin(2 * PI * 168 * t); h[size_t(i)] *= .62f * std::min(1.f, i / 12.f); } made("clack", std::move(h), R, 0, false);
      std::vector<float> s(size_t(R * 2 / 5)); float p = 0, y = 0; for (int i = 0; i < int(s.size()); i++) { const float t = float(i) / R, f = 118 + 60 * std::min(1.f, t / .13f), n = g.f() * 2 - 1; p += 2 * PI * f / R; y += .12f * (n - y); s[size_t(i)] = (std::exp(-t * 13) * (.34f * std::sin(p) + .17f * std::sin(p * 2.76f) + .09f * std::sin(p * 5.4f + .3f * std::sin(p))) + y * .30f * std::exp(-t * 22)) * std::min(1.f, i / 60.f); } made("spring", std::move(s), R, 0, false); }      // the spring of the pogo stick (pogo.cpp)
    W.reset(); return false;
}
bool Bank::voicesBit() { static int k = 0; if (k < voices::ALL) { voices::Made v = voices::one(k++); made(v.name, std::move(v.x), voices::R, 0, v.loop); } return k < voices::ALL; }
void Bank::made(const char* n, std::vector<float> x, int rate, float add, bool loop) {
    files.emplace_back(new SoundFile); auto& f = *files.back(); f.name = n; f.rate = rate; f.s.resize(x.size()); for (size_t i = 0; i < x.size(); i++) f.s[i] = int16_t(clampf(x[i], -1, 1) * 32767); f.made = true; f.ready.store(true, std::memory_order_release);
    Clip c; c.file = int(files.size()) - 1; c.count = int(x.size()); c.loop = loop; c.add = add; fam[n].push_back(int(clips.size())); clips.push_back(c);
}
// Where only a part of them is held: which one is unpacked next. First what has been asked for, then short ones (steps, doors, a word) as long as there is room to spare
bool Bank::pick() {
    int best = -1; for (size_t k = 0; k < files.size(); k++) if (auto& f = *files[k]; f.want && !f.ready.load() && !f.gone && (best < 0 || f.last > files[size_t(best)]->last)) best = int(k);
    if (best < 0 && held < limit / 2) for (; small < files.size() && best < 0; small++) { size_t n = 0; for (auto& c : clips) if (c.file == int(small)) n = std::max(n, size_t(c.first) + size_t(c.count)); if (n * 2 < 160000 && !files[small]->ready.load() && !files[small]->gone) best = int(small); }
    if (best < 0) return false; size_t n = 0; for (auto& c : clips) if (c.file == best) n = std::max(n, size_t(c.first) + size_t(c.count)); const double now = nowSeconds();
    while (held + n * 2 > limit) { int who = -1; for (size_t k = 0; k < files.size(); k++) if (auto& f = *files[k]; f.ready.load() && !f.made && now - f.last > 2 && !(playing && playing(int(k))) && (who < 0 || f.last < files[size_t(who)]->last)) who = int(k); if (who < 0) break; auto& f = *files[size_t(who)]; f.ready.store(false); f.want = false; held -= f.s.size() * 2; std::vector<int16_t>().swap(f.s); }
    next = size_t(best); return true;
}
bool Bank::step(double seconds) {
    const double t = nowSeconds();
    while (next < files.size() || limit) {
        if (limit && !dec && !pick()) return true; SoundFile& f = *files[next]; if (f.ready.load()) { next++; continue; }
        if (!dec) { int e = 0; if (!readFile(assetPath("assets/sound/" + f.name + ".ogg"), raw) || !(dec = stb_vorbis_open_memory(raw.data(), int(raw.size()), &e, nullptr))) { fprintf(stderr, "sound: cannot read %s.ogg\n", f.name.c_str()); f.gone = true; next++; continue; } auto* d = static_cast<stb_vorbis*>(dec); f.rate = int(stb_vorbis_get_info(d).sample_rate); part.assign(stb_vorbis_stream_length_in_samples(d), 0); at = 0; }
        auto* d = static_cast<stb_vorbis*>(dec); int got = 0;
        while (at < part.size() && (got = stb_vorbis_get_samples_short_interleaved(d, 1, &part[at], int(std::min<size_t>(part.size() - at, 8192)))) > 0) { at += size_t(got); if (nowSeconds() - t > seconds) return true; }
        size_t need = 0; for (auto& c : clips) if (c.file == int(next)) need = std::max(need, size_t(c.first) + size_t(c.count)); part.resize(std::max(part.size(), need), 0);
        stb_vorbis_close(d); dec = nullptr; f.s.swap(part); part = {}; held += f.s.size() * 2; f.ready.store(true, std::memory_order_release); next++; if (nowSeconds() - t > seconds) return limit || next < files.size();
    }
    decltype(raw)().swap(raw); return false;
}

// ---- orders -----------------------------------------------------------------------------------------------------------------------------------
bool Mixer::push(const Order& o) { const uint32_t h = head.load(std::memory_order_relaxed); if (h - tail.load(std::memory_order_acquire) >= RING) return false; ring[h % RING] = o; head.store(h + 1, std::memory_order_release); return true; }
int Mixer::play(int clip, const Ears& e, float fadeIn, double start, bool own, float cutAfter) {
    if (!bank.ready(clip)) return -1; for (int v = 0; v < NV; v++) if (gen[v].load(std::memory_order_acquire) == asked[v] && !live[v].load(std::memory_order_acquire)) {
        file[v] = bank.clips[size_t(clip)].file; Order o; o.what = 1; o.own = own; o.v = int16_t(v); o.clip = clip; o.g = asked[v] + 1; o.a = fadeIn; o.b = cutAfter; o.start = start; o.e = e; if (!push(o)) return -1; asked[v]++; return int((asked[v] & 0x7fffff) << 8) | v; }
    return -1;
}
void Mixer::set(int t, const Ears& e) { if (!mine(t)) return; Order o; o.what = 2; o.v = int16_t(voice(t)); o.e = e; push(o); }
void Mixer::stop(int t, float f) { if (!mine(t)) return; Order o; o.what = 3; o.v = int16_t(voice(t)); o.a = f; push(o); }
void Mixer::gain(float g) { Order o; o.what = 5; o.a = g; push(o); }
static const int kLen[2][8] = {{1423, 1787, 2141, 2549, 3067, 3659, 4337, 5051}, {241, 307, 379, 449, 541, 631, 743, 857}}, kAp[2][2] = {{211, 337}, {67, 113}};      // 30 to 105 ms, the size of courts; 5 to 18 ms, that of a porch or a stair
void Mixer::room(float rt, float damp, float w, float p, const Tap* t, float small) { Order o; o.what = 4; o.a = rt; o.b = damp; o.start = w; o.e.dl = p; o.e.dr = small; o.own = t != nullptr; if (t) for (int i = 0; i < NT; i++) o.t[i] = t[i]; push(o); }

// ---- the rendering ---------------------------------------------------------------------------------------------------------------------------
static inline float pole(float hz) { return hz >= 19000 ? 1.f : 1 - std::exp(-2 * PI * hz / Mixer::FS); }
void Mixer::add(Voice& v, float* L, float* R, float* S, float* O, int n) {
    const float k = 1.f / n; Ears a = v.now; const float q = .30f;      // glides towards what was asked, a block at a time
    auto go = [&](float& x, float to) { x += (to - x) * q; }; go(v.now.gl, v.to.gl); go(v.now.gr, v.to.gr); go(v.now.dl, v.to.dl); go(v.now.dr, v.to.dr); go(v.now.cl, v.to.cl); go(v.now.cr, v.to.cr); go(v.now.send, v.to.send); go(v.now.rate, v.to.rate);
    const double inc = v.inc * v.now.rate; if (v.pos < 0 && v.pos + inc * n < -4) { v.pos += inc * n; return; }      // not yet
    if (v.left > 0 && (v.left -= n) <= 0) { v.end = true; v.dfade = -1.f / (.05f * FS); }
    float f0 = v.fade, f1 = clampf(v.fade + v.dfade * n, 0, 1); v.fade = f1; if (v.end && f1 <= 0) v.on = false;
    const float e0 = f0 * (1.83f - .83f * f0), e1 = f1 * (1.83f - .83f * f1);      // two crossing fades keep the loudness
    const float loud = std::max(std::max(std::max(a.gl, a.gr), std::max(v.now.gl, v.now.gr)), v.now.send) * std::max(f0, f1);
    if (loud < 1e-5f) { v.pos += inc * n; if (v.loop) { while (v.pos >= v.n) v.pos -= v.n; } else if (v.pos >= v.n) v.on = false; memset(v.h, 0, sizeof v.h); return; }
    float x[H + B]; memcpy(x, v.h, sizeof v.h); const int16_t* s = v.s; double p = v.pos; const float to1 = 1 / 32768.f;
    if (int(p) >= 1 && p + inc * n + 3 < v.n) { const int b = int(p); const float fr = float(p - b), in = float(inc); const int16_t* d = s + b; float T[B], A0[B], A1[B], A2[B], A3[B]; for (int i = 0; i < n; i++) { const float u = fr + in * i; const int j = int(u); T[i] = u - j; A0[i] = d[j - 1]; A1[i] = d[j]; A2[i] = d[j + 1]; A3[i] = d[j + 2]; }      // fetching apart from reckoning: the second loop goes four at a time
        for (int i = 0; i < n; i++) { const float t = T[i], y0 = A0[i], y1 = A1[i], y2 = A2[i], y3 = A3[i], c1 = .5f * (y2 - y0), c2 = y0 - 2.5f * y1 + 2 * y2 - .5f * y3, c3 = .5f * (y3 - y0) + 1.5f * (y1 - y2); x[H + i] = (((c3 * t + c2) * t + c1) * t + y1) * to1; } p += inc * n; }
    else for (int i = 0; i < n; i++) { const int j = int(std::floor(p)); const float t = float(p - j); auto at = [&](int q2) -> float { if (v.loop) { q2 = q2 < 0 ? q2 + v.n : q2 >= v.n ? q2 - v.n : q2; return s[q2]; } return q2 < 0 || q2 >= v.n ? 0.f : float(s[q2]); }; const float y0 = at(j - 1), y1 = at(j), y2 = at(j + 1), y3 = at(j + 2); const float c1 = .5f * (y2 - y0), c2 = y0 - 2.5f * y1 + 2 * y2 - .5f * y3, c3 = .5f * (y3 - y0) + 1.5f * (y1 - y2); x[H + i] = (((c3 * t + c2) * t + c1) * t + y1) * to1; p += inc; if (p >= v.n) { if (v.loop) p -= v.n; else { p = v.n + 8; } } }
    v.pos = p; if (!v.loop && p >= v.n) { v.on = false; } for (int i = 0; i < n; i++) x[H + i] *= e0 + (e1 - e0) * k * i; memcpy(v.h, x + n, sizeof v.h);
    if (v.own) { const float g = .5f * (v.now.gl + v.now.gr), c = pole(v.now.cl); float z = v.zl[0]; for (int i = 0; i < n; i++) { z += c * (x[H + i] - z); const float y = z * g; O[i] += y; S[i] += y * v.now.send; L[i] += z * v.now.gl; R[i] += z * v.now.gr; } v.zl[0] = z; return; }
    // two ears: each hears the sound later or sooner and through two poles
    const float dl0 = a.dl * FS, dr0 = a.dr * FS, ddl = (v.now.dl - a.dl) * FS * k, ddr = (v.now.dr - a.dr) * FS * k, cl = pole(v.now.cl), cr = pole(v.now.cr), gl0 = a.gl, gr0 = a.gr, dgl = (v.now.gl - a.gl) * k, dgr = (v.now.gr - a.gr) * k; float l1 = v.zl[0], l2 = v.zl[1], r1 = v.zr[0], r2 = v.zr[1]; const float sd = v.now.send;
    float yl[B], yr[B], S1[B]; auto late = [&](float d0, float dd, float* y) {      // a source that stands still needs one fraction for the whole block
        if (std::fabs(dd * n) < .004f) { const float q0 = H - 1 - d0 - .5f * dd * n; const int j = int(q0); const float t = q0 - j; const float* z = x + j; for (int i = 0; i < n; i++) y[i] = z[i] + (z[i + 1] - z[i]) * t; }
        else for (int i = 0; i < n; i++) { const float q0 = H + i - (d0 + dd * i) - 1; const int j = int(q0); y[i] = x[j] + (x[j + 1] - x[j]) * (q0 - j); } };
    late(dl0, ddl, yl); late(dr0, ddr, yr); const float kl = 1 - cl, kr = 1 - cr;
    for (int i = 0; i < n; i++) { l1 = kl * l1 + cl * yl[i]; r1 = kr * r1 + cr * yr[i]; l2 = kl * l2 + cl * l1; r2 = kr * r2 + cr * r1; yl[i] = l2; yr[i] = r2; S1[i] = l1 + r1; }
    for (int i = 0; i < n; i++) L[i] += yl[i] * (gl0 + dgl * i); for (int i = 0; i < n; i++) R[i] += yr[i] * (gr0 + dgr * i); if (sd > 1e-6f) for (int i = 0; i < n; i++) S[i] += S1[i] * sd;
    v.zl[0] = l1; v.zl[1] = l2; v.zr[0] = r1; v.zr[1] = r2;
}
void Mixer::answer(Tank& T, int which, const float* in, float* L, float* R, int n) {      // eight delays that feed each other
    if (T.to < 1e-5f && T.wet < 1e-5f) { if (!T.idle) { memset(T.l, 0, sizeof T.l); memset(T.ap, 0, sizeof T.ap); memset(T.z, 0, sizeof T.z); T.idle = true; } return; } T.idle = false; const int* K = kLen[which]; for (int i = 0; i < 8; i++) T.g[i] += (T.gTo[i] - T.g[i]) * .02f; T.wet += (T.to - T.wet) * .02f; const float in8 = .35355f, wet = T.wet; int w = fw;
    for (int i = 0; i < n; i++, w++) {
        float x = in[i]; for (int a = 0; a < 2; a++) { float* l = T.ap[a]; const float y = l[(w - kAp[which][a]) & 1023], u = x - .6f * y; l[w & 1023] = u; x = y + .6f * u; }
        float o[8]; for (int k = 0; k < 8; k++) { const float y = T.l[k][(w - K[k]) & 8191]; T.z[k] += fd * (y - T.z[k]); o[k] = T.z[k] * T.g[k]; }
        L[i] += wet * (o[0] - o[3] + o[4] - o[7]); R[i] += wet * (o[1] - o[2] + o[5] - o[6]);
        for (int h = 1; h < 8; h <<= 1) for (int k = 0; k < 8; k++) if (!(k & h)) { const float a = o[k], b = o[k | h]; o[k] = a + b; o[k | h] = a - b; }
        for (int k = 0; k < 8; k++) T.l[k][w & 8191] = o[k] * in8 + x * (k & 1 ? -.5f : .5f);
    }
}
void Mixer::block(float* out, int n) {
    quiet = tail.load(std::memory_order_relaxed) != head.load(std::memory_order_acquire) ? 0 : std::min(quiet, 1 << 29) + n; const float wake0 = awake; awake = clampf(awake + (quiet < FS * 3 / 4 ? n / (1.2f * FS) : -n / (.5f * FS)), 0, 1);
    for (uint32_t t = tail.load(std::memory_order_relaxed); t != head.load(std::memory_order_acquire); tail.store(++t, std::memory_order_release)) {
        const Order& o = ring[t % RING]; Voice* v = o.v >= 0 && o.v < NV ? &vo[o.v] : nullptr;
        if (o.what == 1) { const Clip& c = bank.clips[size_t(o.clip)]; const SoundFile& f = *bank.files[size_t(c.file)]; *v = Voice(); v->on = true; v->own = o.own; v->s = f.s.data() + c.first; v->n = c.count; v->loop = c.loop; v->inc = double(f.rate) / FS; v->pos = o.start < 0 ? o.start * f.rate * o.e.rate : std::fmod(o.start * f.rate, double(c.count)); v->now = v->to = o.e; v->fade = o.a > 0 ? 0.f : 1.f; v->dfade = o.a > 0 ? 1 / (o.a * FS) : 0; v->left = int(o.b * FS); live[o.v].store(true, std::memory_order_release); gen[o.v].store(o.g, std::memory_order_release); }
        else if (o.what == 2) v->to = o.e;
        else if (o.what == 3) { v->end = true; v->dfade = -1 / (std::max(.005f, o.a) * FS); }
        else if (o.what == 4) { const float rt = std::max(.05f, o.a); for (int q = 0; q < 2; q++) { for (int i = 0; i < 8; i++) tank[q].gTo[i] = std::pow(10.f, -3 * kLen[q][i] / (rt * FS)); tank[q].to = float(o.start) * std::sqrt(q ? o.e.dr : 1 - o.e.dr) * std::pow(10.f, q ? .02f - .45f * std::log10(rt) : .35f - .6f * std::log10(rt)); } /* so that the tail has the strength asked for, however long it is */ fd = pole(o.b); pre = int(clampf(o.e.dl * FS, 1, 8000)); if (o.own && tx >= 1) { tnow ^= 1; for (int i = 0; i < NT; i++) { tap[tnow][i] = o.t[i]; tz[tnow][i] = 0; } tx = 0; } }
        else if (o.what == 5) mgTo = o.a;
    }
    float L[B] = {0}, R[B] = {0}, S[B] = {0}, O[B] = {0}; int nv = 0;
    for (int i = 0; i < NV; i++) if (vo[i].on) { nv++; add(vo[i], L, R, S, O, n); if (!vo[i].on) live[i].store(false, std::memory_order_release); } voices.store(nv, std::memory_order_relaxed);
    // echoes of the walker's own sounds from the walls around, crossed over when the walls change
    const int OM = (1 << 15) - 1; for (int i = 0; i < n; i++) ownLine[(ow + i) & OM] = O[i]; const float tx1 = std::min(1.f, tx + float(n) / (.12f * FS));
    for (int s = 0; s < 2; s++) { const bool in = s == tnow; const float w0 = in ? tx : 1 - tx, w1 = in ? tx1 : 1 - tx1; if (w0 <= 0 && w1 <= 0) continue; for (int q = 0; q < NT; q++) { const Tap& t = tap[s][q]; if (t.gl + t.gr <= 0) continue; const int d = int(clampf(t.delay * FS, 1, OM - B)); const float c = pole(t.cut); const float dw = (w1 - w0) / n; float z = tz[s][q]; for (int i = 0; i < n; i++) { const float w = w0 + dw * i; z += c * (ownLine[(ow + i - d) & OM] - z); L[i] += z * t.gl * w; R[i] += z * t.gr * w; } tz[s][q] = z; } }
    tx = tx1; ow = (ow + n) & OM;
    for (int i = 0; i < n; i++) preL[(fw + i) & 8191] = S[i]; float in[B]; for (int i = 0; i < n; i++) in[i] = preL[(fw + i - pre) & 8191]; for (int q = 0; q < 2; q++) answer(tank[q], q, in, L, R, n); fw += n;
    // loudness, and a hand on the knob when something comes too near full scale
    float pk = 0; const float dg = (mgTo - mg) * .08f; for (int i = 0; i < n; i++) { const float g = (mg + dg * i / n) * (wake0 + (awake - wake0) * i / n); hpL += .0026f * (L[i] - hpL); hpR += .0026f * (R[i] - hpR); L[i] = (L[i] - hpL) * g; R[i] = (R[i] - hpR) * g; pk = std::max(pk, std::max(std::fabs(L[i]), std::fabs(R[i]))); } mg += dg;
    const float want = pk > .7f ? .7f / pk : 1, l0 = lim; lim = want < lim ? want : std::min(want, lim + (1 - lim) * float(n) / (.35f * FS)); auto soft = [](float x) { const float a = std::fabs(x); return a < .7f ? x : std::copysign(.7f + .28f * std::tanh((a - .7f) / .28f), x); };
    for (int i = 0; i < n; i++) { const float g = l0 + (lim - l0) * std::min(1.f, i * 4.f / n); out[2 * i] = soft(L[i] * g); out[2 * i + 1] = soft(R[i] * g); } peak.store(std::max(pk, peak.load(std::memory_order_relaxed) * .995f), std::memory_order_relaxed);
}
void Mixer::process(float* out, int n) {
#if defined(__SSE__)
    _mm_setcsr(_mm_getcsr() | 0x8040);      // no denormal numbers in the tails
#endif
    const double t = nowSeconds(); const int all = n; while (n > 0) { const int m = std::min(n, B); block(out, m); out += 2 * m; n -= m; }
    busySec += nowSeconds() - t; realSec += double(all) / FS; if (realSec > 1) { load.store(float(busySec / realSec), std::memory_order_relaxed); busySec = realSec = 0; }
}
