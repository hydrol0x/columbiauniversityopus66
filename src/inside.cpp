// Interiors in the running program (inside.h): doors cut into the shells, packs fetched and given back, what can be seen through doors and windows, drawing, light of the hour, walls to bump into.
#include "inside.h"
#include <atomic>
#include <filesystem>
#include <mutex>
#include <thread>
#include "inside_mats.h"
#include "lists.h"
#include "meter.h"
#include "render.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
namespace inside {
vec3 dirOf(const int16_t o[2]);
namespace {
std::vector<Plan> gPlans;
struct Item { vec3 p; float yaw, scale, row; uint8_t c[4]; }; static_assert(sizeof(Item) == 28, "thing in the stream");
struct Site {      // one building that is here or on its way
    enum { NONE, ASKED, READING, HERE } st = NONE; Unpack un; std::thread hand; std::atomic<int> told{0}; Pack pk; Bvh col; bool bad = false;
    struct Draw { GLuint vao = 0, vbo = 0, ibo = 0; GLsizei n = 0; int room = 0; vec3 at, lo, hi; float unit = 1; }; std::vector<Draw> part; Draw things; std::vector<uint32_t> base /* where the corners of each thing begin */, first; bool gpu = false; size_t upPart = 0, upAt = 0; GLuint env = 0, putL = 0, vol[3] = {0, 0, 0}, dyn = 0; float key[12] = {}; bool lit = false; long bytes = 0;
    std::vector<float> door; double seen = 0; ~Site() { if (hand.joinable()) hand.join(); }
};
std::vector<std::unique_ptr<Site>> gSites;      // one for each plan
const Bvh* gSolid = nullptr; float gHold = -1; bool gGpu = false /* there is a renderer */; std::mutex gMutex; vec3 gFeet{0, 0, -1e9f}, gEye{0, 0, -1e9f};
struct Seen { float x0 = 1, y0 = 1, x1 = -1, y1 = -1; bool any() const { return x1 > x0 && y1 > y0; } void add(const Seen& o) { if (!o.any()) return; x0 = std::min(x0, o.x0); y0 = std::min(y0, o.y0); x1 = std::max(x1, o.x1); y1 = std::max(y1, o.y1); } Seen cut(const Seen& o) const { return {std::max(x0, o.x0), std::max(y0, o.y0), std::min(x1, o.x1), std::min(y1, o.y1)}; } };
const Seen ALL{-1, -1, 1, 1};
struct Show { int site; std::vector<Seen> room; }; std::vector<Show> gShow; int gCur = -1, gCurRoom = OUT;      // what this picture shows; the building the eye is in
bool swapped = false;
float dist(const Plan& p, vec3 q) { return boxDist(q, p.all.lo, p.all.hi); }
}
const std::vector<Plan>& plans() { return gPlans; }
// ---- the shells ----------------------------------------------------------------------------------------------------------------------------------------------------
namespace {
struct Poly { Vtx v[16]; int n = 0; };
Vtx mixV(const Vtx& a, const Vtx& b, float t) { Vtx r = a; r.p = a.p + (b.p - a.p) * t; r.u = mixf(a.u, b.u, t); r.v = mixf(a.v, b.v, t); for (int k = 0; k < 3; k++) r.c[k] = uint8_t(mixf(a.c[k], b.c[k], t) + .5f); r.ex[2] = uint8_t(mixf(a.ex[2], b.ex[2], t) + .5f); return r; }
// splits by a plane: what lies on the side of n goes to `in`, the rest to `out`
void split(const Poly& p, vec3 n, float d, Poly& in, Poly& out) { in.n = out.n = 0; float s[16]; for (int k = 0; k < p.n; k++) s[k] = dot(p.v[k].p, n) - d; for (int k = 0; k < p.n; k++) { const int j = (k + 1) % p.n; if (s[k] >= 0 && in.n < 16) in.v[in.n++] = p.v[k]; if (s[k] <= 0 && out.n < 16) out.v[out.n++] = p.v[k]; if ((s[k] > 0 && s[j] < 0) || (s[k] < 0 && s[j] > 0)) { const Vtx m = mixV(p.v[k], p.v[j], s[k] / (s[k] - s[j])); if (in.n < 16) in.v[in.n++] = m; if (out.n < 16) out.v[out.n++] = m; } } }
struct Wedge { vec3 n[6]; float d[6]; vec3 lo, hi; int gate; };      // a box that may stand askew
Wedge wedgeOf(const Gate& g, float x, float y0, float y1, float z0, float z1, int id) { Wedge w; w.gate = id; const float c = std::cos(g.yaw), s = std::sin(g.yaw); const vec3 X{c, s, 0}, Y{-s, c, 0}, Z{0, 0, 1}; const vec3 n[6] = {X, X * -1.f, Y, Y * -1.f, Z, Z * -1.f}; const float q[6] = {-x, -x, y0, -y1, z0, -z1}; for (int k = 0; k < 6; k++) { w.n[k] = n[k]; w.d[k] = dot(n[k], g.at) + q[k]; } w.lo = {1e9f, 1e9f, 1e9f}; w.hi = -w.lo; for (int k = 0; k < 8; k++) { const vec3 p = g.to(k & 1 ? x : -x, k & 2 ? y1 : y0, k & 4 ? z1 : z0); w.lo = vmin(w.lo, p); w.hi = vmax(w.hi, p); } return w; }
Wedge wedgeOf(const Box& b, float in) { Gate g; g.at = {(b.lo.x + b.hi.x) / 2, (b.lo.y + b.hi.y) / 2, b.lo.z}; const float hx = (b.hi.x - b.lo.x) / 2 - in, hy = (b.hi.y - b.lo.y) / 2 - in; return wedgeOf(g, hx, -hy, hy, in, b.hi.z - b.lo.z - in, -1); }
bool holds(const Wedge& w, vec3 p, float g) { for (int k = 0; k < 6; k++) if (dot(w.n[k], p) < w.d[k] - g) return false; return true; }
bool meets(const Wedge& w, vec3 lo, vec3 hi) { return lo.x < w.hi.x && hi.x > w.lo.x && lo.y < w.hi.y && hi.y > w.lo.y && lo.z < w.hi.z && hi.z > w.lo.z; }
void addTri(Mesh& m, const Vtx& a, const Vtx& b, const Vtx& c) { const uint32_t o = uint32_t(m.v.size()); m.v.push_back(a); m.v.push_back(b); m.v.push_back(c); m.i.insert(m.i.end(), {o, o + 1, o + 2}); }
void addPoly(Mesh& m, const Poly& p) { if (p.n < 3) return; const uint32_t o = uint32_t(m.v.size()); for (int k = 0; k < p.n; k++) m.v.push_back(p.v[k]); for (int k = 1; k + 1 < p.n; k++) m.i.insert(m.i.end(), {o, o + uint32_t(k), o + uint32_t(k) + 1}); }
int madeProto(World& w, const std::string& name, Mesh& m, bool shadow, vec3 at, float yaw) {      // corners as they stand, told from the place where the thing is put
    if (m.i.empty()) return -1; Proto p; p.name = name; p.nlod = 1; p.dist[0] = 1e9f; p.shadow = shadow; p.collide = false; const float c = std::cos(yaw), s = std::sin(yaw); for (auto& v : m.v) { const vec3 q = v.p - at, n = unpackN(v.n); const uint32_t keep = v.n & (3u << 30); v.p = {q.x * c + q.y * s, q.y * c - q.x * s, q.z}; v.n = packN({n.x * c + n.y * s, n.y * c - n.x * s, n.z}) | keep; v.u = v.v = 0; v.ex[0] = 128; p.radius = std::max(p.radius, length(v.p)); } p.lod[0].v = std::move(m.v); p.lod[0].i = std::move(m.i); const int id = w.addProto(std::move(p)); w.put(id, at, yaw, 0, 0, {}, 1, .5f); return id;
}
}
void open(World& w) {
    gPlans.clear(); gSites.clear(); std::error_code ec; std::vector<std::string> files; for (auto& e : std::filesystem::directory_iterator(assetPath("assets/inside"), ec)) if (e.path().extension() == ".plan") files.push_back(e.path().string()); std::sort(files.begin(), files.end()); if (getenv("NOINSIDE")) return; const double t0 = nowSeconds();
    for (auto& f : files) { Plan p; p.name = std::filesystem::path(f).stem().string(); if (readPlan(readText(f), p)) gPlans.push_back(p); else fprintf(stderr, "%s cannot be read\n", f.c_str()); } gSites.resize(gPlans.size()); for (size_t k = 0; k < gSites.size(); k++) { gSites[k] = std::make_unique<Site>(); gSites[k]->door.assign(gPlans[k].gate.size(), 0); } if (gPlans.empty()) return;
    // a world that was cut before it was kept (cooked for the browser): its pieces are found again by their names
    { bool cutBefore = false; for (auto& p : gPlans) { p.plug = w.proto("in_" + p.name + "_plug"); p.dark = w.proto("in_" + p.name + "_dark"); for (size_t g = 0; g < p.gate.size(); g++) for (int s = 0; s < 2; s++) if (const int id = w.proto("in_" + p.name + "_leaf" + std::to_string(g) + char('a' + s)); id >= 0) p.leaf.push_back({int(g), id}); cutBefore |= p.plug >= 0 || p.dark >= 0 || !p.leaf.empty(); } if (cutBefore) return; }
    // which plans reach into a square of 16 m
    const float C = 16; std::map<std::pair<int, int>, std::vector<int>> near; std::vector<std::vector<Wedge>> cut(gPlans.size()); for (size_t k = 0; k < gPlans.size(); k++) { auto& p = gPlans[k]; for (auto& r : p.room) for (auto& h : r.hull) cut[k].push_back(wedgeOf(h, .004f)); for (size_t g = 0; g < p.gate.size(); g++) { auto& q = p.gate[g]; if (q.kind != 'o') cut[k].push_back(wedgeOf(q, q.w / 2 - .008f, q.d0, q.d1, .012f, q.h - .008f, int(g))); }
        vec3 lo{1e9f, 1e9f, 1e9f}, hi = -lo; for (auto& c : cut[k]) lo = vmin(lo, c.lo), hi = vmax(hi, c.hi); for (int i = int(std::floor(lo.x / C)); i <= int(std::floor(hi.x / C)); i++) for (int j = int(std::floor(lo.y / C)); j <= int(std::floor(hi.y / C)); j++) near[{i, j}].push_back(int(k)); }
    const int GN = 512; std::vector<uint8_t> some(size_t(GN) * GN, 0); for (auto& q : near) if (std::abs(q.first.first) < GN / 2 && std::abs(q.first.second) < GN / 2) some[size_t(q.first.second + GN / 2) * GN + size_t(q.first.first + GN / 2)] = 1;      // for the many triangles that are nowhere near
    std::map<std::pair<size_t, size_t>, Inst> pane; /* the glass that came along with a leaf: it knows the room behind it */ std::vector<Mesh> plug(gPlans.size()), dark(gPlans.size()); std::vector<std::vector<Mesh>> leaf(gPlans.size()), rest(gPlans.size()); for (size_t k = 0; k < gPlans.size(); k++) leaf[k].resize(gPlans[k].gate.size() * 2), rest[k].resize(1);
    auto shutAt = [&](size_t k, const Wedge& c, const Poly& q) {      // what was cut away: a leaf of the door, or what closed the shell behind it
        if (c.gate >= 0) { const Gate& g = gPlans[k].gate[size_t(c.gate)]; vec3 m{0, 0, 0}; for (int e = 0; e < q.n; e++) m += g.from(q.v[e].p) * (1.f / q.n); if (g.kind == 'd' && g.leaves && q.v[0].mat != M_DARK && q.v[0].mat != M_LITROOM && m.z < g.leafH && std::fabs(m.x) < g.lw / 2 && m.y < g.in + .12f) { addPoly(leaf[k][size_t(c.gate) * 2 + (g.leaves > 1 && m.x > 0)], q); return; } } addPoly(c.gate >= 0 && gPlans[k].gate[size_t(c.gate)].kind == 'w' ? dark[k] : plug[k], q); };
    Mesh& M = w.st; const size_t n0 = M.i.size(); std::vector<uint32_t> keep; Mesh add; size_t gone = 0; bool copied = false; Poly a, b, in;
    for (size_t t = 0; t + 2 < n0; t += 3) {
        const Vtx &p = M.v[M.i[t]], &q = M.v[M.i[t + 1]], &r = M.v[M.i[t + 2]]; const vec3 lo = vmin(p.p, vmin(q.p, r.p)), hi = vmax(p.p, vmax(q.p, r.p)); bool hit = false; std::vector<Poly> left;
        const int i0 = int(std::floor(lo.x / C)), i1 = int(std::floor(hi.x / C)), j0 = int(std::floor(lo.y / C)), j1 = int(std::floor(hi.y / C)); if (i1 - i0 > 24 || j1 - j0 > 24) { if (copied) keep.insert(keep.end(), {M.i[t], M.i[t + 1], M.i[t + 2]}); continue; } std::vector<int> who; bool any = false; for (int i = std::max(i0, -GN / 2); i <= std::min(i1, GN / 2 - 1) && !any; i++) for (int j = std::max(j0, -GN / 2); j <= std::min(j1, GN / 2 - 1); j++) any |= some[size_t(j + GN / 2) * GN + size_t(i + GN / 2)] != 0; if (any) for (int i = i0; i <= i1; i++) for (int j = j0; j <= j1; j++) { auto f = near.find({i, j}); if (f != near.end()) for (int k : f->second) if (std::find(who.begin(), who.end(), k) == who.end()) who.push_back(k); }
        for (int k : who) for (auto& c : cut[size_t(k)]) if (meets(c, lo, hi)) { if (!hit) { hit = true; Poly s; s.n = 3; s.v[0] = p; s.v[1] = q; s.v[2] = r; left.assign(1, s); } std::vector<Poly> next; for (auto& s : left) { in = s; std::vector<Poly> shell; for (int e = 0; e < 6 && in.n >= 3; e++) { split(in, c.n[e], c.d[e], a, b); if (b.n >= 3) shell.push_back(b); in = a; } if (in.n < 3) { next.push_back(s); continue; } gone++; shutAt(size_t(k), c, in); next.insert(next.end(), shell.begin(), shell.end()); } left.swap(next); }
        const bool same = !hit || (left.size() == 1 && left[0].n == 3 && !memcmp(&left[0].v[0], &p, sizeof p) && !memcmp(&left[0].v[1], &q, sizeof q) && !memcmp(&left[0].v[2], &r, sizeof r)); if (same) { if (copied) keep.insert(keep.end(), {M.i[t], M.i[t + 1], M.i[t + 2]}); continue; }
        if (!copied) { copied = true; keep.reserve(n0); keep.assign(M.i.begin(), M.i.begin() + long(t)); } for (auto& s : left) addPoly(add, s); }
    if (copied) { M.i.swap(keep); const uint32_t o = uint32_t(M.v.size()); M.v.insert(M.v.end(), add.v.begin(), add.v.end()); for (uint32_t i : add.i) M.i.push_back(o + i); }
    // things: leaves of doors that fit their opening, and what stands in the rooms
    for (size_t pr = 0, np = w.protos.size(); pr < np; pr++) { auto& P = w.protos[pr]; auto& I = w.inst[pr]; if (P.tree || P.foliage || P.vehicle || I.empty()) continue; const Mesh& g = P.lod[0]; for (size_t e = 0; e < I.size();) { const Inst in0 = I[e]; bool take = false; const auto f = near.find({int(std::floor(in0.p.x / C)), int(std::floor(in0.p.y / C))});
            if (f != near.end()) for (int k : f->second) for (auto& c : cut[size_t(k)]) { if (take || !holds(c, in0.p + vec3{0, 0, .02f}, c.gate >= 0 ? .75f : 0)) continue; const Gate* G = c.gate >= 0 ? &gPlans[size_t(k)].gate[size_t(c.gate)] : nullptr; if (G && (G->kind != 'd' || !G->leaves)) continue; bool all = true; vec3 lo{1e9f, 1e9f, 1e9f}, hi = -lo; for (auto& v : g.v) { const vec3 q = instXf(in0, v); if (G) { const vec3 l = G->from(q); lo = vmin(lo, l); hi = vmax(hi, l); } else if (!holds(c, q, .03f)) { all = false; break; } }
                if (G) all = std::min(-lo.x, hi.x) > 0 && lo.x > -G->w / 2 - .10f && hi.x < G->w / 2 + .10f && lo.z > -.15f && hi.z < G->h + .10f && lo.y > G->d0 - .8f && hi.y < G->d1 + .1f && hi.x - lo.x > .5f && hi.z - lo.z > 1.6f; if (!all) continue; take = true;
                for (size_t t = 0; t + 2 < g.i.size(); t += 3) { Vtx v[3]; vec3 m{0, 0, 0}; for (int j = 0; j < 3; j++) { v[j] = g.v[g.i[t + size_t(j)]]; const vec3 n = instN(in0, v[j]); v[j].p = instXf(in0, v[j]); v[j].n = packN(n); if (v[j].ex[1] == 255) { for (int q = 0; q < 3; q++) v[j].c[q] = uint8_t(v[j].c[q] * in0.c[q] / 255); v[j].ex[1] = 0; } if (G) m += G->from(v[j].p) * (1 / 3.f); }
                    bool own = true; /* a bar that runs across both leaves or up past them stays with the frame; one over their joint ends at their head */ if (G) { vec3 a{1e9f, 1e9f, 1e9f}, z = -a; for (auto& q : v) { const vec3 l = G->from(q.p); a = vmin(a, l); z = vmax(z, l); } own = z.z < G->leafH + .06f && a.x > -G->lw / 2 - .06f && z.x < G->lw / 2 + .06f && (G->leaves < 2 || a.x > -.06f || z.x < .06f); if (!own && G->leaves > 1 && a.x > -.05f && z.x < .05f && m.z < G->leafH + 1.2f) for (auto& q : v) q.p.z = std::max(q.p.z, G->at.z + G->leafH); }
                    if (!G) addTri(plug[size_t(k)], v[0], v[1], v[2]); else if (own && m.z < G->leafH && std::fabs(m.x) < G->lw / 2) addTri(leaf[size_t(k)][size_t(c.gate) * 2 + (G->leaves > 1 && m.x > 0)], v[0], v[1], v[2]); else addTri(rest[size_t(k)][0], v[0], v[1], v[2]); } if (G && in0.ex[0] == 255) pane[{size_t(k), size_t(c.gate) * 2 + (G->leaves > 1 && G->from(in0.p).x > 0)}] = in0; }
            if (take) { I.erase(I.begin() + long(e)); gone++; } else e++; } }
    size_t leaves = 0; for (size_t k = 0; k < gPlans.size(); k++) { auto& p = gPlans[k]; p.plug = madeProto(w, "in_" + p.name + "_plug", plug[k], true, (p.all.lo + p.all.hi) * .5f, 0); p.dark = madeProto(w, "in_" + p.name + "_dark", dark[k], true, (p.all.lo + p.all.hi) * .5f, 0); madeProto(w, "in_" + p.name + "_frame", rest[k][0], true, (p.all.lo + p.all.hi) * .5f, 0);
        for (size_t g = 0; g < p.gate.size(); g++) for (int s = 0; s < 2; s++) { auto& G = p.gate[g]; const float side = s || G.leaves == 1 ? 1.f : -1.f; const int id = madeProto(w, "in_" + p.name + "_leaf" + std::to_string(g) + char('a' + s), leaf[k][g * 2 + size_t(s)], true, G.to(side * G.lw / 2, G.in, 0), G.yaw); if (id >= 0) { p.leaf.push_back({int(g), id}), leaves++; if (auto q = pane.find({k, g * 2 + size_t(s)}); q != pane.end()) { Inst& i = w.inst[size_t(id)][0]; memcpy(i.ex, q->second.ex, sizeof i.ex); i.seed = q->second.seed; i.hw = q->second.hw; i.hh = q->second.hh; } } } }
    fprintf(stderr, "interiors: %zu plans, %zu pieces of the shells taken out, %zu door leaves, %.2fs\n", gPlans.size(), gone, leaves, nowSeconds() - t0);
}
// ---- who is where ------------------------------------------------------------------------------------------------------------------------------------------------------
bool within(vec3 p, Box* all) { for (auto& q : gPlans) if (roomAt(q, p) != OUT) { if (all) *all = q.all; return true; } return false; }
static bool here(size_t k) { auto& s = *gSites[k]; return s.st == Site::HERE && (!gGpu || s.gpu); }
int hollow(vec3 p) { for (size_t k = 0; k < gPlans.size(); k++) if (roomAt(gPlans[k], p) != OUT) return here(k) ? 1 : -1; return 0; }
const Bvh* solid() { return gSolid; }
void hold(float d) { gHold = d; }
bool heard(vec3 ear, vec3& at, float& open) { for (size_t k = 0; k < gPlans.size(); k++) if (roomAt(gPlans[k], ear) != OUT) { float best = 1e9f; for (size_t g = 0; g < gPlans[k].gate.size(); g++) { auto& G = gPlans[k].gate[g]; if (G.kind != 'd') continue; const vec3 m = G.to(0, 0, G.h * .4f); const float d = length(m - ear) * (1.2f - gSites[k]->door[g]); if (d < best) best = d, at = m, open = gSites[k]->door[g]; } return true; } return false; }
static void solidOf(Pack& pk, Bvh& col) { std::vector<uint32_t> id(pk.colM.begin(), pk.colM.end()); col.build(std::move(pk.colV), id, 4); std::vector<vec3>().swap(pk.colV); std::vector<uint32_t>().swap(pk.colM); }
static void drop(Site& s) { if (s.hand.joinable()) s.hand.join(); if (gSolid == &s.col) gSolid = nullptr; for (auto* d : {&s.things}) { if (d->vao) glDeleteVertexArrays(1, &d->vao); if (d->vbo) glDeleteBuffers(1, &d->vbo); if (d->ibo) glDeleteBuffers(1, &d->ibo); } for (auto& d : s.part) { if (d.vao) glDeleteVertexArrays(1, &d.vao); if (d.vbo) glDeleteBuffers(1, &d.vbo); if (d.ibo) glDeleteBuffers(1, &d.ibo); }
    for (GLuint* t : {&s.env, &s.putL, &s.vol[0], &s.vol[1], &s.vol[2]}) if (*t) glDeleteTextures(1, t), *t = 0; if (s.dyn) glDeleteBuffers(1, &s.dyn), s.dyn = 0; s.part.clear(); s.things = {}; s.base.clear(); s.first.clear(); s.gpu = s.lit = false; s.upPart = s.upAt = 0; s.bytes = 0; s.pk = Pack(); s.col = Bvh(); s.un = Unpack(); s.told = 0; s.st = Site::NONE; }
static void ask(size_t k) {
    auto& s = *gSites[k]; if (s.st != Site::NONE || s.bad) return;
#ifdef __EMSCRIPTEN__
    s.st = Site::ASKED; EM_ASM({ if (Module.needInside) Module.needInside(UTF8ToString($0)); }, gPlans[k].name.c_str());      // the page fetches inside/NAME.pak and hands it to on_inside
#else
    s.st = Site::READING; const std::string f = assetPath("assets/inside/" + gPlans[k].name + ".pak"); s.told = 0; s.hand = std::thread([&s, f] { if (!readFile(f, s.un.d)) s.un.bad = true; while (!s.un.bad && s.un.step()) {} if (!s.un.bad) { s.pk = std::move(s.un.p); s.un = Unpack(); solidOf(s.pk, s.col); s.told = 1; } else s.told = -1; });
#endif
}
static void progress(size_t k, bool wait) {
    auto& s = *gSites[k]; if (s.st != Site::READING) return;
#ifdef __EMSCRIPTEN__
    const double t0 = nowSeconds(); bool more = true; while (more && (wait || (nowSeconds() - t0 < .003 && (!gGpu || s.un.parts() <= s.upPart)))) more = s.un.step(); if (more) return;      /* one room after the other goes to the graphics card and is let go of here */
    if (s.un.bad) s.told = -1; else { s.pk = std::move(s.un.p); s.un = Unpack(); solidOf(s.pk, s.col); s.told = 1; }
#else
    if (!wait && !s.told) return; s.hand.join();
#endif
    if (s.told > 0) s.st = Site::HERE; else { fprintf(stderr, "interior %s: the pack is missing or broken\n", gPlans[k].name.c_str()); s.bad = true; drop(s); }
}
static void policy(vec3 at, bool wait) {      // the nearest first, one at a time; given back when far. A browser keeps one, else three
#ifdef __EMSCRIPTEN__
    const size_t most = 1; const float in = 45, out = 80;
#else
    const size_t most = 3; const float in = 80, out = 140;
#endif
    std::vector<std::pair<float, size_t>> d; for (size_t k = 0; k < gPlans.size(); k++) if (const float q = dist(gPlans[k], at); q < in || gSites[k]->st != Site::NONE) d.push_back({q, k}); if (d.empty()) return; std::sort(d.begin(), d.end()); int busy = 0; for (auto& q : d) busy += gSites[q.second]->st == Site::ASKED || gSites[q.second]->st == Site::READING;
    for (size_t i = 0; i < d.size(); i++) { auto& s = *gSites[d[i].second]; if (s.st != Site::NONE && s.st != Site::ASKED && (d[i].first > out || i >= most) && int(d[i].second) != gCur) { if (s.st == Site::READING && !s.told && !wait) continue; if (s.st == Site::READING) progress(d[i].second, true); drop(s); continue; } if (i < most && d[i].first < in && s.st == Site::NONE && (!busy || wait)) { ask(d[i].second); busy++; } progress(d[i].second, wait); }
}
void follow(vec3 feet, float dt) {
    if (gPlans.empty()) return; gFeet = feet; policy(feet, false); gSolid = nullptr; float best = 6; for (size_t k = 0; k < gPlans.size(); k++) if (gSites[k]->st == Site::HERE) if (const float q = dist(gPlans[k], feet); q < best) best = q, gSolid = &gSites[k]->col;
    for (size_t k = 0; k < gPlans.size(); k++) for (size_t g = 0; g < gPlans[k].gate.size(); g++) { auto& G = gPlans[k].gate[g]; if (G.kind != 'd') continue; float& a = gSites[k]->door[g]; const vec3 l = G.from(feet); const bool near = here(k) && std::fabs(l.x) < G.w / 2 + 1.6f && l.y > -3.2f && l.y < G.d1 + 2.8f && std::fabs(l.z) < 1.5f; const float to = near ? 1.f : 0.f; a += clampf(to - a, -dt / 1.6f, dt / .75f); }
}
void settle(vec3 eye) { if (gPlans.empty()) return; gGpu = false; /* until something is drawn */ policy(eye, true); policy(eye, true); }
#ifdef __EMSCRIPTEN__
extern "C" EMSCRIPTEN_KEEPALIVE void on_inside(const char* name, const uint8_t* d, int n) { for (size_t k = 0; k < gPlans.size(); k++) if (gPlans[k].name == name && gSites[k]->st == Site::ASKED) { if (n > 0) { gSites[k]->un = Unpack(); gSites[k]->un.d.assign(d, d + n); gSites[k]->st = Site::READING; } else { gSites[k]->st = Site::NONE; gSites[k]->bad = true; } } }      // 0 bytes: it could not be had
#endif
}
// ---- drawing -----------------------------------------------------------------------------------------------------------------------------------------------------------
struct InsideArt {      // what may look into the renderer
    typedef inside::Site Site; typedef inside::Seen Seen; static Renderer::Prog prog[3][2]; static vec3 day, lamp, sunB; static float sunW[inside::SUNP], glow;
    static Renderer::Prog& use(Renderer& r, int k) { Renderer::Prog& p = prog[k & 1][r.idPass]; if (!p.id) p = r.build("inside.vert", "inside.frag", defs() + (k ? "#define THING\n" : "") + (r.idPass ? "#define MATID\n" : "")); glUseProgram(p.id); return p; }
    static Renderer::Prog& shade(Renderer& r, int k) { static Renderer::Prog p[2]; if (!p[k].id) p[k] = r.build("inside.vert", "shadow.frag", std::string("#define SHADOW\n#define KIND 0\n") + (k ? "#define THING\n" : "")); return p[k]; }
    static std::string defs() { std::string d = "#define SURFACE\n"; int n = F_FIRST;
#define X(name, k, m) d += "#define F_" #name " " + std::to_string(n++) + "\n";
        FINISHES(X)
#undef X
        return d; }
    static void layout(size_t at) { auto A = [&](GLuint k, int n, GLenum t, GLboolean norm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, norm, sizeof(inside::GVtx), (void*)(at + o)); }; A(0, 3, GL_SHORT, 0, 0); A(1, 2, GL_UNSIGNED_BYTE, 0, 6); A(2, 2, GL_SHORT, 1, 8); A(3, 2, GL_SHORT, 0, 12); A(4, 4, GL_UNSIGNED_BYTE, 1, 16); A(5, 1, GL_UNSIGNED_SHORT, 0, 20); A(6, 2, GL_UNSIGNED_BYTE, 1, 22); A(7, 1, GL_UNSIGNED_SHORT, 0, 24); A(8, 2, GL_UNSIGNED_BYTE, 1, 26); A(9, 4, GL_UNSIGNED_BYTE, 1, 28); A(10, 4, GL_UNSIGNED_BYTE, 1, 32); }
    // meshes go up in pieces of half a megabyte a picture
    static bool upload(Site& s, bool wait, float away /* metres from the eye */) {
        if (s.gpu) return true; const bool all = s.st == Site::HERE; inside::Pack& pk = all ? s.pk : s.un.p; const size_t whole = all ? pk.part.size() : s.un.parts(); size_t left = wait ? ~size_t(0) >> 1 : away < 12 ? 3u << 20 /* somebody stands before the door */ : 512u << 10; auto piece = [&](GLenum t, GLuint b, const void* d, size_t n, size_t& at) { glBindBuffer(t, b); if (!at) glBufferData(t, GLsizeiptr(n), nullptr, GL_STATIC_DRAW); while (at < n && left) { const size_t m = std::min({n - at, left, size_t(256u << 10)}); glBufferSubData(t, GLintptr(at), GLsizeiptr(m), (const char*)d + at); at += m; left -= m; } return at >= n; };
        auto one = [&](Site::Draw& D, std::vector<inside::GVtx>& v, std::vector<uint32_t>& i) { if (!D.vao) { glGenVertexArrays(1, &D.vao); glGenBuffers(1, &D.vbo); glGenBuffers(1, &D.ibo); glBindVertexArray(D.vao); glBindBuffer(GL_ARRAY_BUFFER, D.vbo); layout(0); s.upAt = 0; } glBindVertexArray(D.vao); const size_t nv = v.size() * sizeof(inside::GVtx), ni = i.size() * 4; if (s.upAt < nv) { size_t at = s.upAt; if (!piece(GL_ARRAY_BUFFER, D.vbo, v.data(), nv, at)) { s.upAt = at; return false; } s.upAt = nv; } size_t at = s.upAt - nv; if (!piece(GL_ELEMENT_ARRAY_BUFFER, D.ibo, i.data(), ni, at)) { s.upAt = nv + at; return false; } D.n = GLsizei(i.size()); s.bytes += long(nv + ni); s.upAt = 0; std::vector<inside::GVtx>().swap(v); std::vector<uint32_t>().swap(i); return true; };
        while (s.upPart < whole) { auto& p = pk.part[s.upPart]; if (s.part.size() == s.upPart) { Site::Draw d; d.room = p.room; d.at = p.org; d.unit = p.unit; d.lo = {1e9f, 1e9f, 1e9f}; d.hi = -d.lo; for (auto& v : p.v) { const vec3 q = p.org + vec3{float(v.p[0]), float(v.p[1]), float(v.p[2])} * p.unit; d.lo = vmin(d.lo, q); d.hi = vmax(d.hi, q); } s.part.push_back(d); } if (!one(s.part[s.upPart], p.v, p.i)) { glBindVertexArray(0); return false; } s.upPart++; if (!wait) { glBindVertexArray(0); return false; } }
        if (!all) return false; const size_t np = pk.part.size();
        if (s.upPart == np) { static std::vector<inside::GVtx> v; static std::vector<uint32_t> i; if (s.base.empty()) { v.clear(); i.clear(); for (auto& t : s.pk.thing) { s.base.push_back(uint32_t(v.size())); s.first.push_back(uint32_t(i.size())); v.insert(v.end(), t.v.begin(), t.v.end()); i.insert(i.end(), t.i.begin(), t.i.end()); } if (s.base.empty()) s.base.push_back(0); } if (!i.empty() && !one(s.things, v, i)) { glBindVertexArray(0); return false; } if (s.things.vao) { glBindVertexArray(s.things.vao); glGenBuffers(1, &s.dyn); for (GLuint k = 11; k < 14; k++) glEnableVertexAttribArray(k), glVertexAttribDivisor(k, 1); } for (auto& t : s.pk.thing) std::vector<inside::GVtx>().swap(t.v), std::vector<uint32_t>().swap(t.i); s.upPart++; }
        glBindVertexArray(0); s.gpu = true; s.lit = false; return true;
    }
    static vec3 unp(uint32_t c) { return unrgb9e5(c); }
    // the light of the hour, worked into everything that is not told corner by corner: reflections, things, the air
    static void relight(Renderer& r, Site& s) {
        const vec3 b = {r.F.bounce.x, r.F.bounce.y, r.F.bounce.z}; const float key[12] = {day.x, day.y, day.z, lamp.x, sunB.x, sunB.y, sunB.z, sunW[0] + sunW[1] * 2 + sunW[2] * 4, sunW[3] + sunW[4] * 2 + sunW[5] * 4, b.x, b.y, b.z}; float off = 0, big = 1e-5f; for (int k = 0; k < 7; k++) big = std::max(big, std::fabs(key[k])); for (int k = 0; k < 12; k++) off = std::max(off, std::fabs(key[k] - s.key[k]) / (k < 7 ? big : 1.f)); if (s.lit && off < .008f) return; memcpy(s.key, key, sizeof key); const bool first = !s.env; const vec3 LW{.2126f, .7152f, .0722f};
        auto mixed = [&](vec3 d, vec3 l, float sb) { const vec3 a = d * day, c = l * lamp; const float y = std::max(dot(d, LW), 1e-6f); return a + c + sunB * d * (sb / y); };
        { using namespace inside; const size_t n = s.pk.mirror.size(); std::vector<uint32_t> px(size_t(envSize()) * n); for (size_t k = 0; k < n; k++) { auto& m = s.pk.mirror[k]; float sb = 0; for (int q = 0; q < SUNP; q++) sb += m.sun[q] * sunW[q]; sb /= std::max(m.mean[0], 1e-6f); for (int i = 0; i < envSize(); i++) { const vec3 d = unp(m.day[size_t(i)]); px[k * size_t(envSize()) + size_t(i)] = rgb9e5(d * day + unp(m.lamp[size_t(i)]) * lamp + sunB * d * sb); } }
          if (first) { glGenTextures(1, &s.env); glBindTexture(GL_TEXTURE_2D_ARRAY, s.env); for (int l = 0; l < ENVL; l++) glTexImage3D(GL_TEXTURE_2D_ARRAY, l, GL_RGB9_E5, ENV >> l, ENV >> l, GLsizei(std::max<size_t>(1, n)), 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, nullptr); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, ENVL - 1); s.bytes += long(envSize() * n * 4); }
          glBindTexture(GL_TEXTURE_2D_ARRAY, s.env); for (size_t k = 0; k < n; k++) { size_t at = k * size_t(envSize()); for (int l = 0; l < ENVL; l++) { glTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, GLint(k), ENV >> l, ENV >> l, 1, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, &px[at]); at += size_t((ENV >> l) * (ENV >> l)); } } }
        { using namespace inside; const size_t n = std::max<size_t>(1, s.pk.put.size()); std::vector<uint32_t> px(n * 12, 0); for (size_t k = 0; k < s.pk.put.size(); k++) { auto& q = s.pk.put[k]; float sb = 0; for (int e = 0; e < SUNP; e++) sb += q.sun[e] / 255.f * (q.sun[e] / 255.f) * SUNK * sunW[e]; for (int e = 0; e < 12; e++) px[k * 12 + size_t(e)] = rgb9e5(mixed(unp(q.day[e]), unp(q.lamp[e]), sb)); }
          if (!s.putL) { glGenTextures(1, &s.putL); glBindTexture(GL_TEXTURE_2D, s.putL); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); } glBindTexture(GL_TEXTURE_2D, s.putL); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB9_E5, 12, GLsizei(n), 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, px.data()); }
        if (auto& g = s.pk.grid; !g.c.empty()) { std::vector<uint32_t> B(g.c.size()); std::vector<uint8_t> S(g.c.size() * 4, 0), D(g.c.size() * 4, 0); const vec3 ib{1 / std::max(b.x, .01f), 1 / std::max(b.y, .01f), 1 / std::max(b.z, .01f)}; for (size_t k = 0; k < g.c.size(); k++) { auto& c = g.c[k]; float sb = 0; for (int e = 0; e < inside::SUNP; e++) sb += c.sun[e] / 255.f * (c.sun[e] / 255.f) * inside::SUNK * sunW[e]; const vec3 d = unp(c.day), l = unp(c.lamp); const vec3 x = d * day + sunB * d * (sb / std::max(dot(d, LW), 1e-6f)), y = l * lamp; B[k] = rgb9e5((x + y) * ib); const float a = dot(x, LW), e = dot(y, LW), w = a + e > 1e-9f ? a / (a + e) : 0; S[k * 4] = 0; for (int q = 0; q < 3; q++) { S[k * 4 + 1 + size_t(q)] = 128; D[k * 4 + size_t(q)] = uint8_t(clampf(((c.dd[q] * w + c.ld[q] * (1 - w)) / 127.f * 2 + 2) / 4 * 255 + .5f, 0, 255)); } }
            const bool made = s.vol[0] != 0; const GLenum in[3] = {GL_RGBA8, GL_RGB9_E5, GL_RGBA8}, fm[3] = {GL_RGBA, GL_RGB, GL_RGBA}, ty[3] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_5_9_9_9_REV, GL_UNSIGNED_BYTE}; const void* px[3] = {S.data(), B.data(), D.data()}; for (int k = 0; k < 3; k++) { if (!made) { glGenTextures(1, &s.vol[k]); glBindTexture(GL_TEXTURE_3D, s.vol[k]); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_CLAMP_TO_EDGE); } glBindTexture(GL_TEXTURE_3D, s.vol[k]); glTexImage3D(GL_TEXTURE_3D, 0, GLint(in[k]), g.n[0], g.n[1], g.n[2], 0, fm[k], ty[k], px[k]); } }
        s.lit = true;
    }
    // the light of the moment, in the units of the picture
    static void hour(Renderer& r, const Site& s) {
        const vec3 sh = r.day.on ? r.day.shade : vec3{1, 1, 1}, e = r.sky.avgE * sh, S = r.F.sunDir.z > 0 ? r.look.sun : vec3{0, 0, 0}; const float g = r.day.on ? std::exp2(r.day.dim()) : r.look.lamps > 0 ? std::sqrt(r.look.lamps / 2.4e-4f) /* the two looks of the film burn their lamps fifty times too bright to be seen in daylight; indoors that would turn the windows black */ : 1.f, d = dot(S, vec3{.2126f, .7152f, .0722f}) * std::max(0.f, r.F.sunDir.z);
        day = e + vec3{1.02f, 1.f, .93f} * (d * .045f); /* sunlit fronts and paving outside */ const float by = mixf(1, s.pk.lampsByDay, smoothstep(1.f, 6.f, dot(e, vec3{.2126f, .7152f, .0722f}) / std::max(g, 1e-6f))); glow = g * by * 2.2f; lamp = vec3{1, 1, 1} * (g * by * .1f * 2.2f); /* the file keeps hundredths; and more than twice what the lumens say: beside a sunlit room a lamplit one would be black in any picture */ sunB = S; if (r.F.sunDir.z > 0) inside::sunMix({r.F.sunDir.x, r.F.sunDir.y, r.F.sunDir.z}, sunW); else for (float& q : sunW) q = 1.f / inside::SUNP;
    }
    // ---- what is seen through which opening
    static Seen screen(const Renderer& r, const inside::Gate& g, vec3 eye) {
        Seen o; const vec3 l = g.from(eye); const float y0 = g.kind == 'o' ? -g.d1 : std::min(0.f, g.d0), y1 = g.d1; if (std::fabs(l.x) < g.w / 2 + .3f && l.z > -.4f && l.z < g.h + .3f && l.y > y0 - .5f && l.y < y1 + .5f) return inside::ALL;
        for (float y : {y0, y1}) { vec4 p[4]; for (int k = 0; k < 4; k++) { const vec3 q = g.to((k == 1 || k == 2 ? .5f : -.5f) * (g.w + .04f), y, k > 1 ? g.h + .02f : -.02f); p[k] = r.F.curVP * vec4{q.x, q.y, q.z, 1}; } for (int k = 0; k < 4; k++) { const vec4 &a = p[k], &b = p[(k + 1) & 3]; auto put = [&](vec4 v) { const float x = clampf(v.x / v.w, -1, 1), z = clampf(v.y / v.w, -1, 1); o.x0 = std::min(o.x0, x); o.x1 = std::max(o.x1, x); o.y0 = std::min(o.y0, z); o.y1 = std::max(o.y1, z); }; const float W = .02f; if (a.w >= W) put(a); if ((a.w < W) != (b.w < W)) { const float t = (W - a.w) / (b.w - a.w); put({a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, 0, W}); } } } return o;
    }
    static float ajar(size_t k, size_t g) { return inside::gHold >= 0 ? inside::gHold : inside::gSites[k]->door[g]; }
    static void flood(const Renderer& r, const inside::Plan& p, size_t site, int room, const Seen& in, vec3 eye, std::vector<Seen>& seen, Seen& out, uint64_t on, int deep) {
        seen[size_t(room)].add(in); if (deep > 9) return; for (size_t g = 0; g < p.gate.size(); g++) { auto& G = p.gate[g]; if (G.a != room && G.b != room) continue; const int to = G.a == room ? G.b : G.a; if (to == room || (to != inside::OUT && (on >> (to & 63) & 1))) continue; if (G.kind == 'd' && to != inside::OUT && ajar(site, g) < .02f) continue; /* a shut door is itself a part of the world outside */ const Seen s = screen(r, G, eye).cut(in); if (!s.any()) continue; if (to == inside::OUT) out.add(s); else if (const Seen& o = seen[size_t(to)]; o.any() && o.x0 <= s.x0 && o.y0 <= s.y0 && o.x1 >= s.x1 && o.y1 >= s.y1) continue; /* known already */ else flood(r, p, site, to, s, eye, seen, out, on | uint64_t(1) << (to & 63), deep + 1); }
    }
    static void begin(Renderer& r, const Camera& c, vec4 pl[6]) {
        using namespace inside; if (!gGpu && !gPlans.empty() && !r.idPass) { use(r, 0); use(r, 1); shade(r, 0); shade(r, 1); } /* compiled in the first picture, not before the first door */ gGpu = true; gShow.clear(); const int was = gCur; gCur = -1; gCurRoom = OUT; r.F.in0 = r.F.in1 = {0, 0, 0, 0}; if (gPlans.empty()) return; const bool still = r.accum >= 0 || r.still; if (still) settle(c.p); else if (gFeet.z < -1e8f || length(gFeet - c.p) > 30) policy(c.p, false); gEye = c.p;
        for (size_t k = 0; k < gPlans.size(); k++) {
            auto& s = *gSites[k]; auto& p = gPlans[k]; if (gHold < 0 && still) for (size_t g = 0; g < p.gate.size(); g++) if (p.gate[g].kind == 'd') { const vec3 l = p.gate[g].from(c.p); s.door[g] = std::fabs(l.x) < p.gate[g].w / 2 + 1.6f && l.y > -3.2f && l.y < p.gate[g].d1 + 2.8f ? 1.f : 0.f; }
            
#ifdef __EMSCRIPTEN__
            if (s.st == Site::READING) upload(s, false, dist(p, c.p));
#endif
            const bool ready = s.st == Site::HERE && upload(s, still, dist(p, c.p)) && dist(p, c.p) < 60; if (p.plug >= 0 && size_t(p.plug) < r.live.size() && bool(r.live[size_t(p.plug)]) == ready) { r.live[size_t(p.plug)] = !ready; for (auto& m : r.sm) m.ok = false; } if (p.dark >= 0 && size_t(p.dark) < r.live.size()) r.live[size_t(p.dark)] = !ready || roomAt(p, c.p) == OUT;
            for (auto& l : p.leaf) { auto& G = p.gate[size_t(l[0])]; Inst& i = r.world->inst[size_t(l[1])][0]; const float a = ajar(k, size_t(l[0])), e = a * a * (3 - 2 * a), side = G.from(i.p).x > 0 ? -1.f : 1.f; i.yaw = G.yaw + side * e * G.swing * PI / 180; }
            if (!ready) continue; Seen out; Show sh; sh.site = int(k); sh.room.resize(p.room.size()); bool sill = false; const int room = roomAt(p, c.p, &sill);
            if (room != OUT) { gCur = int(k); gCurRoom = room; flood(r, p, k, room, ALL, c.p, sh.room, out, uint64_t(1) << (room & 63), 0); if (sill) out = ALL; narrow(r, out, pl); const float m = 1.2f; r.F.in0 = {p.all.lo.x - m, p.all.lo.y - m, p.all.lo.z - m, 1}; r.F.in1 = {p.all.hi.x + m, p.all.hi.y + m, p.all.hi.z + m, 0}; }
            else { bool any = false; for (size_t g = 0; g < p.gate.size(); g++) { auto& G = p.gate[g]; if (G.a != OUT || (G.glass < (G.kind == 'w' ? .80f : .60f) && (G.kind != 'd' || ajar(k, g) < .02f)) /* clear glass (nothing dark behind it on the campus) shows the room also when it is shut */ || G.from(c.p).y > 0 || length(G.at - c.p) > 60) continue; const Seen q = screen(r, G, c.p); if (!q.any()) continue; any = true; flood(r, p, k, G.b, q, c.p, sh.room, out, uint64_t(1) << (G.b & 63), 0); } if (!any && !(r.look.sun.x > 0 && dist(p, c.p) < 2)) continue; }
            hour(r, s); relight(r, s); gShow.push_back(std::move(sh)); }
        if (gCur != was) for (auto& m : r.sm) m.ok = false;
        if (gCur >= 0 && gSites[size_t(gCur)]->vol[0]) { auto& s = *gSites[size_t(gCur)]; auto& g = s.pk.grid; for (int k = 0; k < 3; k++) std::swap(r.vol[k], s.vol[k]); swapped = true; r.F.v0a = {g.org.x, g.org.y, g.org.z, 1}; r.F.v0b = {1 / (g.cell.x * g.n[0]), 1 / (g.cell.y * g.n[1]), 1 / (g.cell.z * g.n[2]), 0}; }
    }
    static void end(Renderer& r) { using namespace inside; if (!swapped) return; swapped = false; for (int k = 0; k < 3; k++) std::swap(r.vol[k], gSites[size_t(gCur)]->vol[k]); }
    static void narrow(const Renderer& r, const Seen& s, vec4 pl[6]) { if (!s.any()) { for (int k = 0; k < 4; k++) pl[k] = {0, 0, 0, -1}; return; } const mat4& m = r.F.curVP; auto row = [&](int a) { return vec4{m.at(a, 0), m.at(a, 1), m.at(a, 2), m.at(a, 3)}; }; auto mk = [&](vec4 a, float s1, vec4 b, float s2) { return vec4{a.x * s1 + b.x * s2, a.y * s1 + b.y * s2, a.z * s1 + b.z * s2, a.w * s1 + b.w * s2}; }; const vec4 X = row(0), Y = row(1), W = row(3); pl[0] = mk(X, 1, W, -s.x0); pl[1] = mk(X, -1, W, s.x1); pl[2] = mk(Y, 1, W, -s.y0); pl[3] = mk(Y, -1, W, s.y1); }
    // the things of a room, by distance: copies go to the card in one piece
    struct Batch { int thing, lod; uint32_t first, n; }; static std::vector<Batch> list; static std::vector<inside::Item> items;
    static void gather(const Site& s, int room /* or -1: all */, const vec4* pl, vec3 eye, bool shadow) {
        using namespace inside; static std::vector<std::vector<Item>> bin; bin.assign(s.pk.thing.size() * 3, {}); for (size_t k = 0; k < s.pk.put.size(); k++) { auto& q = s.pk.put[k]; if (room >= 0 && q.room != room) continue; auto& t = s.pk.thing[size_t(q.thing)]; const float R = t.R * q.scale; const vec3 lo = q.p - vec3{R, R, R}, hi = q.p + vec3{R, R, R}; if (!seen(pl, lo, hi)) continue; const float d = length(q.p - eye) - std::min(R, 1.f); int l = 0; if (shadow) l = t.nlod - 1; else { while (l < t.nlod - 1 && d > t.reach[l]) l++; if (d > t.reach[2]) continue; } Item i{q.p, q.yaw, q.scale, float(k), {q.c[0], q.c[1], q.c[2], uint8_t(clampf(t.R * 50, 1, 255))}}; bin[size_t(q.thing) * 3 + size_t(l)].push_back(i); }
        list.clear(); items.clear(); for (size_t k = 0; k < bin.size(); k++) if (!bin[k].empty()) { list.push_back({int(k / 3), int(k % 3), uint32_t(items.size()), uint32_t(bin[k].size())}); items.insert(items.end(), bin[k].begin(), bin[k].end()); }
    }
    static void things(Renderer& r, const Site& s, Renderer::Prog& p, bool shadow) {
        using namespace inside; if (list.empty() || !s.things.vao) return; glBindVertexArray(s.things.vao); glBindBuffer(GL_ARRAY_BUFFER, s.dyn); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(items.size() * sizeof(Item)), items.data(), GL_STREAM_DRAW); glUniform3f(p.u("uAt"), 0, 0, 0); int last = -1;
        for (auto& b : list) { auto& t = s.pk.thing[size_t(b.thing)]; if (b.thing != last) { last = b.thing; glUniform1f(p.u("uUnit"), t.unit); glBindBuffer(GL_ARRAY_BUFFER, s.things.vbo); layout(size_t(s.base[size_t(b.thing)]) * sizeof(GVtx)); } glBindBuffer(GL_ARRAY_BUFFER, s.dyn); const size_t o = size_t(b.first) * sizeof(Item); glVertexAttribPointer(11, 4, GL_FLOAT, 0, sizeof(Item), (void*)o); glVertexAttribPointer(12, 2, GL_FLOAT, 0, sizeof(Item), (void*)(o + 16)); glVertexAttribPointer(13, 4, GL_UNSIGNED_BYTE, 1, sizeof(Item), (void*)(o + 24)); const GLsizei n = GLsizei(t.count[b.lod]); if (!n) continue; glDrawElementsInstanced(GL_TRIANGLES, n, GL_UNSIGNED_INT, (void*)(size_t(s.first[size_t(b.thing)] + t.first[b.lod]) * 4), GLsizei(b.n)); if (!shadow) { gMeter.draws++; gMeter.tris += long(n / 3) * b.n; r.stats[0] += int(n / 3 * GLsizei(b.n)); r.stats[1]++; } } (void)r;
    }
    static void cast(Renderer& r, const mat4& m, int map) {
        using namespace inside; if (map > 2 || r.F.sunDir.z <= 0) return; vec4 pl[6]; bool on = false; GLint was = 0; for (auto& sh : gShow) { auto& s = *gSites[size_t(sh.site)]; if (!s.gpu) continue; if (!on) { on = true; frustum(m, pl); glGetIntegerv(GL_CURRENT_PROGRAM, &was); } Renderer::Prog* ps[2] = {&shade(r, 0), &shade(r, 1)}; glDisable(GL_CULL_FACE); glUseProgram(ps[0]->id); glUniformMatrix4fv(ps[0]->u("uLVP"), 1, 0, m.m); for (auto& d : s.part) if (d.n && inside::OUT < d.room && ::seen(pl, d.lo, d.hi, 4)) { glUniform3f(ps[0]->u("uAt"), d.at.x, d.at.y, d.at.z); glUniform1f(ps[0]->u("uUnit"), d.unit); glBindVertexArray(d.vao); glDrawElements(GL_TRIANGLES, d.n, GL_UNSIGNED_INT, nullptr); }
            if (map < 2 && s.things.vao) { gather(s, -1, pl, gEye, true); glUseProgram(ps[1]->id); glUniformMatrix4fv(ps[1]->u("uLVP"), 1, 0, m.m); things(r, s, *ps[1], true); } } if (on) { glUseProgram(GLuint(was)); glBindVertexArray(0); }
    }
    static void draw(Renderer& r, const Camera& c) {
        using namespace inside; if (gShow.empty()) return; glDisable(GL_CULL_FACE); glEnable(GL_SCISSOR_TEST);
        for (auto& sh : gShow) { auto& s = *gSites[size_t(sh.site)]; hour(r, s); std::vector<vec4> pl(sh.room.size() * 6); for (size_t k = 0; k < sh.room.size(); k++) { frustum(r.F.curVP, &pl[k * 6]); narrow(r, sh.room[k], &pl[k * 6]); }
            for (int k = 0; k < 2; k++) { if (k && s.pk.put.empty()) break; auto& p = use(r, k); r.bind(0, GL_TEXTURE_2D_ARRAY, r.texAlb, p, "uAlb"); r.bind(1, GL_TEXTURE_2D_ARRAY, r.texNrm, p, "uNrm"); r.bind(2, GL_TEXTURE_2D_ARRAY, s.env, p, "uEnv"); glUniform3f(p.u("uDay"), day.x, day.y, day.z); glUniform3f(p.u("uLamp"), lamp.x, lamp.y, lamp.z); glUniform3f(p.u("uSunB"), sunB.x * SUNK, sunB.y * SUNK, sunB.z * SUNK); glUniform4f(p.u("uSunW0"), sunW[0], sunW[1], sunW[2], sunW[3]); glUniform2f(p.u("uSunW1"), sunW[4], sunW[5]); glUniform4f(p.u("uGlow"), glow, 0, 0, 0);
                auto mirror = [&](int room) { const size_t m = std::min(size_t(room), s.pk.mirror.size() - 1); auto& q = s.pk.mirror[m]; glUniform4f(p.u("uEnvLo"), q.box.lo.x, q.box.lo.y, q.box.lo.z, 0); glUniform4f(p.u("uEnvHi"), q.box.hi.x, q.box.hi.y, q.box.hi.z, 0); glUniform4f(p.u("uEnvAt"), q.at.x, q.at.y, q.at.z, float(m)); };
                if (!k) { for (auto& d : s.part) { const Seen& q = sh.room[size_t(d.room)]; if (!q.any() || !d.n || !::seen(&pl[size_t(d.room) * 6], d.lo, d.hi)) continue; const int x0 = int((q.x0 * .5f + .5f) * r.rw) - 2, y0 = int((q.y0 * .5f + .5f) * r.rh) - 2, x1 = int((q.x1 * .5f + .5f) * r.rw) + 3, y1 = int((q.y1 * .5f + .5f) * r.rh) + 3; glScissor(std::max(0, x0), std::max(0, y0), std::max(1, x1 - std::max(0, x0)), std::max(1, y1 - std::max(0, y0))); mirror(d.room); glUniform3f(p.u("uAt"), d.at.x, d.at.y, d.at.z); glUniform1f(p.u("uUnit"), d.unit); glBindVertexArray(d.vao); glDrawElements(GL_TRIANGLES, d.n, GL_UNSIGNED_INT, nullptr); gMeter.draws++; gMeter.tris += d.n / 3; r.stats[0] += d.n / 3; r.stats[1]++; } }
                else { glScissor(0, 0, r.rw, r.rh); r.bind(3, GL_TEXTURE_2D, s.putL, p, "uPutL"); for (size_t q = 0; q < sh.room.size(); q++) if (sh.room[q].any()) { gather(s, int(q), &pl[q * 6], c.p, false); if (list.empty()) continue; mirror(int(q)); things(r, s, p, false); } } } }
        glDisable(GL_SCISSOR_TEST); glEnable(GL_CULL_FACE); glBindVertexArray(0);
    }
};
Renderer::Prog InsideArt::prog[3][2]; vec3 InsideArt::day, InsideArt::lamp, InsideArt::sunB; float InsideArt::sunW[inside::SUNP], InsideArt::glow; std::vector<InsideArt::Batch> InsideArt::list; std::vector<inside::Item> InsideArt::items;
namespace inside {
void begin(Renderer& r, const Camera& c, vec4 pl[6]) { InsideArt::begin(r, c, pl); } void end(Renderer& r) { InsideArt::end(r); } void cast(Renderer& r, const mat4& m, int map) { InsideArt::cast(r, m, map); } void draw(Renderer& r, const Camera& c) { InsideArt::draw(r, c); }
// a plan and a pack that were just made, for the preview
void adopt(const Plan& p, Pack&& k) { gPlans.assign(1, p); gSites.clear(); gSites.push_back(std::make_unique<Site>()); auto& s = *gSites[0]; s.door.assign(p.gate.size(), 0); s.pk = std::move(k); solidOf(s.pk, s.col); s.st = Site::HERE; }
}
