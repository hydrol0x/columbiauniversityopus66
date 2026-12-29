// The others who are in the world over the internet (docs/ONLINE.md): players, shown a moment behind the clock of the server so that their way between two messages is known; those who have logged out and walk on by themselves
// (stroll.h); name tags; and what the page in the browser wants of the walker. The page speaks to it through the C functions at the end of online.cpp; nothing here knows of the browser, tests use the same doors.
#pragma once
#include "stand.h"
#include "person.h"
#include "player.h"
#include "render.h"
#include "stroll.h"
#include "life.h"
#include <map>
#include <memory>
struct Others {
    enum State : uint8_t { GROUND, RISING, FALLING, STAND = 3, DUCK = 4, FIRST = 8, SITS = 16 /* on a bench: the place is then the top of the seat */ };
    struct Sample { double t = 0; vec3 p; float heading = 0, view = 0, pitch = 0, speed = 0; uint8_t state = GROUND; bool leap = false /* got here without walking */; double real = 0 /* t as it came */; };
    struct Now { vec3 p, v; float heading = 0, view = 0, pitch = 0, speed = 0; uint8_t state = GROUND; };
    struct Shown { Bones bones, from; float mix = 0, dz = 0; int how = 0 /* 1 a Figure, 2 a pose of the clips */; int age = 0; vec3 at; float yaw = 0; bool still = false; float rest = 0, stood = 0 /* as in Figure */, phone = 0; stances::Stance stance, sat; };
    // What the page says of a voice, every 21 ms: loudness, and how much of it lies low, in the middle and high. A picture takes the loudest since the last one: where pictures come seldom the sound has often just run out when the next is drawn, and by the last word alone every mouth stayed shut
    struct Told { float last[4] = {0}, most[4] = {0}; double at = -9; bool seen = true; void hear(const float* b, double t) { const bool more = seen || b[0] >= most[0]; for (int k = 0; k < 4; k++) { last[k] = clampf(b[k], 0, 1); if (more) most[k] = last[k]; } seen = false; at = t; } bool on(double t) const { return t - at < (seen ? .2 : 2); } void taken() { for (int k = 0; k < 4; k++) most[k] = last[k]; seen = true; } };
    struct Guest {
        int id = 0; PersonDraw look; bool dressed = false, away = false, tested = false; Stroll::Who who; Stroll::Leg leg, next; Stroll::At walk; std::vector<Sample> way; Now is; vec3 off /* what is left of a wrong guess */; double woke = -1; Walker w; vec3 p; float d2 = 1e18f, yaw = 99 /* not known yet */, glance = 0; vec2 dodge{0, 0}; int figure = -1; std::unique_ptr<Shown> show; float seen = 0 /* opacity of the tag before it fades with the way */; bool open = false /* the last look at them was free */; bool asked = false, drawn = false; int trod = 0 /* the foot that came down last */; vec3 top;
        std::vector<uint8_t> face; std::vector<int8_t> shape; int slot = -1; bool sent = false;
        float voice = 0 /* how loud they speak at this moment, 0 .. 1; ask speaks() */, wall = -1 /* what stands between their mouth and my ear, see hear(); -1: not looked yet */; double voiceAt = -9, wallAt = -9; Told told; Lips lips; struct Heed { int who = -1; vec3 at; float level = 0, since = 0, eyes = 0, head = 0; double look = -9; bool free = false; } heed; /* whom they look at because somebody speaks */ float talks = 0; double said = -9;      // how loud, and how much of it lies low, in the middle and high; what the lips make of it
    };
    std::map<int, Guest> all; Stroll stroll; const Bvh* col = nullptr; double now = 0 /* the server's clock in this frame */; int most = 100 /* rows for them in Renderer::people */, close = 8 /* so many are walked by the full gait with feet that stay where they stand */; float late = .16f /* so far behind the server's clock they are shown */;
    std::vector<uint8_t> face; std::vector<int8_t> shape; bool faceSent = false;      // the player's own
    void begin(const Bvh& col, const std::string& nav);  // before the first step; nav: the map of the campus paths
    bool open();                                          // reads that map, which otherwise happens when the first wanderer comes
    void clock(double unixNow, double here);              // here: seconds of this computer's own clock, as in step()
    void look(int id, const PersonDraw& d); void move(int id, Sample s, double here); void away(int id, double since, vec3 p, float heading); void gone(int id); void giveFace(int id, const uint8_t* rgba, const int8_t* shape);      // id 0: the player's own
    void step(double here, float dt, const Walker* me, const Camera& eye);      // where everybody is
    void draw(const Camera& eye, float dt, std::vector<PersonDraw>& to, bool still = false);      // still: nothing moves between two pictures
    void faces(Renderer& r, std::vector<PersonDraw>& to, int mine);      // the nearest of those who have one get a place for it on the graphics card. After draw(); mine: which of them is the player, -1 none
    const std::vector<float>& tags(const Camera& c, float aspect, float high /* of the picture, in pixels */, float dt, const PersonDraw* mine, float behind /* metres from the camera to the player's head */);      // see on_tags in docs/ONLINE.md
    vec3 spawn(const Player& me, float x, float y, bool spread) const;      // a free place there, or anywhere on that part of College Walk
    vec3 wander(const Stroll::Who& w, float* yaw);        // where a logged-out character is now
    bool any() const { return timed || !all.empty(); } bool clocked() const { return timed; }
    vec3 mouth(const Guest& g) const;                     // where they speak from
    float speaks(int id, double here) const;              // for lips: how loud the voice of this player is at this moment, 0 silent .. 1. Id 0: the player's own. Who has logged out never speaks
    float hear(int id, float loud, vec3 ear, double here);      // this player speaks so loud. -> between(), a little old perhaps; -1 nobody of that number is here
    float between(vec3 ear, vec3 mouth) const;            // what a voice has to get through: 0 nothing .. .4 round a corner .. .7 one wall or a shut door .. 1 more than that
    void sound(int id, const float* b, double here);       // the four numbers for the lips, as often as the page has them
    float own = 0; Told ownTold; double ownAt = -9; Lips ownLips; Guest::Heed ownHeed; float ownTalks = 0, ownYaw = 0; double ownSaid = -9; void listen(const Camera& eye, float dt); /* who looks at whom */ void heeds(Guest::Heed& h, int id, vec3 eyes, float yaw, bool speaks, float dt); struct Voice { int id; vec3 at; float level; }; std::vector<Voice> voices; std::vector<std::pair<int, vec3>> ears; vec3 mine{0, 0, -99}; /* the eyes of the player */                     // the player's own voice
    float behind() const { return std::max(.04f, std::min(.40f, late - took)); } /* so long after a message has come what it says is shown: out.h draws things of the same moment */ static Now between(const Guest& g, double t); Now shownNow(const Guest& g) const { return between(g, now - late); }
    const std::vector<int>& drawn() const { return drawnAs; }
private:
    bool timed = false; double off_ = 0, aim_ = 0; float lateTo = .16f, jitter = .03f, took = .03f /* from the server's word to here, on the average */; int turn = 0; std::string navFile; std::unique_ptr<Nav> own_; const Nav* nav = nullptr; std::vector<Figure> figs; std::vector<int> owner; std::vector<std::pair<float, Guest*>> order; std::vector<float> out; std::vector<int> drawnAs; struct Slot { int id = -1; }; std::vector<Slot> slots;
    void drive(Guest& g, const Now& n, float dt, bool first); void walkOn(Guest& g, bool plan, int& budget, float dt); bool free_(vec3 eye, vec3 p) const;
};
extern Others gOthers;
namespace online {      // between the page and the game
struct Game { Player* me; Camera* aim; Camera* shown; Renderer* r; Figure* body; void (*go)(float x, float y, float yawDeg); void (*size)(int& w, int& h) /* of the window, in the page's pixels */; bool (*mouse)(bool take) /* false: lets go of it, and says whether it was held */; };
void begin(const Game& g);
bool on();                                               // the page has a server: the world does not stop for a menu
bool keys();                                             // false: they belong to the page
bool touched();                                          // fingers steer: the canvas is not to catch the mouse
bool thumbs();                                           // there is no keyboard: no words about keys on the picture, and the page has a button for what the key E does
bool use();                                              // that button was pressed; tells it once
int hands();                                             // the button of a hand that is down: 1 wave, 2 point, 4 clap, 8 come here
bool zooming(); float pinch();                           // the page's button for the long lens is on; two fingers since the last time, as clicks of a wheel
void input(Intent& in, Camera& aim, bool flip, float zoom = 1);
void frame(double here, float dt, bool still = false);   // after the walker, their body and the camera have moved and their body is in Renderer::people
// for tests (online_test.cpp): others who are played by a script. They need the walls (Player::build), which a list with the word "act" has
bool line(const std::string& l, Player& me, Figure& body);             // "online ..." in lists of --shots and scripts of --film
void pass(const Camera& c, const Walker* me, float dt, std::vector<PersonDraw>& to);      // their time goes on by dt; those who are to be seen into `to`
void stage(Renderer& r, const Camera& c, int W, int H, const char* name);      // the same for a single picture, after a second and a half of walking; prints the name tags in it
}
int onlineTest();                                // ONLINETEST=1 (online_test.cpp): needs no world; how many failed
