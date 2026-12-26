// Setting text: the glyphs of tools/cook_type.py (assets/type/type.bin) laid out along a line or a ring, painted on, raised or cut into the stone.
// A Spot says where the middle (or left end) of the base line lies and which way the line runs, all in the MeshBuilder's local frame.
#pragma once
#include "world.h"
enum Typeface { T_ROMAN, T_ROAD, T_HELV, T_GEO, T_GEOL, T_GILL, T_GILLB, T_SERIF, T_SIGNS /* our own signs, print only */ };    // Cinzel, Overpass, Arimo, Montserrat heavy and light, Cabin and its bold, EB Garamond
enum Cut { INK, RAISED, INCISED };
struct Spot { vec3 o, r{1, 0, 0}, u{0, 0, 1}, n{0, -1, 0}; };               // origin, reading direction, up, towards the reader
struct Type {
    int face = T_ROMAN; float cap = .1f; Tint ink{30, 30, 32}; Mat m = M_SIGN; Cut cut = INK;
    float track = 0;                                                         // extra space after every letter, in cap heights
    float sx = 1, fit = 0;                                                   // widths: squeeze, and the width the line has to fill (its own spacing is stretched or closed up to 30 %, then the letters)
    int align = 0;                                                           // -1 from the left, 0 centred, 1 to the right
    bool glows = true;                                                      // of M_SIGN, printed: shines by itself after dark. Off for sheet metal
    float depth = .008f; int lod = 0;                                        // lod 0 full, 1 coarse outlines, 2 a grey bar for every word
};
float typeWidth(const char* s, const Type& t);
float type(MeshBuilder& b, const Spot& at, const char* s, const Type& t);    // returns the width
void typeRing(MeshBuilder& b, const Spot& at, const char* s, const Type& t, float radius, float mid, bool outward = true);   // letters round `at`, middle of the text at angle mid (0 = r, PI/2 = u); outward: feet to the centre
inline Spot ahead(float x, float y, float z) { return {{x, y, z}}; }          // on a wall seen from outside
inline Spot lying(float x, float y, float z, float turn = 0) { return {{x, y, z}, {std::cos(turn), std::sin(turn), 0}, {-std::sin(turn), std::cos(turn), 0}, {0, 0, 1}}; }   // on the ground, read from the south at turn 0
// a prototype drawn at up to three levels of detail; an existing one of that name is replaced where it stands (keep: its triangles that are not of material `drop` stay)
int signProto(World& w, const std::string& name, std::initializer_list<float> dist, const std::function<void(MeshBuilder&, int)>& draw, bool collide = false, bool shadow = false);
void plateModels(World& w);                                                   // direction boards, access signs and tablets (area_plates.cpp)
void sheet(MeshBuilder& b, int kind, int lod, float x0, float x1, float z0, float z1, float y);      // printed sheet of a poster case, 0 to 12 Pulitzer, 13 to 31 Dodge (area_sheets.cpp)
void noticeProtos(World& w);                                                 // papers on doors and boards (area_signs.cpp)
void signModels(World& w);                                                    // lettering of the buildings (area_lettering.cpp) and signs of the streets (area_streetsigns.cpp), made right after the models are loaded so that they take the place of models of the same name
void bill(World& w, const std::string& name, Tint bg, Tint c2, Tint c3, int lay, const char* l1, const char* l2, float hw = .465f, float z0 = -.75f, float z1 = .64f, Mat mat = M_SIGN);      // printed poster of our own design as a prototype: ground, two colours, layout 0 to 5, a title of one or two lines
void plate(MeshBuilder& b, float x0, float x1, float z0, float z1, float y0, float y1, Mat m, Tint t, float r = 0);        // flat sheet with rounded corners, front at y0
