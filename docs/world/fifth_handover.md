# The fifth update: where it stands (30 December 2026, 04:30 UTC)

Branch `claude/voice`. The last page built and looked at in a browser is that of `9d4735a53`; the camera's mend was tried with the engine of `9d4735a53` and the changed shut.cpp and flags. Joined after that and not in any page yet: what can be seen (`75add966a`), vehicles (`4d15c61de`), the cure for the gaps in Low's steps after a leap (`f9a4c5cb2`), far crowns, trees, Law and Fairchild. The program for the computer was last built whole with all of these. **The last code commit after that, vectors by number (`v[c]`), has not been built whole, neither for the computer nor for the browser.**

## The fault in the browser

`(&v.x)[c]`, to read y and z of a vector by number, is not allowed in C++. gcc does what is meant. The browser's compiler takes it for "reads x alone", and goes wrong where the same function has just written y and z by name, or reads them by name afterwards. In `shut::before` (src/shut.cpp) boxes far off counted as close behind the walker: near houses the camera sat in the head. No program for the computer shows it.

- Mended in `2c6bdaff5` (shut.cpp, and `-fno-strict-aliasing` in `tools/web_build.sh` and `CMakeLists.txt`, which cures it by itself). In the browser the camera is 3.22 m away at Law, Pulitzer, Avery, Butler, CEPSR and Schermerhorn; before, 0.00 at Law and .35 at Pulitzer.
- In the last commit, not built whole: `v[c]` in src/core.h, all places changed to it, and `tools/check_shaders.py` refuses the old way (tried: it does). Not compiled yet: inside_bake, lists, occlude, render, shut, skyline, slabs, sunmaps. What `-fno-strict-aliasing` costs in the browser is not measured.

**The fourth (`73e3c2d77`): is it wrong there too? Nothing found, but the check is not finished.** shut.cpp is not in it. Of about twenty places most cannot go wrong by the rule above. The others were taken out word for word and run with the browser's compiler, with and without the assumption, on random numbers: the two in sunmaps.cpp, the sky's solve in daylight.cpp, skyP in render.cpp, bounce.cpp, the order in lists.cpp, `ahead` in occlude.cpp. All the same. Open: whether one of them goes wrong inside its whole function, as shut did. For that `web/test/sent.mjs` writes down what an engine sends to the graphics card (written, never run): build the engine of `73e3c2d77` twice, with and without `-fno-strict-aliasing`, and compare the two files. FrameData is in src/render.h; `turn` begins at number 452, `skyP` at 556.

## Joined for the new cook

- Far crowns whole (`f69851103`; the name `f69851102` in some messages is a slip).
- The trees' own commits up to `0ac612886`, picked one by one, without side A's landings after `1d36f0de0`. The haze (switch `veil`) stays off, and so does `openshade`.
- Law's plaza windows and Fairchild's lower door from claude/threshold `f5347a8ed`: **the source alone. `law.pak`, `law.plan`, `fairchild.pak`, `fairchild.plan` are the old ones and do not fit it.**

## Next, in this order

1. Build natively and for the browser; shader check, all walks, `--walk doorway`.
2. Bake: `build/morningside --insidelight law`, the same for `fairchild`, then `--insideshade all` (8 GB, nothing beside it).
3. Take `fbe4b4b26` (claude/next2: world version 13, crowns measured in the cook; reads no older blocks). The trees session names `5f3bcca40` as its head for the cook; it holds side A's main up to `40bc4466b`, which was to stay out: to be decided. Its darker mulch is not here.
4. A new map for passers-by: two lindens stand on 116th Street now (`--nav`).
5. Cook, then the page, then the tests below.

Not joined: the mend of the print indoors (`assets/type/pages.png missing: sheets are blank`, seen on the page of `9d4735a53`), dots under cars (`b7ebbbc6a`, `e3fc1089d`), `332a57ae1`, the cure of the haze's cost.

## Tested

- On `f08790505`: all walks, `--crowd` (.30 ms a step, 418 people), Mac check, all shaders.
- On `9d4735a53`: people through the doors at two changes of lectures: at doors with rooms nobody begins or vanishes in sight, longest wait 12 s. At two doors without rooms, (-159, -64) and (-124, -64), some do. In the browser: the station with people and train, once; leaps into John Jay and the Law School without an error of WebGL. First picture 28.3 to 33.8 MB, and 1.9 to 4.3 for the light.
- From cooked blocks natively, `--walk doorway` finds two bad ways each at Avery (opened with E: the camera within half a metre) and at Pulitzer (at ten pictures a second). Not looked into.

## Not tested

Not tried: telephones; a real graphics card, above all at High; a Windows PC; many visitors at once. Pictures were looked at on a computer without a graphics card, at one to a few pictures a second. Other people in mirroring windows were not seen. The Law School's rooms with the sun moving at the moment of a leap were only seen from a bad place. People at tables in Ferris and in Room 209 were looked at in the program for the computer, in the browser only those in John Jay. A head made from a photograph beside passers-by was looked at in daylight only with a drawn test head, in the program for the computer.

For the fifth besides: `grow`, `ui`, `two`, `loader`, `short`, `line`, `lites`, `tight` and the guard `made.mjs` have not run on any page after `73e3c2d77`; the draws of the station with and without its people were not counted; College Walk, the lawns, the Law School at night, cars and shoes were not looked at in the browser by this session.
