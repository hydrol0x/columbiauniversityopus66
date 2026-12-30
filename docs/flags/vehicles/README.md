# Vehicles: cabs one can see into, bodies with edges

Left before, right after 15c6d18ec (shaders/car.glsl only). Names under the pictures: d day, w wet, n night, the number is the distance in metres.

- `vans.jpg`, `buses.jpg`: 3 m. `8m.jpg`: 8 m, of a state shortly before the last one (vans and trucks differ from it only in what is seen through the far side windows).
- `bumpers.jpg`: the last state, in which the edge of the bumpers runs down in a curve towards the wheels.
- Drawn natively at 960 x 640 without the pictures of windows in mirrored fronts. Not looked at in a browser, cost not measured.

What it does:

1. The cabin behind the panes got a tenth of the daylight and by night nothing. It now gets the light of the street, less towards the back, by night that of the lamps; where somebody drives, the instruments shine faintly.
2. The wall behind the seats of vans and trucks had no colour set at all. It has one now, ribbed.
3. Through the far windows one sees road, fronts and sky by the direction of the look, instead of nearly nothing. In a lit bus this street no longer shines with the lamps of the bus.
4. Vans and box trucks: panels pressed into doors and flanks, a black strip along them, bumpers of black plastic. Where exactly the panels lie is a guess, after vans of this kind in general.

Weak still: the coach by night (the ceiling somewhat too light), the bright far windows of the school bus by day. The cars that are modelled whole (carglass.frag) are not touched.

## Paint by night

`paint.jpg` (left today, right after 4d15c61de, which holds all of the vehicles in one): under the street lamps deep paint shone as if lit from within, a navy car stood royal blue. By night it now loses some of its colour and light, the more the darker it is; what it mirrors stays. It sets in with the lamps' share of the light, so nothing jumps at dusk. Yellow cabs and working vehicles are left out. The same patch dims the street seen through the far windows of vans, trucks and the older cars. How dark is a guess: no photograph was at hand to measure against.

`mirror.jpg` (today, C, D; not built in): the clear coat spread its mirror image wide, so that paint looked cloudy beside panes that mirror sharply. Three numbers in `shaders/mirror.frag`: how far the rays are spread (`wide`) and how far apart the five taps on the picture on the screen lie (`t`).

| | `wide`, steep to slant, scratched | taps | dark hatchback | blue sedan | large SUV |
|---|---|---|---|---|---|
| today | .062 to .026, + .03 | 1.25 | .55 % | 1.92 % | 1.68 % |
| **C** | .016 to .007, + .008 | .8 | .80 % | 2.16 % | 1.92 % |
| D | the same | .35 | 1.23 % | 2.70 % | 2.41 % |

Per cent: pixels of the car that change by more than ten steps of 255 from one picture to the next while one walks 3 cm a picture, traffic and lights held still, natively at High. Only one pair of pictures each, so the second digit says little; the order is the same at all three. C is ours: branches and house fronts can be made out on the bonnet, fence and kerb on the flank, and nothing sparkles. In D single bright specks come in on the bonnet and above the sill.

The coat itself is on every vehicle, not only on the three that are modelled whole: `car.glsl` gives it to all paint but where dirt or a scratch covers it.
