# Paused helpers and where to pick them up

Each parent of this commit is one helper's branch. `git fetch origin claude/vigilant-cori-keo2c1`, then `git branch <name> <hash>`. notes/<id>.md says what is done, what is good to merge and what comes next.

| branch | hash | last commit |
|---|---|---|
| gi | 7622b2e10f05 | Whole bricks at the corners, finer edge distances |
| worktree-agent-a01e38b4e31eb91ec | f1b69426361d | PAUSED: Mudd Hall rebuild, first half of the new source, never compiled |
| worktree-agent-a02f4b2ac68d92adf | 8565453f3f54 | PAUSED: brick relief and joints refitted to 4K flats, half done (albedo, red and painted brick still off) |
| worktree-agent-a0587d1262d757e37 | efdf5660d8d2 | PAUSED: merge of origin/main (1814cd0) into the pale stone branch, conflicts settled by hand, shaders link in GLSL ES 3.0; not yet built or walk-tested |
| worktree-agent-a0bfdba890d5ebb32 | 52f483ed30c4 | PAUSED: Avery court halls, half-done: door bays, sashes, blinds, capitals, lanterns and roof parts after the 4K film |
| worktree-agent-a0fdb3174ee1dd13a | 758054db3339 | Hedges round Curl's lawn as separate rounded mounds; duller yew needles, broader laurel leaves |
| worktree-agent-a2c7b5ea3477d2b4e | 7cb4af1c63c8 | PAUSED: pachysandra beds done, merge of origin/main and the shrubs branch not yet built or looked at |
| worktree-agent-a2c805cd46950d94d | ebf7e7bbd56b | PAUSED: Pupin walls moved onto the masonry kit; colours and small faults still open |
| worktree-agent-a2d57a06d48bf86c0 | 4db119fcd987 | PAUSED: statues, half done: lion mane and face reworked in the script but not exported, thinker exported and not yet judged in the renderer, great_pan placed but its model not exported |
| worktree-agent-a3176902dc485ee45 | 86b64bf6a576 | Merge the masonry kit; chapel brick takes texture layer 28 after the mulch |
| worktree-agent-a37f5a99f6052d3f0 | 777dbfd70ea1 | Merge remote-tracking branch 'origin/main' into worktree-agent-a37f5a99f6052d3f0 |
| worktree-agent-a3b7f88ae307fb35d | 7ef46e7f50d2 | PAUSED: Chandler in progress (corner pier, joint to Havemeyer open), metals branch f09b90f merged in, copper helpers in src/copper.h; not built after the merge |
| worktree-agent-a3d960e7f8a8ede3b | fe019e51e87a | PAUSED: tables, new places for Pupin plaza and the engineering walk typed in, not built; the other areas still to be moved |
| worktree-agent-a45786a44b843a08b | df3ff10cd5e1 | Merge origin/main into the blocks branch; swags under the windows whole again |
| worktree-agent-a462e46e0724b43c4 | 2ebaa387539c | College Walk at its surveyed level, Low's stair 10 + 9 risers |
| worktree-agent-a4c1237d7519643c6 | 3e51fed982fe | Merge origin/main (vehicles, skies, bark, mulch); slab becomes texture layer 28 |
| worktree-agent-a4fee554b9c4a0d1a | e521e1dcf27f | PAUSED: Schapiro Center rewritten with cut joints, measured porch, doors and wings; builds, not yet looked at |
| worktree-agent-a56a5d1cf919fb7a4 | 68ea096a79c2 | Granite grown crystal by crystal; steps of separate worn slabs; coursed schist; joints in copings and kerbs |
| worktree-agent-a5752e68752e8706b | 2898f8bd75c5 | PAUSED: brick and unit paving, code complete, only the flicker check, last pictures and report are open |
| worktree-agent-a5a7fd7eae456067e | 60c62ab35754 | PAUSED: north plaza, 4K round half done: brick kerbs, planters, bins, fitness centre front, seal, louvre wall, lilyturf and shrubs; builds, not yet looked at |
| worktree-agent-a5cecfbed6d9a3b19 | ba2f0f30dc18 | PAUSED: benches: first draft of tools/blender/benches.py (15 kinds), never run to the end; no model exported, nothing placed |
| worktree-agent-a6a3870a1c43ba241 | b29e6adc737a | PAUSED: Fairchild Center, lettering script only; the building itself is not rebuilt yet |
| worktree-agent-a71d6c6084a7b4be1 | e5773336ce45 | PAUSED: St Paul's west porch rebuilt from solved film cameras, half done (colours, consoles, vault tone open) |
| worktree-agent-a8e033d8e82f5a256 | 6b65ace4dc3d | Russell Hall: court windows and dormers opened |
| worktree-agent-a96b0cb63142c1c03 | 495620d155f0 | Bark tints back to the sheet colours now that the bark shader ages the wood itself; elms darker |
| worktree-agent-a9d2152e9459de8b9 | 6051e2e760a8 | Merge remote-tracking branch 'origin/main' into worktree-agent-a9d2152e9459de8b9 |
| worktree-agent-a9e4e60d525aee707 | 340a134025a6 | PAUSED: Uris Hall rebuilt in new files, half done: does not link yet (terrace and Curl files still missing) |
| worktree-agent-aa5636a3fb3c10fcb | 68a823dc1448 | PAUSED: Pulitzer and Furnald, 4K film pass; Furnald batch in, colours and small fixes still to do |
| worktree-agent-aa6c62d1c9f004472 | ee68a285ad5e | PAUSED: Northwest Corner Building rebuilt on measured planes; compiles, never rendered or walk-tested yet |
| worktree-agent-aa7c9c574e96baef3 | 451ca0367d40 | PAUSED: the film camera's curve, white balance, vignette and glare fitted; seen sky not yet retuned to it |
| worktree-agent-aa82c58ea578d56d0 | 36feafee7cbc | Merge origin/main into the masonry kit: mulch and chapel brick share the layer list |
| worktree-agent-ab50b650a88b29f02 | b2c7614e6b46 | PAUSED: railings, iron square-bar rails, chapel arch, pipe rails of Furnald, Pulitzer, Schermerhorn, Buell, Avery |
| worktree-agent-ab7e04f6c18c6f8d2 | 6f833d1e94ad | PAUSED: mirror strengths of glass and curtain wall reset for main's new sky, not measured yet |
| worktree-agent-abb016f1ec71b7aae | 1814cd0d81f5 | Plane bark from the film, beds of whole curled leaves, bare earth, mulch; shader names in a file that merges by itself |
| worktree-agent-abf2d63e7d6227ebd | 31781291d7a5 | PAUSED: Low Plaza works done but world not re-cooked; Dodge Hall half done; Kent and roofs not started |
| worktree-agent-ac31f3eb5be70e72d | 1ba0fa369dc0 | Lines where materials meet, found in the finished ground geometry; shader frays, soils and shades the surfaces along them |
| worktree-agent-acb0731bde0e00b76 | e5ec79a1883c | Merge the masonry kit and main; Barnard Hall: panels closed, brackets under the cornice |
| worktree-agent-ad8c2b06a2be114b3 | 46af072ac0e7 | Merge remote-tracking branch 'origin/main' into worktree-agent-ad8c2b06a2be114b3 |
| worktree-agent-ae980815f71cc2e63 | 8d9986dd01bb | PAUSED: south campus grounds, layout and kerbs of both lawn walks, half done |
| worktree-agent-aec8cbed0a70f8ada | 13e4b7780dad | PAUSED: Computer Science building surveyed, no model change yet |
| worktree-agent-af31096ce51e87281 | 2421e014fe86 | Merge branch 'worktree-agent-abf2d63e7d6227ebd' into worktree-agent-af31096ce51e87281 |
| worktree-agent-af87b543d1ea4b22e | 68ea096a79c2 | Granite grown crystal by crystal; steps of separate worn slabs; coursed schist; joints in copings and kerbs |
