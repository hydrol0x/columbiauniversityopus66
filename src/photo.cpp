// See photo.h.
#include "photo.h"
#include "shut.h"
#include "core.h"
#include "gesture.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include "render.h"
#include "stb_image_write.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
namespace photo {
namespace {
struct { bool out = false, back = false, want = false, was = false /* the camera stood behind before */, lent = false; float t = 0 /* since it was taken out or turned */, shut = 0, hint = 0; vec3 hand; bool held = false; int n = 0; std::string jpg, say; } S;
constexpr float RAISED = .72f;      // seconds until the arm is up and one looks at its screen
void giveBack(Player& me) { if (S.lent) me.set.third = S.was; S.lent = false; }
}
void ask(int what) {
    if (what == TOGGLE) { S.out = !S.out; S.t = 0; S.held = false; if (S.out) S.back = false, S.hint = 6; } else if (!S.out) return; else if (what == TURN) S.back = !S.back, S.t = 0, S.held = false; else if (S.t > RAISED) S.want = true;
}
void step(Player& me, bool able, float dt) {
    me.set.fixed = S.out && able; if (S.out && !able) S.out = false, S.want = false; S.t += dt; S.hint = std::max(0.f, S.hint - dt); if (!S.out) { giveBack(me); return; }
    if (S.back && S.t > RAISED) { if (!S.lent) S.was = me.set.third, S.lent = true; me.set.third = true; /* else one's own head is not there */ } else if (!S.back) giveBack(me);
}
bool ready() { return S.out && S.t >= RAISED; } bool out() { return S.out; } bool turned() { return S.out && S.back; } int state() { return S.out ? S.back ? 2 : 1 : 0; }
uint8_t pose() { return !S.out ? uint8_t(gesture::NONE) : S.back ? uint8_t(gesture::SELFIE) : uint8_t(gesture::PHOTO); }
bool sees(Camera& c, const Player& me, const PersonDraw* body, float shape, float dt) {
    if (!S.out || S.t < RAISED) return false; const float yaw = me.s.heading; const vec3 feet = me.s.feet, head = feet + vec3{0, 0, me.s.eye};
    if (!S.back) { const vec3 f = c.dir(); vec3 p = head + f * .34f - vec3{0, 0, .03f}; const vec3 e = p - head; const float l = length(e), g = me.open(head, e * (1 / l), l + .06f); if (g < l + .06f) p = head + e * (std::max(0.f, g - .06f) / l); c.p = p; c.fov = shape < 1 ? 68.f : 52.f; c.roll = 0;
        shut::round(*me.w, feet, head); for (int k = 0; k < 16 && me.cuts(c); k++) c.p = head + (c.p - head) * .9f; return true; }      // whoever looks along a wall or a shut door: the edge of the picture is not to stand in it
    // it hangs on the hand, and the hand on the arm: whoever breathes or walks shakes it, only a little less
    vec3 to{std::cos(yaw) * .56f + std::sin(yaw) * .12f, std::sin(yaw) * .56f - std::cos(yaw) * .12f, .06f}; if (body) { const vec3 h = gesture::hand(*body, 1) - body->at; const vec3 q{h.x, h.y, h.z + feet.z - head.z + .075f}; /* its eye is at the upper edge, clear of the fingers */ if (length(q - to) < .45f) to = q; }
    S.hand = S.held ? mix(S.hand, to, 1 - std::exp(-dt * 11)) : to; S.held = true; vec3 e = S.hand - normalize(S.hand) * .06f; const float l = length(e), g = me.open(head, e * (1 / l), l + .08f); if (g < l + .08f) e = e * (std::max(.12f, g - .08f) / l);
    const vec3 at = head + e, left{-std::sin(yaw), std::cos(yaw), 0}, aim = head + left * (.20f * smoothstep(.7f, 1.3f, shape)) - vec3{0, 0, .09f} - at; const float tilt = clampf(c.pitch, -.6f, .6f) * .5f; c.p = at; c.yaw = std::atan2(aim.y, aim.x); c.pitch = std::atan2(aim.z, std::hypot(aim.x, aim.y)) + tilt; c.roll = 0; c.fov = shape < 1 ? 92.f : 72.f; return true;
}
Walker eyes(const Walker& w) { if (!S.out || !S.back || !S.held || w.sit > .5f) return w; Walker q = w; q.view = std::atan2(S.hand.y, S.hand.x); q.pitch = std::atan2(S.hand.z, std::hypot(S.hand.x, S.hand.y)); return q; }
void take(int W, int H, unsigned fb) {
    if (!S.want) return; S.want = false; if (!S.out) return; std::vector<uint8_t> px(size_t(W) * H * 4), o(size_t(W) * H * 3); glBindFramebuffer(GL_READ_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, px.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int k = 0; k < 3; k++) o[(size_t(y) * W + x) * 3 + k] = px[(size_t(H - 1 - y) * W + x) * 4 + k];
    S.jpg.clear(); stbi_flip_vertically_on_write(0); stbi_write_jpg_to_func([](void* to, void* d, int n) { ((std::string*)to)->append((const char*)d, size_t(n)); }, &S.jpg, W, H, 3, o.data(), 93); S.shut = .14f; S.hint = 0;
    char f[80]; const std::time_t t = std::time(nullptr); std::strftime(f, sizeof f, "campus-%Y%m%d-%H%M%S.jpg", std::localtime(&t));      // nothing about who or where, neither here nor in the file
#ifdef __EMSCRIPTEN__
    EM_ASM({ const u = URL.createObjectURL(new Blob([HEAPU8.slice($1 >>> 0, ($1 >>> 0) + $2)], ({type: 'image/jpeg'}))); const l = document.createElement('a'); l.href = u; l.download = UTF8ToString($0); l.click(); setTimeout(function() { URL.revokeObjectURL(u); }, 60000); }, f, S.jpg.data(), int(S.jpg.size())); S.n++; S.say = "Photo saved to your downloads";
#else
    const auto keep = [&](const std::string& to) { FILE* h = fopen(to.c_str(), "wb"); if (!h) return false; const bool all = fwrite(S.jpg.data(), 1, S.jpg.size(), h) == S.jpg.size(), shut = !fclose(h); if (!all || !shut) std::remove(to.c_str()); return all && shut; };
    const char *d = getenv("PHOTOS"), *home = getenv("HOME"); if (d) { if (keep(std::string(d) + "/" + f)) S.n++; else S.say = "The photo could not be saved"; }
    else if (keep(f)) S.n++, S.say = std::string("Photo saved: ") + f; else if (home && *home && keep(std::string(home) + "/" + f)) S.n++, S.say = std::string("Photo saved in your home folder: ") + f; else S.say = "The photo could not be saved";      // a program started from an installed place may not write beside itself
#endif
}
float dark(float dt) { S.shut = std::max(0.f, S.shut - dt); return clampf(S.shut / .05f, 0, 1); }
float hint() { return S.out ? std::min(1.f, S.hint) : 0; }
std::string news() { std::string s; s.swap(S.say); return s; }
bool line(const std::string& l) { if (l.rfind("photo ", 0)) return false; ask(l == "photo turn" ? TURN : l == "photo shoot" ? SHOOT : TOGGLE); return true; }
int taken() { return S.n; } const std::string& last() { return S.jpg; }
}
#ifdef __EMSCRIPTEN__
extern "C" { EMSCRIPTEN_KEEPALIVE void on_photo(int what) { if (what >= 0 && what <= 2) photo::ask(what); } EMSCRIPTEN_KEEPALIVE int photo_state() { return photo::state(); } }
#endif
