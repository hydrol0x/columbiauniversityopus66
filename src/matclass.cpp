// The surface shader is one text for a hundred materials, and a graphics chip pays for the parts it does not need: registers, jumps, code that does not fit its cache. So the triangles of the still world
// are sorted into a few classes of materials, and each class has its own program, from which everything else has been struck out while compiling (HAS, IS and FLAG in frame.glsl). The sums stay the same.
// Two things make a triangle dearer than its material: an outside corner that is cut round (cornerCut in gbuffer.frag; only such programs can throw pixels away, which keeps the chip from sorting out
// hidden surfaces by itself), and a border where grass, leaves or earth creep over the neighbour (edgeSwap in edges.glsl): there a pixel may show the neighbour's material, which the class must know too.
#include "stow.h"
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
static std::string defsOf(const Class& C) {
    uint32_t w[4] = {0, 0, 0, 0}; int any = 0, every = ~0, nb = 0, n = 0; bool deep = false;
    for (int m = 0; m < M_COUNT; m++) if (C.mats[size_t(m)]) { w[m >> 5] |= 1u << (m & 31); const int f = int(kMat[m].flags); any |= f; every &= f; n++; nb += kBond[kMat[m].layer][0] > 0; deep |= kDepth[kMat[m].layer] > 0; }
    std::string s; for (int k = 0; k < 4; k++) s += "#define CM" + std::to_string(k) + " " + std::to_string(w[k]) + "u\n"; auto put = [&](const char* k, int v) { s += std::string("#define ") + k + " " + std::to_string(v) + "\n"; };
    put("CFA", any); put("CFN", every); put("CBOND", nb == n ? 2 : nb ? 1 : 0); put("CDEEP", deep); put("CCUT", C.cut); put("CSWAP", C.swap); return s;
}
// Placed things have a program for each kind (KIND in gbuffer.vert), and each kind is made of some of the materials only. Which ones is written down here, because the programs are compiled while the world is still being built; when it
// stands, kindLacks() looks whether the list still holds. A program that knows them all takes the driver several times as long to make, and nobody walks before these are made.
static const std::vector<int>& kindList(int kind) {
    static const std::vector<int> L[5] = {
#include "kind_materials.inc"
    }; return L[kind];
}
std::string classDefs(int c, bool known) { if (c == NCLASS - 1 && known) return kindDefs(4); /* the last class: whatever the still world is made of */ return defsOf(classes()[size_t(c)]); }
// plain: tiers 0 and 1, whose programs have to be short and who never see a corner cut round or a border creep on what is placed
std::string kindDefs(int kind, bool plain) { Class C{"", {}, !plain, !plain}; for (int m : kindList(kind)) C.mats.set(size_t(m)); return C.mats.none() ? std::string() : defsOf(C); }
std::string kindLacks(const World& w, const std::vector<uint8_t>& kind, int k) {      // names of what a kind is made of and its program does not know
    Set s, know; for (int m : kindList(k)) know.set(size_t(m)); static const char* names[] = {
#include "material_names.inc"
    }; for (size_t p = 0; p < w.protos.size() && p < kind.size(); p++) if (k == 4 ? kind[p] >> 2 == 4 : (kind[p] & 3) == k && kind[p] >> 2 != 4) { if (stow::has(p)) { s |= stow::mats(w, p); continue; } for (int l = 0; l < std::min(3, int(w.protos[p].nlod)); l++) for (auto& v : w.protos[p].lod[l].v) s.set(size_t(v.mat)); } if (k == 4) for (uint32_t i : w.st.i) s.set(size_t(w.st.v[i].mat)); if (k == 1 && s[M_BARK_PLANE]) s.set(M_BARK_SCALE);      // the plane's bark is shed (gbuffer.frag)
    if (getenv("KINDLIST")) { std::string o = "    {"; for (int m = 0; m < M_COUNT; m++) if (s[size_t(m)]) o += std::string(o.size() > 5 ? ", M_" : "M_") + names[m]; fprintf(stderr, "%s},      // %d\n", o.c_str(), k); }
    std::string o; if (know.any()) for (int m = 0; m < M_COUNT; m++) if (s[size_t(m)] && !know[size_t(m)]) o += std::string(o.empty() ? "M_" : ", M_") + names[m]; return o;
}
static const Set& listed(int k) { static const std::vector<Set> S = [] { std::vector<Set> v(5); for (int q = 0; q < 5; q++) for (int m : kindList(q)) v[size_t(q)].set(size_t(m)); return v; }(); return S[size_t(k)]; }
// Of the kit parts most are of one sort: 1 stone, 2 metal, paint, wood and cloth, 3 those and panes; 0 holds what mixes them, 4 the pieces that were cut out of the shells of houses for their doors (inside.cpp) and may be made of all that the still world is made of. Nine tenths of the triangles of them that stand about are of the first three sorts.
static const std::vector<Set>& stuffs() {
    static const std::vector<Set> S = [] { const Set metal = of({M_IRON, M_BRONZE, M_VERDIGRIS, M_COPPER, M_COPPERDARK, M_ALU, M_SASH, M_CHROME, M_PAINT, M_WOOD, M_RUBBER, M_PLASTIC, M_FABRIC, M_BURLAP, M_SIGN, M_DARK, M_GLOBE, M_LAMPGLOW, M_TAIL, M_HEAD, M_CARPAINT});
        return std::vector<Set>{Set().set(), of({M_LIMESTONE, M_TERRACOTTA, M_PALESTONE, M_ASHLAR, M_MARBLE, M_JURA, M_GRANITE, M_PINKGRANITE, M_GRANITE_PALE, M_CONCRETE, M_PRECAST, M_SCHIST, M_STONEWALL, M_BLUESTONE, M_STEP, M_STEPPINK, M_KERB, M_CATHSTONE, M_ALMASTONE, M_ROCK}), metal, metal | of({M_GLASS, M_CARGLASS, M_FROST})}; }(); return S; }
std::string stuffDefs(int sort) { return defsOf({"kit parts of one sort", sort > 3 ? listed(4) : stuffs()[size_t(sort)], false, false}); }
int stuffOf(const std::bitset<128>& mats) { for (int k : {1, 2, 3}) if ((mats & ~stuffs()[size_t(k)]).none()) return k; return (mats & ~listed(0)).any() ? 4 : 0; }
// Edge and Chrome on Windows hand every program to a compiler of Microsoft's (ANGLE, Direct3D 11, FXC), and its time grows much faster than the program: the one that knows every material took it eleven minutes on one core of our
// server, and as long again at the first picture, where the whole graphics process of the browser stands still and is ended for it. These shares take 1 to 40 seconds each, several beside each other. What a share does not know its
// program leaves out (SHARE in gbuffer.frag), so a run of triangles is drawn once by each share that it has something of (shares.cpp), walls first and what is fixed to them later. Near a border grass and earth creep over the
// neighbour (edges.glsl): what they cover is theirs, so theirs is the one share that also has to draw the ground beside them.
struct Share { std::vector<int> mats; bool cut, swap; };
static const std::vector<Share>& shares(bool thing) {
    static const std::vector<Share> S[2] = {{
        {{M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_MIXED, M_BRICK_CHAPEL, M_BRICK_PALE, M_BRICK_WING, M_BRICK_PRESSED, M_SLATE}, true, true}, {{M_LIMESTONE, M_TERRACOTTA, M_PALESTONE, M_ASHLAR, M_MARBLE, M_JURA}, true, true},
        {{M_GRANITE, M_PINKGRANITE, M_GRANITE_PALE, M_CONCRETE, M_PRECAST, M_ROOFTAR, M_ROOFPALE}, true, true}, {{M_STEP, M_STEPPINK, M_KERB, M_BLUESTONE, M_STONEWALL}, true, true}, {{M_SCHIST, M_STACKBRICK, M_QUARRY, M_ECBRICK, M_CATHSTONE, M_CITYROOF}, true, true},
        {{M_ASPHALT, M_ROADPAINT}, false, true}, {{M_HEX, M_HEXPALE, M_SIDEWALK, M_SLAB}, true, true}, {{M_SETT, M_ASPHBLOCK}, true, true}, {{M_HERRINGBONE}, true, true}, {{M_PLAZABRICK, M_PAVER}, true, true}, {{M_DECKBRICK, M_TANPAVER, M_AGGREGATE}, true, true},
        {{M_LAWN, M_IVY, M_LITTER, M_GRAVEL, M_BANK, M_LEAFBED, M_MULCH, M_SOIL, M_HEDGE}, false, true}, {{M_BARK_PLANE, M_BARK_ROUGH, M_BARK_SMOOTH, M_BARK_SHAG, M_BARK_SCALE, M_ROCK}, false, false}, {{M_CITYWALL}, false, false},
        {{M_COPPER, M_COPPERDARK, M_BRONZE, M_VERDIGRIS, M_IRON, M_ALU, M_SASH}, false, false}, {{M_PAINT}, false, false}, {{}, false, false} /* all others: what is flat */, {{M_GLASS, M_LITROOM, M_CURTAINWALL}, false, false}}, {
        {{M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_CHAPEL, M_BRICK_PALE, M_BRICK_PRESSED, M_SLATE, M_LIMESTONE, M_TERRACOTTA, M_PALESTONE, M_JURA, M_MARBLE, M_GRANITE, M_PINKGRANITE, M_GRANITE_PALE, M_CONCRETE, M_STONEWALL, M_ROOFTAR, M_CATHSTONE}, false, false},
        {{M_ALMASTONE, M_SUNDIAL}, false, false}, {{M_FOUNT, M_BARK_SMOOTH, M_LITTER, M_MULCH, M_SOIL, M_HEDGE, M_BURLAP, M_PLASTIC}, false, false}, {{M_IRON, M_ALU, M_SASH, M_BRONZE, M_COPPER, M_VERDIGRIS, M_COPPERDARK, M_CHROME}, false, false}, {{M_PAINT}, false, false}, {{M_WOOD, M_FABRIC, M_FROST}, false, false}, {{}, false, false}, {{M_GLASS}, false, false},
        {{M_HERRINGBONE, M_SIDEWALK, M_SLAB, M_DECKBRICK, M_ASPHBLOCK, M_LAWN, M_GRAVEL}, false, false}, {{M_BLUESTONE, M_STEP, M_STEPPINK, M_KERB, M_PRECAST, M_ROOFPALE, M_ASHLAR, M_LITROOM, M_CITYROOF}, false, false},
        {{M_BRICK_MIXED, M_BRICK_WING, M_SCHIST, M_ECBRICK, M_QUARRY, M_CITYWALL}, false, false} /* these three: pieces cut out of shells */}}; return S[thing];
}
const int kCreepShare = 11;
static Set shareMats(bool thing, int g) { const auto& S = shares(thing); Set s; if (!S[size_t(g)].mats.empty()) { for (int m : S[size_t(g)].mats) s.set(size_t(m)); return s; } for (int m : kindList(thing ? 0 : 4)) s.set(size_t(m)); for (auto& o : S) for (int m : o.mats) s.reset(size_t(m)); return s; }
uint32_t shareOf(bool thing, int m) { static const std::vector<uint32_t> T = [] { std::vector<uint32_t> t(2 * M_COUNT, 0); for (int k = 0; k < 2; k++) { uint32_t rest = 0; for (int g = 0; g < int(shares(k).size()); g++) { const Set s = shareMats(k, g); if (shares(k)[size_t(g)].mats.empty()) rest = 1u << g; for (int q = 0; q < M_COUNT; q++) if (s[size_t(q)]) t[size_t(k * M_COUNT + q)] = 1u << g; } for (int q = 0; q < M_COUNT; q++) if (!t[size_t(k * M_COUNT + q)]) t[size_t(k * M_COUNT + q)] = rest; } return t; }(); return m < 0 || m >= M_COUNT ? 0 : T[size_t(thing * M_COUNT + m)]; }
std::string shareLacks(const World& w, const std::vector<uint8_t>& kind) {      // what none of the small programs would draw
    static const char* names[] = {
#include "material_names.inc"
    }; Set s[2], know[2]; for (int k = 0; k < 2; k++) for (int g = 0; g < int(shares(k).size()); g++) know[k] |= shareMats(k, g); for (uint32_t i : w.st.i) s[0].set(size_t(w.st.v[i].mat)); for (size_t p = 0; p < w.protos.size() && p < kind.size(); p++) if (!(kind[p] & 3)) for (int l = 0; l < std::min(3, int(w.protos[p].nlod)); l++) for (auto& v : w.protos[p].lod[l].v) s[1].set(size_t(v.mat));
    std::string o; for (int k = 0; k < 2; k++) for (int m = 0; m < M_COUNT; m++) if (s[k][size_t(m)] && !know[k][size_t(m)]) o += std::string(k ? " things: M_" : " still: M_") + names[m]; return o;
}
// Seconds that Microsoft's compiler took for each on one core of our server (tools/d3d/run.sh, tier 1): what takes longest is handed over first (handSome in render.cpp). Only the order hangs on it.
static const int TAKES[2][18] = {{7, 9, 9, 10, 9, 15, 10, 6, 10, 11, 30, 9, 5, 10, 10, 4, 6, 5}, {5, 7, 4, 4, 6, 2, 2, 11, 10, 16, 7}}; static_assert(NSTILL == 18 && NTHING == 11, "a number for each");
std::string shareDefs(bool thing, int g) { static_assert(NSTILL <= 32 && NTHING <= 32, "a bit for each"); const auto& S = shares(thing); return defsOf({"", shareMats(thing, g), S[size_t(g)].cut, S[size_t(g)].swap}) + "#define SHARE\n#define TAKES " + std::to_string(TAKES[thing][g]) + "\n"; }
std::vector<uint8_t> cornerBits(const std::vector<uint64_t>& ed) {
    std::vector<uint8_t> b(ed.size()); parallelFor(int((ed.size() + 65535) / 65536), [&](int q) { for (size_t i = size_t(q) * 65536; i < std::min(ed.size(), size_t(q + 1) * 65536); i++) for (int k = 0; k < 4; k++) { const int c = int(ed[i] >> (16 * k) & 65535); b[i] |= uint8_t(c >= 32768 ? 16 << k : c && c < 15980 ? 1 << k : 0); } }); return b;      // 15980: .25 m and a little, see edgeOf in gbuffer.vert
}
static int creep(int m) { switch (m) { case M_LAWN: return 4; case M_IVY: return 5; case M_GRAVEL: return 3; case M_LITTER: case M_LEAFBED: return 2; case M_MULCH: case M_SOIL: case M_BANK: return 1; default: return 0; } }      // as in edges.glsl
static float toSeg(vec2 p, vec2 a, vec2 b) { const vec2 d = b - a; return length(p - (a + d * clampf(dot(p - a, d) / std::max(dot(d, d), 1e-8f), 0, 1))); }
static bool near(const vec2 t[3], vec2 a, vec2 b, float r) {      // does the line come within r of the triangle?
    float s[3]; for (vec2 p : {a, b}) { for (int k = 0; k < 3; k++) s[k] = cross(t[(k + 1) % 3] - t[k], p - t[k]); if ((s[0] >= 0 && s[1] >= 0 && s[2] >= 0) || (s[0] <= 0 && s[1] <= 0 && s[2] <= 0)) return true; }
    for (int k = 0; k < 3; k++) { const vec2 p = t[k], q = t[(k + 1) % 3]; if (toSeg(p, a, b) < r || toSeg(a, p, q) < r || toSeg(b, p, q) < r) return true; if (cross(q - p, a - p) * cross(q - p, b - p) < 0 && cross(b - a, p - a) * cross(b - a, q - a) < 0) return true; } return false;
}
// How the classes are asked: by a material, and whether a corner of the triangle is cut
struct Quick { uint8_t of[256][2]; Quick() { auto& C = classes(); for (int k = 0; k < 256; k++) for (int c = 0; c < 2; c++) { of[k][c] = NCLASS - 1; if (k < M_COUNT) for (int q = NCLASS - 1; q >= 0; q--) if (C[size_t(q)].mats[size_t(k)] && C[size_t(q)].cut >= bool(c)) of[k][c] = uint8_t(q); } } };
static const int GROUND = 9;      // "ground" in the list of classes
int classNow(uint8_t c, int tier) { int k = c & 15; if ((c & LEVEL) && tier > 0) k = c & STRANGE ? NCLASS - 1 : GROUND; return tier < 2 && k < 6 ? k & ~1 : k; }      // corners are cut round on strong devices only
std::vector<uint8_t> classLater(const std::vector<Vtx>& v, const std::vector<uint64_t>& ed, const std::vector<uint32_t>& i, uint32_t base) { ClassIn c; while (classBit(c, v, ed, i, base, i.size())) {} return std::move(c.out); }
bool classBit(ClassIn& c1, const std::vector<Vtx>& v, const std::vector<uint64_t>& ed, const std::vector<uint32_t>& i, uint32_t base, size_t most) {
    static const Quick quick; const size_t nt = i.size() / 3; auto &bits = c1.bits, &out = c1.out; uint8_t& strange = c1.strange; if (!c1.begun) { c1.begun = true; bits = cornerBits(ed); out.assign(nt, 0); c1.at = 0; strange = 0; return true; } auto& G = classes()[GROUND].mats;
    const size_t end = std::min(nt, c1.at + most); for (size_t t = c1.at; t < end; t++) { const uint32_t a = i[t * 3] - base, b = i[t * 3 + 1] - base, c = i[t * 3 + 2] - base; const int mat = v[c].mat; bool cut = false; if (!bits.empty()) cut = ((bits[a] | bits[b] | bits[c]) & 15) || ((bits[a] ^ bits[b]) | (bits[a] ^ bits[c])) >> 4; out[t] = quick.of[mat][cut];
        if (groundMat(mat) && std::max({std::fabs(unpackN(v[a].n).z), std::fabs(unpackN(v[b].n).z), std::fabs(unpackN(v[c].n).z)}) > .77f) { out[t] |= LEVEL; if (mat >= M_COUNT || !G[size_t(mat)]) strange = STRANGE; } }
    c1.at = end; if (end < nt) return true; if (strange) for (auto& c : out) if (c & LEVEL) c |= strange; return false;
}
std::vector<uint8_t> classify(const World& w, const std::vector<uint8_t>& bits) {
    auto& m = w.st; const size_t nt = m.i.size() / 3; std::vector<uint8_t> out(nt, NCLASS - 1); if (getenv("NOCLASS")) return out; const float R = .18f, S = 2; std::vector<int> E; std::unordered_map<uint64_t, std::vector<int>> at; auto cell = [&](float x) { return int(std::floor(x / S)); }; auto key = [](int i, int j) { return uint64_t(uint32_t(i)) << 32 | uint32_t(j); };
    for (size_t k = 0; k < w.edges.size(); k++) { auto& e = w.edges[k]; if (e.kind || creep(e.ml) == creep(e.mr) || std::fabs(e.dz) > .047f) continue; E.push_back(int(k)); for (int j = cell(std::min(e.a.y, e.b.y) - R); j <= cell(std::max(e.a.y, e.b.y) + R); j++) for (int i = cell(std::min(e.a.x, e.b.x) - R); i <= cell(std::max(e.a.x, e.b.x) + R); i++) at[key(i, j)].push_back(int(k)); }
    auto& C = classes(); static const Quick Q; auto& quick = Q.of;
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
