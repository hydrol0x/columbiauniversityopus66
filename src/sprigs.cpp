#include "cook.h"
#include "kept.h"
#include "sprigs.h"
#include "load.h"
#include "render.h"
#include "lists.h"
#include "seasons.h"
#include "spray_quads.h"
#include "meter.h"
#include <algorithm>
#include <cstring>
#include <map>
#include <tuple>
static std::map<int, SprigCards> gCards;
void sprigCards(int proto, const Mesh& m) {
    std::map<std::tuple<int, int, int>, std::vector<uint32_t>> at; for (uint32_t k = 0; k + 3 < m.v.size(); k += 4) { const vec3 c = (m.v[k].p + m.v[k + 2].p) * .5f; at[{int(std::floor(c.x / 2)), int(std::floor(c.y / 2)), int(std::floor(c.z / 2))}].push_back(k); }
    SprigCards& S = gCards[proto]; for (auto& [key, list] : at) { SprigCards::Cell c; c.first = uint32_t(S.card.size()); c.n = uint32_t(list.size()); c.lo = {1e9f, 1e9f, 1e9f}; c.hi = {-1e9f, -1e9f, -1e9f}; for (uint32_t k : list) { const vec3 q = (m.v[k].p + m.v[k + 2].p) * .5f; c.lo = {std::min(c.lo.x, q.x), std::min(c.lo.y, q.y), std::min(c.lo.z, q.z)}; c.hi = {std::max(c.hi.x, q.x), std::max(c.hi.y, q.y), std::max(c.hi.z, q.z)}; S.card.push_back(m.v[k]); } S.cells.push_back(c); }
}
static void fields(kept::File& f, SprigCards& s) { auto& [cells, card] = s; f(cells, card); }
void keepsSprigs(kept::File& f) { f(gCards); }
const SprigCards* sprigsOf(int proto) { auto it = gCards.find(proto); return it == gCards.end() ? nullptr : &it->second; }
// The leaves of assets/world/sprigs.bin (tools/cook_tree_leaves.py) as triangles: within an arm's reach folded along the rib and curled, beyond that one square each. Lengths count in sizes of the spray.
bool sprigMeshes(std::vector<Vtx>& V, std::vector<uint32_t>& I, uint32_t first[kSprigs][2], uint32_t count[kSprigs][2]) {
    std::vector<uint8_t> b; if (!readFile(assetPath("assets/world/sprigs.bin"), b) || b.size() < kSprigs * 4) return false; int32_t len[kSprigs]; memcpy(len, b.data(), sizeof len); size_t at = sizeof len;
    for (int s = 0; s < kSprigs; s++) {
        const uint8_t* p = &b[at]; at += size_t(len[s]); if (at > b.size()) return false; int32_t n[2]; memcpy(n, p + 4, 8); const uint8_t* leaves = p + 12; const uint8_t* stems = leaves + size_t(n[0]) * 72;
        for (int l = 0; l < 2; l++) {
            first[s][l] = uint32_t(I.size());
            for (int k = 0; k < n[0]; k++) {
                float f[18]; memcpy(f, leaves + size_t(k) * 72, 72); int pic = int(f[0]); const vec3 o{f[1], f[2], f[3]}, d = normalize(vec3{f[4], f[5], f[6]}), side = normalize(cross(d, vec3{f[7], f[8], f[9]})), nn = cross(side, d); const float L = f[10], W = f[11], fold = f[12], curl = f[13], own = f[14]; const bool lobed = pic < 3;
                if (own > .84f) pic = pic == 0 ? 11 : pic == 4 ? 12 : pic == 7 ? 13 : pic == 3 ? 14 : pic;      // every sixth has been eaten at
                // no leaf is flat: folded along its midrib, the halves arching back towards the margin, the margin in slow waves that differ on both sides, the whole a little twisted and falling over at the tip
                const int nu = l ? 1 : 4, nw = l ? 1 : 2; /* the rest of the curve lies in the normals */ const uint32_t base = uint32_t(V.size()); const float U = L / 1.42f, y0 = lobed ? -.54f * U : 0, y1 = lobed ? 1.46f * U : L, r1 = std::fmod(own * 37.7f, 1.f), r2 = std::fmod(own * 71.3f + k * .377f, 1.f), r3 = std::fmod(own * 113.9f + k * .193f, 1.f);
                const float bow = curl * .8f + .25f * r1, tip = (l ? .15f : .35f) + .75f * r2 * r2, lift = std::max(fold, .10f) * (.7f + .8f * r3), wave = l ? 0 : (.018f + .034f * r2) * (lobed ? 1.3f : 1.f), twist = (r3 - .5f) * .7f;
                auto at = [&](float t, float w) { const float s0 = y0 + (y1 - y0) * t, q = std::max(0.f, s0) / std::max(L, 1e-4f), a = bow * q + tip * q * q * q; float y = std::min(s0, 0.f), h = 0; for (int e = 0; e < 6; e++) { const float z = q * (e + .5f) / 6, b = bow * z + tip * z * z * z; y += std::cos(b) * q * L / 6; h -= std::sin(b) * q * L / 6; }
                    const vec3 up = nn * std::cos(a) + d * std::sin(a); const float X = W * .5f * w, m = std::fabs(w), Z = W * .5f * lift * (m - .42f * m * m) + W * wave * m * m * std::sin(9.5f * t + (w > 0 ? 6.3f * r1 : 6.3f * r2 + 2)), tw = twist * q, co = std::cos(tw), si = std::sin(tw); return o + d * y + nn * h + up * (Z * co + X * si) + side * (X * co - Z * si); };
                for (int i = 0; i <= nu; i++) for (int j = 0; j <= nw; j++) {
                    const float t = float(i) / nu, w = float(j) / nw * 2 - 1, e = .02f; const vec3 du = at(std::min(1.f, t + e), w) - at(std::max(0.f, t - e), w); const vec3 dw = w == 0 ? at(t, .08f) - at(t, -.08f) : at(t, std::min(1.f, w + .08f)) - at(t, std::max(-1.f, w - .08f));
                    Vtx v{}; v.p = at(t, w); v.n = packN(normalize(cross(dw, du))); v.u = ((pic & 3) + .5f + w * .494f) / 4; v.v = ((pic >> 2) + 1 - (.006f + t * .988f)) / 4; for (int q = 0; q < 3; q++) v.c[q] = uint8_t(clampf(f[15 + q], 0, 1) * 255 + .5f); v.mat = 39; v.ex[0] = uint8_t(clampf(own * 255 + .5f, 1, 255)); v.ex[1] = uint8_t(clampf(t * L * 2.5f, 0, 1) * 255); v.ex[2] = uint8_t(k * 97 & 255); v.ex[3] = 255; V.push_back(v);
                }
                for (int i = 0; i < nu; i++) for (int j = 0; j < nw; j++) { const uint32_t a = base + uint32_t(i * (nw + 1) + j), c = a + uint32_t(nw + 1); for (uint32_t q : {a, a + 1, c + 1, a, c + 1, c}) I.push_back(q); }
            }
            const uint8_t* q = stems; for (int k = 0; k < n[1]; k++) {
                int32_t h[2]; float g[5]; memcpy(h, q, 8); memcpy(g, q + 8, 20); std::vector<vec3> P(static_cast<size_t>(h[0])); memcpy(P.data(), q + 28, P.size() * 12); q += 28 + P.size() * 12; if (l && h[1]) continue; const int m = int(P.size()), step = l ? std::max(1, (m - 1) / 3) : h[1] ? 1 : 2, sides = l ? 2 : 3; uint32_t was = 0;
                for (int i = 0; i < m; i += i + step < m || i == m - 1 ? step : m - 1 - i) {
                    const vec3 d = normalize(P[size_t(std::min(m - 1, i + 1))] - P[size_t(std::max(0, i - 1))]), e = normalize(cross(d, vec3{.13f, .21f, .97f})), w = cross(d, e); const float r = mixf(g[0], g[1], float(i) / (m - 1)); const uint32_t now = uint32_t(V.size());
                    for (int j = 0; j < sides; j++) { const float a = 2 * PI * j / sides; const vec3 o = e * std::cos(a) + w * std::sin(a); Vtx v{}; v.p = P[size_t(i)] + o * r; v.n = packN(l ? w : o); v.u = .77f + .2f * j / sides; v.v = .77f + .2f * i / m; for (int c = 0; c < 3; c++) v.c[c] = uint8_t(clampf(g[2 + c], 0, 1) * 255 + .5f); v.mat = 39; v.ex[3] = h[1] ? 128 : 0; V.push_back(v); }
                    if (i) for (int j = 0; j < (l ? 1 : 3); j++) { const uint32_t a = was + uint32_t(j), b2 = was + uint32_t((j + 1) % sides), c = now + uint32_t(j), d2 = now + uint32_t((j + 1) % sides); for (uint32_t x : {a, b2, d2, a, d2, c}) I.push_back(x); } was = now;
                }
            }
            count[s][l] = uint32_t(I.size()) - first[s][l];
        }
    }
    return true;
}
struct SprigCopy { Vtx card; Inst tree; }; static_assert(sizeof(SprigCopy) == 72, "sprig layout");
void Renderer::loadSprigs() {
    std::vector<Vtx> v; std::vector<uint32_t> i; bool have = false; load::away([&] { have = sprigMeshes(v, i, spFirst, spCount); }); if (!have) { fprintf(stderr, "assets/world/sprigs.bin is missing: crowns stay flat near the eye\n"); return; }
    if (LIFT) for (Vtx& c : v) c.n ^= LIFT; glGenVertexArrays(1, &vaoSp); glBindVertexArray(vaoSp); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * 32), v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(i.size() * 4), i.data(), GL_STATIC_DRAW);
    vtxLayout(); glGenBuffers(1, &vboSp); for (int k = 5; k < 13; k++) { glEnableVertexAttribArray(GLuint(k)); glVertexAttribDivisor(GLuint(k), 1); } glBindVertexArray(0);
    size_t t[2] = {}, c = 0; for (int s = 0; s < kSprigs; s++) for (int l = 0; l < 2; l++) t[l] += spCount[s][l] / 3; for (auto& q : gCards) c += q.second.card.size(); fprintf(stderr, "sprigs: %zu and %zu triangles in all, %zu sprays may take their form\n", t[0], t[1], c);
}
void Renderer::drawSprigs(const Camera& cam, const vec4 pl[6]) {
    if (!vaoSp || !crowns) return; static std::vector<SprigCopy> list[kSprigs][2]; static int was = -1; const bool same = twice(was) && !idPass; static size_t all = 0; if (!same) { all = 0; for (auto& q : list) for (auto& l : q) l.clear(); } const vec3 e = cam.p;
    if (!same) for (auto& [proto, S] : gCards) { const size_t k = size_t(proto); if (k >= pg.size() || !live[k]) continue; const float R = pg[k].R; for (auto& r : pg[k].r) { if (!r.on || boxDist(e, r.lo, r.hi) > kSprigFar + 1) continue; for (uint32_t j = r.first; j < r.first + r.on; j++) {
        const Inst& i = world->inst[k][j]; if (length(i.p - e) > R * i.scale * (i.hw > 1.5f ? 1.4f : 1) + kSprigFar) continue; const float c = std::cos(i.yaw), s = std::sin(i.yaw), z = 1 / i.scale; const vec3 q = e - i.p, o = vec3{q.x * c + q.y * s - (i.hw > 1.5f ? (i.hw - 2) * q.z * std::max(.3f, 1 - q.z * .03f) : 0), q.y * c - q.x * s, q.z} * z; const float far = kSprigFar * z;
        for (auto& cell : S.cells) { if (boxDist(o, cell.lo, cell.hi) > far) continue; const vec3 m = (cell.lo + cell.hi) * .5f, w = i.p + vec3{m.x * c - m.y * s, m.x * s + m.y * c, m.z} * i.scale; const float h = length(cell.hi - cell.lo) * .5f * i.scale + .8f; if (!seen(pl, w - vec3{h, h, h}, w + vec3{h, h, h}, -1)) continue;
            for (uint32_t n = cell.first; n < cell.first + cell.n; n++) { const Vtx& v = S.card[n]; const uint32_t X = uint32_t(v.u), Y = uint32_t(v.v); const int tile = v.mat * 4 + int(X >> 1 & 1) + int(Y >> 1 & 1) * 2; if (tile >= kSprigs) continue; const float d = length(v.p - o) * i.scale; if (d > kSprigFar + .6f) continue; list[tile][d > kSprigFine].push_back({v, i}); all++; } } } } }
    if (!all) return; glBindBuffer(GL_ARRAY_BUFFER, vboSp); if (!same) glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(all * 72), nullptr, GL_STREAM_DRAW); size_t at = 0; if (!same) for (auto& q : list) for (auto& l : q) if (!l.empty()) { glBufferSubData(GL_ARRAY_BUFFER, GLintptr(at * 72), GLsizeiptr(l.size() * 72), l.data()); at += l.size(); }
    Prog& p = pSprig[idPass]; glUseProgram(p.id); surface(p, cam); auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); glBindVertexArray(vaoSp); glBindBuffer(GL_ARRAY_BUFFER, vboSp); glDisable(GL_CULL_FACE); at = 0; size_t tris = 0;
    for (int s = 0; s < kSprigs; s++) for (int l = 0; l < 2; l++) { const size_t n = list[s][l].size(); if (!n) continue; const char* o = reinterpret_cast<const char*>(at * 72); at += n;
        glVertexAttribPointer(9, 3, GL_FLOAT, 0, 72, o); glVertexAttribPointer(10, 2, GL_FLOAT, 0, 72, o + 16); glVertexAttribPointer(11, 4, GL_UNSIGNED_BYTE, 1, 72, o + 24); glVertexAttribPointer(12, 4, GL_UNSIGNED_BYTE, 1, 72, o + 28); glVertexAttribPointer(5, 4, GL_FLOAT, 0, 72, o + 32); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 72, o + 48); glVertexAttribPointer(7, 4, GL_UNSIGNED_BYTE, 1, 72, o + 64); glVertexAttribPointer(8, 4, GL_UNSIGNED_BYTE, 1, 72, o + 68);
        glDrawElementsInstanced(GL_TRIANGLES, int(spCount[s][l]), GL_UNSIGNED_INT, (void*)(size_t(spFirst[s][l]) * 4), int(n)); const long q = long(spCount[s][l] / 3 * n); tris += size_t(q); gMeter.draws++; gMeter.tris += q; stats[1]++; stats[2] += int(q); }
    glEnable(GL_CULL_FACE); static const bool say = getenv("DRAWSTATS"); if (say) fprintf(stderr, "sprigs: %zu sprays, %zuk triangles\n", all, tris / 1000);
}
void SprigCards::ark(Ark& a) { a(cells); uint32_t n = uint32_t(card.size()); a(n); if (!a.out) card.assign(n, {}); a.corners(card.data(), n, a.tier > 2 ? 0 : 1024, 1024, true); }
// For the browser only the sprays that come near an eye on the ground: as high as eleven metres; none for telephones, whose crowns stay cards. Their places to a millimetre.
void sprigArk(Ark& a) {
    if (!a.out || a.tier > 2) { a(gCards); return; } std::map<int, SprigCards> G; if (a.tier) for (auto& [proto, S] : gCards) { SprigCards o; for (auto c : S.cells) { if (c.lo.z > 11) continue; const uint32_t f = uint32_t(o.card.size()); for (uint32_t k = c.first; k < c.first + c.n; k++) { Vtx v = S.card[k]; v.n = 0; for (float* q : {&v.p.x, &v.p.y, &v.p.z, &v.u, &v.v}) *q = std::round(*q * 1024) / 1024; o.card.push_back(v); } c.first = f; o.cells.push_back(c); } if (!o.cells.empty()) G[proto] = std::move(o); }
    a(G);
}
