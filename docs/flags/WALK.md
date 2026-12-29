# The ways visitors take, looked at step by step (28 December)

The gate at 116th Street and Broadway, College Walk to Amsterdam Avenue, up and down the steps of Low, to Butler, Broadway from 116th to 113th Street, Amsterdam Avenue from 116th to 118th. A picture every 10 m to each side, eyes at 1.66 m, tier 1: 91 places, one side on a grey day (`overcast`), the other in the sun of 18 October, 14:30; then Broadway and Amsterdam Avenue once more from the middle of the pavement in the sun. Nothing of it is mended.

What makes one say "this is a game", the worst first. The files are where I would begin; "guess" where I have not followed it into the code.

![1 to 10](join/walk_list.jpg)

| | What one sees | Where (line for `--shots`, `at:1018-1430:clear` unless grey) | File |
|---|---|---|---|
| 1 | Shops without anything in them: the glass of the bookstore is dark and bare, so are the hardware shop and the row across Broadway | `-125.30 -200.00 1.66 320 2 60`; also `-125.30 -300.00 1.66 320 2 60` | `src/b_lerner.cpp`, `src/shops.cpp` |
| 2 | In full sun the clipped hedges before Butler and the bushes on Broadway's median turn nearly black, without leaves to see | `-132.00 -150.00 1.66 220 2 60`; `1.00 -146.00 1.66 220 2 60` | `shaders/light.frag` (guess) |
| 3 | The guard's booth at the Amsterdam gate has a professor's study in it: bookshelves to the ceiling, a desk lamp | grey `118.80 -104.00 1.66 140 2 60` | booth in `src/gate.cpp`; the picture of the room comes from the glass (guess) |
| 4 | The maples of College Walk glow a poisonous green against the light, all the same | `-86.00 -104.70 1.66 -50 2 60` | `shaders/light.frag`, light through a leaf (guess) |
| 5 | Broadway's carriageway is one smooth tan sheet in the sun: hardly a patch, no dark wheel tracks, no oil | `-132.00 -160.00 1.66 220 2 60` | `src/area_markings.cpp`, asphalt in `src/world.cpp` (guess) |
| 6 | The large SUV has a headlight like a frosted box with a lit frame, as big as its wheel; it stands on Broadway again and again | grey `-131.50 -262.00 1.66 -60 -8 45` | `src/area_vehicles.cpp`, `shaders/car_kinds.glsl` |
| 7 | The ceiling under the bridge over Amsterdam Avenue is banded red and green | `118.80 -44.00 1.66 40 2 60` | `src/bake.cpp` (guess) |
| 8 | The creeper on the planters of the deck is mint green and stands out from all other green | `122.60 -40.00 1.66 140 2 60` | `src/area_revson.cpp` (guess) |
| 9 | Along Butler's lawn one round bush after another, the same size and distance | `1.00 -146.00 1.66 220 2 60` | not looked up |
| 10 | On a grey winter day the small lawns are a flat cloth with spots, no blades at two metres | grey `-30.00 -103.50 1.66 80 -25 50` | `shaders/gbuffer.frag` (guess) |

Not on the list:

- A pattern of dots on pillars, cars and pavement in shadow (tier 1) shows in the first frames of a view and is gone when one stands still (60 frames). Whether one sees it while walking needs a film.
- The pictures of `--shots` hold no people, so nothing is said here about the crowd.
- What looks like twigs on the trunks of College Walk are the strings of lights.

## What became of it

- **3, the booths:** clear panes with an inside (`src/gate.cpp`): worktop, small screen, telephone, cup, stool, heater, coat. A guess.
- **1, the shops:** I was wrong about the hardware shop: `src/shops.cpp` builds a whole room for every shop, and from close by it is full. In sunshine the street in the glass hides it, which is set from photographs (`shopByDay()` in `shaders/facade.glsl`) and stays. Only the bookshop in Lerner Hall had black glass; it now has books and clothes from the same kit (`src/lerner_west.inl`), a guess.
- **5, Broadway's asphalt,** against three photographs of the same stretch (Wikimedia Commons, buses 9854 and 9867 and a cab, 16 June 2024, about 11:50, full sun), ours at the same date and hour. Brightness .26 to .40 there, .19 to .34 here: it fits. Red to blue beside the white paint .90 there; here 1.04 to 1.28, now .97 to 1.20. Spread over metres .02 to .04 of the mean there, .05 to .06 here: the real road is more even than ours, without strong wheel tracks or patches, so none were added and the blots are halved.
- **5, lanes of different age:** 31 strips on Broadway and Amsterdam Avenue, each one lane wide and up to 50 m long, with straight edges and tar along them (`broadway()` in `src/area_markings.cpp`). Which lanes is drawn by lot, the same for everybody: a guess. The crossing at 116th Street has none, photographs show it even. Against the white line, side A's film in brackets: in sun worn .43 to .45 (.30 to .55), new .16 to .19 (.13); under a grey sky worn .14 to .28 (.21), new .08 to .13 (.12). Pictures: [lane_strips.jpg](join/lane_strips.jpg), Broadway above, Amsterdam below, sun left, grey sky right.
- **7, the ceiling of the underpass:** the trees on the deck shone green through its concrete, since every light probe took a quarter of the leaves' light even where it sees no sky (`src/canopy.cpp`). That is mended; the green deep inside is gone, College Walk is as green as before. A green band across the middle stayed with this; its cause is found: the sun's bounce lies in layers 3.3 m high, and a place close under the deck took a quarter of the layer ON the deck, ten to twenty times as bright, green over the lawn and red over the brick. Since then `shaders/bounce.frag` takes no layer from over a roof (side A judged it and said yes). Traced light (`TRUTH=48`) as the yardstick, 18 October 14:30, ceiling seen from under the bridge: .024, before .103, with the line .025; red to green 1.25, 1.73, 1.22. Under a grey sky it is still up to twice too bright.
- **The pillars and the pavement under the bridge, measured and left as they are:** on 18 October at 14:30 the near pillars get four times the light they should. It is the bounce of the sun alone (traced .008, ours .107); sky and lamps are right. That bounce is stored for 21 places of the sun and blended between them. At a stored place it is right within .1 to .8 of a stop, between two it is not, because a patch of sun comes and goes on the pavement there: traced .178 on 24 October at 14:19, .008 on the 18th at 14:30. More places over the year would not help (five instead of three: about .15 at that moment, worse than now). Only light thrown back from the sun's patch as it lies at the moment would. Steady and small: the farther pillars get some sky that they do not see (.05), the red wall gets next to nothing (.002 instead of .016). Pictures: [under_roofs.jpg](join/under_roofs.jpg), before left, after right. Turning the colours in `assets/light/sun0.pak` towards their neighbours changed nothing that one sees. Pictures: [under_bridge.jpg](join/under_bridge.jpg), before left, after right.
- **Cars under a grey sky (seen by the lead):** sedan, hatchback and SUV had lost the flat dark patch under them, so in traffic, where the baked map of the open sky does not know them, they hung over the road. `underCar()` in `src/models.cpp` gives it to every vehicle that comes without one. Pictures: [under_cars.jpg](join/under_cars.jpg), before and after under a grey sky, below on a wet road and in snow.
