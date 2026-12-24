// The moon in its true place and phase, and the few stars that the light of the city leaves. Dates are those of 2026, as for the sun in moment.h.
#include "render.h"
#include "moment.h"
static const double DEG = 3.14159265358979 / 180;
static double daysOf(const Moment& m) { return 9496.5 + (std::floor(double(m.day)) - 1) + (double(m.hour) + (summerTime(m.day) ? 4 : 5)) / 24; }      // days since noon of 1 January 2000, universal time
static vec3 fromEquator(double ra, double dec, double n) { double ha = std::fmod(280.46062 + 360.98564737 * n - 73.9626, 360.) * DEG - ra; ha -= 6.28318530718 * std::round(ha / 6.28318530718); return sunOf(float(dec), float(ha)); }
// The largest terms of the moon's motion: right to a fraction of its own width. Seen from the ground it stands up to a degree lower than from the centre of the earth.
vec3 moonAt(const Moment& m, float& phase) {
    const double n = daysOf(m), T = n / 36525, L = (218.3165 + 481267.8813 * T) * DEG, D = (297.8502 + 445267.1115 * T) * DEG, M = (357.5291 + 35999.0503 * T) * DEG, A = (134.9634 + 477198.8676 * T) * DEG, F = (93.2721 + 483202.0175 * T) * DEG;
    const double lam = L + DEG * (6.2888 * sin(A) + 1.2740 * sin(2 * D - A) + .6583 * sin(2 * D) + .2136 * sin(2 * A) - .1851 * sin(M) - .1143 * sin(2 * F) + .0588 * sin(2 * D - 2 * A) + .0572 * sin(2 * D - M - A) + .0533 * sin(2 * D + A) + .0459 * sin(2 * D - M) - .0410 * sin(M - A) - .0347 * sin(D) - .0304 * sin(M + A));
    const double bet = DEG * (5.1282 * sin(F) + .2806 * sin(A + F) + .2777 * sin(A - F) + .1732 * sin(2 * D - F) + .0554 * sin(2 * D - A + F) + .0463 * sin(2 * D - A - F) + .0326 * sin(2 * D + F));
    const double sunL = (280.4665 + 36000.7698 * T) * DEG + DEG * (1.9146 * sin(M) + .0200 * sin(2 * M)), eps = 23.436 * DEG, x = cos(bet) * cos(lam), y = cos(bet) * sin(lam) * cos(eps) - sin(bet) * sin(eps), z = cos(bet) * sin(lam) * sin(eps) + sin(bet) * cos(eps);
    phase = float((1 - cos(bet) * cos(lam - sunL)) / 2); const vec3 d = fromEquator(std::atan2(y, x), std::asin(z), n); const float el = std::asin(d.z) - .0166f * std::cos(std::asin(d.z)), h = std::sqrt(std::max(1e-9f, d.x * d.x + d.y * d.y)); return {d.x / h * std::cos(el), d.y / h * std::cos(el), std::sin(el)};
}
// Right ascension (h), declination (degrees), magnitude
static const float kStars[][3] = {{6.752f, -16.72f, -1.46f}, {14.261f, 19.18f, -.05f}, {18.616f, 38.78f, .03f}, {5.278f, 46.f, .08f}, {5.242f, -8.2f, .13f}, {7.655f, 5.22f, .34f}, {5.919f, 7.41f, .5f}, {19.846f, 8.87f, .76f}, {4.599f, 16.51f, .85f}, {16.49f, -26.43f, 1.f}, {13.42f, -11.16f, .97f}, {7.755f, 28.03f, 1.14f}, {22.961f, -29.62f, 1.16f}, {20.69f, 45.28f, 1.25f}, {10.139f, 11.97f, 1.35f}, {6.977f, -28.97f, 1.5f},
    {7.577f, 31.89f, 1.58f}, {5.419f, 6.35f, 1.64f}, {5.438f, 28.61f, 1.65f}, {5.604f, -1.2f, 1.69f}, {5.679f, -1.94f, 1.74f}, {12.9f, 55.96f, 1.77f}, {11.062f, 61.75f, 1.79f}, {3.405f, 49.86f, 1.79f}, {13.792f, 49.31f, 1.86f}, {5.992f, 44.95f, 1.9f}, {6.629f, 16.4f, 1.92f}, {2.53f, 89.26f, 1.98f}, {2.12f, 23.46f, 2.f}, {.727f, -17.99f, 2.04f}, {13.399f, 54.93f, 2.04f}, {.14f, 29.09f, 2.06f},
    {1.162f, 35.62f, 2.05f}, {5.796f, -9.67f, 2.09f}, {14.845f, 74.16f, 2.08f}, {17.582f, 12.56f, 2.08f}, {2.065f, 42.33f, 2.1f}, {3.136f, 40.96f, 2.12f}, {11.818f, 14.57f, 2.14f}, {.945f, 60.72f, 2.2f}, {20.37f, 40.26f, 2.23f}, {5.533f, -.3f, 2.23f}, {.675f, 56.54f, 2.24f}, {15.578f, 26.71f, 2.23f}, {17.943f, 51.49f, 2.23f}, {.153f, 59.15f, 2.28f}, {11.031f, 56.38f, 2.37f}, {11.897f, 53.69f, 2.44f}};
int starsAt(const Moment& m, vec4 out[48]) {      // direction, light in lux at the ground
    const double n = daysOf(m); int k = 0; for (auto& s : kStars) { const vec3 d = fromEquator(s[0] * 15 * DEG, s[1] * DEG, n); if (d.z < .08f) continue; out[k++] = {d.x, d.y, d.z, 2.5e-6f * std::pow(10.f, -.4f * s[2]) * std::exp(-.28f / d.z)}; } return k;
}
// 2500 cd/m2 at its brightest, three times as much here, like the lamps; the air near the horizon takes most of it
vec4 Daylight::moon() const { if (!on) return {0, 0, 1, 0}; const float el = std::asin(sunAt(m).z) * 180 / PI; if (el >= 0) return {0, 0, 1, 0}; float ph; const vec3 M = moonAt(m, ph); return {M.x, M.y, M.z, M.z < 0 ? 0.f : 7.5e-3f * gain * std::exp(-.32f / std::max(.03f, M.z)) * smoothstep(0, -4, el)}; }
