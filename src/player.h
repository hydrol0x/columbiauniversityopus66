// The walker: how a person moves over the campus, and where the eye is. What others draw and play (person.*, footsteps) they read from Walker, once a frame.
#pragma once
#include "bvh.h"
#include "world.h"
#include <functional>
struct Camera;
struct Rider {      // somebody carried by a thing (board.cpp and others): where it holds feet, hips and hands. Everything in the world, metres and radians
    bool on = false; vec3 hip /* over what point the hips are; z does not count */, sole[2] /* the middle of the left and the right shoe, at its sole */, hand[2]; float toe[2] = {0, 0} /* where the shoe points */, tip[2] = {0, 0} /* its toes down */, face = 0 /* where the hips point */, chest = 0 /* how much further the chest is turned, to the left */, fore = 0 /* bent forward */, side = 0 /* leaning to its left */, bend = 0 /* metres the hips are lower */, arms[2] = {0, 0} /* lifted to the side */; bool grip = false /* the hands hold on */;
};
struct Walker {
    Rider ride; bool holds = false; vec3 hold[2];      // something in both hands while walking: where the left and the right palm are, in the world (washer.cpp)
    vec3 feet, vel;                      // where the soles are, in metres; how fast they go, metres a second (vel.z in the air)
    float heading = 0, view = 0, pitch = 0;      // radians, 0 looks along +X, anticlockwise: where the hips point, where the eyes look
    float speed = 0;                     // over the ground, metres a second
    float walk = 0, jog = 0, sprint = 0, crouch = 0;     // how much of each: walk + jog + sprint is 0 standing and 1 on the move; crouch 0 upright, 1 down
    enum Stand { GROUND, RISING, FALLING }; Stand stand = GROUND; bool onGround() const { return stand == GROUND; }
    float air = 0;                       // seconds since the ground was left, 0 on it
    bool jumped = false, landed = false; float landSpeed = 0;     // true in the one frame in which it happens; landSpeed (metres a second, downwards) keeps the last value
    float sinceLand = 9, jumpIn = 0;     // seconds since that landing; seconds since the jump was asked for, while the knees still bend, else 0
    float climb = 0;                     // 0, or how far one has come (0..1) in pulling oneself up over an edge of up to 1.3 m, hands on it: about half a second
    bool over = false;                   // that climb goes over a fence or a low wall and down on its other side
    float slope = 0;                     // rise per metre in the direction of travel (of the hips when standing); steps count as the slope of the flight
    vec3 normal{0, 0, 1};                // of the ground
    float step = 0;                      // height of the step taken in this frame, up is positive, 0 on the level
    float phase = 0, stride = 1.4f;      // the walking cycle, 0..1: at 0 the left heel touches down, at .5 the right one; it goes on by distance / stride (metres for two steps)
    int foot = -1;                       // the foot that touches down in this frame: 0 left, 1 right, else -1
    uint32_t footfalls = 0, jumps = 0, landings = 0; bool leftFoot = false;      // the same as counters that only go up, for whoever does not look at every frame; leftFoot: which foot came down last
    enum Tread { FLAT, SLOPE_UP, SLOPE_DOWN, STAIR_UP, STAIR_DOWN };
    struct Footfall { bool left = false; Tread kind = FLAT /* STAIR: a riser lay between this foot and the last, a single kerb too */; float rise = 0, run = 0 /* metres from the last footfall, up and along */, speed = 0 /* m/s */; int mat = M_SIDEWALK /* under that very foot */; vec3 at; } fell;      // the last footfall, new whenever `footfalls` has gone up. On stairs a foot comes down on every tread, running on every second one
    int mat = M_SIDEWALK;                // Mat of the surface underfoot (world.h)
    bool first = true, flying = false;   // first person: the eye is in the head; flying: nobody to be seen or heard
    float eye = 1.63f;                   // height of the eye over the soles, as it is in this frame
    float ground = 0;                    // height of the ground without its steps, for hips and camera; feet.z is the true floor
    float snow = 0;                      // how much higher one stands on deep snow, on what the shoes have pressed together (prints.h), metres
    float sit = 0; vec3 seat;            // more than 0: sits down (sit.cpp), 1 when down; seat: the top of what one sits on, under the hips
    float camera = 0;                    // metres from the camera to the head, 0 in first person: hide the body when it is under about .5
};
// What the player wants, from keys, a gamepad or a script. ahead and aside: -1..1, together no more than 1; fast: Shift, twice in quick succession to sprint; duck: held down to crouch.
struct Intent { float ahead = 0, aside = 0, up = 0; bool fast = false, sprint = false, slow = false, keep = false /* the body goes on looking where it looks: a step back */, jump = false, duck = false; float yaw = 0, pitch = 0; };
// How to walk and to look, for the keys and the settings panel.
struct WalkSet {
    bool third = false;                  // the camera behind the shoulder
    float far = 3.2f;                    // how many metres behind
    bool hurry = false;                  // everything a gear faster, to cross the map: jog, sprint, and 12 m/s
    float even = 0;                      // over 0: this pace and no other, for measured walks
    bool crouch = false; bool fixed = false /* the camera is not his to move now: he looks through his telephone */;
    float sway = 1;                      // motion of the head: 0 none, 1 as in life
    float mouse = 1, fov = 62;           // turning speed of mouse and stick; degrees from the foot to the top of the picture, 45 to 80 (main.cpp gives it to the camera)
    bool flipY = false;
};
struct Steps { float foot = .63f /* where the ankles go, ahead of the hips */, drop = .31f /* how far below the seat the soles stand */, back = .2f /* where the next step begins behind the hips */, rise = .155f /* and how much higher it is; 0: nothing behind to lean on */; };      // of a flight one sits on
struct Perch { vec3 p /* top of the seat, under the hips */, front /* the ground before it */; float yaw = 0; bool tight = false /* a row: one gets up to where one came from */, step = false; Steps on; bool chair = false /* one that is drawn out from a table (inside::Chair) */; vec3 out /* the hips, as it stands when it is out */, by /* the ground beside its back */; };
bool stepsAt(const Bvh& c, vec3 seat, float yaw, Steps& s);      // is that seat a step of a flight that goes down that way? sit.cpp
struct Player {
    World* w = nullptr; Bvh col; bool whole = true; /* false: of `col` only what stands round the gate has come (cook.cpp) */ bool waits = false; /* where one stands nothing of it has come yet */ bool held = false; /* something stands here that cannot be drawn yet */ Walker s; WalkSet set; float tall = 1 /* height of the eyes against those of 1.75 m; what one bumps into stays the same for everybody */; vec3 eyeAt;      // col: what one bumps into; the id of a triangle is its Mat, 255 for unseen ones
    void build(World& w);                                    // collision, from the finished world
    void start(World& w);                                    // the same when `col` is there already (cook.cpp)
    void teleport(float x, float y, float yawDeg, float z = -1e9f /* on the ground */);
    void fly(bool on);
    void shift(vec3 d);                                      // to a place that looks the same (stacks.h): nothing else changes
    void carry(vec3 feet, vec3 vel, bool ground, float duck, float yaw, float pitch, float dt);      // instead of update(): somebody else moves the walker (board.cpp). Whoever gets off goes on with the last speed
    void update(const Intent& in, float dt);                 // moves in steps of 1/120 s whatever the frame rate, and shows the state between the last two
    void look(Camera& c, float dt);                          // puts the camera where the eye is
    float open(vec3 a, vec3 e, float far) const { return sight(a, e, far); }      // how far one sees from a along e
    void zoom(float clicks);                                 // the wheel, or parts of a click from two fingers: away from the head, or back into it
    void nearer();                                           // the key, a wheel of three steps: far, near, first person, and out again to where the wheel last had it, if that was not near
    void behind(bool third);                                 // the key: behind the shoulder, as far as the wheel last had it, or into the head
    bool housed(vec3 p, vec3 e, const Bvh::Hit& h) const;    // is an unseen wall one of a house?
    bool cuts(const Camera& c) const;                        // would the near edge of its picture stand in a wall?
    bool perch(float yaw, Perch& best, const std::function<bool(const Perch&)>& taken = {}) const; bool perchStep(float yaw, Perch& best, const std::function<bool(const Perch&)>& taken = {}) const /* a step of the flight one stands on */; void recline(float how) /* 0..1: how far one who sits on steps leans back, for the eyes */ { sat.lean = how; }
    float draws() const { return sat.on && sat.p.chair ? sat.t : -1; }      // 0..1 how far he is with sitting down on a chair, -1: on none
    void sitDown(const Perch& p); void getUp(); void upAtOnce() /* no seat left: somebody takes the skateboard */; void stepBack() /* somebody else has that seat: back to where one stood, unless one sits already */; bool onChair(const Intent& in, float dt, float& turn); bool rising() const { return sat.on && sat.rise; } void face(float yaw, float dt) /* who stands turns there */; bool sitting(const Intent& in, float dt, float& turn); bool seated() const { return sat.on; }      // sit.cpp
    float asked = 0;                                         // metres the walker would have covered with nothing in the way (tests)
    // the walker's own ground probe and pushing out of walls, also for the robot
    float floorAt(vec3 p, float up, float down) const; float ceilingOver(vec3 p) const; bool shellAt(vec3 p) const; vec3 slide(vec3 p, vec3 d, bool low = false) const; bool freeAt(vec3 p) const; bool openAt(vec3 p) const; bool edgeAhead(vec3 p, vec3 dir, float most, vec3& to) const; bool fenceAhead(vec3 p, vec3 dir, vec3& to) const;
private:
    struct { bool on = false, rise = false, off = false, turns = false /* the view with the body */; float t = 0, yaw = 0, gone = 0, lean = 0, owed = 0 /* by how much the view is still to turn */; Perch p; vec3 from; } sat;
    struct Pose { vec3 p; float lift = 0 /* smooth ground less true ground */, dip = 0 /* knees */, duck = 0, phase = 0, amp = 0 /* how much the head moves */, steep = 0 /* going up steps, 0..1 */, snow = 0 /* Walker::snow, with the little it gives at each step */; } now, last;
    vec3 v, good, mark /* since when one gets nowhere */, edge0, edge1; float ajar = 0 /* seconds for which the way of the camera behind has been free */, aside = 0 /* the same for its place over the shoulder */, climbFor = 1, hump = 0, stay = 0 /* height the camera behind goes by */; float begun = 9 /* metres since setting off */, snowV = 0, snowAt = 0, sinks = 0 /* where snow goes, how deep the shoes go in here */, vz = 0, from = 0, tried = 0, left = 0, clock = 0, fastAt = -9, brisk = 0, buffer = 0, air = 0, sinceTurn = 9, liftV = 0, dipV = 0, aim = 0 /* where lift goes */, rise = 0 /* slope ahead */, tread = 0, tilt = 0, run = 0, cam = 0, back = 3.2f /* as far behind as last chosen */, pull = 0 /* the wheel, turned away from the head but not yet far enough to leave it */; float foot = 0 /* where the feet last stood: a jump makes no wall lower */; int side = 1, treads = 0; float fix = 0; vec3 stepped /* the last footfall */; int each(float sp) const; void footfall(int f, vec3 dir, float sp);
    bool ground = true, any = false, jumpHeld = false, fastHeld = false, dash = false, leapt = false; void tick(const Intent& in, vec3 want, float along); bool step(vec3 d); bool climb(vec3 dir, float least); bool leaves(); void unwedge(float gone, bool trying); void ahead(vec3 dir, float reach); vec3 eye(const Pose& q) const; float sight(vec3 a, vec3 d, float far) const, clear(vec3 a, vec3 d, float far, float r) const; float shoulder = 0, stood = 0 /* seconds at rest */, yawWas = 0, pitchWas = 0, yawV = 0, pitchV = 0; friend int cameraTest(Player& p); friend int bodyTest(Player& p, std::string only);
};
int reachMap(Player& me, float x, float y, vec2 lo, vec2 hi, const char* file);      // where one can walk to, for tools: REACH=file with --walk
void floorOn(const Bvh& b);      // which mesh floorUnder() asks: that of the last Player::build(), or that of a test
inline float landsAt(float phase, float speed) { return speed < 2 ? phase : std::cos(phase * 2 * PI) >= 0 ? 0.f : .5f; }      // where the walking cycle goes on after a jump that began at `phase`: who runs comes down on the foot that is ahead in the air
float floorUnder(vec3 p, float up, float down);      // the floor below p, looked for from so much above it to so much below it; -1e9: none. One ray against the collision mesh.
int moveTest(World& w);                             // speeds, jumps, stairs, walls and frame rates on a test floor of its own (movetest.cpp); how many failed
int cameraTest(Player& p);                         // follows the walker over the real campus: does the camera behind the shoulder ever look through a wall?
int sitTest(const World& w, Player& me);      // sit.cpp
