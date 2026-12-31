# The walk in a headset

Branch `claude/vr`; `main` has none of it. For a Windows PC with an NVIDIA or AMD card and a headset that is driven by the PC (Quest over Link, or any other with OpenXR). Nothing is installed on the headset.

## For the player
1. Unpack the zip into a folder of its own (about 1.6 GB).
2. In the headset: start Quest Link. On the PC, once: Meta Quest Link, Settings, General, OpenXR Runtime, "Set as active".
3. Start `Play in VR.bat`. The first start builds the campus, which takes some minutes; later ones read it from `assets/cache` (it needs 5 GB free, or it is built each time). The headset shows the picture of the loading with its progress, and the campus when it stands.

| | Joy-Cons, other gamepads | Touch | Keyboard |
|---|---|---|---|
| Walk where one looks | left stick | left stick | W A S D |
| Turn | right stick | right stick | mouse |
| Walk faster | R or ZR | right trigger or grip | Shift |
| Jump, choose in the menu | A | A | Space, Enter |
| Crouch, back in the menu | B | B | X |
| Use a door, a bench | X | X | E |
| Centre the view | Y, or press the right stick | Y | C or Home |
| Menu | + | menu button | Esc |
| Map | - | press the right stick | M |

The same list stands in the menu, page VR, with the names printed on the controller that was moved last.

If something goes wrong: `vr-log.txt` in the folder says which card and which VR software were found, how large the pictures are, and every ten seconds how many were drawn.

## How it works
- `src/vr.*`: the headset (OpenXR, through the window's own OpenGL), centring, turning, the sheet with menu, map and words 1.7 m ahead. A made-up headset takes its place with `VRFAKE=folder`: its head goes through a script (ahead, to the right, behind, down, tilted, leaning, menu) and what both eyes saw is written into the folder; `VRFRAMES` pictures for each step. So it can be tried where there is no headset.
- `Renderer::frameEyes`: the world moves once; shadows, lamps, people and the lists of what is seen are made once, for a view that holds both eyes; surfaces, light and glass are drawn for each eye. Each eye keeps a history of its own for the smoothing of edges; both get used to the light together.
- Only the head moves the picture: no swaying, no zoom, no view from behind. What is taken from the wheel (drone, skateboard and so on) is left out, because it shows one from outside.
- Sharpness "Auto": where three pictures in ten come late for five seconds, it goes down a row (`LADDER` in `src/vr.cpp`: 1216 pixels for each eye down to 832, and less far detail). It does not go up again by itself.
- Built by `.github/workflows/windows-vr.yml` with `-DMORNINGSIDE_VR=ON`; OpenXR and SDL (gamepads) are fetched while it builds.

## Open
- Speed on a real card: aim is 11 ms for both eyes at 1216 pixels each.
