// Any day, any hour, any weather: turns a Moment into the light of the renderer (a Preset made on the spot) and draws its sky on the graphics card. See src/daylight.cpp.
#pragma once
#include "gl.h"
#include "moment.h"
#include <vector>
struct Renderer; struct SkyMap;
const char* weatherName(int w); int weatherId(const char* s);      // "clear", "veil", "fair", "broken", "overcast", "wet", "mist", "fog", "rain", "pour", "storm", "flurry", "snow", "white"
std::string momentName(const Moment& m);                              // "September 25, 6:56 pm, thin high clouds"
bool parseMoment(const char* s, Moment& m);                           // at:0925-1856:veil
int starsAt(const Moment& m, vec4 out[48]); vec3 moonAt(const Moment& m, float& phase);                           // direction as sunAt; phase: 0 new, 1 full
struct Daylight {
    Moment m; bool on = false; struct Air { float v[34] = {0}; } wx, wxTo;      // the state of the air now and where it is going
    void set(Renderer& R, const Moment& to, bool snap); void step(Renderer& R, float dt); bool slowly = false, leaps = false /* the clock that all share has gone on by a leap (the wait at the door, a page that slept): the air of that moment and its light are there at once, as its hour and its sun are */; float since = 0, visTo = 1; Moment (*future)(double ahead) = nullptr;      /* the course that everybody shares: the moment so many seconds from now. While it is set the sky is worked out ahead of time (course) */ bool runs() const { return on && future && path.stage > 0; } void picture(Renderer& R, struct SkyMap& s) /* the whole sky read back, for the tracer in bake.cpp */; GLuint tex() const { return fine ? tHi : tLo; }
    vec3 shade{1, 1, 1}; float phone = 0, down = 0, night = 0, closed = 0, mist = 0 /* on the river */;      // what a telephone takes from the blue of the shade; 1: its camera, 0: that of the film of the walk
    float visible = 1, rooms = 1;                                                // share of the sunlight that finds its way through the clouds
    void soon(double ahead, bool& lamps, bool& sun) const;      // will lamps burn, will the sun shine, so many seconds from now? Only while the clock runs, and only as well as the weather is known
    float burn() const;      // 0..1: how far the lamps have warmed up
    float dim() const { return std::log2(gain); } vec4 moon() const /* where it stands, how bright (nightsky.cpp) */; vec3 skyP[5], lobeAt{0, 0, 1} /* brightness of the sky by height: a + b z + c z z; the bright part round the sun: what a surface facing it gets, / pi, and from where */; float lobeSun = 0; vec3 disc{0, 0, 0}, bounce{1, 1, 1};
private:
    bool ready = false, dirty = false, fine = false; vec3 drift{0, 0, 0} /* metres the low clouds have gone since the clock stands */; size_t sailed = 0; static const int PIECES = 512, FADES = 24; int drawn = PIECES /* tiles of the next sky that are done; below 0: waits */, faded = FADES; GLuint tNew = 0, fNew = 0; struct Held { Moment m; Air wx; vec3 drift, city, blue; float gain, night, down, phone, visible; } held; void hold() /* and back again */; int wLo = 1024, wHi = 4096; float hazeDone = -1, lowDone = -1; GLuint tTr = 0, tMs = 0, tAir = 0, tNoise = 0, tLo = 0, tHi = 0, tSm = 0, t1 = 0, fTr = 0, fMs = 0, fAir = 0, fLo = 0, fHi = 0, fSm = 0, pbo[3] = {0, 0, 0}; int asked[3] = {-1, -1, -1}, tickNo = 0; float sentVis = 1;
    // The shared course: skies for moments a few seconds apart, each worked out before its time has come, and between two of them everything goes over in a straight line. sky: the two that are shown, a and b, and n, on which the drawing goes on
    struct Path { int stage = 0 /* 0 the usual way, until the first sky stands; 1 a new one may begin; 2 its light is being read back; 3 it is drawn; 4 it waits for its time */, a = 0, b = 1, n = 2, tick = 0, many = 2; double ran = 0, t[3] = {0, 0, 0}, every = 4; bool lies = false; float beat = 0 /* how far the round of lay() has come, 0 to ROUND */; float w = 0, lag = 0 /* seconds by which the clock is behind, for it stood while the first sky was drawn */; GLuint sky[3] = {0, 0, 0}, fb[3] = {0, 0, 0}; std::vector<float> row[3]; } path;
    bool course(Renderer& R, float dt); void lay(Renderer& R, int from, int to); void airOf(const Moment& q, Air& a) const;
    void row(Renderer& R, float* v, bool put); void work(Renderer& R, float dt); std::vector<float> aims, shown;
    void init(Renderer& R); void test(Renderer& R); float through() const, bankAt(vec3 d) const; void look(Renderer& R); void air(Renderer& R); void clouds(Renderer& R, GLuint fb, int w, int h, float alpha, float seed, bool light); void readback(Renderer& R, const float* px, float k); void uniforms(Renderer& R, GLuint prog); float gain = 1, warm = 1; vec3 sunTop, city; vec3 blue{1, 1, 1};      // the clear sky as a telephone draws it
};
