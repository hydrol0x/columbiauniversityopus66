// Pieces every plant is built from: leaf cards, blades, bare wood. Colours multiply the pictures drawn by tools/cook_shrub_twigs.py; positions in metres.
#pragma once
#include "campus.h"
#include <functional>
namespace shrub {
enum { L_TWIG = 8, L_BRANCH = 9, L_BROAD = 11, L_FINE = 12, L_DRY = 13, L_MASS = 14, L_EVER = 15, L_LEAFY = 16, L_WINTER = 17, L_ONE = 18, L_TUFT = 33, L_CONIF = 34, L_GARDEN = 35 };      // leaf layers, see Renderer::loadMaterials
struct C3 { float r, g, b; };
inline C3 mixc(C3 a, C3 b, float t) { return {mixf(a.r, b.r, t), mixf(a.g, b.g, t), mixf(a.b, b.b, t)}; }
inline uint8_t u8(float v) { return uint8_t(clampf(v, 0, 1) * 255 + .5f); }
inline vec3 rnd3(Rng& g) { return {g.gauss(), g.gauss(), g.gauss()}; }
inline float n3(vec3 p, int s) { return .5f * (noise2(p.x + 17.3f * s, p.y + p.z * 1.7f) + noise2(p.y * 1.3f + 5.1f * s, p.z * 1.1f - p.x * .7f)) * 2 - 1; }      // -1..1
inline void vtx(Mesh& m, vec3 p, vec3 n, float u, float v, int layer, C3 c, float ao, float wind, float cov = 1, int id = 128) {
    Vtx x{}; x.p = p; x.n = packN(normalize(n)); x.u = u; x.v = v; x.c[0] = u8(c.r); x.c[1] = u8(c.g); x.c[2] = u8(c.b); x.mat = uint8_t(layer); x.ex[0] = uint8_t(id); x.ex[1] = u8(wind); x.ex[2] = u8(std::max(ao, .012f)); x.ex[3] = u8(cov); m.v.push_back(x);
}
// bare twigs (layers 8 and 9, tools/cook_twigs.py): a quarter of the sheet with its stem on the diagonal, folded along the stem, so that it is no flat fan. b: foot, L: length of the stem, s: across it, lift: how far the two wings rise, against L
inline void twigCard(Mesh& m, vec3 b, vec3 d, vec3 s, float L, float lift, int layer, int tile, C3 c, vec3 n, float ao, float wind, float keep, int id) {
    const uint32_t o = uint32_t(m.v.size()); const float U = (tile & 1) * .5f + .002f, V = (tile >> 1) * .5f + .002f, S = .496f; const vec3 up = cross(s, d), mid = b + d * (L * .5f); const vec3 q[4] = {b, mid + s * (L * .5f) + up * (L * lift), b + d * L, mid - s * (L * .5f) + up * (L * lift)}; const float u[4] = {0, 1, 1, 0}, v[4] = {1, 1, 0, 0};
    for (int k = 0; k < 4; k++) vtx(m, q[k], n + (q[k] - mid) * (.25f / std::max(.1f, L)), U + S * u[k], V + S * v[k], layer, c, ao, wind, keep, id); for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) m.i.push_back(o + i);
}
// only the stem of such a card and what stands close to it: a strip along its diagonal, w of its length to either side
inline void twigStem(Mesh& m, vec3 b, vec3 d, vec3 s, float L, float w, int layer, int tile, C3 c, vec3 n, float ao, float wind, int id) {
    const uint32_t o = uint32_t(m.v.size()); const float U = (tile & 1) * .5f + .002f, V = (tile >> 1) * .5f + .002f, S = .496f; for (int k = 0; k < 4; k++) { const float t = k & 1 ? 1 - w : w, e = k & 2 ? w : -w; vtx(m, b + d * (L * t) + s * (L * e), n + s * (e * 3), U + S * clampf(t + e, 0, 1), V + S * clampf(1 - t + e, 0, 1), layer, c, ao, wind, 1, id); } for (uint32_t i : {0u, 1u, 3u, 0u, 3u, 2u}) m.i.push_back(o + i);
}
// one spray: grows from b along d, seg pieces, tip falling over by `droop`, darker towards its foot because that lies inside the bush
inline void spray(Mesh& m, vec3 b, vec3 d, vec3 s, vec3 n, float L, float W, int layer, int tile, int seg, float droop, C3 c0, C3 c1, float a0, float a1, float wind) {
    uint32_t o = uint32_t(m.v.size()); const bool plume = layer == L_DRY && tile == 1; const float U = (tile & 1) * .5f + (plume ? .11f : .003f), V = (tile >> 1) * .5f + .003f, S = .494f, Su = plume ? .28f : S; const bool whole = layer > 2 && layer < L_TWIG; vec3 up = cross(s, d); if (dot(up, n) < 0) up = up * -1.f;
    for (int k = 0; k <= seg; k++) { float t = float(k) / seg; vec3 p = b + d * (L * t) - up * (droop * L * t * t); C3 c = mixc(c0, c1, t); float ao = mixf(a0, a1, t); for (int e = 0; e < 2; e++) { float q = e ? .5f : -.5f; vtx(m, p + s * (W * q), n + s * (q * .7f) + d * (t * .35f), whole ? q + .5f : U + Su * (q + .5f), whole ? 1 - t : V + S * (1 - t), layer, c, ao, wind * (.4f + .6f * t), whole ? .8f : 1.f, int(o * 37 & 255)); } }
    for (int k = 0; k < seg; k++) for (uint32_t i : {0u, 1u, 3u, 0u, 3u, 2u}) m.i.push_back(o + uint32_t(k) * 2 + i);
}
// strap or blade: a folded strip that arches over; uses the plain blade drawn at the left edge of the plume tile
inline void blade(Mesh& m, vec3 b, vec3 d, float len, float rise, float fall, float wd, int seg, C3 c0, C3 c1, float a0, float wind) {
    uint32_t o = uint32_t(m.v.size()); vec3 s{-d.y, d.x, 0}; for (int k = 0; k <= seg; k++) { float t = float(k) / seg; vec3 p = b + d * (len * t) + vec3{0, 0, rise * t - fall * t * t}; float hw = wd * .5f * (t < .15f ? .7f + 2 * t : 1 - .92f * std::pow((t - .15f) / .85f, 2.2f)); vec3 tg = normalize(d * len + vec3{0, 0, rise - 2 * fall * t}), n = cross(tg, s); if (n.z < 0) n = n * -1.f; for (int e = -1; e <= 1; e += 2) vtx(m, p + s * (hw * e), n + s * (.45f * e), .508f + .032f * (e + 1) * .5f, .49f - .46f * t, L_DRY, mixc(c0, c1, t), mixf(a0, 1, std::min(1.f, t * 1.8f)), wind * t); }
    for (int k = 0; k < seg; k++) for (uint32_t i : {0u, 1u, 3u, 0u, 3u, 2u}) m.i.push_back(o + uint32_t(k) * 2 + i);
}
inline void cane(Mesh& m, const std::vector<vec3>& p, float r0, float r1, C3 c, float a0, float a1, float wind, int id) {      // bare wood, three-sided; young stems are paler than any bark texture, so plain matt colour
    uint32_t o = uint32_t(m.v.size()); size_t n = p.size(); for (size_t k = 0; k < n; k++) { vec3 t = normalize(p[std::min(n - 1, k + 1)] - p[k ? k - 1 : 0]), e = normalize(cross(t, std::fabs(t.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), f = cross(t, e); float u = float(k) / (n - 1), r = mixf(r0, r1, u); for (int j = 0; j < 3; j++) { float a = j * 2.0944f; vec3 q = e * std::cos(a) + f * std::sin(a); vtx(m, p[k] + q * r, q, j * .1f, u, M_FABRIC, {c.r * .94f, c.g * .94f, c.b * .98f}, mixf(a0, a1, u), wind * u, std::sqrt(r / .6f), id); } }
    for (size_t k = 0; k + 1 < n; k++) for (uint32_t j = 0; j < 3; j++) { uint32_t a = o + uint32_t(k) * 3 + j, b = o + uint32_t(k) * 3 + (j + 1) % 3; for (uint32_t i : {a, b, b + 3, a, b + 3, a + 3}) m.i.push_back(i); }
}
// a picture lying flat about its middle, facing n
inline void face(Mesh& m, vec3 c, vec3 n, vec3 up, float L, int layer, int tile, C3 col, float ao, float wind, float round = .55f) {
    const uint32_t o = uint32_t(m.v.size()); const vec3 s = normalize(cross(up, n)), t = cross(n, s); const float U = (tile & 1) * .5f + .003f, V = (tile >> 1) * .5f + .003f;
    for (int k = 0; k < 4; k++) { const float x = k & 1 ? .5f : -.5f, y = k >> 1 ? .5f : -.5f; const vec3 q = s * x + t * y; vtx(m, c + q * L, n + q * (2 * round), U + .494f * (x + .5f), V + .494f * (.5f - y), layer, col, ao, wind, 1, int(o * 37 & 255)); }
    for (uint32_t i : {0u, 1u, 3u, 0u, 3u, 2u}) m.i.push_back(o + i);
}
// the same bent into a low roof, so that it is never seen edge on as one flat sheet
inline void cap(Mesh& m, vec3 c, vec3 n, vec3 up, float L, float rise, int layer, int tile, C3 mid, C3 rim, float ao, float edge, float wind, float bend = 1.5f) {
    const uint32_t o = uint32_t(m.v.size()); const vec3 s = normalize(cross(up, n)), t = cross(n, s); const float U = (tile & 1) * .5f + .003f, V = (tile >> 1) * .5f + .003f; const int id = int(o * 37 & 255);
    vtx(m, c + n * (rise * L), n, U + .247f, V + .247f, layer, mid, ao, wind, 1, id); for (int k = 0; k < 4; k++) { const float x = k == 1 || k == 2 ? .5f : -.5f, y = k > 1 ? .5f : -.5f; const vec3 q = s * x + t * y; vtx(m, c + q * L, n * .7f + q * bend, U + .494f * (x + .5f), V + .494f * (.5f - y), layer, rim, edge, wind, 1, id); }
    for (uint32_t k = 0; k < 4; k++) for (uint32_t i : {0u, 1 + k, 1 + (k + 1) % 4}) m.i.push_back(o + i);
}
// a stick with bark, drawn among leaf cards; a thin one takes the strip of the picture that has no furrow (it ran down every twig as a black line)
inline void stick(Mesh& m, const std::vector<vec3>& p, float r0, float r1, C3 c, float a0, float a1) {
    const uint32_t o = uint32_t(m.v.size()); const size_t n = p.size(); for (size_t k = 0; k < n; k++) { const vec3 t = normalize(p[std::min(n - 1, k + 1)] - p[k ? k - 1 : 0]), e = normalize(cross(t, std::fabs(t.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), f = cross(t, e); const float u = float(k) / float(n - 1), r = mixf(r0, r1, u); for (int j = 0; j < 4; j++) { const float a = j * 2.0944f; const vec3 q = e * std::cos(a) + f * std::sin(a); vtx(m, p[k] + q * r, q, .515f + (r0 > .02f ? .145f : .026f) * j, .52f + .46f * u, L_TUFT, c, mixf(a0, a1, u), .05f, 1, 90); } }
    for (size_t k = 0; k + 1 < n; k++) for (uint32_t j = 0; j < 3; j++) { const uint32_t a = o + uint32_t(k) * 4 + j; for (uint32_t i : {a, a + 1, a + 5, a, a + 5, a + 4}) m.i.push_back(i); }
}
// what the shears leave: the skin of a clipped hedge is a crowd of bosses four to eight centimetres wide, each a tuft of short shoots out of one cut twig, dark between them
struct Skin { int layer, tuft, face; float L; C3 deep, side, top; float dark, tight = 1 /* distance between the bosses in hands */; int farLayer = -1, farTile = 0; float farL = 0; /* further off: a finer crowd in one picture */ };
const Skin YEWSKIN{L_TUFT, 0, 1, .084f, {.54f, .50f, .46f}, {.86f, .86f, .82f}, {.98f, .97f, .84f}, .085f, .88f, L_EVER, 1, .190f}, BOXSKIN{L_TUFT, 2, 2, .116f, {.60f, .54f, .52f}, {1.02f, .92f, .85f}, {1.14f, 1.06f, .84f}, .032f}, HOLLYSKIN{L_EVER, 3, 3, .17f, {.54f, .54f, .48f}, {.86f, .84f, .76f}, {1.f, .98f, .84f}, .035f};
// c: the cut twig, n: outwards, open: share of the light that gets here, young: 1 new growth on top; lod 0 leaves by twos and threes, 1 and 2 fewer and larger
inline void boss(Mesh& m, Rng& g, vec3 c, vec3 n, const Skin& K, float sc, int lod, float open, float young) {
    const vec3 a = normalize(n + vec3{0, 0, .22f * (1 - std::fabs(n.z))} + rnd3(g) * .16f), e = normalize(cross(a, std::fabs(a.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), f = cross(a, e); const float L = K.L * sc * g.range(.80f, 1.18f), ph = g.f() * 6.283f, tone = g.range(.82f, 1.14f); const int N = lod == 0 ? 4 : lod == 1 ? 2 : 1;
    auto tint = [&](float y) { C3 q = mixc(K.side, K.top, clampf(y, 0, 1)); return C3{q.r * tone, q.g * tone, q.b * tone}; };
    if (K.farLayer >= 0) {      // yew: every shoot is a card of its own, a star seen end on with the same shoot from the side standing through it; further off a crowd of them in one picture
        if (lod) { const float q = K.farL * sc * .62f * g.range(.85f, 1.15f), r = g.f() * 6.283f; const C3 t = tint(young + g.gauss() * .16f); cap(m, c + a * (L * g.range(.30f, .50f)), normalize(a + rnd3(g) * .24f), e * std::cos(r) + f * std::sin(r), q, .16f, K.farLayer, K.farTile, t, mixc(K.deep, t, .6f), std::max(K.dark, open * .92f), std::max(K.dark, open * .60f), .05f, .5f); if (lod == 2) return; }
        const float r = g.f() * 6.283f; const vec3 o = e * std::cos(r) + f * std::sin(r), d = normalize(a + rnd3(g) * .40f + vec3{0, 0, .30f}), s = normalize(cross(d, o)); const C3 t = tint(young + g.gauss() * .22f), u = mixc(K.deep, t, .35f); const float l = L * (young > .5f && g.f() < .12f ? 1.35f : g.range(.82f, 1.16f));
        spray(m, c - d * (l * .10f), d, s, normalize(a + o * .3f), l, l, K.layer, K.tuft, 1, 0, u, t, std::max(K.dark, open * .22f), std::max(K.dark, open), .05f); if (lod) return;
        face(m, c + d * (l * .74f), d, o, l, K.layer, K.face, t, std::max(K.dark, open), .05f, .22f);
        if (g.f() < .55f) { const vec3 v = normalize(a + rnd3(g) * .35f); face(m, c + (e * g.gauss() + f * g.gauss()) * (.35f * L) + a * (L * .22f), v, f, L * 1.05f, K.layer, K.face, K.deep, std::max(K.dark, open * .34f), .05f, .22f); }      // darker ones between and behind
        return; }
    for (int k = 0; k < N; k++) { const float p = ph + k * 6.283f / N + g.gauss() * .25f, th = (K.tuft == 2 ? g.range(.70f, 1.20f) /* box shows the flats of its small round leaves, not their edges: these drew as threads (4 November 2026) */ : g.range(.55f, 1.0f)) * (lod ? .8f : 1.f); const vec3 o = e * std::cos(p) + f * std::sin(p), d = normalize(a * std::cos(th) + o * std::sin(th)), s = normalize(cross(d, a)); const float up = clampf(.62f + .55f * d.z, .30f, 1.05f), ao = open * up; const C3 t = tint(young + .25f * d.z + g.gauss() * (K.tuft == 2 ? .30f : .16f));
        spray(m, c - d * (L * .10f), d, s, normalize(a * .8f + o * .45f + vec3{0, 0, .15f}), L, L, K.layer, K.tuft, 1, 0, mixc(K.deep, t, .4f), t, std::max(K.dark, ao * .28f), std::max(K.dark, ao), .05f); }
    if (K.face >= 0) { const float r = g.f() * 6.283f; const C3 t = tint(young + g.gauss() * .16f); const vec3 o = e * std::cos(r) + f * std::sin(r);
        if (K.face != K.tuft) cap(m, c + a * (L * g.range(.34f, .50f)), normalize(a + rnd3(g) * .22f), o, L * 1.02f, .30f, K.layer, K.face, t, mixc(K.deep, t, .6f), std::max(K.dark, open * .95f), std::max(K.dark, open * .55f), .05f);
        else { const vec3 d = normalize(o + a * .55f); spray(m, c + a * (L * .45f) - d * (L * .5f), d, normalize(cross(d, a)), a, L, L, K.layer, K.tuft, 1, 0, t, t, std::max(K.dark, open * .75f), std::max(K.dark, open), .05f); } }
}
// a prototype with three levels of detail; wood is drawn as wood, all else as leaf cards
inline void add(World& w, const std::string& name, bool wood, float d0, float d1, float d2, const std::function<void(Mesh&, int)>& make, bool shadow = true) {
    Proto P; P.name = name; P.tree = wood; P.foliage = !wood; P.shadow = shadow; P.nlod = 3; P.dist[0] = d0; P.dist[1] = d1; P.dist[2] = d2; float R = 0; for (int l = 0; l < 3; l++) { make(P.lod[l], l); for (auto& v : P.lod[l].v) R = std::max(R, length(v.p)); } P.radius = R * 1.25f;
    if (getenv("SHRUBSTATS")) fprintf(stderr, "%-18s %6zu %6zu %6zu triangles\n", name.c_str(), P.lod[0].i.size() / 3, P.lod[1].i.size() / 3, P.lod[2].i.size() / 3); w.addProto(std::move(P));
}
void library(const char* species, const std::string& proto, float R, float H, const std::string& with = "");      // a further plant for plant(): half width and height as built (area_shrubs.cpp)
}
