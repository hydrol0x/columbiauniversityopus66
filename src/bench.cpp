// Speed test: `morningside --bench` visits fourteen places, times every pass and writes bench.txt, short enough to paste into a message.
#include "meter.h"
Meter gMeter;
#ifdef __EMSCRIPTEN__
void Meter::mark(const char*) {}
void Meter::drain(bool) {}
#else
#include "bench.h"
#include "load.h"
#include "panel.h"
#include <filesystem>
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <algorithm>
#include <cstdarg>
#include <ctime>
#include <deque>
#include <sstream>
#include "switches.h"
#include <thread>
#ifdef _WIN32
#include <io.h>
#define isatty _isatty
#else
#include <unistd.h>
#endif
#ifdef __APPLE__
#include <sys/sysctl.h>
#endif
struct Pending { Meter::Run* run; size_t pass; GLuint id; bool time; };
static std::deque<Pending> gWait; static std::vector<GLuint> gFree[2];      // a query stays with the kind of its first use
static GLuint freshQuery(bool time) { auto& F = gFree[time]; if (F.empty()) { F.resize(16); glGenQueries(16, F.data()); } GLuint q = F.back(); F.pop_back(); return q; }
int Meter::bits() const { static int b = -1; if (b < 0) { b = 0; glGetQueryiv(GL_TIME_ELAPSED, GL_QUERY_COUNTER_BITS, &b); while (glGetError()) {} } return b; }
void Meter::drain(bool wait) {      // results are fetched some frames later, so that asking for them never makes the GPU wait
    while (!gWait.empty()) { Pending& q = gWait.front(); GLint ok = 0; if (!wait) { glGetQueryObjectiv(q.id, GL_QUERY_RESULT_AVAILABLE, &ok); if (!ok) return; }
        GLuint64 v = 0; glGetQueryObjectui64v(q.id, GL_QUERY_RESULT, &v); if (q.run) { auto& p = q.run->pass[q.pass]; if (q.time) p.gpu.push_back(float(v * 1e-6)); else { p.fill += float(v); p.nf++; } } gFree[q.time].push_back(q.id); gWait.pop_front(); }
}
// QUICK=n: only n timed frames at each place, for comparing two versions; WAYS="a,b;none;+c": once for each list of switches put out, or on with a plus (switches.h); COUNT=0x82F4 counts fragments shaded instead of pixels passed, 0x82F0 vertices, 0x82F7 triangles left after clipping (where the driver knows ARB_pipeline_statistics_query)
static GLenum counted() { static const char* e = getenv("COUNT"); static const GLenum c = e ? GLenum(strtoul(e, nullptr, 0)) : GL_SAMPLES_PASSED; return c; }
// waiting for the GPU is timed by the clock; where the processor itself draws (llvmpipe, on a machine that others use too) by what all its threads have worked
static double stopwatch() {
#if defined(__unix__) && !defined(__APPLE__)
    static const bool soft = [] { auto* r = (const char*)glGetString(GL_RENDERER); return r && strstr(r, "llvmpipe"); }(); timespec t; if (soft && !clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t)) return double(t.tv_sec) + t.tv_nsec * 1e-9;
#endif
    return nowSeconds();
}
void Meter::mark(const char* name) {
    static GLuint qt = 0, qf = 0; static double last = 0; if (qt) glEndQuery(GL_TIME_ELAPSED); if (qf) glEndQuery(counted()); if (sync) glFinish(); const double t = stopwatch();
    if (name && run) { size_t k = 0; while (k < run->pass.size() && run->pass[k].name != name) k++; if (k == run->pass.size()) { run->pass.emplace_back(); run->pass[k].name = name; } auto& p = run->pass[k]; p.tris += float(tris); p.draws += float(draws); p.n++; if (sync) p.wall.push_back(float((t - last) * 1000)); if (qt) gWait.push_back({run, k, qt, true}); if (qf) gWait.push_back({run, k, qf, false}); } else { if (qt) gWait.push_back({nullptr, 0, qt, true}); if (qf) gWait.push_back({nullptr, 0, qf, false}); }
    qt = qf = 0; tris = draws = 0; if (!name) drain(false); if (name && !strcmp(name, "post")) return;
    if (time && bits()) { qt = freshQuery(true); glBeginQuery(GL_TIME_ELAPSED, qt); } if (fill) { qf = freshQuery(false); glBeginQuery(counted(), qf); } last = stopwatch();
}
double cpuSeconds() {        // what this thread itself has worked, without the time it waited
#if defined(__unix__) || defined(__APPLE__)
    timespec t; if (!clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t)) return double(t.tv_sec) + t.tv_nsec * 1e-9;
#endif
    return nowSeconds();
}
static float pick(std::vector<float> v, float q) { if (v.empty()) return 0; std::sort(v.begin(), v.end()); return v[std::min(v.size() - 1, size_t(q * v.size()))]; }
static std::string gOut; static bool gQuiet = false; /* only into the file: the window of the terminal shows the short table */ static void say(const char* f, ...) { char b[512]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); gOut += b; if (!gQuiet) { fputs(b, stdout); fflush(stdout); } }
static std::string machine() {
    std::string s;
#ifdef __APPLE__
    for (const char* k : {"machdep.cpu.brand_string", "hw.model", "kern.osproductversion"}) { char b[128]; size_t n = sizeof b; if (!sysctlbyname(k, b, &n, nullptr, 0)) s += std::string(s.empty() ? "" : ", ") + (k[0] == 'k' ? "macOS " : "") + b; } int64_t m = 0; size_t n = sizeof m; if (!sysctlbyname("hw.memsize", &m, &n, nullptr, 0)) s += ", " + std::to_string(m >> 30) + " GB";
#else
    std::string c; if (FILE* f = fopen("/proc/cpuinfo", "r")) { char b[2048]; c.assign(b, fread(b, 1, sizeof b, f)); fclose(f); } size_t p = c.find("model name"); if (p != std::string::npos) { p = c.find(':', p) + 2; s = c.substr(p, c.find('\n', p) - p); }
#endif
    return s + ", " + std::to_string(std::thread::hardware_concurrency()) + " threads";
}
static struct { const char *n, *light; float x, y, z, yaw, pitch, fov; } kPlaces[] = {
    {"Low Plaza", "overcast", -.5f, -98, 1.7f, 90, 0, 62}, {"College Walk", "overcast", -100, -104.7f, 1.7f, 0, 2, 62}, {"Butler", "golden", -14, -128, 1.7f, -72, 5, 62}, {"lawn close", "summer", -14, -140, 1.7f, 60, -28, 62},
    {"St Paul's", "clear", 47, -4, 1.7f, 8, 12, 74}, {"Broadway", "golden", -158, -140, 1.7f, 82, 5, 62}, {"gate, dusk", "dusk", -146, -98, 1.7f, -28, 6, 72}, {"from above", "golden", 40, -420, 150, 96, -14, 62},
    {"South Lawn", "summer", 0, -178, 1.7f, 90, 2, 62}, {"Walk, summer", "summer", -60, -104.7f, 1.7f, 0, 4, 62}, {"Revson", "clear", 150, -30, 1.7f, 100, 5, 70}, {"air, summer", "summer", -200, -300, 180, 50, -25, 62},
    {"Union, air", "overcast", -60, 700, 75, 125, -28, 60}, {"Broadway 123", "at:0701-1500:clear", -118, 392, 1.7f, 100, 5, 75}};
static const int NP = getenv("VIEWS") ? std::max(5, std::min(int(sizeof(kPlaces) / sizeof(kPlaces[0])), atoi(getenv("VIEWS")))) : int(sizeof(kPlaces) / sizeof(kPlaces[0]));      // VIEWS=5: only the first five, for a slow machine
// Parts of the surface shader that are left out one at a time to see what each costs. The first leaves out all of it: what remains is the triangles and the writing.
static const struct { const char *n, *defs; } kParts[] = {{"surface", "#define NO_SURFACE\n"}, {"borders", "#define NO_BORDERS\n"}, {"silt", "#define NO_SILT\n"}, {"weather", "#define NOWEATHER\n"}, {"relief", "#define NO_RELIEF\n"}, {"noise", "#define NO_NOISE\n"}, {"laying", "#define NO_LAYING\n"}, {"wear", "#define NO_WEAR\n"}, {"corners", "#define NO_CORNERS\n"}, {"aniso", "#define NO_ANISO\n"}, {"grain", "#define NO_GRAIN\n"}, {"slabs", "#define NO_SLABS\n"}};
static const int NPART = int(sizeof(kParts) / sizeof(kParts[0])), kViews[] = {0, 3, 4}, NV = 3;
int bench(Renderer& r, World& w, GLFWwindow* win) {
    glfwSwapInterval(0); gMeter.on = true; int fw = 0, fh = 0, ww = 0, wh = 0; glfwPollEvents(); glfwGetFramebufferSize(win, &fw, &fh); glfwGetWindowSize(win, &ww, &wh); if (fw != r.W || fh != r.H) r.resize(fw, fh, r.ask); const float S = r.scale, S2 = S < 1 ? 1.f : S * .70711f; const double begun = nowSeconds();
    auto str = [](GLenum e) { auto* s = (const char*)glGetString(e); return s ? s : "?"; };
    say("Morningside speed test, %s\n%s\n%s | %s\nwindow %d x %d, picture %d x %d, render scale %.2f = %.2f million pixels, textures %d, GPU timer %d bits\n", __DATE__, machine().c_str(), str(GL_RENDERER), str(GL_VERSION), ww, wh, fw, fh, S, r.rw * r.rh * 1e-6, r.texSize, gMeter.bits());
    double by = 1e30;      // when the present part of the test has to be through: after that a stretch is cut to three frames, so that a slow computer gets rougher numbers and not a longer test
    bool look = false; std::string faults; int looked = 0; bool stop = false; auto play = [&](int place, Meter::Run* to, int warm, int n, double most) {      // the camera walks and turns a little, the same way every time
        auto& P = kPlaces[place]; double start = 0, last = 0; const float z = P.z < 10 ? w.groundZ(P.x, P.y) + P.z : P.z; for (int k = -warm; k < n && !stop; k++) {
            if (k == 0) { glFinish(); gMeter.drain(true); start = last = nowSeconds(); } gMeter.run = k >= 0 ? to : nullptr; gMeter.cull = gMeter.cullCpu = 0; const float t = float(k + warm) / 60, yaw = P.yaw * PI / 180; Camera c; c.yaw = yaw + .07f * std::sin(t * 2); c.pitch = P.pitch * PI / 180; c.fov = P.fov; c.p = {P.x + std::cos(yaw) * t, P.y + std::sin(yaw) * t, z};
            const double c0 = cpuSeconds(); r.frame(c, 1 / 60.f, 0); const double cull = gMeter.cull, choice = gMeter.cullCpu; if (look) { look = false; if (const std::string f = pictureFault(r); !f.empty()) faults += std::string(kPlaces[place].n) + ": " + f + "\n"; } glfwSwapBuffers(win); if (gMeter.sync) glFinish(); const double c1 = cpuSeconds(), now = nowSeconds();
            if (k >= 0) { to->frame.push_back(float((now - last) * 1000)); to->cull.push_back(float(cull * 1000)); to->cpu.push_back(float(std::max(0., c1 - c0 - choice) * 1000)); if ((now - start > most && k > 8) || (now > by && k > 1)) n = k + 1; } else if (now > by && k < -2) k = -2; last = now; glfwPollEvents(); stop = glfwWindowShouldClose(win) || glfwGetKey(win, GLFW_KEY_ESCAPE) == GLFW_PRESS; }
        glFinish(); if (n > 0) to->each.push_back(float((nowSeconds() - start) * 1000 / n)); gMeter.drain(true); gMeter.run = nullptr; };
    const char* named = getenv("PARTS");      /* just the still world, for comparing here; PARTS=slabs,laying: only these parts */ const bool only = named, split = r.split; const int early = r.early; double first = 0; std::vector<Meter::Run> parts(size_t(NV) * NPART), again((size_t(NV)));
    auto light = [&](const char* id) { Moment mo; if (!strncmp(id, "at:", 3)) { if (parseMoment(id, mo)) r.setMoment(mo, true); return; } for (int k = 0; k < kPresetCount; k++) if (!strcmp(kPresets[k].id, id) && (k != r.preset || !r.frameNo)) r.setPreset(k); if (const char* e = getenv("BENCHAT")) { Moment m; if (parseMoment(e, m)) r.setMoment(m, true); } };      // BENCHAT=at:1005-2200:clear puts all places into that hour
    std::vector<Meter::Run> A(NP), B(NP), C(NP), D[3]; for (auto& d : D) d.resize(NP); char title[160]; auto tell = [&](const char* what) { snprintf(title, sizeof title, "Morningside speed test: %s (under five minutes in all; leave this window in front, Esc stops)", what); glfwSetWindowTitle(win, title); };
    if (const char* e = getenv("PLACES")) if (FILE* f = fopen(e, "r")) { static char nm[16][32], li[16][32]; for (int k = 0; k < NP; k++) { auto& P = kPlaces[k]; if (fscanf(f, "%31s %31s %f %f %f %f %f %f", nm[k], li[k], &P.x, &P.y, &P.z, &P.yaw, &P.pitch, &P.fov) != 8) break; P.n = nm[k]; P.light = li[k]; } fclose(f); }      // other places: lines of name, light, x, y, z, yaw, pitch, field of view
    int usual[SW_COUNT]; for (int k = 0; k < SW_COUNT; k++) usual[k] = sw(k); std::string clock; double lap = begun; auto done = [&](const char* what) { char b[64]; snprintf(b, sizeof b, "%s%s %.0f", clock.empty() ? "" : ", ", what, nowSeconds() - lap); clock += b; lap = nowSeconds(); }; auto left = [&] { return 270 - (nowSeconds() - begun); };      // the whole test stays under five minutes: what no longer fits is left blank
    if (const char* e = getenv("QUICK")) { const float low = getenv("LEAST") ? 0 : .3f;      /* the quickest frame: for a card that others use at the same time */ const int n = std::max(1, atoi(e)); std::istringstream way(getenv("WAYS") ? getenv("WAYS") : "as it is"); for (std::string off; std::getline(way, off, ';');) { say("without: %s\n", off.c_str()); for (int k = 0; k < SW_COUNT; k++) { const size_t in = off.find(std::string("+") + gSwitch[k].name), n = strlen(gSwitch[k].name) + 1; gSwitch[k].on = in != std::string::npos ? std::max(1, atoi(off.c_str() + in + n)) /* "+runs60": from 60 m on */ : off.find(gSwitch[k].name) == std::string::npos ? usual[k] : 0; } for (auto* R : {&A, &B}) for (auto& q : *R) q = {}; say("%-13s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s | cull, other CPU\n", "GPU ms", "all", "sky", "shadows", "grass", "static", "things", "soak", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post", "water", "drops"); for (int p = 0; p < NP; p++) { light(kPlaces[p].light); gMeter.time = true; play(p, &A[p], 12, n, 60); gMeter.time = false; float all = 0; for (auto& q : A[p].pass) all += pick(q.gpu, low); say("%-13s%8.2f", kPlaces[p].n, all); for (const char* m : {"sky", "shadows", "grass", "static", "things", "soak", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post", "water", "drops"}) { float v = 0; for (auto& q : A[p].pass) if (q.name == m) { v = pick(q.gpu, low); if (q.name == "sky" && !q.gpu.empty()) { v = 0; for (float g : q.gpu) v += g / float(q.gpu.size()); } } say("%8.2f", v); } say(" | %.2f %.2f\n", pick(A[p].cull, .3f), pick(A[p].cpu, .3f)); if (getenv("COUNT")) { gMeter.sync = gMeter.fill = true; play(p, &B[p], 2, 4, 9); gMeter.sync = gMeter.fill = false; say("%-21s", "  counted, millions"); for (const char* m : {"shadows", "grass", "static", "things"}) { float v = 0; for (auto& q : B[p].pass) if (q.name == m && q.nf) v = q.fill / q.nf; say("%8.2f", v * 1e-6); } for (auto& q : B[p].pass) if (q.name == std::string("static") && q.n) say(" | static %.2f million triangles, %.0f draws", q.tris / q.n * 1e-6, q.draws / q.n); say("\n"); } } } return 0; }
    for (int p = 0; p < NP && !stop; p++) { by = begun + 10 + 95. * (p + 1) / NP; snprintf(title, sizeof title, "place %d of %d", p + 1, NP); tell(std::string(title).c_str()); light(kPlaces[p].light); if (!p) { const double t1 = nowSeconds(); play(p, &A[p], 1, 1, 60); A[p] = {}; first = nowSeconds() - t1; rss("first frame, all programs compiled"); }      // the first frame compiles what is missing
        Meter::Run t;
        if (!only) { play(p, &A[p], 12, 48, 6); gMeter.time = true; play(p, &t, 2, 16, 3); gMeter.time = false; A[p].pass = t.pass;      // the frame is timed without queries, which can cut a pass in two on some chips
        gMeter.sync = gMeter.fill = true; play(p, &B[p], 2, 10, 3); gMeter.sync = gMeter.fill = false; if ((p == 1 || p == 2 || p == 4 || p == 9) && left() > 170) { r.resize(fw, fh, S2); play(p, &C[p], 6, 24, 3); t = {}; gMeter.time = true; play(p, &t, 2, 10, 3); gMeter.time = false; C[p].pass = t.pass; r.resize(fw, fh, S); } }
        if (!only) { look = true; play(p, &t, 0, 1, 1); looked++; }
        gMeter.sync = true; gMeter.skip = SKIP_SHADOWS | SKIP_INST | SKIP_AO | SKIP_SSR | SKIP_LIGHT | SKIP_MIRROR | SKIP_GLASS | SKIP_TAA | SKIP_POST; if (p == 0) { play(p, &t, 1, 1, 3); r.split = false; play(p, &t, 1, 1, 3); r.split = true; }      // every program is built before the first number
        for (int k = 0; k < 6 && (only || left() > 155); k++) { if (only && strlen(named) > 1 && k % 3) continue; r.split = k % 3 != 1; r.early = k % 3 == 2 ? 0 : early; play(p, &D[k % 3][p], 2, 4, 1); } r.split = split; r.early = early;      // by turns, so that a chip that grows warm slows them all alike
        if (only) { auto ms = [&](Meter::Run& q) { for (auto& x : q.pass) if (x.name == std::string("static")) return pick(x.wall, .5f); return 0.f; }; fprintf(stderr, "%s: classes %.1f, one program %.1f, no early depth %.1f ms\n", kPlaces[p].n, ms(D[0][p]), ms(D[1][p]), ms(D[2][p])); }
        gMeter.sync = false; gMeter.skip = 0; }
    done("places"); by = begun + 246;
    // The ways of saving work (switches.h), the classes of materials, and all of them together: each one turned round by itself between two stretches as the program is, so that a chip that grows warm slows both alike. Twice at every place, the second time in reverse order: how far the two differ is the spread.
    static const int NW = SW_COUNT + 2; std::vector<float> diff[NW], base(NP, 0.f); for (auto& d : diff) d.assign(size_t(NP) * 2, 1e9f); auto wayName = [&](int q) { return std::string(q < SW_COUNT ? gSwitch[q].name : q == SW_COUNT ? "classes" : "all"); };
    auto turnRound = [&](int q) { for (int k = 0; k < SW_COUNT; k++) gSwitch[k].on = q == SW_COUNT + 1 ? k != SW_TWIN : k == q ? !usual[k] : usual[k]; r.split = q == SW_COUNT ? !split : split; };
    // First the questions that are open, twice at every place, then the rest as far as the time goes: a computer that needs 30 ms for a frame gets through four of them in a minute.
    static const int kAsk[2][4] = {{SW_RUNS, SW_WEDGE, SW_FARSHADE, SW_NEARFIRST}, {SW_BLOCKERS, SW_STRIPS, SW_SLIM, SW_COUNT + 1}}; auto asked = [](int q) { for (auto& t : kAsk) for (int k : t) if (k == q) return true; return false; };
    int lost = 0; if (!only) for (int part = 0; part < 2; part++) for (int round = 0; round < 2; round++) for (int p = 0; p < NP && !stop && left() > 24; p++) {
        snprintf(title, sizeof title, "ways of saving work, round %d of 4, place %d of %d", part * 2 + round + 1, p + 1, NP); tell(std::string(title).c_str()); light(kPlaces[p].light); auto stretch = [&](int q) { Meter::Run R; turnRound(q); play(p, &R, 2, 7, 1); return R.each.empty() ? 0.f : R.each[0]; };
        float before = stretch(-1), v[2]; if (!part) base[size_t(p)] = round ? (base[size_t(p)] + before) / 2 : before; for (int k = 0; k < 4 && !stop; k += 2) { const int n = 2; int at[2]; for (int j = 0; j < n; j++) { at[j] = kAsk[part][round ? 3 - k - j : k + j]; v[j] = stretch(at[j]); } const float after = stretch(-1); if (stop) break; for (int j = 0; j < n; j++) { const float usualMs = (before + after) / 2, d = v[j] - usualMs; if (v[j] > usualMs * 8 || v[j] * 8 < usualMs || before > after * 8 || after > before * 8) { lost++; continue; }      /* the machine stood still meanwhile */ const bool was = at[j] < SW_COUNT ? usual[at[j]] != 0 : at[j] == SW_COUNT ? split : false; diff[at[j]][size_t(p) * 2 + size_t(round)] = was ? -d : d; } before = after; } }
    turnRound(-1);
    done("ways"); by = begun + 270;
    // one part of the shader left out: its programs are built, measured at each view and thrown away again, so that they never pile up; what does not fit into the time is left blank
    { const double t0 = nowSeconds(); gMeter.sync = true; gMeter.skip = SKIP_SHADOWS | SKIP_INST | SKIP_AO | SKIP_SSR | SKIP_LIGHT | SKIP_MIRROR | SKIP_GLASS | SKIP_TAA | SKIP_POST; tell("parts of the surface shader"); Meter::Run t;
        double longest = first; for (int v = 0; v < NV && !stop; v++) { light(kPlaces[kViews[v]].light); for (int k = 0; k <= NPART && !stop; k++) {      // view by view; a part whose programs would take too long to compile is left blank
            if (only && strlen(named) > 1 && k < NPART && !strstr(named, kParts[k].n)) continue; const double t1 = nowSeconds(); if (!only && k < NPART && (t1 - t0 > 25 || left() < longest)) continue; if (k < NPART) { r.trial = kParts[k].defs; play(kViews[v], &t, 1, 1, 3); play(kViews[v], &parts[size_t(v * NPART + k)], 1, 7, 1); r.dropTrials(); longest = std::max(longest, nowSeconds() - t1); } if (k % 3 == 0 || k == NPART) play(kViews[v], &again[size_t(v)], 2, 4, 1); if (only) rss(k < NPART ? kParts[k].n : "nothing left out"); } }
        gMeter.sync = false; gMeter.skip = 0; }
    done("parts"); by = begun + 282;
    // tables
    const size_t top = gOut.size(); gQuiet = !only; std::vector<std::string> pays, right, wrong; std::vector<int> offer;
    static const char* names[] = {"shadows", "grass", "static", "things", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post", "sky"}; auto of = [](Meter::Run& q, const char* n) -> Meter::Pass* { for (auto& x : q.pass) if (x.name == n) return &x; return nullptr; };
    auto head = [&](const char* what, const char* first) { say("\n%s\n%-13s%s", what, "ms", first); for (auto* n : names) say("%8s", n); say("\n"); };
    auto table = [&](std::vector<Meter::Run>& R, bool wall) { for (int p = 0; p < NP; p++) { auto& q = R[p]; if (q.frame.empty()) continue; if (wall) say("%-13s", kPlaces[p].n); else say("%-13s%6.1f%6.1f%6.1f%6.1f", kPlaces[p].n, pick(q.frame, .5f), pick(q.frame, .95f), pick(q.cull, .5f), pick(q.cpu, .5f)); for (auto* n : names) { auto* x = of(q, n); float v = x ? pick(wall ? x->wall : x->gpu, .5f) : 0; if (x && !wall && x->name == "sky" && !x->gpu.empty()) { v = 0; for (float g : x->gpu) v += g / float(x->gpu.size()); } /* its tiles take turns: the mean */ say(v < 10 ? "%8.2f" : "%8.1f", v); } say("\n"); } };
    head("FRAME: median, 95 %, CPU choosing, CPU other work, then the GPU's timer per pass", " frame   95%  cull   cpu"); table(A, false); head("ONE PASS AT A TIME, waiting for the GPU after each", ""); table(B, true); head(S < 1 ? "EVERY PIXEL DRAWN (as with --scale 1)" : "HALF THE PIXELS", " frame   95%  cull   cpu"); table(C, false);
    say("\nTHOUSANDS OF TRIANGLES / draw calls; pixels that passed the depth test, per pixel of the picture\n%-13s%16s%16s%16s%16s%8s%8s%8s\n", "", "shadows", "grass", "static", "things", "grass", "static", "things"); for (int p = 0; p < NP; p++) if (!B[p].pass.empty()) { say("%-13s", kPlaces[p].n); for (int k = 0; k < 4; k++) { auto* x = of(B[p], names[k]); if (x && x->n) say("%10.0f /%4.0f", x->tris / x->n / 1000, x->draws / x->n); else say("%16s", "-"); } for (int k = 1; k < 4; k++) { auto* x = of(B[p], names[k]); say("%8.2f", x && x->nf ? x->fill / x->nf / (r.rw * r.rh) : 0); } say("\n"); }
    // what the frame takes without each pass: the only sure way where the driver's timer cannot be trusted
    static const char* out[] = {"shadows", "grass", "static", "things", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom, post"}; static const int two[2] = {0, 4}; std::vector<float> L[2]; for (int j = 0; j < 2 && !stop && !only; j++) { light(kPlaces[two[j]].light); for (int k = -1; k < 12 && !stop; k++) { snprintf(title, sizeof title, "leaving out %s", k < 0 || k > 10 ? "nothing" : out[k]); tell(std::string(title).c_str()); if (k >= 0 && k < 11) { if ((!j && !k) || left() < -6) { L[j].push_back(-1); continue; } gMeter.skip = 1 << k; } Meter::Run q; play(two[j], &q, 4, 12, 2); gMeter.skip = 0; L[j].push_back(pick(q.each, .5f)); } }
    done("left out"); say("\nFRAME WITH ONE PASS LEFT OUT\n%-13s%8s", "ms", "nothing"); for (auto* n : out) say("%8.7s", n); say("%8s\n", "nothing"); for (int j = 0; j < 2; j++) { if (L[j].empty()) continue; say("%-13s", kPlaces[two[j]].n); for (float v : L[j]) if (v < 0) say("%8s", "-"); else say("%8.1f", v); say("\n"); }
    // the ways of saving work: with minus without, in ms; less than nothing is a gain
    std::vector<std::string> open; int twice = 0; for (int p = 0; p < NP; p++) twice += diff[SW_RUNS][size_t(p) * 2 + 1] < 1e8f;
    say("\nWAYS OF SAVING WORK: time of a whole frame until the GPU has finished, the processor's work included. Average of all places with and without each; spread: how far two measurements of one place differ (%d of %d places measured twice)\n%-10s%5s%9s%9s%9s%8s%9s%9s%8s  %s\n", twice, NP, "", "now", "with ms", "without", "saves", "spread", "best", "worst", "MB more", "verdict");
    std::vector<std::vector<float>> per(NW, std::vector<float>(NP, 1e9f)); if (!only) for (int q = 0; q < NW; q++) { if (!asked(q)) continue; double sum = 0, var = 0, b = 0; int n = 0, pairs = 0; float lo = 1e9f, hi = -1e9f; for (int p = 0; p < NP; p++) { const float x = diff[q][size_t(p) * 2], y = diff[q][size_t(p) * 2 + 1]; if (x > 1e8f) continue; const float m = y > 1e8f ? x : (x + y) / 2; if (y < 1e8f) { var += (x - y) * (x - y) / 2; pairs++; } per[size_t(q)][size_t(p)] = m; sum += m; b += base[size_t(p)]; n++; lo = std::min(lo, m); hi = std::max(hi, m); }
        const bool was = q < SW_COUNT ? usual[q] != 0 : q == SW_COUNT ? split : false; if (q < SW_COUNT && (n < NP || pairs < 4)) open.push_back(gSwitch[q].name); if (!n) { say("%-10s%5s  no time left\n", wayName(q).c_str(), was ? "on" : "off"); continue; } const double mean = sum / n, one = std::sqrt(var / std::max(1, pairs)), sure = 2 * one / std::sqrt(double(n + pairs)), sure1 = 2 * one / std::sqrt(2.); int good = 0, bad = 0; for (float m : per[size_t(q)]) if (m < 1e8f) { good += m < -sure1; bad += m > sure1; }
        double mb = q <= SW_COUNT ? gCost[q] : 0; if (q > SW_COUNT) for (int k = 0; k < SW_COUNT; k++) if (k != SW_TWIN) mb += gCost[k]; char what[96]; if (n < NP || pairs < 4) snprintf(what, sizeof what, "no verdict: %d of %d places measured, %d twice", n, NP, pairs); else if (mean < -sure && hi < 0) snprintf(what, sizeof what, "PAYS at every place"); else if (mean < -sure && !bad) snprintf(what, sizeof what, "PAYS on average; clearly at %d of %d, nowhere clearly slower", good, NP); else if (bad && good) snprintf(what, sizeof what, "MIXED: faster at %d places, slower at %d", good, bad); else if (mean > sure) snprintf(what, sizeof what, "COSTS time"); else snprintf(what, sizeof what, "no clear difference");
        if (q < SW_COUNT && q != SW_TWIN && q != SW_SKYLINE && n == NP && pairs >= 4) { const double share = -100 * mean / std::max(.01, b / n + (was ? -mean : 0)); char s[96]; snprintf(s, sizeof s, "%s (%.1f ms, %.0f %%)", gSwitch[q].name, std::fabs(mean), std::fabs(share)); if (mean < -sure && !bad) { (was ? right : pays).push_back(s); if (!was && share > 3) offer.push_back(q); } else if (was && mean > sure) wrong.push_back(s); }
        const double off = b / n - (was ? mean : 0); char apart[16] = "-"; if (pairs) snprintf(apart, sizeof apart, "%.2f", one); say("%-10s%5s%9.2f%9.2f%+9.2f%8s%+9.2f%+9.2f%8.0f  %s\n", wayName(q).c_str(), was ? "on" : "off", off + mean, off, -mean, apart, -lo, -hi, mb, what); }
    if (lost) say("%d measurements left out: something else held the machine up during them\n", lost);
    say("\nms saved at each place (minus: slower)\n%-13s%9s", "", "as it is"); for (int q = 0; q < NW; q++) if (asked(q)) say("%9.8s", wayName(q).c_str()); say("\n"); for (int p = 0; p < NP; p++) if (base[size_t(p)] > 0) { say("%-13s%9.2f", kPlaces[p].n, base[size_t(p)]); for (int q = 0; q < NW; q++) if (!asked(q)) continue; else if (per[size_t(q)][size_t(p)] < 1e8f) say("%+9.2f", -per[size_t(q)][size_t(p)]); else say("%9s", "-"); say("\n"); }
    for (int k = 0; k < SW_COUNT; k++) say("%s: %s\n", gSwitch[k].name, gSwitch[k].what); say("classes: a program for each class of materials; all: all of them but twin and classes; twin, order, skyline and classes are not timed here\n");
    // the still world alone, waiting for the GPU
    auto still = [&](Meter::Run& q) { auto* x = of(q, "static"); return x ? pick(x->wall, .5f) : 0.f; }; auto num = [&](float v) { if (v <= 0) say("%9s", "-"); else say(v < 10 ? "%9.2f" : "%9.1f", v); };
    say("\nSTATIC, WAITING FOR THE GPU: a program for each class of materials / one for all / classes without the depth laid down first; draw calls\n%-13s%9s%9s%9s%9s%9s\n", "ms", "classes", "one", "no early", "draws", "of one"); for (int p = 0; p < NP; p++) if (!D[0][p].pass.empty()) { say("%-13s", kPlaces[p].n); for (auto& d : D) num(still(d[p])); for (int k = 0; k < 2; k++) { auto* x = of(D[k][p], "static"); say("%9.0f", x && x->n ? x->draws / x->n : 0); } say("\n"); }
    say("\nSTATIC WITH ONE PART OF ITS SHADER LEFT OUT (surface: all of it)\n%-13s%9s", "ms", "nothing"); for (auto& k : kParts) say("%9s", k.n); say("\n"); for (int v = 0; v < NV; v++) if (!again[size_t(v)].pass.empty()) { say("%-13s", kPlaces[kViews[v]].n); num(still(again[size_t(v)])); for (int k = 0; k < NPART; k++) num(still(parts[size_t(v * NPART + k)])); say("\n"); }
    say("\nPICTURES THAT ARE BLACK OR HOLD NUMBERS THAT ARE NONE, looked for at %d places: %s\n%s", looked, faults.empty() ? "none" : "", faults.c_str());
    { std::istringstream in(load::startTable()); say("\n"); for (std::string l; std::getline(in, l);) say("%s\n", l.c_str()); }
    { long most = 0; const long now = heldMB(&most); say("\nSTART (made anew, nothing beside it) AND MEMORY: seconds since the program began, seconds for this step, MB held after it\n"); double last = 0; for (auto& m : gMarks) { say("%7.1f%7.1f%8ld  %s\n", m.at, m.at - last, m.now, m.what.c_str()); last = m.at; } say("now %ld MB, the most ever %ld MB; the test keeps the extra data of slim and blockers ready, which a walk does not\n", now, most); }
    say("\n%s after %.0f s (%s)\n", stop ? "stopped" : "done", nowSeconds() - begun, clock.c_str()); gMeter.on = false; gQuiet = false;
    if (!only) {      // the short table: all that is needed to judge this computer, on top of the file and the only thing printed
        const std::string head = gOut.substr(0, top), more = gOut.substr(top); gOut.clear();
        say("\nIN SHORT, ms: one frame (middle one of 48), the GPU by its timer pass by pass, the processor; then a frame waited for, without and with \"runs\"\n%-13s%7s%7s", "", "frame", "GPU"); for (auto* n : names) say("%8s", n); say("%8s%9s%8s\n", "CPU", "no runs", "runs");
        std::vector<double> sum(20, 0.); int rows = 0; auto row = [&](const char* n, const std::vector<double>& v) { say("%-13s%7.1f%7.1f", n, v[0], v[1]); for (size_t k = 2; k < v.size(); k++) if (v[k] > 1e8) say(k + 2 == v.size() ? "%9s" : "%8s", "-"); else say(k + 2 == v.size() ? "%9.1f" : k + 3 >= v.size() ? "%8.1f" : "%8.2f", v[k]); say("\n"); };
        for (int p = 0; p < NP; p++) { auto& q = A[p]; if (q.frame.empty()) continue; std::vector<double> v{pick(q.frame, .5f), 0}; for (auto* n : names) { auto* x = of(q, n); double g = x ? pick(x->gpu, .5f) : 0; if (x && x->name == "sky" && !x->gpu.empty()) { g = 0; for (float t : x->gpu) g += t / double(x->gpu.size()); } v.push_back(g); } for (auto& x : q.pass) if (!x.gpu.empty()) { double g = pick(x.gpu, .5f); if (x.name == "sky") { g = 0; for (float t : x.gpu) g += t / double(x.gpu.size()); } v[1] += g; } v.push_back(pick(q.cull, .5f) + pick(q.cpu, .5f)); const float d = per[SW_RUNS][size_t(p)]; const bool was = usual[SW_RUNS]; v.push_back(d < 1e8f ? base[size_t(p)] - (was ? d : 0) : 1e9); v.push_back(d < 1e8f ? base[size_t(p)] + (was ? 0 : d) : 1e9); row(kPlaces[p].n, v); for (size_t k = 0; k < v.size(); k++) sum[k] += v[k]; rows++; sum.resize(v.size()); }
        if (rows) { for (auto& v : sum) v /= rows; row("mean", sum); }
        { std::istringstream in(load::startTable()); say("\nStart, seconds (begins, takes):"); for (std::string l; std::getline(in, l);) { char w[64] = ""; float at = 0, took = 0; if (l.size() > 60 && l[0] != ' ' && sscanf(l.c_str() + 44, "%f %f", &at, &took) == 2 && took >= .3f) { snprintf(w, sizeof w, "%.44s", l.c_str()); std::string n = w; while (!n.empty() && n.back() == ' ') n.pop_back(); say(" %s %.1f %.1f;", n.c_str(), at, took); } } say(" first frame here %.1f, all %.1f\n", first, begun - gBegun); }
        auto list = [](const std::vector<std::string>& v) { std::string o; for (auto& s : v) o += (o.empty() ? "" : ", ") + s; return o; };
        say("\nON THIS COMPUTER (%s):\n", str(GL_RENDERER)); say("  faster when switched on: %s\n", pays.empty() ? "none of those that were judged" : list(pays).c_str()); if (!open.empty()) say("  not judged, the time was too short: %s\n", list(open).c_str()); if (!right.empty()) say("  rightly on already: %s\n", list(right).c_str()); if (!wrong.empty()) say("  on, but slower here: %s\n", list(wrong).c_str()); if (stop || lost > 40) say("  (the test was disturbed or stopped: better run it once more)\n");
        gOut = head + gOut + "\nDETAILS\n" + more; }
    if (FILE* f = fopen("bench.txt", "wb")) { fwrite(gOut.data(), 1, gOut.size(), f); fclose(f); std::error_code ec; const std::string at = std::filesystem::absolute("bench.txt", ec).string(); printf("\nPLEASE PASTE THIS FILE, ALL OF IT:  %s\n", ec ? "bench.txt, in this folder" : at.c_str()); } glfwTerminate();
    if (!offer.empty() && isatty(0)) {      // nothing is changed without an answer
        std::string n; for (int q : offer) n += (n.empty() ? "" : ", ") + std::string(gSwitch[q].name); printf("\nThe game looks the same with %s and is more than 3 %% faster here. Keep that for the game on this computer? Type y and Return; Return alone changes nothing: ", n.c_str()); fflush(stdout); char a[16] = ""; if (fgets(a, sizeof a, stdin) && (*a == 'y' || *a == 'Y')) { std::string file; const float one = 1; for (int q : offer) file = panel::remember(std::string("Speed/") + gSwitch[q].name, &one); if (file.empty()) printf("The settings file could not be written; nothing is changed.\n"); else { printf("Written into %s:\n", file.c_str()); for (int q : offer) printf("  Speed/%s=1\n", gSwitch[q].name); printf("Delete these lines to undo it.\n"); } } else printf("Nothing changed.\n"); }
    return 0;
}
#endif
