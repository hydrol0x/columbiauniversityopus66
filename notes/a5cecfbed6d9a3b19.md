# BENCHES agent a5cecfbed6d9a3b19 - paused 20:20 UTC 22 Dec (started 19:24, about 55 min of the "about two hours" used)
Worktree /home/user/columbiauniversityopus66/.claude/worktrees/agent-a5cecfbed6d9a3b19, branch worktree-agent-a5cecfbed6d9a3b19. S=/tmp/claude-0/s/948675706019/scratchpad.

## Good to merge as it stands
dea1542 (= a5cbff2 `--where WORD` in src/main.cpp + a merge of origin/main 6167851). It built and `--where bench` and the film crops ran. The walk test was NOT run. It changes no bench.
The PAUSED commit on top only adds tools/blender/benches.py (nothing calls it): harmless, but of no use yet.

## Done and checked
- Bench detections in every film ($S/benches/det/*.json), 323 clusters (clus.json, cl_00..06.jpg), old placements ($S/benches/where0.txt).
- "Before" crops film|ours of 20 views: $S/benches/before/*.jpg, view list $S/benches/views.txt. Remake with: `. $S/env.sh; export POSES=$PWD/poses_mine.json; $S/slot python3 $S/benches/crops.py OUTDIR $(cat $S/benches/views.txt)` (90 s).
- Multi-view position fits of the scroll benches (table below).

## Half done
- tools/blender/benches.py: all kinds drafted, but the ONE run (4 models with STREET_PREVIEW) was killed by my 280 s timeout: no .mdl, no preview, so code and shapes are untested. Machine load was 35; I do not know whether it was waiting for the slot or rendering. Next time first WITHOUT STREET_PREVIEW, one model, into $S/benches/mdl.
- PEW inscriptions are empty strings (4 lines on the south one, ends "... CONDUCT AND RIGHTEOUSNESS": read tour:1514, tour:1502).
- No src file touches the new models. Nothing placed, removed or compared after.

## Kinds and measures (metres)
| kind | film views | measured | ours before |
|---|---|---|---|
| A scroll bench `cu_bench` | most of campus; close: oct23 1548, 1912, kid 1456, tour 400, 1288 | L 2.44 D .705 H .49, legs +-.74, plinth .195x.65, leg .165 | stone_bench 2.2x.72x.458, legs +-.72 t .26; fu_bench, se_bench are the same real type |
| A3 three legs `cu_bench3` | tour 1256, oct23 1484, kid 2104 | L 3.55, legs 0,+-1.27 (length from box fit only) | drawn as 2-leg |
| strap bench `cu_strap_bench` | tour 472, 660, 688 | L 1.83 taken as 6 ft, H .86; fits gave 1.45-2.06, not settled | campus_bench 1.8, has rings in arms and stretchers the real one lacks |
| long strap `cu_strap_long` | tour 844-852 | 2.44 GUESSED (8 ft), about 26 straps | strap_bench (area_chapelcourt_grounds.cpp) |
| Revson slab `cu_slab_bench` | tour 1052, 1164, 1012; oct23 1032 | L about 2.74, D .80, H .475, slab .115 | rv_bench 3.0 |
| exedra 1886 `exedra_bench` | oct23 1436-1444, tour 316-318, kid 1668, feb21 934 | ONE semicircle: outer ends y -4.1/+4.1 at x about 38.2, inner foot radius 3.5, height about 1.2, seat .45 | small shallow arc, at both 36.2 and -37.4 |
| Goetze bench `goetze_bench` | kid 650-658 (NO pose), feb21 382 (pose) | self-calibrated fit: foot radius 2.72, leg step .509 rad (1.38 m), end-leg chord 3.76, back 1.05 high, scaled on seat .45; residuals up to 43 px. feb21:382 ground points of legs 1-2 are about 2 m apart, which disagrees. UNSETTLED | second exedra |
| pew `cu_pew_s/_n` | tour 1502, 1514, kid 2436 | L 4.7 (11 views), D .77-.95, H about 1.18 | se_seat L 4.4 + ends |
| Butler `cu_butler_bench` | tour 1764, kid 2240 | L 2.74 (2.76 / 2.55-2.93), D .72, H .46, THREE legs 1.13 apart | 2.64, two legs |
| St Paul's `cu_stpaul_bench` | tour 860, feb21 880 | 4 blocks in pairs; L 3.55 GUESSED | in b_stpauls.cpp ~l.142 |
| wall seat `cu_wall_seat` | tour 1508, 1520 | L 5.0 (5.06, 4 views), D .60 assumed, H about .53 | check whether it exists |
| World's Fair `wf_bench` | oct23 3056-3064, feb21 1844 | L about 2.5, used 2.44; 3 back slats, 3 hoops | campus_bench on Broadway/parks, rp_bench2 |
| Riverside settee `rp_settee` | oct23 3356, 3364 | proportions only; L 2.74 GUESSED; 2 back + 5 seat boards | rp_bench2/5 |
benches.py still has GO = R 5.2, da .355 for Goetze (my first guess, not the fit).
Wrong lead: tour 1360 at (72.4,-144.7) is a wall-pier cap, not a bench. Curved granite bench of the engineering plaza (tour 680, feb21 700) exists in area_uppercampus.cpp:238, not compared.

## Positions (x, y; yaw: 0 faces south, 90 east, -90 west, 180 north)
Move: (92.6,22.25)>(93.6,23.5); (99.1,-21.5)>(96.6,-20.4); (99.1,-26.5)>(96.5,-26.55); (-41.7,70.9)>(-40.2,72.7); (-53.88,93.45)>(-54.5,94.2); (-10,-136.6)>(-10.2,-137.7); (9,-136.6)>(9.56,-138.9); (-10,-152)>(-9.1,-149.7); (9,-152)>(8.86,-151.6); (-10,-167.6)>(-9.6,-166.5); (9,-167.6)>(8.8,-166.4); (22,-127.2)>(22.2,-127.4); (29,)>(27.6,-127.05); (36,)>(35.1,-127.6); (13.6,50)>(14.4,48.8); (13.6,56)>(14.9,55.2); (-26.6,-119.98)>(-27.7,-120.3); (36.9,)>(36.6,-120.5); (26.2,)>(25.2,-120.4); (-43.3,-139.3)>(-44.6,-140.7); (-64.4,-145.6)>(-63.8,-146.3)
Van Am court: (80.7,-163.0),(81.6,-173.2),(90.26,-163.9),(90.26,-173.8),(82.9,-220.1),(81.0,-208.8),(90.2,-218.8),(90.2,-208.65). John Jay: (60.1,-228.6),(62.3,-228.8),(65.8,-229.1),(69.6,-229.0). Hamilton (67.6,-137.45)
Furnald: x -76.8..-77, y -153.9,-157.9,-162.2,-167.7?,-171.7,-176.1,-180.45; (-96.3,-170.4),(-95.4,-151.26),(-95.5,-155.0)
Three-legged: (-32.4,-60.3),(31.0,-58.3),(about 27,-82.5)
Revson: EIGHT, not 7: x 143.8, y about -59.1,-54.1,-49.0,-44.0,-38.7,-33.8,-29.1,-24.2, yaw 90
Exedra: origin = circle centre, about (38.1,0) yaw 90; remove the one at (-37.4,0), Goetze goes there: legs 1-2 fronts at (-33.8,6.9),(-32.9,5.1), faces west
Pews: (85.9,-198.87) yaw 180; north one (about 86.0,-183.0) yaw 0 (weak). Butler: x about -4.0 and 3.3, y -209.65, yaw 180. Wall seat (97.17,-211.3) yaw -90
Missing, not yet fitted: (-19.5,37.5),(9.8,36.8),(-22.2,45.3),(15.4,45.5),(-53.7,60.9),(-51.5,58.3),(-47.3,58.5),(18.9,-42.8) yaw 0,(47.1,-97.5) yaw -90,(47.0,-110.4),(-48.0,-98.5),(12.5,-127.5),(-14.6,-128.0),(76.9,-144.4),(95.2,-144.5),(89.3,-200.8),(-45.7,-144.8), group near (91..94,-17..-32), row by tour 440-464 near (-50,75); metal (-54.2,80.8),(35.2,142.8),(42.2,146.2),(36.0,158.1),(42.4,159.9),(83..90,31..35),(85..88,46..48.6),(156,-49.3)
Not seen in any solved view: (-14.2,50),(-14.2,56),(-72,58.2),(-88.2,22)

## Where ours are placed
tools/campus_layout.py 440, 472-476 (re-cook: `$S/slot python3 tools/cook_world.py $S/raw assets/world`); src/props.cpp 48, 63; area_southwest 64-91; b_furnald 68, 282; area_southeast 24 (se_bench, se_seat), 80, 83, 117, 120, 158; area_chapelcourt_grounds 31-34, 89-101; area_uppercampus 97, 238, 272; b_havemeyer 189; area_revson 118, 139; area_riverside 124-182; area_broadway 135; b_butler 157; b_stpauls ~142; gate 123.

## Next steps
1. Export cu_bench alone without preview, fix errors, then the rest; preview each. 2. Settle Goetze, strap and settee sizes. 3. Fit the missing positions (place.py fit). 4. src/area_benches.cpp with all placements, take the old ones out. 5. Build, `crops.py` into $S/benches/after, tune tints and shapes. 6. Walk test, commit, merge origin/main. 7. final_*.jpg (film | before | after), then the report of ASPECT.md by SubagentHandback.

## Tools in $S/benches
crops.py, cut.py (raw film cut-outs), see.py (best solved views of a place with the box drawn), place.py (fit), p3.py (length free), px.py (pixel to ground/plane/triangulate), goetze.py, mont.py.

## Pitfalls
- Never commit poses_mine.json or assets/bake (both only on disk in the worktree; needed for renders).
- Fits with free length are weak below about 5 views; lidar ground is wrong on Revson and before Butler (heights forced in place.py gz()).
- JURA/LIMESTONE: flag 1 alone darkens tops of LIMESTONE, so the draft uses JURA. Model tint from placement needs ex[1]=255, which mexport does not write.
- Renderer already rounds hard edges by about 9 mm. Tables and picnic sets belong to the tables agent.
- rtdetr.onnx and det/part_* in $S/benches are mine and may be deleted at the end.
PAUSED commit: ba2f0f30dc18ade15d057e3ffafe1c14d0a84c4e
