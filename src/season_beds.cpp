// Flowers that stand in the beds for a few weeks: narcissi and periwinkle under the cherries of College Walk (photographs of 16 April 2026), pansies at the corner of the western bed before Uris (29 April 2026).
// Each is a clump half a metre wide, drawn only in its weeks (Renderer::setDay looks at the name).
#include "world.h"
#include "seasons.h"
#include "bays.h"
namespace {
struct Clump {
    Mesh& m; Rng& g;
    void v(vec3 p, vec3 n, vec3 c, float ao, float wind) { Vtx x{}; x.p = p; x.n = packN(normalize(n)); auto b = [](float f) { return uint8_t(clampf(f, 0, 1) * 255 + .5f); }; x.c[0] = b(c.x); x.c[1] = b(c.y); x.c[2] = b(c.z); x.mat = M_FABRIC; x.ex[0] = 128; x.ex[1] = b(wind); x.ex[2] = b(ao); x.ex[3] = 255; m.v.push_back(x); }
    void tri(uint32_t a, uint32_t b, uint32_t c, bool both = true) { m.i.insert(m.i.end(), {a, b, c}); if (both) m.i.insert(m.i.end(), {a, c, b}); }
    // a strap leaf or a stalk: a strip that leans over towards its tip
    void strap(vec3 p, vec3 d, float h, float lean, float wd, int seg, vec3 c0, vec3 c1) {
        const uint32_t o = uint32_t(m.v.size()); const vec3 s{-d.y, d.x, 0}; for (int k = 0; k <= seg; k++) { const float t = float(k) / seg, w = wd * .5f * (k == seg ? .25f : 1); const vec3 q = p + vec3{0, 0, h * t} + d * (lean * t * t), n = d * .7f + vec3{0, 0, .6f}; const vec3 c = mix(c0, c1, t); for (float e : {-1.f, 1.f}) v(q + s * (w * e), n + s * (e * .4f), c, mixf(.45f, 1, t), .5f * t); }
        for (int k = 0; k < seg; k++) { const uint32_t a = o + uint32_t(k) * 2; tri(a, a + 1, a + 3); tri(a, a + 3, a + 2); }
    }
    // an open flower of n petals looking along f; cup: how far the petals bend forward
    void flower(vec3 p, vec3 f, float r, int n, float cup, vec3 petal, vec3 heart, bool plain) {
        const vec3 e = normalize(cross(f, std::fabs(f.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), h = cross(f, e); const float a0 = g.f() * 6.283f; const uint32_t o = uint32_t(m.v.size()); v(p, f, heart, .8f, .5f); const vec3 up = f * .8f + vec3{0, 0, .4f};
        if (plain) { for (int k = 0; k < 4; k++) { const float a = a0 + k * 1.5708f; v(p + (e * std::cos(a) + h * std::sin(a)) * (r * .86f) + f * (cup * r), up, petal, 1, .5f); } for (uint32_t k = 0; k < 4; k++) tri(o, o + 1 + k, o + 1 + (k + 1) % 4); return; }
        for (int k = 0; k < n; k++) { const float a = a0 + k * 6.28319f / n, b = 3.14159f / n * .92f; const vec3 q = e * std::cos(a) + h * std::sin(a); const float s = g.range(.88f, 1.08f), c = g.range(.93f, 1.f); const uint32_t i = uint32_t(m.v.size());
            for (float t : {-1.f, 1.f}) v(p + (e * std::cos(a + b * t) + h * std::sin(a + b * t)) * (r * .60f * s) + f * (cup * r * .4f), up + q * .3f, petal * c, .95f, .5f); v(p + q * (r * s) + f * (cup * r), up + q * .3f, petal * c, 1, .5f); tri(o, i, i + 2); tri(o, i + 2, i + 1); }
    }
};
void add(World& w, const std::string& n, float d0, float d1, float d2, const std::function<void(Clump&, int)>& make, uint64_t seed) {
    Proto P; P.name = n; P.tree = true; P.shadow = false; P.collide = false; P.nlod = 3; P.dist[0] = d0; P.dist[1] = d1; P.dist[2] = d2; P.radius = .6f; for (int l = 0; l < 3; l++) { Rng g(seed); Clump c{P.lod[l], g}; make(c, l); } w.addProto(std::move(P));
}
}
void seasonBeds(World& w) {
    const vec3 GREEN0{.30f, .38f, .22f}, GREEN1{.44f, .55f, .30f}, CREAM{1.f, 1.f, .975f}, CUP{.95f, .80f, .30f}, VINCA{.36f, .38f, .84f};
    for (int k = 0; k < 2; k++) add(w, "spring_narcissus" + std::to_string(k), 7, 20, 90, [&](Clump& c, int l) {
        Rng& g = c.g; for (int j = 0; j < 9; j++) {
            const float a = g.f() * 6.283f, q = .28f * std::sqrt((j + .5f) / 9), b = j * 2.4f + a * .2f, h = g.range(.29f, .41f), f = g.range(-1.2f, 1.2f), tilt = g.range(-.15f, .35f); const vec3 p{q * std::cos(b), q * std::sin(b), 0}, d{std::cos(a), std::sin(a), 0}; Rng own(uint64_t(j * 31 + k * 7 + 5));
            const int leaves = l == 0 ? 4 : l == 1 ? 2 : 1; for (int i = 0; i < leaves; i++) { const float e = own.f() * 6.283f; c.strap(p + vec3{std::cos(e), std::sin(e), 0} * .018f, {std::cos(e), std::sin(e), 0}, h * own.range(.78f, 1.08f), own.range(.02f, .10f), l == 0 ? .020f : l == 1 ? .032f : .06f, l == 0 ? 3 : 1, GREEN0, GREEN1); }
            if (l < 2) c.strap(p, d, h, .02f, .006f, 1, GREEN1, GREEN1); const vec3 top = p + d * .03f + vec3{0, 0, h}, n = normalize(vec3{std::cos(a + f), std::sin(a + f), tilt}); const float r = l == 2 ? .050f : .046f; c.g = own; c.flower(top, n, r, 6, .10f, CREAM * own.range(.94f, 1.f), l == 2 ? CREAM : CUP * .8f, l == 2); c.g = own; if (l == 0) c.flower(top + n * .001f, n, .015f, 5, 1.05f, CUP, CUP * .7f, false); else if (l == 1) c.flower(top + n * .002f, n, .014f, 4, .8f, CUP, CUP * .8f, true);
        }
        if (l < 2) for (int j = 0; j < 9; j++) { const float a = j * 2.4f + 1, q = .34f * std::sqrt((j + .5f) / 9); c.flower({q * std::cos(a), q * std::sin(a), g.range(.12f, .18f)}, normalize(vec3{g.gauss() * .4f, g.gauss() * .4f, 1}), .015f, 5, .1f, VINCA * g.range(.9f, 1.1f), {.80f, .80f, .92f}, l > 0); }
    }, uint64_t(k) + 811);
    add(w, "spring_periwinkle", 9, 26, 60, [&](Clump& c, int l) { Rng& g = c.g; for (int j = 0; j < (l == 0 ? 70 : l == 1 ? 30 : 12); j++) { const float a = j * 2.4f + .3f, q = .40f * std::sqrt((j + .5f) / (l == 0 ? 70 : l == 1 ? 30 : 12)), e = g.f() * 6.283f; c.strap({q * std::cos(a), q * std::sin(a), g.range(.02f, .10f)}, {std::cos(e), std::sin(e), 0}, g.range(.012f, .034f), l == 0 ? .042f : .07f, l == 0 ? .020f : l == 1 ? .036f : .08f, l ? 1 : 2, vec3{.27f, .35f, .20f}, vec3{.36f, .46f, .25f} * g.range(.85f, 1.1f)); } /* small dark leaves: the flowers stand in mats of their own */ for (int j = 0; j < (l ? 22 : 38); j++) { const float a = j * 2.4f, q = .40f * std::sqrt((j + .5f) / (l ? 22 : 38)); c.flower({q * std::cos(a), q * std::sin(a), g.range(.12f, .185f)}, normalize(vec3{g.gauss() * .4f, g.gauss() * .4f, 1}), l == 2 ? .025f : .020f, 5, .1f, VINCA * g.range(.9f, 1.1f), {.80f, .80f, .92f}, l > 0); } }, 821);
    add(w, "spring_pansy", 10, 30, 90, [&](Clump& c, int l) {
        Rng& g = c.g; for (int j = 0; j < 30; j++) { const float a = j * 2.4f, q = .30f * std::sqrt((j + .5f) / 30), u = g.f(); const vec3 col = u < .42f ? vec3{.97f, .97f, .95f} : u < .80f ? vec3{.30f, .32f, .80f} : vec3{.45f, .30f, .74f}, f = normalize(vec3{std::cos(a) * .5f + g.gauss() * .3f, std::sin(a) * .5f + g.gauss() * .3f, .8f}); c.flower({q * std::cos(a), q * std::sin(a), .22f - q * .22f + g.range(-.015f, .015f)}, f, .031f, 5, .08f, col, u < .42f ? vec3{.93f, .82f, .35f} : vec3{.10f, .07f, .25f}, l > 0); }
        for (int j = 0; j < (l ? 6 : 26); j++) { const float a = j * 2.4f + .7f, q = .32f * std::sqrt((j + .5f) / (l ? 6 : 26)); c.strap({q * std::cos(a), q * std::sin(a), .01f}, {std::cos(a), std::sin(a), 0}, .18f - q * .2f, .05f, l ? .09f : .035f, 1, GREEN0 * .8f, GREEN1); }
    }, 831);
    // the two strips on either side of the walk, clear of the kerbs and of the bark round the trunks; the drifts have holes in them and periwinkle runs along their edge
    Rng g(841); auto put = [&](const char* n, float x, float y, float s, float free) { for (auto& t : w.trees) if (std::fabs(t.p.x - x) < free && std::fabs(t.p.y - y) < free) return; w.put(n, {x, y, w.groundZ(x, y) + .01f}, g.f() * 6.283f, 0, 0, {}, s, g.f()); };
    for (float x0 : {-112.4f, 48.1f}) for (float y0 : {-114.4f, -100.9f}) for (float x = x0; x < x0 + 64.3f; x += .52f) for (float y = y0; y < y0 + 5.8f; y += .52f) {
        g = rngAt(841, x, y); const float px = x + g.range(-.2f, .2f), py = y + g.range(-.2f, .2f); if (walkbay::in(px, py, .42f)) continue; const float drift = noise2(px * .45f + 7, py * .60f + y0), road = std::fabs(py + 104.75f); const bool band = !walkCherries() || road < 7.5f + .5f * std::sin(px * 1.7f), edge = road < (walkCherries() ? 3.8f : 4.3f) || road > 8.9f || !band;      /* since 2025 the daffodils stand in one broad band, from under the trees almost to the bays; periwinkle and bare mulch before it (16 April 2026) */
        if (!edge && drift > (walkCherries() ? .10f : .24f)) put(g.f() < .5f ? "spring_narcissus0" : "spring_narcissus1", px, py, g.range(.9f, 1.1f), .8f); else if (g.f() < (walkCherries() ? .85f : .55f)) put("spring_periwinkle", px, py, g.range(.9f, 1.15f), 1.05f);
    }
    if (w.proto("leaf_azalea") >= 0) w.put("leaf_azalea", {-22.4f, 48.6f, w.groundZ(-22.4f, 48.6f)}, .7f, .18f, .32f, {}, 1.32f, .37f, leafKind("white azalea"));      // the great white dome of 29 April; the rest of the year it is the bush that stands there
    for (int k = 0; k < 20; k++) { const float a = k * 2.4f, q = std::sqrt((k + .5f) / 20); const float x = -20.6f + 1.25f * q * std::cos(a), y = 46.3f + .62f * q * std::sin(a); w.put("spring_pansy", {x, y, w.groundZ(x, y) + .01f}, a, 0, 0, {}, g.range(.9f, 1.1f), g.f()); }
}
