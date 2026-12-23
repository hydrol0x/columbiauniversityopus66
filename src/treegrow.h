// How trees grow: habits by species, the skeleton generator, and trees whose limbs follow the film (tree_shapes.h). Used by trees.cpp and by nothing that draws.
// Procedural: scaffold limbs with elbows, side branches filling a crown outline, girths from the pipe model (a limb is as thick as the twigs it feeds).
#pragma once
#include "world.h"
#include "tree_shapes.h"
struct Habit {
    const char* id; Mat bark; int leaf; Tint lt; float height, dbh;     // bark, leaf card and tint; size of the prototype in metres
    float bole, lead;                                   // height of the first limb (m); height the leader keeps, as a share of the tree (it forks there)
    int limbs, stems; float a0, a1;                     // limbs along the leader, limbs at its fork (or stems from the ground when there is no bole); limb angle from the vertical, lowest and highest
    float R, base, wide, cone;                          // crown: half width (m), lowest twigs (m), height of the widest part (share of the crown), 0 round .. 1 pointed
    float wander, elbow, up, droop;                     // restlessness, sharp bends per metre, how strongly limbs turn up, how far their ends hang
    float s1, s2, s3; float l2, twig;                   // spacing of branches on limbs, shoots on branches, twigs on shoots (m); length of branches against what is left of the limb; radius of the last twig
    float haze, bare; Tint bt, tt;                      // how much sky the fine twigs hide: layers of twig over the crown outline; share of the inner crown that has lost its side branches; bark tint, twig tint
};
static const Habit H[] = {
    {"plane", M_BARK_PLANE, 0, {240, 250, 225}, 18.5f, .84f, 2.9f, .60f, 12, 3, 82, 36, 10.0f, 2.2f, .46f, .0f, .92f, .74f, .13f, .08f, .53f, .30f, .175f, .48f, .0027f, .26f, .55f, {250, 244, 228}, {140, 131, 127}},
    {"elm", M_BARK_ROUGH, 1, {225, 235, 215}, 19, .62f, 3.6f, .40f, 6, 4, 50, 22, 8.4f, 3.4f, .68f, .0f, .34f, .20f, .30f, .34f, .50f, .22f, .12f, .52f, .0021f, .42f, .55f, {150, 148, 144}, {62, 55, 55}},
    {"oak", M_BARK_ROUGH, 4, {215, 230, 200}, 17, .50f, 4.6f, .74f, 12, 4, 68, 24, 6.2f, 3.6f, .48f, .15f, .38f, .18f, .20f, .10f, .44f, .22f, .13f, .50f, .0022f, .30f, .45f, {165, 164, 162}, {72, 64, 61}},
    {"locust", M_BARK_SHAG, 2, {255, 255, 225}, 13, .42f, 2.8f, .55f, 8, 3, 58, 30, 5.8f, 2.6f, .60f, .0f, .55f, .30f, .20f, .12f, .46f, .24f, .13f, .50f, .0024f, .28f, .50f, {156, 150, 148}, {69, 61, 59}},
    {"ginkgo", M_BARK_ROUGH, 6, {255, 250, 190}, 14, .36f, 2.8f, .95f, 17, 2, 58, 30, 3.8f, 2.4f, .36f, .50f, .26f, .10f, .28f, .0f, .46f, .20f, .12f, .36f, .0032f, .28f, .20f, {180, 178, 176}, {88, 80, 77}},
    {"pear", M_BARK_SMOOTH, 3, {235, 245, 230}, 10.5f, .30f, 2.0f, .66f, 12, 4, 44, 18, 3.4f, 1.8f, .46f, .20f, .30f, .14f, .32f, .0f, .34f, .17f, .10f, .48f, .0020f, .42f, .25f, {170, 160, 152}, {147, 133, 125}},
    {"cherry", M_BARK_SMOOTH, 1, {225, 235, 205}, 6.6f, .28f, 1.5f, .34f, 3, 5, 62, 36, 4.0f, 1.2f, .56f, .0f, .50f, .34f, .16f, .10f, .34f, .16f, .10f, .56f, .0019f, .31f, .35f, {150, 128, 120}, {126, 116, 113}},
    {"magnolia", M_BARK_SMOOTH, 5, {250, 255, 240}, 6.2f, .20f, .0f, .0f, 0, 5, 44, 14, 3.6f, .7f, .56f, .0f, .55f, .34f, .26f, .0f, .22f, .12f, .085f, .55f, .0024f, .40f, .30f, {206, 200, 192}, {176, 160, 152}},
    {"old", M_BARK_ROUGH, 2, {250, 252, 225}, 15.4f, .52f, 4.1f, .36f, 3, 3, 60, 28, 6.4f, 2.5f, .60f, .0f, .72f, .52f, .22f, .16f, .44f, .22f, .13f, .54f, .0024f, .29f, .60f, {136, 134, 133}, {65, 57, 55}},
    {"young", M_BARK_ROUGH, 3, {240, 248, 225}, 10.2f, .27f, 1.9f, .70f, 14, 4, 48, 15, 3.6f, 1.8f, .56f, .10f, .34f, .12f, .22f, .0f, .34f, .17f, .10f, .50f, .0019f, .41f, .25f, {154, 152, 150}, {74, 65, 63}},
    {"column", M_BARK_SMOOTH, 3, {230, 240, 215}, 9.0f, .22f, .5f, .97f, 58, 2, 28, 11, 1.22f, .3f, .30f, .45f, .22f, .06f, .40f, .0f, .27f, .15f, .09f, .60f, .0018f, 1.4f, .05f, {140, 128, 120}, {158, 130, 126}},
    {"spread", M_BARK_ROUGH, 1, {225, 235, 215}, 16, .80f, 3.4f, .36f, 5, 4, 66, 26, 9.4f, 3.0f, .62f, .0f, .58f, .40f, .20f, .30f, .50f, .24f, .14f, .52f, .0024f, .29f, .55f, {152, 150, 148}, {73, 65, 62}},      // wide dark trees on the lawn by Philosophy
    {"fan", M_BARK_SMOOTH, 1, {225, 240, 210}, 11.2f, .50f, .9f, .40f, 14, 8, 58, 9, 4.8f, 1.3f, .64f, .0f, .16f, .05f, .22f, .0f, .38f, .25f, .16f, .46f, .0020f, .60f, .10f, {150, 140, 132}, {138, 123, 117}},      // the two hornbeams before the chapel: a sheaf of straight limbs from a short trunk
    {"jmaple", M_BARK_SMOOTH, 7, {158, 98, 107}, 4.3f, .32f, .30f, .12f, 3, 9, 82, 40, 4.9f, .8f, .50f, .0f, .60f, .30f, .13f, .12f, .29f, .17f, .110f, .60f, .0017f, .46f, .15f, {120, 106, 106}, {128, 112, 114}},      // the low wide Japanese maples along Avery: seven or eight limbs from a knee-high trunk, red-twigged
    {"front", M_BARK_ROUGH, 1, {240, 248, 225}, 9.2f, .29f, 1.55f, .30f, 4, 5, 56, 20, 4.0f, 1.7f, .60f, .0f, .44f, .30f, .20f, .06f, .36f, .18f, .105f, .54f, .0020f, .38f, .30f, {146, 143, 141}, {74, 65, 63}},      // the low forked trees along the kerbs of College Walk
    {"oplane", M_BARK_PLANE, 0, {240, 250, 225}, 18.5f, .84f, 3.6f, .31f, 5, 4, 80, 24, 9.6f, 2.4f, .50f, .0f, .86f, .70f, .15f, .10f, .53f, .30f, .175f, .50f, .0027f, .26f, .60f, {250, 244, 228}, {140, 131, 127}},      // the old planes round Low: a clean trunk that breaks into a few great limbs
    {"crab", M_BARK_SMOOTH, 3, {235, 220, 185}, 5.8f, .22f, .0f, .0f, 0, 8, 60, 12, 4.3f, .6f, .60f, .0f, .46f, .24f, .22f, .04f, .26f, .14f, .09f, .55f, .0021f, .36f, .28f, {150, 136, 130}, {125, 109, 105}},      // crab-apples: many stems out of one stool, a low wide bowl of fine twigs
    {"dmaple", M_BARK_SMOOTH, 7, {168, 90, 97}, 2.8f, .13f, .75f, .52f, 9, 6, 84, 26, 1.15f, .85f, .55f, .0f, .60f, .40f, .14f, .16f, .15f, .09f, .06f, .55f, .0014f, .50f, .10f, {120, 106, 106}, {112, 94, 96}},      // the dwarf red maple in the round bed by Uris, still in leaf
    {"shag", M_BARK_SHAG, 2, {250, 252, 225}, 18, .60f, 7.6f, .45f, 3, 3, 58, 24, 6.4f, 6.5f, .60f, .0f, .60f, .40f, .30f, .20f, .44f, .22f, .13f, .54f, .0024f, .29f, .60f, {160, 153, 153}, {65, 57, 55}},      // a tall trunk in long ragged strips; only for traced trees
    {"maple", M_BARK_ROUGH, 8, {225, 235, 215}, 10.4f, .36f, 1.7f, .80f, 17, 4, 76, 24, 5.4f, 1.15f, .34f, .30f, .30f, .12f, .26f, .06f, .40f, .20f, .12f, .52f, .0021f, .40f, .30f, {146, 143, 141}, {92, 80, 76}},      // red maples: a broad closed dome from head height up on a short trunk
    {"upright", M_BARK_SMOOTH, 3, {235, 245, 230}, 7.4f, .17f, .75f, .97f, 44, 2, 40, 13, 1.45f, .65f, .30f, .40f, .24f, .08f, .36f, .0f, .28f, .15f, .09f, .58f, .0018f, .95f, .08f, {170, 160, 152}, {147, 133, 125}},      // the narrow pears along Earl Hall
    {"acer", M_BARK_SMOOTH, 7, {158, 98, 107}, 7.7f, .34f, .55f, .20f, 4, 6, 46, 30, 5.0f, 1.5f, .45f, .0f, .46f, .26f, .20f, .08f, .32f, .18f, .110f, .60f, .0018f, .46f, .15f, {120, 106, 106}, {128, 112, 114}},      // tall old Japanese maples
};
enum { H_PLANE, H_ELM, H_OAK, H_LOCUST, H_GINKGO, H_PEAR, H_CHERRY, H_MAGNOLIA, H_OLD, H_YOUNG, H_COLUMN, H_SPREAD, H_FAN, H_JMAPLE, H_FRONT, H_OPLANE, H_CRAB, H_DMAPLE, H_SHAG, H_MAPLE, H_UPRIGHT, H_ACER };
static int variants(int s) { return s == H_SHAG ? 0 : s == H_DMAPLE ? 1 : s == H_GINKGO || s == H_MAGNOLIA || s == H_MAPLE || s == H_ACER || (s >= H_COLUMN && s < H_FRONT) ? 2 : 3; }
struct Seg { std::vector<vec3> p; std::vector<float> r, rr; /* rr: girth without the broad foot shaped() gives it */ int level; bool stub = false; vec3 ax{}, ad{}; float aR = 0; float g0 = 0, g1 = 0; int gn = 0; bool cont = false; int rep = 0; float u0 = 0, v0 = 0; vec3 fu{1, 0, 0}; /* cont: goes on where trunk.h stops, with its bark in register */ std::vector<std::pair<int, int>> kids; };       // kids: node index, child segment; g0, g1: girth (radius) at both ends of the traced part of a limb (its first gn nodes); ax, ad, aR: the parent's axis and girth at the fork, for a seamless shading of the junction
struct Grow {
    Habit h; Rng g; std::vector<Seg> s; std::vector<std::pair<vec3, vec3>> tips; vec2 off{}; float ex = 2.5f;
    Grow(const Habit& q, int seed) : h(q), g(uint64_t(seed) * 131 + 7) {}
    float edge(vec3 p) const {                          // 0 on the axis, 1 on the crown outline
        float t = (p.z - h.base) / (h.height - h.base); if (t > 1) return 2; t = std::max(t, .0f); float u = t < h.wide ? (h.wide - t) / h.wide : (t - h.wide) / (1 - h.wide); float round = std::sqrt(std::max(0.f, 1 - u * u)), pt = 1 - u; float f = t < h.wide ? mixf(.42f, 1.f, round) : mixf(round, pt, h.cone); return length(vec2{p.x - off.x * t, p.y - off.y * t}) / std::max(.05f, h.R * f);
    }
    float room(vec3 p, vec3 d, float most) const { float t = 0; while (t < most) { t += .3f; vec3 q = p + d * t; if (edge(q) > 1 || q.z < h.base * .55f) break; } return t; }
    static void basis(vec3 a, vec3& u, vec3& v) { u = std::fabs(a.z) < .95f ? normalize(cross(a, vec3{0, 0, 1})) : normalize(cross(a, vec3{1, 0, 0})); v = cross(u, a); }          // u level, v upward
    static float d0z(vec3 d) { return std::sqrt(std::max(0.f, 1 - d.z * d.z)); }          // how level a direction is
    int shoot(int lv, vec3 p, vec3 d, float L, int from = -1, int at = 0, const std::vector<vec3>* way = nullptr) {      // way: a course to follow instead of a random one
        const float DS[5] = {.28f, .36f, .24f, .15f, .10f}; const int most[5] = {48, 34, 20, 7, 2}; int n = std::max(lv == 0 ? 6 : lv == 4 ? 1 : 2, std::min(most[lv], int(L / DS[lv] + .5f))); const int nw = way ? int(way->size()) - 1 : 0; if (way) n = nw + int(std::max(0.f, L) / DS[lv] + .5f); float ds = way ? DS[lv] : L / n; if (way) { L = std::max(0.f, L); for (int k = 0; k < nw; k++) L += length((*way)[size_t(k + 1)] - (*way)[size_t(k)]); } int id = int(s.size()); s.push_back({}); s[id].level = lv; if (from >= 0) s[from].kids.push_back({at, id});
        std::vector<vec3> P{p}; d = normalize(d); const float lift = clampf(1.25f - .9f * d0z(d), .35f, 1.2f); vec3 bend = vec3{g.gauss(), g.gauss(), g.gauss() * .6f} * (.10f * h.wander), d0 = d; struct Side { int at; vec3 p, d; float L; int lv; }; std::vector<Side> side; const float WS[5] = {.10f, .34f, .40f, .42f, .35f};
        float sp = lv == 1 ? h.s1 : lv == 2 ? h.s2 : lv == 3 ? h.s3 : 0, nx = lv == 1 ? std::min(1.1f, L * .20f) + g.f() * sp : lv == 2 ? L * .12f + g.f() * sp : L * .10f + g.f() * sp; int sd = g.f() < .5f ? 1 : -1, node = 0; float gone = 0; vec3 cur{}, along = from >= 0 && at > 0 ? normalize(s[from].p[at] - s[from].p[at - 1]) : d;      // cur: the bend it is in; along: a shoot leaves its parent in the parent's own direction and turns away
        for (int k = 1; k <= n; k++) {
            float t = float(k) / n, q = std::sqrt(ds); if (k <= nw) { vec3 e = (*way)[size_t(k)] - p; ds = std::max(1e-3f, length(e)); d = e * (1 / ds); if (k == nw) { d0 = normalize((*way)[size_t(k)] - (*way)[size_t(std::max(0, k - 3))]); ds = DS[lv]; p = (*way)[size_t(k)] - d * ds; } } else {
            cur = cur * .62f + vec3{g.gauss(), g.gauss(), g.gauss() * .8f} * (h.wander * WS[lv] * q * (lv < 2 ? .52f : .66f)); d += cur + bend * ds; if (lv == 0) d += (d0 - d) * .25f; else if (lv < 3) d += (normalize(d0 + vec3{0, 0, h.up * 1.5f * lift}) - d) * (lv == 1 ? .11f : .08f);
            if (lv == 1) d.z += ds * (h.up * (.35f + .9f * t) * lift - h.droop * smoothstep(.55f, 1, t) * .8f); else if (lv == 2) d.z += ds * (h.up * .55f - h.droop * t * .9f); else if (lv > 2) d.z += ds * (h.up * .5f - h.droop * 1.1f); d = normalize(d);
            if ((lv == 1 || lv == 2) && k > 1 && k < n - 1 && g.f() < h.elbow * ds * (lv == 1 ? 1.f : 1.5f)) {     // the leading bud died here once: a side shoot took over and the old line goes on as a lesser branch
                vec3 u, v; basis(d, u, v); float a = g.f() * 2 * PI; vec3 e = normalize(u * std::cos(a) + v * (std::sin(a) + .35f)); float w = g.range(.40f, .85f); vec3 old = normalize(d - e * (w * .55f)); if (lv < 3) side.push_back({k - 1, p, old, (L - gone) * g.range(.30f, .6f), lv + 1}); d = normalize(d + e * w);
            }
            if (lv > 0) { float e = edge(p + d * ds); if (e > 1 && k > 2) { if (lv < 3) { vec3 in = normalize(vec3{-p.x, -p.y, p.z > h.height * .8f ? -.6f * h.R : .35f * h.R}); d = normalize(d + in * .55f); } if (e > 1.12f) break; } if (d.z < -.1f && p.z < h.base * .75f) d.z = std::fabs(d.z) * .4f; d = normalize(d); } }
            p += (lv && !way && k < 3 ? normalize(d + along * (k == 1 ? (lv < 2 ? .95f : .62f) : lv < 2 ? .32f : .14f)) : d) * ds; gone += ds; P.push_back(p); float left = L - gone;
            while (sp > 0 && gone >= nx && k < n) {                                        // side branches, left and right by turns, a few on top
                nx += sp * g.range(.55f, 1.45f) * (lv == 1 ? mixf(1.15f, .8f, t) : 1); node++; vec3 u, v; basis(d, u, v); float az = (lv == 1 ? .35f : .20f) + g.gauss() * (lv == 1 ? .75f : .62f); vec3 o = u * (std::cos(az) * sd) + v * std::sin(az); if (g.f() < .9f) sd = -sd; float a = ((lv == 1 ? 50.f : 46.f) + g.gauss() * 10) * PI / 180; vec3 c = normalize(d * std::cos(a) + o * std::sin(a));
                float l = lv == 1 ? std::min(h.l2 * left + (way ? .11f * h.R + .35f : .55f), room(p, c, 5.5f) + .3f) * g.range(.45f, 1.1f) : lv == 2 ? (.46f * left + .22f) * g.range(.55f, 1.15f) : (.34f * left + .07f) * g.range(.6f, 1.2f); if (l < (lv == 1 ? .4f : lv == 2 ? .16f : .06f) || (lv < 3 && g.f() > 1 - h.bare * smoothstep(.75f, .25f, edge(p)) * 1.35f)) continue; side.push_back({k, p, c, l, lv + 1}); if (k > nw) d = normalize(d - o * (h.wander * (lv == 1 ? .12f : .22f)));      // the shoot itself gives way a little at every fork
            }
        }
        int N = int(P.size()) - 1; s[id].p = P;
        if (lv && lv < 3 && N > 1) for (int e = 0; e < 2; e++) { vec3 u, v; basis(d, u, v); float a = g.range(.25f, .6f) * (e ? 1.f : -1.f); side.push_back({N, p, normalize(d + u * a + v * g.gauss() * .2f), (lv == 1 ? 1.5f : .6f) * g.range(.6f, 1.2f), lv + 1}); }      // ends in a fork
        if (lv >= 3) tips.push_back({p, d});
        if (lv == 0 && !way) trunk(id); for (auto& q : side) if (q.at <= N) shoot(q.lv, q.p, q.d, q.L, id, q.at); return id;
    }
    void limb(int id, int at, vec3 p, float ang, float az) { ang *= PI / 180; vec3 d{std::cos(az) * std::sin(ang), std::sin(az) * std::sin(ang), std::cos(ang)}; float L = room(p, normalize(d + vec3{0, 0, .25f}), 1.5f * h.height); shoot(1, p, d, std::max(1.f, L * g.range(.92f, 1.12f)), id, at); }
    void trunk(int id) {
        auto P = s[id].p; int N = int(P.size()) - 1; auto on = [&](float z, int& i) { i = 0; while (i < N && P[i].z < z) i++; return P[i]; }; float z0 = h.bole, z1 = P[N].z; float a = g.f() * 6.28f; int i;
        for (int k = 0; k < h.limbs; k++) { float t = (k + g.f() * .7f) / h.limbs; if (k == 0) t = 0; float z = mixf(z0, z1, h.lead > .8f ? std::pow(t, .85f) : t * .92f); vec3 q = on(z, i); a += 2.39996f + g.gauss() * .35f; if (i < N) limb(id, i, q, mixf(h.a0, h.a1, t) + g.gauss() * 7, a); }
        for (int k = 0; k < h.stems; k++) { float b = a + 6.28f * k / h.stems + g.gauss() * .25f; limb(id, N, P[N], k == 0 ? h.a1 * .5f : mixf(h.a1, h.lead > .8f ? h.a1 : (h.a0 + h.a1) * .5f, g.f()), b); }
        if (h.bole > 1.2f) for (int k = 0; k < 2; k++) { vec3 q = on(h.bole * g.range(.55f, .95f), i); float b = g.f() * 6.28f; int c = int(s.size()); Seg S; S.level = 1; S.stub = true; vec3 d = normalize(vec3{std::cos(b), std::sin(b), .5f}); for (int j = 0; j < 3; j++) S.p.push_back(q + d * (j * (h.dbh * .5f + .035f) / 2)); s.push_back(S); s[id].kids.push_back({i, c}); }       // sawn-off limbs
    }
    // A tree traced from the film: every limb is a string of points (metres from the foot, east, north, up) with its radius at both ends; the generator only smooths it, roughens it a little and hangs the branches on it.
    void steer(const Shape& f) {
        std::vector<std::vector<float>> T; { const char* c = f.limbs; T.emplace_back(); while (*c) { if (*c == ';') { T.emplace_back(); c++; } else if (*c == ' ' || *c == '\n') c++; else { char* e; T.back().push_back(std::strtof(c, &e)); if (e == c) { c++; continue; } c = e; } } }
        off = {f.cx, f.cy}; std::vector<vec3> tip; std::vector<int> ids;
        for (auto& q : T) {
            if (q.size() < 8) continue; int m = int(q.size() - 2) / 3; std::vector<vec3> a; for (int k = 0; k < m; k++) a.push_back({q[size_t(2 + k * 3)], q[size_t(3 + k * 3)], q[size_t(4 + k * 3)]}); int from = -1, at = 0, lv = ids.empty() ? 0 : 1;
            if (lv) { float best = 1e9f; for (int id : ids) for (size_t k = 0; k < s[size_t(id)].p.size(); k++) { float e = length(s[size_t(id)].p[k] - a[0]) + (k == 0 ? .3f : 0); if (e < best) { best = e; from = id; at = int(k); } } a[0] = s[size_t(from)].p[size_t(at)]; } else if (a[0].z > -.2f) a.insert(a.begin(), {a[0].x, a[0].y, -.25f});
            std::vector<vec3> w{a[0]}; const float st = lv ? .34f : .28f; vec3 jit{};
            for (int k = 0; k + 1 < m + (a.size() > size_t(m) ? 1 : 0); k++) { int M = int(a.size()); vec3 p0 = a[size_t(std::max(0, k - 1))], p1 = a[size_t(k)], p2 = a[size_t(k + 1)], p3 = a[size_t(std::min(M - 1, k + 2))]; float l = length(p2 - p1); int n = std::max(1, int(l / st + .5f)); for (int j = 1; j <= n; j++) { float t = float(j) / n, t2 = t * t, t3 = t2 * t; vec3 c = (p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3) * .5f; jit = jit * .75f + vec3{g.gauss(), g.gauss(), g.gauss()} * (lv ? .022f : .006f); w.push_back(c + jit); } }
            vec3 e = normalize(w.back() - w[w.size() > 4 ? w.size() - 4 : 0]); float on = lv ? room(w.back(), normalize(e + vec3{0, 0, .15f}), h.height) * g.range(.9f, 1.05f) : 0; int id = shoot(lv, w[0], w[1] - w[0], on > .6f ? on : 0, from, at, &w); s[size_t(id)].g0 = q[0]; s[size_t(id)].g1 = q[1]; s[size_t(id)].gn = int(w.size()); ids.push_back(id);      // beyond the picture's edge the limb grows on by itself
        }
        girth();
    }
    void build() {
        vec3 d = normalize(vec3{g.gauss() * .035f, g.gauss() * .035f, 1}); off = {d.x * h.height + g.gauss() * h.R * .06f, d.y * h.height + g.gauss() * h.R * .06f};
        if (h.bole <= 0) { std::vector<vec3> st; float a = g.f() * 6.28f; s.push_back({}); s[0].level = 0; s[0].p = {{0, 0, -.25f}, {0, 0, .02f}, {0, 0, .12f}}; for (int k = 0; k < h.stems; k++) { a += 6.28f / h.stems + g.gauss() * .25f; limb(0, 2, {std::cos(a) * .10f, std::sin(a) * .10f, .08f}, mixf(h.a1, h.a0, g.f()), a); } }
        else shoot(0, {0, 0, -.25f}, d, std::max(h.bole * 1.12f, h.height * h.lead) + .25f);
        girth();
    }
    void girth() {                                      // a limb is as thick as the number of twigs it feeds asks for: a power law through the last twig and the trunk at breast height, steeper among the twigs
        std::vector<float> foot(s.size(), 0.f); std::vector<std::vector<float>> M(s.size()); for (int i = int(s.size()) - 1; i >= 0; i--) { Seg& b = s[i]; int n = int(b.p.size()); M[i].assign(n, 0); if (b.stub) continue; for (auto& k : b.kids) M[i][k.first] += foot[k.second]; float a = b.level < 3 ? .5f : 1; for (int k = n - 1; k >= 0; k--) { a += M[i][k]; M[i][k] = a; } foot[i] = a; }
        float X = std::log(std::max(20.f, M[0][std::min<size_t>(3, M[0].size() - 1)])), Y = std::log(h.dbh * .5f / h.twig), c = (.40f - Y / X) / X, b1 = 2 * Y / X - .40f; if (h.bole <= 0) { c = 0; b1 = Y / X * 1.12f; } const float slim = h.dbh > .7f ? .74f : h.dbh > .55f ? .86f : 1;
        std::vector<std::pair<int, int>> root(s.size(), {-1, 0}); for (size_t k = 0; k < s.size(); k++) for (auto& c : s[k].kids) root[size_t(c.second)] = {int(k), c.first};
        for (size_t i = 0; i < s.size(); i++) { Seg& b = s[i]; int n = int(b.p.size()); b.r.assign(n, 0); if (b.stub) { float r = h.dbh * .11f; b.r = {r * 1.35f, r * 1.1f, r}; continue; } for (int k = 0; k < n; k++) { float x = std::log(std::max(1.f, M[i][k])); b.r[k] = h.twig * std::exp(b1 * x + c * x * x); if (b.level >= 3) b.r[k] *= 1 + .7f * float(n - 1 - k) / n; if (b.level == 0) b.r[k] *= 1 + .03f * clampf(1.35f - b.p[k].z, 0, 1) - .035f * clampf(b.p[k].z - 1.35f, 0, 3); } if (b.level == 1) for (int k = 0; k < n; k++) b.r[k] *= mixf(h.height < 5 ? .66f : slim, 1.f, float(k) / n);
            if (b.level && b.level < 3) { b.r[0] *= 1.28f; if (n > 2) b.r[1] *= 1.09f; }
            if (b.g0 > 0) { float L = 0, a = 0; int m = std::min(n, b.gn); for (int k = 1; k < m; k++) L += length(b.p[k] - b.p[k - 1]); for (int k = 0; k < n; k++) { if (k && k < m) a += length(b.p[k] - b.p[k - 1]); b.r[k] = k < m ? mixf(b.g0, b.g1, std::pow(a / std::max(.01f, L), .85f)) : mixf(b.g1, h.twig * 3, std::pow(float(k - m + 1) / (n - m + 1), .8f)); } }
            if (int u = root[i].first; u >= 0 && b.level > 1) { float top = .86f * s[size_t(u)].r[size_t(root[i].second)]; if (b.r[0] > top) { float q = top / b.r[0]; for (auto& r : b.r) r = std::max(r * q, h.twig); } } }      // nothing is thicker than the wood it grows from
              // traced limbs keep the girth of the film
    }
};
static int species(const std::string& s0) {
    std::string s = s0.substr(0, s0.find('|')); for (auto& c : s) c = char(std::tolower(c)); auto has = [&](const char* k) { return s.find(k) != std::string::npos; }; if (has("old walk") || has("gnarled")) return H_OLD; if (has("young walk")) return H_FRONT; if (has("old plane")) return H_OPLANE; if (has("katsura")) return H_YOUNG; if (has("old japanese maple")) return H_ACER; if (has("lawn maple") || has("october maple")) return H_MAPLE; if (has("chanticleer")) return H_UPRIGHT; if (has("spreading")) return H_SPREAD; if (has("fan ")) return H_FAN; if (has("japanese maple")) return H_JMAPLE; if (has("fastigiate") || has("columnar")) return H_COLUMN; if (has("plane") || has("sycamore")) return H_PLANE; if (has("locust") || has("coffeetree") || has("pagoda")) return H_LOCUST; if (has("elm") || has("zelkova") || has("hackberry")) return H_ELM; if (has("oak") || has("sweetgum") || has("tulip") || has("basswood") || has("linden")) return H_OAK; if (has("ginkgo") || has("maidenhair")) return H_GINKGO; if (has("hornbeam") || has("beech")) return H_YOUNG; if (has("pear") || has("maple") || has("ash")) return H_PEAR; if (has("magnolia") || has("serviceberry") || has("lilac")) return H_MAGNOLIA; if (has("crab") || has("apple")) return H_CRAB; if (has("cherry") || has("redbud") || has("hawthorn") || has("dogwood") || has("plum")) return H_CHERRY; return H_PEAR;
}

// Where a tree of the register stands and how: habit, variant, turn and size, drawn from its own place so that a new tree elsewhere changes nothing here. After a '|' the species may carry orders: "American Elm|v1 y130 k1.2 h14" (variant, turn in degrees, scale or height in metres).
struct Stand { int s = 0, v = 0; float yaw = 0, k = 1, seed = 0; const Shape* shape = nullptr; std::string name; };
static Habit shapeHabit(const Shape& f) { Habit h = H[H_PLANE]; for (auto& q : H) if (!strcmp(q.id, f.habit)) h = q; h.id = f.id; h.height = f.height; h.R = f.R; h.base = f.base; h.dbh = f.dbh; h.bole = std::max(h.bole, .5f); return h; }
static Stand stand(const Tree& t) {
    Stand q; Rng g(uint64_t(hash2(int(std::floor(t.p.x * 8)), int(std::floor(t.p.y * 8)))) + 77); q.s = species(t.species); q.v = g.i(variants(q.s)); const Habit& h = H[q.s]; float dbh = clampf(t.dbh, .08f, 1.2f); q.k = clampf(std::pow(dbh / h.dbh, .62f), .36f, 1.30f) * g.range(.94f, 1.06f); q.yaw = g.f() * 6.283f; q.seed = g.f();
    if (size_t o = t.species.find('|'); o != std::string::npos) for (const char* c = t.species.c_str() + o + 1; *c;) { char a = *c++; if (a == ' ') continue; char* e; float f = std::strtof(c, &e); if (e == c) break; c = e; if (a == 'v') q.v = int(f) % variants(q.s); else if (a == 'y') q.yaw = f * PI / 180; else if (a == 'k') q.k = f; else if (a == 'h') q.k = f / h.height; }
    q.name = std::string(h.id) + char('0' + q.v); for (auto& f : kShapes) if (std::fabs(f.x - t.p.x) < .8f && std::fabs(f.y - t.p.y) < .8f) { q.shape = &f; q.k = 1; q.yaw = 0; q.name = std::string(f.id) + "0"; } return q;
}
