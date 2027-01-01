#include "vr.h"
#include "cooked.h"
#include "load.h"
#include "meter.h"
#include "panel.h"
#include "quality.h"
#include "rim.h"
#include "stb_image_write.h"
#ifdef _WIN32
#include "winfile.h"
#endif
#include <filesystem>
#include <algorithm>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <atomic>
#include <memory>
#include <mutex>
#include <thread>
#include <new>
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#ifdef __EMSCRIPTEN__
namespace vr { const char* const VERSION = ""; bool on() { return false; } void touch(GLFWgamepadstate&) {} void centre() {} }
#else
#ifdef WITH_OPENXR
#ifdef _WIN32
#undef APIENTRY
#include <windows.h>
#include <unknwn.h>
#define GLFW_EXPOSE_NATIVE_WIN32
#define GLFW_EXPOSE_NATIVE_WGL
#include <GLFW/glfw3native.h>
#define XR_USE_PLATFORM_WIN32
#define XR_USE_GRAPHICS_API_OPENGL
#include <openxr/openxr.h>
#include <openxr/openxr_platform.h>
// a laptop has two graphics cards; these two names in the program ask for the stronger one
extern "C" { __declspec(dllexport) unsigned long NvOptimusEnablement = 1; __declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1; }
#undef near
#undef far
#undef small
#else
#undef WITH_OPENXR      // the binding to the window system is written for Windows only
#endif
#endif
namespace vr {
const char* const VERSION = "VR 0.16";
namespace {
std::string gWhy;      // why the walk had to end, for the player; empty where the player ended it
struct Pose { vec3 p{0, 0, 0}; float x = 0, y = 0, z = 0, w = 1; };      // as the headset tells it: x right, y up, z back; metres
struct Fov { float l, r, u, d; };      // tangents
vec3 turn(const Pose& q, vec3 v) { const vec3 u{q.x, q.y, q.z}; return u * (2 * dot(u, v)) + v * (q.w * q.w - dot(u, u)) + cross(u, v) * (2 * q.w); }
struct Headset {      // what the rest needs of one, real or made up
    virtual ~Headset() {} virtual bool wait(bool& look) = 0 /* false: no frame now */; virtual bool asleep() { return false; /* nobody has worn it for a while: it takes no pictures until somebody does */ } virtual bool views(Pose p[2], Fov f[2]) = 0; virtual GLuint eye(int k) = 0; virtual GLuint sheet() = 0;
    virtual void end(bool drawn, bool sheet, const Pose& at, float wide, float high) = 0; virtual void touch(GLFWgamepadstate&) {} virtual bool focused() = 0; virtual bool moved() { return false; /* the player has centred the view in the headset's own menu */ } virtual void hidden(int, std::vector<vec2>&) {}      // triangles that no lens shows, in tangents
    double passed = 0;      // seconds between the showing of this picture and of the one before, as the headset tells it; 0: not known
    bool over = false, anew = true /* what is hidden is asked for (again) */; int W = 0, H = 0 /* the largest picture of an eye */; double hz = 72;
};
std::unique_ptr<Headset> gSet; GLFWwindow* gWin = nullptr; int gSize = 0 /* 0: by itself, else a row of WIDE */, gStep = 0, gTurn = 0, gFine = 1 /* Quality: Low, Medium, High */; const int WIDE[6] = {1216, 960, 1216, 1440, 1664, 1832}; Renderer* gDraws = nullptr;
// By itself: too many pictures late for some seconds, and it goes one row down. It never goes up again alone: a picture that changes to and fro is worse than one a little less sharp.
struct Step { int wide, ease; }; const Step LADDER[6] = {{1216, 0}, {1216, 1}, {1088, 2}, {960, 2}, {960, 3}, {832, 3}}; const int SW = 1600, SH = 1100;
float gBody = 0 /* where the walker's body faces: the world turns round this */, gGiven = 0, gHeadYaw = 0, gMid = 0 /* heading of the head that counts as ahead */; vec3 gMidAt{0, 0, 0}; bool gCentred = false, gAsk = false, gLoads = false; double gFar = 0; Pose gHead, gEye[2], gSheetAt; Fov gFov[2]; bool gSeen = false, gShown = false, gLook = false; float gMs = 0; FILE* gLog = nullptr;
float heading(const Pose& q) { const vec3 f = turn(q, {0, 0, -1}), u = turn(q, {0, 1, 0}); const vec3 v = std::fabs(f.y) < .8f ? f : u * (f.y > 0 ? -1.f : 1.f); return std::atan2(-v.x, -v.z); }      // to the left, as in the game; looking straight up or down the crown of the head tells it
void takeCentre() { gMid = heading(gHead); gMidAt = gHead.p; gCentred = true; gAsk = false; gFar = 0; gShown = false; }
// The world turns round the head and not round the centred place: who stands beside that is not carried aside. gMidAt goes round the head the other way, so that the head stays where it is in the world
void turnLeft(float a) { gBody += a; const float c = std::cos(a), s = std::sin(a); const vec3 d = gHead.p - gMidAt; gMidAt = gHead.p - vec3{c * d.x - s * d.z, d.y, s * d.x + c * d.z}; }
// from the room of the headset into the world: ahead of the centred head is where the body faces
vec3 toWorld(vec3 v) { const float a = -gMid, c = std::cos(a), s = std::sin(a); const vec3 q{c * v.x + s * v.z, v.y, -s * v.x + c * v.z}; const vec3 fw{std::cos(gBody), std::sin(gBody), 0}, rt{std::sin(gBody), -std::cos(gBody), 0}; return rt * q.x + vec3{0, 0, 1} * q.y - fw * q.z; }
GLuint picture(int w, int h, GLuint& fbo) { GLuint t = 0; glGenTextures(1, &t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glGenFramebuffers(1, &fbo); glBindFramebuffer(GL_FRAMEBUFFER, fbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); return t; }
void settle(Renderer& r) { const int slow = gSize ? 0 : LADDER[gStep].ease; ease(r, gFine == 0 ? 3 : gFine == 2 && slow == 0 ? -3 : slow); }
void sizeIn(int W, int H, int& w, int& h) { w = std::min(gSize ? WIDE[gSize] : LADDER[gStep].wide, W); h = int(double(H) * w / W) / 2 * 2; }
// ---- the made-up one: put on crooked, a third of a metre aside of where it was at first
struct Fake : Headset {
    std::string dir; int n = -1; GLuint f[3] = {0, 0, 0}; int every;
    explicit Fake(const char* d) : dir(d) { W = 1832; H = 1920; const char* e = getenv("VRFRAMES"); every = e ? std::max(2, atoi(e)) : 24; e = getenv("VRTURN"); turnFor = e ? std::max(every, atoi(e)) : 0; }
    // VRTURN=12: the look to the right lasts twelve pictures, and its second one is kept too (right90_early): what differs from the last one had not been brought yet. The tilted head is left out for it
    int turnFor = 0; int lasts(int k) const { return !turnFor ? every : k == 1 ? turnFor : k == 4 ? 0 : every; } int step(int& in) const { in = n; for (int k = 0; k < 7; k++) { if (in < lasts(k)) return k; in -= lasts(k); } return 7; }
    struct Act { const char* name; float yaw, pitch, roll; vec3 p; }; static const Act& act(int k) { static const Act A[] = {{"ahead", 0, 0, 0, {0, 0, 0}}, {"right90", -90, 0, 0, {0, 0, 0}}, {"behind", 180, 0, 0, {0, 0, 0}}, {"down", 0, -65, 0, {0, 0, 0}}, {"tilted", 20, 10, 25, {0, 0, 0}}, {"leaning", 0, 0, 0, {.25f, -.05f, -.1f}}, {"menu", 0, 0, 0, {0, 0, 0}}}; return A[std::clamp(k, 0, 6)]; }
    bool sleeps() const { static const double T = getenv("VRSLEEP") ? atof(getenv("VRSLEEP")) : 0; static double from = -1; if (gLoads || T <= 0) return false; if (from < 0) from = nowSeconds(); return nowSeconds() - from < T; } bool asleep() override { return sleeps(); }
    bool wait(bool& look) override { if (sleeps()) return false; if (gLoads) return look = true; n++; look = true; if (int in; step(in) > 6 || (still() && n >= every + 8)) over = true; return !over; }
    static bool still() { static const bool on = getenv("VRSTILL"); return on; } /* VRSTILL=1: straight ahead, then four pictures with the head at rest and four with it turning by a third of a pixel each: what differs between them flickers (tools/flicker.py) */ int turned() const { return still() ? std::max(0, n - every - 3) : 0; }
    bool views(Pose p[2], Fov v[2]) override {
        int in; const Act& a = act(still() ? 0 : step(in)); const float D = PI / 180, y = (a.yaw + 40 + .03f * float(turned())) * D / 2, x = a.pitch * D / 2, z = -a.roll * D / 2; Pose q; { const float cy = std::cos(y), sy = std::sin(y), cx = std::cos(x), sx = std::sin(x), cz = std::cos(z), sz = std::sin(z); q.w = cy * cx * cz + sy * sx * sz; q.x = cy * sx * cz + sy * cx * sz; q.y = sy * cx * cz - cy * sx * sz; q.z = cy * cx * sz - sy * sx * cz; }
        const float c = std::cos(40 * D), s = std::sin(40 * D); q.p = vec3{.31f, 1.21f, .12f} + vec3{c * a.p.x + s * a.p.z, a.p.y, -s * a.p.x + c * a.p.z}; for (int k = 0; k < 2; k++) { p[k] = q; p[k].p = q.p + turn(q, {k ? .032f : -.032f, 0, 0}); v[k] = k ? Fov{-.93f, 1.28f, .97f, -1.19f} : Fov{-1.28f, .93f, .97f, -1.19f}; } return true;
    }
    GLuint eye(int k) override { if (!f[k]) picture(W, H, f[k]); return f[k]; } GLuint sheet() override { if (!f[2]) picture(SW, SH, f[2]); return f[2]; } bool focused() override { return n > 0; }
    void hidden(int k, std::vector<vec2>& t) override { if (getenv("NOEDGES")) return; const Fov f = k ? Fov{-.93f, 1.28f, .97f, -1.19f} : Fov{-1.28f, .93f, .97f, -1.19f}; const vec2 c{(f.l + f.r) / 2, (f.u + f.d) / 2}, h{(f.r - f.l) / 2, (f.u - f.d) / 2}; for (int q = 0; q < 48; q++) { vec2 in[2], out[2]; for (int j = 0; j < 2; j++) { const float a = (q + j) * 2 * PI / 48, x = std::cos(a), y = std::sin(a), m = std::max(std::fabs(x), std::fabs(y)); in[j] = {c.x + h.x * x * std::min(1.08f, 1 / m), c.y + h.y * y * std::min(1.08f, 1 / m)}; out[j] = {c.x + h.x * x / m, c.y + h.y * y / m}; } for (vec2 v : {in[0], out[0], out[1], in[0], out[1], in[1]}) t.push_back(v); } }
    static void keep(const std::string& to, GLuint f, int w, int h, int parts) { std::vector<uint8_t> t(size_t(w) * h * parts); glBindFramebuffer(GL_READ_FRAMEBUFFER, f); glReadBuffer(GL_COLOR_ATTACHMENT0); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, parts == 4 ? GL_RGBA : GL_RGB, GL_UNSIGNED_BYTE, t.data()); stbi_flip_vertically_on_write(1); if (parts == 4) stbi_write_png(to.c_str(), w, h, 4, t.data(), w * 4); else stbi_write_jpg(to.c_str(), w, h, 3, t.data(), 90); stbi_flip_vertically_on_write(0); }
    void end(bool drawn, bool sheet, const Pose& at, float wide, float) override {
        if (gLoads) { static int k = 0; if (k++ % 40 == 3 && sheet) keep(dir + "/loading" + std::to_string(k / 40) + "_sheet.png", f[2], SW, SH, 4); return; }
        int in; const int now = step(in); if (in == every - 2 && act(now).name == std::string("leaning")) panel::pause(true, "VR"); if (getenv("VRSWITCH") && n > 1) { static int k = 0; const int q[][2] = {{0, 0}, {2, 0}, {1, 5}, {0, 1}, {1, 0}, {2, 3}}; if (k < 6) panel::press("VR", "Quality", float(q[k][0])), panel::press("VR", "Sharpness", float(q[k][1])), k++; } if (still() && n >= every) { int w, h; eyeSize(w, h); if (drawn) for (int k = 0; k < 2; k++) keep(dir + "/still" + std::to_string(n - every) + (k ? "_right.png" : "_left.png"), f[k], w, h, 4); return; } const bool early = turnFor && now == 1 && in == 1; if (in != lasts(now) - 1 && !early) return; int w, h; eyeSize(w, h); const std::string s = dir + "/" + act(now).name + (early ? "_early" : ""); if (drawn) keep(s + "_left.jpg", f[0], w, h, 3), keep(s + "_right.jpg", f[1], w, h, 3); if (sheet) keep(s + "_sheet.png", f[2], SW, SH, 4), printf("%s: a sheet %.2f m wide at %.2f %.2f %.2f, the head at %.2f %.2f %.2f\n", s.c_str(), wide, at.p.x, at.p.y, at.p.z, gHead.p.x, gHead.p.y, gHead.p.z); }
};
#ifdef WITH_OPENXR
bool gBad = false, gMasks = false; XrInstance gInst = XR_NULL_HANDLE; XrSystemId gSys = 0; std::string gRuntime, gDevice;
const char* wordFor(XrResult r) { static char b[XR_MAX_RESULT_STRING_SIZE]; if (!gInst || XR_FAILED(xrResultToString(gInst, r, b))) snprintf(b, sizeof b, "%d", int(r)); return b; }
bool ok(XrResult r, const char* what) { if (XR_SUCCEEDED(r)) return true; static int told = 0; if (told++ < 40) say("%s: %s", what, wordFor(r)); return false; }
template <class T> T made(XrStructureType t) { T x{}; x.type = t; return x; }
struct Real : Headset {
    XrSession ses = XR_NULL_HANDLE; XrSpace room = XR_NULL_HANDLE; XrSessionState state = XR_SESSION_STATE_UNKNOWN; bool runs = false, again = false; XrTime at = 0, when = 0 /* from then on the room lies differently */;
    struct Chain { XrSwapchain c = XR_NULL_HANDLE; int w = 0, h = 0; std::vector<XrSwapchainImageOpenGLKHR> im; std::vector<GLuint> f; bool held = false; } eyes[2], page; XrView v[2]{}; bool seen = false;
    XrActionSet set = XR_NULL_HANDLE; enum { LSTICK, RSTICK, LTRIG, RTRIG, LGRIP, RGRIP, BA, BB, BX, BY, BMENU, LCLICK, RCLICK, ACTS }; XrAction act[ACTS]{};
    bool chain(Chain& c, int w, int h, int64_t form) {
        auto i = made<XrSwapchainCreateInfo>(XR_TYPE_SWAPCHAIN_CREATE_INFO); i.usageFlags = XR_SWAPCHAIN_USAGE_COLOR_ATTACHMENT_BIT | XR_SWAPCHAIN_USAGE_SAMPLED_BIT; i.format = form; i.sampleCount = 1; i.width = uint32_t(w); i.height = uint32_t(h); i.faceCount = i.arraySize = i.mipCount = 1; if (!ok(xrCreateSwapchain(ses, &i, &c.c), "a picture for the headset")) return false;
        uint32_t n = 0; xrEnumerateSwapchainImages(c.c, 0, &n, nullptr); c.im.assign(n, made<XrSwapchainImageOpenGLKHR>(XR_TYPE_SWAPCHAIN_IMAGE_OPENGL_KHR)); if (!ok(xrEnumerateSwapchainImages(c.c, n, &n, reinterpret_cast<XrSwapchainImageBaseHeader*>(c.im.data())), "its images")) return false; c.w = w; c.h = h;
        c.f.assign(n, 0); glGenFramebuffers(int(n), c.f.data()); for (uint32_t k = 0; k < n; k++) { glBindFramebuffer(GL_FRAMEBUFFER, c.f[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, c.im[k].image, 0); } glBindFramebuffer(GL_FRAMEBUFFER, 0); return true;
    }
    GLuint take(Chain& c) { uint32_t k = 0; if (!ok(xrAcquireSwapchainImage(c.c, nullptr, &k), "the next image")) return 0; auto w = made<XrSwapchainImageWaitInfo>(XR_TYPE_SWAPCHAIN_IMAGE_WAIT_INFO); w.timeout = XR_INFINITE_DURATION; if (!ok(xrWaitSwapchainImage(c.c, &w), "waiting for an image")) return 0; c.held = true; return c.f[k]; }
    std::vector<std::pair<Chain, int>> old; void drop(Chain& c) { if (!c.f.empty()) glDeleteFramebuffers(int(c.f.size()), c.f.data()); if (c.c) xrDestroySwapchain(c.c); c = Chain{}; }
    void give(Chain& c) { if (c.held) xrReleaseSwapchainImage(c.c, nullptr); c.held = false; }
    bool open(std::string& why) {
        auto q = made<XrGraphicsRequirementsOpenGLKHR>(XR_TYPE_GRAPHICS_REQUIREMENTS_OPENGL_KHR); PFN_xrGetOpenGLGraphicsRequirementsKHR need = nullptr; xrGetInstanceProcAddr(gInst, "xrGetOpenGLGraphicsRequirementsKHR", reinterpret_cast<PFN_xrVoidFunction*>(&need)); if (!need || !ok(need(gInst, gSys, &q), "what the headset wants of OpenGL")) { why = "The VR software does not work with OpenGL."; return false; }
        say("Graphics card: %s, %s", (const char*)glGetString(GL_RENDERER), (const char*)glGetString(GL_VERSION)); auto g = made<XrGraphicsBindingOpenGLWin32KHR>(XR_TYPE_GRAPHICS_BINDING_OPENGL_WIN32_KHR); g.hDC = wglGetCurrentDC(); g.hGLRC = wglGetCurrentContext(); auto s = made<XrSessionCreateInfo>(XR_TYPE_SESSION_CREATE_INFO); s.next = &g; s.systemId = gSys;
        const XrResult r = xrCreateSession(gInst, &s, &ses); if (!ok(r, "Starting in the headset")) { why = std::string("The headset did not take the picture (") + wordFor(r) + ").\nOn a laptop: Windows Settings, Display, Graphics, add morningside.exe there and choose High performance."; return false; }
        glfwMakeContextCurrent(gWin); space(); uint32_t n = 0; xrEnumerateSwapchainFormats(ses, 0, &n, nullptr); std::vector<int64_t> f(n); xrEnumerateSwapchainFormats(ses, n, &n, f.data()); int64_t form = n ? f[0] : GL_RGBA8; for (int64_t want : {int64_t(GL_RGBA8), int64_t(GL_SRGB8_ALPHA8)}) if (std::find(f.begin(), f.end(), want) != f.end()) form = want;      // the picture is ready for a screen already, and in the second kind it is known to be so
        n = 0; XrViewConfigurationView c[2] = {made<XrViewConfigurationView>(XR_TYPE_VIEW_CONFIGURATION_VIEW), made<XrViewConfigurationView>(XR_TYPE_VIEW_CONFIGURATION_VIEW)}; if (!ok(xrEnumerateViewConfigurationViews(gInst, gSys, XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO, 2, &n, c), "its eyes")) { why = "The headset did not say how large its pictures are."; return false; }
        W = std::min<int>(WIDE[5], int(c[0].maxImageRectWidth)); H = std::min<int>(int(W * double(c[0].recommendedImageRectHeight) / c[0].recommendedImageRectWidth) / 8 * 8, int(c[0].maxImageRectHeight)); say("The headset suggests %u x %u for each eye; pictures up to %d x %d, form %llx", c[0].recommendedImageRectWidth, c[0].recommendedImageRectHeight, W, H, (unsigned long long)form);
        kind = form; { int w, h; sizeIn(W, H, w, h); for (auto& e : eyes) if (!chain(e, w, h, form)) { why = "No memory for the pictures of the headset."; return false; } } if (!chain(page, SW, SH, form)) { why = "No memory for the menu."; return false; } actions(); return true;
    }
    void space() { if (room) xrDestroySpace(room); auto s = made<XrReferenceSpaceCreateInfo>(XR_TYPE_REFERENCE_SPACE_CREATE_INFO); s.referenceSpaceType = XR_REFERENCE_SPACE_TYPE_LOCAL; s.poseInReferenceSpace.orientation.w = 1; ok(xrCreateReferenceSpace(ses, &s, &room), "the room"); }
    void actions() {
        auto s = made<XrActionSetCreateInfo>(XR_TYPE_ACTION_SET_CREATE_INFO); strcpy(s.actionSetName, "walk"); strcpy(s.localizedActionSetName, "Walking"); if (!ok(xrCreateActionSet(gInst, &s, &set), "controls")) return;
        static const struct { const char *id, *name, *path; XrActionType t; } A[ACTS] = {{"walk", "Walk", "left/input/thumbstick", XR_ACTION_TYPE_VECTOR2F_INPUT}, {"turn", "Turn", "right/input/thumbstick", XR_ACTION_TYPE_VECTOR2F_INPUT}, {"lt", "Left trigger", "left/input/trigger/value", XR_ACTION_TYPE_FLOAT_INPUT}, {"rt", "Walk faster", "right/input/trigger/value", XR_ACTION_TYPE_FLOAT_INPUT}, {"lg", "Wave", "left/input/squeeze/value", XR_ACTION_TYPE_FLOAT_INPUT}, {"rg", "Right grip", "right/input/squeeze/value", XR_ACTION_TYPE_FLOAT_INPUT}, {"a", "Jump, choose", "right/input/a/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"b", "Crouch, back", "right/input/b/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"x", "Use", "left/input/x/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"y", "Centre view", "left/input/y/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"menu", "Menu", "left/input/menu/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"lc", "Sprint", "left/input/thumbstick/click", XR_ACTION_TYPE_BOOLEAN_INPUT}, {"rc", "Map", "right/input/thumbstick/click", XR_ACTION_TYPE_BOOLEAN_INPUT}};
        std::vector<XrActionSuggestedBinding> b; for (int k = 0; k < ACTS; k++) { auto i = made<XrActionCreateInfo>(XR_TYPE_ACTION_CREATE_INFO); i.actionType = A[k].t; strcpy(i.actionName, A[k].id); strcpy(i.localizedActionName, A[k].name); if (!ok(xrCreateAction(set, &i, &act[k]), A[k].name)) continue; XrPath p; if (XR_SUCCEEDED(xrStringToPath(gInst, (std::string("/user/hand/") + A[k].path).c_str(), &p))) b.push_back({act[k], p}); }
        auto g = made<XrInteractionProfileSuggestedBinding>(XR_TYPE_INTERACTION_PROFILE_SUGGESTED_BINDING); xrStringToPath(gInst, "/interaction_profiles/oculus/touch_controller", &g.interactionProfile); g.suggestedBindings = b.data(); g.countSuggestedBindings = uint32_t(b.size()); ok(xrSuggestInteractionProfileBindings(gInst, &g), "Touch controllers"); auto a = made<XrSessionActionSetsAttachInfo>(XR_TYPE_SESSION_ACTION_SETS_ATTACH_INFO); a.countActionSets = 1; a.actionSets = &set; ok(xrAttachSessionActionSets(ses, &a), "controls of the headset");
    }
    void events() {
        for (;;) { auto e = made<XrEventDataBuffer>(XR_TYPE_EVENT_DATA_BUFFER); const XrResult r = xrPollEvent(gInst, &e); if (r != XR_SUCCESS) { if (XR_FAILED(r) && !gBad) { gBad = over = true; gWhy = "The VR software no longer answers."; ok(r, "The headset"); } return; }
            if (e.type == XR_TYPE_EVENT_DATA_INSTANCE_LOSS_PENDING) { say("The VR software is closing"); over = true; gWhy = "The VR software on the PC was closed."; } if (e.type == XR_TYPE_EVENT_DATA_REFERENCE_SPACE_CHANGE_PENDING) if (const auto& q = *reinterpret_cast<XrEventDataReferenceSpaceChangePending*>(&e); q.referenceSpaceType == XR_REFERENCE_SPACE_TYPE_LOCAL) { say("The view was centred in the headset's own menu"); again = true; when = q.changeTime; }
            if (e.type == XR_TYPE_EVENT_DATA_VISIBILITY_MASK_CHANGED_KHR) anew = true; if (e.type != XR_TYPE_EVENT_DATA_SESSION_STATE_CHANGED) continue; state = reinterpret_cast<XrEventDataSessionStateChanged*>(&e)->state; static const char* N[] = {"unknown", "idle", "ready", "synchronized", "visible", "focused", "stopping", "loss pending", "exiting"}; say("Headset: %s", int(state) < 9 ? N[state] : "?");
            if (state == XR_SESSION_STATE_READY) { auto b = made<XrSessionBeginInfo>(XR_TYPE_SESSION_BEGIN_INFO); b.primaryViewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO; runs = ok(xrBeginSession(ses, &b), "beginning"); } if (state == XR_SESSION_STATE_STOPPING) { runs = false; ok(xrEndSession(ses), "ending"); } if (state == XR_SESSION_STATE_EXITING || state == XR_SESSION_STATE_LOSS_PENDING) over = true; if (state == XR_SESSION_STATE_LOSS_PENDING) gWhy = "The connection to the headset was lost.\nStart Quest Link in the headset, then start this program again."; }
    }
    bool wait(bool& look) override {
        events(); if (over || !runs) return false; auto s = made<XrFrameState>(XR_TYPE_FRAME_STATE); if (const XrResult r = xrWaitFrame(ses, nullptr, &s); !ok(r, "waiting for the headset")) { if (r == XR_ERROR_SESSION_LOST || r == XR_ERROR_INSTANCE_LOST) over = true, gWhy = "The connection to the headset was lost.\nStart Quest Link in the headset, then start this program again."; return false; } if (!ok(xrBeginFrame(ses, nullptr), "beginning a picture")) return false; passed = at && s.predictedDisplayTime > at ? std::min(.1, double(s.predictedDisplayTime - at) * 1e-9) : 0; at = s.predictedDisplayTime; if (s.predictedDisplayPeriod > 0) { static double told = 0, most = 0; static int n = 0; const double now = 1e9 / double(s.predictedDisplayPeriod); if (std::fabs(now - told) > 1 && n < 20) n++, told = now, say("The headset asks for %.0f pictures a second", now); hz = most = std::max(most, now); /* software that shows every second picture only may call that the pace: it is measured against the full one */ } look = s.shouldRender;
        if (set && state == XR_SESSION_STATE_FOCUSED) { XrActiveActionSet a{set, XR_NULL_PATH}; auto y = made<XrActionsSyncInfo>(XR_TYPE_ACTIONS_SYNC_INFO); y.countActiveActionSets = 1; y.activeActionSets = &a; ok(xrSyncActions(ses, &y), "reading the controllers"); } return true;
    }
    bool views(Pose p[2], Fov f[2]) override {
        auto i = made<XrViewLocateInfo>(XR_TYPE_VIEW_LOCATE_INFO); i.viewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO; i.displayTime = at; i.space = room; auto s = made<XrViewState>(XR_TYPE_VIEW_STATE); uint32_t n = 0; for (auto& q : v) q = made<XrView>(XR_TYPE_VIEW); if (!ok(xrLocateViews(ses, &i, &s, 2, &n, v), "where the head is") || n < 2 || !(s.viewStateFlags & XR_VIEW_STATE_ORIENTATION_VALID_BIT)) return seen = false;
        for (int k = 0; k < 2; k++) { const auto& q = v[k].pose; p[k] = {{q.position.x, q.position.y, q.position.z}, q.orientation.x, q.orientation.y, q.orientation.z, q.orientation.w}; f[k] = {std::tan(v[k].fov.angleLeft), std::tan(v[k].fov.angleRight), std::tan(v[k].fov.angleUp), std::tan(v[k].fov.angleDown)}; }
        static vec3 mid{0, 0, 0}; if (s.viewStateFlags & XR_VIEW_STATE_POSITION_VALID_BIT) mid = (p[0].p + p[1].p) * .5f; else for (int k = 0; k < 2; k++) { const vec3 q = p[k].p = mid + turn(p[k], {k ? .032f : -.032f, 0, 0}); v[k].pose.position = {q.x, q.y, q.z}; }      // where it is not known the head stays where it was, for the drawing and for the headset
        return seen = true;
    }
    void hidden(int k, std::vector<vec2>& t) override {
        if (!gMasks) { if (k == 0) say("The VR software does not tell what the lenses hide"); return; } PFN_xrGetVisibilityMaskKHR get = nullptr; xrGetInstanceProcAddr(gInst, "xrGetVisibilityMaskKHR", reinterpret_cast<PFN_xrVoidFunction*>(&get)); if (!get) return; auto m = made<XrVisibilityMaskKHR>(XR_TYPE_VISIBILITY_MASK_KHR); const auto two = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO; const auto kind = XR_VISIBILITY_MASK_TYPE_HIDDEN_TRIANGLE_MESH_KHR; if (!ok(get(ses, two, uint32_t(k), kind, &m), "what the lenses hide") || !m.vertexCountOutput || !m.indexCountOutput) return;
        std::vector<XrVector2f> v(m.vertexCountOutput); std::vector<uint32_t> i(m.indexCountOutput); m.vertexCapacityInput = m.vertexCountOutput; m.indexCapacityInput = m.indexCountOutput; m.vertices = v.data(); m.indices = i.data(); if (!ok(get(ses, two, uint32_t(k), kind, &m), "what the lenses hide")) return; for (uint32_t q = 0; q + 2 < m.indexCountOutput; q += 3) if (i[q] < v.size() && i[q + 1] < v.size() && i[q + 2] < v.size()) for (int j = 0; j < 3; j++) t.push_back({v[i[q + uint32_t(j)]].x, v[i[q + uint32_t(j)]].y});
    }
    int64_t kind = 0; double opened = nowSeconds(); bool ever = false; bool asleep() override { ever |= runs; return !runs && !over && (ever || nowSeconds() - opened > 8); }
    int refused = 0;
    // As large as the picture of an eye and not a dot larger: of a part of a larger one some software counts the height from the top and some from the bottom, and then the wrong half was shown
    GLuint eye(int k) override {
        Chain& c = eyes[k]; int w, h; eyeSize(w, h); for (size_t q = 0; q < old.size();) if (--old[q].second <= 0) { drop(old[q].first); old.erase(old.begin() + long(q)); } else q++; if (c.w != w || c.h != h) {
            give(c); glFinish(); Chain n; if (!chain(n, w, h, kind)) {      // no room: it stays with the size it has
                drop(n); say("No room for pictures of %d x %d", w, h); if (!c.c || ++refused > 3) over = true, gWhy = "The graphics card has no memory left for the pictures of the headset.\nClose other programs, or choose a lower Sharpness."; else W = c.w, H = c.h; return 0; }
            if (c.c) old.push_back({c, 12}); /* the headset may still be showing it */ c = n; say("Pictures of %d x %d for the %s eye", w, h, k ? "right" : "left"); }
        return take(c);
    }
 GLuint sheet() override { return take(page); } bool focused() override { return state == XR_SESSION_STATE_FOCUSED; } bool moved() override { const bool m = again && (at >= when || when - at > 2000000000 /* never mind */); if (m) again = false; return m; }
    void end(bool drawn, bool shown, const Pose& at2, float wide, float high) override {
        glFlush(); for (auto& e : eyes) give(e); give(page); XrCompositionLayerProjectionView pv[2]; for (int k = 0; k < 2; k++) { pv[k] = made<XrCompositionLayerProjectionView>(XR_TYPE_COMPOSITION_LAYER_PROJECTION_VIEW); pv[k].pose = v[k].pose; pv[k].fov = v[k].fov; pv[k].subImage.swapchain = eyes[k].c; pv[k].subImage.imageRect = {{0, 0}, {eyes[k].w, eyes[k].h}}; }
        auto L = made<XrCompositionLayerProjection>(XR_TYPE_COMPOSITION_LAYER_PROJECTION); L.space = room; L.viewCount = 2; L.views = pv; auto Q = made<XrCompositionLayerQuad>(XR_TYPE_COMPOSITION_LAYER_QUAD); Q.layerFlags = XR_COMPOSITION_LAYER_BLEND_TEXTURE_SOURCE_ALPHA_BIT; Q.space = room; Q.eyeVisibility = XR_EYE_VISIBILITY_BOTH; Q.subImage.swapchain = page.c; Q.subImage.imageRect = {{0, 0}, {SW, SH}}; Q.pose = {{at2.x, at2.y, at2.z, at2.w}, {at2.p.x, at2.p.y, at2.p.z}}; Q.size = {wide, high};
        const XrCompositionLayerBaseHeader* all[2]; auto e = made<XrFrameEndInfo>(XR_TYPE_FRAME_END_INFO); e.displayTime = at; e.environmentBlendMode = XR_ENVIRONMENT_BLEND_MODE_OPAQUE; if (drawn && seen) all[e.layerCount++] = reinterpret_cast<XrCompositionLayerBaseHeader*>(&L); if (shown) { all[e.layerCount++] = reinterpret_cast<XrCompositionLayerBaseHeader*>(&Q); } e.layers = all; ok(xrEndFrame(ses, &e), "showing a picture");
        if (wglGetCurrentContext() != glfwGetWGLContext(gWin)) glfwMakeContextCurrent(gWin);      // some headsets' software leaves another one behind
    }
    void touch(GLFWgamepadstate& g) override {
        if (!set || !focused()) return; auto get = [&](int k) { auto i = made<XrActionStateGetInfo>(XR_TYPE_ACTION_STATE_GET_INFO); i.action = act[k]; return i; };
        auto stick = [&](int k, int x, int y) { auto i = get(k); auto s = made<XrActionStateVector2f>(XR_TYPE_ACTION_STATE_VECTOR2F); if (XR_SUCCEEDED(xrGetActionStateVector2f(ses, &i, &s)) && s.isActive) { if (std::fabs(s.currentState.x) > std::fabs(g.axes[x])) g.axes[x] = s.currentState.x; if (std::fabs(s.currentState.y) > std::fabs(g.axes[y])) g.axes[y] = -s.currentState.y; } };
        auto pull = [&](int k) { auto i = get(k); auto s = made<XrActionStateFloat>(XR_TYPE_ACTION_STATE_FLOAT); return XR_SUCCEEDED(xrGetActionStateFloat(ses, &i, &s)) && s.isActive ? s.currentState : 0.f; }; auto press = [&](int k, int b) { auto i = get(k); auto s = made<XrActionStateBoolean>(XR_TYPE_ACTION_STATE_BOOLEAN); if (XR_SUCCEEDED(xrGetActionStateBoolean(ses, &i, &s)) && s.isActive && s.currentState) g.buttons[b] = GLFW_PRESS; };
        stick(LSTICK, GLFW_GAMEPAD_AXIS_LEFT_X, GLFW_GAMEPAD_AXIS_LEFT_Y); stick(RSTICK, GLFW_GAMEPAD_AXIS_RIGHT_X, GLFW_GAMEPAD_AXIS_RIGHT_Y); g.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = std::max(g.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER], pull(LTRIG) * 2 - 1); g.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = std::max(g.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER], pull(RTRIG) * 2 - 1); if (pull(LGRIP) > .6f) g.buttons[GLFW_GAMEPAD_BUTTON_LEFT_BUMPER] = GLFW_PRESS; if (pull(RGRIP) > .6f) g.buttons[GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER] = GLFW_PRESS;
        press(BA, GLFW_GAMEPAD_BUTTON_A); press(BB, GLFW_GAMEPAD_BUTTON_B); press(BX, GLFW_GAMEPAD_BUTTON_X); press(BY, GLFW_GAMEPAD_BUTTON_Y); press(BMENU, GLFW_GAMEPAD_BUTTON_START); press(LCLICK, GLFW_GAMEPAD_BUTTON_LEFT_THUMB); press(RCLICK, GLFW_GAMEPAD_BUTTON_BACK);
    }
    ~Real() override { for (auto& o : old) drop(o.first); for (Chain* c : {&eyes[0], &eyes[1], &page}) if (c->c) xrDestroySwapchain(c->c); if (room) xrDestroySpace(room); if (ses) xrDestroySession(ses); }
};
#endif
}
void say(const char* f, ...) { char b[1024]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); static std::mutex one; std::lock_guard<std::mutex> l(one); if (!gLog && !getenv("VRFAKE")) { std::error_code e; std::filesystem::rename("vr-log.txt", "vr-log-before.txt", e); gLog = fopen("vr-log.txt", "w"); } if (gLog) fprintf(gLog, "%s\n", b), fflush(gLog); printf("%s\n", b); fflush(stdout); }      // the file first: the terminal may hold a program up
// Looks at the clock from a thread of its own: when the program has given no answer for five seconds the log tells what it is at, and in which files (the graphics card's driver, the headset's software, this program)
std::atomic<double> gBeat{0}; std::atomic<const char*> gDoing{""};
void doing(const char* what) { gDoing = what; gBeat = nowSeconds(); }
void watch() {
    static bool made = false; if (made) return; made = true; doing("the start");
#ifdef _WIN32
    winfile::watched(); winfile::quietConsole(); winfile::fallen([](const char* how, const char* at) { say("Morningside has crashed: %s, while: %s; the last pass: %s; in %s", how, gDoing.load(), gPassNow, at); memory("Then"); });
#endif
    std::thread([] { double told = 0, since = 0; for (;;) { std::this_thread::sleep_for(std::chrono::milliseconds(500)); const double b = gBeat, now = nowSeconds(); if (b != since) { if (told > 0) say("It goes on after %.0f s", b - since); since = b; told = 0; continue; } if (now - b < 5 || now - b < told * 1.6) continue; told = now - b; std::string at;
#ifdef _WIN32
        at = winfile::where();
#endif
        say("No answer for %.0f s. It is at: %s; the last pass: %s%s%s", told, gDoing.load(), gPassNow, at.empty() ? "" : "; in ", at.c_str()); } }).detach();
}
void sorry(const std::string& why) {
    say("%s", why.c_str());
#if defined(_WIN32) && defined(WITH_OPENXR)
    MessageBoxA(nullptr, why.c_str(), "Morningside in VR", MB_OK | MB_ICONINFORMATION | MB_SETFOREGROUND);
#endif
}
void memory(const char* what) {
    long most = 0; const long now = heldMB(&most); char b[200] = ""; int n = 0;
#ifdef _WIN32
    long all = 0, free = 0, may = 0; winfile::memory(all, free, may); n += snprintf(b + n, sizeof b - size_t(n), "; this PC: %ld MB, %ld free, %ld may still be asked for", all, free, may);
#endif
    if (getenv("CARD")) { double B = 0, T = 0; cardHeld(B, T); if (atoi(getenv("CARD")) > 1) cardList(); snprintf(b + n, sizeof b - size_t(n), "; on the card %.0f MB of corners, %.0f MB of pictures", B, T); }
    if (gSet && !getenv("VRFAKE")) { GLint total = 0, left = 0; static bool full = false; if (!glWell(what) && !full) full = true, say("THE GRAPHICS CARD HAS NO MEMORY LEFT: from here on things may be missing or black"); glGetIntegerv(0x9048, &total); glGetIntegerv(0x9049, &left); /* NVIDIA's own numbers, in kilobytes */ if (!glGetError() && total > 0) snprintf(b + n, sizeof b - size_t(n), "; graphics card: %d MB, %d free", total >> 10, left >> 10); }
    say("%3.0f s  %s: %ld MB (most %ld)%s", nowSeconds() - load::began(), what, now, most, b);
}
// How long the card works on each pass, both eyes together: eight pictures in a row every half minute, asked for some pictures later so that nobody waits. In the log it tells what to make lighter on a card that cannot be tried here
void clockTold(const char* name);
// "Auto" goes straight to the row that this card can do, from the time it was seen to need: step by step it took a minute of stutter. About a third of that time hangs on corners, the rest on pixels
double gCard = 0;      // milliseconds the card needs for both eyes at the present step, as last measured and reckoned on from there; 0: not known
double cost(int k) { const double w = LADDER[k].wide / 1216.; return (.35 + .65 * w * w) * (1 - .07 * LADDER[k].ease); }
void step(int k) { gCard *= cost(k) / cost(gStep); gStep = k; panel::remember("vr step", float(k)); if (gDraws) settle(*gDraws); }      // kept: the next start begins there
void fits(double ms) {
    gCard = ms; if (gSize || !gDraws || !gSet || ms <= 0) return; const double room = 1000 / gSet->hz * .85; static bool first = true;
    int k = first ? 0 : gStep; first = false; while (k < 5 && ms * cost(k) / cost(gStep) > (k < gStep ? .85 : 1) * room) k++;      // the step of the last start may have been too low: only the first measurement goes up again
    if (k != gStep) { say("The card needs %.1f ms and there are %.1f: %d pixels wide, step %d instead of %d", ms, room, LADDER[k].wide, k, gStep); step(k); }
}
struct Clocks {
    struct Q { GLuint id = 0; const char* name = nullptr; }; std::vector<Q> q; size_t used = 0; int left = 0, rest = 0, taken = 0; bool open = false, can = true; double next = 0;
    void told(const char* name) {
        if (open) { glEndQuery(GL_TIME_ELAPSED); open = false; q[used - 1].name = name ? name : "between"; } if (left <= 0) return; if (used == q.size()) { q.push_back({}); glGenQueries(1, &q.back().id); } q[used].name = nullptr; glBeginQuery(GL_TIME_ELAPSED, q[used++].id); open = true;
    }
    void picture(double now) {      // after every picture of both eyes
        if (!can) return; if (open) { glEndQuery(GL_TIME_ELAPSED); open = false; q[used - 1].name = "between"; }
        if (left > 0) { taken++; if (--left == 0) rest = 6, gPassTold = nullptr; return; }
        if (rest > 0) { if (--rest) return; std::vector<std::pair<std::string, double>> t; double all = 0; for (size_t k = 0; k < used; k++) { GLuint64 ns = 0; glGetQueryObjectui64v(q[k].id, GL_QUERY_RESULT, &ns); const double ms = double(ns) * 1e-6 / std::max(1, taken); size_t j = 0; while (j < t.size() && t[j].first != q[k].name) j++; if (j == t.size()) t.push_back({q[k].name, 0}); t[j].second += ms; all += ms; } std::string l; for (auto& e : t) if (e.second >= .05) { char b[60]; snprintf(b, sizeof b, " %s %.1f", e.first.c_str(), e.second); l += b; } say("The card needs %.1f ms for both eyes:%s", all, l.c_str()); for (auto& e : t) if (e.first == "between" || e.first == "before" || e.first == "lists") all -= e.second; /* there it waits for the processor */ used = 0; taken = 0; next = now + 27; fits(all); return; }
        if (next <= 0) next = now + 8;      // not while programs and textures are still coming
        if (now > next && !getenv("PASSTIME")) { glWell("walking"); GLint bits = 0; glGetQueryiv(GL_TIME_ELAPSED, GL_QUERY_COUNTER_BITS, &bits); while (glGetError()) {} if (!bits) { can = false; return; } left = 8; gPassTold = clockTold; }
    }
} gClocks;
void clockTold(const char* name) { gClocks.told(name); }
// Late although the card has time to spare: then the processor is what holds the pictures up, and fewer pixels would only make them worse
bool cardWaits() { static bool told = false; if (gCard <= 0 || gCard > 700 / gSet->hz) return false; const double now = glfwGetTime(); if (now > gClocks.next - 17) gClocks.next = now; /* that was ten seconds ago, perhaps in another place: measured again */ if (!told) told = true, say("Pictures come late, but the card needs only %.1f ms: it waits for the processor, and the sharpness stays", gCard); return true; }
// What the lenses hide need not be drawn. Anything that looks odd is not believed
void edges(Renderer& r) {
    if (!gSet->anew) return; gSet->anew = false; for (int k = 0; k < 2; k++) { auto& m = r.pair.mask[k]; m.clear(); gSet->hidden(k, m); double area = 0; bool middle = false; const Fov& f = gFov[k]; auto in = [](float v, float a, float b) { return std::clamp(v, a, b); }; for (size_t q = 0; q + 2 < m.size(); q += 3) { vec2 p[3]; for (int j = 0; j < 3; j++) p[j] = {in(m[q + size_t(j)].x, f.l, f.r), in(m[q + size_t(j)].y, f.d, f.u)}; area += std::fabs((p[1].x - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (p[1].y - p[0].y)) / 2; int s = 0; for (int j = 0; j < 3; j++) { const vec2 a = m[q + size_t(j)], b = m[q + size_t((j + 1) % 3)]; s += a.x * b.y - a.y * b.x > 0 ? 1 : -1; } middle |= s == 3 || s == -3; } const double part = area / ((f.r - f.l) * (f.u - f.d)); if (middle || part > .4) { say("What the lenses hide is not clear (%.0f %%): all is drawn", part * 100); m.clear(); } else if (k == 0) say("The lenses hide %.0f %% of each picture: left out", part * 100); }
}
bool ready(std::string& why) {
    std::set_new_handler([] { std::set_new_handler(nullptr); say("Out of memory while: %s", load::words()); memory("Then"); }); gMarkTold = memory;
    say("Morningside %s", VERSION); if (!getenv("VRFAKE")) if (FILE* f = fopen("vr-errors.txt", "w")) { fclose(f); if (freopen("vr-errors.txt", "w", stderr)) setvbuf(stderr, nullptr, _IONBF, 0), say("What the renderer complains of is in vr-errors.txt"); }      // the window of the console closes with the program
    watch(); if (getenv("VRFAKE")) return true;
#ifdef WITH_OPENXR
    uint32_t n = 0; xrEnumerateInstanceExtensionProperties(nullptr, 0, &n, nullptr); std::vector<XrExtensionProperties> x(n, made<XrExtensionProperties>(XR_TYPE_EXTENSION_PROPERTIES)); if (XR_FAILED(xrEnumerateInstanceExtensionProperties(nullptr, n, &n, x.data()))) { why = "No VR software was found.\nInstall Meta Quest Link, open its Settings, General, and press \"Set Meta Quest Link as active\" beside OpenXR Runtime."; return false; }
    if (std::none_of(x.begin(), x.end(), [](const XrExtensionProperties& p) { return !strcmp(p.extensionName, XR_KHR_OPENGL_ENABLE_EXTENSION_NAME); })) { why = "The VR software on this PC does not work with OpenGL."; return false; }
    auto i = made<XrInstanceCreateInfo>(XR_TYPE_INSTANCE_CREATE_INFO); strcpy(i.applicationInfo.applicationName, "Morningside"); strcpy(i.applicationInfo.engineName, "Morningside"); i.applicationInfo.applicationVersion = 1; i.applicationInfo.apiVersion = XR_API_VERSION_1_0; gMasks = std::any_of(x.begin(), x.end(), [](const XrExtensionProperties& p) { return !strcmp(p.extensionName, XR_KHR_VISIBILITY_MASK_EXTENSION_NAME); }); const char* ext[] = {XR_KHR_OPENGL_ENABLE_EXTENSION_NAME, XR_KHR_VISIBILITY_MASK_EXTENSION_NAME}; i.enabledExtensionCount = gMasks ? 2 : 1; i.enabledExtensionNames = ext;
    if (!ok(xrCreateInstance(&i, &gInst), "Starting the VR software")) { why = "The VR software did not start.\nStart Quest Link in the headset, then start this program again."; return false; } auto p = made<XrInstanceProperties>(XR_TYPE_INSTANCE_PROPERTIES); if (XR_SUCCEEDED(xrGetInstanceProperties(gInst, &p))) say("VR software: %s %u.%u.%u", p.runtimeName, unsigned(XR_VERSION_MAJOR(p.runtimeVersion)), unsigned(XR_VERSION_MINOR(p.runtimeVersion)), unsigned(XR_VERSION_PATCH(p.runtimeVersion)));
    auto g = made<XrSystemGetInfo>(XR_TYPE_SYSTEM_GET_INFO); g.formFactor = XR_FORM_FACTOR_HEAD_MOUNTED_DISPLAY; if (!ok(xrGetSystem(gInst, &g, &gSys), "Looking for the headset")) { why = "No headset was found.\nPut it on, start Quest Link in it, then start this program again."; return false; } auto s = made<XrSystemProperties>(XR_TYPE_SYSTEM_PROPERTIES); if (XR_SUCCEEDED(xrGetSystemProperties(gInst, gSys, &s))) say("Headset: %s", s.systemName); return true;
#else
    why = "This program was built without VR."; return false;
#endif
}
// The picture of the loading hangs in the dark before the player; it comes along when somebody puts the headset on or walks off
void hang() { const float a = heading(gHead); gSheetAt.p = gHead.p + vec3{-std::sin(a), 0, -std::cos(a)} * 1.7f + vec3{0, -.06f, 0}; gSheetAt.y = std::sin(a / 2); gSheetAt.w = std::cos(a / 2); gSheetAt.x = gSheetAt.z = 0; }
void loading(const std::function<void(unsigned, int, int)>& paint) {
    if (gSet && gSet->over) load::aside = "The headset has gone. This program closes when it has loaded."; if (!gSet || gSet->over) return; doing(load::words()); const bool w = gSet->wait(gLook); load::aside = gSet->asleep() ? "The headset has gone to sleep. Put it on, or cover the sensor between its lenses." : ""; if (!w) return; gSeen = gSet->views(gEye, gFov); if (gSeen) { gHead = gEye[0]; gHead.p = (gEye[0].p + gEye[1].p) * .5f; }
    static bool worn = false; static vec3 from{0, -99, 0}; static int away = 0; const bool f = gSet->focused(); float turned = heading(gHead) - 2 * std::atan2(gSheetAt.y, gSheetAt.w); turned = std::fabs(std::remainder(turned, 2 * PI)); away = turned > 1.2f || length(gHead.p - from) > .5f ? away + 1 : 0;
    if (gSeen && ((f && !worn) || away > 25 || from.y < -50)) { hang(); from = gHead.p; away = 0; } worn = f;
    GLuint s = 0; if (gLook && gSeen && (s = gSet->sheet())) paint(s, SW, SH); gSet->end(false, s != 0, gSheetAt, 2.3f, 2.3f * SH / SW);
}
bool start(GLFWwindow* w, std::string& why) {
    gWin = w; if (const char* f = getenv("VRFAKE")) gSet.reset(new Fake(f)); else {
#ifdef WITH_OPENXR
        std::unique_ptr<Real> r(new Real); if (!r->open(why)) return false; gSet = std::move(r);
#else
        why = "This program was built without VR."; return false;
#endif
    } gCentred = false; gLoads = true; load::also = loading; return true;
}
void walk() { gLoads = false; load::also = nullptr; gShown = false; glfwSwapInterval(0); memory("Loaded"); if (const std::string s = load::slow(); !s.empty()) say("What took longest, in seconds: %s", s.c_str()); gMarkTold = nullptr; }
bool on() { return gSet && !gLoads; } bool focused() { return gSet && gSet->focused(); } bool over() { return gSet && gSet->over; } void centre() { gAsk = true; }
std::string ended() { return gWhy; }
void stop() {
    gPassTold = nullptr;
    gSet.reset();
#ifdef WITH_OPENXR
    if (gInst) xrDestroyInstance(gInst); gInst = XR_NULL_HANDLE;
#endif
}
void eyeSize(int& w, int& h) { sizeIn(gSet->W, gSet->H, w, h); }
float wide() { int w = 1, h = 1; eyeSize(w, h); float t = 0; for (const Fov& f : gFov) t = std::max({t, f.u, -f.d, std::max(-f.l, f.r) * float(h) / float(std::max(1, w))}); return t < .3f ? 106.f : 2 * std::atan(t) * 180 / PI; } void sheetSize(int& w, int& h) { w = SW; h = SH; }
bool begin(float& yaw, float& pitch) {
    doing("waiting for the headset"); if (!gSet->wait(gLook)) {
        static double drawn = 0; static bool told = false; const bool z = gSet->asleep(); if (z && !told) say("Loaded, and the headset sleeps: waiting until somebody puts it on"); told = z; if (z && nowSeconds() - drawn > .5) { drawn = nowSeconds(); load::message("The campus is ready. Put the headset on."); } return false; }
    doing("controllers and head"); static bool first = true; if (first) { first = false; gBody = yaw; } else gBody += yaw - gGiven;
    gSeen = gSet->views(gEye, gFov); if (gSeen) { gHead = gEye[0]; gHead.p = (gEye[0].p + gEye[1].p) * .5f; }
    static double last = 0; const double now = glfwGetTime(), dt = gSet->passed > 0 ? gSet->passed : std::clamp(now - last, 0., .1); last = now;
    // Centred when the headset is really being worn, not when the program starts; again after the player has done so in the headset's menu, by hand, or has sat down somewhere else
    static double seenAt = 0 /* the headset's own menu closes again: that is no new seat */; static bool had = false; const bool f = gSet->focused(), wasFocused = had || now - seenAt < 20 /* a picture that took long is no new seat either: only a headset that was put down */; had = f; if (gSet->moved()) gAsk = true; if (gSeen && f && (!gCentred || gAsk || !wasFocused)) { takeCentre(); say("View centred"); } if (f) seenAt = now;
    if (gSeen && gCentred) { gFar = length(gHead.p - gMidAt) > .5f ? gFar + dt : 0; if (gFar > 2) { const float was = heading(gHead) - gMid; takeCentre(); gBody += was; /* one has only stood up or moved aside: what one looks at stays where it is */ say("View centred: the head was somewhere else"); } }
    GLFWgamepadstate g; const bool pad = padState(g); static bool turned = false, wasY = false; const float x = pad ? g.axes[GLFW_GAMEPAD_AXIS_RIGHT_X] : 0; if (!panel::open()) { if (gTurn == 2) { if (std::fabs(x) > .2f) turnLeft(-(x - .2f * (x > 0 ? 1 : -1)) * float(dt) * 1.9f); } else if (std::fabs(x) > .6f) { if (!turned) turnLeft((x > 0 ? -1 : 1) * (gTurn ? 45 : 30) * PI / 180); turned = true; } else if (std::fabs(x) < .35f) turned = false; }
    const bool y = (pad && (g.buttons[GLFW_GAMEPAD_BUTTON_Y] || g.buttons[GLFW_GAMEPAD_BUTTON_RIGHT_THUMB])) || glfwGetKey(gWin, GLFW_KEY_C) == GLFW_PRESS || glfwGetKey(gWin, GLFW_KEY_HOME) == GLFW_PRESS; if (y && !wasY) gAsk = true; wasY = y;
    if (gSeen) { gHeadYaw = heading(gHead) - gMid; pitch = std::asin(clampf(turn(gHead, {0, 0, -1}).y, -1, 1)); } yaw = gGiven = gBody + gHeadYaw; return true;
}
float passed() { return float(gSet->passed); }
bool eyes(vec3 at, EyeView e[2], Camera& head, GLuint out[2]) {
    if (!gLook || !gSeen) return false; if (gDraws) edges(*gDraws); for (int k = 0; k < 2; k++) { const Pose& q = gEye[k]; e[k] = {at + toWorld(q.p - gMidAt), toWorld(turn(q, {0, 0, -1})), toWorld(turn(q, {0, 1, 0})), gFov[k].l, gFov[k].r, gFov[k].u, gFov[k].d}; out[k] = gSet->eye(k); if (!out[k]) return gSeen = false; /* nothing is shown then, rather than half of it */ }
    const vec3 f = toWorld(turn(gHead, {0, 0, -1})), u = toWorld(turn(gHead, {0, 1, 0})); head = Camera{}; head.p = at + toWorld(gHead.p - gMidAt); head.yaw = gGiven; head.pitch = std::asin(clampf(f.z, -1, 1)); const vec3 side{std::sin(gGiven), -std::cos(gGiven), 0}; head.roll = std::atan2(dot(u, side), dot(u, cross(side, f))); return true;
}
GLuint sheet() { const GLuint f = gSet->sheet(); if (!f) return 0; glBindFramebuffer(GL_FRAMEBUFFER, f); glViewport(0, 0, SW, SH); const float no[4] = {0, 0, 0, 0}; glClearBufferfv(GL_COLOR, 0, no); return f; }
// Where the time of a picture went: marks at the headset's go (0), before the drawing (1) and after it (2); of the longest one in ten seconds the log tells the parts
static double gMark[3]; static float gPieces = 0, gCorners = 0; static int gOrders = 0, gAsked = 0 /* of them what the driver was asked for one by one: still world and things */;      // corners: million triangles sent for both eyes; orders: calls that drew them
 void mark(int k, float pieces) { static const char* const W[3] = {"moving the world", "drawing", "handing the picture over"}; doing(W[k]); gMark[k] = glfwGetTime(); static unsigned long t = 0, d = 0, c = 0; if (k == 1) t = (unsigned long)gMeter.tris, d = (unsigned long)gMeter.draws, c = (unsigned long)gMeter.calls; if (k == 2) gPieces = pieces, gCorners = float((unsigned long)gMeter.tris - t) * 1e-6f, gOrders = int((unsigned long)gMeter.draws - d), gAsked = int((unsigned long)gMeter.calls - c); }
static double gSwap = 0, gSwapMost = 0;      // seconds: showing the window of the PC, since the last picture and at most
void window() { doing("showing the window of the PC"); const double t = glfwGetTime(); glfwSwapBuffers(gWin); gSwap = glfwGetTime() - t; gSwapMost = std::max(gSwapMost, gSwap); }
struct Longest { double swap = 0, all = 0, wait = 0, world = 0, draw = 0, hand = 0; float pieces = 0; }; static Longest gLong;
void end(bool shown) {
    if (shown && !gShown) hang(); gShown = shown;      // 1.7 m before the eyes, upright, and there it stays
    if (gLook && gSeen) gClocks.picture(glfwGetTime()); gSet->end(gLook && gSeen, shown, gSheetAt, 2.3f, 2.3f * SH / SW); static double last = 0, sum = 0; static int n = 0, slow = 0; const double now = glfwGetTime(), was = last > 0 ? last : now; if (static int k = 0; gMark[2] >= gMark[1] && gMark[1] >= gMark[0] && k < 3 && k++ < 3) say("Picture %d: %.2f million triangles in %d pieces, %d calls; %.0f ms moving, %.0f drawing, %.0f handing over", k, double(gCorners), gOrders, gAsked, (gMark[1] - gMark[0]) * 1000, (gMark[2] - gMark[1]) * 1000, (now - gMark[2]) * 1000); if (last > 0 && now - last > gLong.all && gMark[0] >= last) { const bool d = gMark[2] >= gMark[1] && gMark[1] >= gMark[0]; gLong = {gSwap, now - last, gMark[0] - last - gSwap, d ? gMark[1] - gMark[0] : 0, d ? gMark[2] - gMark[1] : 0, now - (d ? gMark[2] : gMark[0]), d ? gPieces : 0}; } if (last > 0) { sum += now - last; n++; slow += now - last > 1.5 / gSet->hz; } last = now; gSwap = 0;
    static double from = 0, until = 0; static int all = 0, missed = 0; if (!gSet->focused() || panel::open() || from <= 0) { from = now + 6; all = missed = 0; } else if (now > from) {      // the first seconds after the start or a menu say nothing: programs and textures are still coming
        if (!all) until = now + 5; all++; missed += now - was > 1.5 / gSet->hz; if (now > until) { if (gSize == 0 && gDraws && all > (gLog ? 20 : 3) && missed * 10 > all * 3 && gStep < 5 && !cardWaits()) { step(gStep + 1); say("Too slow (%d of %d late): %d pixels wide, step %d", missed, all, LADDER[gStep].wide, gStep); from = now + 3; } all = missed = 0; } }
    if (n && sum > 10 && gSwapMost > .002) say("Showing the window of the PC took up to %.0f ms", gSwapMost * 1000);
    if (n && sum > 10) { gSwapMost = 0; int w, h; eyeSize(w, h); say("%.1f pictures a second of %.0f, %d of %d late, %d x %d for each eye, quality %s, step %d; %.2f million triangles in %d pieces, %d calls", n / sum, gSet->hz, slow, n, w, h, gFine == 0 ? "low" : gFine == 1 ? "medium" : "high", gStep, double(gCorners), gOrders, gAsked); if (gLong.all > 1.5 / gSet->hz) say("The longest took %.0f ms: %.0f showing the window of the PC, %.0f waiting for the headset, %.0f moving, %.0f drawing (%.1f of them new scenery), %.0f handing over", gLong.all * 1000, gLong.swap * 1000, gLong.wait * 1000, gLong.world * 1000, gLong.draw * 1000, double(gLong.pieces), gLong.hand * 1000); gLong = {}; static int told = 0; if (told++ % 3 == 0) memory("Walking"); sum = 0; n = slow = 0; } if (n) gMs = float(sum / n * 1000);
}
void touch(GLFWgamepadstate& g) { if (!gSet) return; GLFWgamepadstate q{}; q.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = q.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = -1; gSet->touch(q); bool used = false; for (int k = 0; k <= GLFW_GAMEPAD_BUTTON_LAST; k++) { used |= q.buttons[k] != 0; g.buttons[k] |= q.buttons[k]; } for (int k = 0; k < 6; k++) { const bool pull = k > 3; used |= pull ? q.axes[k] > 0 : std::fabs(q.axes[k]) > .4f; if (pull ? q.axes[k] > g.axes[k] : std::fabs(q.axes[k]) > std::fabs(g.axes[k])) g.axes[k] = q.axes[k]; } if (used) gHeld = {4, "Touch controllers"}; }
void settings(Renderer& r) {
    const int kept = std::clamp(int(panel::recall("vr step")), 0, 5); const auto anew = [&r] { gStep = 0; gCard = 0; gClocks.next = std::min(gClocks.next, glfwGetTime() + 4); settle(r); };      // another wish: measured again soon
    panel::button("VR", "Centre view", centre, "Y or C"); gDraws = &r; panel::choice("VR", "Sharpness", {"Auto", "960", "1216", "1440", "1664", "1832"}, [] { return gSize; }, [anew](int k) { gSize = std::clamp(k, 0, 5); anew(); }, "", 6);
    // Quality changes at once what is drawn and how far, never the programs: to make those anew takes a laptop a minute in the middle of a picture, and memory it does not have
    panel::choice("VR", "Quality", {"Low", "Medium", "High"}, [] { return gFine; }, [anew](int k) { gFine = std::clamp(k, 0, 2); anew(); say("Quality %s", gFine == 0 ? "low" : gFine == 1 ? "medium" : "high"); }, "", 3); if (kept) step(kept), say("Sharpness begins with step %d, as last time", kept);
    if (rim::now() == 0) rim::set(1); if (rim::can()) panel::choice("VR", "Detail at the edges", {"Full", "Less", "Least"}, [] { return rim::now(); }, [](int k) { rim::set(k); }, "", 3); say("Fewer sums at the edges of the picture: %s", rim::about().c_str());
    panel::choice("VR", "Turning", {"30 degrees", "45 degrees", "Smooth"}, [] { return gTurn; }, [](int k) { gTurn = k; }, "", 3);
    panel::note("VR", [] { char b[200]; int w = 0, h = 0; if (gSet) eyeSize(w, h); snprintf(b, sizeof b, "%.0f of %.0f pictures a second, %d dots wide for each eye", gMs > 0 ? 1000 / gMs : 0., gSet ? gSet->hz : 0., w); return std::string(b); });
    static const char* K[][6] = {{"W A S D", "Left stick", "Left stick", "Left stick", "Left stick", "Walk where you look"}, {"Mouse", "Right stick", "Right stick", "Right stick", "Right stick", "Turn"}, {"Shift", "ZR", "R2", "RT", "Right trigger", "Walk faster"}, {"Space", "A", "Cross", "A", "A", "Jump, choose in the menu"}, {"X", "B", "Circle", "B", "B", "Crouch, back in the menu"}, {"E", "X", "Square", "X", "X", "Use a door or a bench"}, {"C", "Y", "Triangle", "Y", "Y", "Centre the view"}, {"Esc", "+", "Options", "Menu", "Menu button", "Menu"}, {"M", "-", "Create", "View", "Press right stick", "Map"}};      // by gHeld.kind
    panel::note("VR", [] { return gHeld.kind ? "Buttons of: " + gHeld.name : std::string("No controller seen yet. The keys of the keyboard:"); }); for (auto& q : K) panel::hint("VR", [&q] { return std::string(q[gHeld.kind]); }, q[5]);
}
}
#endif
