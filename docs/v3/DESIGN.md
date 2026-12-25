# Version 3: design basis

Data: `scripts/plan.py`. Checks on the plan: `scripts/check_plan.py`, result in `docs/v3/plan_check.json`. Checks on the finished model: `scripts/walk_test.py`, result in `docs/v3/walk_test.json`. Drawings: `docs/v3/drawings`.
This is a design for a model. It was compared with published planning figures so that people could use the building. No authority has checked it and it does not claim to meet a building code.

## The idea
One building, one cut. The right party wall is taken away along a single plane at x = 9.60, so every room is seen as it is, whole and in its place. Version 2 had a floor of 7.0 x 4.5 m and several cuts; version 3 has 9.6 x 16.0 m inside.

- **SIDE A, 0.00** record shop, step-free from the pavement. Entrance hall, two browser islands, listening bar at the street window, singles corner, checkout under a skylight, stock room, delivery door on the rear lane.
- **Listening loft, +3.10** a quiet room over the front of the shop with a view down into it.
- **SIDE B, -3.45** listening bar and venue: 20 seats and 14 people standing with every way kept clear; on concert nights, with the two rear tables and their chairs carried into the store under the stair, 16 seats and 24 standing. Bar, banquette, tables, standing area, stage 4.68 x 3.00 m, selector and sound desk, green room, backstage, drinks store, washroom, accessible WC.
- **Movement** one stair core for all levels beside the street door, so the venue can open when the shop is closed; a platform lift between shop and SIDE B for wheelchairs, stock and instruments; an open court behind the building with a second stair, fresh air and daylight for the green room.

## Figures used

| Subject | Published figure | Here | Source |
|---|---|---|---|
| Venue stair | width 1.40 m, riser up to 18 cm, going from 26 cm | 1.40 m, 17.3 cm, 28 cm | Building Standards Act enforcement order (Japan), art. 23, row for theatres and assembly |
| Stair comfort | 2R + G 55 to 65 cm | 62.5 cm | same subject, Kyoto guidance quoted by kakunin-school.com |
| Landing | 1.20 m or more; at least the flight width | 1.40 m | art. 24; Approved Document K (England), 1.20 to 1.23 |
| Headroom on stairs | 2.00 m | 2.18 m least, under the steel that carries the step chests; 2.5 m and more on the line people walk | Approved Document K, 1.11 |
| Two stairs from a basement bar | two direct stairs, with exceptions for small floors | main stair and court stair | enforcement order, art. 121 |
| Open-air stair width | 0.90 m | 1.05 m between the guards, 1.00 m between the handrails | art. 23 |
| Bar work aisle | 0.79 to 0.94 m; 1.07 to 1.22 m for two people | 1.29 m, from the back bar to the sinks | cabaretdesigners.com, bar dimensions |
| Bar height, top depth | 1.07 to 1.14 m; 0.61 to 0.76 m | 1.06 m; top 0.48 m deep, 0.83 m from the edge of the sinks to the guest | same |
| Behind bar stools | 0.76 m least, 1.07 to 1.22 m where busy | 1.56 m with guests seated | same |
| Accessible WC | 1.50 x 2.20 m, 1.50 m turning space | 2.05 x 2.35 m | Approved Document M, volume 2, diagram 18 |
| Main shop aisle | 1.2 to 1.8 m | 1.65 m | storesupply.com; brief |
| Between browsers | 0.9 to 1.2 m; brief asks 1.2 to 1.5 m | 1.45 and 1.70 m; 1.61 m beside the ledges of the party wall | same |
| LP browser | 60 to 75 LPs per bay, 3 mm per LP, 33 cm clear | 48 bays, 36 cm wide, about 36 LPs in each | specialtystoreservices.com, lpbin.com, brewstini.co.uk |
| Club stage | 4.88 x 3.66 m for a duo to four players | 4.68 x 3.00 m, four players | bandstageplot.com; brief asks about 4 x 3 m |
| Standing audience | 0.30 to 0.45 m2 each | 6.6 m2 at 0.45 = 14 people, the marked way out left free | Mayor of London, How to open a grassroots venue |
| Loudspeakers | 2.4 m apart or more, equal sides, 0.6 to 1 m from side walls | 2.60 m apart, 2.86 m to the ear, 1.4 m from the wall | linkwitzlab.com, lautholz.com |
| Real listening bars | 38 to 119 m2 | about 80 m2 for guests, bar and stage | TORAFU (Toh, 118.84 m2), CASE-REAL (Studio Mule, 38.64 m2), No Room For Squares (53.75 m2) |

## Known limits
- Two doors on the step-free way depend on their drives (see below). In a power cut they open by hand, but not easily from a wheelchair.
- The lift does not reach the loft. The listening bar on SIDE A offers the same records without stairs.
- The door between the sound lobby and the stair must open towards the stair, the way people leave. Its leaf comes within 0.22 m of the first step, so magnets hold it open during opening hours and let go when the fire alarm sounds.
- The stage is 0.36 m high with two steps backstage and no ramp.
- Capacity, fire compartments, sprinklers, smoke extract and structure would need engineers. The model shows plausible sizes: retaining walls of 30, 25 and 20 cm, 25 cm slab, 40 cm beams at the frame lines, timber loft on a steel and a glulam beam; the hand figures for the seven main members are in `plan_check.json`.

## Clear widths, measured on the finished model
Aimed for: 1.20 m in the shop, 1.00 m on the way to SIDE B, 0.95 m on the way to the loft, 0.75 m behind the checkout, 0.70 m to the washroom. Solid bodies of six sizes, from a child of 1.15 m to a large adult with a shoulder bag, a wheelchair 0.70 x 1.20 m on every step-free route and a loaded hand truck on the delivery routes are moved along all 27 routes in 4 cm steps, and a table 0.70 m across on its way to the store under the stair, once with the furniture as drawn and once in use: somebody on every seat, chairs pulled out, eleven customers at the bins and the till, a full standing area. In use a body may step aside by up to 50 cm, as people do; the most that was needed is 25 cm, for the bartender passing a seated guest. All 32 door leaves are moved against the house and against the people, and every handrail, guard and strip light is measured. The test found faults that the plan had not shown, among them branches of the maple over the escape stair, a poster in the way of the sliding washroom door and cables hanging in a doorway. The stricter test of the second round found more: the street door brushed the frame of the round window, the lobby door hit a handrail, the loft gate its own post, and the singles table left 0.79 m beside a column. All were corrected in the building, not in the test.

The figures of the last run, scene V3-4820052b, all from `walk_test.json`:

| Route | Used by | Aimed for | Narrowest place in the model | Least headroom |
|---|---|---|---|---|
| Street to checkout | guests | 1.20 m | **1.54 m** | 2.20 m |
| Browsing, middle aisle | guests | 1.20 m | **1.37 m** | 2.65 m |
| Browsing, right aisle | guests | 1.20 m | **1.70 m** | 2.65 m |
| Singles | guests | 1.00 m | **1.26 m** | 2.85 m |
| Listening bar | guests | 1.00 m | **1.37 m** | 2.72 m |
| Street to listening loft | guests | 0.95 m | **0.97 m** | 2.08 m |
| Street to SIDE B | guests | 1.00 m | **1.07 m** | 2.08 m |
| SIDE B to bar | guests | 1.07 m | **1.72 m** | 2.47 m |
| SIDE B to washroom | guests | 0.70 m | **0.71 m** | 2.07 m |
| SIDE B to accessible WC | guests | 0.90 m | **0.96 m** | 2.07 m |
| Second way out of SIDE B | guests | 0.90 m | **1.00 m** | 2.08 m |
| Shop to lift and rear exit | guests | 1.10 m | **1.16 m** | 2.07 m |
| Shop into the lift | guests | 0.85 m | **0.86 m** | 2.08 m |
| Rear lane to SIDE B, step-free | guests | 0.85 m | **0.86 m** | 2.07 m |
| Lift to SIDE B seats | guests | 0.85 m | **0.86 m** | 2.08 m |
| Bartender into the bar | staff, artists | 0.75 m | **0.85 m** | 2.47 m |
| Drinks: lift to bar | staff, artists | 0.80 m | **0.81 m** | 2.08 m |
| Bottles and waste: bar to lane | staff, artists | 0.80 m | **0.81 m** | 2.07 m |
| Musicians: lift to stage | staff, artists | 0.80 m | **0.91 m** | 2.08 m |
| Instruments: lift to the backstage step | staff, artists | 0.80 m | **0.98 m** | 2.08 m |
| Tables into the store for a concert | staff, artists | 0.70 m | **0.76 m** | 2.08 m |
| Green room to stage | staff, artists | 0.70 m | **0.81 m** | 2.08 m |
| Drummer to the stool | staff, artists | 0.50 m | **0.65 m** | 2.43 m |
| Selector | staff, artists | 0.80 m | **0.95 m** | 2.16 m |
| Delivery: lane to stock room | staff, artists | 0.90 m | **0.96 m** | 2.07 m |
| Staff: stock room to counter | staff, artists | 0.85 m | **0.87 m** | 2.08 m |
| Staff: shop floor to counter | staff, artists | 0.75 m | **0.80 m** | 2.76 m |

Doors on the step-free way are also tried from the side on which they are pulled: a wheelchair user needs about 30 cm of free wall beside the handle to open a leaf without rolling backwards. The sound lobby has 45 cm and the rear entrance 1.15 m. The second exit of SIDE B and the door to the lift have only 13 cm, because the corridor is narrow there; both have a door drive and a push pad at each side, drawn on the plan and built in the model.

Places where a wheelchair is not taken: the washroom (the accessible WC is the next door), the drinks store, the working space behind the bar (0.90 m between the low ledge and the column, 0.85 m at the open gate), the drum kit, and the gate at the left end of the checkout (0.80 m; the right-hand one has 1.04 m).

## Art direction
SIDE B is SIDE A turned over. The shop is pale wood, sage and white plaster in daylight; the venue below repeats the same shapes in dark green, walnut and terracotta under small warm lamps. The round window with the record on the street returns as the round absorber behind the stage. One yellow wall runs through all floors beside the stair and leads people up and down. The cut faces are plain terracotta, so the section always reads as a section. Some places stay empty on purpose: the party wall in the entrance, the shop floor before the checkout, the wall between the loudspeakers in the loft, the floor in front of the stage tables.
