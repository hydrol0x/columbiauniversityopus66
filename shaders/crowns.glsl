// light in the crowns: share of the sky straight above, how much light is left deep inside, light through a leaf from the sky, sun that the shadow maps hide from far leaves, sun that comes through other leaves, sun through the leaf itself, how far the light in the shade has taken the colour of the green leaves it came through (it grows no brighter by that), what is left of the sun on the side of a far crown that is turned away from it, and what is left of the blue of the sky once green leaves have passed it on to one another (July film, middle tones 46 59 27; ours had 47 56 40)
#define LEAF_UP .45
// The crowns of autumn (docs/TREES.md), from 4 m on and in full from 10 m: less of the sun, more of the sky and of what comes green through leaf behind leaf, so that a crown has no black holes beside its bright leaves. x: share of the sun, y: of the sky,
// z: how far the shade between the leaves is lifted, w: sun by way of several leaves. Nearer than 18 m, where single sprays leave darker gaps than whole boughs, some more, or a row grew darker as one came to it. It ends with the leaves: evergreens in winter are as they were. Only for leaves still green, as those of the film are
#define FALL_NEAR vec4(.55, 1.62, .55, .031)
#define FALL_FAR vec4(.58, 1.45, .40, .022)
#define FALL (LATE * (1. - smoothstep(.888, .920, uYear.x)) * smoothstep(4., 10., dist))
#define LEAF_IN .70
#define LEAF_THRU .95
#define LEAF_FAR .60
#define LEAF_BETWEEN 1.2
#define LEAF_SUN 1.2
#define LEAF_HUE .8
#define LEAF_BACK .65
#define LEAF_BLUE .45
// the tired green leaves of late September: only what the sun strikes itself still glows, the rest of a crown stands dark before the sky (film: 1376, 1450, 1488). Shares of the numbers above: light of the sky through a leaf, sun by way of other leaves, sun through the leaf, light in the shade; and how light and how grey thick green leaves and all far ones are in the sun ; sun through leaves deep in a crown and at its edge; far crowns of July in the sun
#define TIRED_THRU .35
#define TIRED_BETWEEN .35
#define TIRED_SUN .72
#ifndef EVE
#define EVE 1.
#endif
#define EVE_LIT 2.3
#define TIRED_SHADE .80
#define TIRED_LIT .52
#define TIRED_GREY .35
#define FRESH_DEEP .35
#define FRESH_SHADE .75
#define FRESH_GREY .45
#define FRESH_TONE vec3(1.02, 1., .66)
#define FRESH_DULL .55
#define FRESH_RED .86
#define FRESH_SUN .29
#define TIRED_AIRY .85
#define AIRY_BETWEEN 1.0
#define AIRY_GOLD 0.0
#define FRESH_EDGE .60
#define TIRED_DEEP .30
#define TIRED_EDGE 1.35
#define FAR_LIT .60
