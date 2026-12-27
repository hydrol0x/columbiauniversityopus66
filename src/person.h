// People: one skeleton, one set of meshes, clips from motion capture (tools/person). Whoever wants somebody drawn puts a PersonDraw into Renderer::people before frame().
#pragma once
#include "core.h"
struct World; struct Walker; struct Camera; struct Player;
enum PersonBone { PB_PELVIS, PB_SPINE1, PB_SPINE2, PB_SPINE3, PB_NECK, PB_HEAD, PB_LEFT /* clavicle, upper arm, its twist, forearm, its twist, hand, thumb 2, index 2, fingers 2, thigh, calf, foot, ball */ = 6, PB_RIGHT = 19 + 0, PB_BONES = 44 };
int personBone(const char* name);                       // by its name in tools/person/skeleton.py, -1: none
struct Bones { float m[PB_BONES][12]; };                // each bone's matrix, three rows of four: from the pose the meshes are made in to where it is, in metres from the point between the feet, x ahead, y left
enum PersonPart { PP_SUMMER, PP_AUTUMN, PP_WINTER };    // what somebody wears
enum TopStyle : uint8_t { TEE_PLAIN = 0, TEE_PRINT, TEE_STRIPES, TOP_CREW = 0, TOP_LETTERS, TOP_HOODIE, TOP_DENIM, TOP_CHECK, TOP_ZIP };      // pictures of the cast's tops, in the order of tools/person/wear.py
struct PersonDraw {
    vec3 at, at0; float yaw = 0, yaw0 = 0;              // the point between the feet and where the body looks, now and in the frame before
    Bones now, before; float height = 1;                // height: 1 is 1.75 m
    uint8_t outfit = PP_SUMMER, build = 0, hair = 0; bool noHead = false /* seen through its own eyes: the head only throws a shadow */, bag = false, bagDown = false /* the backpack stands beside them: personBagDown() */; uint8_t capOn = 0 /* 1 knitted, 2 with a peak, 3 a bicycle helmet */, low = 0 /* 0 trousers, 1 shorts, 2 skirt, 3 skirt and tights, 4 long skirt, 5 wide trousers, 6 leggings */; bool hood = true, vest = false /* no sleeves */, coat = false /* a plain one of wool, over the pullover */, jacket = false /* open, over the shirt of summer, in the colour of a skirt */, scarf = false, tote = false /* a cloth bag in the left hand */, sling = false /* a bag at the left hip, its strap over the right shoulder */; float wide = 1 /* girth for that height */; uint8_t style = 0, over = 0 /* which picture the top has, and the open jacket: TopStyle */; bool denim = false /* the trousers */; uint8_t thing = 0 /* in the right hand: 1 telephone, 2 cup, 3 umbrella */; bool muffs = false /* headphones */; uint8_t beside = 0 /* 1 a bicycle pushed along, 2 a suitcase on wheels, 3 a towel under them: personBeside() */;
    vec3 skin{1, 1, 1}, hairC{1, 1, 1}, top{1, 1, 1}, legs{1, 1, 1}, shoes{1, 1, 1}, bagC{1, 1, 1}, cap{1, 1, 1}, skirt{1, 1, 1}; int folk = -1 /* which of gPeople.all this is */; uint8_t face = 0 /* a head of its own out of assets/person/face (face.cpp) instead of the one of the body: 1 the plain model, 2 and more: who (faceOf); 128 on top of it: in grey */; float mien[52] = {0} /* its expressions, 0 to 1, in the order of faceShape() */; vec2 gaze{0, 0} /* of the eyes against the head, radians, left and up */; float own = 0 /* 0 to 1, a number of their own */, folds = 0 /* how deep the creases of the clothes are; 0 for the player, whose clothes are looked at from close by */;      // what the colours of the textures are multiplied with; those of cloth are nearly white
};
struct PersonIn { float speed = 0, phase = 0 /* 0 left heel down, .5 right */, time = 0 /* seconds, for standing */, lookYaw = 0, lookPitch = 0 /* of the head against the hips, radians, left and up */; bool back = false; int clip = -1 /* play this one instead, at phase */; float clipW = 1 /* how much of it, the rest is the gait */; int over = -1; float overW = 1 /* a clip whose right arm is laid over the pose: something is held */; int build = 0 /* whose bones: PersonDraw::build */; float stoop = 0 /* how bent the back is, radians */, swing = 1 /* of the arms in walking */, toe = 0 /* the feet turned out in walking, radians */, hang = 0 /* a clip's arms let down to those of plain standing, 0 to 1 */, elbow = 0 /* bent more than recorded, radians */, curl = 0, curlL = 0 /* the fingers of the right and the left hand: 0 as recorded, else from open to 1, closed round a handle */; bool laden = false /* the left hand holds a bag: that arm hangs */, under = false /* a bag hangs from the left shoulder: that arm goes round it */, mirror = false /* the clip with left and right changed */, grip = false /* the right hand, wherever it is, holds a telephone */; int overL = -1; float overLW = 1 /* the same for the left arm */;
    float swingL = -1 /* of the left arm, less than none: as the right one */, close = 0 /* the arms nearer to the body, radians */, slope = 0, slant = 0 /* shoulders let down; the right one more than the left */, sway = 0 /* of the hips in walking, radians */, bob = 0 /* up and down in walking, metres */, wide = 0 /* the feet set farther apart, metres */, twist = 0 /* of the shoulders against the hips in walking, radians */, tilt = 0 /* of the head to its left */; };
void personManner(PersonIn& in, const PersonDraw& d, uint32_t id);      // how the one with this number holds themselves and walks, in what they have on: after dress(), src/wardrobe.cpp
void personLoad();                                      // clips and skeleton; called by the renderer, harmless twice
void personPose(const PersonIn& in, Bones& out);        // no state, any thread
vec3 personHand(const Bones& b, int build);      // the middle of the closed right hand, from the point between the feet, x ahead (times PersonDraw::height)
void personTote(Bones& b, int build, bool up = false); inline bool toteUp(uint32_t id) { return hashf(int(id), 190) < .7f; }      // its handles over the left shoulder, as most have them, else in the hand
 void personBagDown(Bones& b, int build, int side, uint32_t id);      // of somebody who sits: left 1 or right -1
 void personBeside(Bones& b, float up, float lift, float roll);      // the bicycle or suitcase at the right hand: steepness of the ground, height of its middle over the feet, how far its wheels have turned (radians)
void personRide(Bones& out, int build, float crank, float lean);      // on the delivery bicycle "ebike": see person.cpp
float personStride(float speed);                        // metres in two steps with which feet do not slide: phase += distance / stride
vec3 personSkin(int build);                              // what its skin is multiplied with
int personOf(uint32_t id); void dress(PersonDraw& d, uint32_t id, float warmth, bool wet); float personStep(uint32_t id);      // how long its steps are against those of the clips      // src/wardrobe.cpp: who somebody of the crowd is and what they have on, always the same for the same number
int faceOf(const char* who, vec3* skin = nullptr);      // number for PersonDraw::face of somebody by name (assets/person/face/people.txt), 0: nobody; and the colour of the skin, linear (face.cpp)
int faceFor(bool woman, bool old, uint32_t id, vec3* skin = nullptr);      // the same for somebody of the crowd, out of assets/person/face/crowd.txt; 0: no such head, keep that of the body
vec3 personArms(int build, vec3 skin);      // what the arms and hands of a body are multiplied with to have this colour
int faceShape(const char* arkit);      // number of an expression by ARKit's name, -1: none (face.cpp)
int personBuilds();                                     // how many bodies there are; 0 is the player's, the others come from cast.bin
int personClip(const char* name); float personClipTime(int clip);      // -1: none; seconds of one round
bool personLine(const std::string& line, std::vector<PersonDraw>& people, World& w);      // "person ..." in lists of --shots, see person.cpp
struct PeopleCost { bool on = false; int draws = 0, tris = 0, casts = 0; double see = 0, shade = 0; };      // what drawing people costs, in milliseconds of the card; only while a test asks ("cost" in a list of --shots)
extern PeopleCost gPeopleCost;
// The player's own body: reads the Walker once a frame and keeps what it needs from frame to frame.
struct Figure {
    bool show = true, bagOn = true; int outfit = -1 /* PersonPart; -1: what the day of the year asks for */; float day = 0;      // for the settings panel; day 0..364
    PersonDraw d; void step(const Walker& w, float dt); bool seen(const Walker&) const { return show && !hidden; }
    float knee(int leg) const;      // its bend in degrees
    vec3 sole(int foot, bool ball, bool before = false) const;      // where the shoe touches the ground: tests measure with it how far feet slide
private:
    void dressed(const Walker& w); void seated(const Walker& w, float dt); void riding(const Walker& w, float dt);
    friend int bodyTest(struct Player& me, std::string only);
    struct Foot { vec3 at; float yaw = 0, tw = 0 /* turned against its clip */, clear = 0; vec3 pull /* how far the lock draws the foot from its clip */; vec3 floor{0, 0, 1}, up{0, 0, 1} /* slope under it, and how far it has given in to that */; bool down = false, heel = false, set = false, gone = false, walked = false, ill = false /* stopped where it cannot stay */; float t = 1 /* of a small step on the spot */; vec3 from, off /* by how much it stands aside to be wholly on one tread */; float fromYaw = 0, z = 0, z0 = 0, stay = 0 /* height of the place it stands on */; vec3 goal; float goalYaw = 0 /* of a small step */; } foot[2];
    struct Swing { vec3 at, v; bool on = false; } bag, hair;
    bool any = false, hidden = false, back = false; float idling = 0 /* 0 to 1: stands about with the weight on one leg */, stood = 0 /* seconds */, time = 0, speed = 0, dir = 0, turn = 0, base = 0, drop = 0, dip = 0, dipV = 0, air = 0, airPhase = 0, crouch = 0, lean = 0, bank = 0, lookYaw = 0, lookPitch = 0, breath = 0, climb = 0; vec3 vel, eye; uint32_t steps = 0;
};
int bodyTest(Player& me, std::string only);      // persontest.cpp: how far soles slide; a list for --walk that begins with "body" or "body jog" does nothing else, with a name it tells of every slip; how many movements failed
