# One crane for several aisles: the transfer car

**Status: a concept with a first simulation. Nothing is built, no supplier has been asked,
and every time below is our own assumption.**

In the [site concept](site-concept.md) every pair of racks had its own crane. A crane in one
module moves trays for about 1.4 hours a day ([rack-module-estimates.md](rack-module-estimates.md)),
so it stands still most of the time. Warehouses solve the same thing with aisle-changing
cranes. This page adds that to the plan: **a transfer car across the back ends of the aisles,
and two cranes for a hall of four aisles instead of four.**

<p align="center">
  <img src="../hardware/site-concept/images/model-transfer-car.png" alt="Four pairs of tall racks seen from their back ends. Across the ends runs a lane with two floor rails and one rail overhead. On it stands a dark car with a tall portal, carrying an orange two-mast crane with a tray of lettuce between two aisles." width="100%">
</p>

## How it works

1. A lane 4.4 m wide runs across the back ends of all the aisles, opposite the work cells.
2. The **transfer car** runs along the lane on two floor rails. On its deck is a short piece
   of aisle rail; above it, on a portal as tall as the crane, a short piece of guide rail.
   The portal's top runs in a rail of its own, so the car cannot tip either.
3. The car stops at an aisle and locks. Its rail stubs now continue the aisle's floor rail
   and guide rail. The crane drives out of the aisle onto the car, held top and bottom all
   the way.
4. The car locks the crane, carries it across to another aisle, lines up and locks again.
   The crane drives in.

Curved rails round the aisle ends would do the same without a car. We chose the car because
the rails stay straight, a crane seven metres tall on a single rail is hard to hold through a
curve, and a car takes less floor than a curve wide enough for a 3.5 m crane.

The 3D model is `hardware/site-concept/models/rack-hall.glb`
(`uv run --group cad python hardware/site-concept/model.py`).

<p align="center">
  <img src="../hardware/site-concept/images/model-rack-hall.png" alt="A whole rack hall from above: four modules of two racks each, a crane at work in the far aisle, and at the near end the transfer lane with the car carrying the second crane." width="80%">
</p>

## The simulation

```
uv run simpo-crane-sim --transfer
```

[`transfer.py`](../robotics/crane/src/simpo_crane/transfer.py) follows one crane through a
day, move by move. Each aisle has a work cell at its front with two stations where robots
need ten minutes per tray, and room for four trays in all. The crane stays in an aisle while
it can swap a finished tray for a fresh one, then goes to whichever aisle needs it soonest.

Changing to the next aisle takes **101 s**: 23 s to drive to the back of the aisle and as long
to come forward in the new one, 12 s on and 12 s off the car, 10 s to lock and 10 s to unlock,
and the trip across. Three aisles over takes 117 s. Most of it is the drive along the aisle,
because the car is at the back and the work is at the front.

Each tray comes to its work cell six times per crop, 49 visits per aisle a day:

| Aisles per crane | Visits | Day's work done in | Crane fetching | Crane changing aisle | Aisle changes | Crane busy |
|---|---|---|---|---|---|---|
| 1 | 49 | 4.2 h | 1.4 h | – | 0 | 33 % |
| 2 | 98 | 4.3 h | 2.8 h | 1.4 h | 51 | 99 % |
| 4 | 196 | 8.7 h | 5.6 h | 2.6 h | 93 | 94 % |
| 6 | 294 | 13.0 h | 8.4 h | 3.9 h | 139 | 95 % |
| 8 | 392 | 17.2 h | 11.2 h | 5.0 h | 179 | 95 % |
| 10 | 490 | 21.2 h | 14.0 h | 5.8 h | 207 | over a 20 h day |

| Most aisles one crane finishes in a 20-hour day | |
|---|---|
| Six visits per crop | 8 |
| The same with a car half as fast and three times as slow to lock | 8 |
| Every tray every third day | 4 |
| Every tray every day | none: the work cells cannot keep up even with a crane each |

What this says:

- **One crane can carry up to eight aisles** at the planned six visits per crop. About a
  third of its day then goes to changing aisle.
- **The car's own speed hardly matters.** A car half as fast gives the same answer, because
  the drive along the aisle dominates.
- **Two aisles per crane cost nothing**: the day is as long as with a crane in every aisle,
  because the work cells, not the crane, set the pace.
- **Looking at every tray often still does not scale**, with or without a car. That check
  belongs to cameras at the racks.
- The crane here changes aisle after almost every other tray. A plan made the evening
  before, which the orders allow, would change far less often; this simple rule is a floor
  for what is possible, not the best.

## The plan now: two cranes for four aisles

| | Crane in every aisle | Two cranes and a transfer car |
|---|---|---|
| Cranes in a hall of four modules | 4 | 2 |
| Day's work | 4.2 h | 4.3 h, each crane with two aisles |
| One crane broken | Its aisle stops | The other does all four in 8.7 h |
| Extra floor | – | A 4.4 m lane: 13 % more hall length |
| New machine | – | One transfer car, its rails, and locks at every aisle end |

Two cranes, not one, because a hall with a single crane stops completely when it fails.
With two cranes and one car, either crane reaches every aisle, and a broken crane can be
parked on a spur of the lane for repair at floor level, away from the racks.

The **13 % more floor** is real: a module was 34 m long and is now 38.4 m. For four modules
that is about 72 m² of hall for two cranes fewer. Whether that trade is good depends on the
price of a crane, which we could not find ([costs.md](costs.md)).

It also fits the [self-assembly](self-assembly.md) idea: one crane can fit out and repair
every aisle, and the car that carries cranes can carry a service platform as well.

## Open points

- **Lining up.** The car's rail stubs must meet the aisle rails within about a millimetre,
  top and bottom, at every aisle, for years. Warehouses do this with locating pins; our
  rail and guide are our own design and are not detailed.
- **Power and data to the crane** across the gap: a conductor rail that is split at the
  aisle end, or batteries on the crane.
- **The car is a single point of failure.** If it stops between aisles with a crane on it,
  both cranes can still work the aisles they are in or can reach. A second car on the same
  lane is the remedy if that proves too little.
- **Safety.** A seven-metre machine moving sideways across aisle ends needs the lane fenced
  and interlocked like the aisles themselves.
- **The portal's top rail** and the car's stability are sketched, not calculated.
- **Scheduling.** The simulation's rule is the simplest that works. A real schedule would
  group work by aisle and take harvest times and the kitchen's needs into account.

## Next steps

1. Ask two makers of stacker cranes what an aisle-changing system costs against a crane per
   aisle, and what change times they reach.
2. Done: the transfer lane is in the floor-use table (`uv run simpo-crane-sim --space`). It
   adds 13 % to a module's floor, so the hall holds 132 sites per m² instead of 149.
3. Write a scheduler that plans the day ahead and compare it with the simple rule here.
