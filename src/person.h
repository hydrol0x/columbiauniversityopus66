// People: one skeleton, one set of meshes, clips from motion capture (tools/person). Whoever wants somebody drawn puts a PersonDraw into Renderer::people before frame().
#pragma once
#include "core.h"
struct World; struct Walker; struct Camera;
enum PersonBone { PB_PELVIS, PB_SPINE1, PB_SPINE2, PB_SPINE3, PB_NECK, PB_HEAD, PB_LEFT /* clavicle, upper arm, its twist, forearm, its twist, hand, thumb 2, index 2, fingers 2, thigh, calf, foot, ball */ = 6, PB_RIGHT = 19 + 0, PB_BONES = 44 };
int personBone(const char* name);                       // by its name in tools/person/skeleton.py, -1: none
struct Bones { float m[PB_BONES][12]; };                // each bone's matrix, three rows of four: from the pose the meshes are made in to where it is, in metres from the point between the feet, x ahead, y left
enum PersonPart { PP_SUMMER, PP_AUTUMN, PP_WINTER };    // what somebody wears
struct PersonDraw {
    vec3 at, at0; float yaw = 0, yaw0 = 0;              // the point between the feet and where the body looks, now and in the frame before
    Bones now, before; float height = 1;                // height: 1 is 1.75 m
    uint8_t outfit = PP_SUMMER, build = 0, hair = 0; bool noHead = false /* seen through its own eyes: the head only throws a shadow */, bag = false;
    vec3 skin{1, 1, 1}, hairC{1, 1, 1}, top{1, 1, 1}, legs{1, 1, 1}, shoes{1, 1, 1}, bagC{1, 1, 1}, cap{1, 1, 1};      // what the colours of the textures are multiplied with; those of cloth are nearly white
};
struct PersonIn { float speed = 0, phase = 0 /* 0 left heel down, .5 right */, time = 0 /* seconds, for standing */, lookYaw = 0, lookPitch = 0 /* of the head against the hips, radians, left and up */; bool back = false; int clip = -1 /* play this one instead, at phase */; };
void personLoad();                                      // clips and skeleton; called by the renderer, harmless twice
void personPose(const PersonIn& in, Bones& out);        // no state, any thread
float personStride(float speed);                        // metres in two steps with which feet do not slide: phase += distance / stride
int personClip(const char* name); float personClipTime(int clip);      // -1: none; seconds of one round
bool personLine(const std::string& line, std::vector<PersonDraw>& people, World& w);      // "person ..." in lists of --shots, see person.cpp
// The player's own body: reads the Walker once a frame and keeps what it needs from frame to frame.
struct Figure {
    bool show = true;                                   // a switch for the settings panel
    int outfit = -1;                                    // -1: what the day of the year asks for (0..364, set below)
    float day = 0; PersonDraw d; void step(const Walker& w, float dt); bool seen(const Walker& w) const { return show && !hidden; }
private:
    bool any = false, hidden = false; float time = 0, speed = 0, yaw = 0, back = 0;
};
