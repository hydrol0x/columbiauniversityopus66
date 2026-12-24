// A step is not one sound. The heel comes down, the foot rolls over what lies on the ground, the ball slaps, and half a second later the sole rubs and pushes off; upstairs only the ball lands and the push is
// hard, downstairs the toes come first and the heel drops after them, running it is one blow of the middle of the foot. Here that is written down as a list of small sounds with their times; the sounds of each
// ground are cooked by tools/cook_steps.py: h heel, t ball and toes, s sole.
#pragma once
#include "world.h"
struct GroundSound { const char* name; float spl, rate, cut; float toe, rub; /* decibels more or less than usual for the ball and for the sole */ bool smooth /* squeaks when wet */, soft /* gives way: no click, no ring, squelches when wet */; const char* over = nullptr; float overSpl = 0; /* what lies on it */ };
enum { GROUND_DUST = 226, GROUND_COURT };      // beside the materials
inline const GroundSound& groundSound(int mat) {
    static const GroundSound BRICK{"brick", 0, 1, 20000, 0, 0, false, false}, HERRING{"brick", 0, 1.05f, 20000, 0, 1, false, false}, PLAZA{"brick", .5f, .95f, 16000, 0, 0, false, false}, HEX{"hex", -2, 1, 12000, 1, 2, false, false}, GRANITE{"granite", 1, 1, 20000, 0, -2, false, false}, SETT{"granite", 0, .93f, 14000, 2, 1, false, false},
        POLISH{"polished", 2, 1, 20000, 0, -4, true, false}, LIME{"limestone", -1, 1, 14000, 0, 0, false, false}, BLUE{"bluestone", 0, 1, 20000, 0, 1, false, false}, SCHIST{"bluestone", 0, .92f, 12000, 1, 2, false, false}, SLABS{"concrete", 0, 1, 20000, 1, 0, false, false}, CAST{"concrete", 0, 1.08f, 20000, 0, -1, false, false},
        AGGR{"concrete", 0, 1.02f, 20000, 0, 4, false, false}, ROAD{"asphalt", -3, 1, 12000, 0, 2, false, false, "dust", -9}, COURT{"asphalt", -3, 1.05f, 14000, 0, 3, false, false, "dust", -1} /* Van Am: worn and sandy, every step a crunch of a sixth of a second in the walk */, ROOF{"asphalt", -4, .9f, 7000, 0, 0, false, true}, TILE{"tile", 1, 1, 20000, 0, -3, true, false}, WOOD{"wood", 1, 1, 20000, 0, -2, false, false}, DECK{"deck", 3, 1, 20000, 0, -1, false, false},
        IRON{"grate", 3, 1, 20000, 0, -3, false, false}, PLATE{"grate", 1, 1.35f, 20000, 0, -3, false, false}, DUST{"dust", -1, 1, 20000, 1, 2, false, false}, GRAVEL{"gravel", 4, 1, 20000, 1, 1, false, true}, LAWN{"grass", -6, 1, 9000, 0, -1, false, true}, SOIL{"soil", -4, .97f, 9000, 0, 0, false, true, "dust", -9}, MULCH{"soil", -6, .88f, 4500, 1, 2, false, true, "leaves", -7}, LEAVES{"leaves", 2, 1, 20000, 1, 2, false, true};
    switch (mat) {
    case M_HERRINGBONE: return HERRING; case M_PAVER: case M_TANPAVER: case M_BRICK_RED: return BRICK; case M_DECKBRICK: case M_PLAZABRICK: return PLAZA; case M_HEX: case M_HEXPALE: return HEX;
    case M_GRANITE: case M_PINKGRANITE: case M_STEP: case M_STEPPINK: case M_GRANITE_PALE: case M_KERB: case M_FOUNT: return GRANITE; case M_SETT: return SETT; case M_MARBLE: case M_ALMASTONE: case M_SUNDIAL: return POLISH;
    case M_LIMESTONE: case M_JURA: case M_PALESTONE: case M_CATHSTONE: return LIME; case M_BLUESTONE: case M_SLATE: return BLUE; case M_ASHLAR: case M_SCHIST: case M_STONEWALL: return SCHIST; case M_PRECAST: case M_CONCRETE: return CAST; case M_AGGREGATE: return AGGR;
    case M_ASPHALT: case M_ROADPAINT: return ROAD; case M_ROOFTAR: return ROOF; case M_TERRACOTTA: case M_QUARRY: return TILE; case M_WOOD: return WOOD; case M_ASPHBLOCK: return DECK; case M_IRON: return IRON; case M_ALU: case M_BRONZE: case M_CHROME: case M_COPPER: case M_VERDIGRIS: case M_COPPERDARK: return PLATE;
    case M_GRAVEL: return GRAVEL; case M_LAWN: return LAWN; case M_SOIL: case M_BANK: return SOIL; case M_MULCH: case M_IVY: case M_HEDGE: return MULCH; case M_LITTER: case M_LEAFBED: return LEAVES; case GROUND_DUST: return DUST; case GROUND_COURT: return COURT; default: return SLABS; }
}
struct Tread { float t /* seconds after the foot arrives */; char part; float db, rate; };      // part: h, t, s
struct Gait { float speed = 1.4f, slope = 0 /* of a ramp */, rise = 0 /* metres from the last footfall to this one, by steps */; bool stair = false, left = false; float crouch = 0; };
// how hard one treads, as the speed of a walk on the level that does the same
inline float vigour(const Gait& a) { return a.stair && a.rise > .06f ? clampf(a.speed * 1.15f, 1.1f, 5) : a.stair && a.rise < -.06f ? clampf(a.speed * 1.2f, 1.3f, 6) : a.speed; }
// what one foot does from its arrival to its leaving
inline std::vector<Tread> footPlan(const Gait& a, const GroundSound& G, Rng& g) {
    std::vector<Tread> r; const float run = smoothstep(2.0f, 3.2f, a.stair ? a.speed * 1.5f : a.speed), slow = std::pow(1.4f / clampf(a.speed, .6f, 6), .6f), some = g.range(.86f, 1.16f); auto put = [&](float t, char p, float db, float rate = 1) { r.push_back({std::max(0.f, t), p, db + (p == 't' ? G.toe : p == 's' ? G.rub : 0), rate}); };
    if (a.stair && a.rise > .06f) {      // up: the ball of the foot, no heel; the weight then goes over it and the sole grinds
        const float hard = run * 3; put(0, 't', -2 + hard + g.range(-1.5f, 1), .97f); if (g.f() < .30f * (1 - run)) put(g.range(.10f, .16f), 'h', -15 + g.range(-2, 2), .92f);
        put(mixf(.30f, .13f, run) * some, 's', -6 + g.range(-2, 2), .96f); if (g.f() < .16f) put(.004f, 's', -5, 1.14f); /* the toe brushes the riser */ return r; }
    if (a.stair && a.rise < -.06f) {      // down: toes, then the heel falls the rest
        const float gap = mixf(.085f, .030f, run) * g.range(.7f, 1.4f); put(0, 't', -4.5f + g.range(-1.5f, 1.5f), 1.05f); put(gap, 'h', 2 + 2 * run + g.range(-1.5f, 1.5f), .94f); if (g.f() < .55f) put(gap + g.range(.018f, .035f), 't', -6, .95f); /* slap */ if (g.f() < .5f) put(.36f * some, 's', -16 + g.range(-3, 2)); return r; }
    const float up = clampf(a.slope * 6, 0, 1), down = clampf(-a.slope * 6, 0, 1);
    if (run > .5f) {      // running: the middle of the foot, both blows as one, and the push follows at once
        put(0, 'h', -1 + g.range(-1, 1), .95f); put(g.range(.007f, .017f), 't', 0, .94f); put(g.range(.11f, .16f), 's', -12 + g.range(-3, 2), 1.06f); return r; }
    const float gap = .098f * slow * some * (1 - .45f * up + .15f * down);      // from heel to ball: 80 to 120 ms at a walk
    put(0, 'h', -2.5f * up + 1.5f * down - 4 * a.crouch, 1); put(gap * .45f, 's', -20 + g.range(-3, 2), 1.03f); /* rolling over grit */ put(gap, 't', -9 + 2 * up + 1.5f * down + g.range(-2.5f, 2), 1);
    put(.60f * slow * some, 's', -13 + 4 * up - 3 * down + g.range(-3.5f, 2.5f), 1); if (g.f() < .07f) put(-.0f, 's', -6, 1.05f); /* a foot not quite lifted */ return r;
}
