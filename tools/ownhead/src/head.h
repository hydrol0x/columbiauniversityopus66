// From a photograph to a head: what is known of one person on the way, and the steps (docs/OWNHEADS.md). The order of the steps is in api.cpp.
#pragma once
#include "base.h"
#include <map>
const int SET = 1;      // program, model.bin and web/ownhead/make.js belong together: one higher in all three (tools/ownhead/pack.py writes the model's) whenever one of them no longer understands the older ones
enum Group { SKIN = 1, EXTERIOR = 2, EARS = 4, SOCKETS = 8, MOUTH = 16, EYE_L = 32, EYE_R = 64, EYE_OUT = 128, TEETH = 256, GUMS = 512, TONGUE = 1024, LIP_UP = 2048, LIP_LOW = 4096, UPPER = 8192 };
const double NOD = rad(11.5), REST = rad(-2.);                 // the model looks up so much; people at rest look a little down
const V3 EYE_G(0, .30314, .09893), EYE_E(.0800, 0, 1.6370), JOINT(0, .20993, .01756); const double SCALE = 1.03;      // middle between the eyes in the model and in the engine's body (side A's gnm.py)
V3 nod(V3 d, double a = NOD); V3 toEngine(V3 p, double a = NOD); V3 fromEngine(V3 p, double a = NOD);

// Google's GNM Head and what belongs to it (tools/ownhead/pack.py)
// Points that a net finds in the picture, as the fit wants them: where they lie on the head and what the net is known to be off. The packer writes a set of them; another net is another set (tools/ownhead/README.md)
struct Marks { int n = 0; bool depth = true /* the net tells the third measure too */; Vec<u16> t; Vec<double> b /* corners and shares, three each */; Places at /* on the mean head */; Vec<double> Bl, El /* how shape and expression move them: numbers x n x 3 */;
    Vec<double> yaw /* turns of the head, ascending, radians: to its own left positive */, mu /* mean error at each of them, point less truth, metres: turns x n x dims */; Vec<double> dg, Ld /* spread: each one's own variance, and what they are off together */; int dims() const { return depth ? 3 : 2; /* along the axes of the head; without depth along those of the picture, right and up */ } Vec<double> off(double yaw) const; };
struct Model { int set = 0 /* see SET */;
    struct Arr { char kind; Vec<u32> dim; float scale; const u8* p; }; Vec<u8> raw; std::map<std::string, Arr> all;
    int n = 0, nt = 0, ni = 0, ne = 0; Places V0, Vrest, cp, la0, neck; Vec<u16> T /* corners of the model */, Tc /* the same triangles, corners of the finest range */; Vec<u32> group; Vec<float> wh, collar, dice, uv /* of the finest range */; Vec<int16_t> cid; Vec<u8> ckind, scalp, Eside; Vec<int> margin[2][2], corner[2] /* of the eye: nose, temple */;
    Vec<Vec<int8_t>> B, E; Vec<float> Bs, Es; Vec<u16> lmt; Vec<double> lmb; Places lm0; Marks marks /* MediaPipe's */, finer /* another net's, if the file has them: n = 0 otherwise */; float tones[6][3]; V3 pivot[2];
    Vec<int> nbStart, nb;                                        // neighbours of each corner along the edges
    Vec<int> weld;                                               // corner of the finest range -> first one in the same place
    bool load(const u8* p, size_t n); bool on(int i, int g) const { return group[i] & g; }
    Img a0, pore; Img fold /* r, g, b as in side A's file */;      // the mean skin in measures of each one's tone, 1024 x 1024
    Places P0;                                                   // places of the mean head in the engine, reckoned as those of the people are: only differences count
    Places lash0; Vec<int> tooth; int teeth = 0;
};
extern Model M;

struct Cam {      // Xc = R X + t (x right, y up, looks along -z); u = cx + f x / -z, v = cy - f y / -z
    M3 R; V3 t; double f = 1, cx = 0, cy = 0; V3 to(V3 X) const { V3 Y = R * X + t; return {cx + f * Y.x / -Y.z, cy - f * Y.y / -Y.z, -Y.z}; } V3 eye() const { return -R.back(t); }
};
struct View { double m[4][4]; V3 eye; V3 to(V3 p, int N) const { double h[4]; for (int i = 0; i < 4; i++) h[i] = m[i][0] * p.x + m[i][1] * p.y + m[i][2] * p.z + m[i][3]; return {(h[0] / h[3] * .5 + .5) * N, (.5 - h[1] / h[3] * .5) * N, h[3]}; } };      // the picture's camera for places in the engine

struct Mesh { Places p, n /* away from the head, on cards too */, way /* along the strand, root to tip */; Vec<float> uv /* 2 */; Vec<u16> skull; Vec<u8> tint /* 3, 128 = 1 in linear light */, piece, open /* to the sky, 255 free: small deep under other hair */; Vec<u32> tri; };      // free corners, as HAIR, BEAR and GLAS have them (docs/OWNHEADS.md)
struct Thing { Vec<u8> grown /* strands, as the file has them (grow.h) */; bool on = false; int kind = 0, flags = 0; u8 lens[4] = {0, 0, 0, 0} /* sRGB, density: exp(-3.2 d) goes through */, metal = 0, frame[3] = {0, 0, 0} /* sRGB */; Mesh r[3]; Img colour /* linear */, cover; };

struct Shell {      // round the head: rows from the crown down, columns round it
    std::string what, kind; bool isLong = false; double cx = 0, zb = 0, top = 0, coh = 0, phi = 0, zlow = 0; double ear[2] = {0, 0}, end[2] = {0, 0}, sides[2] = {0, 0}; int nr = 0, na = 0; Vec<double> az, pol, z, r, rin; Places P, Pin; Img H;
    Img col, alpha, sure, lum, J; Places TP, Tn, TPin; V3 mean; float px = 0; Img sc; std::string lockkind;
    double& R(int j, int i) { return r[(size_t)j * na + i]; } V3 at(int j, int i) const { return P[(size_t)j * na + i]; }
};
struct Specs {      // glasses as found: a plane before the eyes (y to the own left, z up, metres in the model's measure) and one lens in it, the other is its mirror
    bool on = false, filled = false /* the lenses are dark */, metal = false; double side[2] = {0, 0}, mean = 0; V3 O, A, U, F; double d = 0, wrap = .8, yc = 0, zc = 0, roll = 0; double cy = 0, cz = 0; Vec<double> r /* middle of the rim, by angle from outside over above */, w /* how thick it is */; struct Bar { double z, bend, w, ye /* how far to each side */; }; Vec<Bar> bars; double hinge = 0, arm = 0 /* how high the arms are */, out = 0 /* how far outside they begin */; Img E /* the net's word in the plane, own left as right half */; double lens[3] = {0, 0, 0}, dark = 0, nose = 0 /* the net's word over the nose */;
    V3 at(double y, double z, double out = 0) const;
};
struct Person {
    bool aside = false /* one of the further pictures: only its skin is wanted */;
    Specs specs;
    // what came in
    int N = 0; Img tinted /* lin before the tint of glasses was taken out, if there was one */, lin /* the framed picture in linear light */, code /* as it is, 0..1 */, ins /* 1 inside of the photograph */, mask /* 6: background, hair, body, face, clothes, others */, hair /* of the six, by itself */; double p[478][3]; Vec<double> finer /* points of another net (own_finer): x, y in the picture and their spread, pixels */; std::map<std::string, float> moods;
    // shape
    Cam cam; Vec<double> ci, ce; double dist = 0, sizeId = 0, sizeEx = 0, res = 0; Places V /* as seen */, Vr /* at rest */; Img z /* distance of the skin for each pixel */; double open = 0, nodded = NOD; double gz[2][3]; double ends = 0 /* where long hair ends in the whole photograph: how far below the chin, in heights from the chin to the middle of the forehead (point 9); 0: not known, or it leaves the photograph */; double lens = 0 /* focal length in pixels of the framed picture, if the file told it */, least = 0 /* no shorter than this, whatever was cut off */; bool told = false /* the file told how far away it was taken */; bool shaven = false /* the beard off, said by hand */; Vec<double> cheek /* how far up it goes, for every two degrees from the middle of the face, over the nose's foot */; bool smile = false; int wish = -1 /* smile: 1 yes, 0 no, else as the picture has it */; /* by hand at the door: */ double lighter = 0 /* -1..1, the skin */; int body = 0 /* what the player says: 0 nothing, 1 man, 2 woman, 3 non-binary; only tips the scales where the picture leaves open whether hair is tied back */, wantTied = -1 /* 1, 0: said by hand */, wantSort = -1 /* the kind of hair said by hand: Hair::sort */, sort = -1 /* the kind it was taken for */; double sortSure = 0 /* how sure, 0..1 */, sortSure2 = 0, sorts[8] = {} /* how likely each kind is */; int sort2 = -1 /* the next likely */; double match = NAN; int fell = -1 /* the ready hair that took the place of its own */; double tied = 0 /* 0..1, as the picture tells */; int style = -1 /* of the hair: -1 the picture's, -2 none, else one of the ready ones */;
    // what is on the head
    bool blind = false /* the photograph shows hair, but is cut off where its outline would tell the shape */; std::string what = "hair"; double crown[3] = {0, 0, 0}, top0 = 0, cutfrac = 0, hairarea = 0; Img bz, beard; bool colourless = false /* black and white, or one brown for all */; double sureBare = 0 /* of a beard, by what is on the chin and the lip alone */, hang = 0, mou = 0, sure = 0 /* is there a beard: from 1.2 perhaps, from 2 surely */;
    // colour, in the picture places: logarithms of linear light
    Img l, w, bU, hU, csU, stepU /* borders of light on the skin */, seenU, lraw, scalpU; bool toneAsk = false /* Tone::unsure */; V3 tone /* of the skin, log */, toneSeen, gain, hgain, whiteOf; int whites = 0; double expo = 0; V3 iris[2], hairtone, browtone /* linear, of the hairs of the brows */; bool gotBrow = false; double cheeks = 1 /* does the beard grow on the cheeks, 0..1 */; bool gotHairtone = false; double gap = 0, toneSure = 1 /* how sure the tone is: low in hard, coloured or dim light */;
    // out
    Places P /* engine, all corners */; V3 pivot[2]; View view; Vec<int16_t> move; Places lash; Vec<u8> lids, light /* OPEN: how much light each corner gets, against the mean head */;
    V3 pt(int k) const { return {p[k][0], p[k][1], p[k][2]}; } double wide() const; double tall() const;
};
// far.cpp
struct Far { double z0 = 1, z1 = 1 /* metres to the face: as it was fitted, as it is to look */; V3 mid; Far(const Person& s); double to(const Person& s) const; V3 operator()(V3 p) const; void strands(Vec<u8>& bytes) const; };
// fit.cpp
void jawToEdge(Person& s); bool quieten(Vec<u8>& rgba, int N, const Img& ins, const double (*p)[3]); void solveShape(Person& s, const double* sd = nullptr); Places shapeOf(const Vec<double>& ci, const Vec<double>* ce); Places atPoints(const Places& V); void placeShape(Person& s);
// shape.cpp
Places normals(const Places& V); void spread(Vec<double>& x, int c, const Vec<double>& keep, int turns); void ball(const Places& V, int side, V3& c, double& R); void depthOf(Person& s); void findSkull(Person& s); void fitEars(Person& s); void beardZone(Person& s); void atRest(Person& s, double keep = .65); Places engine(const Places& V, double nodded, V3* pivot, Places* lashes, bool narrow = false);
extern const int LIDS[2][16], RINGS[2][5], INNER[20], OUTER[20], BROWS[2][10];
Img region(const Person& s, const int* list, int n, bool hull);      // a piece of the face in the framed picture
// sides.cpp
struct SideShape { Mat S /* how surely it knows each number of the shape, without what is known of people beforehand */; Vec<double> c /* the numbers as it has them */, Sc /* S times what they would be without the pull to the usual head */; }; Vec<SideShape>& sideShapes();      // one shape out of several pictures
void sidesNone(); int sidesMany(); int sidesHow(int i); void sideKeep(const Img& l, const Img& w, const Img& cs); void sidesJoin(Img& l, Img& w, Img cs);
// segment.cpp
void segments(Person& s, const Img& m1, const Img& m2, int x0, int y0, int x1, int y1);
// colour.cpp
struct Sheet { int size = 0; Vec<int> tri; Vec<float> b; }; const Sheet& sheet(int size); Img field(const Vec<double>& v, int size); void placesIn(const Places& V, int size, Places& X); void colour(Person& s); void finish(Person& s, Bytes& c, Bytes& fold);
// lids.cpp
void mouthEven(const Person& s, Places& V); void mouthRest(const Person& s, Places& V); bool apart(const Person& s); bool smiles(const Person& s); void lidsOf(Person& s, const Vec<int16_t>& rest); void teethLight(Person& s);
// hair.cpp, beard.cpp, glasses.cpp
void makeHair(Person& s, Thing& t); double hairMatch(Person& s, const Thing& t); int hairAsSeen(Person& s, Thing& t); void readyHair(Person& s, Thing& t, int style); int readyCount(); const char* readyName(int style); void findBeard(Person& s); void beardEdge(Person& s); void makeBeard(Person& s, Thing& t); void makeGlasses(Person& s, Thing& t);
void findGlasses(Person& s); Img glassMask(Person& s);      // which pixels of the photograph show glasses, their shadow or what is mirrored in them: 1, soft
