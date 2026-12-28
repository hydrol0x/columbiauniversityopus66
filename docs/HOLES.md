# Holes that people can see (28 December)

`--holes OUT.txt` at full density, on `claude/fast-phones` 7205be1, names 59 places to the sky and 76 under the ground (`--holes quick`: 15 and 58, the same list as before that branch). Sixty of them were photographed at tier 1 from where the check says they show best, all but three of the 47 places to the sky that a walker sees among them (one of the three is number 2 once more), and looked at one by one.

- **Under the ground: 16 places looked at, most of them on the campus and near it, no hole.** They are subway stairs, sunken courts, ramps, car parks and tracks. The check cannot tell these from holes; the other 60 were not looked at.
- **To the sky: 44 looked at, 14 real holes,** at the 13 places below (the first has two). The rest cannot be seen: slits of a few millimetres in lawns, kerbs and steps, or an honest view under the bridge over Amsterdam Avenue. Not sure of three: h0025 (grey at the end of an alley, 465 -64), h0030 and h0040 (grey strips beside kerbs, 360 -477 and -336 533). The 12 places seen only from the air were not looked at.

Sorted by size and by how many people pass; the ring in the picture is where the check aims. Not mended yet.

![The places in the order of the list](img/holes.jpg)

| | place x y z | what one sees | line for `--shots` |
|---|---|---|---|
| 1 | -214.68 -17.33 40.51 | a paved terrace in pieces, two openings (the other is h0006) | `h0009 overcast -216.38 -16.70 1.66 -21 -64 60` |
| 2 | 269.29 -15.49 40.50 | the ground beyond the terrace is missing over several metres | `h0013 overcast 260.20 -19.38 1.66 23 -26 60` |
| 3 | -174.39 -390.42 36.69 | no ground between two house corners | `h0024 overcast -175.35 -389.12 1.66 -53 -50 60` |
| 4 | -215.00 40.39 38.39 | the end of a flight of steps, about a metre | `h0022 overcast -217.65 36.70 1.66 54 -22 60` |
| 5 | -134.33 510.44 23.48 | a strip between pavement and wall, over a metre long | `h0016 overcast -132.80 509.25 1.66 144 -43 60` |
| 6 | -251.45 393.65 34.31 | the end of a planter, a hand wide | `h0012 overcast -250.40 393.15 1.66 155 -55 60` |
| 7 | -220.40 -30.93 36.20 | an upright slit between two walls, one sees inside | `h0037 overcast -226.70 -28.32 1.66 -22 -17 60` |
| 8 | 265.43 47.99 40.63 | a dark slit under a wall | `h0018 overcast 275.18 47.67 1.66 178 -8 60` |
| 9 | -15.27 -34.00 46.82 | behind a post, a narrow piece of ground | `h0026 overcast -15.52 -30.48 1.66 -84 -21 60` |
| 10 | 310.61 208.98 29.21 | beside the park steps, some 30 cm | `h0048 overcast 311.85 203.83 1.66 104 -26 60` |
| 11 | 469.83 328.75 8.77 | the end of a kerb is open | `h0031 overcast 471.43 329.25 1.66 -163 -46 60` |
| 12 | -467.61 -447.57 7.52 | a park wall, a corner is missing | `h0008 overcast -468.49 -450.50 1.66 73 -19 60` |
| 13 | -466.60 -454.65 7.46 | the same wall, seven metres on | `h0020 overcast -467.39 -455.89 1.66 57 -48 60` |

## The check has learnt what is no hole (28 December, 12:30 UTC)

- A view that gets under the ground counts only if the back of some floor lies above it there. Over a sunken court, cellar stairs or a ramp there is sky or a ceiling. A view that goes down and ends in the sky always counts.
- An opening narrower than 2 cm is left out. The narrowest width in centimetres now stands in the list.
- `HOLES_ALL=1` names everything, as before.

At full density 72 places instead of 135: 31 to the sky (59) and 41 under the ground (76). All 14 real holes above are still named. Of the 16 places under the ground that were seen to be none, 4 are still named; of the 30 to the sky, 9, three of them the doubtful ones.

**It still names too much under the ground.** 35 of the 41 were photographed: most are rocks before the wall of Morningside Park, the sunken car park at -100 480 and house walls below a slope. Three are places of the list above once more. Four look wrong and are worth a look by whoever has the street:

![a to d](img/holes_maybe.jpg)

| | place x y | what one sees |
|---|---|---|
| a | 149 -13 | an open joint of the wall by the underpass, a black panel stands out |
| b | -208 150 | an upright gap in a stone wall, the pavement behind shows |
| c | 469 79 | dark patches along the steps before a house |
| d | -62 397 | a gap between a pier and a wall |
