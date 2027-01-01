// The weather that one feels. This file keeps the numbers (WeatherNow in moment.h): what falls, the wind with its gusts, how wet the ground is, how deep the snow, where lightning struck.
#include "fall.h"
#include "render.h"
#include <random>
struct Feel { float rain, snow, wind, gust, blow, wet, depth, bolt; };      // mm/h, mm/h, m/s, share of the gusts, degrees from +X towards +Y; what the ground tends to: wetness, metres of snow; seconds between two flashes, 0: none
static const Feel kFeel[W_COUNT] = {
    /* clear    */ {0, 0, 2.4f, .35f, -55, 0, 0, 0}, /* veil */ {0, 0, 2.0f, .30f, 20, 0, 0, 0}, /* fair */ {0, 0, 3.2f, .40f, -40, 0, 0, 0}, /* broken */ {0, 0, 4.0f, .45f, -30, 0, 0, 0}, /* overcast */ {0, 0, 2.0f, .30f, 10, 0, 0, 0}, /* wet */ {0, 0, 2.2f, .35f, -20, 1, 0, 0},
    /* mist     */ {.4f, 0, 1.6f, .25f, 200, 1 /* an hour of it wets everything; at .62 the paving lay in the patches of ground that dries, like sheets of ice */, 0, 0}, /* fog */ {0, 0, .8f, .20f, 200, .30f, 0, 0}, /* rain */ {2.5f, 0, 3.0f, .35f, 205, 1, 0, 0}, /* pour */ {20, 0, 5.5f, .45f, 215, 1, 0, 0}, /* storm */ {35, 0, 8.5f, .60f, -25, 1, 0, 11},
    /* flurry   */ {0, .8f, 2.2f, .35f, -60, 0, .025f, 0}, /* snow */ {0, 4, 4.2f, .45f, 225, 0, .11f, 0}, /* white */ {0, 0, 2.6f, .35f, -50, 0, .12f, 0},
};
static WeatherNow N; static Moment M; static float gAsk = -1, gClock = 0, gBlown = 0, gLeft = 90, gBolt = 4; static float gFresh = 0 /* like N.snow, but falls off within a minute: how lately it snowed, for the shovels come after the snow */; static bool gRun = false, gFlashes = true, gTwice = false; static std::mt19937 rng{std::random_device{}()};
static float roll(float a, float b) { return a + (b - a) * (rng() % 10000 / 10000.f); }
const WeatherNow& weatherNow() { return N; }
// Water inside stone, brick and concrete, apart from the film upon them (N.wet). x: how much of it is left, 1 soaked .. 0 dry; it goes far slower than the film, so steps stay dark long after they have stopped shining.
// y: the first drops of a shower, share of the ground they have met, until all has run together. Read by shaders/soak.frag.
static vec2 gStone; vec2 stoneWet() { return gStone; }
static float gAskWater[3] = {-1, -1, -1}; void askWater(float film, float stone, float drops) { gAskWater[0] = film; gAskWater[1] = stone; gAskWater[2] = drops; }      // for pictures: "water FILM STONE DROPS" in a list of shots holds them, "water" alone lets go
float windAsked() { return gAsk; } void askWind(float v) { gAsk = v; }
static bool gDrift = !getenv("NODRIFT"); bool cloudsDrift() { return gDrift; } void letCloudsDrift(bool on) { gDrift = on; }
bool lightningOn() { return gFlashes; } void lightning(bool on) { gFlashes = on; }
bool weatherRuns() { return gRun; } void letWeatherRun(bool on) { gRun = on; gLeft = 60; }
std::string windWords(float v) { static const struct { float to; const char* n; } W[] = {{.5f, "calm"}, {1.6f, "light air"}, {3.4f, "light breeze"}, {5.5f, "gentle breeze"}, {8, "moderate breeze"}, {10.8f, "fresh breeze"}, {13.9f, "strong breeze"}, {99, "near gale"}}; int k = 0; while (v > W[k].to) k++; char b[48]; snprintf(b, sizeof b, "%.0f mph, %s", v * 2.237f, W[k].n); return b; }
static float coverOf(float depth) { return smoothstep(.002f, .035f, depth); }
static float turn(float a, float b, float k) { float d = b - a; d -= 2 * PI * std::round(d / (2 * PI)); return a + d * k; }
void fallChoose(const Moment& to, bool snap) {
    Moment m = to; if (m.was >= 0 && m.way < .6f && kFeel[m.weather].rain + kFeel[m.weather].snow > kFeel[m.was].rain + kFeel[m.was].snow) m.weather = m.was;      // the shared course: nothing falls before the clouds have come
   
    if (m.weather != M.weather && !snap) gAsk = -1; if (m.weather != M.weather) gBolt = 3; M = m; if (!snap) return; const Feel& f = kFeel[m.weather]; N.rain = f.rain; N.snow = f.snow; N.mean = N.wind = f.wind; N.blow = f.blow * PI / 180; N.wet = f.wet; gStone = {f.wet, f.rain <= 0 ? 0.f : f.wet >= 1 ? 1.f : .5f}; N.depth = f.depth; N.cover = coverOf(f.depth); gFresh = f.snow;
}
// What comes next: a chain with the odds of a New York season. It never jumps from sunshine into a storm, and it snows only when it is cold.
static int follow(const Moment& m) {
    const bool cold = m.day < 75 || m.day > 335, warm = m.day > 135 && m.day < 270; auto pick = [&](std::initializer_list<int> l) { return *(l.begin() + rng() % l.size()); };
    switch (m.weather) {
    case W_CLEAR: return pick({W_VEIL, W_FAIR, W_FAIR}); case W_VEIL: return pick({W_BROKEN, W_OVERCAST, W_CLEAR}); case W_FAIR: return warm ? pick({W_CLEAR, W_BROKEN, W_BROKEN}) : pick({W_CLEAR, W_BROKEN}); case W_BROKEN: return warm ? pick({W_FAIR, W_OVERCAST, W_STORM}) : pick({W_FAIR, W_OVERCAST, W_OVERCAST});
    case W_OVERCAST: return cold ? pick({W_FLURRY, W_FLURRY, W_RAIN, W_BROKEN}) : pick({W_RAIN, W_MIST, W_BROKEN}); case W_MIST: return pick({W_RAIN, W_FOG, W_OVERCAST}); case W_FOG: return pick({W_MIST, W_OVERCAST}); case W_RAIN: return pick({W_POUR, W_WET, W_WET, W_MIST}); case W_POUR: return pick({W_RAIN, W_WET}); case W_STORM: return pick({W_POUR, W_WET});
    case W_WET: return pick({W_BROKEN, W_FAIR}); case W_FLURRY: return pick({W_SNOW, W_SNOW, W_WHITE}); case W_SNOW: return pick({W_FLURRY, W_WHITE}); case W_WHITE: return pick({W_BROKEN, W_CLEAR}); default: return W_FAIR;
    }
}
static void ground(float dt, const Feel& f) {
    auto to = [&](float& a, float b, float s) { a = std::fabs(b - a) < 1e-3f * std::max(.02f, std::fabs(b)) ? b : mixf(a, b, 1 - std::exp(-dt / s)); };
    // wet within half a minute, dry again within two and a half; snow lies after a minute and is deep after three, and melts in the sun or the rain
    { const float w = std::max(f.wet, std::min(1.f, N.rain * .5f)); if (N.wet < w) to(N.wet, w, 9); else N.wet = std::max(w, N.wet - dt / 150); }      /* evenly, for the picture dries in patches: open paving first, the hollows last */ if (N.snow >= gFresh) gFresh = N.snow; else { gFresh -= dt * (gFresh / 15 + .01f); gFresh = std::max(gFresh, N.snow); }
    if (N.depth < f.depth) N.depth = std::min(f.depth, N.depth + dt * f.depth * (f.snow > 0 ? .012f : .03f)); else if (N.depth > f.depth) N.depth = std::max(f.depth, N.depth - dt * (N.rain > 1 ? .0040f : M.was >= 0 && (M.day < 75 || M.day > 335) ? .0007f /* in the shared course it lies on under the next clouds, some three minutes */ : .0022f)); if (N.depth > 0 && f.depth == 0) N.wet = std::max(N.wet, .8f * std::min(1.f, N.depth * 40)); N.cover = coverOf(N.depth);
    if (N.rain > .02f) { gStone.y = std::min(1.f, gStone.y + dt * (.012f + .012f * std::min(N.rain, 12.f))); if (gStone.y >= 1) gStone.x = 1; }      // a drizzle needs a minute to close, a downpour some seconds
    else { if (gStone.y >= 1) gStone = {1, 0}; else gStone.y = std::max(0.f, gStone.y - dt / 90); gStone.x = std::max(0.f, gStone.x - dt / (M.weather <= W_BROKEN && M.hour > 7 && M.hour < 19 ? 540 : 900)); }      // steps dry in nine minutes under an open sky by day, in fifteen under cloud or at night (in life one to three hours)
    if (f.wet > 0 || N.depth > 0) gStone.x = std::max(gStone.x, N.wet);
}
void fallBefore(double utc) {      // who comes into the shared course finds the ground as the last weathers have left it: puddles, snow that is still lying
    for (int k = 900; k >= 0; k--) { fallChoose(campusMoment(utc - k), k == 900); const Feel& f = kFeel[M.weather]; N.rain = f.rain; N.snow = f.snow; ground(1, f); }
}
void fallStep(Renderer& R, float dt) {
    if (!R.day.on) { M.weather = W_OVERCAST; } if (R.paused) dt = std::min(dt, .05f); else gClock += dt; const Feel& f = kFeel[M.weather]; if (!R.paused) gBlown += dt * mixf(.55f, 1.9f, smoothstep(0, 14, N.wind)); auto to = [&](float& a, float b, float s) { a = std::fabs(b - a) < 1e-3f * std::max(.02f, std::fabs(b)) ? b : mixf(a, b, 1 - std::exp(-dt / s)); };
    // comes on over some eight seconds; ends sooner, the last drops within five, with the clouds they fell from (Daylight::step)
    auto fall = [&](float& a, float b, float s, float end, float least) { if (b >= a) to(a, b, s); else a = std::max(b, a - dt * ((a - b) / end + least)); }; fall(N.rain, f.rain, 2.5f, 1.1f, .35f); fall(N.snow, f.snow, 3, 1.3f, .06f); to(N.mean, gAsk >= 0 ? gAsk : f.wind, 2.5f); N.blow = turn(N.blow, f.blow * PI / 180, 1 - std::exp(-dt / 4));
    { const float t = gClock, g = .5f * std::sin(t * .31f + 1.7f * std::sin(t * .113f)) + .32f * std::sin(t * .83f + 2 * std::sin(t * .21f)) + .18f * std::sin(t * 2.1f + std::sin(t * .57f)); N.wind = R.still || R.accum >= 0 ? N.mean : std::max(0.f, N.mean * (1 + f.gust * g)); }
    ground(dt, f);
    // lightning: never more than two flashes a second, each rising in 60 ms and dying away over half a second
    N.boltAge += dt; if (f.bolt > 0 && gFlashes && !R.paused && N.rain > 8 && (gBolt -= dt) < 0) { gBolt = roll(.45f, 1.7f) * f.bolt; N.boltAge = 0; N.boltDist = roll(500, 2600) * roll(1, 2.4f); N.boltDir = roll(-PI, PI); gTwice = roll(0, 1) < .5f; }
    static const char* stay = getenv("BOLT"); if (stay && f.bolt > 0) { N.boltAge = .06f; N.boltDist = 900; N.boltDir = float(atof(stay)) * PI / 180; }
    auto pulse = [](float t) { return t < 0 ? 0.f : t < .06f ? smoothstep(0, .06f, t) : std::exp((.06f - t) / .22f); }; N.flash = N.boltAge > 3 ? 0 : (pulse(N.boltAge) + (gTwice ? .5f * pulse(N.boltAge - .62f) : 0)) / (1 + N.boltDist / 1800);
    if (gRun && R.day.on && (gLeft -= dt) < 0) { gLeft = roll(80, 200); Moment m = R.day.m; m.weather = follow(m); R.setMoment(m); }
}
void fallNumbers(FrameData& F, bool still) { if (gAskWater[0] >= 0) { N.wet = gAskWater[0]; gStone = {gAskWater[1], gAskWater[2]}; } F.fall = {N.rain, gFresh, N.cover, N.depth}; const float v = N.wind; F.wind = {std::cos(N.blow) * v, std::sin(N.blow) * v, still ? 1.f : mixf(.12f, 1, smoothstep(0, 2.4f, v)) + std::max(0.f, v - 2.4f) * .22f, still ? 0.f : gBlown}; }
