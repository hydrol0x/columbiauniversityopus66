#include <future>
#ifdef __linux__
#include <malloc.h>
#elif defined(__APPLE__)
#include <malloc/malloc.h>
#endif
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
#include <mutex>
#include "behind.h"
#include "cooked.h"
#include "soles.h"
#include "press.h"
#include "stow.h"
#include "tree_walls.h"
#include "owneyes.h"
#include "kept.h"
#include "render.h"
#include "pace.h"
#include <set>
static const float gVeilK = getenv("VEILK") ? float(atof(getenv("VEILK"))) : 1.6f;
namespace Unseen { extern bool on; void tell(const World&); }      // lists.cpp
#include "coarse.h"
#include "birds.h"
#include "gear.h"
#include "washed.h"
#include "dogs.h"
#include "aloft.h"
#include "load.h"
#include "traffic.h"
#include "detail.h"
#include "ties.h"
#include "hdr.h"
#include <functional>
#include "fall.h"
#include "fountains.h"
#include "lists.h"
#include "markings.h"
#include "matclass.h"
#include "meter.h"
#include "seasons.h"
#include "sheets.h"
#include "switches.h"
#include "looks.h"
#include "sight.h"
#include "distant.h"
#include "plants.h"
#include "warm.h"
#include "weld.h"
#include <chrono>
#include <filesystem>
#include "skyline.h"
#include "cores.h"
#include "chapel_inside.h"
#include "inside.h"
#include "train.h"
#include "stb_dxt.h"
#include "blocks4.h"
#include "stb_image.h"
#include "stb_image_write.h"
float gFilmed = 0;      // 1: the picture as a telephone would have filmed it: lighter, harder, redder brick, darker corners, grain. A choice in the menu, never the default
extern "C" unsigned char* stbi_zlib_compress(unsigned char* data, int data_len, int* out_len, int quality);
// az: degrees from grid east (+X) counter-clockwise; the street grid is 28.85 degrees off true north.
const Preset kPresets[] = {      // two looks baked from the film of the walk; the others are moments of the free clock (daylight.cpp)
    // id        name                      az    el    sun colour (knits*pi)     disc   lamps lit  wet  fog      expo  int  cover base haze  grade            EV range season
    {"overcast", "Overcast December", 250, 22, {0, 0, 0}, 0, .013f, .52f, 0, .000035f, -.55f, 1, .97f, 900, .55f, {.96f, 1.0f, 1.16f}, -9, 9, 0},
    {"golden", "Golden hour, November", 0, 0, {0, 0, 0}, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, {1, 1, 1}, -9, 9, 0, nullptr, {1, 1, 1}, "at:1103-1545:clear"},
    {"clear", "Clear midday, September", 0, 0, {0, 0, 0}, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, {1, 1, 1}, -9, 9, 0, nullptr, {1, 1, 1}, "at:0925-1230:clear"},
    {"dusk", "Winter dusk", 0, 0, {0, 0, 0}, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, {1, 1, 1}, -9, 9, 0, nullptr, {1, 1, 1}, "at:1222-1655:veil"},
    {"summer", "June afternoon", 0, 0, {0, 0, 0}, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, {1, 1, 1}, -9, 9, 0, nullptr, {1, 1, 1}, "at:0620-1640:fair"},
    // second half of the tour: the same overcast sky an hour later, blue and weak, so that the lamps begin to tell; at .014 the walks by College Walk and South Field are switched on, at .013 not yet
    {"evening", "Blue hour", 250, 22, {0, 0, 0}, 0, .014f, .58f, 0, .00015f, -.68f, 1.8f, .97f, 900, .55f, {.945f, 1.0f, 1.24f}, -9, 9, 0, "overcast", {.212f, .345f, .53f}},
};
const int kPresetCount = int(sizeof(kPresets) / sizeof(kPresets[0]));
vec3 sunDirOf(const Preset& p) { float a = p.az * PI / 180, e = p.el * PI / 180; return {std::cos(e) * std::cos(a), std::cos(e) * std::sin(a), std::sin(e)}; }
uint32_t rgb9e5(vec3 c) { float m = std::max(c.x, std::max(c.y, c.z)); if (m < 1e-6f) return 0; int e; std::frexp(m, &e); e = std::max(e, -15); float s = std::ldexp(1.f, 9 - e); int mm = int(m * s + .5f); if (mm > 511) { e++; s *= .5f; } auto q = [&](float f) { return uint32_t(clampf(f * s + .5f, 0, 511)); }; return q(c.x) | q(c.y) << 9 | q(c.z) << 18 | uint32_t(e + 15) << 27; }
vec3 unrgb9e5(uint32_t v) { float s = std::ldexp(1.f, int(v >> 27) - 24); return {(v & 511) * s, (v >> 9 & 511) * s, (v >> 18 & 511) * s}; }
bool packWrite(const std::string& path, const std::vector<uint8_t>& raw, int st) {   // planar + delta + deflate
    std::vector<uint8_t> t(raw.size()); size_t n = raw.size() / st; for (int k = 0; k < st; k++) for (size_t i = 0; i < n; i++) t[k * n + i] = uint8_t(raw[i * st + k] - (i ? raw[(i - 1) * st + k] : 0));
    int len = 0; uint8_t* z = stbi_zlib_compress(t.data(), int(t.size()), &len, 9); const std::string part = path + ".new"; FILE* f = fopen(part.c_str(), "wb"); if (!f || !z) { if (f) fclose(f); free(z); return false; } uint32_t h[2] = {uint32_t(raw.size()), uint32_t(st)}; bool good = fwrite(h, 4, 2, f) == 2 && fwrite(z, 1, size_t(len), f) == size_t(len); good = fclose(f) == 0 && good; free(z);      // whole or not at all: whoever reads the old file meanwhile keeps it
#ifdef _WIN32
    if (good) remove(path.c_str());
#endif
    if (good && rename(part.c_str(), path.c_str()) == 0) return true; remove(part.c_str()); fprintf(stderr, "%s could not be written\n", path.c_str()); return false;
}
static bool unpack(const std::string& path, std::vector<uint8_t>& raw);
bool packRead(const std::string& path, std::vector<uint8_t>& raw) { bool ok = false; load::away([&] { ok = unpack(path, raw); }); return ok; }      // beside the loading picture, if there is one
static bool unpack(const std::string& path, std::vector<uint8_t>& raw) {
    std::vector<uint8_t> d; if (!readFile(path, d) || d.size() < 8) return false; uint32_t h[2]; memcpy(h, d.data(), 8); if (h[1] >> 31) { if (d.size() != size_t(h[0]) + 8) return false; d.erase(d.begin(), d.begin() + 8); raw.swap(d); return true; } /* a helper of the page has done it (web/loader-worker.js) */ if (!h[1]) return false; int len = 0; char* t = stbi_zlib_decode_malloc((char*)d.data() + 8, int(d.size() - 8), &len); if (!t || len != int(h[0])) { free(t); return false; }
    raw.resize(h[0]); size_t st = h[1], n = h[0] / st; for (size_t k = 0; k < st; k++) { uint8_t a = 0; for (size_t i = 0; i < n; i++) { a = uint8_t(a + uint8_t(t[k * n + i])); raw[i * st + k] = a; } } free(t); return true;
}
// A baked volume is two files: gi<k>_open.pak holds what every light shares (how much sky each point sees, and where), gi<k>_<light>.pak the bounce: its lean at 6 bits an axis,
// its brightness in steps of a sixteenth of a stop, its colour as two shares of the whole at 7 bits. Finer steps are below what the picture shows.
static void volHead(std::vector<uint8_t>& r, const Volume& v) { int h[3] = {v.nx, v.ny, v.nz}; memcpy(&r[0], h, 12); memcpy(&r[12], &v.org, 12); memcpy(&r[24], &v.cell, 12); }
uint8_t coarse(int a, int bits) { const int m = (1 << bits) - 1; return uint8_t((a * m + 127) / 255 * 255 / m); }
void packLight(vec3 c, uint8_t* q) { const float s = c.x + c.y + c.z; const bool dark = s < 2.5e-4f; q[0] = dark ? 0 : uint8_t(clampf(std::round((std::log2(s) + 12) * 16), 1, 255)); q[1] = dark ? 85 : coarse(int(c.x / s * 255 + .5f), 7); q[2] = dark ? 85 : coarse(int(c.z / s * 255 + .5f), 7); }
bool saveVolume(const std::string& stem, const std::string& light, const Volume& v, bool open) {
    const size_t n = v.B.size(); std::vector<uint8_t> a(48 + n * 4), b(48 + n * 6); volHead(a, v); volHead(b, v); for (size_t i = 0; i < n; i++) {
        for (int k = 0; k < 4; k++) a[48 + i * 4 + k] = coarse(v.S[i * 4 + k], k ? 6 : 7); for (int k = 0; k < 3; k++) b[48 + i * 6 + k] = coarse(v.D[i * 4 + k], 6);
        packLight(unrgb9e5(v.B[i]), &b[48 + i * 6 + 3]); }
    return (!open || packWrite(stem + "_open.pak", a, 4)) && packWrite(stem + "_" + light + ".pak", b, 6);
}
bool loadVolume(const std::string& stem, const std::string& light, Volume& v) {
    std::vector<uint8_t> a, b; if (!packRead(stem + "_open.pak", a) || !packRead(stem + "_" + light + ".pak", b) || a.size() < 48 || b.size() < 48 || memcmp(&a[0], &b[0], 36)) return false; int h[3]; memcpy(h, &a[0], 12); v.nx = h[0]; v.ny = h[1]; v.nz = h[2]; memcpy(&v.org, &a[12], 12); memcpy(&v.cell, &a[24], 12);
    const size_t n = size_t(v.nx) * v.ny * v.nz; if (a.size() != 48 + n * 4 || b.size() != 48 + n * 6) return false; v.S.assign(a.begin() + 48, a.end()); lightOf(&b[48], n, v); return true;
}
void lightOf(const uint8_t* b, size_t n, Volume& v) {
    v.D.resize(n * 4); v.B.resize(n); float lum[256]; for (int k = 0; k < 256; k++) lum[k] = k ? std::exp2(k / 16.f - 12) : 0;
    for (size_t i = 0; i < n; i++) { const uint8_t* q = &b[i * 6]; for (int k = 0; k < 3; k++) v.D[i * 4 + k] = q[k]; const float s = lum[q[3]], r = q[4] / 255.f, g = q[5] / 255.f; v.B[i] = rgb9e5({s * r, s * std::max(0.f, 1 - r - g), s * g}); }
}
// ---- setup -----------------------------------------------------------------------
void markPanes(World& w);      // panes.cpp
std::string gShaderDir;      // instead of shaders/, with the line "shaders DIR" of a film
std::string Renderer::source(const std::string& f, int depth) { static const char* const other = getenv("SHADERS"); if (other && gShaderDir.empty()) gShaderDir = other; /* a copy to try things out in, with the line "reload" */ std::string s = readText(!gShaderDir.empty() && std::filesystem::exists(gShaderDir + "/" + f) ? gShaderDir + "/" + f : assetPath("shaders/" + f)), o; size_t p = 0; if (s.empty()) fprintf(stderr, "missing shader %s\n", f.c_str()); if (f == "grime.glsl" && getenv("NOGRIME")) o = "#define NOGRIME\n"; if (f == "grime.glsl" && getenv("TESTRAIN")) o += "#define RAIN " + std::string(getenv("TESTRAIN")) + "\n"; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); std::string l = s.substr(p, e - p); if (l.rfind("#include \"", 0) == 0 && depth < 4) o += source(l.substr(10, l.rfind('"') - 10), depth + 1); else {
#ifdef __EMSCRIPTEN__
        l.erase(std::min(l.size(), l.find("//")));      // notes are for people: the driver of a browser reads the whole text again and again
#endif
        o += l + "\n"; } p = e + 1; } return o; }
static const struct { const char* n; int m; } kIds[] = {          // material numbers the shaders ask for by name
#define ID(name, mat) {#name, mat},
#include "shader_ids.inc"
#ifndef GL_DEPTH_CLAMP
#define GL_DEPTH_CLAMP 0x864F      // EXT_depth_clamp in a browser
#endif
#undef ID
};
// Compiling the big surface shader takes seconds, so drivers that can hand out a finished program get it back at the next start, under a hash of its text and of the driver's name.
std::string cacheDir(); static uint64_t hashBytes(uint64_t h, const std::vector<uint8_t>& d);
static std::string progFile(const std::string& text) {
#ifdef __EMSCRIPTEN__
    return "";
#else
    static int can = -1; static std::string drv; if (can < 0) { GLint n = 0; glGetIntegerv(GL_NUM_PROGRAM_BINARY_FORMATS, &n); glWell("programs and textures"); can = n > 0 && !getenv("NOPROGCACHE"); for (GLenum e : {GL_VENDOR, GL_RENDERER, GL_VERSION}) if (auto* c = (const char*)glGetString(e)) drv += c; } if (!can || cacheDir().empty()) return "";
    const std::string all = drv + text; char nm[40]; snprintf(nm, sizeof nm, "/%016llx.prog", (unsigned long long)hashBytes(14695981039346656037ull, std::vector<uint8_t>(all.begin(), all.end()))); return cacheDir() + nm;
#endif
}
// What is kept on disk between starts ends in sixteen bytes that say what it should be: a mark, its size and a hash. A file that a stopped start, a full disk or a crash left broken is thrown away and made anew. It is written under
// another name first, so that a second copy of the program never reads half of it.
static const uint32_t KEPT = 0x3153474Du;
static void putFile(const std::string& path, const std::vector<uint8_t>& d) {
    static std::atomic<uint32_t> nth{0}; const std::string t = path + "." + std::to_string(uint64_t(std::chrono::system_clock::now().time_since_epoch().count())) + "_" + std::to_string(nth++) + ".part"; FILE* f = fopen(t.c_str(), "wb"); if (!f) return;
    const uint64_t h = hashBytes(KEPT, d); const uint32_t end[4] = {KEPT, uint32_t(d.size()), uint32_t(h), uint32_t(h >> 32)}; bool ok = fwrite(d.data(), 1, d.size(), f) == d.size() && fwrite(end, 4, 4, f) == 4; ok &= fclose(f) == 0; std::error_code ec; if (ok) std::filesystem::rename(t, path, ec); if (!ok || ec) std::filesystem::remove(t, ec);
}
static bool getFile(const std::string& path, std::vector<uint8_t>& d, size_t plain = 0) {      // plain: a file of just this size without the sixteen bytes is an older one, and good
    if (!readFile(path, d)) return false; if (plain && d.size() == plain) return true; uint32_t end[4]; if (d.size() > 16) { memcpy(end, &d[d.size() - 16], 16); d.resize(d.size() - 16); const uint64_t h = hashBytes(KEPT, d); if (end[0] == KEPT && end[1] == uint32_t(d.size()) && end[2] == uint32_t(h) && end[3] == uint32_t(h >> 32)) return true; }
    std::error_code ec; std::filesystem::remove(path, ec); d.clear(); return false;
}
// Every program that was made, for --start-times: how long the driver took to make it and, where that was measured (warm.cpp, warmStill), to draw with it for the first time. Many drivers, Apple's among them, do the real work only then.
struct Made { GLuint id; std::string vs, fs, def; /* for remake() */ double made = 0, drawn = 0; size_t bytes = 0; bool kept = false, first = true /* before the first picture */; std::string what() const { std::string d = def; for (size_t k; (k = d.find("#define ")) != std::string::npos;) d.erase(k, 8); for (char& c : d) if (c == '\n') c = ' '; return fs + " " + d; } }; static std::vector<Made> gMade; static std::mutex gMadeDoor;
void progDrawn(GLuint id, double s) { std::lock_guard<std::mutex> l(gMadeDoor); for (auto& m : gMade) if (m.id == id) m.drawn = s; }
void progTable(const char* when) {
    if (!load::table) return; std::lock_guard<std::mutex> l(gMadeDoor); std::vector<Made> v = gMade; double sum = 0, first = 0; size_t n = 0, kept = 0; for (auto& m : gMade) { sum += m.made + m.drawn; kept += m.kept; if (m.first) first += m.made + m.drawn, n++; m.first = false; } std::sort(v.begin(), v.end(), [](const Made& a, const Made& b) { return a.made + a.drawn > b.made + b.drawn; });
    printf("\nprograms, %s: %zu made so far in %.1f s of work, %zu of them read from the disk; %zu new since the last table, %.1f s\n   made  first drawn  text\n", when, v.size(), sum, kept, n, first); for (auto& m : v) if (m.first) printf("%6.2f s %8.2f s %5zu KB  %s%s\n", m.made, m.drawn, m.bytes / 1024, m.what().c_str(), m.kept ? " (from the disk)" : ""); fflush(stdout);
}
static void dropProg(GLuint id) { if (!id) return; glDeleteProgram(id); std::lock_guard<std::mutex> l(gMadeDoor); gMade.erase(std::remove_if(gMade.begin(), gMade.end(), [&](const Made& m) { return m.id == id; }), gMade.end()); }
void forgetProg(GLuint id) { dropProg(id); } bool instMap();      // lists.cpp
// In a browser all programs are handed to the driver first and asked about later (KHR_parallel_shader_compile): it then compiles several beside each other and beside the page. Whoever needs one before that waits for this one alone.
#define COMPLETION_STATUS 0x91B1
struct Asked { GLuint id, sh[2]; std::string name, text[2]; int takes = 0; bool later = false /* the door does not wait for it */, sent = false, drawn = false /* oneMore */; }; static std::vector<Asked> gAsked; static size_t gAskedAll = 0; static bool gAtOnce = false, gLaterToo = false /* the door has all it needs: now those that nobody waits for */, gStill = false /* all of them are being made anew: no picture before that is over */; int Renderer::remade = 0;
static std::string tierDefs(int shadow) { return "#define TIER " + std::to_string(tierNow()) + "\n#define SMN " + std::to_string(shadow) + ".\n" + (gCan.shares ? "#define SHARES\n" : "") + (gCan.once ? "#define ONCE\n" : "") + lookDefs(); }
static std::vector<GLuint> gBad; bool progBad(GLuint id) { return std::find(gBad.begin(), gBad.end(), id) != gBad.end(); }      // those that draw nothing
bool oneHour = false;      // for comparing: the program that knows every hour draws them all
static void told(const Asked& a) {      // the driver has finished with it
    gBad.erase(std::remove(gBad.begin(), gBad.end(), a.id), gBad.end()); /* numbers are used again */ GLint ok = 0; glGetProgramiv(a.id, GL_LINK_STATUS, &ok); char log[4096]; if (ok && gCan.shares) { log[0] = 0; glGetProgramInfoLog(a.id, sizeof log, nullptr, log); if (strstr(log, "failed with skip optimization")) fprintf(stderr, "%s: refused by Direct3D, nothing will be drawn with it: %.600s\n", a.name.c_str(), log), gBad.push_back(a.id); } /* the browser calls such a program well */ if (ok) return; gBad.push_back(a.id); for (int k = 0; k < 2; k++) { GLint good = 0; glGetShaderiv(a.sh[k], GL_COMPILE_STATUS, &good); if (!good) { log[0] = 0; glGetShaderInfoLog(a.sh[k], sizeof log, nullptr, log); fprintf(stderr, "%s, %s:\n%.1800s\n", a.name.c_str(), k ? "pixels" : "corners", log); } }
    log[0] = 0; glGetProgramInfoLog(a.id, sizeof log, nullptr, log); fprintf(stderr, "link %s: %.900s\n", a.name.c_str(), log);
}
// On Windows a program takes the compiler of Direct3D seconds and a hundred megabytes: while the world is put together only two fewer than the processor has threads, six at most, are handed over at a time. From the first picture on each goes at once.
static void hand(Asked& a) { a.sent = true; for (int k = 0; k < 2; k++) { a.sh[k] = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); const char* c = a.text[k].c_str(); glShaderSource(a.sh[k], 1, &c, nullptr); glCompileShader(a.sh[k]); glAttachShader(a.id, a.sh[k]); std::string().swap(a.text[k]); } glLinkProgram(a.id); }
// The longest first, so that at the end none is waited for alone. Seconds as in matclass.cpp, where the shares have theirs; 0: over at once, in the order of asking.
static int takes(const char* fs, const std::string& def) {
    static const struct { const char *fs, *def; int s; } T[] = {{"gbuffer.frag", "KIND 3\n", 26}, {"light.frag", "PART 1\n", 30}, {"light.frag", "PART 2\n", 14}, {"gbuffer.frag", "KIND 1\n", 8}, {"glass.frag", "PANES 2\n", 10}, {"glass.frag", "PANES 3\n", 7}, {"glass.frag", "", 3}, {"mirror.frag", "", 5}, {"soak.frag", "", 5}, {"inside.frag", "", 5}, {"carglass.frag", "", 2}};
    if (const size_t at = def.find("#define TAKES "); at != std::string::npos) return atoi(def.c_str() + at + 14); for (auto& t : T) if (!strcmp(t.fs, fs) && def.find(t.def) != std::string::npos) return t.s; return 0;
}
// Vehicles take the longest but two, and at the gate none is in sight: their programs come last, one enters without them, and until they are made drawInst leaves out what they draw. Only for Direct3D, where the driver says when it is done.
bool gAskLater = false;      // what is asked for now is for later (warmFirst)
static bool mayWait(const char* fs, const std::string& def) { if (gAskLater) return true; return gCan.shares && gCan.parallel && def.find("#define KIND 3\n") != std::string::npos && (!strcmp(fs, "gbuffer.frag") || !strcmp(fs, "carglass.frag") || !strcmp(fs, "carshade.frag")); }
#ifdef __EMSCRIPTEN__
static WebMark gMark; static bool gBegin = true; static int gMadeSo = 0;
#endif
static void handSome() {
#ifdef __EMSCRIPTEN__
    if (oneByOne()) { Asked* next = nullptr; for (auto& a : gAsked) if (a.sent) return; else if (!next || next->later > a.later) next = &a; if (next && gBegin) hand(*next), gMark.set(); return; }
#endif
    static size_t most = 0; if (!most) {
#ifdef __EMSCRIPTEN__
        most = size_t(EM_ASM_INT({ return Math.max(2, Math.min(6, (navigator.hardwareConcurrency || 4) - 2)); }));
#else
        most = 4;
#endif
    }
    size_t n = 0; for (auto& a : gAsked) n += a.sent; if (gAtOnce || !gCan.shares || !gCan.parallel) { for (auto& a : gAsked) if (!a.sent) hand(a); return; }
    for (; n < most; n++) { Asked* next = nullptr; for (auto& a : gAsked) if (!a.sent && (!a.later || gLaterToo) && (!next || (a.later != next->later ? next->later : a.takes > next->takes))) next = &a; if (!next) break; hand(*next); }
}
void needProg(GLuint id) { for (auto& a : gAsked) if (a.id == id && !a.sent) hand(a); }      // whoever asks a program for something cannot wait for its turn
bool stillMaking(unsigned id) { for (auto& a : gAsked) if (a.id == id) return true; return false; }
int laterLeft() { int n = 0; for (auto& a : gAsked) n += a.later; return n; } int askedLeft() { return int(gAsked.size()) - laterLeft(); }
#ifdef __EMSCRIPTEN__
// Where the driver does not work beside the page (oneByOne) whatever asks the card something waits until the program that it is at is made, and Android's Chrome ends the whole thing when one of them gives no sign for fifteen seconds. So there is never more than one on
// its way: made, and once the card is through with that, which a mark tells, drawn with for the first time, nothing that one could see, for many a driver does the rest of its work only then; once it is through with that too, the next. begin: the next may be begun
void warmDraw(GLuint id);      // warm.cpp
bool Renderer::oneMore(bool begin) {
    gBegin = begin; if (!gMark.past()) return true; for (size_t k = 0; k < gAsked.size(); k++) if (Asked& a = gAsked[k]; a.sent) { if (!a.drawn) { a.drawn = true; told(a); for (GLuint s : a.sh) glDetachShader(a.id, s), glDeleteShader(s); if (!progBad(a.id)) warmDraw(a.id); gMark.set(); return true; } gAsked.erase(gAsked.begin() + long(k)); gMadeSo++; break; }
    handSome(); return !gAsked.empty();
}
void madeSo(int& n, int& of, bool& now) { n = gMadeSo; of = n + int(gAsked.size()); now = false; for (auto& a : gAsked) now |= a.sent; }      // of how many that have been asked for; one is on its way
#endif
float Renderer::compiled() {
    if (oneByOne()) { const size_t left = size_t(askedLeft()); return left ? 1 - float(left) / float(std::max(gAskedAll, left) + 1) : 1; }      // oneMore brings them on, once in each turn and not in the middle of a picture
    handSome(); for (size_t k = 0; k < gAsked.size();) { if (!gAsked[k].sent) { k++; continue; } GLint done = 1; if (gCan.parallel) glGetProgramiv(gAsked[k].id, COMPLETION_STATUS, &done); if (!done) { k++; continue; } told(gAsked[k]); for (GLuint s : gAsked[k].sh) glDetachShader(gAsked[k].id, s), glDeleteShader(s); gAsked.erase(gAsked.begin() + long(k)); if (!gCan.parallel) break; }
    handSome(); const size_t left = size_t(askedLeft()); if (!left) { gAskedAll = 0; return 1; } return 1 - float(left) / float(std::max(gAskedAll, left) + 1);
}
void Renderer::atOnce() { gAtOnce = gLaterToo = true; }
void laterToo() { gLaterToo = true; handSome(); }
bool Renderer::making() { if (!gStill) return false; if (compiled() < 1) return true; gStill = false; gAtOnce = true; return false; }      // to draw with a program that is not finished would hold up the whole graphics process of the browser, on Windows for so long that it is ended
bool Renderer::canSplit() const { return web ? gCan.parallel : !getenv("NOSPLIT"); }
std::string Renderer::lightDef() const { return std::string(getenv("LIGHTDEF") ? "#define " + std::string(getenv("LIGHTDEF")) + "\n" : "") + (sunWay ? "#define SUNWAY\n" : "") + (gCan.half ? "#define HALFMAPS\n" : ""); }      // SUNWAY: for a sun that is under way there are two of the nearest shadow maps (sunmaps.cpp). A native program knows nothing of it until the clock is set going, and draws what it always drew
void Renderer::sunSetsOut() { if (sunWay) return; sunWay = true; if (web) dropHours(); if (pLight.id) buildLight(); }
void Renderer::remake() {      // the same programs with new text: whoever holds one keeps its number
    if (gMade.empty()) return; if (web) dropHours();      /* nobody waits for these: they come again while one walks */ if (!web) { warmEnd(); late = false; }      /* what the other thread was at would come with the old text */ compiled(); if (web && gCan.shares) gStill = true, gAtOnce = false; const std::vector<Made> all = gMade; gMade.clear(); GLint was = 0; glGetIntegerv(GL_CURRENT_PROGRAM, &was); glUseProgram(0); for (auto& m : all) build(m.vs.c_str(), m.fs.c_str(), m.def, m.id); remade++; (void)was;
    if (shadowTex) { shadowMaps(); freeLamps(); } for (GLuint t : {texAlb, texNrm}) if (t) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, t); glTexParameterf(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_ANISOTROPY_EXT, std::min(gQ.aniso, gCan.aniso)); }
    if (split && web) late = true, warmLater(); again(); if (W) { const float a = ask; resize(W, H, a); }
}
bool warmMade(const char* vs, const char* fs, const std::string& def, Renderer::Prog& p);      // warm.cpp
// Direct3D 11 (gCan.shares): ANGLE lets a program be made for its first target only and once more, while everything waits, when it first draws into several. So what draws surfaces puts all it has to say into one target of four
// whole numbers, exactly as the three pictures would have kept it, and unpack.frag lays it out.
static std::string single(std::string s, bool soak) {
    static const std::string OUT = "layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;"; static const std::string TWO = "layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;", THIRD = " layout(location = 2) out vec4 o2;";
    size_t at = s.find(OUT); const bool two = at == std::string::npos && soak; if (two && (at = s.find(TWO)) != std::string::npos) s.insert(at + TWO.size(), THIRD); if (at == std::string::npos) return s;      // soak.frag has two, and the third stays empty. Others with two draw into two
    s.replace(at, OUT.size(), std::string("layout(location = 0) out uvec4 oAll; vec4 o0, o1, o2") + (two ? " = vec4(0.)" : "") + ";\nvoid allInOne() { uvec4 a = uvec4(clamp(o0, 0., 1.) * 255. + .5), b = uvec4(clamp(o1, 0., 1.) * vec4(1023., 1023., 1023., 3.) + .5); oAll = uvec4(a.x | a.y << 8 | a.z << 16 | a.w << 24, b.x | b.y << 10 | b.z << 20 | b.w << 30, packHalf2x16(o2.xy), packHalf2x16(o2.zw)); }\n");
    for (size_t from = at; (from = s.find("void main()", from)) != std::string::npos;) {      // a file may have several, one for each of its #ifs
        const size_t b = s.find('{', from); size_t e = b, d = 0; for (; e < s.size(); e++) if (s[e] == '{') d++; else if (s[e] == '}' && !--d) break;
        std::string m = s.substr(b, e - b); for (size_t k = 0; (k = m.find("return;", k)) != std::string::npos; k += 27) m.replace(k, 7, "{ allInOne(); return; }    "); m += " allInOne(); "; s = s.substr(0, b) + m + s.substr(e); from = b + m.size();
    }
    return s;
}
Renderer::Prog Renderer::build(const char* vs, const char* fs, const std::string& def, GLuint old) { Prog p; return !old && warmMade(vs, fs, def, p) ? p : make(vs, fs, def, old); }
Renderer::Prog Renderer::make(const char* vs, const char* fs, const std::string& def, GLuint old) {
    const auto note = [&](GLuint id, double sec, size_t bytes, bool kept) { std::lock_guard<std::mutex> l(gMadeDoor); gMade.push_back({id, vs, fs, def, sec, 0, bytes, kept, true}); };
    std::string ids = "const int "; for (auto& i : kIds) ids += std::string(&i == kIds ? "" : ",") + i.n + "=" + std::to_string(i.m); ids += ";\n";
    load::pump(); const double t0 = nowSeconds(); Prog p; p.gen = remade; p.id = old ? old : glCreateProgram(); const char* nm[2] = {vs, fs};
    std::string text[2]; for (int k = 0; k < 2; k++) text[k] = std::string(getenv("ES") ? GLSL_ES : GLSL_HEADER) + tierDefs(shadowSize) + (getenv("TRYDEFS") ? std::string("#define ") + getenv("TRYDEFS") + "\n" : "") + (getenv("NOTIES") ? "#define OLDSEAT\n" : "") + def + (k && (!strcmp(fs, "gbuffer.frag") || !strcmp(fs, "grass.frag") || !strcmp(fs, "cover.frag") || !strcmp(fs, "stain.frag") || !strcmp(fs, "print.frag") || !strcmp(fs, "person.frag") || !strcmp(fs, "bird.frag")) ? "#define SURFACE\n" : "") + (k && tierNow() < 2 && (!strcmp(fs, "gbuffer.frag") || !strcmp(fs, "sprig.frag") || !strcmp(fs, "inside.frag")) ? "#define NOISEMAP\n" : "") + ids + source("frame.glsl") + source(nm[k]); if (!strcmp(vs, "gbuffer.vert") && instMap() && def.find("INST") != std::string::npos && def.find("SPRIG") == std::string::npos) { const bool multi = gCan.multi && def.find("KIND 3") == std::string::npos; const size_t at = text[0].find('\n') + 1; text[0].insert(at, std::string(multi ? "#extension GL_ANGLE_multi_draw : require\n" : "")); text[0].insert(text[0].find("#define TIER"), std::string("#define INSTMAP\n") + (multi ? "#define MULTI\n" : "") + (gPacked ? "#define CLOSE\n" : "")); }
    // how the corners lie that this program reads (slabs.h): glass and stains have small buffers of their own, with plain ones
    if (!strcmp(vs, "gbuffer.vert") && def.find("INST") == std::string::npos && (def.find("FARV") != std::string::npos || (gPacked && strcmp(fs, "glass.frag") && strcmp(fs, "stain.frag")))) text[0].insert(text[0].find("#define TIER"), def.find("SHADES") != std::string::npos ? "#define GROUND 3\n" : def.find("FARV") != std::string::npos ? "#define GROUND 2\n" : "#define GROUND 1\n");
    if (!strcmp(fs, "face.frag") && def.find("OWNHEAD") != std::string::npos) for (auto& line : OWN_EYES) if (const size_t at = text[1].find(line[0]); at != std::string::npos) text[1].replace(at, strlen(line[0]), line[1]);
    if (!strcmp(fs, "face.frag") && def.find("OWNHEAD") != std::string::npos) for (const char* pic : {"uSkinC", "uOwn"}) { const std::string was = std::string("texture(") + pic + ", vec3(vUV, float(uTone)))"; if (const size_t at = text[1].find(was); at != std::string::npos) text[1].insert(at + was.size() - 1, ", LODB"); if (const size_t at = text[1].find("put(c.rgb, vX.y, N, rough, 100.5625"); pic[1] == 'O' && at != std::string::npos) { text[1].insert(at + 9, " * uLift * mix(vec3(1.), uSunlit, smoothstep(-.05, .40, dot(N, uSunDir.xyz)))"); text[1].insert(text[1].find("void main()", text[1].find("void eye()")), "uniform float uLift; uniform vec3 uSunlit;\n"); } }      // side A's file stays as it is: its pictures too are looked up for the size that is shown (LODB in frame.glsl)
    // who stands right before the camera behind them fades (Renderer::going): whatever a body is made of goes pixel by pixel, at the very end, for after a discard nobody can ask how far neighbours differ. So do others between the camera and the player, and leaves there (Renderer::clearWay)
    const auto fades = [&](const char* when) { for (size_t at = 0; (at = text[1].find("void main()", at)) != std::string::npos; at += 11) text[1].replace(at, 11, "void drawn()"); /* it returns in many places */ text[1] += std::string("\nvoid main() { drawn(); if (") + when + ") discard; }\n"; text[1].insert(text[1].find("#define TIER"), "#define FADES\n"); };
    if (def.find("SHADOW") == std::string::npos) for (const char* f : {"person.frag", "face.frag", "strand.frag", "ownfar.frag", "hairs.frag"}) if (!strcmp(fs, f)) fades("bodyGoes()");
    if (!strcmp(fs, "sprig.frag") || (!strcmp(fs, "gbuffer.frag") && def.find("#define KIND 2\n") != std::string::npos)) fades("leafGoes(vP, vMat == 14 ? .55 : 1.)");      // 14: the dark mass inside a bush (L_MASS), a black hole to whoever stands in it
    if (!strcmp(fs, "gbuffer.frag") && def.find("#define KIND 1\n") != std::string::npos) fades("leafGoes(vP, 1.4)");      // limbs, less far round
    if (gCan.shares && def.find("SHADOW") == std::string::npos && def.find("MATID") == std::string::npos && strcmp(fs, "print.frag") && strcmp(fs, "water.frag") && strcmp(fs, "unpack.frag") && def.find("SKIN") == std::string::npos && (soakOne() || strcmp(fs, "soak.frag"))) text[1] = single(text[1], !strcmp(fs, "soak.frag"));
    GLint ok = 0; const std::string keep = progFile(text[0] + text[1]); if (const char* e = getenv("DUMPSHADERS")) for (int k = 0; k < 2; k++) { std::string n = std::string(fs) + (def.empty() ? "" : "_"); for (char c : def.size() > 400 ? def.substr(0, 60) + std::to_string(std::hash<std::string>()(def) % 1000000) : def) if (isalnum(c)) n += c; if (FILE* f = fopen((std::string(e) + "/" + n + (k ? ".fs" : ".vs")).c_str(), "wb")) { fwrite(text[k].data(), 1, text[k].size(), f); fclose(f); } }
#ifdef __EMSCRIPTEN__
    Asked a{p.id, {0, 0}, std::string(vs) + " + " + fs, {text[0], text[1]}, takes(fs, def), mayWait(fs, def)}; for (size_t q = 0; q < gAsked.size(); q++) if (gAsked[q].id == old) { if (gAsked[q].sent && !gAsked[q].drawn) for (GLuint o : gAsked[q].sh) glDetachShader(old, o), glDeleteShader(o); gAsked.erase(gAsked.begin() + long(q)); break; }      // asked for once before and not finished yet
    gAskedAll += !a.later; gAsked.push_back(std::move(a)); handSome(); note(p.id, 0, 0, false); (void)ok; (void)t0; return p;      // the block of the frame's numbers is block 0 by itself
#endif
#ifndef __EMSCRIPTEN__
    if (std::vector<uint8_t> z; !keep.empty() && getFile(keep, z) && z.size() > 4) { GLenum fmt; memcpy(&fmt, &z[0], 4); glProgramBinary(p.id, fmt, &z[4], GLsizei(z.size() - 4)); glWell("programs and textures"); glGetProgramiv(p.id, GL_LINK_STATUS, &ok); if (!ok && !old) { glDeleteProgram(p.id); p.id = glCreateProgram(); } }
#endif
    const bool fromDisk = ok; if (!ok) {
        if (old) { GLuint s[2]; GLsizei n = 0; glGetAttachedShaders(old, 2, &n, s); for (int k = 0; k < n; k++) glDetachShader(old, s[k]); }
        for (int k = 0; k < 2; k++) { GLuint sh = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); const char* c = text[k].c_str(); glShaderSource(sh, 1, &c, nullptr); glCompileShader(sh); GLint good = 0; glGetShaderiv(sh, GL_COMPILE_STATUS, &good); if (!good) { char log[4096]; glGetShaderInfoLog(sh, sizeof log, nullptr, log); fprintf(stderr, "%s [%s]:\n%.1800s\n", nm[k], def.c_str(), log); } glAttachShader(p.id, sh); glDeleteShader(sh); }
#ifndef __EMSCRIPTEN__
        if (!keep.empty()) glProgramParameteri(p.id, GL_PROGRAM_BINARY_RETRIEVABLE_HINT, 1);
#endif
        glLinkProgram(p.id); glGetProgramiv(p.id, GL_LINK_STATUS, &ok); if (!ok) { char log[2048]; glGetProgramInfoLog(p.id, sizeof log, nullptr, log); fprintf(stderr, "link %s+%s: %s\n", vs, fs, log); }
#ifndef __EMSCRIPTEN__
        else if (!keep.empty()) { GLint n = 0; glGetProgramiv(p.id, GL_PROGRAM_BINARY_LENGTH, &n); if (n > 0) { std::vector<uint8_t> z(size_t(n) + 4); GLenum fmt = 0; GLsizei got = 0; glGetProgramBinary(p.id, n, &got, &fmt, &z[4]); memcpy(&z[0], &fmt, 4); if (got > 0) { z.resize(size_t(got) + 4); putFile(keep, z); } } glWell("programs and textures"); }
#endif
    }
    GLuint b = glGetUniformBlockIndex(p.id, "Frame"); if (b != GL_INVALID_INDEX) glUniformBlockBinding(p.id, b, 0); note(p.id, nowSeconds() - t0, text[0].size() + text[1].size(), fromDisk); if (getenv("PASSTIME")) { std::string d = def; for (char& c : d) if (c == '\n') c = ' '; fprintf(stderr, "%6.2f s  %s %s %s\n", nowSeconds() - t0, vs, fs, d.c_str()); } return p;
}
Renderer::Tex Renderer::target(GLenum ifmt, int w, int h, GLenum fmt, GLenum type, bool lin, bool mips) { Tex t; t.w = w; t.h = h; t.kind = ifmt; glGenTextures(1, &t.id); glBindTexture(GL_TEXTURE_2D, t.id); int lv = 0; do { glTexImage2D(GL_TEXTURE_2D, lv, ifmt, std::max(1, w >> lv), std::max(1, h >> lv), 0, fmt, type, nullptr); lv++; } while (mips && ((w >> lv) || (h >> lv))); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_NEAREST : lin ? GL_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, lin ? GL_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, lv - 1); owned.push_back(t.id); return t; }
GLuint Renderer::fbo(std::vector<Tex> c, GLuint d) { GLuint f; glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); GLenum b[4]; for (size_t k = 0; k < c.size(); k++) { b[k] = GLenum(GL_COLOR_ATTACHMENT0 + k); glFramebufferTexture2D(GL_FRAMEBUFFER, b[k], GL_TEXTURE_2D, c[k].id, 0); } if (d) glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, d, 0); glDrawBuffers(int(c.size()), b); // Whether it can be drawn to depends on the kinds of its pictures, not on their size. In a browser the question waits until the card has done everything before it, and each step with the pixels makes some eight of these: so it is asked once for each kind
    static std::set<std::vector<GLenum>> well; std::vector<GLenum> kinds{d ? 1u : 0u}; for (auto& t : c) kinds.push_back(t.kind); if (!web || !well.count(kinds)) { if (glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE) well.insert(kinds); else fprintf(stderr, "framebuffer incomplete\n"); } ownedF.push_back(f); return f; }
void Renderer::bind(int u, GLenum t, GLuint id, Prog& p, const char* n) { if (!bound) { glActiveTexture(GL_TEXTURE0 + u); glBindTexture(t, id); } GLint l = p.u(n); if (l >= 0) glUniform1i(l, u); }
// The light of an hour. A chip sets registers aside for the longest way through a program, whether anybody goes it or not: a grey noon paid for all the lamps of the night. So there are three more programs with the same sums, from which is left
// out what cannot count then: 0 no lamp burns, 1 nor does the sun shine, 2 lamps without a sun. In a room, at sundown with lamps lit already, and as long as they are not made yet, the one that knows everything draws; nobody can tell them apart.
Renderer::Prog Renderer::lightAt(int k) { return build("fs.vert", "light.frag", std::string("#define PART 1\n#define OUTDOORS\n") + (k < 2 ? "#define LAMPLESS\n" : "") + (k > 0 ? "#define SUNLESS\n" : "") + lightDef()); }
int Renderer::hourOf(bool lamps, bool sun) const { return lamps && sun ? -1 : lamps ? 2 : sun ? 0 : 1; }
Renderer::Prog& Renderer::lightFor() { static const bool off = getenv("ONEHOUR") /* for comparing */; const int k = hourOf(F.misc.z > 0 || F.grid.w > 0, F.sunCol.w > 0); if (off || oneHour || k < 0 || k == hourNew || F.in0.w > 0 || (sunWay && !hourWay) /* the one for a sun under way has more in it */ || !pHour[k].id) return pLight; return pHour[k]; }
void Renderer::dropHours() { for (const Prog* p : {&pHour[0], &pHour[1], &pHour[2], &hours.p}) gAsked.erase(std::remove_if(gAsked.begin(), gAsked.end(), [&](const Asked& q) { return p->id && q.id == p->id; }), gAsked.end()); for (Prog& p : pHour) dropProg(p.id), p = Prog(); dropProg(hours.p.id); hours = Hours(); hourNew = -1; hourWay = sunWay; }
void Renderer::buildLight() {
    const bool one = getenv("ONELIGHT") /* for comparing: all in one program */; const std::string more = lightDef(), skins = web ? "" : "#define FACE_LIGHT_OUT\n";      // a browser compiles both beside each other behind the gate: Microsoft's compiler needs 48 s for the one program, 24 and 32 for the two
    for (Prog* p : {&pLight, &pLightWho}) p->loc.clear();
    if (!one) pLightWho = build("fs.vert", "light.frag", skins + "#define PART 2\n" + more, pLightWho.id); pLight = build("fs.vert", "light.frag", (one ? skins : "#define PART 1\n") + more, pLight.id);
    if (!web && !one && !late && !getenv("LIGHTDEF")) { if (!pHour[0].id) hourWay = sunWay; for (int k = 0; k < 3; k++) if (!pHour[k].id) pHour[k] = lightAt(k); }      // else warm.cpp makes them while one walks
}
void Renderer::pass(Prog&, GLuint fb, int w, int h, bool fresh) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glViewport(0, 0, w, h); if (fresh) glClear(GL_COLOR_BUFFER_BIT); /* all of it is drawn: a chip that works tile by tile need not fetch what was there */ glBindVertexArray(vaoE); glDrawArrays(GL_TRIANGLES, 0, 3); }

// Decoding and block-compressing the scans takes most of a start-up, so each finished layer is kept on disk under a hash of the files it came from.
std::string cacheDir() {
#ifdef __EMSCRIPTEN__
    return "";
#else
    static std::string d = [] { const char* e = getenv("MORNINGSIDE_CACHE"); std::string p = e ? e : assetPath("assets/cache"); std::error_code ec; std::filesystem::create_directories(p, ec); return ec ? std::string() : p; }(); return d;
#endif
}
static uint64_t hashBytes(uint64_t h, const std::vector<uint8_t>& d) { size_t i = 0; for (; i + 8 <= d.size(); i += 8) { uint64_t v; memcpy(&v, &d[i], 8); h = (h ^ v) * 0x9E3779B97F4A7C15ull; h ^= h >> 29; } for (; i < d.size(); i++) h = (h ^ d[i]) * 1099511628211ull; return h ^ d.size(); }
static std::vector<vec3> gMean;      // average colour of every scan, linear, from its last mip level
static bool keepGloss(int kind, int layer) { return kind == 1 && layer == 7; }      // press.h
static std::string grainFile(int which, int kind) { return "gen/" + std::to_string(which) + (kind ? "_n" : "_c"); }      // a sheet that was made beside the page
// Layers first to last - 1 of them: the first call makes the texture, the one with the last layer sets how it is looked up.
static void maskOf(const std::string& f, std::vector<uint8_t>& hd) { std::string hf = f; hf[hf.size() - 5] = 'h'; if (!readFile(hf, hd)) { const size_t u = hf.size() - 6, v = hf.rfind('_', u - 1); if (v != std::string::npos && hf.find("/birds/") != std::string::npos) readFile(hf.erase(v, u - v), hd); } }      // plumages of one bird share a mask
static void dress(std::vector<uint8_t>& im, int w, const std::vector<uint8_t>& hd, int kind) { if (kind) return; int hw, hh, hc; uint8_t* hp = !hd.empty() ? stbi_load_from_memory(hd.data(), int(hd.size()), &hw, &hh, &hc, 1) : nullptr; pressHeight(im, hp && hw == w && size_t(hw) * size_t(hh) * 4 == im.size() ? hp : nullptr, 1); if (hp) stbi_image_free(hp); }
static void meanOf(const uint8_t* q, int n, int k, bool bc) { gMean.resize(n); float c[3]; if (bc && gEtc) { for (int j = 0; j < 3; j++) c[j] = q[8 + j] / 255.f; } else if (bc) { int v = q[8] | q[9] << 8; c[0] = (v >> 11) / 31.f; c[1] = (v >> 5 & 63) / 63.f; c[2] = (v & 31) / 31.f; } else for (int j = 0; j < 3; j++) c[j] = q[j] / 255.f; gMean[k] = {std::pow(c[0], 2.2f), std::pow(c[1], 2.2f), std::pow(c[2], 2.2f)}; }
// One reckoning of a grain sheet gives its colours and its slopes, but they are asked for in two rounds: the slopes wait here until somebody takes them. Each sheet has a place of its own, so several can be made at once.
static struct { int size = 0; std::vector<uint8_t> px; } gSlopes[N_DETAIL];
static void grain(int which, int size, bool slopes, std::vector<uint8_t>& im) {
    auto& L = gSlopes[which]; if (slopes && L.size == size) im.swap(L.px); else { L.px.clear(); detailSheet(which, size, slopes ? L.px : im, slopes ? im : L.px); }
    if (slopes) L = {}; else L.size = size;      // colours are asked for first, always
}
bool gNoSheets = false;      // a cook draws nothing: it reads every sheet for its mean colour (gMean, which the map of mirror images wants), but none goes to the card, which without a graphics card is two gigabytes of the computer's own memory
// One layer with all its levels, out of the memory of an earlier start or made now and kept. On any thread
static std::vector<uint8_t>* gLayer = nullptr;      // made already, beside the walk (layerBeside)
static void layerMade(const std::string& name, int k, int size, bool bc, int kind, const std::vector<size_t>& at, std::vector<uint8_t>& file, std::vector<uint8_t>& out) {
        const int levels = int(at.size()) - 1; int w = 0, h = 0, c = 0; const int gen = name.compare(0, 4, "gen:") ? -1 : atoi(name.c_str() + 4); const Press P{size, bc, kind, keepGloss(kind, k)};
        if (gen >= 0) { const std::string id = "detail 4 " + std::to_string(gen); file.assign(id.begin(), id.end()); } else if (file.empty()) readFile(name, file); std::vector<uint8_t> hd; if (kind == 0 && gen < 0) maskOf(name, hd);
        std::string cache; if (!cacheDir().empty() && !file.empty()) { char nm[64]; snprintf(nm, sizeof nm, "/%016llx_%d%d%d.tex", (unsigned long long)hashBytes(hashBytes(14695981039346656037ull, file), hd), size, P.gloss ? 3 : kind, int(bc)); cache = cacheDir() + nm;
            if (getFile(cache, out, at[levels]) && out.size() == at[levels]) { if (gen >= 0 && kind) gSlopes[gen] = {}; return; } }
        std::vector<uint8_t> im; uint8_t* px = nullptr; if (gen >= 0) grain(gen, w = h = size, kind != 0, im); else if (!file.empty()) px = stbi_load_from_memory(file.data(), int(file.size()), &w, &h, &c, 4); if (gen >= 0) {} else if (!px) { fprintf(stderr, "texture missing: %s\n", name.c_str()); im.assign(size_t(size) * size * 4, 200); w = h = size; } else { im.assign(px, px + size_t(w) * h * 4); stbi_image_free(px); }
        if (gen < 0) dress(im, w, hd, kind);
        int wide = w; while (wide > size) wide /= 2; pressLayer(im, w, P, out);
        if (!cache.empty() && wide == size) putFile(cache, out);
}
void loadLayers(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind /*0 albedo 1 normal 2 leaf*/, int first, int last) {
    // A dozen layers are held at a time: read, sent, and let go of.
    const int n = int(files.size()); const std::vector<size_t> at = pressLevels(size, bc); const int levels = int(at.size()) - 1; GLenum fmt = bc ? packedForm(kind == 0, true) : kind == 0 ? 0x8C43 /* sRGB8_A8 */ : GL_RGBA8; std::vector<std::vector<uint8_t>> out(n) /* all levels of a layer, one after the other */; std::vector<size_t> skip(size_t(n), 0) /* what stands before them */; const int bs0 = 16; GLuint pbo;
    if (!first) glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D_ARRAY, tex);
#ifdef __EMSCRIPTEN__
    if (!first) glTexStorage3D(GL_TEXTURE_2D_ARRAY, levels, fmt, size, size, n);      // the other way wants the page to hand over a hundred megabytes of nothing, and what its memory has grown to it keeps
#else
    if (gNoSheets && !first) glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_RGBA8, 1, 1, n, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    for (int l = 0; l < levels && !first && !gNoSheets; l++) { load::pump(); const int s = std::max(1, size >> l), b = std::max(1, s / 4); if (!bc) glTexImage3D(GL_TEXTURE_2D_ARRAY, l, fmt, s, s, n, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); else { void* zero = calloc(size_t(b) * b * n, bs0); glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, l, fmt, s, s, n, 0, bs0 * b * b * n, zero); free(zero); } }
#endif
    const int BATCH = 12; for (int from = first; from < last; from += BATCH) { const int many = std::min(BATCH, last - from); load::away([&] { parallelFor(many, [&](int q) {
        const int k = from + q; std::vector<uint8_t> file;
#ifdef __EMSCRIPTEN__
        const int gen = files[k].compare(0, 4, "gen:") ? -1 : atoi(files[k].c_str() + 4); const Press P{size, bc, kind, keepGloss(kind, k)};
        readFile(gen < 0 ? files[k] : grainFile(gen, kind), file); if (pressed(file, P, at.back())) { out[k].swap(file); skip[k] = sizeof(PressHead); return; }      // finished beside the page
#endif
        if (gLayer) out[k].swap(*gLayer); else layerMade(files[k], k, size, bc, kind, at, file, out[k]);
    }); });
    for (int k = from; k < from + many; k++) {
        if (!gNoSheets) { glGenBuffers(1, &pbo); glBindBuffer(GL_PIXEL_UNPACK_BUFFER, pbo); glBufferData(GL_PIXEL_UNPACK_BUFFER, GLsizeiptr(at[levels]), out[k].data() + skip[k], GL_STREAM_DRAW);      // by way of a buffer: a driver may keep a second copy of what it takes from ordinary memory
        for (int l = 0; l < levels; l++) { const int s = std::max(1, size >> l); if (bc) glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, fmt, GLsizei(at[l + 1] - at[l]), (void*)at[l]); else glTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, k, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, (void*)at[l]); }
        glBindBuffer(GL_PIXEL_UNPACK_BUFFER, 0); glDeleteBuffers(1, &pbo); }
        if (kind == 0) meanOf(&out[k][skip[k] + at[levels - 1]], n, k, bc); if (getenv("LAYERHASH")) fprintf(stderr, "layer %d %d %d %d %016llx\n", n, k, kind, size, (unsigned long long)hashBytes(14695981039346656037ull, out[k]));      // LAYERHASH=1: to compare what is sent to the card before and after a change
        std::vector<uint8_t>().swap(out[k]); load::pump(); } }
    if (last < n) return; glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); 
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, gNoSheets ? 0 : levels - 1); glTexParameterf(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_ANISOTROPY_EXT, std::min(gQ.aniso, gCan.aniso)); glWell("programs and textures");
}
#ifndef __EMSCRIPTEN__
// The same with a processor's whole work on another thread: a layer is sent in the picture after it is finished. True: there is more to do. wait: now, whatever it takes
bool layerBeside(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind, int& k, bool wait) {
    static std::future<std::vector<uint8_t>> made; const int n = int(files.size()); if (k >= n) return false;
    if (!made.valid()) { made = std::async(std::launch::async, [name = files[size_t(k)], k, size, bc, kind] { std::vector<uint8_t> file, out; layerMade(name, k, size, bc, kind, pressLevels(size, bc), file, out); return out; }); if (!wait) return true; }
    if (!wait && made.wait_for(std::chrono::seconds(0)) != std::future_status::ready) return true;
    std::vector<uint8_t> out = made.get(); gLayer = &out; loadLayers(tex, files, size, bc, kind, k, k + 1); gLayer = nullptr; return ++k < n;
}
#endif
// Layer k of them for somebody who walks meanwhile: the same as loadLayers, some rows of blocks at a time. True: this layer is not finished
bool loadLayerBit(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind, int k) {
    static struct { int l = -1, s = 0, row = 0; std::vector<uint8_t> im, o; } W; const int n = int(files.size()); const double until = nowSeconds() + .004;
    if (W.l < 0) { if (!k) loadLayers(tex, files, size, bc, kind, 0, 0); if (keepGloss(kind, k)) { loadLayers(tex, files, size, bc, kind, k, k + 1); return false; }
        int w = 0, h = 0, c = 0; std::vector<uint8_t> file, hd; readFile(files[size_t(k)], file); if (kind == 0) maskOf(files[size_t(k)], hd); uint8_t* px = file.empty() ? nullptr : stbi_load_from_memory(file.data(), int(file.size()), &w, &h, &c, 4); if (!px || w != h || w < size || w % size) { fprintf(stderr, "texture missing: %s\n", files[size_t(k)].c_str()); W.im.assign(size_t(size) * size * 4, 200); w = h = size; } else W.im.assign(px, px + size_t(w) * h * 4); if (px) stbi_image_free(px);
        dress(W.im, w, hd, kind); while (w > size) W.im = pressHalf(W.im, w), w /= 2; pressLean(W.im, kind); W.l = W.row = 0; W.s = size; return true; }
    const int s = W.s, bw = std::max(1, s / 4); const GLenum fmt = bc ? packedForm(kind == 0, true) : 0; if (bc) { W.o.resize(size_t(bw) * bw * 16); while (W.row < bw) { if (nowSeconds() > until) return true; pressRow(W.im, s, W.row, &W.o[size_t(W.row) * bw * 16], kind); W.row++; } }
    glBindTexture(GL_TEXTURE_2D_ARRAY, tex); if (bc) glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, W.l, 0, 0, k, s, s, 1, fmt, GLsizei(W.o.size()), W.o.data()); else glTexSubImage3D(GL_TEXTURE_2D_ARRAY, W.l, 0, 0, k, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, W.im.data());
    W.row = 0; W.l++; if (s > 1) { W.im = pressHalf(W.im, s); W.s = s / 2; return true; }
    if (kind == 0) meanOf(bc ? W.o.data() : W.im.data(), n, k, bc); W = {}; if (k + 1 == n) loadLayers(tex, files, size, bc, kind, n, n); return false;
}
void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind) { loadLayers(tex, files, size, bc, kind, 0, int(files.size())); }
// ground height beside the buildings, for the splash and soot line at the foot of the walls
void Renderer::loadGroundMap(World& w) {
    const float x0 = -480.5f, y0 = -641, s = 1.5f; const int W = 628, H = 948;      /* as far as the silt map (silt.cpp): beyond it rain and snow found no ground; the squares over the campus are the same as before */ std::vector<float> z;
    kept::part("ground", [&] { z.assign(size_t(W) * H, 0); std::vector<uint8_t> ok(z.size()); parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { float x = x0 + (i + .5f) * s, y = y0 + (j + .5f) * s; size_t k = size_t(j) * W + i; z[k] = w.groundZ(x, y); ok[k] = z[k] != w.terrain.at(x, y); } });
    for (int it = 0; it < 3; it++) { auto z2 = z; auto k2 = ok; for (int j = 1; j < H - 1; j++) for (int i = 1; i < W - 1; i++) { size_t k = size_t(j) * W + i; if (ok[k]) continue; float a = 0; int n = 0; for (int d : {-1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1}) if (ok[k + d]) { a += z[k + d]; n++; } if (n) { z2[k] = a / n; k2[k] = 1; } } z.swap(z2); ok.swap(k2); }      // carry the paving a little way under the walls
    }, z);
    gzR = {x0, y0, 1 / (W * s), 1 / (H * s)}; glGenTextures(1, &texGz); glBindTexture(GL_TEXTURE_2D, texGz); glTexImage2D(GL_TEXTURE_2D, 0, GL_R16F, W, H, 0, GL_RED, GL_FLOAT, z.data()); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
}
// how much open sky the ground sees, every 16 cm (bake.cpp)
void Renderer::loadOpenMap() {
    std::vector<uint8_t> d; int wh[2] = {1, 1}; const uint8_t one = 127; const uint8_t* px = &one; opR = {0, 0, 0, 0}; if (!getenv("NOBAKE") && !getenv("NOOPEN") && packRead(assetPath("assets/light/open.pak"), d) && d.size() > 24) { memcpy(wh, &d[0], 8); if (d.size() == 24 + size_t(wh[0]) * wh[1]) { memcpy(&opR, &d[8], 16); fountainsOpen(&d[24], wh[0], wh[1], opR); px = &d[24]; } else wh[0] = wh[1] = 1; }
    glGenTextures(1, &texOpen); glBindTexture(GL_TEXTURE_2D, texOpen); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, wh[0], wh[1], 0, GL_RED, GL_UNSIGNED_BYTE, px); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glGenerateMipmap(GL_TEXTURE_2D);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); openData.swap(d);      // loadSilt reads it too
}
// how the brick walks are laid (paving.cpp)
void Renderer::loadPaving(World& w) {
    double t0 = nowSeconds(); PaveMap m; kept::part("paving", [&] { void slabGround(const World*); slabGround(&w); pavingMap(w, m); slabCells(m); pavingStrips(m); slabGround(nullptr); }, m.x0, m.y0, m.s, m.W, m.H, m.t, m.rows); edR = {m.x0, m.y0, 1 / m.s, float(m.rows)}; glGenTextures(1, &texEdge); glBindTexture(GL_TEXTURE_2D, texEdge); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16UI, m.W, m.H, 0, GL_RGBA_INTEGER, GL_UNSIGNED_SHORT, m.t.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
    for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); fprintf(stderr, "paving %.2fs\n", nowSeconds() - t0);
}
void Renderer::loadMarks(World& w) {
    MarkTable t; kept::part("marks", [&] { markTable(w, t); }, t.x0, t.y0, t.gw, t.gh, t.w, t.h, t.px); mkR = {t.x0, t.y0, getenv("NOMARKS") ? 0 : float(t.gw), float(t.gh)}; glGenTextures(1, &texMarks); glBindTexture(GL_TEXTURE_2D, texMarks); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32UI, t.w, t.h, 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, t.px.data());
    for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
}
// k: which part of it, a few layers at a time; -1: how many parts there are; needs: not done, only told which files it reads
int Renderer::materials(int k, std::string* needs) {
    std::vector<std::string> a, n, l; char b[160]; for (int k = 0; k < N_LAYERS; k++) { snprintf(b, sizeof b, "assets/textures/%02d_%s_c.jpg", k, kLayerName[k]); a.push_back(assetPath(b)); snprintf(b, sizeof b, "assets/textures/%02d_%s_n.jpg", k, kLayerName[k]); n.push_back(assetPath(b)); }
    for (int k = 0; k < N_DETAIL; k++) for (auto* v : {&a, &n}) v->push_back("gen:" + std::to_string(k));      // detail.cpp
    for (const char* s : {"leaf0_plane", "leaf1_elm", "leaf2_linden", "leaf3_box", "leaf4_autumn", "leaf5_magnolia", "leaf6_yew", "leaf7_ivy", "leaf8_twig", "leaf9_branch", "leaf10_bough", "leaf11_broad", "leaf12_fine", "leaf13_dry", "leaf14_mass", "leaf15_ever", "leaf16_leafy", "leaf17_winter", "leaf18_one", "leaf19_ever_n", "leaf20_leafy_n", "leaf21_winter_n", "leaf22_one_n", "leaf23_plane_n", "leaf24_elm_n", "leaf25_linden_n", "leaf26_bough_n", "leaf27_bloom", "leaf28_spring", "leaf29_far", "leaf30_bloom_n", "leaf31_spring_n", "leaf32_far_n", "leaf33_tuft", "leaf34_conifer", "leaf35_garden", "leaf36_tuft_n", "leaf37_conifer_n", "leaf38_garden_n", "leaf39_near", "leaf40_near_n", "leaf41_flora", "leaf42_flora_n"}) l.push_back(assetPath(std::string("assets/textures/") + s + ".png"));
    const int EACH = web ? 1 : 12, sizes[3] = {int(a.size()), int(n.size()), int(l.size())}; int parts = 0; for (int q = 0; q < 3; q++) for (int f = 0; f < sizes[q]; f += EACH, parts++) if (parts == k) { const int e = std::min(sizes[q], f + EACH); if (needs) { for (int i = f; i < e; i++) { const std::string& s = (q == 0 ? a : q == 1 ? n : l)[size_t(i)]; *needs += (needs->empty() ? "" : ",") + s; if (s[0] == 'g') { *needs = grainFile(f - N_LAYERS, q); continue; } if (q == 0) { *needs += "," + s; (*needs)[needs->size() - 5] = 'h'; } } } else if (q == 0) loadLayers(texAlb, a, texSize, bc, 0, f, e); else if (q == 1) loadLayers(texNrm, n, texSize, bc, 1, f, e); else loadLayers(texLeaf, l, std::min(1024, texSize), bc, 2, f, e); }
    if (k != parts) return parts + 1; if (needs) { *needs = "assets/textures/rooms/*"; return parts + 1; }
    std::vector<float> m; int rows = 0; loadRooms(m, rows); for (int k = 0; k < M_COUNT; k++) { const MatDef& d = kMat[k]; Detail q = detailOf(k); if (getenv("NODETAIL")) q.sheet = -1; float r[16] = {d.r, d.g, d.b, float(d.layer), 1 / d.scale, d.rough, d.metal, d.nstr, d.flags, kDepth[d.layer], kBond[d.layer][0], kBond[d.layer][1], q.sheet < 0 ? 0 : float(N_LAYERS + q.sheet) + q.calm, q.sheet < 0 ? 0 : 1000 / (kDetailTile[q.sheet] * q.zoom), q.bump, q.tone}; memcpy(&m[size_t(k) * 4096], r, 64); }
    glGenTextures(1, &texMat); glBindTexture(GL_TEXTURE_2D, texMat); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, 1024, rows, 0, GL_RGBA, GL_FLOAT, m.data()); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    return parts + 1;
}
// What the page's helpers are told, so that they can finish pictures and sheets by themselves (web/loader.js): in the first line the size of the layers and how the card wants them, then a line for each kind of picture: 0 colours, 1 slopes, 2 leaves; 1 if relief comes back as roughness; its size; its name, a star for any, and the first that fits counts (the eighth layer of slopes is one with relief in every set: keepGloss)
std::string Renderer::pressing() const {
    const std::string size = std::to_string(texSize), half = std::to_string(std::min(1024, texSize)), body = std::to_string(std::clamp(texSize, 512, 1024)) /* as person.cpp asks for them */; std::string o = size + " " + (bc ? "1 " : "0 ") + (gEtc ? "1 " : "0 ") + std::to_string(N_DETAIL) + "\n";
    for (int k = 0; k < N_LAYERS; k++) { char b[160]; for (int q = 0; q < 2; q++) { snprintf(b, sizeof b, "%d %d %s assets/textures/%02d_%s_%c.jpg\n", q, int(keepGloss(q, k)), size.c_str(), k, kLayerName[k], q ? 'n' : 'c'); o += b; } }
    return o + "2 0 " + half + " assets/textures/leaf*.png\n1 1 " + body + " assets/person/07_*_n.jpg\n0 0 " + body + " assets/person/*_c.jpg\n1 0 " + body + " assets/person/*_n.jpg\n1 0 " + std::to_string(4096 / (tierNow() < 1 ? 4 : 2)) + " assets/ownhead/shared/skin_n.jpg\n1 0 512 assets/ownhead/shared/fine_*\n";      // the last two as headsLoad wants them (ownhead.cpp)
}
void Renderer::loadMaterials() { for (int k = 0, n = materials(-1); k < n; k++) materials(k); }
static GLuint tex3D(GLenum ifmt, GLenum fmt, GLenum type, const Volume& v, const void* d) { GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_3D, t); glTexImage3D(GL_TEXTURE_3D, 0, ifmt, v.nx, v.ny, v.nz, 0, fmt, type, d); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_CLAMP_TO_EDGE); return t; }
void Renderer::loadVolumes() {
    bounce.leave(*this); const char* free = bounce.have() ? "sky" : "overcast";      // at any hour the bounce is put together from its parts
    for (int k = 0; k < 2; k++) {
        for (int j = 0; j < 3; j++) if (vol[k * 3 + j]) { glDeleteTextures(1, &vol[k * 3 + j]); vol[k * 3 + j] = 0; }
        Volume v; volOn[k] = false; const std::string volOf = assetPath("assets/light/gi" + std::to_string(k)), volLight = look.base ? look.base : day.on ? free : look.id; load::away([&] { volOn[k] = !getenv("NOBAKE") && loadVolume(volOf, volLight, v); }); if (volOn[k] && look.base) for (auto& q : v.B) q = rgb9e5(unrgb9e5(q) * tintNow()); if (!volOn[k]) { if (!getenv("NOBAKE")) fprintf(stderr, "assets/light/gi%d_%s.pak is missing or unreadable: everything under a roof will be as bright as the open air. \"git checkout assets/light\" brings it back, \"morningside --bake gi\" makes it anew.\n", k, look.base ? look.base : day.on ? free : look.id); v.nx = v.ny = v.nz = 1; v.org = {0, 0, -9e5f}; v.cell = {1, 1, 1}; v.S = {128, 128, 128, 210}; v.D = {128, 128, 110, 0}; v.B = {rgb9e5({.2f, .2f, .2f})}; }
        canopy.keep(k, v); volN[k][0] = v.nx; volN[k][1] = v.ny; volN[k][2] = v.nz; volOrg[k] = v.org; volInv[k] = {1 / (v.cell.x * v.nx), 1 / (v.cell.y * v.ny), 1 / (v.cell.z * v.nz)}; vol[k * 3] = tex3D(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, v, v.S.data()); vol[k * 3 + 1] = tex3D(GL_RGB9_E5, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, v, v.B.data()); vol[k * 3 + 2] = tex3D(GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, v, v.D.data());
    }
    if (day.on && bounce.have() && volOn[0] && volOn[1]) bounce.enter(*this);
    if (dayShown >= 0) canopy.show(*this, dayShown);
}
void Renderer::setPreset(int k, float t) {
    preset = k; dusk = t; if (kPresets[k].moment) { Moment m; if (parseMoment(kPresets[k].moment, m)) setMoment(m, true); return; } look = kPresets[k]; day.on = false; const Preset& P = look; bool have = false; load::away([&] { have = loadSky(P.base ? P.base : P.id, sky); }); if (!have) { sky.w = 64; sky.h = 16; sky.px.resize(64 * 16); for (int i = 0; i < 64 * 16; i++) { float t = float(i / 64) / 16; sky.px[i] = rgb9e5({mixf(3.4f, 2.4f, t), mixf(3.6f, 2.8f, t), mixf(3.9f, 3.4f, t)}); } sky.light = {1, 1, 1}; finishSky(sky); }
    if (P.base) lateSky(sky, t, tintNow());
    if (texSky) glDeleteTextures(1, &texSky); glGenTextures(1, &texSky); glBindTexture(GL_TEXTURE_2D, texSky); int w = sky.w, h = sky.h, l = 0; std::vector<uint32_t> px; px.swap(sky.px); std::vector<float> cur;      // the picture itself is not kept: only its projection and the texture
    while (true) { glTexImage2D(GL_TEXTURE_2D, l++, GL_RGB9_E5, w, h, 0, GL_RGB, GL_UNSIGNED_INT_5_9_9_9_REV, px.data()); if (w == 1 && h == 1) break; int nw = std::max(1, w / 2), nh = std::max(1, h / 2); std::vector<float> nx(size_t(nw) * nh * 3); auto at = [&](int x, int y) { size_t i = size_t(std::min(y, h - 1)) * w + std::min(x, w - 1); return cur.empty() ? unrgb9e5(px[i]) : vec3{cur[i * 3], cur[i * 3 + 1], cur[i * 3 + 2]}; }; for (int y = 0; y < nh; y++) for (int x = 0; x < nw; x++) { vec3 c = (at(x * 2, y * 2) + at(x * 2 + 1, y * 2) + at(x * 2, y * 2 + 1) + at(x * 2 + 1, y * 2 + 1)) * .25f; float* q = &nx[size_t(y * nw + x) * 3]; q[0] = c.x; q[1] = c.y; q[2] = c.z; } cur.swap(nx); w = nw; h = nh; px.resize(size_t(w) * h); for (size_t i = 0; i < px.size(); i++) px[i] = rgb9e5({cur[i * 3], cur[i * 3 + 1], cur[i * 3 + 2]}); }
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, l - 1);
    loadVolumes(); haveLast = false;
}
// The surface shader is one source and many programs: static geometry by its class of materials (matclass.cpp) and by how near it can be (relief is marched up to 45 m, dirt along borders shows up to 90 m), things by their kind.
// Each does the same sums as one big program would, but carries only its own part, and only those that must can throw pixels away: a chip that hides surfaces before shading them can do so for all others.
static std::string surfaceDefs(bool ids) { return std::string(ids ? "#define MATID\n" : "") + (ids && getenv("PLANTID") ? "#define PLANTID\n" : "") + (getenv("NOWEATHER") ? "#define NOWEATHER\n" : ""); }
Renderer::Prog Renderer::compileInst(bool ids, int k) {      // 0 to 3 the kinds of things, 4 to 6 kit parts of one sort, 7 pieces cut out of shells
    return build("gbuffer.vert", "gbuffer.frag", surfaceDefs(ids) + (k > 3 ? stuffDefs(k - 3) : known[k] && !getenv("WHOLE") ? kindDefs(k, tierNow() < 2) : "") + "#define INST\n#define DMIN 0\n#define KIND " + std::to_string(k > 3 ? 0 : k) + "\n"); }
void Renderer::surfaceProgram(bool ids, int k) {      // 0 to 3 the kinds of things, 4 leaves near the eye, 5 to 7 kit parts of one sort, for the lesser devices, 8 pieces cut out of shells
    if (gCan.shares && !ids && (!k || k > 4)) return; /* its shares do that */ if (k > 4 && (ids || (tierNow() > 1 && k < 8))) return; if (k == 4) pSprig[ids] = build("gbuffer.vert", "sprig.frag", surfaceDefs(ids) + "#define INST\n#define SPRIG\n#define KIND 2\n"); else pInst[ids][k > 4 ? k - 1 : k] = compileInst(ids, k > 4 ? k - 1 : k); }
void Renderer::shareProgram(int k) { if (k == NSTILL + NTHING) pUnpack = build("fs.vert", "unpack.frag"); else if (k < NSTILL) pShare[0][k] = build("gbuffer.vert", "gbuffer.frag", surfaceDefs(false) + shareDefs(false, k) + "#define KIND 0\n#define DMIN 0\n"); else pShare[1][k - NSTILL] = build("gbuffer.vert", "gbuffer.frag", surfaceDefs(false) + shareDefs(true, k - NSTILL) + "#define INST\n#define DMIN 0\n#define KIND 0\n"); }
void Renderer::buildSurface(bool ids) { for (int k = 0; k < 5; k++) surfaceProgram(ids, k); }
// The program for a class of the still world in a band of distance; the measuring pass, and the speed test to compare, draw everything with the last class, which knows all materials.
Renderer::Prog Renderer::compileStill(int c, int band) { return build("gbuffer.vert", "gbuffer.frag", surfaceDefs(idPass) + trial + classDefs(c, known[4] && !getenv("WHOLE")) + "#define KIND 0\n#define DMIN " + std::to_string(band * 45) + "\n"); }
Renderer::Prog& Renderer::stillProg(int c, int band) {
    static const bool whole = getenv("WHOLE"); if (tierNow() < 1) band = NBAND - 1; /* there is no relief that only near places have */ c = idPass || !split || whole ? NCLASS - 1 : classAs(c, band); if (c == NCLASS - 1 && band == 1) band = 0;      /* few triangles of the last class stand there, and its program is by far the dearest to make: the near one serves as well */ if (late && !idPass && trial.empty() && !pStill[c][band].id) { if (!pStill[c][0].id) c = NCLASS - 1; band = 0; }      // not compiled yet (warm.cpp)
    Prog& p = idPass ? pStat[band] : trial.empty() ? pStill[c][band] : trials[trial][size_t(c * NBAND + band)]; if (!p.id) p = compileStill(c, band); return p;
}
void Renderer::dropTrials() { trial.clear(); for (auto& t : trials) for (auto& p : t.second) dropProg(p.id); trials.clear(); }
// Every program that some place needs is made at the start, so that nobody waits for one while walking. Drivers finish a program only when it is first used: so each draws one triangle that no pixel can pass.
void (*gWarmTold)(int, int) = nullptr;
std::vector<int> Renderer::stillWanted() const { std::vector<int> v; bool has[NCLASS] = {}; if (split && !nearby.square.empty()) for (int c = 0; c < 64; c++) { if ((c & 15) < NCLASS) has[classNow(uint8_t(c), tierNow())] = true; } /* squares that come later may hold anything */ else for (auto& p : parts) has[split ? classNow(p.cls, tierNow()) : NCLASS - 1] = true;
    for (int c = 0; c < NCLASS; c++) for (int k = tierNow() < 1 ? NBAND - 1 : 0; k < NBAND; k++) if (split && k == NBAND - 1 && tierNow() > 0 ? c == NCLASS - 1 : (has[c] || c == NCLASS - 1) && classAs(c, k) == c && !(c == NCLASS - 1 && k == 1)) if (!pStill[c][k].id) v.push_back(c * NBAND + k); return v; }
#ifdef __EMSCRIPTEN__
static bool warmed = false;      // one program after the other before the first picture (warmDrawn)
// The next of the still world's programs draws for the first time, nothing that one could see. false: all have
bool Renderer::warmDrawn(const Camera& cam) {
    warmed = true; static size_t at = 0; Prog* p = nullptr; for (; at < size_t(NCLASS * NBAND); at++) if (pStill[at / NBAND][at % NBAND].id) { p = &pStill[at / NBAND][at % NBAND]; at++; break; } if (!p || !split) return false;
    GLenum wide = GL_UNSIGNED_INT; if (squares) wide = squares->any(); else glBindVertexArray(vaoS); glBindFramebuffer(GL_FRAMEBUFFER, fG); glViewport(0, 0, rw, rh); glDisable(GL_CULL_FACE); glDepthFunc(GL_NEVER); glUseProgram(p->id); surface(*p, cam); glDrawElements(GL_TRIANGLES, 3, wide, nullptr); glDepthFunc(GL_LEQUAL); glUseProgram(0); webDone(); return true;
}
#endif
void Renderer::warmStill(const Camera& cam) {
    if (gCan.shares) return;
    const double t0 = nowSeconds(); int n = 0; glDepthFunc(GL_NEVER); GLenum wide = GL_UNSIGNED_INT; if (squares) wide = squares->any(); /* small slabs have indices of two bytes: read as four they named corners that do not exist, a browser refused the drawing and the driver finished the program while somebody walked */ else glBindVertexArray(vaoS); const std::vector<int> want = stillWanted(); for (int id : want) { const int c = id / NBAND; if (late && id != (NCLASS - 1) * NBAND) continue; Prog& p = stillProg(c, id % NBAND); const double t1 = nowSeconds(); glUseProgram(p.id); surface(p, cam); glDrawElements(GL_TRIANGLES, 3, wide, nullptr); if (load::table) { glFinish(); progDrawn(p.id, nowSeconds() - t1); } n++; if (gWarmTold) { glFinish(); gWarmTold(n, int(want.size())); } load::pump(); } glDepthFunc(GL_LEQUAL); glFinish(); fprintf(stderr, "%d programs for the still world %.1fs\n", n, nowSeconds() - t0);
#ifdef __EMSCRIPTEN__
    if (split && !warmed) { const double t1 = nowSeconds(); GLint into = 0; glGetIntegerv(GL_FRAMEBUFFER_BINDING, &into); glDepthFunc(GL_NEVER); for (auto& c : pStill) for (Prog& p : c) if (p.id && nowSeconds() - t1 < 1) { glUseProgram(p.id); surface(p, cam); glDrawElements(GL_TRIANGLES, 3, wide, nullptr); webDone(); glBindFramebuffer(GL_FRAMEBUFFER, GLuint(into)); } }      // those that came while the world was put together: a driver does the rest of its work when they first draw, and that is now, behind the loading screen, for a second at most
#endif
    glDepthFunc(GL_LEQUAL); if (late) { if (!warmLeft()) warmLater(); glUseProgram(0); }
}
// Draws pieces of the still world, given nearest cell first. Up to 90 m class by class, so that programs change seldom; what can throw pixels away comes last: by then most of what hides it is there. Farther off surfaces a few
// centimetres apart have the same depth and what is drawn later wins: there one program draws everything in the order it was built.
static const uint32_t GAP = 256 * 3;      // a few hidden triangles between two pieces cost less than a draw of their own: they are drawn along
void Renderer::drawStill(const std::vector<int>& show, const std::function<float(const Chunk&)>& away, const Camera& cam) {
    if (gCan.shares && !idPass) return shareStill(show, away, cam);
    const bool turned = !squares && Slabs::large; if (turned) firstCorner(true);
    static std::vector<std::pair<uint32_t, int>> bin[NBAND - 1][NCLASS]; for (auto& b : bin) for (auto& l : b) l.clear(); const Prog* now = nullptr;
    auto use = [&](Prog& p) { if (&p == now) return; drawRuns(runs, squares.get()); load::pump(); now = &p; glUseProgram(p.id); surface(p, cam); bound = true; /* the next programs read the same textures from the same units */ }; const float nearer = std::min(1.f, 1.664f * std::tan(cam.fov * PI / 360)); /* frame.glsl: NEARER */ auto band = [&](const Chunk& c) { const float d = away(c) * nearer; return d < 45 ? 0 : d < 90 ? 1 : 2; };
    for (int q : show) { auto& c = chunks[size_t(q)]; stats[0] += int(c.count / 3); if (!split) { use(stillProg(NCLASS - 1, band(c))); runs.add(c); } else if (const int k = band(c); k < NBAND - 1) { if (!c.parts) { use(stillProg(NCLASS - 1, k)); runs.add(c); } for (uint32_t i = c.part; i < c.part + c.parts; i++) bin[k][classNow(parts[i].cls, tierNow())].push_back({i, c.cell}); } }
    if (split) { for (int k = 0; k < NBAND - 1; k++) for (int o = 0; o < NCLASS; o++) { const int c = stillOrder(o); if (bin[k][c].empty()) continue; use(stillProg(c, k)); int cell = -1; for (auto& i : bin[k][c]) { stats[0] += int(runs.add(parts[i.first], !squares && i.second == cell ? GAP : 0) / 3); cell = i.second; } } int last = -2; const float pixels = float(rh) / (2 * std::tan(cam.fov * PI / 360)); auto version = [&](const Chunk& c) { int l = -1; /* a cooked world has none: asked for one, the piece was left out, and houses seen from 100 m had holes */ if (sw(SW_FARWORLD) && !idPass && !squares) for (const float d = away(c); l + 1 < COARSE && COARSE_OFF[l + 1] * pixels < COARSE_PIXEL * d;) l++; return l; };
        for (int q : show) if (auto& c = chunks[size_t(q)]; band(c) == NBAND - 1) { use(stillProg(NCLASS - 1, NBAND - 1)); int l = version(c); if (squares && l >= 0) { l = -1; if (occOn && !Sight::known() && occ.hidden(c.lo, c.hi)) { stats[0] -= int(c.count / 3); continue; } }      /* a cooked world has no coarser versions: asked for one, the piece was left out, and houses seen from 100 m had holes. Now it is drawn as it is, unless houses hide it (where Sight knows the place that has been asked already) */
            const size_t gap = !squares && l == last ? GAP : 0; last = l; stats[0] -= int(c.count / 3); if (l < 0) stats[0] += int(runs.add(c, gap) / 3); else if (c.far[l][1]) stats[0] += int(runs.add(Part{c.far[l][0], c.far[l][1], 0}, gap) / 3); stats[0] += int((l < 0 ? c.count : c.far[l][1]) / 3); } }
    drawRuns(runs, squares.get()); bound = false; if (turned) firstCorner(false);
}
// any day and hour (daylight.cpp); snap: for stills, the whole sky at once
void Renderer::setMoment(const Moment& m, bool snap, bool slowly) { day.slowly = slowly; const bool first = !day.on; if (!frameNo) { glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, sizeof F, &F, GL_DYNAMIC_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo); }      /* the sky is drawn before the first picture: a browser draws nothing at all while the numbers of the frame are missing */ fallChoose(m, snap || first); day.set(*this, m, snap); if (first) { loadVolumes(); haveLast = false; if (day.on && texSky) glDeleteTextures(1, &texSky), texSky = 0; /* 22 MB that nobody looks at while the sky is drawn by the hour; setPreset() makes it again */ } }
// a step of the start is done: time and memory, for the speed test's list; with PASSTIME set also printed at once
void rss(const char* what) {
    static const char* on = getenv("PASSTIME") ? getenv("PASSTIME") : getenv("PACETEST"); long most = 0; const long now = heldMB(&most); gMarks.push_back({what, nowSeconds() - gBegun, now, most}); if (on) fprintf(stderr, "%5ld MB (most %ld)  %s\n", now, most, what);
}
// The programs that every frame needs, one after the other, so that a browser gets a breath between two; with -1: how many there are.
int Renderer::programs(int k) {
    const std::string kinds = pressed() + "#define SHADOW\n#define INST\n#define KIND "; const std::function<void()> all[] = {
        [&] { surfaceProgram(false, 0); }, [&] { surfaceProgram(false, 1); }, [&] { surfaceProgram(false, 2); }, [&] { surfaceProgram(false, 3); }, [&] { surfaceProgram(false, 4); }, [&] { surfaceProgram(false, 5); }, [&] { surfaceProgram(false, 6); }, [&] { surfaceProgram(false, 7); }, [&] { surfaceProgram(false, 8); }, [&] { pShS = build("gbuffer.vert", "shadow.frag", pressed() + "#define SHADOW\n#define KIND 0\n"); }, [&] { for (int q = 0; q < 4; q++) pShI[q] = build("gbuffer.vert", "shadow.frag", kinds + std::to_string(q) + "\n"); },
        [&] { buildLight(); }, [&] { pAO = build("fs.vert", "gtao.frag"); pThin = build("fs.vert", "thin.frag"); pEarly = build("gbuffer.vert", "early.frag", "#define KIND 0\n"); }, [&] { pBlur = build("fs.vert", "aoblur.frag"); pSSR = build("fs.vert", "ssr.frag"); }, [&] { pTAA = build("fs.vert", "taa.frag"); pTAAU = build("fs.vert", "taa.frag", "#define UP\n"); },
        [&] { pDown = build("fs.vert", "down.frag"); pUp = build("fs.vert", "up.frag"); pLum = build("fs.vert", "lum.frag"); }, [&] { pPost = build("fs.vert", "post.frag"); pEye = build("fs.vert", "eye.frag"); pHud = build("hud.vert", "hud.frag"); }, [&] { if (gCan.shares) for (int q = 0; q < 5; q++) pPane[q] = build("gbuffer.vert", "glass.frag", "#define KIND 0\n#define CLEARPANES\n#define PANES " + std::to_string(q) + "\n"); else pGlass = build("gbuffer.vert", "glass.frag", "#define KIND 0\n#define CLEARPANES\n"); pStain = build("gbuffer.vert", "stain.frag", std::string("#define KIND 0\n") + (web || getenv("STAINALL") ? "#define ALLOUT\n" : "")); }, [&] { pMirror = build("fs.vert", "mirror.frag"); }};
    const int n = int(sizeof all / sizeof *all); if (k >= 0 && k < n) all[k](); return n;
}
int Renderer::twins() { return tierNow() > 1 ? 2 : NEAR_; }
void Renderer::shadowMaps() {      // four, or those of sunmaps.cpp
    shKey = -1; /* there is nothing in them */ shadowLayers = sw(SW_KEPT) ? twice ? 9 + twins() : 9 : 4; if (!shadowTex) glGenTextures(1, &shadowTex); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, shadowTex); const bool half = sw(SW_KEPT) && gCan.half; glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, half ? GL_DEPTH_COMPONENT16 : GL_DEPTH_COMPONENT32F, shadowSize, shadowSize, shadowLayers, 0, GL_DEPTH_COMPONENT, half ? GL_UNSIGNED_SHORT : GL_FLOAT, nullptr);      /* 16 bits, half the memory and half the traffic. With one ruler of 2400 m for all maps their steps were 3.7 cm along the light, and the shade beside the frames of windows broke up into dots; now the near maps have a shorter one (DEEP in sunmaps.cpp) */
    for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_REPEAT);
    for (int k = 0; k < shadowLayers; k++) { if (!shadowFbo[k]) glGenFramebuffers(1, &shadowFbo[k]); glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[k]); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, shadowTex, 0, k); GLenum none = GL_NONE; glDrawBuffers(1, &none); }
}
void Renderer::mapsAndLetters() {      // the shadow maps, the letters of the menu, and chance numbers (frame.glsl, NOISEMAP)
    { const uint32_t none = 0; glGenTextures(1, &black); glBindTexture(GL_TEXTURE_2D, black); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, &none); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); }
    { std::vector<uint8_t> t(256 * 256); Rng g(9176); for (uint8_t& b : t) b = uint8_t(g.i(256)); glGenTextures(1, &texNoise); glBindTexture(GL_TEXTURE_2D, texNoise); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 256, 256, 0, GL_RED, GL_UNSIGNED_BYTE, t.data()); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); }
    auto clampOf = [](GLenum kind, GLenum how) { for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(kind, p, GLint(how)); };
    shadowMaps();
    int fw, fh, fc; std::vector<uint8_t> file; if (readFile(assetPath("assets/ui/font.png"), file)) { uint8_t* px = stbi_load_from_memory(file.data(), int(file.size()), &fw, &fh, &fc, 1); if (px) { glGenTextures(1, &texFont); glBindTexture(GL_TEXTURE_2D, texFont); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, fw, fh, 0, GL_RED, GL_UNSIGNED_BYTE, px); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); stbi_image_free(px); } }
}
// The programs that every picture needs; first what belongs to the window's own context and cannot be shared, then the rest, which another thread may make beside it (warm.cpp).
void Renderer::programs(bool mine) {
    if (mine) { glGenBuffers(1, &ubo); glGenVertexArrays(1, &vaoE); progFile(""); return; }
    for (int k = 0, n = programs(-1); k < n; k++) programs(k);
}
void Renderer::stuffs() { if (stuffsOn) return; stuffsOn = true; load::Step now("Weathering brick and stone"); loadPeople(); rss("people"); birdsLoad(*this); dogsLoad(*this); gear::load(*this); Soles::load(*this); aloftLoad(*this); load::pump(); rss("birds, things in hand"); loadMaterials(); }      // needs no world: a start that finds one kept does this while it is being read
bool Renderer::init(World& w) {
    world = &w; double t0 = nowSeconds(), t1 = 0; auto clampOf = [](GLenum kind, GLenum how) { for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(kind, p, GLint(how)); };
    { load::Step now("Counting the leaves"); load::away([&] { canopy.build(w); }); } if (!programsOn) { programs(true); programsOn = true; }
    if (sw(SW_BLOCKERS) || weldOn) kept::part("blockers", [&] { front.build(w); }, front.face, front.cell); /* else for tests only */ gCost[SW_BLOCKERS] = double(front.face.capacity() * sizeof(Blockers::Face) + front.cell.capacity() * sizeof(Blockers::Cell)) * 1e-6; rss("blockers"); { load::Step now("Preparing the light"); warmWait(); programs(false); /* never two at once who send and draw: a driver crashed at that, once in some thirty starts */ } { load::Step now("Carrying in statues and trees"); sendModels(w); } rss("models sent"); { load::Step now("Rounding the corners of the stones"); sendCorners(w); } rss("corners");
    stuffs(); if (gNoSheets) giveBack(); rss("sheets"); loadSprigs(); { load::Step now("Laying the paving"); loadGroundMap(w); rss("ground map"); loadOpenMap(); loadPaving(w); } rss("paving");
    mapsAndLetters(); if (gNoSheets) giveBack();
    rss("materials"); t1 = nowSeconds(); { load::Step now("Sowing the lawns"); markPanes(w); loadGrass(w); } rss("grass"); { load::Step now("Drawing the edges of the paths"); loadEdges(w); } rss("edges"); { load::Step now("Spreading dust and dry leaves"); loadSilt(w); load::pump(); loadMarks(w); loadPrint(w); load::pump(); loadCover(w); } rss("ground cover");
    { load::Step now("Looking round corners"); occOn = !getenv("NOOCCLUDE"); double t2 = nowSeconds(); if (occOn) kept::part("occluder", [&] { occ.build(w); }, occ.h, occ.out, occ.land, occ.hz), Cores::load(occ); fprintf(stderr, "occluder %.2fs\n", nowSeconds() - t2); }
    { load::Step now("Polishing the windows"); double t3 = nowSeconds(); MirrorMap M; kept::part(("mirror " + std::to_string(texSize) + (bc ? "" : " plain")).c_str(), [&] { M.build(w, gMean); }, M.hgt, M.wall, M.roof); mirR = M.rect(); auto mk = [&](GLuint& t, GLenum in, GLenum ty, const void* d) { glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, in, M.nx(), M.ny(), 0, GL_RGBA, ty, d); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); clampOf(GL_TEXTURE_2D, GL_CLAMP_TO_EDGE); }; mk(texHgt, GL_RGBA16F, GL_FLOAT, M.hgt.data()); mk(texWallC, GL_RGBA8, GL_UNSIGNED_BYTE, M.wall.data()); mk(texRoofC, GL_RGBA8, GL_UNSIGNED_BYTE, M.roof.data()); fprintf(stderr, "mirror map %.2fs\n", nowSeconds() - t3); }
    rss("occluder, mirror"); loadAutos(); { load::Step now("Carrying in the buildings"); uploadWorld(w); } rss("world uploaded");
    fprintf(stderr, "gpu setup %.1fs (materials %.1fs)\n", nowSeconds() - t0, t1 - t0); return true;
}
void vtxLayout() { glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, 0, 32, (void*)0); glEnableVertexAttribArray(1); glVertexAttribPointer(1, 4, LIFT ? GL_UNSIGNED_INT_2_10_10_10_REV : GL_INT_2_10_10_10_REV, 1, 32, (void*)12); glEnableVertexAttribArray(2); glVertexAttribPointer(2, 2, GL_FLOAT, 0, 32, (void*)16); glEnableVertexAttribArray(3); glVertexAttribPointer(3, 4, GL_UNSIGNED_BYTE, 1, 32, (void*)24); glEnableVertexAttribArray(4); glVertexAttribPointer(4, 4, GL_UNSIGNED_BYTE, 1, 32, (void*)28); }
// how far a copy reaches from its foot, stretched as gbuffer.vert does it
float Renderer::reach(size_t k, const Inst& i) const {
    const PG& G = pg[k]; const float R = G.R * i.scale, w = std::fabs((kindOf(k) == 1 || kindOf(k) == 2) && i.hw > 1.5f ? i.hw - 2 : i.hw > 50 ? i.hw - 100 : i.hw), h = std::fabs(upBy(i));      // a leaning tree, see gbuffer.vert
    switch (kindOf(k)) { case 0: return R + w * (G.A + 1) + h * G.A; case 3: return R * (1 + w + h); case 1: return R * (1 + std::max(w, h)) + .1f; default: return R * (1 + std::max(w, h)) + .4f; }      // plants: the wind, and sprays that turn towards the eye
}
// The box round one copy, wherever gbuffer.vert may put its corners. A tree is no ball round its foot: with the box of reach() one 21 m high was drawn although it stood behind the camera
void Renderer::bounds(size_t k, const Inst& i, vec3& lo, vec3& hi, float room) const {      // room: for the wind and for twigs widened to a pixel; more in shadow maps, whose soft edges are read from beside a thing
    const PG& G = pg[k]; if (G.Z1 < G.Z0) { const float R = reach(k, i); lo = i.p - vec3{R, R, R}; hi = i.p + vec3{R, R, R}; return; }
    const bool leans = i.hw > 1.5f; const float sz = i.scale * (1 + upBy(i)), up = std::max(0.f, G.Z1 * sz), w = G.W * i.scale * std::fabs(leans ? 1.f : 1 + i.hw) + (leans ? (i.hw - 2) * up : 0.f) + room;
    lo = i.p + vec3{-w, -w, std::min(0.f, G.Z0 * sz) - std::max(room, kindOf(k) == 1 ? 1.6f : 0.f) /* roots that follow a slope */}; hi = i.p + vec3{w, w, up + room};
}
// How far the finest version of a tree is from the eye: its models were made for the distance to its foot less its height, by which a plane tree of 30 m was drawn leaf by leaf from 40 m away. On a telephone it is taken to the box round the crown, the same for all models of one tree, for they hand over to each other
float Renderer::apart(size_t k, const Inst& i, vec3 eye) const {
    if (tierNow() > 0 || crown.size() != pg.size() || crown[k] < 0) return 0; vec3 lo, hi; bounds(size_t(crown[k]), i, lo, hi, .6f); return boxDist(eye, lo, hi); }
// From how many metres on a part has more than two triangles for every pixel that it covers in the picture that is drawn (telephones): then its next version is as good. By the faces of its box, of which a quarter is what one sees of them
float Renderer::fineTo(size_t k, int l, const Inst& i) const {
    const int of = tierNow() > 0 || world->protos[k].vehicle || world->protos[k].body > 0 || kindOf(k) ? -1 : nearby.serves.size() == pg.size() * 3 ? nearby.serves[k * 3 + size_t(l)] : -1; const uint32_t n = of >= 0 ? nearby.thing[size_t(of)].ni / 3 : 0; if (n < 500) return 1e9f;
    vec3 lo, hi; bounds(k, i, lo, hi, 0); const vec3 s = hi - lo; return .832f * float(rh) * std::sqrt((s.x * s.y + s.y * s.z + s.z * s.x) * .5f * 2 / float(n)); }
// a card of leaves that turns towards the eye (turnSpray in season.glsl): its middle, and how far a corner may get from there
static float sprayAt(const Vtx& v, vec3& c) {
    const int a = int(v.u), b = int(v.v); const float ox = float(a >> 2 & 2047) / 2047 * 2 - 1, oy = float(b >> 2 & 2047) / 2047 * 2 - 1, oz = 1 - std::fabs(ox) - std::fabs(oy), t = std::max(-oz, 0.f); const vec3 d = normalize(vec3{ox + (ox >= 0 ? -t : t), oy + (oy >= 0 ? -t : t), oz});
    const vec3 u = normalize(cross(d, std::fabs(d.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), w = cross(d, u); const float r = float(a >> 13) / 512 * 2 * PI, L = float(b >> 13 & 1023) / 1023 * 4; const vec3 s = u * std::cos(r) + w * std::sin(r); c = v.p - (s * ((a & 1) - .5f) + d * (.5f - (b & 1))) * L; return .84f * L;
}
// the copies of one model, sorted into squares of 16 m (32 m for buildings), which are drawn or left out as one
// The square a copy lies in
static uint64_t squareOf(const Proto& P, const Inst& i) {
    if (P.vehicle && (i.ex[0] & 16)) return uint64_t(1) << 62 | uint64_t(i.seed * 1024);      // one that drives is a group of its own, behind all others: movers()
    const float cs = P.tree || P.foliage || P.vehicle ? 16.f : 32.f; return uint64_t(int(std::floor(i.p.x / cs)) + 4000) << 20 | uint64_t(int(std::floor(i.p.y / cs)) + 4000);
}
void Renderer::addTo(std::vector<Range>& to, size_t k, const Inst& i, uint32_t at, bool next) const { if (next) to.push_back({at, 0, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}}); auto& r = to.back(); r.on = ++r.count; const float R = reach(k, i); r.lo = vmin(r.lo, i.p - vec3{R, R, R}); r.hi = vmax(r.hi, i.p + vec3{R, R, R}); }
void Renderer::group(size_t k) {
    auto& P = world->protos[k]; auto& I = world->inst[k]; pg[k].r.clear();
    { static std::vector<std::pair<uint64_t, uint32_t>> by; by.resize(I.size()); bool in = true; for (size_t j = 0; j < I.size(); j++) by[j] = {squareOf(P, I[j]), uint32_t(j)}, in &= !j || by[j - 1].first <= by[j].first; if (!in) { std::sort(by.begin(), by.end()); std::vector<Inst> to; to.reserve(I.size()); for (auto& q : by) to.push_back(I[q.second]); I.swap(to); } } /* what is alike stays in its order; every key is worked out once */ uint64_t last = ~0ull;
    for (size_t j = 0; j < I.size(); j++) { const uint64_t q = squareOf(P, I[j]); addTo(pg[k].r, k, I[j], uint32_t(j), q != last); last = q; }
    grouping(k);
}
// More copies of a model come in: those that are there and the new ones both lie in order, so they are put into one row without sorting. false: the time is up, the next picture goes on; until the row is whole the old one stays as it was
bool Renderer::takeIn(size_t k, const Inst* add, size_t n, double until) {
    auto& P = world->protos[k]; auto& I = world->inst[k]; auto& C = coming; const Inst* const old = asWas(k) /* the day is worked out anew for all of them */; if (C.k != k || C.had != I.size()) { C = {}; C.k = k; C.had = I.size(); C.to.reserve(C.had + n); }
    auto key = [&](size_t j, size_t end, const Inst* of) { return j < end ? squareOf(P, of[j]) : ~0ull; }; uint64_t x = key(C.a, C.had, old), y = key(C.b, n, add);
    while (C.a < C.had || C.b < n) {
        if ((C.a + C.b) % 512 == 511 && nowSeconds() > until) { return false; }
        const bool mine = x <= y; const uint64_t q = mine ? x : y; if (C.last != ~0ull && q < C.last) { C = {}; if (old != I.data()) std::copy(old, old + I.size(), I.begin()); I.insert(I.end(), add, add + n); group(k); return true; }      // they do not lie in order
        C.to.push_back(mine ? old[C.a] : add[C.b]); addTo(C.r, k, C.to.back(), uint32_t(C.to.size() - 1), q != C.last); C.last = q; if (mine) x = key(++C.a, C.had, old); else y = key(++C.b, n, add); }
    I.swap(C.to); pg[k].r.swap(C.r); C = {}; grouping(k); return true;
}
// A model's copies lie in new squares
void Renderer::grouping(size_t k) {
    hood.ok = false; grouped++; askAnew(k); if (keptAt.made >= 0) keptAt.fresh.push_back(uint32_t(k)); auto& I = world->inst[k];
    pg[k].lo = {1e9f, 1e9f, 1e9f}; pg[k].hi = {-1e9f, -1e9f, -1e9f}; for (auto& r : pg[k].r) { pg[k].lo = vmin(pg[k].lo, r.lo); pg[k].hi = vmax(pg[k].hi, r.hi); }
    // Dead leaves on a level bed above a wall (the beds round Low): from below nothing of them can be seen, and yet they were up to a fifth of all triangles of the view from the plaza to Low
    if (const std::string& n = world->protos[k].name; !world->protos[k].foliage && (n == "leaf_drift" || n.rfind("leaf_plane", 0) == 0)) for (auto& r : pg[k].r) { float lo = 1e9f, hi = -1e9f; for (uint32_t j = r.first; j < r.first + r.count; j++) lo = std::min(lo, I[j].p.z), hi = std::max(hi, I[j].p.z); if (hi - lo < .12f) r.under = lo - .5f; }
    pg[k].rows.clear();      // makeLists fills them again
    Sight::grouped(uint32_t(k));
}
// The meshes go to the graphics card last, and each is let go of as soon as it is there: from then on they would only cost memory.
static void drop(Mesh& m) { std::vector<Vtx>().swap(m.v); std::vector<uint32_t>().swap(m.i); }
void giveBack() {
#ifdef __GLIBC__
    malloc_trim(0);
#elif defined(__APPLE__)
    malloc_zone_pressure_relief(nullptr, 0);
#endif
}
// The meshes of all models go up one by one before anything else is loaded, and each is freed at once: textures and maps then fill the room that they leave. Only the coarsest version of a thing stays until the mirror map is made.
void Renderer::sendModels(World& w) {
    // The wire of the tree lamps in its finest form belongs to the tree one stands beside, not to each whose crown reaches over one: told by the trunk, no longer by the box round the crown. One sixth of all triangles of College Walk in winter were wire
    for (auto& P : w.protos) if (P.name.rfind("wire_", 0) == 0 && P.nlod == 2 && !getenv("WIREBOX")) P.body = 1, P.dist[0] = 6, P.dist[1] = 26;
    fprintf(stderr, "models: %d are drawn as another one from afar\n", shareFar(w));
    if (getenv("MODELSTATS")) {      // which models need the most memory
        std::vector<std::pair<double, size_t>> q; for (size_t k = 0; k < w.protos.size(); k++) { double b = 0; for (int l = 0; l < 3; l++) b += double(stow::corners(w, k, l)) * 32e-6 + double(stow::indices(w, k, l)) * 4e-6; q.push_back({b, k}); } std::sort(q.rbegin(), q.rend()); double all = 0; for (auto& e : q) all += e.first;
        fprintf(stderr, "models: %zu, together %.0f MB\n", q.size(), all); for (size_t k = 0; k < q.size(); k++) fprintf(stderr, "  %6.1f MB %5zu placed  %s\n", q[k].first, w.inst[q[k].second].size(), w.protos[q[k].second].name.c_str());
    }
if (!stow::on) crownsWhole(w); /* while the meshes are here; only a cook asks for it, and a cook packs nothing */ hasTwigs.assign(w.protos.size(), 0); for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].foliage) { auto m = stow::mats(w, k); const bool any = m[8] || m[9]; m.reset(8); m.reset(9); const bool all = m.none(); hasTwigs[k] = any ? all ? 2 : 1 : 0; }
    pg.assign(w.protos.size(), {}); kindP.clear(); for (auto& P : w.protos) kindP.push_back(P.foliage ? 2 : P.tree ? 1 : P.vehicle || P.veil ? 3 : 0);
    for (size_t k = 0; k < w.protos.size(); k++) if (!kindP[k]) { std::bitset<128> m; for (auto& l : w.protos[k].lod) for (size_t t = 2; t < l.i.size(); t += 3) m.set(l.v[l.i[t]].mat & 127); kindP[k] |= uint8_t(m.any() ? stuffOf(m) << 2 : 0); }
    for (int k = 0; k < 5; k++) if (const std::string l = kindLacks(w, {kindP.begin(), kindP.end()}, k); !l.empty()) { fprintf(stderr, "%s %d are made of %s too, which src/kind_materials.inc does not know: the program is made anew with every material\n", k == 4 ? "the still world, list" : "placed things of kind", k, l.c_str()); known[k] = false; if (k == 4) { for (auto& p : pStill[NCLASS - 1]) dropProg(p.id), p = {}; continue; } dropProg(pInst[0][k].id); pInst[0][k] = compileInst(false, k); }
    if (const std::string l = shareLacks(w, {kindP.begin(), kindP.end()}); !l.empty()) fprintf(stderr, "no small program for Windows draws these, add them to shares() in src/matclass.cpp:%s\n", l.c_str());
    size_t npv = 0, npi = 0; std::vector<uint8_t> need(w.protos.size()); for (size_t k = 0; k < need.size(); k++) need[k] = !w.inst[k].empty() || !w.protos[k].name.compare(0, 11, "fall_leaves") /* placed anew with every day: seasons.cpp */; for (size_t k = 0; k < need.size(); k++) if (need[k]) for (int l = 0; l < w.protos[k].nlod; l++) npv += stow::corners(w, k, l), npi += stow::indices(w, k, l);
    if (getenv("MATKINDS")) { std::map<int, size_t> c[4]; for (size_t k = 0; k < need.size(); k++) if (need[k]) for (int l = 0; l < w.protos[k].nlod; l++) for (auto& v : w.protos[k].lod[l].v) c[kindP[k] & 3][v.mat]++; for (int q = 0; q < 4; q++) { fprintf(stderr, "MATKIND %d:", q); for (auto& m : c[q]) fprintf(stderr, " %d(%zu)", m.first, m.second); fprintf(stderr, "\n"); } }      // what models are made of, for kindDefs in matclass.cpp
    const bool sort = sw(SW_ORDER) || weldOn; const size_t copies = weldOn ? 2 : 1; ordered = weldOn ? npi : 0; std::vector<std::vector<uint32_t>> near; double told[2] = {0, 0};      // for tests both orders, one behind the other
    std::vector<double> was(need.size() * 3, 0), is(was); auto order = [&](size_t q) { auto& P = w.protos[q / 3]; if (!need[q / 3] || int(q % 3) >= P.nlod) return; auto& M = P.lod[q % 3]; auto o = neighbours(M.i, M.v.size()); const double n = double(M.i.size() / 3); was[q] = n * corners(M.i, M.v.size(), 16); is[q] = n * corners(o, M.v.size(), 16); (weldOn ? near[q] : M.i).swap(o); };
    if (sort) { near.resize(weldOn ? need.size() * 3 : 0); load::away([&] { parallelFor(int(need.size() * 3), [&](int q) { if (!stow::has(size_t(q) / 3)) order(size_t(q)); }); }); }      // what is packed comes when it is its turn
    glGenVertexArrays(1, &vaoP); glBindVertexArray(vaoP); glGenBuffers(1, &vboP); glBindBuffer(GL_ARRAY_BUFFER, vboP); stillBuffer(GL_ARRAY_BUFFER, stow::card.on ? 0 : npv * 32, nullptr); GLuint iboQ = 0; if (weldOn) { glGenBuffers(1, &iboQ); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboQ); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, npi * copies * 4, nullptr); } glGenBuffers(1, &iboP); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboP); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, stow::card.on ? 0 : npi * copies * 4, nullptr); npv = npi = 0; size_t left[2] = {0, 0};
    // worked out for some models at a time, all processors at once, then sent in their order
    struct Sent { std::vector<uint32_t> pi, qi, pn, qn /* the same in the order of neighbours */; size_t v = 0, i = 0, left[2] = {0, 0}; bool on = false; }; std::vector<Sent> out(w.protos.size() * 3); for (size_t k = 0; k < w.protos.size(); k++) for (int l = 0; l < 3; l++) { auto& M = w.protos[k].lod[l]; Sent& o = out[k * 3 + size_t(l)]; o.v = npv; o.i = npi; const size_t mi = stow::indices(w, k, l); o.on = need[k] && l < w.protos[k].nlod && mi; if (o.on) npv += stow::corners(w, k, l), npi += mi; }
    auto prepare = [&](size_t k) {
        if (need[k] && stow::has(k)) { stow::back(w, k); if (sort) for (size_t l = 0; l < 3; l++) order(k * 3 + l); } auto& P = w.protos[k]; pg[k].R = P.radius; if (need[k]) for (int l = 0; l < P.nlod; l++) for (auto& v : P.lod[l].v) { pg[k].R = std::max(pg[k].R, length(v.p)); if (!kindOf(k)) pg[k].A = std::max(pg[k].A, std::max(std::fabs(v.u), std::fabs(v.v))); else if (kindOf(k) < 3) { vec3 c = v.p; const float r = kindOf(k) == 2 && v.v > 8e6f ? sprayAt(v, c) : 0; auto& G = pg[k]; if (G.Z1 < G.Z0) G.Z0 = 1e9f, G.Z1 = -1e9f, G.W = 0; G.W = std::max(G.W, length(vec2{c.x, c.y}) + r); G.Z0 = std::min(G.Z0, c.z - r); G.Z1 = std::max(G.Z1, c.z + r); } }
        for (int l = 0; l < 3; l++) { auto& M = P.lod[l]; Sent& o = out[k * 3 + size_t(l)]; pg[k].first[l] = uint32_t(o.i); pg[k].count[l] = o.on ? uint32_t(M.i.size()) : 0; if (!o.on) continue; o.pi.reserve(M.i.size()); if (!weldOn) { for (uint32_t i : M.i) o.pi.push_back(uint32_t(o.v) + i); continue; }
            const bool tree = kindOf(k) == 1; auto key = [&, tree](const Vtx& v) { Vtx q = v; if (!tree) memset(&q.n, 0, sizeof q.n); q.c[0] = q.c[1] = q.c[2] = 0; return q; };      // what gbuffer.vert reads for a shadow
            const auto a = alike(M.v.size(), [&](size_t i) { return hashOf(&M.v[i], 32); }, [&](size_t i, size_t j) { return !memcmp(&M.v[i], &M.v[j], 32); }), b = alike(M.v.size(), [&](size_t i) { const Vtx q = key(M.v[i]); return hashOf(&q, 32); }, [&](size_t i, size_t j) { const Vtx x = key(M.v[i]), y = key(M.v[j]); return !memcmp(&x, &y, 32); });
            o.qi.reserve(M.i.size()); for (uint32_t i : M.i) { o.pi.push_back(uint32_t(o.v) + a[i]); o.qi.push_back(uint32_t(o.v) + b[i]); } if (sort) { auto& N = near[k * 3 + size_t(l)]; o.pn.reserve(N.size()); o.qn.reserve(N.size()); for (uint32_t i : N) { o.pn.push_back(uint32_t(o.v) + a[i]); o.qn.push_back(uint32_t(o.v) + b[i]); } std::vector<uint32_t>().swap(N); } for (size_t i = 0; i < M.v.size(); i++) { o.left[0] += a[i] == i; o.left[1] += b[i] == i; } } };
    int turn = 0; for (size_t k0 = 0, k1; k0 < w.protos.size(); k0 = k1) {
        size_t some = 0; for (k1 = k0; k1 < w.protos.size() && (k1 == k0 || some < 1500000); k1++) for (int l = 0; l < 3; l++) if (out[k1 * 3 + size_t(l)].on) some += stow::corners(w, k1, l);
        load::away([&] { parallelFor(int(k1 - k0), [&](int q) { prepare(k0 + size_t(q)); }); });
        for (size_t k = k0; k < k1; k++) { auto& P = w.protos[k]; int last = P.nlod - 1; while (last > 0 && P.lod[last].v.empty()) last--; /* of a tree the far model is a thing of its own */ for (int l = 0; l < 3; l++) { auto& M = P.lod[l]; Sent& o = out[k * 3 + size_t(l)]; if (o.on) { if (Slabs::turned()) for (auto* q : {&o.pi, &o.pn, &o.qi, &o.qn}) turnTriangles(q->data(), q->size()); if (weldOn) { glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboQ); stillPart(GL_ELEMENT_ARRAY_BUFFER, o.i * 4, o.qi.size() * 4, o.qi.data()); stillPart(GL_ELEMENT_ARRAY_BUFFER, (ordered + o.i) * 4, o.qn.size() * 4, o.qn.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboP); }
            if (stow::card.on) stillPart(GL_ARRAY_BUFFER, 0, 0, nullptr) /* only so that the buffers after it keep their numbers, which are written down with the world */, stow::card.put(o.v, M.v.data(), M.v.size()), stow::card.put(o.i, o.pi.data(), o.pi.size()); else stillPart(GL_ARRAY_BUFFER, o.v * 32, M.v.size() * 32, M.v.data()), stillPart(GL_ELEMENT_ARRAY_BUFFER, o.i * 4, o.pi.size() * 4, o.pi.data()); if (weldOn) stillPart(GL_ELEMENT_ARRAY_BUFFER, (ordered + o.i) * 4, o.pn.size() * 4, o.pn.data()); for (int e = 0; e < 2; e++) left[e] += o.left[e]; } o = {}; if (l != last) drop(M); } if (!(k & 15)) load::pump(); }
        if (slices() && !(++turn & 3)) giveBack();      // what is sent lay in small pieces that the C library keeps
    }
    stow::drop(); if (sort) { for (double q : was) told[0] += q; for (double q : is) told[1] += q; fprintf(stderr, "order: corners worked out for a triangle %.2f, in the order of neighbours %.2f\n", told[0] / std::max<size_t>(1, npi / 3), told[1] / std::max<size_t>(1, npi / 3)); }
    vtxLayout(); for (int k = 5; k < 9; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); }
    if (weldOn) { gCost[SW_SLIM] += double(npi) * 4e-6; glGenVertexArrays(1, &vaoQ); glBindVertexArray(vaoQ); glBindBuffer(GL_ARRAY_BUFFER, vboP); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboQ); for (int k = 5; k < 9; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); } glBindVertexArray(vaoP); fprintf(stderr, "models: %zu corners, %zu differ, %zu for shadows\n", npv, left[0], left[1]); } giveBack(); fprintf(stderr, "models: %zu tris, %zu verts, %.0f MB\n", npi / 3, npv, npv * 32e-6 + npi * 4e-6);
}
void Renderer::sendCorners(World& w) {      // the search needs a gigabyte for a moment, so it comes while little else is there
    double t0 = nowSeconds(); static const bool off = getenv("NOCORNERS"); { std::vector<uint64_t> ed; auto& R = w.stains; const size_t nv = R.v.size(), ni = R.i.size(); std::vector<Vtx> rv; std::vector<uint32_t> ri;      // the search also adds what runs down under sills (weather.cpp)
        kept::part(weldOn ? "corners welded" : "corners", [&] { ed = off ? std::vector<uint64_t>(w.st.v.size(), 0u) : findCorners(w); rv.assign(R.v.begin() + long(nv), R.v.end()); ri.assign(R.i.begin() + long(ni), R.i.end()); R.v.resize(nv); R.i.resize(ni); corner = cornerBits(ed); { auto& V = w.st.v; same = alike(V.size(), [&](size_t i) { return hashOf(&ed[i], 8, hashOf(&V[i], 32)); }, [&](size_t a, size_t b) { return ed[a] == ed[b] && !memcmp(&V[a], &V[b], 32); }); } }, ed, corner, same, rv, ri); R.v.insert(R.v.end(), rv.begin(), rv.end()); R.i.insert(R.i.end(), ri.begin(), ri.end()); glGenVertexArrays(1, &vaoS); glBindVertexArray(vaoS); GLuint b; glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); stillBuffer(GL_ARRAY_BUFFER, ed.size() * 8, ed.data()); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); sideOf.swap(ed); } giveBack(); fprintf(stderr, "corners %.2fs\n", nowSeconds() - t0);
}
void Renderer::uploadWorld(World& w) {
    size_t ni = 0; for (size_t k = 0; k < w.protos.size(); k++) { for (auto& l : w.protos[k].lod) drop(l); w.inst[k].shrink_to_fit(); group(k); if (!(k & 63)) load::pump(); ni += w.inst[k].size(); }
    auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<uint32_t> idx, si; std::vector<vec3> P;
    const bool plain = sw(SW_FARWORLD); kept::part(weldOn ? plain ? "still welded" : "still welded whole" : plain ? "still" : "still whole", [&] { const double tc = nowSeconds(); std::vector<uint8_t> cls = classify(w, corner); std::vector<std::pair<uint64_t, uint32_t>> key(nt); fprintf(stderr, "classes of materials %.2fs\n", nowSeconds() - tc);
    parallelFor(int((nt + 65535) / 65536), [&](int b) { for (size_t t = size_t(b) * 65536; t < std::min(nt, size_t(b + 1) * 65536); t++) { vec3 c = (m.v[m.i[t * 3]].p + m.v[m.i[t * 3 + 1]].p + m.v[m.i[t * 3 + 2]].p) * (1 / 3.f); bool nr = std::fabs(c.x) < 600 && std::fabs(c.y) < 800; float s = nr ? 64.f : 320.f; int i = int(std::floor(c.x / s)) + 2000, j = int(std::floor(c.y / s)) + 2000; key[t] = {uint64_t(nr) << 40 | uint64_t(i) << 20 | uint64_t(j), uint32_t(t)}; } });
    std::sort(key.begin(), key.end()); idx.assign(nt * 3, 0); chunks.clear(); std::vector<size_t> cell;
    // Every cell is cut into short runs, so that little is drawn that no pixel shows. The triangles keep their order: far away, surfaces a few centimetres apart have the same depth, and what is drawn later wins.
    for (size_t t = 0; t < nt; t++) if (!t || key[t].first != key[t - 1].first) cell.push_back(t);
    cell.push_back(nt); 
    std::vector<uint8_t> cut(nt, 0);
    parallelFor(int(cell.size()) - 1, [&](int q) {
        const float room = key[cell[q]].first >> 40 ? 10.f : 60.f; vec3 lo, hi; size_t from = 0; float first = 0; auto longest = [](vec3 a, vec3 b) { vec3 e = b - a; return std::max(e.x, std::max(e.y, e.z)); };
        for (size_t t = cell[q]; t < cell[q + 1]; t++) { vec3 a = m.v[m.i[size_t(key[t].second) * 3]].p, b = m.v[m.i[size_t(key[t].second) * 3 + 1]].p, c = m.v[m.i[size_t(key[t].second) * 3 + 2]].p, l = vmin(a, vmin(b, c)), h = vmax(a, vmax(b, c)); const size_t n = t - from;
            if (t == cell[q] || n >= 2048 || (n >= 64 && longest(vmin(lo, l), vmax(hi, h)) > std::max(room, first * 1.3f))) { cut[t] = 1; from = t; lo = l; hi = h; first = longest(l, h); } else { lo = vmin(lo, l); hi = vmax(hi, h); if (n < 64) first = longest(lo, hi); } }
    });
    for (size_t t = 0; t < nt; t++) { if (cut[t]) chunks.push_back({uint32_t(t * 3), 0, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, int(std::upper_bound(cell.begin(), cell.end(), t) - cell.begin()) - 1}); auto& c = chunks.back(); c.count += 3; for (int k = 0; k < 3; k++) { uint32_t i = m.i[size_t(key[t].second) * 3 + k]; idx[t * 3 + k] = same.empty() ? i : same[i]; c.lo = vmin(c.lo, m.v[i].p); c.hi = vmax(c.hi, m.v[i].p); } }
    cells.assign(cell.size() - 1, {{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, int(chunks.size()), 0}); for (size_t q = 0; q < chunks.size(); q++) { auto& c = chunks[q]; auto& o = cells[c.cell]; o.lo = vmin(o.lo, c.lo); o.hi = vmax(o.hi, c.hi); o.first = std::min(o.first, int(q)); o.last = int(q) + 1; }
    // Near by, a run is drawn class by class (matclass.cpp). For that the triangles of a cell stand in the buffer once more, first by class and then by run: neighbours in view join into one draw. Far cells, which few eyes come near, only have their mixed runs twice.
    parts.clear(); for (auto& o : cells) { const bool near = key[chunks[size_t(o.first)].first / 3].first >> 40; std::vector<size_t> n(size_t(o.last - o.first) * NCLASS, 0); size_t sum[NCLASS] = {}; for (int q = o.first; q < o.last; q++) { auto& c = chunks[size_t(q)]; size_t* m = &n[size_t(q - o.first) * NCLASS]; for (size_t t = c.first / 3; t < (c.first + c.count) / 3; t++) m[cls[key[t].second]]++; }
        bool one = true; for (int q = o.first; q < o.last; q++) for (int k = 0; k < NCLASS; k++) sum[k] += n[size_t(q - o.first) * NCLASS + size_t(k)]; for (int k = 0; k < NCLASS; k++) one &= !sum[k] || sum[k] == (chunks[size_t(o.last) - 1].first + chunks[size_t(o.last) - 1].count - chunks[size_t(o.first)].first) / 3;
        size_t at[NCLASS], to = idx.size() / 3; for (int k = 0; k < NCLASS; k++) { at[k] = to; if (near) to += sum[k]; } if (near && !one) idx.resize(to * 3);
        for (int q = o.first; q < o.last; q++) { auto& c = chunks[size_t(q)]; const size_t* m = &n[size_t(q - o.first) * NCLASS]; const size_t t0 = c.first / 3, t1 = t0 + c.count / 3; c.part = uint32_t(parts.size()); const bool whole = one || (!near && m[cls[key[t0].second]] == t1 - t0); size_t w[NCLASS]; if (!near && !whole) { size_t p = idx.size() / 3; for (int k = 0; k < NCLASS; k++) { at[k] = p; p += m[k]; } idx.resize(p * 3); }
            for (int k = 0; k < NCLASS; k++) { w[k] = at[k]; if (m[k]) parts.push_back({uint32_t((whole ? t0 : at[k]) * 3), uint32_t(m[k] * 3), uint32_t(k)}); if (!whole) at[k] += m[k]; } c.parts = uint32_t(parts.size()) - c.part; if (!whole) for (size_t t = t0; t < t1; t++) { const size_t p = w[cls[key[t].second]]++ * 3; for (size_t k = 0; k < 3; k++) idx[p + k] = idx[t * 3 + k]; } } }
    if (!plain) for (auto& c : chunks) for (auto& f : c.far) f[0] = c.first, f[1] = c.count;
    decltype(key)().swap(key); std::vector<uint8_t>().swap(cls); std::vector<uint8_t>().swap(cut); std::vector<uint32_t>().swap(m.i); if (plain) {   // the coarser versions, cell by cell; they lie behind everything else, each version of a cell in one piece
        const double t1 = nowSeconds(); const size_t nc = cell.size() - 1; std::vector<uint8_t> shared(m.v.size(), 0); { const std::vector<uint32_t> one = alike(m.v.size(), [&](size_t i) { return hashOf(&m.v[i].p, 12); }, [&](size_t a, size_t b) { return !memcmp(&m.v[a].p, &m.v[b].p, 12); }); std::vector<uint32_t> owner(m.v.size(), ~0u); std::vector<uint8_t> two(m.v.size(), 0); for (size_t q = 0; q < nc; q++) for (size_t k = cell[q] * 3; k < cell[q + 1] * 3; k++) { uint32_t& o = owner[one[idx[k]]]; if (o == ~0u) o = uint32_t(q); else if (o != uint32_t(q)) two[one[idx[k]]] = 1; } for (size_t i = 0; i < one.size(); i++) shared[i] = two[one[i]]; }
        std::vector<std::array<CoarseList, COARSE>> made(nc); parallelFor(int(nc), [&](int q) { coarsen(m.v, sideOf, &idx[cell[size_t(q)] * 3], cell[size_t(q) + 1] - cell[size_t(q)], [&](uint32_t i) { return shared[i] != 0; }, made[size_t(q)].data()); });
        size_t sum[COARSE] = {}, sent = 0; { size_t more = 0; for (auto& a : made) for (auto& L : a) more += L.corner.size(); idx.reserve(idx.size() + more); } for (size_t q = 0; q < nc; q++) { size_t now = cell[q + 1] - cell[q]; for (int o = cells[q].first; o < cells[q].last; o++) { auto& c = chunks[size_t(o)]; for (auto& f : c.far) f[0] = c.first, f[1] = c.count; }      // until something plainer is there
            for (int l = 0; l < COARSE; l++) { auto& L = made[q][size_t(l)]; if (float(L.tri.size()) < .85f * float(now)) {      // a version that spares less is not worth its memory: the one before it serves on
                    now = L.tri.size(); size_t k = 0; for (int o = cells[q].first; o < cells[q].last; o++) { auto& c = chunks[size_t(o)]; const size_t end = (c.first + c.count) / 3 - cell[q], from = k; while (k < L.tri.size() && L.tri[k] < end) k++; for (int e = l; e < COARSE; e++) c.far[e][0] = uint32_t(idx.size() + from * 3), c.far[e][1] = uint32_t((k - from) * 3); }
                    idx.insert(idx.end(), L.corner.begin(), L.corner.end()); sent += now; } sum[l] += now; L = {}; } }
        fprintf(stderr, "coarser: %zu triangles, %zu and %zu left at %.0f and %.0f cm, %.0f MB, %.1fs\n", nt, sum[0], sum[1], COARSE_OFF[0] * 100, COARSE_OFF[1] * 100, double(sent) * 12e-6, nowSeconds() - t1); }
    fprintf(stderr, "classes: %zu runs in %zu parts, %.1f MB of indices more\n", chunks.size(), parts.size(), double(idx.size() - nt * 3) * 4e-6);
    
    if (weldOn) {      // for the shadow maps: places alone, each once, in the order of the triangles
        const double t1 = nowSeconds(); { const std::vector<uint32_t> front_(idx.begin(), idx.begin() + std::ptrdiff_t(nt * 3)); std::vector<uint8_t> u(m.v.size(), 0); size_t n = 0; for (uint32_t i : front_) n += !u[i], u[i] = 1; fprintf(stderr, "order: the still world needs %.2f corners for a triangle, %.2f if none were worked out twice\n", corners(front_, m.v.size(), 16), double(n) / double(nt)); }
        std::vector<uint32_t>().swap(same); std::vector<uint32_t> one = alike(m.v.size(), [&](size_t i) { return hashOf(&m.v[i].p, 12); }, [&](size_t a, size_t b) { return !memcmp(&m.v[a].p, &m.v[b].p, 12); }), id(m.v.size(), ~0u), left(nt * 3); si.swap(left); for (size_t k = 0; k < nt * 3; k++) { uint32_t& j = id[one[idx[k]]]; if (j == ~0u) { j = uint32_t(P.size()); P.push_back(m.v[idx[k]].p); } si[k] = j; }
        size_t used = 0; { std::vector<uint8_t> u(m.v.size(), 0); for (uint32_t i : idx) u[i] = 1; for (uint8_t x : u) used += x; } fprintf(stderr, "welded: %zu corners of %zu triangles, %zu differ, %zu places, %.0f MB more, %.2fs\n", m.v.size(), nt, used, P.size(), double(P.size() * 12 + si.size() * 4) * 1e-6, nowSeconds() - t1); }
    }, idx, chunks, cells, parts, si, P); gCost[SW_COUNT] = double(idx.size() - nt * 3) * 4e-6; std::vector<uint8_t>().swap(corner); std::vector<uint64_t>().swap(sideOf); std::vector<uint32_t>().swap(same);
    if (weldOn) {
        glGenVertexArrays(1, &vaoSS); glBindVertexArray(vaoSS); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, P.size() * 12, P.data()); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, 0, 12, (void*)0); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, si.size() * 4, si.data()); gCost[SW_SLIM] += double(P.size() * 12 + si.size() * 4) * 1e-6;
        std::vector<uint32_t>().swap(si); std::vector<vec3>().swap(P); }
    glBindVertexArray(vaoS); glGenBuffers(1, &iboS); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboS); if (Slabs::turned()) turnTriangles(idx.data(), idx.size()), Slabs::large = true; stillAway(GL_ELEMENT_ARRAY_BUFFER, idx.size() * 4, idx.data()); std::vector<uint32_t>().swap(idx);
    std::vector<uint32_t>().swap(m.i); load::pump();
    const size_t nv = m.v.size(); glGenBuffers(1, &vboS); glBindBuffer(GL_ARRAY_BUFFER, vboS); stillAway(GL_ARRAY_BUFFER, nv * 32, m.v.data()); vtxLayout(); drop(m);
    nGlass = int(w.gl.i.size()); if (nGlass) { glGenVertexArrays(1, &vaoG); glBindVertexArray(vaoG); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, w.gl.v.size() * 32, w.gl.v.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, w.gl.i.size() * 4, w.gl.i.data()); vtxLayout(); sheets::cut(sheets::GLASS, w.gl); } drop(w.gl);
    nStain = int(w.stains.i.size()); if (nStain) { glGenVertexArrays(1, &vaoSt); glBindVertexArray(vaoSt); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, w.stains.v.size() * 32, w.stains.v.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, w.stains.i.size() * 4, w.stains.i.data()); vtxLayout(); fprintf(stderr, "stains: %zu\n", w.stains.i.size() / 6); sheets::cut(sheets::STAINS, w.stains); } drop(w.stains); Skyline::load(*this, w); giveBack(); rss("still world sent");
    fprintf(stderr, "static %zu tris, %zu verts, %zu chunks; %zu prototypes, %zu instances, %zu lights\n", nt, nv, chunks.size(), w.protos.size(), ni, w.lights.size());
    lampGrid(w);
}
// What one frame draws into. A second set (switch "twin", off) takes turns with the first: then no pass has to wait until the frame before has read the same picture, if a chip and its driver make it wait. Nothing in them is used by the next frame.
void Renderer::frameTargets() { const int w2 = (rw + 1) / 2, h2 = (rh + 1) / 2;
    g0 = target(GL_RGBA8, rw, rh, GL_RGBA, GL_UNSIGNED_BYTE, false); g1 = target(GL_RGB10_A2, rw, rh, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, false); g2 = target(GL_RGBA16F, rw, rh, GL_RGBA, GL_HALF_FLOAT, false); depth = target(GL_DEPTH_COMPONENT32F, rw, rh, GL_DEPTH_COMPONENT, GL_FLOAT, false); fG = fbo({g0, g1, g2}, depth.id); if (gCan.shares) gP = target(GL_RGBA32UI, rw, rh, GL_RGBA_INTEGER, GL_UNSIGNED_INT, false), fP = fbo({gP}, depth.id);
    thin = gCan.float32 ? target(GL_R32F, w2, h2, GL_RED, GL_FLOAT, false, true) : target(GL_R16F, w2, h2, GL_RED, GL_HALF_FLOAT, false, true) /* not used there: gtao.frag looks into the depth itself */; glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST_MIPMAP_NEAREST);
    for (int k = 0; k < 4; k++) { glGenFramebuffers(1, &fThin[k]); ownedF.push_back(fThin[k]); glBindFramebuffer(GL_FRAMEBUFFER, fThin[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, thin.id, k); }
    ao = target(GL_RGBA16F, w2, h2, GL_RGBA, GL_HALF_FLOAT, false); fAO = fbo({ao}); aoB = target(GL_RGBA16F, w2, h2, GL_RGBA, GL_HALF_FLOAT, true); fAOB = fbo({aoB}); if (tierOf(tierNow()).ssr) { ssr = target(GL_RGBA16F, w2, h2, GL_RGBA, GL_HALF_FLOAT, true); fSSR = fbo({ssr}); } else ssr = {}; lit = target(GL_RGBA16F, rw, rh, GL_RGBA, GL_HALF_FLOAT, true); fLit = fbo({lit}); fGlass = fbo({lit}, depth.id);
}
void Renderer::swapTargets() {
    auto turn = [&] { std::swap(T.g0, g0); std::swap(T.g1, g1); std::swap(T.g2, g2); std::swap(T.depth, depth); std::swap(T.thin, thin); std::swap(T.ao, ao); std::swap(T.aoB, aoB); std::swap(T.ssr, ssr); std::swap(T.lit, lit); std::swap(T.fG, fG); std::swap(T.fThin, fThin); std::swap(T.fAO, fAO); std::swap(T.fAOB, fAOB); std::swap(T.fSSR, fSSR); std::swap(T.fLit, fLit); std::swap(T.fGlass, fGlass); };
    turn(); if (!T.on) { T.on = true; frameTargets(); gCost[SW_TWIN] = (rw * double(rh) * 32 + rw * double(rh) / 4 * 30) * 1e-6; /* the formats above */ }
}
// A strong computer that shows more of the same view from now on (hold.cpp, full): the picture that has come together so far is laid into the new, larger one, and the exposure stays, so that nothing jumps. Its weights are packed (taa.frag: laidIn) and no mean of two of them means anything: all begin with a middling one
void Renderer::regrow(int w, int h) {
    const bool had = haveLast && hist[hi].id && std::abs(w * H - h * W) < 2 * (w + h); const Tex old = hist[hi], lum[2] = {lumA[0], lumA[1]}, eyes[2] = {eye[0], eye[1]}; const GLuint from = fHist[hi], fl[2] = {fLumA[0], fLumA[1]}, fe[2] = {fEye[0], fEye[1]}; if (!had) return resize(w, h, ask);
    auto out = [](std::vector<GLuint>& all, GLuint id) { all.erase(std::remove(all.begin(), all.end(), id), all.end()); }; out(owned, old.id); out(ownedF, from); for (int k = 0; k < 2; k++) out(owned, lum[k].id), out(owned, eyes[k].id), out(ownedF, fl[k]), out(ownedF, fe[k]);
    resize(w, h, ask); const float weight[4] = {0, 0, 0, 6 / 21.f * 127 / 128}; glDisable(GL_SCISSOR_TEST);
    for (int k = 0; k < 2; k++) { glBindFramebuffer(GL_READ_FRAMEBUFFER, from); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fHist[k]); glBlitFramebuffer(0, 0, old.w, old.h, 0, 0, hist[k].w, hist[k].h, GL_COLOR_BUFFER_BIT, GL_LINEAR); glColorMask(0, 0, 0, 1); glClearBufferfv(GL_COLOR, 0, weight); glColorMask(1, 1, 1, 1);
        for (const auto& [now, was, f, g] : {std::tuple<Tex&, Tex, GLuint&, GLuint>{lumA[k], lum[k], fLumA[k], fl[k]}, {eye[k], eyes[k], fEye[k], fe[k]}}) { out(owned, now.id); out(ownedF, f); glDeleteTextures(1, &now.id); glDeleteFramebuffers(1, &f); now = was; f = g; owned.push_back(was.id); ownedF.push_back(g); } }
    glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteTextures(1, &old.id); glDeleteFramebuffers(1, &from); haveLast = true;
}
void Renderer::resize(int w, int h, float sc) {
    if (!owned.empty()) { glDeleteTextures(int(owned.size()), owned.data()); glDeleteFramebuffers(int(ownedF.size()), ownedF.data()); owned.clear(); ownedF.clear(); falls.a.id = 0; } W = w; H = h; ask = sc;
    // A big picture (a Retina display has 5 million pixels) is drawn with half its pixels, and taa.frag puts it together at full size from the pixels of several frames. Up to 1920 x 1200 every pixel is drawn.
    if (sc <= 0) { extern float gFloor; sc = std::max(std::min(gFloor, gQ.scale), std::min(gQ.scale, std::sqrt(gQ.drawn * 1e6f / (float(w) * h)))); if (sc > .92f) sc = 1; } scale = sc; rw = std::max(16, int(w * sc)); rh = std::max(16, int(h * sc)); hw = std::max(rw, w); hh = std::max(rh, h); up = hh > rh;
    T.on = false; frameTargets(); for (int k = 0; k < 2; k++) { hist[k] = target(GL_RGBA16F, hw, hh, GL_RGBA, GL_HALF_FLOAT, true); fHist[k] = fbo({hist[k]}); lumA[k] = target(GL_RG16F, 1, 1, GL_RG, GL_HALF_FLOAT, false);      /* and how fast it changes, for a camera that is slow to follow (Air) */ fLumA[k] = fbo({lumA[k]}); }
    int bw = hw, bh = hh; for (int k = 0; k < 6; k++) { bw = std::max(2, bw / 2); bh = std::max(2, bh / 2); bloom[k] = gCan.float32 ? target(GL_R11F_G11F_B10F, bw, bh, GL_RGB, GL_FLOAT, true) : target(GL_RGBA16F, bw, bh, GL_RGBA, GL_HALF_FLOAT, true); fBloom[k] = fbo({bloom[k]}); } lumT = target(GL_RGBA16F, 64, 64, GL_RGBA, GL_HALF_FLOAT, true, true); fLum = fbo({lumT}); for (int k = 0; k < 2; k++) { eye[k] = target(GL_RG16F, 96, 54, GL_RG, GL_HALF_FLOAT, true); fEye[k] = fbo({eye[k]}); } haveLast = false; glWell("a change of size");
}
// ---- per frame --------------------------------------------------------------------
// With the switch "kept" the maps lie round the walker instead: sunmaps.cpp. Without it: four maps, each a square of whole texels round the part of the view it serves. The same point of the world always falls on the same texel, so while one walks about a map is kept: its texels stay where they are, only the
// strips that come into the square are drawn, over those that left it on the other side (the map is a torus, light.frag wraps). A tile more is drawn anew every frame, so that leaves in the wind and changes in
// what stands there reach every part of the maps within 4, 9 and 16 frames; the nearest map is drawn whole each time. Stills draw everything.
// Seen along the sunlight, the view is a wedge or a fan with the eye in it or before it. Lines round it in the square of a map (-1 to 1), with room for the reach of the softest shadow: light.frag looks for blockers up to 1.6 m aside.
std::vector<vec3> Renderer::viewFan(const Camera& cam, const mat4& m, float r, float wide) const {
    const float asp = float(rw) / rh, tf = std::tan(cam.fov * PI / 360), room = wide > 0 ? wide : gQ.nearEvery > 1 ? 1.35f : 1.01f /* the map serves the next frame as well, which may look a little aside */; const vec3 f = cam.dir(), up0 = vec3{0, 0, 1} * std::cos(cam.roll) + vec3{std::sin(cam.yaw), -std::cos(cam.yaw), 0} * std::sin(cam.roll), rt = normalize(cross(f, up0)), up = cross(rt, f); auto flat = [&](vec3 p) { vec4 q = m * vec4{p.x, p.y, p.z, 1}; return vec2{q.x, q.y}; };
    vec2 P[5] = {flat(cam.p)}; for (int k = 0; k < 4; k++) P[k + 1] = flat(cam.p + (f + rt * (asp * tf * room * (k & 1 ? 1 : -1)) + up * (tf * room * (k & 2 ? 1 : -1))) * 3000.f);
    std::vector<vec3> L; for (int a = 0; a < 5; a++) for (int b = 0; b < 5; b++) { if (a == b) continue; const vec2 e = P[b] - P[a]; const float l = length(e); if (l < 1e-6f) continue; const vec2 n{-e.y / l, e.x / l}; bool side = true; for (int k = 0; k < 5 && side; k++) side = k == a || k == b || dot(P[k] - P[a], n) > -1e-4f * l; if (side) L.push_back({n.x, n.y, 1.8f / r - dot(P[a], n)}); }      // all others on the left: a side of the hull
    return L;
}
void Renderer::placeShadows(const Camera& cam) {      // where the maps lie in this frame and which parts of them are drawn
    if (keptWas != sw(SW_KEPT)) { if (keptWas >= 0 && shadowLayers < (sw(SW_KEPT) ? 9 : 4)) shadowMaps(); keptWas = sw(SW_KEPT); shKey = -1; for (auto& s : sm) s.ok = false; } if (keptWas) { placeKept(cam); return; }
    for (int c = 0; c < KEPT; c++) { const float m = 6.f / shadowSize; F.held[c] = c < 4 ? vec4{m, m, 1 - m, 1 - m} : vec4{2, 2, -1, -1}; F.move[c] = {0, 0, 0, 0}; } F.cascade = {0, 0, 0, 0}; F.turn = {0, 0, 0, 0};
    static const int test = getenv("SHADOWKEEP") ? atoi(getenv("SHADOWKEEP")) : 0;      // to compare: 1 stills keep the maps too, 2 and without the tiles, 3 the window draws everything as stills do
    const bool keep = test ? test < 3 : accum < 0; const vec3 now = sunDirOf(look); const float key = float(preset * 2 + showDay()) * 1000 + dayShown; const int N = shadowSize; static const float ends[5] = {0, 13, 44, 150, 620}; static const int grid[4] = {1, 2, 3, 4};
    if (!keep || key != shKey || length(now - shL) > 3.5e-4f) { shKey = key; shL = now; for (auto& s : sm) s.ok = false; }      // the sun may run 1/50 of a degree ahead of the maps
    const float range = 1500, asp = float(rw) / rh, tf = std::tan(cam.fov * PI / 360); F.misc2.z = range; const vec3 f = cam.dir(); nCast = 0; bool moved = false; auto down = [N](long a) { return a >= 0 ? a / N : -((N - 1 - a) / N); };
    for (int c = 0; c < 4; c++) {
        if (!c && keep && gQ.nearEvery > 1 && sm[0].ok && frameNo % gQ.nearEvery) continue;      // as it was a moment ago
        const float n = ends[c] * .85f, e = ends[c + 1], k2 = tf * tf * (1 + asp * asp), cz = std::min(e, (n + e) * .5f * (1 + k2)), r = std::ceil(std::max(length(vec2{e - cz, e * std::sqrt(k2)}), length(vec2{cz - n, n * std::sqrt(k2)}))), tx = 2 * r / N;
        const vec3 ct = cam.p + f * cz; const mat4 v = lookDir({0, 0, 0}, -(c ? shL : now), {0, 0, 1}); vec4 q = v * vec4{ct.x, ct.y, ct.z, 1}; auto& s = sm[c]; long ox = long(std::floor(q.x / tx)) - N / 2, oy = long(std::floor(q.y / tx)) - N / 2; if (keep) q.z = c && s.ok && s.r == r && sw(SW_STRIPS) && std::fabs(q.z - s.z) < 90 ? s.z : std::floor(q.z / 64) * 64;
        // A strip costs whatever stands along it, however narrow it is: so the square follows in steps, one map in a frame.
        if (c && keep && s.ok && s.r == r && s.z == q.z && sw(SW_STRIPS)) { const long off = std::max(std::labs(ox - s.ox), std::labs(oy - s.oy)); if (off < 16 || (off < 32 && moved)) { ox = s.ox; oy = s.oy; } else moved = true; } q.x = (ox + N / 2) * tx; q.y = (oy + N / 2) * tx;
        F.shadow[c] = ortho(q.x - r, q.x + r, q.y - r, q.y + r, -q.z - range * .6f, -q.z + range * .4f) * v;
        auto draw = [&](const mat4& part, int vx, int vy, int x, int y, int w, int h) { if (casts.size() == nCast) casts.emplace_back(); auto& k = casts[nCast++]; k.map = k.layer = c; k.lamp = -1; k.ready = k.moves = k.squares = false; k.part = part; k.vx = vx; k.vy = vy; k.x = x; k.y = y; k.w = w; k.h = h; };
        const long X = std::max(ox, s.ox), Y = std::max(oy, s.oy), X1 = std::min(ox, s.ox) + N, Y1 = std::min(oy, s.oy) + N;      // what the old square and the new one share
        if (!c || !s.ok || s.r != r || s.z != q.z || X1 - X < N / 2 || Y1 - Y < N / 2) { s = {true, ox, oy, ox, oy, r, q.z, 0}; draw(F.shadow[c], 0, 0, 0, 0, N, N); }
        else {
            auto fill = [&](long x0, long x1, long y0, long y1) {      // from texel to texel of the world, in as many pieces as the edge of the map cuts it into
                if (x0 < x1 && y0 < y1) for (long j = down(y0 - s.by); j <= down(y1 - 1 - s.by); j++) for (long i = down(x0 - s.bx); i <= down(x1 - 1 - s.bx); i++) {
                    const long bx = s.bx + i * N, by = s.by + j * N, a0 = std::max(x0, bx), a1 = std::min(x1, bx + N), b0 = std::max(y0, by), b1 = std::min(y1, by + N);
                    draw(ortho((a0 - 1) * tx, (a1 + 1) * tx, (b0 - 1) * tx, (b1 + 1) * tx, -q.z - range * .6f, -q.z + range * .4f) * v, int(ox - bx), int(oy - by), int(a0 - bx), int(b0 - by), int(a1 - a0), int(b1 - b0)); } };
            fill(ox, X, oy, oy + N); fill(X1, ox + N, oy, oy + N); fill(X, X1, oy, Y); fill(X, X1, Y1, oy + N); s.ox = ox; s.oy = oy;
            const long i0 = down(ox - s.bx), j0 = down(oy - s.by);      // The two far maps by turns, two tiles of the one, then two of the other: each is as fresh as with one of both in every frame, but only one is asked for, taken in and written out
            static const bool both = getenv("NOSHADETURN") != nullptr; const int every = std::max(1, int(gQ.tileEvery)), turns = !both && c > 1 && every == 1 ? 2 : 1;
            if (test != 2 && (frameNo + c) % (every * turns) == 0) for (int left = turns; left > 0;) { const int g = grid[c], t = s.tile % (g * g), wide = std::min(left, g - t % g), tx0 = N * (t % g) / g, tx1 = N * (t % g + wide) / g, ty0 = N * (t / g) / g, ty1 = N * (t / g + 1) / g; s.tile += wide; left -= wide;
                for (long j = j0; j < j0 + 2; j++) for (long i = i0; i < i0 + 2; i++) fill(std::max(ox, s.bx + i * N + tx0), std::min(ox + N, s.bx + i * N + tx1), std::max(oy, s.by + j * N + ty0), std::min(oy + N, s.by + j * N + ty1)); }
            if (c == 1 && look.sun.x > .05f && (gQ.nearEvery < 2 || frameNo % gQ.nearEvery)) for (auto& m : shadowMovers(cam.p, 46, 5)) {      // cars under way take their shadows along: the squares round the nearest ones, too, every frame
                float lo[2] = {1e9f, 1e9f}, hi[2] = {-1e9f, -1e9f}; const vec2 l{-m.d.y, m.d.x}; for (int i = 0; i < 8; i++) { const float a = i & 1 ? m.hl + .2f : -m.hl - .2f - m.v * .05f, b = i & 2 ? m.hw + .25f : -m.hw - .25f; const vec4 g = v * vec4{m.p.x + m.d.x * a + l.x * b, m.p.y + m.d.y * a + l.y * b, m.p.z + (i & 4 ? (m.hl > 2.75f ? 3.4f : 2.1f) : 0), 1}; lo[0] = std::min(lo[0], g.x); hi[0] = std::max(hi[0], g.x); lo[1] = std::min(lo[1], g.y); hi[1] = std::max(hi[1], g.y); }
                fill(std::max(ox, long(lo[0] / tx) - 2), std::min(ox + N, long(hi[0] / tx) + 2), std::max(oy, long(lo[1] / tx) - 2), std::min(oy + N, long(hi[1] / tx) + 2)); }
        }
        if (!c) { wedge.clear(); const mat4& m = F.shadow[0]; if (sw(SW_WEDGE)) for (vec3 n : viewFan(cam, m, r)) wedge.push_back({n.x * m.at(0, 0) + n.y * m.at(1, 0), n.x * m.at(0, 1) + n.y * m.at(1, 1), n.x * m.at(0, 2) + n.y * m.at(1, 2), n.x * m.at(0, 3) + n.y * m.at(1, 3) + n.z}); }
        F.wrap[c] = {float((s.ox - s.bx) - down(s.ox - s.bx) * N) / N, float((s.oy - s.by) - down(s.oy - s.by) * N) / N, tx, 0};
    }
}
void Renderer::shadows() {
    const int N = shadowSize; if (keptDue && turning.copy >= 0) { glDisable(GL_SCISSOR_TEST); glBindFramebuffer(GL_READ_FRAMEBUFFER, shadowFbo[13]); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, shadowFbo[turning.copy < KEPT ? turning.copy : turning.copy + 4]); glBlitFramebuffer(0, 0, N, N, 0, 0, N, N, GL_DEPTH_BUFFER_BIT, GL_NEAREST); turning.copy = -1; }
    if (!nCast) return; glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.5f, sw(SW_KEPT) && gCan.half ? 0.f : 2.f); /* the second in steps of the map: of 24 bits and more two are nothing, of 16 bits half of one moved the shade under the hem of a sleeve by a pixel */ glEnable(GL_SCISSOR_TEST); bool clamps = false;
    for (size_t k = 0; k < nCast; k++) {
        auto& t = casts[k]; const bool keeps = t.lamp < 0 && keptDue; const int base = keeps && t.map >= KEPT ? t.map - KEPT : t.map; const mat4& M = t.turned ? turning.m : F.shadow[!keeps || !t.moves ? t.map : t.people ? KEPT2 + t.map : KEPT2 + KEPT]; const float* m = t.lamp < 0 ? M.m : t.part.m; const bool other = !k || casts[k - 1].layer != t.layer; if (const bool press = keeps && gCan.half && gCan.clamps; press != clamps) { clamps = press; if (press) glEnable(GL_DEPTH_CLAMP); else glDisable(GL_DEPTH_CLAMP); } if (other) glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[t.layer]); if (t.lamp < 0 && !t.moves) glViewport(t.vx, t.vy, N, N); else glViewport(t.x, t.y, t.w, t.h); if (!t.adds && (!t.moves || other || t.alone)) { if (t.moves && !t.alone) glScissor(0, 0, N, N); else glScissor(t.x, t.y, t.w, t.h); glClear(GL_DEPTH_BUFFER_BIT); } /* a layer of what moves is emptied as a whole: then a chip with tiles need not read in what was there */ glScissor(t.x, t.y, t.w, t.h);
        if (!t.list.runs.n.empty()) { glUseProgram(pShS.id); glUniformMatrix4fv(pShS.u("uLVP"), 1, 0, m); glUniform1i(pShS.u("uTable"), Slabs::TABLE); glDisable(GL_CULL_FACE); glBindVertexArray(vaoSS && sw(SW_SLIM) ? vaoSS : vaoS); drawRuns(t.list.runs, squares.get()); }
        drawInst(t.list, pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); });
        if (t.squares) { vec4 q[6]; frustum(t.part, q); Distant::cast(*this, m, q, keeps ? base - 3 : -1); } if (t.lamp < 0 && keptDue && !t.moves && !t.adds) inside::cast(*this, M, base, &t.part); if (t.ready && (!t.moves || !t.people)) continue; casting = t.moves ? &t : nullptr;      // what moves has a layer of its own (sunmaps.cpp)
        if (!Soles::cast(*this, M, base)) castPeople(M, base); if (gQ.animals) birdsCast(*this, M, base), dogsCast(*this, M, base); gear::cast(*this, M, base); casting = nullptr; if (t.lamp < 0 && !keptDue) inside::cast(*this, F.shadow[t.map], t.map);
    }
    if (clamps) glDisable(GL_DEPTH_CLAMP); glDisable(GL_SCISSOR_TEST); glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}
// PASSTIME=1: milliseconds spent per pass, printed every 8 frames (glFinish between passes, so only for profiling)
// PASSTIME=2: the graphics card's own clock, no waiting processor in it: the median of the last 20 of every 30 frames, so that other work on the machine weighs little. "go 1 KEYS" and "wait 1" in a script for --film are 30 frames
static void cardTick(const char* nm) {
#ifndef __EMSCRIPTEN__
    static std::vector<std::pair<std::string, std::vector<double>>> T; static GLuint q = 0; static int n = 0; if (!q) glGenQueries(1, &q); else { glEndQuery(GL_TIME_ELAPSED); GLuint64 ns = 0; glGetQueryObjectui64v(q, GL_QUERY_RESULT, &ns); const std::string s = nm ? nm : "between"; size_t k = 0; while (k < T.size() && T[k].first != s) k++; if (k == T.size()) T.push_back({s, {}}); if (n % 30 >= 10) T[k].second.push_back(double(ns) * 1e-6); }
    if (nm && !strcmp(nm, "post") && ++n % 30 == 0) { double sum = 0; std::string l; for (auto& e : T) { if (e.second.empty()) continue; std::sort(e.second.begin(), e.second.end()); const double m = e.second[e.second.size() / 2]; sum += m; char b[80]; snprintf(b, sizeof b, "%s %.2f  ", e.first.c_str(), m); l += b; e.second.clear(); } printf("card %d: %s= %.2f ms\n", n / 30, l.c_str(), sum); fflush(stdout); }
    glBeginQuery(GL_TIME_ELAPSED, q);
#endif
}
static void tick(const char* nm) { if (pace::on) pace::mark(nm); if (gMeter.on) gMeter.mark(nm); static const bool on = getenv("PASSTIME") != nullptr; if (!on) return; static const bool card = !strcmp(getenv("PASSTIME"), "2"); if (card) return cardTick(nm); static std::vector<std::pair<std::string, double>> T; static double last = nowSeconds(); static int n = 0; glFinish(); double t = nowSeconds(); if (nm) { size_t k = 0; while (k < T.size() && T[k].first != nm) k++; if (k == T.size()) T.push_back({nm, 0}); T[k].second += t - last; if (!strcmp(nm, "post") && ++n % 8 == 0) { for (auto& q : T) { printf("%s %.2f  ", q.first.c_str(), q.second / 8 * 1000); q.second = 0; } printf("ms\n"); } } last = t; }
// The walk's camera as fitted to its film (tools/light_fit.py). One camera for every light; only the white balance goes with the hour.
struct Lens { float slope = 1.02f, half = 1.45f, shoulder = 3.5e-4f, sat = .82f, vignette = .45f, sharp = .04f, fade = .35f, evenHi = 1, evenLo = 1, deep = 0; vec3 wb{1, 1, 1}; vec4 shade{0, 0, 0, 0}; };
vec2 stoneWet();      // fall.cpp
int facesBefore(const std::vector<PersonDraw>& all, const Camera& c, const mat4& m, float aspect, float share, vec4 at[4], float w[4]);      // facelight.cpp
static Lens lensOf(const Preset& P, int preset, float dusk, float phone) {
    Lens L; L.wb = P.grade; if (P.base) L.wb = mix(kPresets[0].grade, P.grade, std::min(1.f, dusk / .35f)); (void)preset;
    if (P.sun.x > 0 || !strcmp(P.id, "free")) { L.shoulder = 5e-5f; L.sat = 1; L.vignette = .28f; L.fade = .15f; }      // sunshine: the film has none; a longer shoulder holds blue sky and sunlit stone together
    if (phone > 0) { std::function<void(float&, float)> to = [&](float& a, float b) { a = mixf(a, b, phone); }; to(L.slope, 1.28f); to(L.half, 1.98f); to(L.shoulder, 0); to(L.sat, .82f); to(L.vignette, .15f); to(L.fade, 0); to(L.evenHi, .80f); to(L.evenLo, .73f);
        const float high = phone * smoothstep(8, 22, P.el); to = [&](float& a, float b) { a = mixf(a, b, high); }; to(L.slope, 1.28f); to(L.half, 1.98f); to(L.shoulder, 1e-5f); to(L.sat, .78f); to(L.evenHi, .77f); to(L.evenLo, .66f); }      // any hour but under a closed deck: fitted to the brightness percentiles of a walk filmed in July and of 18 dated photographs (percentiles, not pixel by pixel: small misfits of the camera would always vote for a flatter curve); one curve at noon and at six in the evening, only the evening-out of light and shade differs (README "The camera")
    L.deep = .5f * phone * smoothstep(-5.5f, -.5f, P.el);      // fitted to two films by day; the deep blue of the sky after sunset stays
    { const float s = dot(P.sun, vec3{.2126f, .7152f, .0722f}) / 101 * phone * smoothstep(3, 12, P.el); if (const char* e = getenv("SHADELOOK")) /* .10,.60,.16,.56: how a telephone draws the shade of a sunny day (fitted to the September film); left out of the ordinary picture */ { vec4 q; if (sscanf(e, "%f,%f,%f,%f", &q.x, &q.y, &q.z, &q.w) == 4) L.shade = {q.x * s, q.y * s, q.z, q.w}; } }      // light is measured against the sun's: a white wall in the sun sends back about 6 at 40 degrees, one in open shade .3
    if (const char* e = getenv("LENS")) sscanf(e, "%f,%f,%f,%f,%f,%f,%f,%f,%f,%f", &L.slope, &L.half, &L.shoulder, &L.sat, &L.vignette, &L.sharp, &L.fade, &L.evenHi, &L.evenLo, &L.deep); if (const char* e = getenv("EVLOX")) L.evenLo *= float(atof(e)); return L;
}
// Glare of the lens, as a share of the light at six widths: a tight halo and a faint wide one. The widths are parts of the picture's height, whatever its size in pixels.
static void glareWeights(int rh, float w[6]) {
    static float A[3] = {.026f, .004f, .0007f}; static bool once = false; if (!once) { once = true; if (const char* e = getenv("GLARE")) sscanf(e, "%f,%f,%f", &A[0], &A[1], &A[2]); }
    static const float S[3] = {.004f, .016f, .06f}; for (int k = 0; k < 6; k++) w[k] = 0;
    for (int j = 0; j < 3; j++) { float t = std::log2(S[j] * rh) - 1; int k = int(std::floor(t)); float f = t - k; if (k < 0) { k = 0; f = 0; } if (k > 4) { k = 4; f = 1; } w[k] += A[j] * (1 - f); w[k + 1] += A[j] * f; }
}
// The haze of bare crowns: gbuffer.frag leaves out the twigs that veil.frag lays over the picture, so it may do that only once both programs of the haze stand, or the crowns would be thin meanwhile. Asked for before the door (Cook::rest)
void Renderer::veilMake() { if (!pVeil.id) pVeil = build("gbuffer.vert", "veil.frag", surfaceDefs(false) + "#define INST\n#define KIND 2\n#define VEIL\n"), pVeilUp = build("fs.vert", "veilup.frag"); }
bool Renderer::veilNow() { static const bool off = getenv("NOVEIL"); if (off || idPass || !sw(SW_VEIL) || hasTwigs.empty()) return false; veilMake(); return madeYet(pVeil) && madeYet(pVeilUp); }
void Renderer::surface(Prog& p, const Camera& cam) {      // what every program of the surface shader reads
    glUniform1f(p.u("uVeil"), veiled && !idPass ? gVeilK : 0.f); glUniform1f(p.u("uVeilV"), veiled && !idPass ? 1.f : 0.f);     grassUniforms(p, cam, 5, false); if (texNoise) bind(12, GL_TEXTURE_2D, texNoise, p, "uNoise"); edgeUniforms(p, 13); bind(7, GL_TEXTURE_2D, texMarks, p, "uMarks"); glUniform4f(p.u("uMarksR"), mkR.x, mkR.y, mkR.z, mkR.w); static const bool noSilt = getenv("NOSILT"); bind(9, GL_TEXTURE_2D, texSilt, p, "uSilt"); glUniform4f(p.u("uSiltR"), slR.x, slR.y, noSilt ? 0 : slR.z, slR.w); bind(0, GL_TEXTURE_2D_ARRAY, texAlb, p, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, texNrm, p, "uNrm"); bind(2, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); bind(3, GL_TEXTURE_2D, texMat, p, "uMat"); bind(10, GL_TEXTURE_2D_ARRAY, texRooms, p, "uRooms"); glUniform1i(p.u("uRoomRow"), roomRow); bind(4, GL_TEXTURE_2D, texGz, p, "uGz"); bind(6, GL_TEXTURE_2D, texEdge, p, "uEdge"); glUniform4f(p.u("uEdgeR"), edR.x, edR.y, edR.z, edR.w); glUniform4f(p.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w); if (p.u("uCarN") >= 0) autoMaps(p); if (gPacked) glUniform1i(p.u("uTable"), Slabs::TABLE), glUniform1i(p.u("uSides"), Slabs::TABLE + 1);
}
void cardStats();      // cardstats.cpp
void paneFor(Renderer& r, void* prog);      // inside.cpp
void Renderer::frame(const Camera& cam, float dt, GLuint outFbo) { cardStats();
    // In a browser there is one purse for all that is put in while somebody walks: a quarter of the time that a picture has on this device, without what is put in itself, at least 4 ms (a weak device with five pictures a second would else wait minutes for the city farther off), not less than 8 while copies and skyline come, which show from the gate, more where somebody only stands, and half of it after a picture that came late.
    // What takes more is paid off by the next pictures, in which nothing is put in (web_room for the blocks from afar), but for things that are missing in sight
    if (web) { static float usual = .0167f, stood = 0; static vec3 at{0, 0, 0}, to{0, 0, 0}; const bool late = dt > 1.5f * usual; usual += (clampf(dt - webWork * .001f, .008f, .24f) - usual) * .1f; webWork = 0; const vec3 look = cam.dir(); stood = length(cam.p - at) < .002f && dot(look, to) > .999999f ? stood + dt : 0; at = cam.p; to = look; const float share = std::max(purseLeast, clampf(250 * usual, 4, 60)); purse = (stood > .7f ? std::max(share, std::min(16.f, share * 1.6f)) : share) * (late ? .5f : 1); owed = std::max(0.f, owed - purse); } const bool later = web && (owed > 0 || yields) && !lacks && accum < 0; if (owed <= 0) yields = false; /* a block from afar was sent away meanwhile: it is its turn */ if (nearby.reach > 0) lacks = !stepNearby(cam, accum >= 0 ? 1000 : later ? 0 : 1); if (web) webWork += tookPieces; if (web) { static float asks = 2; /* what only looking round costs in every picture is no debt */ if (tookPieces < asks) asks = tookPieces; else asks = std::min(6.f, asks + (tookPieces - asks) * .02f); owed = std::min(40.f, owed + std::max(0.f, tookPieces - asks * 1.5f)); }
    tick(nullptr);
    fallStep(*this, dt); day.step(*this, dt); tick("sky"); if (day.on) dayForced = std::floor(day.m.day); const Preset& P = look; const int skip = gMeter.skip; setDay(dayForced >= 0 ? dayForced : P.season ? kSummerDay : kWinterDay); canopy.show(*this, dayShown); stats[0] = stats[1] = stats[2] = 0; if (!paused) clock += dt; auto halton = [](int i, int b) { float f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i /= b; } return r; };
    if (sw(SW_TWIN)) swapTargets();
    int jn = accum >= 0 ? 64 : up ? std::min(32, int(8.f * hh * hh / (rh * rh) + .5f)) : 8; vec2 j{(halton(frameNo % jn + 1, 2) - .5f) * 2 / rw, (halton(frameNo % jn + 1, 3) - .5f) * 2 / rh}; mat4 proj = perspective(cam.fov * PI / 180, float(rw) / rh, nearZ, 40000); mat4 view = lookDir(cam.p, cam.dir(), vec3{0, 0, 1} * std::cos(cam.roll) + vec3{std::sin(cam.yaw), -std::cos(cam.yaw), 0} * std::sin(cam.roll)); mat4 cur = proj * view, pj = proj; pj.at(0, 2) += j.x; pj.at(1, 2) += j.y;
    lodPx = std::max(1.f, 720.f / (hh * gQ.lines) * std::tan(cam.fov * PI / 360) / .52f);          // a small picture needs no more detail than its pixels can show
    F.vp = pj * view; F.invVP = inverse(F.vp); F.curVP = cur; F.prevVP = haveLast ? lastVP : cur; F.view = view; F.proj = proj; F.cam = {cam.p.x, cam.p.y, cam.p.z, accum >= 0 || still ? 0.f : float(clock)}; F.res = {float(rw), float(rh), 1.f / rw, 1.f / rh}; vec3 sd = sunDirOf(P); F.sunDir = {sd.x, sd.y, sd.z, P.disc > 0 ? .0062f : 0}; F.sunCol = {P.sun.x, P.sun.y, P.sun.z, P.sun.x > 0 ? 1.f : 0.f}; const vec3 shd = day.on ? day.shade : vec3{1, 1, 1}, skl = sky.light * shd; for (int k = 0; k < 4; k++) { const vec3 q = day.skyP[k] * shd; F.skyP[k] = {q.x, q.y, q.z, day.on ? k ? day.skyP[4][k - 1] * shd[k - 1] : 1.f : 0.f}; } F.skyP[4] = {day.lobeAt.x, day.lobeAt.y, day.lobeAt.z, day.lobeSun}; for (int k = 0; k < 9; k++) F.sh[k] = {sky.sh[k].x * shd.x, sky.sh[k].y * shd.y, sky.sh[k].z * shd.z, k == 0 ? skl.x : k == 1 ? skl.y : k == 2 ? skl.z : k == 3 ? std::max(0.f, std::log2(sky.w / 2048.f)) : 0};
    fallNumbers(F, accum >= 0 || still); F.year = yearAt(dayShown); F.moon = day.moon(); F.disc = day.on ? vec4{day.disc.x, day.disc.y, day.disc.z, 1} : vec4{P.sun.x * 900 * P.disc, P.sun.y * 900 * P.disc, P.sun.z * 900 * P.disc, 0}; F.disc.w = world ? clampf((100 - (cam.p.z - world->groundZ(cam.p.x, cam.p.y))) / 20, 0, 1) : 0;      /* light.frag: dark earth instead of sky below the horizon, up to 80 m above the ground */ F.bounce = day.on ? vec4{day.bounce.x, day.bounce.y, day.bounce.z, 0} : vec4{1, 1, 1, 0}; F.hour = {day.on ? P.lamps > 0 ? inside::rests(day.m.hour, look.el, day.m.day) ? 2.f : day.runs() ? std::min(1.f, .001f + .04f * day.burn()) /* while the clock runs they do not all go on at once: Light::from */ : 1.f : 0.f : P.lamps, day.on ? day.rooms : 1 + P.lamps * 1100, 0, day.on ? 1.f : 0.f}; F.v0a = {volOrg[0].x, volOrg[0].y, volOrg[0].z, volOn[0] ? 1.f : 0.f}; F.v0b = {volInv[0].x, volInv[0].y, volInv[0].z, 0}; F.v1a = {volOrg[1].x, volOrg[1].y, volOrg[1].z, volOn[1] ? 1.f : 0.f}; F.v1b = {volInv[1].x, volInv[1].y, volInv[1].z, 0}; static const float hazeBy = getenv("HAZE") ? float(atof(getenv("HAZE"))) : 1.f; F.fog = {P.fog * hazeBy, .008f, 20.f, chapel::within(cam.p) || inside::within(cam.p) ? -1.f : day.on ? day.mist : 0.f}; vec3 vertE = sky.sh[0] + P.sun * (.25f / PI); F.fogCol = {vertE.x, vertE.y, vertE.z, !day.on && !strcmp(P.id, "overcast") ? smoothstep(75.f, 110.f, cam.p.z) : 0.f}; F.misc = {float(frameNo % 4096), day.on ? weatherNow().wet : P.wet /* the light is worked out anew only while the sky changes; the ground dries after that */, P.lamps, P.lit}; F.misc2.x = (day.on ? P.lit > .37f && day.m.run < 0 /* in the day that all share they would change places before one's eyes twice in half an hour */ : P.lamps > .0135f) ? 1.f : 0.f; /* evening: which cars are about (gbuffer.vert) */ F.misc2.y = overcast() ? 1.f : 0.f; F.misc2.w = dot(vertE, vec3{.3f, .55f, .15f}) * P.interior; F.jit = {j.x, j.y, float(hh), float(rh) / hh}; F.hour.z = std::log2(float(rh) / hh) + (up ? tune[5] : 0);
    glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glDepthMask(GL_TRUE); glDisable(GL_BLEND); glCullFace(GL_BACK); nCast = 0; keptDue = false; if (P.sun.x > 0) { static mat4 keepSh[KEPT]; static vec4 keepC; static float keepZ = 1500; if (skip & SKIP_SHADOWS) F.misc2.z = keepZ; else if (accum <= 0) { placeShadows(cam); memcpy(keepSh, F.shadow, sizeof keepSh); keepC = F.cascade; keepZ = F.misc2.z; } else { memcpy(F.shadow, keepSh, sizeof keepSh); F.cascade = keepC; F.misc2.z = keepZ; } }
    if (P.sun.x > 0 || P.lamps <= 0 || !day.on) freeLamps(); else if (accum <= 0 && !(skip & SKIP_SHADOWS)) placeLamps(cam); sendLamps();
    lighten(); vec4 pl[6], plAll[6]; frustum(cur, pl); memcpy(plAll, pl, sizeof pl); chapel::narrow(cam, pl); if (!gMeter.on) tick("before"); Sight::look(cam.p); Distant::look(*this, cam); Plants::look(*this, cam); Behind::look(*this, cur, cam.p); if (pace::on) pace::mark("looked"); inside::begin(*this, cam, pl); if (pace::on) pace::mark("houses"); makeLists(cam, pl); if (!gMeter.on) tick("lists"); /* the processor's work, not the shadows' */ if (gMeter.count) return inside::end(*this); Waters::step(*this, cam, pl, dt); sendPeople(cam); birdsSend(*this, cam); dogsSend(*this, cam); if (keptDue) { glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, sizeof F, &F, GL_STREAM_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo); } /* a map that is kept must not hold the season and the wind of the frame before */ gear::send(*this); shadows(); if (!(skip & SKIP_MIRROR) && gQ.pictures) { const bool had = front.on; front.on = false; pictures(); front.on = had; }
    stepRooms(day.on, day.m.hour, P.lit);
    glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, sizeof F, &F, GL_STREAM_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo);
    overhead(cam); tick("shadows");
    // geometry
    veiled = veilNow(); const bool packed = gCan.shares && !idPass; glBindFramebuffer(GL_FRAMEBUFFER, packed ? fP : fG); glViewport(0, 0, rw, rh); float z4[4] = {0, 0, 0, 0}, one = 1; const GLuint u4[4] = {0, 0, 0, 0}; if (packed) glClearBufferuiv(GL_COLOR, 0, u4); else for (int k = 0; k < 3; k++) glClearBufferfv(GL_COLOR, k, z4); glClearBufferfv(GL_DEPTH, 0, &one); static bool warm = false; if (!warm && !idPass) { warm = true; warmStill(cam); } if (late) warmTake(); if (web && !idPass) warmLight(cam);
    const double tc = gMeter.on ? nowSeconds() : 0, cc = gMeter.on ? cpuSeconds() : 0; std::vector<std::pair<float, int>> vis; if (occOn) occ.look(cam.p); for (size_t q = 0; q < cells.size(); q++) { auto& c = cells[q]; if (seen(pl, c.lo, c.hi) && !(occOn && occ.hidden(c.lo, c.hi))) vis.push_back({boxDist(cam.p, c.lo, c.hi), int(q)}); } std::sort(vis.begin(), vis.end());      // the horizon is asked for whole cells: a small piece can lie behind a building and still be seen through its panes
    if (gMeter.on) gMeter.cull += nowSeconds() - tc, gMeter.cullCpu += cpuSeconds() - cc; glEnable(GL_CULL_FACE);
    if (!(skip & SKIP_GRASS)) { if (weatherNow().depth < .06f || idPass) drawGrass(pl, cam); /* deeper snow hides it */ drawCover(pl, cam); lying(cam); } tick("grass"); glEnable(GL_CULL_FACE);
    { glDisable(GL_CULL_FACE); /* a wall or parapet of one skin is seen from behind too */ glBindVertexArray(vaoS);
        // early.frag, for what is near: there shading is dearest, and Apple's chips, which else sort out by themselves what is hidden, cannot where a shader leaves pixels out (cornerCut)
        static std::vector<int> show; show.clear(); static std::vector<Behind::Seen> gBehind; if (Behind::on() && gBehind.size() != chunks.size()) gBehind.assign(chunks.size(), {});      // 0 off, 1 what is near, 2 all
        if (!(skip & SKIP_STATIC)) for (auto& v : vis) { if (Distant::takes(v.second)) continue; const float upTo = Distant::upTo(v.second); const bool sure = Sight::known(), ask = (sw(SW_RUNS) || sure) && occOn; const vec2 band = ask ? occ.band(cells[v.second].lo, cells[v.second].hi) : vec2{}; for (int q = cells[v.second].first; q < cells[v.second].last; q++) if ((upTo > 1e8f || boxDist(cam.p, chunks[q].lo, chunks[q].hi) < upTo) && Sight::still(uint32_t(q)) && seen(pl, chunks[q].lo, chunks[q].hi) && !front.hidden(chunks[q].lo, chunks[q].hi) && !(ask && (sure || boxDist(cam.p, chunks[q].lo, chunks[q].hi) > 200) && occ.hidden(chunks[q].lo, chunks[q].hi, band)) && !(Behind::on() && Behind::hides(gBehind[size_t(q)], chunks[q].lo, chunks[q].hi))) { if (sure && !show.empty() && show.back() >= cells[v.second].first && q > show.back() + 1 && q <= show.back() + 3) { uint32_t n = 0; for (int g = show.back() + 1; g < q; g++) n += chunks[size_t(g)].count; if (n < 900) for (int g = show.back() + 1; g < q; g++) show.push_back(g); } show.push_back(q); } }      // runs: one tower above the roofs no longer brings all that stands in its cell, down to the ground. Nearer than 200 m a piece may show through an arcade or a crack of what hides it: only where such places are known (sight.cpp) it is asked there too. One or two small pieces between two that are drawn go along: one draw instead of two
        if (early) { glColorMask(0, 0, 0, 0); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1, 8); glUseProgram(pEarly.id); if (squares) glUniform1i(pEarly.u("uTable"), Slabs::TABLE), glUniform1i(pEarly.u("uSides"), Slabs::TABLE + 1); for (int q : show) if (early > 1 || boxDist(cam.p, chunks[q].lo, chunks[q].hi) < 45) runs.add(chunks[q]); drawRuns(runs, squares.get()); glDisable(GL_POLYGON_OFFSET_FILL); glColorMask(1, 1, 1, 1); }
        drawStill(show, [&](const Chunk& c) { return boxDist(cam.p, c.lo, c.hi); }, cam); front.on = false; tick("static"); glEnable(GL_CULL_FACE); if (!(skip & SKIP_INST)) { if (veiled && !idPass) sortTwigs(seenList, cam), twigPass = 1; drawInst(seenList, pInst[idPass], [&](Prog& p) { surface(p, cam); }); twigPass = 0; if (static const bool ask = getenv("SEENQ"); ask && !idPass) { Unseen::on = true; glDepthFunc(GL_LEQUAL); glDepthMask(GL_FALSE); glColorMask(0, 0, 0, 0); drawInst(seenList, pInst[idPass], [&](Prog& p) { surface(p, cam); }); glColorMask(1, 1, 1, 1); glDepthMask(GL_TRUE); Unseen::on = false; Unseen::tell(*world); } if (gQ.sprigs) drawSprigs(cam, pl); } if (!idPass) { seePeople(cam, plAll); if (gQ.animals) birdsSee(*this, cam, pl), dogsSee(*this, cam, pl); gear::see(*this, cam, plAll /* in rooms too: what lies on a table */); if (gQ.animals > 1) aloftSee(*this, cam, pl); } }
    if (!(skip & SKIP_STATIC)) Distant::draw(*this, pl, cam);      // before the crowns of the skyline and what is seen through panes
    if (!(skip & SKIP_INST)) Plants::draw(*this, pl, cam);
    if (!(skip & SKIP_STATIC)) { LastCorner last; chapel::draw(*this, plAll, cam); inside::draw(*this, cam); Skyline::draw(*this, pl, cam); Cores::draw(*this, pl); } if (packed) unpackSurfaces(gP.id, fG, rw, rh);
    static const bool dry = getenv("NOWEATHER"); if (nStain && !idPass && !dry) {      // leaks and runs on the walls multiply the colour that is there (up to twice as bright)
        Prog& p = pStain; glUseProgram(p.id); bind(0, GL_TEXTURE_2D_ARRAY, texAlb, p, "uAlb"); glDepthMask(GL_FALSE);
        // Still the same targets, two of them shut: another set would mean that a chip with tiles writes everything out and reads it in again. A browser cannot shut them one by one; there the shader multiplies them by one (ALLOUT).
#ifdef __EMSCRIPTEN__
        glEnable(GL_BLEND);
#else
        static const bool all3 = getenv("STAINALL") != nullptr; if (all3) glEnable(GL_BLEND); else { for (int k = 1; k < 3; k++) glColorMaski(k, 0, 0, 0, 0); glEnablei(GL_BLEND, 0); }
#endif
        glBlendFuncSeparate(GL_DST_COLOR, GL_SRC_COLOR, GL_ZERO, GL_ONE); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-1, -6); glEnable(GL_CULL_FACE);
        glBindVertexArray(vaoSt); LastCorner last; sheets::draw(*this, sheets::STAINS, nStain, plAll, cam.p, 76); /* stain.frag: from 75 m on nothing is left of them */ glDisable(GL_POLYGON_OFFSET_FILL); glDisable(GL_BLEND); glColorMask(1, 1, 1, 1); glDepthMask(GL_TRUE);
    }
    if (!idPass && !(skip & SKIP_INST)) carShade();
    drawPrint(pl, cam);
    tick("things"); Waters::surface(*this); tick("water"); if (!idPass) washed::draw(*this, cam, dt); soak(); if (falls.on) tick("soak"); Behind::take(*this, cur, cam.p);
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); int w2 = ao.w, h2 = ao.h;
    if (!(skip & SKIP_AO)) { if (tierNow() > 0) glUseProgram(pThin.id), bind(0, GL_TEXTURE_2D, depth.id, pThin, "uDepth"); for (int k = 0; k < 4 && tierNow() > 0; k++) { glUniform1i(pThin.u("uK"), k); pass(pThin, fThin[k], std::max(1, w2 >> k), std::max(1, h2 >> k), true); } glUseProgram(pAO.id); bind(11, GL_TEXTURE_2D, thin.id, pAO, "uThin"); bind(0, GL_TEXTURE_2D, depth.id, pAO, "uDepth"); bind(1, GL_TEXTURE_2D, g1.id, pAO, "uG1"); bind(2, GL_TEXTURE_2D, hist[hi].id, pAO, "uPrev"); { static const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(3 + k, GL_TEXTURE_3D, vol[k], pAO, vn[k]); } bind(9, GL_TEXTURE_2D, texOpen, pAO, "uOpen"); bind(10, GL_TEXTURE_2D, texGz, pAO, "uGz"); { const vec4 q = canopy.floor && !getenv("NOTREEMAP") ? canopy.floorR : vec4{0, 0, 0, 0}; if (canopy.floor) bind(12, GL_TEXTURE_2D, canopy.floor, pAO, "uFloor"); glUniform4f(pAO.u("uFloorR"), q.x, q.y, q.z, q.w); } glUniform4f(pAO.u("uOpR"), opR.x, opR.y, opR.z, opR.w); glUniform4f(pAO.u("uGzR"), gzR.x, gzR.y, gzR.z, gzR.w); static const bool noBnc = getenv("NOBOUNCE"); glUniform1f(pAO.u("uBounce"), getenv("NOBACK") ? 0.f : haveLast && !noBnc ? 1.f : 0.f); pass(pAO, fAO, w2, h2, true); glUseProgram(pBlur.id); bind(0, GL_TEXTURE_2D, ao.id, pBlur, "uTex"); bind(1, GL_TEXTURE_2D, depth.id, pBlur, "uDepth"); bind(2, GL_TEXTURE_2D, g1.id, pBlur, "uG1"); pass(pBlur, fAOB, w2, h2, true); Soles::draw(*this, cam); }
    tick("ao");
    GLuint back = black; if (skip & SKIP_SSR) back = ssr.id ? ssr.id : black; else if (ssrOn && gQ.ssr && haveLast && ssr.id) { glUseProgram(pSSR.id); bind(0, GL_TEXTURE_2D, depth.id, pSSR, "uDepth"); bind(1, GL_TEXTURE_2D, g1.id, pSSR, "uG1"); bind(2, GL_TEXTURE_2D, hist[hi].id, pSSR, "uPrev"); bind(3, GL_TEXTURE_2D, g2.id, pSSR, "uG2"); glUniform1f(pSSR.u("uGleam"), inside::calm() ? 1.f : 0.f); { static const float rim = getenv("OLDSEAM") ? 0.f : 1.f; glUniform1f(pSSR.u("uSoftRim"), rim); } pass(pSSR, fSSR, w2, h2, true); back = ssr.id; }      // else one black pixel stands for the picture: nothing has to be emptied for it
    tick("ssr");
    if (!(skip & SKIP_LIGHT)) { const bool sk = !web && skinNear(), two = pLightWho.id != 0; static const bool whole = getenv("ONEHOUR") != nullptr; const int* fb = folk.box; if (whole) folk.box[0] = folk.box[1] = 0, folk.box[2] = rw, folk.box[3] = rh; const bool some = fb[2] > fb[0] && fb[3] > fb[1]; const int hk = hourAsk > 1 ? pHour[hourAsk - 2].id ? hourAsk - 2 : -1 : hourAsk ? hourNow() - 1 : -1; const bool checks = hk >= 0, tries = checks || hourNew >= 0; if (hourAsk && !checks) hourOther = -2; hourAsk = 0; if (checks) hourNew = hk; std::vector<float> seen[2]; auto keep = [&](int k) { seen[k].resize(size_t(rw) * size_t(rh) * 4); glReadPixels(0, 0, rw, rh, GL_RGBA, GL_FLOAT, seen[k].data()); }; for (int part = tries ? -1 : 0; part < (two && folk.seen && (some || sk) ? 2 : 1); part++) { Prog& p = part < 0 ? pHour[hourNew] /* one point, over which the whole program then draws: a driver does the last of its work when a program first draws */ : part ? pLightWho : lightFor();      /* people by a program of their own over the picture without them; no pass when nobody is in it */ glUseProgram(p.id); glUniform1f(p.u("uSkin"), sk ? 6.f : 0.f); glUniform1f(p.u("uShine"), skinTry[1]); if (sk) glUniform4f(p.u("uSkinBox"), float(skin.box[0]), float(skin.box[1]), float(skin.box[2]), float(skin.box[3])); int u = 0; bind(u++, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(u++, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(u++, GL_TEXTURE_2D, g2.id, p, "uG2"); bind(u++, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(u++, GL_TEXTURE_2D, aoB.id, p, "uAO"); bind(u++, GL_TEXTURE_2D, back, p, "uSSR"); bind(u++, GL_TEXTURE_2D, texLights, p, "uLights"); bind(u++, GL_TEXTURE_2D_ARRAY, shadowTex, p, "uSM"); bind(u++, GL_TEXTURE_2D, texLG, p, "uLG"); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(u++, GL_TEXTURE_3D, vol[k], p, vn[k]); bind(u++, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"); sendCarLamps(p, cam.p); if (part && sk) { glBindFramebuffer(GL_FRAMEBUFFER, skin.fb); glClearBufferfv(GL_COLOR, 1, z4); } if (part < 0 && !checks) { glEnable(GL_SCISSOR_TEST); glScissor(0, 0, 1, 1); } if (part > 0 && some) { glEnable(GL_SCISSOR_TEST); glScissor(fb[0], fb[1], fb[2] - fb[0], fb[3] - fb[1]); } pass(p, sk && (part || !two) ? skin.fb : fLit, rw, rh, !part || (checks && part < 0)); if (checks && part < 1) keep(part + 1); glDisable(GL_SCISSOR_TEST); } if (checks) { hourOther = 0; for (size_t q = 0; q < seen[0].size(); q += 4) hourOther += memcmp(&seen[0][q], &seen[1][q], 16) != 0; } if (tries) hourNew = -1; if (sk) scatter(); folk.seen = false; }
    if (ownNear()) ownScatter(); tick("light"); if (!(skip & SKIP_MIRROR)) {   // window panes: what they mirror
        Prog& p = pMirror; glUseProgram(p.id); int u = 0; bind(u++, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(u++, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(u++, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(u++, GL_TEXTURE_2D, back, p, "uSSR"); mirrorMaps(p, u); u += 5; const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(u++, GL_TEXTURE_3D, vol[k], p, vn[k]); bind(u++, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); pass(p, fLit, rw, rh); glDisable(GL_BLEND);
    }
    tick("mirror");
    drawVeil(seenList, cam); Plants::veil(*this, cam); tick("veil"); drawStrings(pl, cam); { LastCorner last; inside::glass(*this); }
    if (nGlass && !(skip & SKIP_GLASS)) { LastCorner last;   // clear glass: darken what is behind it, then add what it reflects
        for (int q = 0; q < (gCan.shares ? 5 : 1); q++) { Prog& p = gCan.shares ? pPane[q] : pGlass; glUseProgram(p.id); glBindFramebuffer(GL_FRAMEBUFFER, fGlass); glViewport(0, 0, rw, rh); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(k, GL_TEXTURE_3D, vol[k], p, vn[k]); bind(6, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"); mirrorMaps(p, 7); int nt = int(std::min<size_t>(8, world->mirrorTree.size())); glUniform1i(p.u("uTrees"), nt); if (nt) glUniform4fv(p.u("uTree"), nt, &world->mirrorTree[0].x); paneFor(*this, &p);
        glEnable(GL_DEPTH_TEST); glDepthMask(GL_FALSE); glEnable(GL_BLEND); glBindVertexArray(vaoG); for (int k = gCan.shares && q ? 1 : 0; k < (gCan.shares && !q ? 1 : 2); k++) { glUniform1i(p.u("uPass"), k); k ? glBlendFunc(GL_ONE, GL_ONE) : glBlendFunc(GL_ZERO, GL_SRC_COLOR); glBindVertexArray(vaoG); sheets::draw(*this, sheets::GLASS, nGlass, plAll, cam.p, 1e9f); inside::windows(); } glDisable(GL_BLEND); glDepthMask(GL_TRUE); glDisable(GL_DEPTH_TEST); }
    }
    if (!(skip & SKIP_GLASS)) carGlass();
    tick("glass"); Waters::drops(*this, false);
    if (!(skip & SKIP_TAA)) { Prog& p = up ? pTAAU : pTAA; glUseProgram(p.id); static const float hold = getenv("TAAHOLD") ? float(atof(getenv("TAAHOLD"))) : 8.f; static const float thin = getenv("TAATHIN") ? float(atof(getenv("TAATHIN"))) : 1.f; const float high = day.on ? smoothstep(0, 10, P.el) : 0.f; { const float h = std::pow(hold, high), in = inside::held(h); glUniform1f(p.u("uHold"), inside::within(cam.p) ? in : h); glUniform1f(p.u("uHoldIn"), in); } glUniform1f(p.u("uThin"), thin * trust * high);      /* fades with the height of the sun, whatever the weather; lamps at night are held back as ever */ if (up) { glUniform4f(p.u("uOut"), float(hw), float(hh), 1.f / hw, 1.f / hh); { const float r = 2 * float(rh + 1) / float(hh), k = std::min(1.f, r * r); const float m = float(rh + 1) / float(hh) / .7f; glUniform2f(p.u("uWide"), tune[0] * k, tune[7] * std::min(1.f, m * m)); }      /* below half of the lines the drawn pixels lie so far apart that some shown ones had none near them: the sum of the weights fell below what the shader divides by, and they went dark, in a regular screen, a little more with every frame. So from there on nearness is measured in drawn pixels. In motion that already begins below .7: at half of the lines every other shown pixel hardly took part in a frame and kept what was there before, and whatever moved had a chequered rim */ { const bool runs = day.runs() && P.sun.x > 0; glUniform4f(p.u("uKeep"), runs ? sunKeep[0] : tune[1], tune[2], runs ? sunKeep[1] : tune[3], tune[4]); } } bind(0, GL_TEXTURE_2D, lit.id, p, "uCur"); bind(1, GL_TEXTURE_2D, hist[hi].id, p, "uHist"); bind(2, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(3, GL_TEXTURE_2D, g2.id, p, "uG2"); glUniform2f(p.u("uSwing"), swing, cubic); { static float was[2] = {0, 0}; float d[2]; const bool near = train::below(cam.p); for (int k = 0; k < 2; k++) { const float y = train::now(k * 2 - 1).y * float(k * 2 - 1); d[k] = y - was[k]; was[k] = y; if (std::fabs(d[k]) > 5) d[k] = 0; /* the next train already, or a clock that was set */ } if (near) glUniform3f(p.u("uTrain"), d[0] - along, d[1] - along, -along); else glUniform3f(p.u("uTrain"), 0, 0, 0); along = 0; } { static bool sum = true; const float a = accum >= 0 ? float(accum) : !haveLast ? 0.f : sum ? -2.f : -1.f; sum = a >= 0; glUniform1f(p.u("uAccum"), a); static const float laid = getenv("NOLAID") ? 0.f : 1.f; glUniform1f(p.u("uLaid"), laid); } hi ^= 1; pass(p, fHist[hi], hw, hh, true); if (accum >= 0) accum++; else { tick("taa"); Waters::drops(*this, true); } }
    tick(accum < 0 && !(skip & SKIP_TAA) ? "drops" : "taa"); fall(cam, dt); if (falls.on) tick("rain");
    // bloom, exposure
    if (!(skip & SKIP_POST)) {
    const int nb = std::clamp(gQ.bloom, 4, 6); glUseProgram(pDown.id); for (int k = 0; k < nb; k++) { bind(0, GL_TEXTURE_2D, k ? bloom[k - 1].id : hist[hi].id, pDown, "uTex"); pass(pDown, fBloom[k], bloom[k].w, bloom[k].h, true); }
    glUseProgram(pLum.id); bind(0, GL_TEXTURE_2D, bloom[1].id, pLum, "uTex"); bind(1, GL_TEXTURE_2D, lumA[0].id, pLum, "uOld"); bind(2, GL_TEXTURE_2D, g2.id, pLum, "uG2"); glUniform3f(pLum.u("uP"), 0, 0, train::below(cam.p) ? .08f : 0.f); pass(pLum, fLum, 64, 64, true); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, lumT.id); glGenerateMipmap(GL_TEXTURE_2D); int li = frameNo & 1; bind(0, GL_TEXTURE_2D, lumT.id, pLum, "uTex"); bind(1, GL_TEXTURE_2D, lumA[li].id, pLum, "uOld"); glUniform3f(pLum.u("uP"), 1, !haveLast || accum >= 0 ? 1.f : 1 - std::exp(-dt * mixf(1.35f, .8f, lens) * inside::quick()), day.on ? day.phone : 0.f); glUniform1f(pLum.u("uAir"), air.on && accum < 0 ? std::min(dt, .05f) : 0.f);
    static bool facing = false; { static int left = 0; vec4 at[4]; float w[4]; const int n = sw(SW_FACES) && !air.on ? facesBefore(people, cam, cur, float(W) / float(H), 1 - inside::lit(), at, w) : 0; const bool cut = !haveLast || accum >= 0; left = n ? 600 : cut || air.on || !sw(SW_FACES) ? 0 : std::max(0, left - 1); facing = left > 0; /* the last of it goes within some seconds */ glUniform1f(pLum.u("uFaceT"), facing ? cut ? 1.f : 1 - std::exp(-dt / .6f) : -1.f);
        if (facing) { glUniform4fv(pLum.u("uFace"), 4, &at[0].x); glUniform4f(pLum.u("uFaceW"), w[0], w[1], w[2], w[3]); bind(3, GL_TEXTURE_2D, g0.id, pLum, "uG0"); bind(4, GL_TEXTURE_2D, hist[hi].id, pLum, "uSee") /* the whole picture: in the small ones the wall runs into the face */; } else { glUniform1i(pLum.u("uG0"), 3); glUniform1i(pLum.u("uSee"), 4); } }
    pass(pLum, fLumA[li ^ 1], 1, 1); if (P.lamps > 0) eyeOnRooms(fLumA[li ^ 1]);
    Lens L = lensOf(P, preset, dusk, day.on ? day.phone : 0.f); if (inside::lit() > 0) L.wb = L.wb * inside::white(); const float out = 1 - inside::lit() /* in a room with its lamps on it is a picture as by day */; if (day.on && day.down > 0) { L.evenLo = mixf(L.evenLo, mixf(.42f, .32f, day.night), day.down * out); L.evenHi = mixf(L.evenHi, .62f, day.down * out * (1 - day.night)); L.sat = mixf(L.sat, .86f, out * std::max(day.night, day.closed)); }      /* its night mode, which adds up many pictures, lifts the dark and takes colour away */ const bool filter = air.on && air.kind < 3; if (filter) { const int q = air.kind; L.evenLo = mixf(L.evenLo, 1, q == 1 ? .6f : .28f); L.evenHi = mixf(L.evenHi, 1, q == 1 ? .5f : q ? .05f : .18f); L.slope *= q == 1 ? 1.10f : 1.02f; L.sharp += q == 0 ? .05f : q == 1 ? .05f : 0; L.vignette *= .5f; }      /* a small sensor: it cannot hold sky and shade together, and its sharpening is seen */ if (L.evenLo < 1) for (int k = 0; k < 2; k++) { glUseProgram(pEye.id); bind(0, GL_TEXTURE_2D, k ? eye[0].id : bloom[3].id, pEye, "uTex"); glUniform1f(pEye.u("uPart"), float(k)); pass(pEye, fEye[k], 96, 54); }
    glUseProgram(pUp.id); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_SRC_ALPHA); float gw[6]; glareWeights(hh, gw); for (int k = nb; k < 6; k++) gw[nb - 1] += gw[k]; for (int k = nb - 2; k >= 0; k--) { bind(0, GL_TEXTURE_2D, bloom[k + 1].id, pUp, "uTex"); glUniform2f(pUp.u("uW"), k == nb - 2 ? gw[nb - 1] : 1.f, gw[k]); pass(pUp, fBloom[k], bloom[k].w, bloom[k].h); } glDisable(GL_BLEND);
    tick("bloom");
    // everything that shaders/camera.glsl asks for, on units 2 and 3; the program is in use and was built with HDR defined if hdr > 0
    auto camera = [&](Prog& p, float hdr) { if (hdr > 0) { const HdrKnee K = hdrKnee(L.slope, L.half, L.shoulder, hdr, std::max(.75f, day.on ? day.phone : P.base ? dusk : 0.f));      /* a grey sky too stands above paper white: it is several times as bright as the ground under it */ glUniform4f(p.u("uKnee"), K.at, K.light, K.steep, K.peak); glUniform1f(p.u("uLift"), K.lift); } bind(3, GL_TEXTURE_2D, eye[1].id, p, "uEye"); glUniform2f(p.u("uEven"), L.evenHi, L.evenLo); glUniform1f(p.u("uFaces"), facing ? 1.f : 0.f); glUniform1f(p.u("uOpen"), sw(SW_OPENSHADE) ? 1.f : 0.f); bind(2, GL_TEXTURE_2D, lumA[li ^ 1].id, p, "uLum"); glUniform1f(p.u("uDim"), day.on ? day.dim() * (1 - inside::lit() * std::max(smoothstep(-3.f, 6.f, P.el), inside::bright())) /* what is dark beside the day outside is not dark to an eye within */ : 0.f); { const vec2 q = inside::half(); glUniform2f(p.u("uHalf"), q.x, q.y); static const bool tell = getenv("METERDBG"); static const bool all = tell && atoi(getenv("METERDBG")) > 1; if (all) { float v[4], t[4] = {0, 1, 1, 1}; glBindFramebuffer(GL_READ_FRAMEBUFFER, fLumA[li ^ 1]); glReadPixels(0, 0, 1, 1, GL_RGBA, GL_FLOAT, v); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, lumT.id);
#ifndef __EMSCRIPTEN__
        glGetTexImage(GL_TEXTURE_2D, 6, GL_RGBA, GL_FLOAT, t);      // a browser has no such call
#endif
        fprintf(stderr, "faces %.3f ", v[1]); fprintf(stderr, "meter %.3f sees %.3f lit %.3f half %.3f %.3f key %.3f dim %.3f\n", v[0], mixf(t[0] / t[1], 2 * std::log2(t[2] / t[1]) - .70f, day.phone), inside::lit(), q.x, q.y, inside::key(), day.dim()); } else if (tell && accum >= 0) { float v[4]; glBindFramebuffer(GL_READ_FRAMEBUFFER, fLumA[li ^ 1]); glReadPixels(0, 0, 1, 1, GL_RGBA, GL_FLOAT, v); fprintf(stderr, "meter %.2f, room %.2f, key %.2f, dim %.2f\n", v[0], q.y, inside::key(), day.dim()); } } glUniform1f(p.u("uNight"), day.on ? day.night * (1 - inside::lit()) : 0.f); glUniform1f(p.u("uDeep"), day.on ? L.deep : 0.f); glUniform4f(p.u("uShade"), L.shade.x, L.shade.y, L.shade.z, L.shade.w); glUniform4f(p.u("uGrade"), L.wb.x, L.wb.y, L.wb.z, (L.sharp + .12f * gFilmed) * (up ? tune[6] : 1) + crisp * pace); glUniform4f(p.u("uCurve"), L.slope * (1 + .07f * gFilmed), L.half, L.shoulder, L.sat * (1 + .05f * gFilmed)); const vec2 drunk = stoneWet(); /* the camera must not make up for ground that turned dark in the rain, or steps full of water look as pale as dry ones: it gives back a third of what they lost */ glUniform4f(p.u("uPost"), P.expo + expoBias + inside::key() + .46f * gFilmed * (day.on ? 1 - .6f * day.night : 1.f), L.fade, L.vignette + .55f * lens + .16f * gFilmed, .012f + .010f * lens + .010f * gFilmed); glUniform1f(p.u("uLens"), lens); };
    auto post = [&](float hdr, GLuint outFbo) { if (hdr > 0 && !pPostH.id) pPostH = build("fs.vert", "post.frag", "#define HDR\n"); Prog& p = hdr > 0 ? pPostH : pPost; glUseProgram(p.id); camera(p, hdr); bind(0, GL_TEXTURE_2D, hist[hi].id, p, "uTex"); bind(1, GL_TEXTURE_2D, bloom[0].id, p, "uBloom"); static const float phone = getenv("FILMCAM") ? float(atof(getenv("FILMCAM"))) * .14f : 0.f; glUniform2f(p.u("uFilmCam"), std::max(phone, .10f * gFilmed), 1.08f - .52f * std::min(dusk, .75f)); pass(p, outFbo, W, H, true); }; for (auto& t : hdrToo) post(t.first, t.second);
    if (!filter) post(hdr, outFbo); else {      // first into a picture of its own, then through the drone's camera
        const int deep = hdr > 0; bool still = air.still && fAir; if (airT.w != W || airT.h != H || airHdr != deep) { if (fAir) { glDeleteFramebuffers(1, &fAir); glDeleteTextures(1, &airT.id); } airT = deep ? target(GL_RGBA16F, W, H, GL_RGBA, GL_HALF_FLOAT, true) : target(GL_RGBA8, W, H, GL_RGBA, GL_UNSIGNED_BYTE, true); fAir = fbo({airT}); airHdr = deep; owned.pop_back(); ownedF.pop_back(); /* it looks after the two itself: resize() and rescale() throw away all they own, and the numbers went to other pictures of the frame while the drone was still looking at them: a black sky */ still = false; }
        if (!still) post(hdr, fAir); Prog& p = deep ? pGogH : pGog; if (!p.id) p = build("fs.vert", "goggles.frag", deep ? "#define HDR\n" : ""); glUseProgram(p.id); bind(0, GL_TEXTURE_2D, airT.id, p, "uTex"); bind(1, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(2, GL_TEXTURE_2D, bloom[1].id, p, "uBloom"); bind(3, GL_TEXTURE_2D, bloom[3].id, p, "uWide"); bind(4, GL_TEXTURE_2D, lumA[li ^ 1].id, p, "uLum");
        if (!still) airClock = std::fmod(airClock + dt, 64.f); const float d = std::max(dt, .004f), open = mixf(1 / 90.f, 1 / 45.f, std::max(day.on ? day.night : 0.f, air.kind == 2 ? .8f : 0.f)); glUniform4f(p.u("uAir"), std::min(open / d, 1.6f), std::min(.011f / d, 1.2f), air.shake, air.weak); if (air.page) { if (!airPage) { glGenTextures(1, &airPage); airPageW = 0; } glActiveTexture(GL_TEXTURE5); glBindTexture(GL_TEXTURE_2D, airPage); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); if (airPageW != air.pageW) { glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, air.pageW, air.pageH, 0, GL_RED, GL_UNSIGNED_BYTE, air.page); for (int e : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, e, GL_CLAMP_TO_EDGE); for (int e : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, e, GL_LINEAR); airPageW = air.pageW; } else if (airPageAt != air.pageStamp) glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, air.pageW, air.pageH, GL_RED, GL_UNSIGNED_BYTE, air.page); airPageAt = air.pageStamp; glPixelStorei(GL_UNPACK_ALIGNMENT, 4); } bind(5, GL_TEXTURE_2D, air.page ? airPage : lumA[li ^ 1].id, p, "uOsd"); glUniform4f(p.u("uAir2"), float(air.kind), airClock, float(still), air.page ? 1.f : 0.f); pass(p, outFbo, W, H, true); }
    }
    tick("post");
    if (accum >= 0) pace = 0; else { const float go = std::min(1.f, length(cam.p - lastEye) / std::max(dt, .001f) / .5f + length(cam.dir() - lastDir) / std::max(dt, .001f) / .1f); pace += (go - pace) * std::min(1.f, dt * 10); } lastEye = cam.p; lastDir = cam.dir();
    inside::end(*this); soaked(); lastVP = cur; haveLast = true; frameNo++;
}
void Renderer::drawHud(const std::vector<float>& v, int ow, int oh) {
    if (v.empty()) return; if (!vaoH) { glGenVertexArrays(1, &vaoH); glGenBuffers(1, &vboH); } glBindVertexArray(vaoH); glBindBuffer(GL_ARRAY_BUFFER, vboH); glBufferData(GL_ARRAY_BUFFER, v.size() * 4, v.data(), GL_STREAM_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 4, GL_FLOAT, 0, 32, (void*)0); glEnableVertexAttribArray(1); glVertexAttribPointer(1, 4, GL_FLOAT, 0, 32, (void*)16);
    glDisable(GL_CULL_FACE); glDisable(GL_DEPTH_TEST); /* the shapes of the wheel wind both ways: with culling left on, a browser drew their soft rims alone */ glUseProgram(pHud.id); bind(0, GL_TEXTURE_2D, texFont, pHud, "uFont"); glUniform2f(pHud.u("uSize"), float(ow), float(oh)); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glDrawArrays(GL_TRIANGLES, 0, int(v.size() / 8)); glDisable(GL_BLEND);
}
// Measurement pass for comparing with photographs: material number, normal and depth per pixel, rows top first.
void Renderer::measure(const Camera& cam, std::vector<uint8_t>& mat, std::vector<float>& z) {
    if (!pInst[1][0].id) buildSurface(true);
    idPass = true; int a = accum; accum = 0; frame(cam, .016f, 0); accum = a; idPass = false; haveLast = false;      /* what is kept now holds material numbers instead of light: bins and door plates of the next view mirrored them, flat green with black dots */
    glBindFramebuffer(GL_FRAMEBUFFER, fG); std::vector<uint8_t> t(size_t(rw) * rh * 4); std::vector<float> d(size_t(rw) * rh); glReadPixels(0, 0, rw, rh, GL_RGBA, GL_UNSIGNED_BYTE, t.data()); glReadPixels(0, 0, rw, rh, GL_DEPTH_COMPONENT, GL_FLOAT, d.data()); glBindFramebuffer(GL_FRAMEBUFFER, 0);
    mat = t; z = d; for (int y = 0; y < rh; y++) { memcpy(&mat[size_t(y) * rw * 4], &t[size_t(rh - 1 - y) * rw * 4], size_t(rw) * 4); for (int x = 0; x < rw; x++) { float q = d[size_t(rh - 1 - y) * rw + x]; z[size_t(y) * rw + x] = q >= 1 ? 0 : F.proj.at(2, 3) / (q * 2 - 1 + F.proj.at(2, 2)); } }
}
// What the camera's curve is given: linear light, adaptation (log2), surface colour with baked occlusion, light of its own, screen-space occlusion; rows bottom first.
void Renderer::linear(std::vector<float>& o) {
    size_t n = size_t(rw) * rh; o.assign(1 + n * 12, 0); std::vector<float> t(n * 4); auto get = [&](GLuint fb, int att, int w, int h, float* d) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glReadBuffer(GLenum(GL_COLOR_ATTACHMENT0 + att)); glReadPixels(0, 0, w, h, GL_RGBA, GL_FLOAT, d); };
    float one[4]; get(fLumA[frameNo & 1], 0, 1, 1, one); o[0] = one[0]; get(fHist[hi], 0, rw, rh, t.data()); for (size_t i = 0; i < n; i++) for (int k = 0; k < 3; k++) o[1 + i * 12 + k] = t[i * 4 + k];
    get(fG, 0, rw, rh, t.data()); for (size_t i = 0; i < n; i++) for (int k = 0; k < 4; k++) o[1 + i * 12 + 3 + k] = k < 3 ? t[i * 4 + k] * t[i * 4 + k] : t[i * 4 + 3]; get(fG, 2, rw, rh, t.data()); for (size_t i = 0; i < n; i++) for (int k = 0; k < 4; k++) o[1 + i * 12 + 7 + k] = t[i * 4 + k];
    std::vector<float> a(size_t(aoB.w) * aoB.h * 4); get(fAOB, 0, aoB.w, aoB.h, a.data()); for (int y = 0; y < rh; y++) for (int x = 0; x < rw; x++) o[1 + (size_t(y) * rw + x) * 12 + 11] = a[(size_t(std::min(aoB.h - 1, y * aoB.h / rh)) * aoB.w + std::min(aoB.w - 1, x * aoB.w / rw)) * 4];
    glBindFramebuffer(GL_FRAMEBUFFER, fG); glReadBuffer(GL_COLOR_ATTACHMENT0); glBindFramebuffer(GL_FRAMEBUFFER, 0);
}
bool glWell(const char* where) {      // errors are kept by the driver until somebody asks, so a few places are enough: after what is made at the start, after a change of size, before a picture is saved
    static std::atomic<bool> well{true};
#ifdef __EMSCRIPTEN__
    if (oneByOne()) for (auto& a : gAsked) if (a.sent) return well;      // the answer would come only when the program that is on its way is made, which can take seconds; the page asks when none is (web/loader.js)
#endif
    for (int k = 0; k < 64; k++) { const GLenum e = glGetError(); if (!e) break; if (e == GL_OUT_OF_MEMORY) { if (well.exchange(false)) fprintf(stderr, "OUT OF GRAPHICS MEMORY: %s\n", where); } else if (e == GL_INVALID_FRAMEBUFFER_OPERATION) fprintf(stderr, "a picture to draw into is not complete: %s\n", where); } return well;
}
bool Renderer::capture(std::vector<uint8_t>& rgb) { if (const char* mf = getenv("METER")) { float l = 0; glBindFramebuffer(GL_FRAMEBUFFER, fLumA[frameNo & 1]); glReadPixels(0, 0, 1, 1, GL_RED, GL_FLOAT, &l); glBindFramebuffer(GL_FRAMEBUFFER, 0); if (FILE* f = fopen(mf, "a")) { fprintf(f, "%g\n", l); fclose(f); } } bool good = glWell("drawing"); if (const std::string f = pictureFault(*this); !f.empty()) fprintf(stderr, "PICTURE BROKEN: %s\n", f.c_str()); rgb.resize(size_t(W) * H * 3); std::vector<uint8_t> t(size_t(W) * H * 4); glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, t.data()); for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) memcpy(&rgb[size_t(y * W + x) * 3], &t[size_t((H - 1 - y) * W + x) * 4], 3);
    if (std::all_of(rgb.begin(), rgb.end(), [](uint8_t v) { return v == 0; })) { float l = 0; glBindFramebuffer(GL_FRAMEBUFFER, fLumA[0]); glReadPixels(0, 0, 1, 1, GL_RED, GL_FLOAT, &l); glBindFramebuffer(GL_FRAMEBUFFER, 0); fprintf(stderr, "a wholly black picture, measured brightness %g\n", l); good = false; }
    return good;
}
size_t Renderer::setAside(const std::string& prefixes, bool on) {
    static std::vector<std::pair<size_t, std::vector<Range>>> kept; hood.ok = inSight.ok = false; if (!on) { for (auto& q : kept) pg[q.first].r = q.second; kept.clear(); return 0; }
    size_t n = 0; std::string s = prefixes + ","; for (size_t a = 0, b; (b = s.find(',', a)) != std::string::npos; a = b + 1) { const std::string f = s.substr(a, b - a); if (!f.empty()) for (size_t k = 0; k < pg.size(); k++) if (world->protos[k].name.compare(0, f.size(), f) == 0 && !pg[k].r.empty()) { for (auto& r : pg[k].r) n += r.count; kept.push_back({k, pg[k].r}); pg[k].r.clear(); } } return n;
}
