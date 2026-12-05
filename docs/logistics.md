# Getting things around the site

**Status: a first plan and a count of trips. Nothing is built; loads, speeds and times are
assumptions, and the Carrier's payload has not been estimated yet.**

How does the harvest get from the growing halls to the kitchen, and how do new plants get
to their places? Until now the plan named the robots but not the road. This page adds the
road: **a warm service corridor**, and counts what has to travel on it.

![Site plan with the service corridor along the north ends of the rack halls and inside their outer walls to the glasshouse](../hardware/site-concept/images/site-plan.svg)

## The corridor

- A **spine** three metres wide runs east to west between the service buildings (nursery,
  kitchen, nutrient recovery) and the rack halls.
- The rack halls' **work cells now sit at their north ends**, opening onto the spine. The
  cranes' [transfer lane](transfer-car.md) is at the south ends, so cranes and carriers
  never cross.
- Two **side corridors** run inside the rack halls, along their outer walls, to the
  glasshouse. Nothing sticks out of the 100 m block. The four modules take 16.4 m of a hall's
  20 m, so the corridor's 3 m fits, but it leaves only 0.6 m for the partition wall and the
  gaps between racks. That is tight and unchecked.
- It is indoors and heated. Lettuce cannot go outside at −20 °C, and crates of food must
  stay clean.
- Three metres lets two carriers pass with room for a person walking. People and carriers
  share it, at the Carrier's walking pace of 0.8 m/s.

Nothing drives between the racks. Everything a hall sends or receives passes through its
work cells: the crane brings the tray, the Tender works on it, a Carrier takes the crate.

## What travels, and how

| What | From → to | How |
|---|---|---|
| Leaves and herbs | Rack-hall work cells → kitchen intake | Tender cuts into crates; Carrier takes two crates a trip |
| Cucumber, tomato, pepper | Glasshouse → kitchen intake | Picked onto the rail trolley, set down at the row end, crates on by Carrier |
| Mushrooms | Dark rooms in the service building → kitchen | Carrier |
| Seedlings | Nursery → rack-hall work cells | Plug sheets of about 150 seedlings in a crate's place; Tender sets them into the tray; the crane puts the tray away |
| Roots, trimmings, old leaves | Work cells and glasshouse → nutrient recovery | Closed crates of their own colour |
| Kitchen waste | Kitchen → nutrient recovery | The same |
| Empty crates | Back on every return trip | Through the crate washer first |
| Empty trays | Stay in their hall | A tray is 2.4 m long and does not fit a Carrier. It is washed at a washer beside the work cells and goes back into the rack by crane |
| Glasshouse plants | A truck to the gable end, once or twice a year | A crop change is a few days' campaign with people, as in every glasshouse today |

## How much: the busiest day

```
uv run simpo-site-sim --logistics
```

For the default site of the [whole-site simulation](site-simulation.md)
([`logistics.py`](../site/src/simpo_site/logistics.py)):

| What | Way | Crates a day | Trips | One trip, there and back | Carrier-hours |
|---|---|---|---|---|---|
| Leaves and herbs | 45 m | 40 | 20 | 3.2 min | 1.1 |
| Cucumber, tomato, pepper | 110 m | 50 | 25 | 5.9 min | 2.5 |
| Mushrooms | 20 m | 24 | 12 | 2.2 min | 0.4 |
| Seedlings | 45 m | 7 | 4 | 3.2 min | 0.2 |
| Roots and trimmings | 45 m | 4 | 3 | 3.2 min | 0.2 |
| Glasshouse leaves and stems | 110 m | 14 | 8 | 5.9 min | 0.8 |
| Kitchen waste | 35 m | 8 | 5 | 2.8 min | 0.2 |
| **Together** | **11 km** | | **77** | | **5.4** |

- **Two Carriers do it, one of them a reserve.** About a tonne of produce a day is only 77
  trips. A carrier passes on the corridor every six minutes.
- **The glasshouse is half the work**, because it is furthest from the kitchen. If the
  site grows, a door from the glasshouse straight into the kitchen wing would save more
  than a faster robot.
- **A conveyor is not worth it at this size.** It would run empty almost all day.
- At half the speed it takes three Carriers; with four crates a trip, 40 trips.

Assumed crate fills: 5 kg of leaves, 14 kg of fruit, 4 kg of mushrooms, 12 kg of waste.
A quarter of the harvest's weight again leaves as roots and trimmings, and a tenth as
kitchen waste. None of these is measured.

## Clean and dirty

Food and waste share one corridor. That is normal in small food plants, with rules:

- Food travels in closed, lidded crates; waste in closed crates of another colour that never
  enter the kitchen.
- Food crates go through the crate washer before every reuse.
- Waste runs are made after the day's harvest runs, and the Carrier that makes them is
  washed down before it carries food again, or one Carrier is kept for waste.
- The kitchen has two doors: an intake from the corridor and a dispatch to the delivery
  robots on the road side. Nothing comes back in through dispatch.

Whether the municipal food authority accepts a shared corridor on these terms is one of the
questions for the first meeting ([kitchen.md](kitchen.md)).

## Open points

- The Carrier's payload is now estimated, not tested: two crates of fruit make 49 kg in all,
  and it runs about 4.4 h or 13 km on a charge (`uv run simpo-carrier-sim --sizing`). The
  motors and battery have margin; the crate's place on the deck does not. Set 10 cm too far
  back, the load lifts the front casters at a gentle start, so the deck needs crate stops.
- How the Tender hands a full crate to a Carrier, and how a Carrier hands it to the
  kitchen's intake conveyor. Both are docking tasks that the Carrier's software has only in
  outline.
- The glasshouse end: where trolleys set crates down, and how a Carrier picks them up there.
- Fire compartments. A corridor that joins every building needs fire doors, and carriers
  must cope with a door that is shut.
- Charging places along the corridor.
- The corridor adds about 560 m² of heated floor that grows nothing.

## Next steps

1. Weigh a real Carrier and measure its running time with two full crates.
2. Design the crate hand-over at the work cell and at the kitchen intake, with stops that
   fix where a crate sits on the deck.

The corridor and the transfer lanes are in the 3D model of the site. In the picture from the
south the spine is hidden behind the data hall, and the side corridors show only faintly
through the outer walls of the rack halls.
