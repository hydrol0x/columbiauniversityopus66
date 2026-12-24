// Speed test: `morningside --bench` visits twelve places, times every pass and writes bench.txt, short enough to paste into a message.
#include "meter.h"
Meter gMeter;
#ifdef __EMSCRIPTEN__
void Meter::mark(const char*) {}
void Meter::drain(bool) {}
#else
#include "bench.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <algorithm>
#include <cstdarg>
#include <ctime>
#include <deque>
#include <sstream>
#include "switches.h"
#include <thread>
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
static std::string gOut; static void say(const char* f, ...) { char b[512]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); gOut += b; fputs(b, stdout); fflush(stdout); }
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
    {"South Lawn", "summer", 0, -178, 1.7f, 90, 2, 62}, {"Walk, summer", "summer", -60, -104.7f, 1.7f, 0, 4, 62}, {"Revson", "clear", 150, -30, 1.7f, 100, 5, 70}, {"air, summer", "summer", -200, -300, 180, 50, -25, 62}};
static const int NP = int(sizeof(kPlaces) / sizeof(kPlaces[0]));
// Parts of the surface shader that are left out one at a time to see what each costs. The first leaves out all of it: what remains is the triangles and the writing.
static const struct { const char *n, *defs; } kParts[] = {{"surface", "#define NO_SURFACE\n"}, {"borders", "#define NO_BORDERS\n"}, {"silt", "#define NO_SILT\n"}, {"weather", "#define NOWEATHER\n"}, {"relief", "#define NO_RELIEF\n"}, {"noise", "#define NO_NOISE\n"}, {"laying", "#define NO_LAYING\n"}, {"wear", "#define NO_WEAR\n"}, {"corners", "#define NO_CORNERS\n"}, {"aniso", "#define NO_ANISO\n"}, {"grain", "#define NO_GRAIN\n"}};
static const int NPART = int(sizeof(kParts) / sizeof(kParts[0])), kViews[] = {0, 3, 4}, NV = 3;
int bench(Renderer& r, World& w, GLFWwindow* win) {
    glfwSwapInterval(0); gMeter.on = true; int fw = 0, fh = 0, ww = 0, wh = 0; glfwPollEvents(); glfwGetFramebufferSize(win, &fw, &fh); glfwGetWindowSize(win, &ww, &wh); if (fw != r.W || fh != r.H) r.resize(fw, fh, r.ask); const float S = r.scale, S2 = S < 1 ? 1.f : S * .70711f; const double begun = nowSeconds();
    auto str = [](GLenum e) { auto* s = (const char*)glGetString(e); return s ? s : "?"; };
    say("Morningside speed test, %s\n%s\n%s | %s\nwindow %d x %d, picture %d x %d, render scale %.2f = %.2f million pixels, textures %d, GPU timer %d bits\n", __DATE__, machine().c_str(), str(GL_RENDERER), str(GL_VERSION), ww, wh, fw, fh, S, r.rw * r.rh * 1e-6, r.texSize, gMeter.bits());
    double by = 1e30;      // when the present part of the test has to be through: after that a stretch is cut to three frames, so that a slow computer gets rougher numbers and not a longer test
    bool stop = false; auto play = [&](int place, Meter::Run* to, int warm, int n, double most) {      // the camera walks and turns a little, the same way every time
        auto& P = kPlaces[place]; double start = 0, last = 0; const float z = P.z < 10 ? w.groundZ(P.x, P.y) + P.z : P.z; for (int k = -warm; k < n && !stop; k++) {
            if (k == 0) { glFinish(); gMeter.drain(true); start = last = nowSeconds(); } gMeter.run = k >= 0 ? to : nullptr; gMeter.cull = gMeter.cullCpu = 0; const float t = float(k + warm) / 60, yaw = P.yaw * PI / 180; Camera c; c.yaw = yaw + .07f * std::sin(t * 2); c.pitch = P.pitch * PI / 180; c.fov = P.fov; c.p = {P.x + std::cos(yaw) * t, P.y + std::sin(yaw) * t, z};
            const double c0 = cpuSeconds(); r.frame(c, 1 / 60.f, 0); const double cull = gMeter.cull, choice = gMeter.cullCpu; glfwSwapBuffers(win); if (gMeter.sync) glFinish(); const double c1 = cpuSeconds(), now = nowSeconds();
            if (k >= 0) { to->frame.push_back(float((now - last) * 1000)); to->cull.push_back(float(cull * 1000)); to->cpu.push_back(float(std::max(0., c1 - c0 - choice) * 1000)); if ((now - start > most && k > 8) || (now > by && k > 1)) n = k + 1; } else if (now > by && k < -2) k = -2; last = now; glfwPollEvents(); stop = glfwWindowShouldClose(win) || glfwGetKey(win, GLFW_KEY_ESCAPE) == GLFW_PRESS; }
        glFinish(); if (n > 0) to->each.push_back(float((nowSeconds() - start) * 1000 / n)); gMeter.drain(true); gMeter.run = nullptr; };
    const bool only = getenv("PARTS") /* just the still world, for comparing here */, split = r.split; const int early = r.early; double first = 0; std::vector<Meter::Run> parts(size_t(NV) * NPART), again((size_t(NV)));
    auto light = [&](const char* id) { Moment mo; if (!strncmp(id, "at:", 3)) { if (parseMoment(id, mo)) r.setMoment(mo, true); return; } for (int k = 0; k < kPresetCount; k++) if (!strcmp(kPresets[k].id, id) && (k != r.preset || !r.frameNo)) r.setPreset(k); };
    std::vector<Meter::Run> A(NP), B(NP), C(NP), D[3]; for (auto& d : D) d.resize(NP); char title[160]; auto tell = [&](const char* what) { snprintf(title, sizeof title, "Morningside speed test: %s (about three minutes in all; leave this window in front, Esc stops)", what); glfwSetWindowTitle(win, title); };
    if (const char* e = getenv("PLACES")) if (FILE* f = fopen(e, "r")) { static char nm[12][32], li[12][32]; for (int k = 0; k < NP; k++) { auto& P = kPlaces[k]; if (fscanf(f, "%31s %31s %f %f %f %f %f %f", nm[k], li[k], &P.x, &P.y, &P.z, &P.yaw, &P.pitch, &P.fov) != 8) break; P.n = nm[k]; P.light = li[k]; } fclose(f); }      // other places: lines of name, light, x, y, z, yaw, pitch, field of view
    int usual[SW_COUNT]; for (int k = 0; k < SW_COUNT; k++) usual[k] = sw(k); std::string clock; double lap = begun; auto done = [&](const char* what) { char b[64]; snprintf(b, sizeof b, "%s%s %.0f", clock.empty() ? "" : ", ", what, nowSeconds() - lap); clock += b; lap = nowSeconds(); }; auto left = [&] { return 190 - (nowSeconds() - begun); };      // the whole test stays under four minutes: what no longer fits is left blank
    if (const char* e = getenv("QUICK")) { const int n = std::max(1, atoi(e)); std::istringstream way(getenv("WAYS") ? getenv("WAYS") : "as it is"); for (std::string off; std::getline(way, off, ';');) { say("without: %s\n", off.c_str()); for (int k = 0; k < SW_COUNT; k++) gSwitch[k].on = usual[k] ? off.find(gSwitch[k].name) == std::string::npos : off.find(std::string("+") + gSwitch[k].name) != std::string::npos; for (auto* R : {&A, &B}) for (auto& q : *R) q = {}; say("%-13s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s%8s | cull, other CPU\n", "GPU ms", "all", "shadows", "grass", "static", "things", "soak", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post"); for (int p = 0; p < NP; p++) { light(kPlaces[p].light); gMeter.time = true; play(p, &A[p], 12, n, 60); gMeter.time = false; float all = 0; for (auto& q : A[p].pass) all += pick(q.gpu, .3f); say("%-13s%8.2f", kPlaces[p].n, all); for (const char* m : {"shadows", "grass", "static", "things", "soak", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post"}) { float v = 0; for (auto& q : A[p].pass) if (q.name == m) v = pick(q.gpu, .3f); say("%8.2f", v); } say(" | %.2f %.2f\n", pick(A[p].cull, .3f), pick(A[p].cpu, .3f)); if (getenv("COUNT")) { gMeter.sync = gMeter.fill = true; play(p, &B[p], 2, 4, 9); gMeter.sync = gMeter.fill = false; say("%-21s", "  counted, millions"); for (const char* m : {"shadows", "grass", "static", "things"}) { float v = 0; for (auto& q : B[p].pass) if (q.name == m && q.nf) v = q.fill / q.nf; say("%8.2f", v * 1e-6); } say("\n"); } } } return 0; }
    for (int p = 0; p < NP && !stop; p++) { by = begun + 10 + 95. * (p + 1) / NP; snprintf(title, sizeof title, "place %d of %d", p + 1, NP); tell(std::string(title).c_str()); light(kPlaces[p].light); if (!p) { const double t1 = nowSeconds(); play(p, &A[p], 1, 1, 60); A[p] = {}; first = nowSeconds() - t1; }      // the first frame compiles what is missing
        Meter::Run t;
        if (!only) { play(p, &A[p], 12, 48, 6); gMeter.time = true; play(p, &t, 2, 16, 3); gMeter.time = false; A[p].pass = t.pass;      // the frame is timed without queries, which can cut a pass in two on some chips
        gMeter.sync = gMeter.fill = true; play(p, &B[p], 2, 10, 3); gMeter.sync = gMeter.fill = false; if ((p == 1 || p == 2 || p == 4 || p == 9) && left() > 90) { r.resize(fw, fh, S2); play(p, &C[p], 6, 24, 3); t = {}; gMeter.time = true; play(p, &t, 2, 10, 3); gMeter.time = false; C[p].pass = t.pass; r.resize(fw, fh, S); } }
        gMeter.sync = true; gMeter.skip = SKIP_SHADOWS | SKIP_INST | SKIP_AO | SKIP_SSR | SKIP_LIGHT | SKIP_MIRROR | SKIP_GLASS | SKIP_TAA | SKIP_POST; if (p == 0) { play(p, &t, 1, 1, 3); r.split = false; play(p, &t, 1, 1, 3); r.split = true; }      // every program is built before the first number
        for (int k = 0; k < 6 && (only || left() > 75); k++) { r.split = k % 3 != 1; r.early = k % 3 == 2 ? 0 : early; play(p, &D[k % 3][p], 2, 4, 1); } r.split = split; r.early = early;      // by turns, so that a chip that grows warm slows them all alike
        if (only) { auto ms = [&](Meter::Run& q) { for (auto& x : q.pass) if (x.name == std::string("static")) return pick(x.wall, .5f); return 0.f; }; fprintf(stderr, "%s: classes %.1f, one program %.1f, no early depth %.1f ms\n", kPlaces[p].n, ms(D[0][p]), ms(D[1][p]), ms(D[2][p])); }
        gMeter.sync = false; gMeter.skip = 0; }
    done("places"); by = begun + 150;
    // the ways of saving work (switches.h): as the program is, all of them on (but not "twin", which is an experiment), and at a few places each one turned round by itself
    std::vector<std::vector<float>> ways(NP, std::vector<float>(SW_COUNT + 2, 0.f)); if (!only) { tell("ways of saving work"); for (int p = 0; p < NP && !stop; p++) { light(kPlaces[p].light); const bool full = p == 1 || p == 2 || p == 4 || p == 9; std::vector<Meter::Run> R(SW_COUNT + 2);
        for (int round = 0; round < 2; round++) for (int k = 0; k < SW_COUNT + 2 && !stop; k++) { if ((k > 1 && !full) || left() < 45) continue; for (int q = 0; q < SW_COUNT; q++) gSwitch[q].on = k == 1 ? q != SW_TWIN : k == q + 2 ? !usual[q] : usual[q]; play(p, &R[size_t(k)], 5, 12, 1); }
        for (int q = 0; q < SW_COUNT; q++) gSwitch[q].on = usual[q]; for (size_t k = 0; k < R.size(); k++) if (!R[k].each.empty()) ways[size_t(p)][k] = *std::min_element(R[k].each.begin(), R[k].each.end()); } }
    done("ways"); by = begun + 190;
    // one part of the shader left out: its programs are built, measured at each view and thrown away again, so that they never pile up; what does not fit into the time is left blank
    { const double t0 = nowSeconds(); gMeter.sync = true; gMeter.skip = SKIP_SHADOWS | SKIP_INST | SKIP_AO | SKIP_SSR | SKIP_LIGHT | SKIP_MIRROR | SKIP_GLASS | SKIP_TAA | SKIP_POST; tell("parts of the surface shader"); Meter::Run t;
        double longest = first; for (int v = 0; v < NV && !stop; v++) { light(kPlaces[kViews[v]].light); for (int k = 0; k <= NPART && !stop; k++) {      // view by view; a part whose programs would take too long to compile is left blank
            const double t1 = nowSeconds(); if (!only && k < NPART && (t1 - t0 > 40 || left() < 14 + longest)) continue; if (k < NPART) { r.trial = kParts[k].defs; play(kViews[v], &t, 1, 1, 3); play(kViews[v], &parts[size_t(v * NPART + k)], 1, 7, 1); r.dropTrials(); longest = std::max(longest, nowSeconds() - t1); } if (k % 3 == 0 || k == NPART) play(kViews[v], &again[size_t(v)], 2, 4, 1); if (only) rss(k < NPART ? kParts[k].n : "nothing left out"); } }
        gMeter.sync = false; gMeter.skip = 0; }
    done("parts"); by = begun + 205;
    // tables
    static const char* names[] = {"shadows", "grass", "static", "things", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom", "post"}; auto of = [](Meter::Run& q, const char* n) -> Meter::Pass* { for (auto& x : q.pass) if (x.name == n) return &x; return nullptr; };
    auto head = [&](const char* what, const char* first) { say("\n%s\n%-13s%s", what, "ms", first); for (auto* n : names) say("%8s", n); say("\n"); };
    auto table = [&](std::vector<Meter::Run>& R, bool wall) { for (int p = 0; p < NP; p++) { auto& q = R[p]; if (q.frame.empty()) continue; if (wall) say("%-13s", kPlaces[p].n); else say("%-13s%6.1f%6.1f%6.1f%6.1f", kPlaces[p].n, pick(q.frame, .5f), pick(q.frame, .95f), pick(q.cull, .5f), pick(q.cpu, .5f)); for (auto* n : names) { auto* x = of(q, n); const float v = x ? pick(wall ? x->wall : x->gpu, .5f) : 0; say(v < 10 ? "%8.2f" : "%8.1f", v); } say("\n"); } };
    head("FRAME: median, 95 %, CPU choosing, CPU other work, then the GPU's timer per pass", " frame   95%  cull   cpu"); table(A, false); head("ONE PASS AT A TIME, waiting for the GPU after each", ""); table(B, true); head(S < 1 ? "EVERY PIXEL DRAWN (as with --scale 1)" : "HALF THE PIXELS", " frame   95%  cull   cpu"); table(C, false);
    say("\nTHOUSANDS OF TRIANGLES / draw calls; pixels that passed the depth test, per pixel of the picture\n%-13s%16s%16s%16s%16s%8s%8s%8s\n", "", "shadows", "grass", "static", "things", "grass", "static", "things"); for (int p = 0; p < NP; p++) if (!B[p].pass.empty()) { say("%-13s", kPlaces[p].n); for (int k = 0; k < 4; k++) { auto* x = of(B[p], names[k]); if (x && x->n) say("%10.0f /%4.0f", x->tris / x->n / 1000, x->draws / x->n); else say("%16s", "-"); } for (int k = 1; k < 4; k++) { auto* x = of(B[p], names[k]); say("%8.2f", x && x->nf ? x->fill / x->nf / (r.rw * r.rh) : 0); } say("\n"); }
    // what the frame takes without each pass: the only sure way where the driver's timer cannot be trusted
    static const char* out[] = {"shadows", "grass", "static", "things", "ao", "ssr", "light", "mirror", "glass", "taa", "bloom, post"}; static const int two[2] = {0, 4}; std::vector<float> L[2]; for (int j = 0; j < 2 && !stop && !only; j++) { light(kPlaces[two[j]].light); for (int k = -1; k < 12 && !stop; k++) { snprintf(title, sizeof title, "leaving out %s", k < 0 || k > 10 ? "nothing" : out[k]); tell(std::string(title).c_str()); if (k >= 0 && k < 11) { if ((!j && !k) || left() < 3) { L[j].push_back(-1); continue; } gMeter.skip = 1 << k; } Meter::Run q; play(two[j], &q, 4, 12, 2); gMeter.skip = 0; L[j].push_back(pick(q.each, .5f)); } }
    done("left out"); say("\nFRAME WITH ONE PASS LEFT OUT\n%-13s%8s", "ms", "nothing"); for (auto* n : out) say("%8.7s", n); say("%8s\n", "nothing"); for (int j = 0; j < 2; j++) { if (L[j].empty()) continue; say("%-13s", kPlaces[two[j]].n); for (float v : L[j]) if (v < 0) say("%8s", "-"); else say("%8.1f", v); say("\n"); }
    say("\nWAYS OF SAVING WORK: time of a frame until the GPU has finished, the processor's work included: as the program is, with all of them, and with one of them turned on (+) or off (-)\n%-13s%9s%9s", "ms", "as is", "all on"); for (int k = 0; k < SW_COUNT; k++) say("%9s", ((usual[k] ? "-" : "+") + std::string(gSwitch[k].name)).c_str()); say("\n"); for (int p = 0; p < NP; p++) if (ways[size_t(p)][0] > 0) { say("%-13s", kPlaces[p].n); for (float v : ways[size_t(p)]) if (v > 0) say("%9.1f", v); else say("%9s", "-"); say("\n"); }
    // the still world alone, waiting for the GPU
    auto still = [&](Meter::Run& q) { auto* x = of(q, "static"); return x ? pick(x->wall, .5f) : 0.f; }; auto num = [&](float v) { if (v <= 0) say("%9s", "-"); else say(v < 10 ? "%9.2f" : "%9.1f", v); };
    say("\nSTATIC, WAITING FOR THE GPU: a program for each class of materials / one for all / classes without the depth laid down first; draw calls\n%-13s%9s%9s%9s%9s%9s\n", "ms", "classes", "one", "no early", "draws", "of one"); for (int p = 0; p < NP; p++) if (!D[0][p].pass.empty()) { say("%-13s", kPlaces[p].n); for (auto& d : D) num(still(d[p])); for (int k = 0; k < 2; k++) { auto* x = of(D[k][p], "static"); say("%9.0f", x && x->n ? x->draws / x->n : 0); } say("\n"); }
    say("\nSTATIC WITH ONE PART OF ITS SHADER LEFT OUT (surface: all of it)\n%-13s%9s", "ms", "nothing"); for (auto& k : kParts) say("%9s", k.n); say("\n"); for (int v = 0; v < NV; v++) if (!again[size_t(v)].pass.empty()) { say("%-13s", kPlaces[kViews[v]].n); num(still(again[size_t(v)])); for (int k = 0; k < NPART; k++) num(still(parts[size_t(v * NPART + k)])); say("\n"); }
    say("\n%s after %.0f s (%s)\n", stop ? "stopped" : "done", nowSeconds() - begun, clock.c_str()); gMeter.on = false; if (FILE* f = fopen("bench.txt", "wb")) { fwrite(gOut.data(), 1, gOut.size(), f); fclose(f); printf("written to bench.txt in this folder\n"); } glfwTerminate(); return 0;
}
#endif
