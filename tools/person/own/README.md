# A player's own head from one photograph: prototypes of 26 December 2026

Not yet part of the game. Two halves that already meet:

- `lab/`: from a photograph to a head (Python): shape on Google's GNM Head 4.0 (Apache 2.0, github.com/google/GNM; not in this repository), colour, hair, beard, glasses, headscarf. `NOTES.txt` tells what was tried, what holds and what does not. `t_all.py` goes the whole way.
- `trial/` and `src/ownhead.*`, `src/ownhair.*`, `src/ownskin.cpp`, `shaders/face.*` (side A's, unchanged), `shaders/skinlight.glsl`, `shaders/ownscatter.frag`: heads whose corners and pictures arrive while the game runs, natively and in a browser.

The scripts expect their folders under `/work/face` (link it to wherever you work); models, networks for measuring and test pictures are fetched, never kept here. Test pictures show made-up people only.

`contact.patch` (picture: `contact.jpg`, before above, after below): one line of `contact()` in side A's `shaders/light.frag`, against `main` at c82bff3df and later. A single hair near by is a pixel wide and no wall: it takes a seventh of the sun and the ray goes on. Before, cloth under long hair was speckled. Not laid in on this branch.
