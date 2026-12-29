// Who stands about does it in a way of their own, and after a while in another: the clips of the passers-by for all who play (online.cpp). Two on the same spot do not stand alike. From the number, the clock and who is near, so that nothing of it has to be sent
#pragma once
#include <cstdint>
#include <functional>
struct PersonDraw; struct PersonIn; struct Bones;
namespace stances {
enum Way : uint8_t { PLAIN, LEAN, POCKET, POCKETS, HIP, CLASP, FOLDED, STRAPS /* thumbs at those of a backpack */, WAYS };
struct Stance { long beat = -1; uint8_t way = PLAIN; float on = 0; /* 0 to 1: how much of it; between two ways for a moment the plain stance of the gait, there the feet change places */ float still = 0; float view = 99, pitch = 0; /* seconds without a step or a look */ };
int clip(uint8_t way);
void step(Stance& s, int id, double t, float dt, bool hands /* both are free */, const PersonDraw& d, const std::function<uint32_t()>& taken /* a bit for each way that somebody near by has; asked only at a change */);
bool elsewhere(Stance& s, float dt, bool here /* walks, speaks, is spoken to */, float view, float pitch);      // has neither moved nor looked about for a minute and a half: the telephone comes out
// And who sits: hands in the lap, on the thighs, one beside them on the seat, one leg over the other; on a step forward with the hands round the knees instead, and the first of them is the telephone
enum Seat : uint8_t { LAP, THIGHS /* from one way to another by this one */, BESIDE, CROSSED, SEATS };
void sit(Stance& s, int id, double t, float dt, bool hands, bool step /* not a bench */, bool gone /* elsewhere(): on a step the telephone in both hands */, const PersonDraw& d, const std::function<uint32_t()>& taken);
inline Stance mine;      // of the player's own body: use::mine() deals it, Figure::seated shows it on a bench, gesture::apply on a step
void seated(PersonIn in /* all but clip and phase */, const Stance& s, bool step, Bones& out);
}
