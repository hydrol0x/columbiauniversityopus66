// Everything on wheels in the streets: parked rows along the surveyed kerbs, traffic in its lanes, and the vehicles the walking tour shows on Broadway and Amsterdam Avenue.
// Models: tools/blender/street_cars.py. How they are painted, dirtied, lit and seen into: shaders/car.glsl (vertex tilt: gbuffer.vert). VEHDUMP=file writes a list of all of them.
#include "markings.h"
#include "campus.h"
#include "bikes.h"
#include "vehicles.h"
#include <tuple>
#include <unordered_map>
float broadwayKerb(bool east, float y); bool onBroadway(float x, float y);      // area_broadway.cpp
const Kind KIND_OF[KINDS] = {{"car_sedan", 2.44f, .93f, 1.3885f, -1.4185f, .3258f}, {"car_suv", 2.32f, .93f, 1.365f, -1.355f, .366f}, {"car_hatch", 2.15f, .90f, 1.31f, -1.34f, .3258f}, {"car_taxi", 2.32f, .93f, 1.375f, -1.315f, .366f}, {"van_delivery", 2.95f, 1.03f, 1.78f, -1.52f, .345f}, {"van_shuttle", 3.0f, 1.03f, 1.78f, -1.7f, .345f}, {"bus_mta", 6.15f, 1.29f, 3.86f, -3.34f, .485f}, {"car_suvl", 2.67f, 1.02f, 1.6f, -1.48f, .41f}, {"truck_box", 3.75f, 1.15f, 1.78f, -2.02f, .345f}, {"food_truck", 3.45f, 1.12f, 2.05f, -1.85f, .39f}, {"truck_kitchen", 3.82f, 1.15f, 1.78f, -2.02f, .345f},
    {"car_sedan_b", 2.45f, .93f, 1.485f, -1.34f, .342f}, {"car_suv_b", 2.32f, .93f, 1.385f, -1.305f, .362f}, {"car_minivan", 2.57f, 1.0f, 1.56f, -1.50f, .355f}, {"car_pickup", 2.95f, 1.02f, 1.88f, -1.78f, .405f}, {"truck_refuse", 4.35f, 1.27f, 2.75f, -1.9f, .52f}, {"van_cargo", 2.84f, 1.0f, 1.96f, -1.47f, .365f}, {"bus_coach", 6.95f, 1.30f, 4.95f, -3.685f, .52f}, {"bus_school", 5.05f, 1.22f, 3.98f, -2.35f, .48f}, {"ebike_ride", .92f, .36f, .56f, -.54f, .30f}};
std::vector<Spot> parkedAt;
float driveDeck(float y);      // area_drive.cpp
namespace {
const Kind* const K = KIND_OF;
const Tint WHITE{213, 214, 215}, BLACK{17, 18, 20}, GREY{88, 92, 97}, DARK{46, 49, 53}, SILVER{142, 145, 150}, YELLOW{232, 154, 10}, GREEN{75, 117, 37}, BLUE{30, 38, 55}, NAVY{15, 21, 38}, RED{98, 11, 27}, TAUPE{146, 136, 120};
World* W; std::vector<Spot>& taken = parkedAt; FILE* dump; int parked;
std::vector<vec2> hyd, stops, sig; RoadMask M; std::vector<uint8_t> bars;      // cells painted as crossings
Tint paintOf(Rng& g) { int k = g.i(100); return k < 26 ? BLACK : k < 40 ? WHITE : k < 44 ? Tint{206, 203, 194} : k < 58 ? GREY : k < 67 ? DARK : k < 80 ? SILVER : k < 86 ? BLUE : k < 90 ? NAVY : k < 95 ? RED : k < 97 ? TAUPE : k < 99 ? Tint{44, 57, 49} : Tint{84, 98, 88}; }
// firms paint their vans and trucks alike: most are white, some dark blue, dark brown, green or cream. h: 0 .. 1, drawn apart from the row's own numbers so that nobody parks elsewhere for it
Tint fleet(int k, Tint t, float h) {
    if ((k != VAN && k != VANLOW && k != TRUCK) || t.r != WHITE.r || t.g != WHITE.g || t.b != WHITE.b) return t;
    return h < .70f ? WHITE : h < .79f ? Tint{20, 28, 56} : h < .87f ? Tint{50, 34, 25} : h < .93f ? Tint{26, 48, 37} : Tint{204, 198, 180};
}
int fallback(int k) { return W->proto(K[k].n) >= 0 ? k : k == SUVL || k == SUVB || k == MINIVAN || k == PICKUP ? SUV : k == SEDANB ? SEDAN : k == KITCHEN ? FOOD : k == REFUSE ? TRUCK : k == COACH || k == SCHOOL ? BUS : VAN; }
bool freeAt(vec2 p, vec2 d, float hl, float gap = .45f) { for (auto& t : taken) { if (std::fabs(t.p.x - p.x) > 16 || std::fabs(t.p.y - p.y) > 16) continue; for (float a = -1; a < 1.1f; a += .5f) for (float b = -1; b < 1.1f; b += .5f) { vec2 q = p + d * (a * (hl - .9f)) - (t.p + t.d * (b * (t.hl - .9f))); float al = std::fabs(dot(q, t.d)), ac = std::fabs(cross(q, t.d)); if (al < 1.8f + gap && ac < 2.0f) return false; } } return true; }
// models of one class differ by a hand's breadth in height and length
float sizeOf(int k) { static Rng g(907); const float u = g.f(); return k == SUVB ? .965f + .075f * u : k == SUV || k == SEDAN || k == SEDANB || k == HATCH || k == SUVL ? .98f + .04f * u : 1; }
// d: where the vehicle heads. The body follows the slope of the street: the vertex shader shears it by the two gradients stored in place of the size of a kit part
bool offKerb(int k, vec2& p, vec2 d);
void set(int k, vec2 p, vec2 d, Tint t, int sw = 0) {
    if (underLine(p.x, p.y)) return;
    k = fallback(k); t = fleet(k, t, hashf(int(p.x * 10) + 77, int(p.y * 10))); d = normalize(d); if (k != EBIKE && !offKerb(k, p, d)) return; float yaw = std::atan2(d.y, d.x) + PI / 2; vec2 l{-d.y, d.x}; float a = K[k].hl * .58f; auto z = [&](vec2 q) { return W->streetZ(q.x, q.y); }; float zf = z(p + d * a), zb = z(p - d * a), zl = z(p + l * .72f), zr = z(p - l * .72f);
    float sy = clampf((zb - zf) / (2 * a), -.14f, .14f), sx = clampf((zl - zr) / 1.44f, -.08f, .08f); W->put(K[k].n, {p.x, p.y, (zf + zb) * .5f}, yaw, sx, sy, t, sizeOf(k), -1, sw); { static Rng wheel(4711); const float q = wheel.f(); W->inst[size_t(W->proto(K[k].n))].back().c[3] = uint8_t(128 + int(clampf(wheel.gauss() * (q < .2f ? 60.f : 9.f), -100, 100))); } /* few leave their front wheels quite straight */ taken.push_back({p, d, K[k].hl}); if ((sw & LIGHTS) && !(sw & NOON) && std::fabs(p.x) < 420 && std::fabs(p.y) < 460) { vec2 q = p + d * (K[k].hl + 2.6f); W->lights.push_back({{q.x, q.y, z(q) + .9f}, 7.5f, {1.f, .95f, .86f}, 140, sw & DUSK ? .0135f : 0.f}); }      // the pool in front of the headlamps
    if (dump) fprintf(dump, "%s %.2f %.2f %.4f %d %d,%d,%d %.9g\n", K[k].n, p.x, p.y, yaw, sw, t.r, t.g, t.b, W->inst[size_t(W->proto(K[k].n))].back().seed);
}
// ---- kerbs ------------------------------------------------------------------------------
struct Kerbs {
    std::unordered_map<int, std::vector<int>> g; static int key(int i, int j) { return (i + 4096) * 8192 + j + 4096; } vec2 at(int k) const { vec3 q = W->curbFaces[size_t(k)]; return {q.x, q.y}; }
    void init() { for (int k = 0; k + 3 < int(W->curbFaces.size()); k += 4) { vec2 a = at(k), b = at(k + 1); for (int i = int(std::floor(std::min(a.x, b.x) / 4)); i <= int(std::floor(std::max(a.x, b.x) / 4)); i++) for (int j = int(std::floor(std::min(a.y, b.y) / 4)); j <= int(std::floor(std::max(a.y, b.y) / 4)); j++) g[key(i, j)].push_back(k); } }
    float hit(vec2 c, vec2 n, float far = 17) const { float best = 1e9f; int last = -1; for (float t = 0; t < far && t < best + 1; t += .5f) { int q = key(int(std::floor((c.x + n.x * t) / 4)), int(std::floor((c.y + n.y * t) / 4))); if (q == last) continue; last = q; auto it = g.find(q); if (it == g.end()) continue; for (int k : it->second) { vec2 a = at(k), e = at(k + 1) - a; float D = cross(n, e); if (std::fabs(D) < 1e-6f) continue; float s = cross(a - c, e) / D, u = cross(a - c, n) / D; if (s > .3f && u >= -.01f && u <= 1.01f) best = std::min(best, s); } } return best; }
};
Kerbs kerbs;
// a kerb of the street that runs under the body, wheels on two levels
bool astride(int k, vec2 p, vec2 d) {
    const vec2 l{-d.y, d.x}; const float L = K[k].hl - .12f, H = K[k].hw - .08f, z = W->streetZ(p.x, p.y); const float r = L + H; int last = -1;
    for (float x = p.x - r; x <= p.x + r + 2; x += 2) for (float y = p.y - r; y <= p.y + r + 2; y += 2) { const int q = Kerbs::key(int(std::floor(x / 4)), int(std::floor(y / 4))); if (q == last) continue; last = q; auto it = kerbs.g.find(q); if (it == kerbs.g.end()) continue;
        for (int f : it->second) { float lo = 1e9f, hi = -1e9f, dz = 0; for (int m = 0; m < 4; m++) { const float v = W->curbFaces[size_t(f + m)].z; lo = std::min(lo, v); hi = std::max(hi, v); } dz = hi - lo; if (dz < .05f || std::fabs((lo + hi) * .5f - z) > .6f) continue;
            const vec2 a = kerbs.at(f), b = kerbs.at(f + 1); const int n = 1 + int(length(b - a) / .2f); for (int m = 0; m <= n; m++) { const vec2 e = a + (b - a) * (float(m) / float(n)) - p; if (std::fabs(dot(e, d)) < L && std::fabs(dot(e, l)) < H) return true; } } }
    return false;
}
// such a vehicle is moved sideways by as little as brings it onto the roadway; false: there is no room for it here
bool offKerb(int k, vec2& p, vec2 d) {
    if (!astride(k, p, d)) return true;
    const vec2 l{-d.y, d.x}; for (float s = .1f; s < 2.6f; s += .1f) for (float g : {s, -s}) { const vec2 q = p + l * g; if (M.on(q.x, q.y) && !astride(k, q, d) && freeAt(q, d, K[k].hl)) { if (dump) fprintf(dump, "# off the kerb %s %.2f %.2f by %.1f\n", K[k].n, p.x, p.y, g); p = q; return true; } }
    if (dump) fprintf(dump, "# no room %s %.2f %.2f\n", K[k].n, p.x, p.y); return false;
}
void init() {
    M.init(*W); kerbs.init(); bars.assign(M.b.size(), 0); zebras(*W, [](vec2 o, vec2 a, float hu, float hv) { for (float u = -hu; u <= hu; u += .25f) for (float v = -hv; v <= hv; v += .25f) { vec2 q = o + a * u + vec2{-a.y, a.x} * v; int i = int((q.x - M.x0) / M.st), j = int((q.y - M.y0) / M.st); if (i >= 0 && j >= 0 && i < M.w && j < M.h) bars[size_t(j) * M.w + i] = 1; } });
    auto& S = W->feat["street"]; for (size_t k = 0; k < S.size(); k++) { vec2 q{S[k][1].f(), S[k][2].f()}; const std::string& s = S[k][0].s; if (s == "hydrant") hyd.push_back(q); if (s == "busstop") stops.push_back(q); if (s == "signal") sig.push_back(q); }
}
bool onCrossing(vec2 p, vec2 d, float hl, float hw) { int n = 0; vec2 l{-d.y, d.x}; for (float a = -hl - .8f; a <= hl + .8f; a += .5f) for (float b = -hw; b <= hw; b += .45f) { vec2 q = p + d * a + l * b; int i = int((q.x - M.x0) / M.st), j = int((q.y - M.y0) / M.st); if (i >= 0 && j >= 0 && i < M.w && j < M.h) n += bars[size_t(j) * M.w + i]; } return n > 9; }
bool mayPark(vec2 p, vec2 d, float hl) { if (p.x > 137 && p.x < 143.5f && p.y > 108 && p.y < 130) return false; /* hire bicycles, area_clutter.cpp */
    for (auto& c : KEEP_CLEAR) { const vec2 e{std::fabs(d.x) * hl, std::fabs(d.y) * hl}; if (p.x + e.x > c.x0 && p.x - e.x < c.x1 && p.y > c.y0 && p.y < c.y1) return false; }
    for (auto q : hyd) { vec2 e = q - p; if (std::fabs(cross(e, d)) < 5 && std::fabs(dot(e, d)) < hl + 3.3f) return false; } for (auto q : stops) { vec2 e = p - q; float a = dot(e, d); if (std::fabs(cross(e, d)) < 6 && a > -24 && a < 6) return false; }
    for (auto q : sig) if (length(q - p) < 11 + hl) return false;
    return true;
}
int parkKind(Rng& g) { int k = g.i(1000); return k < 265 ? SUV : k < 415 ? SUVB : k < 585 ? SEDAN : k < 705 ? SEDANB : k < 780 ? HATCH : k < 860 ? SUVL : k < 902 ? MINIVAN : k < 930 ? PICKUP : k < 960 ? CAB : k < 973 ? VAN : k < 988 ? VANLOW : k < 996 ? TRUCK : SHUTTLE; }
Tint colourOf(int k, Rng& g) { return k == CAB ? (g.f() < .7f ? YELLOW : GREEN) : k == VAN || k == VANLOW ? (g.f() < .8f ? WHITE : g.f() < .5f ? DARK : SILVER) : k == TRUCK || k == SHUTTLE ? WHITE : k == SUVL ? (g.f() < .72f ? BLACK : g.f() < .5f ? WHITE : GREY) : paintOf(g); }
float gapOf(Rng& g) { return g.f() < .13f ? g.range(3.f, 9.f) : .55f + g.f() * g.f() * 1.5f; }      // a space just left, or as little as the driver dared
struct Way { const std::vector<vec2>& p; std::vector<float> s{0}; explicit Way(const std::vector<vec2>& q) : p(q) { for (size_t k = 0; k + 1 < p.size(); k++) s.push_back(s.back() + length(p[k + 1] - p[k])); } void at(float u, vec2& c, vec2& d) const { size_t k = 0; while (k + 2 < p.size() && s[k + 1] < u) k++; d = normalize(p[k + 1] - p[k]); c = p[k] + d * (u - s[k]); } };
bool ours(vec2 p) { if (p.x > -428 && p.x < -402 && p.y > 864) return false;      // on the viaduct: see build()
    if (p.x > -322 && p.x < -316 && ((p.y > 391 && p.y < 422) || (p.y > 467 && p.y < 520))) return false;      // the bus stop and the buffer at Sakura Park
    if (p.x > 118 && p.x < 147 && ((p.y > -14 && p.y < 53) || (p.y > -96 && p.y < -72))) return false;      // Amsterdam below the plaza is laid out by hand
    if (p.y > 216 && p.y < 227 && p.x > -122 && p.x < 276 && std::fabs(p.x - 133) > 14) return false;      // 120th Street, north side: angledRow()
    return !((std::fabs(p.y + 104.7f) < 12 && std::fabs(p.x) < 165) || onBroadway(p.x, p.y)); }
void angledRow() {      // cars backed into the bays, their noses to the street
    Rng g(1206); angledBays([&](vec2 foot, vec2 in) { int k = parkKind(g); if (k == TRUCK || k == SHUTTLE || k == VAN || k == VANLOW) k = SUV; k = fallback(k); Tint t = colourOf(k, g); float lot = g.f(), e = g.gauss(), back = g.range(.15f, .5f); if (lot > (foot.x > 150 ? .92f : .70f)) return;
        float h = kerbs.hit(foot + in * .3f, in); if (h > 9 || h < 5) return; vec2 p = foot + in * (.3f + h - K[k].hl - K[k].hw * .52f - back) + vec2{e * .07f, 0}; if (!mayPark(p, in, K[k].hl * .3f) || !freeAt(p, in * -1.f, K[k].hl)) return; set(k, p, in * -1.f + vec2{e * .014f, 0}, t); parked++; }); }
// the car parks behind the hospital and of the two estates: rows by the aerial of 2022, noses in or out, a bay in five empty
void lotRow(vec2 a, vec2 b, float fill, Rng& g) { const vec2 e = normalize(b - a), n{-e.y, e.x}; const float L = length(b - a); for (float u = 1.3f; u < L - 1.2f; u += 2.75f) { if (g.f() > fill) continue; int k = parkKind(g); if (k == TRUCK || k == SHUTTLE || k == VAN || k == VANLOW || k == CAB) k = SEDAN; k = fallback(k); const vec2 p = a + e * (u + g.gauss() * .08f) + n * (g.gauss() * .15f), d = n * (g.f() < .3f ? -1.f : 1.f) + e * (g.gauss() * .02f); if (freeAt(p, d, K[k].hl, 0)) { set(k, p, d, colourOf(k, g)); parked++; } } }
void lots() { Rng g(1133); lotRow({210, -203}, {247, -203}, .85f, g); lotRow({210, -215.6f}, {246, -215.6f}, .8f, g); lotRow({-80, 619.4f}, {57, 619.4f}, .62f, g); lotRow({8, 606.6f}, {55, 606.6f}, .5f, g); lotRow({246.4f, 613.6f}, {253.5f, 622.2f}, 1, g); lotRow({251.6f, 609.4f}, {258.8f, 618}, 1, g); lotRow({258, 632}, {279, 609}, .6f, g); }
// two to four mopeds and delivery bicycles in a gap of the row, noses to the street or to the kerb, none quite straight
float twoWheels(vec2 c, vec2 d, vec2 n, float h, Rng& g) {
    const int m = 2 + g.i(3); const float turn = g.range(-.5f, .5f); for (int i = 0; i < m; i++) { const vec2 p = c + d * (.5f + i * .78f + g.gauss() * .05f) + n * (h - 1.12f + g.gauss() * .06f); const float yaw = std::atan2(-n.y, -n.x) + PI / 2 + turn + g.gauss() * .09f + (g.f() < .2f ? PI : 0); const int q = g.i(4); const vec3 at{p.x, p.y, W->streetZ(p.x, p.y)}; const uint32_t e = uint32_t(hashf(int(p.x * 10), int(p.y * 10)) * 1000); if (q < 2) { static const Tint S[] = {{150, 20, 20}, {30, 62, 128}, {34, 35, 38}, {196, 196, 190}, {96, 100, 104}, {64, 100, 92}}; parkBike(*W, e % 10 < 6 ? BK_SCOOTER : BK_SCOOTER_RAIL, at, yaw - PI / 2, S[e / 10 % 6]); continue; } static const Tint C[] = {{30, 31, 33}, {30, 31, 33}, {58, 60, 63}, {34, 40, 62}, {108, 22, 24}}; parkBike(*W, e % 10 < 4 ? BK_EBIKE : e % 10 < 7 ? BK_EBIKE_ORANGE : BK_EBIKE_CRATE, at, yaw - PI / 2, C[e / 10 % 5]); }
    const float l = m * .78f + .3f; taken.push_back({c + d * (l * .5f) + n * (h - 1.12f), d, l * .5f}); return l + .5f;
}
void row(const Rd& r, const Way& w, float side, Rng& g) {
    float end = w.s.back(); int k = parkKind(g); struct { int k = -1; Tint t{}; } last[2]; for (float u = g.range(2.f, 7.f); u < end - 2;) {
        float hl = K[fallback(k)].hl, hw = K[fallback(k)].hw, um = u + hl; vec2 c, d; w.at(um, c, d); u += 1.6f; if (um > end - 2 || std::fabs(c.x) > 880 || std::fabs(c.y) > 1150 || !M.on(c.x, c.y)) continue; vec2 n = vec2{d.y, -d.x} * side; float h = kerbs.hit(c, n), a = kerbs.hit(c - d * (hl + 1.1f), n), b = kerbs.hit(c + d * (hl + 1.1f), n); if (h > 16.5f || h < 3.9f || std::fabs(h - (a + b) * .5f) > .22f || std::fabs(a - b) > 1.3f) continue;
        vec2 t = normalize(d * (2 * hl + 2.2f) + n * (b - a)); bool med = false; for (float q : {2.f, 3.5f, 5.f, 6.5f}) { vec2 f = c + n * (h + q); med |= M.on(f.x, f.y) || underLine(f.x, f.y); } if (med) continue;      // no parking along a median
        vec2 in = vec2{-t.y, t.x} * side, p = c + n * h + in * (hw + g.range(.12f, .34f)); if (p.x > 120 && p.x < 130 && p.y > -662 && p.y < -608) { if (p.y > -642.5f || p.y < -657) continue; p.x = 127.5f; } /* outside the green bicycle lane below 110th Street */ vec2 hd = r.oneway || side > 0 ? t : t * -1.f; if (!ours(p) || !mayPark(p, hd, hl) || onCrossing(p, hd, hl, hw) || !freeAt(p, hd, hl)) continue;
        float e = g.gauss() * .010f; Tint t2 = colourOf(k, g); auto same = [&](const Tint& a, const Tint& b) { return a.r == b.r && a.g == b.g && a.b == b.b; }; for (int n2 = 0; n2 < 6 && ((last[0].k == k && same(last[0].t, t2)) || (last[1].k == k && same(last[1].t, t2))) && k != CAB && k != TRUCK && k != SHUTTLE; n2++) t2 = colourOf(k, g); last[1] = last[0]; last[0].k = k; last[0].t = t2;      // no two alike within three
        set(k, p, hd + vec2{-hd.y, hd.x} * e, t2); parked++; u += 2 * hl + gapOf(g) - 1.6f; k = parkKind(g);
        if (g.f() < .03f && std::fabs(p.x) < 420 && std::fabs(p.y) < 700) { const vec2 q = c + d * (hl + 1.9f); const float h2 = kerbs.hit(q, n); if (std::fabs(h2 - h) < .3f && mayPark(q + n * (h2 - 1), d, 3) && !onCrossing(q + n * (h2 - 1) + d * 1.5f, d, 2, .8f) && freeAt(q + n * (h2 - 1) + d * 1.5f, d, 2.2f)) u += twoWheels(q - d * 1.1f, d, n, h2, g) + 1.f; }
        // a delivery stands in the second row for a while, on the avenues only
        if (r.cls != "residential" && !med && g.f() < .012f && h > 7.5f) { const int v = fallback(g.f() < .35f ? VAN : g.f() < .5f ? VANLOW : TRUCK); const vec2 q = p + in * (hw + .55f + K[v].hw); if (!onCrossing(q, hd, K[v].hl, K[v].hw)) set(v, q, hd + vec2{-hd.y, hd.x} * (e * 2), WHITE, LIGHTS | NOON); }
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
// ---- Broadway from 114th to 122nd Street ---------------------------------------------------
void broadway() {
    const vec2 N{0, 1}, S{0, -1}; auto E = [&](int k, float y, Tint t, int sw = 0) { set(k, {broadwayKerb(true, y) - K[k].hw - .22f, y}, N, t, sw); }; auto V = [&](int k, float y, Tint t, int sw = 0) { set(k, {broadwayKerb(false, y) + K[k].hw + .22f, y}, S, t, sw); }; Rng g(1161);
    // 2212 to 2248 s: an old and a new SUV by the northern stair, three kitchens nose to tail as far as Lewisohn's north end, then an open kerb with one blue van before Earl Hall
    E(SUVB, -57.2f, TAUPE); E(SUV, -50.9f, SILVER); E(KITCHEN, -39.4f, {255, 255, 255}); E(FOOD, -31.4f, {242, 172, 20}); E(FOOD, -23.9f, {44, 46, 52}); E(FOOD, 16.4f, {44, 126, 206}); E(SUV, -80.6f, SILVER, DUSK);
    // 2280 to 2346 s: minibus, hatchback at the stop line, dark sedan, and the one that has pulled in with its lights on; no one else between 118th and 116th Street that would hide the campus
    V(SHUTTLE, -4.7f, {240, 240, 240}); V(HATCH, 7.2f, {22, 36, 70}); V(SEDANB, 13.2f, {14, 18, 30}); V(SEDAN, 43.9f, {22, 28, 48}, LIGHTS);
    { const float y = 262, x = broadwayKerb(false, y); set(VAN, {x + 2.15f + .5f + K[VAN].hw, y}, S, WHITE, LIGHTS | NOON); } { const float y = -232, x = broadwayKerb(true, y); set(TRUCK, {x - 2.15f - .55f - K[TRUCK].hw, y}, N, WHITE, LIGHTS | NOON); }      // deliveries in the second row
    if (fallback(REFUSE) == REFUSE) set(REFUSE, {-190.f, -347.4f}, {-1, 0}, WHITE, LIGHTS);      // 113th Street, collecting
    // Amsterdam Avenue north of the bridge (film of September, 802 to 810 s): a white one and a black one by Casa Italiana, a white sedan and a white pickup across
    set(SUV, {141.6f, 3.7f}, N, WHITE); set(SUV, {141.6f, 17.f}, N, BLACK); set(SUV, {141.3f, 36.6f}, N, SILVER);
    for (auto [k, y, t] : {std::tuple<int, float, Tint>{SEDAN, -3.3f, {200, 202, 204}}, {PICKUP, 3.6f, WHITE}}) { const vec2 c{133.f, y}; const float h = kerbs.hit(c, {-1, 0}); if (h < 16) set(fallback(k), {c.x - h + K[k].hw + .25f, y}, S, t); }
    // a motor coach waits along the western kerb (oct23, 540 to 560 s)
    if (fallback(COACH) == COACH) for (auto [y, t] : {std::pair<float, Tint>{171.f, {206, 207, 208}}}) { const vec2 c{133.f, y}; const float h = kerbs.hit(c, {-1, 0}); if (h < 16) set(COACH, {c.x - h + K[COACH].hw + .25f, y}, S, t); }
    // and its crossing with 116th Street, seen from the plaza (1038 to 1042 s): white cars at the western kerb, a hatchback parked beyond them
    set(SUVL, {124.8f, -82.2f}, S, WHITE); set(SEDAN, {125.5f, -99.9f}, S, WHITE); set(SEDANB, {126.f, -111.8f}, S, WHITE); set(HATCH, {158.4f, -113.1f}, {1.f, -.03f}, WHITE); set(SUV, {163.6f, -113.3f}, {1.f, -.03f}, DARK);
    // the other blocks
    static const float F[][3] = {{1, -258, -204}, {1, -176, -152}, {1, 77, 127}, {1, 155, 183}, {1, 236, 284}, {1, 316, 362}, {0, -253, -206}, {0, -173, -160}, {0, -83, -14}, {0, 78, 127}, {0, 155, 160}, {0, 188, 194}, {0, 238, 284}, {0, 318, 362}};
    for (auto& f : F) { bool e = f[0] > 0; for (float y = f[1] + .4f; y < f[2];) { int k = parkKind(g); if (k == SHUTTLE) k = SUV; float hl = K[k].hl, yc = y + hl; if (y + 2 * hl > f[2]) break; vec2 p{broadwayKerb(e, yc), yc}; bool bad = false; for (auto h : hyd) bad |= std::fabs(h.x - p.x) < 5 && std::fabs(h.y - yc) < hl + 3.3f; if (bad) { y += 1.6f; continue; } Tint t = !e && yc < 0 && yc > -40 ? (k == VAN || k == VANLOW || k == TRUCK ? (k = SUV, DARK) : g.f() < .5f ? BLACK : DARK) : colourOf(k, g); float x = p.x + (e ? -1 : 1) * (K[k].hw + g.range(.12f, .32f)); set(k, {x, yc}, (e ? N : S) + vec2{g.gauss() * .010f, 0}, t); parked++; y += 2 * hl + gapOf(g); } }
}
void build(World& w) {
    W = &w; const char* f = getenv("VEHDUMP"); dump = f ? fopen(f, "w") : nullptr; init(); broadway(); angledRow(); lots(); auto R = roads(w); std::vector<Way> ways; for (auto& r : R) ways.emplace_back(r.p);
    for (size_t k = 0; k < R.size(); k++) { Rng g(uint64_t(hash2(int(R[k].p[0].x * 4), int(R[k].p[0].y * 4))) + 77); for (float s : {1.f, -1.f}) row(R[k], ways[k], s, g); }
    {      // both sides of the viaduct of Riverside Drive are full of parked cars; the streets run on below, so they are set by hand and only those south of 125th Street count as obstacles
        Rng g(1901); for (float e : {-1.f, 1.f}) for (float y = e > 0 ? 868.f : 872.f; y < 1172;) { int k = fallback(parkKind(g)); if (k == SHUTTLE || k == TRUCK) k = SUV; const float hl = K[k].hl, yc = y + hl, x = (e < 0 ? -424.6f : -405.9f) - e * (K[k].hw + g.range(.14f, .34f)), a = g.gauss() * .010f, s = (driveDeck(yc - 1) - driveDeck(yc + 1)) * .5f; const Tint t = colourOf(k, g); w.put(K[k].n, {x, yc, driveDeck(yc)}, (e > 0 ? PI : 0) + a, 0, e > 0 ? s : -s, t); w.inst[size_t(w.proto(K[k].n))].back().c[3] = uint8_t(128 + int(clampf(g.gauss() * 9, -60, 60))); if (yc < 930) taken.push_back({{x, yc}, {0, e}, hl}); parked++; y += 2 * hl + gapOf(g); }
    }
    if (dump) fclose(dump);
    trafficBuild(w);
    fprintf(stderr, "vehicles: %d parked\n", parked);
}
#ifndef __EMSCRIPTEN__      // a browser builds nothing (cook.cpp)
Own reg({}, build, 1);
#endif
}
int kindThere(int k) { return fallback(k); } float kerbAt(vec2 c, vec2 n, float far) { return kerbs.hit(c, n, far); } bool roadAt(vec2 p) { return M.on(p.x, p.y); } Tint tintOf(int k, Rng& g) { const Tint t = colourOf(k, g); Rng own = g; return fleet(k, t, own.f()); }
bool laneAt(const Rd& r, vec2 c, vec2 d, int lane, float& x, float other) {      // other: how far to the left the opposite direction runs; where only paint parts the two each keeps to its half
    vec2 n{d.y, -d.x}; float hr = kerbs.hit(c, n), hl = kerbs.hit(c, n * -1.f); if (hr > 17 || hl > 17) return false; auto edge = [&](float h, float s) { vec2 f = c + n * (s * (h + 4)); return h - (M.on(f.x, f.y) ? .5f : 2.35f); };      // room for parked cars, but none along a median
    const float lo = r.oneway ? -std::min(edge(hl, -1), other * .5f - .15f) : .15f, hi = edge(hr, 1), wd = hi - lo; const int nl = std::max(1, int(wd / 2.95f)); if (wd < 2.3f) return false; x = lo + wd * (std::min(lane, nl - 1) + .5f) / nl;
    if (float at; painted(c + n * x, d, at)) { if (at > 1e8f) return false; vec2 q = std::fabs(d.x) > .7f ? vec2{c.x, at} : vec2{at, c.y}; x = dot(q - c, n); } return true;
}
