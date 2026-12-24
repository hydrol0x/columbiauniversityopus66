// Any day, any hour, any weather. A Moment (moment.h) is turned into the numbers the renderer lights with (Renderer::look, a Preset made on the spot) and into a sky drawn by shaders/air.frag and shaders/clouds.frag.
// Units: kilonits and kilolux while the sun is up. Towards the night everything that shines, sun, sky, lamps, rooms, is multiplied by one common gain, so that numbers stay near one; the eye adapts by the same amount in lum.frag.
// While the clock moves the sky is drawn small every frame; once it stands, a panorama four times as wide is filled in over a second, one pixel in sixteen each frame, and then nothing is drawn any more.
#include <sstream>
#include <vector>
#include "render.h"
#include <tuple>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
static float lum(vec3 c) { return c.x * .2126f + c.y * .7152f + c.z * .0722f; }
static const vec3 E0{134, 127, 121};      // sunlight above the air, klux, as the engine's camera sees it
static const char* kWx[W_COUNT] = {"clear", "veil", "fair", "broken", "overcast", "wet", "mist", "fog", "rain", "pour", "storm", "flurry", "snow", "white"};
const char* weatherName(int w) { static const char* n[W_COUNT] = {"clear", "high veils", "fair clouds", "broken clouds", "overcast", "after rain", "drizzle and mist", "fog", "light rain", "heavy rain", "thunderstorm", "light snow", "heavy snow", "fair after snow"}; return n[std::max(0, std::min(W_COUNT - 1, w))]; }
int weatherId(const char* s) { for (int k = 0; k < W_COUNT; k++) if (!strcmp(s, kWx[k])) return k; return -1; }
static const int kDays[13] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365};
std::string momentName(const Moment& m) {
    static const char* M[12] = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"}; int d = std::max(1, std::min(365, int(m.day))), k = 0; while (d > kDays[k + 1]) k++; int t = int(m.hour * 60 + .5f) % 1440;
    char b[96]; snprintf(b, sizeof b, "%d %s, %d:%02d %s, %s", d - kDays[k], M[k], (t / 60 + 11) % 12 + 1, t % 60, t < 720 ? "am" : "pm", weatherName(m.weather)); return b;
}
bool parseMoment(const char* s, Moment& m) {
    int md, hm; char w[16] = "clear"; if (sscanf(s, "at:%4d-%4d:%15s", &md, &hm, w) < 2) return false; int mo = md / 100, d = md % 100, id = weatherId(w); if (mo < 1 || mo > 12 || d < 1 || d > 31 || hm < 0 || hm > 2400 || id < 0) { fprintf(stderr, "%s: a moment is written at:MMDD-HHMM:weather, with clear, veil, fair, broken, overcast, wet, mist, fog, rain, pour, storm, flurry, snow or white\n", s); return false; }
    m.day = float(kDays[mo - 1] + d); m.hour = hm / 100 + (hm % 100) / 60.f; m.weather = id; return true;
}
// ---- the weather in numbers -------------------------------------------------------
enum { LOW = 0, MID = 10, VEIL = 20, HAZE = 26, WETN = 27, FOG = 28, CITY = 29, HOLE = 30, SOFT = 31 /* torn edges that let the sky through, and bodies that shade themselves: small clouds of fair weather */, AIRS = 32 };
//                         low clouds: foot thick  extinct cover cell heaps ragged uneven dir stretch | middle clouds                               | veil: height amount threshold dir length breadth | haze wet fog city light, how much the sun's own place is kept clear
static const float kAir[W_COUNT][AIRS] = {
    /* clear    */ {1400, 420, .010f, .305f, 1000, .30f, .85f, .45f, .5f, 1.5f,    4200, 380, .012f, 0, 900, .35f, .60f, .7f, .8f, 1.5f,    9000, .05f, .56f, .6f, 9000, 2600,     .16f, 0, .00020f, 1, .45f, 1},
    /* veil     */ {1700, 380, .040f, .18f, 2100, 1, .50f, .4f, .5f, 1.f,    4600, 420, .011f, .47f, 820, .30f, .70f, .9f, .9f, 1.7f,    8600, 1.0f, .30f, .5f, 9500, 2300,     .16f, 0, .00018f, 1.2f, .06f},
    /* fair     */ {1400, 420, .010f, .345f, 1100, .30f, .85f, .45f, .5f, 1.5f,     4400, 380, 0, 0, 900, .35f, .60f, .8f, .9f, 1.5f,    9200, .09f, .42f, .7f, 8000, 3000,     .20f, 0, .00019f, 1.2f, .40f, 1},
    /* broken   */ {1250, 620, .032f, .53f, 2300, .45f, .62f, .45f, .5f, 1.35f, 3600, 500, .012f, .50f, 1100, .25f, .60f, .6f, .9f, 1.4f, 9000, .50f, .35f, .7f, 9000, 2300,     .20f, 0, .00018f, 2, .06f},
    /* overcast */ {1100, 560, .040f, .92f, 2300, .10f, .55f, .30f, .5f, 1.5f, 3600, 500, .020f, .80f, 1500, .0f, .50f, .3f, .9f, 1.3f,  9000, 0, .35f, .7f, 9000, 2300,        .30f, 0, .00022f, 3, 0},
    /* wet      */ {950, 620, .034f, .74f, 2000, .30f, .66f, .40f, .6f, 1.4f, 3400, 500, .016f, .62f, 1300, .10f, .55f, .5f, .9f, 1.4f,  9000, .4f, .30f, .7f, 9000, 2300,      .26f, 1, .00026f, 3, 0},
    /* mist     */ {240, 380, .040f, .97f, 1900, .05f, .50f, .14f, .5f, 1.3f,  3400, 500, .016f, .70f, 1300, .10f, .55f, .3f, .9f, 1.4f,  9000, 0, .30f, .7f, 9000, 2300,        .30f, .55f, .0042f, 3, 0},
    /* fog      */ {70, 260, .040f, 1.05f, 1500, .0f, .35f, .06f, .5f, 1.2f,    3400, 500, .010f, .30f, 1300, .10f, .55f, .3f, .9f, 1.4f,  9000, 0, .30f, .7f, 9000, 2300,        .30f, .30f, .0230f, 3, 0},
    /* rain     */ {620, 800, .040f, .95f, 2100, .12f, .60f, .22f, .6f, 1.4f,   3400, 700, .020f, .90f, 1300, .0f, .55f, .3f, .9f, 1.4f,   9000, 0, .30f, .7f, 9000, 2300,        .30f, 1, .0013f, 3, 0},
    /* pour     */ {430, 1500, .042f, 1.0f, 2300, .10f, .62f, .22f, .6f, 1.4f,  3400, 900, .020f, .95f, 1300, .0f, .55f, .3f, .9f, 1.4f,   9000, 0, .30f, .7f, 9000, 2300,        .30f, 1, .0028f, 3, 0},
    /* storm    */ {520, 2600, .044f, 1.0f, 3000, .22f, .75f, .42f, .9f, 1.7f,  4200, 1500, .025f, 1.0f, 1700, .10f, .55f, .3f, .9f, 1.4f, 9000, 0, .30f, .7f, 9000, 2300,        .30f, 1, .0023f, 3, 0},
    /* flurry   */ {700, 500, .036f, .92f, 2300, .10f, .55f, .28f, .5f, 1.5f,   3600, 500, .018f, .75f, 1500, .0f, .50f, .3f, .9f, 1.3f,   9000, 0, .35f, .7f, 9000, 2300,        .30f, 0, .0020f, 3, 0},
    /* snow     */ {420, 900, .036f, 1.0f, 2300, .04f, .50f, .16f, .5f, 1.4f,   3600, 700, .018f, .90f, 1500, .0f, .50f, .3f, .9f, 1.3f,   9000, 0, .35f, .7f, 9000, 2300,        .30f, 0, .0060f, 3, 0},
    /* white    */ {1400, 420, .010f, .330f, 1100, .30f, .85f, .45f, .5f, 1.5f,  4400, 420, .010f, .30f, 1000, .30f, .65f, .8f, .9f, 1.6f,  9000, .60f, .34f, .7f, 9000, 2600,    .18f, 0, .00020f, 1.6f, .30f, 1},
};
// ---- light by the height of the sun -------------------------------------------------
static float curve(const float (*T)[2], int n, float x) { if (x <= T[0][0]) return T[0][1]; for (int k = 1; k < n; k++) if (x < T[k][0]) return mixf(T[k - 1][1], T[k][1], (x - T[k - 1][0]) / (T[k][0] - T[k - 1][0])); return T[n - 1][1]; }
static float dayLux(float el) { static const float T[][2] = {{-18, -3.f}, {-12, -2.f}, {-9, -.9f}, {-6, .53f}, {-4, 1.47f}, {-2, 2.2f}, {-1, 2.47f}, {0, 2.75f}, {2, 3.3f}, {5, 3.75f}, {10, 4.1f}, {20, 4.55f}, {40, 4.9f}, {90, 5.1f}}; return std::pow(10.f, curve(T, 14, el)); }      // light of a clear day on level ground, from almanacs of twilight
static float sunDown(float el) { return 1 - smoothstep(.5f, 3, el); }      // 0 while the sun stands higher than three degrees
static vec3 sunThrough(float haze, float mu, float low) {      // the clear air of air.glsl, from the ground along one ray
    const float R0 = 6360, R1 = 6460, r = R0 + .05f; mu = std::max(mu, -.0045f); const float b = r * mu, d = -b + std::sqrt(std::max(0.f, b * b - r * r + R1 * R1)); vec3 od; const int N = 96;
    for (int k = 0; k < N; k++) { float t = (k + .5f) / N, s = t * t * d, ds = d * 2 * t / N, h = std::max(0.f, std::sqrt(r * r + s * s + 2 * r * s * mu) - R0), a = std::exp(-h / 8), m = std::exp(-h / 1.2f) * (.4f + 3.2f * haze) * 4.436e-3f, o = std::max(0.f, 1 - std::fabs(h - 25) / 15); od += (mix(vec3{5.802e-3f, 13.558e-3f, 33.1e-3f}, vec3{7.6e-3f, 14.6e-3f, 33.1e-3f}, low) * a + vec3{m, m, m} + mix(vec3{.650e-3f, 1.881e-3f, .085e-3f}, vec3{2.10e-3f, 1.58e-3f, .070e-3f}, low) * o) * ds; } return {std::exp(-od.x), std::exp(-od.y), std::exp(-od.z)};
}
static float roomsLit(float h) { static const float T[][2] = {{0, .20f}, {1.5f, .11f}, {4, .06f}, {6, .10f}, {7.5f, .22f}, {9, .24f}, {15, .24f}, {16.5f, .32f}, {18, .50f}, {20, .52f}, {22, .44f}, {23, .32f}, {24, .20f}}; return curve(T, 13, h); }      // share of the windows with a light on
// What the clouds beyond the edge of the drawn field leave of a sun that stands low: it shines in under them, or not at all.
float Daylight::through() const {
    const float s = std::max(.012f, sunAt(m).z); float od = .10f * wx.v[VEIL + 1] / std::max(.02f, s); for (int k : {LOW, MID}) od += std::min(60000.f, std::max(0.f, wx.v[k + 1] / s - 9000)) * smoothstep(.10f, .75f, wx.v[k + 3]) * 1.5f / wx.v[k + 4]; return std::exp(-od);
}
void Daylight::look(Renderer& R) {
    static std::string nm; nm = momentName(m); Preset& P = R.look; const vec3 S = sunAt(m); const float el = std::asin(S.z) * 180 / PI, lux = dayLux(el) * mixf(1, .30f, smoothstep(.6f, .95f, wx.v[LOW + 3])); P = kPresets[0]; P.id = "free"; P.name = nm.c_str(); P.base = P.moment = nullptr; P.tint = {1, 1, 1};
    const float x = 1.6f / (lux / 1000 / PI + .0022f); gain = std::sqrt(1 + x * x); const float haze = wx.v[HAZE]; P.az = std::atan2(S.y, S.x) * 180 / PI; P.el = el; P.haze = haze;
    const float up = smoothstep(-.9f, .15f, el); sunTop = E0 * sunThrough(haze, S.z, sunDown(el)) * (gain * up); P.sun = sunTop * (visible * through()); if (lum(P.sun) < .012f) P.sun = {0, 0, 0}; P.disc = P.sun.x > 0 ? 1.f : 0.f; disc = sunTop * 900; if (getenv("SUNOFF")) P.sun = {0, 0, 0};
    // lamps go on when the light has gone: some minutes after sunset, earlier under cloud
    warm = 1 - smoothstep(-1.1f, -.2f, el - 3.f * smoothstep(.55f, .95f, wx.v[LOW + 3])); P.lamps = 2.4e-4f * gain * warm; P.lit = roomsLit(m.hour); P.wet = weatherNow().wet; P.fog = wx.v[FOG] * (1 + .35f * smoothstep(140, 200, m.day) * (1 - smoothstep(230, 275, m.day))); P.interior = 1; P.cover = wx.v[LOW + 3];
    phone = std::max(1 - smoothstep(.78f, .90f, wx.v[LOW + 3]), 1 - smoothstep(-5, 1, el)); P.expo = mixf(-.45f, mixf(-.42f, -.585f - .22f * (1 - smoothstep(9, 16, el)), phone), smoothstep(-6, 6, el)) + 1.05f * (1 - smoothstep(-9, -1, el)); down = sunDown(el); night = 1 - smoothstep(-9, -3, el); closed = down * smoothstep(.3f, .6f, wx.v[LOW + 3]); P.expo += (1 - night) * down * mixf(.12f, mixf(.42f, .85f, smoothstep(-3, 0, el)), closed);
    { const vec3 c = R.sky.avgE + P.sun * (std::max(0.f, S.z) / PI) + vec3{1.f, .76f, .50f} * (P.lamps * 9); const float l = lum(c), k = mixf(mixf(.38f, .80f, smoothstep(0, 14, el)), mixf(.36f, .74f, smoothstep(6, 38, el)), phone) + .22f * smoothstep(.55f, .85f, wx.v[LOW + 3]) * (1 - smoothstep(-4, 1, el)); P.grade = {std::pow(l / c.x, k), std::pow(l / c.y, k), std::pow(l / c.z, k)}; P.grade = P.grade * mix(vec3{1, 1, 1}, vec3{.87f, 1, 1.22f}, smoothstep(.6f, .9f, wx.v[LOW + 3]) * (1 - .8f * down)); P.grade = P.grade * mix(vec3{1, 1, 1}, vec3{.965f, .985f, 1.075f}, closed * (1 - night)); }      // the camera gives way to the colour of the light, by day nearly all the way (pale stone in the sun comes out within two or three b* of neutral, in the summer film as in the photographs), in the evening less (at 8 degrees half of the sun's gold stays, as in the photographs of 5 October); under a closed deck it stays on the blue side, as in the film of the walk
    P.grade = P.grade * mix(vec3{1, 1, 1}, vec3{1.03f, .92f, .74f}, night);      // lamplight stays yellow, as the photographs of 9 September and 3 to 5 December have it
    P.expo += .39f * phone * smoothstep(8, 22, el);      // high sun: as bright as the photographs of 27 July and 1 and 17 November, stone near white and the sky at two thirds
    P.season = yearAt(m.day).y > .4f;
    rooms = std::max(12 * smoothstep(-2, 6, el), gain * .22f); const vec3 Eh = P.sun * (std::max(0.f, S.z) / PI), sky = R.sky.avgE;
    if (R.bounce.have()) {      // the light part of the sky lies around the sun, below the horizon too: that share comes with the sun's own bounce, the rest from the sky's
        const float f = std::max(.05f, std::sqrt(S.x * S.x + S.y * S.y)); const vec3 g = vmax(R.sky.sh[3] * (S.x / f) + R.sky.sh[1] * (S.y / f), {0, 0, 0}) * (2 * PI * .8f / std::max(.4f, f)); bounce = {1, 1, 1}; R.bounce.aim(R, m, P.sun + g, vmax(sky - g * (std::max(S.z, .08f) / PI), sky * .3f), vec3{1, 1, 1} * P.lamps);
    } else { const vec3 was{3.69f, 3.87f, 4.12f}, lit = vec3{1.f, .74f, .48f} * (P.lamps * 6); bounce = {(sky.x + Eh.x * .5f + lit.x) / was.x, (sky.y + Eh.y * .5f + lit.y) / was.y, (sky.z + Eh.z * .5f + lit.z) / was.z}; }      // without the files: the bounce of the overcast day, made as strong as the light is
    { const float l = lum(sky); shade = mix(vec3{1, 1, 1}, vec3{std::pow(l / sky.x, .35f), std::pow(l / sky.y, .35f), std::pow(l / sky.z, .35f)}, phone * (1 - down)); } blue = mix(vec3{1, 1, 1}, mix(vec3{.31f, .64f, 1.36f}, mix(vec3{.31f, .92f, 1.50f}, vec3{.69f, .78f, 1.20f}, smoothstep(.05f, .35f, wx.v[LOW + 3])), smoothstep(9, 20, el)), phone * smoothstep(-8, 4, el)); if (const char* e = getenv("BLUE")) sscanf(e, "%f,%f,%f", &blue.x, &blue.y, &blue.z); city = mix(vec3{1.f, .75f, .52f} * std::pow(wx.v[CITY], .45f), vec3{1.f, .80f, .62f} * wx.v[CITY], smoothstep(-4, 0, el)) * (2.2e-4f * gain);      // under a closed deck two thirds more than on a clear night
}
// ---- drawing the sky ----------------------------------------------------------------
static GLuint tex2(GLenum in, int w, int h, bool mips, bool wrapX) { GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); int l = 0; do glTexImage2D(GL_TEXTURE_2D, l, in, std::max(1, w >> l), std::max(1, h >> l), 0, GL_RGBA, GL_HALF_FLOAT, nullptr), l++; while (mips && ((w >> l) || (h >> l))); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, l - 1); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrapX ? GL_REPEAT : GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); return t; }
static GLuint fbo2(GLuint t) { GLuint f; glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); GLenum b = GL_COLOR_ATTACHMENT0; glDrawBuffers(1, &b); if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) fprintf(stderr, "sky: framebuffer incomplete\n"); return f; }
static const int SMW = 64, SMH = 32;
void Daylight::init(Renderer& R) {
    double t0 = nowSeconds(); ready = true; wHi = 4096; wLo = R.web ? 1024 : 2048; R.pAir = R.build("fs.vert", "air.frag"); R.pClouds = R.build("fs.vert", "clouds.frag"); tTr = tex2(GL_RGBA16F, 64, 256, false, false); fTr = fbo2(tTr); tMs = tex2(GL_RGBA16F, 32, 32, false, false); fMs = fbo2(tMs); tAir = tex2(GL_RGBA16F, 512, 256, true, true); fAir = fbo2(tAir);
    tLo = tex2(GL_RGBA16F, wLo, wLo / 4, true, true); fLo = fbo2(tLo); tHi = tex2(GL_RGBA16F, wHi, wHi / 4, true, true); fHi = fbo2(tHi); tSm = tex2(GL_RGBA16F, SMW, SMH + 1, false, false); fSm = fbo2(tSm); t1 = tex2(GL_RGBA16F, 1, 1, false, false);
    const int N = 128; glGenTextures(1, &tNoise); glBindTexture(GL_TEXTURE_3D, tNoise); int l = 0; for (; (N >> l) > 0; l++) glTexImage3D(GL_TEXTURE_3D, l, GL_RGBA8, N >> l, N >> l, N >> l, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAX_LEVEL, l - 1); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_REPEAT);
    glUseProgram(R.pAir.id); GLuint f; glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); GLenum b0 = GL_COLOR_ATTACHMENT0; glDrawBuffers(1, &b0); glUniform1i(R.pAir.u("uPart"), 3); R.bind(1, GL_TEXTURE_2D, t1, R.pAir, "uTr"); R.bind(2, GL_TEXTURE_2D, t1, R.pAir, "uMs");
    for (int k = 0; k < N; k++) { glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, tNoise, 0, k); glUniform1f(R.pAir.u("uSlice"), (k + .5f) / N); R.pass(R.pAir, f, N, N); } glDeleteFramebuffers(1, &f); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_3D, tNoise); glGenerateMipmap(GL_TEXTURE_3D);
    glGenBuffers(3, pbo); for (GLuint b : pbo) { glBindBuffer(GL_PIXEL_PACK_BUFFER, b); glBufferData(GL_PIXEL_PACK_BUFFER, SMW * (SMH + 1) * 16, nullptr, GL_STREAM_READ); } glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); if (getenv("PASSTIME")) { glFinish(); fprintf(stderr, "sky set up in %.2fs\n", nowSeconds() - t0); }
}
void Daylight::air(Renderer& R) {
    auto& p = R.pAir; glUseProgram(p.id); glUniform1f(p.u("uHaze"), wx.v[HAZE]); const vec3 S = sunAt(m); glUniform4f(p.u("uSun"), S.x, S.y, S.z, 0); glUniform3f(p.u("uE0"), E0.x * gain, E0.y * gain, E0.z * gain);
    const float low = sunDown(std::asin(S.z) * 180 / PI); glUniform1f(p.u("uLow"), low); if (hazeDone != wx.v[HAZE] || std::fabs(lowDone - low) > .02f || (low != lowDone && (low == 0 || low == 1))) { hazeDone = wx.v[HAZE]; lowDone = low; R.bind(1, GL_TEXTURE_2D, t1, p, "uTr"); R.bind(2, GL_TEXTURE_2D, t1, p, "uMs"); glUniform1i(p.u("uPart"), 0); R.pass(p, fTr, 64, 256); R.bind(1, GL_TEXTURE_2D, tTr, p, "uTr"); glUniform1i(p.u("uPart"), 1); R.pass(p, fMs, 32, 32); }
    R.bind(1, GL_TEXTURE_2D, tTr, p, "uTr"); R.bind(2, GL_TEXTURE_2D, tMs, p, "uMs"); glUniform1i(p.u("uPart"), 2); R.pass(p, fAir, 512, 256); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tAir); glGenerateMipmap(GL_TEXTURE_2D);
}
void Daylight::clouds(Renderer& R, GLuint fb, int w, int h, int pick, float alpha, float seed, bool light) {
    auto& p = R.pClouds; glUseProgram(p.id); R.bind(0, GL_TEXTURE_2D, tAir, p, "uAir"); R.bind(1, GL_TEXTURE_2D, tTr, p, "uTr"); R.bind(2, GL_TEXTURE_2D, tMs, p, "uMs"); R.bind(3, GL_TEXTURE_3D, tNoise, p, "uNoise"); const vec3 S = sunAt(m); glUniform1f(p.u("uHaze"), wx.v[HAZE]); glUniform4f(p.u("uSun"), S.x, S.y, S.z, 0); glUniform3f(p.u("uE0"), E0.x * gain, E0.y * gain, E0.z * gain); glUniform3f(p.u("uCity"), city.x, city.y, city.z);
    const float* v = wx.v; vec4 L[8], V[2]; const float t = m.hour, d = m.day;      // clouds drift with the clock, a kilometre or two an hour, and another sky comes with every date
    for (int k = 0; k < 2; k++) { const float* q = v + (k ? MID : LOW); L[k * 4] = {q[0], q[1], q[2], q[3]}; L[k * 4 + 1] = {q[4], q[5], q[6], q[7]}; L[k * 4 + 2] = {(k ? 900.f : 1500.f) * t + 730 * d + 4000 * k - drift.x, (k ? 700.f : 500.f) * t - 1310 * d - drift.y, q[8], q[9]}; L[k * 4 + 3] = {k ? 0 : v[SOFT], 0, 0, 0}; }
    V[0] = {v[VEIL], v[VEIL + 1], v[VEIL + 2], v[VEIL + 3]}; V[1] = {1700 * t + 910 * d, 600 * t + 1730 * d, v[VEIL + 4], v[VEIL + 5]}; glUniform4fv(p.u("uLay"), 8, &L[0].x); glUniform4fv(p.u("uVeil"), 2, &V[0].x);
    { const vec3 t = light ? vec3{1, 1, 1} : mix(vec3{1, 1, 1}, vec3{.885f, 1, 1.12f}, smoothstep(.6f, .9f, v[LOW + 3]) * (1 - .8f * down)); glUniform3f(p.u("uTint"), t.x, t.y, t.z); } glUniform1f(p.u("uHole"), v[HOLE]); { const float low = sunDown(std::asin(S.z) * 180 / PI); glUniform1f(p.u("uLow"), low); glUniform1f(p.u("uGround"), mixf(1, visible * through(), 1 - smoothstep(2, 3.5f, std::asin(S.z) * 180 / PI))); } glUniform1f(p.u("uClear"), std::exp(-.10f * v[VEIL + 1] / std::max(.02f, std::fabs(S.z)))); glUniform4f(p.u("uSee"), seed, 0, 0, light ? float(SMH) : 0.f); { vec4 st[48]; int n = light || night <= 0 ? 0 : starsAt(m, st); for (int k = 0; k < n; k++) st[k].w *= 2.f * gain * .001f * night / (2 * PI * std::pow(.8f * 2 * PI / w, 2.f)); glUniform1i(p.u("uStarN"), n); if (n) glUniform4fv(p.u("uStar"), n, &st[0].x); } { const vec3 b = light ? vec3{1, 1, 1} : blue; glUniform3f(p.u("uBlue"), b.x, b.y, b.z); } glUniform4f(p.u("uPick"), float(pick), 2 * PI / w, 0, 0); if (alpha < 1) { glEnable(GL_BLEND); glBlendColor(0, 0, 0, alpha); glBlendFunc(GL_CONSTANT_ALPHA, GL_ONE_MINUS_CONSTANT_ALPHA); } R.pass(p, fb, w, h); if (alpha < 1) glDisable(GL_BLEND);
}
// The light of the whole sky on surfaces, and how much of the sun comes through: read back from a sky of 64 x 32, a few frames late while the clock runs.
void Daylight::readback(Renderer& R, const float* px, float k) {
    SkyMap& s = R.sky; double c[9][3] = {}, seen[3] = {}; for (int y = 0; y < SMH; y++) { float v = (y + .5f) / SMH, el = v * v * PI / 2, ce = std::cos(el), se = std::sin(el), w = ce * 2 * v / SMH * (PI / 2) * 2 * PI / SMW; for (int x = 0; x < SMW; x++) {
        float a = ((x + .5f) / SMW - .5f) * 2 * PI; vec3 d{ce * std::cos(a), ce * std::sin(a), se}; const float* q = px + (y * SMW + x) * 4; vec3 L{std::min(q[0], 400.f), std::min(q[1], 400.f), std::min(q[2], 400.f)}, A{L.x, L.y, L.z}; A = L * mix(vec3{1, 1, 1}, blue, clampf(q[3], 0, 1));
        float Y[9] = {.282095f, .488603f * d.y, .488603f * d.z, .488603f * d.x, 1.092548f * d.x * d.y, 1.092548f * d.y * d.z, .315392f * (3 * d.z * d.z - 1), 1.092548f * d.x * d.z, .546274f * (d.x * d.x - d.y * d.y)}; for (int j = 0; j < 9; j++) { c[j][0] += L.x * Y[j] * w; c[j][1] += L.y * Y[j] * w; c[j][2] += L.z * Y[j] * w; } seen[0] += A.x * se * w; seen[1] += A.y * se * w; seen[2] += A.z * se * w; } }
    static const float A[9] = {1, 2.f / 3, 2.f / 3, 2.f / 3, .25f, .25f, .25f, .25f, .25f}, K[9] = {.282095f, .488603f, .488603f, .488603f, 1.092548f, 1.092548f, .315392f, 1.092548f, .546274f}; for (int j = 0; j < 9; j++) s.sh[j] = mix(s.sh[j], vec3{float(c[j][0]), float(c[j][1]), float(c[j][2])} * (A[j] * K[j]), k); s.avgE = s.sh[0] + s.sh[2] + s.sh[6] * 2;
    s.light = {float(clampf(float(s.avgE.x * PI / std::max(1e-9, seen[0])), .2f, 4)), float(clampf(float(s.avgE.y * PI / std::max(1e-9, seen[1])), .2f, 4)), float(clampf(float(s.avgE.z * PI / std::max(1e-9, seen[2])), .2f, 4))};
    double T = 0, W = 0; for (int x = 0; x < SMW; x++) { double w = std::exp(-3. * x / SMW); T += px[(SMH * SMW + x) * 4 + 3] * w; W += w; } visible = mixf(visible, float(T / W), k);
}
void Daylight::set(Renderer& R, const Moment& to, bool snap) {
    if (!ready) init(R); const bool first = !on; m = to; m.day = m.day > 365.99f ? 1 : m.day < 1 ? 365.99f : m.day; if (m.hour >= 24) m.hour -= 24; if (m.hour < 0) m.hour += 24; memcpy(wxTo.v, kAir[std::max(0, std::min(W_COUNT - 1, m.weather))], sizeof kAir[0]); if (const char* e = getenv("AIRS")) { std::istringstream f(readText(e)); std::string l; while (std::getline(f, l)) { std::istringstream q(l); int w, k; float v; if (q >> w && w == m.weather) while (q >> k >> v) if (k >= 0 && k < AIRS) wxTo.v[k] = v; } }      /* for trying: lines of "weather, then pairs of place and value" */ const float muggy = smoothstep(140, 200, m.day) * (1 - smoothstep(230, 275, m.day)); wxTo.v[HAZE] += .20f * muggy; if (first || snap) wx = wxTo;
    on = true; dirty = true; if (!snap && !first) return;
    look(R); air(R);
    if (getenv("SKYDBG")) for (auto q : {std::make_tuple("tr", fTr, 64, 256), std::make_tuple("ms", fMs, 32, 32), std::make_tuple("air", fAir, 512, 256)}) { int w = std::get<2>(q), h = std::get<3>(q); std::vector<float> t(w * h * 4); glBindFramebuffer(GL_FRAMEBUFFER, std::get<1>(q)); glReadPixels(0, 0, w, h, GL_RGBA, GL_FLOAT, t.data()); int bad = 0; for (float f : t) bad += !(f > -1 && f < 1e6); for (int k = 0; k < 6; k++) { float* p = &t[((h - 1) * k / 5 * w + w / 3) * 4]; fprintf(stderr, "%s[%d] %g %g %g %g\n", std::get<0>(q), k, p[0], p[1], p[2], p[3]); } fprintf(stderr, "bad %d, glerror %x\n", bad, glGetError()); }
    clouds(R, fSm, SMW, SMH + 1, -1, 1, 0, true); std::vector<float> px(SMW * (SMH + 1) * 4); glBindFramebuffer(GL_FRAMEBUFFER, fSm); glReadPixels(0, 0, SMW, SMH + 1, GL_RGBA, GL_FLOAT, px.data()); readback(R, px.data(), 1); look(R);
    if (getenv("MEASURE")) { auto& L = R.look; auto e = R.sky.avgE; fprintf(stderr, "LIGHT gain %.4f sun %.4f %.4f %.4f sky %.4f %.4f %.4f el %.2f visible %.3f white %.3f %.3f %.3f expo %.3f\n", gain, L.sun.x, L.sun.y, L.sun.z, e.x, e.y, e.z, L.el, visible, L.grade.x, L.grade.y, L.grade.z, L.expo); }
    if (snap) { R.bounce.step(R, 1000); R.bounce.step(R, 1000); for (int k = 0; k < 4; k++) clouds(R, fHi, wHi, wHi / 4, -1, 1.f / (k + 1), float(k), false); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tHi); glGenerateMipmap(GL_TEXTURE_2D); fine = true; dirty = false; phase = 1 << 20; R.sky.w = wHi; }
}
void Daylight::picture(Renderer& R, SkyMap& s) { s = R.sky; s.w = wHi; s.h = wHi / 4; s.px.resize(size_t(s.w) * s.h); std::vector<float> t(s.px.size() * 4); glBindFramebuffer(GL_FRAMEBUFFER, fHi); glReadPixels(0, 0, s.w, s.h, GL_RGBA, GL_FLOAT, t.data()); for (size_t i = 0; i < s.px.size(); i++) s.px[i] = rgb9e5({t[i * 4], t[i * 4 + 1], t[i * 4 + 2]}); }
static bool fetchBack(GLuint b, std::vector<float>& px) {
    glBindBuffer(GL_PIXEL_PACK_BUFFER, b); const size_t n = px.size() * 4;
#ifdef __EMSCRIPTEN__
    EM_ASM({ GLctx.getBufferSubData(GLctx.PIXEL_PACK_BUFFER, 0, HEAPU8.subarray($0, $0 + $1)); }, px.data(), int(n)); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); return true;
#else
    void* q = glMapBufferRange(GL_PIXEL_PACK_BUFFER, 0, GLsizeiptr(n), GL_MAP_READ_BIT); if (q) { memcpy(px.data(), q, n); glUnmapBuffer(GL_PIXEL_PACK_BUFFER); } glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); return q != nullptr;
#endif
}
void Daylight::step(Renderer& R, float dt) {
    if (!on) return; tickNo++; const float near = 1 - std::exp(-dt * 1.1f);      // the weather changes within some four seconds
    for (int k = 0; k < AIRS; k++) if (wx.v[k] != wxTo.v[k]) { wx.v[k] = std::fabs(wx.v[k] - wxTo.v[k]) < .01f * std::fabs(wxTo.v[k]) + 1e-5f ? wxTo.v[k] : mixf(wx.v[k], wxTo.v[k], near); dirty = true; }
    R.bounce.step(R, 10);
    for (int k = 0; k < 3; k++) if (asked[k] >= 0 && tickNo - asked[k] >= 3) { std::vector<float> px(SMW * (SMH + 1) * 4); asked[k] = -1; if (fetchBack(pbo[k], px)) { readback(R, px.data(), dirty ? .5f : 1.f); look(R); } }
    if (dirty) {
        dirty = false; look(R); air(R); clouds(R, fLo, wLo, wLo / 4, -1, 1, 0, false); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tLo); glGenerateMipmap(GL_TEXTURE_2D); fine = false; R.sky.w = wLo; phase = -3; const int k = tickNo % 3; if (asked[k] < 0) { clouds(R, fSm, SMW, SMH + 1, -1, 1, 0, true); glBindFramebuffer(GL_FRAMEBUFFER, fSm); glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo[k]); glReadPixels(0, 0, SMW, SMH + 1, GL_RGBA, GL_FLOAT, nullptr); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); asked[k] = tickNo; }
        return;
    }
    // Single clouds sail on while the clock stands: one tile of 256 x 128 of the panorama anew in every frame, row by row. What stands high goes by fastest and is drawn every 84 frames,
    // what is below 22 degrees half as often, the last six degrees an eighth. A veil or a closed deck may stay.
    static const bool sail = !getenv("NODRIFT"); if (phase >= 64 && sail && wx.v[SOFT] > .5f && !R.still && R.accum < 0 && !R.paused) {
        static const std::vector<int> order = [] { std::vector<int> o; for (int c = 0; c < 8; c++) for (int r = 7; r >= (c == 0 ? 0 : c % 2 == 0 ? 2 : 4); r--) for (int x = 0; x < 16; x++) o.push_back(r * 16 + x); return o; }();
        const WeatherNow& w = weatherNow(); const float go = (w.mean * .8f + 1.4f) * dt; drift = drift + vec3{std::cos(w.blow), std::sin(w.blow), 0} * go; sailed = (sailed + 1) % order.size(); const int k = order[sailed], tw = wHi / 16, th = wHi / 32;
        glEnable(GL_SCISSOR_TEST); glScissor(k % 16 * tw, k / 16 * th, tw, th); clouds(R, fHi, wHi, wHi / 4, -1, .75f, float(tickNo / 84 % 8), false); glDisable(GL_SCISSOR_TEST);
        if (k == 4 * 16 + 15) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tHi); glGenerateMipmap(GL_TEXTURE_2D); } return;
    }
    if (phase >= 64) return; if (phase < 0) { phase++; return; }
    if (phase == 0) { glBindFramebuffer(GL_READ_FRAMEBUFFER, fLo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fHi); glBlitFramebuffer(0, 0, wLo, wLo / 4, 0, 0, wHi, wHi / 4, GL_COLOR_BUFFER_BIT, GL_LINEAR); fine = true; R.sky.w = wHi; }
    clouds(R, fHi, wHi, wHi / 4, phase & 15, 1.f / (phase / 16 + 1), float(phase / 16), false); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tHi); glGenerateMipmap(GL_TEXTURE_2D); phase++;
}
