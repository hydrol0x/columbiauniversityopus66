// Low clipped box along the middle lawn and the beds between Hamilton, Lerner, Butler and Low in the warm half of the year (46, 176, 300, 436, 454, 570 and 1858 of the walk of early autumn)
#include "flora.h"
void greenTub(World& w, vec3 p, uint64_t seed);      // area_revsoncourt.cpp
void floraHoops(World& w, vec2 a, vec2 b); void clearBed(World& w, float x0, float y0, float x1, float y1);      // flora_beds.cpp
namespace {
bool planted(World& w, float x, float y) {      // earth, mulch, ivy or gravel, nothing one walks on
    for (const char* n : {"mulch", "ivy", "soil", "bed", "gravel", "litter"}) { auto f = w.ground.find(n); if (f == w.ground.end()) continue; for (auto& t : f->second) { auto s = [&](const vec3& a, const vec3& b) { return (b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x); }; const float p = s(t.a, t.b), q = s(t.b, t.c), r = s(t.c, t.a); if ((p >= 0 && q >= 0 && r >= 0) || (p <= 0 && q <= 0 && r <= 0)) return true; } } return false;
}
void drift(World& w, const char* sp, float x0, float y0, float x1, float y1, float step, bool only, float h = 0, float r = 0, Tint t = {}) { int k = 0; for (float y = y0 + step * .5f; y < y1; y += step * .87f, k++) for (float x = x0 + step * (k & 1 ? .25f : .75f); x < x1; x += step) { const float u = hashf(int(x * 113), int(y * 127)), v = hashf(int(x * 71), int(y * 59)), X = x + (u - .5f) * step * .6f, Y = y + (v - .5f) * step * .6f; if (!only || planted(w, X, Y)) flora(w, sp, X, Y, h, r, t); } }
void colder(World& w, vec2 q, float r, std::initializer_list<const char*> L) { for (auto* n : L) { const int k = w.proto(n); if (k < 0) continue; bool any = false; for (auto& i : w.inst[size_t(k)]) any |= length(vec2{i.p.x - q.x, i.p.y - q.y}) < r; if (any) onlyIn(w, n, false, q.x, q.y, r); } }
}
void floraLawns(World& w) {
    if (const char* e = getenv("GBOX")) { float a, b, c, d; if (sscanf(e, "%f,%f,%f,%f", &a, &b, &c, &d) == 4) for (auto& g : w.ground) for (auto& t : g.second) { const float x = (t.a.x + t.b.x + t.c.x) / 3, y = (t.a.y + t.b.y + t.c.y) / 3; if (x > a && x < b && y > c && y < d) { fprintf(stderr, "GG %s %.2f %.2f %.2f\n", g.first.c_str(), x, y, t.a.z); break; } } }
    auto G = [&](float x, float y) { return vec3{x, y, w.groundZ(x, y)}; }; Rng g(1858); const Tint BX{206, 220, 172};
    auto ball = [&](float x, float y, float r, float h, Tint t) { const int k = r > .62f ? 2 : r > .5f ? 1 : 0; const float R[] = {.45f, .75f, 1.1f}, H[] = {.70f, 1.f, 1.45f}; warmShrub(w, "box", k, R[k], H[k], G(x, y), r, h, g.f() * 6, t); };
    // two rows beside the middle lawn, three or four balls wherever burlap covers them in winter
    if (const int k = w.proto("burlap_box"); k >= 0) { const auto L = w.inst[size_t(k)]; for (auto& i : L) { if (std::fabs(i.p.x) > 10 || i.p.y > -130 || i.p.y < -191) continue; for (int j = -1; j < 2; j++) ball(i.p.x + (i.p.x < 0 ? .10f : .02f) + g.range(-.03f, .03f), i.p.y + .80f * float(j) + g.range(-.05f, .05f), g.range(.37f, .42f), g.range(.48f, .58f), {uint8_t(BX.r - g.i(14)), uint8_t(BX.g - g.i(10)), uint8_t(BX.b - g.i(14))}); } }
    // Hamilton's west end: balls in lilyturf with pale margins instead of red twigs (454)
    colder(w, {51.4f, -134.f}, 4.2f, {"shrub_canes_0", "shrub_canes_1", "shrub_canes_2", "leaf_shrub0", "leaf_shrub1", "leaf_shrub2", "shrub_yew_0", "shrub_yew_1", "shrub_yew_2"});
    for (vec4 q : {vec4{50.75f, -136.75f, .64f, .98f}, vec4{52.15f, -136.55f, .62f, .95f}, vec4{53.5f, -136.6f, .58f, .90f}, vec4{52.9f, -134.9f, .64f, 1.0f}, vec4{53.0f, -133.2f, .62f, .96f}, vec4{52.9f, -131.5f, .60f, .92f}, vec4{52.9f, -129.8f, .60f, .94f}}) ball(q.x, q.y, q.z, q.w, {190, 200, 176});
    drift(w, "liriope_pale", 48.6f, -138.6f, 54.6f, -128.0f, .25f, true, .33f, .25f);
    // below the windows of Hamilton between the bench and the bins: a loose hydrangea turned pink, a rose above it (436)
    for (vec4 q : {vec4{71.6f, -138.1f, 1.15f, .62f}, vec4{70.7f, -138.2f, 1.45f, .62f}, vec4{69.8f, -138.15f, 1.1f, .58f}}) flora(w, "rose", q.x, q.y, q.z, q.w, {190, 200, 190}); flora(w, "spirea", 71.1f, -138.65f, .55f, .45f, {190, 206, 180}); flora(w, "hosta", 70.2f, -138.75f, .5f, .42f); flora(w, "liriope", 69.5f, -138.75f);
    // Lerner: no tub in the way; ivy and spurge stand thick and level behind the low kerb (176)
    colder(w, {-77.85f, -184.55f}, .6f, {"sw_magnolia1", "fu_planter", "fu_bedcover"}); drift(w, "pachysandra", -92.2f, -188.6f, -81.15f, -185.15f, .20f, true, .20f, .15f, {214, 226, 214});
    // the corner of the bed north of Earl: ivy to the kerb, big soft hydrangeas over it (1486)
    drift(w, "pachysandra", -61.6f, 10.6f, -57.4f, 14.0f, .24f, true, .20f, .17f, {220, 226, 214}); for (vec4 q : {vec4{-58.6f, 12.1f, 1.15f, .70f}, vec4{-59.7f, 12.5f, 1.0f, .62f}, vec4{-58.3f, 11.0f, 1.1f, .66f}, vec4{-59.6f, 11.2f, 1.05f, .62f}}) flora(w, "hydrangea", q.x, q.y, q.z, q.w, {226, 232, 196});
    // before Butler the hedge runs through behind the lamp, with a carpet of spindle with yellow margins inside (300)
    for (float y : {-207.75f, -208.35f, -208.95f}) warmShrub(w, "hedge", 3 + int(y * -10) % 2, 1, 1, G(50.0f, y), 1.0f, 1.03f, PI / 2, {232, 226, 210}); drift(w, "euonymus", 44.5f, -212.5f, 49.3f, -204.0f, .52f, true, .34f, .34f);
    // broad dark domes beside the urns at the head of Low's lower stairs, where a narrow holly stands in the older films (570)
    for (float s : {-1.f, 1.f}) { colder(w, {s * 23.25f, -51.95f}, .8f, {"shrub_holly_0", "shrub_holly_1", "shrub_hollydome_0", "shrub_hollymound_0"}); warmShrub(w, "hollydome", 0, 1.95f, 4.7f, G(s * 23.1f, -51.7f), 2.05f, 4.8f, s, {200, 210, 200}); }
    // the bed at the east end of Low's stairs: a row of clipped balls along the kerb, big soft leaves behind them (626, 632)
    clearBed(w, 18.6f, -42.4f, 25.6f, -39.2f); for (int k = 0; k < 6; k++) ball(21.0f + .92f * float(k), -41.85f + g.range(-.05f, .05f), g.range(.46f, .52f), g.range(.66f, .76f), BX);
    for (vec4 q : {vec4{19.4f, -41.3f, 1.0f, .72f}, vec4{20.4f, -40.6f, 1.15f, .78f}, vec4{21.6f, -40.7f, 1.0f, .72f}, vec4{22.9f, -40.6f, 1.05f, .74f}, vec4{24.2f, -40.7f, .95f, .68f}, vec4{19.5f, -40.0f, 1.2f, .78f}}) flora(w, "hydrangea_white", q.x, q.y, q.z, q.w); drift(w, "hosta", 18.9f, -42.2f, 20.6f, -41.5f, .62f, false); drift(w, "pachysandra", 20.4f, -42.3f, 25.2f, -39.6f, .32f, false);
    // Kent: tubs of black steel with a small tree over ivy along the path to the bridge (690, 700)
    for (int k = 0; k < 2; k++) { const vec3 p = G(k ? 94.0f : 79.6f, k ? -61.35f : -61.0f); w.put("rv_planter", p, .04f * float(k), 0, 0, {}, 1, .5f); greenTub(w, p, uint64_t(690 + k)); for (const char* n : {"rv_planter", "rv_run0", "rv_run1", "rv_run2", "rv_mat0", "rv_mat1"}) onlyIn(w, n, true, p.x, p.y, 1.1f); flora(w, k ? "purplevase" : "greenvase", p.x, p.y, k ? 2.15f : 2.7f, k ? .85f : 1.35f, {}, p.z + .73f); }
    // the corner of the lawn before the chapel: white rose of Sharon behind the sign, mounds of azalea, lilyturf with pale margins and hoops at the kerb (1036)
    { const vec2 q[] = {{89.4f, -17.3f}, {92.5f, -17.3f}, {93.2f, -18.0f}, {93.2f, -23.4f}, {91.9f, -23.4f}, {90.9f, -21.2f}, {89.4f, -20.0f}}; Proto P; P.name = "fl_corner_warm"; P.nlod = 1; P.dist[0] = 200; P.radius = 4; P.collide = false; P.shadow = false; const vec3 o = G(91.5f, -19.5f); auto V = [&](vec2 a) { return G(a.x, a.y) - o + vec3{0, 0, .035f}; }; MeshBuilder m; for (int k = 0; k < 7; k++) { const vec3 a = V({91.6f, -19.4f}), b = V(q[(k + 1) % 7]), c = V(q[k]); m.quad(a, b, c, a, M_MULCH); } P.lod[0].v = m.v; P.lod[0].i = m.i; w.addProto(std::move(P)); w.put("fl_corner_warm", o, 0); }
    flora(w, "hibiscus_white", 91.3f, -19.1f, 2.6f, 1.55f); for (vec4 q : {vec4{92.0f, -21.2f, .66f, .75f}, vec4{90.0f, -17.95f, .55f, .55f}, vec4{90.9f, -20.9f, .6f, .7f}}) flora(w, "rhodo", q.x, q.y, q.z, q.w);
    drift(w, "liriope_pale", 92.5f, -23.2f, 93.15f, -18.6f, .29f, false); drift(w, "liriope_pale", 90.6f, -18.0f, 92.6f, -17.4f, .29f, false); floraHoops(w, {93.12f, -23.3f}, {93.12f, -18.7f});
    // the square tub by the umbrellas at Kent stands at the wall in the warm half, that at the other side is gone (700, 710)
    for (vec2 q : {vec2{105.4f, -64.0f}, vec2{105.0f, -70.7f}}) { colder(w, q, .5f, {"box_planter"}); clearBed(w, q.x - .4f, q.y - .4f, q.x + .4f, q.y + .4f); colder(w, q, .5f, {"twig_shrub_lastleaves_0", "twig_shrub_lastleaves_1"}); colder(w, q, .9f, {"ivy_run0", "ivy_run1", "ivy_run2", "ivy_mat0", "ivy_mat1"}); }
    { const vec3 p = G(105.7f, -62.75f); w.put("box_planter", p, 0, 0, 0, {}, 1); onlyIn(w, "box_planter", true, p.x, p.y, .5f); flora(w, "laurel", p.x, p.y, 1.15f, .62f, {}, p.z + .66f); }
}
