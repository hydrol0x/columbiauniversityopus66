// The one way for all things one can use (docs/INTERACT.md): one key (E, X on a gamepad, a button for thumbs), one line that says what it does, who may use what, what is told to the others and what is seen of them.
// A kind of thing is one row of KINDS in interact.cpp; a thing is a place, a direction and its kind. Nothing here asks for time or bytes while nobody uses anything: four times a second a short search, else a look at empty lists.
#pragma once
#include "gesture.h"
#include "player.h"
#include <functional>
struct Others;
namespace use {
enum Kind : uint8_t { NOTHING, SEAT, PLATE /* the button beside a door */, PERSON /* a high five */, DOOR /* a shut leaf; the server knows nothing of it, nor of the rest */, COFFEE, BIN, DRINK /* what one has in the hand */, READ /* at a table */, TRAY /* with food, at a counter */, KINDS };      // the first three have the same numbers in server/src/use.js
struct Thing { vec3 at; float yaw = 0 /* where its front looks */; uint8_t kind = NOTHING, state = 0; int16_t of = -1 /* the building it belongs to */; int gate = -1; };
struct Keys { bool use = false /* pressed just now */, wave = false, point = false, clap = false, come = false /* down */; uint8_t pose = 0 /* a gesture taken from the wheel just now (gesture::Pose) */, holds = 0 /* the same, for as long as it is said: the telephone */; };      // of this picture
void begin(World& w);                                                                 // the things of the finished world; once
void ridden(Player& me, float dt);                                                    // instead of step() while a thing carries the player (board, pogo stick): what the others are told, and what one hears of them, goes on
void step(Player& me, Camera& aim, const Intent& in, const Keys& k, const std::vector<PersonDraw>& people, float dt);      // instead of Player::update(): sits, stands, walks, and uses what is there
void mine(PersonDraw& d, const Walker& w, float dt);                                  // the player's own body, after Figure::step: what the hands do is laid over it
void other(int id, PersonDraw& d, const Walker& w, float dt, const stances::Stance* sits = nullptr);                         // the same for somebody else, by their number
void gone(int id); void left(int id) /* logged out, and walks on */; bool moves(int id);      float lens(int id, vec3 feet, vec3& at, float dt) /* 0..1: he looks into the telephone that somebody holds up beside or before him, there */;                                                 // moves: their arms are at something
void canopies(std::vector<vec3>& at);                                                  // the open umbrellas of all who play, the middle of the cloth
void settings();                                                                      // its rows in the menu
// ---- the line on the picture, and the button for thumbs
enum Can : int { CAN_NOT, CAN_USE, CAN_RISE /* E gets up */, CAN_LEAN /* sits on steps: E leans back, and up again */ };
bool faces();                                                                         // somebody stands before me who looks back: a high five is possible (while the wheel is open)
int can(); const char* words();                                                       // what the key would do now: "sit down"; empty: nothing
float shown(float dt);                                                                // 0..1 how much of that line is there: after a quarter of a second, and only until one knows it
void lastKey(bool pad); bool byPad();                                                 // which letter stands before it
// ---- the net (docs/ONLINE.md, "Hands and things")
void server(bool knows, int me);                                                      // whether the server passes such messages on, and my own number there
void heard(const uint8_t* d, int n);                                                  // a message of it, type 3 or 4, as it came
extern std::function<void(const uint8_t*, int)> say;                                  // tests hear here what would be sent; in the browser it goes to the page (Module.say)
void take(uint8_t what); int inHand(int id);                                          // what is held (docs/ONLINE.md, the numbers), said to the others; what somebody else holds, 0: nothing. Drawing it is the thing's own affair
bool goesTo();      // he has taken a chair and is on his way to its back
bool keeps(vec3 seat);                                                                // has the server given that seat to a player, me included? (passers-by ask)
bool opens(int id);                                                                    // has somebody else just set a door going
bool onStep(int id) /* they sit on one, not on a bench */; bool leans(int id) /* and back on the elbows */; bool atTable(int id) /* on a chair there, with the knees under it */; bool waves(int id);                                                                    // is greeting with a raised arm at the moment; 0: I am
uint8_t hands();                                                                      // the byte of my own hands
// ---- doors (inside.cpp asks)
float held(int plan, int gate);                                                       // 0, or the seconds for which the button beside this door still holds it open
const std::vector<Thing>& things();
bool line(const std::string& l, Player& me);                                          // "use ..." in scripts of --film, see interact.cpp
int test();                                                                           // USETEST=1, without a window and without the world; how many failed
}
