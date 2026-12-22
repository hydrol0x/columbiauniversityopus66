// Philosophy Hall (McKim, Mead & White, 1910-11), BIN 1084458, between Kent Hall and St Paul's Chapel. The long fronts look west over the
// Thinker's lawn and east over the Revson deck; both have eleven window bays, the short ends three. Every storey height, bay and
// pilaster was measured on straightened stills of the December 2021 film (seconds 924, 928, 940, 1004, 1028, 1140, 1158, 1204) with cameras
// solved together; wall planes, eaves, ridge, chimneys and steps come from the city's 2017 lidar. The west and east fronts are alike except
// for the middle arch, which holds the doors on the west side and a window on the east.
#include "campus.h"
#include <array>
namespace {
// ---- measured frame ------------------------------------------------------------------------------------------------
const float XW = 100.05f, XE = 117.65f, YS = -61.95f, YN = -17.50f, XC = (XW + XE) / 2, YC = (YS + YN) / 2, HX = (XE - XW) / 2, HY = (YN - YS) / 2;
const float Z_P = 46.48f, Z_D = 46.75f, Z_B = 47.50f, Z_I0 = 51.27f, Z_I1 = 51.53f, Z_S0 = 54.03f, Z_S1 = 54.38f, Z_A0 = 57.90f, Z_A1 = 58.42f, Z_F1 = 59.10f, Z_K = 59.74f;      // foot moulding, dado, foot of the lower order, impost band, second-floor sill band, architrave, frieze, middle cornice
const float Z_T0 = 63.28f, Z_T1 = 63.71f, Z_AT = 66.08f, Z_SO = 66.36f, Z_CO = 66.80f, Z_G = 67.55f, Z_RIDGE = 72.15f;      // attic sill band, top of the upper order, soffit, top of the stone, gutter, ridge
const float OUT = .12f, PIER = .10f, DADO = .20f, PLIN = .17f;            // how far pilasters, channelled piers, dado and base stand in front of the brick
const Tint LT{206, 203, 199}, LP{213, 211, 208}, LE{160, 154, 149}, SO{136, 129, 126}, SW{170, 167, 157}, BK{226, 235, 242}, GN{214, 178, 166}, CU{218, 200, 210};      // trim, pilasters, middle cornice, sooty eaves, sashes, brick, granite of the steps, sheet copper
struct Op { float x, hw, z0, z1; bool arch; float rv; bool stone = false; };      // stone: the reveal is lined with limestone whatever the wall is made of
// ---- mesh helpers ----------------------------------------------------------------------------------------------------
// Wall at depth y cut by openings, sliced so arches and channelled joints come out as clean quads. ashlar > 0 lets the shader draw block joints.
void cut(MeshBuilder& b, float x0, float x1, float y, float z0, float z1, const std::vector<Op>& op, Mat m, float course = 0, float joint = 0, float ashlar = 0) {
    std::vector<float> z{z0, z1}; int nc = course > 0 ? std::max(1, int((z1 - z0) / course + .5f)) : 0; float ch = nc ? (z1 - z0) / nc : 0; for (int c = 1; c < nc && joint > 0; c++) { z.push_back(z0 + c * ch - joint / 2); z.push_back(z0 + c * ch + joint / 2); }
    for (auto& o : op) { z.push_back(o.z0); z.push_back(o.z1); if (o.arch) { float sp = o.z1 - o.hw; for (int k = 0; k < 11; k++) z.push_back(sp + o.hw * std::sin(PI / 2 * k / 11)); } }
    std::sort(z.begin(), z.end()); std::vector<float> q; for (float f : z) if (f >= z0 - 1e-4f && f <= z1 + 1e-4f && (q.empty() || f - q.back() > .002f)) q.push_back(f);
    auto half = [](const Op& o, float zz) { float sp = o.z1 - o.hw; if (!o.arch || zz <= sp) return o.hw; float t = (zz - sp) / o.hw; return t >= 1 ? 0.f : o.hw * std::sqrt(1 - t * t); }; size_t v0 = b.v.size();
    for (size_t k = 0; k + 1 < q.size(); k++) {
        float a = q[k], c = q[k + 1], mid = (a + c) / 2, d = 0; if (nc && joint > 0) { float r = (mid - z0) / ch, f = (r - std::round(r)) * ch; if (std::fabs(f) < joint / 2 && r > .3f && r < nc - .3f) d = joint * .8f; } float yy = y + d, xa = x0, xb = x0;
        std::vector<const Op*> act; for (auto& o : op) if (o.z0 < mid && o.z1 > mid) act.push_back(&o); std::sort(act.begin(), act.end(), [](auto* p, auto* r) { return p->x < r->x; });
        auto seg = [&](float l0, float l1, float r0, float r1) { if (r0 - l0 < 1e-3f && r1 - l1 < 1e-3f) return; Tint t0 = b.tint; if (d > 0) b.tint = {uint8_t(t0.r * .52f), uint8_t(t0.g * .51f), uint8_t(t0.b * .50f)}; b.quad({l0, yy, a}, {r0, yy, a}, {r1, yy, c}, {l1, yy, c}, m); b.tint = t0; if (d > 0) { b.quad({l0, y, a}, {r0, y, a}, {r0, yy, a}, {l0, yy, a}, m); b.quad({l1, yy, c}, {r1, yy, c}, {r1, y, c}, {l1, y, c}, m); } };
        for (auto* o : act) { float h0 = half(*o, a), h1 = half(*o, c); seg(xa, xb, o->x - h0, o->x - h1); xa = o->x + h0; xb = o->x + h1; if (o->rv > 0) { Tint t1 = b.tint; Mat rm = o->stone ? M_LIMESTONE : m; if (o->stone) b.tint = {222, 219, 211}; b.quad({o->x - h0, y, a}, {o->x - h0, y + o->rv, a}, {o->x - h1, y + o->rv, c}, {o->x - h1, y, c}, rm); b.quad({o->x + h0, y + o->rv, a}, {o->x + h0, y, a}, {o->x + h1, y, c}, {o->x + h1, y + o->rv, c}, rm);  b.tint = t1; } }
        seg(xa, xb, x1, x1);
    }
    for (auto& o : op) if (o.rv > 0) { Tint t1 = b.tint; Mat rm = o.stone ? M_LIMESTONE : m; if (o.stone) b.tint = {222, 219, 211}; b.quad({o.x - o.hw, y, o.z0}, {o.x + o.hw, y, o.z0}, {o.x + o.hw, y + o.rv, o.z0}, {o.x - o.hw, y + o.rv, o.z0}, rm); if (!o.arch) b.quad({o.x - o.hw, y + o.rv, o.z1}, {o.x + o.hw, y + o.rv, o.z1}, {o.x + o.hw, y, o.z1}, {o.x - o.hw, y, o.z1}, rm);  b.tint = t1; }
    float ac = ashlar > 0 ? ashlar : nc ? ch : 0; if (ac > .2f && ac < 2.5f) { float ph = z0 / ac - std::floor(z0 / ac); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ac * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }
}
void jointed(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }
// Moulding swept round an opening: jambs and head (flat or round), optionally the sill too. prof = (outward offset, projection), y = wall plane.
void archivolt(MeshBuilder& b, float x, float hw, float z0, float z1, bool arch, const std::vector<vec2>& pr, float y, Mat m, int S = 16, bool bottom = false) {
    struct N { float x, z; vec2 d; }; std::vector<N> p; float sp = arch ? z1 - hw : z1; p.push_back({x - hw, z0, bottom ? vec2{-1, -1} : vec2{-1, 0}});
    if (arch) for (int s = 0; s <= S; s++) { float t = PI - PI * s / S; p.push_back({x + hw * std::cos(t), sp + hw * std::sin(t), {std::cos(t), std::sin(t)}}); } else { p.push_back({x - hw, z1, {-1, 1}}); p.push_back({x + hw, z1, {1, 1}}); }
    p.push_back({x + hw, z0, bottom ? vec2{1, -1} : vec2{1, 0}}); if (bottom) p.push_back(p[0]);
    for (size_t k = 0; k + 1 < p.size(); k++) for (size_t q = 0; q + 1 < pr.size(); q++) { if (std::fabs(p[k].x - p[k + 1].x) + std::fabs(p[k].z - p[k + 1].z) < 1e-4f) continue; auto V = [&](const N& n, vec2 f) { return vec3{n.x + n.d.x * f.x, y - f.y, n.z + n.d.y * f.x}; }; if (length(pr[q + 1] - pr[q]) < 1e-4f) continue; b.quad(V(p[k], pr[q]), V(p[k + 1], pr[q]), V(p[k + 1], pr[q + 1]), V(p[k], pr[q + 1]), m); }
}
// A pair of quads is enough for a sash pane; frames are boxes. x0..x1, z0..z1 is the clear light, y the face of the lower sash.
void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, float mid = .5f) {
    float s = .042f, zm = mixf(z0, z1, mid); if (l == 0) for (int u = 0; u < 2; u++) { float a = u ? zm - .025f : z0, c = u ? z1 : zm + .025f, yy = y + (u ? 0.f : .045f); b.box({x0, yy, a}, {x0 + s, yy + .04f, c}, M_SASH, 1 | 8 | 16 | 32); b.box({x1 - s, yy, a}, {x1, yy + .04f, c}, M_SASH, 2 | 8 | 16 | 32); b.box({x0 + s, yy, a}, {x1 - s, yy + .04f, a + s}, M_SASH, 1 | 2 | 8 | 16); b.box({x0 + s, yy, c - s}, {x1 - s, yy + .04f, c}, M_SASH, 1 | 2 | 8 | 32); }
    else { b.quad({x0, y, zm - .04f}, {x1, y, zm - .04f}, {x1, y, zm + .04f}, {x0, y, zm + .04f}, M_SASH); }
    b.quad({x0, y + .055f, z0}, {x1, y + .055f, z0}, {x1, y + .055f, z1}, {x0, y + .055f, z1}, M_GLASS);
}
// Register a prototype drawn at true size round the middle of its opening. The half size is stored as an anchor, so the room behind the glass knows how big the window is.
void reg(World& w, const char* nm, float hw, float hh, std::vector<MeshBuilder>& L, std::vector<float> d, bool shadow = false, bool collide = false) {
    Proto p; p.name = nm; p.nlod = int(L.size()); p.shadow = shadow; p.collide = collide; p.radius = std::max(1.f, hw); for (size_t l = 0; l < L.size(); l++) { p.dist[l] = d[l]; for (auto& v : L[l].v) { v.u = v.p.x / hw; v.v = v.p.z / hh; v.p.x = v.p.z = 0; v.ex[1] = v.mat == M_GLASS ? 0 : 255; } p.lod[l].v = L[l].v; p.lod[l].i = L[l].i; } w.addProto(std::move(p));
}
// ---- prototypes ------------------------------------------------------------------------------------------------------
void part(World& w, const char* nm, std::vector<MeshBuilder>& L, std::vector<float> d, float rad = 1.5f, bool shadow = false) { Proto p; p.name = nm; p.nlod = int(L.size()); p.shadow = shadow; p.radius = rad; for (size_t l = 0; l < L.size(); l++) { p.dist[l] = d[l]; for (auto& v : L[l].v) { v.u = v.v = 0; if (v.mat != M_GLASS) v.ex[1] = 255; } p.lod[l].v = L[l].v; p.lod[l].i = L[l].i; } w.addProto(std::move(p)); }
void frameRect(MeshBuilder& b, float hw, float z0, float z1, float t, float y0, float y1, Mat m) { b.box({-hw, y0, z0}, {-hw + t, y1, z1}, m, 8 | 16 | 32); b.box({hw - t, y0, z0}, {hw, y1, z1}, m, 8 | 16 | 32); b.box({-hw + t, y0, z1 - t}, {hw - t, y1, z1}, m, 1 | 2 | 8 | 32); b.box({-hw + t, y0, z0}, {hw - t, y1, z0 + t}, m, 1 | 2 | 8 | 16); }
void single(World& w, const char* nm, float W, float H, float mid) { std::vector<MeshBuilder> L(3); float hw = W / 2, hh = H / 2; for (int l = 0; l < 3; l++) { auto& b = L[l]; if (l < 2) frameRect(b, hw, -hh, hh, .045f, -.05f, .08f, M_SASH); else { b.quad({-hw, -.05f, -hh}, {-hw + .045f, -.05f, -hh}, {-hw + .045f, -.05f, hh}, {-hw, -.05f, hh}, M_SASH); b.quad({hw - .045f, -.05f, -hh}, {hw, -.05f, -hh}, {hw, -.05f, hh}, {hw - .045f, -.05f, hh}, M_SASH); } sash(b, -hw + .045f, hw - .045f, -hh + .045f, hh - .045f, 0, l, mid); } reg(w, nm, hw, hh, L, {28, 90, 900}); }
const float AW = 1.27f, AZ0 = 47.52f, AZ1 = 52.87f;                       // clear light of the big arches
// Big arched window: two tall one-over-one sashes either side of a broad mullion, a transom bar at the springing and a fan of thin bars.
void archWin(World& w) {
    std::vector<MeshBuilder> L(3); const float hw = AW, hh = (AZ1 - AZ0) / 2, zc = (AZ0 + AZ1) / 2, sp = hh - hw, mu = .13f, f = .09f, zr = 49.05f - zc, zt0 = 51.36f - zc, zt1 = 51.52f - zc;
    for (int l = 0; l < 3; l++) { auto& b = L[l]; int S = l == 2 ? 8 : 18; b.box({-mu, -.08f, -hh}, {mu, .06f, zt0}, M_SASH, 8 | 16 | 32 | (l == 2 ? 3 : 0)); b.box({-hw, -.09f, zt0}, {hw, .07f, zt1}, M_SASH, 1 | 2 | 8);
        for (int s = -1; s <= 1; s += 2) { float a = s < 0 ? -hw + f : mu, c = s < 0 ? -mu : hw - f; b.box({s < 0 ? -hw : hw - f, -.05f, -hh}, {s < 0 ? -hw + f : hw, .07f, sp}, M_SASH, 8 | 16 | 32); sash(b, a, c, -hh + .05f, zt0, 0, l, (zr + hh) / (zt0 + hh)); b.quad({s < 0 ? -hw : 0, .055f, zt1}, {s < 0 ? 0 : hw, .055f, zt1}, {s < 0 ? 0 : hw, .055f, sp}, {s < 0 ? -hw : 0, .055f, sp}, M_GLASS); }
        for (int s = 0; s < S; s++) { float t0 = PI * s / S, t1 = PI * (s + 1) / S; b.tri({0, .055f, sp}, {hw * std::cos(t0), .055f, sp + hw * std::sin(t0)}, {hw * std::cos(t1), .055f, sp + hw * std::sin(t1)}, M_GLASS); }
        archivolt(b, 0, hw - f, sp, sp + hw - f, true, {{0, -.07f}, {0, .05f}, {f, .05f}}, 0, M_SASH, S); if (l == 2) continue;
        archivolt(b, 0, .30f, zt1, sp + .30f, true, {{0, -.04f}, {0, .03f}, {.035f, .03f}, {.035f, -.04f}}, 0, M_SASH, 8);
        for (int k = 1; k < 7; k++) { float t = PI * k / 7; vec3 d{std::cos(t), 0, std::sin(t)}, n{-d.z, 0, d.x}, o = vec3{0, -.03f, sp} + d * .33f, e = vec3{0, -.03f, sp} + d * (hw - f + .01f); n = n * .014f; b.quad(o - n, e - n, e + n, o + n, M_SASH); b.quad(o + n, e + n, o + n, o + n, M_SASH); b.quad(o - n, o + n, e + n, e - n, M_SASH); } }
    reg(w, "phi_arch", hw, hh, L, {30, 95, 900});
}
void trims(World& w) {
    auto mk = [&](const char* n, const std::function<void(MeshBuilder&, int)>& f, float d0 = 45, float d1 = 900, float rad = 1.5f) { std::vector<MeshBuilder> L(2); for (int l = 0; l < 2; l++) { L[l].tint = {}; f(L[l], l); } part(w, n, L, {d0, d1}, rad); };
    static const std::vector<vec2> AR = {{0, -.02f}, {0, .05f}, {.025f, .065f}, {.33f, .065f}, {.345f, .095f}, {.40f, .105f}, {.42f, .075f}, {.46f, .10f}, {.50f, .16f}, {.55f, .185f}, {.60f, .165f}, {.60f, -.01f}}, AR1 = {{0, 0}, {0, .06f}, {.33f, .065f}, {.36f, .10f}, {.50f, .16f}, {.60f, .17f}, {.60f, 0}};
    mk("phi_arch_tr", [](MeshBuilder& b, int l) { archivolt(b, 0, AW, 0, AZ1 - Z_B, true, l ? AR1 : AR, 0, M_LIMESTONE, l ? 10 : 24); }, 50, 900, 5.5f);
    for (int k = 0; k < 2; k++) mk(k ? "phi_great_w" : "phi_great_e", [k](MeshBuilder& b, int l) { archivolt(b, 0, 1.5f, 0, 53.02f - (k ? 46.31f : Z_B), true, l ? AR1 : AR, 0, M_LIMESTONE, l ? 10 : 26); }, 50, 900, 6.5f);
    mk("phi_disc", [](MeshBuilder& b, int l) { int S = l ? 10 : 28; b.lathe({{.40f, 0}, {.40f, .06f}, {.38f, .085f}, {.33f, .085f}, {.29f, .055f}, {.26f, .035f}, {.10f, .035f}, {.075f, .045f}, {.05f, .07f}, {0, .075f}}, S, {0, 0, 0}, M_LIMESTONE); for (auto& v : b.v) { vec3 p = v.p, n = unpackN(v.n); v.p = {p.x, -p.z, p.y}; v.n = packN({n.x, -n.z, n.y}); } }, 40, 700, .5f);
}
void smallParts(World& w) {
    std::vector<MeshBuilder> L(2); for (int l = 0; l < 2; l++) { auto& b = L[l]; b.tint = {84, 78, 74}; b.cyl({0, .02f, 0}, {0, -.05f, 0}, .085f, .07f, l ? 6 : 14, M_LIMESTONE); b.tint = {}; } part(w, "phi_boss", L, {40, 220}, .3f);
    // cresting: a tall antefix every .86 m and a lower one between
    if (int id = w.proto("antefix_copper"); id >= 0) { Proto q = w.protos[id]; q.name = "phi_crest"; q.radius = 1; for (auto& M : q.lod) { Mesh s = M; uint32_t n = uint32_t(M.v.size()); for (auto& v : M.v) v.p = {v.p.x * .92f, v.p.y, v.p.z * .74f}; for (auto& v : s.v) { v.p = {v.p.x * .66f + .43f, v.p.y, v.p.z * .48f}; M.v.push_back(v); } for (auto i : s.i) M.i.push_back(i + n); } w.addProto(std::move(q)); }
    // the doors: a pair of dark oak leaves with tall lights, a transom, two-light glazing and a fan, origin at the middle of the sill
    std::vector<MeshBuilder> D(2); const float hw = 1.20f, zs = 51.52f - 46.45f, zt = 2.72f; const Tint OAK{86, 62, 52}, OD{62, 50, 46};
    for (int l = 0; l < 2; l++) { auto& b = D[l]; int S = l ? 10 : 20; b.tint = OAK; b.box({-hw, -.06f, zt}, {hw, .10f, zt + .24f}, M_WOOD, 1 | 2 | 8); b.box({-hw, -.05f, zs - .10f}, {hw, .10f, zs + .06f}, M_WOOD, 1 | 2 | 8); for (int s = -1; s <= 1; s += 2) b.box({s < 0 ? -hw : hw - .12f, -.04f, 0}, {s < 0 ? -hw + .12f : hw, .10f, zs}, M_WOOD, 8 | 16 | 32); b.box({-.06f, -.03f, zt + .24f}, {.06f, .10f, zs - .1f}, M_WOOD, 8 | 16 | 32); if (!l) for (float x : {-.60f, .60f}) b.box({x - .025f, .0f, zt + .24f}, {x + .025f, .10f, zs - .1f}, M_WOOD, 8 | 16 | 32); if (!l) b.box({-hw + .12f, .0f, 3.95f}, {hw - .12f, .10f, 4.0f}, M_WOOD, 1 | 2 | 8);
        for (int s = -1; s <= 1; s += 2) { float a = s < 0 ? -hw + .12f : .01f, c = s < 0 ? -.01f : hw - .12f, m = (a + c) / 2; b.tint = OAK; cut(b, a, c, .03f, .02f, zt, {{m, .30f, 1.02f, zt - .20f, false, .05f}}, M_WOOD); if (!l) { archivolt(b, m, .32f, .24f, .84f, false, {{0, 0}, {0, .02f}, {.04f, .03f}, {.04f, 0}}, .03f, M_WOOD, 4, true); b.tint = {150, 118, 70}; b.cyl({s * .09f, -.05f, 1.0f}, {s * .09f, -.05f, 1.45f}, .015f, .015f, 6, M_BRONZE); } b.tint = {}; b.quad({m - .30f, .08f, 1.02f}, {m + .30f, .08f, 1.02f}, {m + .30f, .08f, zt - .20f}, {m - .30f, .08f, zt - .20f}, M_GLASS); }
        b.tint = {}; b.quad({-hw, .06f, zt + .2f}, {hw, .06f, zt + .2f}, {hw, .06f, zs}, {-hw, .06f, zs}, M_GLASS); for (int s = 0; s < S; s++) { float t0 = PI * s / S, t1 = PI * (s + 1) / S; b.tri({0, .06f, zs}, {hw * std::cos(t0), .06f, zs + hw * std::sin(t0)}, {hw * std::cos(t1), .06f, zs + hw * std::sin(t1)}, M_GLASS); }
        b.tint = OD; archivolt(b, 0, hw - .10f, zs, zs + hw - .10f, true, {{0, -.07f}, {0, .05f}, {.10f, .05f}}, 0, M_WOOD, S); if (!l) for (int k = 1; k < 6; k++) { float t = PI * k / 6; vec3 d{std::cos(t), 0, std::sin(t)}, n{-d.z, 0, d.x}, o = vec3{0, 0, zs} + d * .05f, e = vec3{0, 0, zs} + d * (hw - .1f); n = n * .018f; b.quad(o - n, e - n, e + n, o + n, M_WOOD); b.quad(o - n, o + n, e + n, e - n, M_WOOD); } b.tint = {}; }
    { Proto p; p.name = "phi_door"; p.nlod = 2; p.shadow = false; p.collide = true; p.radius = 5; for (int l = 0; l < 2; l++) { p.dist[l] = l ? 700.f : 40.f; for (auto& v : D[l].v) { v.u = v.v = 0; v.ex[1] = v.mat == M_GLASS ? 0 : 255; } p.lod[l].v = D[l].v; p.lod[l].i = D[l].i; } w.addProto(std::move(p)); }
}
// ---- the walls ---------------------------------------------------------------------------------------------------------
struct Side { vec3 o; float yaw, half; bool lng; int k; float foot; };    // k: 0 south, 1 east, 2 north, 3 west; x runs left to right as seen from outside, from the middle of the wall
struct Ctx { World& w; const Side& s; MeshBuilder& b; void in(Tint t = {}) { b.frame({s.o.x, s.o.y, 0}, s.yaw); b.tint = t; } vec3 at(float x, float y, float z) const { float c = std::cos(s.yaw), q = std::sin(s.yaw); return {s.o.x + x * c - y * q, s.o.y + x * q + y * c, z}; }
    void put(const char* n, float x, float y, float z, float hw = 0, float hh = 0, Tint t = {}, float seed = -1, float sc = 1) { w.put(n, at(x, y, z), s.yaw, hw, hh, t, sc, seed); }
    void slab(float x0, float x1, float out, float z0, float z1, Mat m, int skip = 8) { b.box({x0, -out, z0}, {x1, .02f, z1}, m, skip); } };
void sweep(World& w, const Path& p, const std::vector<Prof>& pr, Mat m, Tint t, float ashlar = 0) { size_t v0 = w.st.v.size(); w.st.frame({0, 0, 0}); w.st.tint = t; w.st.sweep(p.p, p.closed, pr, 0, m); w.st.tint = {}; if (ashlar > 0) jointed(w.st, v0, ashlar, pr[0].z); }
void mould(MeshBuilder& b, float x0, float x1, const std::vector<Prof>& pr, Mat m) { for (size_t k = 0; k + 1 < pr.size(); k++) b.quad({x0, -pr[k].o, pr[k].z}, {x1, -pr[k].o, pr[k].z}, {x1, -pr[k + 1].o, pr[k + 1].z}, {x0, -pr[k + 1].o, pr[k + 1].z}, m); }
// what is behind a pane follows from the seed (see shadeGlass in facade.glsl): look for one that gives the room, blind or light seen in the film
enum View { DARK, HALF, FULL, LIT, LITHALF };
float seedFor(View v, int k) {
    auto h = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .07f + .0173f * k; s -= std::floor(s);
    for (int i = 0; i < 80000; i++, s += .013171f) { s -= std::floor(s); float q = s * 911 + 1, b = h(q * 2.17f), r = h(q * 1.93f), c = h(q * 6.31f), warm = h(q * 13.7f); bool lit = r > .96f, dark = r < .4f, none = b > .58f && b < .88f, half = b > .15f && b < .54f && c > .35f, full = b < .13f;
        if ((v == DARK && dark && none) || (v == HALF && dark && half) || (v == FULL && dark && full && h(q * 3.3f) > .5f && h(q * 8.3f) < .35f) || (v == LIT && lit && none && warm < .5f && h(q * 4.7f) > .75f) || (v == LITHALF && lit && half && warm < .5f)) break; }
    return s;
}
struct Bay { float x; char k; };                                          // p, s plain sashes in brick (p with a mezzanine), a big arch with stone-framed pairs above, c middle arch, n sash in a stone frame
View look(const Side& s, const Bay& q, int fl, int j) {                    // fl: 0 ground, 1 mezzanine, 2 second, 3 third, 4 attic storey; j: left or right of a pair
    float u = q.x; if (s.k == 3) { if (fl == 0 && u < -9) return LIT; if (fl == 0 && u < 0) return j ? DARK : HALF; }
    if (s.k == 0 && fl == 0 && q.k == 'a') return FULL;
    if (s.k == 1) { if (fl == 0 && u > 9) return LIT; if (fl == 3 && u > 14) return u < 17 ? LIT : LITHALF; if (fl == 2 && u > 9) return FULL; if (fl == 1) return u > 5 && u < 6 ? LIT : u > 0 ? HALF : FULL; if (fl == 3 && u > 5 && u < 6) return LITHALF; if (fl == 4 && u < -5 && u > -7) return FULL; }
    static const View mix[11] = {DARK, HALF, DARK, HALF, DARK, FULL, DARK, HALF, DARK, HALF, DARK}; return mix[(s.k * 5 + fl * 7 + int(u * 1.7f + 60) * 3 + j * 4) % 11];
}
void pilaster(Ctx& c, float x, float hw, float hu) {
    auto& b = c.b; const Mat M = M_LIMESTONE; c.in(LP); c.slab(x - hw, x + hw, OUT, Z_B + .44f, 57.42f, M, 8 | 16 | 32);
    b.box({x - hw - .06f, -OUT - .07f, Z_B}, {x + hw + .06f, .02f, Z_B + .24f}, M, 8 | 16); for (auto p : {std::array<float, 4>{.05f, .24f, .055f, .30f}, {.055f, .30f, .025f, .36f}, {.025f, .36f, .02f, .41f}, {.02f, .41f, .0f, .44f}}) { auto V = [&](int i, float o, float z) { return vec3{x + (i == 0 || i == 3 ? -1 : 1) * (hw + o), i < 1 || i > 2 ? .0f : -OUT - o, Z_B + z}; }; auto W = [&](int i, float o, float z) { return i == 0 ? vec3{x - hw - o, 0, Z_B + z} : i == 1 ? vec3{x - hw - o, -OUT - o, Z_B + z} : i == 2 ? vec3{x + hw + o, -OUT - o, Z_B + z} : vec3{x + hw + o, 0, Z_B + z}; }; (void)V; for (int i = 0; i < 3; i++) b.quad(W(i, p[0], p[1]), W(i + 1, p[0], p[1]), W(i + 1, p[2], p[3]), W(i, p[2], p[3]), M); }
    c.put("phi_cap", x, -OUT, 57.40f, 0, 0, LP, 0, hw / .52f); b.tint = LT; c.slab(x - hw + .02f, x + hw - .02f, .05f, Z_A1, Z_F1 + .02f, M, 8 | 16 | 32); c.put("phi_boss", x, -.05f, (Z_A1 + Z_F1) / 2 + .02f);
    // upper order: a small splayed foot and a moulded cap
    b.tint = LP; c.slab(x - hu, x + hu, OUT, Z_K + .22f, 65.72f, M, 8 | 16 | 32); auto ring = [&](float o0, float z0, float o1, float z1) { vec3 A[4] = {{x - hu - o0, 0, z0}, {x - hu - o0, -OUT - o0, z0}, {x + hu + o0, -OUT - o0, z0}, {x + hu + o0, 0, z0}}, B[4] = {{x - hu - o1, 0, z1}, {x - hu - o1, -OUT - o1, z1}, {x + hu + o1, -OUT - o1, z1}, {x + hu + o1, 0, z1}}; for (int i = 0; i < 3; i++) b.quad(A[i], A[i + 1], B[i + 1], B[i], M); };
    ring(.10f, Z_K, .10f, Z_K + .10f); ring(.10f, Z_K + .10f, .03f, Z_K + .17f); ring(.03f, Z_K + .17f, 0, Z_K + .22f); ring(0, 65.72f, .03f, 65.73f); ring(.03f, 65.73f, .03f, 65.78f); ring(.03f, 65.78f, .0f, 65.80f); ring(0, 65.80f, .02f, 65.88f); ring(.02f, 65.88f, .10f, 65.98f); ring(.10f, 65.98f, .11f, Z_AT); b.tint = {};
}
void side(World& w, const Side& s, const std::vector<Bay>& B, const std::vector<vec2>& pil, const std::vector<vec2>& pier) {      // pil: middle and half width of the pilasters on the right half; pier: from, to of the channelled piers
    Ctx c{w, s, w.st}; auto& b = w.st; const float H = s.half; const Mat ST = M_LIMESTONE; std::vector<Op> g, up, mz, base, dado;
    for (auto& q : B) { bool W0 = s.k == 3 && q.k == 'c';
        if (q.k == 'a') { g.push_back({q.x, AW, Z_B, AZ1, true, .42f, true}); base.push_back({q.x, .66f, 45.40f, 46.14f, false, .34f}); if (s.k) dado.push_back({q.x, 1.52f, Z_D + .07f, 47.32f, false, .34f}); }
        if (q.k == 'c') { g.push_back({0, 1.5f, W0 ? 46.45f : Z_B, 53.02f, true, 0}); if (W0) { base.push_back({0, 2.12f, 0, 60, false, 0}); dado.push_back({0, 2.12f, 0, 60, false, .2f}); } }
        if (q.k == 's') { g.push_back({q.x, .61f, Z_B, Z_I0, false, .36f}); base.push_back({q.x, .66f, 45.40f, 46.14f, false, .34f}); }
        if (q.k == 'p') { g.push_back({q.x, .62f, Z_B, 49.80f, false, .36f}); g.push_back({q.x, .62f, Z_I1, 53.15f, false, .36f}); base.push_back({q.x, .66f, 45.40f, 46.14f, false, .34f}); }
        if (q.k == 'n') g.push_back({q.x, .95f, Z_B, Z_I0, false, 0});
        if (q.k == 'a' || q.k == 'c') { up.push_back({q.x, 1.7f, Z_S1, 57.7f, false, 0}); mz.push_back({q.x, 1.7f, Z_K + .05f, 62.8f, false, 0}); mz.push_back({q.x, 1.7f, Z_T1, 65.9f, false, 0}); }
        else { if (q.k == 'n') up.push_back({q.x, .95f, Z_S1, 57.7f, false, 0}); else up.push_back({q.x, .615f, Z_S1, 57.50f, false, .36f}); mz.push_back({q.x, .615f, Z_K + .05f, 62.57f, false, .36f}); mz.push_back({q.x, .615f, Z_T1, 65.70f, false, .36f}); } }
    // brick, floor by floor
    c.in(BK); cut(b, -H, H, 0, Z_B - .1f, Z_S0 + .1f, g, M_BRICK_HALL); cut(b, -H, H, 0, Z_S0 + .1f, Z_K, up, M_BRICK_HALL); cut(b, -H, H, 0, Z_K, Z_AT + .1f, mz, M_BRICK_HALL);
    // foot: ashlar down into the areaway, moulded plinth, plain dado open under the arches
    c.in(LT); cut(b, -H - PLIN, H + PLIN, -PLIN, s.foot, 46.52f, base, ST, 0, 0, .56f); b.tint = LP; cut(b, -H - DADO, H + DADO, -DADO, Z_D - .02f, 47.34f, dado, ST, 0, 0, .70f);
    // channelled piers: out at the corners, and one on each half of the long fronts
    for (auto& p : pier) for (int m = -1; m <= 1; m += 2) { bool cor = p.y > H - .01f; float x0 = m > 0 ? p.x : -p.y - (cor ? PIER : 0), x1 = m > 0 ? p.y + (cor ? PIER : 0) : -p.x; c.in(LP); for (int k = 0; k < 2; k++) { float z0 = k ? Z_K : Z_B, z1 = k ? Z_AT : Z_A0 + .02f; cut(b, x0, x1, -PIER, z0, z1, {}, ST, k ? .424f : .52f, .042f); if (!(cor && m < 0)) b.quad({x0, 0, z0}, {x0, -PIER, z0}, {x0, -PIER, z1}, {x0, 0, z1}, ST); if (!(cor && m > 0)) b.quad({x1, -PIER, z0}, {x1, 0, z0}, {x1, 0, z1}, {x1, -PIER, z1}, ST); } b.tint = LT; b.box({x0 + (cor && m < 0 ? PIER - .05f : 0), -.05f, Z_A1}, {x1 - (cor && m > 0 ? PIER - .05f : 0), .02f, Z_F1 + .02f}, ST, 8 | 16 | 32); }
    for (auto& p : pil) for (int m = -1; m <= 1; m += 2) pilaster(c, m * p.x, p.y, .40f);
    // bands from pier to pilaster; the impost band also stops against the arches
    auto bands = [&](std::vector<vec2> solid, const std::vector<Prof>& pr) { for (auto& p : pier) { solid.push_back({p.x, p.y + 1}); solid.push_back({-p.y - 1, -p.x}); } std::sort(solid.begin(), solid.end(), [](vec2 a, vec2 z) { return a.x < z.x; }); for (size_t k = 0; k + 1 < solid.size(); k++) if (solid[k + 1].x - solid[k].y > .02f) mould(b, solid[k].y, solid[k + 1].x, pr, ST); };
    std::vector<vec2> lo, hi; for (auto& p : pil) for (int m = -1; m <= 1; m += 2) { lo.push_back({m * p.x - p.y, m * p.x + p.y}); hi.push_back({m * p.x - .40f, m * p.x + .40f}); } auto arches = lo; for (auto& q : B) if (q.k == 'a' || q.k == 'c') { float r = q.k == 'a' ? 1.85f : 2.08f; arches.push_back({q.x - r, q.x + r}); }
    c.in(LT); bands(arches, {{0, Z_I0}, {.05f, Z_I0}, {.05f, Z_I1 - .06f}, {.075f, Z_I1 - .04f}, {.075f, Z_I1}, {-.1f, Z_I1 + .01f}}); bands(lo, {{0, Z_S0}, {.055f, Z_S0}, {.055f, Z_S0 + .15f}, {.075f, Z_S0 + .20f}, {.115f, Z_S0 + .25f}, {.115f, Z_S1 - .02f}, {-.26f, Z_S1 + .01f}}); bands(hi, {{0, Z_T0}, {.05f, Z_T0}, {.05f, Z_T0 + .27f}, {.075f, Z_T0 + .31f}, {.115f, Z_T0 + .36f}, {.115f, Z_T1 - .02f}, {-.26f, Z_T1 + .02f}});
    // windows and their surrounds
    int n = 0; auto win = [&](const char* nm, float x, float y, float z0, float z1, float hw, View v) { c.put(nm, x, y, (z0 + z1) / 2, hw, (z1 - z0) / 2, SW, seedFor(v, s.k * 97 + n++ * 7)); };
    auto panel = [&](float x, float hw, float z0, float z1, const std::vector<Op>& o) { c.in(LT); cut(b, x - hw, x + hw, -.05f, z0, z1, o, ST); b.quad({x - hw, .02f, z0}, {x - hw, -.05f, z0}, {x - hw, -.05f, z1}, {x - hw, .02f, z1}, ST); b.quad({x + hw, -.05f, z0}, {x + hw, .02f, z0}, {x + hw, .02f, z1}, {x + hw, -.05f, z1}, ST); b.quad({x - hw, -.05f, z1}, {x + hw, -.05f, z1}, {x + hw, .02f, z1}, {x - hw, .02f, z1}, ST); archivolt(b, x, hw - .13f, z0, z1 - (z1 < 63.2f && z1 > 62 ? .13f : -.05f), false, {{0, -.0f}, {.02f, .03f}, {.08f, .035f}, {.10f, .05f}, {.13f, .05f}, {.13f, 0}}, -.05f, ST, 4); };
    for (auto& q : B) { float x = q.x;
        if (q.k == 'a') { c.put("phi_arch_tr", x, 0, Z_B, 0, 0, LP); c.put("phi_key", x, -.06f, 52.93f, 0, 0, LP); win("phi_arch", x, .36f, AZ0, AZ1, AW, look(s, q, 0, 0)); c.in(LT); b.box({x - AW, -.02f, Z_B - .12f}, {x + AW, .44f, AZ0}, ST, 8 | 16);
            if (s.k) { b.tint = {150, 146, 140}; b.quad({x - 1.55f, .12f, Z_D}, {x + 1.55f, .12f, Z_D}, {x + 1.55f, .12f, Z_B}, {x - 1.55f, .12f, Z_B}, ST); }
            if (s.k == 0) for (int m = -1; m <= 1; m += 2) c.put("phi_disc", x + m * 2.3f, 0, 53.2f, 0, 0, LP); else for (int k = 0; k < 8; k++) c.put("baluster", x + (k - 3.5f) * .36f, -DADO + .13f, Z_D + .06f, 0, 0, LP, 0, .64f);
            if (s.k == 2) for (int m = -1; m <= 1; m += 2) c.put("phi_disc", x + m * 2.3f, 0, 53.2f, 0, 0, LP); }
        if (q.k == 's') win("phi_dh", x, .29f, Z_B + .02f, Z_I0, .61f, look(s, q, 0, 0)); if (q.k == 'p') { win("phi_dh", x, .29f, Z_B + .02f, 49.80f, .62f, look(s, q, 0, q.x > 6)); win("phi_sq", x, .29f, Z_I1 + .02f, 53.15f, .62f, look(s, q, 1, q.x > 6)); }
        if (q.k == 'n') { panel(x, 1.10f, Z_B, Z_I0 + .01f, {{x, .625f, Z_B + .02f, 50.95f, false, .34f}}); win("phi_dh", x, .27f, Z_B + .04f, 50.95f, .625f, look(s, q, 0, 0)); panel(x, 1.10f, Z_S1, Z_A0 + .02f, {{x, .625f, Z_S1 + .01f, 57.50f, false, .30f}}); c.in(LT); b.box({x - .75f, -.045f, 52.83f}, {x + .75f, .02f, 53.38f}, ST, 8); }
        if (q.k == 'a' || q.k == 'c') { const float z[3][4] = {{Z_S1, Z_A0 + .02f, Z_S1 + .01f, 57.50f}, {Z_K, 62.98f, Z_K + .05f, 62.57f}, {Z_T1, Z_AT, Z_T1 + .03f, 65.70f}}; for (int f = 0; f < 3; f++) { panel(x, 1.85f, z[f][0], z[f][1], {{x - .875f, .675f, z[f][2], z[f][3], false, .38f}, {x + .875f, .675f, z[f][2], z[f][3], false, .38f}}); for (int m = 0; m < 2; m++) win(f == 2 ? "phi_sq" : "phi_dh", x + (m ? .875f : -.875f), .27f, z[f][2], z[f][3], .675f, look(s, q, f + 2, m)); } }
        else { win("phi_dh", x, .29f, Z_S1 + .01f, 57.50f, .615f, look(s, q, 2, q.x > 6)); win("phi_dh", x, .29f, Z_K + .05f, 62.57f, .615f, look(s, q, 3, q.x > 6)); win("phi_sq", x, .29f, Z_T1 + .02f, 65.70f, .615f, look(s, q, 4, q.x > 6)); }
        if (q.k != 'c' && q.k != 'n') win("phi_sq", x, -PLIN + .30f, 45.40f, 46.14f, .66f, DARK); }
    if (!s.lng) for (auto& p : pil) for (int m = -1; m <= 1; m += 2) { c.in({58, 58, 60}); b.box({m * p.x - .20f, -.44f, 51.02f}, {m * p.x + .20f, -.20f, 51.20f}, M_IRON); b.box({m * p.x - .04f, -.24f, 50.96f}, {m * p.x + .04f, -.10f, 51.06f}, M_IRON); }      // small floodlights (seconds 1204, 1208)
    b.tint = {};
}
// The middle arch: a deep stone recess with a coffered vault. West: the doors; east: an arched window.
void greatArch(World& w, const Side& s) {
    Ctx c{w, s, w.st}; auto& b = w.st; const bool W = s.k == 3; const float R = 1.5f, zs = 51.52f, D = 1.20f, z0 = W ? 46.45f : Z_B, ri = 1.20f; const Mat M = M_LIMESTONE; c.put(W ? "phi_great_w" : "phi_great_e", 0, 0, W ? 46.31f : Z_B, 0, 0, LP); c.put("phi_key", 0, -.06f, 53.08f, 0, 0, LP); for (int m = -1; m <= 1; m += 2) c.put("phi_disc", m * 2.15f, 0, 53.42f, 0, 0, LP);
    c.in(W ? Tint{124, 118, 114} : Tint{176, 172, 166}); size_t v0 = b.v.size(); b.quad({-R, -.02f, z0}, {-R, D, z0}, {-R, D, zs}, {-R, -.02f, zs}, M); b.quad({R, D, z0}, {R, -.02f, z0}, {R, -.02f, zs}, {R, D, zs}, M); jointed(b, v0, .56f, z0);
    auto P = [&](float t, float r, float y) { return vec3{r * std::cos(t), y, zs + r * std::sin(t)}; }; auto strip = [&](float t0, float t1, float y0, float y1, float h, int n) { float r = R - h; for (int k = 0; k < n; k++) { float a = mixf(t0, t1, float(k) / n), e = mixf(t0, t1, float(k + 1) / n); b.quad(P(e, r, y0), P(e, r, y1), P(a, r, y1), P(a, r, y0), M); if (h > 0) { b.quad(P(a, R, y0), P(e, R, y0), P(e, r, y0), P(a, r, y0), M); b.quad(P(a, r, y1), P(e, r, y1), P(e, R, y1), P(a, R, y1), M); } } if (h > 0) for (int q = 0; q < 2; q++) { float a = q ? t1 : t0; if (q) b.quad(P(a, R, y0), P(a, R, y1), P(a, r, y1), P(a, r, y0), M); else b.quad(P(a, r, y0), P(a, r, y1), P(a, R, y1), P(a, R, y0), M); } };
    strip(0, PI, -.02f, D, 0, 30); for (float y : {-.02f, .56f, D - .12f}) strip(0, PI, y, y + .12f, .06f, 30); for (int k = 0; k <= 5; k++) { float t = PI * k / 5, e = .045f; float t0 = std::max(0.f, t - e), t1 = std::min(PI, t + e); strip(t0, t1, .10f, .56f, .06f, 1); strip(t0, t1, .68f, D - .12f, .06f, 1); }
    c.in(W ? Tint{112, 104, 100} : Tint{206, 203, 196}); cut(b, -R, R, D, z0, 53.1f, {{0, ri, z0 + (W ? 0 : .02f), zs + ri, true, .25f, true}}, M); archivolt(b, 0, ri, z0, zs + ri, true, {{0, 0}, {0, .03f}, {.10f, .04f}, {.13f, .02f}, {.13f, 0}}, D, M, 16); b.tint = {214, 204, 196}; b.box({-R, -.10f, z0 - .15f}, {R, D + .3f, z0}, W ? M_GRANITE : M, 1 | 2 | 8 | 16); b.tint = {};
    if (!W) { c.put("phi_arch", 0, D + .2f, (z0 + .02f + zs + ri) / 2, ri, (zs + ri - z0 - .02f) / 2, SW, seedFor(DARK, 5)); return; }
    c.put("phi_door", 0, D + .16f, z0); vec3 l = c.at(-.8f, .6f, 48.6f); light(w, l, WARM, 26, 3);
}
void roof(World& w) {
    auto& b = w.st; const Path wall = rectPath(XW, YS, XE, YN); const Mat M = M_LIMESTONE;
    Path open; open.closed = false; for (vec2 q : {vec2{XW, YC - 2.12f}, vec2{XW, YS}, vec2{XE, YS}, vec2{XE, YN}, vec2{XW, YN}, vec2{XW, YC + 2.12f}}) open.p.push_back(q);      // the foot mouldings stop at the doors
    sweep(w, open, {{PLIN, Z_P}, {.29f, Z_P + .02f}, {.29f, Z_P + .12f}, {.25f, Z_P + .19f}, {.22f, Z_P + .24f}, {DADO, Z_D}}, M, LT); sweep(w, open, {{DADO, 47.28f}, {.22f, 47.29f}, {.25f, 47.34f}, {.30f, 47.38f}, {.30f, 47.46f}, {.27f, 47.48f}, {-.02f, Z_B + .01f}}, M, LP);
    sweep(w, wall, {{0, Z_A0 - .01f}, {.13f, Z_A0}, {.13f, Z_A0 + .17f}, {.155f, Z_A0 + .18f}, {.155f, Z_A0 + .33f}, {.18f, Z_A0 + .37f}, {.24f, Z_A0 + .43f}, {.24f, Z_A1 - .02f}, {0, Z_A1 + .01f}}, M, {184, 180, 175});
    sweep(w, wall, {{.0f, Z_F1 - .02f}, {.07f, Z_F1}, {.07f, Z_F1 + .10f}, {.13f, Z_F1 + .18f}, {.15f, Z_F1 + .24f}, {.27f, Z_F1 + .26f}, {.27f, Z_F1 + .42f}, {.30f, Z_F1 + .47f}, {.345f, Z_F1 + .55f}, {.345f, Z_K - .04f}, {0, Z_K + .02f}}, M, LE);
    sweep(w, wall, {{0, Z_AT - .02f}, {.14f, Z_AT}, {.14f, Z_AT + .12f}, {.18f, Z_AT + .16f}, {.27f, Z_AT + .25f}, {.29f, Z_SO}, {.95f, Z_SO}, {.95f, Z_SO - .03f}, {.98f, Z_SO - .03f}, {.98f, Z_CO - .12f}, {1.0f, Z_CO - .1f}, {1.0f, Z_CO}}, M, SO);
    sweep(w, wall, {{.96f, Z_CO - .01f}, {1.01f, Z_CO}, {1.01f, Z_CO + .16f}, {1.04f, Z_CO + .28f}, {1.10f, Z_CO + .44f}, {1.14f, Z_CO + .50f}, {1.14f, Z_CO + .62f}, {1.10f, Z_CO + .64f}, {1.10f, Z_G - .04f}, {1.13f, Z_G - .02f}, {1.13f, Z_G}, {.70f, Z_G}, {.45f, Z_G - .42f}, {.02f, Z_G - .44f}, {-.25f, Z_G - .05f}}, M_COPPER, CU);       // copper gutter
    along(wall, .86f, 1.09f, [&](vec2 q, float yaw) { w.put("phi_crest", {q.x, q.y, Z_G - .01f}, yaw, 0, 0, CU); });
    hipRoof(w, wall, Z_G - .20f, -.20f, HX - .08f, Z_RIDGE - Z_G + .20f, M_COPPER, M_COPPER, CU, CU);
    const Tint BC{250, 244, 246}, CP{196, 190, 182}; for (float y : {-30.15f, -49.30f}) { const float x = 108.82f; boxW(w, {x - 1.45f, y - .93f, 70.0f}, {x + 1.45f, y + .93f, 73.62f}, M_BRICK_HALL, BC, 16 | 32); boxW(w, {x - 1.50f, y - .98f, 73.38f}, {x + 1.50f, y + .98f, 73.62f}, M_BRICK_HALL, BC, 32); boxW(w, {x - 1.58f, y - 1.06f, 73.62f}, {x + 1.58f, y + 1.06f, 73.80f}, M, CP); boxW(w, {x - 1.66f, y - 1.14f, 73.80f}, {x + 1.66f, y + 1.14f, 74.0f}, M, CP); boxW(w, {x - 1.45f, y - .93f, 74.0f}, {x + 1.45f, y + .93f, 74.14f}, M, CP, 16); boxW(w, {x - 1.1f, y - .6f, 74.14f}, {x + 1.1f, y + .6f, 74.17f}, M_DARK, {}, 16); }
    boxW(w, {111.3f, -36.45f, 69.6f}, {113.3f, -35.25f, 71.55f}, M_COPPER, {120, 118, 122}, 16); boxW(w, {111.2f, -36.55f, 71.55f}, {113.4f, -35.15f, 71.64f}, M_COPPER, {120, 118, 122}); boxW(w, {116.0f, -40.65f, 67.9f}, {117.2f, -39.0f, 69.06f}, M_COPPER, CU, 16);                                                  // hatch and skylight (lidar)
}
// Granite steps, two-stage cheeks and the pair of bronze lamps (treads, cheeks: lidar; lamps: film, seconds 924 and 928).
void steps(World& w) {
    const float zg = std::min(w.groundZ(95.6f, YC), 45.6f), zl = 46.31f; const int N = 5; const float r = (zl - zg) / N; for (int k = 0; k < N; k++) boxW(w, {96.02f + .5f * k, YC - 2.85f, zg - .3f + (k ? r * k : 0)}, {k == N - 1 ? XW : 96.02f + .5f * (k + 1) + .02f, YC + 2.85f, zg + r * (k + 1)}, M_GRANITE, GN, 2 | 4 | 8 | 16);
    w.st.frame({0, 0, 0}); w.st.tint = {70, 70, 72}; { const float y = YC - 2.72f, R = .024f; const vec3 q[3] = {{99.55f, y, zl}, {98.08f, y, zl}, {96.10f, y, zg}}; const vec3 u{0, 0, .92f}; w.st.tube({q[0] + u, q[1] + u, q[2] + u}, R, 6, M_IRON); w.st.tube({q[0] + u * .5f, q[1] + u * .5f, q[2] + u * .5f}, R * .7f, 5, M_IRON); for (vec3 p : {q[0], q[1], mix(q[1], q[2], .5f), q[2]}) w.st.cyl(p - u * .1f, p + u, R, R, 6, M_IRON); } w.st.tint = {};      // one handrail, on the south side
    for (int m = -1; m <= 1; m += 2) { float a = YC + m * 2.85f, c = YC + m * 3.95f, y0 = std::min(a, c), y1 = std::max(a, c); size_t v0 = w.st.v.size(); boxW(w, {96.38f, y0, zg - .4f}, {98.35f, y1, 46.13f}, M_GRANITE, GN, 16 | 2); boxW(w, {98.30f, y0, zg - .4f}, {XW - .1f, y1, 46.65f}, M_GRANITE, GN, 16 | 2); boxW(w, {96.34f, y0 - .04f, 46.11f}, {98.32f, y1 + .04f, 46.25f}, M_GRANITE, GN, 2); boxW(w, {98.26f, y0 - .04f, 46.63f}, {XW - .1f, y1 + .04f, 46.77f}, M_GRANITE, GN, 2);
        float y = YC + m * 3.38f; w.put("campus_lamp_bronze", {96.95f, y, 46.25f}, 0, 0, 0, {}, 1, -1, m < 0 ? 0.f : 10.f); if (m < 0) light(w, {96.95f, y, 46.25f + 3.2f}, WARM, 900, 12); }
}
static void build(World& w) {
    if (!hero(w, 1084458)) return; hero(w, 1084458)->hero = true; single(w, "phi_dh", 1.24f, 3.1f, .5f); single(w, "phi_sq", 1.24f, 1.95f, .5f); archWin(w); trims(w); smallParts(w);
    const Side S[4] = {{{XC, YS, 0}, 0, HX, false, 0, 40.0f}, {{XE, YC, 0}, PI / 2, HY, true, 1, 38.6f}, {{XC, YN, 0}, PI, HX, false, 2, 40.0f}, {{XW, YC, 0}, -PI / 2, HY, true, 3, 38.6f}};
    const std::vector<Bay> L{{-20.05f, 's'}, {-15.72f, 'a'}, {-11.30f, 's'}, {-7.40f, 'p'}, {-5.56f, 'p'}, {0, 'c'}, {5.56f, 'p'}, {7.40f, 'p'}, {11.30f, 's'}, {15.72f, 'a'}, {20.05f, 's'}}, E{{-5.80f, 'n'}, {0, 'a'}, {5.80f, 'n'}};
    for (auto& s : S) if (s.lng) { side(w, s, L, {{3.35f, .54f}, {12.75f, .52f}, {18.64f, .48f}}, {{9.07f, 10.37f}, {20.98f, HY}}); greatArch(w, s); } else side(w, s, E, {{3.575f, .525f}}, {{7.55f, HX}});
    roof(w); steps(w);
}
static Own reg_({1084458}, build);
}
