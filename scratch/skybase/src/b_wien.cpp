// Wien Hall and Faculty House (one number in the survey).
#include "campus.h"
void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise);
namespace {
const float D = 48.4f;                                          // level of Revson Plaza
const Tint CONC{202, 204, 208}, KERB{182, 170, 166}, FIN{140, 142, 147}, CASA{211, 211, 225}, SIPA{134, 134, 129}, SASHB{26, 30, 34};
inline float sq(float x) { return x * x; }
Row Rv(Mat m, Tint t, const char* win = nullptr, float ww = 0, float wh = 0, float sill = 0, const char* trim = nullptr, bool arch = false, float rev = .30f) { Row r{}; r.h = 1; r.wall = m; r.wt = t; r.win = win; r.ww = ww; r.wh = wh; r.sill = sill; r.trim = trim; r.tt = t; r.arch = arch; r.reveal = rev; return r; }
void bx(World& w, vec3 a, vec3 b, Mat m, Tint t = {}, int skip = 0) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box(a, b, m, skip); w.st.tint = {}; }
Building* take(World& w, int bin) { Building* b = w.byBin(bin); if (b) b->hero = true; else fprintf(stderr, "revson: missing BIN %d\n", bin); return b; }
void own(World& w, const char* n, const std::function<void(MeshBuilder&, int)>& f, int nlod, float d0, float d1, float radius, bool collide = true) {
    Proto p; p.name = n; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = 1e9f; p.radius = radius; p.collide = collide; for (int l = 0; l < nlod; l++) { MeshBuilder m; m.tint = {}; f(m, l); p.lod[l].v = m.v; p.lod[l].i = m.i; } w.addProto(std::move(p));
}
// ---- Wien Hall and Faculty House: red-brown brick, pale string courses and single sashes ----------------------------------------------------
void wienHall(World& w) {
    Building* b = take(w, 1083610); if (!b) return; const Tint LS{232, 222, 204}, BK{226, 206, 204};
    dress(w, *b, [&](const WallFace& f, FacadeSpec& S) { float E = f.z1; S.seedBase = 61; S.sash = {206, 206, 198}; S.ct = LS; S.bay = 3.05f; S.margin = .9f; if (f.f.len < 2.2f || E - f.z0 < 4) { S.rows = levels(f.z0, {{E, Rv(M_BRICK_HALL, BK)}}); return true; } float base = std::max(f.z0, 41.f), top = E - 1.0f; std::vector<std::pair<float, Row>> lv; Row bs = Rv(M_LIMESTONE, LS, "win_dh", 1.1f, 1.9f, 1.3f, nullptr); int n = std::max(1, int((top - base) / 3.1f + .5f)); float h = (top - base) / n; for (int k = 0; k < n; k++) { Row q = k == 0 && f.z0 < 43 ? bs : Rv(M_BRICK_HALL, BK, "win_dh", 1.1f, 1.75f, .85f, "tr_lintelkey"); q.tt = LS; lv.push_back({base + (k + 1) * h, q}); } lv.push_back({E, Rv(M_BRICK_HALL, BK)}); S.rows = levels(f.z0, lv); return true; }, M_BRICK_HALL, BK, M_ROOFTAR, W0);
    for (auto& rp : roofPaths(wallFaces(*b), 6)) if (rp.second > 54) { cornice(w, rp.first, rp.second, .5f, .42f, M_LIMESTONE, LS, 0); band(w, rp.first, rp.second - 4.3f, .28f, .10f, M_LIMESTONE, LS); if (rp.second > 70) { band(w, rp.first, 53.6f, .3f, .1f, M_LIMESTONE, LS); band(w, rp.first, 63.0f, .22f, .08f, M_LIMESTONE, LS); } }
}
}  // namespace
static Own reg({1083610}, wienHall);
