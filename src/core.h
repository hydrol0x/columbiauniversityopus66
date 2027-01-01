// Math, RNG, noise, JSON, file and threading helpers shared by the whole engine.
#pragma once
#include <cstdlib>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <thread>
#include <vector>
constexpr float PI = 3.14159265358979f;
// By number only like this, v[c]. Never (&v.x)[c]: C++ lets a compiler think that this reads x alone, and the browser's does (the camera sat in the head, shut.cpp); tools/check_shaders.py refuses it
struct vec2 { float x = 0, y = 0; constexpr float operator[](int c) const { return c == 0 ? x : y; } constexpr float& operator[](int c) { return c == 0 ? x : y; } };
struct vec3 { float x = 0, y = 0, z = 0; constexpr float operator[](int c) const { return c == 0 ? x : c == 1 ? y : z; } constexpr float& operator[](int c) { return c == 0 ? x : c == 1 ? y : z; } };
struct vec4 { float x = 0, y = 0, z = 0, w = 0; constexpr float operator[](int c) const { return c == 0 ? x : c == 1 ? y : c == 2 ? z : w; } constexpr float& operator[](int c) { return c == 0 ? x : c == 1 ? y : c == 2 ? z : w; } };
inline vec2 operator+(vec2 a, vec2 b) { return {a.x + b.x, a.y + b.y}; }
inline vec2 operator-(vec2 a, vec2 b) { return {a.x - b.x, a.y - b.y}; }
inline vec2 operator*(vec2 a, float s) { return {a.x * s, a.y * s}; }
inline float dot(vec2 a, vec2 b) { return a.x * b.x + a.y * b.y; }
inline float cross(vec2 a, vec2 b) { return a.x * b.y - a.y * b.x; }
inline float length(vec2 a) { return std::sqrt(dot(a, a)); }
inline vec2 normalize(vec2 a) { float l = length(a); return l > 1e-9f ? a * (1 / l) : vec2{1, 0}; }
inline vec3 operator+(vec3 a, vec3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline vec3 operator-(vec3 a, vec3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline vec3 operator-(vec3 a) { return {-a.x, -a.y, -a.z}; }
inline vec3 operator*(vec3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline vec3 operator*(vec3 a, vec3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline vec3& operator+=(vec3& a, vec3 b) { a = a + b; return a; }
inline float dot(vec3 a, vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline vec3 cross(vec3 a, vec3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float length(vec3 a) { return std::sqrt(dot(a, a)); }
inline vec3 normalize(vec3 a) { float l = length(a); return l > 1e-12f ? a * (1 / l) : vec3{0, 0, 1}; }
inline vec3 vmin(vec3 a, vec3 b) { return {std::min(a.x, b.x), std::min(a.y, b.y), std::min(a.z, b.z)}; }
inline vec3 vmax(vec3 a, vec3 b) { return {std::max(a.x, b.x), std::max(a.y, b.y), std::max(a.z, b.z)}; }
template <class T> inline T mix(T a, T b, float t) { return a * (1 - t) + b * t; }
inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float smoothstep(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
struct mat4 {
    float m[16] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1};     // column major
    float& at(int r, int c) { return m[c * 4 + r]; }
    float at(int r, int c) const { return m[c * 4 + r]; }
};
inline mat4 operator*(const mat4& a, const mat4& b) {
    mat4 r;
    for (int c = 0; c < 4; c++) for (int i = 0; i < 4; i++) { float s = 0; for (int k = 0; k < 4; k++) s += a.at(i, k) * b.at(k, c); r.at(i, c) = s; }
    return r;
}
inline vec4 operator*(const mat4& a, vec4 v) {
    return {a.m[0] * v.x + a.m[4] * v.y + a.m[8] * v.z + a.m[12] * v.w, a.m[1] * v.x + a.m[5] * v.y + a.m[9] * v.z + a.m[13] * v.w,
            a.m[2] * v.x + a.m[6] * v.y + a.m[10] * v.z + a.m[14] * v.w, a.m[3] * v.x + a.m[7] * v.y + a.m[11] * v.z + a.m[15] * v.w};
}
mat4 inverse(const mat4& m);
mat4 perspective(float fovy, float aspect, float n, float f);
mat4 ortho(float l, float r, float b, float t, float n, float f);
mat4 lookDir(vec3 eye, vec3 fwd, vec3 up);

inline float below1(uint32_t h) { const float f = h * (1.f / 4294967296.f); return f < 1 ? f : .99999994f; }      // the 128 highest numbers round up to one, and one times n is a place behind the last
struct Rng {
    uint64_t s;
    explicit Rng(uint64_t seed = 1) : s(seed * 0x9E3779B97F4A7C15ull + 0xD1B54A32D192ED03ull) { next(); next(); }
    uint32_t next() { s ^= s >> 12; s ^= s << 25; s ^= s >> 27; return uint32_t((s * 0x2545F4914F6CDD1Dull) >> 32); }
    float f() { return below1(next()); }
    float range(float a, float b) { return a + (b - a) * f(); }
    int i(int n) { return int(next() % uint32_t(n)); }
    float gauss() { return std::sqrt(-2 * std::log(1 - f() * .9999f)) * std::cos(2 * PI * f()); }
};
// Numbers that belong to a place (to the millimetre): what is strewn along one edge or over one triangle stays where it lies when something is changed elsewhere, and with it the files of the cooked world
inline Rng rngAt(uint64_t seed, float x, float y, float z = 0, float w = 0) { uint64_t h = seed * 0x9E3779B97F4A7C15ull; for (float q : {x, y, z, w}) { h ^= uint64_t(int64_t(std::llround(double(q) * 1000))); h *= 0xBF58476D1CE4E5B9ull; h ^= h >> 31; } return Rng(h); }
inline uint32_t hash2(int x, int y) { uint32_t h = uint32_t(x) * 374761393u + uint32_t(y) * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
inline float hashf(int x, int y) { return below1(hash2(x, y)); }
float noise2(float x, float y);          // value noise 0..1
float fbm2(float x, float y, int oct);

struct Json {                            // small immutable JSON tree
    enum T { Null, Bool, Num, Str, Arr, Obj } t = Null;
    double n = 0; std::string s; std::vector<Json> a; std::vector<std::pair<std::string, Json>> o;
    const Json& operator[](size_t i) const { return a[i]; }
    const Json& operator[](int i) const { return a[size_t(i)]; }
    const Json& operator[](const char* k) const { static Json nul; for (auto& p : o) if (p.first == k) return p.second; return nul; }
    bool has(const char* k) const { for (auto& p : o) if (p.first == k) return true; return false; }
    float f(float d = 0) const { return t == Num ? float(n) : t == Bool ? float(n) : d; }
    size_t size() const { return t == Arr ? a.size() : o.size(); }
    static Json parse(const std::string& s);
};
std::string assetPath(const std::string& rel);     // resolves against the asset root
void setAssetRoot(const std::string& r);
bool readFile(const std::string& path, std::vector<uint8_t>& out);
std::string readText(const std::string& path);
int processors(); void parallelFor(int n, const std::function<void(int)>& fn, int grain = 1);
double nowSeconds();

struct Reader {                          // little-endian cursor over a loaded file
    std::vector<uint8_t> d; size_t p = 0;
    template <class T> T get() { T v{}; if (p + sizeof(T) <= d.size()) memcpy(&v, &d[p], sizeof(T)); p += sizeof(T); return v; }
    std::string str() { const size_t n = get<uint8_t>(); if (p + n > d.size()) { p = d.size(); return ""; } std::string s((const char*)d.data() + p, n); p += n; return s; }
    template <class T> bool many(std::vector<T>& v, int n) {      // n more of them behind those that are there; false, and none, if the file is cut short
        if (n < 0 || p > d.size() || size_t(n) > (d.size() - p) / sizeof(T)) { p = d.size(); return false; } if (n) { const size_t at = v.size(); v.resize(at + size_t(n)); memcpy((void*)&v[at], &d[p], size_t(n) * sizeof(T)); p += size_t(n) * sizeof(T); } return true;
    }
};
