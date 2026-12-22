# PAUSED: Avery, Fayerweather, Schermerhorn (with Extension) — agent a0bfdba890d5ebb32
Worktree /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0bfdba890d5ebb32, branch worktree-agent-a0bfdba890d5ebb32, HEAD 52f483e ("PAUSED: ..."). Not pushed.

## Good to merge as it stands
928eb52: my Blender sources + origin/main 1814cd0 + the masonry kit branch (worktree-agent-aa82c58ea578d56d0). Full build passed (64/64); NOT rendered or walk-tested; no visible change to the halls yet.
HEAD builds and rendered 5 views without a crash, but is NOT ready: faults below, walk test never run.

## Done (in HEAD), seen only in the first renders r1, not yet compared crop by crop
- src/court_kit.h (new, namespace ck): stretch, hung (stem0..9 blind states), airUnit, airInHead, skylight.
- Fayerweather: door bay rewritten to measured sizes, own sashes fw_dh*, air conditioners, double-stepped attic panels, plain attic pilasters, STP/STB base, colours.
- Schermerhorn: sashes sch_dh* teal, blinds per window (table SEEN), sch_console, sch_cap, entablature with lead top, moulded pedestals, tablet, colours, less glow.
- Avery: larger arches in three orders (R0 1.955, RS 1.62 between the narrow end windows), rusticated upper piers, av_spandrel, gutter wall av_gut + av_lion + av_horn, portico cornice with dentils, medallions, lunettes, av_ironwin, roofParts() (east slope), glass lantern.
- area_chapelcourt_grounds.cpp: only the body of skylight() now calls ck::skylight.

## Half done / faults seen in r1
1. Blender re-export never ran (job was still queued, stopped): fw_horns (fruit floats), sch_cap (leaves too thin, reads black), av_ironwin. Sources in tools/blender are already newer. Run:
   FW="fw_horns" SC="sch_cap" AV="av_ironwin" $S/slot bash $S/avcourt/bl.sh blender ; look at previews (sheet.py), then cp $S/avcourt/mdl/*.mdl assets/models/
2. Black rectangle behind the garland on the south door bay of Fayerweather (drone2:448, about pixel 3440,200 of 3840).
3. White blinds far too bright in all three halls (tint {222,226,214} in ck::hung; try about {170,174,166}).
4. Schermerhorn: clock dial still glows and capitals nearly black (drone1:234, 230). b_schermerhorn.py dial uses GLOBE; plan is PAINT grey-green, yellow centre.
5. Avery spandrels blotchy brown/white (tour:360); the film has cream iron with peeling paint. Film also shows a plain stone pilaster beside the corner pier and a floodlight on the second cornice (drone1:234, crop 0,0,620,1100).
6. Avery roof skylights read as dark blue solar panels (drone2:476); check against the film.
7. "AVERY" on the frieze is faint (tour:360).

## Next steps, in order
1. git fetch origin main, merge, re-run cmake (ids conflict: python3 $S/ids.py before git add); look for "error" in program output.
2. Fix the seven points; write $S/avcourt/faults.md (NOT written yet; about 14 Fayerweather, 13 Avery, 13 Schermerhorn items were found earlier).
3. Compare all r0 views before/after, plus Extension and avenue side (tour 716, 1088, 1146-1154) and from the air. Then more masonry relief with mas:: where flat.
4. At least 8 views, walk test: $S/slot ./build/morningside --walk tests/walks.txt. Triangles below about 250,000 per hall (not measured).
5. final_*.jpg (film | before | after), delete own test pictures, report as in FILM4K.md.

## Tools in $S/avcourt (source $S/env.sh first, run from the worktree)
b.sh ($S/slot bash $S/avcourt/b.sh ninja); shots.py OUTDIR VIEW... ; cr.py OUT.jpg r1 VIEW U V W H (DIR is relative to avcourt: "r1", NOT a full path; "r0,r1" for before and after); dc.py, col.py, ov.py, inv.py, roof.py, sheet.py.
over.json = private cameras (copy: $S/paused/a0bfdba890d5ebb32_over.json; drone2:446 = [90.99,57.692,50.793,-38.643,-3.122,39.3,1.479]). r0 = BEFORE renders (28 views), keep them for the final pictures. r1 = first after: drone2 448 476, drone1 230 234, tour 360.

## Measurements
Fayerweather north door, metres from ZF (out from wall XC): hood lip 5.06 out .72; soffit 4.67; slope top 5.45 out .17; carved strip 4.55-4.65; name 4.08-4.30 +-1.34; architrave +-1.47 top 3.90; lights 2.75-3.33 and 1.66-2.33; leaves to 1.40, half width .85; tablet 5.46-6.31, shelf 6.45; oval foot 7.01; console 1.65 tall.
Avery roof, east slope: d from eave = 73.52-x, z = 67.38+.51d; skylights d 6.4-9.1 y 26.2-30.7 and d>=6.6 y 33.8-37; hoods (68.9,28.6) (69.75,33.2); vent (70.4,35.7); brick chimney 66.7-69.4 by 38.9-41.9; STILL MISSING: white AC box at the eave (73.0,37.4).
Lantern: Avery hw 2.65 dep 4.0 zk 47.47 zt 50.48 ht 1.30 zg 46.75; Fayerweather wall x 99.7, y 37.7-42.9, xf 97.0, zk 47.3, zt 50.1.
Colours: old stone was too dark by about x1.165 (sRGB), roof copper x(1.255,1.146,1.142).

## Pitfalls
- .mdl files are exported with ex[1]=0, so placement tint is ignored: colours are baked in Blender (b_avery sets 255 for av_column, av_key, txt_avery).
- Leave Room::light in b_avery.cpp, BK brick tints, railings, benches and tables to their own helpers; leave railFence calls alone; never edit src/masonry.h.
- Blender runs in the slow local queue (15-20 min): batch it. Local disk was at 98 % (2.1 GB free); one build failed with "No space left".
- Tour film (Dec 2021) wins on conflicts.

## To report outside my area
Wooden bench by the north Fayerweather door (drone2:450) and lattice gates at Avery's door missing; lamp globes and plants on green posts; tree before the south Fayerweather door too dense and low (tour:852); court paving too pink.
