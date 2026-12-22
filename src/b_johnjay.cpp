// John Jay Hall (McKim, Mead & White, 1925 to 1927): fifteen storeys on a limestone base, with the low dining-hall wing and the
// entrance block towards the campus. Widths and heights of the north and west sides were measured in the walking-tour frames at
// 1528, 1532, 1610 to 1622 and 1662 to 1670 seconds; those of the Amsterdam Avenue end and of the 114th Street side in a photograph of
// the corner (Library of Congress 23616, January 2026). The middle of the 114th Street front with its door is a guess.
#include "campus.h"
namespace {
const Mat L = M_LIMESTONE, K = M_BRICK_HALL; const Tint T{222, 226, 226}, TD{196, 197, 196}, TS{152, 148, 146}, TP{192, 184, 174}, BK{226, 206, 204}, WH{236, 236, 232}, FRM{150, 146, 144}, NAVY{40, 42, 52}, CU{196, 214, 206}, PANE{164, 192, 208};
const float ZB = 36.6f, ZG = 39.80f, ZM = 45.80f, ZF = 46.18f, ZL = 46.92f, ZT = 47.25f, ZR = 47.70f;      // footing, campus paving, moulding, frieze, ledge, belt top, balustrade rail
const float Z1 = 51.93f, H = 2.878f, ZS1 = 49.55f, ZS2 = 70.60f, Z8 = 71.95f, ZC = 73.55f, ZA = 74.32f, ZN0 = 74.88f, ZN1 = 79.55f, ZE = 80.98f;   // first shaft window, storey, strings, upper row, lower cornice, attic, niches, eaves
const float WW = 1.12f, WH2 = 1.76f;
// survey corners, anticlockwise (the entrance block is .15 wider each side than surveyed, from 1540)
const vec2 A0{55.02f, -261.11f}, A1{65.32f, -261.14f}, A2{65.34f, -256.03f}, A3{105.46f, -256.21f}, A4{105.44f, -261.28f}, A5{117.18f, -261.32f}, A6{117.23f, -244.45f}, A7{55.08f, -244.24f};
const vec2 B0{117.26f, -237.51f}, B1{94.19f, -237.43f}, B2{94.20f, -233.46f}, B3{77.80f, -233.40f}, B4{77.78f, -237.47f}, B5{55.10f, -237.40f};
Face mk(vec2 a, vec2 b, float z) { vec2 d = b - a; return {{a.x, a.y, z}, std::atan2(d.y, d.x), length(d)}; }

// ---- parts that stretch to their opening: "anchor * half-size + offset" vertices, as in facade.cpp ---------------------------------
struct Pt { float a, o; };
struct Kt : MeshBuilder {
    bool inst = true;
    uint32_t kv(Pt x, float y, Pt z, vec3 n, Mat m, float cy = 0) { Vtx t{}; t.p = {x.o, y, z.o}; t.n = packN(n); t.u = x.a; t.v = z.a; t.c[0] = tint.r; t.c[1] = tint.g; t.c[2] = tint.b; t.mat = uint8_t(m); t.ex[0] = uint8_t(std::lround(cy * 127) + 128); t.ex[1] = inst ? 255 : 0; t.ex[2] = 255; t.ex[3] = 0; v.push_back(t); return uint32_t(v.size() - 1); }
    void q4(uint32_t a, uint32_t b, uint32_t c, uint32_t d) { i.insert(i.end(), {a, b, c, a, c, d}); }
    void fc(Pt x0, Pt x1, Pt z0, Pt z1, float y, Mat m) { vec3 n{0, -1, 0}; uint32_t a = kv(x0, y, z0, n, m), b = kv(x1, y, z0, n, m), c = kv(x1, y, z1, n, m), d = kv(x0, y, z1, n, m); q4(a, b, c, d); }
    void bx(Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, Mat m, bool ends = true, bool sides = true) {
        fc(x0, x1, z0, z1, y0, m); vec3 r{1, 0, 0}, l{-1, 0, 0}, u{0, 0, 1}, d{0, 0, -1};
        if (sides) { q4(kv(x1, y0, z0, r, m), kv(x1, y1, z0, r, m), kv(x1, y1, z1, r, m), kv(x1, y0, z1, r, m)); q4(kv(x0, y1, z0, l, m), kv(x0, y0, z0, l, m), kv(x0, y0, z1, l, m), kv(x0, y1, z1, l, m)); }
        if (ends) { q4(kv(x0, y0, z1, u, m), kv(x1, y0, z1, u, m), kv(x1, y1, z1, u, m), kv(x0, y1, z1, u, m)); q4(kv(x0, y1, z0, d, m), kv(x1, y1, z0, d, m), kv(x1, y0, z0, d, m), kv(x0, y0, z0, d, m)); }
    }
    // half ring round the springing point (the rectangle below it ends at anchor 1, cy -1): radius anchor r, offsets o0 (inside) to o1
    void ring(float r, float o0, float o1, float y0, float y1, Mat m, int S, bool edges = true) {
        auto V = [&](float t, float o, float y, vec3 n) { float c = std::cos(t), s = std::sin(t); return kv({r * c, o * c}, y, {1, o * s}, n, m, r * s - 1); };
        for (int k = 0; k < S; k++) { float a = PI * k / S, b = PI * (k + 1) / S; vec3 n{0, -1, 0}, na{std::cos(a), 0, std::sin(a)}, nb{std::cos(b), 0, std::sin(b)}; q4(V(a, o0, y0, n), V(a, o1, y0, n), V(b, o1, y0, n), V(b, o0, y0, n)); if (edges) { q4(V(a, o0, y1, -na), V(a, o0, y0, -na), V(b, o0, y0, -nb), V(b, o0, y1, -nb)); q4(V(a, o1, y0, na), V(a, o1, y1, na), V(b, o1, y1, nb), V(b, o1, y0, nb)); } }
    }
    void spoke(float t, float r0, float r1, float w, float y, Mat m) { float c = std::cos(t), s = std::sin(t); vec3 n{0, -1, 0}; auto V = [&](float r, float e) { return kv({r * c, -s * e}, y, {1, c * e}, n, m, r * s - 1); }; q4(V(r0, -w), V(r1, -w), V(r1, w), V(r0, w)); }
    void lunette(float y, Mat m, int S) { vec3 n{0, -1, 0}; uint32_t c = kv({0, 0}, y, {1, 0}, n, m, -1); for (int k = 0; k <= S; k++) { float t = PI * k / S; kv({std::cos(t), 0}, y, {1, 0}, n, m, std::sin(t) - 1); } for (int k = 0; k < S; k++) i.insert(i.end(), {c, c + 1 + uint32_t(k), c + 2 + uint32_t(k)}); }
    void spring(size_t s0) { for (size_t q = s0; q < v.size(); q++) if (v[q].v > .99f && v[q].ex[0] == 128) v[q].ex[0] = 1; }      // rectangles built up to anchor 1 stop at the springing instead
};
void addKit(World& w, const char* nm, Kt* k, int n, float d0, float d1, float d2, bool sh = false) { Proto p; p.name = nm; p.nlod = n; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = d2; p.shadow = sh; p.radius = 1; for (int l = 0; l < n; l++) { p.lod[l].v = k[l].v; p.lod[l].i = k[l].i; } w.addProto(std::move(p)); }
// hung sash, one light over one, in a broad white frame with a flat cap over it and a thin sill; shade: drawn blind behind the pane, which
// is how most of them look in the footage (pale and blank, only the meeting rail shows)
void sash(World& w, const char* nm, bool cap, bool arch, float fr, bool shade = false) {
    Kt k[3]; const Mat F = M_SASH; const Pt A{-1, 0}, B{1, 0}, C{-1, 0}, D{1, 0};
    for (int l = 0; l < 3; l++) {
        Kt& q = k[l]; bool e = l < 2; const Tint far = l == 2 ? Tint{196, 194, 198} : Tint{}; q.tint = far; auto bar = [&](Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, bool ends) { if (e) q.bx(x0, x1, z0, z1, y0, y1, F, ends, !ends || l == 0); else q.fc(x0, x1, z0, z1, y0, F); };
        bar(A, {-1, fr}, C, D, -.125f, .06f, false); bar({1, -fr}, B, C, D, -.125f, .06f, false); bar(A, B, C, {-1, fr * .9f}, -.125f, .06f, true); if (!arch) bar(A, B, {1, -fr}, D, -.125f, .06f, true);
        for (int u = 0; u < 2; u++) { Pt x0{-1, fr}, x1{1, -fr}, z0 = u ? Pt{0, -.03f} : Pt{-1, fr * .9f}, z1 = u ? Pt{1, arch ? 0 : -fr} : Pt{0, .03f}; float y0 = u ? -.045f : -.005f, y1 = y0 + .045f, s = .045f; if (l == 2) { if (u) q.fc(x0, x1, {0, -.035f}, {0, .035f}, y0, F); continue; }
            bar(x0, {-1, fr + s}, z0, z1, y0, y1, false); bar({1, -fr - s}, x1, z0, z1, y0, y1, false); bar(x0, x1, z0, {z0.a, z0.o + s * 1.2f}, y0, y1, true); if (!(u && arch)) bar(x0, x1, {z1.a, z1.o - s}, z1, y0, y1, true);
        }
        if (arch) { int S = l == 0 ? 14 : l == 1 ? 10 : 6; q.spring(0); q.ring(1, -fr, 0, -.125f, .06f, F, S, e); bar(A, B, {1, -.03f}, {1, .03f}, -.05f, .0f, true); for (auto it = q.v.end() - (e ? 16 : 4); it != q.v.end(); ++it) it->ex[0] = 1; if (l < 2 && !shade) for (int n = 1; n < 4; n++) q.spoke(PI * n / 4, 0, .9f, .012f, -.03f, F); }
        if (cap) { q.tint = {224, 220, 214}; bar({-1, -.03f}, {1, .03f}, {1, -.02f}, {1, .06f}, -.15f, .02f, true); bar({-1, -.08f}, {1, .08f}, {1, .06f}, {1, .10f}, -.19f, .02f, true); q.tint = far; bar({-1, -.05f}, {1, .05f}, {-1, -.07f}, C, -.175f, .02f, true); }
        size_t g0 = q.v.size(); const Mat G = shade ? M_CARPAINT : M_GLASS; q.inst = shade; if (shade) q.tint = l == 2 ? Tint{126, 129, 136} : PANE; q.fc(A, B, {0, 0}, D, -.020f, G); q.fc(A, B, C, {0, 0}, .02f, G); if (arch) { q.spring(g0); q.lunette(-.01f, G, l == 2 ? 6 : 12); } q.tint = {}; q.inst = true;
    }
    addKit(w, nm, k, 3, 34, 95, 1200);      // from far off the panes no longer mirror the sky, so the last level is duller
}
// dining-hall window: round head, broad transom at the springing, two leaves with a rail low down
void dining(World& w) {
    Kt k[3]; const Mat F = M_SASH; const Pt A{-1, 0}, B{1, 0}, C{-1, 0}, D{1, 0};
    for (int l = 0; l < 3; l++) {
        Kt& q = k[l]; bool e = l < 2; int S = l == 0 ? 20 : l == 1 ? 12 : 8; auto bar = [&](Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, bool ends) { if (e) q.bx(x0, x1, z0, z1, y0, y1, F, ends); else q.fc(x0, x1, z0, z1, y0, F); };
        bar(A, {-1, .07f}, C, D, -.05f, .08f, false); bar({1, -.07f}, B, C, D, -.05f, .08f, false); bar({0, -.075f}, {0, .075f}, C, {1, -.30f}, -.07f, .08f, false);
        q.tint = {206, 204, 202}; bar(A, B, {1, -.32f}, {1, -.10f}, -.09f, .08f, true); q.tint = {};
        for (int s = 0; s < 2; s++) { Pt a = s ? Pt{0, .075f} : Pt{-1, .07f}, b = s ? Pt{1, -.07f} : Pt{0, -.075f}; Pt h{1, -.32f}; q.tint = {150, 150, 150}; bar(a, {a.a, a.o + .06f}, C, h, -.02f, .05f, false); bar({b.a, b.o - .06f}, b, C, h, -.02f, .05f, false); bar(a, b, {1, -.38f}, h, -.02f, .05f, true); bar(a, b, C, {-1, .16f}, -.02f, .05f, true); q.tint = {214, 212, 210}; bar(a, b, {-1, 1.36f}, {-1, 1.44f}, -.03f, .05f, true); q.tint = {}; }
        q.spring(0); q.ring(1, -.07f, 0, -.05f, .08f, F, S, e); if (e) { q.tint = {196, 194, 192}; q.ring(.24f, -.02f, .02f, -.005f, .03f, F, S / 2, false); for (int n = 1; n < 6; n++) q.spoke(PI * n / 6, .24f, .96f, .014f, -.004f, F); q.tint = {}; } size_t g0 = q.v.size(); q.inst = false; q.fc(A, B, C, {1, -.2f}, .02f, M_GLASS); q.fc(A, B, {1, -.2f}, D, .02f, M_GLASS); q.spring(g0); q.lunette(.02f, M_GLASS, S); q.inst = true;
    }
    addKit(w, "jj_dining", k, 3, 45, 160, 1200);
}
// one storey of a pier: nine courses with open joints
void pier(World& w) {
    Kt k[3]; const Pt A{-1, 0}, B{1, 0}; const int n = 9; const float d = .075f, g = .007f;
    for (int c = 0; c < n; c++) { Pt z0{-1 + 2.f * c / n, 0}, z1{-1 + 2.f * (c + 1) / n, 0}, a{z0.a, g}, b{z1.a, -g}; uint8_t t = uint8_t(255 - (c * 7 + 3) % 5 * 4); k[0].tint = {t, t, t}; k[0].bx(A, B, a, b, -d, .02f, L); k[1].tint = {t, t, t}; k[1].bx(A, B, a, b, -d, .02f, L, false); for (int l = 0; l < 2; l++) { k[l].tint = {190, 188, 184}; k[l].fc({-1, .01f}, {1, -.01f}, {z0.a, -g}, a, -d + .012f, L); } }
    k[2].tint = {240, 240, 240}; k[2].bx(A, B, {-1, 0}, {1, 0}, -d, .02f, L, false); addKit(w, "jj_pier", k, 3, 22, 48, 1400);
}
void protos(World& w) {
    if (w.proto("jj_dh") >= 0) return; sash(w, "jj_dh", true, false, .085f); sash(w, "jj_low", false, false, .075f); sash(w, "jj_arch", false, true, .08f); sash(w, "jj_dhw", true, false, .085f, true); sash(w, "jj_loww", false, false, .075f, true); sash(w, "jj_archw", false, true, .08f, true); dining(w); pier(w);
    {   Kt k[1]; Kt& q = k[0]; q.bx({-1, 0}, {1, 0}, {-1, -.60f}, {-1, -.06f}, -.05f, .02f, L, false); q.bx({-1, -.05f}, {1, .05f}, {-1, -.06f}, {-1, .01f}, -.10f, .02f, L); addKit(w, "jj_apron", k, 1, 900, 0, 0); }      // stone panel under the mezzanine windows, standing on the belt
    {   MeshBuilder m[2]; for (int l = 0; l < 2; l++) { MeshBuilder& b = m[l]; const float hw = 1.12f, d = .40f, h = 2.0f, r = l ? .012f : .009f; b.tint = {66, 66, 68}; for (float z : {0.f, .12f, h - .16f, h - .03f}) { b.box({-hw, -d, z}, {hw, -d + .03f, z + .03f}, M_IRON); for (int s = -1; s <= 1; s += 2) b.box({s * hw - .015f, -d, z}, {s * hw + .015f, .02f, z + .03f}, M_IRON); }
            int n = l ? 10 : 15; for (int k = 0; k <= n; k++) { float x = -hw + 2 * hw * k / n; b.box({x - r, -d + .006f, 0}, {x + r, -d + .006f + 2 * r, h}, M_IRON, 16 | 32); } for (int s = -1; s <= 1; s += 2) for (int k = 1; k < 3; k++) b.box({s * hw - r, -d + k * .14f, 0}, {s * hw + r, -d + k * .14f + 2 * r, h}, M_IRON, 16 | 32); }
        Proto p; p.name = "jj_guard"; p.nlod = 2; p.dist[0] = 40; p.dist[1] = 500; p.radius = 2.4f; for (int l = 0; l < 2; l++) { p.lod[l].v = m[l].v; p.lod[l].i = m[l].i; } w.addProto(std::move(p)); }      // window guard on the avenue
    {   MeshBuilder m[2]; for (int l = 0; l < 2; l++) { MeshBuilder& b = m[l]; const float hw = 2.55f, d = .62f; b.tint = {70, 70, 74}; b.box({-hw, -d, -.06f}, {hw, .02f, 0}, M_IRON); b.box({-hw, -d, .88f}, {hw, -d + .05f, .93f}, M_IRON); for (int s = -1; s <= 1; s += 2) b.box({s * hw - .025f, -d, .88f}, {s * hw + .025f, .02f, .93f}, M_IRON);
            int n = l ? 26 : 44; float r = l ? .022f : .013f; for (int k = 0; k <= n; k++) { float x = -hw + 2 * hw * k / n; b.box({x - r, -d + .012f, 0}, {x + r, -d + .035f, .88f}, M_IRON, 8 | 16 | 32); } for (int s = -1; s <= 1; s += 2) for (int k = 1; k < 5; k++) b.box({s * hw - .01f, -d + k * .125f - r, 0}, {s * hw + .01f, -d + k * .125f + r, .88f}, M_IRON, 16 | 32);
            for (int k = 0; k < 3; k++) { float x = (k - 1) * (hw - .25f); std::vector<vec3> t; for (int q = 0; q <= (l ? 3 : 6); q++) { float a = PI / 2 * q / (l ? 3 : 6); t.push_back({x, -.02f - (d - .1f) * (1 - std::cos(a)), -.60f + .54f * std::sin(a)}); } b.tube(t, .022f, 5, M_IRON); } }
        Proto p; p.name = "jj_balc"; p.nlod = 2; p.dist[0] = 55; p.dist[1] = 700; p.radius = 2.8f; for (int l = 0; l < 2; l++) { p.lod[l].v = m[l].v; p.lod[l].i = m[l].i; } w.addProto(std::move(p)); }
}
// ---- walls -----------------------------------------------------------------------------------------------------------------------
struct Side { Face f; std::vector<float> c, piers; std::vector<float> balc; float pw = .95f, ew0 = 0, ew1 = 0; int dark = -1; bool ac = false, drop = false; };       // window centres, pier centres, balconette centres, pier width, corner pier widths
void bar(World& w, const Face& f, float x0, float x1, float y0, float z0, float z1, Mat m, Tint t, int skip = 8) { MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; b.box({x0, y0, z0}, {x1, .02f, z1}, m, skip); b.tint = {}; b.frame({0, 0, 0}); }
void course(World& w, const Face& f, float x0, float x1, float z, const std::vector<Prof>& p, Mat m, Tint t) { MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; b.sweep({{x0, 0}, {x1, 0}}, false, p, z, m); b.tint = {}; b.frame({0, 0, 0}); }
void ashlar(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(ch * 100); b.v[i].ex[1] = uint8_t(ph * 255); } }
void pierRun(World& w, const Face& f, float x, float wd, float z0, float z1) { int n = std::max(1, int((z1 - z0) / H + .5f)); float h = (z1 - z0) / n; for (int k = 0; k < n; k++) w.put("jj_pier", fp(f, x, 0, z0 + (k + .5f) * h), f.yaw, wd / 2, h / 2, T); }
// brick shaft and attic above the base; mezz: windows between the belt and the first string course
void tower(World& w, const Side& s, float z0, bool mezz) {
    const Face& g = s.f; Face f = g; f.o.z = z0; FacadeSpec S; S.sash = WH; S.seedBase = 1083301; S.centers = s.c; S.ct = T; auto br = [&](const char* win, float ww, float wh, float zc) { Row r = R(K, BK, win, ww, wh, zc - wh / 2, nullptr, false, .16f); return r; };
    std::vector<std::pair<float, Row>> lv; if (mezz) lv.push_back({ZS1 + .15f, br("jj_low", WW, 1.64f, 48.70f)}); else lv.push_back({ZS1 + .15f, R(K, BK)});
    for (int k = 0; k < 7; k++) lv.push_back({Z1 + (k + .5f) * H - .05f, br("jj_dh", WW, WH2, Z1 + k * H)}); lv.push_back({ZC + .3f, br("jj_dh", WW, WH2 - .02f, Z8)}); lv.push_back({ZN0 - .06f, R(L, TD)}); Row n = R(K, BK, "", 1.55f, ZN1 - ZN0, ZN0, nullptr, true, .26f); lv.push_back({ZN1 + .12f, n}); lv.push_back({ZE - .7f, R(L, T)}); S.rows = levels(z0, lv);
    int id = int(g.o.x * 3 + g.o.y * 7); auto pale = [=](int r, int k) { return hash2(id + r * 131 + 17, k * 57 + r) % 100 < (s.dark == k ? 6u : s.dark < 0 ? 55u : 90u); };
    S.mod = [=](const Face&, int r, int k, int, Row& q) { if (q.win && *q.win && pale(r, k)) q.win = q.win[3] == 'd' ? "jj_dhw" : "jj_loww"; }; facade(w, f, S);
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = BK; if (s.c.size()) { b.quad({.3f, .255f, ZN0 - .1f}, {f.len - .3f, .255f, ZN0 - .1f}, {f.len - .3f, .255f, ZN1 + .1f}, {.3f, .255f, ZN1 + .1f}, K); } b.tint = {}; b.frame({0, 0, 0});
    for (size_t k = 0; k < s.c.size(); k++) { float x = s.c[k]; w.put(pale(20, int(k)) ? "jj_loww" : "jj_low", fp(f, x, .24f, 75.62f), f.yaw, .56f, .70f, WH); w.put(pale(21, int(k)) ? "jj_archw" : "jj_arch", fp(f, x, .24f, 78.28f), f.yaw, .56f, 1.05f, WH); if (mezz) { w.put("jj_apron", fp(f, x, 0, 48.70f), f.yaw, WW / 2, .82f, T); if (s.ac) w.put("ac_window", fp(f, x + .05f * float(int(hash2(id, int(k)) % 3) - 1), .08f, 49.09f), f.yaw); } if (s.drop && k == s.c.size() / 2) w.put("jj_drop", fp(f, x, 0, Z1 + H - WH2 / 2 - .07f), f.yaw, 0, 0, T); }
    const std::vector<Prof> st1{{0, 0}, {.05f, 0}, {.05f, .33f}, {.07f, .35f}, {.07f, .39f}, {0, .42f}}; course(w, f, 0, f.len, ZS1, st1, L, T); course(w, f, 0, f.len, ZS2, {{0, 0}, {.05f, 0}, {.07f, .05f}, {.07f, .28f}, {0, .33f}}, L, T);
    for (float x : s.piers) pierRun(w, f, x, s.pw, z0 < ZT ? ZT : z0, ZC + .1f); if (s.ew0 > 0) pierRun(w, f, s.ew0 / 2 - .035f, s.ew0 + .07f, ZT, ZC + .1f); if (s.ew1 > 0) pierRun(w, f, f.len - s.ew1 / 2 + .035f, s.ew1 + .07f, ZT, ZC + .1f);
    // attic: strips between the niches, wider over the piers and at the corners, with small caps and feet under a plain frieze
    std::vector<vec2> strip; auto add = [&](float x, float wd) { strip.push_back({x, wd}); }; for (size_t k = 0; k + 1 < s.c.size(); k++) { float d = s.c[k + 1] - s.c[k]; add((s.c[k] + s.c[k + 1]) / 2, clampf(d - 1.55f - .16f, .5f, 1.25f)); }
    if (s.c.size()) { float a = s.c.front() - .775f - .08f, z = s.c.back() + .775f + .08f; add(a / 2 - .04f, a + .08f); add((z + f.len) / 2 + .04f, f.len - z + .08f); }
    b.frame({f.o.x, f.o.y, 0}, f.yaw); for (auto& q : strip) { float h = q.y / 2; b.tint = T; b.box({q.x - h, -.09f, ZA - .1f}, {q.x + h, .02f, ZN1 + .02f}, L, 8 | 16 | 32); b.box({q.x - h - .04f, -.13f, ZN1 - .32f}, {q.x + h + .04f, .02f, ZN1 - .14f}, L, 8); b.box({q.x - h - .04f, -.13f, ZA}, {q.x + h + .04f, .02f, ZA + .26f}, L, 8 | 16); } b.tint = {}; b.frame({0, 0, 0});
    course(w, f, 0, f.len, ZN1 + .02f, {{0, 0}, {.11f, 0}, {.11f, .10f}, {.15f, .14f}, {.15f, .20f}, {.05f, .24f}}, L, T);
    for (float x : s.balc) for (float z : {Z1 + 2 * H, Z1 + 5 * H}) w.put("jj_balc", fp(f, x, -.0f, z - WH2 / 2 - .12f), f.yaw);
}
void plinth(World& w, const Face& f, float x0, float x1) { bar(w, f, x0, x1, -.08f, ZB, 40.28f, L, TD, 8 | 16); bar(w, f, x0, x1, -.16f, 40.28f, 40.40f, L, TD); bar(w, f, x0, x1, -.11f, 40.40f, 40.54f, L, T, 8 | 32); }      // street sides: smooth plinth with a moulded cap under the sills
// limestone base with round-headed windows; x-ranges of blank wall are simply left without centres
struct Base { std::vector<float> arches; float z0 = ZB, z1 = ZL, aw = 1.95f, sill = 40.22f, top = 45.25f; int panels = 0; bool street = false; Tint fr = FRM; };
void base(World& w, Face f, const Base& q) {
    f.o.z = q.z0; FacadeSpec S; S.sash = q.fr; S.seedBase = 77; S.centers = q.arches; std::vector<std::pair<float, Row>> lv; lv.push_back({40.12f, R(L, q.street ? TD : T)}); lv.push_back({45.45f, R(L, T, "jj_dining", q.aw, q.top - q.sill, q.sill, nullptr, true, .36f)}); lv.push_back({q.z1, R(L, T)}); S.rows = levels(q.z0, lv); facade(w, f, S); if (q.street) plinth(w, f, 0, f.len);
}
const std::vector<Prof> MOULD{{0, 0}, {.05f, 0}, {.07f, .07f}, {.12f, .10f}, {.20f, .13f}, {.34f, .15f}, {.36f, .17f}, {.36f, .30f}, {.31f, .34f}, {.06f, .40f}, {0, .41f}}, LEDGE{{0, -.10f}, {.05f, -.08f}, {.09f, -.02f}, {.16f, 0}, {.17f, .02f}, {.17f, .12f}, {.02f, .19f}, {0, .20f}};
void ring(World& w, const std::vector<vec2>& p, bool closed, const std::vector<Prof>& pr, float z, Mat m, Tint t) { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = t; b.sweep(p, closed, pr, z, m); b.tint = {}; }
// parapet: solid dies with groups of balusters between them; the pattern is given as (centre, length) of the open parts
void parapet(World& w, const Face& f, float x0, float x1, float zb, float h, const std::vector<vec2>& open, float t = .30f) {
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = TS; std::vector<vec2> o = open; std::sort(o.begin(), o.end(), [](vec2 a, vec2 c) { return a.x < c.x; }); float r = .17f, p = .24f, y0 = -.02f; b.box({x0, y0 - .02f, zb}, {x1, y0 + t + .02f, zb + p}, L, 16); b.box({x0, y0 - .05f, zb + h - r}, {x1, y0 + t + .05f, zb + h}, L); float x = x0; for (auto& q : o) { b.box({x, y0, zb + p}, {q.x - q.y / 2, y0 + t, zb + h - r}, L, 16 | 32); x = q.x + q.y / 2; } b.box({x, y0, zb + p}, {x1, y0 + t, zb + h - r}, L, 16 | 32); b.tint = {}; b.frame({0, 0, 0});
    int id = w.proto("baluster"); (void)id; for (auto& q : o) { int n = std::max(1, int(q.y / .21f + .5f)); for (int k = 0; k < n; k++) w.put("jj_balus", fp(f, q.x + q.y * ((k + .5f) / n - .5f), y0 + t / 2, zb + p), f.yaw, 0, 0, {206, 204, 198}, h - r - p); }
}
// ---- entrance block ----------------------------------------------------------------------------------------------------------------
float h11(float p) { p = p * .1031f; p -= std::floor(p); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }
float litSeed(int k) { for (int q = 1; q < 4000; q++) { float s = q * 1e-4f, S = s * 911 + 1; if (h11(S * 1.93f) > .985f && h11(S * 2.17f) > .58f && h11(S * 2.17f) < .88f && h11(S * 13.7f) < .5f && k-- <= 0) return s; } return .5f; }      // window numbers whose rooms are always lit (see shadeGlass)
// glazed double doors in a dark metal frame: hw half width of the opening, lf width of one leaf; the rest is fixed side panels
void doorUnit(World& w, const char* nm, float hw, float lf, float h) {
    Kt k[2]; const Mat F = M_SASH; float z0 = -h / 2, z1 = h / 2, zt = z1 - .62f; auto X = [](float a) { return Pt{0, a}; };
    for (int l = 0; l < 2; l++) {
        Kt& q = k[l]; q.inst = false; q.tint = {44, 45, 50}; q.bx(X(-hw), X(-hw + .10f), X(z0), X(z1), -.10f, .10f, F, false); q.bx(X(hw - .10f), X(hw), X(z0), X(z1), -.10f, .10f, F, false);
        q.bx(X(-hw), X(hw), X(zt), X(z1 - .30f), -.10f, .10f, F); q.bx(X(-hw), X(hw), X(z1 - .30f), X(z1 - .10f), -.15f, .10f, F); q.bx(X(-hw), X(hw), X(z1 - .10f), X(z1), -.21f, .10f, F); q.bx(X(-hw), X(hw), X(zt - .06f), X(zt), -.13f, .10f, F);
        std::vector<vec2> pan{{-lf, 0}, {0, lf}}; float s0 = hw - .10f - lf; if (s0 > .15f) { pan.push_back({-lf - s0, -lf}); pan.push_back({lf, lf + s0}); }
        for (auto& p : pan) {
            bool door = p.y - p.x > lf - .01f; float st = door ? .11f : .07f, b0 = z0 + (door ? .34f : .5f), a = p.x + .008f, b = p.y - .008f; q.tint = {40, 40, 43}; q.bx(X(a), X(a + st), X(z0 + .02f), X(zt - .06f), -.04f, .04f, F, false); q.bx(X(b - st), X(b), X(z0 + .02f), X(zt - .06f), -.04f, .04f, F, false); q.bx(X(a), X(b), X(z0 + .02f), X(b0), -.04f, .04f, F); q.bx(X(a), X(b), X(zt - .06f - st), X(zt - .06f), -.04f, .04f, F);
            float g0 = a + st, g1 = b - st, h0 = b0, h1 = zt - .06f - st; int nx = door ? 3 : std::max(1, int((g1 - g0) / .24f + .5f)), nz = 5; for (int n = 1; n < nx; n++) { float x = mixf(g0, g1, float(n) / nx); if (l) q.fc(X(x - .012f), X(x + .012f), X(h0), X(h1), -.02f, F); else q.bx(X(x - .012f), X(x + .012f), X(h0), X(h1), -.02f, .02f, F, false); } for (int n = 1; n < nz; n++) { float z = mixf(h0, h1, float(n) / nz); if (l) q.fc(X(g0), X(g1), X(z - .012f), X(z + .012f), -.02f, F); else q.bx(X(g0), X(g1), X(z - .012f), X(z + .012f), -.02f, .02f, F, true, false); }
            q.fc(X(g0), X(g1), X(h0), X(h1), .0f, M_GLASS); if (door && !l) { float x = p.x < 0 ? b - .06f : a + .06f; q.tint = {230, 220, 200}; q.bx(X(x - .014f), X(x + .014f), X(z0 + .95f), X(z0 + 1.45f), -.11f, -.08f, M_BRONZE); for (float z : {.98f, 1.40f}) q.bx(X(x - .012f), X(x + .012f), X(z0 + z), X(z0 + z + .03f), -.08f, -.04f, M_BRONZE); }
        }
        q.tint = {170, 165, 155}; q.bx(X(-hw), X(hw), X(z0 - .02f), X(z0 + .02f), -.30f, .10f, M_GRANITE);
    }
    addKit(w, nm, k, 2, 30, 700, 0);
}
void protos2(World& w) {
    if (w.proto("jj_door3") >= 0) return; doorUnit(w, "jj_door3", 1.325f, .80f, 3.28f); doorUnit(w, "jj_door2", .95f, .78f, 3.28f); doorUnit(w, "jj_door1", .82f, .74f, 2.75f);
    {   Kt k[2]; for (int l = 0; l < 2; l++) { Kt& q = k[l]; q.inst = false; q.tint = {132, 112, 88}; q.fc({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, M_SIGN); q.spring(0); q.lunette(0, M_SIGN, l ? 10 : 20); } addKit(w, "jj_fanglass", k, 2, 60, 900, 0); }
    {   MeshBuilder m[3]; for (int l = 0; l < 3; l++) { MeshBuilder& b = m[l]; b.tint = {}; std::vector<vec2> pr{{.13f, .07f}, {.10f, .10f}, {.085f, .16f}, {.15f, .32f}, {.155f, .40f}, {.13f, .52f}, {.085f, .74f}, {.08f, .80f}, {.12f, .86f}, {.12f, .90f}}; if (l == 1) pr = {{.12f, .07f}, {.085f, .16f}, {.155f, .36f}, {.08f, .80f}, {.12f, .92f}}; if (l == 2) pr = {{.10f, .0f}, {.155f, .36f}, {.08f, .80f}, {.10f, 1}}; b.lathe(pr, l == 0 ? 12 : l == 1 ? 8 : 5, {0, 0, 0}, L); if (l < 2) { b.box({-.15f, -.15f, 0}, {.15f, .15f, .07f}, L, 16); b.box({-.14f, -.14f, .90f}, {.14f, .14f, 1}, L, 32); } }
        Proto p; p.name = "jj_balus"; p.nlod = 3; p.dist[0] = 16; p.dist[1] = 45; p.dist[2] = 260; p.radius = .6f; for (int l = 0; l < 3; l++) { p.lod[l].v = m[l].v; p.lod[l].i = m[l].i; } w.addProto(std::move(p)); }
    {   MeshBuilder m; m.tint = T; m.cyl({0, .02f, 0}, {0, -.030f, 0}, .225f, .215f, 28, L); m.cyl({0, -.02f, 0}, {0, -.042f, 0}, .165f, .155f, 24, L); Proto p; p.name = "jj_disc"; p.nlod = 1; p.dist[0] = 220; p.radius = .3f; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }
    {   MeshBuilder m; m.tint = {216, 220, 220}; for (int k = 0; k < 7; k++) m.box({(k - 3) * .075f - .025f, -.014f, -.15f}, {(k - 3) * .075f + .025f, .01f, .15f}, L, 8); Proto p; p.name = "jj_flutes"; p.nlod = 1; p.dist[0] = 180; p.radius = .4f; p.shadow = false; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }
    // copper dormer: segmental hood over a louvred face
    {   MeshBuilder m[2]; for (int l = 0; l < 2; l++) { MeshBuilder& b = m[l]; const float hw = .55f, h = .95f, d = 2.0f; b.tint = CU; b.box({-hw, 0, -.55f}, {hw, d, h}, M_COPPER, 8 | 16 | 32); std::vector<vec2> a; int S = l ? 3 : 6; for (int k = 0; k <= S; k++) { float t = -1 + 2.f * k / S; a.push_back({t * (hw + .07f), h + .20f * (1 - t * t)}); }
            for (int k = 0; k < S; k++) { b.quad({a[k].x, -.08f, a[k].y}, {a[k + 1].x, -.08f, a[k + 1].y}, {a[k + 1].x, d, a[k + 1].y}, {a[k].x, d, a[k].y}, M_COPPER); b.quad({a[k].x, -.08f, h - .06f}, {a[k + 1].x, -.08f, h - .06f}, {a[k + 1].x, -.08f, a[k + 1].y}, {a[k].x, -.08f, a[k].y}, M_COPPER); } b.quad({-hw - .07f, 0, h - .06f}, {hw + .07f, 0, h - .06f}, {hw + .07f, -.08f, h - .06f}, {-hw - .07f, -.08f, h - .06f}, M_COPPER);
            b.tint = {60, 66, 66}; b.quad({-hw + .12f, -.012f, .02f}, {hw - .12f, -.012f, .02f}, {hw - .12f, -.012f, h - .12f}, {-hw + .12f, -.012f, h - .12f}, M_COPPERDARK); if (!l) { b.tint = CU; for (int k = 0; k < 4; k++) { float z = .06f + k * .145f; b.quad({-hw + .12f, -.05f, z}, {hw - .12f, -.05f, z}, {hw - .12f, -.015f, z + .10f}, {-hw + .12f, -.015f, z + .10f}, M_COPPER); } } }
        Proto p; p.name = "jj_dormer"; p.nlod = 2; p.dist[0] = 120; p.dist[1] = 1500; p.radius = 2; for (int l = 0; l < 2; l++) { p.lod[l].v = m[l].v; p.lod[l].i = m[l].i; } w.addProto(std::move(p)); }
}
void lamp(World& w, const Face& f, float x, float z, float s, float lm, float y = 0) { w.put("jj_lantern", fp(f, x, y, z), f.yaw, 0, 0, {}, s); light(w, fp(f, x, y - .80f * s, z + .35f * s), WARM, lm, 10); }
void entrance(World& w) {
    Face f = mk(B2, B3, ZB); const float c = B2.x - 85.965f; const float ox[5] = {c - 6.0f, c - 3.05f, c, c + 3.05f, c + 6.0f}; FacadeSpec S; S.sash = FRM; S.seedBase = 31; S.centers.assign(ox, ox + 5);
    Row a = R(L, T, "", 1.90f, 5.15f, 39.80f, nullptr, true, .42f); S.mod = [](const Face&, int r, int k, int, Row& q) { if (r != 1) return; if (k == 2) { q.ww = 2.65f; q.wh = 5.55f; } if (k == 0 || k == 4) { q.sill += .56f; q.wh -= .56f; } }; S.rows = levels(ZB, {{39.75f, R(L, T)}, {45.62f, a}, {ZL, R(L, T)}}); facade(w, f, S);
    for (int k = 0; k < 5; k++) {
        bool door = k > 0 && k < 4; float hw = k == 2 ? 1.325f : .95f, top = k == 2 ? 45.35f : 44.95f, sp = top - hw, zb = door ? sp - (k == 2 ? .95f : .92f) : sp - .25f, y = door ? .24f : .20f; w.put("jj_fanglass", fp(f, ox[k], y + .05f, (zb + top) / 2), f.yaw, hw, (top - zb) / 2, W0, 1, litSeed(k)); w.put(k == 2 ? "jj_tracery3" : door ? "jj_tracery2" : "jj_tracery0", fp(f, ox[k], y, sp), f.yaw);
        if (door) w.put(k == 2 ? "jj_door3" : "jj_door2", fp(f, ox[k], .22f, 39.80f + 1.64f), f.yaw, hw, 1.64f, W0, 1, litSeed(k + 5));
        else {      // blind arch: stone infill set back in the opening, a string under the lunette and a sunk panel below
            MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = T; size_t v0 = b.v.size(); const float x0 = ox[k] - .95f, x1 = ox[k] + .95f, yi = .15f; b.quad({x0, yi, 40.36f}, {x1, yi, 40.36f}, {x1, yi, zb}, {x0, yi, zb}, L); ashlar(b, v0, .66f, 40.36f); auto bx = [&](float a, float c, float z0, float z1, float d) { b.box({a, yi - d, z0}, {c, yi + .1f, z1}, L, 8); }; bx(x0, x1, zb - .10f, zb + .02f, .09f); bx(x0, x1, zb - .16f, zb - .10f, .05f); bx(x0, x1, zb - .44f, zb - .16f, .018f); bx(x0, x1, zb - .50f, zb - .44f, .04f);
            const float t = .07f, z0 = 40.62f, z1 = zb - .66f, d = .024f; bx(x0 + .10f, x1 - .10f, z0, z0 + t, d); bx(x0 + .10f, x1 - .10f, z1 - t, z1, d); bx(x0 + .10f, x0 + .10f + t, z0 + t, z1 - t, d); bx(x1 - .10f - t, x1 - .10f, z0 + t, z1 - t, d); b.tint = {}; b.frame({0, 0, 0}); }
        {   MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = T; const int S = 18; const float r0 = hw, r1 = hw + (k == 2 ? .24f : .20f), d = .028f; for (int q = 0; q < S; q++) { float a0 = PI * q / S, a1 = PI * (q + 1) / S; auto V = [&](float r, float a, float yy) { return vec3{ox[k] + r * std::cos(a), yy, sp + r * std::sin(a)}; }; b.quad(V(r0, a0, -d), V(r1, a0, -d), V(r1, a1, -d), V(r0, a1, -d), L); b.quad(V(r1, a0, -d), V(r1, a0, .01f), V(r1, a1, .01f), V(r1, a1, -d), L); b.quad(V(r0, a0, .01f), V(r0, a0, -d), V(r0, a1, -d), V(r0, a1, .01f), L); } b.tint = {}; b.frame({0, 0, 0}); }
        { float z0 = top - .05f, sc = (45.78f - z0) / 1.06f; w.put(k == 2 ? "jj_key3" : "jj_key2", fp(f, ox[k], 0, z0), f.yaw, 0, 0, {}, sc); } for (int s = -1; s <= 1; s += 2) w.put("jj_disc", fp(f, ox[k] + s * (k == 2 ? 1.12f : .80f), 0, k == 2 ? 45.42f : 45.30f), f.yaw);
        if (k == 0) text3d(w, "txt_john_jay", fp(f, ox[k], .146f, 42.2f), f.yaw, T); for (float d : {-.5f, 0.f, .5f}) w.put("jj_flutes", fp(f, ox[k] + d, 0, 46.30f), f.yaw);
    }
    // pilasters between the bays and at the corners
    auto pil = [&](float x0, float x1) { size_t v0 = w.st.v.size(); bar(w, f, x0, x1, -.11f, 40.36f, 45.52f, L, T, 8 | 16 | 32); ashlar(w.st, v0, .66f, 40.36f); for (float x = x0 + .30f; x < x1 - .2f; x += x1 - x0 > .7f ? x1 - x0 - .6f : 9) w.put("jj_cap", fp(f, x, 0, 45.80f), f.yaw); };
    for (float d : {-4.525f, -1.71f, 1.71f, 4.525f}) pil(c + d - .30f, c + d + .30f); pil(0, 1.1f); pil(f.len - 1.1f, f.len);
    std::vector<float> gap{0}; for (int k = 1; k < 4; k++) { float h = k == 2 ? 1.325f : .95f; gap.push_back(ox[k] - h - .02f); gap.push_back(ox[k] + h + .02f); } gap.push_back(f.len); for (size_t k = 0; k + 1 < gap.size(); k += 2) { size_t v0 = w.st.v.size(); bar(w, f, gap[k], gap[k + 1], -.17f, ZB, 40.27f, L, TP, 8 | 16); bar(w, f, gap[k], gap[k + 1], -.145f, 40.27f, 40.36f, L, TP); (void)v0; }
    for (float d : {-7.75f, 7.75f}) w.put("jj_flutes", fp(f, c + d, 0, 46.30f), f.yaw);
    for (float d : {-4.525f, -1.71f, 1.71f, 4.525f}) lamp(w, f, c + d, 43.28f, 1.0f, 1100, -.11f);
    // sides of the block, then mouldings carried round all three faces
    for (int s = 0; s < 2; s++) { Face g = s ? mk(B3, B4, ZB) : mk(B1, B2, ZB); FacadeSpec Q; Q.rows = levels(ZB, {{ZL, R(L, T)}}); facade(w, g, Q); float x0 = s ? 0 : g.len - .9f; bar(w, g, x0, x0 + .9f, -.11f, 40.36f, 45.52f, L, T, 8 | 16 | 32); for (float d : {.28f, .62f}) w.put("jj_cap", fp(g, x0 + d, 0, 45.80f), g.yaw); bar(w, g, 0, g.len, -.17f, ZB, 40.36f, L, TP, 8 | 16); }
    std::vector<vec2> p{B1, B2, B3, B4}; ring(w, p, false, {{0, 0}, {.05f, 0}, {.05f, .08f}, {.09f, .10f}, {.09f, .20f}, {.13f, .24f}, {.13f, .28f}, {.02f, .30f}, {.02f, .32f}}, 45.80f, L, T);
    ring(w, p, false, {{0, 0}, {.06f, .02f}, {.10f, .08f}, {.20f, .12f}, {.46f, .14f}, {.48f, .16f}, {.48f, .28f}, {.54f, .36f}, {.54f, .41f}, {.02f, .47f}}, 46.56f, L, TS);
    float zp = 47.0f, ph = .88f; parapet(w, f, 0, f.len, zp, ph, {{c - 5.88f, 2.25f}, {c - 3.16f, 2.25f}, {c + 3.16f, 2.25f}, {c + 5.88f, 2.25f}}, .32f); w.put("jj_crest", fp(f, c, .14f, zp + ph), f.yaw, 0, 0, TS); parapet(w, mk(B1, B2, 0), .0f, 3.97f, zp, ph, {{2.0f, 1.9f}}, .32f); parapet(w, mk(B3, B4, 0), 0, 4.07f, zp, ph, {{2.0f, 1.9f}}, .32f);
}
// ---- roof --------------------------------------------------------------------------------------------------------------------------
void slope(World& w, const std::vector<vec3>& p) {       // copper plane with standing seams running down it
    MeshBuilder& s = w.st; s.frame({0, 0, 0}); s.tint = CU; s.poly(p, M_COPPER); vec3 n{0, 0, 0}; for (size_t k = 0; k < p.size(); k++) n += cross(p[k] - p[0], p[(k + 1) % p.size()] - p[0]); n = normalize(n); vec3 dn = normalize(vec3{n.x * n.z, n.y * n.z, -(n.x * n.x + n.y * n.y)}), al = cross(dn, n); float a0 = 1e9f, a1 = -1e9f; for (auto& q : p) { float a = dot(q - p[0], al); a0 = std::min(a0, a); a1 = std::max(a1, a); }
    for (float a = a0 + .3f; a < a1; a += .61f) { float lo = 1e9f, hi = -1e9f; for (size_t k = 0; k < p.size(); k++) { vec3 u = p[k] - p[0], v = p[(k + 1) % p.size()] - p[0]; float da = dot(u, al) - a, db = dot(v, al) - a; if (da * db < 0) { float t = dot(mix(u, v, da / (da - db)), dn); lo = std::min(lo, t); hi = std::max(hi, t); } } if (hi - lo < .2f) continue; vec3 b = p[0] + al * a, A = b + dn * lo, B = b + dn * hi, u = n * .045f, sd = al * .014f; s.quad(A - sd + u, B - sd + u, B + sd + u, A + sd + u, M_COPPER); s.quad(A - sd, B - sd, B - sd + u, A - sd + u, M_COPPER); s.quad(B + sd, A + sd, A + sd + u, B + sd + u, M_COPPER); }
    s.tint = {};
}
void roof(World& w) {
    const float yw = std::atan2(A5.y - A0.y, A5.x - A0.x), cs = std::cos(yw), sn = std::sin(yw), e = .55f, k = .685f, z0 = ZE + .22f; auto P = [&](float u, float v, float d) { return vec3{A0.x + u * cs - v * sn, A0.y + u * sn + v * cs, z0 + d * k}; };
    float U0 = -e, U1 = 10.30f + e, U2 = 50.42f - e, U3 = 62.16f + e, V0 = -e, V1 = 5.10f - e, V2 = 16.87f + e, a = (U1 - U0) / 2, c = (U3 - U2) / 2, b = (V2 - V1) / 2, ua = U0 + a, uc = U2 + c, vr = V1 + b;
    vec3 g0 = P(ua, V0 + a, a), g1 = P(ua, V1 + a, a), g2 = P(U0 + b, vr, b), h0 = P(uc, V0 + c, c), h1 = P(U3 - b, vr, b); if (c < b) h1 = P(uc, vr, b);
    slope(w, {P(U0, V2, 0), P(U0, V0, 0), g0, g1, g2}); slope(w, {P(U0, V0, 0), P(U1, V0, 0), g0}); slope(w, {P(U1, V0, 0), P(U1, V1, 0), g1, g0}); slope(w, {P(U3, V2, 0), P(U0, V2, 0), g2, h1}); slope(w, {P(U1, V1, 0), P(U2, V1, 0), h1, g2, g1}); slope(w, {P(U2, V1, 0), P(U2, V0, 0), h0, h1}); slope(w, {P(U2, V0, 0), P(U3, V0, 0), h0}); slope(w, {P(U3, V0, 0), P(U3, V2, 0), h1, h0});
    MeshBuilder& s = w.st; s.frame({0, 0, 0}); s.tint = CU; for (auto& q : std::vector<std::pair<vec3, vec3>>{{g2, h1}, {g0, g1}, {h0, h1}, {P(U0, V2, 0), g2}, {P(U3, V2, 0), h1}, {P(U0, V0, 0), g0}, {P(U1, V0, 0), g0}, {P(U2, V0, 0), h0}, {P(U3, V0, 0), h0}}) s.cyl(q.first + vec3{0, 0, .02f}, q.second + vec3{0, 0, .02f}, .075f, .075f, 6, M_COPPER, false); s.tint = {};
    auto dorm = [&](float x, float y, float yaw, float d) { w.put("jj_dormer", {x, y, z0 + d * k}, yaw + yw); }; const float di = 1.15f;
    for (float x : {60.5f, 63.f, 65.3f, 67.6f, 70.1f, 74.5f, 77.f, 79.4f, 84.5f, 87.3f, 92.4f, 95.f, 97.3f, 101.8f, 104.4f, 107.f, 109.5f}) dorm(x, -244.25f - di - (x - 86) * .0034f, PI, di + e); for (float x : {68.7f, 71.2f, 76.f, 78.5f, 83.8f, 86.3f, 91.5f, 94.f, 98.8f, 101.6f}) dorm(x, -256.1f + di - (x - 86) * .0045f, 0, di + e); for (float y : {-248.4f, -251.f, -253.5f, -256.f}) { dorm(55.05f + di, y, -PI / 2, di + e); dorm(117.2f - di, y, PI / 2, di + e); }
    auto stack = [&](float x, float y, float sx, float sy, float za, float zb, Mat m, Tint t) { boxW(w, {x - sx, y - sy, za}, {x + sx, y + sy, zb - .18f}, m, t, 16); boxW(w, {x - sx - .08f, y - sy - .08f, zb - .18f}, {x + sx + .08f, y + sy + .08f, zb}, L, TD); };
    stack(108.5f, -250.6f, .62f, .55f, 82, 86.5f, K, BK); stack(99.f, -247.6f, 1.5f, .9f, 81.5f, 85.0f, M_COPPERDARK, {150, 160, 156}); stack(69.5f, -252.3f, .8f, .6f, 82, 85.9f, K, BK); stack(63.f, -254.2f, .5f, .5f, 81.6f, 85.3f, K, BK);
}
// ---- the street door on 114th Street: one of the arches carried down to the pavement (its form is a guess) ---------------------
void streetDoor(World& w, const Face& f, float x) {
    float zs = w.groundZ(f.o.x + x, f.o.y - 1.5f), zd = 38.46f; MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); int n = std::max(1, int((zd - zs) / .16f + .5f)); b.tint = {225, 222, 214}; for (int k = 0; k < n; k++) b.box({x - 2.5f - k * .32f, -.75f - k * .34f, zs - .4f}, {x + 2.5f + k * .32f, .5f, zd - k * (zd - zs) / n}, M_GRANITE, 8 | 16);
    w.put("jj_door3", fp(f, x, .24f, zd + 1.64f), f.yaw, 1.325f, 1.64f, W0, 1, litSeed(11)); float top = 45.25f, zb = zd + 3.28f, sp = top - 1.325f; w.put("jj_fanglass", fp(f, x, .26f, (zb + top) / 2), f.yaw, 1.325f, (top - zb) / 2, W0, 1, litSeed(12)); w.put("jj_tracery3", fp(f, x, .22f, sp), f.yaw); b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = {60, 62, 70}; for (float d : {-.66f, 0.f, .66f}) b.box({x + d - .03f, .21f, zb}, {x + d + .03f, .27f, sp - .95f}, M_SASH, 8 | 16 | 32); b.box({x - 1.32f, .19f, sp - .98f}, {x + 1.32f, .27f, sp - .90f}, M_SASH, 8);
    b.tint = {}; b.frame({0, 0, 0});
    for (int s = -1; s <= 1; s += 2) lamp(w, f, x + s * 1.74f, 41.55f, 1.0f, 1200); w.put("jj_key3", fp(f, x, 0, top - .05f), f.yaw, 0, 0, {}, .48f);
}
void build(World& w) {
    Building* b = hero(w, 1083301); if (!b) return; b->hero = true; const size_t first = w.st.v.size(); protos(w); protos2(w);
    // tower: groups of 6, 3, 4, 3 and 6 windows between the piers on the campus side
    Side N; N.f = mk(A6, A7, ZT - .1f); const float ax = 31.07f; for (float o : {-27.45f, -25.10f, -22.76f, -20.41f, -17.97f, -15.56f, -11.21f, -8.79f, -6.36f, -3.65f, -1.18f, 1.18f, 3.65f, 6.36f, 8.79f, 11.21f, 15.56f, 17.97f, 20.41f, 22.76f, 25.10f, 27.45f}) N.c.push_back(ax + o); N.piers = {ax - 12.99f, ax - 5.0f, ax + 5.0f, ax + 12.99f}; N.balc = {ax - 21.585f, ax, ax + 21.585f}; N.ew0 = N.ew1 = 1.25f; N.dark = 6; tower(w, N, ZT - .12f, true);
    auto end = [&](vec2 a, vec2 c) { const int n = 4; const float d = 2.60f; Side s; s.f = mk(a, c, ZL); float m = s.f.len / 2; for (int k = 0; k < n; k++) s.c.push_back(m + (k - (n - 1) * .5f) * d); s.ew0 = s.ew1 = 1.02f; s.ac = true; tower(w, s, ZL, true); }; end(A7, A0); end(A5, A6);
    auto wing = [&](vec2 a, vec2 c, float m, float d) { Side s; s.f = mk(a, c, ZL); for (int k = -1; k <= 1; k++) s.c.push_back(m + k * d); s.ew0 = s.ew1 = 1.02f; s.ac = s.drop = true; tower(w, s, ZL, true); }; wing(A0, A1, 5.15f, 2.45f); wing(A4, A5, 6.03f, 2.67f);
    { Side s; s.f = mk(A2, A3, ZL); float m = s.f.len / 2; for (float o : {-17.97f, -15.56f, -11.21f, -8.79f, -6.36f, -3.65f, -1.18f, 1.18f, 3.65f, 6.36f, 8.79f, 11.21f, 15.56f, 17.97f}) s.c.push_back(m + o); s.piers = {m - 12.99f, m - 5.0f, m + 5.0f, m + 12.99f}; s.balc = {m}; tower(w, s, 46.9f, true); }
    for (int k = 0; k < 2; k++) { Side s; s.f = k ? mk(A3, A4, ZL) : mk(A1, A2, ZL); s.c = {s.f.len / 2}; tower(w, s, 46.9f, true); }
    std::vector<vec2> R0{A0, A1, A2, A3, A4, A5, A6, A7}; Path P{R0, true}; cornice(w, P, ZA, .74f, .50f, L, {150, 158, 146}, 0); cornice(w, P, ZE, .92f, .80f, L, {176, 182, 170}, CO_COPPER | CO_CREST); roof(w);
    entrance(w);
    // base: west end of the dining hall, 114th Street front, Amsterdam Avenue end
    Base q; { Face f = mk(B5, A0, ZB); for (float t : {2.02f, 5.2f, 8.88f, 12.08f, 15.28f, 18.48f, 21.68f}) q.arches.push_back(t); base(w, f, q); }
    { Face f = mk(B4, B5, ZB); q.arches.clear(); for (float X : {70.8f, 67.85f, 64.9f, 61.95f, 59.0f}) q.arches.push_back(B4.x - X); base(w, f, q); lamp(w, f, B4.x - 74.25f, 41.95f, .38f, 220); std::vector<vec2> o{{B4.x - 74.25f, 1.9f}}; for (float a : q.arches) o.push_back({a, 1.85f}); parapet(w, f, 0, f.len, 47.03f, 1.05f, o); }
    { Face f = mk(B5, A7, 0); parapet(w, f, 0, f.len - .02f, 47.03f, 1.05f, {{2.85f, 1.85f}, {5.55f, 1.7f}}); }
    { Face f = mk(A5, B0, ZB); q.arches = {2.87f, 6.1f, 11.3f, 14.5f, 18.95f, 22.05f}; q.sill = 40.56f; q.street = true; q.fr = {205, 200, 188}; base(w, f, q); for (float t : q.arches) w.put("jj_guard", fp(f, t, 0, 40.60f), f.yaw); parapet(w, mk(A6, B0, 0), .02f, 6.94f, 47.03f, 1.05f, {{2.08f, 1.9f}, {5.18f, 1.9f}}); }
    { Face f = mk(A0, A5, ZB); q.arches.clear(); const float m = 31.08f, t[3] = {2.83f, 6.05f, 9.25f}; std::vector<vec2> o; for (int k = 0; k < 3; k++) q.arches.push_back(t[k]); for (int k = -5; k <= 5; k++) { q.arches.push_back(m + k * 3.4f); o.push_back({m + k * 3.4f, 2.1f}); } for (int k = 2; k >= 0; k--) q.arches.push_back(f.len - t[k]);
      FacadeSpec S; S.sash = {165, 160, 150}; S.seedBase = 78; S.centers = q.arches; S.mod = [](const Face&, int r, int k, int, Row& c) { if (k == 8 && r == 2) { c.win = ""; c.ww = 2.65f; c.sill = .02f; c.wh = 45.25f - 38.46f; } }; S.rows = levels(ZB, {{38.42f, R(L, TD)}, {38.44f, R(L, TD)}, {45.45f, R(L, T, "jj_dining", 1.95f, 45.25f - 40.56f, 40.56f, nullptr, true, .36f)}, {ZL, R(L, T)}}); facade(w, f, S); streetDoor(w, f, m); parapet(w, f, 10.32f, 50.40f, 47.03f, 1.05f, o); plinth(w, f, 0, m - 1.36f); plinth(w, f, m + 1.36f, f.len); }
    std::vector<vec2> p{B4, B5, A7, A0, A5, A6, B0}; ring(w, p, false, MOULD, 45.78f, L, TD); ring(w, p, false, LEDGE, ZL, L, {190, 187, 180});
    // the frieze: sunk panels under the tower, stained by the run-off from the ledge
    auto frieze = [&](vec2 a, vec2 c, float x0, float x1, int n) { Face f = mk(a, c, 0); MeshBuilder& m = w.st; float d = (x1 - x0) / n; bar(w, f, x0, x1, -.05f, 46.18f, 46.26f, L, T, 8); bar(w, f, x0, x1, -.05f, 46.74f, 46.86f, L, T, 8); for (int k = 0; k <= n; k++) bar(w, f, x0 + k * d - (k ? .10f : 0), x0 + k * d + (k < n ? .10f : 0), -.05f, 46.26f, 46.74f, L, T, 8 | 16 | 32); m.frame({f.o.x, f.o.y, 0}, f.yaw); m.tint = {152, 154, 144}; m.quad({x0, -.008f, 46.24f}, {x1, -.008f, 46.24f}, {x1, -.008f, 46.76f}, {x0, -.008f, 46.76f}, L); m.tint = {}; m.frame({0, 0, 0}); };
    frieze(A7, A0, 0, 16.87f, 10); frieze(A5, A6, 0, 16.87f, 10); frieze(A0, A1, 0, 10.3f, 6); frieze(A4, A5, 0, 11.74f, 7);
    // link between the block and Wallach: a plain door with a small lit window over it
    { Face f = mk(B0, B1, ZB); f.o = fp(f, 18.7f, 0, ZB); f.len -= 18.7f; float x = 2.11f; FacadeSpec S; S.sash = WH; S.seedBase = 5; S.centers = {x}; S.rows = levels(ZB, {{39.78f, R(L, T)}, {42.9f, R(L, T, "", 1.64f, 2.75f, 39.80f, nullptr, false, .35f)}, {45.7f, R(L, T, "", 1.02f, 1.32f, 44.0f, nullptr, false, .16f)}, {ZL, R(L, T)}}); facade(w, f, S); w.put("jj_door1", fp(f, x, .18f, 39.80f + 1.375f), f.yaw, .82f, 1.375f, W0, 1, litSeed(9)); w.put("jj_low", fp(f, x, .10f, 44.66f), f.yaw, .51f, .66f, WH, 1, litSeed(10)); bar(w, f, x - .62f, x + .62f, -.08f, 43.90f, 44.0f, L, T); for (float d : {-1.35f, 1.25f}) lamp(w, f, x + d, 41.95f, .38f, 220); bar(w, f, x + 1.25f, x + 1.95f, -.45f, ZB, 40.18f, L, TD, 8 | 16); bar(w, f, x + 1.21f, x + 1.99f, -.49f, 40.18f, 40.27f, L, TD, 8); bar(w, f, 0, x - .85f, -.06f, ZB, 40.32f, L, TD, 8 | 16); bar(w, f, x + .85f, f.len, -.06f, ZB, 40.32f, L, TD, 8 | 16); ring(w, {vec2{fp(f, 0, 0, 0).x, fp(f, 0, 0, 0).y}, B1}, false, MOULD, 45.78f, L, T); ring(w, {vec2{fp(f, 0, 0, 0).x, fp(f, 0, 0, 0).y}, B1}, false, LEDGE, ZL, L, T); parapet(w, f, 0, f.len, 47.03f, 1.05f, {{1.3f, 1.5f}, {3.35f, 1.3f}}); }
    // the openings are drawn by instanced parts, which nobody bumps into: close the whole outline for the walker
    { const vec2 o[] = {B0, B1, B2, B3, B4, B5, A0, A5}; for (int k = 0; k < 8; k++) { Face f = mk(o[k], o[(k + 1) % 8], 36); vec3 a = fp(f, 0, .05f, 36), c = fp(f, f.len, .05f, 36), u{0, 0, 11}; for (vec3 q : {a, c, c + u, a, c + u, a + u}) w.colTri.push_back(q); } }
    // flat roofs of the wing, the block and the light court
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {}; auto flat = [&](std::vector<vec2> c, float z) { std::vector<vec3> v; for (auto& a : c) v.push_back({a.x, a.y, z}); m.poly(v, M_ROOFTAR); }; flat({B5, A7, A6, B0, B1, B2, B3, B4}, 47.05f); flat({A1, A4, A3, A2}, 47.05f);
    for (size_t k = first; k < m.v.size(); k++) if (m.v[k].mat == M_LIMESTONE && m.v[k].ex[3]) m.v[k].ex[0] = m.v[k].p.z < 46 && (m.v[k].p.y < -260.8f || m.v[k].p.x > 117) ? 105 : 40;      // tight joints: the ashlar reads as one smooth surface from a few metres off, less so on the weathered street sides
}
}  // namespace
static Own reg({1083301}, build);
