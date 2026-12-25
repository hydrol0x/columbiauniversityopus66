// Printed sheets behind the glass of the poster cases on Dodge and Pulitzer (38 to 88 s): pictures that look like photographs and prints from a few steps away. Everything on them is our own:
// each picture is a small colour function drawn as a mesh with a colour at every corner, each title an invented one. From the film come only the colours, how busy a sheet is and where it hangs.
#include "campus.h"
#include "lettering.h"
namespace {
float h2(int x, int y, int s) { uint32_t h = uint32_t(x) * 374761393u + uint32_t(y) * 668265263u + uint32_t(s) * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; return float((h ^ (h >> 16)) & 0xffff) / 65535.f; }
float vn(float x, float y, int s) { int i = int(std::floor(x)), j = int(std::floor(y)); float a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return (h2(i, j, s) * (1 - a) + h2(i + 1, j, s) * a) * (1 - b) + (h2(i, j + 1, s) * (1 - a) + h2(i + 1, j + 1, s) * a) * b; }
float fb(float x, float y, int s) { return .55f * vn(x, y, s) + .28f * vn(x * 2.1f, y * 2.1f, s + 7) + .17f * vn(x * 4.3f, y * 4.3f, s + 13); }
float st(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
vec3 mx(vec3 a, vec3 b, float k) { return a * (1 - k) + b * k; }
enum { STAGE, HILLS, CROWD, BURST, HEADS, DOTS, BANDS, PAINT, CARDS, PAGE, STROKE, SPLASH, STREET, NIGHT, BLOCKS };
struct Sheet { int p; vec3 a, b, c; const char* t[3]; int face; float cap, x, z; vec3 ink; int al; float pz; };      // picture, three colours, title lines, their type, place (parts of the width and height) and colour, and the height under which the sheet is plain in colour a
vec3 pic(const Sheet& q, int s, float u, float v) {                          // u to the right, v up, both 0 to 1
    const float X = u, Y = v * 1.3f; switch (q.p) {
    case STAGE: { float g = 0; for (int k = 0; k < 3; k++) { float c = .2f + .3f * k + .1f * h2(k, 1, s), w = .06f + (1 - v) * .16f; g += .5f * std::exp(-(u - c - (1 - v) * .1f * (k - 1)) * (u - c - (1 - v) * .1f * (k - 1)) / (w * w)); } vec3 r = mx(q.a, q.b, clampf(g * (.4f + .6f * v), 0, 1)); float f = 0; for (int k = 0; k < 5; k++) { float c = .1f + .2f * k + .08f * h2(k, 3, s), h = .26f + .14f * h2(k, 5, s), d = std::fabs(u - c) / .06f; f = std::max(f, st(h + .03f, h - .03f, v) * st(1.2f, .7f, d)); f = std::max(f, st(1.2f, .8f, std::hypot((u - c) / .035f, (v - h - .045f) / .032f))); } return mx(r, q.c, f * .85f); }
    case HILLS: { vec3 r = mx(q.b, q.a, st(.35f, 1, v) ) + vec3{1, 1, 1} * (.10f * fb(X * 4, Y * 9, s)); for (int k = 0; k < 4; k++) { float h = .62f - .13f * k + .16f * (fb(X * (2.f + k), k * 3.1f, s + k) - .5f); r = mx(r, mx(q.b, q.c, .25f + .25f * k) * (.8f + .5f * fb(X * 14, Y * 14, s + k)), st(h + .012f, h - .012f, v)); } return r; }
    case CROWD: { vec3 r = q.a * (.75f + .5f * fb(X * 5, Y * 5, s)); for (int k = 0; k < 7; k++) { float c = .5f + (k - 3) * .13f + .05f * (h2(k, 2, s) - .5f), top = .62f + .20f * h2(k, 4, s) - .02f * (k & 1); vec3 cl = mx(q.b, q.c, h2(k, 6, s)); float body = st(.115f, .085f, std::fabs(u - c) * (v > top - .10f ? 1.5f : 1.f)) * st(top + .01f, top - .02f, v); r = mx(r, cl * (.7f + .6f * fb(X * 12, Y * 12, s + k)), body); r = mx(r, mx(q.c, vec3{.86f, .70f, .60f}, .5f) * (.7f + .5f * (u - c + .06f) / .12f), st(1.1f, .85f, std::hypot((u - c) / .048f, (v - top - .040f) / .048f))); } return r; }
    case BURST: { float a = std::atan2(v - .52f, (u - .5f) * .76f), r = std::hypot((u - .5f), (v - .52f) * 1.3f), k = std::pow(std::fabs(std::cos(a * 17)), 6.f) * st(.20f, .27f, r) * st(.55f + .1f * std::sin(a * 9), .40f, r); return mx(mx(q.a, q.b, st(.6f, 0, r)), q.c, k); }
    case DOTS: { vec3 r = q.a; for (int k = 0; k < 40; k++) { float cx = h2(k, 1, s), cy = .74f + .26f * std::pow(h2(k, 2, s), .8f) * (1 - .5f * std::fabs(cx - .5f)), R = .012f + .022f * h2(k, 3, s); static const vec3 P[5] = {{.95f, .80f, .20f}, {.20f, .60f, .85f}, {.95f, .95f, .92f}, {.95f, .50f, .20f}, {.35f, .70f, .35f}}; r = mx(r, P[k % 5], st(1.2f, .8f, std::hypot(u - cx, (v - cy) * 1.3f) / R)); } return r; }
    case BANDS: { float t = v + .05f * (fb(X * 3, Y * 3, s) - .5f); vec3 r = mx(q.a, q.b, st(.25f, .52f, t)); return mx(r, q.c, st(.55f, .80f, t)) * (.9f + .2f * fb(X * 2, Y * 26, s)); }
    case PAINT: { float w = fb(X * 3, Y * 3, s) * 2.6f, k = fb(X * 3.4f + w, Y * 2.6f - w, s + 21); vec3 r = mx(q.a, q.b, st(.36f, .52f, k)); return mx(r, q.c, st(.56f, .70f, k)) * (.8f + .4f * fb(X * 16, Y * 16, s)); }
    case PAGE: { vec3 r = q.a * (.95f + .06f * fb(X * 3, Y * 3, s)); return mx(r, q.b, st(.0f, .02f, .24f - v - u * .55f)); }
    case STROKE: { float t = v - .12f * (u - .5f); vec3 r = q.a * (.8f + .5f * fb(X * 2, Y * 7, s)); r = mx(r, q.b * (.93f + .08f * fb(X * 6, Y * 6, s)), st(.20f, .215f, t) * st(.80f, .785f, t)); return mx(r, vec3{.78f, .56f, .18f}, st(.016f, .008f, std::fabs(v - .715f + .05f * (u - .5f))) * st(.24f, .27f, u) * st(.78f, .72f, u)); }
    case SPLASH: { vec3 r = q.a * (.85f + .25f * v); float d = std::fabs(u - .52f) / (.05f + .55f * st(.42f, .05f, v)), k = st(1.2f, .7f, d + .7f * (fb(X * 7, Y * 7, s) - .5f)) * st(.48f, .34f, v); r = mx(r, q.b, k); return mx(r, q.c, st(.60f, .66f, fb(X * 9, Y * 9, s + 4)) * k * .7f); }
    case STREET: { float k = .30f + .5f * fb(X * 2.2f, Y * 1.6f, s); vec3 r = mx(q.a, q.b, k); for (int i = 0; i < 6; i++) { float x0 = .17f * i, h = .52f + .40f * h2(i, 1, s), in = st(-.005f, .01f, u - x0) * st(.165f, .15f, u - x0) * st(h + .01f, h - .01f, v), win = std::sin(u * 150 + i) > .1f && std::sin(v * 95) > 0 ? .35f : 0; r = mx(r, mx(q.a, q.b, .18f + .5f * h2(i, 2, s) + win * .5f), in); } for (int i = 0; i < 4; i++) { float c = .15f + .24f * i + .06f * h2(i, 7, s), t = .30f + .10f * h2(i, 8, s); r = mx(r, q.c * (.6f + .6f * h2(i, 9, s)), std::max(st(.05f, .035f, std::fabs(u - c)) * st(t, t - .02f, v), st(1.1f, .85f, std::hypot((u - c) / .026f, (v - t - .02f) / .026f)))); } return r; }
    case NIGHT: { vec3 r = q.a * (.7f + .5f * fb(X * 3, Y * 3, s)); r = r + q.b * (.8f * std::pow(fb(X * 2.2f + 3, Y * 1.4f, s + 2), 3.f)) + q.c * (.9f * std::pow(fb(X * 1.8f, Y * 2.0f + 5, s + 9), 4.f)); return r + vec3{.7f, .75f, .8f} * (h2(int(u * 60), int(v * 84), s) > .994f ? .35f : 0.f); }
    case HEADS: case CARDS: return q.a;      // drawn as shapes
    default: { int i = int(u * 3), j = int(v * 4); float k = h2(i, j, s); vec3 g = k < .25f ? q.a : k < .5f ? q.b : k < .75f ? q.c : mx(q.a, vec3{.92f, .74f, .22f}, .7f); return g * (.72f + .5f * fb(X * 9, Y * 9, s + i + 5 * j)); }
    } }
const vec3 WH{.88f, .88f, .85f}, DK{.10f, .11f, .13f};
const Sheet S[] = {
    // Pulitzer, in the order of the film from the Broadway end
    {NIGHT, {.13f, .16f, .20f}, {.25f, .34f, .44f}, {.30f, .28f, .26f}, {"LISTEN", "WANDER", "WRITE"}, T_GEO, .085f, .5f, .74f, WH, 0, 0},
    {BURST, {.03f, .07f, .24f}, {.06f, .16f, .42f}, {.50f, .66f, .86f}, {"Open Doors", "Open", "Questions"}, T_GILL, .070f, .5f, .60f, {.62f, .80f, .95f}, 0, 0},
    {NIGHT, {.05f, .05f, .08f}, {.50f, .18f, .52f}, {.10f, .48f, .40f}, {"Night Desk", "", ""}, T_HELV, .062f, .10f, .86f, WH, -1, 0},
    {CARDS, {.04f, .14f, .46f}, {.56f, .08f, .14f}, {.62f, .76f, .10f}, {"NINE VOICES, NINE EVENINGS", "", ""}, T_GILLB, .052f, .5f, .90f, WH, 0, 0},
    {HEADS, {.10f, .30f, .42f}, {.60f, .62f, .60f}, {.84f, .85f, .85f}, {"The People of the Paper", "", ""}, T_GILL, .050f, .5f, .56f, DK, 0, 0},
    {BLOCKS, {.62f, .08f, .12f}, {.06f, .18f, .46f}, {.80f, .80f, .80f}, {"Fine Print", "", ""}, T_SERIF, .080f, .10f, .90f, WH, -1, 0},
    {BLOCKS, {.08f, .18f, .36f}, {.70f, .26f, .10f}, {.20f, .46f, .56f}, {"CITY DESK", "", ""}, T_GEO, .070f, .5f, .50f, WH, 0, 0},
    {PAGE, {.66f, .67f, .66f}, {.60f, .61f, .60f}, WH, {"Calendar", "", ""}, T_SERIF, .055f, .10f, .90f, {.36f, .37f, .38f}, -1, 0},
    {STROKE, {.05f, .16f, .40f}, {.80f, .81f, .78f}, {.07f, .09f, .15f}, {"", "", ""}, T_SERIF, .06f, .5f, .9f, WH, 0, 0},
    {SPLASH, {.17f, .07f, .42f}, {.86f, .84f, .90f}, {.42f, .26f, .66f}, {"Small Worlds", "Under Glass", ""}, T_GILLB, .066f, .09f, .90f, {.84f, .80f, .94f}, -1, 0},
    {STREET, {.10f, .10f, .11f}, {.72f, .73f, .74f}, {.06f, .06f, .07f}, {"FIRST LIGHT", "", ""}, T_GEO, .060f, .5f, .92f, WH, 0, 0},
    {CROWD, {.10f, .34f, .50f}, {.60f, .22f, .18f}, {.12f, .20f, .42f}, {"The Long Table", "", ""}, T_GILLB, .072f, .5f, .24f, WH, 0, .30f},
    {HILLS, {.52f, .62f, .68f}, {.36f, .46f, .46f}, {.05f, .10f, .10f}, {"Water Lines", "", ""}, T_SERIF, .075f, .10f, .90f, WH, -1, 0},
    // Dodge, from the west (46, 48 s)
    {HILLS, {.42f, .68f, .86f}, {.62f, .78f, .88f}, {.08f, .22f, .40f}, {"New Writing", "", ""}, T_SERIF, .090f, .10f, .88f, DK, -1, .22f},
    {STAGE, {.05f, .16f, .30f}, {.78f, .58f, .16f}, {.03f, .03f, .05f}, {"RIVER", "SONGS", ""}, T_GEO, .092f, .09f, .52f, {.86f, .82f, .70f}, -1, .30f},
    {HILLS, {.40f, .72f, .30f}, {.24f, .52f, .10f}, {.03f, .20f, .04f}, {"Field Notes", "", ""}, T_GILL, .086f, .10f, .42f, WH, -1, .22f},
    {CROWD, {.42f, .42f, .41f}, {.16f, .16f, .16f}, {.60f, .60f, .59f}, {"", "", ""}, T_ROMAN, .05f, .5f, .9f, WH, 0, 0},
    {HILLS, {.74f, .66f, .52f}, {.60f, .36f, .20f}, {.16f, .24f, .08f}, {"", "Open Studio", ""}, T_SERIF, .060f, .10f, .46f, {.36f, .28f, .50f}, -1, .46f},
    {DOTS, {.60f, .04f, .12f}, WH, WH, {"OUT LOUD", "", ""}, T_GEO, .088f, .5f, .58f, WH, 0, 0},
    {BLOCKS, {.05f, .08f, .30f}, {.05f, .40f, .38f}, {.30f, .24f, .10f}, {"", "", ""}, T_GEO, .05f, .5f, .5f, WH, 0, 0},
    {PAGE, {.82f, .82f, .80f}, {.36f, .10f, .46f}, WH, {"rest,", "read,", "begin"}, T_SERIF, .130f, .09f, .86f, DK, -1, 0},
    {PAINT, {.08f, .44f, .66f}, {.62f, .84f, .90f}, {.04f, .16f, .32f}, {"THE LONG TAKE", "", ""}, T_GEO, .062f, .10f, .90f, WH, -1, 0},
    {BANDS, {.62f, .10f, .12f}, {.80f, .66f, .28f}, {.22f, .52f, .46f}, {"Late Light", "", ""}, T_GILL, .085f, .10f, .88f, WH, -1, 0},
    {STAGE, {.20f, .03f, .06f}, {.70f, .20f, .16f}, {.05f, .02f, .03f}, {"Two Acts", "", ""}, T_SERIF, .095f, .5f, .84f, WH, 0, 0},
    {BLOCKS, {.10f, .12f, .10f}, {.76f, .78f, .70f}, {.24f, .30f, .24f}, {"Print Fair", "", ""}, T_GILLB, .070f, .10f, .90f, WH, -1, 0},
    {PAINT, {.80f, .84f, .86f}, {.62f, .74f, .84f}, {.30f, .46f, .66f}, {"Quartet", "in Two Rooms", ""}, T_SERIF, .080f, .10f, .88f, DK, -1, 0},
    {STREET, {.06f, .18f, .36f}, {.50f, .72f, .86f}, {.04f, .08f, .16f}, {"SMALL STAGES", "", ""}, T_GEO, .066f, .10f, .90f, WH, -1, 0},
    {NIGHT, {.05f, .05f, .07f}, {.60f, .34f, .16f}, {.18f, .26f, .52f}, {"Readings at Six", "", ""}, T_SERIF, .070f, .5f, .86f, WH, 0, 0},
    {BANDS, {.06f, .44f, .62f}, {.70f, .82f, .84f}, {.62f, .12f, .20f}, {"SOUND ROOM", "", ""}, T_GEO, .075f, .5f, .52f, DK, 0, 0},
    {PAGE, {.80f, .81f, .78f}, {.76f, .30f, .14f}, WH, {"Colour", "and Form", ""}, T_GILL, .105f, .09f, .84f, DK, -1, 0},
    {PAINT, {.56f, .58f, .50f}, {.80f, .80f, .72f}, {.28f, .34f, .30f}, {"After the Rain", "", ""}, T_SERIF, .070f, .10f, .90f, DK, -1, 0},
    {HILLS, {.80f, .78f, .72f}, {.62f, .60f, .54f}, {.22f, .24f, .26f}, {"Notes from the City", "", ""}, T_GILL, .058f, .10f, .91f, DK, -1, .20f},
};
Tint tn(vec3 c) { auto g = [](float v) { return uint8_t(clampf(std::max(0.f, v) * .94f, 0, .80f) * 255); }; return {g(c.x), g(c.y), g(c.z)}; }
}  // namespace
void sheet(MeshBuilder& b, int k, int l, float x0, float x1, float z0, float z1, float y) {
    const Sheet& q = S[size_t(k) % (sizeof(S) / sizeof(S[0]))]; const bool tiles = S[size_t(k) % (sizeof(S) / sizeof(S[0]))].p == BLOCKS, heads = S[size_t(k) % (sizeof(S) / sizeof(S[0]))].p == HEADS, cards = S[size_t(k) % (sizeof(S) / sizeof(S[0]))].p == CARDS, flat = heads || cards; const int N = flat ? 1 : l == 0 ? 33 : l == 1 ? 12 : tiles ? 3 : 4, R = flat ? 1 : l == 0 ? 44 : l == 1 ? 16 : tiles ? 4 : 6; const float W = x1 - x0, H = z1 - z0; const float pz = q.pz; 
    auto C = [&](float u, float v) { return tn(v < pz ? q.a * (q.p == HILLS && q.a.x > .7f ? 1.05f : .85f) : pic(q, 11 + k * 17, u, (v - pz) / (1 - pz))); };
    for (int j = 0; j < R; j++) for (int i = 0; i < N; i++) { const float u0 = float(i) / N, u1 = float(i + 1) / N, v0 = float(j) / R, v1 = float(j + 1) / R; const size_t n = b.v.size(); b.quad({x0 + W * u0, y, z0 + H * v0}, {x0 + W * u1, y, z0 + H * v0}, {x0 + W * u1, y, z0 + H * v1}, {x0 + W * u0, y, z0 + H * v1}, M_PAINT);
        const vec2 p[4] = {{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}}; const vec2 mid{(u0 + u1) / 2, (v0 + v1) / 2}; for (size_t e = n; e < b.v.size(); e++) { vec2 g = b.v.size() - n != 4 ? mid : p[e - n]; if (tiles) g = {g.x + (mid.x - g.x) * .06f, g.y + (mid.y - g.y) * .06f}; const Tint t = flat ? tn(heads ? q.c : q.a) : C(g.x, g.y); b.v[e].c[0] = t.r; b.v[e].c[1] = t.g; b.v[e].c[2] = t.b; } }
    auto quad = [&](float u0, float v0, float u1, float v1, vec3 c, float d) { b.tint = tn(c); b.quad({x0 + W * u0, y - d, z0 + H * v0}, {x0 + W * u1, y - d, z0 + H * v0}, {x0 + W * u1, y - d, z0 + H * v1}, {x0 + W * u0, y - d, z0 + H * v1}, M_PAINT); };
    auto person = [&](float u0, float v0, float u1, float v1, int e, vec3 coat, vec3 skin, vec3 hair) { if (l == 2) return; const float X = x0 + W * (u0 + u1) / 2, Z = z0 + H * v0, w = W * (u1 - u0), h = H * (v1 - v0), s0 = .9f + .2f * h2(e, 1, k), dx = w * .10f * (h2(e, 2, k) - .5f); const int n = l ? 8 : 14; std::vector<vec3> p; auto oval = [&](float cx, float cz, float rx, float rz, float a, float c, vec3 t, float d) { p.clear(); for (int i = 0; i <= n; i++) { float q = (a + (c - a) * i / n) * PI; p.push_back({X + dx + cx + rx * std::cos(q), y - d, Z + cz + rz * std::sin(q)}); } if (c - a > 1.9f) p.pop_back(); b.tint = tn(t); b.poly(p, M_PAINT); };      // shoulders, hair, face
        const float r = std::min(w, h) * .19f * s0; oval(0, 0, std::min(w * .46f, r * 2.1f), h * .36f, 0, 1, coat, .0008f); oval(0, h * .56f, r * 1.14f, r * 1.32f, 0, 2, hair, .0010f); oval(0, h * .53f, r * .88f, r * 1.14f, 0, 2, skin, .0012f); };
    static const vec3 SK[4] = {{.72f, .52f, .42f}, {.52f, .34f, .25f}, {.78f, .60f, .50f}, {.34f, .22f, .17f}}, HR[3] = {{.08f, .07f, .07f}, {.26f, .16f, .09f}, {.44f, .42f, .40f}};
    if (heads) for (int j = 0; j < 6; j++) for (int i = 0; i < 4; i++) { if (j == 3) continue; const float u0 = (i + .05f) / 4, u1 = (i + .95f) / 4, v0 = (j + .05f) / 6, v1 = (j + .95f) / 6; const int e = i + 7 * j; quad(u0, v0, u1, v1, mx(q.a, q.b, h2(i, j, k)) * (.6f + .7f * h2(i, j, k + 3)), .0004f); person(u0, v0, u1, v1, e, mx(q.a, vec3{.12f, .12f, .15f}, h2(i, j, k + 6)), SK[int(h2(i, j, k + 5) * 3.99f)], HR[int(h2(i, j, k + 8) * 2.99f)]); }
    if (cards) for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { const float u0 = .07f + .30f * i, u1 = u0 + .26f, v0 = .245f + .205f * j, v1 = v0 + .150f; quad(u0, v0, u1, v1, i == 0 && j == 2 ? q.c : q.b, .0004f); person(u0, v0, u1, v1, i + 5 * j, vec3{.16f, .16f, .20f} * (.6f + h2(i, j, 3)), SK[int(h2(i, j, k + 5) * 3.99f)], HR[int(h2(i, j, k + 8) * 2.99f)]); if (l < 2) quad(u0 + .04f, v0 - .028f, u1 - .05f, v0 - .016f, WH * .75f, .0004f); }
    if (q.p == STROKE && l < 2) { auto P = [&](float t) { return vec2{x0 + W * (.40f + .24f * t - .20f * std::sin(t * 3.1f) * (1 - t)), z0 + H * (.66f - .36f * t + .05f * std::sin(t * 6))}; }; const int n = l ? 8 : 22; b.tint = tn(q.c); for (int i = 0; i < n; i++) { float t0 = float(i) / n, t1 = float(i + 1) / n; vec2 a = P(t0), c = P(t1), d = normalize(c - a); auto hw = [&](float t) { return W * (.010f + .022f * std::sin(PI * std::min(1.f, t * 1.05f)) + .006f * vn(t * 9, 2, k)); }; vec2 m{-d.y, d.x}; float h0 = hw(t0), h1 = hw(t1); b.quad({a.x - m.x * h0, y - .0008f, a.y - m.y * h0}, {c.x - m.x * h1, y - .0008f, c.y - m.y * h1}, {c.x + m.x * h1, y - .0008f, c.y + m.y * h1}, {a.x + m.x * h0, y - .0008f, a.y + m.y * h0}, M_PAINT); } }
    float z = z0 + H * q.z; Type t; t.face = q.face; t.cap = W * q.cap; t.ink = tn(q.ink); t.m = M_PAINT; t.lod = l; t.align = q.al; for (auto* s : q.t) { if (*s) { Type f = t; f.sx = std::min(1.f, W * (q.al ? .82f : .88f) / std::max(.01f, typeWidth(s, t))); type(b, ahead(x0 + W * q.x, y - .0016f, z), s, f); } z -= W * q.cap * (k == 0 ? 2.6f : 1.45f); }
    if (l < 2 && q.p != CROWD && q.p != HEADS && k != 8 && k != 19) { Type u = t; u.face = T_GILL; u.lod = 2; u.cap = W * .024f; u.align = -1; const vec3 g = q.p == PAGE ? vec3{.42f, .42f, .44f} : pz > .2f && q.a.x > .4f ? DK : WH * .8f; u.ink = tn(g); static const char* L[5] = {"a line that says when and where it is", "doors open at the usual hour of the day", "free and open to all who come by", "ask for a seat at the desk", "the hall on the ground floor"}; const int n = q.p == PAGE ? 5 : 3; for (int e = 0; e < n; e++) type(b, ahead(x0 + W * .09f, y - .0012f, z0 + H * ((q.p == PAGE ? .46f : .10f) - (q.p == PAGE ? .050f : .030f) * e)), L[(e + k) % 5], u); }
    b.tint = {};
}
