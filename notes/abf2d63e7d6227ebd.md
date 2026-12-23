# PAUSED: Low Plaza walls and stairs, Dodge Hall (BIN 1084457), Kent Hall (BIN 1082159)
Agent abf2d63e7d6227ebd. Branch worktree-agent-abf2d63e7d6227ebd, work tree /home/user/columbiauniversityopus66/.claude/worktrees/agent-abf2d63e7d6227ebd. Head 3178129 (empty PAUSED commit on b941ede = merge of origin/main; tree clean).

## Good to merge as it stands: none
- c373d7e (plaza batch 1) and 2f7c27a (plaza 1b + Dodge batch 1) build, and their frames were rendered and looked at, BUT tools/campus_layout.py was changed and assets/world was NEVER re-cooked: until then double stone benches and bins, old fountain points. No walk test was run on any of them.
- b941ede (after merging main) builds and links; NOT rendered, NOT tested.
- To make it mergeable: re-cook, build, look at tour 190 192 196 200 202 206 1252 48, walk test, commit assets/world.

## Done and looked at against the film
Plaza: coursed granite walls with open joints every 3.03 m (src/plazaworks.h plazaWall), coping, 4 gate piers with urns, two side stairs with green railings and pedestals, globe lamps (Dodge pair lit, Kent pair off), 2 fountains, 2 flagpoles with gilt eagle, chains and posts, brass handrails, three-bin row, yew, bike posts, 4 m stone benches (src/area_lowplaza.cpp). World points "fountain", "flagpole" skipped in props.cpp; stairs "own" not drawn in world.cpp.
Dodge (src/b_dodge.cpp, seen only in tour:192 before the merge): corner piers in .645 m courses, arch windows with joints and sunk coffers, four separate panes with chosen blinds, brick housing with stone coping, dome lamp and canopy, belt course paler.
Dodge, written and compiled but NEVER looked at (frames b3/tour_48, 88, 196 exist, not opened): grilles on basement and areaway windows, smooth GM granite base, iron gate, amber flood, alarm box and siamese connection in the terrace south wall.

## Half done / known wrong
- Dodge arches (tour:192): coffers far too dark, set floor tint {92,78,70} to about {120,106,98}, 5 to 6 panels with pale carved ribs and rosettes between, small capital on top of the mullion; painted frames too white, WD {226,220,206} to about {200,190,176}; outer edge shows a double line, film has one plain edge.
- String course at ZSTR: film has a recessed frieze, dark with soot, with pale washed streaks about .1 m wide under each joint of the cornice (tour:192 pixels (583,272) (607,292) (675,312) (738,328) (797,343); spacing not yet computed), pale mouldings above and below. Ours: one dark brown band.
- 3rd floor window shelves: pale with a dark underside in film, ours dark all over (flatWindow, o.shelf tints STD/STX).
- Stone of Dodge too dark/grey against film: gain about 1.2 to 1.5 R, 1.0 to 1.2 G, 1.1 to 1.2 B (tour:192, frame edge; check at tour:196 first).
- Panes looked blue: main has since got a paler sky in panes (ddfde4c, 4aabd10); look again before changing blinds.
- Plaza tuning: WT to about {250,234,232}; soot on mouldings at z 45.81 (.72) and 46.46 (.8) and under the coping; flagpole bronze paler, about {200,225,208}; gate pier fillet and plinth top up .1 m (film 43.6-43.7 and 43.02-43.1).
- Posters, thin white conduit at z 42.0, water table at z 42.1, two cameras near z 44, Dodge bins by the pier at (-51.0/-50.25/-49.5,-89.75): not checked/not built.

## Not started
- Kent (src/b_kent.cpp): entrance, lettering, lanterns, areaway, dormers, copper, avenue side, corner stone text "CORNER-STONE LAID OCTOBER FOURTH MDCCCCIX" (tour:1250), spiked fence with fan end beside the stair pedestal (1262, 304).
- Kent ramp (east only): landing x 39.5-42, y -85..-87.3 at upper level; north rail y -85.5 from x 41.5 to 48.5-49; return west along y -87.3..-88.6 to x 42.5; rail feet (39.55,-85.0/-85.4) (39.57,-86.25) (39.6,-87.2) (40.56,-87.2) (41.5,-87.2) (42.7,-86.9) (41.5,-85.5) (42.7,-85.5) (48.1,-87.8) (49.1,-88.2); black sign plates, brass discs.
- Roofs of both from /tmp/claude-0/s/948675706019/scratchpad/refvid/drone1, drone2 (poses solved: drone1.poses.json, drone2.poses.json).
- /tmp/claude-0/s/948675706019/scratchpad/plaza/faults.md (40-100 lines) and /tmp/claude-0/s/948675706019/scratchpad/plaza/final_*.jpg.

## Next steps in order
1. git fetch and merge origin/main; $SLOT cmake -S . -B build -G Ninja; $SLOT ninja -C build.
2. $SLOT python3 tools/cook_world.py $S/raw assets/world (waited over 25 min in the local queue without starting; my waiting job was stopped at the pause). Check, commit assets/world with campus_layout.py.
3. Render tour 192 196 48 88 190 200 206 1252 to $O/b3, open 48/88/196 for the unseen Dodge parts, fix the list above, commit.
4. Kent, ramp, roofs. 5. $SLOT ./build/morningside --walk tests/walks.txt. 6. faults.md, final pictures, report by SubagentHandback in the form given in FILM4K.md.

## Tools (all in /tmp/claude-0/s/948675706019/scratchpad/plaza = $O; source /tmp/claude-0/s/948675706019/scratchpad/plaza_env.sh in every call, it sets S SLOT W O)
- shots.py OUTDIR tour:192 ... (about 6 s a frame, rented machine). Before pictures: a0/. Newest: b3/ (192 196 48 88, before the merge).
- cut.py OUT DIR[,DIR2] VIEW U V W H = film | ours; U,V is the CENTRE. fc.py OUT VIEW x0 y0 W H scale [dir] = undistorted crop with rulers, use this to measure. rgb.py VIEW DIR u v w h [u2 v2] = colours and linear gain. tr.py: ray, plane(axis,value,view,u,v), meet. rawc.py = distorted, never measure on it. ed2.py, ed3.py are edit scripts already applied: do not run again.
- Best views: Dodge 192 196 190 194 48 46 88; plaza 200 202 198 206; Kent 1250-1276 1290 286 304 1224 1226; oct23 700-760 1180-1240 1478-1514.
## Measurements
Dodge E face x -55.04. Course joints every .645 m, tops at z 59.56 58.89 58.27 57.62 56.98 ... 49.83. Arch crowns 54.6, spring 52.1. Brick housing x -55.06..-51.9, y -78.9..-76.2, top 50.45 plus coping .36; from single-plane readings, depth in x is a guess (two-view meet was ill conditioned, .15 m gap). Iron gate x -53.42..-51.76, top 44.25.
Poses rough: 204 208 210 280, 1252-1262 about 1 m, 304 about 50 px left. tour:2178 has no film frame. Pole position from 200/206 ill conditioned, use 286+304.
## Outside my area, for the report
College Walk maybe .25-.45 m too high between x -95 and 45 (lidar and tour:192 say so, tour:88 does not: unsettled); liriope strip at the foot of the plaza walls missing; lawns too dark and green; paving too white; hedge lamp at tour:304 about pixel (1200,900) missing.
