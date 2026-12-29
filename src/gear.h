// Small things that move and turn as a whole and have a few parts that turn on their own: drone, skateboard, pogo stick, lance. Built here from simple solids, once; whoever moves one says every picture where it is. Drawn into the same picture as everything else, with shadow and with what moved between two pictures.
#pragma once
#include <string>
#include "core.h"
#include <functional>
#include <initializer_list>
#include <vector>
struct Renderer; struct Camera;
struct Player;
namespace gear {
struct Turn { vec3 x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}; vec3 operator*(vec3 p) const { return x * p.x + y * p.y + z * p.z; } Turn operator*(const Turn& o) const { return {*this * o.x, *this * o.y, *this * o.z}; } vec3 back(vec3 p) const { return {dot(x, p), dot(y, p), dot(z, p)}; } };      // axes of the thing: x ahead, y left, z up
Turn about(vec3 axis, float a); Turn facing(float yaw, float pitch = 0 /* nose up */, float roll = 0 /* right side down */); void tidy(Turn& t);
struct Frame { Turn t; vec3 p; };
constexpr int PARTS = 10;
struct Skin { vec3 c{.5f, .5f, .5f} /* linear */; float rough = .5f, metal = 0; int kind = 0; };      // kind: 1 a disc in which blades fly, 2 a blade, 3 woven carbon, 4 grip paper, 5 shines by itself
struct Kit {      // metres
    struct Corner { vec3 p, n; float c[3], rough, metal, kind; float part; }; std::vector<Corner> v; Skin skin; int part = 0; Frame at;
    void tri(vec3 a, vec3 b, vec3 c, vec3 na, vec3 nb, vec3 nc); void quad(vec3 a, vec3 b, vec3 c, vec3 d);
    void box(vec3 m, vec3 half, float bevel = 0); void rod(vec3 a, vec3 b, float ra, float rb, int n = 16, bool caps = true); void ball(vec3 m, vec3 r, int n = 14);
    void tube(const std::vector<vec3>& p, float r, int n = 8); void lathe(vec3 a, vec3 axis, std::initializer_list<vec2> rh, int n = 24);      // rh: radius, height along the axis
    void plate(const std::vector<vec2>& outline, float z0, float z1, float bevel = 0);      // a star-shaped outline round its middle, anticlockwise
};
int model(std::function<void(Kit&)> build);      // the number of the thing; built when it is first shown
struct Draw { int model; Frame now, was; Turn part[PARTS]; vec3 pivot[PARTS] = {}; Turn partWas[PARTS]; vec3 slid[PARTS] = {}, slidWas[PARTS] = {}; float spin = 0 /* 0 blades stand, 1 they are a disc */, glow = 0; bool dark = false /* stands where no sun comes in: throws no shadow */; };      // part 0 is the body and does not turn; the others turn about their pivot and slide
extern std::vector<Draw> gGear;      // who is there in this picture; emptied by whoever fills it
bool line(const std::string& l, const std::function<float(float, float)>& ground);      // "gear drone x y z yaw pitch roll spin" in lists of --shots, degrees, z under 10 over the ground; "gear" alone: away with them
void load(Renderer& r); void send(Renderer& r); void see(Renderer& r, const Camera& c, const vec4 pl[6]); void cast(Renderer& r, const mat4& m, int map);      // called by the renderer
}
