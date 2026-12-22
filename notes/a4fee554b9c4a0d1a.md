# Schapiro Center (CEPSR, BIN 1084476): paused Tue 22 Dec 2026, about 20:35 UTC
Work tree /home/user/columbiauniversityopus66/.claude/worktrees/agent-a4fee554b9c4a0d1a, branch worktree-agent-a4fee554b9c4a0d1a. Task: rebuild what is poor, FILM4K.md way of working, branch only, never push.

## Commits
- e521e1d "PAUSED": my rewrite of src/b_cepsr.cpp. It COMPILES AND LINKS, but nobody has seen a picture of it. DO NOT MERGE.
- 5371d1c: last state that can be merged as it stands. It is the previous helper's version (branch worktree-agent-a2c805cd46950d94d) plus origin/main of about 19:50 UTC; it builds and I looked at 3 pairs (S/cepsr/p1). I ran no walk test and no triangle count on it. One conflict was solved by hand in src/render.cpp (line of `ids` shader constants: our longer list plus M_RUBBER).

## Done
- 24 or so film frames solved against the building's known lines (median 1.3 to 3.3 px; kid 553 is the weak one, kid 566 is WRONG: picks were off, do not use).
- Faces laid flat and measured (below).
- Rewrite written: cut joints (Wall::blocks), porch, piers with rough stone, entrance with lobby, shop windows, hollow corners with slots, sills, rough panels under the first windows, wings by world y, door bays with face medallions, grille 5x5, ledge, rolls with joints, warm colours.
## Half done / not started
- No render of the rewrite, no colour calibration, no walk test, no triangle count (limit 250,000 for the hall), no faults.md, no final_*.jpg, no report.
- Unchanged from the previous helper: roof, loggia (only re-cut), glass bridges, street front (doorway still a guess: no film passes it), east base details.

## Next steps in order
1. ninja -C build (through $S/slot), then  $S/slot timeout 230 python3 $S/cepsr/cmp.py $S/cepsr/n1 kid:531 kid:563  (film | ours with my cameras; KEY = film:FILENUMBER = second/2+1; optional ,x,y,w,h crop in 4K pixels). It was just started when the pause came, never finished once: check that the script itself works.
2. Look for holes, wrong facing walls, z-fighting; then kid:545 549 555 557 559 561 565, feb21:301 305 309, tour:272 275, drone1:91, and film.py pair for tour 590 626-650, drone1 180 182, drone2 64 308 332 340 442.
3. Calibrate PALE / SHADE / BRICK / LEDGE by sampling film against render (film stone is warm off-white; the old values were blue and purple).
4. Write $S/cepsr/faults.md (40 to 100 lines), fix the biggest first; roof louvre slots at the foot of the west slope (y 172-180), stacks, loggia, east base, street terrace (air conditioner, slab, conduit box: tour 634).
5. Walk test ./build/morningside --walk tests/walks.txt, $S/tri.py, merge origin/main, 8 views plus the air, final_*.jpg (before = $S/cepsr/p), report through SubagentHandback.

## Files (S = /tmp/claude-0/s/948675706019/scratchpad)
- S/cepsr/gen.py puts src/b_cepsr.cpp together from the old file (git show 5371d1c) and head.txt blocks_new.txt orn.txt front.txt wing.txt main.txt. After the pause edit the .cpp directly; gen.py would overwrite it.
- S/cepsr/ba: cams.json (solved cameras), lens.json, solved.json (named measurements), snap.py KEY (pull a camera onto the lines), pick.py (start from picked points), tri2.py (two(k1,p1,k2,p2) = point seen in two frames), cam.py ortho OUT KEY AXIS VAL A0 A1 Z0 Z1 PPM [flip] (west faces need flip), wires2.py. Flat pictures a1 a2 b1-b3 c1-c4 e1 f1-f3.
- S/masonry/cepsr_notes.txt: the previous helper's notes.

## Measurements (metres, world; frame of the south front: x minus SC=.35, y minus 160.51 inwards)
- Main block x -19.68..20.38, south 160.51; bays 3.573; sills 55.587 + 4.6465k; windows half width .888, height 3.30; upright joints at +-1.06 of each axis, courses only between them; continuous joints at sill-.65 and at the head; corner squares x -18.19..-16.455, 1.56 high. Rough panel under each first window: 1.6 wide, z 54.04-54.70. Sill slab half .82, z -.235; end blocks at +-.965 with a round hole.
- Window: side boards .235 plus .085 inner, transom bar at 1.88-1.98, light to 2.78, white board above, glass set back about .18.
- Base courses J(k)=48.25+.617k. Joints about 2.5-4 cm high in the base, 2-2.5 above.
- Porch: piers .98 x 1.0, front y 160.405, joints 47.37 47.948 48.215 52.083; rough strip .19 wide z 48.33-51.93; rough square .48 at z 52.35-52.83. Beam 53.11-53.85(.90), front 160.26, west end x -15.33, darker than the wall. Soffit inside 53.38. Back wall y 164.2; glazed wall 164.8, x -3.41..4.10, head 52.04; vestibule front 163.50, x -2.13..2.84, fascia 49.59-50.10, posts at x -.62 and 1.34 to 50.25, doors to 49.52. Shop windows thrown forward to y 163.42, x -14.99..-5.65 (mirror in the east), sill 47.98, head 51.07-51.34, posts at centre 0 +-1.9 +-3.7. Vents .58 wide, z 51.98-52.58, at +-2, 2.5, 3, 3.5 bays; east glass dark, west with white blinds.
- Corner: front wall .97 thick, hollow behind, slots z 48.25-51.95. Roll z 47.93-48.25.
- West wing x -25.573, y 164.62..190.53; bay face x -26.59, y 171.28..183.69; brick y 165.28..170.49, z 54.41-72.81, 74.22-78.54; ledge x -27.09, z 53.18-53.80 from y 170.78, joints 175.02 and 172.72, medallion y 174.35 z 53.5. Bay windows y 174.73-175.72, 176.0-177.03, 177.68-178.65, 178.95-179.95; corner windows to 172.37 and from about 182.5; sunk panels to sill+2.75, stamps at sill+2.22.
- West base: door bay y 175.14-177.08 (steel leaf 175.92-177.06), second 177.98-179.98, head 49.07, lintel to 50.72; medallions (a face: brow, nose, lips; .33 square) y 176.13 and 179.03, z 49.915; rough strip y 177.53, z 47.30-50.29; blind infill y 176.48-178.53 in thin courses. Cross window y 166.79-169.16, z 48.25-50.72; grille y 167.04-168.90, z 51.30-53.17, 5 x 5.
- Lettering x -19.58..-18.23, z 48.50-48.62.

## Pitfalls
- film.py takes FILM:SECOND, my scripts FILM:FILENUMBER. film.py cameras near here are off (tour 538 by 9 degrees in pitch, 590 634 640 shifted): do not move the building for them.
- blocks(): a joint is not cut where one side is an opening; `ends` 1/2 marks outside corners; openings with a small reveal need their own floor quad behind the ornament.
- Prototypes vanish beyond dist[nlod-1]. git -C into other work trees is refused. No bare git stash. Never commit assets/bake or poses_mine.json.
