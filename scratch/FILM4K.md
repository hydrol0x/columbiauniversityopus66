# The 4K films: how to use them (read BRIEF.md first for set-up, commits and house rules; this file wins where they differ)

The owner found much better reference and said: "those vids will give you way more information, please use them a lot to add in detail, get parts you missed, get higher quality references on the textures. Do not be lazy and overrely on what we already have", and "solve for the camera for each one so that you can match frames, and in general just identify discrepancies and fix". Until now we worked from a 640x360 copy. The 4K original of that same film shows six times finer detail in each direction: single stones and their tones, joints, stains, mouldings, hinges, lettering, twigs. Assume our model is wrong or empty at that scale until you have checked it.

S=/tmp/claude-0/s/948675706019/scratchpad.  Frames: `$S/refvid/FILM/f_%04d.jpg`, one every 2 s (second S = file S/2+1). A view is written FILM:SECOND.
| film | what | use it for |
|---|---|---|
| tour | 27 Dec 2021, 2353 s, 3840x2160. The owner's own film, same numbering as `$S/all` | THE reference: shape, materials, season, light, dressing |
| oct23 | October 2023, 57 min, 4K, leaves on, grey cloudy day | shape, texture, ornament, parts the tour never shows, leafy trees |
| feb21 | 20 Feb 2021, 41 min, 4K, snow on the ground | shape, texture, parts the tour never shows (ignore the snow) |
| kid | CLEAR-SKY SUMMER DAYTIME walk of the whole campus and streets, 46 min, 4K, leaves on, hard shadows, solved cameras | THE reference for sunlight, summer foliage, lawns; also streets, Barnard, gates |
| drone1, drone2 | 17 Dec 2022, 4K from the air | every roof: colour, skylights, plant, dormers, parapets, courts, upper storeys, neighbours |
| alumni | 2020, 1080p | close-ups of statues, lamps, lion masks, Butler's lantern |
Seconds without a solved camera are still useful to look at. Changes between years: where films disagree, the tour (Dec 2021) wins. Tents, scaffolding, sidewalk sheds, people and snow are never modelled.

## The tool: `$SLOT python3 $S/film.py ...` (run from your work tree; `python3 $S/film.py` prints its help)
- `best X Y Z [N]` and `best BIN [N]`: the sharpest views of a point or a building in all films together, with pixels per metre. START HERE. (No rendering: runs without $SLOT.)
- `pair OUTDIR VIEW ...`: film above, our render below, full HD, same camera.
- `crop OUT.jpg VIEW U V W`: the same cut-out of film and of our render in 4K, side by side. The main tool for finding what is missing.
- `flat OUT.jpg VIEW U V M [MM]`: the wall or ground under a pixel seen square on, to true scale, film | ours. For brick sizes, joint widths, block sizes, ornament, lettering, pattern.
- `size VIEW U VFOOT VTOP`: heights in metres.   `raw`: film only (no $SLOT needed).
Look at pictures at their real size (Read shows about 1900 px across): many crops of 800 to 1600 px beat one whole frame.

## Way of working
1. LOOK: list all your views (`best`), then go through them in crops, part by part: base, doors, windows, sills, string courses, capitals, frieze, cornice, roof, chimneys, side and back walls, steps, areaways, railings, lamps fixed to the wall, vents, pipes, cables, signs, stains, the ground at the foot. Write every difference to `$S/<name>/faults.md` with view and pixel, size of the fault in the picture, and whether it is SHAPE, MISSING, PLACE, SCALE, TEXTURE, COLOUR or LIGHT. Expect 40 to 100 lines for a building, not 10.
2. RANK by how much of the picture is spoilt over all views, big first. Things missing altogether and wrong shapes come before colours.
3. FIX in batches, re-render the same crops, tick the list. Model real geometry for anything over about 2 cm deep at close range; use normal and height detail for less. Stones differ from their neighbours: give blocks, treads and panels their own tone, joints and chipped edges where the film shows them.
4. TEXTURES: judge with `flat` at true scale beside the film. Size of bricks and blocks, joint width and colour, spread of tones between units, stains and their direction, gloss. Never copy film or photo pixels into assets; draw or synthesise from what you measure, or CC0 sources.
5. Check from at least 8 views of different films and distances, and from the air. Then the walk test. Commit after every batch; merge origin/main about hourly.
6. A camera that sits badly (outlines off by the same shift everywhere) is a camera fault, not a model fault: refit it rather than move your building. If two or more films agree that a building is off, move the building.
Stay with it until what is left is small in every view: two to three hours of real work is normal. The rented machine makes this fast, so spend your effort on looking and modelling, not on waiting. Do not leave long loops running there: it has 10 cores for about 20 helpers. At most one render job of yours at a time.

## Report (short)
Branch and last commit; faults found, fixed and left (counts, then the notable ones with view); measured sizes against ours; before/after pictures `$S/<name>/final_*.jpg` as film | before | after at the same crop; what is guessed; faults outside your area with view and pixel.
