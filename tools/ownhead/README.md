# From a photograph to a head, in the browser

The maker that `web/ownhead/` runs in the page (docs/OWNHEADS.md says what comes out), grown out of the prototype in `tools/person/own/lab`.

- `src/*.cpp`: the sums, C++ without any library. `head.h` is the map of it: what is known of a person on the way and the steps. Built for the page by `build.sh page DIR`, for the tests here by `build.sh lab OUT.so`.
- `pack.py`: what is needed of Google's GNM Head, with the error model of the landmarks and side A's mean skin -> `assets/ownhead/`.
- `own.py`: the same C++ from Python, with the lab's renderer: `own.py LIB.so sheet OUT.jpg PICTURE...`.
- `src/grow.*`, `src/grow_beard.cpp`: hair and beards as strands: followed through the photograph along its own directions, lifted onto the shell of `hair.cpp`, led back to the scalp; the rest grown from evenly spread roots. What comes out stands in docs/OWNHEADS.md, "Strands".
- `lab.cpp`: the maker without a browser, on what the nets once saw (`tests/ownhead/make.mjs --keep DIR`), with the guides drawn over the photograph. `sheet.mjs`: photographs beside heads in the engine's shaders, with colour and outline measured.

Test pictures show made-up people only and are never kept here, nor are heads made from them.

## Points of another net

The shape is fitted to a set of points (`Marks` in `src/head.h`): MediaPipe's 468, or those of another net if `model.bin` holds a second set.

- `marks.py MODEL.bin POINTS.npz OUT.bin` puts the set in: corners and shares of each point on the packed mesh, the net's mean error by turn of the head, each point's variance, what they are off together. Any number of points, with depth or without. The head of the file says it in full.
- In the program: `own_finer(points, n)` after `own_points()` and before step 0; x, y and spread of each point, in pixels of the framed picture. It gives 0 if the model has no such set or another number. Without the call everything is as before, to the bit.
- Only the shape comes from them. Lids, lips, glasses and masks keep MediaPipe's 478, so `own_points()` is still needed.
- Tried with 300 points of heads of known shape, .4 mm of noise, turned up to 34 degrees: .9 mm off over the face.
- Further pictures (`own_sides`) then share one shape with the first: each that comes with `own_finer` points of its own leaves what it says of the shape, and the main one, which comes last, takes it in. One that shows somebody else is left out (`SAME` in `src/fit.cpp`). On 20 heads of known shape with made points, 1.2 mm off in patches that differ from picture to picture: 1.29 mm with one picture, .86 with three, 1.33 with two of somebody else beside it. Not done with MediaPipe's points: their errors are the same from every side.
