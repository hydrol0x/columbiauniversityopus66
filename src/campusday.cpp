// The day that everybody in the online game shares, from the clock of the server alone: the true date of New York, a day that goes round in half an hour, and a weather that goes from neighbour to neighbour every three to four minutes by a fixed rule.
// So everybody sees the same sky without a word being sent.
#include "moment.h"
#include <algorithm>
#include <cmath>
#include <initializer_list>
static int64_t daysTo(int y, int m, int d) { y -= m <= 2; const int64_t era = (y >= 0 ? y : y - 399) / 400; const int64_t yoe = y - era * 400, doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; return era * 146097 + yoe * 365 + yoe / 4 - yoe / 100 + doy - 719468; }      // days since 1 January 1970
static int yearOf(int64_t day) { int y = 1970 + int(day / 365.2425); while (daysTo(y, 1, 1) > day) y--; while (daysTo(y + 1, 1, 1) <= day) y++; return y; }
static int64_t sunday(int y, int m, int nth) { const int64_t d = daysTo(y, m, 1); return d + (3 - d % 7 + 7) % 7 + 7 * (nth - 1); }      // 1 January 1970 was a Thursday
static double newYork(double utc) { const int y = yearOf(int64_t(std::floor((utc - 5 * 3600) / 86400))); const double a = double(sunday(y, 3, 2)) * 86400 + 7 * 3600, b = double(sunday(y, 11, 1)) * 86400 + 6 * 3600; return utc - (utc >= a && utc < b ? 4 : 5) * 3600; }      // summer time since 2007: from the second Sunday of March to the first of November, at two o'clock
// ---- lots that everybody draws alike
static float lot(int64_t n, uint32_t what) { uint64_t h = uint64_t(n) * 0x9E3779B97F4A7C15ull + what * 0xD1B54A32D192ED03ull; h ^= h >> 31; h *= 0xBF58476D1CE4E5B9ull; h ^= h >> 27; h *= 0x94D049BB133111EBull; h ^= h >> 31; return float(double(h >> 11) / 9007199254740992.0); }
static float wave(double t, uint32_t what) { const double f = std::floor(t); const float k = float(t - f), s = k * k * (3 - 2 * k); return lot(int64_t(f), what) * (1 - s) + lot(int64_t(f) + 1, what) * s - .5f; }
static float degrees(int64_t b, float day) { return 12.6f - 13.2f * std::cos((day - 24) * 2 * 3.14159265f / 365.25f) + 13 * wave(double(b) / 27, 4) + 5 * wave(double(b) / 9, 5); }      // mean of a day in Central Park, and spells of cold and mild air
// ---- the hours: day and night in half an hour. The dark is shortened: between the evening's and the morning's six degrees below the horizon lie twelve minutes in every season, eighteen are light, and of these the sun takes seven
// for the way between six degrees below and six above, morning and evening, which goes by slowly. The day begins with every true half hour at midnight, so the date (which changes at a true midnight) changes in the dark.
static const double DARK = 720, LOW_SUN = 210;
static double hourOf(float day, double el, bool evening) {      // when the middle of the sun stands so many degrees high, air left aside; hours of the clock
    const float noon = summerTime(day) ? 13.f : 12.f; Moment m; m.day = day; m.hour = noon; const vec2 c = sunCourse(m); const double r = PI / 180., x = (std::sin(el * r) - std::sin(double(LAT)) * std::sin(double(c.x))) / (std::cos(double(LAT)) * std::cos(double(c.x))), ha = std::acos(std::min(1., std::max(-1., x))); return noon - double(c.y) * 12 / PI + (evening ? ha : -ha) * 12 / PI;
}
struct Course { float day = -1; double p[6], h[6], v[6]; };      // knots: seconds of the half hour, hours, hours a second
static const Course& courseOf(float day) {
    static thread_local Course C; if (C.day == day) return C; C.day = day; const double a = hourOf(day, -6, false), b = hourOf(day, 6, false), c = hourOf(day, 6, true), d = hourOf(day, -6, true), first = DARK * a / (a + 24 - d);
    const double P[6] = {0, first, first + LOW_SUN, CAMPUS_DAY - DARK + first - LOW_SUN, CAMPUS_DAY - DARK + first, CAMPUS_DAY}, H[6] = {0, a, b, c, d, 24}; for (int k = 0; k < 6; k++) C.p[k] = P[k], C.h[k] = H[k];
    double s[5]; for (int k = 0; k < 5; k++) s[k] = (H[k + 1] - H[k]) / (P[k + 1] - P[k]); C.v[0] = C.v[5] = (s[0] + s[4]) / 2;      // the two pieces of night are as fast as each other
    for (int k = 1; k < 5; k++) { const double w0 = P[k + 1] - P[k], w1 = P[k] - P[k - 1], x = 2 * w0 + w1, y = w0 + 2 * w1; C.v[k] = (x + y) / (x / s[k - 1] + y / s[k]); }      // Fritsch and Butland: never backwards, and the speed does not jump
    return C;
}
static double hourAt(const Course& C, double p, double* speed = nullptr) {
    int k = 0; while (k < 4 && p >= C.p[k + 1]) k++; const double w = C.p[k + 1] - C.p[k], u = (p - C.p[k]) / w, d = C.h[k + 1] - C.h[k], a = C.v[k] * w, b = C.v[k + 1] * w;
    if (speed) *speed = ((6 * u - 6 * u * u) * d + (1 - 4 * u + 3 * u * u) * a + (3 * u * u - 2 * u) * b) / w; return C.h[k] + u * u * (3 - 2 * u) * d + u * (1 - u) * (1 - u) * a - u * u * (1 - u) * b;
}
// ---- the weather: a chain in lots of three and a half minutes, a quarter of a minute more or less. Sixty of them begin and end with fair weather, so that whoever comes reckons through sixty at most and all come to the same.
static const int LOTS = 60; static const double LOT = 210, DRAWS_UP = 52;      // seconds that a lot lasts, and that the next sky needs to draw up
static const struct { int is, to; float odds; } NEXT[] = {      // the odds: mostly fair to broken; cold: rain falls as snow; hot afternoons bring thunder, out of a closed sky only
    {W_CLEAR, W_FAIR, 3}, {W_CLEAR, W_VEIL, 2}, {W_VEIL, W_FAIR, 2}, {W_VEIL, W_BROKEN, 2}, {W_VEIL, W_CLEAR, 1}, {W_FAIR, W_BROKEN, 4}, {W_FAIR, W_VEIL, 1.5f}, {W_FAIR, W_CLEAR, 1.5f}, {W_BROKEN, W_FAIR, 3}, {W_BROKEN, W_OVERCAST, 4}, {W_BROKEN, W_VEIL, 1},
    {W_OVERCAST, W_BROKEN, 1.1f}, {W_OVERCAST, W_MIST, 1.7f}, {W_OVERCAST, W_RAIN, 3}, {W_OVERCAST, W_FLURRY, 4.5f}, {W_OVERCAST, W_STORM, 2}, {W_MIST, W_RAIN, 3}, {W_MIST, W_OVERCAST, 2}, {W_MIST, W_FOG, 2}, {W_FOG, W_MIST, 1}, {W_FOG, W_OVERCAST, 2},
    {W_RAIN, W_POUR, 1}, {W_RAIN, W_WET, 3}, {W_POUR, W_RAIN, 1}, {W_POUR, W_WET, 1}, {W_STORM, W_POUR, 1}, {W_STORM, W_WET, 2}, {W_WET, W_BROKEN, 2}, {W_WET, W_FAIR, 1},
    {W_FLURRY, W_SNOW, 2}, {W_FLURRY, W_WHITE, 1}, {W_SNOW, W_FLURRY, 1}, {W_SNOW, W_WHITE, 3}, {W_WHITE, W_WHITE, 1}, {W_WHITE, W_BROKEN, 1.5f}, {W_WHITE, W_FAIR, 1}};
static int stepsHome(int w) { static int far[W_COUNT] = {-1}; static const bool once = [] { for (int& f : far) f = 99; far[W_FAIR] = 0; for (int n = 0; n < W_COUNT; n++) for (auto& e : NEXT) if (e.to != W_STORM && e.to != W_FOG) far[e.is] = std::min(far[e.is], far[e.to] + 1); return true; }(); (void)once; return far[w]; }      // how many lots there are at least from there to fair weather
static double lotStart(int64_t n) { return double(n) * LOT + (lot(n, 11) - .5f) * 30; }
static Moment dateOf(double utc) { const double t = newYork(utc); const int64_t d = int64_t(std::floor(t / 86400)); Moment m; m.day = float(std::min<int64_t>(365, d - daysTo(yearOf(d), 1, 1) + 1)); m.hour = float((t - double(d) * 86400) / 3600); return m; }
static double campusHour(double utc, float day, double* speed = nullptr) { return hourAt(courseOf(day), utc - std::floor(utc / CAMPUS_DAY) * CAMPUS_DAY, speed); }
static const int* chain(int64_t block) {      // the weather of sixty lots
    static thread_local struct { int64_t block = -1; int w[LOTS]; uint32_t used = 0; } K[2]; static thread_local uint32_t clock = 0; clock++; for (auto& c : K) if (c.block == block) { c.used = clock; return c.w; } auto& c = K[0].used <= K[1].used ? K[0] : K[1]; c.block = block; c.used = clock;
    const double t0 = double(block * LOTS) * LOT; const Moment d = dateOf(t0); const float warm = degrees(int64_t(std::floor(newYork(t0) / 10800)), d.day); const bool cold = warm < 1.f && (d.day < 100 || d.day > 312); int w = W_FAIR, stayed = 0; c.w[0] = w;
    for (int k = 1; k < LOTS; k++) {
        const int64_t n = block * LOTS + k; const double t = lotStart(n); const double h = campusHour(t, dateOf(t).day); float sum = 0, odds[sizeof NEXT / sizeof *NEXT] = {}; int e = 0;
        for (auto& x : NEXT) {
            float o = x.is == w && stepsHome(x.to) <= LOTS - k ? x.odds : 0; if (x.to == W_FLURRY || x.to == W_WHITE || x.to == W_SNOW) o *= cold || x.is == W_FLURRY || x.is == W_SNOW; if (x.to == W_RAIN || x.to == W_MIST) o *= !cold; if (x.to == W_STORM) o *= warm > 17 && h > 12 && h < 21; if (x.to == W_FOG) o *= h > 3 && h < 9; if (x.to == W_WHITE && x.is == W_WHITE) o *= stayed < 2; odds[e++] = o; sum += o; }
        float r = lot(n, 6) * sum; const int from = w; for (int j = 0; j < e; j++) if (odds[j] > 0) { w = NEXT[j].to; if ((r -= odds[j]) < 0) break; } stayed = w == from ? stayed + 1 : 0; c.w[k] = w;
    } return c.w;
}
static int skyOf(int64_t n) { const int64_t b = int64_t(std::floor(double(n) / LOTS)); return chain(b)[n - b * LOTS]; }
static void weatherAt(double utc, Moment& m) {
    int64_t n = int64_t(std::floor(utc / LOT)) + 1; while (lotStart(n) > utc) n--; m.weather = skyOf(n); m.was = skyOf(n - 1); if (m.was == m.weather) m.was = -1; const float u = std::min(1.f, float((utc - lotStart(n)) / DRAWS_UP)); m.way = m.was < 0 ? 1 : u * u * (3 - 2 * u); m.run = float(utc - std::floor(utc / 86400) * 86400);
}
Moment trueMoment(double utc) { Moment m = dateOf(utc); m.weather = skyOf([&] { int64_t n = int64_t(std::floor(utc / LOT)) + 1; while (lotStart(n) > utc) n--; return n; }()); return m; }
Moment campusMoment(double utc) { Moment m = dateOf(utc); m.hour = std::min(23.99999f, float(campusHour(utc, m.day))); weatherAt(utc, m); return m; }
float campusSpeed(double utc) { double v = 0; campusHour(utc, dateOf(utc).day, &v); return float(v * 3600); }
// ---- the day as it was before: New York's true hour, and weather in lots of three hours as fronts come by every few days. The page has it for all who have not asked for the short one (web/config.js)
static float grey(int64_t b) { const double t = double(b); return 1 / (1 + std::exp(-(wave(t / 19, 1) * 6.4f + wave(t / 7, 2) * 2.6f + wave(t / 2.3, 3) * 1.2f))); }      // 0 settled .. 1 a front, about as often each
static int skyAt(int64_t b, float day, int hour) {
    const float g = grey(b), warm = degrees(b, day); if (g > .955f) return warm > 19 && hour >= 12 && hour < 21 ? W_STORM : warm < .5f ? W_SNOW : W_POUR; if (g > .86f) return warm < -.5f ? W_SNOW : warm < 1.5f ? W_FLURRY : W_RAIN; if (g > .81f) return warm < 1 ? W_FLURRY : hour >= 4 && hour < 10 && lot(b, 6) < .3f ? W_FOG : W_MIST;
    return g > .66f ? W_OVERCAST : g > .53f ? W_BROKEN : g > .34f ? W_FAIR : g > .22f ? W_VEIL : W_CLEAR;
}
Moment slowMoment(double utc) {
    const double t = newYork(utc); const int64_t d = int64_t(std::floor(t / 86400)), b = int64_t(std::floor(t / 10800)); const int y = yearOf(d); Moment m; m.day = float(std::min<int64_t>(365, d - daysTo(y, 1, 1) + 1)); m.hour = float((t - double(d) * 86400) / 3600); m.weather = skyAt(b, m.day, int(m.hour));
    if (m.weather <= W_OVERCAST) {      // what was there before: puddles for some hours after rain, snow for two days while it is cold
        for (int k = 1; k <= 2; k++) if (const int was = skyAt(b - k, m.day, (int(m.hour) + 24 - 3 * k) % 24); was == W_RAIN || was == W_POUR || was == W_STORM) { m.weather = W_WET; break; } if (m.weather <= W_FAIR && degrees(b, m.day) < 2.5f) for (int k = 1; k <= 16; k++) if (degrees(b - k, m.day) < 2.5f) { if (skyAt(b - k, m.day, 6) == W_SNOW) { m.weather = W_WHITE; break; } } else break;
    }
    return m;
}
