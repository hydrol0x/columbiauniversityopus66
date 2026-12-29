// Bounce light for any sun (bounce.cpp). The light that walls and ground throw back is a sum: of the sun's from wherever it stands, of the sky's and of the lamps'. Each is baked once at strength one
// (morningside --bake basis), the sun's from 21 places on its courses over the year; shaders/bounce.frag adds them up in the strengths of the moment into the two volumes that the lighting reads.
#pragma once
#include "moment.h"
constexpr int SUN_DEC = 3, SUN_HOUR = 7, SUNS = SUN_DEC * SUN_HOUR;
constexpr float SUN_T[SUN_HOUR] = {-.92f, -.62f, -.31f, 0, .31f, .62f, .92f};      // share of the way from noon to sunrise or sunset
constexpr float BASE_SUN = 10, BASE_LAMPS = .05f;      // strengths used while baking: klux square to the sun, LAMPS
inline float sunsetHour(float dec) { return std::acos(clampf(-std::tan(LAT) * std::tan(dec), -1, 1)); }
inline vec3 sunPlace(int k) { const float dec = (k / SUN_HOUR - 1) * 23.4f * PI / 180; return sunOf(dec, SUN_T[k % SUN_HOUR] * sunsetHour(dec)); }
inline void sunShares(const Moment& m, int id[4], float w[4]) {      // the four places around the sun and their shares
    const vec2 c = sunCourse(m); const float d = clampf(c.x / (23.4f * PI / 180) + 1, 0, SUN_DEC - 1.0001f), t = c.y / sunsetHour(c.x); int i = int(d), j = 0; while (j < SUN_HOUR - 2 && t > SUN_T[j + 1]) j++; const float a = d - i, b = clampf((t - SUN_T[j]) / (SUN_T[j + 1] - SUN_T[j]), 0, 1);
    for (int k = 0; k < 4; k++) { id[k] = (i + (k >> 1)) * SUN_HOUR + j + (k & 1); w[k] = ((k >> 1) ? a : 1 - a) * ((k & 1) ? b : 1 - b); }
}
struct Renderer; typedef unsigned int GLuint;
struct Bounce {
    bool have();                                   // are the files there?
    void enter(Renderer& R); void leave(Renderer& R);      // take over the renderer's volumes for any hour, give them back
    void aim(Renderer& R, const Moment& m, vec3 sun, vec3 sky, vec3 lamps);      // wanted from now on: sunlight square to the beam (klux), light of the sky on open ground / pi, LAMPS
    void step(Renderer& R, int slices);            // work through a part of the volumes; the finished pair replaces the one in use
    float wanted(int c) const { return (&cSky.x)[c]; } float used(int c) const { return (&inUse.x)[c]; } int left() const { return busy || again || bit.slot >= 0 ? dim[0][2] + dim[1][2] - (busy ? at : 0) : 0; }      // the sky's part as it was asked for last, and in what is shown; slices still to do
    void renew() { again = true; }                  // something else that goes into the sum has changed (canopy.cpp)
    void arrived(Renderer& R);                     // browser: some more of the light has come (web/loader.js: hourNeeds)
    bool on = false, busy = false, turned = false; vec3 was{1, 1, 1};      // turned: a new pair has just come into use; was: how strong the sky's light in the old one was against it
private:
    struct Part { std::vector<uint8_t> raw; std::vector<uint32_t> cell; int n[3] = {0, 0, 0}; size_t at = 0; } part[2]; int lampsAre = 0 /* 1 at half the resolution, 2 whole */; float lampFit[2][2] = {{1, 1}, {1, 1}}; void lampsIn(Renderer& R); void lampsSent(Renderer& R, const struct Volume (&v)[2], const GLuint (&t)[2][2], int whole); int lampBit = -1; bool lampsBit(Renderer& R, bool drop = false); int found = -1, place[4] = {-1, -1, -1, -1}, front = 0, at = 0, dim[2][3]; bool again = false, first = true;
    GLuint sunB[2][4] = {}, sunD[2][4] = {}, still[2][2][2] = {} /* sky, lamps */, out[2][2][2] = {} /* pair, grid, light and lean */, fbo = 0, plain = 0 /* no leaves */; float share[4] = {0, 0, 0, 0}, wShare[4]; vec3 cSun, cSky, cLamps, inUse{0, 0, 0}, wSun, wSky, wLamps; Moment mom, wMom; double rest = 0; void begin(Renderer& R, bool whole); void put(int slot, int place); struct Bit { int slot = -1, place = -1, g = 0, sent = 0; size_t i = 0; std::vector<uint8_t> one, D; std::vector<uint32_t> B; } bit; void putBit();      // the same, some milliseconds in a picture: while the clock runs another place of the sun comes in every minute or two
    void pair(int k, bool there);      // pair: one of the two is made or let go. While the light stands still only one of them is there
};
