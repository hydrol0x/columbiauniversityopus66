# Side A's heads in a browser: their light on the desktop beside ours

For side A to decide on. Question: may browsers light skin, eyes and hair of the heads of `src/face.cpp` (marks 101, 107, 109 and 110) with `shaders/skinlight.glsl`, the small program that lights players' own heads? The desktop keeps `light.frag`.

| Picture | What |
|---|---|
| `near_cards.jpg` | 1.5 m, hair in cards, as a browser would have it |
| `near_hairs.jpg` | 1.5 m, hair by hair, which browsers do not draw today |
| `far.jpg` | 5, 6 and 7 m; beyond 6 m the older marks 106 and 102, faded over from 4.8 to 6 m |

kwame, greta, ife and helen; sun, low sun with the face half in shade, cloud, a lamp at night. Left or above `light.frag`, right or below ours. All pictures were made natively: "browser" means the program a browser would use, not a picture out of one.

**The same to the eye:** skin and hair near by in all four lights.
**Different:** dark irises are a little darker with ours; the darker faces are slightly darker under cloud; at 6 and 7 m grey hair in low sun is flatter and more orange, because of the older marks.

**How:** skin and eyes go through today's program unchanged. Hair gets a small one of its own with side A's own sums (`fibre()`), made only when such a head comes near.

**Microsoft's compiler**, seconds, tiers 1 / 2, on a machine that had other work: today's program 4.4 / 4.4, unchanged; that for hair 3.0 / 3.0, for cards alone 2.5 / 2.6; for comparison `light.frag` PART 2 with HEADS 46 / 29, measured at another time under more load.

**Not there yet:** the time a picture takes (being measured), a proof that the program for hair draws exactly what is shown here (these pictures come from a first version with all in one program), a real browser, and the making on demand. No code for this is in the repository.

**One condition:** `light.frag` must ask `defined(WEB) && WEB == 1` before it leaves out `HEADS`; without it the desktop lights these eyes and this hair like any plain material.
