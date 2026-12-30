# Hair of players' own heads: where it stands (28 December 2026)

On `claude/own-heads-hair`; how strands work stands in [OWNHEADS.md](OWNHEADS.md), "Strands".

- **Judged** (made-up people, covered sky, blind pairs beside the photograph, two fresh viewers a round):
  - Hair, 78ca22b2 against 6ef85644, 16 people, Standard, front, half side and behind at 1.5 and 3.2 m: 20 better, 10 equal, 2 worse. Two rounds before it came out level (11 : 13 and 12 : 11), and it was tuned between them on the same people: mostly slight differences, no independent proof.
  - Beards, 4dd5a6d3 against 78ca22b2, 12 people, High, 1.1 m: 22 of 24. Tuned on ten of the twelve.
  - Version two so far, 3a18df5b against version one (6d88b08d), 16 people, eight of them never used for tuning the look of hair, 40 frames, four control pairs that both viewers called equal: 9 better, 5 worse, 18 equal. Better: locs, beard along the jaw, sides of the curly crop. Worse: long red hair (clearly) and long brown hair, both from the step at the temples; on the eight new people one better, one worse, 14 equal. The step was then left out for straight hair and kept to the height of the eyes for the rest; that state was looked at by the maker only.
  - Long hair: the sky as two wide lights through the strands and a fifth more corners (1041f796) against the state before, eight women, two viewers: 7 better, 7 worse, 2 equal; dyed hair lost, it came out pale. After the mending of dyed hair (52014c78) against version one with its new coverage (08b3457e), eight other women, Standard: clearly better in 2 (white-blond, green), both viewers; the other six only slight. Those count for nothing: both viewers preferred the lower picture nearly always, in the two control pairs of the same picture, too. The aim, 6 of 8 better, is NOT reached.
  - The new drawn sheet (9da5f2c8: locks of several wisps with gaps, coverage that keeps them) against c3e2ba9c, eight women never used, two viewers, sides swapped between them, dusk for all, both control pairs rightly called equal: 8 better, 7 worse, 1 equal; clear ones 2 : 2. No gain that viewers see. Marks for hair 4 to 5 of 10 in both versions. Clearly worse was platinum hair made yellow (mended since); named by both as least real: locks like cords, each with a shine of its own, ends like a comb, no dark roots, a rough crown. Locks of long hair have shared their slope, shade and tone more since (d7698e80), not judged.
  - **Long hair combed** (7748606a) against the live version (031c60dc), eight women, two of them seen before, one person a sheet at full size, two viewers, sides swapped, dusk for all, four control pairs all called equal: 16 of 16 better, 9 clearly. Marks 5.2 of 10, before 4.1. The black hair and the lone locks were mended after that round (0342cd8c, 1d8c81c5), not judged blind.
- **How pictures must be taken**: from behind with 55 degrees at 3.2 m, the player's own view; and after 40 frames. After 10 frames soft strands are still a net of dots, which viewers took for grey speckle on white shirts: all rounds above were taken after 10.
- **Black hair looked grey and shaved in low sun**: that was the painted scalp, not the gleam. A tenth to a quarter of skin came through the paint, and a smooth scalp in the hair's own colour lacks the shade that hairs throw on each other (`roots()`, `dull` and `deep`). Side of one head in the sun: 87 75 66 before, 52 47 40 now. For version one alone: 1d44d881. The paint is made by the maker: heads made before stay grey.
- **Colour of the strands** (`grow.cpp`): a slight cast on light hair is taken out, a dye never; black under an evening's gold does not turn navy, navy under white light stays navy; black hair is judged by its dark quarter. Whoever changes a rule here looks at dyed hair as well: one of these made vivid green brown.
- **Limits of the file** (`src/strandlimits.h`): 4,000 strands, 40,000 points, 64 a strand. A great mane had 46,000, the engine refused the head and nobody saw it; the maker now thins the points. Look at new people with the reader (`hm.cook`), not only at the door.
- **False beards**: long hair that falls round the chin was taken for a beard that hangs (two girls of about 105 people without a beard); such a beard must now have hair on the upper lip.
- **How long hair is laid** (`comb()`, `share()` in grow.cpp): after all guides stand, each takes way, depth and colour from its neighbours within a centimetre, what the photograph shows stays nearer to where it was; ends stop one after the other; no short crossed strands at the crown; a crown darker than the lengths is dark roots (light comes from above). Three rounds on light and strands had brought nothing. The maker does it: heads made before keep their old hair.
- **Black in a low sun**: `strand.frag` let no strand be darker than .0135; ten times that is light brown. The floor is .006 now.
- **A browser build with emscripten 3.1.64 stands still after two pictures**: the program ends itself (`keepRuntimeAlive`). A newer one does not; for a test put `=>true` there.
- **Lists of pictures**: `at:` changes the light for the first person of a list only, the others stand in the light before; one list for each hour, or dusk is a grey day.
- **What closes a head**: a dark body inside the hair: crown and back of the head where at least a part of the hair is long enough to lie, the neck under long hair; not before the ears, not on shaved or cropped skin. Short tufts (the ground) only in the gaps over the forehead and on the crown: over the whole head they took a quarter of the corners on Standard and looked like felt.
- **Beards**: hair beside the mouth only where the jaw is nearly as dark against the cheek as the chin's hair is; between that and bare skin lies stubble. Under a dyed top beard and shaved sides have their own colour.
- **Cost** (57 heads): files at most 427 KB; corners at most 58,239 on High, 24,859 on Standard, about 11,000 (at most 13,243) on telephones; there the finest range is now drawn up to 4 m as on all other cards, for one head: some 6,000 triangles more than before from 2.7 to 4 m. 200 to 250 ms to make ready, telephones 160 ms, on this machine.
- **Checked**: readers of page and engine alike; 57 heads made, damaged memory and indices with the address checker, none.
- **Not proven**: telephones, a real graphics card (frame times were compared on a software renderer: the same with four long-haired heads at 1.5 m), night and rain, hoods. Seen in a browser: six people at noon, before the last mending of black hair.
- **Known not to work**: strands read as cords without shine; jagged hairlines and upper edges of beards; short beards stop before the ear; bare temples: +4 % at the height of the eyes (median of eleven, +9 before), long straight hair still +11; pale flakes on the crown of grey curls; beads; long fair hair is stringy; pink tint on Background Color 42; locs of Expression x Sex 31 much too short; webcam pictures not worked on.

## The whorl, the cheek nobody sees, fair hair in shade

- **Whorl.** All combed strands leave the whorl, so two centimetres of scalp lay bare there, pink under fair hair. 150 short strands from just ahead of it are combed back over it (`grow.cpp`, after `comb`).
- **The far cheek.** Where a face is turned away, the photograph only grazes that cheek, and the hair *behind* its outline was laid *onto* it: black cords from eye to mouth. `May` now asks the other cheek wherever the picture sees a place at a worse slant than its mirror place, and a strand ends where it would lie on bare skin (`May::hidden`; smooth long hair alone, 47 of 163 heads).
- **Fair hair in shade** was as light as a white jacket (1.00 and .92 of it, in the sun .69 and .58): the sky was let into the head from all sides at once. From a reflectance of .16 to .42 part of the sheen and of the fill is held back (`skinlight.glsl`). That was .63 and .73 in shade, and seven viewers called gold dull and dusty: now 32 % and 16 %. Dark, red and brown hair is under the threshold.

## Ends and copper

- **Ends** of combed hair hung by themselves like the teeth of a comb, and dark ones ran out into dots on a white coat. Now what hangs within one or two centimetres runs together to one tip (`points` in `grow.cpp`), lengths differ by 17 % at most instead of 30 %, behind there is one line, an end that stands off sideways is cut, and near its tip a wisp is there or it is not (`strand.frag`, vUV.y above .38).
- **Copper.** Combing took the bright strands out of red hair. Against the cheek, red channel, under cloud: photograph .33, live .20, combed .13, now .23 (Hair Style x Sex 34); bright copper was right (.39 for .31) and stays. The step stands by itself after the block of the colour (`copper`).
- **Combing is graded** (`force` in `grow.cpp`): straight hair 1, long waves .45, waved hair that ends above the shoulder 0 (tousled copper had become a smooth helmet). Colours of neighbours are shared less in light hair, for the light in gold is its strands.
- **Hue** of long smooth hair under a grey sky, against the photographs: gold had r/g 1.55 for 1.75, now 1.74; pale copper came out salmon, now a deeper red; platinum lost its green.
- **Forehead**: a short lock that lies for more than half on skin which the photograph shows bare is dropped.

## Black hair, taken apart term by term

Long black hair (Hair Style 00), all hair above the brows against the forehead, light undone, cloud, middle value: whole .024, without the sky's fill .014, **without the sky's sheen .003**, without the sun .024. So the sheen was the veil. On hair darker than .06 (and not deeply dyed) it is now a narrow band across the strands (`exp(-18 lie^2)`, a quarter of it elsewhere) and dies on the way in (`skinlight.glsl`): .010; the photograph has .014. In the long shadow .035 -> .023, in the noon sun .128 -> .096 (the forehead is in the shade there). Brown, gold, red, silver and dyed hair change by less than a tenth, black curls .006 -> .003.

Strands that cross a bare forehead from temple to temple, and strands that stand off alone in an arch over the crown, are dropped (`grow.cpp`).

## Trial, switched off: the photograph's own hair for the front

`FRONT` in `grow.cpp` and in `strand.frag`, both off. A grid in the frame of the photograph is lifted onto the volume of the hair (`Seen::lift`); hair seen past a cheek is set behind it. On it lies the picture of the hair with a soft matte (guided filter on the net's mask), its wide light evened, dark places in the hue of the strands. The slope of each corner is the way to the photograph's camera: the shader shows the picture whole within 25 degrees of it and lets it go into the strands by 50, so nothing smears and there is no edge. It borrows the place of the beard in the file (form 1), so people with a beard go without. 53 to 71 KB a head, about a second of making, 2,200 corners. Better: short dark hair, fringes, two colours; hardly: locs; not yet: the edge of the cheek 20 to 30 degrees aside (where the hair turns away beside a face the picture already gives way, that made it smaller, not good). The matte of `tools/ownhead/matte.py` (page) is cleaner at the cheek than the one here.

**Blind, 29 December: it loses.** Twelve people without beards, strands against strands with the photograph's hair (last state: sheet under the outermost strands, ending above the shoulders, its edge breaking up along the photograph's own strands), straight on and 27 degrees round, 1.2 and 2.4 m, two viewers with X and Y swapped, two control pairs each, all four seen as the same. More like the person: strands 19, photograph 4, same 1; more like a real person: 22 to 2. Alone (two viewers, 12 heads each way): same person 5.96 against 5.92, hair 5.6 against 5.0, real 3.9 against 3.2. It won with a smooth bob alone (Sx 41). Why it loses: a smooth cap or curtain with a cut edge at the cheek, scraps above the head, and hair that is another from the front than from the side; on dark hair the edge at the cheek is still a screen of dots. Stays off.

What the viewers named with strands: flat strips that cross each other on the crown, a band along the hairline like a headband, bare temples with grey specks, ribbons too thick, black hair without strands.

## The crown: one flow

Strips lay across each other on the crown, and along the forehead they ran sideways like a headband. Three causes: strands traced one by one from the photograph and strands grown by rule each had a way of its own; the dark edge of a fringe and the band of gloss were read as strands; and what met the forehead slid round it, also where the photograph shows a fringe that ends there. Now, for **straight long hair seen from in front** (less than 25 degrees round; hair with a slight swing only if it has a fringe), `Flow` in `grow.cpp` takes one field of directions over the top of the head out of the photograph (light wider than 2 mm taken out, 6 mm at the edge left out, the rule as a weak guide) and

- all strands above the brows grow along it, each with the colour of its place; traced ones stay below, as curtains;
- a fringe is found where strands meet the hair's edge at a steep angle and the edge lies on the forehead; it is grown from its edge upwards, evenly, and other strands end there;
- where the flow runs apart one more strand is laid through every place that has too few.

Waves, curls and heads seen from the side keep their old way, to the byte: blind, waves lost 1 to 5 by it and the side view 0 to 2, straight hair and fringes won 8 to 0.

## Temples, and the crown from behind

- **Temples** of short hair. Two rules for looking along the side of a head (`trim`, and sliding a strand back to where hair grows) also took away hair that the photograph shows squarely before a temple; what is seen there now lies there, and one strand follows one rule. The shade that `roots()` paints under hair was lighter than the skin for fair hair, as grey specks; at the temples and the forehead no shade is lighter than what it falls on.
- **From behind** all strands of long smooth hair burst from one point like a tied knot. 300 strands now run over the crown side by side, begun here and there up to 6 cm ahead of the whorl, 8 to 16 cm long, instead of a fan of 150.
- **Corners where a lock bends** (`bends`, range 0, straight hair): the same number, but close over the crown and on the shoulders and wide apart where it hangs. Evenly spaced each lock was a bent wire.

Blind, twelve heads not tuned on, two viewers: temples 10 to 2, from behind 9 to 0 and 3 the same; four of four control pairs seen as the same. Files 3.5 KB larger on average, corners unchanged.

## Beards from 4 m on, and short curly ones

- **Black clumps from 4 to 8 m** (middle version, and nearer for everybody but the three nearest). One card stood for some forty short hairs and covered all the skin they leave free. Cards for hairs under 2.4 cm now carry how much they cover (`Free::deep`, `headgrow.cpp`), and `strand.frag` lets the skin through. In the light copy the number travels in the byte that says shell or card: older readers take all of them for cards. Light copies made before keep their clumps until they are made anew.
- **Gone from 8 m on** (far version): every grown beard on a head with hair, and on a bald one. `farRow` in `ownhead.cpp` sent beards to a second picture that is only there when hair and beard do not share the picture of strands; each corner says itself which it is (`more`).
- **Short curly beards** (hair of coils, locs or braids, and less than 4 cm below the chin) were cords of up to 3 cm. The mass is now in the skin's picture, small dark curls over a grained ground; on it stand single hairs, each a little hook of a millimetre, and off the chin a few cards of curls. Tuned on one man alone (Hair Style 28), for there is no second one with coils and a beard among the 163; tried by force on four others. Longer ones stay strands: as curls they were bits in the air.

Blind, ten bearded people at 2, 4, 6 and 10 m, two viewers: like the photograph 20 to 0, like a real beard 20 to 0, the same man's beard over all distances 20 to 0; four of four control pairs the same. Still wrong: the tip of a long grey beard is dark from 4 m on, a short beard is a little darker at 4 m than at 2, cheeks and jaw have less stubble than the photograph.

## Length, and hair from 4 m on

- **The middle version** (from 4 m on, and in a browser for everybody but the three nearest): the straight line between two corners of a lock cut through the skull by up to 5 mm, and hair combed flat was bald there. Corners on the skull are lifted by what the line sinks (`headgrow.cpp`). A group ends where its long strands end (the lowest sixth), not at their middle.
- **The far version** (from 8 m on) ran out into a haze at the collar, for its few broad sheets were cut to the very tips of the strands' picture. They now end higher up in it (.44 to .68, each at a place of its own) and widen towards the ends, waved hair by .8, instead of tapering. Corners the same.
- **Length.** The maker sees a frame round the head that stops at some 1.38 m, so everybody's long hair ended a hand below the shoulder. Smooth and waved hair that leaves the picture at its lower edge now goes on by 12.5 cm, half of the strands all the way, the others less; curls do not. Whoever has the whole photograph can say where the hair really ends: `own_ends(below)`, before step 4, how far below the chin in heights from the chin to point 9 of the forehead; 0 when it is not known or leaves the photograph too. The page does not call it yet.

## Finer strands, waves, black hair (29 December, evening)

Each step was shown to two new viewers against the state before it, X and Y swapped between them, two control pairs each; every control pair was called the same.

- **Finer strands** (`draw()` in `headgrow.cpp`). The shared picture has nine wisps in a dense column and seven in a loose one, with less between light and dark (it had five and four). Long locks run out in a point (`whole`), and a straight fringe too (`fringe_`: it uses less of the thin tip of the picture, else it ended higher than before and the painted hair showed under it). Eight people: more real 12 to 3, more like the photograph 12 to 1. Short hair does not take part, there it had made the fringe heavy.
- **Waves without corners.** A lock had some four corners to a wave, evenly spaced: a zigzag. Now they stand where it turns (as in straight hair), and locks that are seen get more of them than those below. As many triangles as before, the same time. A ribbon is measured across its own way, so that it is not thinner on a slope. Eight people: more real 14 to 2, bends more naturally 14 to 2.
- **Black hair, first try: lost.** More of the sky's sheen on the strands that catch it: 5 to 9, and greyer in 13 of 16. *More light on black hair is grey hair.*
- **Black hair, as it is now** (`strand.frag`): on long dark hair some strands catch the sky as before and those beside them less, and their ways are scattered less (`stray`). 8 better, none worse, 8 the same. How far hair is long and lies side by side comes with the corner (`tint[3]`: 255 not at all, 155 wholly; from 128 up it means grown hair as before). Curls, crops, ropes and beards are the same to the pixel.
- **The sun on black hair** (`skinlight.glsl`): its gleam is .20 rough and not .30, so a narrow band with black beside it, where it was a broad dull patch that looked like dust. It widens again from one metre to three (.34): a pixel holds many strands there, and the narrow band was a torn white line (seen in the browser at 532 lines, the pairs had been closer). Here curls take part. 8 to 0. Mean brightness in the sun 33 to 86 (before: 35 to 88).

- **Long hair behind, from three metres on, tucked into a T-shirt** (`ownwear.cpp`; older than this day, Sx 34 showed it). Whether a collar stands off the nape is voted by the corners there. Hoods and stiff collars get 38 to 100 % (six heads), a T-shirt 4 % near by, but 24 % in the middle version with its few corners, and the limit was 25 %. Farther off it is now 40 %.
- **Ends in the middle version**: all long hair stopped at one height, a block. Long points for all of them were a comb on black hair (blind 5 to 3, but less like the photograph, 1 to 10). Now locks longer than 24 cm are full nearly to the end, run out by different amounts, and end a little higher or lower: natural ends 7 to 1, more real 5 to 3, four people. Bobs as they were.

`tests/ownhead/door.mjs` takes whole photographs through the page's own door. Hair Style x Sex 57, Sx 15 and HS 00 show where the hair ends: the maker is told 2.34, 1.36 and 1.16 heights of the face under the chin, and it ends there on the campus.

What the viewers still name, in this order: locks are flat ribbons with evenly spaced grooves; long hair breaks at one height on the shoulders and runs on sideways; locks that begin or end bluntly in the middle of the back; the knot is a ring with a hole; in the sun single cards of black curls light up as hatched patches; black hair in photographs shines cool, here warm.

In the browser (Standard, software drawing, slow clock of 1/60 s a frame): four people walk towards the eye from 4.6 m, past it, away from it, and come from 11.5 m: no fault of WebGL, no hair left behind. That was before the last two points above and the widening gleam, which have been seen in the engine alone. While somebody moves, the edge of black hair is loose dots.

## Ribbons with grooves (29 December, night)

Viewers name them first: "one solid cap", "flat ribbons with evenly spaced grooves". Eight people each time, two new viewers, sides swapped, all control pairs called the same. New to old to same, "more like real hair":

| what was tried | result |
|---|---|
| Soft valleys between bundles, one shade for all locks by where they hang, together with wisps of different width | **3 to 13**, out |
| Wisps of different width and spacing alone | **0 to 16**, out |
| Each lock's colour drawn six tenths towards the mean of those rooted beside it | 9 to 1 to 6, in |
| Fifteen wisps a column (twelve in the loose ones) and not nine (seven) | 11 to 2 to 3, in (like the photograph 11 to 0) |
| The bend over the shoulders rounded by smoothing in `ownwear.cpp` | 3 to 5, out |

What to learn from it: **finer and calmer wins every time** (five wisps, nine, fifteen), and a difference of tone from lock to lock is what makes a ribbon. Measuring led astray here. On photographs light and dark from one to five millimetres is stronger than ours (.14 to .18 against .09 to .11, natural logarithm) and dark places are deeper (1.34 against .88 under the middle), but putting that onto locks as they are makes stripes. It would have to come from the shape of the hair and its shadow. The viewers' marks stay between 4 and 6 of 10.

- **White specks** on shaved backs of heads in the sun: single short tufts stood on the painted skin, each lit up all over. Hair shorter than 4 cm (coils: 3) gleams a quarter as much (`tint[3]` 135, mark 102.125: `matt` .5 in `skinlight.glsl`). Quite matt, they were dark flakes on lighter skin. Single hairs of a shaved head stay as they were.
- **The knot** was a ring with a hole: its strands ended before the middle. Now they wind into it (`grow.cpp`; heads have to be made anew for that).
- **Open: long hair over the shoulders** runs outward almost flat and turns down at a corner, below which it hangs clear of the back, worst over the winter jacket. Smoothing what clothes push out gave a bump. The upper back needs more corners there and a curve of its own.

## Length, width and which side of the shoulder (29 December, late)

Measured against the photograph. Half of the width at the height of the mouth, left and right, in metres, where the outermost strands (95 of 100) lie:

| | photograph | before | now |
|---|---|---|---|
| Sx 15, grey mane | .202 .171 | .172 .148 | .186 .162 |
| Hair Style x Sex 57, blue | .130 .132 | .116 .117 | .125 .128 |
| HS 00, long black | .150 .101 | .133 .091 | .145 .098 |
| Sx 33, long red | .164 .168 | .151 .147 | .165 .160 |
| Sx 30, long fair | .118 .160 | .108 .141 | .118 .155 |

Every long-haired head had lost 6 to 14 %. Where hair ends under the chin, read off a grid, in distances from the eyes to the chin (57: in widths of the face, it is seen from below): Sx 15 1.85 in the photograph, 1.55 before, 1.67 now; 57 1.86, 1.26, 1.70; HS 00 1.5, 1.5, 1.5. Only these three photographs show the whole hair.

- **A face that looks up** (57, the camera 48 degrees below it): the outline over its brow is the crown behind it, and was taken for a quiff in front, which fell over the forehead as a fringe. From 18 degrees on the front is taken thinner (`below` in `hair.cpp`), and from 24 on, if the forehead is bare in the picture, no strand comes onto it (`May::brow`). Of my photographs only this one is seen so.
- **Before or behind the shoulder**: all locks at the side fell behind. Now the maker looks whether the photograph shows hair or cloth before each shoulder; where a fifth to a half of the place is hair and more, the locks at the side go ahead, those farther back only onto the shoulder (all of them ahead bared the neck from the side).
- **Length**: the page takes the lowest 2.5 % of the hair as strays and not 6 (on a broad mane that was several centimetres). The drop is counted from the chin itself, and more strands reach the end.
- **Width**: the outer strands move to the outline that was measured.

Blind, eight long-haired people, likeness, two viewers, four control pairs all called the same: **more like the photograph 16 to 0, length 9 to 0 (7 same), width and fullness 16 to 0, over the shoulders 16 to 0, faults 5 to 5 (6 same)**. The faults were the bare neck from the side and a long strand over the arm; both were mended after that and seen by me alone. Eleven short-haired heads come out the same to the byte.

What is least like the photographs now, by both viewers: on the breast hair breaks up into single strings with the shirt between them, where photographs have a closed soft mass; large soft waves and curled ends are missing; length in part.


## Waves of the middle version (the fourth head)

On Standard only the three nearest heads get the finest hair; a fourth, even at two metres, wears the middle version of some 2,200 triangles. With two corners to a wave its waves were a zigzag. Now it spends no corners on them: the lock is straight and wider, and the picture of its strands swings on it (`uWaves` in `strand.frag`; how far, against the width of the lock, stands in the fourth byte of the corner's tint, where near by stands how calm the hair lies). On the face the swing is a fifth, else a scalloped flap lay over the eye.

Blind, eight heads as the fourth at 2 m beside their own finest version, two viewers, new : old : same: nearer to the finest 9 : 0 : 7, more like real hair 10 : 0 : 6, fewer faults 9 : 0 : 7; all four control pairs called the same. The quiet swing on the face came after that and was only looked at by the maker. No more corners in the finest version, light copies as before, Microsoft's compiler 4.6 s, eight heads in view 1 % slower or less (software renderer, within its noise).

Still told apart from the finest: blunt, comb-like ends, broad flat patches on the crown, a corner at the shoulder.

## Closed on the breast

Every lock had the same number of strips, those that lie five deep at the back of the head and those that hang alone before a white shirt; and towards its ends each drew together to six tenths and thinned to a point over its last third. Now (`headgrow.cpp`, near version, so heads that are stored already have it too): what hangs ahead of the shoulder gets 2.4 times as many strips, all others so many fewer that the sum stays, and each of those broader by as much; hair that hangs free fans out towards its ends and does not draw together, and only the last tenth is a point.

Blind, eight long-haired people, front, back and side at 1.5 to 1.7 m, photograph beside them, two viewers, new : old : same: **more like the photograph 16 : 0 : 0, on the breast 16 : 0 : 0, from behind and from the side 13 : 0 : 3, fewer faults 16 : 0 : 0**; the four control pairs all called the same. Marks for how real the hair is: 4.5 and 5 of 10 (single ones to 6). As many corners as before, eight heads in view no slower.

Without broader strips at the back the shirt came through below the nape; fanned out more than 2.6 times nothing more was won.

Named worst now: ends like the teeth of a comb with a dotted fringe (straight dark hair most); wavy hair like ropes or noodles; the kink at the shoulder with a front and a back curtain and bare neck between.

## Whorl, undergrowth, hair that falls to one side (29 December, night)

- **The whorl winds.** All short hair ran straight out of one point: a wheel with scalp for a hub. Now the growth turns by up to 70 degrees at the whorl and less with every centimetre (`growFrom` in `hair.cpp`), and the short hairs that lie across it turn with it (`grow.cpp`).
- **Undergrowth lies under.** The short dark tufts that close gaps guessed their height from the nearest roots; beside the whorl of long hair there are none, and they lay on top as a dark, matted patch. They stay under the lowest lock that passes (`beneath` in `headgrow.cpp`; stored heads have it too).
- Where long hair runs apart strands are filled in on wavy hair too, and sooner (13 of a place, was 7).
- **Hair that falls down one side and leaves the picture there** (at least 9 cm wide all the way) is long behind as well. It was cut to a bob, by a rule against scarves. Five of 187 heads change by it. One of them wears a tail over the shoulder and now has it open: long at least, not right yet.
- **Loose bits below the nape**: a short strand that dives into the neck of a shirt or a collar ends there (`ownwear.cpp`).

Blind, ten heads, two viewers, new : old : same: crown 18 : 2 : 0, length and shape against the photograph 5 : 0 : 15, faults 20 : 0 : 0; all four control pairs called the same (one of twelve answers strayed). The loose bits were mended after that and seen by the maker only. All 163 heads made anew within the limits.

**Tried on the ends and lost**, so not taken: strips broad to the end, without dots (0 : 16; fine points win even where they are dotted); each strip of a lock with a length of its own and strands no finer than a drawn pixel (5 : 9, coverage 1 : 12). What dots there are come from drawing at 0.7 of the size and gathering the rest over several frames: at full size they are nearly gone.

## From afar, and in the light copy (30 December)

How much of the breast hair covers (1.32 to 1.45 m high, 38 cm wide, eight people, mean): near by .43, middle .38, far .22; on the back .54, .59, .55. The light copy has the same at each distance (.42 and .21). So far off half of the hair on the breast was missing, for everybody. Now its locks are 1.4 times as broad there: .33. With 1.75 it was .42, but thin front locks grew into a curtain (both viewers against it). Long hair also ended in one straight cut from eight metres on; now each lock stops at a height of its own and narrower. No triangle more.

Blind, eight people at 8.2 m beside themselves near by, new : old : same: more like the near one 14 : 1 : 1, more like real hair 15 : 1 : 0, fewer faults 12 : 1 : 3; control pairs called the same.

The light copy had lost the round waves of the middle version (how far the strands swing was not in it) and turned grey hair pink and green in places (red, green and blue rounded each by itself to 32 steps). The swing now stands in the upper half of the byte of the openness, which older readers leave out; red and blue are rounded by what they differ from green. Copies from before can still be read, and old readers can read the new ones. A light copy has to be made anew to gain by it.

## How much it waves is read off the photograph (30 December)

Two viewers called our long hair too wavy against the photographs. It had its waves of a class: "wavy" gave 4.5 to 8.5 mm to either side at 58 to 84 mm, begun 3 cm from the skin, to nearly straight hair too. Now the maker follows the strands of the photograph down from the height of the eyes (`swingOf` in `grow.cpp`) and takes from their slant its mean and its bend; what is left is the swing. Three side by side taken together tell waves from loose hairs: **every straight head has 6.4 degrees or less, every wavy one 8.3 or more**.

| | together, degrees | turns in 10 cm | the class said | before: mm to a side / length | now |
|---|---|---|---|---|---|
| HairStylexSex 10, big waves | 8.3 | 1.3 | .12 | 1.3 to 2.4 / 71 | 4.7 / 97 |
| Hair Color 47, big waves | 8.6 | 1.4 | .23 | 1.6 to 3.0 / 71 | 5.0 / 103 |
| Sx 17, big waves | 13.8 | 1.3 | .44 | 2.7 to 5.2 / 71 | 7.0 / 96 |
| Sx 13, crimped | 10.2 | 2.0 | .58 | 3.5 to 6.5 / 71 | 3.7 / 56 |
| Sx 39 | 15.1 | 2.8 | 1.03 | 4.5 to 8.5 / 71 | 4.2 / 50 |
| Sx 33, a loose bend | 11.7 | 2.3 | .72 | 4.2 to 8.0 / 71 | 4.5 / 68 |
| Sx 30, nearly straight | 6.3 | 2.6 | .49 | 2.9 to 5.5 / 71 | 0.7 / 50 |
| HairStylexSex 12, blown about | 6.2 | 2.6 | .80 | 4.4 to 8.4 / 71 | 0.8 / 50 |

(Turns of nearly straight hair are its noise. The length laid is 1.25 of the one read, for the strands that can be followed are short.) The engine takes the length from the file (it had one of its own), and waves begin by the eyes: over the crown the hair of all eight lies smooth. Only a mane that stands off the head (a quarter of its locks 12.6 to 13.2 cm and more from the middle of the head) has them from the root.

Blind, nine people, two viewers, new : old : same: less like ropes 13 : 4 : 1, more like the photograph 13 : 4 : 1, faults 11 : 5 : 2; control pairs called the same. Four of the "old" are the mane, which had been smoothed too; mended after that and seen by the maker only. Larger waves for everybody (without the measuring) had lost in likeness, 6 : 8.

Tried and without effect: the strips of a lock spread three times as wide. Named worst now: light and dark from strand to strand with hard edges; the kink at the shoulder with a bare gap at the neck; stubs at the crown.

**The kink at the shoulder: two tries, neither taken.** Clothes push a lock out, and what hangs above follows less with every centimetre (`lay` in `ownwear.cpp`, .55 of the way). Letting it reach far up behind made a hump at the back of the head (blind 5 : 6, more like hair 4 : 6). Letting it reach to the nape only gave an even slope from the head to the back: 5 : 5, 4 : 4, faults 2 : 0; one viewer likes the slope, the other the curve of the nape. The shelf itself both still see, and the bare neck between what hangs ahead and what hangs behind. At the sides a longer reach parts the two still more. What would help is hair that lies on top of the shoulder between them; that needs strands of its own there, not another curve.

## What holds the marks down (30 December, night)

Every pair was won and the marks for how real hair looks stayed at 4 to 4.5 of 10. So each source of light and dark was taken away by itself, on the same heads (local contrast, logarithm, 1 to 7 pixels; mane, red hair):

| taken away | contrast |
|---|---|
| nothing | .283, .229 |
| the tone of each strip and its neighbours' colours | .277, .236 |
| the shade in the depth of strips | .273, .238 |
| the slope of each strip | .283, .230 |
| all colour (light alone) | .191, .187 |
| **the black of the closed body under the locks** | **.221, .147** |

- **The body under the locks** was darkened twice (.70 of the colour, .30 open) and stood between long locks as black stripes. Now .82 and .50 under long hair. As light as the locks (.92, .70) depth was missed on short and red hair.
- **A line across the gleam.** The second light of the sheen came from "up, across the strand", which turns from outside to inside where a strand stands upright: at the widest place of the head all gleam was cut off along a level line, in all weathers. With half of the slope in it, it is gone (`skinlight.glsl`).
- Both together, the lighter body: more real 6 : 2 : 8, like the photograph 2 : 4 : 10, faults 6 : 0 : 10; marks 4.34 before, 4.53 after. The body half as light, as it is now, was not judged again.

**After that light and colour are not what is left.** Soft sides for the strips, tips in the place of cuts, each lock as light as the mean of its height, and all of it at once: one sees no difference. What viewers call ribbons is the breadth of a strip, 5 to 8 mm, and that is the budget. The same heads with the corners of High (up to 60,000 for 30,000), at the same size, blind, six people, High : Standard : same: more real 12 : 0 : 0, more like the photograph 12 : 0 : 0, faults 11 : 0 : 1; **marks 3.92 on Standard, 4.75 on High** (the rest of the picture differs between the two as well; the viewers were told to leave light and background out). No other step of these days moved the marks so far. On High the same three faults stay: hard edges of strips, the bend at the shoulder with bare neck, crown and hairline.

**Long hair in the collar of a T-shirt.** Whether hair is tucked in is voted by the corners at the nape that stand off the cloth. Sixteen long-haired heads on three bodies: over a T-shirt at most .36 of them (.49 of the few there are farther off), over a hood all. The line stood at a quarter, and seven of the sixteen were tucked into the T-shirt of the second body, from near by. It stands at two thirds now. My tests had only ever worn the first body: `summer1`, `summer2` belong among them.

## HANDOVER (30 December, 04:40 UTC): the nearest head gets more strands on ordinary computers

Asked for by the lead, **built, natively tried, not finished**. `headsStep` in `ownhead.cpp`: on Standard, while at most two own heads are near, the nearest is made with 36,000 corners of strands for 27,500 (`head::FIRST` in `headmath.h`), out of the file as it is stored; a third one near takes it back. A change waits 1.5 s, stays with its head until another is clearly nearer, and the old version goes over into the new one in .4 s.

- Blind, six people, two viewers, 40,000 against 27,500: more real 11 : 1 : 0, like the photograph 8 : 1 : 3, faults 10 : 1 : 1, marks 3.88 to 4.46. (54,500 against 40,000: 8 : 0 : 4, marks 3.92 to 4.25.) The 36,000 that stand there now were not judged.
- Time on the software card, CPU, 40,000, three rounds: 1.5 m from behind + 2.7 % (single rounds .9 to 4.6), 3 m - .4 %. The condition was 2 %, therefore 36,000; not measured again.
- Memory of that head's near version 2.80 MB, others 2.41 to 2.49. File and light copy unchanged, telephones untouched.
- Tried with 1, 2, 3 and 4 heads side by side: one fine, one fine, none, none.

**Not done**: the going over in .4 s was never seen (pictures for tests change at once); no run in a browser or on a graphics card, of this or of anything since 4df4f3a90; time with 36,000; the body under long hair at .82 and .50 was not judged blind.

**Next, in this order**: hard edges of strips, the shoulder (strands of its own between front and back), crown and hairline, all named by both viewers even with the most strands; a blunt strand under the ear and one too light strand on the mane (Sx 15), which come with more strands; beards, stubble first; white specks on the joining session's s07; one last try on dotted ends (thinner than a drawn pixel: wider and fainter by as much); the edge at the forehead; a tail over the shoulder (HairStylexSex 51 has it open).

**For tests**: all three bodies (`summer`, `summer1`, `summer2`), a hat and a headscarf at 5 to 6 m, marks from 0 to 10 for each row and not only which is better: pairs were won all night while the marks stood still.
