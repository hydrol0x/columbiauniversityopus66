# Heads that look like the uploaded picture: the plan

> Plan of 26 December 2026 with the marks of a second, hard look **[H]**. Pictures named here (`plan/*`, `rel/face/*`) show made-up people and lie on the lead's machine only; t01 to t25 are 25 tuned test people, h01 to h24 others. What it says about `ownhair` and `ownwig`: the live file is `src/ownhair.h`, the new one `src/headhair.*`.

26 December 2026, 11:00 UTC. It rests on the three reports, on side A's answer of 09:3x, and on the two branches that are already being built: `claude/own-heads-page` (596ba93b) and `claude/own-heads-engine` (f2e3459a), both from `wt/rel_ownhead` (7ce61161). I built both, joined them by hand and looked. Pictures and numbers of that: `rel/face/plan/` (all people in them are made up).

**[H]** marks what the hard look of 11:00 to 11:40 changed or added (another engineer; own build of the engine branch, some 60 pictures of the ten heads, Microsoft's compiler, sizes from `headmath` itself). Its pictures: `plan/4_hard_look_game_camera.jpg`, `5_hard_look_side_and_back.jpg`, `6_hard_look_other_bodies.jpg`, `7_hard_look_motion_and_evening.jpg`, `8_hard_look_dark_afro_scarf.jpg` (five more of the 25, made with the converter, never seen in the engine before).

Pictures of this plan: `plan/1_engine_cloudy.jpg`, `plan/2_engine_cloudy_hard_cases.jpg`, `plan/3_engine_sun_and_5m.jpg` (photograph, campus in the sun, campus at 5 m with the pixels it has there).


## 1. What I decide

1. **The way is right and stays**: one photograph, a head on Google's GNM model in side A's corners, the photograph as its skin, hair as a shell with locks (free corners). Drawn by the engine with hair it is much better than the prototype's own sheet makes one believe. The recogniser (SFace) puts the right person first out of 49 photographs every time:

   | in the engine, with hair | right one first | mean sameness |
   |---|---|---|
   | front, cloudy, 1.1 m | 10 of 10 | 0.61 |
   | half side, cloudy | 10 of 10 | 0.52 |
   | front, sun | 8 of 8 | 0.51 |
   | 5 m, cloudy | 8 of 8 | 0.44 |

   (0.363 is the usual line for "same person"; different people here: 0.11 on average, 0.44 at most.) These numbers flatter, because the head is painted with the picture it is compared with, and they see no hair. They came from the Python prototype's heads and ten people it was tuned on. They are no substitute for section 2.
   **[H] The same heads as the game shows them first** (camera behind the player as the game has it, 3.2 m, turned round to the face, which then stands against the sky; cloudy, 1920 x 1080): the right one first for 7 of 7, mean sameness 0.48; at 960 x 540 for 4 of 5, 0.31. But the skin has only .53 to .61 of the photograph's brightness, and a fair man (t25) looks like a man with dark skin (`plan/4`, first row, middle). That is the complaint of this morning once more: fault 2 comes first, not second. On the seven other bodies, in coats and hoods, with headphones, from behind and jogging the heads sit well and are recognised (`plan/6`, `plan/7`). Very dark and shaved (t22), old with grey hair (t07), afro (t11) and headscarf (t16) come first too, with 0.76, 0.77, 0.68 and 0.62; the woman whose head is turned by 25 degrees (t21) comes out as somebody else, 0.28.
2. **The work stays cut as it is**: page and engine. **A third piece is missing and must begin now: joining and judging** (section 7). Nobody owns it, and it already shows:
3. **The two halves did not fit together at first**: each had written the file down in its own way. Settled, see section 3; the proof with one sample file is still to be made.
4. **First the mended way goes live (done at 10:57, multiplayer-web 04d60b46), then these heads as soon as they pass section 2 in part, then the rest.** Section 8.
5. **Side A's hair styles are not waited for.** They become ready hair to choose from at the door, later.


## 2. The goal as a test

Done by the third piece, on pictures of the **engine in a browser** (High and Standard), not of the door and not of the prototype.

**People.** 40 made-up people that nobody has tuned on: the 24 in `rel/face/held` less those that the door refuses, filled up to 40 out of the sheets in `rel/face/dl`. At least 10 light, 10 middle, 10 dark skins; at least 4 each of: long straight, wavy or curly, afro or coils, locs or braids, cropped or bald, grey, beard, glasses; 2 with a headscarf; half of them women. No small children: the door says that a photograph has to show the player.

**A. Blind choice.** One character, six photographs: the right one and the five most like it (SFace among all with the same broad age, sex and hair colour). Each question goes to a viewer who has seen nothing before: a fresh subagent with one question, never two about the same person. Close up: head about 230 pixels high (1080 lines, about 1 m), half cloudy, half sun. **[H]** With the game's own lens (about 60 degrees), cut out afterwards: with a narrow lens the head fills the picture, the light meter (`lum.frag`) listens to dark skin and burns the sky and the shirt out (t22 from the side and behind in `plan/8`); with the game's lens it does so by a trace at most (tried from .9 to 3.2 m). At 5 m: 47 pixels high, enlarged four times without smoothing. **[H]** Half of the pictures at 5 m are taken as the player sees himself: 3.2 m, from below, against the sky.
**Passed: at least 38 of 40 close up, 32 of 40 at 5 m.** (With 40 people, 38 right means a true value between about 83 and 99 %. More people is better than more questions about one.)

**B. Side by side.** Photograph and character in one picture, front and half side, three fresh viewers for each of 10 people drawn by lot: "The same person? yes / could be a relative / no. What differs most?" **Passed: "yes" by at least two of three for 9 of 10.** **[H] With a check of the viewers:** four more pairs in which photograph and character are two different people who look alike (the nearest by SFace), mixed in without a word. Who says "yes" to more than one of these four is not counted; otherwise a friendly viewer passes everything. What they name most often is the next thing to mend.

**C. No group left behind.** A and B counted by skin and by hair; no group with 4 or more people under 80 % close up.

**D. The fair one.** Head made from one picture, compared with another picture of the same made-up person that it has never seen (the four of EG3D, more if they can be had): SFace at least 0.45 everywhere, today 0.46 to 0.71.

**E. [H] The skin.** Median over cheeks and forehead, linear light, character against photograph, all 25 daily people and the 40: on a cloudy day between .85 and 1.15, front at 1.1 m **and** with the game's own camera (3.2 m, against the sky); in the sun at most 1.35 and nothing burnt out. Today cloudy .53 to .61, in the sun 1.26 (t03) and 2.02 (t25). `plan/skin_shown.py` measures it.

**F. [H] Poor pictures.** Ten of the 40 a second time, made worse as a webcam does it (480 lines, noise, JPEG 60, lamp light, dark face before a bright window) and two as from a telephone at 35 cm: at least 8 of the 12 right close up, or the door says in plain words what is wrong with the picture. All test pictures so far are clean portraits; players will not have those.

**G. [H] All round.** Ten people in profile and from behind, with T-shirt, hood and winter coat: no hole, no hair through cloth, no cloth through hair, no loose piece in the air.

**Every day, in a minute** (no judges): SFace over the 25 test people in the engine: first in 25 of 25 in front, 24 at half side, 23 at 5 m; means not below 0.60, 0.50, 0.42.

`lab/out/blind/` is ready for A, but shows the prototype's renderer and must not be used for the goal.


## 3. The file "HEAD" 2

Decided by the lead at 10:15 and 10:20 and built at a827b298: the ENGINE's form counts, with the page's TONE (44 bytes), a KIND of 8 bytes and a tint for each corner; `docs/OWNHEADS.md` is the text, `src/headmath.*` and `tools/person/own/headfile.py` the reference. What the plan and the hard look add to it, to be taken in with the next commit of the engine session and named to the page session:

- **No `HAIR` in the file**: `form` 0 = bald or shaved, nothing is put on; any other `form` = the ready hair of `KIND` is put on near by too, in `TONE`'s colour of hair. That is what "none", "a ready one" and the page's own fall back write.
- **The body byte only says whose neck it was made for.** The engine sets the same head on all eight bodies, so the server keeps a `HEAD` when the player changes the body and does not refuse it for another one; for `FACE` 1 both stay as they are.
- **`MOVE` at most 1,600 steps** in all three programs.
- A picture of coverage may have half the side of the colour; one skull corner for a whole lock, places in the picture in 12 bits and coarser steps bring the hair down in size (15,000 triangles near by: about 90 KB of corners, 70 to 110 of colour, 40 to 50 of coverage). A usual head about 390 KB, with full beard and glasses about 470. If it is more, the page lowers in this order: folds, coverage, colour of the hair, colour of the skin, that never below quality 80.
- For solid pieces and lenses the colour is taken once and given with the corner; the picture of `GLAS` never goes to the card.
- **The mean head is part of the format.** `MOVE`, `LIDS` and the skull corners only mean something against `face.bin` of 8423e289 (585,500 bytes). We keep that very file as our own copy, `assets/ownhead/mean.bin`, and never take a newer one over it; a test compares the page's copy with it.
- **Proof that both agree**, before anything else: `web/ownhead/test/sample.mjs` writes a head of numbers only, nobody's; it goes into the repository as `tests/ownhead/sample.head`. `node web/ownhead/test/say.mjs FILE` and `HEADTEST=1 ./build/morningside FILE` print the same table (colours, pivots, five corners of the head, first and last corner of every range, sums over all planes). The two outputs must be the same text. Back again: `headfile.py` writes, the server and `file.js` read.


## 4. From the picture to the character

Page, on the player's device, in a worker (`web/ownhead/work.js`): find the face, 478 points, two segmenters (`make.js`, there), then the C++ steps of `tools/ownhead/src` (there, but see below): shape, skull from the outline, colour, at rest, hair, beard, glasses, finish; then `writeHead`.

Seen and measured: the C++ port of shape and colour does what the Python does, and needs about 3 s for all steps natively (Python 15 to 46). It does **not link** as pushed: `hair_paint.cpp`, `hair_locks.cpp`, `hair_far.cpp`, `hair_ready.cpp` are missing on the branch, `makeBeard` is empty. So the hair in my pictures is the Python's.

**What still makes it another person, worst first** (P page, E engine; numbers of the test pictures):

| | What one sees | On whom | Who, how |
|---|---|---|---|
| 1 | Light of the photograph stays in the skin: bright streaks on cheek and jaw, a pale forehead | t10 t12 t15 t17 t18 | P: where the picture is brighter than the fitted light **and** paler than the skin (a shine), or far darker, take the other half of the face, then the mean skin in the person's tone; keep only the fine detail. The door warns of hard light |
| 2 **[H] first of all** | Skin too dark; too grey | **everybody**; worst t25 (as in the owner's complaint); wrong tone also t18 t21 | **[H] Both halves lose, and the losses multiply.** The skin picture has only .76 to .83 of what the photograph shows on cheeks and forehead (seven normally lit people; `TONE` .66 to .75), the engine shows .65 to .79 of the skin picture on a cloudy day: together .53 to .61. In the sun the engine shows 1.7 (t03) to 2.5 (t25) times the skin picture. So one factor for all light, as planned here before, would burn fair faces out in the sun. **P:** the skin picture reaches .95 to 1.05 of the photograph on cheeks and forehead when the photograph is normally lit; **The darkest skin loses most: t22 .49 in the skin picture, .35 in `TONE`, .37 on the campus;** t21 .55. Exposure from the whites of the eyes must also work for small pictures and for faces that are only rather dark (`exposure()` in colour.cpp does nothing above .10 and below 250 pixels of white: t25 gets no help at all); one slider "Skin: lighter, darker" beside the photograph (`own_choose` has it). **E:** a lift for own heads **and their neck and arms** that goes by the light: about 1.2, at most 1.25, under a covered sky, 1 in full sun (`F.sunCol.w`); agreed with side A, whose reason is that an upright cheek sees half the sky while the exposure goes by the lit ground, so no more than that, at every distance, so not only in `skinlight.glsl`, which ends at 6 m; for that one `uniform float uLift` in face.frag before `put()` (section 9). Then test E of section 2. Red against blue falls to .5 to .95: skin gets grey |
| 3 | Grey and white hair turns blue or green, also in the sun | t05 t12 t13 | P: hair that is hardly coloured is kept neutral (blue never above red), the cast is taken out of it by half. E: less sky in the sheen |
| 4 | Hair ends as a grey smear with white lines on the shirt, long tips come loose. **[H] In profile there is a hole:** long hair parts above the shoulder, one looks through at its stretched inside (`plan/5`, first two) | t03 t05 t08 t14 | E: `ownwear.cpp`, `ownsoft.frag`. **[H]** `wearOver` knows only "ahead" and "behind"; it needs a third way, **on top**: where the cloth lies under a corner (the shoulder), the corner goes up until it lies on it, and what is still inside gets no coverage. The shell must not be drawn out between a corner that went ahead and one that went back |
| 4a **[H]** | Hair comes through hoods in tufts; a stiff collar comes through the hair at the neck | t03 t08 on bodies 1, 2; t14 t05 on 3, 5 (`plan/6`) | E: hoods and collars into the maps of `wearKeep` (hair behind a hood lies **on** it or ends in it) |
| 4b **[H]** | Headscarf: good from in front; from the side and behind torn, the shirt comes through at the shoulder, on the chest it ends as a cut plate | t16 (`plan/8`) | E: "on top" as in 4. If that is not right by version 1, nobody gets half a scarf: the door says so and offers the ready ones. A torn headscarf is worse than none |
| 4c **[H]** | Afro flat above and wide like a hat, a lock down over one half of the face | t11 (`plan/8`): the photograph cuts the hair at the top | P: where the upper edge of the picture cuts the hair, the outline goes on as a circle through its sides |
| 5 | A loose lock hangs on a forehead that is free in the photograph | t02 t03 t05 t08 | P: no lock may end where the picture shows bare skin |
| 5a **[H]** | Shaved head: a thin straight line from the crown to the nape, the painted hair ends at the temple with a hard edge | t22 | P: probably the seam of the skin picture at the back of the head: same colour on both sides and a border of 8 pixels beyond it; the painted hair runs out over 15 mm |
| 6 | Helmet: hard line at temples and sideburns, sides too full, close-cropped hair pulled off | t02 t18 t20 t25 | P: thin the coverage over the last 15 mm before the hairline, sideburns out of the picture as short locks; under 6 mm of hair no shell at all but hair in the skin's picture |
| 7 | Beard as a mask with a straight upper edge, over the mouth | t13 t24 | P: first version: beard only in the skin's picture. Shell only for what hangs below the chin or stands off more than 8 mm |
| 8 | Orange ears | t12 t13 t15 | P: ears in the person's own tone. E: thickness of the ear |
| 9 | Arms more orange than the face at 5 m | t05 t08 t13 | E: the table of arm colours, checked in the engine and not by formula |
| 10 | Eyes dark and glassy in the sun | t03 t14 | E |
| 11 | Smile closed: right for somebody who walks about, yet named as a difference | t02 t08 | P: "Smile" to tick at the door (`own_smile` is there), off at first |
| 12 | The same profile for all, sides and back made up | all | more pictures, later |
| 13 | Locs become short curls, curls flat worms; **[H]** white waves from behind like a net of wire | t10 t15, t12 | P: own kinds of locks 2 to 4 |
| 14 **[H]** | Nobody ever blinks or looks about: `mien` and `gaze` are set nowhere for players. Close up a portrait that never blinks is a doll | all | E, first version: the two lid shapes, .15 s every 2 to 6 s, from a clock and the player's number, no message needed; not for heads whose eyeball comes through (LIDS, or lids to 80 %) |

**The page looks at its own work** before it shows it: it draws the head from the photograph's camera (show.js can) and compares the outline of the hair (overlap at least 85 %) and MediaPipe's points on both (mean distance at most 3 % of the face's width). If the hair fails, it takes the nearest ready hair in the measured colour, and the door says so.


## 5. The engine

New files, as they stand: `src/headmath.*` (file, corners, pictures, no GL), `src/ownhead.*`, `src/ownskin.cpp`, `src/ownwear.*`, `shaders/strand.vert/.frag`, `skinlight.glsl`, `ownscatter.frag`, `ownsoft.frag`, `halves.glsl`; `face.vert`, `face.frag` are side A's, unchanged. `src/ownhair.h` exists in wt/rel_face with other contents: here it becomes **`src/ownwig.h/.cpp`**.

**Interfaces to be added** (none of it is there yet):
- `EMSCRIPTEN_KEEPALIVE int on_head(int id, const uint8_t* file, int bytes)`: 0 mine; bytes 0 takes it away; the engine copies; 0 when it is not such a file. `on_face` stays as it is for `"FACE" 1`. A person has the one or the other, the later call wins.
- `src/online.cpp` keeps the bytes of each player and gives the 40 places to the nearest within 45 m, one change a frame, a place is kept until its owner is 5 m farther than who wants it: `own::give(place, file, n)`, `own::drop(place)`, `PersonDraw::head = place + 1`, `skin = own::arms(...)`.
- Browser: `Module.headCook(place, turn, near, bc, most, pointer, bytes)` hands a copy to `web/headworker.js` (headmath as wasm, `tools/person/own/headmath.sh`); back through `head_cooked(int place, const uint8_t*, int bytes)` -> `own::cooked` (i32 turn, near, error, then `Cooked::bytes`). Never on the page's own thread except where no worker can be had.
- `web/net.js` and `web/app.js` look at the first five bytes: `HEAD\2` goes to `on_head` as it is, else `decodeFace` and `on_face`.
- Assets: `assets/ownhead/mean.bin`, `skin_n.jpg` (pores), the two `fine_*` pictures: not in the branch yet; they have to go into the cook and the pack. **[H] What that costs every visitor who meets a head** was missing: the pores at 4096 are 22.4 MB as blocks and 14.1 packed, eyes and hairs 1.3, the mean head .6: 16 MB more on High. Not cooked it is worse: the page's own thread would unpack a picture of 4096 x 4096 and turn it into blocks, seconds of a frozen picture. So: cooked, **2048 in browsers at first** (3.5 MB packed, 5.6 on the card instead of 22), fetched with the first head and not before.

**Programs and Windows** (measured in the trial with FXC, one core): face .55 s, its shadow .18, scatter .19 and .15, light of the skin 13.8 s (today's `light.frag`: 45). `strand.*` and `ownsoft.frag` are new and `skinlight.glsl` has grown: **[H] measured at f2e3459a with run.sh, tier 2 with shares, one core: all eight taken by Microsoft's compiler, each draws without an error into its one target, nothing is made a second time; light of the skin 11.0 to 11.6 s, face .32, strand .13, soft .07, scatter .13 and .16, shadows .09 and .02, together 14.3 s.** Measure again after every change; none over 15 s, all together at most 20 s. (The bench binds a wrong picture to `isampler2D`, as face.vert has it, and then reports "cannot be drawn with: face": corrected copy: `plan/bench.cpp`, to go into tools/d3d.) One target each: `strand.frag` and `face.frag` go through `single()` by themselves (looked up; the marks 102.25 and 102.375 survive the half floats), the light of the skin is left out of it. No share in `matclass` needed. All seven go into the list that is compiled at the door (`web_ahead`), only where the page has heard that somebody has such a head or the player makes one. **Nobody ever waits for them while walking: until the light of the skin is ready, the ordinary light draws the face.** **[H] The branch does not do that yet:** `headsDraw`, `headsCast` and `scatter` use their programs at once, and in a browser drawing with an unfinished program holds up the whole graphics process, "on Windows for so long that it is ended" (render.cpp). Ask `stillMaking(id)` for each: while face or strand are not finished the person is not `headed` and wears the body's ready head; while one of the four of ownskin.cpp is not finished, `skinNear()` says no. No `sign()`, no ints in `vec3()`.

**Distances** (`gQ.people` moves them): under 2.4 m finest range, hair near by, light under the skin; to 8 m middle ranges, pictures of 256; to 32 m coarsest, 400 triangles of hair; beyond, the body's ready head with the nearest ready hair in the same tones. Shadows: own head and hair to 8 m, then the ready head's. At most 5 draws for a head near by, 2 from 8 m on; one instanced draw for all far heads is given up for now.

**Memory of the card** (**[H]** measured: `headmath` run over five of the heads): a head near by 4.0 MB, with a beard as a form 5.6, with lids of its own .85 more; at most 5 at once (3 on Standard); each of 40 far ones .33 to .45; shared: pores 5.6 (2048; 22 at 4096), eyes and hairs 2.8. Working one out takes 25 to 45 ms to read and 135 to 200 ms near by, 25 to 45 far (native, one core; in the worker two to three times that). **Limits: 80 MB on High, 45 on Standard**: 5 x 4.9 + 40 x .4 + 8.4 + 12 (light of the skin at 1080 lines, a quarter) = 61 MB; at 1440 lines 71. `ownskin.cpp` keeps 24 bytes for every pixel of the whole picture from the first face on, 50 MB at 1920 x 1080: make it as large as the box round the faces, at most a quarter of the picture. Browsers without BC3: near pictures 512.
Time: at most 2 ms of the page's thread in a frame while a head arrives; the load on the card is not known, no machine here has one: section 9.


## 6. Server and door

**Server** (page's branch, ready but for the changes, also [10] to [12]): `head.js` checks every part; add `THIN`, `OPEN`, the two bytes of `KIND`, half-size coverage, square pictures from 16. Same table, same `/api/face/...`, 512 KB, base64 in JSON; cache in memory by bytes (32 MB). Room for about 11,000 heads at 400 KB. Old characters go on as they are; old pages refuse a `HEAD` and show the person by `look`, so `look` always has to be whole: hair, colour, glasses, skin.

**The door**
- Order: photograph, then **which body (Man, Woman, Non-binary), nothing chosen beforehand**, then photograph and character side by side at the same size and from the same camera, then it can be turned.
- By hand: hair (from the photo, none, the ready ones), its colour, glasses on or off, beard on or off, skin lighter or darker, smile, build. `remake()` takes no new look at the photograph. **[H] That works only as long as the photograph lies in the page.** Who comes back another day under "Edit character" has none (we do not keep it), and would have to begin anew to take the glasses off. So the page must be able to change the finished file: read the own `HEAD` from the server, drop `HAIR`, `BEAR` or `GLAS`, put a ready hair into `KIND`, change its colour in `TONE`, make the skin lighter or darker (`COLR` and `TONE` by one factor), change the build; the rest of the bytes stays. `file.js` can do all of it.
- **Light**: the door has a studio light of its own (`shade.js`), but the caption says "On campus". Either both agree (cheeks, forehead, hair, lips within 8 of 255 of the engine on a cloudy day, same head, same camera, after one factor for brightness), or the caption reads "Your character". Take the second now, the first when side A's shaders are built for the page.
- Words before choosing: "Best: your whole head with all your hair, from the front, even light, no glasses, mouth closed." Warnings afterwards: hair cut off at the top, hard or coloured light, face turned more than 20 degrees, dark glasses.
- **What is said about the photograph** has to change, because the skin is now taken straight from it: "The photo itself never leaves this device: your character is made from it right here. What is sent is the finished head, whose shape, skin and hair come from your photo and look like you. Everyone on campus sees it with your name. You can change or delete it at any time." Tick: "This is me, or I may use this photo, and everyone may see the character made from it."
  **[H]** Two things are new in kind and not said: the file holds the **measured shape of a real face beside a name and a school**, and it is kept for up to a year. Laws on measured faces (Illinois and Texas above all) ask for an express yes to exactly that, with the purpose and the time; I am no lawyer. Proposal for the tick: "This is me, or I may use this photo. I agree that the shape and look of the face are stored with the character, only to show it on campus, until I delete it or have not been here for a year. I am 13 or older." Taken so (section 11).
- The download at the first photograph grows from 17 to about 30 MB; it says so and is fetched only then.
- **More pictures** (second step): two half sides, or a turn of the head before the camera. They hardly help the shape (2.11 to 2.02 mm) but show the skin of cheeks, temples (40 to 93 %) and ears (13 to 53 %) and the hair at the sides. The file does not change.
- **[H] Licences on the page.** `model.bin` and the mean head are changed works of Google's GNM and go out to every visitor: Apache 2.0 wants its text and a notice with them; the pores (Lee Perry-Smith, "Infinite") are CC BY 3.0 and want a visible credit. The page shows neither today (its foot names only OpenStreetMap). One file `licences.txt` on the site, made from `docs/licences/`, and a link "Licences" in the foot, before version 1.
- "Save my head" writes the `.head` file: for section 8, the desktop program.


## 7. Three pieces of work at the same time

| | **P: page** (`claude/own-heads-page`) | **E: engine** (`claude/own-heads-engine`) | **J: joining and judging** (new, `claude/own-heads`, the lead or a third session) |
|---|---|---|---|
| Owns | `web/ownhead/*`, `tools/ownhead/*`, `assets/ownhead/*`, `web/menu.js index.html style.css avatar.js portrait.js`, `server/*` | `src/headmath.* own*`, `shaders/strand* own* skinlight halves`, new lines in `person.* render.* online.cpp`, `web/headworker.js` | `docs/OWNHEADS.md`, `tests/ownhead/*`, `web/net.js app.js` (the wiring), `tools/web_build.sh`, cook and pack, merges, all measuring |
| First, before all else | `file.js` and `head.js` as in section 3; push the missing hair files, so that the branch builds | `freeRead`, TONE, LIDS, KIND, tint, `headfile.py` as in section 3; rename `ownhair` | `sample.head`, the two tables that must be equal; merge wt/rel_face (it clashes in `person.cpp`, `person.h`, `ownhair.h`, `portrait.js`, `ONLINE.md`) |
| Then | **[H]** faults 2, 1, 3, 5, 6, 4c, 7, 5a, 8 in that order; the door; changing a finished head without the photograph; `look` whole (make.js gives only skin, hair and shirt colour today; hair number, glasses and body are missing) | `on_head`, worker, places in `online.cpp`; **[H]** `stillMaking` for every program; the lift by the light (fault 2); faults 4, 4a, 4b, 14, 9, 10; box for the light of the skin | first whole run: photograph, page, server, second browser, campus; the daily sameness; **[H]** the game's own camera (test E), poor pictures (F), all round (G); `licences.txt`; pores 2048 into the cook |
| Own test | `own.py` sheet of the 25; Node: 25 photographs to files under 400 KB that `checkHead` takes; time at most 12 s here in Chromium | list of the 25 heads front, half, sun, 5 m; 40 heads at once; GL error 0; check_shaders; d3d/run.sh | section 2 |
| Gives to the others | 25 `.head` files a day, never into the repository | the engine built for the page (`engine.wasm`, `engine.js`) | what the judges named, as a list with pictures |

Rule for all: whoever wants a change of section 3 changes `docs/OWNHEADS.md`, `file.js` **and** `headmath.cpp` in one commit, with the new table of `sample.head`. The two sessions sit on other machines: the 25 heads and the test pictures reach them only through the lead; no pictures of people into the public repository, made-up ones neither.


## 8. The order in which it goes live

0. **The mended way** is live since 26 December, 10:57.
1. **Heads, first version.** Server first (it takes both forms), a day before the page if that suits. Ready when: the two tables are equal; first whole run through two browsers; daily sameness reached; A close up at least 34 of 40 and at 5 m 30 of 40, B 7 of 10; no worse than version 0 for any group; **[H]** tests E and G hold, `licences.txt` is on the page, the programs are asked for with `stillMaking`; sums of FXC and memory within section 5; the six page tests, server tests and check_shaders pass. In it: shape, skin, eyes, hair from the photo with fall back to ready hair, glasses, beard in the skin, choices by hand, side by side. **Way back:** `HEADS = false` in `web/config.js` makes the page offer the mended way; heads already made show through `look`.
   **[H] Before it goes to everybody the owner tries it himself**, with a photograph of his own, at an address that only he has (the preview address): no made-up face can stand for that, and it is the look on a real Windows card at the same time.
   Tell the owner and the players: **choose the photograph again**, we never kept it.
2. **Second version**: the goal of section 2 in full. Beards that hang, curls and locs, lids for each head (side A's gnm_check: no eyeball through closing lids; today up to 47 mm2 on t12), smile, two half sides, the door in the campus' own light. **[H]** And a try with **Google's own landmarks for this very model**: GNM Prediction, out since 17 December, Apache 2.0 for program and weights, trained only on made-up and consenting faces. Its small net (`glr_head_small_v4_0`, 33 MB, 17 in half precision, 448 x 448) gives 663 points of the face that **are** corners of our mesh, each with how sure it is; we now guess that link between MediaPipe's 478 points and the mesh from our own renderings. First in the lab against the 2.1 mm of today; in the page it needs a runtime for such nets (LiteRT.js, npm, Apache 2.0). It could mend faults 12 and the shape of cheek and jaw. **Not tried: the weights lie on huggingface.co, which this machine may not reach** (section 11). The large nets (1.6 and 1.9 GB) are for the lab at most.
3. **With side A's landing**: their `face.vert`, `face.frag` and light instead of our copies, their hair among the ready styles, their expressions (blinking, talking).
4. Telephones: pictures of 512, no light under the skin, at most 12 heads.

**Into wt/next.** wt/next and the release clash in 14 files already, without any head (the repairs for Windows of 26 December). The heads add only four: `.gitignore`, `shaders/aoblur.frag`, `shaders/light.frag`, `src/person.cpp`. So: merge the release line into wt/next **once**, after version 1 is live, by whoever leads wt/next; not the two own branches by themselves. Then look anew at: the light of the skin (it includes `light.frag`, of which next has changed 55 lines), a head in a room by lamplight (rooms have lights of their own), 40 heads with next's lighter shadows, and the list of programs at the door.
**Into main**: only after side A has landed the heads. Then `face.*` and the pictures are theirs, our files stay `own*`.
**Into the desktop program** (`morningside`, Mac and others): the same C++ and shaders, `halves.glsl` is there for OpenGL 3.3. It has no door and no line to the server, so: `--head FILE` puts the head saved at the door on the walker. Nothing else is needed.


## 9. Asked of side A

Already agreed (their answer of 09:3x): finished corners, own pictures for each head, the part of `light.frag` with two targets behind `FACE_LIGHT_OUT`, neck cut above the collar for all bodies, 107 like 106 where the light of the skin is off, our table for arms and hands. New:
1. Tell us before corners, order, places in the picture or the mean head in `face.bin` change. Players' heads are kept as steps from exactly that file; we keep our own copy of it.
2. Our corners, `strand.frag` and skull numbers are open to their hair: if `NAME_hair.bin` can be laid over any head by skull corners, it becomes ready hair at the door.
2a. **[H]** One line in `face.frag`: `uniform float uLift`, by which the colour of the skin (kinds 0 and 5) is multiplied before `put()`, 1 for their own people (fault 2). And their judgement: under a covered sky every face on campus is .65 to .8 as bright as its own colour, theirs presumably too; if they lift all faces in `lum.frag` or `light.frag`, our factor goes.
3. Our shaders stand on their `face.frag` of 07:25. Which commit is the final one for skin, and does `face.frag` stay with at most 6 pictures and one part for browsers?


## 10. Risks, and what is given up

| Risk | What we do |
|---|---|
| No real graphics card has drawn this yet, neither speed nor Direct3D (**[H]** the compiler has taken all programs, that part is done) | Before version 1 one person with a Windows PC: `?check=1` with and without 20 heads near by, and one look at a face. Not to be skipped |
| The two forms drift apart again | `sample.head` in both tests, one owner of the text |
| The hair of the C++ port is worse than the Python's (not seen by anybody yet) | J compares both in the engine on the same five people as soon as it is pushed |
| Judges: no session of the workers can start subagents | the lead runs A and B; J prepares questions and keys |
| Side A's landing moves something under us | own copies of mean head and shaders until version 3 |
| Memory on the owner's full card | limits of section 5; heads near by from 5 to 2 before anything else goes |
| Somebody puts another person's face on | tick at the door, the button to report faces (planned), the administrator's delete |
| Skin taken from photographs is personal: a head is nearly a portrait | said in plain words at the door; nothing else kept; deletion takes it from the server at once |
| 24 of the test people are hard cases, 25 are tuned on | goal only on the 40 of section 2 |

**Given up, in this order, if time runs short:** two half sides; smile with teeth; hanging beards; locs and hanging curls as such (ready hair instead); lids for each head; caps and turbans; the light under the skin on Standard; hair from the photograph for whoever fails the page's own check. **Never given up:** the right skin tone, the shape of face, the hair's outline and colour from in front, and the photograph staying on the device.


## 11. Decided by the lead, 26 December, 11:50

1. **How bright a face is shown**: as bright as in the photograph, whatever the skin's true colour is; the lift in the engine stays small (section 4, fault 2), the rest comes from the skin picture. The darkest skin must not lose more than the lightest.
2. **The words of the tick**: as proposed in section 6, with the express yes, the purpose, the time and "I am 13 or older"; whoever does not tick it takes one of the ready characters. The owner is told and may change them.
3. **Google's landmarks for this model**: second version; the lead asks for the way to the file when it is needed.
4. **Which weather decides**: both a covered sky and sun, half and half; a face has to hold in either.
5. The mended way is live already; no more work goes into it.
6. **Pores**: 2048 at Standard; on High 4096, but fetched after one has entered and only when a head with skin of its own is near, never before the first picture. Quality is not taken back for the sake of the download.
7. **Smile**: whoever smiles in the photograph smiles; the tick at the door is on by itself then.
8. **The third piece** (joining and judging) has its own session on `claude/own-heads`; it can start fresh viewers itself.


## Not checked by me

A real card, Edge, telephones; the blind test (I cannot start fresh viewers and have seen the answers); two browsers; the browser build of the engine's branch; the C++ hair (not pushed); heads on bodies other than the player's own; night, rain, rooms. Hair, beard and glasses in my pictures went through a converter of mine (`plan/conv.py`, throw-away) with two shades for the locks and no tint: colours at the sides and the glasses are therefore worse than they will be.

**[H] Since then looked at:** the seven other bodies, from the side, from behind, jogging, evening, the game's own camera, Microsoft's compiler for all eight programs, sizes on the card, very dark skin, afro, headscarf, a camera that moves past long hair (stays soft, no dots). **Still not:** a real card, Edge, telephones, two browsers, the browser build, the C++ hair (all heads in the pictures came through `conv.py`, so glasses are wrong and grey hair is bluer than it may be), night by lamps, rain, rooms, forty heads at once, a turning head as a film, any poor or webcam picture, any person outside the 25 that the prototype was tuned on.
