# Going online: two ways

Written in the night of 1 January 2027 for noon in New York (17:00 UTC). Nothing here has been done; nothing is online but the old page `v/6ecb2985c6` with world `world-77fb7c484b.json`. What is measured says so, the rest is reckoned or taken from the handover of 30 December (`docs/handover/HANDOVER.md` on `claude/handover`).

| | A: the fourth update | B: today's `main` |
|---|---|---|
| what it is | page `v/fa4b4ad1d1`, world `world-41144ae18c.json`, from 73e3c2d77 (29 December) | everything since: campus of 2026, rooms with their new light, cars, hair, leaves, this night's work |
| state | laid out completely: page in the website's repository, world uploaded as a version of the server, not switched on | see "B: what is missing" |
| who | the partner's accounts, both steps | our side builds, the partner's accounts put it up |
| time | 15 minutes with a visit in between | see below |
| risk | small; tested by its makers, known flaws below | not small: see below |

**Both the server and the page's host belong to the partner's side.** Nobody on our side can do the last steps, whichever way is taken: neither address can be reached from the machine our helpers work on (its network refuses both). So the partner, or an agent of theirs with their Cloudflare account and the website's repository, has to be there at the time. That is the first thing to settle.

## A, step by step

1. *Partner.* Look first: `curl -sI https://anish.bio/columbia/v/fa4b4ad1d1/app.js` says 200.
2. *Partner.* In `server/`, signed in at Cloudflare: `npx wrangler versions list` shows `d65781f6-df88-47f6-a3cb-89d24c7f229d`. Then `npx wrangler versions deploy d65781f6-df88-47f6-a3cb-89d24c7f229d@100%`. Only files are added; the program and the database with the characters stay as they are. Never `wrangler deploy` here: that would upload whatever lies in `build-web/publish/data`.
3. *Anybody.* `curl -sI https://campus.morningside.workers.dev/world-41144ae18c.json` and the same for `world-77fb7c484b.json`: both 200. The second is for those who are walking and for browsers that keep the old page for ten minutes. If the second is missing, go back (below) and ask.
4. *Anybody.* Open the page that is online, as before: it must still start.
5. *Partner.* In the website's repository: `index_fourth.html` (on `claude/handover`, `docs/handover/`) becomes `columbia/index.html`; commit, push. One or two minutes until it is there.
6. *Everybody.* A visit on a real computer: enter, walk from the gate to Low, in by a door and out again, evening by the menu, a second browser beside it: both see each other. Once on a Mac, once on Windows; `?check=1` says what the card makes of it.

**Way back**, in this order: take back the commit of step 5, wait until the old page is there, then `npx wrangler versions deploy bca596a7-acbd-4822-af59-6fbef521c9b3@100%`. Five minutes.

Known flaws of A: gaps in Low's steps for some seconds after a jump; the Law School's left doors black at night; Pupin's side bays dark; printed sheets indoors blank; far crowns lack their western half (so it is online today as well). Never tried: a real graphics card, Windows, many visitors at once. The visit between steps 2 and 5 was never made.

## B, step by step

1. *Ours.* All helpers have landed, `main` stands still. A clean tree of it with an `assets` folder of its own.
2. *Ours.* `setsid nohup tools/cook/launch.sh > /dev/null 2>&1 &` and `tail -f build-web/all.txt`. One script from the native build to the two folders, in the stages of the table below. It stops at the first thing that is wrong and says which; `tools/cook/launch.sh STAGE` goes on from there. It needs emscripten 3.1.60 or newer; with an older engine it makes folders for this computer only.
3. *Ours.* Commit what it says: `assets/world/seen.blk`, `assets/world/gate*.txt`.
4. *Ours.* Look at the pictures of its visit, then `web/test/draws.mjs`, `two.mjs`, `rooms.mjs`, `jump.mjs` with the real engine.
5. *Ours.* The last stage again with the real addresses, given by hand (`SERVER= DATA= PAGE=`).
6. *Partner.* Gets `build-web/publish/site` and `data`. **The files of the versions before have to be in `data` too** (`--keep 2` only knows what was built in the same folder): the partner lays ours into the folder of their last upload, or whoever is walking loses the world.
7. *Partner.* `npx wrangler versions upload`, then `versions deploy` with the number it prints. The world first, the page after, as in A.
8. The visit of A.6.

**Way back**: the same as in A, with the version that was online before.

### The stages, and what they take

Measured in the night of 1 January on four processors without a graphics card, with the world as it was when the night began and other work beside it. Only tier 1 (Standard) was tried. Memory is the largest single program; least free was never under 850 MB.

| stage | what it does | time | memory | writes |
|---|---|---|---|---|
| native | the program for this computer, shader check | not measured here | | |
| engine | the program for the browser | 74 s when only the last step is new; a full one some minutes more. Tried with 3.1.6 and stand-ins only | 0.4 GB | 5 MB |
| cook | the whole world as it is (tier 3) | 3.5 min | 8.6 GB | 1.7 GB |
| far | light versions of 552 squares for the distance | **the long one**: about 16 processor seconds a square near the campus, so up to 40 minutes with the machine to itself, 90 beside other work (reckoned from 23 squares). `FARTIME=1800` gives it half an hour and goes on with what is finished. 23 finished squares put in: 23 s | 2.2 GB | about 1.5 MB a square |
| plants | trees far off | 3 s | 0.5 GB | 4 MB |
| see | what houses hide, for the changed campus | not tried; some 15 min by its description | | `assets/world/seen.blk` |
| tiers | the world for one tier, then what the first picture shows | tier 1: 3 min and 6 min. Tier 2 takes longer for the second part (13 min by its description) | 5.4 GB | 1.1 GB, nearly all of it new |
| second | the same again if the list of the first picture is new | 7 min; after that the list stood | 4.7 GB | |
| bundle | the pieces as they are fetched | tier 1 from nothing, packed the quick way (`QUICK=1`): some 25 min with one to two cores beside other work; what has not changed is taken again. Packed in full about ten times as long, by its description, for some percent fewer bytes | 3.4 GB for a moment at the start, then 1.5 GB | 0.9 GB, and as much again in `build-web/tmp` |
| page | the page's own files, the maker of heads | 45 s | 0.4 GB | |
| visit | Chromium walks through it (`VISIT=`) | | | |
| publish | the two folders | not tried: `web/vision` is missing | | |

**Far squares that are missing leave no hole:** the cook makes the older light version for them, coarser and about twice as large on the card. What is finished is kept in `build-web/farkeep` and taken again as long as the square itself has not changed: a changed house costs its square, shaders and the page cost none. `FARNOW=1 ONLY=1 tools/cook/launch.sh far` says in half a minute how many still hold.

**What a visitor fetches at Standard** (packed the quick way): 77.6 MB before one enters, 136.5 MB after that, 498 MB in 3,045 pieces for those who walk everywhere, 155 MB for all rooms together.

**Only tier 1 ready at noon?** Tier 1 is Standard. Telephones (Low) and strong cards (High) ask for worlds of their own, tiers 0 and 2. By the page's code (`web/loader.js`), not tried: where a tier is missing it takes the next lower one, and a telephone, for which there is none, takes tier 1. So a strong card would only see Standard: coarser pictures, and the full buildings in a smaller ring. **A telephone would have to carry a world that is too large for it** and may be thrown out while loading. So version B needs tier 0 as well: `launch.sh` makes 1 and 0, and 2 only when it is asked (`TIERS="1 0 2"`).

## B: what is missing (state of 1 January, 10:30 UTC)

| | what | who |
|---|---|---|
| 1 | The world of the finished `main` is not cooked. A whole trial went through this night up to tier 1 (table above); the guard of the far crowns let all 447 kinds pass after three mends. After the merge it all has to be done once more: about 25 minutes for tier 1, the two others about as long each, and what time the far squares are given | ours |
| 2 | `assets/world/seen.blk` is older than the campus of today: what now shows where a house hid it before may be missing in the picture. Looking again (`--see`) takes a quarter of an hour on four processors | ours |
| 3 | emscripten 3.1.60. Here is 3.1.6, with stand-ins for what it does not know; such an engine is for trying, not for visitors | owner's yes, or the partner builds the engine |
| 4 | `web/vision` (17 MB, `tools/fetch_vision.sh`): without it `tools/publish.sh` refuses, and no face could be made from a photograph | owner's yes |
| 5 | **Windows.** 56 shader files with 1,106 new lines have come since the fourth update, and none has been through Microsoft's compiler. Once one program took more than five minutes there and the browser gave up. Whoever has a Windows computer has to open the page before everybody does | somebody with Windows |
| 6 | No real graphics card, Mac, telephone or line has seen this page | everybody |
| 7 | The files have to reach the partner: some 2 GB | both |

Recommended as long as 1 to 5 stand: **A at noon; B later the same way, first as a version for trying (docs/HOSTING.md, "Trying a version").** That trial needs the partner as well. It does not touch the live page: a folder of its own, a server of its own with an empty database.
