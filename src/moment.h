// The moment that is shown: day of the year, clock time in New York, weather. Everything that depends on them (sun, sky, lamps, leaves, lawns) asks here.
#pragma once
#include "world.h"
enum Weather { W_CLEAR, W_VEIL, W_FAIR, W_BROKEN, W_OVERCAST, W_WET /* just after rain */, W_MIST, W_FOG, W_RAIN, W_POUR, W_STORM, W_FLURRY, W_SNOW, W_WHITE /* fair, snow on the ground */, W_COUNT };      // high veils, fair-weather clouds, broken grey, closed cloud, after rain; drizzle, fog, light rain, heavy rain, thunderstorm, light snow, heavy snow, after snow
struct Moment { float day = 361, hour = 15.25f; int weather = W_OVERCAST; int was = -1; float way = 1 /* the shared course: the weather before, and how far the sky has gone from that one to this */; float run = -1 /* seconds by which clouds have sailed there; below 0: the clock stands and they go by the hour */; };      // day 1 is 1 January; hour is what a clock on campus shows, summer time included
// The weather of this very moment in numbers, for everything that falls, sways or sounds; it follows the chosen weather within some seconds (src/fall.cpp, stepped once a frame before the picture is drawn).
struct WeatherNow {
    float rain = 0;                 // mm of rain an hour: drizzle .4, light 2.5, heavy 20, storm 35
    float snow = 0;                 // the same for snow, as water: light .8, heavy 4
    float cover = 0;                // snow on open ground, 0 none .. 1 closed;  depth in metres beside it
    float depth = 0;
    float wet = 0;                  // open ground, 0 dry .. 1 running wet; dries by and by
    float fog = 0;                  // 0 none .. 1 one sees some 80 m
    float wind = 2, mean = 2;       // m/s now, with the gust that passes, and without gusts
    float blow = .6f;               // where the wind blows to: radians from +X towards +Y
    int bolts = 0;                  // lightning: goes up by one with every flash; what follows is of the last one. Thunder is due boltDist / 343 seconds later
    float boltDist = 0, boltDir = 0 /* where it stands, radians as blow */, boltAge = 1e9f /* seconds since */, flash = 0 /* its light now, 0..1 */;
};
// Two clocks (campusday.cpp), both from the server's: utc is seconds since 1970, and nothing is sent.
constexpr double CAMPUS_DAY = 1800;      // seconds in which the shared day goes round once
Moment campusMoment(double utc);      // the CAMPUS's: the true date, but a whole day in half an hour, and the weather that all players share at that time
Moment slowMoment(double utc);        // the shared day at its true length: New York's hour, weather in lots of three hours
Moment trueMoment(double utc);        // the TRUE one: date and hour that a clock in New York shows (weather: that of the campus). For everything that is meant for people and not for the sky: "back at four in the morning"
float campusSpeed(double utc);        // how many times faster the campus's clock goes at that time than the true one: about 25 while the sun is low, 45 to 80 else
const WeatherNow& weatherNow(); Moment momentShown();      // fall.cpp
// Direction to the sun in the campus frame (+Y runs 28.85 degrees east of north) after the usual almanac formulas; good to about a tenth of a degree. 2026 for the dates of summer time.
inline bool summerTime(float day) { return day >= 67 && day < 305; }
inline vec3 skyDir(float azN, float el) { const float a = azN - 28.85f * PI / 180; return {std::cos(el) * std::sin(a), std::cos(el) * std::cos(a), std::sin(el)}; }      // azimuth clockwise from true north
constexpr float LAT = 40.8078f * PI / 180;
inline vec3 sunOf(float dec, float ha) {      // declination and hour angle (radians, 0 at noon) to a direction, before the air bends the light
    return skyDir(std::atan2(-std::sin(ha) * std::cos(dec), std::cos(LAT) * std::sin(dec) - std::sin(LAT) * std::cos(dec) * std::cos(ha)), std::asin(std::sin(LAT) * std::sin(dec) + std::cos(LAT) * std::cos(dec) * std::cos(ha)));
}
inline vec2 sunCourse(const Moment& m) {      // declination, hour angle
    const float ut = m.hour + (summerTime(m.day) ? 4.f : 5.f), n = m.day - 1 + ut / 24, g = (357.05f + .98560f * n) * PI / 180, L = (279.89f + .985647f * n) * PI / 180;      // days since the turn of the year, mean anomaly, mean longitude
    const float lam = L + (1.915f * std::sin(g) + .020f * std::sin(2 * g)) * PI / 180, eps = 23.436f * PI / 180, dec = std::asin(std::sin(eps) * std::sin(lam)), ra = std::atan2(std::cos(eps) * std::sin(lam), std::cos(lam));
    float eot = L - ra; eot -= 2 * PI * std::round(eot / (2 * PI)); float ha = (ut - 12) / 12 * PI + eot - 73.9626f * PI / 180; ha -= 2 * PI * std::round(ha / (2 * PI)); return {dec, ha};
}
inline vec3 sunAt(const Moment& m) {
    const vec2 c = sunCourse(m); const float el = std::asin(std::sin(LAT) * std::sin(c.x) + std::cos(LAT) * std::cos(c.x) * std::cos(c.y)), az = std::atan2(-std::sin(c.y) * std::cos(c.x), std::cos(LAT) * std::sin(c.x) - std::sin(LAT) * std::cos(c.x) * std::cos(c.y));
    const float deg = el * 180 / PI, h = std::max(deg, -.9f), q = clampf((-.9f - deg) / 4, 0, 1), lift = 1.02f / std::tan((h + 10.3f / (h + 5.11f)) * PI / 180) / 60 * (1 - q * q * (3 - 2 * q)) /* the formula ends there; cut off at once the sun fell by two thirds of a degree from one moment to the next */; return skyDir(az, el + lift * PI / 180);      // refraction lifts a setting sun by half a degree
}
// What the season has done to the plants: x day / 365, y leaves 0 bare .. 1 full, z autumn 0 green .. 1 turned .. 2 fallen, w blossom 0..1. An average street tree here; single species run
// earlier or later (src/seasons.cpp). Dates read off dated photographs: first leaves about 8 April, full by 12 May, turning from 10 October, most down by 25 November.
inline vec4 yearAt(float day) {
    const float in = smoothstep(96, 134, day), out = smoothstep(305, 334, day), turn = smoothstep(278, 310, day);
    return {day / 365, in * (1 - out), day < 180 ? 0.f : turn + out, smoothstep(94, 106, day) * (1 - smoothstep(118, 134, day))};
}
