// Dogs on a lead, beside those of the walking people who have one (Folk::beside == 4): how they look and stand (dogbody.cpp, shapes by tools/dogs) and what they do (dogs.cpp). They belong to the switch "People".
#pragma once
#include "core.h"
#include <string>
#include <vector>
struct Renderer; struct Camera; struct World; struct PersonDraw; struct Moment;
enum DogBreed { DOG_LABRADOR, DOG_SHEPHERD, DOG_TERRIER, DOG_DOODLE, DOG_BREEDS };
enum DogBone { DB_PEL, DB_LOIN, DB_CHE, DB_NECK1, DB_NECK2, DB_HEAD, DB_JAW, DB_EAR /* left, right */, DB_TAIL = DB_EAR + 2 /* five */, DB_FORE = DB_TAIL + 5 /* shoulder blade, upper arm, forearm, metacarpus, paw; left, then right */, DB_HIND = DB_FORE + 10 /* thigh, shank, metatarsus, toes */, DOG_BONES = DB_HIND + 8 };
struct DogBones { float m[DOG_BONES][12]; };
constexpr int DOG_LEAD = 14;      // pieces of the lead
struct DogPose {      // metres and radians in the frame of the dog, x ahead, y left, z up from the ground between its feet. The breast carries the rest
    float ahead = 0, aside = 0, down = 0, pitch = 0 /* breast up */, roll = 0, yaw = 0, loin = 0, pelvis = 0 /* the hindquarters sink, each against the last */, bend = 0 /* hindquarters to the left */, hipRoll = 0; float neck = 0 /* up, against how it is modelled */, neckYaw = 0, head = 0, headYaw = 0, headRoll = 0, jaw = 0, ear = 0 /* laid back */, tail[5] = {0} /* up */, tailYaw[5] = {0}, floor = -1e9f /* how low the middle of the tail may lie */;
    struct Foot { vec3 off /* of the toes from where they stand in the model */; float yaw = 0, toe = 0 /* the heel is lifted */, shank = 0 /* metacarpus or metatarsus leans ahead */; } foot[4];      // fore left, fore right, hind left, hind right
};
struct DogDraw { vec3 at, at0; float yaw = 0, yaw0 = 0, size = 1; int breed = 0; vec3 coat[3] /* most of it, light parts, dark parts */; float gloss = 0, own = 0; vec3 collar{.3f, .02f, .02f}; DogBones now, before; bool lead = false; vec3 leadC{.03f, .03f, .035f}; float leadW = .018f; vec3 rope[DOG_LEAD + 1], rope0[DOG_LEAD + 1]; };
extern std::vector<DogDraw> gDogDraws;
float dogPose(int breed, const DogPose& p, DogBones& out);      // returns by how many metres a foot falls short of where it should stand
struct DogForm { vec3 joint[DOG_BONES], tailEnd, eye, nose, mouth, corner, hollar /* middle of the collar */, along /* of the neck there */; float round = 0 /* radius of the collar */, eyeR = 0, size = 1, withers = .5f; vec3 toes(int foot) const; }; const DogForm& dogForm(int breed); bool dogsThere();
void dogsLoad(Renderer& r); void dogsSend(Renderer& r, const Camera& c); void dogsSee(Renderer& r, const Camera& c, const vec4 pl[6]); void dogsCast(Renderer& r, const mat4& m, int map);      // called by the renderer
void dogsStep(const Moment& m, vec3 eye, vec3 feet, const World& w, const std::vector<PersonDraw>& people, float dt);      // once a frame, after People::draw; dt 0: a single picture, every dog put where it belongs
void dogsClear(); void dogsStill();      // still: nothing moves between two pictures
 bool dogLine(const std::string& l, World& w); void dogsFilm(float dt); int dogsCount();      // "dog ..." in lists of --shots: see README
