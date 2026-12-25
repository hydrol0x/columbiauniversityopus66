// People: one skeleton, one set of meshes, clips from motion capture (tools/person). Whoever wants somebody drawn puts a PersonDraw into Renderer::people before frame().
#pragma once
#include "core.h"
struct World; struct Walker; struct Camera; struct Player;
enum PersonBone { PB_PELVIS, PB_SPINE1, PB_SPINE2, PB_SPINE3, PB_NECK, PB_HEAD, PB_LEFT /* clavicle, upper arm, its twist, forearm, its twist, hand, thumb 2, index 2, fingers 2, thigh, calf, foot, ball */ = 6, PB_RIGHT = 19 + 0, PB_BONES = 44 };
int personBone(const char* name);                       // by its name in tools/person/skeleton.py, -1: none
struct Bones { float m[PB_BONES][12]; };                // each bone's matrix, three rows of four: from the pose the meshes are made in to where it is, in metres from the point between the feet, x ahead, y left
enum PersonPart { PP_SUMMER, PP_AUTUMN, PP_WINTER };    // what somebody wears
struct PersonDraw {
    vec3 at, at0; float yaw = 0, yaw0 = 0;              // the point between the feet and where the body looks, now and in the frame before
    Bones now, before; float height = 1;                // height: 1 is 1.75 m
    uint8_t outfit = PP_SUMMER, build = 0, hair = 0; bool noHead = false /* seen through its own eyes: the head only throws a shadow */, bag = false; uint8_t capOn = 0 /* 1 knitted, 2 with a peak, 3 a bicycle helmet */, low = 0 /* 0 trousers, 1 shorts, 2 skirt, 3 skirt and tights, 4 long skirt */; bool hood = true, coat = false /* a plain one of wool, over the pullover */, jacket = false /* open, over the shirt of summer, in the colour of a skirt */, scarf = false, tote = false /* a cloth bag in the left hand */, sling = false /* a bag at the left hip, its strap over the right shoulder */; float wide = 1 /* girth for that height */; uint8_t thing = 0 /* in the right hand: 1 telephone, 2 cup, 3 umbrella */; bool muffs = false /* headphones */; uint8_t beside = 0 /* 1 a bicycle pushed along, 2 a suitcase on wheels, 3 a towel under them: personBeside() */;
    vec3 skin{1, 1, 1}, hairC{1, 1, 1}, top{1, 1, 1}, legs{1, 1, 1}, shoes{1, 1, 1}, bagC{1, 1, 1}, cap{1, 1, 1}, skirt{1, 1, 1}; int folk = -1 /* which of gPeople.all this is */; int face = -1 /* whose own face: a slot of Renderer::setFace, -1 that of the body */; float own = 0 /* 0 to 1, a number of their own */, folds = 0 /* how deep the creases of the clothes are; 0 for the player, whose clothes are looked at from close by */;      // what the colours of the textures are multiplied with; those of cloth are nearly white
};
struct PersonIn { float speed = 0, phase = 0 /* 0 left heel down, .5 right */, time = 0 /* seconds, for standing */, lookYaw = 0, lookPitch = 0 /* of the head against the hips, radians, left and up */; bool back = false; int clip = -1 /* play this one instead, at phase */; float clipW = 1 /* how much of it, the rest is the gait */; int over = -1; float overW = 1 /* a clip whose right arm is laid over the pose: something is held */; int build = 0 /* whose bones: PersonDraw::build */; float stoop = 0 /* how bent the back is, radians */, swing = 1 /* of the arms in walking */, toe = 0 /* the feet turned out in walking, radians */, hang = 0 /* a clip's arms let down to those of plain standing, 0 to 1 */, elbow = 0 /* bent more than recorded, radians */, curl = 0 /* the fingers: 0 as recorded, 1 closed round a handle */; bool laden = false /* the left hand holds a bag: that arm hangs */; };
vec3 personTop(const PersonDraw& d); float personEye(int build);      // the crown of the head as it is now, in the world; the height of the eyes of that body against the player's, at PersonDraw::height 1
void personLoad();                                      // clips and skeleton; called by the renderer, harmless twice
void personPose(const PersonIn& in, Bones& out);        // no state, any thread
vec3 personHand(const Bones& b, int build);      // the middle of the closed right hand, from the point between the feet, x ahead (times PersonDraw::height)
void personTote(Bones& b, int build); void personBeside(Bones& b, float up, float lift, float roll);      // the bicycle or suitcase at the right hand: steepness of the ground, height of its middle over the feet, how far its wheels have turned (radians)
void personRide(Bones& out, int build, float crank, float lean);      // on the delivery bicycle "ebike": see person.cpp
float personStride(float speed);                        // metres in two steps with which feet do not slide: phase += distance / stride
vec3 personSkin(int build);                              // what its skin is multiplied with
int personOf(uint32_t id); void dress(PersonDraw& d, uint32_t id, float warmth, bool wet); float personStep(uint32_t id);      // how long its steps are against those of the clips      // src/wardrobe.cpp: who somebody of the crowd is and what they have on, always the same for the same number
int personBuilds();                                     // how many bodies there are; 0 is the player's, the others come from cast.bin
int personClip(const char* name); float personClipTime(int clip);      // -1: none; seconds of one round
constexpr float FACE_U = .29f, FACE_V = .18f, FACE_S = .64f;      // the window of a head's picture that the picture of a face fills: its corner and size
bool faceLine(const std::string& line, struct Renderer& r);      // "face FILE" and "look JSON" for the last person of such a list, see faces.cpp
bool personLine(const std::string& line, std::vector<PersonDraw>& people, World& w);      // "person ..." in lists of --shots, see person.cpp
struct PeopleCost { bool on = false; int draws = 0, tris = 0, casts = 0; double see = 0, shade = 0; };      // what drawing people costs, in milliseconds of the card; only while a test asks ("cost" in a list of --shots)
extern PeopleCost gPeopleCost;
// The player's own body: reads the Walker once a frame and keeps what it needs from frame to frame.
struct Figure {
    bool show = true, bagOn = true; int outfit = -1 /* PersonPart; -1: what the day of the year asks for */; float day = 0;      // for the settings panel; day 0..364
    PersonDraw d; void step(const Walker& w, float dt); void wear(const PersonDraw& look); /* somebody of the cast with these clothes, this height and girth instead of the player as he was; place and pose in it do not matter */ bool wears() const { return dressed; } void forget() { any = false; } /* the next step belongs to somebody else, or elsewhere */ void begin(float seconds) { any = false; time = seconds; } /* the same, somewhere in the clip of standing: several people do not look about them in step */ bool seen(const Walker&) const { return show && !hidden; }
    float knee(int leg) const;      // its bend in degrees
    vec3 sole(int foot, bool ball, bool before = false) const;      // where the shoe touches the ground: tests measure with it how far feet slide
private:
    PersonDraw worn; bool dressed = false;
    friend int bodyTest(struct Player& me, std::string only);
    struct Foot { vec3 at; float yaw = 0, tw = 0 /* turned against its clip */, clear = 0; vec3 pull /* how far the lock draws the foot from its clip */; vec3 floor{0, 0, 1}, up{0, 0, 1} /* slope under it, and how far it has given in to that */; bool down = false, heel = false, set = false, gone = false, walked = false, ill = false /* stopped where it cannot stay */; float t = 1 /* of a small step on the spot */; vec3 from, off /* by how much it stands aside to be wholly on one tread */; float fromYaw = 0, z = 0, z0 = 0, stay = 0 /* height of the place it stands on */; vec3 goal; float goalYaw = 0 /* of a small step */; } foot[2];
    struct Swing { vec3 at, v; bool on = false; } bag, hair;
    bool any = false, hidden = false, back = false; float time = 0, speed = 0, dir = 0, turn = 0, base = 0, drop = 0, dip = 0, dipV = 0, air = 0, airPhase = 0, crouch = 0, lean = 0, bank = 0, lookYaw = 0, lookPitch = 0, breath = 0, climb = 0; vec3 vel, eye; uint32_t steps = 0;
};
int bodyTest(Player& me, std::string only);      // persontest.cpp: how far soles slide; a list for --walk that begins with "body" or "body jog" does nothing else, with a name it tells of every slip; how many movements failed
