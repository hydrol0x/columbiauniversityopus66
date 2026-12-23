// Tables and chairs outdoors. Models: tools/blender/tables.py. Places come from the 4K films: a point on the ground under each table, seen in solved frames
// (the second stands beside each group). Chairs are left a little out of line, as people leave them.
#include "campus.h"
namespace {
struct At { float x, y, deg; };
void put(World& w, const char* n, float x, float y, float deg) { if (w.proto(n) >= 0) w.put(n, {x, y, w.groundZ(x, y)}, deg * PI / 180); }
float jit(float x, float y, float a) { float s = std::sin(x * 12.9898f + y * 78.233f + a * 37.719f) * 43758.55f; return (s - std::floor(s)) * 2 - 1; }
// long table of weathered boards with its two loose benches; deg 0: long side along Y
void picnic(World& w, float x, float y, float deg, float gap = .53f) {
    put(w, "tb_plank", x, y, deg); const float a = deg * PI / 180, c = std::cos(a), s = std::sin(a);
    for (int e : {-1, 1}) { const float u = e * (gap + .035f * jit(x, y, e)), v = .07f * jit(x, y, e + 5.f); put(w, "tb_pbench", x + u * c - v * s, y + u * s + v * c, deg + 1.6f * jit(x, y, e + 9.f)); }
}
// round table on bent bars; each chair stands in the direction given (degrees, 0 = +X), its back turned to the outside, drawn out by the metres after it
struct Chair { float dir, out; };
void cafe(World& w, float x, float y, float deg, std::initializer_list<Chair> ch) {
    put(w, "tb_cafe", x, y, deg); for (const Chair& k : ch) { const float a = k.dir * PI / 180, r = .52f + k.out; put(w, "tb_chair", x + r * std::cos(a), y + r * std::sin(a), k.dir - 90 + 9 * jit(x, y, k.dir)); }
}
void build(World& w) {
    for (auto& P : w.protos) if (P.name.compare(0, 3, "tb_") == 0) for (auto& l : P.lod) for (auto& v : l.v) if (v.mat == M_IRON || v.mat == M_WOOD) v.ex[3] = 1;      // gbuffer.frag: powder coat with dust, scuffs and dried drops
    // round tables with three strap seats
    for (At q : {
        At{-41.2f, 153.0f, 35}, {-40.4f, 165.6f, 50}, {-60.4f, 153.1f, 10}, {-66.2f, 153.6f, 80}, {-58.5f, 165.4f, 30}, {-66.4f, 165.0f, 65},      // Pupin plaza: feb21 608, tour 520 and 526, kid 936 and 942
        {-11.39f, 154.12f, 55}, {33.4f, 145.6f, 20}, {30.6f, 147.6f, 50}, {62.2f, 64.6f, 15}, {35.25f, 184.10f, 78}, {35.72f, 175.80f, 62}, {20.6f, 150.1f, 12}, {35.4f, 177.6f, 70}, {32.4f, 180.0f, 25}, {47.1f, 134.2f, 15}, {47.1f, 129.35f, 50}, {38.3f, 134.6f, 20}, {38.6f, 131.6f, 0},      // 552; 600 to 648
        {84.6f, 45.6f, 17}, {84.6f, 36.12f, 17}, {90.1f, 42.6f, 12}, {90.5f, 36.9f, 34}, {80.9f, 35.8f, 28}, {80.8f, 43.4f, 6}, {99.0f, 46.6f, 12}, {75.4f, 56.0f, 17},      // courts of the chapel
        {56.4f, -61.1f, 10}, {60.1f, -61.1f, 50}, {63.8f, -61.1f, 80}, {67.5f, -61.1f, 20}, {60.3f, -69.6f, 60}, {65.8f, -69.6f, 5}, {71.2f, -69.6f, 40}, {75.6f, -69.6f, 90}, {102.9f, -64.2f, 30}, {102.1f, -70.6f, 70}, {107.1f, -64.2f, 0}, {106.3f, -70.6f, 100},      // terrace of Kent and Philosophy
        {151.6f, -16.2f, 20}, {167.8f, -15.9f, 60}, {178.7f, -19.4f, 90}, {184.6f, -19.6f, 10}, {189.2f, -19.4f, 50}, {177.4f, 7.4f, 30}, {178.0f, 4.6f, 70}, {177.8f, .4f, 0}, {178.0f, -2.6f, 100}, {182.7f, -5.0f, 45}, {191.6f, -4.6f, 80}, {195.0f, -4.9f, 15},
        {211.6f, 10, 0}, {211.6f, 3.6f, 40}, {211.6f, -2.6f, 80}, {211.6f, -10, 20}, {218.6f, 10, 60}, {218.6f, 3.6f, 100}, {218.6f, -2.6f, 10}, {218.6f, -10, 50}, {204.4f, 12, 30}, {204.4f, 5, 90},      // terrace of the International Affairs building
        {83.0f, -156.6f, 0}, {82.9f, -161.0f, 69}, {82.8f, -169.2f, 0}, {83.3f, -175.8f, 52}, {88.2f, -157.8f, 104}, {88.9f, -169.2f, 35}, {88.8f, -175.6f, 87}, {88.2f, -215.4f, 18}, {88.2f, -211.4f, 70}, {83.3f, -216.6f, 1}, {83.4f, -212.4f, 53}, {83.5f, -206.4f, 105},      // courts before Hamilton and Hartley
        {-50.9f, -205.2f, 20}, {-52.6f, -211.9f, 80}, {-52.6f, -221.0f, 40}, {-52.6f, -224.2f, 0}, {-52.6f, -230.5f, 60},                         // before Lerner Hall
        {-58.7f, -139.0f, 30}, {-63.4f, -138.85f, 70}, {-68.1f, -138.65f, 10}}) put(w, "tb_strap3", q.x, q.y, q.deg);      // 1880: under the south wall of Pulitzer Hall
    // boards on black frames: Pupin plaza (536), Revson plaza (976 to 1048, 1184)
    for (At q : {At{-33.1f, 163.0f, 90}, {-32.9f, 169.4f, 91}, {-33.4f, 175.6f, 89}}) picnic(w, q.x, q.y, q.deg);
    for (float y : {-27.6f, -31.0f, -33.1f, -38.1f, -43.0f, -45.1f}) picnic(w, 123.4f, y, 90 + 1.5f * std::sin(y)); for (vec2 q : {vec2{124.6f, -16.6f}, vec2{128.6f, -15.6f}, vec2{132.8f, -16.2f}, vec2{136.4f, -15.4f}}) picnic(w, q.x, q.y, 90 + 8 * std::sin(q.x)); for (vec2 q : {vec2{128.9f, -67.6f}, vec2{132.6f, -67.4f}, vec2{136.6f, -67.8f}, vec2{140.6f, -67.4f}, vec2{143.8f, -67.8f}, vec2{124.9f, -66.8f}}) picnic(w, q.x, q.y, 6 * std::sin(q.x * 3));
    // round tables with loose armchairs: setts before Greene Hall (1072 to 1088, 1144), Furnald's garden (1912), the glass link (1920)
    cafe(w, 151.4f, -44.6f, 10, {{80, .1f}, {-60, .2f}}); cafe(w, 151.3f, -34.4f, 40, {{0, .15f}, {200, .1f}}); cafe(w, 151.4f, -29.4f, 70, {{20, .2f}}); cafe(w, 151.2f, -39.4f, 0, {{-100, .1f}, {80, .15f}, {-10, .3f}}); cafe(w, 151.5f, -52.6f, 30, {{-110, .1f}, {40, .2f}});
    cafe(w, -80.72f, -156.0f, 20, {{-20, .22f}, {-143, .22f}}); cafe(w, -80.80f, -164.5f, 50, {{17, .22f}, {-52, .22f}, {-138, .22f}}); cafe(w, -91.95f, -161.55f, 0, {{225, .32f}, {-86, .4f}}); cafe(w, -97.4f, -138.6f, 34, {{180, .1f}, {-60, .2f}});
}
static Own reg({}, build, 1);
}
