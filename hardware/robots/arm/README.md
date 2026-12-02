# Arm: which one to build first

The Tender needs an arm. The plan in [the robot concept](../../../docs/robots.md) is to build
an existing open-source printed arm and learn its limits before designing our own. This page
compares the candidates and picks one.

> **Status: a desk survey, made on 2 December 2026.** Nothing has been built or measured.
> Figures come from each project's own pages unless marked otherwise, and the ones that could
> not be confirmed there are listed at the end. Check the licence and the bill of materials
> on the project's page before buying anything.

## What the arm has to do

| | First learning build | The Tender, later |
|---|---|---|
| Task | Take a 5 cm net pot out of a channel, hold a camera | Plant seedlings, harvest heads of lettuce |
| Reach | Whatever the arm has | About 0.75 m in the concept sketch |
| Payload at reach | A seedling in its pot, about 100 g | 0.3 to 0.5 kg |
| Printer | A 220 × 220 mm bed | The same |
| Power | From the base's 36 V battery through a converter | The same |
| Licence | Open, without a non-commercial clause, so that our changes can be shared | The same |

## The choice

**Build the SO-101 follower arm with the 12 V servos first.**

- It is the cheapest candidate, at about 125 € for the parts of one arm.
- Its print files are prepared for a 220 × 220 mm bed.
- Hardware and software are under Apache-2.0, and STEP files are published, so it can be
  changed and the changes shared.
- It has by far the largest community and the most complete build and calibration guide.
- Others already run it from a Raspberry Pi 5 on a small mobile base (the LeKiwi project).

**What it will not do.** It is a small arm for learning. Its makers publish neither reach nor
payload; the only measurement found, from a competing kit maker, is 441 mm of reach and
150 g. That is enough to lift a seedling and carry a camera, and not enough to harvest. Its
ROS 2 support is maintained by volunteers, not by the project.

**Runner-up: PAROL6**, if the first arm should already be able to carry a harvest. It is the
only candidate with a documented 0.5 kg over its whole workspace, 0.1 mm repeatability and a
maintained ROS 2 and MoveIt package. It is a much harder build, runs on 24 V, weighs 5.5 kg,
its control board comes from a single shop, and its licences require changes to be shared
under the same terms.

## Candidates

| Arm | Joints | Reach | Payload | Motors | Parts cost | Licence | Editable CAD | ROS 2 |
|---|---|---|---|---|---|---|---|---|
| **SO-101** | 5 and a gripper | Not published | Not published | 6 serial bus servos, 7.4 or 12 V | About 125 € | Apache-2.0 | Yes | Volunteers |
| SO-ARM 102 | 5 and a gripper | 483 mm | 300 g | Serial bus servos | About 340 $ for a pair | CERN-OHL-P and Apache-2.0 | Yes | Model only |
| Koch v1.1 | 5 and a gripper | Not published | Not published | 6 Dynamixel servos, 12 V | About 370 € | Apache-2.0 | Yes | Not found |
| OpenManipulator-X | 4 and a gripper | 380 mm | 500 g | 5 Dynamixel servos, 12 V | Not found | Software Apache-2.0 | Partly | Yes |
| **PAROL6** | 6 | 408 mm | 500 g, 1 kg near the base | 6 stepper motors with gearboxes and belts, 24 V | Not found | CERN-OHL-S and GPL-3.0 | STL only | Yes |
| Thor | 6 | Not found | 750 g with its gripper | 7 stepper motors, printed gears and belts | Under 350 € | CC BY-SA 4.0 | Yes | Yes |
| AR4 | 6 | 600 mm | 1 kg | Stepper motors | Not found | **Non-commercial** | STL only | Yes |
| Arctos | 6 | 600 mm | 2 kg | Stepper motors, closed loop | Kits from 231 $ | **CAD is sold, non-commercial** | Paid | Partly |
| Faze4 | 6 | Not found | Not found | Stepper motors, printed cycloidal gearboxes | 1000 to 1500 $ | CERN-OHL-S | **Full CAD is sold** | Model only |
| BCN3D Moveo | | | | | | MIT | Yes | No. Last changed in 2016 |
| Niryo One | 6 | 440 mm | 300 g | | | **Non-commercial** | STL only | No. Discontinued |

Ruled out by licence: **AR4, Arctos and Niryo One** forbid commercial use or sell their
design files, which does not fit a project that publishes everything. Ruled out by age:
**Moveo**, unchanged since 2016. The concept document named Moveo, Thor and the AR4 as
starting points; of those only Thor remains.

## What this means for the Tender

**No open arm has the reach the concept sketch assumes.** The longest are 600 mm, and both
have licence problems. Two ways forward, to be decided after the first arm has been used:

1. **A short arm on a lift.** Put a 0.4 to 0.5 m arm on a vertical axis instead of giving it
   a long reach. The [Lifter's](../lifter/README.md) mast and carriage are exactly such an
   axis, and a short arm carries more and bends less. This is the option to try first, and
   the [Tender's design](../tender/README.md) follows it.
2. **Our own longer arm.** Take the drive of PAROL6, stepper motors with planetary gearboxes
   and belts, and the freely editable design files of Thor, and redesign shoulder and elbow
   for the longer links. Doubling the reach roughly doubles the load on the shoulder before
   the heavier links are counted, so this is a real design project.

## Steps

1. **Print and build one SO-101 follower** by its own guide, on a bench, powered from a 12 V
   supply of at least 5 A.
2. **Measure it:** how far it reaches, what it lifts at full reach before a servo overheats
   or the arm sags, and how closely it returns to the same point.
3. **Have it take a net pot out of a channel** of the prototype shelf, by remote control
   first.
4. **Mount it on the Carrier:** an adapter from the arm's base to the tool interface plate,
   and a 36 V to 12 V converter. Neither is designed yet, because the arm's mounting holes
   must be measured first.
5. **Decide** between the two ways forward above.

## Not confirmed on the projects' own pages

- **SO-101 reach and payload.** Not published by the project. The 441 mm and 150 g are a
  competitor's measurement. Reports of backlash of about one degree and of an underpowered
  12 V supply come from the titles of open issues, which were not read in full.
- **AR4.** Reach, payload and repeatability come from a simulation software vendor's
  catalogue. The maker's own site could not be read.
- **Arctos.** The price and terms of its design files come from a magazine article.
- **Niryo One.** Figures and its discontinued status come from distributors.
- **Thor.** Supply voltage, reach and the bed size needed were not found.
- **PAROL6.** Total cost, bed size needed, and the licences of its Python and ROS 2 packages
  were not found.
- **Printer bed.** Confirmed only for the SO-101. Every other arm must be checked.

## Sources

- SO-101: <https://github.com/TheRobotStudio/SO-ARM100>, build guide <https://huggingface.co/docs/lerobot/so101>
- LeKiwi: <https://github.com/SIGRobotics-UIUC/LeKiwi>
- SO-ARM 102: <https://github.com/roboninecom/SO-ARM-102>
- Koch v1.1: <https://github.com/jess-moss/koch-v1-1>
- OpenManipulator-X: <https://emanual.robotis.com/docs/en/platform/openmanipulator_x/specification/>
- PAROL6: <https://github.com/Source-Robotics/PAROL6-Desktop-robot-arm>
- Thor: <https://github.com/AngelLM/Thor>
- AR4: <https://github.com/Annin-Robotics/ar4-hmi>
- Arctos: <https://arctosrobotics.com/>
- Faze4: <https://github.com/PCrnjak/Faze4-Robotic-arm>
- BCN3D Moveo: <https://github.com/BCN3D/BCN3D-Moveo>
- Niryo One: <https://github.com/NiryoRobotics/niryo_one>
