# The campus on the owner's own telephone: what the trial needs

State of 29 December 2026, `claude/fast-phones` 241aeb4d (engine and world of `claude/third` 3733f831e). Telephones stay closed to visitors; this page is for one trial behind a key.

**What has to go up.** The world of telephones is one of its own. Over a world that is online with Standard and High, these are new:

| | files | MB |
|---|---|---|
| before the door | 87 | 34 |
| after it (grass, birds, far copies) | 218 | 92 |
| squares and packs, each fetched when one comes near | 4,008 | 606 |
| **together** | **4,313** | **731** |

Light, sounds, the insides of the houses and the pictures of 512 dots (97 files, 194 MB) are shared with the others or, where the online world has none for telephones, come on top: some 20 MB more. The page itself has 69 MB, most of it bodies and the finder of faces, as today.

**Can it lie over the blocks of this morning's world?** Only if telephones' blocks are among them, cooked with the same engine. Where a world went up with `--tiers 12` they are not, and 731 MB are too much to lie beside the page (`--over` stops at 150 MB). Then the 4,313 files go into the store: mind its 20,000. Page, engine and world must come from one commit.

**What one telephone fetches:** some 34 MB of blocks, 15 of pictures, sky and engine, 30 to 38 of squares for the first picture, 2 to 4 of light: 85 to 90 MB before the door, some 100 more within the first minutes. Use Wi-Fi.

**Five minutes, on the telephone:**

1. Close all other apps. Charger out, sound on.
2. Open the address you were given; it ends in `probe.html?campus#...`. Press "Start the test". One minute. The page may vanish or load again by itself: that belongs to it. Come back to it if it does.
3. Press "Send the result", with the name of the telephone. It is one line.
4. Press "Go on to the campus". Choose a name, go in. Walk two minutes: College Walk, up the steps to Low, into Low, out again.
5. Open the same address with `?check=1` in place of `probe.html?campus`. It flies past the heavy places by itself, one to two minutes. Press "Send result".
6. If the telephone is hot, or it got slower towards the end, or it broke off: write down where.

**What comes back by itself**

- From the probe, only what you copy: how much page memory it gives before it ends the page, how much of the card, how fast it fills it.
- From `?check=1`, only when you press "Send result": pictures a second at five places and how even they are, page and card time, share of the pixels drawn, page memory taken and in use, what was asked of the card, seconds until the first picture, the kind of telephone.
- If the page dies: the next start knows how far it had come (download, world, programs, first picture, walk) and begins one step lighter. That stays on the telephone.
- **Heat: no browser tells it.** What shows it is `?check=1` a second time right after: fewer pictures a second with a warm telephone.

**Where I expect trouble.** Measured is only Chromium pretending to be a telephone, never a real one, never Safari.

- The page needs 390 MB at most and takes 448; the card up to about 890 MB at Low (goal 450). iPhones count both together, some 1.35 GB. **Reckoned, not known:** with 8 GB of memory (iPhone 15 Pro and later) it has the best chance; with 6 GB it may be ended at Low or in a house; with 4 GB or less (iPhone 11, SE and older) I expect it to be ended.
- Android telephones with 8 GB and a graphics chip of the last three years: likely. With 4 GB or cheap chips: too slow or ended.
- It needs WebGL 2 with drawing to half-precision numbers and ETC2 pictures. Without the first it says so before anything large is fetched.
- "Low Power Mode" holds iPhones at 30 pictures a second: switch it off for the trial.

The probe comes first for that reason: if it gives less than about 450 MB for the page or 900 for the card, walking on is not worth the 90 MB.

## The probe alone

One file, `web/dev/probe.html`, 18 kB; it needs no other file, no server and no key, and may lie under any name on any page (`tools/publish.py` lays it at `probe.html`). It downloads nothing and sends nothing. Three stairs of 32 MB, each in a fresh page: 448 MB of page and then graphics on top, graphics alone, page alone, each up to 1,408 MB in all; about half a minute on a computer.

- **Whether the browser is about to end the page cannot be known beforehand**: none tells. So every step is written down before it is taken, and a page that was ended says on reopening where it had been and goes on with the next part.
- **The result, one line, holds:** iPhone, iPad or Android and the number of its system; the browser and its number; the name that the browser gives the graphics; the megabytes of the three parts and how each ended; whether the graphics can draw into half numbers and read ETC2 pictures, without which the campus does not run. No name, no place, no address, nothing else.
- **On the telephone** stays nothing: the note goes when the result is sent or copied, when the page is left, or when it is opened a day later.
- Tried in Chromium pretending to be a telephone, with a page killed and one reloaded by hand (`web/test/probe.mjs`); on no real telephone.
