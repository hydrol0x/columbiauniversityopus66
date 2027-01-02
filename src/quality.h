// How much work one frame may be, by the kind of device: 0 a telephone, 1 an ordinary laptop, tablet or a strong telephone, 2 a computer with a graphics card of its own. It stays the same place at every tier: what goes first is
// what only a second look would miss (relief within the stones, light thrown to and fro between them, single leaves), what stays is what makes the place: the light, the shadows of buildings and trees, the pattern of every wall.
#pragma once
#include <string>
struct Renderer;
struct Quality {
    const char* name;
    float scale, least;      // share of each side of the shown picture that is drawn (taa.frag puts it together at full size), and how far hold.cpp may go down with it
    float drawn, shown;      // million pixels, at most: drawn in a frame; shown on the screen
    float ratio;             // pixels of the screen for each pixel of the page, at most
    int shadow;              // texels along each side of the four shadow maps that follow the view (switch "kept" put out)
    int nearEvery, tileEvery;      // the nearest map is drawn anew in every nth frame, a tile of the wider ones too
    bool ao, ssr, pictures;  // shade between near things; reflections of what is on the screen; the detailed pictures in the great glass fronts (pictures.cpp: 120 MB)
    bool split;              // a program for each class of materials (matclass.cpp): many compile, each is shorter
    int early;               // depth of the near still world laid down first (render.h)
    int bloom;               // widths of glare, 3 to 6
    float detail, lines;     // how far finer versions of things reach; for how many lines of the picture they are chosen, as a share of its height
    float grass, cover;      // blades and leaves thin out this many times sooner
    float blades;            // and this share of the way on which they thin out has blades at all: a few wide ones look like splinters, the surface alone does not (a quarter: only blades that bend, none of a single triangle)
    bool sprigs;             // leaf by leaf near the eye
    float people;            // coarser bodies this many times nearer
    int animals;             // 0 none, 1 birds, squirrels and dogs, 2 and falling leaves and insects
    float aniso;             // of the textures
    int sky;                 // width of the picture of the sky
    float crowd, reach; int folk;      // passers-by of the online game (people_clock.cpp): the part of those by the timetable, how far off they are still there, how many are drawn at most
};
extern float gFolkMore;      // 0..1: how far beyond the tier's number of passers-by this device may go, which it earns by having time to spare (hold.cpp, in a browser)
extern float gCrowdLight; extern bool gCrowdLit;      // browser: how much of the light near by the heads of the crowd get, 0 to 1 (ownskin.cpp), and whether the last picture had any; the first thing to go when the card is late (hold.cpp)
extern Quality gQ;           // in force; tier 2 is what it always was
extern int gHand;            // browser: 0 a computer or a tablet, 1 a telephone, 2 a quick one, which shows and draws more pixels whatever its world is (web/tier.js decides, the page hands it over as Module.hand)
extern bool gStrong;         // browser: a strong computer (Module.hand 3, decided and handed over as for a telephone): it begins like any other and grows step by step as long as an even 60 stays, and it gives up a fifth of its lines and no detail before it takes the next slower even pace (hold.cpp)
int tierNow(); const Quality& tierOf(int tier); inline bool crowded() { return tierNow() || gHand > 1; }      // passers-by from the start, as many as the tier draws and no fewer than that by the timetable; otherwise a few, and only when somebody wants them
void quality(Renderer& r, int tier);      // before init(), or at any time later: then the programs are made anew
void shadowsOf(Renderer& r);              // texels along the sides of the shadow maps, by the tier and the switch "kept"
void ease(Renderer& r, int step);         // hold.cpp: 1 to 3, work left out for the time being because the frame rate cannot be held otherwise; -1 to -3, by thirds to the reach of the next tier because there is time (its shaders and the size of the shadow maps stay)
void spare(Renderer& r, int less, float drawn, float floor, int maps = -1);      // grade.cpp, natively: as ease(), but for good and by the player's choice; drawn: million pixels at most, 0 as the tier has it; floor: least share of the lines on a large screen; maps: side of the shadow maps, only before the first program
void showAll(Renderer& r, bool on); bool roomToShow(const Renderer& r);      // a strong computer: up to 5 million pixels shown instead of 2.4, from the next picture on (webSize)
float shownScale(int w, int h, float ratio);      // pixels to show for each pixel of the page
struct GlCan { bool float32 = true /* draws to 32-bit and R11G11B10 numbers, not only to 16-bit ones */, parallel = false, multi = false, timer = false; float aniso = 16; bool shares = false, once = false /* large functions of the shaders are called at one place, in a loop: for Microsoft's compiler alone (ONCE) */, clamps = true /* what lies before the near end of a map is pressed onto it: GL_DEPTH_CLAMP */, half = false /* the kept shadow maps have 16 bits and a depth range each (sunmaps.cpp): in a browser; natively with HALFDEPTH=1 */;  bool first = false /* a triangle's flat values come from its first corner, without small programs: for Macs (shares.cpp: firstCorner) */; };      // what WebGL has here; natively all that is asked for. shares: Direct3D 11 draws for the browser, as it does on Windows: small programs, each for its share of the materials, and one target (matclass.cpp; natively with SHARES=1 and --cooked, for trying)
extern GlCan gCan;
#ifdef __EMSCRIPTEN__
inline bool oneByOne() { return !gCan.parallel && !gCan.shares; }      // Chrome on Android makes programs in the thread that also draws and takes in everything else, and nobody can ask whether one is done: Renderer::oneMore (render.cpp)
struct WebMark { void* at = nullptr; void set(); bool past(); };      // a mark behind all that the card has been given: past() asks whether it has come so far and never waits (the answer changes only between two turns of the page); true where none is set
#else
inline bool oneByOne() { return false; }
#endif
inline std::string pressed() { return gCan.half && !gCan.clamps ? "#define PRESS\n" : ""; }      // for the programs that draw shadow maps: gbuffer.vert
#ifdef __EMSCRIPTEN__
bool webCan();                                 // asks this browser what it has; false: it cannot draw light brighter than white, and nothing can be done
bool webReady();                               // false: the graphics card has gone away
void webDone();                                // waits until the card has drawn what it was given
bool webSize(int& w, int& h);      // pixels of the canvas, as it is when it rests (web/size.js); false: there is none
int webSaid();      // another number whenever the page has said so anew: the notches may be elsewhere as well
#endif
