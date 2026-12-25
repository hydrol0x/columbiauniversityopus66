// Which steps belong to which ground. A step is one recording-like sound, cooked by tools/cook_steps.py: step_brick.w walking, .r running, .u upstairs (the ball of the foot lands softly, then the weight goes over
// it), .d downstairs (toes, then the heel follows and carries), .s the sole that rubs. The person is of ordinary weight and wears sneakers: walking is hardly to be heard, running is.
#pragma once
#include "world.h"
inline constexpr bool VARIED_STEPS = false;      // true: twenty-four instead of sixteen sounds a ground (assets/sound_varied), each foot its own, now firmer, now softer, sand in patches, a sole that drags now and then. Waits for the owner's ear
struct GroundSound { const char* name; float spl, rate, cut; bool smooth /* squeaks when wet */, soft /* gives way: squelches when wet */; const char* over = nullptr; float overSpl = 0; /* what lies on it */ };
enum { GROUND_DUST = 226, GROUND_COURT };      // beside the materials
inline const GroundSound& groundSound(int mat) {
    static const GroundSound BRICK{"brick", 0, 1, 20000, false, false}, HERRING{"brick", 0, 1.05f, 20000, false, false}, PLAZA{"brick", .5f, .95f, 16000, false, false}, HEX{"hex", -2, 1, 12000, false, false}, GRANITE{"granite", 1, 1, 20000, false, false}, SETT{"granite", 0, .93f, 14000, false, false},
        POLISH{"polished", 2, 1, 20000, true, false}, LIME{"limestone", -1, 1, 14000, false, false}, BLUE{"bluestone", 0, 1, 20000, false, false}, SCHIST{"bluestone", 0, .92f, 12000, false, false}, SLABS{"concrete", 0, 1, 20000, false, false}, CAST{"concrete", 0, 1.08f, 20000, false, false},
        AGGR{"concrete", 0, 1.02f, 20000, false, false}, ROAD{"asphalt", -3, 1, 12000, false, false, "dust", -9}, COURT{"asphalt", -3, 1.05f, 14000, false, false, "dust", -1} /* Van Am: worn and sandy, every step a crunch of a sixth of a second in the walk */, ROOF{"asphalt", -4, .9f, 7000, false, true}, TILE{"tile", 1, 1, 20000, true, false}, WOOD{"wood", 1, 1, 20000, false, false}, DECK{"deck", 2, 1, 20000, false, false},
        IRON{"grate", 2, 1, 20000, false, false}, PLATE{"grate", 1, 1.35f, 20000, false, false}, DUST{"dust", -1, 1, 20000, false, false}, GRAVEL{"gravel", 2, 1, 20000, false, true}, LAWN{"grass", -6, 1, 9000, false, true}, SOIL{"soil", -4, .97f, 9000, false, true, "dust", -9}, MULCH{"soil", -6, .88f, 4500, false, true, "leaves", -7}, LEAVES{"leaves", 2, 1, 20000, false, true};
    switch (mat) {
    case M_HERRINGBONE: return HERRING; case M_PAVER: case M_TANPAVER: case M_BRICK_RED: return BRICK; case M_DECKBRICK: case M_PLAZABRICK: return PLAZA; case M_HEX: case M_HEXPALE: return HEX;
    case M_GRANITE: case M_PINKGRANITE: case M_STEP: case M_STEPPINK: case M_GRANITE_PALE: case M_KERB: case M_FOUNT: return GRANITE; case M_SETT: return SETT; case M_MARBLE: case M_ALMASTONE: case M_SUNDIAL: return POLISH;
    case M_LIMESTONE: case M_JURA: case M_PALESTONE: case M_CATHSTONE: return LIME; case M_BLUESTONE: case M_SLATE: return BLUE; case M_ASHLAR: case M_SCHIST: case M_STONEWALL: return SCHIST; case M_PRECAST: case M_CONCRETE: return CAST; case M_AGGREGATE: return AGGR;
    case M_ASPHALT: case M_ROADPAINT: return ROAD; case M_ROOFTAR: return ROOF; case M_TERRACOTTA: case M_QUARRY: return TILE; case M_WOOD: return WOOD; case M_ASPHBLOCK: return DECK; case M_IRON: return IRON; case M_ALU: case M_BRONZE: case M_CHROME: case M_COPPER: case M_VERDIGRIS: case M_COPPERDARK: return PLATE;
    case M_GRAVEL: return GRAVEL; case M_LAWN: return LAWN; case M_SOIL: case M_BANK: return SOIL; case M_MULCH: case M_IVY: case M_HEDGE: return MULCH; case M_LITTER: case M_LEAFBED: return LEAVES; case GROUND_DUST: return DUST; case GROUND_COURT: return COURT; default: return SLABS; }
}
struct Gait { float speed = 1.4f, slope = 0 /* of a ramp */, rise = 0 /* metres from the last footfall to this one, by steps */; bool stair = false, left = false; float crouch = 0; };
inline char gaitOf(const Gait& a, bool soft) { const bool run = a.speed > (a.stair ? 1.9f : 2.4f); return run ? 'r' : soft || !a.stair ? 'w' : a.rise > .06f ? 'u' : a.rise < -.06f ? 'd' : 'w'; }
// how loud one treads, dB(A) for the loudest twentieth of a second at one's own ears, on concrete. Filmed walks over the campus have their steps some ten decibels under the murmur of the place; here they are let
// through a little more, so that the ground can be told, and running stands out
inline float treadLevel(const Gait& a) { const float v = clampf(a.speed, .6f, 7); return 44 + (v > 1.4f ? 32 : 22) * std::log10(std::min(v, 3.f) / 1.4f) + 12 * std::log10(std::max(v, 3.f) / 3) + (a.stair ? a.rise > 0 ? 4.f : 3.f : -12 * clampf(a.slope, -.2f, .1f)) - 5 * a.crouch; }
