<h1 align="center">Columbia University</h1>

<p align="center">Walk around Columbia University and the Manhattan blocks around it, in any season, at any hour, in any weather.<br>Built in C++ on an engine written from scratch.</p>

![Low Library on a November afternoon](docs/img/low.jpg)

<table>
<tr>
<td width="50%"><img src="docs/img/walk_night.jpg" alt="College Walk with the tree lights on, December"><br><sub>College Walk with the tree lights on, December</sub></td>
<td width="50%"><img src="docs/img/walk_spring.jpg" alt="College Walk in April"><br><sub>College Walk in April</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/chapel.jpg" alt="St. Paul's Chapel, late October"><br><sub>St. Paul's Chapel, late October</sub></td>
<td width="50%"><img src="docs/img/avery.jpg" alt="Avery Hall in autumn"><br><sub>Avery Hall in autumn</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/alma.jpg" alt="Alma Mater at golden hour"><br><sub>Alma Mater at golden hour</sub></td>
<td width="50%"><img src="docs/img/tomb.jpg" alt="Grant's Tomb"><br><sub>Grant's Tomb</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/rain.jpg" alt="Rain over Low Plaza"><br><sub>Rain over Low Plaza</sub></td>
<td width="50%"><img src="docs/img/sky.jpg" alt="Campus and the Hudson from the air"><br><sub>Campus and the Hudson from the air</sub></td>
</tr>
</table>

Every picture on this page was rendered by the game itself.

## Download and build

You need a Mac or Linux computer with a graphics card that runs OpenGL 4.1, a C++17 compiler and [CMake](https://cmake.org/download/) 3.16 or newer. On a Mac, `xcode-select --install` installs the compiler. Keep about 5 GB of disk space free.

**1. Download** (about 850 MB)

```bash
git clone --depth 1 https://github.com/hydrol0x/columbiauniversityopus66.git
```

```bash
cd columbiauniversityopus66
```

**2. Build** (a few minutes the first time)

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
```

```bash
cmake --build build -j 8
```

**3. Play**

```bash
./build/morningside
```

Add `--fullscreen` to fill the screen, or `--size 2560 1440` for a window of that size. The first start, and the first one after each update, takes longer than the others: it builds the world and keeps it on disk.

**To update**, run `git pull` and then the two build commands again.

## Controls

| Key | What it does |
| --- | --- |
| **W A S D**, mouse | Walk and look around (click the window first) |
| **Shift** | Jog; press twice and hold to sprint |
| **Space** | Jump, or climb onto a ledge or over a fence |
| **E** | Use what is in front of you: sit down, press a door's button, a high five; again to get up, or on steps to lean back |
| **I**, **7**, **8**, **9** | Wave, point, clap, come here |
| **X**, or **left Ctrl** held | Crouch |
| **Left Alt** | Stroll |
| **Z** | One gear faster, for crossing the map |
| **F**, then **E** and **Q** | Fly, up and down |
| **Tab** (**Y** in a browser) | Jump to the next place: Low steps, Butler, the chapel, Broadway and more |
| **C**, mouse wheel | The camera nearer, up to first person, and out again |
| Right mouse button or **U**, hold | Zoom in; the wheel goes closer or back |
| **Q**, hold | The wheel of things to take: point with the mouse, let go. For now: the FPV drone, the skateboard, the pogo stick, the pressure washer, the sled, snowballs (both need snow) and sidewalk chalk; a short tap puts it away or takes the last thing again |
| Drone | Mouse steers, **W** drives, **Shift** full power, **Space** punches up, **X** drops, **S** brakes, **A D** slide, **C** flips (with W A S D held: that way), **F** changes the picture (action camera, analog goggles, cinematic, clean), **E** takes it up again. The settings also have an Easy mode that levels itself, and Acro, best with a gamepad |
| Skateboard | **W** pushes, **S** brakes, **A D** lean into a turn, **Space** held and let go jumps, with **Shift** the board flips, **A D** in the air turn round, **E** gets off |
| Pogo stick | It hops by itself; **W A S D** lean, **Space** held makes the next hop high, **E** gets off |
| Pressure washer | **Left mouse button** held sprays; go near and sweep slowly over stone or brick: the dirt comes off, the ground darkens with water and dries again |
| **M** | Map of the whole neighborhood: drag, zoom with the wheel, click a building or street and go there |
| **Backspace** | Take back the last change of day, weather or place, step by step |
| **Esc** | Pause and settings: time and weather, graphics, sound, gameplay, mouse and camera, keyboard, gamepad, drone |

Whatever a key changes in the world is said at the top of the picture, with the key that brings it back. To change a key, open Keyboard in the menu, click a line and press the new key.

**Time and weather**

| Key | What it does |
| --- | --- |
| **T** | Pick the day, hour, weather and wind |
| **1** to **6** | Presets: overcast December, golden hour, clear midday, dusk, June afternoon, blue hour |
| **[** and **]**, hold | Turn the clock back and forward; with Shift, the date |
| **V** | Next weather, from clear to thunderstorm and snow |

**Extras**

| Key | What it does |
| --- | --- |
| **O** | Change your clothes |
| **K** | Backpack on or off |
| **0** | Your phone: take a photo |
| **N** | Mute |
| **H** | Show or hide the controls on screen |

**Quality:** the menu has four levels under Graphics, with the frame rate beside them. The first start picks one from the graphics card and the memory; strong and unknown cards get High. Smaller textures and shadows of the two lowest follow at the next start.

**For developers:** started with `--dev` (in a browser with `?dev=1` in the address) the menu has one more page, Developer, and these keys work: **P** flags something wrong with picture and exact place into a zip in `flags/` (**Shift P** shows it), **+** and **-** render scale, **L** target frame rate, **R** reflections, **J** HDR, **B** own body, **,** and **.** brightness. `?check=1` in a browser tests the device.

**Gamepad**

| Button (as on an Xbox pad) | What it does |
| --- | --- |
| Left stick, right stick | Walk, look round; left stick pressed: sprint; right stick pressed: fly and land |
| **A**, **B** | Jump or climb, crouch; up and down while flying |
| **X**, **Y** | Use what is in front of you; camera |
| Right trigger, left trigger | Jog; zoom while held |
| Left bumper | Wave; with the D-pad up, left, right: point, clap, come here; with the D-pad down: take back the last change |
| Right bumper, held | The wheel of things: point with the right stick, let go; the D-pad changes the kind |
| D-pad | Up: next weather; left and right: clock; down: next place |
| View (Back), Menu (Start) | Map; pause and settings |

In the menu the D-pad moves, A takes, B goes back and the bumpers turn the pages. On the map the left stick moves, the triggers zoom and A chooses the place under the cross; A again goes there. The page Gamepad in the menu shows the names of the buttons of the pad in use, PlayStation and Nintendo too. In a browser the map, the menu, the wheel and flying have no buttons.

## More

- [Technical notes](docs/TECHNICAL.md): the engine, the world, tests and all sources
- [In the browser, with others](docs/ONLINE.md): the page, accounts, faces from a photograph, the server, and which detail each device gets
- [Putting it online](docs/HOSTING.md): where what lies, how to upload it, what it costs
- In a headset: a version for Windows PCs with OpenXR is being tried on the branch [`claude/vr`](https://github.com/hydrol0x/columbiauniversityopus66/blob/claude/vr/docs/VR.md); it is not in this one yet
- [Work that is free to take](docs/PACKAGES.md) and [smaller things to fix](docs/BACKLOG.md), for people and their agents

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL. Buildings, trees and terrain from NYC Open Data. All sources and credits are in the [technical notes](docs/TECHNICAL.md#sources).

This is an unofficial recreation. The names and marks of Columbia University and of the businesses shown belong to their owners.
