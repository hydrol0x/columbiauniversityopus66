// The surface shader is one text for a hundred materials, and a graphics chip pays for the parts it does not need: registers, jumps, code that does not fit its cache. So the triangles of the still world
// are sorted into a few classes of materials, and each class has its own program, from which everything else has been struck out while compiling (HAS, IS and FLAG in frame.glsl). The sums stay the same.
// Two things make a triangle dearer than its material: an outside corner that is cut round (cornerCut in gbuffer.frag; only such programs can throw pixels away, which keeps the chip from sorting out
// hidden surfaces by itself), and a border where grass, leaves or earth creep over the neighbour (edgeSwap in edges.glsl): there a pixel may show the neighbour's material, which the class must know too.
#include "matclass.h"
#include <algorithm>
#include <array>
#include <bitset>
#include <cmath>
#include <unordered_map>
typedef std::bitset<128> Set; static_assert(M_COUNT <= 128, "four words of 32 materials in frame.glsl");
struct Class { const char* name; Set mats; bool cut, swap; };
static Set of(std::initializer_list<int> l) { Set s; for (int m : l) s.set(size_t(m)); return s; }
static const std::vector<Class>& classes() {      // the first that knows all a triangle needs takes it, so the small ones come first and the last knows everything
    static const std::vector<Class> C = [] {
        const Set brick = of({M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_MIXED, M_BRICK_CHAPEL, M_BRICK_PALE, M_BRICK_WING, M_BRICK_PRESSED, M_SLATE});
        const Set pale = of({M_LIMESTONE, M_TERRACOTTA, M_PALESTONE, M_ASHLAR, M_MARBLE, M_JURA});
        const Set stone = of({M_GRANITE, M_PINKGRANITE, M_GRANITE_PALE, M_CONCRETE, M_PRECAST, M_SCHIST, M_STONEWALL, M_BLUESTONE, M_STEP, M_STEPPINK, M_KERB, M_STACKBRICK, M_QUARRY, M_ECBRICK, M_CATHSTONE, M_CITYROOF, M_ROOFTAR, M_ROOFPALE});
        const Set pave = of({M_HERRINGBONE, M_PLAZABRICK, M_PAVER, M_DECKBRICK, M_TANPAVER, M_AGGREGATE});
        const Set sheet = of({M_HEX, M_HEXPALE, M_ASPHALT, M_SIDEWALK, M_SLAB, M_SETT, M_ASPHBLOCK, M_ROADPAINT, M_AGGREGATE});
        const Set soft = of({M_LAWN, M_IVY, M_LITTER, M_GRAVEL, M_BANK, M_LEAFBED, M_MULCH, M_SOIL, M_HEDGE});
        Set flat = of({M_COPPER, M_COPPERDARK, M_BRONZE, M_VERDIGRIS, M_IRON, M_ALU, M_SASH, M_PAINT, M_CHROME, M_RUBBER, M_CITYWALL, M_WOOD, M_FABRIC, M_FROST, M_BURLAP}); for (int m = 0; m < M_COUNT; m++) if (int(kMat[m].flags) & 16) flat.set(size_t(m));
        return std::vector<Class>{{"brick", brick, false, false}, {"brick, cut", brick, true, false}, {"pale stone", pale, false, false}, {"pale stone, cut", pale, true, false}, {"stone", stone, false, false}, {"stone, cut", stone, true, false},
            {"brick paving", pave, false, false}, {"sheets", sheet, false, false}, {"soft ground", soft, false, true}, {"ground", soft | pave | sheet | of({M_GRANITE, M_PINKGRANITE, M_CONCRETE, M_BLUESTONE, M_JURA, M_KERB, M_STEP, M_STEPPINK}), false, true}, {"flat", flat, false, false}, {"all", Set().set(), true, true}};
    }(); return C;
}
static_assert(NCLASS == 12, "as many as in the list above");
const char* className(int c) { return classes()[size_t(c)].name; }
int classAs(int c, int band) { return band > 0 && c < 6 ? c & ~1 : c; }      // corners are cut round up to 34 m only
// The classes that throw pixels away come last; else walls come first and what is fixed to them (signs, frames, panes) after them.
int stillOrder(int k) { static const std::vector<int> o = [] { std::vector<int> v; for (int cut = 0; cut < 2; cut++) for (int c = 0; c < NCLASS; c++) if (classes()[size_t(c)].cut == (cut > 0)) v.push_back(c); return v; }(); return o[size_t(k)]; }
std::string classDefs(int c) {
    const Class& C = classes()[size_t(c)]; uint32_t w[4] = {0, 0, 0, 0}; int any = 0, every = ~0, nb = 0, n = 0; bool deep = false;
    for (int m = 0; m < M_COUNT; m++) if (C.mats[size_t(m)]) { w[m >> 5] |= 1u << (m & 31); const int f = int(kMat[m].flags); any |= f; every &= f; n++; nb += kBond[kMat[m].layer][0] > 0; deep |= kDepth[kMat[m].layer] > 0; }
    std::string s; for (int k = 0; k < 4; k++) s += "#define CM" + std::to_string(k) + " " + std::to_string(w[k]) + "u\n"; auto put = [&](const char* k, int v) { s += std::string("#define ") + k + " " + std::to_string(v) + "\n"; };
    put("CFA", any); put("CFN", every); put("CBOND", nb == n ? 2 : nb ? 1 : 0); put("CDEEP", deep); put("CCUT", C.cut); put("CSWAP", C.swap); return s;
}
std::vector<uint8_t> cornerBits(const std::vector<uint64_t>& ed) {
    std::vector<uint8_t> b(ed.size()); parallelFor(int((ed.size() + 65535) / 65536), [&](int q) { for (size_t i = size_t(q) * 65536; i < std::min(ed.size(), size_t(q + 1) * 65536); i++) for (int k = 0; k < 4; k++) { const int c = int(ed[i] >> (16 * k) & 65535); b[i] |= uint8_t(c >= 32768 ? 16 << k : c && c < 15980 ? 1 << k : 0); } }); return b;      // 15980: .25 m and a little, see edgeOf in gbuffer.vert
}
static int creep(int m) { switch (m) { case M_LAWN: return 4; case M_IVY: return 5; case M_GRAVEL: return 3; case M_LITTER: case M_LEAFBED: return 2; case M_MULCH: case M_SOIL: case M_BANK: return 1; default: return 0; } }      // as in edges.glsl
static float toSeg(vec2 p, vec2 a, vec2 b) { const vec2 d = b - a; return length(p - (a + d * clampf(dot(p - a, d) / std::max(dot(d, d), 1e-8f), 0, 1))); }
static bool near(const vec2 t[3], vec2 a, vec2 b, float r) {      // does the line come within r of the triangle?
    float s[3]; for (vec2 p : {a, b}) { for (int k = 0; k < 3; k++) s[k] = cross(t[(k + 1) % 3] - t[k], p - t[k]); if ((s[0] >= 0 && s[1] >= 0 && s[2] >= 0) || (s[0] <= 0 && s[1] <= 0 && s[2] <= 0)) return true; }
    for (int k = 0; k < 3; k++) { const vec2 p = t[k], q = t[(k + 1) % 3]; if (toSeg(p, a, b) < r || toSeg(a, p, q) < r || toSeg(b, p, q) < r) return true; if (cross(q - p, a - p) * cross(q - p, b - p) < 0 && cross(b - a, p - a) * cross(b - a, q - a) < 0) return true; } return false;
}
std::vector<uint8_t> classify(const World& w, const std::vector<uint8_t>& bits) {
    auto& m = w.st; const size_t nt = m.i.size() / 3; std::vector<uint8_t> out(nt, NCLASS - 1); if (getenv("NOCLASS")) return out; const float R = .18f, S = 2; std::vector<int> E; std::unordered_map<uint64_t, std::vector<int>> at; auto cell = [&](float x) { return int(std::floor(x / S)); }; auto key = [](int i, int j) { return uint64_t(uint32_t(i)) << 32 | uint32_t(j); };
    for (size_t k = 0; k < w.edges.size(); k++) { auto& e = w.edges[k]; if (e.kind || creep(e.ml) == creep(e.mr) || std::fabs(e.dz) > .047f) continue; E.push_back(int(k)); for (int j = cell(std::min(e.a.y, e.b.y) - R); j <= cell(std::max(e.a.y, e.b.y) + R); j++) for (int i = cell(std::min(e.a.x, e.b.x) - R); i <= cell(std::max(e.a.x, e.b.x) + R); i++) at[key(i, j)].push_back(int(k)); }
    auto& C = classes(); uint8_t quick[256][2]; for (int k = 0; k < 256; k++) for (int c = 0; c < 2; c++) { quick[k][c] = NCLASS - 1; if (k < M_COUNT) for (int q = NCLASS - 1; q >= 0; q--) if (C[size_t(q)].mats[size_t(k)] && C[size_t(q)].cut >= bool(c)) quick[k][c] = uint8_t(q); }
    parallelFor(int((nt + 16383) / 16384), [&](int q) { for (size_t t = size_t(q) * 16384; t < std::min(nt, size_t(q + 1) * 16384); t++) {
        const uint32_t* id = &m.i[t * 3]; const Vtx* v[3] = {&m.v[id[0]], &m.v[id[1]], &m.v[id[2]]}; const int mat = v[2]->mat; const uint8_t b0 = bits[id[0]], b1 = bits[id[1]], b2 = bits[id[2]]; const bool cut = ((b0 | b1 | b2) & 15) || ((b0 ^ b1) | (b0 ^ b2)) >> 4;      // the shader takes the material of the last corner
        out[t] = quick[mat][cut]; bool level = false; for (auto* p : v) level |= std::fabs(unpackN(p->n).z) > .77f; if (!level || !groundMat(mat)) continue;
        const vec2 T[3] = {{v[0]->p.x, v[0]->p.y}, {v[1]->p.x, v[1]->p.y}, {v[2]->p.x, v[2]->p.y}}; float lo[2] = {1e9f, 1e9f}, hi[2] = {-1e9f, -1e9f}; for (auto& p : T) { lo[0] = std::min(lo[0], p.x); hi[0] = std::max(hi[0], p.x); lo[1] = std::min(lo[1], p.y); hi[1] = std::max(hi[1], p.y); } Set need; const int a = creep(mat);
        auto ask = [&](int k) { auto& e = w.edges[size_t(k)]; if (e.ml != mat && e.mr != mat) return; const int o = e.ml == mat ? e.mr : e.ml; if (need[size_t(o)] || !near(T, e.a, e.b, R)) return; need.set(size_t(o)); if (a > 3 && !creep(o)) need.set(M_SOIL); };
        const int i0 = cell(lo[0] - R), i1 = cell(hi[0] + R), j0 = cell(lo[1] - R), j1 = cell(hi[1] + R); if (size_t(i1 - i0 + 1) * size_t(j1 - j0 + 1) > E.size()) for (int k : E) ask(k); else for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) if (auto it = at.find(key(i, j)); it != at.end()) for (int k : it->second) ask(k);
        if (need.any()) { need.set(size_t(mat)); int c = 0; while (c < NCLASS - 1 && ((need & ~C[size_t(c)].mats).any() || C[size_t(c)].cut < cut || !C[size_t(c)].swap)) c++; out[t] = uint8_t(c); }
    } }, 1);
    if (getenv("PASSTIME")) { size_t n[NCLASS] = {}; for (uint8_t c : out) n[c]++; for (int c = 0; c < NCLASS; c++) fprintf(stderr, "%9zu triangles  %s\n", n[c], className(c)); }
    return out;
}
// Two surfaces of different classes that lie in one plane (a band on a wall, a slab on its bed: within 8 mm, less than the depth can tell at 90 m) get the same depth, and what is drawn later is seen. It was always what was built later;
// where the order of the classes would turn that round, the later one goes to the last class, which is drawn after all others.
size_t settleTies(const Mesh& m, const std::pair<uint64_t, uint32_t>* tri, size_t n, std::vector<uint8_t>& cls, std::vector<std::pair<uint32_t, uint32_t>>* ties) {
    static const std::array<int, NCLASS> place = [] { std::array<int, NCLASS> p{}; for (int k = 0; k < NCLASS; k++) p[size_t(stillOrder(k))] = k; return p; }();
    struct Flat { uint64_t dir; vec3 n, c; float u0, u1, v0, v1; vec2 p[3]; uint32_t at; }; std::vector<Flat> f; f.reserve(n); if (!n) return 0; const vec3 o = m.v[m.i[size_t(tri[0].second) * 3]].p;
    for (size_t k = 0; k < n; k++) {
        const uint32_t* i = &m.i[size_t(tri[k].second) * 3]; const vec3 a = m.v[i[0]].p - o, b = m.v[i[1]].p - o, c = m.v[i[2]].p - o; vec3 g = cross(b - a, c - a); const float l = length(g); if (l < 1e-9f) continue; g = g * (1 / l);
        const float big = std::max(std::fabs(g.x), std::max(std::fabs(g.y), std::fabs(g.z))); if ((std::fabs(g.x) == big ? g.x : std::fabs(g.y) == big ? g.y : g.z) < 0) g = g * -1.f;
        const int ax = std::fabs(g.x) == big ? 0 : std::fabs(g.y) == big ? 1 : 2; auto flat = [&](vec3 p) { return ax == 0 ? vec2{p.y, p.z} : ax == 1 ? vec2{p.x, p.z} : vec2{p.x, p.y}; }; auto step = [](float x) { return uint64_t(int(std::floor(x * 32 + .5f)) + 64); };
        Flat t; t.dir = uint64_t(ax) << 32 | step(g.x) << 16 | step(g.y) << 8 | step(g.z); t.n = g; t.c = (a + b + c) * (1 / 3.f); t.p[0] = flat(a); t.p[1] = flat(b); t.p[2] = flat(c); t.at = uint32_t(k);
        t.u0 = std::min(t.p[0].x, std::min(t.p[1].x, t.p[2].x)); t.u1 = std::max(t.p[0].x, std::max(t.p[1].x, t.p[2].x)); t.v0 = std::min(t.p[0].y, std::min(t.p[1].y, t.p[2].y)); t.v1 = std::max(t.p[0].y, std::max(t.p[1].y, t.p[2].y)); f.push_back(t); }
    std::sort(f.begin(), f.end(), [](const Flat& a, const Flat& b) { return a.dir != b.dir ? a.dir < b.dir : a.u0 < b.u0; }); std::vector<std::pair<uint32_t, uint32_t>> on; std::vector<uint32_t> open;      // (later, earlier)
    auto apart = [](const Flat& a, const Flat& b) { for (int s = 0; s < 2; s++) { const Flat &p = s ? b : a, &q = s ? a : b; for (int k = 0; k < 3; k++) { const vec2 e = p.p[(k + 1) % 3] - p.p[k]; const float in = e.x * (p.p[(k + 2) % 3].y - p.p[k].y) - e.y * (p.p[(k + 2) % 3].x - p.p[k].x), w = in < 0 ? -1.f : 1.f, slack = .0005f * std::sqrt(e.x * e.x + e.y * e.y); bool out = true; for (auto& x : q.p) out = out && w * (e.x * (x.y - p.p[k].y) - e.y * (x.x - p.p[k].x)) < slack; if (out) return true; } } return false; };
    for (uint32_t k = 0; k < f.size(); k++) { const Flat& t = f[k]; size_t keep = 0; for (uint32_t j : open) { const Flat& q = f[j]; if (q.dir != t.dir || q.u1 < t.u0) continue; open[keep++] = j; if (!ties && cls[tri[q.at].second] == cls[tri[t.at].second] && cls[tri[t.at].second] == NCLASS - 1) continue; if (q.v1 < t.v0 || q.v0 > t.v1 || std::min(std::fabs(dot(q.n, t.c - q.c)), std::fabs(dot(t.n, t.c - q.c))) > .008f || apart(q, t)) continue; on.push_back({std::max(q.at, t.at), std::min(q.at, t.at)}); } open.resize(keep); open.push_back(k); }
    std::sort(on.begin(), on.end()); size_t moved = 0; for (auto& p : on) { uint8_t &a = cls[tri[p.second].second], &b = cls[tri[p.first].second]; if (place[a] > place[b]) { b = NCLASS - 1; moved++; } } if (ties) ties->swap(on); return moved;
}
