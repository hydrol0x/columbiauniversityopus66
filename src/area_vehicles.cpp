// Everything on wheels in the streets: parked rows along the surveyed kerbs, traffic in its lanes, and the vehicles the walking tour shows on Broadway and Amsterdam Avenue.
// Models: tools/blender/street_cars.py. How they are painted, dirtied, lit and seen into: shaders/car.glsl (vertex tilt: gbuffer.vert). VEHDUMP=file writes a list of all of them.
#include "markings.h"
#include "campus.h"
#include "roads.h"
#include <unordered_map>
float broadwayKerb(bool east, float y); bool onBroadway(float x, float y);      // area_broadway.cpp
enum { LIGHTS = 1, BRAKE = 2, DUSK = 4 /* only in the evening */, NOON = 8 /* only by day */ };      // switches of one vehicle, read by the shaders
namespace {
struct Kind { const char* n; float hl, hw; }; enum { SEDAN, SUV, HATCH, CAB, VAN, SHUTTLE, BUS, SUVL, TRUCK, FOOD, KITCHEN, KINDS };
const Kind K[KINDS] = {{"car_sedan", 2.45f, .93f}, {"car_suv", 2.32f, .93f}, {"car_hatch", 2.15f, .90f}, {"car_taxi", 2.32f, .93f}, {"van_delivery", 2.95f, 1.03f}, {"van_shuttle", 3.0f, 1.03f}, {"bus_mta", 6.15f, 1.29f}, {"car_suvl", 2.65f, 1.02f}, {"truck_box", 3.75f, 1.15f}, {"food_truck", 3.45f, 1.12f}, {"truck_kitchen", 3.75f, 1.15f}};
const Tint WHITE{232, 233, 234}, BLACK{17, 18, 20}, GREY{88, 92, 97}, DARK{46, 49, 53}, SILVER{168, 171, 175}, YELLOW{232, 154, 10}, GREEN{118, 182, 58}, BLUE{26, 42, 84}, NAVY{15, 21, 38}, RED{118, 16, 18}, TAUPE{146, 136, 120};
struct Spot { vec2 p, d; float hl; }; World* W; std::vector<Spot> taken; FILE* dump; int parked, moving;
std::vector<vec2> hyd, stops, sig; RoadMask M; std::vector<uint8_t> bars;      // cells painted as crossings
Tint paintOf(Rng& g) { int k = g.i(100); return k < 25 ? BLACK : k < 47 ? WHITE : k < 60 ? GREY : k < 68 ? DARK : k < 79 ? SILVER : k < 86 ? BLUE : k < 89 ? NAVY : k < 94 ? RED : k < 97 ? TAUPE : Tint{38, 58, 50}; }
int fallback(int k) { return W->proto(K[k].n) >= 0 ? k : k == SUVL ? SUV : k == KITCHEN ? FOOD : VAN; }
bool freeAt(vec2 p, vec2 d, float hl, float gap = .45f) { for (auto& t : taken) { if (std::fabs(t.p.x - p.x) > 16 || std::fabs(t.p.y - p.y) > 16) continue; for (float a = -1; a < 1.1f; a += .5f) for (float b = -1; b < 1.1f; b += .5f) { vec2 q = p + d * (a * (hl - .9f)) - (t.p + t.d * (b * (t.hl - .9f))); float al = std::fabs(dot(q, t.d)), ac = std::fabs(cross(q, t.d)); if (al < 1.8f + gap && ac < 2.0f) return false; } } return true; }
// d: where the vehicle heads. The body follows the slope of the street: the vertex shader shears it by the two gradients stored in place of the size of a kit part
void set(int k, vec2 p, vec2 d, Tint t, int sw = 0) {
    if (underLine(p.x, p.y)) return;
    k = fallback(k); d = normalize(d); float yaw = std::atan2(d.y, d.x) + PI / 2; vec2 l{-d.y, d.x}; float a = K[k].hl * .58f; auto z = [&](vec2 q) { return W->streetZ(q.x, q.y); }; float zf = z(p + d * a), zb = z(p - d * a), zl = z(p + l * .72f), zr = z(p - l * .72f);
    float sy = clampf((zb - zf) / (2 * a), -.14f, .14f), sx = clampf((zl - zr) / 1.44f, -.08f, .08f); W->put(K[k].n, {p.x, p.y, (zf + zb) * .5f}, yaw, sx, sy, t, 1, -1, sw); taken.push_back({p, d, K[k].hl}); if ((sw & LIGHTS) && !(sw & NOON) && std::fabs(p.x) < 420 && std::fabs(p.y) < 460) { vec2 q = p + d * (K[k].hl + 2.6f); W->lights.push_back({{q.x, q.y, z(q) + .9f}, 7.5f, {1.f, .95f, .86f}, 140, sw & DUSK ? .0135f : 0.f}); }      // the pool in front of the headlamps
    if (dump) fprintf(dump, "%s %.2f %.2f %.4f %d\n", K[k].n, p.x, p.y, yaw, sw);
}
// ---- kerbs ------------------------------------------------------------------------------
struct Kerbs {
    std::unordered_map<int, std::vector<int>> g; static int key(int i, int j) { return (i + 4096) * 8192 + j + 4096; } vec2 at(int k) const { vec3 q = W->curbFaces[size_t(k)]; return {q.x, q.y}; }
    void init() { for (int k = 0; k + 3 < int(W->curbFaces.size()); k += 4) { vec2 a = at(k), b = at(k + 1); for (int i = int(std::floor(std::min(a.x, b.x) / 4)); i <= int(std::floor(std::max(a.x, b.x) / 4)); i++) for (int j = int(std::floor(std::min(a.y, b.y) / 4)); j <= int(std::floor(std::max(a.y, b.y) / 4)); j++) g[key(i, j)].push_back(k); } }
    float hit(vec2 c, vec2 n, float far = 17) const { float best = 1e9f; int last = -1; for (float t = 0; t < far && t < best + 1; t += .5f) { int q = key(int(std::floor((c.x + n.x * t) / 4)), int(std::floor((c.y + n.y * t) / 4))); if (q == last) continue; last = q; auto it = g.find(q); if (it == g.end()) continue; for (int k : it->second) { vec2 a = at(k), e = at(k + 1) - a; float D = cross(n, e); if (std::fabs(D) < 1e-6f) continue; float s = cross(a - c, e) / D, u = cross(a - c, n) / D; if (s > .3f && u >= -.01f && u <= 1.01f) best = std::min(best, s); } } return best; }
};
Kerbs kerbs;
void init() {
    M.init(*W); kerbs.init(); bars.assign(M.b.size(), 0); zebras(*W, [](vec2 o, vec2 a, float hu, float hv) { for (float u = -hu; u <= hu; u += .25f) for (float v = -hv; v <= hv; v += .25f) { vec2 q = o + a * u + vec2{-a.y, a.x} * v; int i = int((q.x - M.x0) / M.st), j = int((q.y - M.y0) / M.st); if (i >= 0 && j >= 0 && i < M.w && j < M.h) bars[size_t(j) * M.w + i] = 1; } });
    auto& S = W->feat["street"]; for (size_t k = 0; k < S.size(); k++) { vec2 q{S[k][1].f(), S[k][2].f()}; const std::string& s = S[k][0].s; if (s == "hydrant") hyd.push_back(q); if (s == "busstop") stops.push_back(q); if (s == "signal") sig.push_back(q); }
}
bool onCrossing(vec2 p, vec2 d, float hl, float hw) { int n = 0; vec2 l{-d.y, d.x}; for (float a = -hl - .8f; a <= hl + .8f; a += .5f) for (float b = -hw; b <= hw; b += .45f) { vec2 q = p + d * a + l * b; int i = int((q.x - M.x0) / M.st), j = int((q.y - M.y0) / M.st); if (i >= 0 && j >= 0 && i < M.w && j < M.h) n += bars[size_t(j) * M.w + i]; } return n > 9; }
bool mayPark(vec2 p, vec2 d, float hl) {
    for (auto q : hyd) { vec2 e = q - p; if (std::fabs(cross(e, d)) < 5 && std::fabs(dot(e, d)) < hl + 3.3f) return false; } for (auto q : stops) { vec2 e = p - q; float a = dot(e, d); if (std::fabs(cross(e, d)) < 6 && a > -24 && a < 6) return false; }
    for (auto q : sig) if (length(q - p) < 11 + hl) return false;
    return true;
}
int parkKind(Rng& g) { int k = g.i(1000); return k < 420 ? SUV : k < 690 ? SEDAN : k < 800 ? HATCH : k < 890 ? SUVL : k < 925 ? CAB : k < 970 ? VAN : k < 992 ? TRUCK : SHUTTLE; }
Tint tintOf(int k, Rng& g) { return k == CAB ? (g.f() < .7f ? YELLOW : GREEN) : k == VAN ? (g.f() < .8f ? WHITE : g.f() < .5f ? DARK : SILVER) : k == TRUCK || k == SHUTTLE ? WHITE : k == SUVL ? (g.f() < .72f ? BLACK : g.f() < .5f ? WHITE : GREY) : paintOf(g); }
float gapOf(Rng& g) { return g.f() < .13f ? g.range(3.f, 9.f) : .55f + g.f() * g.f() * 1.5f; }      // a space just left, or as little as the driver dared
struct Way { const std::vector<vec2>& p; std::vector<float> s{0}; explicit Way(const std::vector<vec2>& q) : p(q) { for (size_t k = 0; k + 1 < p.size(); k++) s.push_back(s.back() + length(p[k + 1] - p[k])); } void at(float u, vec2& c, vec2& d) const { size_t k = 0; while (k + 2 < p.size() && s[k + 1] < u) k++; d = normalize(p[k + 1] - p[k]); c = p[k] + d * (u - s[k]); } };
bool ours(vec2 p) { if (p.x > 118 && p.x < 147 && ((p.y > -14 && p.y < 53) || (p.y > -96 && p.y < -72))) return false;      // Amsterdam below the plaza is laid out by hand
    if (p.y > 216 && p.y < 227 && p.x > -122 && p.x < 276 && std::fabs(p.x - 133) > 14) return false;      // 120th Street, north side: angledRow()
    return !((std::fabs(p.y + 104.7f) < 12 && std::fabs(p.x) < 165) || onBroadway(p.x, p.y)); }
void angledRow() {      // cars backed into the bays, their noses to the street
    Rng g(1206); angledBays([&](vec2 foot, vec2 in) { int k = parkKind(g); if (k == TRUCK || k == SHUTTLE || k == VAN) k = SUV; k = fallback(k); Tint t = tintOf(k, g); float lot = g.f(), e = g.gauss(), back = g.range(.15f, .5f); if (lot > (foot.x > 150 ? .92f : .70f)) return;
        float h = kerbs.hit(foot + in * .3f, in); if (h > 9 || h < 5) return; vec2 p = foot + in * (.3f + h - K[k].hl - K[k].hw * .52f - back) + vec2{e * .07f, 0}; if (!mayPark(p, in, K[k].hl * .3f) || !freeAt(p, in * -1.f, K[k].hl)) return; set(k, p, in * -1.f + vec2{e * .014f, 0}, t); parked++; }); }
void row(const Rd& r, const Way& w, float side, Rng& g) {
    float end = w.s.back(); int k = parkKind(g); for (float u = g.range(2.f, 7.f); u < end - 2;) {
        float hl = K[fallback(k)].hl, hw = K[fallback(k)].hw, um = u + hl; vec2 c, d; w.at(um, c, d); u += 1.6f; if (um > end - 2 || std::fabs(c.x) > 880 || std::fabs(c.y) > 1150 || !M.on(c.x, c.y)) continue; vec2 n = vec2{d.y, -d.x} * side; float h = kerbs.hit(c, n), a = kerbs.hit(c - d * (hl + 1.1f), n), b = kerbs.hit(c + d * (hl + 1.1f), n); if (h > 16.5f || h < 3.9f || std::fabs(h - (a + b) * .5f) > .22f || std::fabs(a - b) > 1.3f) continue;
        vec2 t = normalize(d * (2 * hl + 2.2f) + n * (b - a)); bool med = false; for (float q : {2.f, 3.5f, 5.f, 6.5f}) { vec2 f = c + n * (h + q); med |= M.on(f.x, f.y); } if (med) continue;      // no parking along a median
        vec2 in = vec2{-t.y, t.x} * side, p = c + n * h + in * (hw + g.range(.12f, .34f)); if (p.x > 120 && p.x < 130 && p.y > -662 && p.y < -608) { if (p.y > -642.5f || p.y < -657) continue; p.x = 127.5f; } /* outside the green bicycle lane below 110th Street */ vec2 hd = r.oneway || side > 0 ? t : t * -1.f; if (!ours(p) || !mayPark(p, hd, hl) || onCrossing(p, hd, hl, hw) || !freeAt(p, hd, hl)) continue;
        float e = g.gauss() * .010f; set(k, p, hd + vec2{-hd.y, hd.x} * e, tintOf(k, g)); parked++; u += 2 * hl + gapOf(g) - 1.6f; k = parkKind(g);
    }
}
// where bicycle lanes and a yellow median are painted (area_markings.cpp) one lane is left in each direction: its middle
bool painted(vec2 p, vec2 d, float& at) {      // at 1e9: nobody drives that way
    if (std::fabs(p.x - 131) < 14 && p.y > -760 && p.y < -500 && std::fabs(d.y) > .8f && (p.y > -578 || p.y < -608)) {      // south of 111th Street two lanes turn into 110th; below that the avenue runs north only
        const bool other = int(std::floor(p.y / 13)) & 1; at = p.y > -578 ? (d.y > 0 ? 134.7f : other ? 126.95f : 130.f) : d.y < 0 ? 1e9f : p.y > -662 ? (other ? 133.2f : 136.4f) : other ? 130.3f : 133.4f; return true; }
    if (std::fabs(p.x - 134) < 12 && p.y > -500 && p.y < 535 && std::fabs(d.y) > .8f) { at = 128.12f + .00242f * p.y + (d.y < 0 ? 1.65f : 8.0f); return true; }
    if (std::fabs(p.y + 593) < 13 && std::fabs(d.x) > .8f) { bool mid = std::fabs(p.x) < 120, east = p.x > 140; at = d.x < 0 ? (mid ? -589.5f : east ? -591.7f : -590.7f) : mid ? -595.9f : east ? -596.6f : -594.0f; return true; }
    return false;
}
void lanes(const Rd& r, const Way& w, Rng& g) {
    bool big = r.cls == "primary" || r.cls == "secondary", busy = r.name.find("Amsterdam") != std::string::npos || r.name.find("Broadway") != std::string::npos; float mean = big ? 34 : r.cls == "tertiary" ? 70 : 150, end = w.s.back();
    for (int dir : {1, -1}) { if (dir < 0 && r.oneway) continue; for (int lane = 0; lane < 4; lane++) for (float u = g.range(3.f, mean); u < end - 4; u += 8 - mean * std::log(1 - g.f() * .98f)) {
        vec2 c, d; w.at(u, c, d); if (std::fabs(c.x) > 700 || std::fabs(c.y) > 900 || !M.on(c.x, c.y)) continue; d = d * float(dir); vec2 n{d.y, -d.x}; float hr = kerbs.hit(c, n), hl = kerbs.hit(c, n * -1.f); if (hr > 17 || hl > 17) continue; auto edge = [&](float h, float s) { vec2 f = c + n * (s * (h + 4)); return h - (M.on(f.x, f.y) ? .5f : 2.35f); };
        float lo = r.oneway ? -edge(hl, -1) : .15f, hi = edge(hr, 1), wd = hi - lo; int nl = std::max(1, int(wd / 2.95f)); if (wd < 2.3f || lane >= nl) continue; float x = lo + wd * (lane + .5f) / nl + g.gauss() * .10f; vec2 p = c + n * x; if (float at; painted(p, d, at)) { if (lane || (d.y < -.8f && p.x > 122 && p.x < 146 && p.y > -84 && p.y < 28)) continue; /* the lane under the bridge stays free: people walk there (tests/walks.txt) */ if (at > 1e8f) continue; (std::fabs(d.x) > .7f ? p.y : p.x) = at + g.gauss() * .10f; } int q = g.i(100), k = big && busy && lane == nl - 1 && q < 9 ? BUS : q < (big ? 22 : 9) ? CAB : q < 26 ? VAN : q < 30 && big ? TRUCK : q < 66 ? SUV : q < 74 ? SUVL : q < 95 ? SEDAN : HATCH; float L = K[k].hl, B = K[k].hw;
        bool ok = ours(p) && freeAt(p, d, L, 2.5f) && !onCrossing(p, d, L, B); for (float a : {-L, 0.f, L}) for (float b : {-B, B}) { vec2 f = p + d * a + n * b; ok = ok && M.on(f.x, f.y); } if (!ok) continue; set(k, p, d + n * (g.gauss() * .008f), k == BUS ? Tint{255, 255, 255} : tintOf(k, g), LIGHTS | (g.f() < .22f ? BRAKE : 0)); moving++; u += 2 * L; } }
}
// ---- Broadway from 114th to 122nd Street ---------------------------------------------------
void broadway() {
    const vec2 N{0, 1}, S{0, -1}; auto E = [&](int k, float y, Tint t, int sw = 0) { set(k, {broadwayKerb(true, y) - K[k].hw - .22f, y}, N, t, sw); }; auto V = [&](int k, float y, Tint t, int sw = 0) { set(k, {broadwayKerb(false, y) + K[k].hw + .22f, y}, S, t, sw); }; Rng g(1161);
    // 2212 to 2248 s: an old and a new SUV by the northern stair, three kitchens nose to tail as far as Lewisohn's north end, then an open kerb with one blue van before Earl Hall
    E(SUV, -57.2f, TAUPE); E(SUV, -50.9f, SILVER); E(KITCHEN, -39.4f, {255, 255, 255}); E(FOOD, -31.4f, {242, 172, 20}); E(FOOD, -23.9f, {44, 46, 52}); E(FOOD, 16.4f, {44, 126, 206}); E(SUV, -80.6f, SILVER, DUSK);
    // 2280 to 2346 s: minibus, hatchback at the stop line, dark sedan, and the one that has pulled in with its lights on; no one else between 118th and 116th Street that would hide the campus
    V(SHUTTLE, -4.7f, {240, 240, 240}); V(HATCH, 7.2f, {22, 36, 70}); V(SEDAN, 13.2f, {14, 18, 30}); V(SEDAN, 43.9f, {22, 28, 48}, LIGHTS);
    // traffic by day (10 to 16 s) and in the evening
    set(CAB, {-136.45f, -113.6f}, {-.10f, .995f}, YELLOW, LIGHTS | NOON); set(CAB, {-141.4f, -97.6f}, {-.94f, .34f}, YELLOW, LIGHTS | NOON); set(CAB, {-149.4f, -79.6f}, S, YELLOW, LIGHTS | NOON); E(SUV, -85.4f, {30, 32, 36}, LIGHTS | BRAKE | NOON);
    set(BUS, {-129.0f, -130.4f}, N, {255, 255, 255}, LIGHTS | DUSK); set(SUV, {-135.6f, -124.4f}, {-.33f, .94f}, SILVER, LIGHTS | DUSK); set(BUS, {-147.7f, -36.f}, S, {255, 255, 255}, LIGHTS | BRAKE | DUSK); set(CAB, {-150.6f, 61.f}, S, YELLOW, LIGHTS | DUSK); set(BUS, {-150.4f, 112.f}, S, {255, 255, 255}, LIGHTS | DUSK); set(SUV, {-147.2f, 90.f}, S, WHITE, LIGHTS | DUSK);
    // Amsterdam Avenue below the plaza (960 to 968 s): the kerb by Casa Italiana, and nothing at the stop across
    set(SUV, {141.7f, 13.0f}, N, {92, 106, 106}); set(SUVL, {141.6f, 18.7f}, N, WHITE); set(SUV, {141.3f, 36.6f}, N, SILVER);
    // and its crossing with 116th Street, seen from the plaza (1038 to 1042 s): white cars at the western kerb, a cab and a dark sedan on 116th, a hatchback parked beyond them
    set(SUVL, {124.8f, -82.2f}, S, WHITE); set(SEDAN, {125.5f, -99.9f}, S, WHITE); set(SEDAN, {126.f, -111.8f}, S, WHITE); set(SUV, {130.4f, -119.9f}, S, WHITE, LIGHTS | BRAKE); set(CAB, {151.6f, -103.7f}, {-1.f, .04f}, YELLOW, LIGHTS); set(SEDAN, {150.3f, -108.f}, {1.f, .16f}, NAVY, LIGHTS); set(HATCH, {158.4f, -113.1f}, {1.f, -.03f}, WHITE); set(SUV, {163.6f, -113.3f}, {1.f, -.03f}, DARK); set(CAB, {137.7f, -128.8f}, N, YELLOW, LIGHTS);
    // the other blocks
    static const float F[][3] = {{1, -258, -204}, {1, -176, -152}, {1, 77, 127}, {1, 155, 183}, {1, 236, 284}, {1, 316, 362}, {0, -253, -206}, {0, -173, -160}, {0, -83, -14}, {0, 78, 127}, {0, 155, 160}, {0, 188, 194}, {0, 238, 284}, {0, 318, 362}};
    for (auto& f : F) { bool e = f[0] > 0; for (float y = f[1] + .4f; y < f[2];) { int k = parkKind(g); if (k == SHUTTLE) k = SUV; float hl = K[k].hl, yc = y + hl; if (y + 2 * hl > f[2]) break; vec2 p{broadwayKerb(e, yc), yc}; bool bad = false; for (auto h : hyd) bad |= std::fabs(h.x - p.x) < 5 && std::fabs(h.y - yc) < hl + 3.3f; if (bad) { y += 1.6f; continue; } Tint t = !e && yc < 0 && yc > -40 ? (k == VAN || k == TRUCK ? (k = SUV, DARK) : g.f() < .5f ? BLACK : DARK) : tintOf(k, g); float x = p.x + (e ? -1 : 1) * (K[k].hw + g.range(.12f, .32f)); set(k, {x, yc}, (e ? N : S) + vec2{g.gauss() * .010f, 0}, t); parked++; y += 2 * hl + gapOf(g); } }
    for (auto& t : {vec2{-132.6f, -230}, vec2{-136, -214}, vec2{-149.5f, -222}, vec2{-146.3f, -160}, vec2{-132.6f, 104}, vec2{-135.8f, 176}, vec2{-146.4f, 262}, vec2{-132.4f, 254}, vec2{-149.6f, 340}, vec2{-135.4f, 330}, vec2{-132.6f, 88}, vec2{-149.8f, 158}, vec2{-146.4f, 188}, vec2{-149.6f, -246}}) { int k = g.f() < .3f ? CAB : g.f() < .6f ? SUV : SEDAN; if (freeAt(t, N, K[k].hl)) set(k, t, t.x > -140 ? N : S, tintOf(k, g), LIGHTS | (g.f() < .3f ? BRAKE : 0)); moving++; }
}
void build(World& w) {
    W = &w; const char* f = getenv("VEHDUMP"); dump = f ? fopen(f, "w") : nullptr; init(); broadway(); angledRow(); auto R = roads(w); std::vector<Way> ways; for (auto& r : R) ways.emplace_back(r.p);
    for (size_t k = 0; k < R.size(); k++) { Rng g(uint64_t(hash2(int(R[k].p[0].x * 4), int(R[k].p[0].y * 4))) + 77); for (float s : {1.f, -1.f}) row(R[k], ways[k], s, g); } for (size_t k = 0; k < R.size(); k++) { Rng g(uint64_t(hash2(int(R[k].p[0].x * 4), int(R[k].p[0].y * 4))) + 991); lanes(R[k], ways[k], g); }
    if (dump) fclose(dump);
    fprintf(stderr, "vehicles: %d parked, %d under way\n", parked, moving);
}
Own reg({}, build, 1);
}
