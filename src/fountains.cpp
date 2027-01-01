// The water of the fountains of Low Plaza, as it runs in the films of 1 July (kid 180 to 190, 276, 2106 to 2110) and 8 October 2023 (oct23 1486 to 1502): eight thin jets lean out from the bronze nozzle and one or two rise in the
// middle; each is a string that waves, thins, tears about its highest point and comes down as drops. They strike the full bowl, which mirrors the sky, throw up beads and make bubbles. A little runs over the acorn and drips from its
// cup, and only a few threads leave the rim of the bowl, most of them on its north side; the rest creeps along the underside. The basin below is a hand and a half deep, clear, full of small waves.
// Every drop is a body of its own here: thrown, pulled down, held back by the air and carried by the wind (WeatherNow). The waves are the wave equation on a grid of 15 mm; what falls in pushes it down where it strikes.
#include "cook.h"
#include "fountains.h"
#include "kept.h"
#include "cascade.h"
#include "lists.h"
#include "meter.h"
#include "quality.h"
namespace {
const float STEP = 1 / 60.f, WAVE = 1 / 60.f, G = 9.81f, NEAR = 62, FAR = 230;      // seconds; metres up to which the waves are reckoned and up to which drops are drawn
struct Rng { uint32_t s = 2463534242u; uint32_t next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; } float f() { return float(next() >> 8) / 16777216.f; } float r(float a, float b) { return a + (b - a) * f(); } float n() { return (f() + f() + f() + f() - 2) * 1.73f; } };
enum Kind : uint8_t { THREAD, BEAD /* thrown up by another, dies where it lands */, BUBBLE, SPIKE /* the little column that rises where a drop went in */ };
struct Blob { vec3 p, v; float r, half /* of its length while it still hangs together with the next */, age, tear /* when it lets go */, life; uint8_t kind, pool; };
struct Shot { vec4 p, a; };      // to the graphics card: middle, radius; half axis, kind + share of cover
struct Pool {
    float R, in, z, push = 1; int n; float dx, org; std::vector<float> h, v, m, lap; std::vector<uint32_t> px; GLuint tex = 0; float wet = 0, mean = 0, rough = .02f; bool fresh = false;
    void make(float R_, float in_, float z_, int n_) {
        R = R_; in = in_; z = z_; n = n_; dx = 2 * (R + .03f) / (n - 3); org = -dx * (n - 1) * .5f; const size_t N = size_t(n) * n; for (auto* a : {&h, &v, &m}) a->assign(N, 0); lap.assign(size_t(n) * 2, 0); px.assign(N, 0x20080200u);
        for (int j = 1; j + 1 < n; j++) for (int i = 1; i + 1 < n; i++) { const float x = org + i * dx, y = org + j * dx, r = std::hypot(x, y); m[size_t(j) * n + i] = r < R && r > in - dx * .5f; wet += m[size_t(j) * n + i]; }
    }
    void hit(float x, float y, float vol, float speed) {      // a drop goes in: its push shared among some five by five cells
        const float gx = (x - org) / dx, gy = (y - org) / dx; const int i0 = int(std::floor(gx + .5f)), j0 = int(std::floor(gy + .5f)); if (i0 < 3 || j0 < 3 || i0 > n - 4 || j0 > n - 4) return; const float k = vol * speed * push / (dx * dx * 4.4f * .0060f);
        for (int j = j0 - 2; j <= j0 + 2; j++) for (int i = i0 - 2; i <= i0 + 2; i++) { const float d = (i - gx) * (i - gx) + (j - gy) * (j - gy); v[size_t(j) * n + i] -= k * std::exp(-d * .72f) * m[size_t(j) * n + i]; }
    }
    void step(float dt) {      // the rim holds the water still. Row j of the speeds needs the old heights of the rows beside it, so the heights follow one row behind: one walk through the memory
        const float c2 = .40f * .40f * dt / (dx * dx), soft = 1.1e-4f * dt / (dx * dx), keep = 1 - .35f * dt; const int N = n; float sum = 0;
        for (int j = 1; j < N; j++) {
            if (j + 1 < N) { const float *__restrict a = &h[size_t(j) * N], *__restrict up = a + N, *__restrict dn = a - N; float *__restrict l = &lap[size_t(j & 1) * N], *__restrict w = &v[size_t(j) * N]; const float lift = mean * 1.2f * dt; for (int i = 1; i < N - 1; i++) { const float e = a[i - 1] + a[i + 1] + dn[i] + up[i] - 4 * a[i]; l[i] = e; w[i] = w[i] * keep + c2 * e - lift; } }
            if (j > 1) { float *__restrict a = &h[size_t(j - 1) * N]; const float *__restrict q = &m[size_t(j - 1) * N], *__restrict l = &lap[size_t(j - 1 & 1) * N], *__restrict w = &v[size_t(j - 1) * N]; float t = 0; for (int i = 1; i < N - 1; i++) { a[i] = (a[i] + dt * w[i] + soft * l[i]) * q[i]; t += a[i]; } sum += t; }
        }
        mean = sum / wet;
    }
    void pack() {      // slopes and curvature, ten bits each
        const float s = .5f / dx * 1023 * .7143f, c = 1023 / (dx * dx) / 90; double sum = 0; const int N = n; fresh = true;      // slopes to +-.7, curvature to +-45 per metre
        for (int j = 1; j + 1 < N; j++) {
            const float *__restrict a = &h[size_t(j) * N], *__restrict up = a + N, *__restrict dn = a - N; uint32_t* __restrict o = &px[size_t(j) * N];
            for (int i = 1; i < N - 1; i++) { auto u = [](float t) { t += 512; t = t < 0 ? 0 : t; return uint32_t(int(t > 1023 ? 1023.f : t)); }; o[i] = u((a[i + 1] - a[i - 1]) * s) | u((up[i] - dn[i]) * s) << 10 | u((a[i - 1] + a[i + 1] + dn[i] + up[i] - 4 * a[i]) * c) << 20; }
            if (j % 8 == 0) for (int i = 2; i < N - 2; i += 5) { const float x = a[i + 1] - a[i - 1]; sum += x * x; }
        }
        const float var = float(sum / (N * N / 40.) / (4 * dx * dx) / .72); rough += (var - rough) * .2f;      // mean square of the slope one way
    }
};
struct Jet { float ang, out, up, r, hz, a, b, due = 0; };
struct Drip { float ang, r, z, rate, wide, due = 0; };
struct Fountain {
    vec3 foot; float power; Rng g; std::vector<Blob> b; std::vector<Jet> jets; std::vector<Drip> drips; Pool pool[2]; double t = 0; float left = 0, due = 0; int done = 0; bool ready = false;
    void make() {
        g.s = uint32_t(int(foot.x * 97) + 7001) * 2654435761u | 1; pool[0].make(1.885f, .50f, .2665f, 200); pool[1].make(1.334f, .2255f, 2.0682f, 144); pool[1].push = .60f; b.reserve(4096);
        auto jet = [&](float ang, float out, float high, float r) { jets.push_back({ang, out, std::sqrt(2 * G * high), r, 170, g.r(0, 6), g.r(0, 6)}); };
        if (power < .45f) { static const float W[6][3] = {{2.43f, .96f, 1.06f}, {2.95f, .74f, .92f}, {-.72f, .44f, 1.10f}, {-.10f, .54f, .95f}, {-1.55f, .60f, 1.02f}, {1.15f, .50f, .84f}}; for (auto& q : W) jet(q[0], q[1], power * q[2], g.r(.00115f, .00145f)); }      // the western one from the September film, second 1760: one long arc to the north west, short ones across from it
        else for (int k = 0; k < 7; k++) jet(k * 2 * PI / 7 + g.r(-.25f, .25f) + .2f, g.r(.50f, 1.0f), power * g.r(.80f, 1.12f), g.r(.00115f, .00145f));
        for (int k = 0; k < 2; k++) jet(g.r(0, 6), g.r(.04f, .15f), k ? g.r(.62f, .72f) : g.r(.76f, .86f), .0015f);
        for (int k = 0; k < 11; k++) drips.push_back({g.r(0, 2 * PI), .262f, 2.549f, g.r(.6f, 5), .012f});                                       // from the cup of the acorn
        const float w = PI / 2 + g.r(-.25f, .25f); for (int k = 0; k < 5; k++) drips.push_back({w + g.r(-.38f, .38f), 1.386f, 1.966f, k ? g.r(3, 11) : 26.f, k ? .010f : .004f});      // the low side of the bowl
        for (int k = 0; k < 11; k++) drips.push_back({g.r(0, 2 * PI), 1.386f, 1.966f, g.r(.15f, 2.2f), .012f}); for (int k = 0; k < 7; k++) drips.push_back({g.r(0, 2 * PI), .505f, 1.70f, g.r(.4f, 3), .01f});      // here and there, and from the neck
        ready = true;
    }
    Blob& put(vec3 p, vec3 v, float r, uint8_t kind, float life) { b.push_back({p, v, r, 0, 0, 0, life, kind, 0}); return b.back(); }
    void strike(const Blob& d, int k) {      // a drop falls into the water k (0 basin, 1 bowl)
        Pool& P = pool[k]; const float vol = 4.19f * d.r * d.r * d.r, U = std::sqrt(d.v.x * d.v.x + d.v.y * d.v.y + d.v.z * d.v.z); P.hit(d.p.x, d.p.y, vol, U); if (d.kind != THREAD) return; const vec3 at{d.p.x, d.p.y, P.z + .002f}; const float big = clampf(d.r / .0034f, .3f, 1.4f);
        if (g.f() < .55f * big) { const float up = g.r(.45f, 1.25f); put(at, {g.n() * .04f, g.n() * .04f, up}, g.r(.0014f, .0030f) * big, SPIKE, 2 * up / G); }
        const int n = int(g.r(0, 3.1f) * big); for (int i = 0; i < n; i++) { const float a = g.r(0, 2 * PI), o = g.r(.12f, .75f), up = g.r(.35f, 1.55f); put(at, {o * std::cos(a) + d.v.x * .15f, o * std::sin(a) + d.v.y * .15f, up}, g.r(.0004f, .0013f) * big, BEAD, 2); }
        const int m = int(g.r(0, k ? 1.25f : 2.6f) * big); for (int i = 0; i < m; i++) { const float a = g.r(0, 2 * PI); Blob& q = put(at + vec3{g.n() * .012f, g.n() * .012f, 0}, {std::cos(a) * .05f, std::sin(a) * .05f, 0}, g.r(.0008f, .0030f) * (g.f() < .12f ? 1.9f : 1), BUBBLE, -std::log(1 - .97f * g.f()) * .9f + .08f); q.pool = uint8_t(k); }
    }
    bool gone(Blob& d) {      // has it struck something? the shapes are those of area_fountain.cpp
        const float r = std::hypot(d.p.x, d.p.y), z = d.p.z; if (d.v.z > 0 && d.age < .05f) return false;
        if (z < 2.87f && z > 2.50f) { if (r < (z > 2.57f ? .267f * std::sqrt(std::max(0.f, 1 - (z - 2.57f) * (z - 2.57f) / .09f)) : .25f)) { if (d.kind == THREAD) for (int i = int(g.r(0, 2.6f)); i > 0; i--) { const float a = std::atan2(d.p.y, d.p.x) + g.n(); put(d.p + vec3{std::cos(a) * .01f, std::sin(a) * .01f, .012f}, {std::cos(a) * g.r(.2f, .8f), std::sin(a) * g.r(.2f, .8f), g.r(.2f, .9f)}, g.r(.0004f, .0011f), BEAD, 2); } return true; } return false; }
        if (z < 2.50f && z > 2.068f) return r < .2255f; if (z <= 2.068f && z > 1.94f && r < 1.32f) { strike(d, 1); return true; }
        if (z < 2.066f && z > 1.99f && r < 1.404f) return true; if (z > .70f) return false;
        if (r < 1.885f) { if (z > .2665f) return false; strike(d, 0); return true; }
        return z < (r < 2.31f ? mixf(.2665f, .622f, (r - 1.885f) / .425f) : r < 2.6f ? .64f : .01f);
    }
    void step(float dt, vec2 wind, bool waves, float rain) {
        t += dt; const float T = float(std::fmod(t, 4000.));
        for (Jet& j : jets) for (j.due += j.hz * dt; j.due >= 1; j.due -= 1) {      // the nozzle spits a little: slow and quick unsteadiness, and every piece is a hair different from the last
            const float s = T - (j.due - 1) / j.hz, up = j.up * (1 + .030f * std::sin(s * 9.1f + j.a) + .026f * std::sin(s * 23.7f + j.b) + .012f * g.n()), out = j.out * (1 + .08f * std::sin(s * 6.3f + j.b)) + .022f * g.n(), an = j.ang + .05f * std::sin(s * 5.1f + j.a), side = .022f * g.n() + .05f * std::sin(s * 13.f + j.a);
            const vec3 d{std::cos(an), std::sin(an), 0}, v = d * out + vec3{-d.y * side, d.x * side, up}; const float e = (j.due - 1) / j.hz; Blob& q = put(d * .022f + v * e + vec3{0, 0, 3.041f}, v, j.r * g.r(.85f, 1.2f), THREAD, 3); q.half = .5f * up / j.hz * 1.5f; q.tear = g.r(.10f, .34f); }
        for (Drip& d : drips) for (d.due += d.rate * dt * g.r(.2f, 1.8f); d.due >= 1; d.due -= 1) { const float a = d.ang + d.wide * g.n(); Blob& q = put({d.r * std::cos(a), d.r * std::sin(a), d.z - .003f}, {g.n() * .012f, g.n() * .012f, -.05f}, d.rate > 20 ? g.r(.0016f, .0024f) : g.r(.0020f, .0029f), THREAD, 3); if (d.rate > 20) q.half = .010f, q.tear = .13f; }
        for (size_t k = 0; k < b.size();) {
            Blob& d = b[k]; d.age += dt; bool end = d.age > d.life;
            if (!end && d.kind == BUBBLE) { const Pool& P = pool[d.pool]; const float r = std::max(.05f, std::hypot(d.p.x, d.p.y)), f = dt * 2.2f, o = d.pool ? .075f : .050f; const vec2 to{d.p.x / r * o + .02f * std::sin(d.p.y * 9 + T * .7f), d.p.y / r * o + .02f * std::sin(d.p.x * 9 - T * .6f)}; d.v.x += (to.x - d.v.x) * f; d.v.y += (to.y - d.v.y) * f; d.p.x += d.v.x * dt; d.p.y += d.v.y * dt; if (std::hypot(d.p.x, d.p.y) > P.R - .012f) d.p.x -= d.v.x * dt, d.p.y -= d.v.y * dt; }
            else if (!end) {
                const float whole = d.kind == THREAD && d.age < d.tear ? .25f : 1, kd = 2.25e-4f / d.r * whole; const vec3 w{d.v.x - wind.x, d.v.y - wind.y, d.v.z}; const float s = kd * std::sqrt(w.x * w.x + w.y * w.y + w.z * w.z); const vec3 a{-w.x * s, -w.y * s, -w.z * s - G}; const float before = d.age - dt;
                if (d.kind != SPIKE) { d.p = d.p + d.v * dt + a * (.5f * dt * dt); d.v = d.v + a * dt; if (d.half > 0 && before < d.tear && d.age >= d.tear) { d.v = d.v + vec3{g.n(), g.n(), g.n()} * .055f; const float r3 = d.r * d.r * d.half * 1.0f; d.r = std::cbrt(r3) * g.r(.75f, 1.25f); if (g.f() < .30f) { const Blob c = d; put(c.p, c.v + vec3{g.n(), g.n(), g.n()} * .16f, g.r(.0005f, .0012f), BEAD, 3); } } Blob e = b[k]; end = gone(e); }      // gone() may add to the list
            }
            if (end) { b[k] = b.back(); b.pop_back(); } else k++;
        }
        if (!waves) return; for (int i = 0; i < 3; i++) { const float a = g.r(0, 2 * PI); pool[0].hit(.53f * std::cos(a), .53f * std::sin(a), g.r(.2e-6f, 1.6e-6f), 4); }      // what runs down the pedestal
        for (int i = 0; i < 5; i++) { const float a = g.r(0, 2 * PI), r = 1.88f * std::sqrt(g.f()); pool[0].hit(r * std::cos(a), r * std::sin(a), g.n() * 1.3e-6f, 3.2f); } { const float a = 1.36f + g.n() * .16f, r = 1.45f + g.n() * .2f; pool[0].hit(r * std::cos(a), r * std::sin(a), g.n() * 3e-6f, 4); }      // the pump stirs the basin through the bronze fitting in its dish
        if (rain > 0) for (Pool& P : pool) for (int i = std::min(40, int(rain * 1.4f + g.f())); i > 0; i--) { const float a = g.r(0, 2 * PI), r = P.R * std::sqrt(g.f()); P.hit(r * std::cos(a), r * std::sin(a), 6e-9f * (1 + 6 * g.f()), 6); }
        for (due += dt; due > 0; due -= WAVE) for (Pool& P : pool) P.step(WAVE);
    }
};
std::vector<Fountain>& all() { static std::vector<Fountain> v; return v; }
struct { GLuint vao = 0, vbo = 0, vaoS = 0; std::vector<Shot> s; std::vector<int> near, seen; } D;
}  // namespace
void addFountain(vec3 foot, float power) { Fountain f; f.foot = foot; f.power = power; all().push_back(std::move(f)); }
void keepsFountains(kept::File& f) { std::vector<vec4> at; for (auto& q : all()) at.push_back({q.foot.x, q.foot.y, q.foot.z, q.power}); f(at); if (f.writing) return; all().clear(); for (auto& q : at) addFountain({q.x, q.y, q.z}, q.w); }      // all that the building says of them; the water makes itself
bool fountainsRun(float day) { return yearAt(day).y > .5f && day < 301.5f; }      // dry on 3 November 2026
void Waters::step(Renderer& R, const Camera& cam, const vec4 pl[6], float dt) {
    D.near.clear(); D.seen.clear(); D.s.clear(); static const bool off = getenv("NOFOUNTAIN");
    if (!R.idPass && !off) cascadeDrops(cam.p, R.F.cam.w, 2 * std::tan(cam.fov * PI / 360) / R.hh, R.F.sunCol.w > 0 && R.F.sunCol.y > 3 ? 1 / 500.f : 1 / 160.f, [](vec3 p, float r, vec3 a, float c) { D.s.push_back({{p.x, p.y, p.z, r}, {a.x, a.y, a.z, float(THREAD) + clampf(c, .01f, .99f)}}); });
    if (R.idPass || off || !fountainsRun(R.dayShown)) return; const WeatherNow& W = weatherNow(); const vec2 wind{std::cos(W.blow) * W.wind * .55f, std::sin(W.blow) * W.wind * .55f};      // a man's height above the ground the wind has half its strength
    for (size_t k = 0; k < all().size(); k++) {
        Fountain& f = all()[k]; const vec3 lo = f.foot + vec3{-2.2f, -2.2f, .1f}, hi = f.foot + vec3{2.2f, 2.2f, 4}; const float d = boxDist(cam.p, lo, hi); if (d > FAR || !seen(pl, lo, hi) || (R.occOn && d > 8 && R.occ.hidden(lo, hi))) continue;
        if (!f.ready) f.make(); const bool waves = d < NEAR; int n;
        if (R.accum > 0) n = 0; else if (R.accum == 0) n = f.done < 400 ? 400 : 150; else { f.left += R.paused ? 0 : std::min(dt, .06f); n = int(f.left / STEP); f.left -= n * STEP; if (f.done < 260) n += 5; }      // it comes to life in the first second
        for (int i = 0; i < n; i++) f.step(STEP, wind, waves, W.rain); f.done = std::min(100000, f.done + n); if (waves && n) for (Pool& P : f.pool) P.pack();
        const float open = R.F.sunCol.w > 0 && R.F.sunCol.y > 3 ? 1 / 500.f : R.F.misc.z > 0 ? 1 / 45.f : 1 / 160.f, ahead = R.accum >= 0 ? 0 : f.left; const float small = d * 2 * std::tan(cam.fov * PI / 360) / R.hh * .016f;      // how long the shutter stays open; what is thinner than a sixtieth of a pixel is left out
        D.seen.push_back(int(k)); if (d < NEAR) D.near.push_back(int(k));
        for (const Blob& b : f.b) {
            if (b.r < small) continue; vec3 p = f.foot + b.p + b.v * ahead, a; float r = b.r, c = 1;
            if (b.kind == BUBBLE) { if (d > 34) continue; p.z = f.foot.z + f.pool[b.pool].z + .0008f; a = {}; c = std::min(1.f, (b.life - b.age) * 14); }
            else if (b.kind == SPIKE) { const float h = std::max(0.f, b.v.z * b.age - .5f * G * b.age * b.age) * .75f; a = {b.v.x * .4f * h, b.v.y * .4f * h, h * .5f}; p.z = f.foot.z + b.p.z + h * .5f; r *= .55f + .3f * h * 20; }
            else { const float v = length(b.v), whole = b.half > 0 ? 1 - smoothstep(b.tear - .02f, b.tear + .05f, b.age) : 0, l = std::max(b.half * whole, .5f * v * open); a = v > 1e-3f ? b.v * (l / v) : vec3{0, 0, 0}; const float drop = 2 * b.r / (2 * b.r + v * open); c = mixf(std::max(.17f, drop), 1, whole); if (whole <= 0) r *= .92f + .16f * std::sin(b.age * 260 + b.r * 9e4f); }      // drops wobble; one that smears is thinner to look at
            D.s.push_back({{p.x, p.y, p.z, r}, {a.x, a.y, a.z, float(b.kind) + clampf(c, .01f, .99f)}});
        }
    }
}
void Waters::surface(Renderer& R) {
    if (D.seen.empty()) return; static Renderer::Prog P; if (!P.id) P = R.build("water.vert", "water.frag"); if (!R.madeYet(P)) return; if (!D.vaoS) glGenVertexArrays(1, &D.vaoS); glUseProgram(P.id); glBindVertexArray(D.vaoS); glDisable(GL_CULL_FACE);
    for (int k : D.seen) for (int i = 0; i < 2; i++) {
        Fountain& f = all()[size_t(k)]; Pool& p = f.pool[i]; if (!p.tex) { glGenTextures(1, &p.tex); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, p.tex); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 3); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB10_A2, p.n, p.n, 0, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, p.px.data()); glGenerateMipmap(GL_TEXTURE_2D); p.fresh = false; }
        R.bind(0, GL_TEXTURE_2D, p.tex, P, "uWave"); if (p.fresh) { glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, p.n, p.n, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, p.px.data()); glGenerateMipmap(GL_TEXTURE_2D); p.fresh = false; }
        glUniform4f(P.u("uFoot"), f.foot.x, f.foot.y, f.foot.z, float(i)); glUniform4f(P.u("uPool"), p.in, p.R, p.z, p.rough); glUniform2f(P.u("uCell"), 1 / (p.dx * p.n), p.dx); glDrawArrays(GL_TRIANGLE_STRIP, 0, 2 * 81); gMeter.draws++; gMeter.tris += 160;
    }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void Waters::drops(Renderer& R, bool last) {
    if (D.s.empty() || last == (R.accum >= 0)) return; static Renderer::Prog P; if (!P.id) P = R.build("drops.vert", "drops.frag", gCan.half ? "#define HALFMAPS\n" : ""); if (!R.madeYet(P)) return;
    if (!D.vao) { glGenVertexArrays(1, &D.vao); glGenBuffers(1, &D.vbo); glBindVertexArray(D.vao); glBindBuffer(GL_ARRAY_BUFFER, D.vbo); for (GLuint k = 0; k < 2; k++) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, 4, GL_FLOAT, 0, sizeof(Shot), (void*)(size_t(k) * 16)); glVertexAttribDivisor(k, 1); } }
    const int w = last ? R.hw : R.rw, h = last ? R.hh : R.rh; glBindFramebuffer(GL_FRAMEBUFFER, last ? R.fHist[R.hi] : R.fLit); glViewport(0, 0, w, h); glBindVertexArray(D.vao); glBindBuffer(GL_ARRAY_BUFFER, D.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(D.s.size() * sizeof(Shot)), D.s.data(), GL_STREAM_DRAW);
    glUseProgram(P.id); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) R.bind(k, GL_TEXTURE_3D, R.vol[k], P, vn[k]); R.bind(6, GL_TEXTURE_2D, R.day.on ? R.day.tex() : R.texSky, P, "uSky"); R.bind(7, GL_TEXTURE_2D, R.depth.id, P, "uDepth"); R.bind(8, GL_TEXTURE_2D_ARRAY, R.shadowTex, P, "uSM"); R.bind(9, GL_TEXTURE_2D, R.texLights, P, "uLights"); R.bind(10, GL_TEXTURE_2D, R.texLG, P, "uLG");
    glUniformMatrix4fv(P.u("uTo"), 1, 0, last ? R.F.curVP.m : R.F.vp.m); glUniform2f(P.u("uSize"), float(w), float(h)); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glEnable(GL_BLEND); glBlendFuncSeparate(GL_ONE, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, GLsizei(D.s.size())); glDisable(GL_BLEND); glBindVertexArray(0); gMeter.draws++; gMeter.tris += D.s.size() * 2;
}
// The baked map of open sky (bake.cpp) was measured on the ground, which lies inside the stone here: it says 0 round the pedestal, and the dry floor in winter lay under a black blot, the water in half of it.
// What a point of the floor sees past the bowl, the pedestal and the wall of the basin is worked out here once, times what the fountain as a whole sees (the map just outside its wall).
void fountainsOpen(uint8_t* px, int w, int h, const vec4& r) {
    const float sx = 1 / (r.z * w), sy = 1 / (r.w * h); for (vec2 c : {vec2{-23.55f, -71.f}, vec2{22.60f, -71.f}}) {
        auto at = [&](float x, float y) -> uint8_t* { const int i = int((x - r.x) / sx), j = int((y - r.y) / sy); return i < 0 || j < 0 || i >= w || j >= h ? nullptr : px + size_t(j) * w + i; };
        float round = 0; int n = 0; for (int k = 0; k < 16; k++) if (const uint8_t* q = at(c.x + 3.6f * std::cos(k * PI / 8), c.y + 3.6f * std::sin(k * PI / 8))) round += *q, n++; if (!n) continue; round /= n;
        std::vector<float> open(48); for (size_t k = 0; k < open.size(); k++) { const float p = std::max(.50f, 2.4f * k / (open.size() - 1)); int free = 0; const int N = 400; for (int s = 0; s < N; s++) {      // rays spread by the cosine from the floor at p
                const float u = std::sqrt((s + .5f) / N), a = s * 2.39996f, dx = u * std::cos(a), dy = u * std::sin(a), dz = std::sqrt(1 - u * u), b = p * dx, v = u * u; const auto meets = [&](float R) { const float q = b * b - v * (p * p - R * R); return q < 0 || p <= R ? -1.f : (-b - std::sqrt(q)) / v; };
                const float bowl = 1.72f / dz, wall = (-b + std::sqrt(std::max(0.f, b * b - v * (p * p - 2.35f * 2.35f)))) / v, post = meets(.37f), foot = meets(.485f); if (std::hypot(p + dx * bowl, dy * bowl) < 1.40f || (wall > 0 && dz * wall < .42f) || (post > 0 && post * dz < 1.72f) || (foot > 0 && foot * dz < .40f)) continue; free++; } open[k] = float(free) / N; }
        for (float y = -2.4f; y <= 2.4f; y += sy) for (float x = -2.4f; x <= 2.4f; x += sx) { const float d = std::hypot(x, y); uint8_t* q = at(c.x + x, c.y + y); if (!q || d > 2.35f) continue; const float t = d / 2.4f * (open.size() - 1); const size_t k = std::min(size_t(t), open.size() - 2); *q = uint8_t(clampf(mixf(open[k], open[k + 1], t - k) * round, 0, 255)); }
    }
}
void fountainsArk(Ark& a) { std::vector<vec4> f; for (auto& q : all()) f.push_back({q.foot.x, q.foot.y, q.foot.z, q.power}); a(f); if (!a.out) for (auto& q : f) addFountain({q.x, q.y, q.z}, q.w); }
