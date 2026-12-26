# A player's own head from one photograph: prototypes of 26 December 2026

Not yet part of the game. Two halves that already meet:

- `lab/`: from a photograph to a head (Python): shape on Google's GNM Head 4.0 (Apache 2.0, github.com/google/GNM; not in this repository), colour, hair, beard, glasses, headscarf. `NOTES.txt` tells what was tried, what holds and what does not. `t_all.py` goes the whole way.
- `trial/` and `src/ownhead.*`, `src/ownhair.*`, `src/ownskin.cpp`, `shaders/face.*` (side A's, unchanged), `shaders/skinlight.glsl`, `shaders/ownscatter.frag`: heads whose corners and pictures arrive while the game runs, natively and in a browser.

The scripts expect their folders under `/work/face` (link it to wherever you work); models, networks for measuring and test pictures are fetched, never kept here. Test pictures show made-up people only.
