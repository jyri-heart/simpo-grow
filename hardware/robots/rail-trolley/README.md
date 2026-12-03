# Rail trolley

The robot for tall crops: a long, narrow chassis that drives along the heating pipes between
two crop rows and raises a camera on a mast. See [the robot concept](../../../docs/robots.md)
for how it fits into the family, the [Lifter](../lifter/README.md) for the mast it borrows,
and the [Carrier](../carrier/README.md) for the drive, power and electronics.

> **Status: a design proposal.** Nothing here has been built. Part choices are typical parts,
> not tested ones, masses are estimates, and sizes marked "measure" must be checked against
> what you actually buy. The software is tested in simulation only.

<p>
  <img src="../images/model-rail-trolley.png" alt="The rail trolley on a piece of pipe rail, with its mast and camera head" width="34%">
  <img src="images/model-rail-trolley-wheels.png" alt="The trolley's chassis from behind: drums on the pipes beside the tyres, rollers at the front" width="62%">
</p>

## At a glance

| | |
|---|---|
| Size | 1100 mm long, 600 mm wide over the drums, 2900 mm tall on the rail |
| Rail | Two 51 mm pipes 550 mm apart, centre to centre, as in the [site concept](../../../docs/site-concept.md) |
| Mast | Tool plate travels from 0.5 to 2.3 m above the floor; 113 mm more on the rail |
| Rated load | 2 kg on the tool plate. A planning figure |
| First tool | A scouting head: two cameras back to back, one facing each row |
| Speed | Up to 0.3 m/s on the rail, less with the mast up; 0.2 m/s on the floor, mast down |
| Estimated weight | 36 kg without a tool |
| Everything else | As the Carrier: hub motors, 36 V battery, Raspberry Pi, ESP32 safety controller |

![The trolley between two crop rows with the band its cameras cover, and its rear axle on the rail and on the floor](images/coverage.svg)

## What v0 does, and what it does not

**It photographs the crop. It does not pick anything.** The concept drawing showed this
robot with an arm, harvesting. The only arm chosen so far, the
[small arm on the Tender](../arm/README.md), reaches about 0.4 m and lifts a few hundred
grams: it cannot reach across to the plants from the middle of the path, and cannot hold a
truss of tomatoes. A harvesting arm is a separate, larger project.

A camera needs no reach, and regular pictures of every plant are useful on their own: for
counting fruit, spotting disease early, and building the pictures any later harvesting
software would need. So the first tool is a scouting head.

**It sees the crop from 1.0 to 2.7 m.** In the site concept the crop wire is at 4.5 m. A
2.5 m mast brings the upper camera to about 2.4 m, and its picture ends at about 2.7 m. The
ripening fruit and the lower leaves of a high-wire crop are in that band; the growing tips
are above it and are not seen. Reaching them needs a taller or telescoping mast on a rail
only 550 mm wide, which is the hard part and is not attempted here.

## How it is built

- **Chassis.** A frame of 30 mm profile like the Carrier's, 1100 × 360 mm, with the battery
  and electronics between its rails.
- **Two sets of wheels.** On each hub motor, outside the tyre, a printed **drum** 100 mm
  across with a flange. On concrete the tyres carry the trolley and the drums turn in the
  air. On the rail the drums sit on the pipes, the flanges run inside them, and the tyres
  hang 19 mm above the pipe supports. The same two motors drive in both places.
- **Front.** Two free printed **rollers** on ball bearings for the rail, and two 75 mm
  swivel casters for the floor.
- **Mast.** The Lifter's: two uprights of 20 × 40 mm V-slot profile, here 2500 mm long and
  240 mm apart, standing on the middle of the chassis with a brace to each corner. Same
  carriage, belt, stepper motor and worm gearbox, with the motor at the foot.
- **Tool plate.** The carriage carries the family's 180 mm tool interface on two shelf
  brackets instead of forks.
- **Scouting head.** A short post on the tool plate with a bar across its top; a camera and
  a strip light at each end.
- **End switches.** A limit switch with a long lever at each end of the chassis, which meets
  a stop plate at the end of the rail.
- **Guide roller.** A printed 50 mm roller on a vertical M8 bolt, held by a printed mount
  on the mast's top bar. On the rail it runs inside the **overhead guide rail**: a steel
  channel 60 mm wide, open downwards, hung 2.9 m above the floor over the middle of every
  path. See [the site concept](../../../docs/site-concept.md). The roller carries no weight;
  it stops the trolley tipping over.

![Section through the guide channel with the roller inside, and the flared mouth where the roller enters](images/guide.svg)

The drums are smaller than the tyres, so on the rail the trolley moves 0.61 times as far per
turn of the motor as on the floor. The software is told which it is standing on.

## Getting on and off the rail

The pipes are 113 mm higher than where the drums hang when the trolley is on the floor, so it
has to climb. The plan is a pair of ramps at the path end of each pipe, about 0.7 m long:
the front rollers run up them first, pushed by the tyres on the concrete; then the drums
reach the ramps, take over from the tyres and pull the rear up.

The ramps are **not designed**, and neither is how the trolley lines up with them. On the
ramp it tilts about 8° nose up, so the mast must be all the way down.

The overhead guide begins after the ramps, where the trolley stands level on the pipes. While
it climbs, the mast top is lower and swings about 0.4 m, so the roller cannot be in the
channel yet. It enters through a flared mouth 160 mm wide that begins 0.5 m past the top of
the ramp, where the trolley is level again. The mouth is sized in the drawing above but
**not designed** as a part, and until the roller is inside, the trolley is as easy to tip
as the table below says.

## Will it tip over?

The same estimate as for the [Lifter](../lifter/README.md), from
`uv run simpo-trolley-sim --stability`:

| Standing on | Tool plate | Centre of mass | Nearest edge of the footprint | Tips at | Speed it survives a dead stop from | Speed allowed |
|---|---|---|---|---|---|---|
| Floor | 0.60 m | 0.44 m | 0.17 m | 21° | 0.79 m/s | 0.20 m/s |
| Floor | 2.30 m | 0.64 m | 0.17 m | 15° | 0.66 m/s | 0.16 m/s |
| Rail | 0.71 m | 0.55 m | 0.28 m | 26° | 1.13 m/s | 0.28 m/s |
| Rail | 2.41 m | 0.76 m | 0.28 m | 20° | 0.97 m/s | 0.24 m/s |

- **Sideways is the weak direction,** because the rail is narrow. With the mast up, the
  trolley tips if it leans 20°. On the pipes alone, nothing but its own weight holds it: the
  flanges stop it sliding off, not lifting off.
- **So the plan adds an overhead guide rail.** With the roller in the channel, the mast top
  has 5 mm of play and the trolley can lean 0.1° at most, so it cannot tip sideways while it
  is on the rail. The estimate for the roller, for a trolley balancing on one pipe:

  | What pushes it | Force on the guide roller |
  |---|---|
  | Its own lean only | under 1 N |
  | A plant catches the tool plate: 100 N at 2.4 m | 81 N |
  | A person leans on the mast: 200 N at 1.5 m | 98 N |

  The post, the channel and its hangers are meant to take 300 N sideways. None of them is
  designed in detail or tested, and the guide does nothing on the floor or on the ramp.
- **On the floor it is worse,** because the casters stand closer together than the pipes.
  The rule is: **mast down on the floor, always.** The software does not drive on the
  floor yet; when it does, it must refuse to raise the mast there.
- The estimate ignores a plant catching the mast, a person leaning on it, uneven pipes, and
  the sway of a 2.5 m mast. Treat the angles as the best case.

## Bill of materials

In addition to the [Carrier's](../carrier/README.md#bill-of-materials) drive, power and
electronics, and instead of its frame.

### Structure

| Part | Qty | Notes |
|---|---|---|
| Aluminium profile 30 × 30 mm, 1100 mm | 4 | Chassis rails |
| Aluminium profile 30 × 30 mm, 300 mm | 6 | Chassis cross members |
| Aluminium profile 30 × 30 mm, 110 mm | 4 | Corner posts |
| Aluminium profile 30 × 30 mm, 500 mm | 1 | Front cross beam for the rollers |
| V-slot profile 20 × 40 mm, 2500 mm | 2 | Mast uprights. Often sold in 2 or 3 m lengths: check |
| V-slot profile 20 × 40 mm, 220 mm | 2 | Foot bar and top bar |
| Profile 20 × 20 mm, about 1300 mm | 4 | Braces. Cut to fit, with pivot joints at both ends |
| Profile 20 × 20 mm, 274 mm | 2 | Carriage crossbars, ends tapped M5 |
| Profile 20 × 20 mm, 150 mm | 1 | Camera post |
| Metal shelf bracket, about 150 mm | 2 | Carry the tool plate on the carriage |
| Aluminium plate 180 × 180 × 5 mm | 1 | Tool plate, drilled as the tool interface |
| Metal angle brackets and pivot joints | About 16 | Mast foot, braces. Do not print these |
| Swivel caster, 75 mm wheel | 2 | As on the Carrier, with its caster plates |
| Bearing 608 | 6 | Front rollers, and two in the guide roller |
| Bolt M8 × 70 mm with a locking nut and washers | 1 | Guide roller axle |
| Bolt M5 × 16 mm with T-nuts | 4 | Guide mount to the mast's top bar |
| Bolt M8 × 120 mm with nuts and washers | 2 | Roller axles |
| Screws M4 × 40 mm | 12 | Drums to the hub motors. Measure the motor first |
| T-nuts and bolts, M5 and M6 | About 80 | |

### Lift

As the [Lifter's lift](../lifter/README.md#lift), with 6 m of belt instead of 4 m.

### Scouting head and rail

| Part | Qty | Notes |
|---|---|---|
| Camera for the Raspberry Pi, or a USB camera | 2 | Not chosen. The plan assumes a 60° × 45° view |
| LED strip light, 12 V, about 100 mm | 2 | With the pictures taken at night, light is the same every time |
| Limit switch with a long roller lever | 2 | Ends of the rail |
| Position markers along the rail | One every 3 m | Type not chosen: printed tags for the camera, or magnets and a sensor |

### Printed parts

![The trolley's seven printed parts laid out as they are printed](images/printed-parts.png)

Written as code in [`printed_parts.py`](printed_parts.py), with STL and STEP files in
[`printed/`](printed/). The sizes each part fits are listed under "Fits" at the top of the
script: measure your own parts, change the numbers and rebuild. From the Lifter, also print
two `carriage-plate`, the `belt-clamp` and its cap, the `idler-bracket`, the `motor-plate`
and two `switch-mount`.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `rail-drum` | 2 | Drives on the pipe; bolts to the outer face of a hub motor | Six screws on an 80 mm circle. **A guess: measure the motor** |
| `front-roller` | 2 | Carries the front of the trolley on the pipe | Two 608 bearings, M8 axle |
| `roller-bracket` | 2 | Hangs a roller under the front cross beam | M6 into 30 mm profile |
| `head-plate` | 1 | Fits the camera post to the tool interface | 20 mm post |
| `camera-bar` | 1 | Carries the two cameras and their lights | Camera holes 21 × 12.5 mm |
| `guide-roller` | 1 | Runs inside the overhead guide channel | Two 608 bearings, M8 axle, channel 60 mm wide |
| `guide-mount` | 1 | Holds the guide roller's axle on the mast's top bar | Four M5 into the two slots of a 20 × 40 profile |

**Printing.** 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 15 % infill, no supports. One set
is about 650 cm³ of filament, roughly 820 g in PETG, and about 57 hours with PrusaSlicer's
default profile. The largest part is the camera bar, 210 mm long, which fits a 220 mm bed.

Every file was sliced with PrusaSlicer and is a single closed solid. The only overhangs are
short bridges over the bolt pockets of the roller bracket and the tops of small holes that
lie on their side. That shows the parts can be printed, not that they fit or hold.

**The drums and rollers are the doubtful parts:**

- **Heat.** The rail is a heating pipe. In a working glasshouse it can be hotter than PETG
  can take under load, which starts to soften at about 70 °C. Printed drums are for trials
  on a cold rail. For a heated one they need another material, or to be turned from
  aluminium or nylon to the same drawing.
- **Grip.** Hard plastic on a painted steel pipe may slip, more so when the pipe is wet. A
  rubber or polyurethane sleeve on the drum is the likely fix. The software does not rely on
  grip for position: it corrects its wheel count at markers.
- **Fixing to the motor.** Whether a hub motor's cover screws can carry a drum at all is
  unknown until one is opened.

## Wiring

The [Carrier's](../carrier/README.md#wiring), with the [Lifter's](../lifter/README.md#wiring)
lift branch, and:

- **The two end switches go to the safety controller,** which stops the drive itself. The
  Raspberry Pi is told, but is not needed for the stop.
- **Cameras and lights** are fed from the Raspberry Pi and the 12 V converter through a
  cable that follows the carriage 1.8 m up the mast. How that cable is carried is not
  designed.

## Software

The trolley's logic is in [`robotics/trolley/`](../../../robotics/trolley/) as plain Python.
The mast is the Lifter's package, used unchanged.

| Module | What it does |
|---|---|
| `geometry` | Dimensions and estimated masses, for the floor and for the rail |
| `rail` | Driving along the rail: position from the wheel count, corrected at markers; speed and acceleration limits; end switches |
| `scout` | The scanning plan: which camera heights cover the crop, how fast to drive at each, where to take pictures |
| `sim` | A simulated rail with wheel slip, markers and end stops |

```sh
uv run simpo-trolley-sim               # scan a 12 m path at four heights
uv run simpo-trolley-sim --stability   # the table above
uv run pytest robotics/trolley         # 14 tests
```

In simulation, with 3 % wheel slip, the trolley covers both rows of a 12 m path in four
passes and under 4 minutes, taking 124 pictures per camera. The estimate for a 100 m path is
26 minutes. A position that jumps more than 0.3 m at a marker, or an end switch that closes
where the count says there is rail left, stops the trolley with a fault.

Not written: anything that takes or stores a real picture, anything that looks at one, the
firmware, driving on the floor between paths, and getting onto the rail.

## First steps on the bench

1. **Open a hub motor** and see whether a drum can be fixed to it. If not, the drum needs a
   different mount, or the trolley needs separate rail wheels.
2. **Two metres of pipe on blocks, indoors.** Chassis only, no mast: does it stay on, does
   it grip, how much does the wheel count drift over ten runs?
3. **End switches** at walking pace, then at full speed. Measure how far it coasts.
4. **The mast alone,** as for the Lifter: free running, steps per metre, both limit switches,
   holding with the power off.
5. **Weigh everything** and put the real masses into `geometry.py`.
6. **Tilt test on the pipe,** mast up, tethered from above. Compare with the table.
7. **Only then run it on the rail with the mast up,** slowly, with nobody beside it.

## Not designed yet

- A harvesting arm, and a mast that reaches the top of the crop.
- The ramps onto the rail, and how the trolley finds them.
- The overhead guide rail as steel parts: the channel, its hangers and the mouth that leads
  the roller in. Only the roller and its mount are drawn. Until it exists and is tested, nobody walks beside the trolley while
  the mast is up.
- What catches the carriage if the belt breaks.
- The position markers and the sensor that reads them.
- The stop plates at the rail ends.
- Drums and rollers for a hot pipe.
- Camera choice, lighting, and where the pictures go.
- Protection from water, humidity and plant sap. A glasshouse is wet.
- How it moves from one path to the next: on its own, or carried by a person.
