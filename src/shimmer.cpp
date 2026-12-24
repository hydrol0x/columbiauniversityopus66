// What crawls and glitters while one walks.   morningside --shimmer WALKS.txt OUTDIR [--size W H] [--scale S]
// WALKS.txt: "walk NAME PRESET N", then N lines "x y z yaw pitch fov roll" (z below 10: above the ground), one for each frame at 60 a second. The last 25 frames are kept, those before let the picture settle as it does in the window.
// Every second of them is then drawn once more standing still, 24 times over: the picture as it ought to be. A point of the world is followed through 17 frames, a quarter of a second, in both rows; what is left of its brightness after a
// straight line is taken out is its flicker, and that of the still row (what sampling a moving picture gives by itself) is subtracted. In levels of 255 of the finished picture.
// "swing S": how much taa.frag trusts points that swing to and fro (1), "sum": the table of all walks since the last such line.
// Out: OUTDIR/shimmer.txt with a table by material, by distance, and the worst places with the model that stands there; for every walk NAME_now.jpg, NAME_still.jpg and NAME_heat.jpg.
#include "render.h"
#include "bvh.h"
#include "../third_party/stb_image_write.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <map>
#include <sstream>
bool parseMoment(const char* s, Moment& m);
static const char* const MATS[] = {
#include "material_names.inc"
};
struct Seen { float r; std::string name; std::vector<vec3> pt; };      // the models, thinned out, before the renderer gives them away
static std::vector<Seen> gModels; static std::vector<std::vector<Inst>> gCopies;
void shimmerKeep(const World& w) { setenv("PLANTID", "1", 1); for (auto& p : w.protos) { Seen s{p.radius, p.name, {}}; const auto& v = p.lod[0].v; const size_t step = std::max<size_t>(1, v.size() / 300); for (size_t i = 0; i < v.size(); i += step) s.pt.push_back(v[i].p); gModels.push_back(s); } gCopies = w.inst; }
static std::string whoIs(vec3 q) {
    float best = .6f; std::string name = "-"; for (size_t k = 0; k < gModels.size(); k++) for (auto& in : gCopies[k]) { const vec3 d = q - in.p; const float R = gModels[k].r * std::max(1.f, in.scale) * 1.5f + 6; if (dot(d, d) > R * R) continue; for (auto& p : gModels[k].pt) { Vtx v{}; v.p = p; const vec3 e = instXf(in, v) - q; const float l = length(e); if (l < best) { best = l; name = gModels[k].name; } } } return name;
}
namespace {
struct Eye { vec3 p, f, r, u; float t, a; };
Eye eyeOf(const Camera& c, float asp) { Eye e; e.p = c.p; e.f = c.dir(); const vec3 up = vec3{0, 0, 1} * std::cos(c.roll) + vec3{std::sin(c.yaw), -std::cos(c.yaw), 0} * std::sin(c.roll); e.r = normalize(cross(e.f, up)); e.u = cross(e.r, e.f); e.t = std::tan(c.fov * PI / 360); e.a = asp; return e; }
struct Pic { int w = 0, h = 0; std::vector<float> v; float at(int x, int y) const { return v[size_t(std::clamp(y, 0, h - 1)) * w + std::clamp(x, 0, w - 1)]; }
    float get(float x, float y) const { x -= .5f; y -= .5f; const int i = int(std::floor(x)), j = int(std::floor(y)); auto k = [](float f, float* o) { o[0] = f * (-.5f + f * (1 - .5f * f)); o[1] = 1 + f * f * (-2.5f + 1.5f * f); o[2] = f * (.5f + f * (2 - 1.5f * f)); o[3] = f * f * (-.5f + .5f * f); }; float a[4], b[4], s = 0; k(x - i, a); k(y - j, b); for (int q = 0; q < 4; q++) for (int p = 0; p < 4; p++) s += a[p] * b[q] * at(i - 1 + p, j - 1 + q); return s; } };
Pic grey(const std::vector<uint8_t>& px, int w, int h) { Pic p; p.w = w; p.h = h; p.v.resize(size_t(w) * h); for (size_t i = 0; i < p.v.size(); i++) p.v[i] = .3f * px[i * 3] + .59f * px[i * 3 + 1] + .11f * px[i * 3 + 2]; return p; }
struct Sum { double n = 0, now = 0, still = 0, over = 0, bad = 0, gm = 0, gs = 0, off = 0; void add(const Sum& o) { n += o.n; now += o.now; still += o.still; over += o.over; bad += o.bad; gm += o.gm; gs += o.gs; off += o.off; } };
struct Spot { double over = 0, n = 0; std::map<int, double> mat; float dist = 0; };
struct Shot { Camera c; Pic now, still; std::vector<uint8_t> mat; std::vector<float> z; };
}
int shimmer(Renderer& R, const World& world, const std::string& list, const std::string& dir, int W, int H) {
    { std::error_code ec; std::filesystem::create_directories(dir, ec); } std::istringstream in(readText(list)); std::string l; FILE* out = fopen((dir + "/shimmer.txt").c_str(), "w"); if (!out) return 1; std::map<std::string, Sum> all; const int KEEP = 25, REACH = 8;
    auto sum = [&] {
        double tot = 0, area = 0; for (auto& h : all) tot += h.second.over, area += h.second.n; fprintf(out, "ALL: flicker %.3f levels\n    share  material and distance        levels  bad %%  picture %%  contrast kept  off the still picture\n", tot / area); std::vector<std::pair<double, std::string>> o; for (auto& h : all) o.push_back({h.second.over / tot, h.first}); std::sort(o.rbegin(), o.rend()); for (auto& q : o) { if (q.first < .003) break; auto& s = all[q.second]; fprintf(out, "   %5.1f %%  %-28s %6.2f  %5.1f  %6.2f  %5.2f  %5.2f\n", q.first * 100, q.second.c_str(), s.over / s.n, s.bad / s.n * 100, s.n / area * 100, s.gm / s.gs, s.off / s.n); }
    std::map<std::string, Sum> byM; for (auto& h : all) byM[h.first.substr(0, h.first.find('\t'))].add(h.second); o.clear(); for (auto& h : byM) o.push_back({h.second.over / tot, h.first}); std::sort(o.rbegin(), o.rend()); fprintf(out, "BY MATERIAL\n"); for (size_t k = 0; k < o.size() && k < 40; k++) { auto& s = byM[o[k].second]; fprintf(out, "   %5.1f %%  %-24s %6.2f levels, %5.2f %% of the picture, contrast %.2f\n", o[k].first * 100, o[k].second.c_str(), s.over / s.n, s.n / area * 100, s.gm / s.gs); } fflush(out); };
    while (std::getline(in, l)) {
        char nm[64], pr[64]; int n = 0; if (sscanf(l.c_str(), "swing %f %f %f", &R.swing, &R.cubic, &R.crisp) >= 1) { fprintf(out, "SWING %g %g %g\n", R.swing, R.cubic, R.crisp); all.clear(); continue; } if (l == "sum") { sum(); continue; } if (sscanf(l.c_str(), "walk %63s %63s %d", nm, pr, &n) != 3) continue; std::vector<Camera> way; for (int k = 0; k < n && std::getline(in, l); k++) { Camera c; if (sscanf(l.c_str(), "%f %f %f %f %f %f %f", &c.p.x, &c.p.y, &c.p.z, &c.yaw, &c.pitch, &c.fov, &c.roll) < 6) break; if (c.p.z < 10) c.p.z += world.groundZ(c.p.x, c.p.y); c.yaw *= PI / 180; c.pitch *= PI / 180; c.roll *= PI / 180; way.push_back(c); } if (int(way.size()) < KEEP) continue;
        Moment mo; if (!strncmp(pr, "at:", 3) && parseMoment(pr, mo)) R.setMoment(mo, true); else { int k = 0; for (int i = 0; i < kPresetCount; i++) if (!strcmp(kPresets[i].id, pr)) k = i; R.setPreset(k); }
        const double t0 = nowSeconds(); std::vector<Shot> S; std::vector<uint8_t> px; R.people.clear(); R.again(); R.accum = -1; R.still = true; const std::string base = dir + "/" + nm; const int first = int(way.size()) - KEEP;
        for (int k = 0; k < int(way.size()); k++) { R.frame(way[size_t(k)], 1 / 60.f, 0); if (k < first) continue; if (!R.capture(px)) return 3; Shot s; s.c = way[size_t(k)]; s.now = grey(px, W, H); if (k == first + KEEP / 2) stbi_write_jpg((base + "_now.jpg").c_str(), W, H, 3, px.data(), 92); S.push_back(std::move(s)); }
        for (int k = 0; k < KEEP; k += 2) { Shot& s = S[size_t(k)]; R.accum = 0; for (int f = 0; f < 24; f++) R.frame(s.c, 1 / 60.f, 0); if (!R.capture(px)) return 3; s.still = grey(px, W, H); if (k == KEEP / 2) stbi_write_jpg((base + "_still.jpg").c_str(), W, H, 3, px.data(), 92); std::vector<uint8_t> m; R.measure(s.c, m, s.z); s.mat.resize(m.size() / 4); for (size_t i = 0; i < s.mat.size(); i++) s.mat[i] = m[i * 4]; }
        const int rw = R.rw, rh = R.rh; const float asp = float(rw) / rh; std::vector<Eye> E; for (auto& s : S) E.push_back(eyeOf(s.c, asp)); std::map<std::string, Sum> here; std::map<std::array<int, 3>, Spot> spots; std::vector<float> heat(size_t(W) * H, 0); int turns = 0;
        for (int t = REACH; t < KEEP - REACH; t += 4, turns++) {
            struct Row { std::map<int, Sum> m; std::map<std::array<int, 3>, Spot> s; }; std::vector<Row> rows; rows.resize(size_t(H)); const Shot& C = S[size_t(t)]; const Eye& e = E[size_t(t)];
            parallelFor(H, [&](int y) { if (y < 3 || y >= H - 3) return; Row& O = rows[size_t(y)]; for (int x = 3; x < W - 3; x++) {
                // the nearest of the pixels round it, as taa.frag takes it: a thin thing and its rim go with the thing
                const int gx = std::min(rw - 1, x * rw / W), gy = std::min(rh - 1, y * rh / H); float z = 0; int m = 0; bool thin = false; { for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { const size_t q = size_t(std::clamp(gy + j, 0, rh - 1)) * rw + std::clamp(gx + i, 0, rw - 1); const float d = C.z[q]; if (d > 0 && (z == 0 || d < z)) { z = d; m = C.mat[q]; } }
                    if (z > 0) { auto open = [&](int dx, int dy) { bool a = false, b = false; for (int k = 1; k <= 3; k++) { auto zz = [&](int s) { const float d = C.z[size_t(std::clamp(gy + dy * k * s, 0, rh - 1)) * rw + std::clamp(gx + dx * k * s, 0, rw - 1)]; return d == 0 || d > z * 1.02f + .05f; }; a |= zz(1); b |= zz(-1); } return a && b; }; thin = open(1, 0) || open(0, 1); } }
                if (z <= 0) continue; const vec3 P = e.p + (e.f + e.r * ((2 * (x + .5f) / W - 1) * e.t * e.a) + e.u * ((1 - 2 * (y + .5f) / H) * e.t)) * z; float a[2 * REACH + 1], b[REACH + 1]; bool good = true;
                for (int k = -REACH; k <= REACH && good; k++) { const Eye& q = E[size_t(t + k)]; const vec3 d = P - q.p; const float w = dot(d, q.f); if (w < .1f) { good = false; break; } const float u = (dot(d, q.r) / (w * q.t * q.a) * .5f + .5f) * W, v = (.5f - dot(d, q.u) / (w * q.t) * .5f) * H; if (u < 2 || v < 2 || u > W - 2 || v > H - 2) { good = false; break; }
                    const Shot& s = S[size_t(t + k)]; a[k + REACH] = s.now.get(u, v); if (k & 1) continue; const int hx = int(u * rw / W), hy = int(v * rh / H); float near = 1e9f; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { const float zz = s.z[size_t(std::clamp(hy + j, 0, rh - 1)) * rw + std::clamp(hx + i, 0, rw - 1)]; if (zz > 0) near = std::min(near, zz); } if (near < w * .97f - .05f) { good = false; break; } b[(k + REACH) / 2] = s.still.get(u, v); }
                if (!good) continue; auto rough = [&](const float* q, int R) { const int N = 2 * R + 1; float me = 0, sl = 0, sq = 0; for (int k = 0; k < N; k++) { me += q[k] / N; sl += q[k] * (k - R); sq += float((k - R) * (k - R)); } sl /= sq; float s = 0; for (int k = 0; k < N; k++) { const float d = q[k] - me - sl * (k - R); s += d * d; } return std::sqrt(s / (N - 2)); }; const float ra = rough(a, REACH), rb = rough(b, REACH / 2), over = std::sqrt(std::max(0.f, ra * ra - rb * rb)), ov = std::max(0.f, over - 1.2f);      // what is left of one level or so is the grain
                auto slope = [&](const Pic& p) { return std::fabs(p.at(x + 1, y) - p.at(x - 1, y)) + std::fabs(p.at(x, y + 1) - p.at(x, y - 1)); }; const int band = z < 10 ? 0 : z < 30 ? 1 : z < 80 ? 2 : 3; Sum q; q.n = 1; q.now = ra; q.still = rb; q.over = ov; q.bad = over > 5; q.gm = slope(C.now); q.gs = slope(C.still); q.off = std::fabs(C.now.at(x, y) - C.still.at(x, y)); O.m[m * 8 + band * 2 + thin].add(q); heat[size_t(y) * W + x] += over;
                if (ov > 1) { auto& s = O.s[{int(std::floor(P.x / 1.5f)), int(std::floor(P.y / 1.5f)), int(std::floor(P.z / 1.5f))}]; s.over += ov; s.n++; s.mat[m] += ov; s.dist = z; } } });
            static const char* const B[4] = {"0-10", "10-30", "30-80", "80-"}; for (auto& r : rows) { for (auto& q : r.m) { const int m = q.first / 8 - 1; std::string k = m >= 120 ? "PLANT" + std::to_string(m - 120) : m >= 0 && m < int(sizeof MATS / sizeof *MATS) ? MATS[m] : std::to_string(m); k += q.first & 1 ? " thin" : ""; here[k + "\t" + B[q.first / 2 % 4]].add(q.second); } for (auto& q : r.s) { auto& s = spots[q.first]; s.over += q.second.over; s.n += q.second.n; s.dist = q.second.dist; for (auto& m : q.second.mat) s.mat[m.first] += m.second; } }
        }
        double tot = 0, area = 0, g0 = 0, g1 = 0; for (auto& h : here) { tot += h.second.over; area += h.second.n; g0 += h.second.gm; g1 += h.second.gs; all[h.first].add(h.second); }
        fprintf(out, "WALK %s %s: flicker %.3f levels on average, contrast %.3f of the still picture\n", nm, pr, tot / area, g0 / g1); std::vector<std::pair<double, std::string>> o; for (auto& h : here) o.push_back({h.second.over / tot, h.first}); std::sort(o.rbegin(), o.rend()); for (size_t k = 0; k < o.size() && k < 8; k++) { auto& s = here[o[k].second]; fprintf(out, "   %5.1f %%  %-28s %6.2f levels, %4.1f %% of its pixels bad, %5.2f %% of the picture\n", o[k].first * 100, o[k].second.c_str(), s.over / s.n, s.bad / s.n * 100, s.n / area * 100); }
        std::vector<std::pair<double, std::array<int, 3>>> w; for (auto& s : spots) w.push_back({s.second.over, s.first}); std::sort(w.rbegin(), w.rend()); for (size_t k = 0; k < w.size() && k < 14; k++) { auto& s = spots[w[k].second]; int m = 0; double b = 0; for (auto& q : s.mat) if (q.second > b) b = q.second, m = q.first - 1; const vec3 c{(w[k].second[0] + .5f) * 1.5f, (w[k].second[1] + .5f) * 1.5f, (w[k].second[2] + .5f) * 1.5f}; fprintf(out, "      %5.2f %%  at %.0f %.0f %.0f, %.0f m away: %s, %s\n", w[k].first / tot * 100, c.x, c.y, c.z, s.dist, m >= 0 && m < int(sizeof MATS / sizeof *MATS) ? MATS[m] : "?", whoIs(c).c_str()); }
        fflush(out); px.resize(size_t(W) * H * 3); for (size_t i = 0; i < heat.size(); i++) { const float v = heat[i] / turns / 16, g = S[KEEP / 2].still.v[i] * .35f; px[i * 3] = uint8_t(std::min(255.f, g + 255 * std::min(1.f, v * 2))); px[i * 3 + 1] = uint8_t(std::min(255.f, g + 255 * std::clamp(v * 2 - .7f, 0.f, 1.f))); px[i * 3 + 2] = uint8_t(g); } stbi_write_jpg((base + "_heat.jpg").c_str(), W, H, 3, px.data(), 88); fprintf(stderr, "%s done, %.0f s\n", nm, nowSeconds() - t0);
    }
    fclose(out); return 0;
}
