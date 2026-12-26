// What hangs on the west front of the cathedral today: six printed cloths between the lower bands of the piers and two flags on the poles over the small doors (photographs of May 2026, Commons).
// The two to the north stand in no photograph found: their colours and words are a guess. The verses are set in black letter.
#include "cathedral.h"
#include "lettering.h"
namespace {
#include "cloth_blackletter.inl"
const float XF = 164.5f, YC = -430.3f, PX[6] = {-26.0f, -14.9f, -7.62f, 7.72f, 15.15f, 26.1f}, YP = -3.30f;      // plane and axis of the front, the piers, the face of the small porches (b_cathedral.cpp)
struct Cloth { Tint t; const char *a, *b, *c, *d; };
void cloths(World& w) {
    static const Cloth C[6] = {{{206, 52, 44}, "ST. JOHN", "THE", "DIVINE", nullptr}, {{122, 62, 158}, "ST. JOHN", "THE", "DIVINE", nullptr}, {{44, 158, 210}, "ST. JOHN", "THE", "DIVINE", nullptr}, {{232, 98, 50}, "ST. JOHN", "THE", "DIVINE", nullptr}, {{222, 78, 152}, "Do", "Justice,", "Love", "Mercy"}, {{34, 126, 58}, "Walk", "Humbly", "with your", "God"}};
    for (int k = 0; k < 6; k++) { const Cloth& c = C[k]; const std::string n = "cath_cloth" + std::to_string(k);
        signProto(w, n, {45, 160, 700}, [&](MeshBuilder& b, int l) { std::vector<Ink>* ink = b.ink; b.ink = nullptr;      // 1.55 m by 1.90 m, drawn in at the middle where the ropes pull at its corners
            const int nx = l == 0 ? 10 : l == 1 ? 4 : 1, nz = l == 0 ? 12 : l == 1 ? 4 : 1; auto P = [&](int i, int j) { const float u = 2.f * i / nx - 1, v = 2.f * j / nz - 1; return vec3{u * .775f * (1 - .012f * (1 - v * v)), l == 2 ? -.06f : -.05f - .035f * (1 - u * u) * (1 - v * v) - .008f * std::sin(u * 5 + v * 3), v * .95f * (1 - .008f * (1 - u * u))}; }; b.tint = c.t; for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) b.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), M_FABRIC);
            if (l < 2) { const bool plain = !c.d; const char* L[4] = {c.a, c.b, c.c, c.d}; const int m = plain ? 3 : 4; Type t; t.face = plain ? T_GILLB : T_SERIF; t.cap = plain ? .19f : .20f; t.ink = {240, 238, 230}; t.m = M_FABRIC; t.lod = l; if (plain) for (int i = 0; i < m; i++) type(b, ahead(0, -.108f, .20f - .30f * i), L[i], t);
                else { struct W { const int16_t* v; const uint16_t* f; size_t n, m; }; static const W K[2][4] = {{{blDoV, blDoF, std::size(blDoV), std::size(blDoF)}, {blJusticeV, blJusticeF, std::size(blJusticeV), std::size(blJusticeF)}, {blLoveV, blLoveF, std::size(blLoveV), std::size(blLoveF)}, {blMercyV, blMercyF, std::size(blMercyV), std::size(blMercyF)}}, {{blWalkV, blWalkF, std::size(blWalkV), std::size(blWalkF)}, {blHumblyV, blHumblyF, std::size(blHumblyV), std::size(blHumblyF)}, {blWithYourV, blWithYourF, std::size(blWithYourV), std::size(blWithYourF)}, {blGodV, blGodF, std::size(blGodV), std::size(blGodF)}}};
                    b.tint = t.ink; const float cap = .225f; for (int i = 0; i < 4; i++) { const W& q = K[k == 5][i]; const float z = .43f - .315f * i; const uint32_t v0 = uint32_t(b.v.size()); for (size_t j = 0; j < q.n; j += 2) b.vert({q.v[j] * .001f * cap, -.106f, z + q.v[j + 1] * .001f * cap}, {0, -1, 0}, 0, 0, M_FABRIC); for (size_t j = 0; j < q.m; j++) b.i.push_back(v0 + q.f[j]); } } if (!plain) { t.face = T_GILLB; t.cap = .045f; type(b, ahead(0, -.085f, -.80f), "ST. JOHN THE DIVINE", t); } }
            if (l == 0) { b.tint = {196, 194, 186}; for (int i = -1; i < 2; i += 2) for (int j = -1; j < 2; j += 2) b.cyl({i * .75f, -.05f, j * .93f}, {i * .88f, .02f, j * 1.03f}, .008f, .008f, 5, M_FABRIC); } b.ink = ink; });
        w.put(n, {XF - 4.42f, YC - PX[k], 41.86f}, -PI / 2); }
    signProto(w, "cath_nameline", {60, 400}, [](MeshBuilder& b, int l) { Type t; t.face = T_ROMAN; t.cap = .105f; t.fit = 3.5f; t.ink = {58, 54, 48}; t.lod = l; type(b, ahead(0, -.004f, 0), "THE CATHEDRAL CHURCH OF SAINT JOHN THE DIVINE", t); }); w.put("cath_nameline", {150.35f, -399.75f, 38.45f}, -PI / 2);      // on the cheek block of the steps
}
// a flag on a pole that leans out from the wall: its hoist lies along the top of the pole, the cloth falls from it in folds. Colour of each point from its place: u along the fly, v across from the top of the hoist
void flags(World& w) {
    using Col = Tint (*)(float, float); struct F { const char* n; float x; int bands; Col c; };
    static const F K[2] = {{"cath_flag0", -11.25f, 13, [](float u, float v) { return u < .40f && v < 7 / 13.f ? Tint{44, 52, 92} : int(v * 13) & 1 ? Tint{224, 220, 212} : Tint{170, 38, 48}; }},
        {"cath_flag1", 11.40f, 12, [](float u, float v) { static const Tint R[] = {{204, 40, 44}, {228, 130, 40}, {238, 208, 52}, {40, 132, 72}, {44, 84, 168}, {118, 48, 134}}, S[] = {{236, 236, 230}, {232, 160, 184}, {110, 190, 220}, {116, 78, 50}, {36, 36, 38}}; const float d = u / .42f + std::fabs(v - .5f) * 1.6f; return d < 1 ? S[std::min(4, int(d * 5))] : R[std::min(5, int(v * 6))]; }}};
    for (auto& f : K) { signProto(w, f.n, {40, 130, 900}, [&](MeshBuilder& b, int l) {
            const vec3 top{0, -1.70f, 57.2f - 55.f}, d = normalize(vec3{0, 1.45f, -3.9f}); const int nv = l == 2 ? (f.bands == 13 ? 7 : 6) : f.bands, nu = l == 0 ? 20 : l == 1 ? 10 : 5; const float H = 1.15f, W = 1.85f;
            auto P = [&](float u, float v) { const float s = u * W, k = smoothstep(0.f, .5f, u), a = 5.2f * v + .8f; return top + d * (v * H * (1 - .30f * k)) + vec3{.55f * u * k + .16f * k * std::sin(a * 2.2f + u * 1.2f), -.10f * u + .10f * k * std::cos(a * 2.6f), -s * (.93f + .05f * v)}; };
            for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { const float u0 = float(i) / nu, u1 = float(i + 1) / nu, v0 = float(j) / nv, v1 = float(j + 1) / nv; b.tint = f.c((u0 + u1) / 2, (v0 + v1) / 2); const vec3 A = P(u0, v0), B = P(u0, v1), C = P(u1, v1), D = P(u1, v0); b.quad(A, B, C, D, M_FABRIC); b.quad(D, C, B, A, M_FABRIC); } });
        w.put(f.n, {XF + YP, YC - f.x, 55.f}, -PI / 2); }
}
}
void cath::dress(World& w) { cloths(w); flags(w); }
