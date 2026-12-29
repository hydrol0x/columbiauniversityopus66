#include "train.h"
#include "inside_kit.h"
#include "inside_mats.h"
#include <algorithm>
#include <cmath>
// Measures of an R62A: 51 feet 4 inches from coupler to coupler, 8 feet 9 wide, three doors of 50 inches a side, floor 1.10 m over the rail; ten cars make a train.
namespace train {
namespace {
constexpr float PITCH = 15.65f, HL = 7.70f, W = 1.325f, DOOR = 4.95f, DW = .635f, TOP = 1.98f /* top edge of the doors */, EAVE = 2.12f, ROOF = 2.52f; constexpr int CARS = 10;
constexpr float ROUND = 105, AFTER = 55 /* the other side comes so much later */, SPEED = 13.5f, SLOW = 1.15f, GO = 1.05f, STAND = 17;
float gT = getenv("TRAINAT") ? float(atof(getenv("TRAINAT"))) : 20;      // seconds of the round
}
void step(float dt) { gT = std::fmod(gT + std::clamp(dt, 0.f, .25f), ROUND); }
void set(float t) { gT = std::fmod(t, ROUND); }
Now now(int side) {
    float t = std::fmod(gT + (side > 0 ? 0 : AFTER), ROUND); Now n; const float brake = SPEED / SLOW, far = 60 /* metres at full speed before it brakes */, t0 = far / SPEED, t1 = t0 + brake, t2 = t1 + STAND;
    if (t < t0) n.v = SPEED, n.y = -(SPEED * SPEED / (2 * SLOW)) - (far - SPEED * t); else if (t < t1) { const float r = t1 - t; n.v = SLOW * r; n.y = -.5f * SLOW * r * r; } else if (t < t2) { const float s = t - t1; n.door = smoothstep(1.2f, 2.9f, s) * (1 - smoothstep(STAND - 3.4f, STAND - 1.6f, s)); } else { const float s = t - t2, a = std::min(s, SPEED / GO); n.v = GO * a; n.y = .5f * GO * a * a + SPEED * (s - a); }
    n.here = std::fabs(n.y) < 230; return n;
}
bool part(const std::string& s) { return s.compare(0, 8, "lampcar_") == 0; }
bool moved(const std::string& s, vec3& p, float xc) {
    if (!part(s)) return true; const int side = p.x > xc ? 1 : -1; const Now n = now(side); if (!n.here) return false; p.y += n.y * float(side);
    if (s == "lampcar_a" || s == "lampcar_b") p.y += (s[8] == 'a' ? -1.f : 1.f) * float(side) * n.door * (DW - .04f); return true;
}
float loud(vec3 ear, float& how) { float best = 0; how = 0; for (int s : {-1, 1}) { const Now n = now(s); if (!n.here || n.v < .05f) continue; const float d = std::max(0.f, std::fabs(ear.y + 128 - n.y * float(s)) - 78); const float l = std::pow(n.v / SPEED, .8f) / (1 + d * d / 900); if (l > best) best = l, how = n.y < 0 ? 1.f : 0.f; } return best; }

void cars(inside::Kit& k, float xc, float track, float P, float front, float back) {
    using namespace inside; using namespace inside::look; (void)back;
    // sheets of brushed steel, dulled by the dust of the tunnel: as paint and not as metal, for a mirror would show nothing here but the dark over the tracks
    const Look SKIN{fin(F_PAINT), {196, 198, 199}, 60}, RIB{fin(F_PAINT), {184, 186, 187}, 66}, EDGE{fin(F_PLASTIC), {26, 26, 28}}, UNDER{fin(F_IRON), {38, 38, 38}}, MASK{fin(F_PAINT), {24, 24, 26}, 76}, REDS{fin(F_GLOW), {214, 40, 36}, 8}, WHITES{fin(F_GLOW), {250, 250, 246}, 10}, LENS{fin(F_GLOW), {255, 250, 236}, 90}, TAIL{fin(F_GLOW), {230, 20, 14}, 24};
    // inside it shines by itself, as evenly as two rows of tubes make it: no light of the station has to be traced for a car that comes and goes
    const Look WALLI{fin(F_GLOW), {156, 153, 142}, 2}, CEILI{fin(F_GLOW), {176, 176, 170}, 3}, FLOORI{fin(F_GLOW), {112, 108, 100}, 1}, SEAT{fin(F_GLOW), {186, 92, 46}, 2}, SEAT2{fin(F_GLOW), {172, 58, 42}, 2}, POLE{fin(F_GLOW), {176, 176, 174}, 2}, TUBEI{fin(F_GLOW), {248, 250, 255}, 24}, AD{fin(F_GLOW), {120, 150, 190}, 3};
    struct Win { float a, b; }; std::vector<Win> win; for (int g = 0; g < 2; g++) { const float m = g ? DOOR / 2 : -DOOR / 2; win.push_back({m - 1.42f, m - .06f}); win.push_back({m + .06f, m + 1.42f}); } win.push_back({-7.05f, -5.95f}); win.push_back({5.95f, 7.05f});
    const float Z0 = .98f, Z1 = 1.74f;
    const int body = k.thing("lampcar_body", {14, 45}, [&](int l) {
        k.soft(true);
        for (int s : {-1, 1}) {
            const float x = s * W; const auto side = [&](float a, float b, float z0, float z1, const Look& o, float in = 0) { const Mat m = k.use(o); const float X = x - s * in; if (s > 0) k.quad({X, a, z0}, {X, b, z0}, {X, b, z1}, {X, a, z1}, m); else k.quad({X, b, z0}, {X, a, z0}, {X, a, z1}, {X, b, z1}, m); }; const auto inner = [&](float a, float b, float z0, float z1, const Look& o) { const Mat m = k.use(o); const float X = x - s * .07f; if (s < 0) k.quad({X, a, z0}, {X, b, z0}, {X, b, z1}, {X, a, z1}, m); else k.quad({X, b, z0}, {X, a, z0}, {X, a, z1}, {X, b, z1}, m); };
            // pieces of wall between the doors, with their windows; below the windows the steel is ribbed
            const float cut[5][2] = {{-HL, -DOOR - DW}, {-DOOR + DW, -DW}, {DW, DOOR - DW}, {DOOR + DW, HL}, {0, 0}}; for (int c = 0; c < 4; c++) { const float a = cut[c][0], b = cut[c][1]; side(a, b, -.10f, Z0, SKIN); side(a, b, Z1, EAVE, SKIN); inner(a, b, 0, Z0, WALLI); inner(a, b, Z1, EAVE, WALLI); float at = a; for (auto& w : win) if (w.a > a && w.b < b) { side(at, w.a, Z0, Z1, SKIN); inner(at, w.a, Z0, Z1, WALLI); at = w.b; } side(at, b, Z0, Z1, SKIN); inner(at, b, Z0, Z1, WALLI);
                if (l < 2) for (int r = 0; r < (l ? 4 : 9); r++) { const float z = .06f + r * (l ? .21f : .093f); k.slab({x - .001f, a + .03f, z}, {x + s * .011f, b - .03f, z + (l ? .10f : .046f)}, RIB); }
                if (l < 2) k.slab({x - .001f, a + .02f, EAVE - .09f}, {x + s * .010f, b - .02f, EAVE - .05f}, RIB); }
            if (l < 2) for (auto& w : win) for (int q = 0; q < 4; q++) { const float t = .035f; if (q < 2) { const float y = q ? w.b - t : w.a; k.slab({x - s * .07f, y, Z0}, {x + s * .004f, y + t, Z1}, EDGE); } else { const float z = q == 3 ? Z1 - t : Z0; k.slab({x - s * .07f, w.a, z}, {x + s * .004f, w.b, z + t}, EDGE); } }
            for (float d : {-DOOR, 0.f, DOOR}) { side(d - DW, d + DW, TOP, EAVE, SKIN); inner(d - DW, d + DW, TOP, EAVE, WALLI); k.slab({x - s * .02f, d - DW, -.10f}, {x + s * .035f, d + DW, 0}, UNDER); if (l < 2) { k.slab({x - s * .01f, d - DW - .03f, 0}, {x + s * .014f, d - DW, TOP + .03f}, SKIN); k.slab({x - s * .01f, d + DW, 0}, {x + s * .014f, d + DW + .03f, TOP + .03f}, SKIN); }
            }
            // the side of a car away from the platform keeps its doors shut; which that is, is told by the leaves below. The sign of the line in the first window of each half
            if (l < 2) for (float y : {-3.21f, 3.21f}) { k.slab({x - s * .055f, y - .30f, Z1 - .27f}, {x - s * .03f, y + .30f, Z1 - .05f}, MASK); const float yaw = s > 0 ? PI / 2 : -PI / 2; k.letters({x - s * .028f, y, Z1 - .20f}, yaw, "1", .10f, WHITES, 0, 1, 0); }
            // roof: the shoulder curves in
            const Mat rm = k.use(RIB); const int n = l ? 2 : 5; for (int q = 0; q < n; q++) { const float a0 = PI / 2 * q / n, a1 = PI / 2 * (q + 1) / n; const vec3 A{s * (W - .42f + .42f * std::cos(a0)), 0, EAVE + (ROOF - EAVE) * std::sin(a0)}, B{s * (W - .42f + .42f * std::cos(a1)), 0, EAVE + (ROOF - EAVE) * std::sin(a1)}; if (s > 0) k.quad({A.x, -HL, A.z}, {A.x, HL, A.z}, {B.x, HL, B.z}, {B.x, -HL, B.z}, rm); else k.quad({A.x, HL, A.z}, {A.x, -HL, A.z}, {B.x, -HL, B.z}, {B.x, HL, B.z}, rm); }
            // seats along the wall between the doors: buckets, orange and red
            if (l < 2) for (int c = 0; c < 4; c++) { const float a = cut[c][0] + .12f, b = cut[c][1] - .12f; const int m = std::max(1, int((b - a) / .46f)); for (int q = 0; q < m; q++) { const float y0 = a + (b - a) * q / m + .012f, y1 = a + (b - a) * (q + 1) / m - .012f; const Look& o = (q + c) % 3 ? SEAT : SEAT2; k.slab({std::min(s * (W - .09f), s * (W - .52f)), y0, .38f}, {std::max(s * (W - .09f), s * (W - .52f)), y1, .45f}, o); k.slab({std::min(s * (W - .09f), s * (W - .15f)), y0, .45f}, {std::max(s * (W - .09f), s * (W - .15f)), y1, .88f}, o); } }
            if (l < 2) for (float d : {-DOOR, 0.f, DOOR}) for (int e : {-1, 1}) k.rod({s * (W - .55f), d + e * (DW + .10f), 0}, {s * (W - .55f), d + e * (DW + .10f), EAVE + .02f}, .017f, POLE, l ? 4 : 7);
            if (!l) { k.rod({s * (W - .55f), -HL + .6f, 1.86f}, {s * (W - .55f), HL - .6f, 1.86f}, .016f, POLE, 6); for (int q = 0; q < 14; q++) { const float y = -6.6f + q * 1.015f; bool door = false; for (float d : {-DOOR, 0.f, DOOR}) door |= std::fabs(y - d) < DW + .4f; if (!door) k.slab({std::min(s * (W - .085f), s * (W - .10f)), y - .40f, Z1 + .05f}, {std::max(s * (W - .085f), s * (W - .10f)), y + .40f, EAVE - .03f}, AD); } }
            k.slab({std::min(s * .46f, s * .56f), -HL + .5f, EAVE + .02f}, {std::max(s * .46f, s * .56f), HL - .5f, EAVE + .05f}, TUBEI);
            // what hangs under the floor
            k.slab({std::min(s * .35f, s * (W - .12f)), -2.6f, -.62f}, {std::max(s * .35f, s * (W - .12f)), 2.4f, -.14f}, UNDER);
        }
        { const Mat m = k.use(RIB); k.quad({-W + .42f, -HL, ROOF}, {W - .42f, -HL, ROOF}, {W - .42f, HL, ROOF}, {-W + .42f, HL, ROOF}, m); } { const Mat m = k.use(FLOORI); k.quad({-W, -HL, 0}, {W, -HL, 0}, {W, HL, 0}, {-W, HL, 0}, m); } { const Mat m = k.use(CEILI); k.quad({-W + .05f, HL, EAVE + .06f}, {W - .05f, HL, EAVE + .06f}, {W - .05f, -HL, EAVE + .06f}, {-W + .05f, -HL, EAVE + .06f}, m); }
        k.slab({-W + .03f, -HL + .02f, -.13f}, {W - .03f, HL - .02f, -.01f}, UNDER, 32); for (float y : {-5.4f, 5.4f}) { for (int s : {-1, 1}) { k.slab({s * .98f - .07f, y - 1.25f, -.80f}, {s * .98f + .07f, y + 1.25f, -.52f}, UNDER); if (l < 2) for (float e : {-.88f, .88f}) k.rod({s * .72f, y + e, -.68f}, {s * .86f, y + e, -.68f}, .42f, RIB, l ? 10 : 20); } }
        // both ends: steel round a black mask with a door in the middle and a window on each side
        for (int e : {-1, 1}) { const float y = e * HL; const auto end = [&](float a, float b, float z0, float z1, const Look& o, float out = 0) { const Mat m = k.use(o); const float Y = y + e * out; if (e < 0) k.quad({a, Y, z0}, {b, Y, z0}, {b, Y, z1}, {a, Y, z1}, m); else k.quad({b, Y, z0}, {a, Y, z0}, {a, Y, z1}, {b, Y, z1}, m); };
            end(-W, W, -.10f, .92f, SKIN); end(-W, W, .92f, EAVE, MASK); end(-W + .20f, W - .20f, EAVE, EAVE + .28f, SKIN); if (l > 1) continue; end(-W + .10f, -.48f, 1.02f, 1.86f, {fin(F_PANE), {14, 16, 18}}, .006f); end(.48f, W - .10f, 1.02f, 1.86f, {fin(F_PANE), {14, 16, 18}}, .006f); end(-.33f, .33f, .02f, 1.98f, SKIN, .012f); end(-.23f, .23f, 1.02f, 1.78f, {fin(F_PANE), {14, 16, 18}}, .018f);
            for (float x : {-.36f, .33f}) k.slab({x, y - .01f, 0}, {x + .03f, y + e * .03f + .01f, 2.0f}, EDGE); for (int s : {-1, 1}) k.slab({std::min(s * .40f, s * 1.22f), std::min(y, y + e * .012f), .10f}, {std::max(s * .40f, s * 1.22f), std::max(y, y + e * .012f), .13f}, RIB); k.slab({-.16f, std::min(y, y + e * .14f), -.72f}, {.16f, std::max(y, y + e * .14f), -.40f}, UNDER); }
    });
    // half of all doors of one side: leaves that slide north (b) and south (a)
    int leaf[2]; for (int h = 0; h < 2; h++) leaf[h] = k.thing(h ? "lampcar_b" : "lampcar_a", {14, 45}, [&](int l) { k.soft(true); for (float d : {-DOOR, 0.f, DOOR}) { const float a = h ? d : d - DW, b = a + DW, x = -.020f; const auto pane = [&](float y0, float y1, float z0, float z1) { const Mat m = k.use(SKIN); k.quad({x, y0, z0}, {x, y1, z0}, {x, y1, z1}, {x, y0, z1}, m); const Mat w = k.use(WALLI); k.quad({x - .035f, y1, z0}, {x - .035f, y0, z0}, {x - .035f, y0, z1}, {x - .035f, y1, z1}, w); }; const float u = a + .12f, v = b - .12f; pane(a, b, .01f, .92f); pane(a, b, 1.72f, TOP); pane(a, u, .92f, 1.72f); pane(v, b, .92f, 1.72f);
        const float seam = h ? a : b - .022f; k.slab({x - .037f, seam, .01f}, {x + .004f, seam + .022f, TOP}, EDGE); if (l < 2) { for (int q = 0; q < 2; q++) { const float y = q ? v - .02f : u; k.slab({x - .036f, y, .92f}, {x + .004f, y + .02f, 1.72f}, EDGE); const float z = q ? 1.70f : .92f; k.slab({x - .036f, u, z}, {x + .004f, v, z + .02f}, EDGE); } } } });
    // lights before and behind
    const int head = k.thing("lampcar_head", {40, 160}, [&](int l) { k.soft(true); for (int s : {-1, 1}) { const Mat m = k.use(MASK); (void)m; k.slab({s * .98f - .17f, .004f, .30f}, {s * .98f + .17f, .03f, .52f}, MASK); for (float e : {-.075f, .075f}) { std::vector<vec3> r; const Mat g = k.use(LENS); const int n = l ? 8 : 16; for (int q = 0; q < n; q++) { const float a0 = 2 * PI * q / n, a1 = 2 * PI * (q + 1) / n; const vec3 c{s * .98f + e, .034f, .41f}; k.tri(c, c + vec3{std::cos(a1), 0, std::sin(a1)} * .062f, c + vec3{std::cos(a0), 0, std::sin(a0)} * .062f, g); } } }
        const vec3 c{.90f, .016f, 1.72f}; const Mat r = k.use(REDS); const int n = l ? 12 : 28; for (int q = 0; q < n; q++) { const float a0 = 2 * PI * q / n, a1 = 2 * PI * (q + 1) / n; k.tri(c, c + vec3{std::cos(a1), 0, std::sin(a1)} * .125f, c + vec3{std::cos(a0), 0, std::sin(a0)} * .125f, r); } k.letters(c + vec3{0, .004f, -.085f}, PI, "1", .17f, WHITES, 0, 1, 0); });
    const int tail = k.thing("lampcar_tail", {40, 160}, [&](int) { k.soft(true); for (int s : {-1, 1}) k.slab({s * 1.05f - .05f, .004f, 1.94f}, {s * 1.05f + .05f, .03f, 2.02f}, TAIL); });
    for (int s : {-1, 1}) for (int c = 0; c < CARS; c++) { const float x = xc + s * track, y = front - HL - c * PITCH; k.put(body, {x, y, P}, 0);
        for (int e : {-1, 1}) { if (e == s) { for (int h = 0; h < 2; h++) k.put(leaf[h], {x + e * W, y, P}, e > 0 ? 0 : PI); } } 
        // the other side: leaves that never open
        for (int h = 0; h < 2; h++) { const int shut = k.thing(h ? "lampcar_shutb" : "lampcar_shuta", {14, 45}, [&](int l) { k.soft(true); (void)l; for (float d : {-DOOR, 0.f, DOOR}) { const float a = h ? d : d - DW, b = a + DW, u = a + .12f, v = b - .12f; const Mat m = k.use(SKIN); const auto pane = [&](float y0, float y1, float z0, float z1) { k.quad({-.020f, y0, z0}, {-.020f, y1, z0}, {-.020f, y1, z1}, {-.020f, y0, z1}, m); }; pane(a, b, .01f, .92f); pane(a, b, 1.72f, TOP); pane(a, u, .92f, 1.72f); pane(v, b, .92f, 1.72f); } }); k.put(shut, {x - s * W, y, P}, s > 0 ? PI : 0); }
        if (c == (s > 0 ? 0 : CARS - 1)) k.put(head, {x, y + s * HL, P}, s > 0 ? 0 : PI); if (c == (s > 0 ? CARS - 1 : 0)) k.put(tail, {x, y - s * HL, P}, s > 0 ? PI : 0); }
}
}
