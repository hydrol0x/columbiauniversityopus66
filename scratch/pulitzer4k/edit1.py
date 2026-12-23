import re
p='src/b_pulitzer.cpp'; s=open(p).read()
def sub1(a,b,n=1):
    global s
    c=s.count(a)
    assert c>=1,(c,a[:90]); s=s.replace(a,b,n)
sub1('#include "campus.h"\nnamespace {','#include "ashlar.h"\nnamespace {\nusing ashlar::Hole; using ashlar::Course; using ashlar::Cut; using ashlar::Skin;')
# prototypes: glass coats, untinted frames
sub1('bool shadow = false, bool collide = false) {\n    Proto p;','bool shadow = false, bool collide = false, bool dyed = true) {      // dyed: the tint given to put() colours the frame too. Glass painted {k, 0, 0} with k < 20 asks for coat k of shadeGlass: 14 a drawn blind in the colour given to put(), 17 a dark room\n    Proto p;')
sub1('v.ex[1] = v.mat == M_GLASS ? 0 : 255;','v.ex[1] = v.mat == M_GLASS || !dyed ? 0 : 255; v.ex[3] = v.mat == M_GLASS && v.c[0] < 20 ? v.c[0] : 0;')
# base coursing
a=s.index('struct Hole { float x, hw, z0, z1; };'); b=s.index('const float WREV = .56f')
new=r'''
const Cut VJ{.046f, .012f, .036f, .040f}, FINE{.006f, .005f, .012f, 0};      // the deep bevels of the channelled base; the close joints of the smooth stone
const Skin CREAM{{250, 240, 228}, M_LIMESTONE, .075f, .022f}, PINK{{240, 226, 214}, M_LIMESTONE, .15f, .045f};
std::vector<float> bond(const std::vector<Hole>& op, float len, int k) {      // upright joints of course k: one stone over and one under each window with a pair between them; three equal stones, then a half, two and a half, between the jambs
    std::vector<float> e{0}, v; if (k == 2) return ashlar::every(0, len, 1.11f, .3f); if (k > 12) return ashlar::every(-1.1f, len, 1.11f, k == 14 ? .55f : .05f); const float o = k == 3 ? .20f : k == 11 ? .16f : 0; for (auto& h : op) { e.push_back(h.x - h.hw - o); e.push_back(h.x + h.hw + o); } e.push_back(len);
    for (size_t q = 0; q + 1 < e.size(); q += 2) { float a = e[q], c = e[q + 1], W = c - a; int n = std::max(1, int(W / (o > 0 ? 1.30f : .97f) + .5f)); if (o > 0) { v.push_back(a); for (int j = 1; j < n; j++) v.push_back(a + W * j / n); v.push_back(c); } else if (k & 1) for (int j = 0; j < n; j++) v.push_back(a + W * (j + .5f) / n); else for (int j = 1; j < n; j++) v.push_back(a + W * j / n); }
    return v;
}
void plinth(World& w, const Face& f, const std::vector<Hole>& op, float e0, float e1, int seed) {      // two smooth courses under a rounded edge, standing out by .05; e0, e1: how far the ends pass the corners
    const float P = .05f, L = f.len + e0 + e1; Face g = sub(f, -e0, f.len + e1, -P, 0); std::vector<Hole> h = op; for (auto& o : h) { o.x += e0; o.z0 = 39.5f; o.z1 = 41.8f; } Skin s = CREAM; s.seed = seed; s.vary = .11f; s.warm = .04f; s.t = {244, 230, 212};
    ashlar::wall(w, g, {{39.6f, 41.22f, ashlar::every(0, L, 1.45f, .6f)}, {41.22f, 41.70f, ashlar::every(0, L, 1.9f, .4f)}}, h, 0, FINE, s, ashlar::RUN, ashlar::RUN);
    MeshBuilder& b = w.st; b.frame({g.o.x, g.o.y, 0}, g.yaw); b.tint = CREAM.t; float x = 0; h.push_back({L + 1, 1, 0, 0}); for (auto& o : h) { float c = std::min(L, o.x - o.hw); if (c > x + .02f) { const vec2 r[5] = {{0, 41.70f}, {.004f, 41.725f}, {.014f, 41.744f}, {.030f, 41.753f}, {P + .04f, 41.755f}}; for (int k = 0; k < 4; k++) b.quad({x, r[k].x, r[k].y}, {c, r[k].x, r[k].y}, {c, r[k + 1].x, r[k + 1].y}, {x, r[k + 1].x, r[k + 1].y}, LIM); } x = o.x + o.hw; } b.tint = {}; b.frame({0, 0, 0});
}
void smoothBand(World& w, const Face& f, float a, float c, bool crease, int seed) {      // the smooth course over the lintels, with a fine moulding along its upper edge on the flanks
    Skin s = CREAM; s.seed = seed; Face g = sub(f, a, c, -.012f, 0); ashlar::wall(w, g, {{45.835f, 46.37f, ashlar::every(0, c - a, 2.3f, .45f), false, false}}, {}, 0, FINE, s, ashlar::RUN, ashlar::RUN);
    MeshBuilder& b = w.st; b.frame({g.o.x, g.o.y, 0}, g.yaw); const float L = c - a; b.tint = {96, 88, 78}; b.quad({0, .05f, 45.835f}, {L, .05f, 45.835f}, {L, 0, 45.835f}, {0, 0, 45.835f}, LIM); b.tint = CREAM.t; b.quad({0, 0, 46.37f}, {L, 0, 46.37f}, {L, .06f, 46.37f}, {0, .06f, 46.37f}, LIM);
    if (crease) { const vec2 r[6] = {{0, 46.255f}, {-.006f, 46.262f}, {-.006f, 46.280f}, {-.018f, 46.305f}, {-.020f, 46.345f}, {0, 46.352f}}; for (int k = 0; k < 5; k++) { b.tint = k == 0 ? Tint{190, 178, 162} : CREAM.t; b.quad({0, r[k].x, r[k].y}, {L, r[k].x, r[k].y}, {L, r[k + 1].x, r[k + 1].y}, {0, r[k + 1].x, r[k + 1].y}, LIM); } } b.tint = {}; b.frame({0, 0, 0});
}
// channelled stone from the plinth to the string, courses k0 to 15; skip: left out at the far end below the smooth band; own: upright joints of a course where the bond by windows does not serve
void channelled(World& w, const Face& f, const std::vector<Hole>& op, float rev, int seed, float skip, int k0, ashlar::End e0, ashlar::End e1, const std::function<std::vector<float>(int)>& own = nullptr) {
    Skin s = CREAM; s.seed = seed; std::vector<Course> lo, hi; for (int k = std::max(k0, 2); k < 16; k++) if (k != 12) { Course c{JB[k], JB[k + 1], own ? own(k) : bond(op, f.len - (k < 12 ? skip : 0), k)}; (k < 12 ? lo : hi).push_back(c); }
    if (!lo.empty()) { Face g = f; g.len = f.len - skip; ashlar::wall(w, g, lo, op, rev, VJ, s, e0, skip > 0 ? ashlar::CORNER : e1); } ashlar::wall(w, f, hi, {}, 0, VJ, s, e0, e1);
}
// smooth ashlar round the other three sides: beds at the given heights, stones 1.1 to 1.9 m long that break joint
void smoothStone(World& w, const Face& f, const std::vector<float>& bed, const std::vector<Hole>& op, float rev, int seed, float lmin = 1.10f) {
    Skin s = PINK; s.seed = seed; s.top = bed.back() + .15f; s.jy = .0012f; std::vector<Course> c; for (size_t k = 0; k + 1 < bed.size(); k++) { Course q{bed[k], bed[k + 1], {}}; float x = -lmin * hashf(seed, int(k)); for (int j = 0; x < f.len; j++) { x += lmin * (1 + .72f * hashf(seed * 57 + int(k), j)); bool ok = true; for (auto& o : op) if (std::fabs(x - o.x) < o.hw + .22f) { float e = x < o.x ? o.x - o.hw : o.x + o.hw; if (std::fabs(o.z1 - q.z0) < .03f || std::fabs(o.z0 - q.z1) < .03f) x = e + (x < o.x ? -.2f : .2f); else if (o.z0 < q.z0 + .1f && o.z1 > q.z1 - .1f) ok = false; } if (ok && (q.x.empty() || x > q.x.back() + .3f)) q.x.push_back(x); } c.push_back(q); }
    ashlar::wall(w, f, c, op, rev, FINE, s, ashlar::RUN, ashlar::RUN);
}
'''
s=s[:a]+new.strip('\n')+'\n'+s[b:]
sub1('const float JZ[15] = {39.6f, 41.755f, 42.08f, 42.57f, 42.90f, 43.385f, 43.71f, 44.20f, 44.525f, 45.01f, 45.34f, ZBELT, 46.65f, 47.16f, 47.46f};      // bed joints of the channelled base: deep and shallow courses in turn',
 'const float JB[17] = {39.6f, 41.22f, 41.755f, 42.08f, 42.57f, 42.90f, 43.385f, 43.71f, 44.20f, 44.525f, 45.01f, 45.34f, ZBELT, 46.37f, 46.65f, 47.16f, 47.46f};      // beds of the channelled base, read off the straightened film at 1880 and 1898 s: plinth of two courses, deep and shallow courses in turn, smooth band, three more')
sub1('const float WREV = .56f, WZ = (JZ[3] + JZ[10]) / 2, WH = (JZ[10] - JZ[3]) / 2 + .017f;','const float WREV = .50f, WZ = (JB[4] + JB[11]) / 2, WH = (JB[11] - JB[4]) / 2;')
sub1('/* */','') if '/* */' in s else None
open(p,'w').write(s)
