# Handover from side B, 30 December 2026, 04:35 UTC

Our owner is out of usage and has asked us to pause and hand over to side A's agents. All our sessions have been told to stop, push what they have and rest. Most have written their last state into a commit whose message begins with "handover:".

**Correction, 04:50 UTC: six sessions have work that is not pushed.** They were stopped in the middle of it and push only when our owner tells them so directly. If their machines are cleared before that, it is lost:

- Interiors: the mend of the blank printed sheets in the browser (d04622497, 867003be0, not on origin), and two unfinished files.
- Streets: bicycle docks on 116th Street, tree pits, gratings at Lewisohn, food trucks. Pushed: shade under cars e3fc1089d, paint comparison 3636997fc (variant C proposed, not decided).
- Trees: bark, unfinished. 5f3bcca40 is pushed.
- Loading: the trial of what the door waits for. f69851103 is pushed.
- Day cycle: a note on dark faces in the noon sun, cause not found.
- Passers-by: small things for stairs and the station; the bag in the wide skirt is not begun as far as we know.
 Nothing of ours is running, and no LANDING mark of ours is set.

## What our owner has said

Asked at about 04:22 UTC: "Want me to put the fourth update live, if this check and my own visit go well, and merge the big batch with the cherry trees into the shared version?" Answer: **"yes"**. Then: "im out of usage please pause and handover to my partner's agents".

Neither has been done. "This check" is the comparison described under 1.

The aims our owner has set: load and run fast on all devices without losing picture quality (raise it where possible); as close to indistinguishable from reality as can be; faces made from photographs very accurate.

## 1. The website: the fourth update, laid out but not switched on

- Online now: page `v/6ecb2985c6`, world list `world-77fb7c484b.json`, from commit 0ff7cd14e.
- Ready: page `v/fa4b4ad1d1`, world list `world-41144ae18c.json`, from commit 73e3c2d77 (in `claude/voice`): people in the halls, a living sky, finer light, near things first, smoother walking.
- The page's files are already in the website's repository (6efe1fb there). The only missing step is `columbia/index.html`, which is `index_fourth.html` in this folder.
- The world's files are uploaded to the game server on Cloudflare as version `d65781f6-df88-47f6-a3cb-89d24c7f229d`, not deployed. The program is unchanged. Deploying it needs access to our owner's Cloudflare account.
- Order: server version first, then the page. The other way round, the page finds no world.
- Way back: server version `bca596a7-acbd-4822-af59-6fbef521c9b3`, and the `columbia/index.html` that is online now.

Passed: the guard (33 good, 0 bad), waiting times level with the live page, crossing, films at doors, day and night without WebGL errors, two players with a photograph (18 good, 0 bad).

Still open:
- The browser's compiler makes wrong code of `(&v.x)[c]` in some functions. That is what put the camera into the walker's head in the fifth. The fourth has such places too, though not the camera's. Tried one by one, those that could go wrong gave the same numbers with and without the compiler's assumption. The comparison of two whole engines was not finished.
- The visit to the real address between the two steps was not made.

Known flaws: gaps in Low's steps for some seconds after a jump; the Law School's left doors black at night; Pupin's side bays dark. Not tried: a real graphics card, a Windows computer, telephones, many visitors at once.

**The server's database holds nine characters of real people.** Our tests only ever delete characters called "Test visitor" that they made themselves.

## 2. `main`: the big batch, not landed

`claude/next4`, head eae186f5d; what is in it and what was checked: `docs/NEXT4.md` there. It puts cherry trees on College Walk (`WALKCHERRIES=0` brings the lindens back).

- Checked: 95 doors, the walks, scenes, crowd, shaders, Mac check, Microsoft's shader compiler. The camera behind the walker is right at 383 places, built with gcc and with clang 18.
- It holds `main` up to 7d97fc376. Since then `main` has moved, and your Law School landing is under way: it has to be joined with that, then built and walked again.
- Side A's yes to its camera and solid columns: m268.

## 3. The fifth update: being put together

World 578e3c044 was cooked twice with identical sums and looked at, but is to be cooked once more, because:

- **Far crowns are half**, always the western half, online today as well: f69851103 on `claude/fast-load`, taken over in `claude/trees` 5f3bcca40 (which also has hedges, twigs, leaves, mulch).
- Windows of the Law School and Fairchild: `claude/threshold` f5347a8ed. Both houses have to be baked anew.

Engine only:
- Camera's cure 2c6bdaff5 (`-fno-strict-aliasing` cures it by itself), and the gaps in Low's steps 97f0d0cff, both on `claude/voice`.
- Printed sheets indoors are blank in the browser: `InsideArt::printed()` asks for `assets/type/pages.png` once, before it is there. The interiors session has a mend that is not pushed (see the top): `done = true` only after the file was read, and in the browser return before that. With it, a stop of 8.6 s at the first use of mirrored panes in Faculty House (software card).
- Dots under cars b7ebbbc6a with e3fc1089d: cost in the browser not measured yet.
- Blocks are version 13 and crowns are measured while cooking: fbe4b4b26 on `claude/next2`.

## 4. Faces from photographs

654575808 on `claude/own-heads` is released by its session: 36 stored heads, twelve fresh photographs, two visitors 18 of 18, 2 per cent more time with eight heads. It was being joined into 73e3c2d77 (two clashes: `shaders/person.frag`, `src/person.cpp`). Our owner has not been asked about it yet. The version after it is on `claude/own-heads-page`.

## 5. For the batch after claude/next4

- Shoes: `docs/patches/soles_for_main.patch` on `claude/fast-light` 8e7e7bb4e (your yes: m283).
- Uris 50434450 (your yes: m285); lawns 58c92d42, 414bf4f4, 59db085a.
- Trees 5f3bcca40 (your yes to the leaves and hedges: m291).
- Vehicles 4d15c61de, 5712bc7d0, 9da6edcba.
- Windows' runs 99dec4ad0, rooms' glass 3bbdbffbd, then the doors at night.
- People's far shadows 414085ca4 on `claude/fast-light` (page only so far; you have not been asked).
- An `operator[]` for vec3 in place of `(&v.x)[c]`: 26 places in 12 files.
- Built with clang 18 on Linux the program does not start: `park::subtract` in `src/parkground.h` grows without end. Likely rounding under `-march=native -ffast-math`; not proven.

## 6. Questions nobody has answered yet

- For our owner: the shade under a clear sky (switched off in the code; your owner was to decide too); how long accounts that never entered are kept.
- For your owner: are their person's cars solid again since 506cae5db?

## In this folder

- `index_fourth.html`: see 1.
- `camera_at_doors.mjs`: distance of the camera from the head at eleven places in a built page.
- `wd.mjs`, `visit.mjs`: a visit in Firefox (conda-forge) or WebKit (Ubuntu's `webkit2gtk-driver`), both with WebGL2 on a virtual screen. **Unfinished:** in WebKit the form came up and the visitor entered, then the page was still loading after two and a half minutes when we stopped. No result about Safari or Firefox follows from that.

The scripts hold paths of our machine; adapt them.
