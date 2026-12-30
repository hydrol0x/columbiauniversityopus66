# Handover: passers-by, 30 December 2026

Work stopped here at the owner's word. All code is committed; what is unfinished is listed below.

## Done since 2e2f0c1fa

- `9a4df28c0` **Feet on stairs** (`src/treads.*`, called from `People::draw`). Nine shoes of ten sink less than 5 mm (14 cm before); measured for walkers on the Low steps, `--crowd x.ppm` with `FEET=1 SHARED=1 CLOCK=1792172757`, `FLAT=1` for without. Drawing all people: .22 ms against .17 natively. Still wrong: a few looks at the edge of the landing (17 of 5081). Farther than 40 m (22 m on telephones) nothing changed. Seats on steps were moved in `People::build`, so the world has to be cooked anew for them.
- `798cf298b` **The station's crowd throws no sun shadows** below z 37 (`src/platform.cpp`, `STATIONSUN=1`: as it was). Platform with 46 people, Standard: 1455 draws before, 962 now; four native views without a differing pixel. `count` in a `--shots` list now counts the station's crowd too (`src/main.cpp`). A telephone was measured only before this change: 16 people, about 100 to 115 draws.

## Open: sunlight in the station, browser version

![left platform, right hall, below the steps for comparison](station_sun_browser.jpg)

Bright patches of sun lie on the platform and in the hall (Standard, software drawing, after about a minute there). **Settle this before the station is published.**

- Natively there is none: platform at six hours from 8:30 to 17:15, hall at 10:00 and 16:00, same cooked world.
- Not known: the cause; whether it was there before these two commits; whether it goes when the street above has loaded.
- Guesses, none tested: the street above has not loaded yet; the kept shadow maps without depth clamp in WebGL (`gCan.clamps`, `src/render.cpp`).
- An all-white floor in an earlier picture was the test's fault: it skipped drawing while moving, so the kept shadow maps stayed empty.
- The site was built from a world cooked without far squares (`NOFAR`).
- `station_sun.mjs` stands on the platform and takes pictures after 30, 120, 240 and 360 s. It was cut off after the first, which nobody has looked at. Its paths were changed for this folder and it has not run since. From the root, with `web/dev/serve.mjs 8092 --site build-web/site` running: `NODE_PATH=$(npm root -g) OUT=. node docs/people/handover/station_sun.mjs http://localhost:8092/ 1`. Then the same with a site built from `2e2f0c1fa`.

## Open: people from near

Somebody who knew nothing of the work looked at six pictures from 3.3 to 3.9 m: none passes as a photograph. First hair, then its shine, torn clothes, hands, waxy skin.

- Seen again when enlarged, not mended: fingertips come out through the back of the hand at a backpack strap (`arm_strap` / `larm_strap`, `tools/person/poses.py`; `gesture.cpp` bends the last joints less for the same reason); a gap at the hip of a jacket on somebody with crossed legs; an ear through headphones; the upper edge of jeans jagged.
- The lead's two points: fair faces in the sun are pale and flat, mostly not clipped (3 to 10 % of the pixels at the top in three faces, 29 % in one seen from the side); the cause was not found. Hair keeps coarse strands and a white sheen also with twenty frames. Both are side A's: proposals only.
- Black dots in faces are mostly from pictures of five frames; twenty are better.

## Not tested, not told

Real telephones and other devices, High and Low, the feet on stairs in the browser from near, two visitors after these commits. The lead has not been told of the two commits, and five messages from other sessions lay unread.
