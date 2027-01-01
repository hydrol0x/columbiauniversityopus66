// Paint on the streets: crossings, stop bars, lane lines, medians, bicycle lanes, arrows and words, with covers, drains and repairs.
// Where: the leaf-off aerial of 2025 (crossings fitted bar by bar, markings_cross.inc; lines to about 15 cm). How: the walking tour of December 2021, laid flat on the street
// (seconds 10, 16, 1040, 1042, 2184): bars 31 cm wide every 84 to 91 cm, stop bars 60 cm, lines 10 to 17 cm; paint gone in flakes where wheels run, fresh by the kerbs.
// Places the footage does not show (covers off Broadway and Amsterdam Avenue, how worn each crossing is) are drawn by lot. shaders/marks.glsl draws the result.
#include "kept.h"
#include "markings.h"
#include "roads.h"
namespace {
enum { BOX, ZEBRA, SIGN, COVER, DRAIN, PATCH, CRACK };
struct Mark { vec2 o, d; float hu, hv; int kind; float seed; vec4 a, b; int layer; };
std::vector<Mark> marks; std::vector<vec4> extra; const float WHITE = .5f, FRESH = .9f, OLD = .05f, YELLOW = 1.4f, GREEN = 2.f;
float lot(float a, float b = 0) { uint32_t h = uint32_t(int(std::floor(a * 16)) * 73856093) ^ uint32_t(int(std::floor(b * 16)) * 19349663); h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 2654435761u; return float(h >> 8) / 16777216.f; }
void put(Mark m) { m.seed = std::floor(lot(m.o.x, m.o.y) * 400); marks.push_back(m); }
// ---- where there is road ---------------------------------------------------------------------------------------------
struct RoadMap {
    static constexpr float X = -452, Y = -950, C = 4; static constexpr int W = 223, H = 485; std::vector<std::vector<int>> cell; std::vector<SurfTri>* g = nullptr;
    void init(World& w) { g = &w.ground["road"]; cell.assign(size_t(W) * H, {}); for (size_t k = 0; k < g->size(); k++) { auto& t = (*g)[k]; int i0 = std::max(0, int((std::min({t.a.x, t.b.x, t.c.x}) - X) / C)), i1 = std::min(W - 1, int((std::max({t.a.x, t.b.x, t.c.x}) - X) / C)), j0 = std::max(0, int((std::min({t.a.y, t.b.y, t.c.y}) - Y) / C)), j1 = std::min(H - 1, int((std::max({t.a.y, t.b.y, t.c.y}) - Y) / C)); for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) cell[size_t(j) * W + i].push_back(int(k)); } }
    bool on(vec2 p) const { int i = int((p.x - X) / C), j = int((p.y - Y) / C); if (p.x < X || p.y < Y || i >= W || j >= H) return false; for (int k : cell[size_t(j) * W + i]) { auto& t = (*g)[size_t(k)]; vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float s = cross(b - a, c - a) < 0 ? -1.f : 1.f; if (cross(b - a, p - a) * s >= -1e-3f && cross(c - b, p - b) * s >= -1e-3f && cross(a - c, p - c) * s >= -1e-3f) return true; } return false; }
    float reach(vec2 p, vec2 d, float most = 14) const { float t = 0; while (t < most && on(p + d * t)) t += .1f; return t; }      // how far the road goes on from p
} road;
// ---- lines -----------------------------------------------------------------------------------------------------------
void line(vec2 a, vec2 b, float wd, float tone, float wear, float on = 0, float off = 0, float vary = 0) { float L = length(b - a); if (L < .1f) return; put({(a + b) * .5f, normalize(b - a), wd / 2, L / 2, BOX, 0, {on > 0 ? on + off : 0, on / 2, on > 0 ? -L / 2 + on / 2 : 0, 0}, {wear, 0, tone, vary}, 1}); }
void bar(vec2 a, vec2 b, vec2 d, float wd, float tone, float wear) { vec2 r{d.y, -d.x}, q = b - a; float u = dot(q, r), v = dot(q, d); if (std::fabs(u) < .05f) return; float s = v / u; put({(a + b) * .5f, d, std::fabs(u) / 2, wd / 2 * std::sqrt(1 + s * s), BOX, 0, {0, 0, 0, s}, {wear, 0, tone, 0}, 1}); marks.back().a.w = s; }      // a slanting bar whose ends are cut along the street
// the same with each end cut along a line of its own (unit vectors da at a, db at b). One mark and not two halves: a square of the table holds eight, and what comes after them falls out
void bar(vec2 a, vec2 b, vec2 da, vec2 db, float wd, float tone, float wear) {
    const vec2 q = b - a; if (std::fabs(cross(da, q)) < std::fabs(cross(db, q))) { std::swap(a, b); std::swap(da, db); } const size_t n = marks.size(); bar(a, b, da, wd, tone, wear); if (marks.size() == n) return;
    vec4& A = marks.back().a; const vec2 r{da.y, -da.x}; const float x = dot(db, r), y = dot(db, da); (dot(b - a, r) > 0 ? A.y : A.z) = x / (y - A.w * x);
}
// The street's own frame: t metres to the right of the reference line, s along it
struct Frame {
    vec2 o, d; vec2 at(float t, float s) const { return o + vec2{d.y, -d.x} * t + d * s; }
    void solid(float t, float s0, float s1, float wd, float tone, float wear) const { line(at(t, s0), at(t, s1), wd, tone, wear); }
    void dashed(float t, float s0, float s1, float wd, float tone, float wear, float on, float off) const { line(at(t, s0), at(t, s1), wd, tone, wear, on, off, .3f); }
    void twin(float t, float s0, float s1, float wear = .09f, float t1 = 1e9f) const { if (t1 > 1e8f) t1 = t; for (float e : {-.15f, .15f}) line(at(t + e, s0), at(t1 + e, s1), .10f, YELLOW, wear); }      // double yellow, from t at s0 to t1 at s1
    void cross(float t0, float t1, float s, float wd, float tone, float wear) const { line(at(t0, s), at(t1, s), wd, tone, wear, 0, 0, 0); }
    // bars between two lines l0..l1 and r0..r1 (at s0 and s1), rising to the right by `rise` for every metre across
    void hatch(float s0, float s1, float l0, float r0, float l1, float r1, float step, float rise, float wd, float tone, float wear) const {
        for (float s = s0 + .4f; s < s1 - .1f; s += step) { auto L = [&](float v) { return mixf(l0, l1, clampf((v - s0) / (s1 - s0), 0, 1)); }; auto R = [&](float v) { return mixf(r0, r1, clampf((v - s0) / (s1 - s0), 0, 1)); }; float a = L(s), b = R(s), e = s; for (int k = 0; k < 8; k++) { e = s + (b - a) * rise; b = R(e); } if (e > s1 || e < s0 || b - a < .35f) { if (rise > 0 && e > s1 && b - a > .35f) { b = a + (s1 - s) / rise; e = s1; } else continue; } if (b - a > .3f) bar(at(a, s), at(b, e), d, wd, tone, wear); }
    }
};
// ---- arrows, words and pictures: strokes in metres, x to the driver's right, y ahead, the middle at 0 --------------
struct Sign { int first = 0, n = 0; float hx = 0, hy = 0; };
struct Pen {
    std::vector<vec4> s; float hx = 0, hy = 0; void box(float x, float y) { hx = std::max(hx, std::fabs(x)); hy = std::max(hy, std::fabs(y)); }
    void stroke(vec2 a, vec2 b, float w, bool round = false) { s.push_back({a.x, a.y, b.x, b.y}); s.push_back({w / 2, round ? 1.f : 0.f, 0, 0}); for (vec2 p : {a, b}) box(std::fabs(p.x) + w / 2, std::fabs(p.y) + w / 2); }
    void path(const std::vector<vec2>& p, float w) { for (size_t k = 0; k + 1 < p.size(); k++) stroke(p[k], p[k + 1], w, true); }
    void ring(vec2 c, float rx, float ry, float w) { s.push_back({c.x, c.y, rx, ry}); s.push_back({w / 2, 2, 0, 0}); box(std::fabs(c.x) + rx + w, std::fabs(c.y) + ry + w); }
    void tri(vec2 a, vec2 b, vec2 c) { if (cross(b - a, c - a) < 0) std::swap(b, c); s.push_back({a.x, a.y, b.x, b.y}); s.push_back({c.x, 3, c.y, 0}); for (vec2 p : {a, b, c}) box(p.x, p.y); }
    void letter(char c, float x, float y, float W, float H) {      // tall letters: thin uprights, thicker crossbars
        const float w = .115f, b = .20f; auto P = [&](float u, float v) { return vec2{x + w / 2 + u * (W - w), y + b / 2 + v * (H - b)}; }; auto up = [&](float u, float v0, float v1) { vec2 p = P(u, v0), q = P(u, v1); if (v0 == 0) p.y -= b / 2; if (v1 == 1) q.y += b / 2; stroke(p, q, w); }; auto level = [&](float v, float u0, float u1) { stroke(P(u0, v), P(u1, v), b); };
        auto curve = [&](std::initializer_list<vec2> q) { std::vector<vec2> r; for (auto& p : q) r.push_back(P(p.x, p.y)); path(r, .13f); };
        switch (c) {
            case 'O': up(0, .12f, .88f); up(1, .12f, .88f); curve({{0, .13f}, {.12f, .035f}, {.36f, 0}, {.64f, 0}, {.88f, .035f}, {1, .13f}}); curve({{0, .87f}, {.12f, .965f}, {.36f, 1}, {.64f, 1}, {.88f, .965f}, {1, .87f}}); break;
            case 'U': up(0, .12f, 1); up(1, .12f, 1); curve({{0, .13f}, {.12f, .035f}, {.36f, 0}, {.64f, 0}, {.88f, .035f}, {1, .13f}}); break;
            case 'N': up(0, 0, 1); up(1, 0, 1); stroke(P(.02f, 1), P(.98f, 0), .13f); break;
            case 'L': up(0, 0, 1); level(0, 0, 1.1f); break;
            case 'Y': stroke(P(-.02f, 1.02f), P(.5f, .46f), .12f); stroke(P(1.02f, 1.02f), P(.5f, .46f), .12f); up(.5f, 0, .5f); break;
            case 'S': curve({{1, .80f}, {.9f, .95f}, {.62f, 1}, {.38f, 1}, {.1f, .95f}, {0, .80f}, {.08f, .65f}, {.92f, .36f}, {1, .21f}, {.9f, .05f}, {.62f, 0}, {.38f, 0}, {.1f, .05f}, {0, .20f}}); break;
            case 'T': up(.5f, 0, 1); level(1, -.1f, 1.1f); break;
            case 'P': up(0, 0, 1); level(1, 0, .6f); level(.48f, 0, .6f); curve({{.6f, 1}, {.9f, .95f}, {1, .84f}, {1, .64f}, {.9f, .53f}, {.6f, .48f}}); break;
            case 'H': up(0, 0, 1); up(1, 0, 1); level(.5f, 0, 1); break;
            case 'M': up(0, 0, 1); up(1, 0, 1); stroke(P(.03f, 1), P(.5f, .35f), .12f); stroke(P(.97f, 1), P(.5f, .35f), .12f); break;
        }
    }
    Sign done() { Sign g{int(extra.size()), int(s.size() / 2), hx, hy}; extra.insert(extra.end(), s.begin(), s.end()); return g; }
};
Sign sign(const std::string& what) {
    static std::map<std::string, Sign> made; auto it = made.find(what); if (it != made.end()) return it->second; Pen p;
    auto head = [&](float x, float y, float hw, float len) { p.tri({x - hw, y}, {x + hw, y}, {x, y + len}); };
    auto turn = [&](float s, float y, float x0) { p.stroke({x0, y - 1.05f}, {x0, y - .1f}, .31f); std::vector<vec2> c; for (int k = 0; k <= 6; k++) { float a = k * PI / 12; c.push_back({x0 - s * .95f * (1 - std::cos(a)), y - .1f + .72f * std::sin(a)}); } p.path(c, .32f); const vec2 tip{x0 - s * 1.68f, y + .62f}, in{x0 - s * 1.02f, y + .62f}; p.tri({x0 - s * .80f, y - .33f}, in, tip); p.tri({x0 - s * .80f, y + 1.57f}, in, tip); };      // s = 1: to the left
    if (what == "left") turn(1, -.2f, .72f); else if (what == "right") turn(-1, -.2f, -.72f); else if (what == "through") { p.stroke({0, -1.5f}, {0, .35f}, .20f); head(0, .3f, .38f, 1.2f); }
    else if (what == "through left" || what == "through right") { float s = what == "through left" ? 1.f : -1.f; p.stroke({0, -1.9f}, {0, .7f}, .22f); head(0, .65f, .40f, 1.25f); std::vector<vec2> c; for (int k = 0; k <= 4; k++) { float a = k * PI / 8; c.push_back({-s * .5f * (1 - std::cos(a)), -1.0f + .5f * std::sin(a)}); } p.path(c, .20f); p.tri({-s * .45f, -1.15f}, {-s * .45f, .15f}, {-s * 1.12f, -.5f}); }
    else if (what == "bike") {      // wheels side by side, frame, rider bent over the bar, a dot for the head (tour 1040, laid flat)
        for (float x : {-.255f, .255f}) p.ring({x, -.53f}, .155f, .36f, .075f); p.path({{-.255f, -.53f}, {-.12f, .02f}, {.16f, .02f}, {.255f, -.53f}}, .07f); p.path({{-.255f, -.53f}, {.0f, -.50f}, {.16f, .02f}}, .06f); p.path({{.16f, .02f}, {.12f, .22f}, {.25f, .24f}}, .06f); p.path({{.0f, -.50f}, {.07f, -.12f}, {-.14f, .12f}, {.02f, .55f}, {.14f, .24f}}, .085f); p.ring({.10f, .78f}, .055f, .085f, .09f); }
    else if (what == "chevrons") for (float y : {-.42f, .20f}) for (float s : {-1.f, 1.f}) p.stroke({s * .50f, y - .28f}, {s * -.03f, y + .28f}, .115f); 
    else if (what == "tooth") p.tri({-.30f, -.9f}, {.30f, -.9f}, {0, .9f});
    else { const float W = .47f, G = .12f, H = 2.4f, L = what.size() * W + (what.size() - 1) * G; for (size_t k = 0; k < what.size(); k++) p.letter(what[k], -L / 2 + k * (W + G), -H / 2, W, H); }
    return made[what] = p.done();
}
void draw(const char* what, vec2 at, vec2 travel, float wear = .2f, float tone = WHITE) { Sign g = sign(what); put({at, normalize(travel), g.hx, g.hy, SIGN, 0, {float(g.first), float(g.n), 0, 0}, {wear, 0, tone, 0}, 1}); }
// ---- crossings -------------------------------------------------------------------------------------------------------
struct Fit { float x, y, dx, dy, half, pitch, ph, s, k; int id; }; const Fit FITS[] = {
#include "markings_cross.inc"
};
struct Run { vec2 o, a; float hu, hv; }; std::vector<Run> runs;      // the finished crossings: middle, direction of the bars' sequence, half sizes
// Bars of the crossings the camera walked over, from west to east by the place of the bar's middle: how much is gone (tour 10, 16, 2184; 1040, 1042)
float seenWear(vec2 p, bool& known) {
    known = true; static const vec2 bs[] = {{-137.6f, .08f}, {-136.6f, .08f}, {-135.6f, .10f}, {-134.3f, .08f}, {-133.9f, .16f}, {-133.4f, .29f}, {-132.5f, .22f}, {-132.1f, .50f}, {-131.7f, .78f}, {-131.3f, .62f}, {-130.85f, .50f}, {-129.6f, .44f}, {-128.95f, .06f}, {-126, .01f}}, bn[] = {{-137.6f, .08f}, {-134.3f, .06f}, {-133.7f, .14f}, {-132.9f, .38f}, {-132.0f, .24f}, {-131.1f, .30f}, {-130.3f, .28f}, {-129.6f, .33f}, {-129.1f, .05f}, {-126, .01f}}, aw[] = {{123.5f, .06f}, {126, .05f}, {127.5f, .07f}, {128.3f, .34f}, {129.1f, .10f}, {130.2f, .12f}, {131.2f, .16f}, {132.6f, .06f}, {134.4f, .08f}, {135.4f, .18f}, {136.4f, .08f}, {137.2f, .15f}, {139, .06f}, {142, .04f}};
    auto lut = [&](const vec2* t, size_t n) { size_t k = 1; while (k + 1 < n && t[k].x < p.x) k++; return mixf(t[k - 1].y, t[k].y, clampf((p.x - t[k - 1].x) / (t[k].x - t[k - 1].x), 0, 1)); };
    if (p.x > -139 && p.x < -124 && p.y > -120 && p.y < -110) return lut(bs, 14); if (p.x > -139 && p.x < -124 && p.y > -98 && p.y < -86) return lut(bn, 10); if (p.x > 122 && p.x < 143 && p.y > -121 && p.y < -88) return lut(aw, 14);
    known = false; return 0;
}
// middle of the traffic lanes on the way across, and how far they lie apart
void lanes(vec2 p, bool avenue, float& c, float& period) {
    period = 3.25f; if (avenue) { if (std::fabs(p.x - 133) < 16) c = 129.75f + .0024f * p.y; else if (std::fabs(p.x + 141) < 20) c = p.x < -141 ? -152.4f : -132.8f; else if (std::fabs(p.x + 236.5f) < 9) c = -238.7f, period = 3.6f; else c = p.x - 1.65f; return; }
    c = p.y; bool two = false; for (float y : {-593.f, -104.f, 215.f, 380.f}) if (std::fabs(p.y - y) < 14) { c = y; two = true; } if (two) c += 1.65f; else period = 60;
}
void crossing(const Fit& f) {
    const vec2 a = normalize(vec2{f.dx, f.dy}), d{-a.y, a.x}, m{f.x, f.y}; const float hw = std::fabs(f.x + 141) < 22 && f.dx * f.dx > .5f ? .170f : .155f; float t = -f.s - 4, end = f.s + 4; bool avenue = std::fabs(a.x) > .7f;
    auto ok = [&](float u) { if (f.id == 1295590411 && std::fabs(m.y + a.y * u - 214.75f) > 4.2f) return false; /* between the two built-out kerbs of 120th Street */ int n = 0; for (float v : {-.8f, 0.f, .8f}) n += road.on(m + a * u + d * (f.half * v)); return n >= 2; };
    while (t < end) {
        while (t < end && !ok(t)) t += .05f; float u0 = t; while (t < end && ok(t)) t += .05f; float u1 = t; if (u1 - u0 < 2.2f) continue;
        const float mg = hw > .16f ? .03f : .22f; /* on Broadway the outer bars touch the kerbs */ int k0 = int(std::ceil((u0 + mg + hw - f.ph) / f.pitch)), k1 = int(std::floor((u1 - mg - hw - f.ph) / f.pitch)), n = k1 - k0 + 1; if (n < 2) continue; const float mid = f.ph + (k0 + k1) * .5f * f.pitch; vec2 o = m + a * mid; if (!runs.empty()) { bool twice = false; for (auto& r : runs) twice |= length(r.o - o) < 1.2f; if (twice) continue; }
        float age = lot(float(f.id % 9973), 1.7f), lc, lp; lanes(o, avenue, lc, lp); std::vector<float> own; float sum = 0, tones = 0; const float fresh = age > .66f ? .15f : age < .2f ? 1.3f : .62f;
        for (int k = k0; k <= k1; k++) {
            vec2 p = m + a * (f.ph + k * f.pitch); float at = (avenue ? p.x : p.y) - lc; at -= lp * std::floor(at / lp + .5f); float wheel = std::exp(-std::pow((std::fabs(at) - .80f) / .34f, 2.f)), h = lot(p.x * 3.1f, p.y * 2.7f), h2 = lot(p.x + 40, p.y - 9), kerb = std::min(f.ph + k * f.pitch - u0, u1 - f.ph - k * f.pitch); bool known; float w = seenWear(p, known);
            if (!known) { w = (.07f + .14f * h * h + wheel * (.10f + .34f * h2)) * fresh; if (kerb < 2.2f) w *= .45f; if (h > .965f) w = std::max(w, .75f); } else w += .06f * (h - .5f); w = clampf(w, .01f, .97f); float tone = known && p.x < 0 ? (kerb < 4.2f && p.x > -130 ? .96f : .60f) : clampf((kerb < 3.4f && age > .5f ? .92f : .60f) - .40f * (1 - age) + .16f * (h2 - .5f), .05f, .97f); own.push_back(std::floor(w * 100) + tone); sum += w; tones += tone; }
        int first = int(extra.size()); while (own.size() & 3) own.push_back(own.back()); for (size_t k = 0; k < own.size(); k += 4) extra.push_back({own[k], own[k + 1], own[k + 2], own[k + 3]});
        float ghost = lot(f.id % 7919, 3) < .30f ? (lot(f.id % 7919, 4) < .5f ? -.26f : .30f) : 0; put({o, d, n * f.pitch / 2, f.half, ZEBRA, 0, {f.pitch, hw, float(first), ghost}, {sum / n, 0, tones / n, 0}, 1}); runs.push_back({o, a, n * f.pitch / 2, f.half});
        if (f.x > 122 && f.x < 143 && f.y > -121 && f.y < -88) for (float v : {-f.half + .05f, f.half - .05f}) line(o + d * v - a * (n * f.pitch / 2), o + d * v + a * (n * f.pitch / 2), .30f, OLD, f.y < -105 ? .52f : .34f);      // the two lines along the ends of the bars, those south of 116th Street half gone
    }
}
// ---- Amsterdam Avenue -------------------------------------------------------------------------------------------------
// t: metres east of the inner line of the bicycle lane on the west side
void bikes(vec2 at, vec2 travel, float wear) { const vec2 d = normalize(travel); draw("bike", at + d * -.9f, d, wear); draw("chevrons", at + d * 1.1f, d, wear * 1.15f); }
void amsterdam() {
    const Frame F{{128.12f, 0}, normalize(vec2{.00242f, 1})}; const float L = 3.33f, R = 6.4f; const vec2 N{0, 1}, S{0, -1};
    // the bicycle lane on the east side stands a little straighter than the rest
    auto east = [](float s) { static const vec2 t[] = {{-460, 10.18f}, {-300, 10.03f}, {-160, 9.90f}, {180, 9.87f}, {275, 9.60f}, {540, 9.65f}}; int k = 1; while (k < 5 && t[k].x < s) k++; return mixf(t[k - 1].y, t[k].y, clampf((s - t[k - 1].x) / (t[k].x - t[k - 1].x), 0, 1)); };
    auto eastLine = [&](float o, float s0, float s1, float wd, float wear, float on = 0, float off = 0) { line(F.at(east(s0) + o, s0), F.at(east(s1) + o, s1), wd, WHITE, wear, on, off, on > 0 ? .3f : 0); };
    struct Block { float s0, s1; /* stop bars: southbound at its south end, northbound at its north end */ float sb, nb; /* length of the turning pockets */ float h0, h1; /* hatched from .. to */ float dw, de; /* behind a junction the bicycle lane begins with a broken line, so long; then it has a line on either side */ float k; /* part of the hatched length that is taper */ float w[3]; /* bicycles on the west side */ };
    static const Block B[] = {{-338, -283.5f, 24.6f, 0, -310.3f, -284, 45, 12, .5f, {-284.6f, -305.7f, -323.9f}}, {-258.2f, -203.4f, 24.4f, 0, -229, -203.4f, 0, 14, .5f, {-203.2f, -232.8f, 0}}, {-179, -121.8f, 23.6f, 0, -147.5f, -121.7f, 23, 16, .45f, {-122.8f, -152.2f, 0}},
        {-86.7f, 48, 30, 0, -2, 48, 40, 16, .2f, {47.8f, 0, 0}}, {73.3f, 126.9f, 22, 0, 97, 128, 0, 16, .68f, {0, 0, 0}}, {152, 196.3f, 0, 24.5f, 150, 171, 23, 14, .55f, {195, 174.5f, 153.3f}}, {234, 287.6f, 17.8f, 21, 0, 0, 56, 30, 0, {273.3f, 0, 0}},
        {315, 362.6f, 0, 22, 316, 341, 10, 14, .55f, {340.6f, 0, 0}}, {394, 447, 18, 18, 0, 0, 40, 6, 0, {447.4f, 423.6f, 0}}, {475, 531, 0, 0, 471, 531, 6, 40, 0, {525, 0, 0}}};
    for (auto& b : B) {
        // the southbound bar ends at the yellow line, or beyond the pocket where there is one
        const float h = .17f, a = b.s0, e = b.s1; F.cross(0, b.sb > 0 ? R - .2f : L + .1f, a, .60f, WHITE, .16f); if (e < 500) F.cross(b.nb > 0 ? L + .2f : b.h1 > e - 3 && b.k > .3f && a < -200 ? R - 1 : R + .1f, east(e), e, .60f, WHITE, .18f);
        // the middle of the street: a pocket for those who turn left at either end, hatched or a slanting double line between; dots lead into the pocket
        if (b.sb > 0) { F.solid(L, a, a + b.sb, .13f, WHITE, .05f); F.dashed(L, a + b.sb + .8f, a + b.sb + 10, .13f, WHITE, .16f, .8f, 1.15f); F.twin(R, a - 2.8f, a + b.sb); } if (b.nb > 0) { F.solid(R, e - b.nb, e, .13f, WHITE, .06f); F.dashed(R, e - b.nb - 9, e - b.nb - .8f, .13f, WHITE, .16f, .8f, 1.15f); F.twin(L, e - b.nb, e + 2.8f); }      // the yellow runs on past the stop bar to the crossing
        float m0 = a + b.sb, m1 = e - b.nb; const bool h_ = b.h1 > b.h0;
        if (h_ && b.nb > 0) { float k = b.h1 - (b.h1 - b.h0) * b.k; F.twin(L, b.h0, m1); F.twin(R, b.h0, k); F.twin(R, k, b.h1, .15f, L + .3f); F.hatch(b.h0, k, L + .2f, R - .2f, L + .2f, R - .2f, 4.6f, .95f, h * 1.6f, YELLOW, .2f); F.hatch(k, b.h1, L + .2f, R - .2f, L + .2f, L + .4f, 4.6f, .95f, h * 1.6f, YELLOW, .2f); }
        else if (h_ && b.sb > 0) { float k = b.h0 + (b.h1 - b.h0) * b.k; F.twin(R, m0, b.h1); F.twin(L, k, b.h1); F.twin(R - .3f, b.h0, k, .15f, L); F.hatch(k, b.h1, L + .2f, R - .2f, L + .2f, R - .2f, 4.6f, .95f, h * 1.6f, YELLOW, .2f); F.hatch(b.h0, k, R - .4f, R - .2f, L + .2f, R - .2f, 4.6f, .95f, h * 1.6f, YELLOW, .2f); }
        else if (h_) { F.twin(L, b.h0, b.h1); F.twin(R, b.h0, b.h1); F.hatch(b.h0, b.h1, L + .2f, R - .2f, L + .2f, R - .2f, 5, .95f, h * 1.6f, YELLOW, .15f); }
        else if (b.sb > 0) { float k0 = mixf(m0, m1, .12f), k1 = mixf(m0, m1, .85f); F.twin(R, m0, k0); F.twin(R, k0, k1, .15f, L); F.twin(L, k1, m1); }
        // bicycle lanes
        const float x0 = a - 2.6f, x1 = e + 2.6f, w1 = std::max(x0, x1 - b.dw), e0 = std::min(x1, x0 + b.de); if (w1 > x0 + 1) { F.solid(0, x0, w1, .17f, WHITE, .06f); F.solid(-1.5f, x0, w1, .11f, WHITE, .08f); } F.dashed(0, w1, x1, .16f, WHITE, .14f, .76f, 1.11f); eastLine(0, x0, e0, .17f, .14f, .76f, 1.11f); if (x1 > e0 + 1) { eastLine(0, e0, x1, .17f, .14f); eastLine(1.5f, e0, x1, .11f, .16f); }
        for (float y : b.w) if (y != 0) bikes(F.at(-.75f, y), S, .13f); for (float y : {a + 2.4f, e - 5.5f}) bikes(F.at(east(y) + .72f, y), N, .13f);
    }
    F.solid(-1.5f, 409.6f, 424, .11f, WHITE, .1f);
    // words and arrows of the pockets (0: none)
    for (vec2 q : {vec2{-79.6f, -83.7f}, {-156, -160}, {-171, -175}, {-234, -239}, {-250, -255}, {-314, -318}, {-330, -335}, {93.3f, 89.3f}, {80.2f, 76}, {253.2f, 248.4f}, {242.6f, 238}, {404.2f, 398.3f}, {0, 411.3f}}) { if (q.x != 0) draw("ONLY", F.at(4.87f, q.x), S, .16f); draw("left", F.at(4.87f, q.y), S, .16f); }
    for (vec2 q : {vec2{-387.7f, -383.6f}, {-371.2f, -367.4f}, {173.4f, 178.5f}, {187.8f, 193}, {269.2f, 274.2f}, {279.3f, 283.5f}, {342.4f, 346.8f}, {356.2f, 360.2f}, {438, 442.8f}, {0, 430}}) { if (q.x != 0) draw("ONLY", F.at(4.87f, q.x), N, .18f); draw("left", F.at(4.87f, q.y), N, .18f); }
    // through the junctions the bicycle lanes run on as short dashes with chevrons between; at 116th Street the west one keeps both its lines, at 113th the east one
    for (vec2 q : {vec2{-435, -425.4f}, {-356, -345}, {-276, -265}, {-196, -186}, {55, 65}, {135, 143}, {205, 224}, {295, 304}, {372, 385}, {455, 464}}) { const bool whole = q.x == -435; for (float t : {-1.5f, 0.f}) F.dashed(t, q.x, q.y, .16f, WHITE, .3f, .85f, .95f); if (!whole) for (float o : {0.f, 1.47f}) eastLine(o, q.x, q.y, .16f, .3f, .85f, .95f); for (float s = q.x + 1.5f; s < q.y - .5f; s += whole ? 4.8f : 3.2f) { draw("chevrons", F.at(east(s) + .74f, s), N, .3f); draw("chevrons", F.at(-.75f, s), S, .35f); } }
    F.solid(0, -120.7f, -86.7f, .15f, WHITE, .16f); F.solid(-1.5f, -120.7f, -86.7f, .11f, WHITE, .18f); for (float t : {9.98f, 11.5f}) F.dashed(t, -113, -96.5f, .18f, WHITE, .3f, .85f, .85f); for (float y : {-98.5f, -102.f, -105.2f, -108.3f, -111.4f}) draw("chevrons", F.at(10.74f, y), N, .3f, WHITE);
    // The junction with 116th Street in September: blocks of yellow paint before the south-east corner, over the ends of the crossing's bars; younger, darker asphalt under them and in the northbound lane (owner's film of autumn 2026, 740, laid on the aerial within 5 pixels)
    for (vec4 q : {vec4{134.30f, 136.70f, -104.20f, -100.25f}, {137.58f, 140.25f, -103.68f, -100.90f}, {140.25f, 142.84f, -106.75f, -100.05f}, {142.84f, 145.80f, -105.45f, -101.20f}}) line({(q.x + q.y) / 2, q.z}, {(q.x + q.y) / 2, q.w}, q.y - q.x, 1.9f, .07f);
    draw("bike", F.at(-.75f, -84.4f), S, .22f);      // the bicycle before the northern crossing
    addPatch(133.45f, -113.6f, 142.7f, -96.3f, .42f, .025f); addPatch(134.35f, -89.6f, 137.95f, -14.f, .30f, .025f, false, -.0024f);
    // South of 113th Street, x and y as the aerial of 2024 has them. 112th to 113th: one faded yellow line, a pocket at the north end
    const Frame G{{0, 0}, {0, 1}}; auto bar_ = [](float x0, float x1, float y, float wd, float wear) { line({x0, y}, {x1, y}, wd, WHITE, wear); };
    F.solid(0, -420.6f, -361.2f, .17f, WHITE, .08f); F.solid(-1.47f, -420.6f, -361.2f, .11f, WHITE, .10f); bikes({126.45f, -387.7f}, S, .2f); bar_(127.5f, 132.1f, -417.7f, .60f, .14f); bar_(130.95f, 137.1f, -364.5f, .60f, .18f); G.twin(130.65f, -420.6f, -361.2f, .46f);
    G.solid(133.65f, -388.7f, -364.6f, .12f, WHITE, .10f); G.solid(134.0f, -404.9f, -400.2f, .11f, WHITE, .3f); G.solid(134.05f, -421, -414.8f, .11f, WHITE, .2f); G.solid(137.2f, -442, -361.2f, .17f, WHITE, .16f); G.solid(138.75f, -442, -361.2f, .11f, WHITE, .2f); bikes({137.98f, -416.5f}, N, .25f);
    // 111th to 112th: a parking line on the west only where cars may stand
    F.dashed(0, -462.7f, -439.4f, .16f, WHITE, .16f, .8f, 1.06f); F.solid(0, -469.7f, -462.7f, .16f, WHITE, .14f); F.dashed(0, -497.6f, -469.7f, .16f, WHITE, .2f, .8f, 1.06f); F.solid(-1.5f, -502.4f, -462.7f, .11f, WHITE, .12f); for (float y : {-443.4f, -467.4f, -496.6f}) bikes({126.35f, y}, S, .22f);
    bar_(126.85f, 131.85f, -499.05f, .68f, .12f); bar_(130.6f, 136.95f, -442.6f, .66f, .12f); G.twin(130.35f, -502.4f, -439.4f, .12f); G.solid(133.8f, -450.9f, -443, .12f, WHITE, .16f); for (float y : {-461.25f, -473.75f, -486.2f}) G.solid(133.72f, y - 1.55f, y + 1.55f, .12f, WHITE, .2f); G.solid(133.65f, -502.4f, -496, .12f, WHITE, .18f);
    G.solid(137.1f, -470, -442, .17f, WHITE, .12f); G.solid(138.65f, -470, -442, .11f, WHITE, .14f); G.solid(137.1f, -502.4f, -470, .17f, WHITE, .3f); G.solid(138.6f, -502.4f, -470, .11f, WHITE, .3f); for (float y : {-473.3f, -494.6f}) bikes({137.87f, y}, N, .24f); for (float y : {-510.4f, -513.6f}) draw("chevrons", {137.85f, y}, N, .4f);
    // 110th to 111th: two lanes turn at the cathedral's corner, one lane north beside them; the double line is nearly gone
    G.solid(125.42f, -529.6f, -519, .12f, WHITE, .14f); G.solid(125.33f, -577, -534.8f, .12f, WHITE, .16f); G.solid(128.42f, -533, -519, .11f, WHITE, .36f); G.solid(128.38f, -572.8f, -533, .12f, WHITE, .16f); bar_(125.4f, 131.35f, -573.3f, .60f, .14f); bar_(125.4f, 131.35f, -574.75f, .36f, .22f); G.twin(131.55f, -577, -518.8f, .5f);
    bar_(131.7f, 138.1f, -522.15f, .60f, .15f); G.solid(134.8f, -577.3f, -572.4f, .11f, WHITE, .2f); G.solid(138.15f, -577.3f, -529, .11f, WHITE, .3f);
    for (float y : {-533.8f, -549.35f, -564.85f}) { draw("ONLY", {126.98f, y}, S, .16f); draw("ONLY", {130.05f, y}, S, .16f); } for (float y : {-537.7f, -553.3f, -568.95f}) { draw("right", {126.98f, y}, S, .15f); draw("left", {129.85f, y}, S, .15f); } for (float y : {-527.9f, -543.2f, -559.1f}) for (float x : {126.86f, 130.0f}) bikes({x, y}, S, .3f);
    // the junction with 110th Street: bicycles across, a dotted curve for those who turn from the west into the avenue
    for (float x : {127.f, 133.2f, 139.3f}) bikes({x, -587.9f - (x - 127) * .05f}, {-1, 0}, .42f); for (float y : {-593.4f, -599.2f}) bikes({134.05f, y}, N, .45f); { const vec2 q[] = {{123, -591.4f}, {127.4f, -590.1f}, {130.1f, -587.4f}, {131.7f, -583.9f}}; for (int k = 0; k < 3; k++) line(q[k], q[k + 1], .16f, YELLOW, .4f, .8f, .8f, .2f); }
    // south of 110th: a box for bicycles before the crossing, a green lane that swings out round the corner's garden, parted from the traffic by a hatched wedge and, further on, parked cars
    bar_(130, 140, -608.7f, .24f, .36f); bar_(131.3f, 138.4f, -611.8f, .34f, .16f); bar_(131.05f, 140.7f, -613.25f, .70f, .12f); for (float x : {132.5f, 136.4f}) draw("bike", {x, -610.25f}, N, .2f); bikes({129.6f, -614.8f}, S, .42f);
    for (vec2 q : {vec2{-616.8f, -613.6f}, {-631.9f, -627.1f}, {-643.3f, -639.4f}, {-654.3f, -651.5f}, {-660, -657.4f}}) G.solid(134.85f, q.x, q.y, .12f, WHITE, .16f); G.dashed(137.92f, -660, -634.4f, .17f, WHITE, .16f, .9f, 1); G.solid(131.9f, -659.6f, -652.5f, .12f, WHITE, .16f); G.solid(126.1f, -660, -640.5f, .11f, WHITE, .16f);
    auto way = [](std::initializer_list<vec2> q, float wd, float tone, float wear) { const vec2* p = q.begin(); for (size_t k = 0; k + 1 < q.size(); k++) line(p[k], p[k + 1], wd, tone, wear); };
    way({{128.55f, -619.2f}, {126.3f, -631}, {124.05f, -640.4f}, {123.75f, -660}}, 1.5f, GREEN, .2f); way({{129.45f, -619.4f}, {127.1f, -631}, {125.3f, -637}, {124.7f, -640.6f}, {124.5f, -660}}, .14f, WHITE, .14f); way({{129.45f, -619.4f}, {129.8f, -618.9f}, {130.5f, -618.75f}, {131.3f, -619.1f}, {131.7f, -619.9f}, {130.85f, -629}, {129.6f, -640}, {128.9f, -649.5f}, {128.9f, -660}}, .14f, WHITE, .14f);
    for (vec4 q : {vec4{129, -622.2f, 131.55f, -620.2f}, {127.9f, -627, 131.2f, -624.5f}, {126.9f, -631.9f, 130.65f, -628.6f}, {125.4f, -637.2f, 130.2f, -634}, {124.7f, -643.2f, 126.1f, -642.2f}, {124.6f, -647.8f, 126.1f, -646.8f}, {124.55f, -652.4f, 126.1f, -651.4f}, {124.5f, -657, 126.1f, -656}}) bar({q.x, q.y}, {q.z, q.w}, {0, 1}, .28f, WHITE, .16f);
    // 109th Street
    for (float y : {-666.2f, -669.6f, -672.9f}) draw("chevrons", {123.5f, y}, S, .34f); bar_(124.5f, 137.4f, -682.35f, .60f, .14f); for (float x : {130.25f, 133.35f}) draw("through", {x, -686}, N, .16f); for (float x : {128.8f, 131.75f, 134.9f}) G.solid(x, -690, -682.7f, .12f, WHITE, .16f);
    for (float x : {128.8f, 131.75f, 134.9f}) { G.dashed(x, -731, -693, .11f, WHITE, .2f, 2.9f, 6.4f); G.solid(x, -739, -731, .12f, WHITE, .16f); } G.solid(124.5f, -738, -682.7f, .12f, WHITE, .16f);
}
// ---- Broadway ----------------------------------------------------------------------------------------------------------
void broadway() {
    // the whole street leans a little against the grid; crossings (south, north edge), stop bars northbound and southbound (tools/broadway.py for 113th to 122nd Street)
    auto lean = [](float y) { return y < 200 ? -.45f + (y + 280) * (.9f / 480) : .45f + (y - 200) * .0035f; };
    struct J { float s0, s1, n0, n1, stopN, stopS; }; static const J T[] = {{-758.7f, -754.1f, -744.3f, -739.7f, -762, -736.2f}, {-679, -674.4f, -664.6f, -660, -682.5f, -656.5f}, {-606.5f, -600, -584.6f, -578.8f, -610, -575.5f}, {-519, -514.4f, -504.6f, -500, -522.5f, -496.5f}, {-439, -434.4f, -425, -420.4f, -442.6f, -417}, {-359.6f, -355, -345, -340.4f, -363, -337}, {-279.5f, -275.4f, -264.7f, -259.9f, -283.7f, -256.5f}, {-200.2f, -195.4f, -185.6f, -180.8f, -203.8f, -177.5f}, {-118.3f, -113.5f, -95.5f, -89.3f, -121.5f, -86}, {-.9f, 3.8f, -.9f, 3.8f, -7.2f, 9.7f}, {51, 55.6f, 65.6f, 70.2f, 47.8f, 73.4f}, {132.1f, 136.9f, 144.7f, 149.7f, 128.8f, 152.6f}, {200, 206.6f, 224.4f, 230.4f, 197.3f, 232.9f}, {290.5f, 295.7f, 305.7f, 310.4f, 287.7f, 313.6f}, {368.8f, 374, 387, 391.6f, 365.3f, 395}};
    const int n = int(sizeof T / sizeof *T); auto X = [&](float x, float y) { return vec2{x + lean(y), y}; };
    // a short solid run at either end, 2.9 m dashes every 9.5 m between
    auto lane = [&](float x, float a, float b) { if (b - a < 8) return; int k = std::max(1, int(std::lround((b - a - 6.4f) / 9.5f))); float p = (b - a - 6.4f) / k; line(X(x, a), X(x, a + 3.2f), .11f, WHITE, .2f); line(X(x, b - 3.2f), X(x, b), .11f, WHITE, .16f); vec2 A = X(x, a + 3.2f), B = X(x, b - 3.2f); line(A, B, .11f, WHITE, .2f, 2.9f, p - 2.9f, .35f); marks.back().a.z = -length(B - A) / 2 + p / 2; };
    for (int k = 0; k <= n; k++) {
        float a = k ? T[k - 1].n1 : -760, b = k < n ? T[k].s0 : 440; if (k == n || b - a < 20) continue; float sN = k < n ? T[k].stopN : 440, sS = k ? T[k - 1].stopS : -760;
        for (float x : {-134.4f, -131.2f, -127.95f}) lane(x, a + .1f, sN - .3f); for (float x : {-153.75f, -151.1f, -147.8f}) lane(x, sS + .3f, b - .1f);
        // Whole lanes laid at another time: straight cut edges, tar along them, few and long. Side A's film of 25 September, linear, against the white line in the same picture: worn lanes .30 to .50, newer strips .13 to .14, so
        // down to a third of the old. Which lanes is drawn by lot, no picture shows them all; the crossing at 116th Street is evenly worn in photographs of 16 June 2024 and stays so
        auto strips = [&](float x0, float x1, int id, bool leans) { const float h = lot(x0 * 3 + id, a), h2 = lot(a + 5, x1 + id), h3 = lot(x1 * 1.7f, a + 9.f * id); if (h > .30f) return; const float L = b - a - 6, len = std::min(L, 16 + 34 * h2), y0 = a + 3 + (L - len) * h3, tone = h < .11f ? .36f : h < .20f ? .52f : .70f; const vec2 A = leans ? X(x0, y0) : vec2{x0, y0}, B = leans ? X(x1, y0 + len) : vec2{x1, y0 + len}; if (!road.on({(A.x + B.x) / 2, y0 + 1}) || !road.on({(A.x + B.x) / 2, y0 + len - 1})) return; addPatch(A.x + .06f, y0, B.x - .06f, y0 + len, tone, .028f, false); marks.back().a.z = .006f; };
        for (vec2 q : {vec2{-137.6f, -134.4f}, {-134.4f, -131.2f}, {-131.2f, -127.95f}, {-147.8f, -145.2f}, {-151.1f, -147.8f}, {-153.75f, -151.1f}}) strips(q.x, q.y, 1, true); if (b < -125 || a > 155 /* not at 120th Street, where the hatched wedge lies across the lanes */) for (vec2 q : {vec2{126.9f, 130.1f}, {133.6f, 137.f}}) strips(q.x, q.y, 2, false);
        // stop bars from the median to the parked cars; yellow line along both kerbs of the median
        auto edge = [&](float y, float s) { vec2 q = X(-141.5f, y); float t = 0; while (t < 8 && !road.on(q + vec2{s * t, 0})) t += .05f; return t < 8 && t > .3f ? q.x + s * t : 1e9f; };
        if (k < n) { float e = edge(sN - 3, 1); if (e > 1e8f) e = -138.1f + lean(sN); const bool gate = sN > -130 && sN < -110; /* by the bus stop at the gate it runs on to the kerb and is nearly whole (tour 10, drone1 56) */ vec2 r = X(-127.95f, sN); if (gate) { for (float t = 0; t < 4 && road.on(r + vec2{.05f, 0}); t += .05f) r.x += .05f; r.x -= .22f; } line({e + .35f, sN}, r, .60f, WHITE, gate ? .045f : .16f); } if (k) { float e = edge(sS + 3, -1); if (e > 1e8f) e = -145.6f + lean(sS); line(X(-153.75f, sS), {e - .35f, sS}, .60f, WHITE, .16f); }
        for (float s : {1.f, -1.f}) { float a0 = s > 0 ? a + .4f : sS + .5f, b0 = s > 0 ? sN + 2.2f : b - .4f; std::vector<vec2> p; for (float y = a0;; y += 8) { y = std::min(y, b0); float e = edge(y, s); if (e < 1e8f) p.push_back({e + s * .42f, y}); if (y >= b0) break; } for (size_t i = 0; i + 1 < p.size(); i++) if (p[i + 1].y - p[i].y < 17 && std::fabs(p[i + 1].x - p[i].x) < .8f) for (float e : {-.13f, .13f}) line(p[i] + vec2{e, 0}, p[i + 1] + vec2{e, 0}, .10f, YELLOW, .22f); }
    }
}
// ---- the streets across, Claremont Avenue and Morningside Drive ------------------------------------------------------
// 120th Street, north side: bays at an angle, lines leaning to the east by .52 m for each metre; the space between them hatched
const float LEAN = .52f; struct Lots { float x0, x1, y0, y1; std::vector<vec2> zones; bool bay(float x) const { if (y0 > 218 && x > -4.5f && x < 9.5f) return false; for (auto& z : zones) if (x > z.x - 1.2f && x < z.y + 1.2f) return false; return true; } };
const std::vector<Lots> LOTS{{-106, 101, 218.6f, 225, {{-120, -112}, {-47, -33}, {-9.6f, -1.6f}, {9.6f, 15.4f}, {26, 41}, {104, 116}}}, {158, 268, 217, 224, {{148, 154}, {203, 217}, {268, 274}}}};
void stop(vec2 c, vec2 travel, int ways, float wear, float most = 1e9f) {      // stop bar for traffic that arrives at c: over the whole way in a one-way street, else over the right half, leaving the parked cars out
    vec2 r{travel.y, -travel.x}; float a = road.reach(c, r), b = road.reach(c, r * -1.f); if (a + b < 5 || a + b > 24) return; float mid = (a - b) / 2, half = (a + b) / 2, lo = ways == 1 ? mid - half + 2.35f : mid + .25f, hi = std::min(lo + most, mid + half - (half > 4.6f || ways == 1 ? 2.35f : .4f)); if (hi - lo < 1.4f) { hi = mid + half - .4f; lo = ways == 1 ? mid - half + .4f : lo; } line(c + r * lo, c + r * hi, .60f, WHITE, wear);
}
void acrossTown() {
    struct St { float y; int way; }; static const St ST[] = {{-748, 1}, {-668, -1}, {-593, 0}, {-509, -1}, {-429, 1}, {-350, -1}, {-270, 1}, {-190, -1}, {-104, 0}, {60, 1}, {141, -1}, {215, 0}, {300, -1}, {380, 0}, {460, -1}, {629, 0}}; static const float AV[] = {-335, -236.5f, -141.5f, 133, 296, 407};
    for (auto& f : FITS) if (std::fabs(f.dy) > .7f && std::fabs(f.x - 2) > 3) for (auto& s : ST) if (std::fabs(f.y - s.y) < 12) { float av = 1e9f; for (float a : AV) if (std::fabs(f.x - a) < std::fabs(f.x - av)) av = a; int side = f.x < av ? 1 : -1, way = f.x > 140 && s.y == -350 ? 0 : s.way; if (std::fabs(f.x - av) > 42 || (way && way != side)) continue; const bool cath = s.y < -580 && s.y > -605; if ((cath && f.x > -140) || (s.y == 215 && f.x > -130)) continue; stop({f.x - side * (f.half + (cath ? 3.2f : 1.75f)), s.y}, {float(side), 0}, way ? 1 : 2, .14f + .22f * lot(f.x, f.y), cath ? 3.3f : 1e9f); }
    const Frame E{{0, 0}, {-1, 0}};      // t is then y, s runs to the west
    auto EW = [&](float y, float x0, float x1, float wd = .11f, float tone = WHITE, float wear = .2f, float on = 0, float off = 0) { line({x0, y}, {x1, y}, wd, tone, wear, on, off, on > 0 ? .3f : 0.f); }; auto twinEW = [&](float y, float x0, float x1) { E.twin(y, -x1, -x0, .18f); };
    // 110th Street: bicycle lanes on both sides, hatched yellow between Broadway and Amsterdam Avenue and beyond it
    for (vec2 r : {vec2{-258, -165}}) { for (float y : {-587.6f, -589.1f, -595.6f, -597.1f}) EW(y, r.x, r.y, .11f, WHITE, .16f); for (float x = r.x + 14; x < r.y - 8; x += 46) { draw("bike", {x, -596.35f}, {1, 0}, .25f); draw("chevrons", {x + 1.9f, -596.35f}, {1, 0}, .25f); draw("bike", {x + 20, -588.35f}, {-1, 0}, .25f); draw("chevrons", {x + 18.1f, -588.35f}, {-1, 0}, .25f); } }
    twinEW(-592.3f, -258, -165); twinEW(-593.3f, 200, 390); 
    {   // between the avenues: the whole street leans south by .3 m; a pocket for the left turn at either end, the hatched yellow narrowing to make room for it
        auto Y = [](float y, float x) { return y - .0024f * (x + 65); }; auto L = [&](float y, float x0, float x1, float wd, float wear, float on = 0, float off = 0) { line({x0, Y(y, x0)}, {x1, Y(y, x1)}, wd, WHITE, wear, on, off, on > 0 ? .3f : 0.f); }; auto T = [&](float y0, float x0, float y1, float x1) { for (float e : {-.15f, .15f}) line({x0, Y(y0, x0) + e}, {x1, Y(y1, x1) + e}, .10f, YELLOW, .18f); };
        L(-586.1f, -91, 70, .11f, .22f); L(-587.6f, -91, 93, .16f, .14f); L(-587.6f, -117, -91, .16f, .2f, .85f, 1.f); L(-587.6f, 93, 116, .16f, .2f, .85f, 1.f); L(-597.3f, -65, 104, .16f, .14f); L(-598.9f, -65, 100, .11f, .22f); L(-597.3f, -116, -65, .16f, .2f, .85f, 1.f); L(-597.3f, 104, 116, .16f, .2f, .85f, 1.f);
        T(-594.1f, -118, -594.1f, 62); T(-594.1f, 62, -591.3f, 80); T(-591.2f, -62, -591.3f, 116); T(-593.6f, -93, -591.2f, -62); for (float x = -76; x < 66; x += 4.6f) { float y0 = x < -62 ? -591.3f - (-62 - x) * .0774f : -591.3f, x1 = x + 2.4f * (y0 + 594.f) / 2.7f; if (y0 > -593.2f) bar({x, Y(y0, x)}, {x1, Y(-594.f, x1)}, {1, 0}, .27f, YELLOW, .2f); }
        L(-591.0f, -116.5f, -91, .12f, .15f); L(-591.0f, -91, -66, .12f, .15f, .85f, 1.f); L(-594.2f, 82, 113.5f, .12f, .15f); L(-594.2f, 66, 82, .12f, .15f, .85f, 1.f); for (float x : {-89.5f, -103.f}) { draw("left", {x, -592.4f}, {-1, 0}, .14f); } draw("ONLY", {-96.4f, -592.4f}, {-1, 0}, .16f); for (float x : {86.f, 100.f}) { draw("left", {x, -593.1f}, {1, 0}, .14f); draw("ONLY", {x + 6.5f, -593.1f}, {1, 0}, .16f); }
        line({-117.4f, -587.9f}, {-117.4f, -593.7f}, .6f, WHITE, .16f); line({114.6f, -592.2f}, {114.6f, -597.6f}, .6f, WHITE, .16f); for (float x : {-92.f, -40.f, 20.f, 95.f, 113.5f}) { draw("bike", {x, Y(-586.85f, x)}, {-1, 0}, .2f); if (x < 100) draw("chevrons", {x - 1.9f, Y(-586.85f, x)}, {-1, 0}, .2f); } for (float x : {-70.f, -12.f, 45.f, 90.f}) { draw("bike", {x, Y(-598.1f, x)}, {1, 0}, .2f); draw("chevrons", {x + 1.9f, Y(-598.1f, x)}, {1, 0}, .2f); }
    }
     twinEW(-594.9f, 148, 212); twinEW(-593.4f, 148, 200); E.twin(-593.4f, -228, -212, .18f, -594.9f); for (float x = 150; x < 218; x += 4.6f) bar({x, -593.6f}, {x + 1.2f, -594.7f}, {1, 0}, .25f, YELLOW, .2f);
    // 110th Street east of Amsterdam Avenue: a broken line on the park side with the bicycle beside it, a solid one and the parking line on the other; old bars behind the crossing, broken lines and a green field through the junction
    EW(-590.0f, 155, 285, .16f, WHITE, .2f, .85f, .97f); EW(-598.3f, 149, 172, .16f, WHITE, .2f, .85f, 1.f); EW(-598.3f, 172, 222, .15f, WHITE, .14f); EW(-599.9f, 176, 222, .11f, WHITE, .2f); line({222, -598.3f}, {232, -597.0f}, .15f, WHITE, .14f); line({222, -599.9f}, {232, -598.5f}, .11f, WHITE, .2f); EW(-597.0f, 232, 285, .15f, WHITE, .16f); EW(-598.5f, 232, 285, .11f, WHITE, .2f); for (float x : {190.f, 224.f, 262.f}) { draw("bike", {x, -589.1f}, {-1, 0}, .25f); draw("chevrons", {x - 1.9f, -589.1f}, {-1, 0}, .25f); } for (float x : {181.f, 238.f, 270.f}) { draw("bike", {x, x < 222 ? -599.1f : -597.8f}, {1, 0}, .2f); draw("chevrons", {x + 1.9f, x < 222 ? -599.1f : -597.8f}, {1, 0}, .2f); }
    for (float x = 126.6f; x < 140.3f; x += .92f) line({x, -583.4f}, {x, -580.6f}, .30f, OLD, .5f + .2f * lot(x, 1)); EW(-597.9f, 123, 140.5f, .16f, WHITE, .25f, .85f, .95f); line({122.6f, -600.3f}, {130.2f, -600.3f}, 1.8f, GREEN, .22f); line({150.2f, -585.9f}, {150.2f, -593.1f}, .6f, WHITE, .12f);
    // 111th Street, west: lines along the parked cars; 113th by the hospital: two ways
    for (float y : {-507.5f, -511.5f}) EW(y, -277, -165, .11f, WHITE, .28f); twinEW(-350, 149, 322);
    // 116th Street west of Broadway: hatched median, white hatched corners, parking line
    for (vec2 r : {vec2{-299, -255}, {-228, -176.4f}}) { for (float y : {-102.5f, r.x > -250 ? -106.45f : -106.f}) twinEW(y, r.x, r.x > -250 ? -157.5f : r.y); for (float x = r.x + 1; x < r.y - 3.5f; x += 4.8f) bar({x, -102.7f}, {x + 3, -105.8f}, {1, 0}, .27f, YELLOW, .2f); }
    EW(-99.4f, -312, -284); EW(-99.4f, -258, -251); EW(-99.4f, -221, -166); EW(-108.9f, -246, -160); auto corner = [&](float x0, float x1, float y0, float y1) { for (float y : {y0, y1}) if (road.on({(x0 + x1) / 2, y})) EW(y, x0, x1, .12f, WHITE, .2f); for (float x : {x0, x1}) line({x, y0}, {x, y1}, .12f, WHITE, .2f); for (float x = x0 - (y1 - y0) * .8f; x < x1; x += 1.7f) { float a = std::max(x, x0), b = std::min(x + (y1 - y0) * .8f, x1); if (b - a > .4f) bar({a, y0 + (a - x) / .8f}, {b, y0 + (b - x) / .8f}, {1, 0}, .28f, WHITE, .2f); } };
    corner(-172, -166, -99.4f, -95); corner(-226, -220, -99.4f, -95); corner(-258, -250, -113, -108.8f);
    // 116th Street east: from the avenue to Morningside Drive
    EW(-101.2f, 150, 283); twinEW(-105.3f, 150, 283); EW(-109.4f, 150, 283, .11f, WHITE, .25f);
    for (float y : {139.6f, 143.2f}) { EW(y, -308, -250, .11f, WHITE, .24f); EW(y, 150, 281, .11f, WHITE, .3f); }
    // 120th Street west of Broadway: turning lanes; towards Amsterdam Avenue and beyond: cars parked at an angle on the north side, the space between them hatched
    twinEW(215, -309, -250); twinEW(215, -224, -164); EW(218.2f, -306, -250, .11f, WHITE, .2f, 3, 6.4f); EW(218.2f, -221, -165, .11f, WHITE, .2f, 3, 6.4f); EW(211.8f, -224, -165, .11f, WHITE, .2f, 3, 6.4f); for (float x : {-196.f, -183.f, -170.f}) { draw("through left", {x, 213.4f}, {1, 0}, .2f); draw("through right", {x, 210.2f}, {1, 0}, .2f); }
    for (auto& l : LOTS) { const float x0 = l.x0, x1 = l.x1, y0 = l.y0, y1 = l.y1, k = LEAN; for (auto& z : l.zones) { EW(y0, z.x, z.y, .13f, WHITE, .15f); for (float x : {z.x, z.y}) bar({x, y0}, {x + (y1 - y0) * k, y1}, {0, 1}, .13f, WHITE, .15f); for (float x = z.x + 1.35f - (y1 - y0) * .5f; x < z.y - .6f; x += 1.45f) { float lo = std::max(0.f, (z.x - x) / (.85f - k)), hi = std::min(y1 - y0, (z.y - x) / (.85f - k)); if (hi - lo < .5f) continue; const vec2 p0{x + lo * .85f, y0 + lo}, p1{x + hi * .85f, y0 + hi}, B = normalize(vec2{k, 1}); bar(p0, p1, lo > 0 ? B : vec2{1, 0}, hi < y1 - y0 ? B : vec2{1, 0}, .26f, WHITE, .15f); } }
        for (float x = x0; x < x1; x += 2.9f) if (l.bay(x)) bar({x, y0 + .2f}, {x + (y1 - y0) * k, y1}, {0, 1}, .11f, WHITE, .18f); }
    for (vec4 q : {vec4{-116.1f, 214.3f, -116.1f, 218.3f}, vec4{115.6f, 210.5f, 115.6f, 213.6f}, vec4{151.6f, 212.3f, 151.6f, 216.8f}, vec4{272.6f, 208.4f, 272.6f, 211.6f}}) line({q.x, q.y}, {q.z, q.w}, .6f, WHITE, .16f); for (vec4 q : {vec4{-14.f, 208.5f, -11.8f, 210.1f}, vec4{-12.2f, 207.3f, -8.8f, 210.1f}, vec4{-9.6f, 207.3f, -6.4f, 210.1f}}) bar({q.x, q.y}, {q.z, q.w}, {0, 1}, .26f, WHITE, .2f); twinEW(213.9f, -117, -3); twinEW(213.9f, 8, 117); EW(210.2f, -117, -4, .11f, WHITE, .2f); EW(210.2f, 9, 117, .11f, WHITE, .2f); twinEW(211.9f, 150, 274); EW(208.2f, 150, 274, .11f, WHITE, .2f); line({-3.2f, 210.4f}, {-3.2f, 213.6f}, .6f, WHITE, .15f); line({8.2f, 214.2f}, {8.2f, 218.4f}, .6f, WHITE, .15f);
    // 122nd Street, with a hump on its way down to Morningside Avenue
    for (vec2 r : {vec2{-308, -250}, {-222, -164}, {-115, 115}, {152, 212}}) { twinEW(380.5f, r.x, r.y); for (float y : {384.4f, 377.f}) EW(y, r.x, r.y, .11f, WHITE, .24f); } draw("HUMP", {235, 377}, {.94f, -.34f}, .15f);
    // Claremont Avenue: humps between white teeth, STOP before the lines
    const Frame C{{0, 0}, {0, 1}}; for (vec2 r : {vec2{-85, 127.5f}, {155.5f, 195.5f}, {235, 363.5f}, {397.5f, 610}}) C.twin(-237, r.x, r.y, .22f); for (vec2 r : {vec2{-86.5f, -1}, {129, 1}, {154, -1}, {197, 1}, {233.5f, -1}, {365, 1}, {396, -1}}) { stop({-237, r.x}, {0, r.y}, 2, .16f); } draw("STOP", {-238.9f, -82}, {0, -1}, .15f); draw("STOP", {-235.1f, 126 - 1.2f}, {0, 1}, .15f); draw("STOP", {-235.1f, 361}, {0, 1}, .15f);
    for (float y : {-10.f, 73.5f, 158.f}) for (float s : {-1.f, 1.f}) for (float x : {-.75f, .75f}) draw("tooth", {-237 + s * 1.95f + x, y - s * 2.1f}, {0, s}, .12f, FRESH);
    // Morningside Drive
    C.twin(296.9f, -183, -117, .22f, 295.8f); C.twin(296.2f, -90, 50, .22f); C.twin(296.2f, 75, 130, .22f, 295.5f); C.twin(295.2f, 155, 200, .22f, 290.2f); for (vec2 r : {vec2{72, -1}, {129, 1}, {153, -1}, {199, 1}, {-90, -1}, {-118.5f, 1}}) stop({295.2f, r.x}, {0, r.y}, 2, .18f);
}
// ---- Broadway along and under the elevated line, 122nd to 129th Street, and 125th Street: read off the same aerial, where the line's shadow lets it be seen ----
void slant(vec2 a, vec2 b, vec2 d, float half, float wear) {      // crossing whose bars lie along d although it runs from a to b at some other angle
    const vec2 r{d.y, -d.x}; const float L = std::fabs(dot(b - a, r)); const int n = std::max(2, int(L / .90f + .5f)); for (int k = 0; k <= n; k++) { const vec2 c = a + (b - a) * (float(k) / n); if (!road.on(c)) continue; const float h = lot(c.x * 3, c.y * 3); line(c - d * half, c + d * half, .31f, WHITE, wear * (.5f + h) + (h > .93f ? .35f : 0)); }
    runs.push_back({(a + b) * .5f, normalize(b - a), length(b - a) / 2, half}); }
void viaduct() {
    const vec2 V{0, 1}, H{1, 0}, D = normalize(vec2{.90f, -.435f});
    // lanes: ten feet of paint, thirty without
    auto lane = [&](float x0, float y0, float x1, float y1) { line({x0, y0}, {x1, y1}, .11f, WHITE, .22f, 3.05f, 9.15f, .3f); }; lane(-131.05f, 396, -130.5f, 610); lane(-127.45f, 396, -127.0f, 610); lane(-149.95f, 398, -149.9f, 613); lane(-131.0f, 640, -130.6f, 770); lane(-127.8f, 640, -127.7f, 770); lane(-150.2f, 640, -150.6f, 782); lane(-151.0f, 812, -151.8f, 846); lane(-127.2f, 806, -127.4f, 843); lane(-150.6f, 902, -150.4f, 938); lane(-128.0f, 890, -127.8f, 934);
    line({-131.1f, 770}, {-131.1f, 779}, .11f, WHITE, .15f); line({-127.8f, 771}, {-127.8f, 779}, .11f, WHITE, .15f); line({-153.2f, 902}, {-153.2f, 925}, .11f, WHITE, .14f);
    for (vec4 q : {vec4{-133.1f, 610.0f, -124.6f, 612.0f}, {-155.0f, 395.0f, -148.4f, 395.0f}, {-131.3f, 779.0f, -122.8f, 779.0f}, {-154.0f, 812.4f, -148.0f, 809.8f}, {-132.3f, 936.0f, -123.8f, 936.0f}, {-155.9f, 902.0f, -153.2f, 900.7f}, {-164.4f, 886.3f, -166.4f, 878.9f}, {-113.2f, 868.4f, -112.6f, 855.4f}, {-113.0f, 957, -113.0f, 953}}) line({q.x, q.y}, {q.z, q.w}, .60f, WHITE, .16f);
    slant({-154.5f, 806.3f}, {-147.6f, 803.2f}, V, 2.2f, .14f); slant({-131.0f, 800.6f}, {-122.3f, 799.4f}, V, 2.0f, .12f); slant({-158.2f, 787.8f}, {-158.2f, 803.4f}, H, 3.1f, .10f); slant({-154.3f, 784.9f}, {-147.2f, 784.9f}, V, 2.2f, .14f); slant({-131.0f, 784.6f}, {-122.3f, 784.6f}, V, 2.3f, .10f);
    slant({-129.6f, 850.6f}, {-121.5f, 846.6f}, V, 2.3f, .14f); slant({-119.8f, 871.6f}, {-118.9f, 848.6f}, D, 3.3f, .12f); slant({-129.6f, 882.1f}, {-123.3f, 878.8f}, V, 2.8f, .10f); slant({-157.0f, 895.2f}, {-148.6f, 891.3f}, V, 3.3f, .15f); slant({-161.0f, 893.0f}, {-158.4f, 870.6f}, D, 3.2f, .12f); slant({-154.7f, 864.0f}, {-148.2f, 861.2f}, V, 2.3f, .15f);
    slant({-153.9f, 943.3f}, {-146.0f, 942.7f}, V, 2.8f, .14f); slant({-132.3f, 944.4f}, {-123.6f, 944.4f}, V, 1.7f, .12f); slant({-152.6f, 957.3f}, {-145.6f, 957.3f}, V, 2.1f, .14f); slant({-158.9f, 947.0f}, {-158.9f, 953.3f}, H, 3.2f, .08f); slant({-117.8f, 947.2f}, {-117.8f, 958.6f}, H, 3.2f, .10f);
    for (float y : {916.f, 907.f}) draw("right", {-154.7f, y}, {0, -1}, .16f);
    // 125th Street: double yellow in the middle, a pocket for the turn before Broadway, lanes either side
    const vec2 r{D.y, -D.x}, W0{-167.0f, 886.6f}, W1{-255.f, 929.0f}, E0{-112.8f, 855.6f}, E1{-62.f, 831.0f}; auto two = [&](vec2 a, vec2 b) { const vec2 n = normalize(b - a), q{n.y, -n.x}; for (float e : {-.15f, .15f}) line(a + q * e, b + q * e, .10f, YELLOW, .12f); }; two(W0, W1); two(E0, E1);
    auto off = [&](vec2 a, vec2 b, float o, bool dash) { line(a + r * o, b + r * o, dash ? .11f : .13f, WHITE, .18f, dash ? 3.05f : 0, dash ? 9.15f : 0, .3f); }; off(W0 + D * -14.f, W1, 3.4f, true); off(W0, W0 + D * -14.f, 3.2f, false); off(W0, W1, -3.4f, true); off(E0, E1, 3.4f, true); off(E0 + D * 14.f, E1, -3.4f, true); off(E0, E0 + D * 14.f, -3.2f, false);
    // under the line the asphalt is old: oil where cars stand, soot and droppings below the girders, trenches cut and filled
    for (float y : {638.5f, 653.f, 668.f, 683.f, 700.5f, 723.5f, 738.f, 753.f, 768.f, 783.5f, 806.5f, 820.f, 834.f, 913.f, 928.f}) { const float h = lot(y, 5); addPatch(-145.6f, y - .9f - .5f * h, -133.1f, y + .9f + .4f * lot(y, 9), 1.32f + .3f * h, 0, true); addPatch(-141.2f + 2 * h, y + 3, -138.9f + 2 * h, y + 7.5f + 3 * h, .72f, 0, true); }
    for (vec4 q : {vec4{-152.9f, 662, -151.6f, 688}, {-129.9f, 700, -128.6f, 716}, {-136.6f, 742, -133.9f, 744.4f}, {-153.5f, 828, -150.6f, 831.5f}, {-126.4f, 814, -124.2f, 822}, {-147, 866, -143, 868.2f}}) addPatch(q.x, q.y, q.z, q.w, .80f, .05f, true);
}
// ---- Riverside Drive from 122nd Street to the head of the viaduct, read off the same aerial. The painted buffers north of 700 come with cook_north.py ----
void driveHead() {
    auto run = [&](const std::vector<vec2>& p, float wd, float wear, float on = 0, float off = 0, float tone = WHITE) { for (size_t k = 0; k + 1 < p.size(); k++) line(p[k], p[k + 1], wd, tone, wear, on, off); };
    auto dash = [&](const std::vector<vec2>& p) { for (size_t k = 0; k < p.size(); k++) { const vec2 d = normalize(k + 1 < p.size() ? p[k + 1] - p[k] : p[k] - p[k - 1]); line(p[k] - d * 1.52f, p[k] + d * 1.52f, .11f, WHITE, .16f + .2f * lot(p[k].x, p[k].y)); } };
    const std::vector<vec2> W{{-327.0f, 384}, {-327.0f, 480}, {-327.4f, 505}, {-328.4f, 512.5f}}, W2{{-329.9f, 520}, {-332.5f, 530}, {-335.2f, 540}, {-338.0f, 550}, {-339.9f, 558}, {-340.7f, 566}, {-341.1f, 580}, {-341.6f, 605}, {-341.8f, 650}, {-342.0f, 670}, {-342.5f, 680}, {-344.1f, 689.3f}, {-346.4f, 700}, {-349.3f, 710.7f}, {-354.5f, 726.8f}, {-356.6f, 735.9f}, {-360.0f, 746.4f}, {-362.1f, 745.7f}};
    run(W, .11f, .16f); run(W2, .11f, .16f);      // along the parked cars on the park side
    std::vector<vec2> d; for (float y = 387; y < 505; y += 11.2f) d.push_back({-323.85f, y}); dash(d); dash({{-329.9f, 531.2f}, {-334.4f, 546.5f}, {-336.9f, 556.5f}, {-337.9f, 570}, {-338.0f, 582}, {-338.1f, 594.5f}, {-338.3f, 607}, {-338.5f, 621.5f}, {-338.6f, 632.5f}, {-338.8f, 644.5f}, {-338.7f, 657}, {-338.9f, 669}, {-339.5f, 680.5f}, {-341.4f, 691.6f}, {-343.7f, 700.9f}, {-346.6f, 712.6f}, {-349.5f, 723.6f}, {-352.3f, 734.4f}, {-355.5f, 745.3f}, {-358.6f, 756.2f}, {-362.5f, 767.7f}}); dash({{-385.6f, 803.2f}, {-393.1f, 812.5f}, {-399.4f, 822.7f}, {-404.7f, 833}, {-408.3f, 843.2f}, {-410.5f, 853.6f}});
    // the park's side of 122nd Street: a bus stop marked by short dashes on either end of the parking lane, a pointed buffer before the island
    run({{-320.6f, 391}, {-320.6f, 422.8f}}, .15f, .14f, .75f, .95f); run({{-317.9f, 422.8f}, {-320.6f, 422.8f}, {-320.6f, 466.8f}, {-317.9f, 466.8f}}, .13f, .14f); run({{-320.6f, 466.8f}, {-320.6f, 491.5f}}, .15f, .14f, .75f, .95f);
    run({{-320.68f, 491}, {-320.78f, 496.5f}, {-321.2f, 501.5f}, {-322.05f, 513}, {-323.1f, 519}, {-326.7f, 536.5f}}, .15f, .12f); run({{-320.52f, 491}, {-320.66f, 496.5f}, {-320.25f, 501.5f}, {-319.5f, 513}, {-318.9f, 518}}, .15f, .12f); for (float s = 501.9f; s < 513; s += 2.85f) { const float k = (s - 491.5f) / 21.5f, l = -320.6f - 1.45f * k, r = -320.6f + 1.1f * k, m = (l + r) / 2; line({l, s + .55f}, {m, s}, .24f, WHITE, .14f); line({m, s}, {r, s + .55f}, .24f, WHITE, .14f); }
    line({-328.1f, 509.4f}, {-322.3f, 509.4f}, .6f, WHITE, .13f); line({-319.7f, 509.4f}, {-317.0f, 509.4f}, .6f, WHITE, .13f); line({-330.0f, 519.1f}, {-325.1f, 519.9f}, .3f, WHITE, .2f); slant({-318.9f, 515.9f}, {-316.4f, 515.9f}, {.02f, 1}, 2.2f, .12f);
    line({-321.35f, 543.8f}, {-320.75f, 538.6f}, .5f, WHITE, .14f); for (float e : {-.14f, .14f}) { run({{-323.5f, 537.7f + e}, {-319.2f, 539.3f + e}, {-316.2f, 541.5f + e}}, .10f, .16f, 0, 0, YELLOW); run({{-318.55f + e, 520}, {-317.6f + e, 529}, {-316.2f + e, 538.5f}}, .10f, .16f, 0, 0, YELLOW); }
    // parked cars on the east side stand behind a hatched strip
    run({{-328.4f, 546.7f}, {-331.0f, 546.5f}, {-332.2f, 551}, {-334.2f, 562}, {-334.7f, 580}, {-335.0f, 605}, {-335.3f, 625}, {-335.6f, 650}, {-335.9f, 670}, {-336.4f, 682}, {-338.2f, 693}, {-340.0f, 700.6f}}, .13f, .14f); run({{-334.0f, 564}, {-333.8f, 585}, {-333.5f, 600}, {-333.2f, 612}, {-332.6f, 622}, {-332.3f, 632}, {-332.4f, 648.6f}, {-333.3f, 663}, {-334.1f, 670.7f}, {-335.0f, 679.3f}, {-336.4f, 689.3f}, {-338.4f, 699.8f}}, .11f, .2f);
    for (vec3 q : {vec3{582, -334.7f, .9f}, {591.5f, -334.85f, 1.2f}, {601.5f, -335.0f, 1.5f}, {611, -335.1f, 1.8f}, {620.8f, -335.2f, 2.5f}, {630, -335.4f, 3.1f}, {639.5f, -335.5f, 3.2f}, {648.5f, -335.6f, 3.2f}, {657.5f, -335.7f, 2.8f}, {666.3f, -335.85f, 2.4f}, {674.8f, -336.1f, 1.7f}, {683.4f, -336.6f, 1.3f}, {692.5f, -338.1f, 1.3f}}) line({q.y, q.x}, {q.y + q.z, q.x - q.z * .82f}, .22f, WHITE, .16f);
    // the junction before the viaduct
    run({{-372.5f, 781.7f}, {-368.7f, 774}, {-363.6f, 761.4f}, {-360.5f, 752.3f}}, .15f, .14f, .8f, 1.0f); run({{-367.7f, 786.5f}, {-361.0f, 773}, {-358.0f, 765.4f}}, .15f, .14f, .8f, 1.0f); line({-358.0f, 765.3f}, {-353.4f, 766.8f}, .13f, WHITE, .14f); line({-370.1f, 784}, {-366.8f, 778.3f}, .15f, WHITE, .1f); line({-379.2f, 795.5f}, {-377.5f, 793.2f}, .13f, WHITE, .14f);
    line({-375.3f, 779.2f}, {-365.2f, 789.8f}, .6f, WHITE, .12f); slant({-381.0f, 785.7f}, {-371.0f, 795.8f}, normalize(vec2{.52f, -.85f}), 2.2f, .12f);
    line({-438.2f, 795.2f}, {-432.0f, 792.0f}, .6f, WHITE, .13f); line({-426.7f, 789.0f}, {-422.8f, 786.3f}, .6f, WHITE, .12f); slant({-441.7f, 787.0f}, {-435.6f, 784.8f}, normalize(vec2{.46f, .89f}), 2.0f, .16f); slant({-431.5f, 782.0f}, {-428.2f, 779.9f}, normalize(vec2{.57f, .82f}), 2.0f, .12f);
    run({{-418.5f, 857}, {-419.1f, 851.4f}, {-421.6f, 835}, {-423.6f, 824}, {-427.1f, 812.3f}}, .13f, .18f); run({{-427.1f, 812.3f}, {-432.2f, 800}, {-435.3f, 793.7f}, {-437.0f, 789}}, .13f, .2f, .75f, 1.1f); run({{-445.5f, 778.8f}, {-441.8f, 777}, {-440.3f, 781}}, .13f, .15f);
}
// ---- how the asphalt of the Drive and of upper Claremont Avenue has aged (street pictures of March to May 2024): south of 123rd Street one coat laid in one go, dark and nearly whole;
// north of it an older strip along the middle, parted from the newer one by a broken seam and full of cracks; oil where cars stand, cuts of the gas and water men ----
void blot(vec2 c, float r, float tone) { for (int k = 0; k < 2; k++) { const float q = r * (k ? .62f : 1), a = lot(c.x, c.y + k) * 3.1f; put({c, {std::sin(a), std::cos(a)}, q * .8f, q * 1.1f, PATCH, 0, {std::sqrt(tone), 0, .20f * q + .05f, 0}, {}, 0}); } }
void oily(vec2 a, vec2 b, float side) {      // a row of standing cars from a to b: a drip under most engines, a long stain where one has leaked for years
    const vec2 d = normalize(b - a), r{d.y, -d.x}; const float L = length(b - a); for (float s = 2; s < L; s += 5.7f) { const vec2 p = a + d * (s + 1.2f * lot(a.x + s, 3)); const float h = lot(p.x, p.y), g = lot(p.y, p.x); if (!road.on(p) || h < .28f) continue; blot(p + r * (side * (g - .5f) * .5f), .16f + .34f * h * h, .84f - .30f * g); if (h > .72f) blot(p + d * (.8f + g) + r * (.2f * g), .10f + .12f * g, .70f); }
}
void aged() {
    addPatch(-333.5f, 383.4f, -313.8f, 519.5f, .84f, .02f);      // the newer coat
    for (float y = 389; y < 512; y += 11.5f) { const float h = lot(y, 2), g = lot(y, 6); if (h < .35f) continue; const float x0 = -327.5f + 5 * g; addCrack({x0, y}, {x0 + 3.4f + 3 * h, y + .9f * (g - .5f)}, .28f, .007f + .006f * h, h > .8f); }
    addPatch(-325.6f, 431.2f, -324.2f, 434.0f, .78f, .025f); addPatch(-321.4f, 463.5f, -316.9f, 464.5f, .80f, .03f, false, .02f); addPatch(-329.6f, 402.2f, -328.2f, 404.6f, 1.16f, .02f);
    oily({-329.4f, 386}, {-329.6f, 505}, 1); oily({-318.7f, 424}, {-318.7f, 466}, 1);
    const std::vector<vec2> mid{{-333.9f, 546}, {-336.2f, 556}, {-337.3f, 568}, {-337.5f, 582}, {-337.7f, 597}, {-337.9f, 612}, {-338.0f, 628}, {-338.2f, 644}, {-338.2f, 659}, {-338.6f, 673}, {-339.9f, 684}, {-342.0f, 695}, {-344.8f, 707}, {-347.9f, 719}, {-351.3f, 731}, {-354.9f, 743}};
    for (size_t k = 0; k + 1 < mid.size(); k++) { const vec2 a = mid[k], b = mid[k + 1], d = normalize(b - a), l{-d.y, d.x}, c = (a + b) * .5f; const float L = length(b - a), h = lot(c.x, c.y), g = lot(c.y, c.x); const float wd = 1.45f + .5f * h;
        put({c + l * wd, d, wd, L / 2 + .3f, PATCH, 0, {.80f + .10f * g, 0, .10f, 0}, {}, 0}); addCrack(a - d * .4f, b + d * .4f, .10f, .030f, true); addCrack(a + l * .1f, b + l * .25f, .24f, .013f);
        for (int j = 0; j < 3; j++) { const float s = L * (.18f + .3f * j), e = lot(c.x + j * 7, c.y); addCrack(a + d * s, a + d * (s + 1.2f + 2 * e) + l * (1.6f + 1.3f * e), .35f, .008f + .008f * e); } }
    for (vec4 q : {vec4{-341.0f, 588.5f, -334.9f, 589.5f}, {-336.6f, 616, -335.4f, 621.5f}, {-341.3f, 652, -339.3f, 654.4f}, {-334.6f, 668.5f, -333.2f, 671.6f}}) { const float t = lot(q.x, q.y); addPatch(q.x, q.y, q.z, q.w, t < .4f ? 1.18f : .74f + .1f * t, .035f, false, .02f * (t - .5f)); }
    oily({-343.0f, 562}, {-343.3f, 672}, 1); oily({-331.5f, 566}, {-331.0f, 660}, -1); oily({-331.6f, 662}, {-335.6f, 694}, -1); oily({-343.6f, 676}, {-354, 716}, 1);
    // Claremont Avenue, 122nd Street to Tiemann Place: two rows of standing cars, a long cut for a main, squares over the services
    addPatch(-238.6f, 532, -237.5f, 611, .80f, .03f); addPatch(-235.4f, 641, -234.2f, 742, .84f, .03f, false, .001f); for (float y : {548.f, 573.f, 604.f, 648.f, 671.f, 697.f, 713.f, 739.f, 771.f}) { const float h = lot(y, 4), x = h < .5f ? -238.4f : -234.2f; addPatch(x - (h < .5f ? 3.0f : 0), y, x + (h < .5f ? 0 : 3.0f), y + .8f + .5f * h, .76f + .5f * lot(y, 8), .03f); }
    for (float y = 528; y < 800; y += 13.f) { const float h = lot(y, 12), g = lot(y, 16); addCrack({-240.6f + 2 * g, y}, {-235.5f + 3 * h, y + 1.4f * (g - .5f)}, .30f, .008f + .010f * h, h > .6f); }
    oily({-241.2f, 520}, {-241.2f, 800}, 1); oily({-231.9f, 520}, {-231.9f, 800}, -1);
}
// ---- covers, drains and repairs ----------------------------------------------------------------------------------------
void inTheRoad(World& w) {
    // Amsterdam Avenue and 116th Street, placed from the film (1040, 1042); drain by the gate on Broadway (16, 2184)
    addCover(137.7f, -99.2f, .42f, 1, .62f, 1.75f); addCover(142.6f, -98.5f, .36f, 0); addCover(142.7f, -104.2f, .40f, 2); addCover(140.4f, -108.8f, .38f, 0); addCover(146.2f, -109, .36f, 1); addCover(137.4f, -104.5f, .40f, 0); addDrain(-125.9f, -89.4f, .275f, .31f);      // the two under the yellow paint of 2026 (flag 137): it runs over their collars up to the iron
    addCrack({-133.9f, -111.2f}, {-132.6f, -112.9f}, .10f, .012f); addCrack({-130.0f, -117.7f}, {-128.6f, -119.7f}, .15f, .015f); addPatch(-127.72f, -114.40f, -125.6f, -114.14f, .97f, 0, true, .04f); addCrack({-128.3f, -112.2f}, {-127.7f, -114.9f}, .10f, .012f); addCrack({-134.2f, -99.2f}, {-128.6f, -96.3f}, .35f, .014f); addCrack({-133.1f, -96.4f}, {-131.f, -101.5f}, .30f, .012f); addCrack({-129.6f, -92.4f}, {-127.9f, -91.6f}, .08f, .008f);
    addPatch(132.9f, -463.3f, 138.6f, -457.2f, .96f);
    put({{136.52f, 21.4f}, normalize(vec2{.00242f, 1}), 2.02f, 108, PATCH, 0, {.40f, 0, .30f, 0}, {}, 0});      // a trench down the northbound lane, filled with new asphalt whose edges run ragged (September, 740 and 804 s)
    // elsewhere by lot: along the middle of each street, one every thirty metres or so; every third in a collar of newer paving
    for (auto& r : roads(w)) { if (r.cls == "service" || r.cls == "footway" || r.cls == "motorway" || r.cls == "motorway_link") continue; float run = 9; for (size_t k = 0; k + 1 < r.p.size(); k++) { vec2 a = r.p[k], d = r.p[k + 1] - a; float L = length(d); d = normalize(d); while (run < L) { vec2 p = a + d * run; float h = lot(p.x, p.y), h2 = lot(p.y + 3, p.x), h3 = lot(p.x * 1.7f, p.y + 8); run += 17 + 26 * h; p = p + vec2{-d.y, d.x} * ((h2 - .5f) * 5.2f); if (std::fabs(p.x) > 410 || p.y < -640 || p.y > 975 || (p.x < -300 && p.y > 640) || (p.x > -162 && p.x < -120 && p.y > -284 && p.y < 396) || (p.x > 121 && p.x < 149 && p.y > -122 && p.y < -86) || !road.on(p) || !road.on(p + d) || !road.on(p - d)) continue; addCover(p.x, p.y, h3 < .22f ? .50f : .34f + .07f * h2, int(h * 2.999f), h3 > .68f ? (h2 < .6f ? -.60f : .60f) : 0, h2 < .5f ? .72f : 1.22f); } run -= L; } }
}
// Below 108th Street, seen from there only: crossings at 107th and 106th Street and lane lines, placed after the kerbs of the survey, not after a photograph
void southward(World& w) {
    static const Fit F[] = {{-130, -821.2f, 1, 0, 1.9f, .88f, 0, 26, .1f, 9107001}, {-122, -838.6f, 1, 0, 1.9f, .88f, .2f, 34, .1f, 9107002}, {-159, -829.8f, 0, 1, 1.9f, .86f, 0, 5, .1f, 9107003}, {-105.5f, -829.6f, 0, 1, 1.9f, .86f, 0, 5, .1f, 9107004}, {131, -821.2f, 1, 0, 1.9f, .9f, 0, 10, .1f, 9107005}, {131, -838.4f, 1, 0, 1.9f, .9f, .3f, 10, .1f, 9107006}, {119.4f, -829.2f, 0, 1, 1.9f, .86f, 0, 5, .1f, 9107007}, {144, -829.2f, 0, 1, 1.9f, .86f, 0, 5, .1f, 9107008}, {405.8f, -821.4f, 1, 0, 1.9f, .9f, 0, 9, .1f, 9107009}, {405.8f, -838, 1, 0, 1.9f, .9f, .3f, 9, .1f, 9107010}, {-108, -902.4f, 1, 0, 2, .88f, 0, 48, .1f, 9106001}, {131, -902.4f, 1, 0, 2, .9f, 0, 10, .1f, 9106002}, {405.8f, -902.4f, 1, 0, 2, .9f, 0, 9, .1f, 9106003}};
    for (auto& f : F) crossing(f);
    for (vec2 y : {vec2{-817, -762}, vec2{-898, -843}}) { for (float x : {128.6f, 131.7f, 134.8f}) line({x, y.x}, {x, y.y}, .11f, WHITE, .2f, 2.9f, 6.4f, .3f); for (float x : {402.6f, 405.8f, 409.f}) line({x, y.x}, {x, y.y}, .11f, WHITE, .2f, 2.9f, 6.4f, .3f); }
    for (auto& r : roads(w)) if (r.name == "Broadway" || r.name == "West End Avenue") for (size_t i = 0; i + 1 < r.p.size(); i++) { vec2 a = r.p[i], b = r.p[i + 1]; if (std::max(a.y, b.y) > -759 || std::min(a.y, b.y) < -940 || length(b - a) < 4) continue; const vec2 d = normalize(b - a), n{d.y, -d.x}; for (float u = 3; u < length(b - a) - 3; u += 9.5f) { const vec2 c = a + d * u; bool gap = false; for (float y : {-829.8f, -915.f}) gap |= std::fabs(c.y - y) < (y < -900 ? 16 : 13); if (gap) continue; for (float s : {-1.6f, 1.6f}) if (road.on(c + n * (s * 2.1f))) line(c + n * s, c + n * s + d * 2.9f, .11f, WHITE, .2f); } }
}
bool made = false;
void make(World& w) {
    if (made) return; made = true; road.init(w); for (auto& f : FITS) crossing(f); amsterdam(); broadway(); southward(w); viaduct(); driveHead(); aged(); acrossTown(); inTheRoad(w);
    if (const char* f = getenv("MARKDUMP")) if (FILE* o = fopen(f, "w")) { for (auto& m : marks) { fprintf(o, "%d %.3f %.3f %.5f %.5f %.3f %.3f %g %g %g %g %g %g %g %g\n", m.kind, m.o.x, m.o.y, m.d.x, m.d.y, m.hu, m.hv, m.a.x, m.a.y, m.a.z, m.a.w, m.b.x, m.b.y, m.b.z, m.b.w); if (m.kind == SIGN) for (int k = 0; k < int(m.a.y) * 2; k++) { vec4 e = extra[size_t(m.a.x) + size_t(k)]; fprintf(o, "S %g %g %g %g\n", e.x, e.y, e.z, e.w); } } fclose(o); }
}
}  // namespace
void addPatch(float x0, float y0, float x1, float y1, float tone, float seam, bool over, float yaw) { put({{(x0 + x1) / 2, (y0 + y1) / 2}, {-std::sin(yaw), std::cos(yaw)}, (x1 - x0) / 2, (y1 - y0) / 2, PATCH, 0, {tone, seam, .02f, over ? 1.f : 0.f}, {}, over ? 2 : 0}); }
void addCover(float x, float y, float r, int pattern, float collar, float tone) { float a = lot(x, y) * 6.28f, h = std::max(r, std::fabs(collar)); if (collar < 0) a = 0; put({{x, y}, {std::sin(a), std::cos(a)}, h, h, COVER, 0, {r, float(pattern), collar, tone}, {}, 3}); }
void addStripe(vec2 a, vec2 b, float half, float wear, float tone) { put({(a + b) * .5f, normalize(b - a), half, length(b - a) / 2, BOX, 0, {}, {wear, 0, tone, 0}, 1}); }
void addCrack(vec2 a, vec2 b, float stray, float width, bool tar) { put({(a + b) * .5f, normalize(b - a), std::max(stray, .05f), length(b - a) / 2, CRACK, 0, {width, tar ? 1.f : 0.f, 0, 0}, {}, 0}); }
void addDrain(float x, float y, float hx, float hy) { put({{x, y}, {0, 1}, hx, hy, DRAIN, 0, {.075f, 0, 0, 0}, {}, 4}); }
void keepsMarkings(kept::File& f) { f(marks, extra, runs, made); }
void zebras(World& w, const std::function<void(vec2, vec2, float, float)>& f) { make(w); for (auto& r : runs) f(r.o, r.a, r.hu, r.hv); }
void angledBays(const std::function<void(vec2, vec2)>& f) { for (auto& l : LOTS) for (float x = l.x0; x < l.x1 - 2; x += 2.9f) if (l.bay(x) && l.bay(x + 2.9f)) f({x + 1.45f, l.y0}, normalize(vec2{LEAN, 1})); }
void zebraGround(World& w) {
    auto it = w.ground.find("paint"); if (it == w.ground.end()) return; std::vector<SurfTri> keep; auto& out = w.ground["road"];
    for (auto& t : it->second) { vec2 c{(t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3}; bool bar = false; for (auto& f : FITS) { vec2 q = c - vec2{f.x, f.y}, a = normalize(vec2{f.dx, f.dy}); bar |= std::fabs(dot(q, a)) < f.s + 3 && std::fabs(cross(a, q)) < f.half + 1.1f; } (bar ? out : keep).push_back(t); } it->second.swap(keep);
}
// The table the shader reads: squares of 2 m with the numbers of up to eight marks that reach into them, then the marks, then bars and strokes
void markTable(World& w, MarkTable& t) {
    make(w); std::vector<Mark> M = marks; /* a copy: a start with the kept world does not come here */ if (!getenv("PLAINWALKS")) walkMarks(w, [&](vec2 o, vec2 d, float hu, float hv, int kind, vec4 a, vec4 b, int layer) { M.push_back({o, d, hu, hv, kind, std::floor(lot(o.x, o.y) * 400), a, b, layer + 100 /* after all of the road: a square holds eight, and gum at the kerb must not put out a crossing */}); }); std::stable_sort(M.begin(), M.end(), [](const Mark& a, const Mark& b) { return a.layer < b.layer; }); if (M.size() > 65535) { fprintf(stderr, "markings: %zu are too many, the last are left out\n", M.size()); M.resize(65535); } /* the squares name them with 16 bits */ t.x0 = -564; t.y0 = -940; t.gw = 520; t.gh = 960; t.w = t.gw; int n = int(M.size()), texels = n * 4 + int(extra.size()); t.h = t.gh + (texels + t.w - 1) / t.w; t.px.assign(size_t(t.w) * t.h * 4, 0); std::vector<uint8_t> used(size_t(t.gw) * t.gh, 0); int full = 0; auto* id = reinterpret_cast<uint16_t*>(t.px.data());
    auto put4 = [&](int at, vec4 v) { memcpy(&t.px[(size_t(t.gh) * t.w + size_t(at)) * 4], &v, 16); }; 
    for (int k = 0; k < n; k++) {
        Mark m = M[size_t(k)]; if (m.kind == ZEBRA) m.a.z += n * 4; if (m.kind == SIGN) m.a.x += n * 4; put4(k * 4, {m.o.x, m.o.y, m.d.x, m.d.y}); put4(k * 4 + 1, {m.hu, m.hv, float(m.kind), m.seed}); put4(k * 4 + 2, m.a); put4(k * 4 + 3, m.b);
        float hv = m.hv + (m.kind == BOX && m.a.x == 0 ? std::fabs(m.a.w) * m.hu : 0), hu = m.hu + (m.kind == BOX && m.a.x == 0 ? std::max(std::fabs(m.a.y), std::fabs(m.a.z)) * m.hv : 0), grow = m.kind == BOX ? .3f : .8f, /* a line needs little room beyond its edge; with more, crowded squares lost whole lines */ ex = std::fabs(m.d.y) * hu + std::fabs(m.d.x) * hv + grow, ey = std::fabs(m.d.x) * hu + std::fabs(m.d.y) * hv + grow;
        if (m.kind == COVER) { bool room = true; for (int j = std::max(0, int((m.o.y - ey - t.y0) / 2)); j <= std::min(t.gh - 1, int((m.o.y + ey - t.y0) / 2)); j++) for (int i = std::max(0, int((m.o.x - ex - t.x0) / 2)); i <= std::min(t.gw - 1, int((m.o.x + ex - t.x0) / 2)); i++) room &= used[size_t(j) * t.gw + i] < 8; if (!room) continue; }      // whole or not at all
        for (int j = std::max(0, int((m.o.y - ey - t.y0) / 2)); j <= std::min(t.gh - 1, int((m.o.y + ey - t.y0) / 2)); j++) for (int i = std::max(0, int((m.o.x - ex - t.x0) / 2)); i <= std::min(t.gw - 1, int((m.o.x + ex - t.x0) / 2)); i++) {
            vec2 c = vec2{t.x0 + i * 2 + 1.f, t.y0 + j * 2 + 1.f} - m.o; float r = std::fabs(m.d.x) + std::fabs(m.d.y); if (std::fabs(dot(c, vec2{m.d.y, -m.d.x})) > hu + r + grow || std::fabs(dot(c, m.d)) > hv + r + grow) continue; size_t q = size_t(j) * t.gw + i; if (used[q] == 8) { full++; static const bool say = getenv("MARKFULL"); if (say) { fprintf(stderr, "cell %.0f %.0f full, mark kind %d layer %d at %.1f %.1f; in it:", m.o.x + c.x, m.o.y + c.y, int(m.kind), m.layer, m.o.x, m.o.y); for (int e = 0; e < 8; e++) { const Mark& o = M[id[q * 8 + e] - 1]; fprintf(stderr, " %d(%.1f %.1f)", int(o.kind), o.o.x, o.o.y); } fprintf(stderr, "\n"); } continue; } id[q * 8 + used[q]++] = uint16_t(k + 1); }
    }
    for (size_t k = 0; k < extra.size(); k++) put4(n * 4 + int(k), extra[k]); fprintf(stderr, "markings: %d marks, %zu crossings, %d x %d table (%.1f MB), %d entries left out\n", n, runs.size(), t.w, t.h, t.px.size() * 4 / 1e6, full);
}
