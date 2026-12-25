// The day that everybody in the online game shares: the true date and hour of New York, from the clock of the server, and a weather that follows from the hour by a fixed rule. So everybody sees the same sky without a word being sent.
#include "moment.h"
#include <algorithm>
#include <cmath>
static int64_t daysTo(int y, int m, int d) { y -= m <= 2; const int64_t era = (y >= 0 ? y : y - 399) / 400; const int64_t yoe = y - era * 400, doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1; return era * 146097 + yoe * 365 + yoe / 4 - yoe / 100 + doy - 719468; }      // days since 1 January 1970
static int yearOf(int64_t day) { int y = 1970 + int(day / 365.2425); while (daysTo(y, 1, 1) > day) y--; while (daysTo(y + 1, 1, 1) <= day) y++; return y; }
static int64_t sunday(int y, int m, int nth) { const int64_t d = daysTo(y, m, 1); return d + (3 - d % 7 + 7) % 7 + 7 * (nth - 1); }      // 1 January 1970 was a Thursday
static double newYork(double utc) { const int y = yearOf(int64_t(std::floor((utc - 5 * 3600) / 86400))); const double a = double(sunday(y, 3, 2)) * 86400 + 7 * 3600, b = double(sunday(y, 11, 1)) * 86400 + 6 * 3600; return utc - (utc >= a && utc < b ? 4 : 5) * 3600; }      // summer time since 2007: from the second Sunday of March to the first of November, at two o'clock
// ---- the weather: how unsettled it is runs up and down as fronts come by every few days, in lots of three hours; how cold it is decides between rain and snow
static float lot(int64_t n, uint32_t what) { uint64_t h = uint64_t(n) * 0x9E3779B97F4A7C15ull + what * 0xD1B54A32D192ED03ull; h ^= h >> 31; h *= 0xBF58476D1CE4E5B9ull; h ^= h >> 27; h *= 0x94D049BB133111EBull; h ^= h >> 31; return float(double(h >> 11) / 9007199254740992.0); }
static float wave(double t, uint32_t what) { const double f = std::floor(t); const float k = float(t - f), s = k * k * (3 - 2 * k); return lot(int64_t(f), what) * (1 - s) + lot(int64_t(f) + 1, what) * s - .5f; }
static float grey(int64_t b) { const double t = double(b); return 1 / (1 + std::exp(-(wave(t / 19, 1) * 6.4f + wave(t / 7, 2) * 2.6f + wave(t / 2.3, 3) * 1.2f))); }      // 0 settled .. 1 a front, about as often each
static float degrees(int64_t b, float day) { return 12.6f - 13.2f * std::cos((day - 24) * 2 * 3.14159265f / 365.25f) + 13 * wave(double(b) / 27, 4) + 5 * wave(double(b) / 9, 5); }      // mean of a day in Central Park, and spells of cold and mild air
static int skyAt(int64_t b, float day, int hour) {
    const float g = grey(b), warm = degrees(b, day); if (g > .955f) return warm > 19 && hour >= 12 && hour < 21 ? W_STORM : warm < .5f ? W_SNOW : W_POUR; if (g > .86f) return warm < -.5f ? W_SNOW : warm < 1.5f ? W_FLURRY : W_RAIN; if (g > .81f) return warm < 1 ? W_FLURRY : hour >= 4 && hour < 10 && lot(b, 6) < .3f ? W_FOG : W_MIST;
    return g > .66f ? W_OVERCAST : g > .53f ? W_BROKEN : g > .34f ? W_FAIR : g > .22f ? W_VEIL : W_CLEAR;
}
Moment campusMoment(double utc) {
    const double t = newYork(utc); const int64_t d = int64_t(std::floor(t / 86400)), b = int64_t(std::floor(t / 10800)); const int y = yearOf(d); Moment m; m.day = float(std::min<int64_t>(365, d - daysTo(y, 1, 1) + 1)); m.hour = float((t - double(d) * 86400) / 3600); m.weather = skyAt(b, m.day, int(m.hour));
    if (m.weather <= W_OVERCAST) {      // what was there before: puddles for some hours after rain, snow for two days while it is cold
        for (int k = 1; k <= 2; k++) if (const int was = skyAt(b - k, m.day, (int(m.hour) + 24 - 3 * k) % 24); was == W_RAIN || was == W_POUR || was == W_STORM) { m.weather = W_WET; break; } if (m.weather <= W_FAIR && degrees(b, m.day) < 2.5f) for (int k = 1; k <= 16; k++) if (degrees(b - k, m.day) < 2.5f) { if (skyAt(b - k, m.day, 6) == W_SNOW) { m.weather = W_WHITE; break; } } else break;
    }
    return m;
}
