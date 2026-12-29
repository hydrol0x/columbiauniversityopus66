# What lies on a telephone's graphics card, and what could go

29 December 2026, tier 0 of 3733f831e, before the columns of Low. **Corrected:** the hour's walk drew a tiny picture (197 x 426) to be quick, and how fine the city stands depends on the lines of the screen. At a telephone's own 688 x 1491 the corners take some 60 MB more: so not 875 MB at most but about **930, reckoned**. Goal: 450.

| What | MB at Low | measured |
|---|---|---|
| things: trees, lamps, fences, columns (24 bytes a corner) | 224, of them 195 in use | native, 688 x 1491 |
| far city | 134, 127 in use | 688 x 1491 |
| near squares | 94 | 688 x 1491 |
| shadows of the far city, skyline, plants | some 64 | the rest of 516 |
| pictures of surfaces (ETC2) | some 100 | in the browser |
| maps of the ground, silt, rain, snow, print | some 70 | browser |
| map of the paving (plain, 16 bits, exact numbers) | 30 | browser |
| shadow maps, 1280 x 1280 x 9 | 28 | browser |
| light in space, sky, people, birds, cars, the picture itself | the rest | browser |

**Candidates, those first that nobody can tell apart**

| | MB won at Low | seen | state |
|---|---|---|---|
| finer versions of things reach .8 as far | 21 (13 to 26 at six places) | no: mean difference 0 to .9 of 255 at 393 x 852 | **done**, telephones alone; seven close-ups besides (an urn, leaves at one's feet, lamps, trees): none told apart |
| the same, .6 as far | 38 (35 to 48) | not found in six stills at true size (up to 3 % of the dots differ); not judged in motion | tried, docs/img/phone_detail.jpg: twice three, 1 / .8 / .6 |
| things in 16 bytes a corner, colours in a table as the squares have them | some 25, not 40 to 50 as said before | not at all | counted: of 7.6 million corners only the colours repeat (17 % are different ones), of the slopes 52 % are, so those must stay in the corner. Touches the shaders of all things |
| a fourth, coarser step of the far city (80 cm) beyond some 700 m | 40 to 60 | hardly | reckoned; wants the far squares made anew |
| slabs of things a quarter as large | 5 to 10 | not at all | tried: costs twice as many binds, not worth it |
| shadow maps of 1024 | 10 | edges of near shadows, a little | reckoned |
| the paving map only round the walker | 15 to 20 | not at all | reckoned |
| rain's and snow's maps only on such days | up to 20 | not at all | to be looked at: they seem to be brought on dry days too |

**All of it together: some 150 to 190 MB, so 740 to 780 and not 450.** To reach 450 the surfaces would have to go to 256 dots and the far city to half its reach, and that one sees. The better question is whether 450 is the right goal: page and card together 448 + 760 = some 1,210 MB, and iPhones with 6 GB are said to end a page at about 1.3 to 1.4 GB. The probe on a real telephone (PHONE_TRIAL.md) answers that, not this table.
