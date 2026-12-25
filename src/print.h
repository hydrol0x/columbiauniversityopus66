// Print: letters, signs, maps, coats of paint and the wear on them, drawn as flat pictures over the finished surfaces before they are lit (shaders/print.frag, after the leaks of weather.h).
// Each is a rectangle of its own: o its lower left corner, r and u its sides. Letters come from a field of distances (tools/cook_print.py): sharp from a hand's breadth, an even grey from afar, two
// triangles each. What comes later lies over what came before within one prototype or one wall. MeshBuilder::ink says where they go; without it lettering is cut out in triangles as before.
#pragma once
#include "lettering.h"
enum InkKind : uint8_t { K_GLYPH, K_CAST /* raised letter of a casting */, K_CUT /* engraved */, K_ART /* picture from assets/type/art*.png */, K_PLATE, K_FRAME /* outline with round corners */, K_DISC, K_SHEET /* reflective sheeting */, K_BOARD /* glossy printed panel */, K_BRONZE /* ground of a tablet */, K_ENAMEL,
    K_BRUSHED, K_GRIME /* dirt along the edges and runs from the top */, K_DROPS /* birds */, K_GHOST /* what a sticker left */, K_SHADE /* soft shadow along the edges of something set back */, K_STAIN /* dried or run out on the ground: r how soft its edge, w how broken up */, K_BILL /* like K_ART, but on matt paper that hangs in a case: slight waves, a little faded, in the shadow of the frame along its edges. Not in prototypes */,
    K_PAPER /* a sheet, laid in pieces: uv is the piece's place on it */, K_PRINT /* a picture on it, wear: how faded */, K_WORN /* folds, rain and dirt over both */, K_STEEL /* a push plate */, K_SOFT /* shadow beside something that stands off the wall by r */, K_SCRAP /* torn remains */ };
enum Sign : char { S_ARROW = 'A', S_ROADARROW = 'B', S_BOTHWAYS = 'C', S_ONEWAY = 'D', S_WHEELCHAIR = 'W', S_BICYCLE = 'b', S_CAMERA = 'k', S_PHONE = 'p', S_DOG = 'd', S_RING = 'O', S_BAR = 'X', S_DOT = 'o', S_CIGARETTE = 'c', S_WALKER = 'M', S_FLAME = 'f', S_STAR = '*', S_NORTH = 'N', S_HERE = 'V', S_HEAD = 'T', S_HEART = 'H', S_BOLT = 'Z' };
struct Coat { InkKind k = K_PLATE; Tint t; float gloss = .5f /* its roughness */; float r = 0 /* corner radius, m */, w = 0 /* width of an outline; other uses: print.frag */; int wear = 60 /* 0 new, 255 worn */; bool lit = false; float far = 0 /* seen so far, m; 0: by its size */; int seed = 0; float a = 1; };
void coat(MeshBuilder& b, const Spot& mid, float w, float h, const Coat& c);                           // about its middle
void coat(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const Coat& c);             // on a wall seen from outside
void mark(MeshBuilder& b, const Spot& mid, Sign s, float size, Tint t, float turn = 0, float gloss = .5f);   // one of our own signs, turned anticlockwise by turn (radians)
void art(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const char* name, float gloss = .3f, int wear = 60);      // picture of that name in assets/type/art.txt
void poster(MeshBuilder& b, const Spot& mid, float w, float h, const char* name);                              // K_BILL about its middle
void letter(MeshBuilder& b, int face, int code, vec3 o, vec3 r, vec3 u, const Type& t, float gloss = .5f);      // o the pen on the base line, r and u one cap height long
bool printed(const MeshBuilder& b, const Type& t);                                                      // is this line print or triangles?
bool artAt(const char* name, int at[5]);      // layer and corners of a picture
extern int gInkWear; extern float gInkGloss, gInkFar;                                                            // wear and roughness of the letters that follow, and how many cap heights away they are seen
void mapPanel(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int here);                   // the print of the campus map (area_signs.cpp)
void campusSigns(World& w);
struct Way { float turn; std::vector<const char*> s; };                                                  // an arrow (0 right, 1 up, 2 left, .5 and 1.5 aslant; below 0 none) and the lines that belong to it
void wallBoard(MeshBuilder& b, int l, const char* head, float cap, const std::vector<Way>& W, float hw = .33f, float hh = .36f);      // direction board on a wall, its middle at 0 0 0
