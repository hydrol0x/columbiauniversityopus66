# St Paul's Chapel - src/in_chapel.cpp
Howells & Stokes, 1904 to 1907. Tags: [D] documented, [E] measured on the film or in the engine (src/b_chapel_inside.cpp, src/b_stpauls.cpp), [P] seen on a photograph, [G] guess.

## Shell
- Short Latin cross, axis y -0.35, great door in the west porch x 67, floor z 46.87 in the nave, choir a step and a half higher (47.03) [E]. Dome on pendentives over the crossing, ring of windows below it; vaults and dome of Guastavino's tiles in herringbone, salmon to buff [D, E].
- Walls of buff Roman brick over a base of pale marble; string courses of pale terracotta; soffits of the arches coffered [D, E].
- Floor pale terrazzo and marble with a chequered border along the aisle [E].

## Furniture and glass
- Oak balconies in both transepts and over the porch, small round-arched ones in the four piers; organ cases left and right of the choir, pipes above; hexagonal pulpit; stalls of carved walnut round the apse (Florentine work) [D, E].
- Rows of loose chairs with rush seats [E], hanging crowns of bronze with candle lamps [E].
- Glass: three lancets of the apse are John La Farge's (St Paul preaching on the Areopagus), those of the transepts by others [D]. They are NOT copied: src/in_glass.h draws a composition of its own in lead and coloured glass, with figures of a few pieces.

## Second look, 27 December 2026 (this holds where a line above says otherwise)
Two panoramas of the inside in the open collection of the university's art history department (mcid.mcah.columbia.edu, work w0000573, of 2004): one from the middle of the crossing, one from the pulpit [P]. Looked at, not copied. Both lean a little and are joined badly in places, so lengths taken from them are good to some 10 in a hundred. The views `p1*` and `p2*` of tests/inside_chapel_pano.txt stand where they were taken, each a square of 90 degrees.
- **Floor** [P]: marble broken into pieces of about 2.5 cm, cream to rose; bands of pale green cipollino between three rows of small squares, cream, dark red and green; in the middle a disc of dark red marble with white veins (radius .62 m), round it a green ring, four green roundels and four red lozenges, then rings of 2 to 2.3 m and about 5 m, circles before the four piers, lozenges on the axes. Three long cracks, fine as hairs and lost in places.
- **Glass** [P]: the great windows of both transepts are NOT clear: deep blue, green and white in small pieces, two scenes one over the other in the middle light, single figures at the sides, a rim of eight fields. Ours is a composition of our own; faces are one piece of pale glass.
- **Galleries** [P]: turned balusters in pairs, garlands between them, red cloth behind, a carved beam below; in the transepts the middle part stands back about 1.5 m, iron columns under the corners. Two half bowls of milky glass and a marble tablet on the wall below.
- **Lamps** [P]: on each pier two iron arms with three tall brass candles; crown lamps with a pierced ring under tiers of white enamel in the four great arches. The one in the middle of the dome is not on the panoramas of 2004; it stays after the owner's film.
- **Choir** [P]: four steps between blocks that carry pulpit (eight sides) and eagle; three rows of oak pews with red cushions and a desk on each side; dark stalls under a panelled back; organ cases with a pediment, bare pipes beside, tall ones behind; the umbrella over the pulpit is round, red, its rim braided. A grand under a black cloth.
- **Cornice** [P]: a green band with letters of gold runs under it. They are not to be read on the pictures; ours has scrolls.
- **Light** [P]: by day too the lamps lead; the vaults are nearly black. Windows of the transepts let about 2 in a hundred through, those of the drum 2, of the apse 4; the panes are drawn as much brighter. `k.plan.key` (stops) takes the whole room down.
- Rows of chairs leave the eastern half of the crossing free, as on the panoramas; rows face the middle under the galleries.

- The box in which the room is mirrored now reaches over choir and transepts (`k.mirrorIn`); with the crossing alone the floor there turned white in full sun.

### What is still not like life (three blind readers, old against new: 3 to 5.7 on average, before round 7)
- Varnish: our wood is matt and a little pink; the real one mirrors lamps in sharp streaks. The same for the floor: no lamp is mirrored as a point.
- Carving: organ, stalls, galleries and beams are simplified; the arches have flowers in their coffers but not their dense relief.
- The figures in the glass are too large and too clear, the pieces round them a little too blue.
- The pattern of the floor in the choir is not known. The band under the cornice and the one round the apse have letters in life; ours has only touches of gold.
- A crown lamp hangs in the dome after the film of 2025; the panoramas of 2004 have none.
- In full sun the room is lit almost evenly; the sun throws no coloured light, for the light of a window has no colour yet.

## Built
The whole inside as one room, entered by the great door and either side door: narthex, nave, crossing, transepts, choir. The galleries and the crypt are closed. The older drawing of the room (src/b_chapel_inside.cpp) stays for a build without the pack and gives way where the pack exists.

## Trust
Shape and sizes come from the film. Colours, lamps, floor and furniture come from the two panoramas; the pattern of the floor in the choir is [G]. Pages of the university and the archives (columbia.edu, mcid.mcah.columbia.edu, blogs.library.columbia.edu) were not reachable from here.

## Joined state, 27 December 2026
Baked on the joined kit and meter (2f422b14). `k.plan.key` -.5 stops, `k.lampsByDay` 14. Sheet: docs/img/rooms/chapel_final.jpg, before on the left, plain `overcast` light, nothing in it that is not on the branch. One blind reader for all seven houses together, old against new in mixed order (one or two views a house): old 3, 2.5, new 6, 6; over all 13 views 4.2 and 5.7, the new one ahead in each. The aim of 7 is not reached.
Tune lamps by a real day (`at:1222-1200:overcast` in the list), not only by plain `overcast`: there lampsByDay is not applied and the lamps are some twelve times stronger beside the daylight.
