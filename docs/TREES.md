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
