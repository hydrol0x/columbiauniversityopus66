#include "render.h"
#include <filesystem>
#include "stb_dxt.h"
#include "stb_image.h"
#include "stb_image_write.h"
extern "C" unsigned char* stbi_zlib_compress(unsigned char* data, int data_len, int* out_len, int quality);
// az: degrees from grid east (+X) counter-clockwise; the street grid is 28.85 degrees off true north.
const Preset kPresets[] = {
    // id        name                      az    el    sun colour (knits*pi)     disc   lamps lit  wet  fog      expo  int  cover base haze  grade            EV range season
    {"overcast", "Overcast December", 250, 22, {0, 0, 0}, 0, .013f, .34f, .30f, .00015f, -.38f, 1, .97f, 900, .55f, {.95f, 1.0f, 1.11f}, -9, 9, 0},
    {"golden", "Winter afternoon", 251.f, 16.f, {62, 47, 31}, 1, 0.0f, .22f, .0f, .00028f, -.35f, 1, .215f, 2600, .32f, {1, 1, 1}, -9, 9, 0},
    {"clear", "Clear midday", 281.f, 52.f, {104, 98, 88}, 1, 0.0f, .12f, .0f, .00016f, -.25f, 1, .185f, 1500, .18f, {1, 1, 1}, -9, 9, 1},
    {"dusk", "Dusk, lamps lit", 236.f, -4.2f, {0, 0, 0}, 0, .055f, .50f, .55f, .00017f, -.85f, 1, .30f, 2400, .4f, {1, 1, 1}, -9, 9, 0},
    {"summer", "June morning", 20.f, 30.f, {84, 74, 60}, 1, 0.0f, .12f, .0f, .00022f, -.40f, 1, .165f, 1800, .3f, {1, 1, 1}, -9, 9, 1},
    // second half of the tour: the same overcast sky an hour later, blue and weak, so that the lamps begin to tell
    {"evening", "Blue hour after the overcast", 250, 22, {0, 0, 0}, 0, .013f, .40f, .30f, .00015f, -.60f, 1.8f, .97f, 900, .55f, {.95f, 1.0f, 1.11f}, -9, 9, 0, "overcast", {.20f, .345f, .56f}},
};
const int kPresetCount = int(sizeof(kPresets) / sizeof(kPresets[0]));
vec3 sunDirOf(const Preset& p) { float a = p.az * PI / 180, e = p.el * PI / 180; return {std::cos(e) * std::cos(a), std::cos(e) * std::sin(a), std::sin(e)}; }
uint32_t rgb9e5(vec3 c) { float m = std::max(c.x, std::max(c.y, c.z)); if (m < 1e-6f) return 0; int e; std::frexp(m, &e); e = std::max(e, -15); float s = std::ldexp(1.f, 9 - e); int mm = int(m * s + .5f); if (mm > 511) { e++; s *= .5f; } auto q = [&](float f) { return uint32_t(clampf(f * s + .5f, 0, 511)); }; return q(c.x) | q(c.y) << 9 | q(c.z) << 18 | uint32_t(e + 15) << 27; }
vec3 unrgb9e5(uint32_t v) { float s = std::ldexp(1.f, int(v >> 27) - 24); return {(v & 511) * s, (v >> 9 & 511) * s, (v >> 18 & 511) * s}; }
bool packWrite(const std::string& path, const std::vector<uint8_t>& raw, int st) {   // planar + delta + deflate
    std::vector<uint8_t> t(raw.size()); size_t n = raw.size() / st; for (int k = 0; k < st; k++) for (size_t i = 0; i < n; i++) t[k * n + i] = uint8_t(raw[i * st + k] - (i ? raw[(i - 1) * st + k] : 0));
    int len = 0; uint8_t* z = stbi_zlib_compress(t.data(), int(t.size()), &len, 9); FILE* f = fopen(path.c_str(), "wb"); if (!f || !z) return false; uint32_t h[2] = {uint32_t(raw.size()), uint32_t(st)}; fwrite(h, 4, 2, f); fwrite(z, 1, len, f); fclose(f); free(z); return true;
}
bool packRead(const std::string& path, std::vector<uint8_t>& raw) {
    std::vector<uint8_t> d; if (!readFile(path, d) || d.size() < 8) return false; uint32_t h[2]; memcpy(h, d.data(), 8); int len = 0; char* t = stbi_zlib_decode_malloc((char*)d.data() + 8, int(d.size() - 8), &len); if (!t || len != int(h[0])) return false;
    raw.resize(h[0]); size_t st = h[1], n = h[0] / st; for (size_t k = 0; k < st; k++) { uint8_t a = 0; for (size_t i = 0; i < n; i++) { a = uint8_t(a + uint8_t(t[k * n + i])); raw[i * st + k] = a; } } free(t); return true;
}
bool saveVolume(const std::string& p, const Volume& v) { std::vector<uint8_t> r(48 + v.S.size() * 3); int h[3] = {v.nx, v.ny, v.nz}; memcpy(&r[0], h, 12); memcpy(&r[12], &v.org, 12); memcpy(&r[24], &v.cell, 12); memcpy(&r[48], v.S.data(), v.S.size()); memcpy(&r[48 + v.S.size()], v.D.data(), v.S.size()); memcpy(&r[48 + 2 * v.S.size()], v.B.data(), v.S.size()); return packWrite(p, r, 4); }
bool loadVolume(const std::string& p, Volume& v) { std::vector<uint8_t> r; if (!packRead(p, r) || r.size() < 48) return false; int h[3]; memcpy(h, &r[0], 12); v.nx = h[0]; v.ny = h[1]; v.nz = h[2]; memcpy(&v.org, &r[12], 12); memcpy(&v.cell, &r[24], 12); size_t n = size_t(v.nx) * v.ny * v.nz; if (r.size() != 48 + n * 12) return false; v.S.assign(&r[48], &r[48] + n * 4); v.D.assign(&r[48 + n * 4], &r[48 + n * 4] + n * 4); v.B.resize(n); memcpy(v.B.data(), &r[48 + n * 8], n * 4); return true; }
