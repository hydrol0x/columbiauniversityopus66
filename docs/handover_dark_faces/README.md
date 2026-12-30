# Handover, 30 December 2026: dark faces too pale in the noon sun (not finished, not checked)

**Question:** brown and dark faces in hard noon sun read too pale to viewers. Is it the diffuse light, the sheen of the skin, or the exposure? **Not answered yet.** Nothing in the program is changed; `light.frag` is side A's.

## First numbers
Engine of claude/voice 97f0d0cf, High, software drawing, 15 July 13:00 clear, face to the sun, 1.3 m, one view, one head (side A's `ife`) in four tones. The stored test heads s04, s07 and t54 were not at hand. Brightness in the picture (linear, median) against the colour in the head's file:

| Tone | sunlit skin | shaded skin |
|---|---|---|
| very dark (78 54 43) | 1.34 | .17 |
| dark (112 76 58) | 1.33 | .12 |
| brown (150 106 82) | 1.45 | .10 |
| light (214 170 148) | 1.04 | .11 |

So in the sun the darker three come out a third to a half too bright, light skin about right. This is with `inSun()` at work (the surface colour is lower in the sun than in shade).

**Void:** a first comparison with and without the sheen showed no difference at all. Most likely the line `reload` did not renew the program that drew (there is one for each hour, `pHour`); cause not proven. It says nothing about the sheen. No measured values of real skin were found either: the paper (Weyrich and others 2006) and photographs could not be fetched.

## What comes next
1. `split.patch` on `shaders/light.frag`: SPLIT 0 all, 1 without the skin's sky sheen, 3 without sky and sun sheen. Start the engine anew for each value, with `ONEHOUR=1`; check first that 0 and 3 differ.
2. `heads.py` makes the heads; `views.py SPLIT` writes the list: noon front, noon in its own shade, 16:30, overcast. Run with `MEASURE=2 LOSSLESS=1 NEARONLY=-20,-100,70`, tier 2.
3. `split.py` gives the shares, for the views as `split.py n`, `b`, `a`, `c` (pictures in `live/`, paths as in the lists). Its lit/shade masks are thresholds from the noon view, not tried on the others.
4. Then compare with real dark skin in sun, and send line and pair to side A.

## Also open on this branch
- `openshade` (brighter shade, off): waits for side A's owner. After a yes set its range anew on the version that goes live: in claude/next4 4.4 to 6.5 opens only about two thirds.
- Periwinkle in claude/next4 fits the film (.36 of the drive, film .34).
- Nothing was tried on a real graphics card.
