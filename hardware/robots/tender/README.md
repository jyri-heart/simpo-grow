# Tender

The robot that handles plants: a Carrier drive base with a lift column, and a small arm that
rides up and down it. It takes seedlings in their pots out of a growing channel, carries
them, and plants them again. See [the robot concept](../../../docs/robots.md) for how it fits
into the family, the [Carrier](../carrier/README.md) for the base, and the
[arm comparison](../arm/README.md) for why the arm is small.

> **Status: a design proposal.** Nothing here has been built. The arm has not been built
> either, so **its link lengths are placeholders** and every reach figure below follows from
> them. Masses are estimates. The software is tested in simulation only.

<p>
  <img src="../images/model-tender.png" alt="The Tender seen from the front left, its arm reaching out to the side" width="36%">
  <img src="images/model-tender-carriage.png" alt="The carriage from above: the arm on its plate and three pot seats on spokes around it" width="58%">
</p>

## At a glance

| | |
|---|---|
| Size | 620 × 560 mm on the floor, 1550 mm tall; the arm reaches 420 mm out to the left |
| Arm | SO-101 follower with 12 V servos: five joints and a gripper. Not built yet |
| Column | One 1250 mm upright; the plate the arm stands on travels from 420 to 1360 mm above the floor |
| Working reach | 240 to 350 mm out from the arm's axis with the hand level. A placeholder |
| Carries | Three pots on a rack that rides with the arm |
| Rated load | 150 g in the gripper: one seedling in its pot. To be measured |
| Works | Side-on: it drives along a shelf and reaches out to its left |
| Everything else | As the Carrier, plus the Lifter's lift drive |

## Why a short arm on a column

No open-source arm has the 0.75 m reach the Tender was first drawn with. Instead of a long
arm, the Tender puts a short one on a vertical axis:

- **The column does the height, the arm does the last 30 cm.** A short arm carries more and
  sags less than a long one.
- **The column is the Lifter's lift in a lighter form**: the same motor, gearbox, belt,
  wheels and software, on one upright instead of two.
- **It stays a tool on a Carrier.** The column's foot bolts to the tool interface, so a
  Carrier becomes a Tender by fitting it. The load is small enough for that, unlike the
  Lifter's.

## What it can reach

![The Tender seen from behind beside the prototype shelf, with the band its gripper can reach](images/reach.svg)

```sh
uv run simpo-tender-sim --reach
```

| Pot on the [prototype shelf](../../prototype-shelf/README.md) | Tab from the arm's axis | Verdict |
|---|---|---|
| Lower tier, near row | 300 mm out, 830 mm up | Reachable |
| Lower tier, far row | 480 mm out, 830 mm up | Out of reach |
| Upper tier, near row | 300 mm out, 1330 mm up | Reachable |
| Upper tier, far row | 480 mm out, 1330 mm up | Out of reach |

**The far row is out of reach**, and the near row's plants stand in the way of it. With this
arm, a shelf that is tended by robot needs an aisle on both sides, or channels no further
than about 150 mm in from its edge. That is a requirement on the growing space, to be
settled when the arm has been measured.

**The arm cannot work close to itself either.** With the hand level it folds no nearer than
240 mm from its own axis. This is why the arm stands 120 mm from the robot's centre line and
not at its edge: nearer the shelf, the first row would be too close.

## How it is built

- **Column.** A 1250 mm upright of 20 × 40 mm V-slot profile in a printed foot on the tool
  interface, with two metal angle brackets. Its 40 mm side faces the shelf, which is the
  direction the arm's weight bends it.
- **Carriage.** Two printed plates with four V-wheels between them, gripping the upright.
- **Lift drive.** The Lifter's: a stepper on a worm gearbox beside the foot of the column, a
  toothed belt up to an idler at the top, both ends clamped to the carriage.
- **Boom and arm plate.** A 220 mm length of 20 mm profile on the carriage carries a printed
  plate 120 mm to the left of the column. The arm stands on it.
- **Pot rack.** Three spokes of 20 mm profile go out from the arm plate, each ending in a
  printed seat for one pot. The rack rides with the arm, so a pot's seat is always in the
  same place as the arm sees it, whatever the column's height.
- **Rear stop.** A small wheel under the rear rail, 5 mm clear of the floor. See below.

### Pots wear a collar

A net pot gives a gripper nothing to hold. Every pot therefore sits in a printed collar: a
ring under the pot's rim with an upright tab 45 mm from the pot's centre. The gripper comes
in level and closes on the tab's two faces.

This is a requirement on the whole site, not only on the robot: every pot has a collar, and
in a channel every tab points towards the aisle.

### How a pot is moved

A pot leaves its hole straight up and enters one straight down, 70 mm clear before it moves
sideways.

- **At the shelf, the column lifts.** The arm is near the end of its reach there, so it
  holds still and the column raises it.
- **At the rack, the arm lifts.** Rack and arm ride on the same carriage, so the column
  cannot move one against the other.

## Will it tip over?

The same estimate as for the [Lifter](../lifter/README.md#will-it-tip-over), with the masses
in [`geometry.py`](../../../robotics/tender/src/simpo_tender/geometry.py).

| Arm plate at | Rear stop | Nearest edge of footprint | Tips at | Dead stop |
|---|---|---|---|---|
| 0.50 m | fitted | 0.19 m, to the side | 31° | 1.0 m/s |
| 1.36 m | fitted | 0.19 m, to the side | 25° | 0.9 m/s |
| 0.50 m | none | 0.11 m, backwards | 19° | 0.6 m/s |
| 1.36 m | none | 0.11 m, backwards | 15° | 0.5 m/s |

**Without the rear stop the Tender is easy to tip backwards.** The Carrier's drive wheels
are close behind its centre of mass, which does not matter for a low load but does for a
column. The stop is a small wheel that normally hangs clear of the floor and catches the
robot if it starts to go over. This applies to anything tall mounted on a Carrier.

As for the Lifter, the estimate ignores slopes, bending and uneven floors, and the masses
are guesses until the robot is weighed.

## Bill of materials

In addition to the [Carrier's](../carrier/README.md#bill-of-materials).

### Column and lift

| Part | Qty | Notes |
|---|---|---|
| V-slot profile 20 × 40 mm, 1250 mm | 1 | Column |
| Profile 20 × 20 mm, 220 mm | 1 | Boom |
| Profile 20 × 20 mm, about 250 mm | 3 | Rack spokes |
| Metal angle brackets | 4 | Column to its foot, boom to the carriage. Do not print these |
| V-wheel with bearings, for V-slot profile | 4 | |
| Eccentric spacer for V-wheels | 2 | |
| Stepper motor NEMA 23, 10:1 worm gearbox, stepper driver | 1 each | As on the [Lifter](../lifter/README.md#lift). A smaller motor would do |
| Toothed pulley, idler pulley, 15 mm open belt | 1, 1, 3 m | As on the Lifter |
| Limit switch with roller lever | 2 | Bottom and top |
| ESP32 development board | 1 | Lift controller, as on the Lifter |
| Small fixed or swivel wheel, 30 to 40 mm | 1 | Rear stop |
| T-nuts and M5 bolts | About 40 | |

### Arm

| Part | Qty | Notes |
|---|---|---|
| SO-101 follower arm, 12 V servo version | 1 | Printed parts, six serial bus servos and their controller board, by its own guide |
| DC-DC converter, 36 V to 12 V, at least 5 A | 1 | For the servos |
| Camera for the wrist | 1 | |

### Printed parts

![The Tender's six printed parts laid out as they are printed](images/printed-parts.png)

Written as code in [`printed_parts.py`](printed_parts.py), with STL and STEP files in
[`printed/`](printed/). The arm's own parts come from its project, not from here.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `column-foot` | 1 | Stands the column on the tool interface | Tool interface v0; upright 20 × 40 mm |
| `carriage-plate` | 2 | Side of the column's carriage | Wheel axles 60 mm apart |
| `arm-plate` | 1 | Carries the arm and the rack spokes; slotted | Arm base screws 22 to 46 mm from its axis |
| `pot-seat` | 3 | Cup at the end of a spoke that carries one pot by its collar | 5 cm net pot |
| `pot-collar` | 1 per pot | The handle a pot wears | 5 cm net pot |
| `rear-stop-plate` | 1 | Mounts the anti-tip wheel under the rear rail | Wheel holes 30 × 24 mm |

From the Lifter's set, also print one `belt-clamp`, `belt-clamp-cap`, `idler-bracket` and
`motor-plate`, and two `switch-mount`.

**Printing.** PETG, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 15 % infill, no supports.
The Tender's own parts, with three seats and one collar, are about 290 cm³ of filament,
roughly 370 g, and about 28 hours with PrusaSlicer's default profile; the Lifter's parts add
65 cm³ and 7 hours. The largest part is the column foot, 180 mm square.

**The column foot and the carriage plates carry the arm.** Print them solid, and check the
foot's socket for cracks. Every file was sliced with PrusaSlicer and is a single closed
solid; the only overhangs are the tops of the two bolt holes through the foot's socket.

## Wiring

The [Carrier's](../carrier/README.md#wiring), with the Lifter's lift branch and one more:

- **The stepper driver and the 12 V converter for the arm both take their power after the
  contactor.** An emergency stop removes power from the lift and from the arm's servos.
- **An arm without power goes limp.** A held pot may be dropped and the arm will fall onto
  whatever is under it. That is accepted for a 150 g load; it would not be for a heavier one.
- **The arm's servo board connects to the Raspberry Pi by USB.**

## Software

In [`robotics/tender/`](../../../robotics/tender/) as plain Python. The column is driven by
the Lifter's `lift` module, with the Tender's dimensions.

| Module | What it does |
|---|---|
| `arm` | The arm's geometry: where the fingertips are for given joint angles, and the reverse |
| `geometry` | The Tender's dimensions and masses, the rack's seats, and the prototype shelf |
| `tending` | Whether a seat can be reached, and the sequence of moves that takes a pot from one seat to another |
| `sim` | Servos that take time to move, and pots that must be lifted out of their holes |

```sh
uv run simpo-tender-sim            # take a seedling from the shelf to the rack and plant it again
uv run simpo-tender-sim --reach    # what the arm can reach, and the tipping estimates
uv run pytest robotics/tender      # 17 tests
```

**What the software does not do yet.** It does not talk to the arm's servos: the plan is to
use the arm project's own driver for that. It does not find pots with the camera, and it
does not check the arm's path against the shelf, the column or its own rack. It does not
drive the base from one plant to the next.

## First steps on the bench

1. **Build the arm** by its own guide and measure it: link lengths, joint limits, how far it
   reaches and what it lifts there. Put the numbers into `arm.py` and run `--reach` again.
   Everything below may change with them.
2. **Print one collar** and find out whether the gripper holds a pot by its tab, by remote
   control, before anything else is built.
3. **The column on the bench**, with the carriage and the lift drive, as for the Lifter.
4. **Arm on the column**, clamped to a table beside the prototype shelf: one pot from a
   channel to a rack seat and back.
5. **On the Carrier,** with the rear stop fitted first.

## Not designed yet

- The gripper's fingers for the collar's tab. The arm's standard jaws may do.
- Finding a pot and its tab with the wrist camera.
- Checking the arm's path for collisions, with itself above all.
- What catches the carriage if the belt breaks.
- Cables from the base to the moving carriage.
- Harvesting. A head of lettuce is beyond this arm; see the [arm comparison](../arm/README.md).
