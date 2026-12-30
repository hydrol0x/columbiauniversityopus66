# From the last step of the station out into the street

Side A said yes on 29 December 2026. Written and tested natively the same day: `last_step.patch` (for the stem, after main's station is in it) and `station_main.patch` (for main: the station's own part). What follows below is the plan as it was; first what came of it.

## What came of it

- **Handing over.** From seven places (in the street, coming up, going down, on both sides, and from the gate of College Walk), at two different times of the day: in plain view nobody vanished, nobody came from nothing, nobody was there twice, nobody jumped. On a telephone the same.
- **In time for the train.** Whoever has to be on the last step at a certain second comes from where no crossing holds them up. Up to four seconds late they start late below and catch up on the way. Later than that they go on to another door, and below nobody appears under their number.
- **How many.** 24 to 45 of them were in the street at a time, more than the 20 to 35 reckoned below. College Walk, the plaza and Broadway are as full as before. Only where the last steps can be seen are they all drawn; farther off they are thinned out as everybody else.
- **An error in the station, found on the way.** It looked one train ahead, but some passengers set out more than 105 seconds before theirs: they appeared in the middle of the stairs or the hall. Now it looks two ahead.
- **The number of people with a train** is settled once, by the hour at which it stands at the platform.
- **The moment itself** (`last_step.jpg`, from some 4 m, a tenth of a second from picture to picture). The first try had three faults that no count had shown: arms and legs jumped by up to half a metre in one picture, a telephone or a cup was gone, and whoever went down stood still before the step. Now the old pose is carried over and what the new one lacks of it goes within half a second; hands are empty four seconds before; and the last metres are walked so as to arrive at the right second. In the picture of the change nobody moves a joint farther than in their other steps. Clothes, colours, bag and head were the same for all 19 that were compared.
- **Two who come at different times** saw the same people in 85 to 90 looks of a hundred, about half a metre apart in the middle. The rest: whoever is held up differently on two devices.

Test: `STAIRS=1` (or `2` for the two) with `--crowd`.

## The fault

The ways of the station's passengers end on the last step of the two southern street stairs, at (-123.85, -86) and (-158.4, -86). Whoever goes up with them sees somebody vanish there about once a walk, and somebody appear.

## What is there already

- The passers-by of the street have a door at each street stair (`assets/world/doors.txt`, kind `subway`), for these two at (-124.3, -85.0) and (-158.8, -82.7). They come and go there, but only while nobody sees it (`clockHidden`); if it is seen, they walk on to another door.
- They keep to a timetable that every browser works out by itself (`src/timetable.*`), step round each other and round players, and find their ways in slices.
- The trains and their passengers go by the shared clock too. When somebody is on the last step can be reckoned ahead for every train.

So both halves of the way exist. Only the two do not know of each other.

## Proposal: hand over on the last step

**The station says who and when.** One new function in `platform.cpp`, without drawing: for one train and one side, the list of those who come up and those who go down: number, second on the last step, pace. The loops there reckon all of this already.

**The timetable makes a trip of each.** New places in its list, one round to a train instead of twenty minutes:
- *Coming up:* from that stair, at that second, to a door chosen as for everybody else.
- *Going down:* from a door to that stair, setting out early enough to be there at that second.

**The same person on both sides.** Clothes, body and pace follow from the number, so the trip keeps the station's number. The warmth they dress for is that of the train's round, on both sides.

**The change itself.** Up to that second one side draws them, from then on the other. Passers-by are kept to their time to within a metre or two; the rest is closed over the next steps, not in one picture.

**If they do not meet.** Somebody held up in the street is not on the step at their second. Then this device leaves the passenger below out, and the walker goes on as people do whose door is being looked at. Nobody is there twice, nobody jumps.

## Who steps round whom

In the street: as everybody there, no new rule. On the stairs: as now, they make room for one's own player only.

## How many

By the formulas of the station, at the online setting (four tenths) and the fullest hour: up to 8 come up and 11 go down for each train and side, a train each 105 seconds. If each walks some 60 to 90 seconds above, that is about 20 to 35 people on the street at a time. Reckoned, not measured.

Standard draws 64 in all. So they must take the place of others and not come on top: the ordinary passers-by no longer use these two stairs. The northern stairs and the one at 115th Street stay as they are, no passenger of the station uses them.

A device that draws only part of the passers-by must not drop a passenger on the last step. Whoever it draws below it draws above. On telephones that is the same three in ten.

## To be mended with it

How many passengers a train has is reckoned from the hour of each picture. When the number changes, somebody can come or go in the middle of the way. It should be settled once for each train. Read in the code, not seen.

## The other way

The station's side lengthens the ways by some 40 m along the pavement. That is less work and needs nothing from us. But these passengers know neither the passers-by nor other players and would walk through them, on the fullest pavement of the map, and they would still vanish, only farther off. I would not do it.

## What would show that it works

1. The walk down and up on both sides, twelve times (as on 29 December): nobody comes or goes in plain view at the last step. Before: about one a walk.
2. The same from the street, standing 5 to 15 m from each stair for ten trains.
3. No passenger there twice, none more than half a metre from one picture to the next.
4. Two visitors, one below and one above: the same people for both.
5. As many on College Walk as now, and the time for ways no more than now.

## Not known yet

- How often somebody is held up in the street and misses their second.
- Whether the gate on Broadway gets too full when a train lets its people out in some twenty seconds.
- What it costs. Finding the ways of up to some 40 people a train is new work for the timetable.
