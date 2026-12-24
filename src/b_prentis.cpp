// Prentis Hall, 632 West 125th Street: the milk plant of Sheffield Farms (Frank A. Rooke, 1909 to 1911). No open picture of it could be had. What is known in writing: a front of white
// glazed terra cotta in the French manner, window frames of copper gone green, walls of brick round a frame of steel and concrete, a bottling hall 27 feet high. The outline and the
// heights of the roofs are the city's. GUESSED: the number and form of the bays, the ornament, everything on the brick sides.
#include "union_kit.h"
namespace {
using namespace un;
const Mat TC = M_MARBLE;      // the only pale stone with a shine; its tint takes the warmth out
const Tint WHT{230, 238, 252}, WHD{216, 225, 240}, COPPER{112, 150, 134}, BRK{208, 200, 196}, SILL{196, 192, 184};
const float ROOF = 23.2f, LOW = 14.5f, PAR = 24.3f;
void parts(World& w) { kitParts(w); bwin(w, "pr_w", {1.42f, 2.35f, 1, 1, 0, COPPER, WHT}); bwin(w, "pr_m", {1.10f, 1.35f, 1, 1, 0, COPPER, WHT}); bwin(w, "pr_b", {1.9f, 2.1f, 3, 2, 0, COPPER, SILL}); }
// tall arch of the hall: moulded frame, keystone, green mullions with transoms before the glass
void archBay(World& w, Fr& F, const Op& o, float g, bool door) {
    auto& b = w.st; const float zs = o.zs, hw = o.hw, zt = zs + hw; F.in(WHD); auto ol = outline(F.loc({o})[0], 20); std::vector<vec2> hd(ol.begin() + 1, ol.end()); hd.push_back(ol[0]); loft(b, hd, false, {{-.42f, .01f}, {-.42f, -.10f}, {-.30f, -.15f}, {-.12f, -.12f}, {-.06f, -.04f}, {0, 0}, {.08f, .06f}, {.12f, .34f}}, TC); F.out();
    F.box(o.a - hw, o.a + hw, .46f, .50f, o.z0 - .1f, zt, M_GLASS, {}, NB); const int n = hw > 2 ? 4 : 2; const float sw = 2 * hw / n;
    for (int k = 1; k < n; k++) { const float x = -hw + sw * k; F.box(o.a + x - .07f, o.a + x + .07f, .32f, .47f, o.z0, zs + std::sqrt(std::max(0.f, hw * hw - x * x)), M_PAINT, COPPER, NB); } for (int k = 0; k < n * 2; k++) if (k & 1) { const float x = -hw + sw * k / 2; F.box(o.a + x - .025f, o.a + x + .025f, .38f, .47f, o.z0, zs + std::sqrt(std::max(0.f, hw * hw - x * x)), M_PAINT, COPPER, NB); }
    for (float z : {zs - .12f, (o.z0 + zs) / 2}) F.box(o.a - hw, o.a + hw, .30f, .47f, z, z + (z > zs - 1 ? .24f : .10f), M_PAINT, COPPER, NB); if (hw > 2) F.box(o.a - hw * .80f, o.a + hw * .80f, .38f, .47f, zs + hw * .55f, zs + hw * .55f + .07f, M_PAINT, COPPER, NB);
    F.box(o.a - .26f, o.a + .26f, -.30f, .02f, zt - .12f, zt + .62f, TC, WHT, NB); F.box(o.a - .34f, o.a + .34f, -.34f, .02f, zt + .62f, zt + .74f, TC, WHT, 0);
    if (door) { for (int e = -1; e <= 1; e += 2) { F.box(o.a + e * .72f - .66f, o.a + e * .72f + .66f, .26f, .33f, g, g + 2.6f, M_PAINT, COPPER, NB); F.box(o.a + e * .72f - .50f, o.a + e * .72f + .50f, .24f, .27f, g + .8f, g + 2.4f, M_GLASS, {}, NB); } F.box(o.a - 1.5f, o.a + 1.5f, .10f, .36f, g + 2.6f, g + 2.85f, TC, WHT, NB); }
    else { F.box(o.a - hw, o.a + hw, -.10f, .46f, o.z0 - .16f, o.z0, TC, WHT, NB); }
}
void front(World& w) {      // 56 m on 125th Street, seen from there: a = 0 at the left, eastern end
    const vec2 A{-238.8f, 903.5f}, B{-289.3f, 928.2f}, d = normalize(B - A); const float L = length(B - A); Fr F(w, A, std::atan2(d.y, d.x)); F.eave = 0; auto& b = w.st; auto gz = [&](float a) { vec3 p = F.at(a, -1.2f, 0); return w.groundZ(p.x, p.y); };
    float g = 1e9f, gt = -1e9f; for (float a = 0; a <= L; a += 4) g = std::min(g, gz(a)), gt = std::max(gt, gz(a)); const float zs = gt + 5.0f, zb = gt + 8.75f, zu = gt + 9.5f; const float P = 7.6f, C = (L - 2 * P) / 5;
    std::vector<Op> arch; std::vector<float> ax; arch.push_back(op(P / 2, gt + 1.0f, zs + .9f, 3.4f, 1)); for (int k = 0; k < 5; k++) { const float a = P + C * (k + .5f); ax.push_back(a); arch.push_back(op(a, k == 2 ? gz(a) + .04f : gt + 1.0f, zs, 5.6f, 1)); } arch.push_back(op(L - P / 2, gt + 1.0f, zs + .9f, 3.4f, 1));
    size_t v0 = b.v.size(); F.wall(0, L, g - 1, zb, arch, .34f, TC, WHT, 0, 20); std::vector<WI> lo, up; auto row = [&](float a, int n, float s) { for (int k = 0; k < n; k++) { const float x = a + (k - (n - 1) / 2.f) * s; lo.push_back({"pr_w", x, zu + .55f, hash2(int(x * 7), 3) % 5 == 0}); up.push_back({"pr_w", x, zu + 4.25f, hash2(int(x * 7), 9) % 6 == 0}); } }; row(P / 2, 2, 2.1f); for (float a : ax) row(a, 3, 2.05f); row(L - P / 2, 2, 2.1f);
    Look K; K.m = TC; K.t = WHT; K.st = WHT; K.rev = .20f; K.seed = 8800; storey(F, K, 0, L, zb, zu + 3.7f, lo); storey(F, K, 0, L, zu + 3.7f, PAR, up); for (; v0 < b.v.size(); v0++) if (b.v[v0].mat == TC && std::fabs(unpackN(b.v[v0].n).z) < .2f) b.v[v0].ex[3] = 46, b.v[v0].ex[1] = 0;
    for (size_t k = 0; k < arch.size(); k++) archBay(w, F, arch[k], gz(arch[k].a), k == 3);
    // foot of granite, belt over the hall, cornice on brackets, parapet
    for (size_t k = 0; k <= arch.size(); k++) { const float a = k ? arch[k - 1].a + arch[k - 1].hw + (k == 4 ? .44f : 0) : 0, c = k < arch.size() ? arch[k].a - arch[k].hw - (k == 3 ? .44f : 0) : L; F.box(a, c, -.10f, .02f, g - .8f, gt + .72f, M_GRANITE, {206, 204, 200}, NB); } for (size_t k = 0; k < arch.size(); k++) if (k != 3) F.box(arch[k].a - arch[k].hw, arch[k].a + arch[k].hw, -.10f, .02f, g - .8f, gt + .72f, M_GRANITE, {206, 204, 200}, NB);
    F.mould(0, L, {{0, -.30f}, {.10f, -.24f}, {.14f, -.04f}, {.34f, .10f}, {.40f, .24f}, {.40f, .34f}, {0, .48f}}, zb + .10f, TC, WHD, 0, .3f); const float zc = ROOF - .75f; F.mould(0, L, {{0, -.70f}, {.08f, -.64f}, {.10f, -.40f}, {.18f, -.30f}, {.22f, .02f}, {.78f, .10f}, {.86f, .34f}, {.98f, .52f}, {.98f, .62f}, {0, .80f}}, zc, TC, WHD, 0, .3f); const int nb = int(L / .92f); for (int k = 0; k < nb; k++) { const float a = L * (k + .5f) / nb; F.box(a - .13f, a + .13f, -.66f, -.08f, zc - .20f, zc + .09f, TC, WHT, NB); }
    F.mould(0, L, {{0, -.05f}, {.12f, 0}, {.12f, .18f}, {-.45f, .24f}, {-.45f, -1.2f}}, PAR, TC, WHD, 0, 0);
    // giant piers between the bays with sunk panels and a shield at the belt
    std::vector<float> px{.55f, P - .1f}; for (int k = 1; k < 5; k++) px.push_back(P + C * k); px.push_back(L - P + .1f); px.push_back(L - .55f); for (float a : px) { const float h = .48f; F.box(a - h, a + h, -.20f, .02f, gt + .72f, zb - .2f, TC, WHT, NB | 16 | 32); F.box(a - h - .06f, a + h + .06f, -.26f, .02f, g - .8f, gt + .95f, M_GRANITE, {206, 204, 200}, 16); F.box(a - h, a + h, -.18f, .02f, zb + .58f, zc - .72f, TC, WHT, NB | 16 | 32); F.box(a - h - .08f, a + h + .08f, -.26f, .02f, zc - 1.25f, zc - .72f, TC, WHD, 0); F.box(a - .26f, a + .26f, -.225f, -.18f, zb + 1.2f, zc - 1.8f, TC, WHD, NB);
        F.pr({{a - .36f, zb - .55f}, {a - .30f, zb - 1.05f}, {a, zb - 1.45f}, {a + .30f, zb - 1.05f}, {a + .36f, zb - .55f}, {a, zb - .42f}}, -.30f, -.18f, TC, WHD); }
    for (float a : ax) for (int e = -1; e <= 1; e += 2) F.box(a + e * 1.025f - .16f, a + e * 1.025f + .16f, -.09f, .02f, zu + .3f, zc - .72f, TC, WHD, NB | 16 | 32); F.box(0, L, -.05f, .02f, zu + 3.30f, zu + 3.86f, TC, WHD, NB);
    w.st.tint = {}; for (float a : {ax[2] - 3.6f, ax[2] + 3.6f}) { const float z = gt + 3.4f; F.box(a - .06f, a + .06f, -.44f, -.18f, z, z + .08f, M_IRON, COPPER, 0); b.frame({0, 0, 0}); vec3 p = F.at(a, -.44f, z + .1f); b.tint = COPPER; b.lathe({{.05f, -.06f}, {.13f, 0}, {.10f, .02f}}, 8, p, M_IRON); b.lathe({{.09f, .02f}, {.13f, .22f}, {.10f, .38f}, {.02f, .46f}}, 8, p, M_LAMPGLOW); b.tint = {}; light(w, p + vec3{0, 0, .3f}, {1.f, .84f, .6f}, 320, 7); }
}
void side(World& w, vec2 p, vec2 q, float zt, bool windows, int seed) {      // a brick wall from p to q, the building on the left when one walks from p to q
    const vec2 d = normalize(q - p); const float L = length(q - p); Fr F(w, p, std::atan2(d.y, d.x)); F.eave = 0; const float g = std::min(w.groundZ(F.at(0, -1, 0).x, F.at(0, -1, 0).y), w.groundZ(F.at(L, -1, 0).x, F.at(L, -1, 0).y)); Look K; K.m = M_BRICK_BUFF; K.t = BRK; K.st = SILL; K.rev = .18f; K.seed = seed; const int n = windows ? int((L - 1.6f) / 3.9f) : 0; float z = g - 1;
    for (int s = 0; n && s < 6; s++) { const float c = g + 2.0f + 4.35f * s; if (c + 2.9f > zt) break; std::vector<WI> v; for (int k = 0; k < n; k++) if (hash2(k * 7 + s, seed) % 7) v.push_back({"pr_b", L * (k + .5f) / n, c, hash2(k, seed + s) % 6 == 0}); storey(F, K, 0, L, z, c + 2.3f, v); z = c + 2.3f; } F.wall(0, L, z, zt + 1.0f, {}, 0, K.m, K.t); F.mould(0, L, {{0, -.05f}, {.06f, 0}, {.06f, .14f}, {-.32f, .18f}, {-.32f, -1.0f}}, zt + 1.0f, M_CONCRETE, SILL, 0, 0);
}
void build(World& w) {
    if (Building* h = hero(w, 1059889)) h->hero = true; parts(w); const size_t t0 = w.st.i.size(); front(w);
    // outline, anticlockwise from the west end of the front
    const std::vector<vec2> P{{-289.3f, 928.2f}, {-304.0f, 898.1f}, {-295.5f, 893.9f}, {-300.7f, 883.2f}, {-273.3f, 869.8f}, {-270.0f, 876.7f}, {-255.4f, 869.6f}, {-238.8f, 903.5f}}; for (size_t k = 0; k + 1 < P.size(); k++) side(w, P[k], P[k + 1], ROOF, true, 8900 + int(k)); const std::vector<vec2> Q{{-304.0f, 898.1f}, {-309.2f, 887.4f}, {-300.7f, 883.2f}}; for (size_t k = 0; k + 1 < Q.size(); k++) side(w, Q[k], Q[k + 1], LOW, true, 8950 + int(k));
    deck(w, {P[0], P[1], P[2], P[5], P[6], P[7]}, ROOF, COAT_SILVER, true); deck(w, {P[2], P[3], P[4], P[5]}, ROOF, COAT_SILVER, true); deck(w, {Q[0], Q[1], Q[2], P[2]}, LOW, COAT_GREY, true);
    // houses on the roof at the heights of the survey, turned with the building
    const vec2 u = normalize(vec2{-50.5f, 24.7f}), v{-u.y, u.x}; auto house = [&](vec2 c, float hx, float hy, float zt) { vec2 e[4] = {c - u * hx - v * hy, c + u * hx - v * hy, c + u * hx + v * hy, c - u * hx + v * hy}; for (int k = 0; k < 4; k++) { const vec2 a = e[k], b = e[(k + 1) % 4], d = normalize(b - a); Fr F(w, a, std::atan2(d.y, d.x)); F.wall(0, length(b - a), ROOF - .2f, zt, {}, 0, M_CONCRETE, {206, 204, 198}); } lid(w, {e[0], e[1], e[2], e[3]}, zt, M_ROOFTAR, {196, 196, 194}); };
    house({-272.0f, 906.5f}, 5.6f, 5.2f, 29.8f); house({-263.0f, 906.5f}, 2.6f, 3.4f, 25.3f); house({-258.0f, 896.0f}, 3.0f, 2.8f, 33.2f); house({-294.4f, 891.0f}, 1.8f, 2.2f, 26.8f); house({-271.0f, 915.5f}, 5.2f, 2.0f, 26.6f);
    fprintf(stderr, "Prentis Hall: %zu static triangles\n", (w.st.i.size() - t0) / 3);
}
static Own reg({1059889}, build);
}
