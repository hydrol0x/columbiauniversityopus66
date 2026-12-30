// Railings of every kind: one kit for handrails, guard rails, iron fences, chains on posts and hoop edging, used by all buildings and areas.
// A section (round tube, bar with eased edges, moulded handrail) is swept along a line; bends are true radii, ends are capped, turned down, looped or
// curled into a volute, posts stand in base flanges. Sizes were measured in the 4K walking tours; see the table at the head of railkit.cpp.
// Everything drawn here is left out of the collision mesh; a flat strip under the handrail stops the walker instead, so nobody catches on a post.
#pragma once
#include "world.h"
namespace rk {
struct Sec { struct F { vec2 a, b, na, nb; }; std::vector<F> f; float w = 0, h = 0; };      // faces of the section, counter-clockwise; x = to the right of the line, y = up
Sec tube(float r, int seg = 10);
Sec bar(float w, float h, float ease = .003f, int seg = 1);       // flat or square bar with rounded edges
Sec cap(float w, float h);                                        // moulded handrail: domed top, rolled lips, narrow neck below
std::vector<vec3> fillet(const std::vector<vec3>& p, float r, int perQuarter = 5);
void sweep(MeshBuilder& b, const std::vector<vec3>& path, const Sec& s, Mat m, int caps = 3);      // caps: 1 start, 2 end; sections stay upright and corners are mitred
void ball(MeshBuilder& b, vec3 c, float r, Mat m, int seg = 10);
void spear(MeshBuilder& b, vec3 foot, float r, float h, Mat m, int seg = 6);                       // turned neck and leaf-shaped head
void foot(MeshBuilder& b, vec3 at, float r, Mat m, int kind);      // 1 round flange, 2 square moulded shoe, 3 square plate with bolts
void scroll(MeshBuilder& b, vec3 at, vec3 out, vec3 up, float r, const Sec& s, Mat m, float turns = 1.35f);      // volute that starts at `at` heading `out` and curls towards -up
void quiet(MeshBuilder& b, size_t v0);                             // take what was added since v0 out of collision
void strip(World& w, const std::vector<vec3>& p, float h);         // the walker's fence

enum End { FLUSH, LOOP, BEND, LEVEL, VOLUTE, WALL };               // stops on its post | turns back to the post under itself | bends down and becomes the post | runs on level by ext | curls | runs on to a wall
struct Rail {
    Mat m = M_IRON; Tint t, tPost{0, 0, 0}, tTop{0, 0, 0}, tMid{0, 0, 0};         // tPost, tTop, tMid: 0 = as t
    Tint tLow{0, 0, 0}; int mTop = -1;                             // flanks and underside of the handrail where hands have rubbed its crown (tTop) bright; its own material
    float h = .92f; Sec top = tube(.021f), post = tube(.019f), mid = tube(.0125f), pick = bar(.016f, .016f, .002f);
    std::vector<float> mids;                                       // heights of the lower rails
    float pitch = 1.5f, bend = .05f, ext = .15f; int foot = 1; float footR = .045f;
    float bars = 0, barLo = 0, barHi = 0;                          // spacing of the upright bars and the heights between which they stand
    End e0 = FLUSH, e1 = FLUSH; bool collide = true, ends = true;  // ends: posts at both ends
    float loop = .11f, drop = 0;                                   // half the height of the loop at a LOOP end; drop: its whole height when it is longer than wide
    bool hook = false;                                             // the loop ends free, short of the post
    float inset = 0;                                               // the posts stand this far in from the ends of the rail
    bool ground = false;                                           // the posts reach down to the tread or pavement under them instead of to the line
};
// line: the foot of the railing. posts: distances along the line where posts stand; without them the bends get posts and the runs are divided by pitch
void rail(World& w, const std::vector<vec3>& line, const Rail& r, const std::vector<float>& posts = {});

void wallRail(World& w, vec3 a, vec3 b, vec2 out, Tint t, Mat m = M_ALU, float r = .021f, float pitch = 1.2f);      // handrail on curved brackets; a, b: its ends on the wall's face, out: away from the wall

// Stairs: the height of the tread at a point (the pavement elsewhere), and the line of the nosings on the way from a to b, level before and after the flight
float treadZ(World& w, float x, float y);
std::vector<vec3> stairLine(World& w, vec2 a, vec2 b);
Rail brass();                                                      // Low's moulded brass handrail on square posts in moulded shoes, curled at both ends
Rail pipe(Tint t, float r = .021f, Mat m = M_IRON);                // round tube on round posts, both ends looped back
Rail iron(float pitch = .15f, float pick = .018f);                   // black railing of square bars under a flat top bar, posts a little stouter
Rail goldBars(bool bars);                                          // the ramp at Hamilton: golden brown bronze, square posts, one rail; with bars and a second rail where the drop is deep (1314, 1338)
Rail slateBars();                                                  // the ramp at the south-west steps: low, slate green, one picket between two posts, standing on a thin lower rail (1882)
void brassPath(World& w, const std::vector<vec3>& top, const std::vector<vec3>& feet, Tint dark = {0, 0, 0});      // the same rail along any line; feet: where its posts stand on the ground
void brassStair(World& w, vec2 a, vec2 b);                         // that rail along one flight, with the posts where the film has them
void verdigris(World& w, vec2 foot, vec2 top);                     // cast railing of the stairs from Low Plaza to Dodge and Kent: arched bars, scroll panels, broad moulded cap

void chain(World& w, vec3 a, vec3 b, float sag);                   // real links between two eyes
struct ChainPost { float h = .92f, r = .030f; float hook = .065f, sag = .24f; const char* model = "rk_post"; bool lent = false; };      // lent: put out in March and taken in at the end of October (seasons.cpp)
void chainLoop(World& w, const std::vector<vec2>& p, bool closed, float pitch = 1.829f, const ChainPost& c = {});      // posts on the ground along a line, corners always have one
void hoops(World& w, const std::vector<vec2>& p, float h = .46f, float pitch = .20f, float lift = 0);      // low edging of overlapping hoops
void meshFence(World& w, const std::vector<vec2>& p, float h, float pitch = 2.4f, float lift = 0);      // chain-link with tube posts and top rail
}  // namespace rk
