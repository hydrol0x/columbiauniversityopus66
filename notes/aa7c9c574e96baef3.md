# PAUSED: overall light and the camera's response (agent aa7c9c574e96baef3)
Work tree /home/user/columbiauniversityopus66/.claude/worktrees/agent-aa7c9c574e96baef3, branch worktree-agent-aa7c9c574e96baef3. S=/tmp/claude-0/s/948675706019/scratchpad.
**Last commit good to merge as it stands: f8574aa** (main of about 20:00 UTC plus a measuring hook: MEASURE=2 writes .lin; no visual change; built and rendered, walk test not run). The commit after it ("PAUSED: ...") is NOT to be merged yet: walls and ground are better, the sky is worse.

## Not mine (main has these; I changed nothing in them)
gtao.frag, aoblur.frag, the top of main() in light.frag (N, ao, giE), bake.cpp and gi.glsl. Everything else in the light pass, post.frag, exposure and the preset table is mine.

## Found (72 tour frames, film warped onto our render where edges line up; 169k blocks)
- THE MILKY VEIL WAS BLOOM: the levels add up to 4 x .05 = 20 % of a widely blurred picture, laid over everything, and its width shrank with resolution. It lifts the median pixel by about 11 codes, and far things within 12 px of the skyline were 15.6 codes too light. Haze (.00015) is right: the free fit gives 0.9 to 1.2 times it.
- Film's tone curve is the same at all hours and distances (EV from mid grey : code) -5:9 -4:14 -3:27 -2:48 -1:74 0:105 1:138 2:170, then clips near +3.5.
- Exposure: our log-mean metering with full adaptation is right (needed gain follows it with slope -0.96, sd 0.35 EV).
- Vignette is stronger in the film (.45, was .22). Evening light is bluer: blue/green about 1.35 against 1.2 by day.
- Lamp light falling on surfaces: the free fit wanted it near 0, so it is too strong or misplaced (unchecked).
- AO, for main: an extra exponent of about .46 on (baked x screen) occlusion fits best; mid values (.65 to .9) should be darker, the deepest (below .5) should not.
- Materials against the film (multiply albedo by, R G B, rough): BRICK_HALL .86 .80 .87, BRICK_RED .87 .88 .83, HEDGE .80 .77 .65, SASH .9, CARPAINT .9, LIMESTONE 1.06 1.15 1.19, CONCRETE 1.23, LAWN 1.31 1.26 1.06, COPPER 1.06 1.22 1.21, GRANITE 1.12. Measured with the old curve and before the newest materials: measure again before handing on.

## Done in the PAUSED commit (built, rendered, measured)
post.frag rewritten (curve y=x^a, y(1+k y^3)/(y+b) in AgX's gamut; a 1.02, b 1.45, k 3.5e-4, saturation .82, vignette .45, sharpening .12 as before); up.frag weights per level; render.cpp: struct Lens, lensOf (white balance goes from overcast to evening over dusk 0 to .35), glareWeights (shares .030 .008 .010 at .004 .016 .06 of the picture's height: guessed, lamps not fitted); presets: overcast expo -.52 grade .96 1 1.16, evening expo -.64 grade .945 1 1.24. Env LENS=a,b,k,sat,vig,sharp and GLARE=x,y,z try numbers without a build. NOFOG, NOLAMP are test hooks: remove before merging.
Fitted on 3/4 of the frames, held-out quarter: distributions 1.48 -> 1.07, sky 3.01 -> 1.98 (start = first guess of the new curve, not old main).
| | film | old main | now |
|---|---|---|---|
| class colour, mean dE | | 6.03 | 4.96 |
| block dE median | | 8.61 | 8.06 |
| near the skyline (2-12 px, over 25 m), ours - film | | +15.6 | -1.1 |
| luma p1 p5 p50 p97 | 15 37 94 161 | 22 39 101 167 | 19 35 96 164 |
| where film is under 25 | 16 | 36 | 29 |
| chroma median | 18.8 | 14.0 | 15.8 |
| fine detail (sd under 1.5 px) | 9.05 | 11.9 | 13.6 (too sharp) |
| sky 0-1020 | 248 253 251 | 225 239 251 | 239 255 255 |
| sky 1020-1420 | 206 241 250 | 175 220 241 | 172 246 254 (too cyan) |
| sky 1420-2010 | 215 225 248 | 190 219 241 | 188 241 254 (too cyan) |

## Next steps, in order
1. Sky: run skyfit.py d2 (written, never run), then put its gains, contrast and saturation into lateSky / loadSky in src/sky.cpp (change s.light by the inverse so the light shed stays the same) and refit K. Look at 124, 818, 1138, 1230, 1322, 1716, 1852.
2. Sharpening down (try .04 to .06), check fine detail at 1080p.
3. Lamps: glare from film profiles round M_GLOBE; globe emission 2500*LAMPS in gbuffer.frag; white core, small halo. Lamp light on ground.
4. Lit interiors far too bright (tour 1100 Law School LITROOM: lit = 6 + 10 h^2, times 1 + LAMPS*1100, in facade.glsl). The glass helper's branch worktree-agent-ab7e04f6c18c6f8d2 rewrites facade.glsl: wait for its merge or settle with it.
5. Which lamps burn when: Low's door and porch lamps are on at 190 and 216 s, the film has them off. Light.from in world.h, evening LAMPS .014, day .013.
6. golden, clear, summer, dusk under the new curve: NOT LOOKED AT AT ALL. Two views each; expo may need a change.
7. Merge main, measure again, 12 pairs at 1080p from morning to night, walk test, README section "The camera" and tools/light_fit.py (post.frag and render.cpp already name both; neither exists yet).

## Tools ($S/light, copies in $S/paused/aa7c9c574e96baef3_scripts)
go.sh NAME ["base+LENS=..."] ["sec,sec"] dumps 72 frames (2 min) into $S/lightdata/NAME, run it from the work tree; metric.py NAME [-v] prints the table above; pfit.py NAME refits the numbers; sheet.py dold,NAME 124,360,.. gives film | old | new as s1.jpg. metric.py needs $S/lightdata/dold (old main; its tree is $S/lightwt, build there again) and al2 (made by itself). Dumps may be cleared: all can be made again. fit4.py, chroma.py, expo.py need the older, fuller dump format (alb, ao, nrm) that dump.py no longer writes.
## Pitfalls
Fitting block by block flattens the curve and saturation (misalignment noise): fit distributions, as pfit.py does. The rented machine's disk filled at 20:14 and cut its state file; it recovered. Never dump into $S/light itself, everything there is sent each time. Git only from the own work tree; read other branches by name.
