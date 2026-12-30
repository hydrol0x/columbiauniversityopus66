// Tables and chairs outdoors. Models: tools/blender/tables.py. Places come from the 4K films: a point on the ground under each table, seen in solved frames
// (the second stands beside each group). Chairs are left a little out of line, as people leave them.
#include "campus.h"
namespace {
struct At { float x, y, deg; };
void put(World& w, const char* n, float x, float y, float deg, Tint t = {}) { if (w.proto(n) >= 0) w.put(n, {x, y, w.groundZ(x, y)}, deg * PI / 180, 0, 0, t); }
float jit(float x, float y, float a) { float s = std::sin(x * 12.9898f + y * 78.233f + a * 37.719f) * 43758.55f; return (s - std::floor(s)) * 2 - 1; }
// long table of weathered boards with its two loose benches; deg 0: long side along Y
void picnic(World& w, float x, float y, float deg, float gap = .70f, Tint t = {}) {
    put(w, "tb_plank", x, y, deg, t); const float a = deg * PI / 180, c = std::cos(a), s = std::sin(a);
    for (int e : {-1, 1}) { const float u = e * (gap + .035f * jit(x, y, e)), v = .07f * jit(x, y, e + 5.f); put(w, "tb_pbench", x + u * c - v * s, y + u * s + v * c, deg + 1.6f * jit(x, y, e + 9.f), t); }
}
// round table on bent bars; each chair stands in the direction given (degrees, 0 = +X), its back turned to the outside, drawn out by the metres after it
struct Chair { float dir, out; };
void cafe(World& w, float x, float y, float deg, std::initializer_list<Chair> ch) {
    put(w, "tb_cafe", x, y, deg); for (const Chair& k : ch) { const float a = k.dir * PI / 180, r = .52f + k.out; put(w, "tb_chair", x + r * std::cos(a), y + r * std::sin(a), k.dir - 90 + 9 * jit(x, y, k.dir)); }
}
void build(World& w) {
    for (auto& P : w.protos) if (P.name.compare(0, 3, "tb_") == 0) for (auto& l : P.lod) for (auto& v : l.v) if (v.mat == M_IRON || v.mat == M_WOOD) { v.ex[3] = 1; if (v.mat == M_WOOD) v.ex[1] = 255; }      // gbuffer.frag: powder coat with dust, scuffs and dried drops
    // round tables with three strap seats
    for (At q : {
        At{-41.1f, 152.75f, 35}, {-41.2f, 143.55f, 75}, {-41.2f, 163.3f, 50}, {-58.75f, 152.8f, 10}, {-65.95f, 152.9f, 80}, {-60.2f, 164.3f, 30}, {-66.55f, 163.9f, 65}, {-84.95f, 153.3f, 40}, {-84.95f, 162.5f, 85}, {-71.0f, 173.5f, 20}, {-32.2f, 141.95f, 35},      // Pupin plaza: drone1:184 seen from straight above; tour 520, 526; kid 936, 942
        {-58.85f, 71.95f, 12}, {-65.25f, 71.95f, 40}, {-71.75f, 71.95f, 70}, {-52.6f, 77.6f, 25}, {-52.4f, 85.5f, 80}, {55.0f, 77.9f, 40}, {53.55f, 81.4f, 10}, {53.5f, 87.6f, 55}, {53.6f, 94.0f, 95}, {-108.0f, 65.6f, 25}, {-112.8f, 71.6f, 70},                                                                                      // under the south front of Havemeyer: 430
        {-7.4f, 154.6f, 55}, {20.0f, 150.3f, 12},                                                                                                                  // north of Uris: 550, 568, kid 1138
        {35.2f, 184.1f, 78}, {35.6f, 180.4f, 30}, {35.6f, 176.0f, 62}, {32.72f, 171.6f, 90}, {38.9f, 129.8f, 20}, {38.75f, 133.9f, 45}, {38.8f, 138.4f, 75}, {46.76f, 133.9f, 95}, {46.75f, 129.3f, 65},          // engineering walk: 600, 636, 648, 704 to 708
        {60.3f, 65.0f, 100}, {67.8f, 64.9f, 40}, {60.4f, 71.9f, 0}, {67.6f, 71.8f, 65}, {108.5f, 71.5f, 25}, {116.5f, 71.9f, 80}, {116.5f, 65.9f, 10}, {105.0f, 65.4f, 55}, {74.5f, 58.2f, 100},      // between Avery and Schermerhorn: 744, 748, 798, 804, 826
        {90.3f, 36.45f, 90}, {89.85f, 43.0f, 75}, {82.4f, 37.15f, 90}, {81.9f, 43.45f, 30}, {98.65f, 45.65f, 60},                                                          // courts of the chapel: 832, 842 to 852
        {58.4f, -63.4f, 50}, {63.7f, -62.95f, 85}, {69.4f, -62.8f, 20}, {60.2f, -69.6f, 5}, {69.6f, -70.0f, 40}, {74.6f, -69.4f, 90}, {103.5f, -62.8f, 30}, {109.1f, -63.1f, 60}, {102.8f, -70.6f, 70},      // Kent: 1200 to 1240, kid 2080, 2086
        {151.0f, -16.4f, 20}, {160.3f, -16.1f, 90}, {165.9f, -16.1f, 60},      // tour 1100 to 1110; none stands behind the raised lawn any more (kid 1952, 1968)
        {204.1f, -33.9f, 75}, {204.1f, -40.1f, 20}, {204.3f, -46.5f, 55}, {204.3f, -54.9f, 95}, {195.2f, -34.4f, 40},      // before the east side of the Law School: drone 270
        {83.3f, -157.0f, 0}, {82.9f, -161.6f, 69}, {83.1f, -167.6f, 0}, {88.4f, -158.2f, 104}, {88.3f, -166.2f, 35}, {88.3f, -172.0f, 87}, {87.8f, -177.6f, 20},      // before Hartley: 1392, 1400
        {75.2f, -213.25f, 25} /* photograph of 3 Nov 2026 */, {88.1f, -211.0f, 18}, {88.1f, -215.6f, 70}, {88.2f, -220.8f, 105}, {82.8f, -213.3f, 1}, {82.9f, -216.4f, 53}, {84.45f, -221.2f, 40},                                                   // before Wallach and John Jay: 1520 to 1538
        {-52.0f, -202.5f, 20}, {-51.75f, -208.3f, 80}, {-51.45f, -214.2f, 40}, {-51.4f, -220.2f, 0}, {-51.5f, -226.0f, 60},                         // before Lerner Hall, in a row (210 to 220)
        {-58.7f, -139.0f, 30}, {-63.4f, -138.85f, 70}, {-68.1f, -138.65f, 10}}) put(w, "tb_strap3", q.x, q.y, q.deg);      // 1880: under the south wall of Pulitzer Hall
    // boards on black frames: Pupin plaza (536), Revson plaza (size and places fitted to 978, 980, 984, 986, 1000, 1008, 1180, 1184)
    for (At q : {At{-52.4f, 167.75f, 90}, {-46.6f, 167.9f, 90} /* 27 April 2026, when the second lamp of this row was gone */, {-33.1f, 162.9f, 90}, {-33.1f, 167.8f, 91}, {-33.2f, 172.8f, 89},
        {123.12f, -22.9f, 91}, {123.16f, -28.0f, 89.3f}, {123.2f, -34.5f, 90.3f}, {122.90f, -39.33f, 90}, {124.90f, -39.36f, 90}, {124.0f, -47.65f, 93}}) picnic(w, q.x, q.y, q.deg, .70f /* nearer than that the ends of a bench stood in the legs of the table */, q.y > 100 ? Tint{196, 198, 202} : Tint{206, 209, 216});      // the boards of Pupin plaza, warm in the film of 2021 (536), had weathered to a dark grey by April 2026
    for (At q : {At{123.4f, -55.25f, 0}, {133.6f, -68.65f, -1.6f}}) picnic(w, q.x, q.y, q.deg, .75f, {206, 209, 216});      // only one stands east of the lawn's corner in the autumn film (744 to 756)
    put(w, "tb_chair", -31.6f, 166.4f, -80);      // one left beside them (520, 536)
    // round tables with loose armchairs: setts before Greene Hall (1072 to 1088, 1144), Furnald's garden (1912), the glass link (1920)
    // on the brick terrace west of Uris, with three of the ribbed bins along the wall (drone 442)
    cafe(w, -38.2f, 111.3f, 10, {{88, .10f}}); cafe(w, -38.2f, 108.6f, 40, {{95, .12f}}); cafe(w, -37.7f, 104.5f, 25, {{28, .42f}}); cafe(w, -37.6f, 101.85f, 60, {{48, .30f}}); cafe(w, -37.65f, 98.1f, 5, {{-86, .18f}}); cafe(w, -37.85f, 95.3f, 35, {{152, .22f}, {197, .40f}});
    if (w.proto("trash_campus") >= 0) for (vec2 q : {vec2{-34.62f, 116.8f}, vec2{-34.72f, 105.55f}, vec2{-34.55f, 94.2f}}) w.put("trash_campus", {q.x, q.y, w.groundZ(q.x, q.y)}, PI / 2);
    if (w.proto("trash_campus") >= 0) for (vec2 q : {vec2{54.82f, 75.74f}, vec2{54.86f, 74.80f}, vec2{54.80f, 73.88f}}) w.put("trash_campus", {q.x, q.y, w.groundZ(q.x, q.y)}, PI / 2 + q.y);      // at the west corner of Schermerhorn (kid 1242)
    cafe(w, 150.4f, -53.2f, 30, {{-100, .12f}, {38, .2f}}); cafe(w, 150.8f, -43.3f, 10, {{80, .1f}}); cafe(w, 150.6f, -35.5f, 0, {{-104, .1f}, {74, .12f}, {-14, .3f}}); cafe(w, 151.0f, -28.9f, 70, {{6, .25f}}); cafe(w, 155.5f, -51.35f, 45, {{112, .16f}, {-78, .3f}});
    cafe(w, 77.8f, -151.6f, 20, {{160, .42f}, {62, .40f}});      // before the steps of Hamilton Hall (autumn 2026, 402)
    cafe(w, -80.75f, -156.6f, 20, {{8, .26f}, {93, .16f}}); cafe(w, -80.95f, -163.9f, 50, {{12, .24f}}); cafe(w, -81.0f, -169.0f, 75, {{25, .22f}}); cafe(w, -91.75f, -161.7f, 0, {{-128, .2f}, {168, .16f}}); 
    { const float z = 41.18f; w.put("tb_cafe", {-94.2f, -138.76f, z}, .6f); w.put("tb_chair", {-94.35f, -139.66f, z}, 220 * PI / 180); w.put("tb_chair", {-95.2f, -139.55f, z}, 138 * PI / 180); }      // on the landing of Pulitzer Hall (b_pulitzer.cpp, terrace), which groundZ does not know
    // Terrace between International Affairs and East Campus as it is in the autumn film (2024 or before): six sets in a column 5.2 m apart, five more towards the wall of East Campus, the last along it with a loose bench at its end.
    // From the feet of tables and benches in sept 890, 894 to 912, 942, the pitch of each camera set by the foot of that wall; good to about .3 m, .6 m in the far row. The benches stand .9 to 1 m out (.97 lets one get up and walk away), as people leave them.
    for (At q : {At{212.1f, 15.25f, 90.5f}, {212.15f, 10.3f, 89}, {211.95f, 5.18f, 90.8f}, {211.6f, -.1f, 89.5f}, {212.0f, -5.4f, 91}, {212.25f, -11.3f, 90}, {222.3f, 10.05f, 91.5f}, {225.2f, 4.0f, 88.5f}, {226.8f, -2.35f, 90}, {226.0f, -5.5f, 89}, {231.35f, -10.9f, 1}}) picnic(w, q.x, q.y, q.deg, .97f, {176, 177, 181});      // weathered to a dull grey no lighter than the pavers (sept 900: .15 against .14; nearly white before)
    put(w, "tb_pbench", 227.6f, -11.65f, 90, {176, 177, 181});
    cafe(w, 178.95f, 2.5f, 20, {{-112, .24f}, {86, .30f}}); cafe(w, 178.6f, 8.2f, 65, {{-114, .22f}, {106, .30f}}); cafe(w, 182.8f, -4.45f, 40, {{178, .30f}, {-14, .18f}}); cafe(w, 196.9f, -4.45f, 10, {{-8, .24f}}); cafe(w, 170.55f, -3.60f, 0, {{-62, .14f}, {78, .34f}, {186, .06f}}); cafe(w, 170.80f, 4.62f, 20, {{8, .20f}, {100, .24f}});      // by the west wall, before and between the two stone benches (sept 844 to 850); on the east side of the court stand bins instead (942 to 954)
   
    // court of the engineering terrace: seen in no film, the same set as elsewhere
    cafe(w, 89, 164, 15, {{100, .1f}, {205, .22f}, {330, .14f}}); cafe(w, 91, 168, 50, {{20, .12f}, {190, .18f}}); cafe(w, 95, 162, 70, {{60, .16f}, {170, .1f}, {285, .24f}});
}
static Own reg({}, build, 1);
}
