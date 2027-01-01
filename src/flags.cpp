#include "flags.h"
#include "keymap.h"
#include "stb_image_write.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <sys/stat.h>
#include <vector>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
#ifdef _WIN32
#include <direct.h>
#endif
namespace flags {
namespace {
struct File { std::string name, data; };
struct State { bool want = false, on = false, leaving = false; int n = 0; float back = 0; std::string text, view, about, news, path, list; std::vector<File> files; std::string shot; } S;
uint32_t crc(const std::string& d) { static uint32_t T[256]; if (!T[1]) for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320u ^ (c >> 1) : c >> 1; T[i] = c; } uint32_t c = ~0u; for (unsigned char b : d) c = T[(c ^ b) & 255] ^ (c >> 8); return ~c; }
void put(std::string& o, uint32_t v, int n) { for (int k = 0; k < n; k++) o += char(v >> (8 * k)); }
// A zip whose files are only laid in, not pressed: the pictures are JPEG already.
bool zip(const std::string& path, const std::vector<File>& F) {
    std::string o, dir; const time_t t = time(nullptr); const tm* l = localtime(&t); const uint32_t hm = uint32_t(l->tm_hour << 11 | l->tm_min << 5 | l->tm_sec / 2), day = uint32_t((l->tm_year - 80) << 9 | (l->tm_mon + 1) << 5 | l->tm_mday);
    for (auto& f : F) {
        const uint32_t c = crc(f.data), at = uint32_t(o.size()), n = uint32_t(f.data.size()), m = uint32_t(f.name.size()); auto head = [&](std::string& q) { put(q, 20, 2); put(q, 0, 4); put(q, hm, 2); put(q, day, 2); put(q, c, 4); put(q, n, 4); put(q, n, 4); put(q, m, 2); put(q, 0, 2); };
        put(o, 0x04034b50, 4); head(o); o += f.name; o += f.data; put(dir, 0x02014b50, 4); put(dir, 20, 2); head(dir); put(dir, 0, 2); put(dir, 0, 2); put(dir, 0, 2); put(dir, 0, 4); put(dir, at, 4); dir += f.name;
    }
    const uint32_t at = uint32_t(o.size()), n = uint32_t(F.size()); o += dir; put(o, 0x06054b50, 4); put(o, 0, 4); put(o, n, 2); put(o, n, 2); put(o, uint32_t(dir.size()), 4); put(o, at, 4); put(o, 0, 2);
#ifdef __EMSCRIPTEN__      // in a browser it is a download: each holds all flags of the walk so far
    EM_ASM({ const u = URL.createObjectURL(new Blob([HEAPU8.slice($1 >>> 0, ($1 >>> 0) + $2)], ({type: 'application/zip'}))); const l = document.createElement('a'); l.href = u; l.download = UTF8ToString($0); l.click(); setTimeout(function() { URL.revokeObjectURL(u); }, 60000); }, path.c_str(), o.data(), int(o.size())); return true;
#endif
    const std::string tmp = path + ".part"; FILE* f = fopen(tmp.c_str(), "wb"); if (!f) return false; const bool ok = fwrite(o.data(), 1, o.size(), f) == o.size(); if (fclose(f) != 0 || !ok) return false; remove(path.c_str()); return rename(tmp.c_str(), path.c_str()) == 0;      // the old one stays until the new one is whole
}
std::string state() {      // which state of the program this is
#ifdef __EMSCRIPTEN__
    char* q = (char*)EM_ASM_PTR({ return stringToNewUTF8(Module.program || '?'); }); const std::string p0 = q; free(q); return p0;
#endif
    char b[256] = ""; std::string s; if (FILE* f = fopen(".git/HEAD", "r")) { if (fgets(b, sizeof b, f)) s = b; fclose(f); } while (!s.empty() && s.back() < 33) s.pop_back(); if (s.compare(0, 5, "ref: ")) return s.empty() ? "?" : s.substr(0, 10);
    const std::string p = ".git/" + s.substr(5); s = "?"; if (FILE* f = fopen(p.c_str(), "r")) { if (fgets(b, sizeof b, f)) s = std::string(b).substr(0, 10); fclose(f); } return s;
}
void keep() {
    char nm[24]; snprintf(nm, sizeof nm, "flag%02d", S.n); if (S.path.empty()) {
#ifdef __EMSCRIPTEN__
        const char* form = "morningside-flags-%Y%m%d-%H%M%S.zip";
#else
        const char* form = "flags/flags-%Y%m%d-%H%M%S.zip";
#endif
#ifdef _WIN32
        _mkdir("flags");
#elif !defined __EMSCRIPTEN__
        mkdir("flags", 0755);
#endif
        const time_t t = time(nullptr); char b[64]; strftime(b, sizeof b, form, localtime(&t)); S.path = b; S.list = "# program " + state() + "\n"; S.files = {{"flags.txt", ""}}; }
    S.list += "# " + std::string(nm) + ": " + (S.text.empty() ? "(no words)" : S.text) + "\n# " + S.about + "\n" + nm + " " + S.view + "\n"; S.files[0].data = S.list; S.files.push_back({std::string(nm) + ".jpg", std::move(S.shot)}); S.shot.clear();
    S.news = zip(S.path, S.files) ? "Flag " + std::to_string(S.n) + " kept in " + S.path : "Could not write " + S.path; printf("%s\n", S.news.c_str());
}
}
void ask() { if (!S.on) S.want = true; }
bool writing() { return S.on; }
std::string line() { return S.text; }
void drop() { if (S.on && !S.leaving) { S.n--; S.shot.clear(); S.news = "Flag dropped"; S.leaving = true; } }
int number() { return S.n; }
std::string news() { std::string s; s.swap(S.news); return s; }
void letter(unsigned c) { if (S.on && !S.leaving && S.back >= 0 && c >= 32 && c < 127 && S.text.size() < 160) S.text += char(c); }
void take(Renderer& R, const World& w, const Camera& c, const std::string& light, int W, int H, unsigned fb) {
    if (!S.want) return; S.want = false; std::vector<uint8_t> px(size_t(W) * H * 4); glBindFramebuffer(GL_READ_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, W, H, GL_RGBA /* WebGL gives no other */, GL_UNSIGNED_BYTE, px.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    const int q = W > 2000 ? 2 : 1, w2 = W / q, h2 = H / q; std::vector<uint8_t> o(size_t(w2) * h2 * 3); for (int y = 0; y < h2; y++) for (int x = 0; x < w2; x++) for (int k = 0; k < 3; k++) { int s = 0; for (int a = 0; a < q * q; a++) s += px[(size_t(H - 1 - y * q - a / q) * W + x * q + a % q) * 4 + k]; o[(size_t(y) * w2 + x) * 3 + k] = uint8_t(s / (q * q)); }
    S.shot.clear(); stbi_flip_vertically_on_write(0); stbi_write_jpg_to_func([](void* to, void* d, int n) { ((std::string*)to)->append((const char*)d, size_t(n)); }, &S.shot, w2, h2, 3, o.data(), 90);
    const float g = w.groundZ(c.p.x, c.p.y), D = 180 / PI; char b[320]; snprintf(b, sizeof b, "%s %.3f %.3f %.3f %.3f %.3f %.3f %.3f", light.c_str(), c.p.x, c.p.y, c.p.z < 10 ? c.p.z - g : c.p.z, c.yaw * D, c.pitch * D, c.fov, c.roll * D); S.view = b;
    snprintf(b, sizeof b, "aims at the middle of the picture, %d x %d", W, H); S.about = b; S.text.clear(); S.on = true; S.leaving = false; S.n++; S.back = -1;
}
void step(GLFWwindow* win, float dt) {
    if (!S.on) return; auto K = [&](int k) { return glfwGetKey(win, k) == GLFW_PRESS; }; const bool enter = K(GLFW_KEY_ENTER) || K(GLFW_KEY_KP_ENTER), esc = K(GLFW_KEY_ESCAPE);
    for (int k = GLFW_KEY_SPACE; k <= GLFW_KEY_LAST; k++) glfwGetKey(win, k);      // the window remembers every key that was struck until it is asked for (GLFW_STICKY_KEYS): the letters of the note must not work the game afterwards
    if (S.back < 0) { if (!K(keymap::at(GLFW_KEY_P))) S.back = 0; return; }      // the P that began it may still be down and repeat itself
    if (S.leaving) { if (!enter && !esc) S.on = false; return; }      // the key that ended it must not open the menu
    if (enter) { keep(); S.leaving = true; } else if (esc) drop();
    if (K(GLFW_KEY_BACKSPACE)) { if (S.back == 0 || S.back > .45f) { if (!S.text.empty()) S.text.pop_back(); if (S.back > .45f) S.back = .40f; } S.back += dt; } else S.back = 0;
}
void show() {
    S.news = S.path.empty() ? "No flags yet: P sets one" : S.path;
#ifdef __EMSCRIPTEN__
    if (!S.path.empty()) zip(S.path, S.files);
#endif
#ifdef __APPLE__
    if (!S.path.empty() && system(("open -R '" + S.path + "'").c_str()) != 0) S.news = S.path;
#endif
}
}
