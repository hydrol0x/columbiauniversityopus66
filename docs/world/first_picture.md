# What the first picture needs

Counted on the fourth world (5ec5134b3), Standard, from the gate (0, -98, eye 1.7 m, 62 degrees), at noon on 1 May and 15 January, in four directions that make the whole circle. Each far square and each pack for which the door waits was taken away, and the places counted that show another surface or lie more than 1 % nearer or farther. The table is `first_picture_pixels.csv` (pixels of 1280 x 720, counted at 640 x 360: smaller steps than 4 are not seen). The code is `first_picture_count.patch` (`needs` and `less` in a list for `--shots`, with `FARTOO=1`).

| Fewer than N pixels | 1 May (44.7 MB): ahead | all round | 15 January (38.3 MB): ahead | all round |
|---|---|---|---|---|
| 1 | 27.6 MB | 16.2 | 24.2 | 14.6 |
| 10 | 28.5 | 17.7 | 24.8 | 15.2 |
| 30 | 29.0 | 18.6 | 25.3 | 16.1 |
| 100 | 29.8 | 20.2 | 26.7 | 18.2 |
| 300 | 31.2 | 22.7 | 28.1 | 19.6 |

So much may come after the door. MB as packed for the page; squares are 14 to 24 of them, packs the rest.

**When it is whole**, by the bytes alone:

| Door opens after | 10 Mbit, May | 50 Mbit, May | who turns at once |
|---|---|---|---|
| all, as now | 44.7 MB, 35.8 s | 7.2 s | sees everything |
| what shows anywhere round about | 28.5 MB, 22.8 s | 4.6 s | sees everything |
| what shows ahead, and so much of the rest that two seconds suffice for what is left | 26.2 MB, 20.9 s | 17.1 MB, 2.7 s | is whole after two seconds; at 10 Mbit at most 316 pixels are missing until then, at 50 Mbit up to a quarter of the picture |
| what shows ahead only | 17.1 MB, 13.7 s | 2.7 s | at 10 Mbit lacks a quarter of the picture, after 2 s 35,000 pixels, after 5 s 4,800, whole after 8 to 10 s |

January: 38.3 MB now; 23.6 what shows anywhere; 21.2 and 14.0 for the third row; 14.0 for the last.

**The finest bodies** are a row of their own: `people.blk` is 13.9 MB at Standard and 6.4 for telephones, which go without the finest mesh of everything but the heads. 7.5 MB, one's own body among them: 6 s at 10 Mbit.

**Everything of a bound away at once** (counter-test): bound 1 all round: 0 to 33 pixels in all directions, 0 to 41 from 6 m to the left, 8 to 122 to the right, at most 310 from 14 m; bound 30: 35 to 212; bound 100: 269 to 586; bound 300: 716 to 2139. Whole pictures of bounds 1 and 30 differ no more from the full one than two full ones differ from each other, with one exception:

**Shadows.** A house that nobody sees can throw its shadow into the picture (`docs/img/first_picture_bounds.jpg`, the last two). `shade.blk`, which throws the shadows of all squares, comes after the door (7.4 MB); until then only those throw one that are there. The table does not know this. It showed at noon in January and will show more with a low sun, which was not tried.

**By eye** (`docs/img/first_picture_bounds.jpg`, above everything, below without the files): up to a bound of 30 nothing was found that comes in; at 100 a white van behind the trees, at 300 pieces of a tower and of a roof. Between 1 and 30 lie only 1.5 to 2.4 MB.

Not tried: other dates than these two (a few packs are needed only in others), telephones and High, morning, evening and night, a real browser and a real card.
