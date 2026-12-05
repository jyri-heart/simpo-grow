# Carrier drive base

The first robot to build: a two-wheel drive base that carries a tray on its deck and is the
foundation for the Tender and the Lifter. See [the robot concept](../../../docs/robots.md)
for how it fits into the family.

> **Status: a design proposal.** Nothing here has been built. Part choices are typical parts,
> not tested ones, and sizes marked "measure" must be checked against what you actually buy.
> The software is tested in simulation only.

<p>
  <img src="../images/model-carrier.png" alt="The Carrier seen from the front right, carrying a tray" width="48%">
  <img src="images/model-carrier-underside.png" alt="The Carrier seen from below, showing the axle clamps and casters" width="48%">
</p>

## At a glance

| | |
|---|---|
| Size | 600 × 450 mm frame, about 560 mm wide over the wheels, deck 270 mm above the floor |
| Drive | Two hub motors with 165 mm wheels at the rear third, two swivel casters at the front |
| Frame | 30 × 30 mm aluminium profile, 100 mm clear of the floor |
| Battery | 36 V lithium pack with its own protection circuit |
| Brain | Raspberry Pi for navigation, ESP32 for safety |
| Speed limit | 0.8 m/s, set in software |
| Weight | About 17 kg empty (estimate) |
| Payload | Two full crates, 32 kg, with margin; four crates still pass the checks (estimate) |
| Running time | About 4.4 h or 13 km with two crates of fruit on a 158 Wh pack; under 3 h on a rough floor (estimate) |

The last three rows are calculated, not measured: `uv run simpo-carrier-sim --sizing`. They
assume 4 N·m hub motors and a smooth floor. The weak point is not power but balance: a load
set 10 cm too far back lifts the front casters at a gentle start, so the deck needs stops
that fix where a crate sits.

## How it is built

- **Frame.** A box of aluminium profile, 600 × 450 × 170 mm, with a floor plate inside and a
  deck plate on top. It is 100 mm clear of the floor so that the wheel axles can be clamped
  underneath it.
- **Drive wheels.** Each hub motor has a short axle on one side. A two-part clamp under the
  lower side rail grips that axle, 82 mm above the floor.
- **Casters.** Two 75 mm swivel casters hang from an extra cross rail near the front. A
  printed adapter plate between caster and rail sets the height so the base stands level.
- **Inside.** The battery sits in a cradle on the floor plate, between the wheels to keep the
  weight over them. The Raspberry Pi and the safety controller are at the front.
- **On top.** The lidar at the front of the deck, the emergency stop at the rear, and the tool
  interface in the middle.

## Bill of materials

### Structure

| Part | Qty | Notes |
|---|---|---|
| Aluminium profile 30 × 30 mm, 600 mm | 4 | Side rails, top and bottom |
| Aluminium profile 30 × 30 mm, 390 mm | 5 | Cross rails: two at each end, top and bottom, and one for the casters |
| Aluminium profile 30 × 30 mm, 110 mm | 4 | Corner uprights |
| Corner brackets for 30 mm profile | 16 | Buy these in metal if you can; a printed corner plate is provided as a fallback |
| T-nuts and M6 bolts for 30 mm profile | About 60 | |
| Plate 540 × 390 mm, 3 to 4 mm, aluminium or plywood | 1 | Floor |
| Plate 600 × 450 mm, 4 to 6 mm, aluminium or plywood | 1 | Deck |

### Drive

| Part | Qty | Notes |
|---|---|---|
| Hub motor with 165 mm (6.5 inch) wheel | 2 | The kind used in hoverboards. Measure the axle |
| Motor controller for two hub motors | 1 | A hoverboard's own mainboard with open firmware is the cheapest route; see Software |
| Swivel caster, 75 mm wheel, about 100 mm overall height | 2 | Measure the height and the hole spacing |

### Power

| Part | Qty | Notes |
|---|---|---|
| Lithium battery pack, 36 V, with protection circuit (BMS) | 1 | A hoverboard pack is the usual match for these motors. Measure it |
| Charger matched to the pack | 1 | |
| Main fuse and holder | 1 | As close to the battery as possible |
| Contactor or relay rated for the battery's DC voltage and the motors' current | 1 | Opens motor power; see Wiring |
| DC-DC converter, 36 V to 5 V, 5 A | 1 | For the Raspberry Pi and the ESP32 |

### Brain, senses and safety

| Part | Qty | Notes |
|---|---|---|
| Raspberry Pi 4 or 5 | 1 | Runs navigation |
| ESP32 development board | 1 | Safety controller |
| 2D lidar, USB | 1 | A small 360-degree unit |
| Camera | 1 | For docking on visual markers |
| Emergency stop button, latching, normally closed | 1 | On top, reachable from any side |
| Bumper switches | 2 to 4 | Front and rear |
| USB-to-serial adapter, 3.3 V | 1 | Between the Raspberry Pi and the motor controller |

### Printed parts

![The Carrier's eight printed parts laid out as they are printed](images/printed-parts.png)

Written as code in [`printed_parts.py`](printed_parts.py), with STL and STEP files in
[`printed/`](printed/). The sizes each part fits are listed under "Fits" at the top of the
script: measure your own parts, change the numbers and rebuild.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `axle-clamp-base` | 2 | Upper half of a wheel axle clamp, bolted under the side rail | Axle 16 mm, 12 mm across flats |
| `axle-clamp-cap` | 2 | Lower half, closing the clamp with the same two bolts | The same |
| `caster-plate` | 2 | Adapter between a caster and the caster rail; its thickness sets the height | Caster holes 45 × 35 mm |
| `battery-cradle` | 1 | Keeps the battery from sliding; slots for a strap | Pack 140 × 80 mm |
| `pi-mount` | 1 | Posts for a Raspberry Pi | Holes 58 × 49 mm |
| `lidar-mount` | 1 | Plate with four long slots for M3 screws | Most small lidars |
| `tool-plate` | 2 | The tool interface: one on the deck, one under each tool | See below |
| `corner-plate` | 16 | Flat L-plate joining two profiles. Only if you do not buy metal brackets | 30 mm profile |

**Printing.** PETG, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 15 % infill, no supports.
Without the corner plates the set is about 310 cm³ of filament, roughly 390 g, and about 31
hours with PrusaSlicer's default profile. The corner plates add another 170 cm³ and 19 hours,
which is why metal brackets are the better choice. The largest part is the tool plate, 180 mm
square.

**The axle clamps carry the robot.** Print them solid (100 % infill) rather than at 15 %,
check them for cracks after the first hours of driving, and replace them with metal clamps
if they show any. They are a way to get a first base rolling, not a proven part.

Every file was checked by slicing it with PrusaSlicer: all are single closed solids with no
overhangs steeper than 45 degrees. That shows they can be printed, not that they fit or hold.

### Tool interface v0

Every robot's deck and every tool carry the same plate, so any tool fits any robot.

| | |
|---|---|
| Plate | 180 × 180 mm, 6 mm thick |
| Bolts | Four M6 on a 150 mm square |
| Locating pins | Two 8 mm pins, placed off-centre so a tool can only go on one way |
| Opening | 40 mm in the centre, for one connector carrying power and data |

The connector itself is not chosen yet. The mechanical pattern is fixed first so that tools
and bases can be built independently.

## Wiring

![Block diagram of the Carrier's power, safety and data wiring](images/wiring.svg)

- **Motor power goes through a contactor.** The emergency stop button is wired in series with
  the contactor's coil, so pressing it removes motor power by itself, whatever the software
  is doing.
- **The safety controller can also open the contactor**: when a bumper is hit, or when it
  stops hearing from the Raspberry Pi.
- **The computers stay on** when the motors are cut, so the robot can report why it stopped.
- **The software stop comes on top of this**, not instead of it. The drive software also
  refuses to move after an emergency stop or bumper hit until it is reset.

A lithium battery of this size can start a fire if shorted or charged wrongly. Use a pack
with a protection circuit, fuse it at the battery, charge it only with its matched charger,
and do not charge it unattended. Have the power wiring checked by someone qualified before
trusting it.

## Software

The drive logic is in [`robotics/carrier/`](../../../robotics/carrier/) as plain Python with
no dependencies. It runs unchanged in the simulator, in tests and on the robot.

| Module | What it does |
|---|---|
| `kinematics` | Converts between body speed and wheel speeds, and tracks position from wheel rotation |
| `limits` | Caps speed and acceleration so the load is not jerked |
| `safety` | Decides whether the robot may move: emergency stop and bumper latch until reset; a silent command or fleet link pauses it |
| `base` | The control cycle that ties these together |
| `navigate` | Drives to a point on open floor. No obstacle avoidance |
| `sim` | Simulated motors and a room with walls |
| `hoverboard` | Serial messages for a hoverboard mainboard running open firmware. Unverified on hardware |

```sh
uv run simpo-carrier-sim           # drive a simulated Carrier around a room
uv run pytest robotics/carrier     # 21 tests
```

A thin ROS 2 node in [`robotics/ros2/simpo_carrier_ros/`](../../../robotics/ros2/simpo_carrier_ros/)
connects the same logic to `/cmd_vel` and `/odom`. It was written without access to a ROS 2
installation and has never been run.

**Motor controller.** The planned route is a hoverboard mainboard flashed with the open
"hoverboard-firmware-hack-FOC" firmware, commanded over a serial line. The message format in
`hoverboard.py` is written from that project's published protocol as remembered and must be
checked against the firmware you flash. The mainboard reports wheel speed but not position,
so position from the wheels alone drifts and will need the lidar to correct it.

## First steps on the bench

1. **Motors alone, wheels off the floor.** Put the base on blocks. Flash the motor controller,
   then check that each wheel turns the right way and at the commanded speed. Set the sign
   and scale constants in `hoverboard.py` from what you measure.
2. **The emergency stop.** With the wheels still off the floor, press it at speed and confirm
   the motors lose power. Do this before anything else.
3. **On the floor, slowly.** Lower the speed limit, drive forward one metre and compare with
   what the software thinks it drove.
4. **Bumpers,** then the lidar and mapping.

## Not designed yet

- The connector in the tool interface.
- A bumper mechanism and its printed parts.
- The charging dock and the contacts on the base.
- Covers and side panels.
- Estimates of payload, weight and running time.
