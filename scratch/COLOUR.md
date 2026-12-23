# Brief: are the colours of our materials right?

The owner, in their own words: "can you also use some agent to run a pass examining the colors of various textures to see if some colors are off compared to high quality reference comparisons? I feel like some of our textures' colors/saturation are off, but it could be partly lighting so it's hard to fully tell".
Read BRIEF.md, TEXBRIEF.md and FILM4K.md first. S = the scratchpad.

## The problem to solve
A pixel is material x light x camera. Separate them:
1. In every compared picture estimate the camera's white balance, exposure and tone from things of known colour in the same light on the same picture (white signs and window frames, asphalt, bare concrete, galvanised steel, clean limestone measured elsewhere, sky-lit snow in the snow film), film against ours at the same solved camera. What is left after that common factor belongs to the materials.
2. Use several lights: the overcast tour (best: no shadows), the October film, the snow film, the drone films, and the owner's own photographs (S/ownphotos: contact sheets sheet0..3.jpg, list.json with time, lens, exposure; private: measure only, never copy pixels, never commit, ignore people and everything under construction). A material that is off in the same direction under all of them is wrong; one that is off under one light only points at the light: tell the light helper (through main).
3. Compare in linear light and in a perceptual space (OKLab: lightness, chroma, hue), not only the mean: also the spread between single bricks, slabs, blades and leaves, and the ratio of mortar to brick. A right mean with too little spread looks painted.
4. Look at the pairs with your own eyes too: at least 40, side by side, exposure matched. Numbers miss moss, stains and gradients.

## Materials
Everything that covers noticeable area, sorted by area times error: brick of every building (each has its own colour), mortar, limestone, terracotta, granite, bluestone, hex pavers, red and tan brick paving, asphalt, concrete, kerbs, copper green (roofs, Alma's bronze), slate and tile roofs, lawn, hedges, bark, leaves, burlap, painted metal, wood doors, glass tint, window shades, signs, car paint.
Known already: large surfaces were within about 10 % at the last fit (S/edge/mats2.py on S/edge/lf/m6), overall saturation of the picture 16.0 against 18.7 in the film; chapel mortar about 3 times too pale and its brick 1.3 to 1.8 times too bright (its helper is on it); iron too dark; roofs of Philosophy and Kent and Buell's slates too blue; chapel roof should be green glazed tile; Avery court paving too pink; Law bridge building too dark blue; Van Amringe terraces too dark; hexagons slightly pale by College Walk's gate; Fairchild and Buell windows too bright.
Tools: S/film.py (pairs at solved cameras), S/edge/lf.sh and S/edge/mats2.py (fit per material id), S/edge/tint.py.

## Fix
Correct at the root: the colour rows in kMat, per-building tints, or the texture's own statistics (gradients of colour, never a flat multiply that kills the spread). Buildings under a running helper keep their owner: hand main the numbers (building, material, ours, target) instead of editing their files. Running now: chapel/Buell, Havemeyer/Chandler, Uris, Pulitzer/Furnald, NoCo, Lerner, Law, SIPA, East Campus, Wien, cathedral, brick walls, pale stone, shrubs. Make sure no light data is missing (assets/light must be there: a clear warning is printed otherwise) before you judge anything.
Commit in batches; tell main after each.

## Report
One table: material or building, ours, reference, difference in lightness/chroma/hue, number of pictures and lights, fixed or handed on. S/colour/final_*.jpg as reference | before | after. And the answer to the owner's question in two sentences: how much was texture, how much light.
