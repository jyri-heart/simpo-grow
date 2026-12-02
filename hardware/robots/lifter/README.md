# Lifter

The robot that puts trays into a rack and takes them out: a Carrier drive base standing on
two legs, with a mast and a pair of forks. See [the robot concept](../../../docs/robots.md)
for how it fits into the family, and the [Carrier](../carrier/README.md) for the base it is
built on.

> **Status: a design proposal.** Nothing here has been built. Part choices are typical parts,
> not tested ones, masses are estimates, and sizes marked "measure" must be checked against
> what you actually buy. The software is tested in simulation only.

<p>
  <img src="../images/model-lifter.png" alt="The Lifter seen from the front right, holding a tray at chest height" width="38%">
  <img src="images/model-lifter-rear.png" alt="The Lifter's base seen from behind, showing the braces and one leg" width="58%">
</p>

## At a glance

| | |
|---|---|
| Size | 1250 mm long, 680 mm wide, 1950 mm tall |
| Forks | Two, 645 mm long, 320 mm apart; top surface travels from 80 to 1620 mm above the floor |
| Rated load | 6 kg: one 500 × 380 mm tray of leafy crops with its water drained. A planning figure |
| Lift | Stepper motor on a 10:1 worm gearbox, 15 mm toothed belt, 0.1 m/s |
| Drive speed | About 0.35 m/s with the forks down, 0.1 m/s with them up, set in software |
| Estimated weight | 31 kg without a load |
| Everything else | As the Carrier: hub motors, 36 V battery, Raspberry Pi, ESP32 safety controller |

![Side and top views of the Lifter with its main dimensions and footprint](images/layout.svg)

## Why it has legs

The first sketch of the Lifter was a Carrier with a mast on its deck and the forks sticking
out in front. Worked through, that robot falls over: a tray held ahead of the front casters
is balanced only by the weight of a light base, and with the rated load the same estimate
as below puts its centre of mass outside its footprint.

The Lifter therefore stands on **two legs that reach forward under the load**, as a manual
pallet stacker does. The casters move from under the base to the tips of the legs, so the
tray is always inside the footprint. This changes three things:

- **The Lifter is not a tool on a Carrier.** Its mast is bolted to the frame, not to the tool
  interface, and its casters are elsewhere. It shares the Carrier's frame, drive, power and
  electronics, but a Carrier cannot become a Lifter by swapping a tool.
- **The place a tray is taken from must let the legs in.** It needs an opening at least
  700 mm wide at floor level and free floor underneath. A Carrier fits between the legs, so
  the Lifter can take a tray straight off a Carrier's deck from either end.
- **It turns in a wide circle.** The leg tips swing 1.1 m out from the drive axle, so the
  Lifter needs about 2.2 m of clear floor to turn on the spot.

## How it is built

- **Legs.** A 660 mm beam of 30 mm profile bolted under the front of the frame, and two
  600 mm legs going forward from its ends, 600 mm apart on the inside. Each leg has a 50 mm
  swivel caster under its tip. The Carrier's caster rail and front bumper are left out.
- **Mast.** Two 1850 mm uprights of 20 × 40 mm V-slot profile, 240 mm apart, standing 30 mm
  ahead of the frame so the carriage wheels can pass behind them. Metal angle brackets on
  their inner faces join them to the frame's two front rails, a bar joins them at the foot
  and another at the top, and two braces run from halfway up the mast to the rear corners of
  the frame.
- **Carriage.** Two side plates, each carrying four V-wheels that grip one upright from the
  front and the back, joined by two crossbars. The wheels on one side sit on eccentric
  spacers so their grip can be adjusted.
- **Forks.** Two 645 mm lengths of 20 mm profile bolted along the bottom of the side plates.
- **Lift drive.** The motor and gearbox sit at the foot of the mast, to keep the weight low.
  A toothed belt runs from the gearbox pulley up to an idler under the top bar and back, and
  both its ends are clamped to the carriage.
- **A worm gearbox**, because it resists being driven backwards: the forks should stay where
  they are when the power is cut. This must be tested with the rated load before it is
  relied on.

## Will it tip over?

The estimates below treat the robot as a rigid body with the masses listed in
[`geometry.py`](../../../robotics/lifter/src/simpo_lifter/geometry.py). "Tips at" is the
tilt at which it falls over while standing still. "Dead stop" is the speed from which hitting
a wall would carry it over.

| Forks at | Load | Centre of mass above floor | Nearest edge of footprint | Tips at | Dead stop |
|---|---|---|---|---|---|
| 0.30 m | none | 0.33 m | 0.27 m | 39° | 1.4 m/s |
| 0.30 m | 6 kg | 0.34 m | 0.28 m | 39° | 1.4 m/s |
| 1.00 m | 6 kg | 0.50 m | 0.28 m | 29° | 1.2 m/s |
| 1.62 m | 6 kg | 0.64 m | 0.28 m | 23° | 1.1 m/s |

```sh
uv run simpo-lifter-sim --stability
```

The software allows a quarter of the dead-stop speed with the forks down and a creep of
0.1 m/s with them above 0.30 m, and refuses to lift anything over the rated load.

**What the estimate leaves out:** a sloping or uneven floor, a mast that bends, water
sloshing in the tray, a tray that slides on the forks, and a load placed off-centre. The
masses are guesses until the robot is weighed. Treat the table as a reason to believe the
layout is sound, not as proof that a built robot is safe.

## Bill of materials

In addition to the [Carrier's](../carrier/README.md#bill-of-materials), without its caster
rail, its two 75 mm casters and its caster plates.

### Structure

| Part | Qty | Notes |
|---|---|---|
| Aluminium profile 30 × 30 mm, 660 mm | 1 | Leg beam |
| Aluminium profile 30 × 30 mm, 600 mm | 2 | Legs |
| Aluminium profile 30 × 30 mm, about 900 mm | 2 | Braces. Cut to fit |
| V-slot profile 20 × 40 mm, 1850 mm | 2 | Mast uprights |
| V-slot profile 20 × 40 mm, 220 mm | 2 | Foot bar and top bar |
| Profile 20 × 20 mm, 274 mm | 2 | Carriage crossbars, ends tapped M5 |
| Profile 20 × 20 mm, 645 mm | 2 | Forks |
| Metal angle brackets and joining plates | About 14 | Mast to frame, legs to beam, beam to frame, brace ends. Do not print these |
| Swivel caster, 50 mm wheel, about 70 mm overall height | 2 | Measure the height and the hole spacing |
| T-nuts and bolts, M5 and M6 | About 60 | |

### Lift

| Part | Qty | Notes |
|---|---|---|
| V-wheel with bearings, for V-slot profile | 8 | |
| Eccentric spacer for V-wheels | 4 | |
| Stepper motor, NEMA 23 | 1 | About 0.3 N·m is needed at the motor |
| Worm gearbox for NEMA 23, 10:1 | 1 | Measure its mounting holes |
| Stepper driver for 36 to 42 V | 1 | A full battery is 42 V; check the driver's limit |
| Toothed pulley, 5 mm pitch, 20 teeth, for 15 mm belt | 1 | Bore to match the gearbox shaft |
| Idler pulley for 15 mm belt, with bearings | 1 | |
| Open toothed belt, 5 mm pitch, 15 mm wide, steel or glass fibre cords | 4 m | |
| Limit switch with roller lever | 2 | Bottom, for homing, and top |
| ESP32 development board | 1 | Lift controller: makes the step pulses and reads the switches |

### Printed parts

![The Lifter's eight printed parts laid out as they are printed](images/printed-parts.png)

Written as code in [`printed_parts.py`](printed_parts.py), with STL and STEP files in
[`printed/`](printed/). The sizes each part fits are listed under "Fits" at the top of the
script: measure your own parts, change the numbers and rebuild.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `carriage-plate` | 2 | Side of the carriage: four wheels, one fork, the ends of two crossbars | Wheel axles 60 mm apart |
| `belt-clamp` | 1 | Holds both ends of the belt on the upper crossbar | Belt 15 mm wide |
| `belt-clamp-cap` | 1 | Squeezes the belt into the clamp | The same |
| `idler-bracket` | 1 | Hangs the idler pulley under the top bar | Idler 20 mm wide, 5 mm axle |
| `motor-plate` | 1 | Carries the gearbox on the foot bar; slotted | Gearbox holes about 70 × 50 mm |
| `switch-mount` | 2 | Holds a limit switch beside an upright | Switch holes 22 mm apart |
| `tray-riser` | 2 per tray place | Holds a tray 70 mm up so the forks fit beside it and under the tray | |
| `leg-caster-plate` | 2 | Adapter between a caster and a leg; its thickness sets the height | Caster holes 38 × 32 mm |

**Printing.** PETG, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 15 % infill, no supports.
One set with risers for one tray place is about 400 cm³ of filament, roughly 510 g, and
about 37 hours with PrusaSlicer's default profile. The largest part is the carriage plate,
125 × 215 mm, which fits a 220 mm bed.

**The carriage plates carry the load.** Print them solid (100 % infill), which adds about
280 cm³, check them for cracks and for flexing, and replace them with 5 mm aluminium plate
cut to the same drawing if they show either.

Every file was sliced with PrusaSlicer and is a single closed solid. The only overhangs are
the tops of small bolt holes that lie on their side in the idler bracket and the switch
mount. That shows the parts can be printed, not that they fit or hold.

## Wiring

The Lifter's wiring is the [Carrier's](../carrier/README.md#wiring) with one branch added:

- **The stepper driver takes its power after the contactor**, like the motor controller. An
  emergency stop therefore removes lift power as well, and the gearbox holds the forks.
- **A second ESP32 is the lift controller.** It makes the step pulses and reads the two limit
  switches, and talks to the Raspberry Pi over serial.
- **The top limit switch also cuts the driver's enable line directly**, so the carriage
  cannot be driven into the top bar by a software fault.

## Software

The lift logic is in [`robotics/lifter/`](../../../robotics/lifter/) as plain Python. Driving
comes from the Carrier's package.

| Module | What it does |
|---|---|
| `geometry` | The dimensions and estimated masses everything else works from |
| `stability` | Centre of mass, tipping margins, and the drive speed allowed for a fork height |
| `lift` | The lift axis: homing on the bottom switch, moves within speed and acceleration limits, faults |
| `handling` | The sequence of lift and drive moves that picks up or puts down a tray |
| `sim` | A simulated lift motor and a bay of tray supports |

```sh
uv run simpo-lifter-sim            # take a tray from a Carrier's height to the top level
uv run pytest robotics/lifter      # 15 tests
```

The lift motor has no position sensor: the controller counts the steps it sends. It
therefore refuses to move until it has found the bottom switch, and stops with a fault if
that switch closes when the count says the forks are well above it. After an emergency stop
it must be homed again, and a person decides when, because lowering the forks inside a rack
would put a tray down on whatever is below.

Firmware for the lift controller, and the serial messages between it and the Raspberry Pi,
are not written.

## First steps on the bench

1. **The mast alone, on the floor.** Assemble uprights, bars and carriage, and adjust the
   eccentric spacers until the carriage rolls freely without rattling.
2. **The lift without a load.** Check the direction, the steps per metre against a tape
   measure, and both limit switches.
3. **Does it hold?** Raise the rated load a few centimetres above a soft surface and cut the
   power. If the forks creep down, the gearbox does not hold and a brake is needed.
4. **Weigh the robot** and its parts, and put the real masses into `geometry.py`.
5. **Tilt test.** With the rated load at full height and the robot tethered from above, tilt
   the floor under it, or the robot on a board, and compare with the table.
6. **Only then drive it,** forks down first.

## Not designed yet

- What catches the carriage if the belt breaks. Until that exists, nobody stands under or
  near raised forks.
- The tray bay itself: the rack the Lifter serves.
- A way to know what is on the forks. The software is told the load; it cannot weigh it.
- Bumpers on the leg tips and a sensor that sees a person between the legs.
- How the robot lines up squarely on a rack to within a few millimetres.
- A cable chain for the wires that follow the carriage, if a sensor is added there.
- The lift controller's firmware.
