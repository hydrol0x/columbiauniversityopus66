// What the birds do. See birds.h.
#include "birds.h"
#include "bvh.h"
#include <cstring>
namespace {
struct Gait { float drawn, down /* how far the head is carried back and down when at ease, of its length */, step /* length of a step */, hip /* height of the hip */, beat /* wing beats a second */, up, dn /* how far the wings go, radians */; };
const Gait& gait(int kind) { static const Gait g[BIRD_KINDS] = {
    {.035f, .030f, .28f, .3f, 12.f, 1.0f, .65f}, {.030f, .030f, .30f, .3f, 15.f, 1.15f, .8f}, {.022f, .028f, .30f, .3f, 7.f, 1.2f, .85f}, {.03f, .03f, .30f, .3f, 4.3f, .75f, .5f}, {.03f, .02f, .30f, .3f, 11.f, 1.1f, .8f}, {.03f, .02f, .30f, .3f, 5.5f, .85f, .55f}, {.03f, .02f, .30f, .3f, 8.f, 1.0f, .65f}, {.03f, .02f, .30f, .3f, 18.f, 1.15f, .8f}}; return g[size_t(kind)]; }
}
static void stand(int kind, BirdPose& p) { const float L = birdLength(kind); p.head = {-gait(kind).drawn * L, 0, -gait(kind).down * L}; }
// Both feet over the ground: each stands still for more than half of the time while the body goes over it, then swings ahead
static void stride(int kind, BirdPose& p, float phase, float len, float much) {
    const float L = birdLength(kind); for (int s = 0; s < 2; s++) { float t = phase + s * .5f; t -= std::floor(t); const float on = .60f; float x, z = 0, c = 0, q = 0; if (t < on) { x = .5f - t / on; const float e = std::min(1.f, std::max(0.f, (t / on - .72f) / .28f)); q = -.75f * e; } else { const float u = (t - on) / (1 - on), e = u * u * (3 - 2 * u); x = -.5f + e; z = std::sin(PI * u); c = std::sin(PI * std::min(1.f, u * 1.25f)); q = -.75f * (1 - u) * (1 - u) + .25f * std::sin(PI * u); }
        p.foot[s] = p.foot[s] + vec3{x * len * on, 0, z * .055f * L} * much; p.footPitch[s] = q * much; p.curl[s] = c * .9f * much; }
}
// A pigeon's head stands still in the world while the body walks up to it, then darts ahead: twice in a stride
static float bob(float phase, float len) { float t = phase * 2; t -= std::floor(t); const float hold = .62f; const float x = t < hold ? -t : -hold + (t - hold) * hold / (1 - hold); return (x + hold * .5f) * len * .5f; }
void birdShow(int kind, const char* pose, float t, BirdPose& p) {      // for pictures and tests
    const float L = birdLength(kind); const Gait& g = gait(kind); auto is = [&](const char* n) { return !strcmp(pose, n); }; if (is("model")) return; stand(kind, p); if (is("stand")) return;
    if (is("alert")) { p.head = {0, 0, .02f * L}; return; }
    if (is("look")) { p.headYaw = t ? t : .9f; return; }
    if (is("walk")) { stride(kind, p, t, g.step * L * 2 * .8f, 1); p.head.x += bob(t, g.step * L * 2 * .8f); p.bodyYaw = .04f * std::sin(t * 2 * PI); p.roll = .05f * std::sin(t * 2 * PI); return; }
    if (is("peck")) { const vec3 h = {.10f * L, 0, -.52f * L}; p.pitch = -.42f; p.sink = .03f * L; p.head = h; p.headPitch = -1.0f; p.tail = .1f; return; }
    if (is("glide") || is("up") || is("down") || is("mid")) { p.head = {.03f * L, 0, -.10f * L}; p.open = true; p.tuck = 1; p.lift = is("up") ? g.up : is("down") ? -g.dn : .12f; p.bend = is("up") ? .25f : 0; p.pitch = -.35f; p.fan = .12f; }
}
__attribute__((weak)) float birdVoice(int) { return 0; }      // the sound (sound_world.cpp) has the real one
const std::vector<BirdNow>& birdsNow() { static std::vector<BirdNow> v; return v; }
