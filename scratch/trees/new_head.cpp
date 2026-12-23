// Procedural trees: scaffold limbs with elbows, side branches filling a crown outline, girths from the pipe model (a limb is as thick as the twigs it feeds),
// twig cards for the haze of a bare winter crown and leaf cards for summer.
#include "world.h"
struct Habit {
    const char* id; Mat bark; int leaf; Tint lt; float height, dbh;     // bark, leaf card and tint; size of the prototype in metres
    float bole, lead;                                   // height of the first limb (m); height the leader keeps, as a share of the tree (it forks there)
    int limbs, stems; float a0, a1;                     // limbs along the leader, limbs at its fork (or stems from the ground when there is no bole); limb angle from the vertical, lowest and highest
    float R, base, wide, cone;                          // crown: half width (m), lowest twigs (m), height of the widest part (share of the crown), 0 round .. 1 pointed
    float wander, elbow, up, droop;                     // restlessness, sharp bends per metre, how strongly limbs turn up, how far their ends hang
    float s1, s2, s3; float l2, twig;                   // spacing of branches on limbs, shoots on branches, twigs on shoots (m); length of branches against what is left of the limb; radius of the last twig
    float haze; Tint bt, tt;                            // extra fine twigs carried by cards; bark tint, twig tint
};
static const Habit H[] = {
    {"plane", M_BARK_PLANE, 0, {240, 250, 225}, 19, .72f, 3.2f, .62f, 11, 3, 78, 34, 9.2f, 2.2f, .50f, .0f, .62f, .42f, .16f, .10f, .52f, .24f, .12f, .46f, .0026f, 1.0f, {250, 244, 228}, {176, 158, 140}},
    {"elm", M_BARK_ROUGH, 1, {225, 235, 215}, 19, .62f, 3.6f, .40f, 6, 4, 46, 20, 7.6f, 3.4f, .68f, .0f, .34f, .20f, .30f, .34f, .46f, .20f, .10f, .52f, .0020f, 1.5f, {150, 142, 134}, {150, 134, 126}},
    {"oak", M_BARK_ROUGH, 1, {215, 230, 200}, 17, .50f, 2.6f, .97f, 30, 2, 92, 34, 5.6f, 1.6f, .22f, .80f, .32f, .10f, .05f, .10f, .40f, .19f, .10f, .46f, .0021f, 1.2f, {150, 142, 134}, {146, 128, 118}},
    {"locust", M_BARK_ROUGH, 2, {255, 255, 225}, 13, .42f, 2.8f, .55f, 8, 3, 58, 30, 5.8f, 2.6f, .60f, .0f, .55f, .30f, .20f, .12f, .46f, .24f, .13f, .50f, .0024f, .8f, {128, 118, 110}, {140, 122, 112}},
    {"ginkgo", M_BARK_ROUGH, 1, {255, 250, 190}, 14, .36f, 2.8f, .95f, 17, 2, 58, 30, 3.8f, 2.4f, .36f, .50f, .26f, .10f, .28f, .0f, .46f, .20f, .12f, .36f, .0032f, .5f, {205, 198, 186}, {176, 164, 150}},
    {"pear", M_BARK_SMOOTH, 1, {235, 245, 230}, 10.5f, .30f, 2.0f, .66f, 12, 4, 44, 18, 3.4f, 1.8f, .46f, .20f, .30f, .14f, .32f, .0f, .34f, .17f, .10f, .48f, .0020f, 1.2f, {170, 160, 152}, {150, 132, 122}},
    {"cherry", M_BARK_SMOOTH, 1, {225, 235, 205}, 6.6f, .28f, 1.5f, .34f, 3, 5, 62, 36, 4.0f, 1.2f, .56f, .0f, .50f, .34f, .16f, .10f, .34f, .16f, .09f, .56f, .0019f, 1.3f, {150, 128, 120}, {158, 124, 118}},
    {"magnolia", M_BARK_SMOOTH, 5, {250, 255, 240}, 6.2f, .20f, .0f, .0f, 0, 5, 44, 14, 3.6f, .7f, .56f, .0f, .55f, .34f, .26f, .0f, .40f, .20f, .13f, .52f, .0026f, .7f, {206, 200, 192}, {176, 160, 150}},
    {"old", M_BARK_ROUGH, 2, {250, 252, 225}, 13.5f, .58f, 2.7f, .30f, 3, 3, 62, 30, 6.2f, 2.5f, .60f, .0f, .72f, .52f, .22f, .16f, .44f, .22f, .12f, .54f, .0024f, 1.0f, {118, 110, 104}, {132, 116, 108}},
    {"fan", M_BARK_ROUGH, 1, {240, 248, 225}, 8.6f, .27f, 1.75f, .72f, 13, 4, 50, 16, 3.3f, 1.7f, .56f, .10f, .34f, .12f, .22f, .0f, .34f, .17f, .10f, .50f, .0018f, 1.5f, {138, 126, 118}, {150, 130, 122}},
    {"column", M_BARK_SMOOTH, 1, {230, 240, 215}, 9.0f, .22f, .5f, .97f, 58, 2, 26, 10, 1.05f, .3f, .30f, .45f, .22f, .06f, .40f, .0f, .26f, .13f, .08f, .60f, .0018f, 2.2f, {140, 128, 120}, {150, 122, 110}},
};
enum { H_PLANE, H_ELM, H_OAK, H_LOCUST, H_GINKGO, H_PEAR, H_CHERRY, H_MAGNOLIA, H_OLD, H_FAN, H_COLUMN };
struct Seg { std::vector<vec3> p; std::vector<float> r; int level; bool stub = false; std::vector<std::pair<int, int>> kids; };       // kids: node index, child segment
struct Grow {
    const Habit& h; Rng g; std::vector<Seg> s; std::vector<std::pair<vec3, vec3>> tips; vec2 off{}; float ex = 2.5f;
    Grow(const Habit& q, int seed) : h(q), g(uint64_t(seed) * 131 + 7) {}
    float edge(vec3 p) const {                          // 0 on the axis, 1 on the crown outline
        float t = (p.z - h.base) / (h.height - h.base); if (t > 1) return 2; t = std::max(t, .0f); float u = t < h.wide ? (h.wide - t) / h.wide : (t - h.wide) / (1 - h.wide); float round = std::sqrt(std::max(0.f, 1 - u * u)), pt = 1 - u; float f = t < h.wide ? mixf(.42f, 1.f, round) : mixf(round, pt, h.cone); return length(vec2{p.x - off.x * t, p.y - off.y * t}) / std::max(.05f, h.R * f);
    }
    float room(vec3 p, vec3 d, float most) const { float t = 0; while (t < most) { t += .3f; vec3 q = p + d * t; if (edge(q) > 1 || q.z < h.base * .55f) break; } return t; }
    static void basis(vec3 a, vec3& u, vec3& v) { u = std::fabs(a.z) < .95f ? normalize(cross(a, vec3{0, 0, 1})) : normalize(cross(a, vec3{1, 0, 0})); v = cross(u, a); }          // u level, v upward
    int shoot(int lv, vec3 p, vec3 d, float L, int from = -1, int at = 0) {
        const float DS[5] = {.42f, .36f, .24f, .15f, .10f}; const int most[5] = {48, 34, 20, 7, 2}; int n = std::max(lv == 0 ? 6 : lv == 4 ? 1 : 2, std::min(most[lv], int(L / DS[lv] + .5f))); float ds = L / n; int id = int(s.size()); s.push_back({}); s[id].level = lv; if (from >= 0) s[from].kids.push_back({at, id});
        std::vector<vec3> P{p}; d = normalize(d); vec3 bend = vec3{g.gauss(), g.gauss(), g.gauss() * .6f} * (.10f * h.wander), d0 = d; struct Side { int at; vec3 p, d; float L; int lv; }; std::vector<Side> side; const float WS[5] = {.10f, .34f, .40f, .42f, .35f};
        float sp = lv == 1 ? h.s1 : lv == 2 ? h.s2 : lv == 3 ? h.s3 : 0, nx = lv == 1 ? std::min(1.1f, L * .20f) + g.f() * sp : lv == 2 ? L * .12f + g.f() * sp : L * .10f + g.f() * sp; int sd = g.f() < .5f ? 1 : -1, node = 0; float gone = 0;
        for (int k = 1; k <= n; k++) {
            float t = float(k) / n, q = std::sqrt(ds); d += vec3{g.gauss(), g.gauss(), g.gauss() * .8f} * (h.wander * WS[lv] * q) + bend * ds; if (lv == 0) d += (d0 - d) * .25f;
            if (lv == 1) d.z += ds * (h.up * (.35f + .9f * t) - h.droop * smoothstep(.55f, 1, t) * .8f); else if (lv == 2) d.z += ds * (h.up * .55f - h.droop * t * .9f); else if (lv > 2) d.z += ds * (h.up * .5f - h.droop * 1.1f); d = normalize(d);
            if ((lv == 1 || lv == 2) && k > 1 && k < n - 1 && g.f() < h.elbow * ds * (lv == 1 ? 1.f : 1.5f)) {     // the leading bud died here once: a side shoot took over and the old line goes on as a lesser branch
                vec3 u, v; basis(d, u, v); float a = g.f() * 2 * PI; vec3 e = normalize(u * std::cos(a) + v * (std::sin(a) + .35f)); float w = g.range(.40f, .85f); vec3 old = normalize(d - e * (w * .55f)); if (lv < 3) side.push_back({k - 1, p, old, (L - gone) * g.range(.30f, .6f), lv + 1}); d = normalize(d + e * w);
            }
            if (lv > 0) { float e = edge(p + d * ds); if (e > 1 && k > 2) { if (lv < 3) { vec3 in = normalize(vec3{-p.x, -p.y, p.z > h.height * .8f ? -.6f * h.R : .35f * h.R}); d = normalize(d + in * .55f); } if (e > 1.12f) break; } if (d.z < -.1f && p.z < h.base * .75f) d.z = std::fabs(d.z) * .4f; d = normalize(d); }
            p += d * ds; gone += ds; P.push_back(p); float left = L - gone;
            while (sp > 0 && gone >= nx && k < n) {                                        // side branches, left and right by turns, a few on top
                nx += sp * g.range(.55f, 1.45f) * (lv == 1 ? mixf(1.15f, .8f, t) : 1); node++; vec3 u, v; basis(d, u, v); float az = (lv == 1 ? .35f : .20f) + g.gauss() * (lv == 1 ? .55f : .45f); vec3 o = u * (std::cos(az) * sd) + v * std::sin(az); if (g.f() < .9f) sd = -sd; float a = ((lv == 1 ? 50.f : 46.f) + g.gauss() * 10) * PI / 180; vec3 c = normalize(d * std::cos(a) + o * std::sin(a));
                float l = lv == 1 ? std::min(h.l2 * left + .55f, room(p, c, 5.5f) + .3f) * g.range(.45f, 1.1f) : lv == 2 ? (.46f * left + .22f) * g.range(.55f, 1.15f) : (.34f * left + .07f) * g.range(.6f, 1.2f); if (l < (lv == 1 ? .4f : lv == 2 ? .16f : .06f)) continue; side.push_back({k, p, c, l, lv + 1});
            }
        }
        int N = int(P.size()) - 1; s[id].p = P;
        if (lv && lv < 3 && N > 1) for (int e = 0; e < 2; e++) { vec3 u, v; basis(d, u, v); float a = g.range(.25f, .6f) * (e ? 1.f : -1.f); side.push_back({N, p, normalize(d + u * a + v * g.gauss() * .2f), (lv == 1 ? 1.5f : .6f) * g.range(.6f, 1.2f), lv + 1}); }      // ends in a fork
        if (lv >= 3) tips.push_back({p, d});
        if (lv == 0) trunk(id); for (auto& q : side) if (q.at <= N) shoot(q.lv, q.p, q.d, q.L, id, q.at); return id;
    }
    void limb(int id, int at, vec3 p, float ang, float az) { ang *= PI / 180; vec3 d{std::cos(az) * std::sin(ang), std::sin(az) * std::sin(ang), std::cos(ang)}; float L = room(p, normalize(d + vec3{0, 0, .25f}), 1.5f * h.height); shoot(1, p, d, std::max(1.f, L * g.range(.92f, 1.12f)), id, at); }
    void trunk(int id) {
        auto P = s[id].p; int N = int(P.size()) - 1; auto on = [&](float z, int& i) { i = 0; while (i < N && P[i].z < z) i++; return P[i]; }; float z0 = h.bole, z1 = P[N].z; float a = g.f() * 6.28f; int i;
        for (int k = 0; k < h.limbs; k++) { float t = (k + g.f() * .7f) / h.limbs; if (k == 0) t = 0; float z = mixf(z0, z1, h.lead > .8f ? std::pow(t, .85f) : t * .92f); vec3 q = on(z, i); a += 2.39996f + g.gauss() * .35f; if (i < N) limb(id, i, q, mixf(h.a0, h.a1, t) + g.gauss() * 7, a); }
        for (int k = 0; k < h.stems; k++) { float b = a + 6.28f * k / h.stems + g.gauss() * .25f; limb(id, N, P[N], k == 0 ? h.a1 * .5f : mixf(h.a1, h.lead > .8f ? h.a1 : (h.a0 + h.a1) * .5f, g.f()), b); }
        if (h.bole > 1.2f) for (int k = 0; k < 2; k++) { vec3 q = on(h.bole * g.range(.55f, .95f), i); float b = g.f() * 6.28f; int c = int(s.size()); Seg S; S.level = 1; S.stub = true; vec3 d = normalize(vec3{std::cos(b), std::sin(b), .5f}); for (int j = 0; j < 3; j++) S.p.push_back(q + d * (j * (h.dbh * .5f + .035f) / 2)); s.push_back(S); s[id].kids.push_back({i, c}); }       // sawn-off limbs
    }
    void build() {
        vec3 d = normalize(vec3{g.gauss() * .035f, g.gauss() * .035f, 1}); off = {d.x * h.height + g.gauss() * h.R * .06f, d.y * h.height + g.gauss() * h.R * .06f};
        if (h.bole <= 0) { std::vector<vec3> st; float a = g.f() * 6.28f; s.push_back({}); s[0].level = 0; s[0].p = {{0, 0, -.25f}, {0, 0, .02f}, {0, 0, .12f}}; for (int k = 0; k < h.stems; k++) { a += 6.28f / h.stems + g.gauss() * .25f; limb(0, 2, {std::cos(a) * .10f, std::sin(a) * .10f, .08f}, mixf(h.a1, h.a0, g.f()), a); } }
        else shoot(0, {0, 0, -.25f}, d, std::max(h.bole * 1.12f, h.height * h.lead) + .25f);
        girth();
    }
    void girth() {                                      // a limb is as thick as the number of twigs it feeds asks for: a power law through the last twig and the trunk at breast height, steeper among the twigs
        std::vector<float> foot(s.size(), 0.f); std::vector<std::vector<float>> M(s.size()); for (int i = int(s.size()) - 1; i >= 0; i--) { Seg& b = s[i]; int n = int(b.p.size()); M[i].assign(n, 0); if (b.stub) continue; for (auto& k : b.kids) M[i][k.first] += foot[k.second]; float a = b.level < 3 ? .5f : 1; for (int k = n - 1; k >= 0; k--) { a += M[i][k]; M[i][k] = a; } foot[i] = a; }
        float X = std::log(std::max(20.f, M[0][std::min<size_t>(3, M[0].size() - 1)])), Y = std::log(h.dbh * .5f / h.twig), c = (.40f - Y / X) / X, b1 = 2 * Y / X - .40f; if (h.bole <= 0) { c = 0; b1 = Y / X * 1.12f; }
        for (size_t i = 0; i < s.size(); i++) { Seg& b = s[i]; int n = int(b.p.size()); b.r.assign(n, 0); if (b.stub) { float r = h.dbh * .11f; b.r = {r * 1.35f, r * 1.1f, r}; continue; } for (int k = 0; k < n; k++) { float x = std::log(std::max(1.f, M[i][k])); b.r[k] = h.twig * std::exp(b1 * x + c * x * x); if (b.level >= 3) b.r[k] *= 1 + .7f * float(n - 1 - k) / n; if (b.level == 0) b.r[k] *= 1 + .03f * clampf(1.35f - b.p[k].z, 0, 1) - .035f * clampf(b.p[k].z - 1.35f, 0, 3); } if (b.level && b.level < 3) { b.r[0] *= 1.16f; if (n > 2) b.r[1] *= 1.05f; } }
    }
};
