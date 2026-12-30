// What surfaces inside are made of. The numbers go on where the campus's own materials (world.h) end; those can be used as well: finishOf() says which of these they become. Colours are roots of the albedo, as everywhere.
// a0 and a1 are the two numbers a surface carries with it (Kit::args); what they mean stands behind each name. MatDef of a finish: how bright it is on average for a white tint (for the light), whether it is metal.
#pragma once
#include "world.h"
#define FINISHES(X) \
    X(PLASTER, 1.f, 0) /* painted plaster; a0: how rough the trowel was, 0 .. 100; a1: how old, 0 .. 100: stains, runs, mended cracks */ \
    X(STONE, 1.f, 0) /* limestone; a0: height of a course in cm (0: one piece), a1: length of a stone in dm, 100 more: old and sooty, the blocks differ and the joints are dark; 200 more: blocks nearly alike, under wide brownish clouds of soot, as old limestone is indoors */ \
    X(MARBLE, 1.f, 0) /* polished; a0: 0 white with grey veins, 1 green (Connemara), 2 red, 3 black, 4 cream (Istrian, Botticino), 5 grey, 6 rust breccia, 7 dark green granite with few veins, 8 green and brown in swirling beds, 9 pale green with long slanting streaks (by the texture coordinates), 10 dark red Levanto in a torn net of white veins; a1: slabs of so many dm, 0 one piece, 254 carved and not polished */ \
    X(GRANITE, 1.f, 0) /* polished; a1: slabs of so many dm */ \
    X(WOOD, 1.f, 0) /* oak under varnish, grain along the length; a0: gloss 0 .. 100 (0: 55), a1: 1 veneer of a calm wood (maple, birch), 2 straight-grained and quiet, as good oak in panels is; 10 more: dusted every day, no dust on it however high */ \
    X(PARQUET, 1.f, 0) /* a0: 0 strips, 1 herringbone, 2 blocks of five, 3 strips of clear maple under gloss as in a gymnasium; a1: width of a strip in mm (0: 57) */ \
    X(TERRAZZO, 1.f, 0) /* a1: brass strips every so many dm (0: none); a0: 0 fine and even, else coarse chips of strong contrast, their size in percent up to 200; over 200: a quiet ground strewn with single chips, a0 - 200 in a hundred */ \
    X(TILE, 1.f, 0) /* glazed or ground; a0: edge in cm, a1: 0 square, 1 chequered, 2 running bond 2 : 1, 3 hexagons, 4 quarry tiles, 5 chequered in the tint, dark red and dark green; of a station under a street: 6 white wall tiles 2 : 1 with the soot of a hundred years, 7 a scuffed floor with chewing gum, 8 small tiles no two burnt alike */ \
    X(MOSAIC, 1.f, 0) /* small cubes of marble; a0 1: marble broken into small many-cornered pieces, laid close and polished; a1 of the cubes: polish, 0 dull .. 20 as a mirror nearly */ \
    X(LINO, 1.f, 0) /* waxed vinyl; a0: tiles in cm, 0 sheet; a1: 1 old tiles, no two alike, dirt in the joints and heel marks, 2 a table top: rubbed smooth by sleeves */ \
    X(CARPET, 1.f, 0) /* a0: 0 plain loop pile, 1 tiles of 50 cm, 2 small figure, 3 leaves in two tones; 4 short ripples in rows, tone in tone; 5 planks of 25 cm by 1 m in four tones of the tint, 6 a net of laths with roses, its fields a1 cm wide, the tint its dark ground */ \
    X(RUG, 1.f, 0) /* knotted; texture coordinates from the middle, a0 and a1: half width and half length in dm */ \
    X(CLOTH, 1.f, 0) /* woven; a0: 1 fine, as books are bound in */ X(LEATHER, 1.f, 0) \
    X(BRONZE, 1.f, 1) X(GILT, 1.f, 1) X(STEEL, 1.f, 1) /* a0: perforated, a hole every so many mm (0: plain) */ X(CHROME, 1.f, 1) \
    X(IRON, 1.f, 0) /* painted metal */ X(PAINT, 1.f, 0) /* eggshell paint on wood or metal; a0: gloss 0 .. 100 (0: 45) */ X(PLASTIC, 1.f, 0) X(RUBBER, 1.f, 0) /* a0: sheet with pale flecks, so many in a hundred (0: plain rubber), 100 more: waxed and polished by feet; a1: grooves across the first texture coordinate every so many cm */ \
    X(GLOW, 0.f, 0) /* gives light of its own; a0: brightness in hundreds of candela a square metre (a globe of 800 lm: 50); a1: 1 a skylight: shines with the day and is dark at night, a0: share of the sky's light it lets through, in tenths */ \
    X(SHADE, 1.f, 0) /* lamp shade, lit from within; a0 as GLOW */ \
    X(PAPER, .75f, 0) /* printed sheet; a0: which; texture coordinates in metres from its lower left corner, a1: width in cm */ \
    X(BOOKS, .16f, 0) /* a shelf of books on one flat face: u along the shelf, v up from the board in metres; a0: height in cm between boards, a1: which books */ \
    X(BOARD, .9f, 0) /* blackboard, wiped */ X(WHITE, 1.f, 0) /* whiteboard */ X(CORK, 1.f, 0) \
    X(ACOUSTIC, 1.f, 0) /* hung ceiling; a0: edge of a tile in cm (0: 61) */ \
    X(TILEVAULT, 1.f, 0) /* Guastavino's tiles in herringbone; a0 1: burnt unevenly, buff to brown and pale, dark joints */ X(CONCRETE, 1.f, 0) /* a0: cast against boards so many dm wide, with joints, tie holes and runs (0: as it is), a1: their height in dm (0: square) */ X(BRICK, 1.f, 0) /* a0 2: as 1, but burnt evenly; a0 1: long thin Roman bricks of 20 x 4 cm, buff to brown with iron spots, pale joints */ \
    X(PANE, .05f, 0) /* dark glass */ X(SCREEN, .1f, 0) /* a0: 0 off */ X(DARK, .01f, 0) X(LEAF, 1.f, 0) \
    X(SKYDOME, 1.f, 0) /* matt blue plaster of a dome */ X(PICTURE, 1.f, 0) /* the picture this house brings with it (Pack::pic), its texture coordinates from 0 to 20 across and down (the bake moves what lies beyond 30); a0: 0 a painting on the wall, 1 bronze let into marble of the tint, 2 the same on a ground of bronze, a1: which twelfth of the picture, three beside each other; outside it there is only marble */ \
    X(ORNAMENT, 1.f, 0) /* painted by hand on plaster, wood or canvas, the tint is its ground; a0: pattern (0 only the brush, 1 guilloche, 2 key, 3 scrolls, 4 palmettes, 5 lozenges, 6 a square field with a rosette, 7 lines; whole walls of the eighteen nineties in metres, without the colours: 8 roundels in a net of rings, tone in tone, 9 vines, grapes and shields; bands: 10 slanting ribbons, 11 triangles and flowers; cast in relief: 12 leaves in two colours, 13 leaves tone in tone, 14 egg and dart, 15 small square blocks) + 16 x colours (0 gold, 1 cream and red, 2 gold and blue, 3 green and gold, 4 white, 5 rose and grey on old gold, 6 relief in old gold: pale on its own shade, 7 patterns 1 to 7 cast in plaster of the one tint); a1: breadth in cm; texture coordinates in metres, v from edge to edge */ \
    X(STAINED, .3f, 0) /* leaded glass, lit from behind; a0: 1 matt, for lamps close behind it, 0 clear and uneven, 10 a whole light of coloured glass in lead (roundels on blue and ruby between borders), 11 scenes in borders under canopies of silver glass, 12 grisaille, 20 to 22 the same three in deeper blue and ruby and 2.5 times as bright as the light they let in, for glass that glows in a dark church; these with a1 the breadth of the light in dm and u counted from its middle; a1: how many tenths of the light that falls on it come through (0: all of it), more than 10 for a pane that stands deep in its wall: its corners' normals look outwards, where the light comes from; in a thing with `lamp` in its name, or it shuts out the daylight; texture coordinates in metres */ \
    X(PERF, .72f, 0) /* sheet metal full of holes in staggered rows, a lit void with ducts and joists behind it; a0: pitch of the holes in mm (0: 25), a1: blank edge round panels of so many dm across u (0: none), twice that along v */ \
    X(BLOCK, 1.f, 0) /* wall of concrete blocks 40 x 20 cm under gloss paint, joints raked and painted over; a0: gloss 0 .. 100 (0: 55), a1: 1 painted bricks 21 x 6.8 cm instead */ \
    X(TRAVERTINE, 1.f, 0) /* sawn across its beds, not filled: veins and rows of small holes run up the wall; a0: 1 they run along it, 2 polished and filled (floors, tops); a1: breadth of the slabs in dm (0: one piece) */ \
    X(CLEAR, .05f, 0) /* clear glass one sees through, drawn over the lit picture (shaders/clear.frag): the tint is what a sheet lets through; a0: dirt and finger marks 0 .. 100; 100 .. 200: cloudy, so many in a hundred over 100 (only between a room and the open air, its front into the room). Only for what is fixed in a room, not in a thing */ \
    X(RIBBED, .80f, 0) /* rough concrete in upright ribs, as split fluted blocks or columns cast against battens; a0: pitch of the ribs in mm (0: 51), a1: height of a course in cm (0: 20, 255: cast in one piece) */ \
    X(WATER, .45f, 0) /* water of a swimming pool with its lined basin seen through it: texture coordinates in metres from the corner of the basin, lanes along v; a0, a1: breadth and length of the basin in dm; deep where v is 0 */
enum Finish : uint8_t { F_BEFORE = 159,
#define X(n, k, m) F_##n,
    FINISHES(X)
#undef X
    F_LAST };
constexpr int F_FIRST = F_BEFORE + 1;
static_assert(int(M_COUNT) < int(F_FIRST) && int(F_LAST) < 255, "finishes");
