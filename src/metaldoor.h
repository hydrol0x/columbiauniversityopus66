// Doors of extruded aluminium and of folded steel sheet, as the newer buildings have them: square glazing beads that snap in, a black gasket round every pane, a brush between the leaves, a leaf that is as thick as a leaf is,
// the bar one leans on and the closer behind the glass, a saddle with grooves. An instanced part with three levels like those of doorkit.h, in the same frame: x across, z up from the floor, the street on the side of -y,
// y = 0 the face of the leaves, the origin where the leaves meet, or at the edge of a single leaf that opens. shaders/doors.glsl (doorMetal) paints them: ex[3] 232 a member that stands, 233 one that lies, 234 an edge.
#pragma once
#include "doorkit.h"
#include "signkit.h"
namespace md {
enum Ware { NONE, PULL /* a short pull on the stile */, LONG /* an upright bar */, LEVER /* on a long plate */, PLATE /* a pull on a plate */, KNOB };
struct Spec {
    std::string name; float w = 1.8f, h = 2.2f; int leaves = 2, hand = 1 /* a single leaf: +1 its hinges are at +x */; std::vector<dk::Row> rows /* clear openings over the floor: HOLE clear glass, PANE a hall behind it (rooms.cpp), SUNK a sheet of metal; none: a flush leaf of folded steel */;
    float stile = .09f, thick = .044f, frame = .05f /* how broad, 0: none */, fy = .02f, fd = .10f, light = 0 /* a fixed light over the head */, bar = .06f; int lights = 1; dk::Fill lk = dk::HOLE; Tint tint{178, 180, 180}, trim{0, 0, 0}, glass{222, 226, 226};
    Ware ware = PULL; bool black = false /* handles */, saddle = true, panic = true, closer = true, slide = false /* runs aside, no hinges */, drip = false /* a rain strip over the head */, louvre = false /* a grille in the foot of a flush leaf */; float kick = 0, hz = 1.06f, seed = .31f, part = .5f /* where a pair meets */; int hinges = 3; bool bare = false /* the builder hangs his own glass */, solid = false /* one can not walk through the glass */, twin = false /* a leaf that stands open: both sides are fronts */;
    float off() const { return leaves == 2 ? (.5f - part) * w : hand * w / 2; }
};
void build(MeshBuilder& m, const Spec& s, int l);
int proto(World& w, const Spec& s, const std::function<void(MeshBuilder&, int)>& more = {});
void put(World& w, const Spec& s, vec3 p, float yaw, const std::function<void(MeshBuilder&, int)>& more = {});      // p: the floor in the middle of the opening, on the face of the leaves
// a fixed light beside or over doors, or the front of a glass porch: members with beads and gaskets; to be built with the doors (more), the glass of it by glassOf
struct Light { float x0, x1, z0, z1; std::vector<float> rails /* middles of cross bars, over the floor */; float y = 0 /* its face, against the leaves */, stile = .05f, sill = .10f, head = .05f, bar = .05f, thick = .10f; };
void light(MeshBuilder& m, int l, const Light& q, Tint t);
void glassOf(World& w, const Spec& s, vec3 p, float yaw, const std::vector<Light>& q);
int front(World& w, const std::string& name, const Spec& s, vec3 p, float yaw, const std::vector<Light>& q, const std::function<void(MeshBuilder&, int)>& more = {});      // fixed lights that stand round doors, as a part of their own, with their glass
void steel(World& w, vec3 p, float yaw, float W, float H, int leaves, Tint t, int hand = 1, bool louvre = false, float kick = .25f);      // a flush door of steel sheet in its frame: W and H are the opening in the wall, p its foot in the middle on the face of the leaves
void renew(World& w);      // the glazed doors that builders put as stretched units (ec_door, si_door, mh_tdoor ...) get leaves from this kit, before the papers are hung
void track(MeshBuilder& m, int l, float x0, float x1, float y0, float y1);      // the rail in the floor under sliding doors
void paint(MeshBuilder& m, size_t v0, Tint t);      // boxes built from v0 on take the look of these doors: members that stand, that lie
// the case over sliding doors with its motor: a cover that is clipped on, end caps, the eye that sees people come
void header(MeshBuilder& m, int l, float x0, float x1, float z0, float z1, float y0, float y1, Tint t, float eye);
void clearPane(World& w, vec3 p, float yaw, float x0, float x1, float z0, float z1, float y, Tint t, bool solid = false);
}  // namespace md
