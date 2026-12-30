# Trees and plants: before and after (26 December 2026)

Before on the left, after on the right, same place, light and moment: [single bare trees](trees/winter_single.jpg) (plane at 7 and 20 m, elm at 7 and 20 m, honey locust, saucer magnolia, on an empty plate), [winter on the campus](trees/winter_campus.jpg), [flags 35, 67 and 121](trees/flags_35_67_121.jpg), [summer and autumn](trees/summer_autumn.jpg).

How the twigs are drawn stands in [TECHNICAL.md](TECHNICAL.md).

## Triangles and draws of one frame, 1280 x 800, default setting

The still world is the same in both. There is no graphics card on the machine these were counted on: **the time for a frame has not been measured.**

| View | placed triangles before | after | draws before | after |
|---|---|---|---|---|
| lowpl_win | 1775920 | 1765844 | 527 | 526 |
| walk_win | 6385321 | 6315069 | 963 | 964 |
| walk_dusk | 5351679 | 5298949 | 997 | 997 |
| planes_low | 1690803 | 1688165 | 264 | 263 |
| elm_jj | 2519784 | 2490268 | 427 | 427 |
| avery_win | 1468818 | 1442518 | 292 | 289 |
| hedge_2 | 4859224 | 4853336 | 498 | 495 |
| snow | 1623257 | 1612299 | 443 | 443 |
| summer | 2188025 | 2193181 | 457 | 457 |
| autumn | 1645764 | 1622202 | 301 | 297 |
| f035 | 5893254 | 5873810 | 266 | 264 |
| f067 | 133880 | 144358 | 28 | 30 |
| f121 | 2273762 | 2249990 | 531 | 532 |

All models together: 37,147,200 triangles and 1773 MB before, 37,128,590 and 1771 MB after. No texture was added; the two twig sheets keep their size on the card.

That table was counted before side A's landing was merged in, on commit 14077dc. After the merge the twigs were drawn anew. The merged state (commit 5502b7b1) against this one:

| View | placed triangles 5502b7b1 | now | draws 5502b7b1 | now |
|---|---|---|---|---|
| walk_win | 6372017 | 6450035 | 1025 | 1027 |
| planes_low | 1756523 | 1776695 | 321 | 321 |
| elm_jj | 2518863 | 2513532 | 454 | 455 |
| f035 | 5932897 | 5942857 | 285 | 286 |
| f067 | 146658 | 153734 | 34 | 36 |
| walk_dusk | 5318858 | 5382916 | 1060 | 1061 |
| avery_win | 1648510 | 1656450 | 314 | 315 |
| summer | 2198635 | 2198921 | 471 | 471 |
| f121 | 2263012 | 2283196 | 593 | 592 |

All models together 1805 MB on 5502b7b1, 1819 MB now. College Walk has one per cent more triangles than on 5502b7b1, which had one per cent fewer than the trees before this work; that the two cancel out is reckoned, not counted, because the old trees were never run on the merged state.

## How much of the sky a crown covers

One tree from one place, 80 m away, with fields of view that make a pixel as wide as at 10, 20, 40 and 80 m; share of the light of the overcast sky that the middle of the crown takes away, against the open sky in the same picture:

| Tree | before | now |
|---|---|---|
| elm | .71 .77 .86 .85 | .67 .74 .77 .78 |
| plane | .49 .51 .61 .60 | .43 .43 .47 .45 |
| old linden of College Walk | .58 .62 .70 .71 | .50 .50 .56 .50 |

So a crown keeps its darkness better than before as one walks away. An earlier table here was wrong: it zoomed in as it stepped back, so the coarser versions of the trees were never drawn, and what looked like an elm that darkens was only another angle of view.

## Judged without knowing which is which

Fresh readers, a new one each time, got renderings and two photographs mixed, in grey, and gave the fine twigs marks from 1 to 10. Two rounds, for the version before this one (commit 80d45c4d) and for this one:

| Picture | original | 80d45c4d | original | now |
|---|---|---|---|---|
| plane, 7 m and 20 m | 2, 2 | 7, 6 | 2, 2 | 6, 5 |
| elm, 7 m and 20 m | 2, 2 | 6, 5 | 2, 2 | 5, 3 |
| honey locust, 20 m | 2 | 5 | 2 | 6 |
| College Walk at dusk | 3 | 5 | 3 | 5 |
| planes by the lawn | 6 | 6 | 5 | 5 |
| elms by the south-east court | 7 | 7 | 6 | 5 |

The photographs got 9 and 10. Marks move by a point or two from reader to reader. The gain over the original single trees is clear; that this version is better than 80d45c4d is not shown. In the two courts the original is as good or slightly better. Still missing against the photographs: a taper through every order of branching, and small bends at each bud.

## Evergreens at arm's length

[Before and after](trees/evergreens.jpg), two pictures each, old on the left: yew, clipped yew ball, rhododendron, cherry laurel, pieris, golden arborvitae. Rhododendrons, laurels and pieris carry their near leaves in whorls at the ends of the shoots, in two layers, tilted along the bush, of unequal length and hanging, with a bud in the middle (`shoots` in `src/area_shrubs.cpp`); before, the same leaves lay strewn over the bush. Laurels are now the narrow-leaved garden sort. The arborvitae has sprays of its own.

Colour of the green parts against dated winter photographs, linear light, red and blue against green (photographs: median, middle half):

| | photographs R/G | ours near, at 2 m | photographs B/G | ours near, at 2 m |
|---|---|---|---|---|
| rhododendron | .87 (.72 to .92) | .70, .63 | .68 (.54 to .75) | .55, .47 |
| cherry laurel | .67 (.57 to .78) | .68, .58 | .61 (.55 to .67) | .65, .57 |
| yew | .74 (.67 to .84) | .77, .69 | .64 (.50 to .75) | .61, .51 |
| arborvitae | .90 (.76 to 1.01) | .88, .82 | .56 (.49 to .72) | .35, .32 |

Rhododendrons stay a little greener than the photographs: at their median the leaves looked dead. The arborvitae is a golden sort, the photographs show mostly the common green one. The periwinkle and ivy beds stood almost white in the light of winter days and are dark green now; the ground cover of College Walk was measured too and left as it is (.68 against .69).

Placed triangles, 1280 x 800, last state before the evergreens against now: hedges by the west lawns 4,850,858, 4,970,719 (+2.5 %); elm court 2,511,851, 2,506,481; ball in its tub 5,876,387, 5,868,619. Models 1833 MB. Side A's paving was merged in between as well.

Photographs measured (iNaturalist open data; the nearest eight of each to the campus; none is in this repository):

- Rhododendron maximum: 2019-12-05, CC-BY-NC: https://www.inaturalist.org/photos/57515497; 2023-03-05, CC-BY-NC: https://www.inaturalist.org/photos/259232146; 2019-12-05, CC-BY-NC: https://www.inaturalist.org/photos/57515474; 2021-12-12, CC-BY-NC: https://www.inaturalist.org/photos/172176972; 2019-12-21, CC-BY-NC: https://www.inaturalist.org/photos/58309137; 2020-03-12, CC-BY-NC: https://www.inaturalist.org/photos/63348924; 2019-12-25, CC-BY: https://www.inaturalist.org/photos/58492780; 2022-03-19, CC-BY-NC: https://www.inaturalist.org/photos/261637838
- Prunus laurocerasus: , CC-BY-NC: https://www.inaturalist.org/photos/15821907; 2019-11-23, CC0: https://www.inaturalist.org/photos/56835734; 2022-03-17, CC-BY-NC: https://www.inaturalist.org/photos/183294440; 2023-01-14, CC-BY-NC: https://www.inaturalist.org/photos/251944026; 2020-11-24, CC-BY-NC: https://www.inaturalist.org/photos/105593068; 2021-12-28, CC-BY-NC: https://www.inaturalist.org/photos/173849912; 2017-12-12, CC-BY-NC: https://www.inaturalist.org/photos/12353877; 2019-12-18, CC-BY: https://www.inaturalist.org/photos/58177221
- Taxus baccata: 2020-01-04, CC-BY-NC: https://www.inaturalist.org/photos/59068477; 2019-12-18, CC-BY-NC: https://www.inaturalist.org/photos/58195598; 2020-03-10, CC-BY-NC: https://www.inaturalist.org/photos/63208072; 2021-03-20, CC-BY-NC: https://www.inaturalist.org/photos/116663164; 2018-02-13, CC-BY-NC: https://www.inaturalist.org/photos/13489109; 2021-12-19, CC-BY-NC: https://www.inaturalist.org/photos/172902653; 2020-01-19, CC-BY-NC: https://www.inaturalist.org/photos/59953950; 2019-12-21, CC-BY-NC: https://www.inaturalist.org/photos/58308967
- Thuja occidentalis: 2023-02-23, CC-BY-NC: https://www.inaturalist.org/photos/257595927; 2022-03-10, CC-BY-NC: https://www.inaturalist.org/photos/183384403; 2021-12-04, CC-BY-NC: https://www.inaturalist.org/photos/171334134; 2022-03-19, CC-BY-NC: https://www.inaturalist.org/photos/263644309; 2022-11-16, CC-BY-NC: https://www.inaturalist.org/photos/243704935; 2021-03-14, CC-BY-NC: https://www.inaturalist.org/photos/115957079; 2021-12-12, CC-BY-NC: https://www.inaturalist.org/photos/172250386; 2022-03-11, CC-BY-NC: https://www.inaturalist.org/photos/182471550

## Lawns outside the campus in winter

[Before and after](trees/winter_lawns.jpg): Morningside Gardens, Riverside Park, Morningside Park, one below the other, each pair with the old state above; from left to right 1 November, 26 December, 1 March, overcast.

They stayed summer green until the middle of December. The lawns between the houses turn from October on, the parks later; at the end of December they are olive with straw patches paler than the green and yellowest at the beginning of March (`beyond`, `dormant` and `wintered` in `shaders/lawn.glsl`). Red against green of the plain lawn, linear light:

| | 1 Nov | 26 Dec | 1 Mar |
|---|---|---|---|
| photographs, median (from, to) | .81 (.56, 1.14) | .94 (.75, 1.31) | 1.10 (.93, 1.30) |
| Morningside Gardens, before, now | .49, .76 | .73, .89 | .73, .98 |
| Riverside Park, before, now | 1.00, .91 | 1.09, 1.12 | 1.08, 1.15 |
| Morningside Park, before, now | .50, .61 | .86, .96 | .85, 1.03 |

The campus and Barnard's block keep their lawns: six pictures of the South Lawn and of Barnard's lawn on the three dates are the same to the last bit. The change lies on the asphalt of the streets between, where no lawn is; the nearest one inside is 8 m away.

Photographs measured (iNaturalist open data, parks and house lawns between 77th and 125th Street; none is in this repository):

- 2018-10-31, CC-BY-NC: https://www.inaturalist.org/photos/27502159; 2022-11-02, CC-BY-NC: https://www.inaturalist.org/photos/241223744; 2019-11-06, CC-BY-NC: https://www.inaturalist.org/photos/55786661; 2017-10-28, CC-BY-NC: https://www.inaturalist.org/photos/11478213; 2017-10-31, CC-BY-NC: https://www.inaturalist.org/photos/11551709; 2017-11-02, CC-BY-NC: https://www.inaturalist.org/photos/11588717; 2017-10-28, CC-BY-NC: https://www.inaturalist.org/photos/11478207; 2017-11-08, CC-BY-NC: https://www.inaturalist.org/photos/12192196; 2017-11-02, CC-BY-NC: https://www.inaturalist.org/photos/11601560; 2020-10-25, CC-BY-NC: https://www.inaturalist.org/photos/101970135
- 2019-12-21, CC-BY-NC: https://www.inaturalist.org/photos/58307319; 2018-12-27, CC-BY-NC: https://www.inaturalist.org/photos/29836377; 2020-12-23, CC-BY-NC: https://www.inaturalist.org/photos/108123871; 2021-12-27, CC-BY-NC: https://www.inaturalist.org/photos/173780692; 2021-12-31, CC-BY-NC: https://www.inaturalist.org/photos/176257774; 2021-12-15, CC-BY-NC: https://www.inaturalist.org/photos/172594598; 2022-12-24, CC-BY-NC: https://www.inaturalist.org/photos/249020918
- 2018-03-05, CC0: https://www.inaturalist.org/photos/13916448; 2023-02-24, CC-BY-NC: https://www.inaturalist.org/photos/258284679; 2021-02-24, CC-BY-NC: https://www.inaturalist.org/photos/113923100; 2023-02-23, CC-BY-NC: https://www.inaturalist.org/photos/257597686; 2023-02-23, CC-BY-NC: https://www.inaturalist.org/photos/257597757; 2017-03-08, CC-BY-NC: https://www.inaturalist.org/photos/6498676; 2023-02-20, CC-BY-NC: https://www.inaturalist.org/photos/257137964; 2023-02-23, CC-BY-NC: https://www.inaturalist.org/photos/257725660; 2023-03-06, CC-BY-NC: https://www.inaturalist.org/photos/259401460

## Photographs looked at for bark, twigs and buds

From the open data of iNaturalist, winter, round New York. None of them is in this repository.

- Ulmus americana, 2019-02-09, CC-BY-NC: https://www.inaturalist.org/photos/31227000
- Ulmus americana, 2020-02-01, CC-BY-NC: https://www.inaturalist.org/photos/60647658
- Ulmus americana, 2020-02-03, CC-BY-NC: https://www.inaturalist.org/photos/60842763
- Ulmus americana, 2018-01-31, CC-BY-NC: https://www.inaturalist.org/photos/13269720
- Platanus × hispanica, 2019-12-13, CC-BY-NC: https://www.inaturalist.org/photos/57956026
- Platanus × hispanica, 2020-03-14, CC-BY-NC: https://www.inaturalist.org/photos/63472080
- Platanus × hispanica, 2020-02-20, CC-BY-NC: https://www.inaturalist.org/photos/64251561
- Platanus × hispanica, 2020-01-26, CC-BY-NC: https://www.inaturalist.org/photos/60329676
- Quercus palustris, 2019-12-16, CC0: https://www.inaturalist.org/photos/58058040
- Quercus palustris, 2020-02-12, CC-BY-NC: https://www.inaturalist.org/photos/61336680
- Quercus palustris, 2015-12-12, CC-BY-NC: https://www.inaturalist.org/photos/47182398
- Quercus palustris, 2019-12-15, CC-BY: https://www.inaturalist.org/photos/58028419
- Magnolia × soulangeana, 2017-03-13, CC-BY-NC: https://www.inaturalist.org/photos/6564070
- Magnolia × soulangeana, 2017-03-13, CC-BY-NC: https://www.inaturalist.org/photos/6564072
- Magnolia stellata, 2018-12-27, CC-BY-NC: https://www.inaturalist.org/photos/29587901
- Magnolia × soulangeana, 2020-03-12, CC-BY: https://www.inaturalist.org/photos/63334168
- Prunus serrulata, 2019-02-14, CC-BY-NC: https://www.inaturalist.org/photos/31436447
- Prunus serrulata, 2020-01-11, CC0: https://www.inaturalist.org/photos/59479063
- Prunus serrulata, 2018-03-13, CC-BY-NC: https://www.inaturalist.org/photos/14125518
- Prunus serrulata, 2020-02-21, CC-BY-NC: https://www.inaturalist.org/photos/61906248

## Dusk, night, rain and snow

![Before and after: snow on elms, hedges and College Walk; elms at night](trees/night_snow.jpg)

| What the photographs show | What was wrong | Where it is mended |
|---|---|---|
| By night a trunk is bright beside a lamp only, the crown is lost in the dark | every tree on sloping ground lit itself as if it wore a string of lamps | one line in `gbuffer.frag` |
| After a snowfall a closed white ridge lies on every limb, twigs are white, trunks are plastered on the windward side | a rule for steep roofs took the snow off everything above 12 m, and twigs counted as a roof over the limbs | `onWood()` in `soak.frag`; limbs are marked by .985 in the last channel, only in wet or snow |
| Hedges wear a smooth thick cap with a soft rim, ivy lies buried | white flakes with holes | up to 30 m a body of its own (`snowOn()` in `area_hedges.cpp`, `Proto::snowy`: drawn only above 4.5 cm of snow), farther off and on beds `capOf()` in `soak.frag` |
| A day later twigs are bare, lawns and hedges still white | | all of it goes by `SNOWFALL`, which falls off after the snow has stopped; the cap sinks in `gbuffer.vert` |
| Trees on lawns grow out of the grass | fenced pits on lawns | `area_pits.cpp` |

The humps, hollows and bites of the cap come from the place in the world (`capLeft()` in `gbuffer.vert`), so that they run on over the joints of a row. Known: what the snow costs on a real graphics card is not measured. Dusk and rain were looked at and left as they are; there were few good photographs of rain.

Photographs (Flickr, looked at only, none is in the repository):

- the courts and College Walk in snow: https://live.staticflickr.com/395/32063822634_fb394cdb59.jpg https://live.staticflickr.com/504/32063812114_196f3071d0.jpg https://live.staticflickr.com/564/32063813604_6a163bc784.jpg https://live.staticflickr.com/3788/32063817894_54a19a3c03.jpg
- a hedge after a snowfall: https://live.staticflickr.com/4119/4744437120_7c492beafc.jpg
- a street in Brooklyn: https://live.staticflickr.com/3357/3209185705_2c70c5ab8f.jpg
- College Walk at night: https://live.staticflickr.com/416/31444458530_e17c4c8b84.jpg
- a park under lamps: https://live.staticflickr.com/7434/10880614716_c9e944719c.jpg

## Trees and walls, corners of hedges

- `src/tree_walls.cpp` counts at every start which trees reach into a house (outline of the survey; where that is larger than what is built, the walls that are drawn) and gives them one or two planes. `bent()` in `shaders/bent.glsl` lets limbs, twigs, leaves and strings of lamps come to rest softly before them, so that nothing is cut off or hangs free. `TREEWALLS=1` lists them, `NOTREEWALLS=1` leaves all as it was. 351 of 5902 trees reached into a house, 5 still do; two stood entirely inside one and are left out.
- A corner of a hedge that the survey cut off by up to a metre is square again (`squared()` in `trees.cpp`); the end of a row is rounded by 27 cm.

## Beds in autumn

The leaves of the beds (layer 41) turn one by one from the rim and between the ribs and go brown at the edge at last (`gbuffer.frag`, from `vIC`); the stalks of hostas go limp meanwhile (`gbuffer.vert`). The dark inside of a bush (number 255 in `flora.cpp`) never turns: old wood and shade with gaps. Clearing a bed for the summer planting leaves the leaves of a hedge alone, and where a hedge is absent in summer the ends of its rows are, too.

## Summer leaves

![Before and after: pin oak and plane, half a metre to a few metres away, overcast July](trees/summer_leaves.jpg)

- The oak had the round lobes of a white oak; the streets have pin and red oaks: lobes that point forward, bristles at their ends, round bays that reach far in. The plane has its few large teeth with hollow curves between them. Both as single leaves (`cook_near_leaves.py`) and in the sprays (`cook_tree_leaves.py`). The sprays cover as much of the sky as before (oak .42 instead of .44).
- No spray hangs in the air: each is held by another one or by a bare twig from the wood that is drawn in summer (`trees.cpp`, `twigStem()`). About 1.5 % more triangles of plants, no draws.
- Green crowns under a grey sky were neon green, for the colour of the leaf counted twice in the light between the leaves (`light.frag`): red against green .36 before, .50 now; ten photographs lie between .38 and .96.

Photographs (looked at only, none is in the repository):

- Quercus rubra, 2019-08-25, CC-BY-NC: https://www.inaturalist.org/photos/49287781
- Quercus rubra, 2022-08-10, CC-BY-NC: https://www.inaturalist.org/photos/221540951
- Quercus rubra, 2022-06-12, CC-BY-NC: https://www.inaturalist.org/photos/205612663
- Quercus palustris, 2022-07-01, CC-BY-NC: https://www.inaturalist.org/photos/210655678
- Platanus occidentalis, 2020-06-12, CC-BY-NC: https://www.inaturalist.org/photos/81045666
- Platanus occidentalis, 2022-06-09, CC-BY-NC: https://www.inaturalist.org/photos/204632298
- Platanus × hispanica, 2018-06-15, CC-BY-NC: https://www.inaturalist.org/photos/19754466
- Platanus occidentalis, 2021-07-07, CC-BY-NC: https://www.inaturalist.org/photos/141698647
- Ulmus americana, 2019-08-25, CC-BY-NC: https://www.inaturalist.org/photos/49286976
- Ulmus americana, 2020-07-29, CC-BY-NC: https://www.inaturalist.org/photos/87257685
- Ulmus americana, 2017-08-31, CC-BY-NC: https://www.inaturalist.org/photos/10144566
- Ulmus americana, 2019-08-02, CC-BY-NC: https://www.inaturalist.org/photos/46943404

![Before and after: folds, relief and light on cherry and plane](trees/summer_folds.jpg)

- Elm, cherry and linden: teeth that point forward (double on the elm), a lopsided foot, a tip that is drawn out, ribs that end in the margin, the blade rising between them (`toothed()` in `cook_near_leaves.py`).
- No single leaf is flat (`src/sprigs.cpp`): folded, arched, wavy at the margin, twisted, falling over at the tip, each by its own number; most of the curve lies in the normals, so that a cherry seen from inside its crown has 7 % more triangles, not 75. Against the sun the ribs are darker than the blade.

![Before and after: College Walk looking up at noon on 1 June, elms at one o'clock on 4 July](trees/summer_light.jpg)

- Crowns in the sun went pale mint, nearly white at the top of each spray. Taken apart in `light.frag`, it was not the gleam but the sun that comes through the leaves: up to five times as bright as the leaf itself, mixed with a bluish grey, and bleached by the curve of the camera. It is a third of that now and yellow-green (`FRESH_SUN`, `FRESH_RED`, `FRESH_TONE`). The gleam is that of single leaves close by and a wide faint sheen beyond some metres, where a point stands for many leaves.
- Bright quarter of the crowns in six views, blue against green: .46 to .62 before, .25 to .50 now; ten photographs lie between .27 and .47. From 25 September on not one pixel is different.

![Before and after: crowns 30 m and more away, noon on 1 June, enlarged](trees/summer_far.jpg)

- From some 30 m on a crown was made of patches a metre wide, some of them pale grey: every bough had one light all over, and the sheen lay on it whole although the colour of far leaves is halved. Now each leaf takes its own light where it is about a pixel wide (`gbuffer.frag`), and the sheen falls with the distance (`sheen` in `light.frag`). Summer only: 30 September has not one different pixel. No triangles, no draws.
- Still open: the crowns became a little darker, the tops in the sun are weaker than in photographs, and the clumps and gaps themselves are as they were.

![Before and after: elms at one o'clock, College Walk at five, College Walk looking up](trees/summer_lime.jpg)

- The first mend of the light left the elms lime. Bright quarter of the leaves, red against green and blue against green (middle of ten photographs about .8 and .37): elms at one .72 and .25 before, .76 and .35 now; trees of College Walk at one .69 and .25, now .76 and .35; the same at five .58 and .26, now .63 and .34; pin oak at five .71 and .34, hardly changed; elms at five .75 and .29, still a little too little blue.

![Before and after: the trees of College Walk, looking up at noon and at one o'clock](trees/summer_walk.jpg)

- The trees of College Walk had then gone too far back, their tops were greyish pale. For them alone (row 18 in `seasons.cpp`; `gbuffer.frag` marks them for `light.frag`) every value lies halfway between the first mend and the second: blue against green .30, red against green .73. Elms and oaks as before, 30 September the same to the pixel.

## Trial: light and shade of each clump (not in the program)

![Trial, before and after: pin oak, elms, a row 40 m away in June and July, College Walk on 30 September](trees/trial_clumps.jpg)

- Every shoot is lighter or darker by where it lies in its own clump, and turned outwards from it: tops in the light, undersides in the shade. It would change September as well, so it waits for the word of both owners; the code is not in the repository.
- Mean light of the leaves against today, eleven places in four views: oak -3.6 %, a row beside it +5.6, elms -4.3 to +5.4, rows farther off -2.8 to +2.8, College Walk in September -5.4 and +5.6. One number for each kind of tree cannot do better: more contrast makes the sunny side lighter and the shaded side darker. No more draws and no more triangles.
- To compare, by eye only: https://live.staticflickr.com/65535/54755442185_fe30e8c921.jpg https://live.staticflickr.com/3389/5846564095_c31b154920.jpg https://live.staticflickr.com/392/20000273762_a1dba2af71.jpg (the last has strong colours of its own).

![Trial at four places of the September film, before and after](trees/trial_clumps_film.jpg)

**The trial of the clumps does not go in:** far crowns become a little lighter above than below, which is right, but the contrast, already above that of the film, rises everywhere.

A table that stood here compared four places with the film. Boxes round the crowns that the film's numbers were taken from showed that two of them (8 and 45 m) are other trees than ours, and in a third (50 m) the box holds several crowns, one behind the other. Only the crown at 35 m is surely the same, so only that one is used below.

## Crowns in autumn light: from top to bottom, and between the leaves (in the program since 28 December, both owners said yes)

![Before on the left: four places on 25 September, one on 4 July, and one crown from five distances](trees/trial_crown_light.jpg)

Three things together, from 4 m on and in full from 10 m: the leaves are lighter towards the top of a crown than at its foot; less direct sun (.58) and more light of the sky (1.45); and some green sunlight that has gone through several leaves, only where the sun reaches the crown at all. The last two only in autumn: they come in September (`LATE`) and go between 20 November and 2 December, so evergreens in winter are as they were; and they hold only for leaves that are still green, as those of the film are: under them the red maple by St Paul's lost its light and shade and became one even orange. The first is painted on the leaves and so holds for summer too, where one hardly sees it.

Clipped row by Revson Plaza, 25 September, 35 m, linear light of what is green in the box, measured on the trial:

| | film | before | trial |
|---|---|---|---|
| brightest tenth against darkest | 64 | 188 | 51 |
| brightest tenth against middle | 5.7 | 12.7 | 5.9 |
| upper half against lower half | 2.13 | 1.74 | 2.21 |

Two faults of the trial are mended. Its leaves stand some 11 m nearer than the numbers of the views say, so at "20 m" the light had come in only half way; and single sprays, drawn near by, leave darker gaps than the boughs farther off, so the row grew darker as one walked towards it. Now it is there in full from 10 m, and somewhat stronger below 18 m (`FALL_NEAR`):

| view at | trial: bright/dark, mean | now: bright/dark, mean |
|---|---|---|
| 20 m | 108, .064 | 50, .070 |
| 24 m | 59, .054 | 29, .070 |
| 28 m | 51, .061 | 45, .069 |
| 35 m | 53, .078 | 53, .078 |

From 35 m to 24 m the row lost 31 per cent of its light, now 11 at most. At 24 m the contrast is lower than the 64 which the film has at 35 m; nearer than that the film gives no number. No more triangles or draws. Time for a frame on a real card: not measured.

## Lawns that stay grass beyond the blades (28 December)

`docs/trees/lawns.jpg`: eight places, before and after, default setting. How uneven a lawn is, measured the way the other side measured the films (three metres square laid flat, deviation over mean in linear green; as drawn / blurred to 10 cm / to 40 cm):

| | film | before | now |
|---|---|---|---|
| July, 8 m | .43 .13 .06 | .10 .05 .04 | .19 .13 .08 |
| September, 8 m | .29 .12 .075 | .09 .06 .05 | .17 .12 .075 |
| September, 15 m | .16 .12 .085 | .05 .05 .035 | .12 .10 .06 |
| December, grey, 8 m | .21 .13 .10 | .11 .08 .05 | .15 .11 .08 |

- `turf()` (lawn.glsl), shared by blades and ground: clumps of a hand's breadth, light and dark, all summer. They differ in brightness, not in the share of straw: with straw between them it looked like a sick lawn. A few worn spots along the stone.
- `tufts()` (gbuffer.frag): beyond the blades a tuft is drawn as high as it stands, not painted on the ground.
- The blades no longer end on a line (grass.vert).
- No stripes of the mower: no film shows any.
- Cost on the software renderer at High (three views): pass "grass" 4 % less, "static" the same within chance. Flicker while walking: at most .06 levels of 255 on the lawn (.03 before).
- Not reached: the finest grain (single blades in the sun, first number) is half the film's, part of which is the sharpening of the camera. At the lowest setting one still sees at 6 m, faintly, where the blades end.

## Clipped evergreens under a grey winter sky (28 December)

`docs/trees/evergreens_grey.jpg`. The other side found the blocks and yews of the court between Avery and Fayerweather nearly black at 872 s of the film. Two causes, both in the leaf cards of gbuffer.frag: the shade baked into the leaves had light only from above and none from leaf to leaf, and the leaves of the broad-leaved sorts on top were as dark as those on the sides. sRGB, middle value, 27 December 16:50; ours from another place than the film's, paving here (79,56,60), in the film (93,73,80):

| | film | before | now |
|---|---|---|---|
| top of a clipped block | 70 85 40, 61 71 36 | 21 33 19, 16 26 15 | 37 49 25, 33 47 20 |
| its side | 24 27 16, 24 26 17 | 10 16 10, 8 14 8 | 14 21 12, 12 19 10 |
| round yew | 22 19 19 | 13 20 11 | 17 24 13 |
| yew hedge at Revson, noon | (not measured) | 10 16 8 | 21 29 14 |

- Holds for all evergreens but the long clipped hedges of `area_hedges.cpp`, which agree with the films, and only in winter: the summer numbers were fitted to the summer films. Red-leaved shrubs keep their colour.
- The tops stay below the film. Lighter ones were tried (`alb` times 4.5): right at dusk, but at noon they glowed yellow.
- Cost: nothing that can be told from chance.

## What can go without being seen (28 December)

Counted on the desktop program at Standard, 1600 x 900, which has neither the browser's store of what is seen from where (sight.h) nor its lighter plants (plants.h): in a browser the shares will be smaller, nobody has counted them there yet. Placed things only.

- **Done: dead leaves on level beds are left out for an eye half a metre or more below them** (`Range::under`). The beds round Low lie on a wall above the plaza. Seven views, all identical to the bit: from the plaza to Low 12 and 9 per cent fewer triangles, from the steps 13, elsewhere none. Before that the leaves were painted magenta: 57,277 pixels from above, none from ten places below.
- **SEENQ=1** tells for every draw how many pixels are its own. In ten views 26 to 51 per cent of the triangles of placed things and 51 to 74 per cent of the draws had not a single one. Plants: .09 to 1.09 million triangles a view, most in winter: shoots and lamp wires of trees whose twigs all stand outside the picture, leaves and shrubs behind walls.
- **Tried and dropped:** simpler wood for far trees from 110 m instead of 170 (2 per cent; limbs in the winter picture grew thicker), shrubs and shoots simpler sooner (all of it together 4 per cent before Earl Hall, 2 or less elsewhere; there the difference rose above chance), wires of the lamps simpler above 8 m (2 per cent of one winter view, needs a new cook).
- The wires are 1.18 of 6.4 million triangles on College Walk in winter. A tree is one piece: whoever stands under its crown gets the finest wire up to its top.

## The haze of bare crowns (28 December)

`docs/trees/haze.jpg`: before and after, Standard: the row of College Walk, the wide view, Low, sun, lying snow. Twigs thinner than a pixel fell apart into black dots, because the surface buffers can only say yes or no. `veil.frag` lays them over the lit picture, each pixel covered by the twig's share of it; `gbuffer.frag` leaves out as much as that adds. The finest twigs are not in the sheet at all, so the sheet is drawn once more, three times as fine, close round each shoot, by kind of tree (`MORE`). `NOVEIL=1` switches it off, `WIREBOX=1` tells the wires of the lamps as before.

- **By weather, after the films of the other side:** under a grey sky an even warm grey, denser towards the outline; in the sun and over snow a fine pale net that the sky shows through, thinnest at the rim, lighter on the sunny side of the crown. Close by (within some 40 m, grey sky) a third as strong, and never quite black, or crowns behind one another gather into smudges.
- **Planes** under a grey sky are pale as their own bark, half as strong and thinner towards the rim, and no tone lies beyond the last twig that is drawn; a grain one pixel wide keeps every haze from turning into dabs (`docs/trees/haze_low.jpg`: Low from the plaza, enlarged, before and after).
- **Cost, software renderer, whole frame, five winter views, before and after one behind the other:** Standard .935 (median; .80 to .99), High 1.003 (.98 to 1.03; the dearest are the two views of Low's planes). The haze itself takes 22 to 197 ms there. What pays for it: the wires of the tree lamps are told by the distance to the trunk, not to the edge of the crown, so a tree overhead no longer draws all of them; draws that show nothing in a pass are left out; only crowns some 180 m off and more are laid on at half the lines (at 75 m the twigs were lost and the haze stood in dabs). Not measured on a card.
- Flicker on a walk towards the trees west of Low, Standard: .052 levels before, .048 now. WebGL and Microsoft's compiler refuse none; veil.frag .30 s.
- **Did not work:** a plain soft tone, and half the lines near by (smoke); every second far card twice as strong (the crowns fell into tufts); much snow on the twigs (cherry blossom); a quarter of the sky's light as the darkest tone close by (hoar frost before the walls).
- **Open:** the browser's lighter plants are wired in (`Plants::veil`) but not seen yet; telephones as such; bark darker and browner under a grey sky.
- Share of sky covered in fixed boxes that also hold open sky, so not the film's measure: plane near .27 before, .35 now; near row of College Walk .32, .37.

## Light in leaves (28 December)

`docs/trees/leaf_light.jpg` (before and after: hedge before Hamilton on 8 July, box balls before Butler on 15 July, College Walk against the light on 15 July, trees by Pulitzer on 25 September) (`gbuffer.frag`, `light.frag`; a few multiplications, no reads). Measured in the cameras of the films, sRGB, middle of a patch:

| | film | before | now |
|---|---|---|---|
| hedge in the July sun, top | 100 136 41 | 67 84 39 | 101 132 39 |
| the same, a tenth of its pixels above green | 163 | 133 | 174 |
| its right flank | 50 76 18, tenth 136 | 20 27 11, tenth 76 | 37 53 17, tenth 116 |
| hedge in full shade | 0 8 3 | 8 9 7 | 7 8 5 |
| trees by Pulitzer, 25 September, share of the light they had | .42 .45 .51 | 1 | .42 .49 .52 |

- **Why the hedges were black in the sun:** one factor on their colour made them dark enough for the shade and took the sun with it. Now the colour is three to four times lighter and the light of the sky that reaches it as much less: shade as it was, sun as in the film. From June to August; September keeps its own factor, no film shows such a hedge in the sun then.
- **Trees of College Walk, July:** a little more red and less blue in the leaf, and the inside of every summer crown darker (the darkest tenth from green 40 to 27; the film has 11 in another tree). Before, the shade in a crown was as green as its sunny side, which made it look poisonous.
- **The same trees late in September:** half as light, until they turn in the last days of October.
- The flank of the hedge is still a third darker than the film in its middle tone.

## Beds for the next cook (29 December)

`docs/trees/beds_next_cook.jpg`: the hydrangeas by the lift house before and after; the same in July and November; ivy on the tubs of Revson Plaza before and after; box balls before Butler before and after.

- Oak-leaved hydrangeas: leaves are opaque now (material class, `ivyLeaf(…, pale)`), or the shader made all pale winter leaves straw and let green light through the red ones. A third of the leaves is wine-red; film 99 94 81 in the middle, 50 37 36 in the dark.
- Ivy of the tubs and rims: olive instead of mint (film, in the sun, 119 125 86; ours had 132 173 112).
- `SHRUBWALLS=1` lists shrubs nearer to a wall than half their radius: 173 of 14391. When the world is built 110 of them are moved free, 40 cm at most, and the earth test runs after that (1035 plants moved to earth, 1033 before; 188 taken out, as before). 121 stay on the list: low carpets, plants cut to a wall on purpose, and some that have a wall on either side.

## Late September beside Low (29 December)

`docs/trees/september_low.jpg`, before and after, 25 September, 14:50: the planes from the plaza and the elm south-west of Low.

- Planes begin to turn on day 250 (215 before) and lose an eighth of their leaves singly at the end of August (two fifths before); elms begin on day 275 (254). An elm lets the sun through close by only, from some 30 m on it is a dark roof.
- Planes divided by the sunlit stone of Low, linear: film .12 to .21 with as much red as green; ours .33 .27 .12 in the middle before (red to green 1.20), .15 .16 .08 now (1.01). The other side also measured 62 to 67 per cent of the sky covered where the film has 80; I have not measured that again, clouds stand behind them in this picture.
- All of it in the program (`src/seasons.cpp`, one line in `gbuffer.frag`): no cook.

## A grain in the lawns at every distance (29 December)

`docs/trees/lawn_grain.jpg`, Standard, before and after: July at 3, 8 and 20 m from an eye at 1.6 m, then the cameras of the July film at 2318 and 2300.

- From some 3 m on the drawn blades took one mean tone, or they would have speckled, and the painted lawn behind them was drawn too coarse: a smooth mat. Now tufts of one to four centimetres are light and dark in the blades (`grass.vert`), fixed to the ground, and `lawnSurface()` goes on with a grain that is always as fine as the picture can hold. No edge shows where the blades end, no tile, so nothing repeats from above.
- By season (`TUFTY` in `lawn.glsl`): full in July, .65 in September, .35 in winter.
- The first form was twice as strong and coarser. By number it was nearer to the film (finest contrast at 8 m in July .40 of the mean, film .43, now .28, .25 before all this), to the eye it was clover. The film has that contrast in single blades, which are finer than a pixel here.
- July a little paler and yellower. Beside the film's 121 160 100 (behind the hedge before Hamilton) the green is still deeper: more of it turned minty.
- Cost: none that can be told from the drift of the machine.

## Bark under a grey sky

`docs/trees/bark_grey.jpg`. Trunks of College Walk were slate; the film of the walk has them brown (46 s, linear .027 .023 .021). One line in `bark.glsl`, by day and without sun only: .030 .032 .033 before, .028 .023 .022 now. Planes are left out. In the sun nothing changes.

## Colours of late September and December (29 December)

`docs/trees/colours_sept_dec.jpg`, before and after, in the cameras of the films: September 1140, 1702 and 150, tour 1720. Middle tones, sRGB:

| | film | before | now |
|---|---|---|---|
| dogwood right of the curved bench (1140) | 79 72 58 | 107 117 67 | 89 89 57 |
| its dark tenth | 23 16 8 | 39 43 25 | 29 29 18 |
| red Japanese maple by Butler, shaded side (150) | 41 44 43 | 29 21 21 | 31 30 27 |
| October maple before Butler (150) | 61 87 69 | 92 98 64 | 81 95 64 |
| pear at Kent's bridge (738) | 65 66 51 | 56 59 33 | 57 59 33 |
| red leucothoe at dusk (tour 1720) | 32 29 29 | 18 8 5 | 20 18 15 |

- All small trees with thin leaves glowed like lemons late in September; now they are a tired green with a first brown, from the end of August until they turn (`gbuffer.frag`, one place, by kind). Red Japanese maples are brown-green in those weeks. No cook.
- `docs/trees/court_avery.jpg` (tour 834, needs a cook): the round yews before Avery 33 39 22 in the middle (film 38 43 35, before 14 20 10), and a juniper that leans over the front corner of the planter.
- Still off: the October maple is yellower than the film, and lit leaves at the rim of the dogwood are too warm.

## The old trees round Hamilton Lawn and John Jay (29 December, needs a cook)

`docs/trees/hamilton_july.jpg`, before and after: the July film at 2300 and 2318, and two places under the trees in December.

- Thirteen trees whose limbs were traced (`closedCrown()` in `treegrow.h`): no gaps in the crown, a skirt a sixth wider that hangs to some three metres, larger sprays, a leaf without yellow. The other old trees keep the gaps the film shows elsewhere (894, 1058, 1924).
- The five before John Jay (soA, soB, noN, noO, noQ) stand lighter and yellower than those along Hamilton: red and blue of the sunny leaves .73 and .30 of the green (film .74 and .25; .69 and .32 in the first form), a quarter lighter than in the first form.
- The dogwood by the lamp is the darkest tree of the picture and dense to the ground: 68 per cent of it under green .03 (in the film nearly all), its sunny leaves a dark green, red .69 and blue .31 of it. A dogwood's leaf is dull now (`gbuffer.frag`, all dogwoods): with the common gloss the dark leaf looked dusted with ash. In May it blossoms as white as before. The old maple behind it is the light one now. The small trees with thin leaves elsewhere stay pale in July, dogwoods no longer.
- New: a low, wide, dark red laceleaf maple behind the hedge, left of the lamp. As everything of `flora.cpp` it stands in the warm half of the year only.
- Bare crowns: a quarter less haze of fine twigs and every fourth of the last twigs not drawn, in these thirteen only. The first trial set the twigs further apart while the tree grows; that changed the crowns in July and was thrown away.
- What it costs, millions of triangles of the instanced things at Standard, before and after: July 3.72 and 3.78 (2318), 2.13 and 2.10 (2300); December 1.519 and 1.543 (+1.6 per cent), 1.963 and 1.834, 2.683 and 2.687. One draw call more at most; models 2324 and 2322 MB unpacked. Time was not measured: two worlds cannot be compared by turns.
- The round tree before Butler in September went one small step to blue green: 63 84 49 (film 61 87 69).

## The rows of College Walk in July (29 December, needs a cook)

`docs/trees/walk_july.jpg`, before and after: the July film's cameras at 100 (half past two) and 2166 (five o'clock), from the plaza to the west, inside the eastern row, and the same place in October.

- The film shows closed, smooth domes with no sky through them. Our lindens had the gaps of the big planes and single boughs that stood out. Now whole boughs hang in the gaps and in the notches of the outline, up to a smooth egg round the crown (`july` in `trees.cpp`; the habits `old` and `front` and the traced trees grown from them).
- These boughs hang in summer only: they carry the mark of the leaves that are gone by the end of September. The leaves that were there before are the same ones in the same places, so autumn and winter do not change.
- One such card does the work of four sprays. Nearer than 26 m none hangs lower than 4.4 m, for its picture is too coarse close to the eye.
- Triangles at Standard, millions, before and after: 100 3.683 and 3.711, 124 3.256 and 3.311, 2166 3.151 and 3.203, plaza 5.247 and 5.295 (+0.8 to +1.7 per cent), inside the row 3.600 and 3.652; October +1.4 (the cards are sent, not drawn), December the same; draws the same.
- Tone: one green on both sides, less yellow. Sunny row 31 42 24 (film 63 75 52), row in the shade 27 35 21 (35 48 32), against the light 29 39 17 (21 24 20). The film is greyer still. A trial nearer to its numbers looked like ash, and was thrown away.
- The first form (the old sprays also in the gaps) cost 6 per cent and left the boughs standing out.

## Butler's east corner in July (29 December, needs a cook)

`docs/trees/butler_corner_july.jpg`, before and after: the July film's camera at 2206, and from the lawn at one o'clock.

- The tall honey locust was thin and lemon yellow; the film has a dark, irregular, dense tree with leaves over the upper two thirds. It is now one of the closed crowns (`closedCrown`), has 104 boughs that hang in summer only, and a dark leaf: 27 36 25 in the middle at five o'clock (film 38 45 31 in the sun, before 44 47 35).
- Triangles +0.1 per cent.

## The old elms before Furnald in July (29 December, colour only)

`docs/trees/furnald_elms_july.jpg`, before and after, from Butler: the elm that looked bronze has the green of the maple beside it. The July film shows small round trees there and not these; they stay as the newer films have them.

## The arch between Hartley and Wallach, and the elms by the Thinker (29 December, needs a cook)

`docs/trees/arch_thinker.jpg`, before and after: September, December, February.

- Either side of the arch stood cones down to the paving. Now clipped broad-leaved hollies (`hollyclip`), eggs widest at two fifths of their height, 4.7 m to the top, their leaves ending some 30 cm over dark mulch, with the stone edge drawn round them (tour 1504). The tufts in the other beds along Hartley are less bright.
- The old tree before Philosophy's steps, (92.4, -27.8), has nearly black bark; the great tree in the lawn and the third one keep their grey brown (feb21 1054, 1062).

## All old elms green; linden leaves turned every way, tried and left out (29 December)

The new leaf pictures were taken out again: a small gain, and they use up the room at the dearest place. To bring them back when College Walk has got cheaper: revert the commit "Linden pictures out again".

`docs/trees/linden_leaves.jpg`, before above, after below: the pictures themselves; then boughs of College Walk, before and after.

- In the linden's spray and in the two boughs that most crowns wear farther off, the leaves lay flat, all facing one way. Now each is turned by its own chance (`tilt` .40 to .85 and .45 to .90 in `tools/cook_tree_leaves.py`), and the share of the picture they cover stayed the same (.316 and .320, .285 and .280, .268 and .269). Nothing more to do per picture; near the eye, where the sprays stand leaf by leaf, 68 leaves for 64: +0.5 to +1.5 per cent of triangles.
- In a crown the gain is small: the sprays overlap so much that one sees it only close by.
- Every tree with "Elm" in its campus name wears the green of those by Hamilton in July (`ELMSGREEN=0` for the old one). Against the sun they still shine through.

## White specks in the lindens, hedges black in the shade, and what the closed rows cost (29 December)

`docs/trees/proposal_gloss_hedge.jpg` (the first form, before and after), `docs/trees/hedge_shade.jpg` (as it is now).

- **White specks in the lindens of College Walk:** leaves that faced the sun shone like the dogwood's; they have the same dull leaf now.
- **Hedges in the shade** (September 458): two causes of equal weight, a leaf made a third darker everywhere on sunny days, and the shade between the leaves laid on top. The first is gone, the second halved; for yew in the autumn sun further (not in cloud and not in summer: there the lift made discs with dark rims out of the clumps). Shaded flank against sunlit brick in the same picture (linear): middle .5 per cent before, 1.9 now (film 2.8 in the middle of its values; a telephone lifts its blacks), left .5 and 2.1 (film 3.0). In July the film's shaded hedge is black, there only the first form counts.
- **Time, main and this branch by turns** (one world at a time, software renderer, 640 x 360): the closed rows made the picture inside College Walk 10 per cent slower in July, though triangles said +1.5. Of 140 ms more, 110 went into the shadow maps, where the large boughs were drawn seven times. They throw no shade of their own now (`season.glsl` knows them by their wind, .735), and those deep inside the crown are gone: +2 per cent. December the same as before.

## The end of Buell's ramp (29 December, needs a cook)

`docs/trees/buell_ramp.jpg`, before and after, July and December: the southern end of the row along the house is low dark ground cover instead of big yews (kid 1734). 155 000 triangles fewer in this picture.

## College Walk of today (29 December, needs a cook)

`docs/trees/walk_today.jpg`, before and after at Standard: from Low Plaza and from the Amsterdam gate on 16 and 25 April, 16 July, 1 and 19 November and 4 December, and the strings of light in the evening of 4 December; last, only as it is now, the eastern beds in that evening and in July.

Until now the Walk had two rows of tall trees that were lindens in July and cherries in April. The dated photographs of 22 September 2025, 16 April, 19 November and 4 December 2026 show small double cherries, so these stand now, all the year. `kWalkCherries` in `seasons.h`; `WALKCHERRIES=0` in the environment brings the lindens back.

- **Cherries**: 40 in two rows, 6.35 m apart, and one in each corner by the plaza. Vase form, stem free to 1.85 m, some 5.5 m across and 6 m high, the middle boughs highest. Pink in April with bronze first leaves, dark dull green in July; the southern row turns some days after the northern one; bare on 4 December.
- **Under them**: periwinkle in place of pachysandra, its blue flowers in April, green all winter (measured on 19 November in the shade 48 61 46 beside a drive of 91 100 111), a broad band of white daffodils along the drive, bare mulch round each foot.
- **Evergreens** in pairs either side of each bench bay, a low clipped hedge between the pairs (`area_walktoday.cpp`), round the bays of `bays.h`. Eight tall lindens by the two gates only.
- **Strings of light** follow the new trees by themselves, from the foot to the ends of the twigs. Warmer than before, no two limbs wound equally close, lamps at uneven distances with gaps between them (`treelamps.cpp`, `treelamps.vert`).
- **What it costs**, old and new by turns, one world at a time, two rounds, software renderer, 640 x 360, Standard: from the Amsterdam side in April 1555 ms before and 1063 now, from the plaza in July 1122 and 771, in December 764 and 621: a third to a fifth less (measured before the benches came in from `main`).
- **What is not proved**: one of the four corner trees, south-west, stands by symmetry; the other three and the missing oak at (49.5, -96) are confirmed by side A from the photograph of 4 December. The four smaller cherries of the south row next to the plaza are taken to be those of the eastern bed. The evergreens' kind is a guess. No photograph of July or of the turning before 19 November is known: the dark green and the first turning are what one would expect of the kind.

## Spring in steps, and the bed south of Journalism (29 December, the bed needs a cook)

`docs/trees/spring_and_bed.jpg`, as it is now, no picture of before: the bed on 25 September from two sides; Hamilton Lawn on 29 April, 10 May and 2 June; the elm before Earl Hall on 10 May.

- Big trees have some two thirds of their leaf at first, three quarters on 10 May, and close at the end of the month; the young leaf is lighter and yellower (`seasons.cpp`). No picture proves these steps, they are general knowledge. An elm's leaf has the dull skin of the linden's.
- The bed has two broad clipped mounds at its southern end, anemones behind them, a tall white rose of Sharon, a shrub with yellow margins, and greener lilyturf hanging over the kerb (the undated autumn film, 98 to 106). In winter it is the bed that stood there before.

## Handover (30 December): where the trees stand, and what is unfinished

**5f3bcca40 is the last tested state** (70 programs linked, none refused by WebGL or the Microsoft compiler, 16 textures) and the one named for the cook of that night. The commit that brings this note adds one unfinished change on top, the bark. Whoever wants none of it takes 5f3bcca40, or puts `shaders/bark.glsl` back to it.

**Unfinished: bark (`shaders/bark.glsl`). This form has not been drawn or compiled, only `tools/check_shaders.py` has been over it.**

- Why: under dated clouds bark is far too dark, .03 of the asphalt beside it on College Walk where the film of the tour has .15; and from some 3 m on the furrows run together.
- First form: .09 on College Walk. The elm on Morningside Drive (301 -57) looked right; the trunks by John Jay (78 -153) turned pale and blotchy.
- This form is meant to cure that: only dark bark is lifted, and the sharper furrows fade between 9 and 20 m. To be looked at: those two places and College Walk under `at:1204-1300:overcast`, a trunk in the sun near and at 3.5 m, one by John Jay in July.
- It reads the sheet of bark once more per pixel on rough trunks beyond 2.5 m. Not timed.

**The haze of bare crowns, its cost** (with it against `NOVEIL=1`, by turns, two whole rounds of four planned, three readings each, software renderer, 640 x 360, Standard): College Walk on 4 December, cloudy, 625 and 647 ms; on 10 December, clear, 941 and 938. The rounds differ by more than that among themselves (0 and -7 per cent in the first place, +2 and -1 in the second), so no cost can be seen, and none is proved absent. It says nothing about a browser on a card. The page keeps it off until it is measured there.

**Far crowns are whole** (e4c2f517a, the loading session's cure): width of the farthest version against the nearest, July: 76 of 131 kinds narrower than eight tenths before, 3 now; October 85 of 130 and 8. Not looked at: the shadows by themselves, and the change from near to far while walking.

**Mulch round the cherries** has side A's old dark brown (84 68 55 in the sun of 16 April 2026), not measured in ours. The orange ring in December is fallen leaves lying on it.

**Not begun**

- Open tree pits on 116th Street before the Law School, after side A: x 175.3 to 179.3 and 190.6 to 194.5, y -97.4 to -96.0, black mulch, a pale stone edge on the two sides away from the kerb. Look first whether the docks for bicycles stand in the way.
- Daffodils all alike and evenly set, their fallen petals too large.
- Sunny tops of hedges darker than the film; one ball of box in the south beds too green in November.
- Nothing since 48b6f957c has been seen in the browser.

## A fresh look, and what came of it (30 December, partly needs a cook)

Twelve pictures (South Lawn, College Walk, Low's north side, Morningside Drive; 29 April, 6 November, 4 December), two viewers who did not know of each other: "what tells you that this is not a photograph? The plants only." Pictures of twelve in which each named it:

| | first | second | |
|---|---|---|---|
| lawns: a line where the blades end, streaks behind it | 6 | 6 | mended by the day cycle session |
| hedges and clipped shrubs as cells, plates, cushions | 6 | 5 | 1 |
| bare twigs: blunt rods, dotted, a ghost haze | 4 | 5 | 2 |
| crowns of pasted clusters, flat patches | 5 | 7 | 3 |
| single plants too bright or of one colour | 3 | 5 | 4 |
| fallen leaves: missing, or like chips; mulch as painted ovals | 4 | 4 | 4 |

They took for real: the Japanese maple behind Low, the limbs of planes and of the great street trees, avenues far off, leaves along the kerb.

`docs/trees/fresh_look.jpg`, before and after.

1. **Hedges**: from some 8 m on the picture of a clump had blurred into a smooth disc with a dark rim. There the pictures melt into one another, and a grain of shoots runs over all of them that is fixed in the world and never finer than the picture can hold (`gbuffer.frag`). Balls of box and broad-leaved evergreens have it at their own size of leaf.
2. **Bare twigs**: the dots were only a picture of 16 frames, after 80 they are gone (pictures of twigs for others: 48 frames or more). The blunt rods were real: a shoot thinner than a pixel was kept whole or left out. It fades towards its tip now, and the twigs finer than that are drawn 1.6 times as strongly. While one walks no worse than before (one short film of each); by night no darker before lamps and lit fronts (three places, mean of the upper half within 2 per cent).
3. **Crowns**: a spray in the sun among others in the shade stood out as a pale star, because all its leaves had one light and a white sheen. Every leaf has its own share now, and turned and quite young leaves do not shine.
4. **Smaller things**: leaves lie on Morningside Drive too, the map of them had ended before it; the mulch round the cherries is brown grey (no picture shows its colour); the reddest maples no longer burn under a grey sky; the double cherries of late April stand pink over green, not over mustard; elms in April have their haze over the whole crown.

5. **The haze of bare crowns in the shade** (`docs/trees/haze_shade.jpg`, before and after, 10 December, one o'clock): it took the sun for granted and shone sandy yellow on a College Walk that lies in the shade of the houses. Every corner of its cards asks the shadow maps twice now, in the vertex program. Its cost was not measured by itself. Seen in the browser: no.

Not touched: daffodils all alike and evenly set; petals too large; bark too soft on the great street trees.

Time, by turns with the state before (21f525688): two rounds, software renderer, 640 x 360, Standard: Morningside Drive in November 1097 and 1100 ms, College Walk in December 579 and 559, South Lawn in November 915 and 914, Hamilton Lawn in July 792 and 794. Seen in the browser: no.

## Hedges: ends, outline and tone (29 December, needs a cook)

`docs/trees/hedge_ends.jpg`, before and after: a hedge 8 m away in July (middle version), its end by the gate of the southern lawn from two sides, and a hedge under October clouds. `docs/trees/hedge_walk.mp4`: the state on `main` and now.

- **Ends**: the step that takes plants off the paving took away or moved the ends of hedges, for an end is placed by its outer face, over the kerb. A bare black body was left, and the pictures of the last length stuck out past it as a round knob. The ends are kept now (`check_beds.cpp`), the lengths stop before them (`area_hedges.cpp`).
- **Outline**: found by drawing each version alone from the same place. The change some 12 m away was the middle version giving way to the nearest: its pieces hung over the shaded flank as scallops. On the edge it has small pieces now, as the farthest version since this morning.
- **Tone**: under cloud the two farther versions were twice as light on their sides as the nearest (.28 of the top; the nearest .14, the film .11 to .14), so a hedge grew dark as one came near. They agree within a tenth now, and the clumps with dark rims are flat.
- **Autumn clouds**: yew hedges were nearly black from September to November; a third of the lift they have in the sun. One bright ball of box in the south beds is still too green.
- A fresh viewer on the film, asked what moves that should not: the hedge's outline holds, only its top edge darkens, "barely noticeable". Weak bands on the receding top for some seconds.

## April and October, single trees (29 December, the magnolias need a cook)

`docs/trees/april_october.jpg`, before and after: the tubs by Journalism on 8 April, elms on 12 April, the Yoshino cherry on 28 October (the last pair from two places).

- The bare shrubs in the tubs are small magnolias of the library and flower before their leaves; from the end of April the summer planting stands there as before.
- Elms wear a thin haze of pale green for some weeks before the leaf (their winged seeds). General knowledge, no picture proves it. A first form with flowers looked like an orchard in blossom and was thrown away.
- Yoshino cherries were one even salmon pink at the end of October and looked like blossom; now yellow, green and salmon mixed and half bare about 6 November (dated photographs of 2026, by side A's description).

## What rested on the undated autumn film as "the newest": a list, nothing changed (29 December)

That film is from 2024 at the latest. Only what a dated picture or dated news speaks against counts as contradicted.

| What | Rests on | Against it |
|---|---|---|
| College Walk: tall closed rows, linden leaf, brown trunks, pachysandra | that film and the July film of 2021 | contradicted by four dated photographs; replaced above. The sections on its July rows and white specks hold only with `WALKCHERRIES=0` |
| the oak by the plaza at (49.5, -96) | the film, 456 and 464 | the photographs of 19 November and 4 December have none; left out |
| tall trees and planting beside Pulitzer and Kent, towards the Walk | the film, 98 to 106 | in doubt: the university's news of February 2025 (read in search summaries only) names four trees by Pulitzer and three by Kent taken out, and benches beside Pulitzer. A dated picture of the two fronts is needed; the bed before Journalism's east windows is the nearest of ours |
| all "late September" colours, and the days on which planes, elms and small trees turn | the film's date, worked out from the sun alone | not contradicted, but the year is not 2026 and the day may be some days off. The photograph of 22 September 2025 could test them |
| box balls and lilyturf before Mathematics and Lewisohn, pachysandra round the great plane, the rims round the Van Amringe memorial, yew at Earl Hall | the film, 356 to 398 and 1404 to 1586, called "autumn 2026" in the sources | nothing known against them; only the year in the comments is wrong |
| elms before Furnald, instead of the small round trees of the July film | the film is newer than July 2021 | still so: 2024 is newer than 2021. No dated picture known |

## Spring: the list (29 December; A to C and G are mended since)

`docs/trees/spring_list.jpg`, ours at one o'clock, Standard. Ours only: no spring film is known here, the dates come from photographs named in `seasons.cpp` (16 and 29 April). What is said is what one would expect of the kind in New York, not what a picture proves.

| | Place | What is suspect in ours |
|---|---|---|
| A | College Walk, 16 April | tall trees that stand as lindens in July are pink cherries in April. The photographs of 2025 and 2026 show small cherries there, the films tall lindens: the question which it shall be is the owner's (`kWalkCherries`). Until then both cannot be right |
| B | College Walk, 29 April | the strongest: the young leaves are orange and yellow, the row looks like October. Bronze suits a double cherry's first leaves, for days and as a tinge; a linden's are fresh light green |
| C, G | College Walk and before Earl Hall, 10 May | crowns as closed and as dark as in July. In early May leaves are smaller, lighter and yellower green, and one sees through |
| D | Hamilton Lawn, 16 April | plausible: a haze of first leaves. No flowers or seeds of the elms, which give the bare crown its brown and green before the leaf |
| E | Hamilton Lawn, 29 April | nearly full already; the second tree from the left is dusted with white, the gloss again |
| F | before Earl Hall, 29 April | the elm is dull olive, later in the year than its neighbours; the plane behind it is right, still nearly bare |
| H | before the chapel, 10 April | nothing: the tree is a hornbeam, bare in these days. No magnolia was found in flower in the places looked at; where they stand by Low has still to be looked at |

## The other old trees of July: the list these came from (29 December)

`docs/trees/july_list.jpg`, ours on 8 July at one o'clock, Standard. The films are not on this machine, so what is said here is what ours does beside the finds of 2300 and 2318; whether the film does the same is for those who have it.

| | Trees | What is suspect in ours |
|---|---|---|
| A | College Walk, the first linden beside the plaza | lime tips round a nearly black inside; two boughs stand out alone, sky between them |
| B | College Walk to the east, from within | the row is closed and dark, but each tree has the same height and a ragged top; the two sides differ in green |
| C | the same row north-east of the lawn, seen from the lawn | gaps in which the hall behind shows; olive beside blue green within one crown |
| D | the row before Dodge | browner than the row in C at the same hour, airy, single dark boughs below |
| E | two maples before Lerner and Furnald, from afar | brown green; the one on the left has a thin tail of boughs at its foot |
| F | the west side of the lawn, from Butler | the green one is the maple; the one that looks bronze is the old American elm before Furnald (93 101 43 in the middle, red .84 of the green). No wrong season: its calendar is still in full summer. It is the yellow green all our old elms wear and those by Hamilton wore until now (.86; the film there has .64 to .74) |
| G | the tall tree (honey locust in leaf) at Butler's east corner | thin, lemon yellow, foliage only at the top |
| H | a linden bough close by | the form is right; every leaf has the same green and lies the same way; their size is to be measured against a photograph |

