# Fast on all devices, real, and faces: the audit of 28 December 2026

Read on commit 4d1eb81e6 (online since 28 Dec 06:49 UTC) by five readers and one critic; nothing was run. MEASURED and READ are facts with their place, ESTIMATE is a guess. The owner: "focus more on optimization and making it load and run fast on all devices for now, and max realism ofc, needs to be almost indistinguishable from reality, and also, make the image --> faces super accurate." Rule: speed must not cost picture quality; what makes the first seconds plainer needs the owner's word.

## The critic: what first

- 1. Read the reports of 'Test this device' that already lie on the server (form v 2 has ms of page and card), then send one new form: stages of the start, cost of each pass, the screen's beat, memory, and stills to save. Reason: nearly every estimate in the five reports hangs on two times from one Mac. (load 12, frame 2, phones 1c, realism 12)
- 2. Make the seven grain sheets once instead of twice. Reason: proven in the code, 1 to 2 hours, sooner in at every visit, no cost to the picture. (load 1, first step)
- 3. Without a new cook: grass and skyline before the far collision, and up to 16 small files at once instead of 5. Reason: the first picture gets its grass seconds earlier, and 300 small files no longer wait for each other. (load 6 order part, load 10)
- 4. Macs: one hour for a test page with flat values from the last and the first corner; if it shows the cost, use the first corner in every browser. Reason: the one known explanation that fits a quick card with 30 pictures a second, and cheap to refute. (frame 1)
- 5. An even pace on every screen, and no question to the card at each change of resolution. Reason: 75 and 100 Hz screens get 25 pictures a second today by plain arithmetic, and more time means more pixels. (frame 3 small part, frame 4)
- 6. Join the finished whole heads with the next version and compare them blind with the live page before they go online; then correct eyes and brows by comparing with the photo, before the jaw. Reason: the owner's third wish. The live way can never have the person's own skull or hair, and eyes and brows are the largest measured gain beside hair. (faces 1, 4, 3b)
- 7. Ready characters with colours of their own, and footsteps of others. Reason: the same person several times at the entrance betrays the picture at once, and both cost next to nothing. (realism 1 without the wardrobe, realism 6)
- 8. The memory probe on one iPhone and one Android telephone, then a private telephone world. Reason: 'all devices' is the wish, no telephone has ever run this, and some 80 hours of planned work hang on the answer. The world needs room on the disk first: 1.5 GB are free. (phones 1)
- 9. One common new cook for everything that changes data: doubled ground, list by season and for upright telephones, sight by square, grass near the gate first, and files cut so that a small change stays small. Reason: every cook costs returning players nearly the whole download, so there may be only one. (load 2, 4, 6, invisible part of 9)
- 10. Press the pictures in the helpers, for computers and telephones with the same small module. Reason: it takes seconds of work out of the page at every visit and most of the peak in memory. (load 5 and phones 9)

## Conflicts between proposals

- The rule about picture quality: load 8, the visible half of load 9, phones 4, 5 and 7 (a to c) and frame 9 all make the picture poorer, most of them in the first seconds, which everybody sees. They need the owner's word.
- Shorter waiting (load 7) against even pictures (frame's goal of no gap over 50 ms): the 2.5 s were put in on 26 December (b45a68f0b) to take such gaps away.
- The report of 'Test this device' is changed four times: load 12, frame 2, phones 1c, realism 12. The server refuses unknown fields, so make one new form, server first.
- The same work three times: load 1 (second step), load 5 and phones 9 all press pictures in the helpers. Phones 10 (ASTC made at home) would make part of it needless on telephones.
- The list and packs of the first picture are changed in four ways: load 4 by season, load 9 by size, load 10 as larger parts, phones 4 by an upright view. One design.
- At least six proposals ask for a new cook of their own (load 2, 4, 6, 9, phones 4 to 6, frame 10). Measured: the last one made returning players fetch 128.5 of 137.1 MB again at Standard. So one cook for all.
- hold.cpp and quality.cpp: frame 3, frame 12 and phones 3 change the same rules. Phones 3, frame 12 and realism 2 also spend card memory that phones 2 and 7 are meant to win.
- Light on skin: faces 1 brings skinlight.glsl, realism 2 wants a third small program, and light.frag has a HEADS part that costs Microsoft's compiler 32 s against 13. One program for all, once side A has answered (asked 28 December 06:31).
- Faces 2 against faces 5: GLR adds 15.6 MB and sums that grow to 700 MB, while the maker is to stay below 350 MB.
- Faces 2 against its own branch: 'too wide by 1.1 mm a side' is the same two per cent that the plan had ruled out as the cause, and a right shape alone gained nothing.
- Frame 1, 5 and 6 all rewrite the order of triangles and runs in nearby.cpp and shares.cpp. Order: 1, then 6, then 5, which does nothing on Windows.
- Realism 3 replaces a cure that is already on interact-1 (66207d661).
- Phones 7a (no far city) goes against the advice given to both owners on 26 December to keep it.
- Realism 4, 9 and 10, frame 7 and phones 2 all touch the light or surface shaders. Each alone asks for a run of the Windows bench: collect them into one.

## What nobody looked at

- Returning players after a release. The load report says a second visit fetches nothing again; that holds only until the next release. Measured from the lists in (lead)/union: with the world going live 128.5 of 137.1 MB are new at Standard and 143.9 of 152.5 at High (without the engine and the light of the hour); of the near pieces 30 of 615 MB are kept. Of the 418 pictures only 14 changed in size (.6 MB), yet 13.7 of 22 MB must be fetched again, because all lie glued together in three files.
- The reports that real devices have already sent to the server. Nobody read them for these five reports. They may already hold the page's and the card's ms from Windows and Safari.
- More than one thread for the engine in the browser. The docs, the diary and the page do not mention it at all. It needs two headers from the server of the page, which GitHub Pages cannot send as far as I know. The horizon and the lists (19 to 21 ms at High on this machine) and all packing would gain.
- The page's own work at High. The diary reads 26 pictures a second without drawing (v22) as 38 ms a picture. It may partly be the governor's pace of 30, so the ms worked must be read before anybody builds on that number.
- Weak lines and pages that hang. A file that breaks off starts again from zero, and files are up to 8.4 MB. The loader gives a file up after 25 s without data, counted in the page's own thread. In live/v23.log the same .9 MB file was given up three times on this slow machine. My reading is that the page itself hung. It could also happen while programs compile on Windows.
- A limit that stops a release. Draws grew by 30 % at Standard from one version to the next, and all tests said good. MB before entering, draws, page ms and card memory need a number in the test list that makes it fail.
- Faces and pixels belong together: on the M5 at Standard one's own head at 3.2 m is 36 lines high (diary, 26 December). More drawn lines may do more for a likeness on the campus than a millimetre at the jaw. Nobody has measured the likeness at that size against the number of lines.
- Everyday photos for the heads: how often the maker refuses or fails with dark, tilted, blurred pictures or thick glasses, and what the player sees then. All numbers are from clean, made-up portraits.
- Room on this machine: 1.5 GB of 252 are free, and three of the ten steps cook. (lead)/next/build-web holds 13 GB, but the folder tmp in it (7.4 GB) is linked into world2, and (lead)/union holds the files of the live server: whoever clears up must ask those sessions first.
- Not checked by me: the outlines of the 53 faces, the sizes of the seasons' leaves, the pictures of clouds, lawns and twigs, and all statements about Safari and about ANGLE on Metal.
- A side effect of this check: my trial merges against claude/interact-1 left some unreferenced objects in the shared repository. No branch, file or working tree was changed.

## LOAD

All of this is read or measured on commit 4d1eb81e6. World 1 and 2 come from (lead)/world2/build-web/site/world.json (28 Dec). Tier 0 is not packed there, so its numbers come from the older (lead)/next/build-web/site/world.json.

WHAT ONE WAITS FOR (MB as sent, by day): tier 0 about 106, tier 1 140.4 to 142.4, tier 2 155.8 to 157.7 (scratchpad/next/g/world2f.log). Tier 1 by kind:
- engine 1.3
- still world and what goes with it, 55.3: world 16.3, people's bodies 12.8, maps 8.8, light under trees and traffic 5.1, what one bumps into 5.0, what can be seen from where 2.7, far plants 2.7, far squares 1.0, glass and stains .9
- base 5.8: map for passers-by 2.1, open sky over the ground 2.0, car maps 1.1, 130 shader files .44
- pictures 22.0: ground materials 11.5, people 5.0 or so, leaves and bark cards 4.5, rooms 1.0
- light of the sky 12.8, of the sun about 2
- pieces the first picture shows 41.2, in 300 files: 6 squares 3.5, 294 packs of things 37.7

ORDER ON THE LINE (web/loader.js, boot): one set after the other, five files at a time. The shaders lie in the second set. At 50 Mbit/s, reckoned from the sizes, the last byte comes after 16.9 s (tier 0), 22.5 s (tier 1), 24.9 s (tier 2). The materials programs cannot begin before about 10 s, because web_step (src/main.cpp:600) starts them only when five blocks are in and the shader set has come.

BETWEEN 'ALL IS HERE' AND 'IN': everything is done step by step in the page's one thread. In the three runs at tier 1 whose diary survives (this 2.1 GHz server, local files, 25 and 26 Dec) the pictures of people and materials took from 2 to 43 s, from 3 to 52 s, and 34 of 38 s. They are pressed into BC (or ETC2) in WASM at every visit. Seven grain sheets are computed on the device, each one TWICE (src/render.cpp:255): once for colour with the slope thrown away, once for slope with the colour thrown away. Then web_step may linger 2.5 s more (LINGER, src/main.cpp:595) for things that could also follow later.

AFTER ONE IS IN: what one bumps into beyond 220 m comes first (27.9 MB). Then a 42 MB file in which the grass lies behind 29 MB of dirt, snow depth and border lines. Then copies 21.9 MB, then the skyline 9.7 MB. At 50 Mbit/s somebody who enters at once sees no grass for about 11 s and no skyline for about 16 s.

SECOND VISIT: the page has its own store (Cache Storage; names say the content; headers immutable for a year; no service worker, and none is needed). Nothing is fetched again, but all unpacking, BC pressing, grain sheets, programs and the 2.5 s of lingering are done again.

REAL DEVICES: only two times are known. M5 Mac, Firefox, Standard, 157 MB: 13.4 s. The same Mac, Chrome, High, fresh: 36 s. No Windows time, no phone time, no second-visit time.

### Numbers

- MEASURED (world.json): before one enters, by day: tier 1 140.4 to 142.4 MB in about 315 requests, tier 2 155.8 to 157.7 MB in about 333, tier 0 about 106 MB in about 282 (older pack). docs/HOSTING.md still says 56 / 89 / 95 plus 43 / 53 / 65.
- RECKONED at 50 Mbit/s from those sizes: last byte after 16.9 / 22.5 / 24.9 s at tiers 0 / 1 / 2. The goal of 10 s allows about 55 MB with start and end work included, 62 MB with none.
- MEASURED (world.blk taken apart): 5.98 of 16.3 MB are the triangles of lawns, mulch, beds and so on for fallen leaves and for barring beds. The same triangles lie in the same file once more as the ground (src/world.cpp:104 joins them kind by kind). Also in it: ground 3.29 MB, copies 2.24, heights 1.23.
- MEASURED (packs of the first picture, by name): tier 1 brings 7.8 MB of summer leaves in December and 7.2 MB of bare twigs in July; tier 2 11.2 and 9.0. The list was made for 3 November, when both stand.
- MEASURED (people.blk, tier 1): 787,404 corners; 672,590 triangles in the finest, 356,504 in the middle and 95,297 in the coarse version. Without the finest the file is 5.4 MB (tier 0) against 12.6 (tier 1) in the same older pack.
- MEASURED: all 418 pictures at 1024 are 22.0 MB and 295 million pixels, people alone 129 million. At 512 they are 7.26 MB and a quarter of the pixels.
- MEASURED: light of the sky, whole grid 12.8 MB, half grid 5.4 MB (what tier 0 gets).
- READ from one run's long tasks (scratchpad/fast/web1.log, my reading of the pattern): of 28.6 s of materials at Standard about 18 to 20 s are the 14 computations of the 7 grain sheets, .6 to 2.1 s each. The scans take 65 to 90 ms each. Loading people was one task of 3.7 s without a breath.
- READ (scratchpad/rel/hot/page/m1.log): the page's arrays peak at 854 to 896 MB while people's pictures lie there unpacked, 250 MB afterwards. A telephone ends such a page.
- READ (scratchpad/fx/Z1.txt, Z2.txt, Microsoft's compiler under Wine): 95 programs need 1020 s of work at tier 1 and 1182 s at tier 2. The 31 programs of the materials take 640 and 869 s of it. Each of those 31 carries the text of ALL materials: 588 KB of GLSL, 1.09 MB of HLSL, whatever its share.
- MEASURED (packing, six blocks of tier 1, 25.44 MB with deflate): zstd 19 gives 24.38 MB (-4.2 %), brotli 11 gives 23.48 MB (-7.7 %). For the near packs zstd 15 gives 2.2 % (50 of 300 looked at). Unpacking all deflated blocks of tier 1 takes .34 s on one thread here: the transport packing is not where the time goes.
- MEASURED (light grids): three ways of comparing with neighbours give nothing better than today's. Without loss there is little left in them.
- MEASURED: grass.blk at tier 1 is 42.0 MB, of which grass, ground cover and paving are 13.3. Before them lie dirt 2.0, snow depth 3.1 (10.1 at tier 2), border map 13.9 and border lines 8.8.

### Targets

- Honest sum for tier 1 by day: 140.4 MB today. Without any cost to the picture (2, 4, sight by square): about 124. With fine versions and small things some seconds behind the door (8, 9): about 72. At 50 Mbit/s that is 11.5 s for the line alone, so 12 to 13 s until one is in, against about 25 today (estimates). For 10 s another 15 MB have to go: far ground, far heights and mirror maps after entering, and proposal 13.
- Tier 2: 156 MB today, about 80 by the same steps (estimate), 14 to 15 s at 50 Mbit/s.
- Second visit in 5 s: proposals 1, 5 and 7 together. After them the page has only to read about 140 MB from the disk, unpack (about .1 to .2 s on three helpers, estimate from the measured .34 s) and send to the card. The open question is whether the browser still has the programs.
- Telephones: 15 s at 50 Mbit/s need about 60 MB and hardly any work in the page's thread. Tier 0 brings about 106 MB today. Proposals 2, 4 and 9 reckoned for it (6 + 7 + 23, estimate) give about 70. Its finest people and 1024 pictures are left out already, so the rest must come out of the 40 MB of things: coarser versions first.
- Longest task before entering under 100 ms (3.7 s in the run of 25 December), page arrays under 300 MB at tier 1 (about 870 read).
- In the first picture: grass and skyline there at once or within 3 s (about 11 and 16 s today at 50 Mbit/s for who enters at once).
- First three days, in this order: 1 (first step), 7, the order part of 6, 12, then 2, 3 and 4 with one common new cook.

### Proposals

#### load 1. Grain sheets once, not twice, and away from the page's thread

- **Where:** src/render.cpp loadLayers (line 252 to 256) and Renderer::materials; src/detail.cpp; web/loader-worker.js
- **Change:** First step, an hour or two: when a 'gen:' sheet is made for the colours, keep its slope half until the normals ask for it, or load both layers in one step. Second step: compile detail.cpp into a small module of its own that the three helpers run from the first second, while the net still works. The engine then finds the finished sheets like downloaded pictures.
- **Effect:** Estimate from one log: first step 9 to 10 s of about 38 s on this server at tier 1, second step the other 9 to 10 s. On an ordinary laptop perhaps 3 + 3 s, on an M5 1 to 2 s in all. At EVERY visit, the second above all. Tier 0: a quarter of that.
- **Evidence:** src/render.cpp:255 makes both halves and drops one. The long tasks in scratchpad/fast/web1.log show seven in a row before the normals and seven in a row before the leaves. docs in detail.cpp say 'computed at the first start and kept in the texture cache': a browser has no such cache (cacheDir returns nothing).
- **Proof:** The layers byte for byte the same before and after (glReadPixels or a hash natively). web/test/first.mjs --bare --walk --again prints the time of 'Weathering brick and stone' before and after.
- **Risk:** Keeping seven halves costs up to 28 MB for some seconds; free each as soon as it is used. Floating point in another module must give the same bytes: same compiler and flags.
- **Cost to the picture:** none
- **Hours:** 6

#### load 2. Ground for leaves and beds: a list of ten ranges instead of 6 MB

- **Where:** src/cook.cpp worldArk (last lines), groundArk; src/world.cpp buildGroundIndex; readers: src/seasons.cpp layLitter (136), src/people.cpp:45 and src/nav.cpp:48
- **Change:** buildGroundIndex joins w.ground kind by kind into gAll and keeps the order. Write down for each kind where it begins and ends in gAll (ten pairs of numbers) and let the device take the triangles from there. Bars of beds can go into nav.bin as marks (176 of 23,566 nodes today).
- **Effect:** Measured size: 5.98 MB less before one enters at tiers 1 and 2, 1 s at 50 Mbit/s; about the same at tier 0 (not measured). About 15 MB less of the engine's memory if nothing is copied (estimate from 424,000 triangles of 36 bytes).
- **Evidence:** scratchpad/loadexam/walkw.py takes world.blk apart: bedsoil .88, brick .22, ivy .51, lawn 2.15, leafbed .31, litter .26, mulch 1.60 MB and three small ones. src/world.cpp:104.
- **Proof:** Natively: the triangles rebuilt from the ranges equal the old ones to 1/1024 m, and the number of handfuls of leaves printed at the start (20,339 on day 307) and the 176 barred nodes stay the same.
- **Risk:** A tier is cooked from a world that was itself read: the ranges must be written at the first cook and carried on. Needs a new cook and a new number of the format.
- **Cost to the picture:** none
- **Hours:** 5

#### load 3. Programs first: begin compiling in the first second

- **Where:** tools/web_bundle.py base() and the list of sets; web/loader.js boot (order of sets); src/main.cpp web_step (condition done >= 5) and web_start; src/cook.cpp Cook::rest
- **Change:** A small set of its own with the 130 shader files, letters and ui (.46 MB), fetched together with the engine. gPacked is set in web_start (always true in a browser). The first steps of rest(), which only make programs, run as soon as that set is there and no longer wait for five blocks of the world.
- **Effect:** Reckoned: at 50 Mbit/s compiling begins after about 1 s instead of 10 s (tier 1) or 11 s (tier 2). On Windows, where programs are likely the longest part, up to 9 s sooner in. On Macs whatever part of compiling is not hidden today. Nothing where compiling is quick.
- **Evidence:** src/main.cpp:600 'own < nr && done >= 5'; cook.cpp:267 needs 'shaders/*'; the shader set is in base, which ends at 62.6 MB of the line at tier 1.
- **Proof:** First picture the same. A log of when the first linkProgram goes out and when the last one is done, in first.mjs with --mbit 50; the bench tools/d3d/run.sh unchanged, for the text of the programs must not change.
- **Risk:** Defines that depend on the world (gPacked, sun under way, looks) must be known before block 0: compare the texts of all programs in both orders. Compiling beside the unpacking competes for the processor on two-core machines.
- **Cost to the picture:** none
- **Hours:** 6

#### load 4. The list for the first picture by season

- **Where:** src/cook.cpp, order of the packs (rows: shelf, distance, place) and gateSees; tools/web_build.sh (NEARLIST at four dates); tools/web_bundle.py index['gate']; web/loader.js boot
- **Change:** Leaves, bare twigs and withered leaves get shelves of their own, so that a pack holds only one kind. The list is made for winter, spring, summer and autumn, and the page takes the one for today's date in New York.
- **Effect:** Measured sizes: in winter 7.8 MB less at tier 1 and 11.2 at tier 2; in high summer 7.2 and 9.0. That is 1.2 to 1.8 s at 50 Mbit/s, and as much less to unpack and hold on the card.
- **Evidence:** scratchpad/loadexam/things.py and season.py: every pack of the gate taken apart by the names of its models; src/seasons.cpp dayOf says which of them are drawn on a date; build-web/gate_view.txt uses 'golden', which is 3 November.
- **Proof:** For one date of each season: the packs that stepNearby really waits for are all in that season's list (NEARLIST), and the picture at the gate is the same as with everything loaded.
- **Risk:** A species that keeps its leaves into January (late hornbeam) belongs into the winter list: decide by foliageOn, not by the name. Packs grow in number by some dozens.
- **Cost to the picture:** none
- **Hours:** 6

#### load 5. Pressing all pictures in the helpers, not in the page

- **Where:** web/loader-worker.js; src/render.cpp loadLayers and blockRow; src/person.cpp loadPeople; src/stb.cpp
- **Change:** A helper that has turned a WebP into pixels goes on: lays colour and height together, makes the smaller levels, presses BC or ETC2 with the same code compiled as a small WASM module, and hands over the finished layer. The page only sends it on. People layer by layer instead of all 123 at once, and steps that are ready may overtake one that waits.
- **Effect:** Estimate: on this server at tier 1 the remaining 10 s of scans and 4 to 8 s of people leave the page's thread, on three helpers and behind the download. On an ordinary laptop 3 to 6 s sooner at the second visit. Peak of the page's arrays from about 870 MB (read) to about 250 to 300. No freeze of 3.7 s while somebody types a name.
- **Evidence:** fast/web1.log (loadPeople one task of 3668 ms; 65 to 90 ms a scan); next/mem/w_p1.log (2 to 43 s); rel/hot/page/m1.log (arrays 854 to 896 MB); 295 million pixels measured.
- **Proof:** Layers byte for byte the same as today's; first.mjs: longest task before entering below 100 ms; memory with prove.mjs --do mem.
- **Risk:** More copies between threads if buffers are not handed over. On phones two helpers at most, each with one picture at a time. keepGloss needs the variance of the slopes: move it along.
- **Cost to the picture:** none
- **Hours:** 14

#### load 6. Order after entering: grass and skyline before the far collision, grass in a file of its own

- **Where:** src/cook.cpp Cook::lates (numbers of the order), Cook::block GRASS and bits; src/main.cpp moreBit
- **Change:** At once: what one bumps into beyond 220 m goes behind copies and skyline (one number; who walks that far waits for ground already, src/player.cpp:177). With the next cook: grass and cover near the gate in a small block that comes before one enters, border lines and dirt behind it, snow depth only when there is snow.
- **Effect:** Reckoned at 50 Mbit/s, tier 1, for who enters at once: skyline after 11.8 s instead of 16.2 s and grass after 6.7 instead of 11.2 with the order alone; grass after about 2 s, or at once, with the split. 3.1 MB less at tier 1 and 10.1 at tier 2 on days without snow.
- **Evidence:** late.txt: walkfar, grass, copies0 to 3, horizon. Sizes measured in world.json; grass.blk taken apart: 13.3 of 42.0 MB are grass, cover and paving, the rest lies before them.
- **Proof:** Pictures at the gate 2, 5 and 10 s after entering on a line of 50 Mbit/s, before and after. Walks and a jump on the map to a far place with walkfar still missing.
- **Risk:** Jumps on the map to a far place need walkfar at once: the engine should ask for it out of turn. Shadows are made anew when blocks arrive.
- **Cost to the picture:** none, it gets better in the first seconds
- **Hours:** 7

#### load 7. No lingering when somebody is waiting

- **Where:** src/main.cpp LINGER (595) and web_step (603 to 605); web/loader.js boot
- **Change:** The 2.5 s apply only while nobody has pressed Enter, or at most .3 s after. On a second visit all later blocks are in the store, so today the full 2.5 s are used up every time.
- **Effect:** Up to 2.5 s sooner, always at second visits and for whoever returns (read from the code, not timed). Half of the goal of 5 s.
- **Evidence:** src/main.cpp:603: wait is true for LINGER seconds after the first programs; 605 works off later blocks as long as there are any.
- **Proof:** first.mjs --walk --again: time from Enter to the first picture. The table 'over 50 / 100 / 150 ms' in docs/ONLINE.md must not get worse.
- **Risk:** What was done behind the loading screen then happens in the first seconds of walking. Best after proposal 6, so that grass is not what is pushed out.
- **Cost to the picture:** far trees and grass up to 2.5 s later than now if done without proposal 6
- **Hours:** 2

#### load 8. Fine versions behind the first picture: pictures 512 then 1024, sky light half then whole, people's finest version last

- **Where:** tools/web_bundle.py (sets pictures512, sky-half exist already; people in two files); web/loader.js; src/render.cpp loadLayers (all levels reserved, base level lowered when the finest is in), loadVolumes; src/person.cpp personArk
- **Change:** One enters with 512 pictures, the half grid of the sky's light (as lamps do it today: lamps-half, then lamps-full), and people in their two coarser versions plus the finest of one's own body. Right after that, first in the queue, the fine versions come and replace them without a jump.
- **Effect:** Measured sizes: 14.7 + 7.4 MB less before one enters at tiers 1 and 2; people 6.4 MB less at tier 1 (7.2 measured minus .9 for one's own body, estimate), more at tier 2. Together 28.5 MB, 4.6 s at 50 Mbit/s. The pictures need a quarter of the work before the door opens. All fine again about 5 s after entering. 12.7 MB more traffic in all.
- **Evidence:** pictures1024 22.01 and pictures512 7.26 MB; sky-full 12.78 and sky-half 5.42 MB; people.blk 12.60 at tier 1 against 5.44 at tier 0 in the same pack.
- **Proof:** Views at the gate at eye height: difference to today's picture with only the coarse, and byte for byte the same after the fine have come. A film of the change: nobody may see a jump.
- **Risk:** The mean colours of the scans come from the last level: must stay the same. Half the light grid can leak at thin walls near the gate: compare Low's porch and College Walk by day and night. Passers-by within 5 m at the door would be a little angular.
- **Cost to the picture:** for about 3 to 5 s after entering: ground nearer than some 5 m a little softer, light under roofs in cells of 4 m instead of 2, faces of passers-by nearby less fine; afterwards none
- **Hours:** 16

#### load 9. What the first picture does not need: behind the door

- **Where:** tools/web_bundle.py and src/cook.cpp: Sight (own square first), nav.bin, car_sedan.tex, falls.ground, WALK in two rings, canopy; src/nearby.cpp (what must be there)
- **Change:** Before one enters: collision within 60 m, sight for the square of the gate, no nav map, no car maps, no ground map for rain and snow when it is dry, no light under crowns in winter. Things of the first picture ordered by their size in it, and the door opens when those above some 25 pixels are there.
- **Effect:** Measured: nav 2.07, car maps 1.14, ground map for rain 3.60, light under crowns 2.87 (winter) MB. Estimates: sight 2.6, collision 4, small things about 10 MB. About 26 MB in all, 4 s at 50 Mbit/s.
- **Evidence:** base-full, life.blk and maps.blk taken apart. Sizes of things reckoned from the copies and radii in world.blk (scratchpad/loadexam/angle2.py; no houses hide anything in it, so it is rough): 16.8 MB of the packs hold what is at least 25 pixels across at 1080 lines, in winter.
- **Proof:** The picture at the gate against today's: nothing over 25 pixels missing; three seconds later the same picture. A run through the gate in all directions with only the inner ring of collision.
- **Risk:** Passers-by would come some seconds after the door opens, unless their first places at the gate are written into the cook. Many small orders of loading: each needs its own test.
- **Cost to the picture:** for some 3 s after entering small things under 25 pixels are missing far off, and people appear a moment later (from round corners, not in sight); afterwards none
- **Hours:** 20

#### load 10. Start fetching before the detail is decided, and more files at once

- **Where:** web/start.js start and choose; web/loader.js boot (AT_ONCE, bring, the one-file loop for the gate); tools/web_bundle.py write()
- **Change:** Engine, shaders, base-full, pictures, sky and sun are the same for tiers 1 and 2: begin with them while the half second of trial runs. For small files up to 16 at a time, limited by bytes under way (about 8 MB), over all sets without a halt between them. Or the gate's packs in parts of some MB. world.json by tier.
- **Effect:** Estimate: .5 s for the trial at first visits. 3 to 5 s at 50 Mbit/s where an answer takes 70 ms: 300 files of 137 KB on average by fives are then held up by the way there and back. Nothing for who sits near a server. world.json .17 to .09 MB (measured, packed).
- **Evidence:** web/start.js:24 waits for choose() before boot; web/loader.js AT_ONCE = 5; gate: 300 files, 218 of them under 200 KB.
- **Proof:** first.mjs with --mbit 50 and 20, 70 and 150 ms of latency (the script has 20 fixed: make it an argument).
- **Risk:** Weak lines: too much at once makes the stall timer of 25 s ring. If the trial decides for tier 0, up to a few MB were fetched in vain.
- **Cost to the picture:** none
- **Hours:** 5

#### load 11. Shader text cut to what a program can reach

- **Where:** src/render.cpp Renderer::make / shareProgram, or a step at packing time in tools/web_bundle.py; shaders/gbuffer.frag, *.glsl
- **Change:** Before a program of the materials goes to the browser, take out the functions and branches that its share cannot reach (the masks CM0 to CM3, CFA and so on are constants). Done once when packing, with the texts for each share laid ready.
- **Effect:** Estimate, upper bound: what the smallest of the 31 programs costs at tier 1 (4.3 s) is mostly the text that all of them carry. 31 times 4.3 = 133 of 640 s in the bench, some 20 %. Also less for Macs to translate: 18 MB of GLSL in all today. It may also keep the finished programs small enough for the browser's own store at the second visit (not proven).
- **Evidence:** scratchpad/fx/Z1.txt: HLSL 1,091,8xx bytes for every share of the still world, 7.6 to 55.6 s (4.3 s among placed things); scratchpad/fx/Y1: each .fs 588 KB.
- **Proof:** tools/d3d/run.sh at tiers 1 and 2: none refused, sum of seconds before and after. The same pictures natively with SHARES=1.
- **Risk:** FXC is touchy: another order of functions can change what it refuses. The cutter must understand #if inside functions. Worth it only if a real Windows PC shows that programs are what one waits for: measure first (proposal 12).
- **Cost to the picture:** none
- **Hours:** 14

#### load 12. Know it from real devices: stages of the start in 'Test this device'

- **Where:** web/check.js (25), web/loader.js (startLog, fetched, Module.slowest), server/src/check.js (158 to 163, first the server)
- **Change:** Send with the result: seconds until index, last byte, programs done, enter, first picture, everything there; MB from the net and from the store; longest task; whether programs were compiled anew. No new personal data. With it, first.mjs gets a table of these stages for tiers 0, 1, 2, first and second visit, at 50 Mbit/s, kept in docs as the base line.
- **Effect:** Nothing for the player by itself. It says whether a Windows PC waits for the net or for the compiler, which decides about proposal 11 and the order of all others.
- **Evidence:** Today the report has only 'load' and 'mb'. Two real times are known. No stored base line of first.mjs was found.
- **Proof:** The page shows exactly what it sends (docs/ONLINE.md); tests check.mjs and the server's.
- **Risk:** The server refuses unknown fields: it must go live before the page.
- **Cost to the picture:** none
- **Hours:** 5

#### load 13. Better coding of what is left

- **Where:** src/cook.cpp Ark (corners, row), src/person.cpp personArk; tools/web_bundle.py deflate; web/loader-worker.js
- **Change:** People: places as whole numbers instead of floats and slopes in two bytes as in Ark::corners. Then zstd or brotli instead of deflate, unpacked by a small WASM module in the helpers.
- **Effect:** Measured on 49,152 corners of people: places 4.29 to 3.71 bytes; slopes 3.52, perhaps 1.8 with two bytes (estimate). In all about 1.5 to 2 of 12.8 MB. zstd -4.2 % and brotli -7.7 % on six blocks: 3 to 6 MB of 140. Under a second at 50 Mbit/s.
- **Evidence:** scratchpad/loadexam/comp.mjs, ppl.py.
- **Proof:** Sizes; corners back to within 1/8192 m; time to unpack on a phone.
- **Risk:** One more module to load and keep. Little gain for the work: last in the row. BC pictures sent as they lie on the card were not chosen: raw they would be several times the 22 MB of WebP.
- **Cost to the picture:** none that can be seen (slopes of people in steps of about half a degree)
- **Hours:** 10

### Critic on this area

- 1. Grain sheets once, not twice, and away from the page's thread: **yes**. Read: render.cpp:252 calls detailSheet for both halves and throws one away, for all 7 sheets (detail.h:4), once for colour and once for slope. Read in fast/web1.log: between second 8 and 37 stand ten long tasks of 1.1 to 2.1 s, 16 s together, which fits. The time per device is an estimate. The first step takes 1 to 2 hours and costs no picture: do it now. The second step is the same work as proposal 5.
- 2. Ground for leaves and beds: ranges instead of 6 MB: **partly**. The double copy is real (cook.cpp:149, world.cpp:104). But ten ranges are not enough: the cook writes all kinds except bedsoil only for a box of x -190 to 214, y -330 to 330. Without the same cut on the device other leaves would fall, and more of them. It also needs a new cook, and that costs returning players far more than 6 MB (see missing). Only as part of one common cook.
- 3. Programs first: begin compiling in the first second: **yes**. Read: 'done >= 5' in main.cpp:600; the first step needs shaders/*, which lie in base-full behind 55 MB of world. Reckoned again: 62 MB at 50 Mbit/s is 10 s. How much a player gains is only known once a real Windows PC reports its stages.
- 4. The list for the first picture by season: **partly**. Read: the list is made for one view only ('gate golden'). I did not recount the 7 to 11 MB. It splits the packs anew and so needs a cook. Phones 4 and load 9 change the same list in other ways: one design for all three.
- 5. Pressing all pictures in the helpers: **yes**. Read: the helper hands over raw pixels and blockRow packs them in the page's thread; there is one thread only. It is the same work as phones 9. Measured: the first picture needs 418 pictures at tier 1. It helps at every visit, which the download steps do not.
- 6. Grass and skyline before the far collision: **yes**. Measured: late.txt says walkfar, grass, copies, horizon; walkfar is 27.9 MB, grass 42.0, horizon 9.7. Changing the order needs no cook and makes the first seconds better. Jumps on the map must then ask for the far floor out of turn. The split of the grass file waits for the common cook.
- 7. No lingering when somebody is waiting: **partly**. The code is as described. But the 2.5 s were put in on purpose on 26 December (b45a68f0b), because blocks that came late held pictures up for 80 to 700 ms. Taken out alone they bring those stalls back. Only after 6, with first.mjs as judge.
- 8. Fine versions behind the first picture: **no**. The sizes are right (measured: pictures 22.0 against 7.3 MB, sky 12.8 against 5.4). But for 3 to 5 s the arrival picture is softer, light can leak through thin walls and passers-by are angular: that breaks the owner's rule in the picture everybody sees first. Only as a choice for slow lines, with the owner's word.
- 9. What the first picture does not need: behind the door: **partly**. Good where nothing is seen: nav map, sight by square, car maps, collision within 60 m. Not good where it is seen: small things missing and people arriving late. The savings are mostly estimates, and part of them is already counted in 4.
- 10. More files at once, start before the detail is decided: **yes**. Measured: 300 files, 41.2 MB, each a file of its own; AT_ONCE = 5 in loader.js:11; start.js waits for the trial before boot. No cook and no cost to the picture. The gain of 3 to 5 s is an estimate that hangs on the way to the server.
- 11. Shader text cut to what a program can reach: **not checked**. The report says itself: measure a real Windows PC first. Right. If ever, after the triangles are sorted (frame 6).
- 12. Stages of the start in 'Test this device': **yes**. The base of nearly every other decision. The test already sends ms of the page and of the card per place (form v 2, docs/ONLINE.md), so only the start is missing. To be joined with frame 2, phones 1c and realism 12.
- 13. Better coding of what is left: **no**. By the report's own numbers under one second at 50 Mbit/s for 10 hours of work, one more module and a new form of the files.

### Unknown

- How long programs take on a real Windows PC, first and second visit. The 1020 s are Microsoft's compiler under Wine on one busy server and cannot simply be divided.
- Whether Chrome and Edge keep the finished programs for the second visit. From memory, not looked up: their store for programs is small (some MB) and ANGLE may keep the HLSL text beside each program, 1 MB for each of 31. If they are thrown out, every visit on Windows compiles anew. To be measured: two visits on the owner's PC with the stages of proposal 12.
- Why the M5 needs 36 s at High in Chrome but 13.4 s at Standard in Firefox: programs, line or pictures. No stages were kept.
- Times on this server come from 25 and 26 December, with other tests running beside them. No newer diary of a start was found, and I started nothing. The share of the grain sheets is my reading of one list of long tasks.
- How fast the big files really come from the host and how long its first byte takes; nothing was sent out to measure it. The gain of more files at once hangs on that.
- Tier 0 of the version going live is not packed on this machine (cooked0 was deleted). Its numbers are from the pack of an older state.
- How much light a half grid lets through thin walls near the gate, and whether anybody notices the change from 512 to 1024: needs pictures.
- Hours are guesses after the pace in the diary, with the usual build, cook and tests; the cook and the whole list of tests alone take 2 to 3 hours of machine time.
- origin/claude/interact-1 changes main.cpp, warm.cpp, render.cpp and web_bundle.py (two more car maps before one enters, about 1.1 MB each if they are like the first). Proposals 1, 3 and 9 should begin on that branch, or wait for it.

## PHONES

Telephones and tablets are turned away before anything large is fetched (web/gate.js:6). The world being published has no tier 0 at all: build-web/site/world.json lists tiers 1 and 2 only, so there is not even a "Try anyway" link. The newest telephone world is (lead)/next/build-web/cooked0, cooked 26 December from the previous world.

What already works:
- **Textures:** there is an ETC2 path for cards without S3TC (src/blocks4.cpp, main.cpp:586). There is no ASTC path.
- **Half-float cards:** they have a path too, but it forces tier 0 (quality.cpp:39, main.cpp:585).
- **Rooms:** telephones read a lighter version (docs/INTERIORS.md:170).
- **Unloading:** near pieces and collision come and go with the walker.
- **Bad ends:** the page remembers what failed and asks for less next time (web/tries.js).

Touch controls are further along than the lock suggests. web/touch.js has a floating stick, look with the right thumb and pinch for camera distance. There are buttons for camera, run, jump and "use" (E, with its words). The wheel, chat, telephone, voice, people and settings have buttons. Safe areas, portrait, landscape and the chat over the keyboard are handled (web/chat.js:117). All of it was tried only in Chromium pretending to be a telephone; pictures in (lead's notes)/next/g/ph look sound.

What breaks is size. Last measured (26 December, Chromium): 103.6 MB before entering, 309 to 429 MB of buffers plus 366 to 411 MB of textures, 870 to 1017 MB of page process. Since the half-hour day went live the sun has 14 shadow maps instead of 9 and the sky two more pictures. By reckoning that is 50 MB more on the card, not measured at tier 0.

**The goals.** My ledgers put 30 MB to enter and 400 MB in the page within reach without lasting loss of picture. They do not reach 300 MB on the card: steps without visible loss end near 500 to 670 MB (estimate). Whether a real telephone needs 300 is unknown, because nobody has ever run this on one. That is the first thing to find out.

### Numbers

- READ, (lead)/next/build-web/site/world.json, tier 0, MB before entering: 103.7 without the light of the hour (sun 0.8 to 1.9 more, lamps at night 4.3). Parts: world 14.4, maps 9.2, people 5.4, life 4.7, walk 3.0, seen 3.0, plants 2.6, far 0.9, pictures 7.3, sky light 5.4, base 3.3 (2.1 of it nav.bin), engine 1.2, pieces for the first picture 42.8
- READ, same file, after entering: 75.8 MB more, sounds 17.4, light of other hours 18, up to 521 MB of pieces if one walks everywhere. On a quick line 238 MB had been fetched by the first steps (next/mem/w_p0.log, 26 December)
- MEASURED now on the files: the 273 gate files hold 59.9 MB unpacked. A count of 26 December (next/mem/in.txt, tier not noted there) found only 19.0 MB of model versions needed at the gate
- READ, tools/web_build.sh:26: the gate list is made from a 320 x 180 landscape view, 94 degrees wide. An upright telephone sees 31 degrees (reckoned from player.h:47, 62 degrees of height)
- READ, next/g/h0.log and h0b.log (26 December, day by the clock, Chromium): card 360 MB buffers + 374 MB textures at the gate; heap in use 315 to 402 MB of 338 to 551 taken; page process 870 to 1017
- READ, next/mem/cardall0.txt (tier 0, 11 places): buffers 324 to 502 MB, 1.6 to 5.4 million triangles and 459 to 1242 calls a picture
- READ, next/mem/w_a0.log, largest textures at tier 0, MB: shadow maps 59.0 (then nine), paving map 21.3, pictures of materials, leaves and people about 72, rooms 15.4, mirror map 27, letters 13.6
- RECKONED from render.cpp:396-398, sunmaps.cpp:66, quality.cpp:35: with the running day the sun's maps take 91.8 MB at tier 0, 234.9 at Standard, 453.0 at High, all 32-bit depth
- RECKONED from quality.cpp and render.cpp:548-562 for a page of 393 x 852 at 3: 688 x 1491 shown, 426 x 924 drawn, 31 MB of targets, 11 more in rain. That is 58 % of the screen's own lines
- READ, sum of large blocks in the heap (docs of the memory step, tasks/w60oqnk8z.output): copies 75 MB (1.78 million of 40 bytes), collision 67, ground 25, map for offline characters 19, grass 17
- READ, w_p0.log and w_a0.log: the heap grows in about 19 small steps from 64 to 424 MB (web_build.sh:16, step 5 %)
- MEASURED now, four blocks (3 MB each): brotli gives .755 to .883 of the bytes of today's deflate
- READ, next/mem/audit0.txt, native on this server at tier 0: the page's own work 7.0 ms a picture on average, 11.2 at the 95th of 100
- MEASURED now: 1.5 GB of disk free of 252 (98 % full). A telephone world needs roughly 1.3 GB for cook and site together (estimate): room has to be made first

### Targets

- Before entering: 32 MB or less at tier 0 after proposals 4 and 5, 30 with brotli (estimate); today 104 to 110
- In the page: heap and script together under 400 MB at the gate, after five places and in two rooms (estimate 270 to 390); today 338 to 551 MB of heap taken
- On the card, honest ledger (estimates): today about 775 to 950 MB on a telephone; after proposals 2 and 7 about 610 to 800; after 10 about 500 to 670. The wish of 300 is not reached by steps that nobody sees
- What 300 would take besides, with its price in the picture: pictures of leaves and people at 256 (25 MB with ASTC less), sky 1024 wide (27), shadow maps of 1024 (16), letters on signs only near by (20), and plainer trees and fronts within 20 m (50 and more). I would not do any of it before the probe says that it is needed
- 30 pictures a second, 95 of 100 within 40 ms for ten minutes, on one iPhone and one middle Android telephone
- 75 % of the screen's own lines shown on a quick telephone; today 58 %
- For computers: the same files for tiers 1 and 2, and only the gain of proposals 2 and 9
- Order: 1 and 6(d) at once, then 2, 3 and 7, then 4 and 5, then 6, 8 and 11; 9 and 10 by what the probe says. About 80 hours of work to the first version that opens as stage 1, without 9 and 10

### Proposals

#### phones 1. First learn what a real telephone holds: a private test address with a telephone world and a memory probe

- **Where:** tools/web_build.sh (TIERS="0" KEEP3=1), tools/publish.sh --tiers 0 --out a folder of its own, web/check.js, new small page web/probe.html, server/src/check.js
- **Change:** (a) A tiny page that asks the graphics card for 32 MB pieces and draws from them until the context is lost, then grows a wasm memory in the same way, and writes each step into localStorage so that a killed tab can still tell where it ended. It also lists extensions and limits: EXT_color_buffer_float or only half float, OES_texture_float_linear, ETC, ASTC, multi draw, MAX_TEXTURE_SIZE. (b) Cook tier 0 from the cooked3 that is there and publish it under an address nobody else knows, for "Test this device" on one iPhone and one middle Android telephone. (c) check.js also reports buffers, textures and heap.
- **Effect:** Nothing visible by itself. It turns every limit below from a guess into a number and decides whether 300, 400 or 500 MB on the card is the true goal, which is worth days of work.
- **Evidence:** No telephone is among the results anywhere in the notes; tasks/w60oqnk8z.output says "never tried on a real one". docs/TECHNICAL.md and web_build.sh say a tier cooks from cooked3 in about three minutes with 4 GB.
- **Proof:** Two filled reports, from an iPhone and an Android telephone, with the MB at which each gave up, and a full run of ?check=1.
- **Risk:** Needs somebody with the two devices and the owner's word for the upload. Only 1.5 GB of disk is free, so old folders have to go first. The probe kills the tab on purpose, so it must stay apart from the real page.
- **Cost to the picture:** none
- **Hours:** 6

#### phones 2. Shadow maps with 16 bits, each near map with a depth range of its own

- **Where:** src/render.cpp:398 (shadowMaps), src/sunmaps.cpp:21,53,62,109,123 (TOWARDS, AWAY, F.misc2.z) and :66 (turnMap), shaders/light.frag:55,69,81,89 (range), shaders/gbuffer.vert under SHADOW, shaders/drops.vert
- **Change:** 16 bits were tried and dropped, because one ruler of 2400 m for all maps makes steps of 3.7 cm and the shade beside window frames broke into dots (comment at render.cpp:398). Give the two near maps a range of 400 m (steps of 6 mm, against texels of 20 and 39 mm at tier 0). Leave the three wide ones at 2400 m, where a texel is 13 cm and more. Casters nearer to the sun than the range are pressed onto its near end in the vertex shader. light.frag reads the range of each map instead of one number.
- **Effect:** RECKONED: 46 MB less on a telephone, 117 MB less at Standard, 226 MB less at High, and half the depth traffic for every map drawn or read. The largest single saving for all devices.
- **Evidence:** Sizes and layers read in render.cpp:396-398 and sunmaps.cpp:66; quality.cpp:35 gives 1280, 2048, 3072.
- **Proof:** The views that failed before (window frames on Revson Plaza) plus the shadow views by day, low sun and under trees, 32 against 16 bits, at 100 %: under one level of difference on average and no dots. The bench of texture memory in scratchpad/next/mem/realm.js before and after.
- **Risk:** High towers at a very low sun throw from more than 300 m: their shadow stays, its softness there is judged from a shorter distance. Polygon offset counts in steps of the depth and must be set anew. Nine programs change, so the Windows bench has to run again.
- **Cost to the picture:** none expected; to be shown by the comparison
- **Hours:** 8

#### phones 3. Thirty even pictures a second on telephones, and the time saved goes into pixels

- **Where:** src/hold.cpp (before(): want = 3; morePix), src/quality.cpp T[0] (ratio 1.75, shown 1.25, drawn .52), web/tier.js (decide)
- **Change:** Telephones start with 30 as the goal (want = 1) instead of trying for 60 with fewer pixels. For those whose trial is quick, a second line of numbers: ratio 2.25, shown 1.75, drawn .8 million pixels. The pilot already goes up to every shown pixel when there is time.
- **Effect:** RECKONED for 393 x 852 at 3: 884 x 1917 shown instead of 688 x 1491 (75 % of the screen's own lines instead of 58), 548 x 1188 drawn instead of 426 x 924. Steadier pictures and less heat (estimate). Costs 20 MB more of targets.
- **Evidence:** hold.cpp and quality.cpp read; the picture sizes come from shownScale() and resize().
- **Proof:** ?fps=1 on the two telephones for ten minutes: 95 of 100 pictures within 40 ms, no drop after warming up. Crops at both sizes side by side.
- **Risk:** On a card that cannot hold 30 with more pixels hold.cpp takes them back; that way is only tried with made-up devices (--holdtest). Nothing changes for computers if it hangs on tier 0 and a telephone.
- **Cost to the picture:** none; sharper
- **Hours:** 4

#### phones 4. The first picture waits only for what an upright telephone sees, plain versions first

- **Where:** tools/web_build.sh:26 (gate_view), src/nearby.cpp:80,90-135 (needed(), stepNearby), src/main.cpp web_step (last == 1), tools/web_bundle.py:131 (gate)
- **Change:** For tier 0 make the gate list from an upright view of about 430 x 930 where one enters. List the lightest version of each needed thing first and wait only for those; showThing() already shows a coarser version until the finer one has come. Finer versions follow while the visitor types a name. Put the pieces the list needs into packs of their own again.
- **Effect:** ESTIMATE: 42.8 MB of the wait becomes 8 to 10. On a line of 30 Mbit/s that is about nine seconds sooner in.
- **Evidence:** 273 files, 42.8 MB packed, 59.9 unpacked (measured), against 19.0 MB found needed on 26 December. The view for the list is three times as wide as an upright telephone's.
- **Proof:** The first picture and those 2, 5 and 10 seconds later at 390 x 844 against the finished one; the list `lacks` (web_lacks) empty after some seconds; MB counted by the page.
- **Risk:** Who enters quickly sees plainer trees and railings near by for some seconds. Who holds the telephone sideways, or enters where they last stood, waits a little for the sides.
- **Cost to the picture:** none after some seconds; plainer versions near the gate for whoever enters at once
- **Hours:** 8

#### phones 5. The world's own blocks in two halves: round the start now, the rest while walking; pictures small first

- **Where:** src/cook.cpp (Cook::block for world, walk, maps, life, people; lates()), src/sight.cpp (seen.blk), src/render.cpp loadLayers, tools/web_bundle.py (base, pictures, cooked), web/loader.js boot
- **Change:** Late at tier 0: nav.bin (only for logged-out characters and passers-by), mirror map, plants, the ground and squares of sight beyond 200 m, clothes other than one's own, pictures of people. Collision before entering for 90 m instead of 220. Pictures of materials come 256 wide first (TEXTURE_BASE_LEVEL 1), and the full level follows layer by layer (loadLayerBit does that already). The rest packed with brotli and unpacked in the helper. Sounds and the light of far hours only when asked for.
- **Effect:** ESTIMATE, with proposal 4: 104 MB before entering becomes about 32, with brotli about 28. Fetched in a short visit about 100 MB instead of 240 to 280 (those two were measured on 26 December).
- **Evidence:** Sizes of each block read in world.json; COOKLIST in next/g/cook0.log gives their parts (copies and ground index 8.0 MB, paving 4.9, mirror 3.9, crowns 3.0, unpacked). Brotli ratio measured on four blocks.
- **Proof:** MB counted by the page at tier 0; walks over the seams between the two halves; the pictures of proposal 4; --walk on the tier's floor near the gate; both other tiers byte for byte as before.
- **Risk:** The largest change here: each block has readers that expect all of it (the ground under others, places where somebody woke up far from the gate). No browser unpacks brotli by itself everywhere, so the helper needs a small decoder.
- **Cost to the picture:** softer surfaces close by for the first seconds; none afterwards
- **Hours:** 20

#### phones 6. The page's memory: copies and floors only round the walker, and one large step instead of nineteen

- **Where:** src/cook.cpp walkNear (IN 230, OUT 290), copies0 to copies3 and Renderer::group, src/world.h:59 (Inst, 40 bytes), src/online.cpp:193 (Others::begin, nav.bin), src/main.cpp web_start
- **Change:** (a) Cook the copies by squares of 128 m instead of by kind, and keep only those within reach of the walker. (b) Floors and walls as trees within 120 m on telephones. (c) The map for offline characters by tiles. (d) At the start of web_start take and give back about 300 MB in one go, so that the memory grows once.
- **Effect:** ESTIMATE: heap in use from 315 to 402 MB down to about 210 to 290. With the script's own 60 MB the page then stays under 400. (d) saves the moments in which a browser that copies on growth holds the old and the new memory at once; I could not check whether Safari does.
- **Evidence:** Large blocks counted on 26 December: copies 75 MB, collision 67, nav 19, grass 17. Nineteen growths read in the logs.
- **Proof:** realm.js at the gate, after five places, in two rooms: heap taken and in use. ONLINETEST for the paths of logged-out characters, --walk for the floors, a run of two minutes at full speed without a missing floor.
- **Risk:** Birds, name tags and sounds ask farther than 120 m and get no wall there. Everybody must compute the same paths for logged-out characters. (d) is half an hour of work and can go first.
- **Cost to the picture:** none
- **Hours:** 14

#### phones 7. On the card, four small steps for tier 0 only

- **Where:** src/skyline.cpp and Cook::late (far city), src/render.cpp:423 (mirror map) with src/cook.cpp thinned(), src/render.cpp:396 (twins), src/distant.cpp:98 (r.hh)
- **Change:** (a) No far city. (b) Mirror map at half the lines. (c) Two sun maps there twice instead of four, as at High. (d) The steps of the far squares by the lines drawn, not shown: today an upright telephone with 1491 shown lines asks for finer far squares than a laptop with 1080, though it draws only 924.
- **Effect:** (a) 40 MB and 5.9 MB of download, measured by the owner's side before. (b) 20 MB, reckoned. (c) 6.6 MB with 16 bits, reckoned. (d) 30 to 50 MB, estimate. Together about 100 to 115 MB, and fewer triangles.
- **Evidence:** Far city: scratchpad/interiors/MERGE_NOTES.md lines 321 and 343, seen in 0, .04 and 2.65 % of the points in three views on foot. Mirror 13.5 + 6.8 + 6.8 MB in w_a0.log. The change-over at 125 and 342 m would move to 78 and 212 (reckoned from distant.cpp).
- **Proof:** cardall at the 11 places before and after; the same views at telephone size, compared at 100 %, with the river views for (a).
- **Risk:** Low for each, and each can be put back alone. (d) must also be right in landscape and through the zoom.
- **Cost to the picture:** (a) the far shore from Riverside Drive is empty; (b) softer mirror pictures in windows; (c) sun shadows beyond 25 m move in small steps; (d) far edges off by up to one shown pixel
- **Hours:** 8

#### phones 8. What is still missing for thumbs, and a page that is put away and comes back

- **Where:** web/touch.js, web/index.html, web/style.css, web/app.js (afresh, stopped), web/again.js, src/main.cpp:274 (fov), src/main.cpp:316 (map), web/day.js
- **Change:** (a) Upright: open the view to about 80 degrees of height. Today it is 62, which leaves 31 across, a telephoto lens; then 42. (b) Keep the screen awake while walking (Wake Lock), asked for again on return. (c) Losing the card while hidden must not count against the two new beginnings in half an hour. (d) On Android the keyboard now shrinks the canvas, so every target is made anew: use overlays-content for the viewport; chat.js already lifts the bar. (e) Buttons for the map (only key M), nearer (only U or the right button) and crouch. (f) A home-screen manifest and icon, for the full height on iPhones. (g) Words that say "computer" and "graphics card" to somebody with a telephone; one line with the MB before fetching on a mobile line.
- **Effect:** The difference between "it runs" and "it can be played". (d) also takes away a hitch each time the chat opens (not measured).
- **Evidence:** grep finds no wakeLock, manifest, fullscreen or orientation in web/*.js and index.html. The viewport line has interactive-widget=resizes-content, and #canvas is fixed at 100 %. again.js: MOST = 2.
- **Proof:** web/test/ui.mjs at 390 x 844 and 844 x 390 for buttons that overlap. By hand on both telephones: screen on for five minutes, app switched ten times, a call taken, chat opened and closed, turned round.
- **Risk:** A wider view shows more, so more triangles and pieces; measure together with proposal 3. Safari on iPhones may not honour every one of these; that is only known on the device.
- **Cost to the picture:** none; more of the campus in view
- **Hours:** 10

#### phones 9. Surfaces packed for the card beside the page, not on it

- **Where:** web/loader-worker.js, src/render.cpp loadLayers and blockRow, src/blocks4.cpp
- **Change:** The helper that already unpacks each picture also packs it into ETC2 (or DXT on computers) with a small wasm of blocks4.cpp and hands over finished blocks. The engine only sends them.
- **Effect:** ESTIMATE: several seconds less at the start on a telephone, some on every computer, and no unpacked pictures in the engine's heap. The step that contains this work took from second 7 to 21 at tier 0 and 7 to 31 at tier 1 on this server, together with other work, so the true share has to be timed first.
- **Evidence:** w_p0.log and w_z1.log ("Weathering brick and stone"). At tier 0 about 205 layers of 512 with small levels are packed in the page's own thread (render.cpp:246-282).
- **Proof:** Time from "in" of startLog before and after on the M5 and a telephone; the blocks must be the same bytes as today.
- **Risk:** Shine of the paving layer (keepGloss) and masks of birds have special ways that must come along. Two copies of the packer to keep alike, unless both are built from one file.
- **Cost to the picture:** none, the same bytes
- **Hours:** 8

#### phones 10. Second round on the card: ASTC, people's clothes on demand, the paving round the walker

- **Where:** src/render.cpp loadLayers and packedForm, tools/web_bundle.py pictures(), src/person.cpp loadPeople, src/cook.cpp paveArk, shaders/paving.glsl
- **Change:** (a) Pictures as ASTC 6 x 6 made at home (3.56 bits a dot instead of 8). (b) Only the clothes that somebody near by wears lie on the card, by a small table from layer to place. (c) The paving map keeps about 2000 tiles round the walker instead of all.
- **Effect:** RECKONED: (a) 54 MB less, but some 15 to 20 MB more to fetch, after entering. (b) about 8 MB on top of it. (c) about 16 MB.
- **Evidence:** Layers and sizes in w_a0.log; paving map 880 x 3030 of 8 bytes.
- **Proof:** cardall and realm.js before and after; close views of stone, brick, bark and faces at 100 % against today's ETC2.
- **Risk:** ASTC is not on every Android telephone, so ETC2 stays as the second way: two sets of files. Do it only if the probe says that the card is what ends the page.
- **Cost to the picture:** none to slight, by the comparison; ASTC 6 x 6 should be nearer to the source than ETC2 for colours
- **Hours:** 24

#### phones 11. Open in stages, tablets with the telephone's world and more pixels

- **Where:** tools/publish.py (--phones-later, phones), web/gate.js, web/config.js, web/tier.js:18-34 (deviceTier, most)
- **Change:** Stage 1: tiers 0, 1, 2 with --phones-later, so that telephones get the "Try anyway" link and their reports come in. Stage 2: open to telephones that pass a short trial. Stage 3: everybody. Tablets: today a known name gives an iPad tier 1, which is 440 to 470 MB of buffers and 840 to 865 of textures; give them the tier 0 world with ratio 2 and more drawn pixels first.
- **Effect:** Real numbers from real visitors within a day, without a bad first visit for everybody else.
- **Evidence:** tier.js: a tablet whose card is called Apple gets tier 1. Memory of tier 1 read in scratchpad/live/mem_new.log, 27 December.
- **Proof:** Share of starts that reach "walk" per device in /api/checks; open the next stage at 95 % and more.
- **Risk:** Some 700 MB more of files on the host for the third tier. A browser that hides its kind is still judged as a computer.
- **Cost to the picture:** none for telephones and computers; tablets lose reflections and some relief against tier 1
- **Hours:** 4

### Critic on this area

- 1. Private address with a telephone world and a memory probe: **yes**. No telephone has ever run this, so every limit is a guess. Measured: the last telephone world needs 103.8 MB before one enters, and only 1.5 GB of the disk are free, so room must be made before it can be cooked. The probe page itself can go up without that.
- 2. Shadow maps with 16 bits, each near map with its own range: **partly**. The memory is reckoned rightly (91.8, 234.9 and 453.0 MB, I get the same). 16 bits were tried up to tier 1 (448ef1836) and taken back the same day (e4f6063ee); the ranges of their own are new. 'A texel is 13 cm and more' holds for telephones only: the third map has 8.8 cm at Standard and 6.5 cm at High, against steps of 3.7 cm. It may need a range of its own too. Worth trying, picture by picture.
- 3. Thirty even pictures, time saved goes into pixels: **partly**. The sizes reckon out (688 x 1491 to 884 x 1917). An even 30 is sound. Spending 20 MB more on the card and more heat before the probe has said what a telephone holds is not. Same function as frame 3: one change, not two.
- 4. The first picture waits only for what an upright telephone sees, plain versions first: **partly**. The list from an upright view costs nothing and should come. Plain versions first show plainer trees near the gate to whoever enters at once: against the rule. 8 to 10 MB is an estimate.
- 5. The world's blocks in two halves, pictures small first: **partly**. Nothing in it is wrong by my reading, but it is the largest change of all, soft surfaces included, for devices that are locked out today. After the probe.
- 6. The page's memory round the walker, one large step at the start: **partly**. The growth in small steps is read rightly (web_build.sh). That Safari copies everything at each step is a guess. Taking the memory once is half an hour and can go along at any time; the rest after the probe.
- 7. On the card, four small steps for tier 0: **partly**. (a) No far city was looked at on 26 December for both owners, with the advice to keep it (MERGE_NOTES, 22:07); an empty shore costs the picture. (b) and (c) cost it a little. Only (d), far squares by the lines that are really drawn, is clean.
- 8. What is missing for thumbs, and a page that comes back: **yes**. Read: no wake lock and no manifest in web/, and the viewport line lets the keyboard shrink the canvas. Needed before the door opens for telephones, not before the probe.
- 9. Surfaces packed beside the page: **yes**. The same as load 5. Do it once for BC and ETC2 together.
- 10. ASTC, clothes on demand, paving round the walker: **no**. Not now: a second set of files, 15 to 20 MB more to fetch and 24 hours, for a limit nobody has measured.
- 11. Open in stages: **yes**. publish.sh has --phones-later with the link 'Try anyway' already (docs/HOSTING.md). It needs the telephone world first.

### Unknown

- At how many MB an iPhone ends a tab or takes the graphics away. I know no figure that I could prove here, and I looked nothing up outside, as asked. The limits differ by model, and the graphics may be counted in a process of their own
- Whether Safari on iPhones offers EXT_color_buffer_float or only the half-float one. Both ways are in the code; the second has not been seen in a picture of the packed world as far as the notes tell
- Whether Safari copies the whole wasm memory at each growth on telephones. If it does, today's nineteen steps are the most likely cause of a sudden end
- The speed on any telephone: milliseconds of card or page, heat, how long the programs compile on Adreno and Mali. The 1.6 to 5.4 million triangles a picture are a worry for a middle Android telephone, where I expect this to be the limit rather than memory
- Memory of tier 0 on the card with today's code. The 50 MB for the running day is reckoned from the source, not measured
- How much of the 42.8 MB at the gate is truly seen at tier 0 today: the count of 26 December has to be repeated on the new cook
- How long packing the pictures takes in the page: only a step that also holds other work was timed
- Why Avery's room was not ready after 120 seconds at tier 0 on 26 December (next/g/ph.log). The notes later say it is late at Standard too; I found no proof of a cure for tier 0
- Whether the engine's own sound comes back on an iPhone after a call or a change of app: the library wakes it at a touch, not tried

## FRAME

Commit 4d1eb81e6. READ = from notes, docs or code; MEASURED = counted here from existing logs; ESTIMATE = marked so. Nothing was run and nothing was looked up outside.

**The only real browser reports are from one Mac M5; pixels are not what holds it back.**
- READ: Standard, Chrome, steady 33.4 ms a picture, with all detail left out and only 964 x 549 drawn. High averages 25 pictures a second at 1058 x 602.
- READ: in Firefox the page itself worked 5.0 ms while pictures came every 34 ms. The native program does 2.7 million pixels on the same Mac in 20 to 30 ms.
- MEASURED with the formula in web/tier.js and that Mac's trial numbers: Standard with all its pixels should take about 10.5 ms. More than 15 ms sit in the browser's graphics process.
- I found no numbers from integrated graphics, from a Windows gaming PC or from Safari.

**What a pass costs** (READ, main:docs/TECHNICAL.md, RTX 4000 Ada, 2560 x 1600, Low Plaza in summer, 11.8 ms in all):
- shadows 1.33, still world 3.84 (3.2 of it the surface shader), things 1.59 (1.1 shader)
- shade 1.00, light 2.52, mirrors .32, smoothing .39
- The same card at 1600 x 900: 6.74 ms.
- ESTIMATE from these two: about 4 ms do not hang on pixels, plus 1.85 ms for each million pixels. At Standard's 1.15 million some two thirds would be corners, shadows and draws.

**Page thread** (READ, docs/ONLINE.md:364, slow machine without a card): Standard 7.9 to 12.8 ms, High 14.4 to 24.1. WebGL calls were 6 to 9 % of it at Standard; the rest is our own C++, mostly the lists.

**Draws are growing.** MEASURED from logs of web/test/draws.mjs without multi draw, as in a browser that lacks it (a 320 x 180 window, so rather a lower bound):
- Standard: 1,696 calls a picture in the version of 27 December, 2,198 in the one going live (+30 %).
- High: 2,283 and 2,571 (+13 %).

**Upscaling is already there.**
- Standard draws 70 % of each side (49 % of the pixels), and taa.frag (UP) gathers them at full size with jitter, kept picture and sharpening.
- ESTIMATE from the table: at High, 67 % a side would save about 4.5 of 11.8 ms, 50 % about 6. hold.cpp already goes there by itself when the card is what is slow.
- A new upscaler would bring little. What is missing is the last step to the full pixels of a Retina screen.

### Numbers

- M5, Standard, Chrome: 33.4 ms a picture steady, all detail left out, 964 x 549 drawn; High: average 25 a second, slowest 1 % 10 (READ, MERGE_NOTES 17:56/17:57, COORDINATION 26 Dec 18:00)
- M5, Firefox, in flight: page 5.0 ms, 29 pictures a second, 686 draws, 1.99 million triangles, 512 x 292 drawn (READ, COORDINATION 26 Dec 22:06)
- M5 by our own cost formula (web/tier.js:77-82, trial 4766 / 635 / 719): Standard 6.1 + 4.0 + .4 = 10.5 ms, High 20.2 + 10.1 + .9 = 31 ms (MEASURED by formula; docs say its weights are not confirmed)
- RTX 4000 Ada at 2560 x 1600: 10.6 to 12.8 ms over six walks, surface shaders the largest item; at 1600 x 900 6.74 ms for all passes (READ)
- Single draw calls a picture: Standard 1,696 -> 2,198, High 2,283 -> 2,571 from the version of 27 Dec to the one going live (MEASURED from live/draws.log and live/n8_draws1/2.log, five places, about three pictures each)
- Draws at the gate at Standard as the engine counts them: 631 to 748 on 26 Dec, about 1,100 on 27 Dec, 1,127 to 1,724 on 28 Dec (READ from visit logs; canvas sizes differ)
- Windows' small programs against the ordinary ones, things only: +6 to +25 % triangles and +26 to +41 % draws over eight views (MEASURED from rel/hot/join n1/s1, n2/s2); the repeats of the still world are not counted anywhere
- Running sun: 170,000 triangles a picture at Standard and 420,000 at High at 60 a second, twice that at 30, redrawn for good since the short day (READ, src/sunmaps.cpp:29, RUNS)
- Sky of the short day: a full pass and all mip levels every third picture; 2048 x 512 at Standard, 4096 x 1024 at High (READ, src/daylight.cpp:220-232). At .0057 rad a second the clouds need about half a second for one texel (reckoned from kSail)
- Even 30 on other screens: `rest` waits 30.5 ms, so 75 and 100 Hz screens get 25 pictures a second, 144 Hz 28.8, 165 Hz 27.5 (reckoned from src/hold.cpp:89)
- Light pass without lamps and sun: 14 to 21 % quicker natively by day; in browsers not at all (READ, main:docs/TECHNICAL.md, 'Light by the hour')
- Stains: all 63,216 triangles of the map drawn in every picture, blended into three targets in a browser (READ, world2.log 189,648 indices; src/render.cpp:674-683)

### Targets

- M5, Standard, all four places of the test: 60 pictures a second, middle under 17 ms, slowest 1 % under 34 ms, nothing left out, at least 84 % of the lines; today 30 with everything left out
- M5, High: an even 40 at least with all of the tier's pixels; 60 where the view is light
- Integrated graphics of the last five years, Standard: an even 40 to 60 at 1080p with at most one step of detail left out; first numbers within a week (proposal 2)
- Gaming PC, High, 1440p: at the screen's own beat or an even half of it, with time to spare going into pixels and reach
- Every place: no gap over 50 ms once the first 20 seconds are over; a step of the governor costs at most one late picture
- Draw calls: at most 1,500 a picture at Standard and 1,900 at High without multi draw (2,198 and 2,571 now); a landing may not add more than 3 %
- Page thread on our slow machine: under 8 ms at Standard and under 14 at High at the four places
- Every saving marked 'none' is proven equal to the bit at tests/views.txt; the others by pairs judged blind

### Proposals

#### frame 1. Macs: let the first corner of a triangle count, as on Windows already

- **Where:** src/quality.cpp webCan(), src/shares.cpp firstCorner/turnTriangles, src/nearby.cpp:106,130,140, src/distant.cpp:66,80, src/lists.cpp:199,209, src/render.cpp drawStill
- **Change:** Material and copy number go to the pixels as `flat` values, which WebGL takes from the last corner. Metal knows only the first. As I know ANGLE, it then writes a new list of corners with a small compute job for EVERY such draw. The remedy (WEBGL_provoking_vertex and turned triangles) is in our code, but only behind gCan.shares, so on Windows alone. Give it a flag of its own, gCan.first = the extension is there, and use it on every browser. Programs whose flat values are the same at all three corners (people, cover, letters, birds, dogs) need no turning: they can simply be drawn with the first corner counting, which also spares Windows their geometry shaders. Skyline, cores, chapel and stains take the value from single corners: leave them on the last corner, or turn them too.
- **Effect:** ESTIMATE: M5 at Standard from 33 ms to under 20 if this is the cause, nothing if it is not. I hold it for more likely than not, because it fits all we know: page 5 ms, pixels do not matter, Chrome and Firefox alike. Windows: fewer geometry shaders for people and plants, not measured.
- **Evidence:** Code read: `if (gCan.shares) firstCorner(true)` in lists.cpp:199 and turnTriangles behind gCan.shares at every place; `flat` in gbuffer.vert:75-82 and some 20 other shaders. Commit fe03ec6a4 describes the same on Direct3D. That Metal rewrites the corners is my knowledge of ANGLE; I have not looked it up, as nothing was to leave this machine.
- **Proof:** Natively with glProvokingVertex: tests/views.txt with and without, pictures equal to the bit. In Chromium pretend the extension. Then `?check=1` on the M5 before and after, same browser.
- **Risk:** A mesh that is not turned shows the material of the wrong corner: patches of wrong stone. sortSquare and shareSquare must read the material before the turning. Without the extension everything stays as it is.
- **Cost to the picture:** none
- **Hours:** 6

#### frame 2. A test that says what each pass costs on any device

- **Where:** src/check.cpp, web/check.js, web/test/check.mjs, server/src/check.js; the switches SKIP_* in src/meter.h are already read in Renderer::frame
- **Change:** `?check=2`: at each of the four places draw some pictures, wait after each until the card is done (webDone), then leave out one pass after the other (shadows, still world, things, shade, reflections, light, mirrors, glass, smoothing, camera). Also once with half the triangles and once with a quarter of the pixels. Works without a clock in the card, so in Safari and Firefox too. Add the screen's beat and whether multi draw and the first corner are there. As a second list try the switches that were judged on the RTX only: early 0/1, nearfirst, order, slim.
- **Effect:** No ms by itself. It decides 1, 5, 6, 7 and 9 instead of guesses, and it is the only way to numbers from Intel, AMD and Windows.
- **Evidence:** All timings by pass come from one RTX 4000 Ada in the native program. The M5 sent only totals. docs/ONLINE.md says that WEIGHT in web/tier.js rests on two hints.
- **Proof:** The sum of the passes comes to within 15 % of the whole picture; the same test on this machine with the processor drawing gives the known shares.
- **Risk:** Waiting for the card after each picture breaks the overlap of page and card: the numbers count beside each other, not as a frame rate. The server takes a new form of report: page and server together.
- **Cost to the picture:** none
- **Hours:** 10

#### frame 3. Pace by the screen's own beat: 40, 48 or 50 instead of 30, and evenly above 60

- **Where:** src/hold.cpp: Auto::next, rest(), before(); web/start.js or web/loader.js for the measured beat
- **Change:** Measure the interval of requestAnimationFrame at the door, with nothing drawn, and hand it to the engine. The goal is then a whole number of beats: 60 Hz: 60, 30; 75: 75, 37.5; 100: 100, 50, 33; 120: 120, 60, 40, 30; 144: 144, 72, 48, 36; 165: 82, 55, 41. `rest` lets a picture pass after n beats less half a beat instead of 30.5 ms. On screens of 100 Hz and more the step to 48, 50 or 40 comes before detail is taken out. Where the browser itself gives only 30 (energy saver, low power mode) that is the top, and nothing is taken out for a goal that cannot be reached.
- **Effect:** M5 with a 120 Hz screen: 40 instead of 30 pictures a second if the true cost lies under 25 ms (ESTIMATE; we know only that it is between 17 and 33). 75 and 100 Hz screens: 37.5 or 33 to 50 instead of 25 (reckoned). Gaming PCs: no more 7 and 14 ms by turns.
- **Evidence:** src/hold.cpp:89 `if (now - drawn < .0305) return true`; goals 60 and 30 only; late is 1.3 x 16.7 ms.
- **Proof:** `--holdtest` with the beat as one more number: each made-up device at 60, 75, 100, 120, 144 and 165 Hz; no more than 6 changes in two minutes, late under 3 %.
- **Risk:** A beat measured while the page loads is too long: take the shortest that repeats, and measure again when the window changes screens. A screen with a changing beat is treated as its fastest.
- **Cost to the picture:** none; less detail is taken out than today
- **Hours:** 10

#### frame 4. A change of resolution without waiting for the card

- **Where:** src/render.cpp:219 Renderer::fbo, :547 frameTargets; src/hold.cpp:9 rescale
- **Change:** Every step of the governor makes some eight framebuffers anew and asks glCheckFramebufferStatus for each. In a browser that question waits until the graphics process has worked off everything before it. Ask only the first time a format is used, natively always.
- **Effect:** ESTIMATE: one to two pictures (15 to 60 ms) less stall at each step up or down, worst in the first minute and after every fast stretch.
- **Evidence:** Code read: the check stands unguarded in fbo(). How long it waits in Chrome and Firefox is my knowledge of them, not measured.
- **Proof:** Playwright trace of a walk with forced steps (`web_share`, hold): the longest gap round a step before and after.
- **Risk:** A framebuffer that is refused would go unnoticed: therefore the first one of each kind is still asked.
- **Cost to the picture:** none
- **Hours:** 2

#### frame 5. Join neighbouring runs: far fewer single draws

- **Where:** src/render.cpp:372-382 (GAP), :664-666 (show), src/lists.cpp drawRuns, src/sunmaps.cpp keptLists, src/render.h Runs::add
- **Change:** Drawing a few hidden triangles between two runs is switched off for every cooked world (`!squares ? GAP : 0`). Allow it within one cell and one slab: up to 256 triangles where multi draw is there, up to about 1,500 where it is not (Firefox). The same in the shadow maps, where the scissor cuts what lies outside.
- **Effect:** ESTIMATE: 20 to 40 % fewer draws of the still world, so 200 to 500 of about 2,200 calls a picture. At 3 to 8 us a call in the browser's graphics process that is 1 to 3 ms on Macs, Windows and Firefox.
- **Evidence:** MEASURED 1,696 -> 2,198 calls at Standard, +30 % in a day. The comment at GAP says the same: a few hidden triangles cost less than a draw.
- **Proof:** web/test/draws.mjs before and after (calls); `--shots` equal to the bit; triangles may rise by 3 % at most.
- **Risk:** Indices between two runs may belong to a square that has been given back: join only within one Spot. In the order of drawing nothing changes, so surfaces in one plane stay right.
- **Cost to the picture:** none
- **Hours:** 6

#### frame 6. Windows: draw every triangle of the still world once

- **Where:** src/nearby.cpp:64 sortSquare, src/shares.cpp shareSquare/shareStill, src/distant.cpp:60-81 (small), shaders/gbuffer.frag:357
- **Change:** Today each of the 18 small programs draws whole runs and throws away the pixels of all others with `discard`, after the slopes and borders have been worked out. sortSquare already sorts the triangles of a run into parts by class. Sort them by share as well (in their old order within a share), and let each program draw only its own parts. Program 11 (what creeps over its neighbours) also gets the ground of those runs, as now. Later the same for things.
- **Effect:** ESTIMATE: the pass 'still world' 1.3 to 2 times quicker on Windows; it is the largest pass (3.8 of 11.8 ms on the RTX). For things, sorting would take back the measured +6 to +25 % triangles and +26 to +41 % draws.
- **Evidence:** Code read: shareStill adds every run once for each share it has something of; the discard stands at gbuffer.frag:357 behind edgesAt. stats[0] counts each run once, so no log shows the repeats.
- **Proof:** ES=1 SHARES=1 natively (without ES=1 the small programs do not compile, and all walls are black): pictures equal to the bit at tiers 1 and 2; count triangles really handed over before and after; tools/d3d/run.sh.
- **Risk:** A border where grass covers paving: the ground must still reach program 11. Sorting costs time when a square comes in (some tenths of a ms) and one part record for each share.
- **Cost to the picture:** none
- **Hours:** 14

#### frame 7. Light without lamps by day, and without sun when it is grey, in browsers too

- **Where:** src/render.cpp buildLight/lightAt/lightFor and src/warm.cpp (in main and claude/interact-1, native only)
- **Change:** The native program has three shorter forms of the light pass (LAMPLESS, SUNLESS). Make them in browsers too: first on Macs and Linux, taken in from KHR_parallel_shader_compile while one already walks, the whole program until then. On Windows only once the campus stands still for the compiler, because each costs it many seconds. In the short day ask for the next hour's form a minute ahead (Daylight::future).
- **Effect:** 14 to 21 % of the light pass (READ, RTX). ESTIMATE: .3 to .6 ms on an M5 at Standard, 1 ms at High, about 1 ms on integrated graphics at Standard.
- **Evidence:** main:docs/TECHNICAL.md: 'in browsers not at all'; table: Low Plaza 3.10 -> 2.52, South Lawn 2.22 -> 1.75, Broadway 2.64 -> 2.22 ms (with the smaller box for people in it).
- **Proof:** ONEHOUR=1 natively against without: equal to the bit, as already shown there; in Chromium the same at two hours.
- **Risk:** A longer start if they are made before one enters: they must not be. Dusk, with lamps and sun together, needs the whole program at hand.
- **Cost to the picture:** none
- **Hours:** 6

#### frame 8. The sky of the short day: laid every ninth picture instead of every third

- **Where:** src/daylight.cpp:225 (`tickNo % 3 == 0`) and Daylight::lay
- **Change:** Two skies are laid over one another into a picture of 2048 x 512 or 4096 x 1024 numbers, with all mip levels, every third picture. Do it by time, not by count: every 150 ms, or as soon as the clouds have moved a quarter of a texel. Better still in strips over several pictures, the mip levels last.
- **Effect:** A load that comes in every third picture alone. ESTIMATE for that picture: M5 .5 ms at Standard, 1 to 2 at High; integrated graphics 1 to 2 ms at Standard. On the average a third of it stays.
- **Evidence:** Code read; kSail = .0051, .0026 a second, so one texel takes about half a second.
- **Proof:** Film of 20 s of sky at noon and at dusk, both ways, difference by picture under 1 of 255; judged blind.
- **Risk:** At sunset colours change quickest: there let time or change decide, whichever comes first. The mirrored sky in windows uses the same picture.
- **Cost to the picture:** none that can be seen; clouds move in steps of a fraction of a texel
- **Hours:** 3

#### frame 9. Shadow maps: the running sun gives way with the rest, far movers every second picture

- **Where:** src/sunmaps.cpp: RUNS and `usual` in keptLists, `again[g]`
- **Change:** What hold.cpp leaves out does not touch the redrawing for the moving sun: a slow card still gets 170,000 to 340,000 triangles a picture for it. Tie RUNS to gQ.tileEvery, with longer steps of the sun for maps 2 and 3 only. The layers of what moves beyond 80 m (maps 3 and 4) are drawn anew in every picture at Standard and High: every second one does, unless a car drives quickly there.
- **Effect:** ESTIMATE: 10 % of the triangles and 50 to 150 draws a picture at Standard; 1 ms on integrated graphics, .3 on an M5.
- **Evidence:** READ: RUNS 60e3, 170e3, 420e3; `usual` hangs on tier and speed alone; nearEvery is 1 at tiers 1 and 2; a texel of map 3 is .3 m, a walker does 2 cm a picture.
- **Proof:** KEPTSTAT=1 for the counts; films of an avenue with cars and of the shadow of Low over ten seconds, before and after.
- **Risk:** Shadows of cars that swim by a few pixels: hence the exception. Steps of the sun beyond half a degree would show as two edges.
- **Cost to the picture:** where detail is left out anyway: edges of far shadows a little softer; else none
- **Hours:** 5

#### frame 10. Stains and clear glass by squares, and stains into one target

- **Where:** src/render.cpp:541-542 (uploadWorld), :674-683 (stains), :700 (glass); src/cook.cpp for their order
- **Change:** All 63,216 triangles of stains and 13,322 of glass are drawn in every picture, wherever one stands, glass twice (on Windows five times). Sort them by cells of 64 m when they are cooked and draw the cells in sight as runs. For stains use OES_draw_buffers_indexed where it is there, so that only the colour is blended, as natively.
- **Effect:** ESTIMATE: .1 to .2 ms on an M5, .3 to .6 on integrated graphics.
- **Evidence:** READ: world2.log: stain_i 189,648, glass_i 39,966 indices; the comment in render.cpp says that a browser multiplies the other two targets by one.
- **Proof:** Pictures equal to the bit at tests/views.txt; triangle count of the pass before and after.
- **Risk:** Panes are switched off and on by their place in the buffer when a room opens (inside.cpp panes): those places move with the new order.
- **Cost to the picture:** none
- **Hours:** 5

#### frame 11. Page thread: whole-program optimisation, and the horizon at High after a step

- **Where:** tools/web_build.sh:12,16; src/occlude.cpp:101 (switch `step`)
- **Change:** Build the engine with -flto and compare. At High the horizon is worked out for every picture while one moves; the switch for 'after 15 cm' exists and is off because a few points at edges of houses can be missing. Make the horizon for that step lower by what 15 cm can uncover, so that it can only draw more, never less, and switch it on in browsers. On a quiet machine also look for the single long ways of passers-by (up to 9 to 16 ms in loaded test runs).
- **Effect:** ESTIMATE: 3 to 8 % of the page's time from the compiler; at High 1 to 3 ms a picture on a slow laptop from the horizon.
- **Evidence:** READ: High 14.4 to 24.1 ms of page time at the four places; no -flto in the build; clockSearch works in units of 500 and by the clock, so the long ones may be only our busy machine.
- **Proof:** COUNTWALK=1 LISTCHECK=1: no thing missing from any list along the walks, only more; profile of web/test/first.mjs.
- **Risk:** -flto needs more memory to link and can uncover undefined behaviour: the whole quick list must run again.
- **Cost to the picture:** none
- **Hours:** 7

#### frame 12. Where the time goes: full sharpness on Retina and 4K screens

- **Where:** src/quality.cpp shownScale, src/render.cpp resize and the last pass, shaders/post.frag, src/main.cpp webSize
- **Change:** At Standard at most 2.4 million pixels are shown. A 14 inch Mac has 5.9: the browser stretches the picture 1.57 times each way, softly. Make the canvas as fine as the screen (at most 6 million pixels), and let the last pass enlarge the finished picture along its edges (in the manner of FSR 1) with the sharpening behind it. All else keeps its size. Tags and letters of the engine become sharp too. On only when 1 to 7 have won the time, and off again by hold.cpp first of all.
- **Effect:** Visibly sharper picture on every Mac, most new laptops and 4K screens. ESTIMATE: .6 to 1 ms on an M5, 40 to 70 MB on the card.
- **Evidence:** READ: shown = 2.4 at Standard (quality.cpp T); MEASURED for 1512 x 982 at 2: 1,922 x 1,248 shown of 3,024 x 1,964.
- **Proof:** Pairs at the size of the screen from tests/views.txt, judged blind; error against a picture drawn with all pixels, at rest and walking.
- **Risk:** Halos at twigs before the sky and at lettering; grain must be added after the enlarging. On integrated graphics it stays off.
- **Cost to the picture:** none; it gains
- **Hours:** 10

### Critic on this area

- 1. Macs: the first corner of a triangle counts: **partly**. Read: the remedy is used only where gCan.shares is set, so on Windows. The trial's own load of triangles has no flat value (web/tier.js), so the 10.5 ms could never have shown this cost. '33 to under 20 ms' is not carried by anything: 33 is the pace that hold.cpp keeps, and the true cost is only known to lie between 17 and 33. Before the six hours: one hour for a test page that draws the same triangles with a flat value from the last and from the first corner, opened once on the M5.
- 2. A test that says what each pass costs on any device: **yes**. The only way to numbers from Intel, AMD, Windows and Safari. The present form has page and card ms, not passes. First read what the server already holds.
- 3. Pace by the screen's own beat: **yes**. Reckoned again from hold.cpp's 30.5 ms: 75 and 100 Hz screens get 25 pictures a second, 144 Hz 28.8, 165 Hz 27.5. The small part, an even 30 or more on every screen, is one or two hours. The full set of steps needs --holdtest.
- 4. A change of resolution without waiting for the card: **yes**. Read: Renderer::fbo asks glCheckFramebufferStatus each time. How long that waits is an estimate, but it is two hours without risk to the picture.
- 5. Join neighbouring runs: **partly**. Read: GAP is switched off for every cooked world. The rise is right (1,696 to 2,198 calls at Standard, 2,283 to 2,571 at High; the new sums reckoned again). It does nothing on Windows, where shareStill draws. The gain is an estimate.
- 6. Windows: every triangle of the still world once: **yes**. Read: shareStill adds a whole run once for each share it holds, and gbuffer.frag:357 throws the other pixels away after the borders are worked out. '1.3 to 2 times quicker' is an estimate. It comes after 1, because both rewrite the same order of triangles.
- 7. Light without lamps by day, in browsers too: **partly**. The 14 to 21 % are read rightly, from one card. In a browser it is .3 to 1 ms by estimate and means more programs, which is the wrong way on Windows. Macs only, later.
- 8. The sky of the short day every ninth picture: **partly**. Read: 'tickNo % 3' in daylight.cpp and all mip levels each time. By time, not by count, is right; at sunset the colours decide. The ms are estimates. Three hours, so a good small filler.
- 9. Shadow maps: the running sun gives way with the rest: **partly**. It costs a little picture, though only where detail is left out already. Car shadows that swim would be noticed. After the pass test.
- 10. Stains and clear glass by squares: **not checked**. Small by its own estimate (.1 to .6 ms) and it needs a cook. Only along with the common one.
- 11. Page thread: whole-program optimisation, horizon at High: **partly**. Ranked too low. docs/ONLINE.md says lists and horizon took 19 to 21 ms at High on this machine, and draws have grown since. For slow laptops this is likely the wall. The step that may leave points out was switched off for that reason; the cautious form must be proven by LISTCHECK.
- 12. Full sharpness on Retina and 4K screens: **partly**. The gap is real (2.4 million shown at most at Standard). But the M5 draws 964 x 549 today, and enlarging does not add what is not drawn. After 1 to 6.

### Unknown

- Whether the last-corner rule is what costs the M5 its 15 to 20 ms: the behaviour of ANGLE on Metal is from my knowledge, not looked up and not measured. If proposal 1 changes nothing, the next suspects are the number of single draws (multi draw is taken apart there) and the checking of ranges of corners
- No report of the newer test (page ms, card ms, everything drawn, a quarter of the pixels) from any real device was among the files here; the server was not asked
- Nothing at all from Intel or AMD graphics, from a Windows PC with a stopwatch, or from Safari
- Whether the M5's screen ran at 120 Hz in those tests
- How many shares a run of the still world has on the average on Windows, so how often its pixels are worked on: no log counts it, and I started no engine
- The page's time for a picture in the version going live: the last figures are of 26 December, before passers-by, the short day and the new rooms
- What the running sun adds in draws: the counts in the logs were made with the clock standing still
- Whether the long single steps of the passers-by (9 to 16 ms) are real or only our loaded test machine
- What drawing the near depth first (High) costs on Apple's chips: BACKLOG says it was never measured there
- Whether rescaling without new pictures (drawing into a part of larger ones) is worth its risk: every shader reads by shares of the whole picture; decide after proposal 4 has been measured

## FACES

WHO HAS WHAT. The partner's side built nothing for photo heads. Its answer reached main on 28 Dec 06:24 UTC (e72861fd1, docs/COORDINATION.md), after your fetch; I read it through FETCH_HEAD and moved no refs. It says: nothing on main, nothing on its branches, it is not working on it, "please go ahead with it today", including src/ownhead.*. It keeps the locked look of skin, eyes, lips, ears and hair, keeps the formats FACE 2 and HAIR 1, and builds engine parts for us if we name them with a number. So the work is ours. It has rested since 26 Dec 22:10 on five branches that nobody has merged.

LIVE WAY (web/avatar.js, the same on main, next-world and interact-1). MediaPipe finds 478 points. The photo is laid like a cloth onto one of 8 fixed bodies. The skin is a 512 JPEG and the shape a 48 x 48 map. Hair is one of about 14 ready styles, chosen by rule (hairFor), and glasses are ready shapes. The server takes "FACE" 1 up to 160 KB (server/src/check.js:83). The skull, ears, profile, jaw behind the outline and hair are never the person's own.

FINISHED BUT NOT MERGED (claude/own-heads 1e1715cb, plus -page, -hair, -engine, -points). It makes a whole head of the player's own on Google's GNM model (Apache 2.0): 170 shapes, own skin picture, eyes, brows, lids, neck, grown strands of hair, beard, glasses, up to 4 more photos or a turn before the camera. It runs in the browser in C++. The file is "HEAD" 2, with server checks, a consent tick ("13 or older"), a licences page and an off switch. The third try lies at a private address only. Its base format has not drifted: face.bin, face.frag, face.vert and skin_n.jpg are byte for byte the same on main and on the branch.

WHERE LIKENESS IS LOST IN THE NEW WAY, by weight:
1. Hair: too thick, matt, hairline about 10 % too low.
2. Eyes and brows: about a quarter of the possible gain is taken.
3. Jaw too wide. My new reading of stored results: MediaPipe's fit draws the edge of the face 1.1 mm too wide on each side, GLR's does not. The team had ruled out "wider than the photo" by using the same net on photo and drawing, which cannot see its own pull toward the average face.
4. Nothing compares the drawn face with the photo. The new maker goes through its steps once and checks only the outline of the hair. The live way does compare, three rounds on MediaPipe's points.
5. One photo gives no profile, ears or sides.
6. Light of the photo left in the skin: small effect on marks.

NOT the limit: the shape model (it takes on heads of a foreign model to 0.65 mm), the picture size (3.1 texels per mm at 1024 against 0.94 screen pixels per mm at 1.1 m), the overall skin tone (-.1 +- .2 marks).

LEAVE ALONE: free bending of the mesh onto the points (made heads worse in every test), using both landmark nets together (no gain), larger skin pictures, a face recogniser shipped to players, models with non-commercial licences (BFM, older FLAME, DECA/MICA, InsightFace weights: from memory, not checked).

The shared repository gained some unreferenced objects from my fetch and trial merges; nothing else changed.

### Numbers

- READ, same recogniser (dlib), same 25 made-up people: live way 23 of 25 named first, mean distance .469 (rel/face/quick/a15.txt). Whole-head prototype 25 of 25, .347 and .383 (lab/out/sameness_dlib.txt; the file does not name the two views). The prototype was drawn by the lab's renderer, not on the campus.
- READ, live way on people it was not tuned on: 16 of 22 first, distance .533 (quick/ha.txt).
- READ, blind viewers, 'same person' 0 to 10: hair as cards 4.9 to 5.4; grown hair 6.0 to 6.4; third try side by side 44 of 48 against the second, alone 6.0 against 6.1 (OWNHEADS_PLAN.md). The live way was never judged this way.
- READ, what one part taken straight from the photo gains (12 people, 8 viewers): hair +1.1 +- .4; eyes and brows +1.1 +- .4; mouth +.2; skin detail +.1; shape .0; skin colour -.1; the whole head +4.7 (4.9 to 9.6). Single parts add up to about 2.4, so half of the gap shows only when several are right together.
- READ, SFace sameness: drawn head .52; with the photo's eyes and brows .64; hair, eyes, mouth, detail and tone .71; plus shape .75; the photo's whole face on the drawn shape .82; the photo itself .97. The eye and brow work of 26 Dec brought .533 to .561.
- MEASURED by me from 53 stored results (points/better/r/*.pkl), edge of the face against Google's segmenter, 15 to 75 degrees from the chin: MediaPipe fit +1.12 mm per side too wide (95 %: +.49 to +1.69), at the corner of the jaw +1.79; GLR fit -.24 (-.95 to +.53); paired difference 1.36 mm (.84 to 1.86). The segmenter itself is within .9 mm of the truth at the sides (read, ACCURACY.md section 7). MediaPipe's table here is older than the one relearnt at dceba42a.
- MEASURED by me on the same data: outline error (rms, median) MediaPipe 2.47 mm, GLR 1.79 mm; off by more than 2 mm in 32 and 21 of 53 people. Bare clay heads named first among 53: MediaPipe 2, GLR 6.
- READ: on 50 front heads MediaPipe's fits lie 1.5 mm from the average head where the true heads lie 3.4 mm away, GLR's 2.3 mm. This is why its heads look alike (ACCURACY.md section 5).
- READ, shape error of the finished maker with size taken out: MediaPipe 2.66, GLR 2.19 mm (215 heads). GLR with three views 2.45 instead of 2.74 mm. Sameness with GLR +.023 over four views, better in 40 of 53. By eye on clay heads no clear winner (GLR 9, MediaPipe 12, equal 3 of 24, my count).
- READ, time in Chromium on this machine (load 6 to 8): 9.1 to 13.3 s in all, of that GLR 1.6 to 2.1, colour 3.4 to 3.8, hair 2.3 to 2.4 s (points/out/on.log).
- READ, memory of the page's process while making a head: 856 to 884 MB at the most; one worker with MediaPipe's two nets 350, GLR 230. A WebKit report says about 300 MB can be relied on for wasm on an iPhone (BROWSER.md).
- MEASURED, download for the first photo, packed: live way 8.0 MB; whole head without GLR about 19 MB; GLR 15.55 MB more.
- MEASURED, size of a person's file: live face 32 KB on average (22 files); whole head 376 and 382 KB with hair, 145 KB shaved; hair is 193 to 199 KB of it, skin 94 to 133, shape 30.
- MEASURED: GNM has 170 shapes of the head; the first 50 hold 97.4 %, the first 100 99.4 % of the variance on the face.
- MEASURED: 3.1 texels per mm on the face at 1024, .78 at 256. The screen shows .94 pixels per mm at 1.1 m and .32 at 3.2 m (1080 lines, 55 degrees): one's own head is 75 pixels high at 3.2 m, 50 at 720 lines.
- MEASURED, trial merge of claude/own-heads into next-world: 23 files clash, about 34 places counted in 19 of them. The page, engine and hair branches join own-heads with clashes only in built files and one document; the points branch clashes in 3 files. Next-world is 2,328 commits ahead of the common base of 26 Dec.
- READ, Microsoft's compiler, one core: the new programs 14.3 s together, 11 to 11.6 of it light under the skin; putting such heads into the plain light.frag instead would take PART 2 from 13 to 32 s (shaders/light.frag:9).

### Targets

- Right one of six photos: at least 38 of 40 unseen people close up, 32 of 40 at 5 m
- Photo beside character: 'the same person' from two of three viewers for 9 of 10 people, with look-alike decoys mixed in; no group by skin or hair below 80 %
- Marks, one head alone: 7.5 of 10 (6.0 to 6.4 at the last states of 26 Dec)
- SFace from the front: mean .62 on the 40 unseen, nobody below .45 (third try about .555; with GLR .538 from the front in the lab on 53 people)
- Edge of the face: 1.2 mm rms, less than .3 mm too wide or narrow on average
- Shape: 2.0 mm on GNM heads and 1.8 mm on ICT heads from one photo
- Skin: .85 to 1.15 of the photo's brightness in cloud, at most 1.35 in the sun, for every skin tone
- Maker: 10 s on a laptop, 15 s on a recent telephone, below 350 MB at the most
- Download: nothing extra without a photo; 19 MB for the first photo, GLR's 15.6 MB only where memory allows
- A person far away at most 50 KB, the whole head only near by; nobody waits for a program while walking
- The photo never leaves the device, consent tick before sending, no recogniser in the page, no picture of a person in the repository

### Proposals

#### faces 1. Bring the finished whole heads onto the present line and publish them

- **Where:** claude/own-heads 1e1715cb, then own-heads-page c5fbd1615, own-heads-hair 6ef856441, own-heads-engine a9bcc7abe (its beards after that are unproven). Target: claude/interact-1. Clashes: shaders/light.frag, aoblur.frag; src/render.*, person.*, online.*, main.cpp, cook.cpp; web/app.js, net.js, loader.js, start.js, index.html, config.js; server/src/campus.js; tools/publish.py, web_bundle.py
- **Change:** First join the four branches with each other, then once with interact-1. Bring shaders/skinlight.glsl up to today's light.frag (light now in two parts, rooms, snow, night). Build headmath.wasm, look_shaders.js and own.wasm anew: a stale one gives wrong heads without a word. Server first, then the page, HEADS switched on, off switch kept. Fetch pores and programs only when somebody near has such a head. Tell players to choose their photo again, since it was never kept.
- **Effect:** Measured: distance .469 to .347/.383 with the same recogniser on the same 25 people, and 25 instead of 23 of 25 named first. Estimate: the largest step there is, since the live way can never have the person's own skull, hair or profile.
- **Evidence:** The partner's answer of 28 Dec 06:24 gives us the work. Base files are identical on both sides. Earlier proofs: two browsers 18 of 18, page test 437 of 437, server 42 of 42 (on older states).
- **Proof:** tests/ownhead/say.sh; web/ownhead/test/*.mjs; web/test/ui.mjs, two.mjs; server tests; tools/check_shaders; tools/d3d/run.sh. Then 25 people on the campus in cloud, sun, a lamplit room, night and snow, seen from the front, side and behind at 55 degrees. The owner tries it at the private address before it goes live.
- **Risk:** The skin's own light program knows nothing of today's rooms, night and snow, so a head could glow or go black indoors. Windows: 14.3 s of new programs, which must never be waited for (stillMaking is in the branch). No real graphics card has shown this yet.
- **Cost to the picture:** none
- **Hours:** 16

#### faces 2. The jaw as wide as in the photo: GLR points plus the edge of the face

- **Where:** claude/own-heads-points 1ab9b6ac7 (clashes in web/ownhead/make.js, tools/ownhead/src/fit.cpp, README); tools/ownhead/src/fit.cpp: solveShape(), jawToEdge()
- **Change:** Join Google's 729-point net and its error table learnt on heads with hair (em2). Then give solveShape() a second kind of measurement: along the jaw the edge between face and neck, clothes or background from the segmenter, left out where hair or a beard covers it. Today jawToEdge() moves only MediaPipe's points, so with GLR the edge is not used at all. Fall back to MediaPipe where the net cannot run.
- **Effect:** Measured: 1.36 mm less width on each side, outline error 2.47 to 1.79 mm, shape 2.66 to 2.19 mm, sameness +.023. Estimate for the edge term: outline about 1.2 mm.
- **Evidence:** Viewers called ten in twelve faces wider than the photo. My reading of the stored outlines shows 1.1 mm per side too wide with MediaPipe and none with GLR. MediaPipe pulls every face toward the average.
- **Proof:** truth.py on GNM heads and eval_ict.py on heads of a foreign model, by hair, beard and skin; outline on 53 pictures; then blind viewers on campus with hair, asked only whether the face is wider, same or narrower.
- **Risk:** Clay heads without hair showed no clear winner by eye, so the gain may be smaller than the millimetres suggest. Under a beard the edge is hair, not jaw. GLR is no better on dark webcam pictures. The segmenter runs .8 to 2.4 mm short at the chin.
- **Cost to the picture:** none. 15.6 MB more to fetch, once, only for whoever uses a photo; about 1.6 to 2.1 s more
- **Hours:** 10

#### faces 3. Draw the head, compare it with the photo, correct it

- **Where:** new tools/ownhead/src/refine.cpp, called in api.cpp own_step() between steps 0 and 1; second part in web/ownhead/make.js with look.js; lids.cpp and the brows in colour.cpp
- **Change:** (a) Fit by picture: draw the face small (about 160 to 200 pixels) in the sums and improve 100 shape numbers, expression, camera and 9 numbers of light by the edge of the face, the contours of lids, lips and brows, and, with a small weight, brightness. The certainty of the point fit stays in as a tie. (b) When the head is finished, draw it from the photo's own camera, let the same nets look at both, and move lids, iris size, brows and lips by what differs, two or three rounds.
- **Effect:** Estimate: sameness .56 to about .60 to .64 (with the photo's own eyes and brows it is .64), and half a mark to one mark of ten. Shape perhaps 10 to 20 % closer. Time 2 to 3 s more.
- **Evidence:** Eyes and brows are worth +1.1 marks and +.12 sameness, of which +.03 is taken. The live way already does (b) with ROUNDS = 3 in web/avatar.js; the new maker does not. Because the same net sees both pictures, its own bias mostly cancels.
- **Proof:** Heads of known shape: error must fall on GNM and on ICT heads, in no group by more than .1 mm the wrong way. The eye table: opening, iris width and brow darkness against the photo. Blind viewers with a control pair.
- **Risk:** Free bending onto points made heads worse, so (a) stays only if it wins on ICT heads. Shadows can be taken for shape: brightness gets a small weight and none in hard light. SFace must never be what is optimised, or the yardstick is worthless.
- **Cost to the picture:** none
- **Hours:** 18

#### faces 4. An honest yardstick, set up beside proposal 1

- **Where:** tools/person/own/lab (truth.py, same.py, eval_ict.py, blind.py) and points/better/photos.py, today only in the scratchpad; new tools/person/own/lab/loop.py
- **Change:** One command, one table. New and free: draw the partner's 24 invented heads with our own engine in several lights and lenses, use those pictures as photographs, and compare the finished head with the known one in shape, skin colour, hair outline and iris colour. Add the 53 made-up photos (sameness by SFace and dlib, outline, skin brightness) and the 40 people nobody has tuned on, opened once per release. Blind viewers get one question each, with look-alike decoys and the live version as baseline.
- **Effect:** No gain by itself. It stops changes that look good in one number: three such false results were noted on 26 Dec.
- **Evidence:** The team's own notes: a wrong baseline flattered a try by a whole mark; one net used on both pictures hid the wide jaw; views from behind with a 30 degree lens were too kind.
- **Proof:** The ranking must be right for known cases: a mean head, somebody else's head, the live way, the third try, the true head.
- **Risk:** Our engine's heads come from the same GNM model and flatter us, so the ICT heads stay in. SFace and dlib do not see hair. The viewers are programs, not people. No recogniser goes into the page: a measuring tool only.
- **Cost to the picture:** none
- **Hours:** 9

#### faces 5. Let the maker run on telephones: memory below 350 MB, about 10 s

- **Where:** web/ownhead/eyes.js (frame of up to 1280), nets.js, make.js; tools/ownhead/src/head.h (Img is float everywhere), segment.cpp, colour.cpp
- **Change:** Frame of 960 on small devices. Masks and kept pictures as bytes, not floats. Free the segmenter's and colour's pictures after their step. Load the model after the nets have ended. Run MediaPipe, the segmenter and GLR one at a time, each in a worker that ends. Start the campus download only after the head is finished. Without room for GLR: MediaPipe's points with the relearnt table.
- **Effect:** Measured today 856 to 884 MB at the most and 9 to 13 s. Estimate afterwards 300 to 350 MB; 8 to 12 s on a recent telephone, 20 to 30 s on a cheap one.
- **Evidence:** At 1280 the kept pictures alone are about 100 MB (15 channels of floats, reckoned). A WebKit report puts the safe limit near 300 MB on an iPhone.
- **Proof:** Memory per step by web/ownhead/test/make.mjs --loud; the same head to .1 mm and 1 step of colour at 1280 against 960; then one real iPhone and one cheap Android.
- **Risk:** No telephone, Safari or Firefox has run any of this. Slow SIMD could double the time.
- **Cost to the picture:** none that a player can see: about 1.9 instead of 2.6 photo pixels per mm (reckoned) against .94 that the screen shows at 1.1 m
- **Hours:** 12

#### faces 6. A light head first, the whole head only near by

- **Where:** web/ownhead/file.js, server/src/head.js and index.js (/api/face), web/net.js faces(), src/ownonline.cpp
- **Change:** When a head is made, the page also writes a small one (coarse shape, skin 256, hair of the far range, tones). Everybody within 140 m gets the small one; the whole one is fetched within about 10 m and kept.
- **Effect:** Today's file is 376 to 382 KB instead of 32. With 40 people near 15 MB instead of 1.3, with the 90 that are kept 34 MB. Small file, estimate: 35 to 50 KB, so 40 people about 2 MB.
- **Evidence:** faces() fetches every face within 140 m whole. The engine shows the 256 pictures from 4.2 m and 128 from 8 m on.
- **Proof:** Bytes and milliseconds with 40 made-up players walking about; pictures at 5, 8 and 20 m from the small and the whole file must be the same; server tests for the second file.
- **Risk:** A visible change when the whole head arrives: fetch it before it is needed and fade. The server must check the small file as strictly.
- **Cost to the picture:** none if the whole head is there before 4.2 m
- **Hours:** 9

#### faces 7. Hair, the first thing viewers name

- **Where:** tools/ownhead/src/hair*.cpp, grow.cpp; src/headgrow.cpp; shaders/strand.*; tools/person/own/trial/hairline.py
- **Change:** In this order: hairline to where the photo has it (drawn about 10 % too low) with single fine hairs, not a cut edge; narrower locks near by on High, for which the partner may give the shading of its single hairs; length of locs and braids, height of crops; short beards in the skin only; gleam from the side and behind. Compare the drawn hair with the photo in outline and in light and dark, and offer the nearest ready style if it fails.
- **Effect:** Measured ceiling +1.1 +- .4 marks. Estimate: half of it, since cards to strands already brought about one mark.
- **Evidence:** Hair is the first word 9 to 12 times of 24 at the last states. Named faults: thick ribbons, matt, cut hairline, split ends, blotched beards.
- **Proof:** The 16 hair people in cloud and sun, from the front, side and behind at 55 degrees and 3.2 m, blind pairs against the state before; triangles below 60,000 on strong and 25,000 on other cards.
- **Risk:** The most open-ended work. A painted hairline alone gave +.0 marks. The partner's hair look is locked: ask, do not change.
- **Cost to the picture:** none
- **Hours:** 24

#### faces 8. Two more photos or a short turn of the head as the normal way

- **Where:** web/ownhead/turn.js, door.js, tools/ownhead/src/sides.cpp (all there, offered only after the head stands)
- **Change:** On devices with a camera offer the turn first: front, half left, half right, about 5 s. Pick the sharpest frame of each. Read the lens's focal length where the file has it. One photo stays enough.
- **Effect:** Measured: shape 2.74 to 2.45 mm with GLR; skin seen on the temples 40 to 93 %, on the ears 13 to 53 %. Estimate: the profile becomes the person's own.
- **Evidence:** One front picture does not tell the depth of a stranger's face: even nearly perfect points leave 2.0 to 2.2 mm on heads of a foreign model, 1.6 turned (glr_check_keep.md).
- **Proof:** Known heads with one and three views; the four made-up people with side pictures: sameness of the side view today .54, the two photos of one person .70 to .88.
- **Risk:** A moving head is blurred, a webcam soft: refuse and say why. Hair moves between frames. The camera must be off again at once (it is).
- **Cost to the picture:** none. About 4 s more per picture
- **Hours:** 6

#### faces 9. At the door show the head as the photo shows the person

- **Where:** web/ownhead/show.js, look.js, door.js
- **Change:** First view with the photo's own crop, camera, tilt and light (all known after the fit), beside the photo at the same size, with a slider between them. Then it turns into campus light. Sliders for skin, hair colour and brows act on that view.
- **Effect:** Measured: the photo's own camera alone gave +.2 +- .1 marks and 'much wider' fell from four to one. Estimate: the owner's first look changes most, and players correct what is wrong themselves.
- **Evidence:** The door has a studio light today; the drawn head stands 1 m straight ahead while photos come from .5 to 1.2 m and are tilted.
- **Proof:** The same twelve people with and without, blind; brightness on cheeks and forehead within .9 to 1.1 of the photo.
- **Risk:** It may promise more than the campus shows: the second view must follow by itself.
- **Cost to the picture:** none
- **Hours:** 6

#### faces 10. Last light of the photo out of the skin

- **Where:** tools/ownhead/src/light_flat.cpp, light_tone.cpp, colour.cpp
- **Change:** What is brighter and paler than skin, or darker with a sharp edge, comes from the other half of the face or the mean skin in the person's tone; only fine detail stays. Yellow lamp light by the whites of the eyes. Hollows of the cheeks stay off: they looked like bruises.
- **Effect:** Small in marks (-.1 +- .2 for colour, +.1 for detail), but it removes streaks that look like a fault on some 5 to 10 of 58 people.
- **Evidence:** Marks of t01 and t37 stay, yellow skin of t20 and t50 hardly changed (OWNHEADS_HANDOVER.md on the page branch).
- **Proof:** The invented heads under known light: skin colour against the truth; test E: .85 to 1.15 of the photo in cloud, at most 1.35 in the sun, for every skin tone.
- **Risk:** Rules that keep wrinkles also keep streaks; the darkest skins lost most before, so count by group.
- **Cost to the picture:** none
- **Hours:** 9

### Critic on this area

- 1. Bring the finished whole heads onto the present line and publish them: **partly**. The right first step and already under way. Counted again: 23 files clash with claude/interact-1. But the quoted gain (.469 to .347/.383) belongs to the prototype in the lab's own renderer, not to these branches. In the engine the third try had .555 by the other program. Shown alone it got the same marks as the second try (6.0 and 6.1), and it was never compared blind with the page of today. That comparison must be the condition for going live.
- 2. The jaw as wide as in the photo: GLR points plus the edge: **partly**. GLR's points are better in the lab. But the fault is 1.1 mm a side, by my reckoning under two per cent of the width, just what the team had found before ('within two per cent, so it is not the bones'). A shape taken straight from the photo gained .0 marks, a hairline in the right place .0. It costs 15.6 MB and its sums grow to 700 MB (commit 1ab9b6ac7). Later, not second.
- 3. Draw the head, compare it with the photo, correct it: **yes**. Eyes and brows are the largest measured gain beside hair (+1.1 marks, +.12 sameness), and the plan already asks that the page look at its own work. Begin with part (b), the correction of lids, iris, brows and lips. Part (a) comes near to the free bending that made heads worse.
- 4. An honest yardstick: **yes**. Shown to be needed: the diary corrects a wrong baseline today (06:29). Its first use is the new heads against the live page.
- 5. The maker on telephones: below 350 MB: **partly**. Sound, but telephones cannot enter yet, and proposal 2 adds the net that needs most room. The estimate of 300 to 350 MB is unproven.
- 6. A light head first, the whole head only near by: **yes**. Read: net.js fetches faces within 140 m whole, and the server takes 160 KB at most today. At about 380 KB a head, forty people are 15 MB. It must be ready before many players have such heads.
- 7. Hair, the first thing viewers name: **yes**. The first word of viewers in every round but the last. A painted hairline alone brought nothing, so shine and width of locks come first.
- 8. Two more photos or a short turn: **partly**. The code is there. With MediaPipe's points a second view hardly helps, by the lab's numbers. After GLR is in.
- 9. At the door show the head as the photo shows the person: **partly**. Measured gain only +.2 +- .1, and it shows the door, not the campus. The sliders are worth having.
- 10. Last light of the photo out of the skin: **partly**. Small in marks by its own numbers; the marks stay on some people. Low in the row.

### Unknown

- How the whole heads look and run on the present world: nobody has built them on next-world or interact-1, and the clashes were only counted
- Real graphics cards, iPhone, Android, Safari, Firefox: nothing of the maker or of these heads has run there
- Real people: all numbers come from made-up faces, clean portraits for the most part, and viewers that are programs
- Whether the relearnt MediaPipe table (dceba42a) already narrows the jaw: my outline numbers are from the maker before it
- Whether GLR with hair on the campus is judged less wide by viewers; it was only looked at as bare clay and in the lab
- How much fitting by picture brings: it was never tried here, all figures for it are estimates
- How the live way does in the blind test that the new heads were given; it was only measured by a recogniser
- Beards after engine commit a9bcc7abe, the last two skin commits and the last hair commit: marked unproven by their own makers
- Why sameness in the page's lab fell from about .56 to .53 on the last evening; its notes suspect the lab does not draw the new strands
- Licences I name from memory and did not look up: ICT FaceKit (MIT, for tests only), dlib's recogniser (CC0, for tests only), and which of the common face models are non-commercial. GNM, GLR and MediaPipe are Apache 2.0 by the notices I read
- Whether the consent words are enough for laws on measured faces: that needs somebody who knows the law

## REALISM

I read the open lists and diaries, the shaders and the engine at 4d1eb81e6. I looked at 22 pictures: 15 existing pictures or sheets, five from docs trees of branches, two of crops I enlarged.

**In short:** buildings, stone, brick, the view from above and the best rooms are close to a photograph. What gives it away first is people, then thin bright or dark things (string lights, bare twigs), then broken clouds and lawns in the middle distance. Three of the worst are natively finished, or nearly free to mend, and simply not in the browser.

**Ranked: how often seen × how strongly it betrays the picture**

| # | What | How often, how strong | What a Standard player gets today | Standard / phones |
|---|---|---|---|---|
| 1 | Same person again and again | at the entrance; at once | Three ready characters, no variation (web/characters.json). One sheet shows the same navy hood, jeans and black backpack on up to four people. | yes, free / yes |
| 2 | Faces and hair of passers-by | whenever someone is nearer than about 8 m; at once | `faceFor` returns 0 in a browser (src/face.cpp:38-41), so nobody has the 24 new heads. A blind reader of our crowd said "hair like a helmet, waxy skin". | 12 heads fit the agreed purse / about 4 |
| 3 | String lights | every night while hung, 12 of 30 minutes; at once | White cotton instead of points. The mend on interact-1 is better but still cotton; its .30 is called a guess. | yes / yes |
| 4 | Bare twigs before a bright sky (settled: a fault of the yardstick, see realism 4) | most outdoor views from December to April | Said to be 17-27 % brighter than the sky beside them; true: 2 to 3 %, the brightest hundredth 4 to 6 %. Twigs marked 3-6 of 10 blind; photographs got 9-10. | yes / yes |
| 5 | Dead faces | every meeting, every voice chat; at once near by | Nobody blinks; lips stay still while a voice is heard. | with the new heads / same |
| 6 | Silence of people | always; at a second look | Passers-by and other players make no footsteps. | yes / yes |
| 7 | Veil and broken clouds | those hours of weather; at once | A field of equal white popcorn. | yes, free / yes |
| 8 | Everybody stands alike | plaza and steps; at a second look | Arms hang the same (still open in main's BACKLOG). | yes / fewer kinds |
| 9 | Lawn from about 7 m on | every view of College Walk and South Lawn; second look | One smooth yellow-green smear. | yes / surface only |
| 10 | Camera | always; second look | Saturated blue over bright stone with opened shade reads as an "HDR photo". | yes / yes |
| 11 | Edge of the sun's shade on cars and far roofs | sunny streets; close by | Teeth. A cure is written up but not merged. | yes / no |
| 12 | Rooms | when inside | The best rooms are marked 5.5-6.5 of 10. Worst: drawn figures in Butler and Low, the bare dark ceiling of the Northwest Corner hall, seams in Lerner and Uris. The interiors session has these. | yes / later |
| 13 | Rain and wet ground | part of the weather | Wet brick mirrors little of Low. Mirrors know only what is on screen, at half size, 24 steps at Standard (shaders/ssr.frag). | partly / no |
| 14 | Hedges, cars far off, glass | second look | Hedges are lumps of one bright green; panes are fairly good; car faults are on side A's list. | yes / partly |
| 15 | Distant city, stone, brick | rarely | Best parts. The from-above list has colour faults only. | - |

**Looked at and right, so spend nothing there**
- Shade on the ground beside a body under cloud is as deep as geometry asks, even a little deeper (measured, see the numbers).
- Shaded brick has the film's red to green within 1 %, sunlit brick within 4 % (REALISM no. 13 on main, 143 pairs).

**Why judging is weak today:** every browser picture I found was drawn in software at 640 x 360 or less, often after a handful of frames. The dotted sky and chequered trees of v20 are 320 x 180 to 448 x 252 drawn, at a few frames a minute. They are not proof of what a real card shows.

### Numbers

- READ: `faceFor` returns 0 under __EMSCRIPTEN__ (src/face.cpp:38-41); tools/web_bundle.py leaves out every path with /face/; light.frag:9 drops the head part in browsers because Microsoft's compiler needs 32 s with it and 13 s without. The 24 heads exist only on the desktop.
- MEASURED (five heads unpacked and packed again): finest range 364 KB, second and third range 138 KB together; hair finest 301-579 KB, second and third together 98-236 KB. Pictures of the three small heads I measured: 210-310 KB as JPEG.
- MEASURED: assets/person/face is 72 MB in all, 23.5 MB of it single hairs that browsers do not use.
- READ: purse for crowd heads agreed on 27 December: High 14 MB to load / 50 MB on the card, Standard 7 / 22, telephones 2.5 / 8 (docs/COORDINATION.md, 27 Dec 04:35).
- MEASURED on docs/img/next/old_new_high.jpg (browser, High, grey sky): tree right of Low, rows 66-72, brightest 10 % of pixels .90-.92 and brightest 1 % .98 in linear light, against .77-.78 for the sky beside it. A matt twig under a grey sky must be darker than that sky.
- MEASURED on five grey views of the same sheet: median light of the ground .35-.45 m from the middle of a standing body is .79 of that 1.1-1.5 m away (single views .63 to 1.10); a standing cylinder calculated the same way gives about .86. The contact shade is not too weak.
- READ: shaders/treelamps.vert gives each lamp a radius of at least 1.55 DRAWN pixels; at half of the lines that is 3.1 shown pixels, so a spot about 6 to 7 pixels wide.
- READ: `Others::speaks` was made 'for lips' (src/online.h:34) but only src/online_test.cpp calls it. sound_world.cpp uses passers-by for rain on umbrellas and nothing else.
- READ: blades of grass at Standard reach 32 m x .35 / 1.5 = about 7.5 m at 720 lines (src/grass.cpp, src/quality.cpp), at High 32 m.
- READ, blind marks: twigs 3-6 of 10 for this version, photographs 9-10 (docs/TREES.md); Butler 301 6.5, Low 6-7, chapel 5.6, Lerner 5.5 (MERGE_NOTES 27 Dec 09:10).
- READ, blind reader of 16 crowd pictures: black tops and very wide black trousers, hair like a helmet and waxy skin close by, the same few persons again and again (COORDINATION on main, 28 Dec 03:47).
- READ: from a real card in a browser there is one report: M5, Firefox, Standard, 902 x 514 pixels drawn, 26 pictures a second (REAL_NUMBERS.md). An M5 owner later reported 512 x 292.
- MEASURED with git: the world going live (4d1eb81e6) lacks 883877f0c and 7b9c71379; claude/interact-1 has 7b9c71379 but lacks 940d053b2, so side A's newest wardrobe is not in the base of the version after next either.

### Targets

- Before Low with ten characters in view, no two share top, trousers and hair (counted on a sheet); costs 0 ms and 0 MB.
- Every passer-by within 12 m wears one of at least 12 of the new heads at Standard, 24 at High, 4 on telephones, within the agreed 7 / 14 / 2.5 MB and with no change to the download before entering.
- On the crowd sheet a fresh reader no longer names faces, hair or repeated people among the first three faults.
- On College Walk by night single lamps can be told apart at 30 m with half of the lines drawn, and the mean light of a crown is the same within 10 % at 50, 70 and 100 % of the lines.
- Under a closed sky no twig pixel is more than 3 % brighter than the sky in the same rows (today 17 to 27 %).
- Within 8 m everybody blinks; whoever speaks moves the lips within 100 ms of the sound.
- Twelve fixed places, stills from two real cards: mean mark of fresh readers at least 7.5 of 10 at Standard where photographs get 9 to 10, and no place under 6. No such number exists today, so the first round sets the base.
- All of it together costs under .5 ms on a desktop card at Standard (estimate; to be measured with PASSTIME=2) and no program over 20 s for Microsoft's compiler.

### Proposals

#### realism 1. No more clones: every ready character gets its own colours, and side A's newest wardrobe goes into the browser

- **Where:** web/menu.js and web/characters.json; server/src/index.js (join); src/look.cpp `lookDraw`; merge of main 940d053b2 (src/wardrobe.cpp, src/capmesh.h, src/people.cpp) into claude/interact-1
- **Change:** (1) At the door each of the three ready characters is dealt colours of top, trousers, shoes and bag, plus skin, hair and height within its kind, from a hand-picked table of about 12 outfits each. The tile shows exactly what one will get. (2) A character whose player is away and whose look still equals a ready one is varied by its id when drawn. (3) Take main's wardrobe into the base of the version after next: friends never dressed alike, fewer wide trousers, caps and socks.
- **Effect:** 0 ms and 0 MB for the first two parts; side A measured about 1 ms at the start and .17 MB for caps, socks and the telephone at the ear. Likeness: removes the first thing I noticed at the entrance.
- **Evidence:** live/short_day_high.jpg and docs/img/next/old_new_high.jpg: up to four people in the same navy hood, jeans and black backpack before Low. characters.json holds three looks and nothing varies them. The blind reader named 'the same few persons seen again and again'.
- **Proof:** Twenty entries with ready characters in the local server test, one sheet before Low: no two the same in top, trousers and hair. The same id looks the same in two browsers (web/test/two.mjs).
- **Risk:** Somebody who picked the navy hood finds another colour, so the tile must show it first and the own photo character must never be touched. Merging main's people.cpp meets the passers-by's changes to the same file.
- **Cost to the picture:** none
- **Hours:** 6

#### realism 2. The 24 new heads for passers-by in the browser

- **Where:** src/face.cpp (`readFaces`, `faceFor`, `loadFaces`), tools/web_bundle.py line 66, shaders/light.frag line 9 (HEADS) and `Renderer::buildLight`, web/loader.js
- **Change:** One file per head (skin, hair, eyes, pictures), fetched after one has entered, nearest first. Second and third range always; the finest range only for a head within about 2.5 m, one or two at a time. The triangle order is the same for every head, so it travels once. Pictures 512 wide at Standard, 1024 at High. The sums for eye, skin and hair become a third small light program that draws only while such a head is within about 12 m; until it is ready, and beyond that, today's skin is used.
- **Effect:** ESTIMATE from measured parts, Standard: about .4 to .55 MB per head, so 12 heads 4.5 to 6.7 MB (purse 7); on the card 1.7 to 2 MB each, 20 to 23 MB (purse 22). Finest range .6 to .9 MB more when one stands close. High: all 24, about 9 to 13 MB. ms on the card not known; at most about 45,000 more triangles for the nearest head. Phones: 4 heads, about 2 MB.
- **Evidence:** partner/new_heads.jpg against docs/people/online_close.jpg of claude/passers-by. An earlier trial drew 40 of these heads in a browser with GL error 0, and Microsoft's compiler took face.frag in half a second (COORDINATION on main, 26 Dec 09:25).
- **Proof:** Same crowd views old and new at Standard, two fresh readers without knowing which. tools/d3d on the new program: under 20 s and never in the first picture. draws.mjs for units and GL errors. Download before entering unchanged.
- **Risk:** A head arriving late must not swap in sight: fade by chance or change only while unseen. Texture units: light.frag has 16 and none free. Known fault of one head whose eye shows through the closing lid.
- **Cost to the picture:** none; beyond 12 m nobody can tell the simpler light
- **Hours:** 24

#### realism 3. String lights as points: draw them in the finished picture, not in the small one

- **Where:** src/treelamps.cpp `drawStrings`, shaders/treelamps.vert and .frag, src/render.cpp after the smoothing pass (beside `fall(cam, dt)`), shaders/camera.glsl
- **Change:** Draw each lamp over the finished picture at shown resolution, as falling drops already are (shown(film(light * exposure))), about 1 shown pixel in radius and with the true light per pixel. The fragment looks into the depth of the small picture (nearest of four) to be hidden by trunks. A faint version stays in the small picture only to feed the glare. Then fit one number, the light per lamp, to the night photograph already linked in docs/TREES.md instead of the guessed .30.
- **Effect:** ESTIMATE: spots 2 to 3 shown pixels wide instead of 6 to 7, gaps and limbs visible from 15 m on. Under .1 ms on a desktop card, 0 MB. Removes a source of shimmer from the smoothing.
- **Evidence:** The size floor of 1.55 drawn pixels in treelamps.vert; docs/interact/strings_afar.jpg on interact-1 (before and after are both cotton); live/li_online_walk.png; docs/img/walk_night.jpg shows it nearly right with every line drawn.
- **Proof:** The three views of S/live/lights.mjs at Standard with 50, 70 and 100 % of the lines: the mean light of the crown agrees within 10 % and single lamps can be told apart at 30 m; then a blind choice beside a photograph.
- **Risk:** Lamps at the edge of a trunk may flicker because the depth is coarser. Clash with 66207d661 on interact-1 in the same shader: this replaces it, so tell that session. Exposure must read the scene without these points or the campus darkens.
- **Cost to the picture:** none
- **Hours:** 8

#### realism 4. Bare twigs may not outshine the sky behind them

**Settled on 28 December: next to nothing to mend.** Measured against the same picture without the trees, pixel for pixel (Low from the plaza, 960 x 540, desktop program on claude/fast, two grey lights). The 17 to 27 per cent came from comparing with the sky BESIDE the crown: that sky is itself 7 to 20 per cent darker than the sky behind it, and two thirds of the brightest crown pixels are plain sky. True figures: the whole sky is 2 to 4 per cent brighter with the trees than without (dark trees open the exposure; beside the crown just as much). Over that, within two pixels of a twig: High, brightest tenth 2 per cent, brightest hundredth 4 to 5; Standard 2.5 to 2.8 and 5 to 6. Suspects off one at a time: sharpening is about 1 per cent of it; TAAHOLD=1, TAATHIN=0, no glare, no evening out of light and shade: nothing gained. The aim of 3 per cent is met for the tenth, not for the hundredth. Left as it is. Not measured: a real browser, sunshine. What follows is the proposal as it was.

- **Where:** shaders/twig.glsl, shaders/light.frag (branches with cls 2 that are no leaves), shaders/taa.frag (uHold, `thin`), shaders/post.frag (sharpening)
- **Change:** First find the cause at one view with the four suspects switched off one at a time: sharpening (LENS), TAAHOLD=1, TAATHIN=0, and the light on twigs alone. Then mend by cause. If it is the light: a thin branch under a closed sky gets at most its own tone times the sky's light over its upper half. If it is the putting together: limit the bright side to the brightest of the drawn neighbours.
- **Effect:** 0 ms and 0 MB. Likeness: the trees left and right of Low stop glowing in every grey view, which is the arrival view of most winter hours.
- **Evidence:** Measured .90 to .98 for twig pixels against .77 to .78 for the sky beside them, in the browser at High; at Standard the brightest 1 % is .96 against .79. Visible in old_new_standard.jpg and old_new_high.jpg on the planes by Low.
- **Proof:** tests/views.txt views with crowns before a grey sky: no crown pixel more than 3 % above the brightest sky pixel in the same rows. Same for a sunny view, where bright limbs before blue must stay.
- **Risk:** uHold was raised to 8 because crowns once stood navy before blue sky, so a mend for grey must not bring that back. twig.glsl belongs to the trees session, light.frag to side A.
- **Cost to the picture:** none
- **Hours:** 7

#### realism 5. Faces that live: blinking, eyes that find you, lips that move with the voice

- **Where:** src/person.cpp and src/face.cpp (`uMien`, expressions eyeBlinkLeft/Right, jawOpen), src/online.cpp (`gOthers.speaks`), src/people.cpp (`gaze`); for heads made from photographs their lid shapes (docs/OWNHEADS_PLAN.md on claude/own-heads, row 14)
- **Change:** Within 8 m: a blink of .15 s every 2 to 6 s from the shared clock and the id, small jumps of the eyes, a glance at whoever comes within 2.5 m, and the jaw opened by the loudness that `speaks` already gives. No message and no server change. Old heads have no shapes for it: they get it when the new heads are in.
- **Effect:** ESTIMATE: under .05 ms, 0 MB (the expressions are inside the measured 34 KB per head). Likeness: a portrait that never blinks reads as a doll; talking friends with closed lips read as a fault.
- **Evidence:** `speaks` has no caller outside its test; a search finds nothing that blinks for people in src; BACKLOG: 'has to be right before faces blink'.
- **Proof:** tools/person/gnm_check.py on lids and teeth for every head; a ten second film of two people talking, one half with and one without, judged by fresh readers.
- **Risk:** Eyeballs through the lids (one head known). Lips that lag behind the 80 to 200 ms of the voice. An uneven rhythm matters: a regular blink is worse than none.
- **Cost to the picture:** none
- **Hours:** 10

#### realism 6. Others can be heard walking

- **Where:** src/sound_world.cpp (beside line 174), src/people.cpp and src/online.cpp (phase of the step), src/sound_steps.h
- **Change:** The four nearest walkers within 12 m, passers-by and players alike, sound their steps at their feet when a foot lands, with the clips for that ground that the walker already uses, 6 to 10 dB below one's own, through the same echo and walls.
- **Effect:** 0 MB (all clips are loaded), ESTIMATE under .2 % of one core. People gain weight and one hears somebody coming from behind.
- **Evidence:** sound_world.cpp reads gPeople only for umbrellas in rain; online.cpp plays no step. 18 kinds of ground are in assets/sound.
- **Proof:** tests/feel.txt style listening list with one passer-by on brick, stone, grass and stairs; the time of the sound within 30 ms of the foot in the `act` strip.
- **Risk:** Too loud or too regular in a crowd: at most four and quieter with their number. Nobody has judged our sound by ear yet as far as I can read.
- **Cost to the picture:** none
- **Hours:** 4

#### realism 7. Veil and broken clouds without the popcorn

- **Where:** src/daylight.cpp table kAir (rows veil, broken, wet: middle clouds, cell, cover, uneven), shaders/clouds.frag (`planOf`, `shape`)
- **Change:** The middle layer of 'veil' has one cell size (820 m) at .47 cover with heaps .30: equal white puffs. Mix two cell sizes, comb them into bands, let cover vary over 5 to 10 km so that whole parts are clear or closed, soften the lit side and darken the foot. Fit to the dated film frames that the sky was fitted to before.
- **Effect:** 0 MB, 0 ms while the sky stands; about the same work per sky. Likeness: cures those hours of the 30 minute day (three of the sixteen moments in one_day.jpg).
- **Evidence:** docs/img/day/one_day.jpg minutes 10, 12 and 18; BACKLOG 13 asks for lit edges and grey undersides. 'Fair' and 'overcast' look good (sky.jpg, rain.jpg).
- **Proof:** Sheet of 12 hours for the three rows, old and new, among photographs of altocumulus over New York; two fresh readers. Time for a whole sky in `Daylight::step` within 10 % of today.
- **Risk:** Changes the light: cover feeds the sun's share. Compare the mean light of the ground before and after. daylight.cpp is side A's file: ask first.
- **Cost to the picture:** none
- **Hours:** 7

#### realism 8. People do not all stand alike

- **Where:** tools/person/motion.py and clips_people.bin, src/people.cpp (STAND, TALK, PHONE, SIT), src/people_clock.cpp
- **Change:** Eight more ways to stand and sit out of motion capture, dealt by id: weight on one leg, hands in pockets, arms crossed, thumb under the strap, bag put down, leaning on a wall or rail, elbows on knees, turned to a friend and laughing. The change from one to the other every 20 to 60 s. One clock and one id, so everybody sees the same.
- **Effect:** ESTIMATE: .3 to .5 MB more clips (today 1.18 MB for all), 0 ms. Likeness of every group on the plaza and the steps.
- **Evidence:** BACKLOG on main: 'everybody standing with arms hanging alike' is open. online.jpg: people stand like figures set down.
- **Proof:** tools/person/under.py for cloth in the new poses; `--crowd` test for the same people in two programs; sheet of 20 standing people, no two alike.
- **Risk:** Hands through pockets and coats, straps through arms (faults already on side A's list). Motion sources must be free to use. Side A holds the bodies: agree who does it.
- **Cost to the picture:** none
- **Hours:** 16

#### realism 9. Lawns that stay grass beyond the blades

- **Where:** shaders/lawn.glsl and the lawn part of shaders/gbuffer.frag; src/grass.cpp and src/quality.cpp (`blades`, `grass`) only if time is left
- **Change:** Where the blades end, the surface takes over what they showed: tufts of 5 to 30 cm lighter and darker by the lean of the clumps, the sheen along and against the sun, mower's stripes on South Lawn, trodden corners, bare soil under trees, single leaves. Faded in exactly over the band where blades thin out.
- **Effect:** ESTIMATE: under .1 ms, 0 MB. Works at every tier, telephones included, because it is surface only.
- **Evidence:** live/li_next_photo.png, live/selfies.jpg and old_new_standard.jpg: smooth yellow-green right behind a person at 5 to 8 m. Blades end near 7.5 m at Standard. BACKLOG 24 and REALISM open no. 1 name stripes, bare spots and the tone.
- **Proof:** Views at 3, 8, 15 and 40 m at tiers 0, 1 and 2 beside film 330, 470 and 1230; walking towards the lawn must show no edge at the end of the blades.
- **Risk:** gbuffer.frag is the longest program for Microsoft's compiler: measure it before and after. Fine contrast far off shimmers at 70 % of the lines, so it has to fade by pixel size.
- **Cost to the picture:** none
- **Hours:** 9

#### realism 10. The wide shade of the sun outdoors at High

- **Where:** shaders/light.frag `sunShadow` and `sunSoft`; the three edits stand word for word at the end of docs/BACKLOG.md
- **Change:** Apply side A's own finished cure for the teeth at a car's shadow and the hard edge of a far roof's shade, at High first, and at Standard if the time allows.
- **Effect:** READ: .6 to .8 ms at 3840 x 2160 on an RTX 4000. ESTIMATE by pixels: about .25 ms at High (2.72 million), about .1 ms at Standard (1.15 million) on that card.
- **Evidence:** BACKLOG, 'Shadows of the sun on cars': held back only because it was to be measured on a Mac at full desktop size first.
- **Proof:** `--bench` on the real card, before and after; the car and roof views named there; Microsoft's compiler on light.frag.
- **Risk:** The branch car-light (48e9bc674) is not on GitHub: ask side A for it. On a slow Mac the millisecond may cost pixels, so tie it to the tier.
- **Cost to the picture:** none
- **Hours:** 3

#### realism 11. Which camera reads as a photograph: a blind choice before anything else is graded

- **Where:** src/render.cpp (kPresets, gFilmed), shaders/camera.glsl (uEven, uShade, saturation), src/main.cpp line 214
- **Change:** Twelve views by day in three looks: today's, the finished 'Look of the phone films' from the menu, and one between (sky less blue, broad contrasts kept at .88 instead of .77 and .74). Mixed with photographs, shown to fresh readers and then to both owners. The winner becomes the default online.
- **Effect:** 0 ms, 0 MB. Touches every picture of every player.
- **Evidence:** docs/img/low.jpg and walk_spring.jpg: deep blue over bright stone with opened shade looks like a processed picture. TECHNICAL, 'The camera': this evening-out is deliberate, fitted to 16 telephone photographs, so it needs a choice by people and not a taste of mine.
- **Proof:** Counted choices: at least 16 of 24 for one look, else nothing is changed.
- **Risk:** The ordinary look may not change without both owners' yes (rule in COORDINATION). Skin was approved through today's curve and must be looked at again.
- **Cost to the picture:** none; a matter of taste that both owners decide
- **Hours:** 4

#### realism 12. Pictures from real graphics cards, so that realism is judged on what players see

- **Where:** web/check.js and src/check.cpp ('Test this device'), docs/ONLINE.md
- **Change:** After its walk the test offers a button that saves four stills of the finished picture (standing, walking, a face at 2 m, night) with a line of numbers as files on the player's own computer. Nothing is sent. Both owners run it once per release at Standard and High. These stills go to fresh readers beside photographs, always the same 12 places, one mark each.
- **Effect:** No change for a player. Turns 'almost indistinguishable' into a number per release and per tier, and shows what motion does at 50 to 70 % of the lines.
- **Evidence:** Every browser picture I found was drawn in software at 640 x 360 or less. ONLINE.md says the same of its table on few pixels: 'not on a graphics card'. The dotted sky in v20 could not be judged because only a few frames had been drawn.
- **Proof:** The four stills of the owner's M5 and of the Windows PC exist and one round of marks is written down.
- **Risk:** Reading the canvas back has to happen in the same frame, or it comes out black. A person in the still must be a ready character, never a player's own face.
- **Cost to the picture:** none
- **Hours:** 5

### Critic on this area

- 1. No more clones: **yes**. Read: characters.json holds three fixed looks. Giving colours at the door costs nothing and mends the first thing seen at the entrance. The wardrobe part has to wait for the passers-by's commit, which changes the same people.cpp.
- 2. The 24 new heads for passers-by in the browser: **partly**. Read: faceFor returns 0 in a browser and web_bundle.py leaves the files out. Strong for the picture, but 24 hours, 20 to 23 MB on the card (estimate) and one more light program. That program must be the skinlight.glsl of the players' heads, not a third one; side A was asked at 06:31 and has not answered. After faces 1.
- 3. String lights as points in the finished picture: **partly**. Read: the lower size is 1.55 drawn pixels, so the spots grow when fewer lines are drawn. A first cure (66207d661) is already on interact-1. The new way looks into a coarser depth picture and may flicker at trunks. Good value, once that session has agreed.
- 4. Bare twigs may not outshine the sky: **partly**. The fault is measured on a small JPEG sheet with sharpening in it, so its size is unsure and its cause unknown, as the report says. First the four tries at one view.
- 5. Faces that live: **partly**. Read: 'speaks' has no caller but its test. The old heads have no shapes for it, so it hangs on 2 or on the players' new heads.
- 6. Others can be heard walking: **yes**. Read: sound_world.cpp uses passers-by for umbrellas only. Four hours, no download, by its own estimate.
- 7. Veil and broken clouds without the popcorn: **not checked**. I did not look at the pictures. It changes the light and side A's file.
- 8. People do not all stand alike: **not checked**. Bodies are side A's, 16 hours. Agree first who does it.
- 9. Lawns that stay grass beyond the blades: **not checked**. Plausible, but it makes the longest program longer, which is the wrong way for Windows. After its bench.
- 10. The wide shade of the sun outdoors at High: **partly**. The three edits do stand in main's BACKLOG (line 258), but with the condition to measure on the owner's Mac first. That still holds.
- 11. Which camera reads as a photograph: **partly**. A matter of taste for both owners; the look of skin was agreed through today's curve. Not now.
- 12. Pictures from real graphics cards: **yes**. Every judgement so far rests on software drawing at 640 x 360 or less. Join it with the one new report form.

### Unknown

- How the browser's picture looks on a real card, standing or in motion. I found no still from one. Whether chequered rims on moving people, smear and noise are visible at 50 to 70 % of the lines on an M5 or a Windows PC is open.
- Milliseconds of the new heads in a browser, on any card. TECHNICAL.md gives no price per head, and I started no engine.
- The cause of the twigs that outshine the sky: light on twigs, putting together of frames, or sharpening. I measured the fault on one JPEG sheet; the trees are small there.
- Whether the walkers in the cloned outfit were characters of absent players or the test's own visitors. That nothing varies the three ready characters is read from the code; the number of clones a visitor meets today depends on who has joined.
- Whether the films contain close views of hands, cloth in motion and gait to compare with. The films are not on this machine, so gait and cloth are judged from the written lists only.
- Sound: I found no judgement by a listener. What gives it away besides the missing footsteps is not known.
- What telephones will show: no picture of the present world at the telephone tier was among those I looked at, so all 'phones' entries follow from the code and the agreed purse.
- Where side A stands with heads from photographs: asked on 28 December 06:22, no answer read. The players' own faces belong to that work and are left out of the ranking, though they weigh as much as number 2.
- Effort is an estimate in hours of one agent session with build, cook, tests and pictures on this shared machine, judged by similar jobs in MERGE_NOTES (for example the last test chain ran from 03:04 to 05:28). Waiting for an owner's yes is not included.
- What rain costs and shows on a real card in the browser; the reflections of moving people in wet ground (BACKLOG 41) were not looked at in any picture.
