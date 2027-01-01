# Handover: the door that opens earlier (unfinished, 30 December 2026)

**Since 31 December finished in `tools/web_bundle.py` and `tools/door_marks.py`: how, and what is still to do, stands in `docs/WEBSPEED.md`. What follows is how it stood before.**

What nobody sees from the gate need not come before the first picture. The code is in this commit, but **switched off**: it only acts on files that carry a fourth field in the list `gate` of `world.json`, and `tools/web_bundle.py` does not write one. Without it nothing changes.

## How it works
- `web/loader.js`: files with the mark (`spared`) come after the first picture, turn LATER, before what is fetched for later. `Module.spare(name)` tells the engine.
- `src/nearby.cpp` (`sparedAtDoor`), `src/distant.cpp` (`spared`): the door does not wait for them.
- `tools/door_marks.py SITE CSV` sets the marks in a finished site, for trials. The table is `docs/world/first_picture_pixels.csv` of commit 99838b664 (branch claude/interact-1-next), counted on the fourth's world. **The pack numbers are only right for that world**; for another one the table has to be counted anew.
- `web/test/first_frozen.mjs` draws the very first picture in eight directions, with the engine frozen at that moment.

## Measured
Standard, a trial cook of the fourth's world, first visit, Enter at once, `wait.mjs`, two pairs each. Bound: not one pixel in eight views, 147 files, 11.5 MB.

| Line | First picture before | after |
|---|---|---|
| 10 Mbit | 107.2, 107.0 s | 97.9, 97.9 s |
| 50 Mbit | 22.6, 22.9 s | 21.4, 22.2 s |

At 50 Mbit **the line sets the pace**, not the computing, as was said before: it runs almost full until second 20 (122 MB before the first picture), then the engine needs some 1.4 s, 1.29 s of it in a single step ("Opening the gate"). What is in that step is not known yet.

## Looked at
First picture frozen, eight directions, beside today's, by eye:
- 27 December, noon and low sun: no difference found but passers-by and clouds; shadows looked at closely in three places with the low sun.
- 1 May, noon: straight ahead only. A full series was begun, seven of eight pictures were made for the new version, and nobody has looked at them.
- Night: not done.

## Still to do
1. May in all directions, night; then 2 s and 10 s after the first picture.
2. The table does not know shadows and mirrors, nor the 72 packs that the list of the first picture lacks because it is made 180 pixels high (`tools/web_build.sh`). The cook session meant to count both on the fifth's world. A complete list by itself made the start slower (10 Mbit 108.9 s, 50 Mbit 24.2 s): do not take it over alone.
3. Let `web_bundle.py` write the marks from a table in `assets/world`.
4. `ui.mjs`, `line.mjs` and `short.mjs` with this code; only `loader.mjs` was run (32 good). Compiled and linked for the browser.
5. The finest bodies in `people.blk`, 7.5 of 13.9 MB by the cook session's count: only one's own before the door, reckoned some 6 s at 10 Mbit. Not begun.
6. The middle version of the trees before Low at the door: the first stand 67 to 74 m from the gate; trunk and leaves of those four kinds are 1.28 MB in the cooked files, ahead only.

## Mind
- Do not judge by cutting the line after the door opens: some packs still slip in, others each time. That is how a bare tree looked like a fault of the door; it was the half crowns (f69851102), which today's first picture has as well until a new cook.
- `near` in the report of `?check=1` (332a57ae1) has not been seen in a whole run with the engine.
