# From a photograph to a head, in the browser

The maker that `web/ownhead/` runs in the page (docs/OWNHEADS.md says what comes out), grown out of the prototype in `tools/person/own/lab`.

- `src/*.cpp`: the sums, C++ without any library. `head.h` is the map of it: what is known of a person on the way and the steps. Built for the page by `build.sh page DIR`, for the tests here by `build.sh lab OUT.so`.
- `pack.py`: what is needed of Google's GNM Head, with the error model of the landmarks and side A's mean skin -> `assets/ownhead/`.
- `own.py`: the same C++ from Python, with the lab's renderer: `own.py LIB.so sheet OUT.jpg PICTURE...`.

Test pictures show made-up people only and are never kept here, nor are heads made from them.

## Points of another net

The shape is fitted to a set of points (`Marks` in `src/head.h`): MediaPipe's 468, or those of another net if `model.bin` holds a second set. It does: Google's GLR small 4.0, 729 points with how sure it is of each, of which the 552 on skin that turns with the head are used. On heads of known shape with many skins, lights and hair that hides brow and cheeks it is 2.7 mm off over the face instead of 3.6 (front), 2.6 instead of 4.4 (turned 25 to 50 degrees); on heads from another model of shapes 2.1 instead of 2.3 and 2.6.

- `half.py IN OUT 4096 flat` makes the net's file for the page (`tools/fetch_vision.sh` fetches it and does so): weights in 16 bits, answers in rows, so that MediaPipe's program runs it as an "image embedder".
- `points.py` makes the table out of what was learnt about its errors: the points on the packed mesh (its corners are not GNM's: 216 of the 552 lie between them), mean error along the axes of the head, own and shared spread in measures of the net's own sigma, for heads turned up to 20 degrees and further; the other side is a mirror image. What is known of the errors has to be learnt on heads with hair, many skins and lights: learnt on bare heads it did no good where hair hangs over the brow. `marks.py MODEL.bin POINTS.npz OUT.bin` puts it in (.14 MB). After `pack.py`, which knows nothing of it: `marks.py NEW.bin OLD.bin OUT.bin` takes it over.
- In the program: `own_finer(points, 729)` after `own_points()` and before step 0; x, y and spread of each point, in pixels of the framed picture, the middle of the first pixel at .5. It refuses (0 or less) what is no number, what the net is unsure of and what is not where MediaPipe has the face; step 0 does without it as well if the head does not fit the points to 6 mm. Then, and without the call, the shape comes from the 468 as before; number 30 of `fit` says from which.
- Only the shape comes from them. Lids, lips, glasses and masks keep MediaPipe's 478, so `own_points()` is still needed.
- The table is for photographs. The heads of `tools/person/own/lab/truth.py` are drawn with a skull up to 3 mm narrower at each side than the model has it; `points.py --drawn` makes a table that knows it, but there it changes the error by no more than .02 mm. That script, 30 heads from the front and 20 turned, the whole maker: MediaPipe's points 2.55 and 2.62 mm, GLR's 2.14 and 2.05.
- `own.py` lets GLR look as well when `web/vision` has it and Python has `ai_edge_litert`; `OWNPOINTS=0` leaves it out.
