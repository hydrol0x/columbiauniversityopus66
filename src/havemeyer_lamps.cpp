// The two bronze lamps before Havemeyer's door, green with age: three lion's paws under a swag with rosettes, a turned plate, a knob of leaves folded over, a fluted post with a ring at a third
// of its height, dish, white globe, crown and an eagle with its wings raised. Measured in the film of September 2025 (seconds 1363 to 1366): globe .47 across, 4.8 m to the wing tips.
#include "campus.h"
#include "lists.h"
namespace {
const Mat V = M_VERDIGRIS; const Tint GR{206, 250, 218}, DK{146, 184, 164};
struct Lamp {
    MeshBuilder& b; int l;
    void turn(const std::vector<vec2>& p, int seg, Tint t) { b.tint = t; b.lathe(p, l == 0 ? seg : l == 1 ? std::max(8, seg / 2) : 7, {0, 0, 0}, V); }
    // a rod that swells and thins along its way: x thickness at every point
    void limb(const std::vector<vec4>& p, int seg) { for (size_t k = 0; k + 1 < p.size(); k++) { b.cyl({p[k].x, p[k].y, p[k].z}, {p[k + 1].x, p[k + 1].y, p[k + 1].z}, p[k].w, p[k + 1].w, seg, V, false); if (l == 0) b.sphere({p[k + 1].x, p[k + 1].y, p[k + 1].z}, {p[k + 1].w, p[k + 1].w, p[k + 1].w}, seg, V); } }
    // flutes: hollow between sharp edges (d > 0) or round reeds (d < 0)
    void flutes(float z0, float z1, float r0, float r1, float d) {
        const int n = l == 2 ? 6 : l == 1 ? 9 : 18, m = l ? 1 : 4; b.tint = GR; for (int k = 0; k < n * m; k++) { auto P = [&](int j, float z, float r) { const float a = 2 * PI * j / (n * m), u = float(j % m) / m, q = l ? 0 : d * std::sin(u * PI); return vec3{(r - q) * std::cos(a), (r - q) * std::sin(a), z}; }; b.quad(P(k, z0, r0), P(k + 1, z0, r0), P(k + 1, z1, r1), P(k, z1, r1), V); }
    }
    void paw(float a) {      // knee out from under the plate, shin, a broad foot with four toes, an ear of leaves on the knee
        const float c = std::cos(a), s = std::sin(a); auto at = [&](float r, float q, float z, float w) { return vec4{r * c - q * s, r * s + q * c, z, w}; }; auto v = [&](float r, float q, float z) { return vec3{r * c - q * s, r * s + q * c, z}; }; b.tint = GR;
        limb({at(.13f, 0, .40f, .075f), at(.225f, 0, .385f, .085f), at(.285f, 0, .315f, .072f), at(.290f, 0, .215f, .052f), at(.300f, 0, .125f, .046f), at(.325f, 0, .070f, .058f)}, l == 0 ? 9 : l == 1 ? 6 : 4);
        if (l == 2) { b.sphere(v(.34f, 0, .04f), {.08f, .08f, .045f}, 5, V); return; }
        b.sphere(v(.325f, 0, .050f), {.070f, .070f, .052f}, l ? 6 : 10, V); for (int k = 0; k < 4; k++) { const float q = (k - 1.5f) * .034f; b.sphere(v(.372f - std::fabs(q) * .35f, q, .030f), {.034f, .034f, .031f}, l ? 5 : 8, V); }
        if (l) return; b.tint = DK; for (int k = 0; k < 4; k++) { const float q = (k - 1.5f) * .036f; b.cyl(v(.392f - std::fabs(q) * .35f, q, .030f), v(.412f - std::fabs(q) * .35f, q, .006f), .010f, .003f, 5, V, false); } b.tint = GR;
        for (int e = -1; e <= 1; e += 2) { std::vector<vec3> p; for (int k = 0; k <= 12; k++) { const float w = k * .46f, r = .058f * (1 - k / 16.f); p.push_back(v(.255f + r * std::cos(w + 1.2f), e * (.070f + .002f * k), .345f + r * std::sin(w + 1.2f))); } b.tube(p, .014f, 5, V); b.tube({v(.30f, e * .055f, .30f), v(.315f, e * .075f, .22f), v(.31f, e * .062f, .13f), v(.33f, e * .085f, .085f)}, .012f, 5, V); }      // scrolls on both sides of the leg
        for (int k = 0; k < 3; k++) b.sphere(v(.325f - .012f * k, 0, .375f - .055f * k), {.030f, .030f, .034f}, 6, V);
    }
    void swag(float a) {      // between two legs: a garland with a rosette on its lowest point
        if (l == 2) return; const float c = std::cos(a), s = std::sin(a); auto v = [&](float r, float q, float z) { return vec3{r * c - q * s, r * s + q * c, z}; }; std::vector<vec4> p; const int n = l ? 4 : 10; for (int k = 0; k <= n; k++) { const float t = 2.f * k / n - 1; const vec3 q = v(.205f - .045f * t * t, .205f * t, .27f + .10f * t * t); p.push_back({q.x, q.y, q.z, .020f + .016f * (1 - t * t)}); } b.tint = GR; limb(p, l ? 5 : 7);
        const vec3 o = v(.245f, 0, .265f); if (l) { b.sphere(o, {.05f, .05f, .05f}, 6, V); return; } b.sphere(o, {.026f, .026f, .026f}, 8, V); for (int k = 0; k < 7; k++) { const float f = 2 * PI * k / 7; b.sphere(v(.238f, .044f * std::cos(f), .265f + .044f * std::sin(f)), {.022f, .022f, .022f}, 6, V); }
    }
    void leaf(float a, float w) {      // up the knob and folded over: a strip with a raised rib
        static const vec2 S[] = {{.105f, .635f}, {.150f, .660f}, {.183f, .705f}, {.196f, .755f}, {.206f, .785f}, {.222f, .775f}, {.226f, .745f}, {.216f, .718f}}; static const float B[] = {.5f, .85f, 1, 1, .95f, .8f, .5f, .08f}; const int n = l ? 4 : 7; auto P = [&](int k, int e) { const vec2 q = S[l ? std::min(7, k * 2) : k]; const float bw = B[l ? std::min(7, k * 2) : k] * w, f = a + e * bw / q.x, r = q.x + (e ? 0 : .012f); return vec3{r * std::cos(f), r * std::sin(f), q.y}; };
        const int m = l ? 3 : n; for (int k = 0; k < m; k++) for (int e = -1; e <= 0; e++) b.quad(P(k, e), P(k, e + 1), P(k + 1, e + 1), P(k + 1, e), V);
    }
    void eagle(float z) {
        b.tint = DK; const int s = l ? 5 : 10; b.sphere({0, 0, z + .02f}, {.040f, .040f, .034f}, s, V); b.sphere({0, .005f, z + .105f}, {.036f, .040f, .070f}, s, V); b.sphere({0, -.022f, z + .182f}, {.020f, .026f, .021f}, l ? 4 : 8, V); if (!l) b.cyl({0, -.044f, z + .182f}, {0, -.064f, z + .170f}, .008f, .002f, 5, V, false); b.cyl({0, .030f, z + .06f}, {0, .055f, z - .01f}, .022f, .010f, l ? 4 : 6, V, false);
        for (int e = -1; e <= 1; e += 2) for (int k = 0; k < (l ? 3 : 8); k++) { const float t = float(k) / (l ? 2 : 7); const vec3 p{e * (.024f + .040f * t), .010f, z + .105f + .075f * t}, q{e * (.128f - .050f * t), .034f - .02f * t, z + .235f + .085f * t}; b.cyl(p, q, l ? .022f : .015f, .004f, l ? 3 : 5, V, false); }
    }
    void all() {
        for (int k = 0; k < 3; k++) { paw(-PI / 2 + k * 2 * PI / 3); swag(-PI / 6 + k * 2 * PI / 3); }
        turn({{0, .33f}, {.10f, .335f}, {.17f, .375f}, {.19f, .41f}, {.185f, .435f}, {.215f, .445f}, {.250f, .465f}, {.252f, .480f}, {.232f, .492f}, {.190f, .500f}, {.182f, .525f}, {.150f, .540f}, {.105f, .552f}, {.082f, .580f}, {.080f, .610f}, {.105f, .635f}, {.150f, .670f}, {.172f, .72f}, {.168f, .765f}, {.12f, .79f}, {.088f, .80f}}, 28, GR);
        b.tint = GR; if (l < 2) for (int k = 0; k < (l ? 8 : 13); k++) leaf(2 * PI * k / (l ? 8 : 13), l ? .062f : .040f); else b.sphere({0, 0, .72f}, {.2f, .2f, .09f}, 7, V);
        turn({{.088f, .79f}, {.080f, .82f}, {.076f, .89f}, {.090f, .915f}, {.104f, .925f}, {.104f, .945f}, {.090f, .955f}, {.090f, .965f}, {.100f, .972f}, {.100f, .985f}, {.086f, .995f}}, 22, DK);
        if (l == 0) { b.tint = GR; for (int k = 0; k < 10; k++) { const float a = 2 * PI * k / 10; b.cyl({.080f * std::cos(a), .080f * std::sin(a), .825f}, {.088f * std::cos(a), .088f * std::sin(a), .895f}, .016f, .010f, 5, V); } }
        flutes(.99f, 1.425f, .085f, .084f, -.0050f); turn({{.084f, 1.42f}, {.091f, 1.426f}, {.092f, 1.437f}, {.091f, 1.448f}, {.082f, 1.455f}}, 20, GR); flutes(1.45f, 3.07f, .082f, .064f, .0055f);
        turn({{.064f, 3.06f}, {.080f, 3.075f}, {.082f, 3.095f}, {.068f, 3.11f}, {.068f, 3.145f}, {.080f, 3.165f}, {.080f, 3.18f}, {.066f, 3.195f}, {.066f, 3.235f}, {.082f, 3.275f}, {.112f, 3.315f}, {.170f, 3.350f}, {.214f, 3.372f}, {.222f, 3.385f}, {.220f, 3.402f}, {.170f, 3.418f}, {.125f, 3.428f}, {.092f, 3.450f}, {.092f, 3.475f}, {.112f, 3.505f}, {.128f, 3.535f}, {.128f, 3.558f}, {.09f, 3.565f}}, 28, DK);
        b.tint = {}; b.sphere({0, 0, 3.775f}, {.236f, .236f, .236f}, l == 0 ? 28 : l == 1 ? 14 : 8, M_GLOBE);
        turn({{.105f, 3.985f}, {.135f, 3.995f}, {.150f, 4.022f}, {.140f, 4.040f}, {.095f, 4.052f}, {.062f, 4.075f}, {.050f, 4.105f}, {.064f, 4.130f}, {.060f, 4.155f}, {.034f, 4.170f}, {.030f, 4.190f}, {.027f, 4.40f}, {.045f, 4.415f}, {.045f, 4.43f}, {.020f, 4.445f}}, 18, DK);
        if (l == 0) for (int k = 0; k < 12; k++) { const float a = 2 * PI * k / 12; b.sphere({.146f * std::cos(a), .146f * std::sin(a), 4.045f}, {.018f, .018f, .024f}, 5, V); }      // the crown's points
        eagle(4.475f);
    }
};
}
void havemeyerLamps(World& w, vec3 a, vec3 b, float yaw) {
    if (w.proto("hv_lamp") < 0) { Proto P; P.name = "hv_lamp"; P.nlod = 3; P.dist[0] = 11; P.dist[1] = 38; P.dist[2] = 420; P.radius = 2.6f; P.collide = true; for (int l = 0; l < 3; l++) { MeshBuilder m; Lamp{m, l}.all(); P.lod[l].v = m.v; P.lod[l].i = m.i; } fprintf(stderr, "Havemeyer's lamps: %zu, %zu and %zu triangles\n", P.lod[0].i.size() / 3, P.lod[1].i.size() / 3, P.lod[2].i.size() / 3); w.addProto(std::move(P)); }
    for (vec3 q : {a, b}) w.put("hv_lamp", q, yaw);
}
