# Paused: BRICK WALLS texture helper (agent a02f4b2ac68d92adf, folder $S/texbrick)   S=/tmp/claude-0/s/948675706019/scratchpad
Branch worktree-agent-a02f4b2ac68d92adf, work tree .claude/worktrees/agent-a02f4b2ac68d92adf (shared object store, nothing pushed).
Last commit GOOD TO MERGE: a5b05d8 (main of ~19:00 UTC merged in; it builds and renders. The walk test passed before that merge and was NOT rerun after it).
Paused commit 8565453: builds and renders, but do not merge yet: brick too bright, red low walls and painted Buell brick got worse (below).

## Task (from the coordinator)
BRIEF.md, TEXBRIEF.md, NEWS.md, FILM4K.md, MASONRY.md. Materials M_BRICK_HALL, RED, BUFF, MIXED, CHAPEL, STACKBRICK, CITYWALL; in gbuffer.frag and facade.glsl the brick parts are mine; gtao.frag, aoblur.frag and the first lines of light.frag are main's. Two late orders are still open:
1. `film.py flat` on every brick building, correct what is off, then finish and report.
2. The owner's question "could displacement be tuned so that bricks look less flat": strip $S/edge/brick_depth.jpg (captions; now | depth x1.6 | x2.5 | now + brick by brick tilt and setback | joints shaded by the open sky | best) for (a) the porch crop, tour 900 around pixel 3000 1450, 840 wide (film: $S/edge/a_user.jpg) and (b) a close raking view of a hall in flat light; put the winner in; answer in two sentences how much of the flatness was displacement and how much missing wall relief.
The final report goes out through SubagentHandback (contents: TEXBRIEF.md line 22, plus the points above).

## Done and checked (in a5b05d8)
Sheets recooked at measured sizes (hall course 63.2 mm, pair 295; chapel 65.6 and 306; Flemish), new layer 27 brick_chapel, seamLod (no dashes in joints), brickWear, plaza planters STACKBRICK, city brick toned. Patch sheets before_*.jpg, before2_*.jpg, after_*.jpg; close-ups b0/ (before), a2/ (now a mix: re-rendered with half-done states).
On the 360p film the fine contrast did NOT improve by like.py (halls 2 to 4 cm: 2.81 before, 3.13 after); say so in the report.

## Half done (in 8565453)
- Relief: joints 4.3 mm (hall) and about 5.5 mm (chapel) deep in the sheet instead of 2.2 to 2.6; relief(), brickId(), brickSet(), jointSky() in facade.glsl; constants BK_DEPTH, BK_BACK .30, BK_TILT .035 (about +-1 degree), BK_SKY 1. Baked shade in joints removed in cook_walls.py because jointSky does it.
- The six variants WERE rendered with the OLD sheets: $S/texbrick/dv/{porch,rake,face,far,sun}_{now,d16,d25,units,sky,best}.png, made by dv.py. The captioned strip in $S/edge is NOT made; "best" must be rendered again with the final sheets. far_* and sun_* were rendered but not looked at.
- Seen so far, by eye: the variants differ little from one another; against the film, colour, joint strength and the missing planes, bands and reveals weigh more. No swimming or shimmer check done yet.
- Mortar and brick colours refitted for hall and chapel; joints now look close to the film, but this was not measured again (run bj2.py f2).

## Measured on 4K flats (film | ours at the same place)
- Joint excess (mean over brick core, less 1; hardly depends on blur), rgb, before 8565453: halls film .24 .62 .40, ours .46 .95 .73; chapel film .37 .65 .55, ours .36 .74 .66. The peak ratios I used earlier were inflated by the phone's sharpening.
- Chapel brick core redder than ours by 1.25 (r/g) and 1.13 (b/g) in the porch; stone beside it agrees within about 3 to 6 %.
- BRICK AGAINST THE STONE BESIDE IT, with 8565453: film/ours median .50 .48 .55 (9 windows: 746 748 794 814 862 892 894 900 974; range .4 to 1.4), so hall brick looks about twice too bright close up. Yet mc.py over whole 360p frames gave 1.00 earlier. NOT resolved: the run meant to settle it (mc.py per frame, with near and far frames) was stopped by the pause. Settle that before changing albedo.
- Courses: Avery 60 to 61.5 mm, Fayerweather 61.5 to 64.5, Philosophy 60 to 61.5, Schermerhorn 62 to 70, dorms 66 to 67.5. Kent at 1248 reads 95 mm: there our pier is also too narrow (about half the film's), so that is scale or geometry, not brick.

## Faults seen, not fixed
- Charcoal: headers only, about 20 to 25 % of them in the chapel, few at Avery; stretchers one even crimson; no orange bricks.
- 548 (Uris low wall) and 648 (Schapiro/Mudd low wall), M_BRICK_RED: film joints light and strong, ours far too dark and red: raise the red mortar again (I lowered it to .46 .23 .152).
- 916 Buell, painted brick (ex[3]=4): film orange-red with joints almost the same colour and light lower edges; ours crimson with dark joints: less depth there, warmer tint.
- 502 (x -54.8 y 121, by Havemeyer): film purple-red Flemish with blue-green glazed headers in a grid, about .57 m across and every 4th course; ours is buff brick with blue mortar.
- Lerner is Flemish crimson pressed brick with crisp joints; ours is running bond.
- Outside my area: small black blocks in the toothed recess of Avery (760), M_DECKBRICK too dark (x1.55 to 1.78), wrong block at s600 to 616, plain porch walls of the chapel (bands, splayed arch, reveals: masonry helpers).

## Next steps in order
1. `. $S/env.sh; export REPO=$PWD POSES=$PWD/poses_mine.json SLOT=$S/slot`; merge origin/main; ninja; reshoot near and far frames (iter.sh; second 304 has no pose and aborts the whole run), then mc.py with M_BRICK_HALL to settle the brightness; fit MEAN[0], MEAN[27] or kMat.
2. Fix red mortar, Buell, charcoal shares, 502, Lerner's bond; cook, copy tx/NN* to assets/textures; render flats again (fl.py) and measure (bj2.py f2).
3. dv.py again, make $S/edge/brick_depth.jpg, look at far_* and sun_*, check shimmer at 20 m and stretching at window edges.
4. Walk test (./build/morningside --walk tests/walks.txt through $SLOT), full reshoot, final_*.jpg, commit, report.

## Tools in $S/texbrick
fl.py OUTDIR M MM s,U,V ... (film | ours square on, png); bj.py, bj2.py (joint and brick statistics; windows in W; bj2.py takes the folder under f4/); dv.py (variants: rewrites the BK_ line of facade.glsl and puts it back); ids.py; pick2.py (best brick views per building: f4/best.json, f4/pick2.log); f4/f2 = flats with 8565453, f4/fl = before; f4/h1.jpg h2.jpg h3.jpg = overview; iter.sh, mc.py, like.py, cmpst.py, jw.py. Big folders are in $S/texbrick_more.
Best views (second,U,V): Avery 756,2628,1860 760,2830,1100; Philosophy 974,3564,1596 974,3636,1188; Kent 1248,300,1000 1244,1164,1260; Fayerweather 850,3084,1452 862,252,948; Schermerhorn 748,228,900 746,828,660 814,1300,1900; chapel 892,372,1860 894,396,1596 898,3660,1548 900,500,1850; Uris 548,3492,1524; Mudd 648,2532,1476; Hamilton 1336,1116,252; Hartley 1374,1548,564; Buell 916,3492,1452; Havemeyer 502,564,1428.

## Pitfalls
- $SLOT sends work to the rented machine only if the command line, or a script named as its own argument, contains one of its keywords (ninja, video_match, morningside, reshoot ...). Otherwise it renders here, very slowly: call `$SLOT python3 script.py`, not `bash -c`, unless ninja is in the line.
- New output folders must be made by the script itself (empty folders are not copied). Keep $S/texbrick small.
- The tour's 4K frames end at second 2012; the index lists later seconds that have no picture.
- cook_walls.py: the sheet mean is fixed by MEAN, so brighter mortar means darker brick; watch the printed "brick [...]".
- Never commit poses_mine.json or assets/bake (both ignored).
