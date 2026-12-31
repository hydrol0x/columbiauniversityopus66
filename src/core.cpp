#include "core.h"
#include <chrono>
#include <condition_variable>
#include <fstream>
#include <mutex>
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
#ifdef __EMSCRIPTEN__
// The page holds the files (web/loader.js) and hands each over when it is asked for: what is read only once does not lie in memory twice.
#include <emscripten.h>
EM_JS(int, pageSize, (const char* name), { const d = Module.file(UTF8ToString(name)); return d ? d.length : -1; });
EM_JS(void, pageTake, (const char* name, uint8_t* to), { const n = UTF8ToString(name); HEAPU8.set(Module.file(n), to >>> 0); Module.taken(n); });
void setAssetRoot(const std::string&) {}
std::string assetPath(const std::string& r) { return r; }
bool readFile(const std::string& path, std::vector<uint8_t>& out) { const int n = pageSize(path.c_str()); if (n < 0) return false; out.resize(size_t(n)); if (n) pageTake(path.c_str(), out.data()); return true; }
#else
void setAssetRoot(const std::string& r) { gRoot = r; }
std::string assetPath(const std::string& r) {      // working directory first (installed package), then the source tree
    if (gRoot.empty()) { FILE* f = fopen("assets/world/terrain.bin", "rb"); gRoot = f ? "." : ASSET_ROOT; if (f) fclose(f); }
    return gRoot + "/" + r;
}
static std::atomic<uint64_t> gReadBytes{0}, gReadMicros{0}, gReadFiles{0}; void readSoFar(double& mb, double& seconds, double& files) { mb = double(gReadBytes) * 1e-6; seconds = double(gReadMicros) * 1e-6; files = double(gReadFiles); }      // by all threads together, for the log of the start
bool readFile(const std::string& path, std::vector<uint8_t>& out) {
    struct Clock { double t = nowSeconds(); size_t n = 0; ~Clock() { gReadFiles++; gReadBytes += n; gReadMicros += uint64_t((nowSeconds() - t) * 1e6); } } clock; FILE* f = fopen(path.c_str(), "rb"); if (!f) return false;
    fseek(f, 0, SEEK_END); const long n = ftell(f); if (n < 0 || n == 0x7fffffffffffffffL) { fclose(f); return false; } /* a folder */ fseek(f, 0, SEEK_SET); out.resize(size_t(n)); size_t r = n ? fread(out.data(), 1, n, f) : 0; fclose(f); clock.n = r; return r == size_t(n);
}
#endif
std::string readText(const std::string& p) { std::vector<uint8_t> d; if (!readFile(p, d)) { fprintf(stderr, "cannot read %s\n", p.c_str()); return ""; } return std::string(d.begin(), d.end()); }
// The helpers are started once and sleep between calls: starting a thread for every core in every frame took longer than the work it was for.
#ifndef __EMSCRIPTEN__
namespace {
struct Pool {
    std::mutex call, m; std::condition_variable go, done; const std::function<void()>* job = nullptr; int open = 0, busy = 0;      // open: how many helpers may still join the present job
    explicit Pool(int helpers) { for (int t = 0; t < helpers; t++) std::thread([this] { inside() = true; std::unique_lock<std::mutex> l(m); for (;;) { go.wait(l, [this] { return open > 0; }); open--; busy++; const std::function<void()>* j = job; l.unlock(); (*j)(); l.lock(); if (!--busy) done.notify_one(); } }).detach(); }
    static bool& inside() { static thread_local bool in = false; return in; }
    void run(const std::function<void()>& j, int helpers) {
        { std::lock_guard<std::mutex> l(m); job = &j; open = helpers; } if (helpers > 4) go.notify_all(); else for (int k = 0; k < helpers; k++) go.notify_one();
        inside() = true; j(); inside() = false; std::unique_lock<std::mutex> l(m); open = 0; done.wait(l, [this] { return !busy; });
    }
};
}
#endif
// A rented machine may show 128 processors and grant 18: more helpers than that are not faster, they get the whole program put to sleep for the rest of every tenth of a second.
int processors() {
    int n = int(std::max(1u, std::thread::hardware_concurrency()));
#ifdef __linux__
    auto num = [](const char* f, long& a, long& b) { FILE* q = fopen(f, "r"); if (!q) return 0; const int k = fscanf(q, "%ld %ld", &a, &b); fclose(q); return k; }; long q = 0, p = 0, x = 0; if (num("/sys/fs/cgroup/cpu.max", q, p) != 2) { q = p = 0; num("/sys/fs/cgroup/cpu/cpu.cfs_quota_us", q, x); num("/sys/fs/cgroup/cpu/cpu.cfs_period_us", p, x); } if (q > 0 && p > 0) n = std::max(1, std::min(n, int((q + p - 1) / p)));
#endif
    return n;
}
void parallelFor(int n, const std::function<void(int)>& fn, int grain) {
#ifdef __EMSCRIPTEN__
    for (int i = 0; i < n; i++) fn(i);
#else
    static const int T = processors(); if (n <= grain || T == 1 || Pool::inside()) { for (int i = 0; i < n; i++) fn(i); return; }
    static Pool& pool = *new Pool(T - 1); std::unique_lock<std::mutex> one(pool.call, std::try_to_lock); if (!one) { for (int i = 0; i < n; i++) fn(i); return; }      // never deleted: the helpers sleep in it until the program ends
    std::atomic<int> next{0}; pool.run([&] { for (;;) { int a = next.fetch_add(grain); if (a >= n) return; for (int i = a; i < std::min(n, a + grain); i++) fn(i); } }, std::min(T - 1, (n + grain - 1) / grain - 1));
#endif
}
double nowSeconds() { using namespace std::chrono; return duration<double>(steady_clock::now().time_since_epoch()).count(); }
