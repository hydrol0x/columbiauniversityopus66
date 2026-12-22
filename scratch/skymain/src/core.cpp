#include "core.h"
#include <chrono>
#include <fstream>
#include <sstream>
mat4 inverse(const mat4& M) {
    const float* m = M.m; float inv[16];
    inv[0] = m[5] * m[10] * m[15] - m[5] * m[11] * m[14] - m[9] * m[6] * m[15] + m[9] * m[7] * m[14] + m[13] * m[6] * m[11] - m[13] * m[7] * m[10];
    inv[4] = -m[4] * m[10] * m[15] + m[4] * m[11] * m[14] + m[8] * m[6] * m[15] - m[8] * m[7] * m[14] - m[12] * m[6] * m[11] + m[12] * m[7] * m[10];
    inv[8] = m[4] * m[9] * m[15] - m[4] * m[11] * m[13] - m[8] * m[5] * m[15] + m[8] * m[7] * m[13] + m[12] * m[5] * m[11] - m[12] * m[7] * m[9];
    inv[12] = -m[4] * m[9] * m[14] + m[4] * m[10] * m[13] + m[8] * m[5] * m[14] - m[8] * m[6] * m[13] - m[12] * m[5] * m[10] + m[12] * m[6] * m[9];
    inv[1] = -m[1] * m[10] * m[15] + m[1] * m[11] * m[14] + m[9] * m[2] * m[15] - m[9] * m[3] * m[14] - m[13] * m[2] * m[11] + m[13] * m[3] * m[10];
    inv[5] = m[0] * m[10] * m[15] - m[0] * m[11] * m[14] - m[8] * m[2] * m[15] + m[8] * m[3] * m[14] + m[12] * m[2] * m[11] - m[12] * m[3] * m[10];
    inv[9] = -m[0] * m[9] * m[15] + m[0] * m[11] * m[13] + m[8] * m[1] * m[15] - m[8] * m[3] * m[13] - m[12] * m[1] * m[11] + m[12] * m[3] * m[9];
    inv[13] = m[0] * m[9] * m[14] - m[0] * m[10] * m[13] - m[8] * m[1] * m[14] + m[8] * m[2] * m[13] + m[12] * m[1] * m[10] - m[12] * m[2] * m[9];
    inv[2] = m[1] * m[6] * m[15] - m[1] * m[7] * m[14] - m[5] * m[2] * m[15] + m[5] * m[3] * m[14] + m[13] * m[2] * m[7] - m[13] * m[3] * m[6];
    inv[6] = -m[0] * m[6] * m[15] + m[0] * m[7] * m[14] + m[4] * m[2] * m[15] - m[4] * m[3] * m[14] - m[12] * m[2] * m[7] + m[12] * m[3] * m[6];
    inv[10] = m[0] * m[5] * m[15] - m[0] * m[7] * m[13] - m[4] * m[1] * m[15] + m[4] * m[3] * m[13] + m[12] * m[1] * m[7] - m[12] * m[3] * m[5];
    inv[14] = -m[0] * m[5] * m[14] + m[0] * m[6] * m[13] + m[4] * m[1] * m[14] - m[4] * m[2] * m[13] - m[12] * m[1] * m[6] + m[12] * m[2] * m[5];
    inv[3] = -m[1] * m[6] * m[11] + m[1] * m[7] * m[10] + m[5] * m[2] * m[11] - m[5] * m[3] * m[10] - m[9] * m[2] * m[7] + m[9] * m[3] * m[6];
    inv[7] = m[0] * m[6] * m[11] - m[0] * m[7] * m[10] - m[4] * m[2] * m[11] + m[4] * m[3] * m[10] + m[8] * m[2] * m[7] - m[8] * m[3] * m[6];
    inv[11] = -m[0] * m[5] * m[11] + m[0] * m[7] * m[9] + m[4] * m[1] * m[11] - m[4] * m[3] * m[9] - m[8] * m[1] * m[7] + m[8] * m[3] * m[5];
    inv[15] = m[0] * m[5] * m[10] - m[0] * m[6] * m[9] - m[4] * m[1] * m[10] + m[4] * m[2] * m[9] + m[8] * m[1] * m[6] - m[8] * m[2] * m[5];
    float det = m[0] * inv[0] + m[1] * inv[4] + m[2] * inv[8] + m[3] * inv[12]; det = det != 0 ? 1 / det : 0;
    mat4 r; for (int i = 0; i < 16; i++) r.m[i] = inv[i] * det; return r;
}
mat4 perspective(float fovy, float aspect, float n, float f) {
    mat4 r; float t = 1 / std::tan(fovy / 2); memset(r.m, 0, 64);
    r.at(0, 0) = t / aspect; r.at(1, 1) = t; r.at(2, 2) = (f + n) / (n - f); r.at(2, 3) = 2 * f * n / (n - f); r.at(3, 2) = -1; return r;
}
mat4 ortho(float l, float r, float b, float t, float n, float f) {
    mat4 m; m.at(0, 0) = 2 / (r - l); m.at(1, 1) = 2 / (t - b); m.at(2, 2) = -2 / (f - n);
    m.at(0, 3) = -(r + l) / (r - l); m.at(1, 3) = -(t + b) / (t - b); m.at(2, 3) = -(f + n) / (f - n); return m;
}
mat4 lookDir(vec3 e, vec3 f, vec3 up) {
    f = normalize(f); vec3 s = normalize(cross(f, up)), u = cross(s, f); mat4 m;
    m.at(0, 0) = s.x; m.at(0, 1) = s.y; m.at(0, 2) = s.z; m.at(1, 0) = u.x; m.at(1, 1) = u.y; m.at(1, 2) = u.z; m.at(2, 0) = -f.x; m.at(2, 1) = -f.y; m.at(2, 2) = -f.z;
    m.at(0, 3) = -dot(s, e); m.at(1, 3) = -dot(u, e); m.at(2, 3) = dot(f, e); return m;
}
float noise2(float x, float y) {
    int i = int(std::floor(x)), j = int(std::floor(y)); float a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
    return mixf(mixf(hashf(i, j), hashf(i + 1, j), a), mixf(hashf(i, j + 1), hashf(i + 1, j + 1), a), b);
}
float fbm2(float x, float y, int o) { float s = 0, a = .5f, n = 0; for (int i = 0; i < o; i++) { s += a * noise2(x, y); n += a; a *= .5f; x = x * 2.03f + 17.3f; y = y * 2.03f + 9.1f; } return s / n; }

namespace {
struct JP {
    const char* p; const char* e;
    void ws() { while (p < e && (*p == ' ' || *p == '\n' || *p == '\t' || *p == '\r')) p++; }
    Json val() {
        ws(); Json j; if (p >= e) return j;
        if (*p == '{') { j.t = Json::Obj; p++; ws(); while (p < e && *p != '}') { Json k = val(); ws(); p++; j.o.emplace_back(k.s, val()); ws(); if (*p == ',') p++; ws(); } p++; }
        else if (*p == '[') { j.t = Json::Arr; p++; ws(); while (p < e && *p != ']') { j.a.push_back(val()); ws(); if (*p == ',') p++; ws(); } p++; }
        else if (*p == '"') {
            j.t = Json::Str; p++;
            while (p < e && *p != '"') { if (*p == '\\') { p++; if (*p == 'u') { j.s += '?'; p += 4; } else j.s += *p == 'n' ? '\n' : *p; } else j.s += *p; p++; } p++;
        }
        else if (*p == 't') { j.t = Json::Bool; j.n = 1; p += 4; } else if (*p == 'f') { j.t = Json::Bool; p += 5; } else if (*p == 'n') p += 4;
        else { char* q; j.t = Json::Num; j.n = strtod(p, &q); p = q > p ? q : p + 1; }
        return j;
    }
};
}
Json Json::parse(const std::string& s) { JP q{s.data(), s.data() + s.size()}; return q.val(); }
#ifndef ASSET_ROOT
#define ASSET_ROOT "."
#endif
static std::string gRoot;
void setAssetRoot(const std::string& r) { gRoot = r; }
std::string assetPath(const std::string& r) {      // working directory first (installed package), then the source tree
    if (gRoot.empty()) { FILE* f = fopen("assets/world/terrain.bin", "rb"); gRoot = f ? "." : ASSET_ROOT; if (f) fclose(f); }
    return gRoot + "/" + r;
}
bool readFile(const std::string& path, std::vector<uint8_t>& out) {
    FILE* f = fopen(path.c_str(), "rb"); if (!f) return false;
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET); out.resize(n); size_t r = n ? fread(out.data(), 1, n, f) : 0; fclose(f); return r == size_t(n);
}
std::string readText(const std::string& p) { std::vector<uint8_t> d; if (!readFile(p, d)) { fprintf(stderr, "cannot read %s\n", p.c_str()); return ""; } return std::string(d.begin(), d.end()); }
void parallelFor(int n, const std::function<void(int)>& fn, int grain) {
#ifdef __EMSCRIPTEN__
    for (int i = 0; i < n; i++) fn(i);
#else
    int T = std::max(1u, std::thread::hardware_concurrency()); if (n <= grain || T == 1) { for (int i = 0; i < n; i++) fn(i); return; }
    std::atomic<int> next{0}; std::vector<std::thread> th;
    auto w = [&] { for (;;) { int a = next.fetch_add(grain); if (a >= n) return; for (int i = a; i < std::min(n, a + grain); i++) fn(i); } };
    for (int t = 1; t < T; t++) th.emplace_back(w);
    w(); for (auto& t : th) t.join();
#endif
}
double nowSeconds() { using namespace std::chrono; return duration<double>(steady_clock::now().time_since_epoch()).count(); }
