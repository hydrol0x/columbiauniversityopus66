# Heads that look like the uploaded picture: the plan

## Where it stands (29 December 2026, 03:15 UTC)

Version one: a player's own head out of one photograph, joined with side A's world and with the first round of speed. Everything below this chapter is older.

- **Joined**: side A's world (4d1eb81e6), speed (4603e7133), page 1a6d3a077, engine 060dcf61c, hair ebb801244, the server mended after a look from outside (fb93b74e5). Side A's crowd heads (`PersonDraw::face`) and the photo heads (`::head`) live side by side; the old face pictures of characters that are already there are drawn as before (`::photo`). In side A's shaders there are only lines within `#define OWNHEAD`, and in browsers the eyes of photo heads are drawn by the branch `who` 6.
- **Likeness**, twelve made-up people, blind, against what is online made by its own page: side by side 24 of 24 for the new; one alone 3.5 to 6.2 of 10, better for all twelve (measured with the hair before, 78ca22b24; the new hair against that one, two viewers, front and behind: no difference for ten; the beard of s04 once each way, that of s06 once, hardly, for the older). The same photograph mirrored gets 9.8 to 10. The goal, nine of twelve taken for the same person, is **not** reached. Weakest: braids and beard blocks (s04, 3), locs (s05, 5.5). "Wider than the photograph" is still said of most (0.7 before, 0.9 now, 1 means wider; no difference beyond chance).
- **The making**, all in software and slowed for real (a limit on the whole browser): four cores 27 s for the first photograph and 11 s for a second; one core 110 s and 17 s. The bar moves all along but for the first drawing of the figure (3 s on four cores, 16 s on one). A real graphics card takes the largest part of that; not measured on one.
- **The server** keeps the finished head, at most 512 KB, and never the photograph. Characters with an old face stay byte for byte what they are; with the server before this one the heads stay stored and whole, the old page shows the look without them.
- **After an attack from outside**: bodies under way have a limit (24 MB in all, 16 for one address, 20 s without a byte, 90 s altogether), heads that are looked through are counted (150 at once for an address, then two a second; twenty a second for everybody), parts packed larger than they are go back at once, notes and colour profiles beside the pictures are thrown away. The page asks again by itself when many come in at once.
- **On every join** make `web/ownhead/headmath.wasm`, `look_shaders.js` and `own.wasm` anew (`tools/person/own/headmath.sh`, `look.py`, `tools/ownhead/build.sh page web/ownhead`); a stale `own.wasm` gives wrong heads without a word.
- **Mended after version one**: the neck lies in the shade of long hair (`underHair` in `src/headmath.cpp`; a blind viewer preferred it for six of the eight, two show no neck). **Known faults**: locs striped and like a cap; beards as one block; beads missing; hairline with a bare band under short curls; the brown skin of s04 lumpy. **Next**: light heads for far away, beards, likeness of width.
- **Hair drawn small** (found by the lead after version one went online, which was taken back): the thin columns of the strand sheet became an even haze in the smaller levels, which the chance test and `taa.frag` took away; short hair was missing in small windows and from some metres on, in the browser and natively alike. All sheets before had been drawn large and hid it. Now a lock covers more the smaller its level is (`strand.frag`): mean colour round the head at 252 and 560 lines within 2.5 per cent of the 1080 picture made small.
- **What goes online now** (c3e2ba9c5, 28 December, evening): the second update of speed (ed2abea95), hair at every size, dark scalp under dark hair, hair's own colour under coloured light, skin colour by a new rule, outlines of glasses tested and traced again beside a bandana or headphones, thin frames without a white ring, shade under long hair. `ui.mjs` 474, `two.mjs` 18 good.
- **Online since 20:38 UTC, 28 December** (031c60dc3); since 22:32 571184fbd: no beard for long hair that falls round the chin, mends of the loader. In work: "small 2" (who comes in later sees who sits; the faster door), then the next version of heads: page, hair and engine joined, light heads.
- **Skin on campus, measured beside a grey card** (seven heads, `docs/heads/README.md`): under cloud .8 to 1.0, in the sun .9 to 1.4 of the photograph, dark and light alike; in the shade of a sunny noon .10 to .14 for everybody, and the card is as dark: that is the camera's exposure.
- **Light heads**: engine `src/headlite.cpp`, page `withLite` in `web/app.js` and `faces()` in `web/net.js`, server `checkLite`, columns `lite` and `liteHash` of the table `faces` (docs/ONLINE.md). The server's part goes out only after the owner's word.
- **The next version of heads** (this commit, on 00d160eed, which is online): the page's maker proves its own file and says when it doubts a beard; no beards from shade; long hair combed, ends that hang together, tousled hair left as it is; black hair black; light heads; heads for more of the crowd; one line at the door for people with an older head. The engine is that of b7ab20ce4, before the third update.
- **Judged blind** (the same twelve made-up people, 560 lines, 1.7 m from the front and 3.2 m from behind, seven fresh viewers, control rows; to be kept so that rounds can be compared), against what is online: side by side more real 19 to 2, 15 without a difference, more the person 19 to 2; alone the same person 6.5 (online 6.3) and real 4.75 (4.65), inside the noise. Named first are the grain and the ends of long and light hair; beaded locs get 3.5. The two votes against were a lock across a forehead, mended since.
- **Black hair is still too light**, against the forehead, middle of the hair (tools/ownhead/matte.py, the camera's own change between the two pictures taken out): long black hair in the photograph .014, on campus .074 under cloud, .029 in the sun, .165 in noon shade.
- **Every sheet is drawn at the size of a game**: 62 degrees, 252, 560 and 1080 lines, 1.7 m from the front and 3.2 m from behind, and once in the browser with straight short, straight long, curly and rope-like hair.
- **Every blind sheet needs three things**: what is online, made by its own page (a wrong baseline cost us one false result), a control pair of the same person, and both questions, side by side and one alone.

## Where it stood on 26 December, late evening

- **Joined here** (`claude/own-heads`, code of 1129a638e): page 6f1e3d0b, engine bcb5732a, the hair in them, eyes, neck, brows. Built, the readers of head files agree, five heads at once 1.37 s and 14.1 MB (online 1.35 and 14.1). Not run on this joined state: the test of two browsers, the test of the page (`web/test/ui.mjs`), the server's tests, viewers on its final form.
- **Proven, but older**: 176e6e18 (third try): 70 shader programs, `two.mjs` 18 of 18, `ui.mjs` 437 of 437, server 42 of 42. 38a8bdcc is the same with the brows alone: `two.mjs` 18 of 18, readers and file tests good, `ui.mjs` not run again.
- **Not joined**: page after 6f1e3d0b (8eef3db6 takes the shade in the hollows of the cheeks **off** again, it looked like a bruise; here it is still on; then forehead, lips, spots, yellow skin up to 57ef6d73), engine after bcb5732a (a9bcc7ab, proven by its own session only; 584ba549 and fb406fcf say themselves: not proven), hair after its last merge into the engine (95375f9f; 6ef85644 not proven). On every join make `web/ownhead/headmath.wasm`, `look_shaders.js` and `own.wasm` anew (`tools/person/own/headmath.sh`, `look.py`, `tools/ownhead/build.sh page web/ownhead`); a stale `own.wasm` gives wrong heads without a word.
- **Likeness**: side by side the third try is chosen 44 of 48 times against the second; shown alone both get 6.0 of 10. The goal, nine of twelve taken for the same person, is not reached. "Wider than the photograph" is the main fault and has no known cause; next to try is the fit with Google's own points (branch `claude/own-heads-points`).
- **Last four viewers**, f0e005fb (an earlier form of the brows, newer page and hair) against 176e6e18, which is online for trying: level, 24 of 48. Better on s02 and s12 (4 to 0), s01 and s10 (3 to 1); worse on s04 (0 to 4), s03, s05, s06, s11 (1 to 3). They named the brows nearly every time.
- **Brows** in 38a8bdcc, darkness against the forehead (natural logarithm), photograph / 176e6e18 / now; the final form was measured, not shown to viewers:

| copper hair | s01 | s02 | s10 | t18 | t25 | t40 | t51 | t54 | s04 | s06 | s09 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| -1.46 | -2.97 | -1.62 | -2.53 | -2.16 | -2.12 | -2.41 | -2.23 | -1.81 | -3.35 | -2.60 | -3.20 |
| -1.96 | -3.19 | -2.27 | -2.85 | -2.84 | -2.37 | -2.99 | -2.81 | -2.95 | -2.66 | -2.54 | -3.64 |
| -1.45 | -2.58 | -1.82 | -2.41 | -1.92 | -1.66 | -2.53 | -2.46 | -2.53 | -2.07 | -1.61 | -2.49 |

- **Known faults**: strong dark brows on s04, s06, s09 now too pale; eyes with dark make-up come out too small; ready long styles too red on red-haired people; s04 without beads and long braids, s12's bob too long.
- **Every blind sheet needs three things**: what is online, made by its own page (a wrong baseline cost us one false result), a control pair of the same person, and both questions, side by side and one alone.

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

## What costs the most likeness (26 December, page 5420ccb1 with engine bfa383e6, hair as cards)

Twelve made-up people, one metre away under a covered sky, Standard. In the drawn picture one part at a time was taken out of the photograph, bent to the same pose. "Same person", 0 to 10: eight fresh viewers, each saw every person once and nobody was told what was changed, so 12 marks a row; the gain has the viewers' own level taken off, with its standard error. Sameness: the face recognition program SFace, 1 is the same picture.

| Right out of the photograph | Mark | Gain | Better, worse of 12 | Sameness | Gain |
|---|---|---|---|---|---|
| nothing, as it is drawn | 4.9 | | | .52 | |
| hair and beard | 6.0 | +1.1 ± .4 | 9, 1 | .55 | +.03 |
| eyes and brows | 6.0 | +1.1 ± .4 | 9, 1 | .64 | +.12 |
| mouth | 5.2 | +.2 ± .2 | 6, 1 | .53 | +.01 |
| fine detail of the skin | 5.1 | +.1 ± .2 | 4, 4 | .54 | +.02 |
| shape of the face, seen in the same pose | 4.9 | .0 ± .1 | 4, 4 | .53 | +.01 |
| colour and brightness of the skin | 4.8 | -.1 ± .2 | 4, 6 | .52 | .00 |
| the whole head | 9.6 | +4.7 ± .4 | 12, 0 | .97 | +.45 |

One upon the other, sameness only: hair with eyes .67, with mouth and detail .71, with the tone of the skin .71, with the shape .75; the whole face of the photograph on the drawn shape .82; the photograph itself .97. So shape and pose count once hair and eyes are right, and what is left between .75 and .82 is how light and shade model the face.

What viewers named first that gave it away, as it is drawn: hair 8 of 12, eyes 2, beard 1, shape 1. With the right hair: the shape of the face 7 of 12 ("wider"). With the right eyes: hair 10 of 12.

Limits: these twelve are the ones the page was tuned on; the viewers are programs that look at pictures, not people; the whole head has the photograph's own light and pose, so 9.6 is no goal that a drawing can reach in other light.

### Eyes and brows, and what they brought

Where they were lost, measured from the photograph to the campus: brows while the head is made (in the file half as dark as in the photograph, on the logarithmic scale), eyes in the engine (the upper third of the ball nearly black, whites two and a half times too dark). Mended: `colour.cpp` gives each brow and the line of the lashes the darkness that they have in the photograph against the skin round them; `lidsEven()` in `shape.cpp` sets the edges of the lids by the points of the picture; `underLids()` in `src/headmath.cpp` makes the shade of the lid shallower; `src/owneyes.h` lets the roots of the lashes stand close; `shaders/skinlight.glsl` lifts the white most on dark skin and light eyes little, since lifted like the others they stare.

| The twelve, native, same pose, 1.1 m, cloud | Sameness | Mark, four fresh viewers |
|---|---|---|
| before (cards as hair) | .533 | 5.4 |
| eyes and brows, first try: light eyes stared | .563 | +.2 ± .2, dark faces +1.2 and +1.8 |
| eyes and brows, no stare | .561 | |
| with the newest page, engine and grown hair | .555 | 6.4; +1.0 ± .2, better for 11 of 12 |

Named first before: hair, 18 of 24. Now: the shape of the face 10, hair 9 of 24. "Wider" is the word for it.

### Why faces look wide

Viewers say "wider" of ten in twelve. Measured on photograph and drawing with one net of points: cheekbones, corners of the jaw and chin against the height from brow to chin are within two per cent. So it is not the bones. Two things were tried and measured:

- **Neck and shade under the jaw.** The neck was as wide as the face (photographs: three quarters), half as dark as in photographs, and no line of the jaw stood out. Mended (`neckOf()` in `shape.cpp`, read from the photograph where skin is seen below the chin; `underJaw()` in `src/headmath.cpp`, which only says how open to the sky the neck lies): darkness and step under the jaw are right now, the width beside the jaw hardly changed. Four fresh viewers: mark +.0 ± .1, "wide" from .96 to .79 ± .13 (0 same, 1 wider, 2 much wider). It is right, but it was not the cause.
- **The hairline.** From hairline to brow the drawn forehead is 10 % lower than in the photograph (`tools/person/own/trial/hairline.py`), 5 % with the old cards; the heads in the photographs are bowed by some five degrees more, which may be that first half. It goes with what viewers call wide (r = .67 over eleven people), but it is not the cause either: with the hairline painted up to where the photograph has it, four fresh viewers gave +.0 ± .1, and "wide" went from 1.15 to 1.05 ± .06.
- **Light and dark in the large.** The hollows of the cheeks are a quarter too light (natural logarithm), on one person ten tenths. With the soft shading of the photograph painted on, the same on both sides: mark +.2 ± .2, "wide" .96 to .92 ± .12. Perhaps worth a little where cheeks are hollow (three people gained nearly one mark), not proven.
- **Distance and tilt of the camera.** The same twelve drawn from where the photograph was taken (fitted distance .5 to 1.0 m, tilt and field of view matched) instead of one metre straight ahead. Four fresh viewers: mark +.2 ± .1, "wide" 1.04 to .88 ± .09; from the photograph's own camera twenty of twenty-four answers still say wider. "Much wider" became rarer (four to one) and the shape of the face is the first word five times instead of thirteen, the hair twelve times instead of five. So perspective adds a little and is not the cause.

So four guesses were tested on pictures, and none explains the word. What is left is the fitted shape itself, person by person, and the tilt of the head. The next to test is the fit with Google's own points.

## Where the engine's half rests (26 December 2026)

- Proven, up to a9bcc7ab: hair farther off in groups of guides (outline and cover as near by), waves on their crests, near and middle range handing over without a snap, the finest strands to 4 m for heads near by (not on the lightest tier), long hair over collars, no scalp at the crown, a soft ground under the locks (`dressHair`, `src/headgrow.cpp`), all strands in the portrait at the door.
- NOT proven and taken out again on 28 December (584ba549 and fb406fcf hold it): beards (`tools/ownhead/src/grow_beard.cpp`). No hairs round the eyes and on the nose any more, short beards closed instead of in tufts, a beard on both sides of the jaw is believed in hard light too.
- Looked at from the front at the door on five heads only, before the last two changes: the threshold for short beards (.48 to .90) and the jaw in hard light were compiled for the tests on this machine at an earlier state, never in their last one.
- Still to do for beards: `own.wasm` and `own.js` anew (`tools/ownhead/build.sh page web/ownhead`); all pictures with and without beard before and after, above all clean-shaven people in light from one side, who must not get one.
- Scalp seen from five sides, mean of seven heads: 7.7 % before the ground, 1.1 % now; on ordinary cards 21 % and 2.6 %. The heads with ropes and tight coils do not get the ground.
- Known faults: locs from behind are darker farther off than near by; far off (from 8 m) locs show up to a fifth of the scalp; the change at 8 m is still a switch at once; small light specks of the winter jacket's collar shine through hair at the neck.
- Costs of the ground, the larger number of strands on ordinary cards and the portrait's 105,000 corners were not timed on a true card or telephone.
- The branch has not got the latest commits of `claude/own-heads` and `claude/own-heads-hair`; both sides changed `src/headgrow.cpp`, so that merge needs eyes.

### The third try: everything joined, against what is online

Eyes and brows, the neck, grown hair with the photograph's own light and dark, all eight kinds of hair, and the hair farther off. The same twelve made-up people, from the front, one metre, blind, four fresh viewers each:

| Before | Mark | Gain | Sameness |
|---|---|---|---|
| hair as cards, older than what is online | 5.2 to 6.3 | +1.1 ± .25 | .533 to .555 |
| the second try, **which is online** | 6.0 to 6.1 | **+.05 ± .22** | .539 to .555 (± .013) |

So the step from cards to strands brought the mark, and it is online already; the rows further up that say "before" mean the cards. Against the second try "wider" is said a little more (.75 to 1.00 ± .12), and the shape of the face is named first 12 times instead of 7.

Asked the other way, the photograph with both versions beside it and one to be chosen (sides mixed, four other viewers), **44 of 48 choices fall on the third try**: all four for ten of the people, two against two for s02 and s04. What decides: darker brows and eyes, skin and black hair without the blue. So it is the better picture, but not yet so much nearer that a viewer who sees one alone gives it more marks. Faults named in the chosen ones: face too wide; brows too dark on s01, s02 and s10, with a grey patch on s02; the hairline cut hard under the scarf and on s07.

- From behind at 3.2 m, eight people, three ready styles and four kinds of clothes: no bare crown, neck or ear any more; online shows them on four of six people with hair.
- Five heads at once cost what they cost online: longest frame 1.35 s in software drawing (1.33), 14.1 MB (14.1).
- Not right yet: a ready long style on a red-haired person is a third brighter and redder (red to green 2.9) than that person's own grown hair (2.3) at the same tone of hair; it looks dyed.
