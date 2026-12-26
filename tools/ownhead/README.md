# From a photograph to a head, in the browser

The maker that `web/ownhead/` runs in the page (docs/OWNHEADS.md says what comes out), grown out of the prototype in `tools/person/own/lab`.

- `src/*.cpp`: the sums, C++ without any library. `head.h` is the map of it: what is known of a person on the way and the steps. Built for the page by `build.sh page DIR`, for the tests here by `build.sh lab OUT.so`.
- `pack.py`: what is needed of Google's GNM Head, with the error model of the landmarks and side A's mean skin -> `assets/ownhead/`.
- `own.py`: the same C++ from Python, with the lab's renderer: `own.py LIB.so sheet OUT.jpg PICTURE...`.

Test pictures show made-up people only and are never kept here, nor are heads made from them.
