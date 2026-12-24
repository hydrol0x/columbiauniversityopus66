// The open ground of the post-war estates north of 122nd Street: Morningside Gardens (Broadway to Amsterdam Avenue, 123rd to La Salle Street), the southern part of the General Grant Houses east of
// the avenue, and the yard of Public School 36. The city's map knows these blocks as yards crossed by walks; what lies between the walks is read from the 2022 aerial: lawns under trees, courts, car parks.
#include "blocks.h"
#include "railkit.h"
#include "campus.h"
#include <unordered_map>
namespace {
struct Edge { vec2 a, b; float za, zb; vec2 in; bool grant; };      // border of a lawn on a walk; in: towards the grass
std::vector<Edge> gRim;
using Poly = std::vector<vec2>;                                      // convex, counter-clockwise
struct Zone { Poly p; const char* to; };
const Zone LAWNS[] = {{{{-98, 466}, {121.5f, 466}, {121.5f, 626}, {-98, 626}}, "lawn"}, {{{146, 464}, {337, 464}, {337, 641}, {146, 641}}, "lawn"}, {{{221, 432}, {239.9f, 432}, {239.9f, 452}, {221, 452}}, "lawn"}};
const Zone HARD[] = {
    {{{-92, 608.5f}, {97, 608.5f}, {97, 626}, {-92, 626}}, "blacktop"}, {{{-7, 545}, {16, 545}, {16, 577}, {-7, 577}}, "blacktop"}, {{{100, 536}, {121, 536}, {121, 548}, {100, 548}}, "concrete"}, {{{101, 468}, {123, 468}, {123, 611}, {101, 611}}, "sidewalk"},
    {{{197, 621}, {217, 601}, {228, 616}, {209, 634}}, "playcourt"}, {{{232, 641}, {238, 618}, {272, 598}, {286, 602}, {262, 641}}, "blacktop"}, {{{184, 521}, {208, 500}, {214, 522}, {204, 530}}, "blacktop"},
    {{{222, 562}, {230, 551}, {243, 547}, {256, 552}, {262, 566}, {257, 581}, {245, 588}, {232, 584}}, "blacktop"}, {{{233, 500}, {253, 500}, {253, 530}, {233, 530}}, "blacktop"}, {{{253, 502}, {293, 502}, {293, 530}, {253, 530}}, "playcourt"}, {{{293, 500}, {337, 500}, {337, 530}, {293, 530}}, "blacktop"},
    {{{148, 405}, {158.5f, 405}, {158.5f, 447}, {148, 447}}, "blacktop"}, {{{149, 393}, {178, 392.5f}, {178, 399.5f}, {158.5f, 405}, {149, 405}}, "playcourt"}};
void split(const std::vector<SurfTri>& in, const Poly& P, std::vector<SurfTri>& ins, std::vector<SurfTri>& out) {
    for (auto& t : in) {
        std::vector<vec3> c{t.a, t.b, t.c}; std::vector<std::vector<vec3>> rest; auto side = [&](vec3 p, size_t k) { const vec2 a = P[k], b = P[(k + 1) % P.size()]; return cross(b - a, vec2{p.x, p.y} - a) / length(b - a); };
        for (size_t k = 0; k < P.size() && c.size() > 2; k++) { std::vector<vec3> A, B; for (size_t i = 0; i < c.size(); i++) { vec3 p = c[i], q = c[(i + 1) % c.size()]; float s = side(p, k), e = side(q, k); if (std::fabs(s) < 2e-3f) s = 0; if (std::fabs(e) < 2e-3f) e = 0; if (s >= 0) A.push_back(p); if (s <= 0) B.push_back(p); if (s * e < 0) { vec3 m = p + (q - p) * (s / (s - e)); A.push_back(m); B.push_back(m); } } if (B.size() > 2) rest.push_back(B); c.swap(A); }
        auto put = [](std::vector<SurfTri>& o, const std::vector<vec3>& v) { for (size_t i = 1; i + 1 < v.size(); i++) if (std::fabs(cross(v[i] - v[0], v[i + 1] - v[0]).z) > 1e-4f) o.push_back({v[0], v[i], v[i + 1]}); };
        if (c.size() < 3) { out.push_back(t); continue; } bool any = false; { const vec3 n = cross(c[1] - c[0], c[2] - c[0]); any = std::fabs(n.z) > 1e-4f || c.size() > 3; } if (!any) { out.push_back(t); continue; } put(ins, c); for (auto& r : rest) put(out, r);
    }
}
float toSeg(vec2 p, vec2 a, vec2 b) { const vec2 d = b - a; return length(p - a - d * clampf(dot(p - a, d) / std::max(1e-6f, dot(d, d)), 0, 1)); }
bool within(const Poly& P, vec2 q) { for (size_t k = 0; k < P.size(); k++) if (cross(P[(k + 1) % P.size()] - P[k], q - P[k]) < 0) return false; return true; }
}
// The survey leaves a hole in the ground under every building it knew. Where the houses that stand here now keep back from those outlines (foot of the Enclave, courts of the hospital), the hole
// is paved at the height of the nearest ground: strips a metre wide, a finger lower than the paving beside them.
static void paveHoles(World& w, float X0, float Y0, float X1, float Y1, int reach) {
    const int NX = int(X1 - X0), NY = int(Y1 - Y0); std::vector<int> far(size_t(NX) * NY, -1); std::vector<float> z(far.size(), 0); auto at = [&](int i, int j) { return size_t(j) * NX + i; }; std::vector<int> q;
    for (auto& kv : w.ground) for (auto& t : kv.second) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue; const int i0 = std::max(0, int(std::floor(std::min({a.x, b.x, c.x}) - X0))), i1 = std::min(NX - 1, int(std::floor(std::max({a.x, b.x, c.x}) - X0))), j0 = std::max(0, int(std::floor(std::min({a.y, b.y, c.y}) - Y0))), j1 = std::min(NY - 1, int(std::floor(std::max({a.y, b.y, c.y}) - Y0)));
        for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const vec2 p{X0 + i + .5f, Y0 + j + .5f}; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, s = 1 - u - v; if (u < 0 || v < 0 || s < 0) continue; const float h = u * t.a.z + v * t.b.z + s * t.c.z; auto k = at(i, j); z[k] = far[k] == 0 ? std::max(z[k], h) : h; far[k] = 0; } }
    for (int k = 0; k < NX * NY; k++) if (far[size_t(k)] == 0) q.push_back(k); for (size_t s = 0; s < q.size(); s++) { const int i = q[s] % NX, j = q[s] / NX; if (far[size_t(q[s])] >= reach) continue; for (int e = 0; e < 4; e++) { const int a = i + (e == 0) - (e == 1), b = j + (e == 2) - (e == 3); if (a < 0 || b < 0 || a >= NX || b >= NY || far[at(a, b)] >= 0) continue; far[at(a, b)] = far[size_t(q[s])] + 1; z[at(a, b)] = z[size_t(q[s])]; q.push_back(int(at(a, b))); } }
    for (auto& b : w.bld) if (b.hi.x > X0 && b.lo.x < X1 && b.hi.y > Y0 && b.lo.y < Y1) for (auto& r : b.surf) if (r.t == 'R') { vec2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; for (auto& p : r.p) lo = {std::min(lo.x, p.x), std::min(lo.y, p.y)}, hi = {std::max(hi.x, p.x), std::max(hi.y, p.y)}; for (int j = std::max(0, int(lo.y - Y0)); j < std::min(NY, int(hi.y - Y0) + 1); j++) for (int i = std::max(0, int(lo.x - X0)); i < std::min(NX, int(hi.x - X0) + 1); i++) { if (far[at(i, j)] <= 7) continue; const vec2 a{X0 + i + .5f, Y0 + j + .5f}; bool in = false; for (size_t k = 0, l = r.p.size() - 1; k < r.p.size(); l = k++) if ((r.p[k].y > a.y) != (r.p[l].y > a.y) && a.x < (r.p[l].x - r.p[k].x) * (a.y - r.p[k].y) / (r.p[l].y - r.p[k].y) + r.p[k].x) in = !in; if (in) far[at(i, j)] = -1; } }      // well inside a house nobody sees the floor
    auto& g = w.ground["yard"]; int n = 0; for (int i = 0; i < NX; i++) for (int j = 0; j < NY;) { if (far[at(i, j)] < 1) { j++; continue; } int e = j; const float h = z[at(i, j)]; while (e < NY && far[at(i, e)] > 0 && e - j < 8 && std::fabs(z[at(i, e)] - h) < .05f) e++; const float x0 = X0 + i - .5f, x1 = X0 + i + 1.5f, y0 = Y0 + j - .5f, y1 = Y0 + e + .5f, a = h - .03f, b = z[at(i, e - 1)] - .03f; g.push_back({{x0, y0, a}, {x1, y0, a}, {x1, y1, b}}); g.push_back({{x0, y0, a}, {x1, y1, b}, {x0, y1, b}}); n++; j = e; }
    fprintf(stderr, "hospital blocks: %d strips of paving in the holes of the survey\n", n);
}
void hospitalHoles(World& w) { paveHoles(w, 148, -416, 352, -196, 60);
    std::vector<SurfTri> in, out; split(w.ground["yard"], {{208.9f, -235}, {249.4f, -235}, {249.4f, -231}, {262, -231}, {262, -197.5f}, {208.9f, -197.5f}}, in, out); w.ground["yard"].swap(out); auto& g = w.ground["blacktop"]; g.insert(g.end(), in.begin(), in.end());      // the car park behind the north wing
    // west pavement of Amsterdam Avenue, by the aerial and tour 1038 s: a square of red brick before the gate at 115th Street, plain concrete before the gates of College Walk between the two of 116th Street
    auto turn = [&](std::initializer_list<const char*> from, const char* to, const std::vector<vec2>& p) { std::vector<SurfTri> all; for (const char* n : from) { std::vector<SurfTri> i, o; split(w.ground[n], p, i, o); w.ground[n].swap(o); all.insert(all.end(), i.begin(), i.end()); } auto& t = w.ground[to]; t.insert(t.end(), all.begin(), all.end()); };
    turn({"sidewalk"}, "brick", {{117.6f, -194.4f}, {123.6f, -194.4f}, {123.6f, -187.4f}, {117.6f, -187.4f}}); turn({"hex", "granite", "paver"}, "sidewalk", {{114.2f, -108.2f}, {123.7f, -108.2f}, {123.7f, -101.8f}, {114.2f, -101.8f}});
    turn({"lawn"}, "mulch", {{-73.6f, -188.7f}, {-50.8f, -188.7f}, {-50.8f, -186.45f}, {-73.6f, -186.45f}});      // bark before the lawn's fence opposite Lerner (sept 190; area_sitwalls.cpp)
    }
void estatesGround(World& w) {      // called while the world loads (closeGround)
    gRim.clear(); std::vector<SurfTri> yard, keep; for (const char* s : {"yard", "parkgrass"}) { auto& g = w.ground[s]; keep.clear(); for (auto& t : g) { const vec3 c = (t.a + t.b + t.c) * (1 / 3.f); const bool in = s[0] == 'y' ? c.x > -98 && c.x < 337 && c.y > 388 && c.y < 641 && (c.y > 464 || (c.x > 146 && c.x < 239.9f)) : c.x > 233 && c.x < 337 && c.y > 500 && c.y < 531; (in ? yard : keep).push_back(t); } g.swap(keep); }
    if (yard.empty()) return; std::vector<SurfTri> lawn;
    for (auto* set : {&HARD[0], &LAWNS[0]}) for (size_t k = 0; k < (set == HARD ? std::size(HARD) : std::size(LAWNS)); k++) { std::vector<SurfTri> in, out; split(yard, set[k].p, in, out); yard.swap(out); auto& g = w.ground[set[k].to]; g.insert(g.end(), in.begin(), in.end()); if (set == LAWNS) lawn.insert(lawn.end(), in.begin(), in.end()); }
    { auto& g = w.ground["yard"]; g.insert(g.end(), yard.begin(), yard.end()); }
    // where grass meets a walk or the pavement
    std::unordered_map<int, std::vector<int>> cell; auto at = [](float x, float y) { return int(std::floor(x / 4) + 200) * 1000 + int(std::floor(y / 4) + 200); }; for (size_t k = 0; k < lawn.size(); k++) { auto& t = lawn[k]; for (float x = std::floor(std::min({t.a.x, t.b.x, t.c.x}) / 4) * 4; x <= std::max({t.a.x, t.b.x, t.c.x}); x += 4) for (float y = std::floor(std::min({t.a.y, t.b.y, t.c.y}) / 4) * 4; y <= std::max({t.a.y, t.b.y, t.c.y}); y += 4) cell[at(x + .01f, y + .01f)].push_back(int(k)); }
    auto grass = [&](vec2 q) { auto it = cell.find(at(q.x, q.y)); if (it == cell.end()) return false; for (int k : it->second) { auto& t = lawn[size_t(k)]; const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-6f) continue; const float u = cross(b - q, c - q) / A, v = cross(c - q, a - q) / A; if (u > -1e-4f && v > -1e-4f && u + v < 1.0001f) return true; } return false; };
    for (const char* s : {"sidewalk", "concrete", "blacktop"}) for (auto& t : w.ground[s]) { if (t.a.x < -110 || t.a.x > 345 || t.a.y < 380 || t.a.y > 650) continue; const vec3 v[3] = {t.a, t.b, t.c}; const vec2 c{(t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3}; for (int k = 0; k < 3; k++) { const vec3 a = v[k], b = v[(k + 1) % 3]; const vec2 A{a.x, a.y}, B{b.x, b.y}; const float L = length(B - A); if (L < .05f) continue; const vec2 d = (B - A) * (1 / L); vec2 n{-d.y, d.x}; if (dot(c - A, n) > 0) n = n * -1.f; const int N = std::max(1, int(L / 2.2f + .5f)); for (int i = 0; i < N; i++) { const vec3 e = mix(a, b, float(i) / N), f = mix(a, b, float(i + 1) / N), h = (e + f) * .5f; if (grass(vec2{h.x, h.y} + n * .10f)) gRim.push_back({{e.x, e.y}, {f.x, f.y}, e.z, f.z, n, c.x > 130}); } } }
    // trees over the lawns, as dense as in the aerial; places and kinds are not surveyed
    std::vector<std::pair<vec2, vec2>> wall; for (auto& b : w.bld) if (b.hi.x > -110 && b.lo.x < 345 && b.hi.y > 425 && b.lo.y < 650) for (auto& s : b.surf) if (s.t == 'W') for (size_t i = 0; i < s.p.size(); i++) { const vec3 p = s.p[i], q = s.p[(i + 1) % s.p.size()]; if (length(vec2{q.x - p.x, q.y - p.y}) > .5f) wall.push_back({{p.x, p.y}, {q.x, q.y}}); }
    static const char* KIND[] = {"London planetree", "pin oak", "London planetree", "Thornless honeylocust", "American elm", "pin oak", "littleleaf linden", "Cherry", "northern red oak", "Callery pear"}; std::vector<vec2> set; for (auto& t : w.trees) if (t.p.y > 420 && t.p.y < 660 && t.p.x > -120 && t.p.x < 350) set.push_back({t.p.x, t.p.y});
    Rng g(1957); double A = 0; std::vector<double> cum; for (auto& t : lawn) cum.push_back(A += std::fabs(cross(t.b - t.a, t.c - t.a).z) * .5); int n = 0; if (!lawn.empty()) for (int k = 0; k < 3400; k++) {
        const double r = g.f() * A; const auto& t = lawn[size_t(std::min<long>(long(lawn.size()) - 1, std::lower_bound(cum.begin(), cum.end(), r) - cum.begin()))]; float u = g.f(), v = g.f(); if (u + v > 1) u = 1 - u, v = 1 - v; const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v; const vec2 q{p.x, p.y}; const int s = g.i(10); const bool small = s == 7 || s == 9; const float D = small ? 6.5f : 10.5f, W = small ? 4.2f : 6.6f;
        if (p.y < 473.4f && p.y > 455) continue; if (p.x < 121 && p.y > 604) continue; bool ok = true; for (auto& o : set) if (length(o - q) < D) { ok = false; break; } if (ok) for (auto& e : gRim) if (std::fabs(e.a.x - q.x) < 9 && std::fabs(e.a.y - q.y) < 9 && toSeg(q, e.a, e.b) < 1.3f) { ok = false; break; } if (ok) for (auto& e : wall) if (toSeg(q, e.first, e.second) < W) { ok = false; break; } if (!ok) continue;
        set.push_back(q); w.trees.push_back({{p.x, p.y, p.z}, small ? g.range(.16f, .30f) : g.range(.30f, .62f), KIND[s]}); n++; }
    // the row before the school
    for (float x : {164.f, 174.5f, 185.f, 195.5f, 206.f, 216.5f}) { const float y = 391.6f + (x > 210 ? 2.f : 0); w.trees.push_back({{x, y, w.groundZ(x, y)}, .30f + .02f * std::fmod(x, 7.f), "London planetree"}); }
    fprintf(stderr, "estates: %.0f m2 of lawn, %d trees, %zu m of edge\n", A, n, gRim.size());
}
namespace {
// Rails round the lawns: two steel tubes on posts, waist high (Grant Houses, black), knee high in Morningside Gardens; benches along the walks, backs to the grass; the school's chain-link
void rails(World& w) { for (size_t k = gRim.size(); k-- > 0;) { const vec2 c = (gRim[k].a + gRim[k].b) * .5f; if (c.x > 101 && c.x < 125 && c.y > 470 && c.y < 611) gRim.erase(gRim.begin() + long(k)); }      // the shops on Amsterdam Avenue stand there
   
    auto& m = w.st; m.frame({0, 0, 0}); std::unordered_map<int64_t, char> post; const size_t t0 = m.i.size(); const size_t c0 = m.v.size();
    for (auto& e : gRim) { const float h = e.grant ? .98f : .56f, r = .021f; const Tint T = e.grant ? Tint{52, 54, 55} : Tint{44, 50, 46}; m.tint = T; const vec2 o = e.in * .16f, d = normalize(e.b - e.a); const vec3 a{e.a.x + o.x, e.a.y + o.y, e.za}, b{e.b.x + o.x, e.b.y + o.y, e.zb}, n{e.in.x, e.in.y, 0};
        for (float z : {h, h * .5f}) { if (z < .3f) continue; const vec3 A = a + vec3{0, 0, z}, B = b + vec3{0, 0, z}, up{0, 0, r}; m.quad(A - n * r - up, B - n * r - up, B - n * r + up, A - n * r + up, M_PAINT); m.quad(B + n * r - up, A + n * r - up, A + n * r + up, B + n * r + up, M_PAINT); if (z == h) m.quad(A - n * r + up, B - n * r + up, B + n * r + up, A + n * r + up, M_PAINT); }
        for (vec3 p : {a, b}) { const int64_t k = int64_t(std::lround(p.x / 1.3f)) * 100003 + int64_t(std::lround(p.y / 1.3f)); if (post[k]) continue; post[k] = 1; m.box({p.x - .025f, p.y - .025f, p.z - .1f}, {p.x + .025f, p.y + .025f, p.z + h + .03f}, M_PAINT, 32); }
        vec3 U{0, 0, 1.1f}; for (vec3 q : {a, b, b + U, a, b + U, a + U}) w.colTri.push_back(q); (void)d; }
    rk::quiet(m, c0); m.tint = {}; const size_t tris = (m.i.size() - t0) / 3; int nb = 0; Rng g(36); std::vector<vec2> at;
    for (auto& e : gRim) { const vec2 c = (e.a + e.b) * .5f; if (length(e.b - e.a) < 1.5f || c.y < 474 || (c.x > 143 && c.x < 151) || g.f() > .33f) continue; bool ok = true; int near = 0; for (auto& q : at) { const float l = length(q - c); ok = ok && l > 2.2f; near += l < 26; } if (!ok || near > 3) continue; at.push_back(c); const vec2 p = c - e.in * .42f; w.put("wf_bench", {p.x, p.y, w.groundZ(p.x, p.y)}, std::atan2(-e.in.y, -e.in.x) + PI / 2); nb++; }
    const std::vector<vec2> Y{{178, 391.9f}, {149.3f, 392.6f}, {149.3f, 447.5f}, {158.3f, 447.5f}}; rk::meshFence(w, Y, 3.0f, 2.6f); fprintf(stderr, "estates: %zu triangles of rail, %d benches\n", tris, nb);
}
static Own reg({}, rails);
}
