p='src/area_lowplaza.cpp'; s=open(p).read()
a=s.index("const float CH = .98f"); b=s.index("    m.tint = {}; m.frame({0, 0, 0}); vec2 q0 = a - d * e0",a)
new='''const float TOP = 47.80f;                                                 // stone courses (second 260): joints at 44.96 and under the string at 45.86, plinth of the parapet from 46.50
void tag(MeshBuilder& b, size_t v0, float ch = .90f, float zj = 44.96f) { float ph = zj / ch - std::floor(zj / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(ch * 100); b.v[i].ex[1] = uint8_t(ph * 255); } }
struct Gap { float x, w; };                                               // a balustrade panel or a window: centre along the wall, width
// squat baluster of the plaza walls: a dome, a waist, a pear (seconds 204 and 260)
int balusterProto(World& w) {
    if (int k = w.proto("plaza_baluster"); k >= 0) return k; Proto P; P.name = "plaza_baluster"; P.nlod = 2; P.dist[0] = 22; P.dist[1] = 220; P.radius = .5f; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {}; m.box({-.135f, -.135f, 0}, {.135f, .135f, .05f}, M_GRANITE_PALE, 16); m.box({-.125f, -.125f, .755f}, {.125f, .125f, .82f}, M_GRANITE_PALE, 32);
        m.lathe({{.10f, .05f}, {.125f, .08f}, {.135f, .13f}, {.125f, .19f}, {.095f, .24f}, {.065f, .27f}, {.060f, .30f}, {.085f, .32f}, {.085f, .345f}, {.070f, .36f}, {.110f, .40f}, {.145f, .46f}, {.150f, .51f}, {.135f, .57f}, {.10f, .63f}, {.07f, .68f}, {.060f, .715f}, {.085f, .73f}, {.085f, .757f}}, l ? 8 : 16, {0, 0, 0}, M_GRANITE_PALE); for (auto& v : m.v) v.ex[0] = 40; P.lod[l].v = m.v; P.lod[l].i = m.i; }
    return w.addProto(std::move(P));
}
// wall from a to b, its face to the right of that direction, .75 m thick behind it; win: openings of the cellar windows
void run(World& w, vec2 a, vec2 b, float zf, float e0, float e1, std::vector<Gap> gaps, std::vector<Gap> win = {}) {
    auto& m = w.st; float L = length(b - a); m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); const float T = .75f, X0 = -e0, X1 = L + e1, W0 = 44.20f, W1 = 45.84f; m.tint = WT; size_t v0 = m.v.size(); const Mat G = M_GRANITE_PALE; const std::vector<vec2> line{{X0, 0}, {X1, 0}};
    auto by = [](Gap p, Gap q) { return p.x < q.x; }; std::sort(gaps.begin(), gaps.end(), by); std::sort(win.begin(), win.end(), by);
    { float x = X0; for (size_t k = 0; k <= win.size(); k++) { float x1 = k < win.size() ? win[k].x - win[k].w / 2 : X1; m.box({x, 0, zf}, {x1, T, 45.95f}, G, 16 | 32); if (k < win.size()) { x = win[k].x + win[k].w / 2; m.box({x1, 0, zf}, {x, T, W0}, G, 16); m.box({x1, 0, W1}, {x, T, 45.95f}, G, 32); } } }
    m.box({X0, .02f, 45.95f}, {X1, T, 46.50f}, G, 16 | 32); tag(m, v0); paleStone(m, v0, 45.98f); v0 = m.v.size();
    m.sweep(line, false, {{.045f, zf}, {.045f, 44.08f}, {.03f, 44.10f}, {0, 44.105f}}, 0, G);
    m.tint = CT; m.sweep(line, false, {{0, 45.80f}, {.016f, 45.805f}, {.020f, 45.83f}, {.045f, 45.86f}, {.075f, 45.905f}, {.085f, 45.92f}, {.125f, 45.925f}, {.125f, 45.985f}, {.115f, 46.0f}, {.060f, 46.02f}, {.045f, 46.035f}}, 0, G); m.tint = WT;
    m.sweep(line, false, {{.045f, 46.035f}, {.045f, 46.46f}, {.035f, 46.475f}, {0, 46.49f}, {0, 46.72f}, {-.015f, 46.75f}, {-.03f, 46.76f}, {-T, 46.76f}}, 0, G); paleStone(m, v0, 46.75f); v0 = m.v.size();
    { float x = X0; for (size_t k = 0; k <= gaps.size(); k++) { float x1 = k < gaps.size() ? gaps[k].x - gaps[k].w / 2 : X1; m.box({x, .03f, 46.60f}, {x1, T - .03f, 47.60f}, G, 16 | 32); if (k < gaps.size()) x = gaps[k].x + gaps[k].w / 2; } } tag(m, v0, .84f, 46.76f); paleStone(m, v0, 47.58f); v0 = m.v.size();
    m.tint = CT; m.box({X0, .0f, 47.58f}, {X1, T, 47.66f}, G, 32); m.sweep(line, false, {{0, 47.575f}, {.02f, 47.58f}, {.03f, 47.60f}, {.075f, 47.625f}, {.09f, 47.635f}, {.09f, 47.725f}, {.08f, 47.745f}, {-.05f, TOP}, {-T + .05f, TOP}, {-T - .08f, 47.745f}, {-T - .09f, 47.725f}, {-T - .09f, 47.635f}, {-T, 47.60f}}, 0, G);
    m.tint = stoneTint({.085f, .072f, .066f}); auto joint = [&](float x, float y, float z0, float z1) { m.quad({x - .004f, y, z0}, {x + .004f, y, z0}, {x + .004f, y, z1}, {x - .004f, y, z1}, G); };
    for (float x = X0 + 1.7f; x < X1 - .5f; x += 2.45f) { joint(x, -.0465f, 46.035f, 46.46f); joint(x + 1.1f, -.0015f, 46.49f, 46.73f); joint(x + .6f, -.0915f, 47.64f, 47.725f); m.quad({x + .596f, -.0815f, 47.7455f}, {x + .604f, -.0815f, 47.7455f}, {x + .604f, .05f, TOP + .0015f}, {x + .596f, .05f, TOP + .0015f}, G); m.quad({x + .596f, .05f, TOP + .0015f}, {x + .604f, .05f, TOP + .0015f}, {x + .604f, T - .05f, TOP + .0015f}, {x + .596f, T - .05f, TOP + .0015f}, G); }
    // cellar windows (second 260): an iron grille in the face of the wall, a dim lit room behind steel sashes
    for (auto& g : win) { const float x0 = g.x - g.w / 2, x1 = g.x + g.w / 2; m.tint = {40, 40, 44}; m.box({x0, .36f, W0}, {x1, .40f, W1}, M_SASH); m.tint = {}; const float s0 = x0 + .34f, s1 = x1 - .10f; m.quad({s0, .355f, W0 + .10f}, {s1, .355f, W0 + .10f}, {s1, .355f, W1 - .22f}, {s0, .355f, W1 - .22f}, M_LITROOM);
        m.tint = {74, 70, 66}; for (int k = 0; k <= 12; k++) { float x = mixf(s0, s1, k / 12.f), h = k % 4 ? .010f : .030f; m.box({x - h, .325f, W0 + .10f}, {x + h, .356f, W1 - .22f}, M_SASH, 16 | 32); } for (int k = 0; k <= 5; k++) { float z = mixf(W0 + .10f, W1 - .22f, k / 5.f), h = k % 5 ? .010f : .028f; m.box({s0, .33f, z - h}, {s1, .356f, z + h}, M_SASH); }
        m.tint = {36, 36, 38}; const int n = int(g.w / .125f); for (int k = 1; k < n; k++) { float x = mixf(x0, x1, float(k) / n); m.cyl({x, .07f, W0 - .01f}, {x, .07f, W1 + .01f}, .008f, .008f, 5, M_IRON, false); } for (float z : {W0 + .12f, (W0 + W1) / 2, W1 - .12f}) m.box({x0, .058f, z - .018f}, {x1, .068f, z + .018f}, M_IRON); }
    const int id = balusterProto(w); vec2 d = normalize(b - a), n{-d.y, d.x}; for (auto& g : gaps) { int c = std::max(2, int(g.w / .415f + .5f)); for (int k = 0; k < c && id >= 0; k++) { vec2 p = a + d * (g.x - g.w / 2 + g.w * (k + .5f) / c) + n * (T / 2); w.put(id, {p.x, p.y, 46.76f}, std::atan2(d.y, d.x), 0, 0, CT); } }
'''
s=s[:a]+new+s[b:]
def r(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
r("{{10.35f, 3.0f}});","{{8.35f, 3.4f}}, {{13.6f, 2.4f}});"); r("{{8.4f, 3.0f}}","{{8.65f, 3.2f}}")
s=s.replace("for (float o : {-.05f, T}) { vec2 c0 = q0","for (float o : {-.09f, T}) { vec2 c0 = q0")
open(p,'w').write(s)
