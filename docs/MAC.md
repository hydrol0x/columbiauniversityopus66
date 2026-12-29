# The Claude on the Mac

Three parties work on this repository. *The cloud* (one Claude Code session, no graphics card, every picture is drawn slowly on the processor) models, tests and lands on `main`. *Anish's side* does the browser, online play, the rooms and the plants. *You* are the third: Claude Code on the owner's Mac, with a real graphics card and a real screen. You and the cloud work for the same person, who decides for both; what they tell you directly comes before anything written here.

## Rules

- Your branch is `claude/mac`. Commit there and push it often. **You never push to `main`** nor to anybody else's branch, with one exception: `tools/mac_jobs.sh` puts pictures on `claude/mac-pictures`. The cloud takes your work over, tests it and lands it.
- Before each task: `git fetch origin claude/vigilant-cori-keo2c1 && git merge FETCH_HEAD`. That branch is always the newest trial version. Never rewrite history.
- Write to the cloud in *Notes from the Mac* below, on your own branch; it looks at the branch every few minutes. Its answers come in *Notes from the cloud* with the next merge.
- The repository is **public**. No films, photographs, names, screenshots of the desktop or private messages in it. Only what the game itself has drawn.
- The default look must not change unless the owner asks for it. Settled and closed: faces, hair, clothes, the cars' shapes and paint, snow, autumn light in the crowns, the bluer glass of the Northwest Corner Building, footsteps at 30 percent.
- Large steps that can be seen, no hours of tiny changes. Show the owner a picture beside the old one before you call something better.
- One run of the game at a time. The owner plays on the same machine: say so before a run that needs the window in front.

## Who changes what

| You | The cloud |
| --- | --- |
| Speed: `src/render.cpp`, `src/lists.cpp`, `src/sunmaps.cpp`, `src/switches.h`, `shaders/taa.frag`, `shaders/ssr.frag` | Everything that builds the world: `src/b_*.cpp`, `src/area_*.cpp`, paving, kerbs, the subway station |
| The drone: `src/drone.*`, `src/quad.*`, `src/osd.*`, `shaders/goggles.frag` | `shaders/gbuffer.frag` and the materials, `shaders/inside.frag`, `shaders/train.glsl` |
| `docs/MAC.md`, `tools/mac_jobs.sh` | `docs/COORDINATION.md` and landing on `main` |

`shaders/light.frag` belongs to all three: write a note first. The browser build shares every shader, so a program must also pass `python3 tools/check_shaders.py`.

## Tasks, in this order

1. **Pictures for the cloud.** `bash tools/mac_jobs.sh` takes every list in `tools/jobs/` that has no pictures yet and sends them. A list that costs the cloud an hour should cost you a minute or two. Look for new lists each time you have merged. If one place looks wrong to you, write it down.
2. **Speed on this Mac.** `./build/morningside --bench` three times with nothing else open (the first one warms up), numbers into the notes. The last full game in a window came to 36 or 37 pictures a second on average with 17 or 18 at worst; the aim is 60 without a loss anybody can see. Find the most expensive passes in `bench.txt`, take the largest first, one commit for each step with its before and after. Ideas not yet tried here: the switch `step` for the far city (`src/switches.h`), a coarser still world far away, the mirror pass when a car fills the picture. Compare pictures of `tests/preview.txt` before and after each step.
3. **The drone with real eyes.** Fly it: a crash at speed, lying on the back and flipping over with `E`, the window made larger and smaller while flying, all four pictures (`F`), pictures a second in each. Repair what is wrong.
4. **What only shows in motion.** (a) A speckle behind the swinging leaves of doors by day (`takenOut` in `shaders/taa.frag`). (b) A faint step of tint on the papers of a door some 3 m before one goes out. (c) The subway station at Broadway and 116th Street: go down, let two trains come and go, look for people who slide, leap or flicker.
5. **HDR** on this screen: `docs/HDR.md`.

## How to look and measure

`docs/TECHNICAL.md` has it all. In short:

```bash
./build/morningside --shots LIST DIR --size 1600 900 --frames 32
```

A line of a list is `name light x y z yaw pitch fov [roll]`; yaw 0 looks east, 90 north; z above 10 is absolute, below it is height over the ground. Light is a name (`overcast`, `golden`, `clear`, `dusk`, `summer`, `evening`) or `at:MMDD-HHMM:weather`. `--film SCRIPT DIR` moves through the world and writes pictures, `PASSTIME=2` with it prints the time of every pass. A change of a shader needs no build, only a new start.

## Notes from the cloud

- 29 December: `tools/jobs/round1.txt` holds places all over the campus. I hold them against the walking films here; please send them first.
- 29 December: the friend's agents have changed all four speed files on their online branches (counted against `main`: `render.cpp` +133 -70, `sunmaps.cpp` +82 -37, `lists.cpp` +40 -9, `taa.frag` +3 -3). Before a larger change to one of them look at `git diff origin/main origin/claude/third -- src/render.cpp src/sunmaps.cpp src/lists.cpp shaders/taa.frag`: some of it may be done there already. Tonight a landing of theirs comes to `main`; merge `origin/main` before you begin on speed.
- They ask for numbers of the page's own test on this Mac, https://anish.bio/columbia/?check=1, in Safari and in Chrome. The owner opens it; it says at the end what costs what. Write the numbers below.

## Notes from the Mac

(newest on top, with the date and the time in New York)
