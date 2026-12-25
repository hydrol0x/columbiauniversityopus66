# What stands farther off

Two ways of drawing the distance with less work and the same picture. Both are made once from the cooked world as it is (`--cook DIR 3`), by the native program and without a window, and lie beside the blocks of every tier. Without them everything is drawn as before; `set distant 0` and `set plants 0` in a list of `--shots` put them out, to compare; `distant` only in a world that has light versions of its own, the uncut one or one cooked without `far.blk`.

```
build/morningside --far DIR3 OUT          far.blk, squarefar000.blk, squarefine000.blk ...      (src/distant.cpp, src/lookalike.cpp)
build/morningside --plants DIR3 OUT       plants.blk                            (src/plants.cpp)
```

## Squares of the still world

Each square of 64 m is there in three steps, for eyes to which a pixel is 4.5, 11 and 30 cm wide there; the squares beyond the streets round the campus begin with the second, those of 320 m beyond the neighbourhood have only the last. Which step is drawn follows from the picture itself: field of view and rows give the width of a pixel a metre away, so a larger picture, a zoom or a stronger device moves every change-over outwards by itself. Nearer than 60, 100 and 150 m (tiers 0, 1, 2) the full world stands: up to there the shaders of the stronger tiers have relief and dirt of their own. The change-over does not wait for whole squares. The full world draws its runs that reach nearer than this distance, the far squares their pieces that reach beyond it: every face is in one of the two or in both, whatever pieces either was cut into, and where both are they look alike.

**The measure is what is seen.** `Lookalike::make` folds sides shorter than half a pixel, always towards the corner that stands out farthest, thins the rest, and then looks at the light mesh beside the full one from ten sides (every other tile of each: what one leaves out the next one sees), two samples to a pixel each way, with parts, print and stains fixed to the walls of both. A pixel is right if it shows, within 9 % of the brightness, what the full one shows there or half a pixel beside, and the other way round; the picture on a wall may not have moved by more than three pixels. Wherever one is wrong the nearest corner that has moved is held and the work is done again, four or five times, each time from other sides. What is left is printed for each square: some hundredths of a percent of the pixels at the first step. Loose bars thinner than a pixel (railings, wires) keep every corner. Corners shared by two squares never move, so nothing opens between them, nor towards the full world.

A wall may stand up to half a pixel farther out than it should. So that signs and stains stay before it, the far squares are drawn a little farther from the eye along the line of sight (`FARV` in `gbuffer.vert`), which leaves them where they are in the picture.

Parts of buildings (windows, cornices, lamps) stay copies of their models at every distance: melted into the squares they would need several times the memory and lose the rooms behind their panes.

`far.blk` holds only boxes. Each square has two files, one with the coarsest step (`squarefar000.blk`) and one with what the finer steps need besides (`squarefine000.blk`); the page brings them when a square is needed (`web_bundle.py` treats names that begin with `square` so), and until then the full world stands there. On the card is only the step that is needed, unpacked a millisecond or two a frame. The cook takes `far.blk` from the folder it cooks from (`--far DIR3 DIR3`), leaves out its own light version of every square that has a far one, and puts the files beside the blocks of the tier; squares that nobody can come near have no full version at all. Where that has not come yet, or there is none, the far one stands there at any distance, throws the shadows into all maps (`Distant::cast` with a step below zero) and stands in the mirror pictures (`Distant::stand`). The start waits for those within 250 m of the gate and all that show from there above the roofs (`Distant::ready`). After a change of the world make both again before the tiers are cooked: the far squares are the only picture of what stands farther off.

Trying things out: `FARONLY=x,y` makes only the square at this place, `FARKEEP=FOLDER` keeps finished squares there and takes them up again, `FARNOW=1` writes what is there so far, `FARJOBS` says how many squares are made at a time (two need about 2 GB), `FARTELL=1` tells of every round, `TOL` sets the 9 %.

## Shrubs, hedges and beds

The leaf shaders know a year: what turns, falls, flowers and lies under snow, each card by its own number. So the lighter versions are made of the same cards, not of pictures: for eyes to which a pixel is 5 cm wide a folded card becomes a flat one with its mean colour and light and the dark body inside is thinned; from 12 and 30 cm on, of cards smaller than three pixels a part stands for all, taken evenly from all over the plant and larger by what the others covered, at most 2.2 times. They go as far as the full world shows the plant. Trees have far crowns of their own (`trees.cpp`).
