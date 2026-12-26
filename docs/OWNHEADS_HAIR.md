# Hair and beards of players' own heads: how it stood when it changed hands (86b4725e)

Judges (five fresh ones a round, eight views at 1.1 m, real heads, hair counted): 4.0 before strands, 4.3 with the first, 4.1 with strands that flow. In their words, most named first: "hair and beard are shells, not strands: a photograph shows overlapping locks, gaps with depth, uneven tips"; "hair-to-skin borders are cut, torn or smeared: a photograph shows single hairs thinning out over visible scalp, with a soft contact shadow"; "hair ends in a blunt, square block across the cheek"; "the beard is a stiff bib with a bald hole and a cut-off upper edge"; "loose black flakes at the neck" (afro); "a broad plastic sheen".

Works: hair leans over clothes instead of breaking (`ownwear.cpp`); strands follow the shell and are bound to it (`strands()` in `headmath.cpp`, `Cooked::tie`); coils for curls; one band of sheen; old light in the picture evened out (`strand.frag`); all of it at the door too; FXC .3 s.

Does not work:
1. The border on the skin: the shell is drawn back there (`strand.frag`, `over`), the hairs across it are too few and all alike, and nothing darkens the skin below them.
2. The outline stays that of the shell in the file, so it reads as a helmet however fine the strands are.
3. Long hair ends bluntly on the shoulder (`lay()` tears the shell between ahead and behind; two rows less of shell and strands hanging on were not enough).
4. Speckled shadow of strands on white cloth in the sun: `contact()` of `light.frag` meets them in the depth picture.
5. The painted cards at the rim of an afro are flakes; they are left out only for straight hair.
6. 36 bytes a corner; 24 were asked for. Two overlong triangles or so in 4 of 57 heads.

About to do: thin out the shell at the hairline by density instead of by an edge; short hairs of unequal length and slope growing there out of the skin, with a soft darkening of the skin (openness of the face's corners below hair); cards of curls replaced by coils that stand off the shell; strands at the outline that leave it as locks.

A check that found a crash: build `ownwear.cpp` and `headmath.cpp` with `-fsanitize=address` and lay every head over a torso.
