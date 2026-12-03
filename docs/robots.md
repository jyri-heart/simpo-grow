# Robots

A rough design for the robots of Simpo Grow: what kinds there are, how they are built from
shared modules, how they move without people, and how far they can go towards building a
site themselves.

> **Status: a rough concept.** No robot has been built. Sizes and part choices are planning
> assumptions, and the open-source designs named here are starting points to evaluate, not
> tested choices.

## Principles

- **One family, not one robot.** Different jobs need different machines, but they share as
  many parts as possible, so there is one drive base, one battery, one computer and one tool
  mount to design, build and repair.
- **Buildable by anyone.** Structure is 3D printed or cut from standard aluminium profile.
  Everything else is a common, cheap part that can be bought anywhere.
- **Moves and works without people nearby.** Robots navigate, dock, charge and change tools
  on their own. People set goals and step in for faults.
- **The site is designed for the robots.** Flat floors, standard trays, marked docking points
  and parts made to be handled by a gripper matter more than clever robots.

## The family

![Side views of the five robot types with a person for scale](../hardware/robots/images/family.svg)

![3D models of the five robots standing in a row beside a person](../hardware/robots/images/model-family.png)

The same family as 3D models. Colours mark the shared modules, as in the drawing: grey frame,
dark wheels and bumpers, green battery, blue computer and sensors, yellow tool interface,
and orange for printed structure.

| Robot | Job | Built from |
|---|---|---|
| **Carrier** | Moves trays, crates, tools and printed parts between stations | Drive base with a flat load deck |
| **Tender** | Plants and collects seedlings and inspects with a camera; harvesting and assembly need a stronger arm | Drive base, a lift column and a small printed arm on its carriage |
| **Lifter** | Puts trays into and takes them out of rack positions up to about 1.6 m | Drive base on two legs that reach under the load, a mast of aluminium profile and forks |
| **Rail trolley** | Photographs tall crops in the glasshouse, row by row; tending and harvesting them need an arm that does not exist yet | Its own long chassis that drives on the floor and on the pipe rails, the Lifter's mast, and a camera head |
| **Delivery rover** | Carries one order from the dispatch dock to a door, on a known route with a person watching | Its own outdoor chassis on two driven wheels and two casters, and a bought insulated box with a locking lid |

Carrier and Tender are one machine with two tools. The Lifter is the same base with legs and
a mast bolted to its frame: working out its [detailed design](../hardware/robots/lifter/README.md)
showed that a mast standing on the tool interface would tip over. The rail trolley and the rover
need their own chassis because of where they drive, but they reuse the battery, the computer
and the motor controller. The trolley also reuses the hub motors and the Lifter's mast; its
[detailed design](../hardware/robots/rail-trolley/README.md) replaced the scissor lift of the
first sketch, and left out the arm, because no arm chosen so far can reach or carry the crop.

At a full-size site the tall rack halls use an industrial stacker crane, as described in the
[site concept](site-concept.md). The Lifter is its small, self-built counterpart for the
prototype and for a first tray bay.

<p>
  <img src="../hardware/robots/images/model-carrier.png" alt="Carrier: a drive base carrying a tray" width="32%">
  <img src="../hardware/robots/images/model-tender.png" alt="Tender: a drive base with a column and an arm" width="25%">
  <img src="../hardware/robots/images/model-lifter.png" alt="Lifter: a drive base on two legs with a mast and forks holding a tray" width="21%">
</p>
<p>
  <img src="../hardware/robots/images/model-rail-trolley.png" alt="Rail trolley on pipe rails with its mast and camera head" width="34%">
  <img src="../hardware/robots/images/model-delivery-rover.png" alt="Delivery rover: an insulated box in a frame on two large wheels and two casters" width="34%">
</p>

Top row: Carrier, Tender and Lifter, all built on the same drive base. It is drawn without side
panels so the battery and electronics can be seen. Bottom row: the rail trolley on a piece
of pipe rail, and the delivery rover.

## Shared modules

| Module | What it is | Printed | Bought |
|---|---|---|---|
| **Drive** | Two driven wheels and two casters under a 60 × 45 cm frame | Motor mounts, corner brackets, covers | Hub motors with built-in wheels (the kind used in hoverboards), motor controller, aluminium profile |
| **Power** | A removable battery pack with contacts for a charging dock | Housing, dock guide | Lithium battery with its protection circuit, charger |
| **Brain and senses** | The computer, a 2D lidar, cameras, bumper switches and an emergency stop | Mounts, sensor shrouds | Raspberry Pi, lidar, cameras, a microcontroller for motors and safety |
| **Tool interface** | One mechanical mount and one plug for power and data, the same on every robot | The mount and the tool-side plate | Connector, locating pins |
| **Arm** | A small arm with a camera at the wrist and interchangeable grippers | Links, joint housings, gripper fingers | Motors or servos, bearings, belts |

**What "printable" covers.** Brackets, housings, arm links, wheel hubs and gripper fingers can
be printed. Motors, batteries, electronics, sensors, bearings and fasteners cannot, and
neither can long stiff members, which are cut from aluminium profile. The bought
parts are where most of the cost lies.

**Starting points.** Open-source printed arms were [compared](../hardware/robots/arm/README.md)
and the SO-101 chosen as the first one to build. None has the reach the Tender was first drawn
with, so the [Tender](../hardware/robots/tender/README.md) carries a short arm on a lift column. Hoverboard hub motors driven by
an open motor controller are a common base for home-built mobile robots.

## Moving without people

- **Indoors**, a robot builds a map with its lidar, finds its position on it, and plans paths
  around obstacles. This is standard with ROS 2 and its navigation stack.
- **For the last few centimetres**, at a rack, a charger or a work cell, it lines up on a
  printed visual marker with a camera, because map-based positioning is not exact enough to
  dock.
- **On rails**, the trolley only needs to know how far along the row it is. It counts wheel
  turns and corrects the count at markers along the rail.
- **Outdoors**, the rover uses satellite positioning, cameras and a map of permitted paths. This
  is the hardest of the four and the most regulated. None of it is designed: the rover's
  [detailed design](../hardware/robots/delivery-rover/README.md) covers the machine, the rules
  it must fit and how long it keeps food hot, not finding its way.
- **A fleet manager** hands out jobs, keeps robots from blocking each other and sends them to
  charge. It takes its work from the tray scheduler and the orders service.

**Safety is part of the design, not an add-on.** Every robot has an emergency stop, bumpers,
a speed limit, and a rule that it stops when it loses contact with the fleet manager or sees
something it cannot identify. A robot that shares space with people must be slow and light
enough not to hurt them. Robots strong enough to be dangerous work only where people are
kept out.

## Building a site: how far robots can go

The goal is a site that robots build as well as run. Honestly stated, that is reachable for
part of the work today and not for the rest.

| Stage | Who builds | Realistic? |
|---|---|---|
| **1. Robots run the site.** People build everything; robots grow, harvest and deliver | People | Yes. This is what the roadmap is aimed at |
| **2. Robots fit out the inside.** People provide the building, floor, power and water; robots assemble racks, hang lamps, lay pipe and place trays | People, then robots | Plausible, if every part is designed to be assembled by a gripper |
| **3. Robots make robots.** Robots tend a wall of 3D printers and carry the parts; assembly is done by the Tender where it can and by people where it cannot | Mostly robots | Partly. Printing can be automated now; wiring and small fasteners are still hard for robots |
| **4. Robots build the building.** Foundations, structure, glazing, mains electricity | Robots | Not with these robots, and not with any that can be home-built today |

Stage 4 is out of reach for small printed robots: earthworks, concrete, structural steel and
glazing need heavy machines, and electrical and water connections must be made and signed
off by qualified people. Planning for stage 2, with stage 3 growing over time, gets most of
the benefit: the building is a plain shell that a contractor puts up, and everything that
makes it a farm is installed by the robots.

**What stage 2 asks of the design.** Racks that click together without loose screws. Parts
with a standard place to be gripped. Pipes that push-fit. Lamps that hang on hooks and plug
in. A printed marker on every part and every position so a robot can check its own work. The
printed parts of the prototype shelf are a first, small step in this direction: saddles that
stand on the deck, hangers that snap onto a wire.

## 3D models

The models are written as code in [`hardware/robots/model.py`](../hardware/robots/model.py)
from the assumptions in `dimensions.py`. Each robot is in `hardware/robots/models/` as GLB and
STEP, and `family.glb` has all five in a row. They show the layout and proportions only:
shapes are simplified, joints do not move, and no part is ready to print.

To look around them in a browser:

```sh
python3 -m http.server --directory hardware
```

Then open, for example, <http://localhost:8000/viewer.html?model=robots/models/family.glb> or
<http://localhost:8000/viewer.html?model=robots/models/tender.glb>.

To rebuild them after changing the assumptions:

```sh
uv run --group cad python hardware/robots/model.py
```

## Steps from here

1. **Drive base.** One Carrier that maps a room, drives to a marked point and docks to a
   charger. Started: a [detailed design](../hardware/robots/carrier/README.md) with a parts
   list, printable parts and wiring, and drive software tested in simulation.
2. **Arm.** Build one open-source printed arm and learn its limits before designing our own.
   Chosen: the SO-101, after a [comparison](../hardware/robots/arm/README.md). Not built.
3. **Tender at the prototype shelf.** Mount the arm on the base and have it take a net pot out
   of a channel. Started: a [detailed design](../hardware/robots/tender/README.md) with a lift
   column, a pot rack, printable parts and pot-handling software tested in simulation. It
   reaches only the row of channels nearest the aisle.
4. **Lifter and a tray bay.** Move a tray between a rack position and the Carrier. Started: a
   [detailed design](../hardware/robots/lifter/README.md) with a parts list, printable parts,
   tipping estimates and lift software tested in simulation. The tray bay is not designed.
5. **Rail trolley on a test rail.** Run a chassis back and forth on two metres of pipe, then
   add the mast and photograph a row. Started: a
   [detailed design](../hardware/robots/rail-trolley/README.md) with a parts list, printable
   parts, tipping estimates and rail and scanning software tested in simulation. It sees the
   crop up to 2.7 m, not to the top, and does not harvest.
6. **Delivery rover, starting with its box.** Measure how long a catering box keeps one meal
   hot outdoors; then build the chassis and try it on private ground. Started: a
   [detailed design](../hardware/robots/delivery-rover/README.md) sized to the Finnish rules for
   light automated goods carriers, with printable parts, slope and heat estimates and handover
   software tested in simulation. It has no outdoor navigation and does not go out on ice.
7. **A printer cell.** Robots unload printers and deliver parts, the first piece of stage 3.

## Open questions

- Payload and reach each robot really needs, which sets motor and battery sizes.
- Whether a printed arm is accurate and durable enough for daily harvesting, or only for
  learning.
- How robots are cleaned so they do not carry disease between growing spaces.
- Rules for delivery robots on public paths, which differ by country and city.
- How faults are handled when no person is on site.
