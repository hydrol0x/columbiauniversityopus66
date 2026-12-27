// The birds of the campus and its parks: what they look like (birdbody.cpp, shapes and pictures by tools/birds) and what they do (birds.cpp).
#pragma once
#include "moment.h"
#include <string>
struct Renderer; struct Camera; struct Bvh; struct World;
enum BirdKind { BIRD_STARLING, BIRD_SPARROW, BIRD_PIGEON, BIRD_CROW, BIRD_CARDINAL, BIRD_JAY, BIRD_MOCKINGBIRD, BIRD_YELLOWTHROAT, BIRD_KINDS };
// For the sound: every bird within about 150 m of the eye, also those too far to be drawn; empty when they are switched off
struct BirdNow { int id; /* stays with the bird */ int kind; vec3 p, v; bool flying; int takeoffs; /* +1 each time it leaves the ground or perch */ bool male; bool wary; /* somebody close, or just startled */ };
const std::vector<BirdNow>& birdsNow(); float birdVoice(int id);      // birdVoice: how wide the beak is open for its call, 0 .. 1 (sound)
void birdsBuild(const World& w, const Bvh& col);      // before the meshes are given away: where birds may sit in trees and shrubs, and where they feed
void birdsStep(const Moment& m, vec3 eye, vec3 feet, vec2 vel, float dt); void birdsStill(); void birdsStartle(vec3 at, float far) /* a bang there: who is on the ground or a perch closer than so many metres flies up */;      // once a frame; feet, vel: of the player, below the ground: nobody.  still: nothing moves between two pictures
bool birdsOn(); void birdsSet(bool on); void birdsFresh(); int birdsCount();      // fresh: all over again, always the same for the same place and moment
// ---- the body
enum { BB_BODY, BB_NECK1, BB_NECK2, BB_HEAD, BB_JAW, BB_TAILL, BB_TAILR, BB_LEG /* thigh, shank, foot, toes; left, then right */, BB_WING = BB_LEG + 8 /* arm, forearm, hand; left, then right */, BB_FOLD = BB_WING + 6, BIRD_BONES = BB_FOLD + 2 };
struct BirdBones { float m[BIRD_BONES][12]; };
struct BirdPose {      // metres and radians in the frame of the bird: x ahead, y left, z up from the ground between its feet
    float sink = 0 /* how much lower the body is carried */, shift = 0 /* and how far ahead */, pitch = 0 /* breast up */, roll = 0, bodyYaw = 0; vec3 head /* where the head is carried against how it is modelled */; float headPitch = 0, headYaw = 0, headRoll = 0, jaw = 0, tail = 0 /* up */, fan = 0, tailYaw = 0;
    vec3 foot[2]; float footPitch[2] = {0, 0}, footYaw[2] = {0, 0}, curl[2] = {0, 0}, tuck = 0 /* 1: feet drawn up in flight */; bool open = false /* wings spread */; float lift = 0 /* wings up */, tip = 0 /* the hand bends down against the arm */, bend = 0 /* 0 stretched .. 1 nearly folded */, sweep = 0, twist = 0, shrug = 0 /* folded wings */;
    BirdPose() : foot{{0, 0, 0}, {0, 0, 0}} {}      // feet: against where they stand in the model
};
// The squirrel (squirrels.cpp) is a ninth shape with joints of its own: 0 pelvis, 1 chest, 2 neck, 3 head, 4 tail in seven pieces, 11 thigh, shank, foot left and right, 17 arm, forearm, hand left and right
constexpr int SQUIRREL = BIRD_KINDS;
struct SquirrelPose {      // metres and radians; x ahead, y left, z away from what it stands on
    float ahead = 0, up = 0, pitch = 0 /* breast up */, roll = 0, yaw = 0, bend = 0 /* the chest against the pelvis, up */, bendYaw = 0, neck = 0, neckYaw = 0, head = 0, headYaw = 0, headRoll = 0, tail[7] = {0} /* up, each against the last */, tailYaw[7] = {0}, mouth = 0 /* hands at the mouth 0..1 */, breast = 0 /* or before the breast */;
    float foot[4][5] = {{0}} /* hind left, right, fore left, right: how far from where it stands in the model; pitch, yaw */;
};
void squirrelPose(const SquirrelPose& p, vec3 ahead, vec3 up, BirdBones& out); void squirrelShow(const char* pose, float t, SquirrelPose& p, vec3& ahead, vec3& up);
void squirrelsBuild(const World& w, const Bvh& col); void squirrelsStep(const Moment& m, vec3 eye, vec3 feet, vec2 vel, float dt); void squirrelsFresh(); void squirrelsList(vec3 eye);
struct BirdDraw { vec3 at, at0; float yaw = 0, yaw0 = 0, size = 1; int kind = BIRD_PIGEON, plum = 0 /* of birdPlumages */; bool open = false; BirdBones now, before; };
void birdPose(int kind, const BirdPose& p, BirdBones& out); int birdPlumage(int kind, const char* name); float birdLength(int kind);      // metres from bill to tail as it stands; plumage by its name in tools/birds/plumage.py
vec3 birdFoot(int kind, int side);      // where a foot stands in the model
void birdsLoad(Renderer& r); void birdsSend(Renderer& r, const Camera& c); void birdsSee(Renderer& r, const Camera& c, const vec4 pl[6]); void birdsCast(Renderer& r, const mat4& m, int map);      // called by the renderer
extern double* gAnimalClock; struct AnimalWatch { unsigned q = 0; AnimalWatch(); ~AnimalWatch(); };      // "birds cost": milliseconds of the graphics card for what is drawn while one of these lives
extern std::vector<BirdDraw> gBirdDraws;      // who is there in this frame
void birdShow(int kind, const char* pose, float t, BirdPose& p);      // a pose by its name, for pictures: birds.cpp
extern size_t gBirdsPlaced;      // the first so many of them were put there by a list
vec3 birdJoint(int kind, int bone); vec3 birdBill(int kind);      // where it is in the model
void birdsLine(const std::string& l, const Moment& m, vec3 eye); void birdsStage(const Moment& m, vec3 eye); void birdsFilm(float dt);      // for lists of --shots: see README
bool birdLine(const std::string& l, World& w);      // "bird ..." in lists of --shots
