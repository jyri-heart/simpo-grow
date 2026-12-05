# Rack module: how tightly it can be packed, and whether one crane keeps up

Status: **estimates from geometry and simple motion formulas.** Nothing here is measured, and
no crane has been chosen or designed. The figures come from
[`robotics/crane`](../robotics/crane/) and can be printed again:

```sh
uv run simpo-crane-sim --space   # floor use of different module shapes
uv run simpo-crane-sim           # crane trip times and a day's work
```

The rack module itself is described in [the site concept](site-concept.md#rack-module).

## Floor use

One starting point of this project is to grow as much as possible on as little as possible.
The table compares shapes of the rack module by plant sites per square metre of hall floor,
with the work cell at the aisle end counted as floor.

| Layout | Aisle | Hall height | Plant sites per m² of floor | Lettuce heads per m² a day | Against the concept now | What it asks for |
|---|---|---|---|---|---|---|
| Floor robots driving between low racks | 3.1 m | 3.6 m | 28 | 0.8 | 0.19× | The layout of our first hall picture. Dropped |
| **Site concept as it is** | 1.5 m | 7.5 m | 149 | 4.3 | 1.00× | |
| Longer aisle, 24 positions | 1.5 m | 7.5 m | 158 | 4.5 | 1.06× | A crane that travels 60 m |
| Taller, 16 levels | 1.5 m | 9.5 m | 198 | 5.7 | 1.33× | A higher hall and crane |
| Taller, 20 levels | 1.5 m | 11.5 m | 248 | 7.1 | 1.67× | A hall 11.5 m high; rules for high racking |
| Two trays deep | 1.5 m | 7.5 m | 188 | 5.4 | 1.26× | Forks that reach 2.5 m; moving the front tray to reach the back one |
| Narrow trays, 0.8 m deep | 1.1 m | 7.5 m | 140 | 4.0 | 0.94× | A third more trays for the same crop |
| Two deep, 16 levels, 24 positions | 1.5 m | 9.5 m | 266 | 7.6 | 1.79× | All of it at once |
| With a transfer lane, cranes shared | 1.5 m | 7.5 m | 132 | 3.8 | 0.89× | 4.4 m of hall at the back for the [transfer car](transfer-car.md); saves two cranes in four |

Heads per day assume lettuce on a 35-day cycle in every site, as elsewhere in these documents.

What the table says:

- **Taking the robots out of the aisle was the big step.** Racks that free-driving robots can
  reach are low and far apart. The crane layout grows about five times as much on the same
  floor.
- **The aisle is already close to its limit.** It is 1.5 m because a tray 1.2 m deep has to
  pass through it. A narrower tray narrows the aisle but does not help: the racks shrink as
  much as the aisle does.
- **Height is the cheapest lever in floor terms.** Four more levels add a third more plants
  on the same floor. It costs a higher building, a taller crane and more lamps, and
  somewhere there is a height where building rules for high racking start to apply. We have
  not checked where.
- **Two trays deep is the other real lever,** because it halves the aisle's share of the
  width. It makes the crane slower and more complicated (see below).
- **A longer aisle helps little** but halves the number of cranes per tray, which matters for
  cost, not for floor.

This is geometry only. It does not say what a layout costs to build, how much light and
cooling the extra plants need, or what a hall of a given height costs.

## Crane trip times

Assumed crane, chosen gently because a tray of plants stands in water: 2 m/s along the
aisle, 0.5 m/s up and down, slow starts and stops, and 15 seconds to take or set down a tray.
The carriage travels and lifts at the same time. These are planning guesses, not a
supplier's figures.

| Layout | Trays per crane | Fetch one tray | Longest fetch | Swap (return one, bring another) | Swaps an hour |
|---|---|---|---|---|---|
| **Site concept as it is** | 288 | 60 s | 74 s | 102 s | 35 |
| Longer aisle, 24 positions | 576 | 75 s | 104 s | 122 s | 30 |
| Taller, 16 levels | 384 | 61 s | 74 s | 103 s | 35 |
| Taller, 20 levels | 480 | 63 s | 74 s | 105 s | 34 |
| Two trays deep | 576 | 86 s | 100 s | 153 s | 24 |
| Two deep, 16 levels, 24 positions | 1536 | 102 s | 130 s | 174 s | 21 |

Height costs the crane almost nothing: it lifts while it travels. Depth costs half as much
again, because the tray in front has to be set aside first.

## A day's work

How often a tray comes down decides everything. Each visit here takes the robots in the work
cell 10 minutes, which is a guess.

| Trays come to the work cell | Visits a day | Crane busy | Work cell busy | The day takes |
|---|---|---|---|---|
| 6 times per crop (plant, weekly look, harvest), one station | 49 | 1.4 h | 8.2 h | 9.6 h |
| The same, two stations | 49 | 1.4 h | 8.2 h | 4.1 h |
| Every tray every third day, two stations | 96 | 2.7 h | 16 h | 8.0 h |
| Every tray every day, two stations | 288 | 8.1 h | 48 h | 24 h |
| Every tray every day, six stations | 288 | 8.1 h | 48 h | 8.1 h |

- **The crane is not the bottleneck. The work cell is.** One crane serves the module with
  hours to spare, even in the larger layouts. The robots' time per tray sets the pace.
- **Daily inspection by bringing trays down does not scale.** It would need six stations per
  module. If plants must be looked at every day, the cameras should go to the plants: on the
  crane's carriage, or fixed in the rack. Trays should come down only for work that needs
  hands.
- With one station the crane waits while the robots work. A second station, so that the next
  tray is ready, halves the day for little cost.

## What is not in these estimates

- The price of anything.
- A real crane's speeds, and how gently a tray of water has to be moved. That needs a test
  with a real tray.
- Faults, charging, cleaning, and trays that have to wait for each other.
- Where a free place is found for the front tray in a rack two trays deep.
- Whether 10 minutes per tray is right. Nobody has timed a Tender on a tray.

## Fitting out the rack with its own crane

`uv run simpo-crane-sim --build` estimates how long the crane would take to put the levels,
lamps and gutters into its own rack. See [self-assembly.md](self-assembly.md).

## One crane for several aisles

`uv run simpo-crane-sim --transfer` follows one crane serving several aisles by a transfer
car. One crane can carry up to eight aisles at six visits per crop; the plan is two cranes
for a hall of four. See [transfer-car.md](transfer-car.md).
