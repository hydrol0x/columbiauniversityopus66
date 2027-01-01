#include "grade.h"
#include "hold.h"
#include "keymap.h"
#include "panel.h"
#include "quality.h"
#include "render.h"
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdlib>
#if defined(_WIN32)
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#elif !defined(__EMSCRIPTEN__)
#include <unistd.h>
#endif
namespace grade {
//                                          work left out (quality.h), million pixels drawn, least share of the lines, mirrors of the picture, side of a shadow map and of the textures at the next start (0: as ever)
static const struct { const char* name; int less; float drawn, floor; bool mirrors; int shadow, textures; } G[GRADES] = {{"Lowest", 3, .70f, .5f, false, 1024, 1024}, {"Low", 2, 1.15f, .5f, false, 1536, 1024}, {"Medium", 1, 1.6f, .6f, true, 0, 0}, {"High", 0, 0, .7f, true, 0, 0}};
static int at = HIGH, first = HIGH, began = HIGH; static Machine here; static bool offered = false, byHand = false /* chosen in the menu, now or at an earlier start: then it stays */;
int now() { return at; }
static bool has(const std::string& s, const char* w) { return s.find(w) != std::string::npos; }
static int number(const std::string& s, const char* before) { const size_t k = s.find(before); return k == std::string::npos ? 0 : atoi(s.c_str() + k + std::string(before).size()); }      // "geforce rtx 3060": 3060
static int byCard(const Machine& m) {
    std::string s; for (unsigned char c : m.card) s += char(std::tolower(c)); for (const char* junk : {"(r)", "(tm)"}) for (size_t k; (k = s.find(junk)) != std::string::npos;) s.erase(k, std::string(junk).size());
    if (has(s, "llvmpipe") || has(s, "softpipe") || has(s, "swiftshader") || has(s, "software") || has(s, "gdi generic") || has(s, "basic render")) return LOWEST;      // no card at all
    if (m.apple || has(s, "apple m")) return has(s, "pro") || has(s, "max") || has(s, "ultra") ? HIGH : number(s, "apple m") > 3 || !number(s, "apple m") ? HIGH : MEDIUM;      // High was measured on an M5: 30 ms; an M3 has some two thirds of its graphics, an M4 four fifths (reckoned, not measured)
    if (has(s, "intel")) { if (has(s, "arc")) return has(s, "arc a7") || has(s, "arc b") ? HIGH : MEDIUM; return has(s, "iris") ? LOW : LOWEST; }
    if (has(s, "nvidia") || has(s, "geforce") || has(s, "quadro") || has(s, "nvk")) { if (has(s, " mx") || has(s, "geforce gt ")) return LOW; return m.video && m.video < 3000 ? LOW : m.video && m.video < 5000 ? MEDIUM : HIGH; }
    if (has(s, "amd") || has(s, "radeon") || has(s, "ati ")) { if (has(s, "680m") || has(s, "780m") || has(s, "880m") || has(s, "890m") || has(s, "8060s")) return MEDIUM; if (has(s, "vega 3") || (has(s, "vega 6") && !has(s, "vega 64")) || has(s, "vega 7") || has(s, "vega 8") || has(s, "vega 10") || has(s, "vega 11") || has(s, "radeon graphics") || has(s, "660m") || has(s, "740m") || has(s, "760m") || has(s, "840m") || has(s, "860m")) return LOW; return m.video && m.video < 2500 ? LOW : m.video && m.video < 4500 ? MEDIUM : HIGH; }
    if (has(s, "adreno") || has(s, "mali") || has(s, "virgl") || has(s, "svga3d") || has(s, "parallels")) return LOW; return HIGH;
}
int guess(const Machine& m) { int g = byCard(m); if (m.memory && m.memory < 7000) g = std::min<int>(g, LOW); else if (m.memory && m.memory < 9000 && m.apple) g = std::min<int>(g, MEDIUM); return g; }      // the world takes some 5 GB while it is put together, and an Apple chip shares that memory with the picture
static int memoryHere() {
#if defined(_WIN32)
    MEMORYSTATUSEX s{}; s.dwLength = sizeof s; return GlobalMemoryStatusEx(&s) ? int(s.ullTotalPhys >> 20) : 0;
#elif defined(__EMSCRIPTEN__)
    return 0;
#else
    const long p = sysconf(_SC_PHYS_PAGES), b = sysconf(_SC_PAGESIZE); return p > 0 && b > 0 ? int(double(p) * double(b) / 1048576) : 0;
#endif
}
static Machine machine() {
    Machine m; if (const char* n = (const char*)glGetString(GL_RENDERER)) m.card = n; if (const char* v = (const char*)glGetString(GL_VENDOR)) { m.apple = has(v, "Apple"); if (!has(m.card, "NVIDIA") && has(v, "NVIDIA")) m.card = "NVIDIA " + m.card; if (has(v, "Intel") && !has(m.card, "Intel")) m.card = "Intel " + m.card; } m.memory = memoryHere();
    while (glGetError()) {} GLint q[4] = {0, 0, 0, 0}; glGetIntegerv(0x9048 /* GL_NVX_gpu_memory_info: all there is, kB */, q); if (!glGetError() && q[0] > 0) m.video = q[0] / 1024; else { q[0] = 0; glGetIntegerv(0x87FC /* GL_ATI_meminfo: free for textures, kB */, q); if (!glGetError() && q[0] > 0) m.video = q[0] / 1024; } while (glGetError()) {} return m;
}
// Little memory for the pictures: the sheets of stone and brick then take 1024 texels a side instead of 2048, some 400 MB less. The world alone needs more than three gigabytes there, and a card that has to swap stands still at every step.
static bool tight(const Machine& m) { return m.apple ? m.memory && m.memory < 9000 : m.video && m.video < 5000; }
static int sheets = 0; static int sheetsOf(int k) { return G[k].textures ? G[k].textures : k < HIGH && tight(here) ? 1024 : 2048; }      // texels a side; sheets: what this start took, 0 if it was asked for by hand
static std::string slowHere() { return "slow " + here.card; }      // what watch() found out about this card, for the next starts
void start(Renderer& r, int& textures) {
    if (tierNow() < 2) return; offered = true; here = machine(); first = guess(here); const float k0 = panel::kept("Graphics/Quality", -1); if (const int s = int(panel::recall(slowHere().c_str())); s > 0) first = std::min(first, s - 1); byHand = panel::recall("quality by hand") > 0; at = first; if (const char* e = getenv("QUALITY")) at = first = std::clamp(atoi(e), 0, GRADES - 1); else if (const float k = k0; k >= 0) at = std::clamp(int(k), 0, GRADES - 1), byHand = true;
    began = at; if (at != HIGH) spare(r, G[at].less, G[at].drawn, G[at].floor, G[at].shadow); if (textures == 2048) textures = sheetsOf(at), sheets = textures; r.ssrOn = G[at].mirrors; fprintf(stderr, "quality %s; for %s, %d MB on the card, %d MB in all, it would be %s\n", G[at].name, here.card.c_str(), here.video, here.memory, G[first].name);
}
void set(Renderer& r, int k) { k = std::clamp(k, 0, GRADES - 1); if (k == at) return; at = k; r.ssrOn = G[at].mirrors; spare(r, G[at].less, G[at].drawn, G[at].floor); if (panel::open() || r.ask <= 0) r.resize(r.W, r.H, 0); /* else a size that was asked for at the start stands */ for (const char* n : {"Render scale", "Reflections"}) panel::settled(n); }
// The name of a card says only roughly how quick it is. Who has never chosen gets one level less after ten seconds below 20 pictures a second, by what can be changed while one plays, and is told so; the next start begins there. Only ever downwards, and never again once somebody has chosen in the menu.
bool Slow::next(double interval, bool plain /* one walks and looks, nothing else is the brake */) {
    if (!plain) { wait = std::max(wait, 3.); time = 0; pictures = bad = 0; return false; } if ((wait -= interval) > 0) return false; time += interval; pictures++; if (time < 5) return false;
    bad = time / pictures > .050 ? bad + 1 : 0; time = 0; pictures = 0; if (bad < 2) return false; bad = 0; wait = 3; return true;
}
bool watch(Renderer& r, double interval, bool plain) {
    static Slow slow; if (!offered || byHand || at == LOWEST || hold::chosen() || getenv("QUALITY") || !slow.next(interval, plain)) return false; set(r, at - 1); first = at; panel::settled("Quality"); panel::remember(slowHere().c_str(), float(at + 1)); notice::say(std::string("Quality lowered to ") + G[at].name + " so that it runs smoothly", "Graphics in the menu changes it");
    fprintf(stderr, "quality lowered to %s: below 20 pictures a second for ten seconds\n", G[at].name); return true;
}
std::string said() {
    if (G[at].shadow != G[began].shadow || (sheets && sheetsOf(at) != sheets)) return "Restart to finish changing the quality"; if (at != first) return std::string("Recommended for this computer: ") + G[first].name; return "Recommended for this computer";
}
void rows(Renderer& r) {
    if (!offered) return; std::vector<std::string> n; for (auto& g : G) n.push_back(g.name); at = first;      // the menu takes this for the way the program starts, keeps only what differs, and sets that again in a moment (panel::load)
    panel::choice("Graphics", "Quality", n, [] { return at; }, [&r](int k) { if (panel::open() && !byHand) byHand = true, panel::remember("quality by hand", 1); set(r, k); }, "", 4); if (getenv("QUALITY")) panel::dontKeep("Quality"); panel::note("Graphics", said);
}
}
