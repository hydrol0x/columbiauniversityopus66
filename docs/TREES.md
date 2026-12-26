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
| walk_win | 6372017 | 6439447 | 1025 | 1027 |
| planes_low | 1756523 | 1772461 | 321 | 321 |
| elm_jj | 2518863 | 2512140 | 454 | 454 |
| f035 | 5932897 | 5933341 | 285 | 285 |
| f067 | 146658 | 152892 | 34 | 34 |
| walk_dusk | 5318858 | 5367698 | 1060 | 1062 |
| avery_win | 1648510 | 1656786 | 314 | 315 |
| summer | 2198635 | 2201585 | 471 | 471 |
| f121 | 2263012 | 2287958 | 593 | 593 |

All models together 1805 MB on 5502b7b1, 1818 MB now. College Walk has one per cent more triangles than on 5502b7b1, which had one per cent fewer than the trees before this work; that the two cancel out is reckoned, not counted, because the old trees were never run on the merged state.

## How much of the sky a crown covers

Mean darkening of one part of the crown against an overcast sky, at 10, 20, 40 and 80 m, always the same part of the tree (at 10 m the view from below shows somewhat more sky):

| Tree | before | now |
|---|---|---|
| elm | .324 .354 .363 .388 | .297 .367 .404 .426 |
| plane | .294 .274 .252 .285 | .268 .282 .256 .286 |
| old linden of College Walk | .186 .212 .193 .231 | .154 .161 .134 .190 |

The plane keeps its darkness. The elm still gains with distance, more than before, and the linden is thinner than it was.

## Judged without knowing which is which

A fresh reader got renderings of three states and two photographs mixed, in grey, and gave the fine twigs marks from 1 to 10:

| Picture | before | now |
|---|---|---|
| plane, 7 m and 20 m | 2, 2 | 7, 6 |
| elm, 7 m and 20 m | 2, 2 | 6, 5 |
| honey locust, 20 m | 2 | 5 |
| College Walk at dusk | 3 (first new version: 2) | 5 |
| planes by the lawn | 6 | 6 |
| elms by the south-east court | 7 | 7 |

Both photographs got 10. What the renderings still lack: a steady taper down to hair-thin tips, and the soft haze at the edge of the crown.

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
