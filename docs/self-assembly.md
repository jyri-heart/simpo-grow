# Can the robots build the system?

**Status: an idea with a first estimate. Nothing is designed in detail, built or tested, and
every time below is our own assumption.**

Short answer: not the building, but most of what is inside the racks, and later the
glasshouse's pipe rails. People and ordinary
contractors still do the ground, the hall, the mains, the rack frame and the crane itself.
After that the crane can fit out its own rack, if the rack's contents are designed as parts
a crane can carry and set down.

The estimate is in [`robotics/crane/src/simpo_crane/build.py`](../robotics/crane/src/simpo_crane/build.py):

```
uv run simpo-crane-sim --build
```

## The level cassette

<p align="center">
  <img src="../hardware/site-concept/images/level-cassette.svg" alt="Cross-section of one side of a rack. The crane's forks carry a flat frame with lamp bars and a gutter under it into the rack and lower it onto hooks on the two uprights, where a coupling at the back meets a water and power riser. Below it a finished level carries a tray of lettuce." width="100%">
</p>

Everything that repeats in a rack position becomes one part, the size of a tray:

| Part of the cassette | What it does | Weight |
|---|---|---|
| Two long beams, steel tube 60 × 40 × 2 mm | Run along the aisle from upright to upright; the tray stands on them | 14.5 kg |
| Three cross members, steel tube 30 × 30 × 2 mm | Hold the beams apart and carry the lamps | 6 kg |
| Four plate hooks | Drop into tapered pockets on the uprights | 1.6 kg (guess) |
| Lamp bars and driver | Sit inside the frame's depth and light the tray below | 7 kg (guess) |
| Gutter, feed pipe, valve | Water to the tray and back | 4 kg (guess) |
| Water coupling and power plug | Mate with the riser as the cassette is lowered | 1.5 kg (guess) |
| **Together** | | **about 35 kg** |

A planted tray with water is assumed to weigh about 90 kg, so the crane that carries trays
carries a cassette with room to spare. It lifts the cassette under its two long beams, and
nothing hangs below them, so the crane needs no new tool.

### The frame, sized

`uv run simpo-crane-sim --cassette` checks each long beam as a simply supported beam, 2.5 m
from hook to hook, carrying half the tray and half the cassette
([`cassette.py`](../robotics/crane/src/simpo_crane/cassette.py)).

| Long beams | Cassette | Sag in the middle | Span / sag | Stress when a tray is set down | Verdict |
|---|---|---|---|---|---|
| Steel 40 × 40 × 2 | 32 kg | 8.2 mm | 304 | 80 MPa | too weak |
| Steel 50 × 30 × 2 | 32 kg | 5.9 mm | 420 | 72 MPa | too soft |
| **Steel 60 × 40 × 2** | **35 kg** | **3.2 mm** | **780** | **47 MPa** | **chosen** |
| Steel 80 × 40 × 2 | 38 kg | 1.6 mm | 1,536 | 31 MPa | stiffer than needed |
| Aluminium 60 × 40 × 3 | 28 kg | 6.4 mm | 391 | 31 MPa | too soft |
| Aluminium 80 × 40 × 3 | 29 kg | 3.2 mm | 787 | 20 MPa | works, 6 kg lighter, dearer |

We asked for a sag of no more than 1/500 of the span, because the tray carries flowing water,
and for stress three times below yield with a bump factor of 1.5. The chosen steel tube is a
stock size, sags 3.2 mm and is five times below yield. With a 150 kg tray it still passes
(4.7 mm, 3.4 times). The ends tilt by 4 mm per metre, which the hooks must allow.

This is a first sizing with textbook formulas. Welds, hooks, buckling, vibration when the
crane sets a tray down, and corrosion in a wet hall are not checked.

### The model, and what it showed

<p align="center">
  <img src="../hardware/level-cassette/images/model-underside.png" alt="The cassette seen from below: two long grey beams joined by three thin cross members, eight amber lamp bars running across between them, a blue gutter along the back beam and dark hooks at the four corners." width="49%">
  <img src="../hardware/level-cassette/images/model-in-rack.png" alt="The cassette hanging between four rack uprights with a white tray standing on it on three feet, and the crane's two forks passing between the feet under the tray." width="49%">
</p>

The 3D model is in [`hardware/level-cassette`](../hardware/level-cassette). Drawing it in
three dimensions settled two things the sketch above glosses over:

- **The forks must pass over the front beam** to reach under a tray. So the tray stands on
  feet about 50 mm high, and the forks go between them.
- **Lamps and gutter fit inside the frame's 60 mm depth**, with the lamp bars running across
  the rack and leaving two lanes free for the forks. Nothing hangs below the beams.

That gives every level 60 mm of frame, 50 mm of feet and 70 mm of tray: 180 mm. At the
concept's 0.5 m between levels, **320 mm is left for the crop, not the 350 mm assumed so
far.** Either the levels move to 0.53 m apart (a hall 0.4 m taller for twelve levels) or the
crop gets 3 cm less. Lettuce would not notice; it is worth knowing before anything is cut.

Because the lamps hang under the cassette above, the top tray needs one more cassette over
it: a module of 288 trays takes 312 cassettes.

The uprights arrive with tapered pockets at every level and with the water and power risers
already fitted. The crane brings a cassette in a few centimetres above the pockets and
lowers it; the hooks centre it, and the coupling and plug close on the way down. The
cassette then tests itself: lamp on, valve open, flow seen.

## One module, by the numbers

Base module of the [site concept](site-concept.md): two racks, twelve levels, twelve
positions a side.

| | |
|---|---|
| Crane time per cassette | 98 s on average: the trip, 20 s to take it, 45 s to set it down |
| Crane time for 312 cassettes and 288 empty trays | about 13 hours |
| Bringing the cassettes to the station, six at a time on one carrier | about 4 hours |
| Elapsed, with the crane working 20 hours a day | under one day |
| Work left to people | about 395 hours |
| The same fit-out all by hand | about 750 hours |
| Taken over by the crane | about 350 hours, 47 % |

If setting down takes twice as long and one cassette in five needs a second try, the crane
needs 19 hours instead of 13. **The crane's time hardly matters. What matters is the hand
work it removes**, and that depends on an assumption nobody has checked: one hour of work
for two people on a lift to mount, level and connect one level by hand.

What the 395 hours are:

| Hand work | Hours |
|---|---|
| 26 upright frames: stand, plumb, anchor, brace (6 h each) | 156 |
| Crane on its rail, wired and tested | 120 |
| Floor rail and top guide rail, 34 m at 1.5 h a metre | 51 |
| Station and first test of everything | 40 |
| Joining 26 risers to the mains | 26 |
| Going up to a cassette the crane could not seat (1 in 100) | 2 |

## What this is really worth

1. **Repair, more than building.** A crane that can set a cassette down can lift a broken
   one out and put in a spare, with the trays around it still growing. In the
   [cost estimate](costs.md) upkeep and people are among the largest yearly costs; this is
   where a robot-serviceable rack pays every year, not once.
2. **Growing in steps.** A hall can start with the frame and a few levels, and the crane can
   add levels as residents join, at night, without a work crew.
3. **Factory work instead of site work.** A cassette is assembled and tested on a bench.
   Work at height in the hall almost disappears, which is also the safer way.
4. **Honest limit: about half.** Even with every assumption in our favour, the frame, the
   rails and the crane stay hand work. "The robots build the system" is not true and should
   not be claimed.

## What has to be solved first

- **A water coupling that mates blind and stays tight** after years and many matings, with
  nutrient solution in it. Dry-break couplings exist for industry; whether one is cheap
  enough at 300 a module is not known.
- **Knowing it is seated.** The crane must see or feel that all four hooks are home before
  it lets go: a switch on each hook, or a camera on the forks.
- **A lock that a robot can release.** The cassette must not lift off when a tray is taken
  out, and must come off again for repair.
- **Tolerance.** Uprights anchored by hand will be some millimetres out. The pockets'
  tapers and the coupling's float have to swallow that, or the frame has to be set with a
  jig.
- **Electrical rules.** Mains-voltage plugs that mate by machine near water need a
  certified design. Low-voltage distribution to the lamps is an alternative with its own
  cost.
- **Joints and dynamics.** The beams are sized, but the welds, the hooks and the bump when
  the crane sets a 90 kg tray down are not.

## Could a robot lay the rails?

There are two kinds of rail on the site, and the answer differs.

**The crane's rails in the rack halls: no, not worth it.** One module has 34 m of floor rail
and 34 m of top guide. They must be straight and level to about a millimetre along the whole
aisle, set on shims and grouted. That is a day or two of careful work with a laser for two
people, about 50 hours in our estimate, and only a few modules are ever built. A machine for
it would cost more to develop than the work it saves. What does help is a **layout robot**
that marks or drills the anchor holes for rails and uprights from the plan; such robots are
among the most mature construction robots on the market [1][2].

**The pipe rails in the glasshouse: yes, this is the place for one.** The quantities are of
another order. A 3,000 m² glasshouse with a path every 1.6 m has about 1.7 km of path and
3.4 km of pipe, in some 560 six-metre lengths on about 1,350 supports. The work is the same
step repeated hundreds of times, on a flat floor, in a straight line: exactly what a machine
is good at. We found no machine on the market that installs glasshouse pipe rails; there are
machines that lift and re-align them between crops [5].

A rail-laying trolley would work like a railway track-layer in small:

1. It stands on the two pipes already laid, so it is guided and level by construction.
2. It carries a magazine of pipe lengths and supports, refilled by a carrier at the path.
3. It sets the next support on the floor ahead, lays a pipe length into it on each side and
   joins it to the last with a press fitting.
4. It rolls forward six metres onto the new length and repeats.

It shares its base with the [rail trolley](robots.md) we already design: same wheels, same
gauge, same overhead guide for stability. What is new is the magazine, a two-axis handler
and a press tool.

Rough size of the prize, all assumptions: by hand at 0.1 hours per metre of pipe, about
340 hours; by trolley at four minutes per six-metre step, about 19 machine hours. People
still do the first metres of each row, the headers at the row ends, and above all **the
pressure test and sign-off of the heating loop, which is a qualified installer's job** and
should remain one. Press fittings instead of welds are what make the idea possible at all;
whether they are accepted at the loop's temperature and pressure has to be asked.

The overhead guide rail could be hung the same way by the same trolley from its mast, once
the pipes are down.

## Which other building work could robots do in the end?

Sorted by how real it is today. The first two groups can be bought or hired now; they are
other companies' machines, not ours to develop.

| Stage | Robots today | For us |
|---|---|---|
| Survey and setting out | Drones for survey; layout robots that print the plan on the floor are the most mature category [1][2] | Hire. Accurate anchor holes are what make robot-fitted racks possible |
| Drilling anchors | Ceiling and floor drilling robots are in early commercial use on large sites [1] | Hire for the rack halls: thousands of identical holes |
| Earthworks | Machine-guided and some autonomous excavators and compactors on large contractors' sites; evidence is thin [1] | The contractor's choice, not ours |
| Piling and ground screws | A pile-driving robot is used on solar farms [3] | Interesting for a glasshouse on screw piles instead of poured footings |
| Reinforcement and concrete | Rebar-tying robots on bridge decks and slabs [1]; the floor slab itself is still poured and finished by crews with machines | Contractor |
| Walls | More than a hundred bricklaying robots were reported at work in Europe in 2026 [1]; drywall finishing robots [1] | Little use: our halls are steel and sandwich panels |
| Repeating outdoor assembly | Solar farms use robots that carry and place panels, two to three times faster by the makers' own figures; people still fasten and connect [3][4] | The closest model for us: a glasshouse is also the same bay repeated hundreds of times |
| Glasshouse frame and glazing | Nothing found. Crews work from roof carts | A long-term idea: glass panes placed from a cart on the gutters. Not for the first site |
| **Rack fit-out** | Ours: the crane and the level cassette | **First** |
| **Glasshouse pipe rails and overhead guide** | Ours: the rail-laying trolley above | **Second** |
| **Crop wires, sensors, lamps in the glasshouse** | Ours: the rail trolley with a clip tool | Third |
| **Kitchen line** | Factory-built skids set in place by a carrier; connections by people | Design the line as skids |
| Electrical mains, heating plant, pressure and gas systems, fire systems | None, and the law asks for qualified people | Stays hand work |
| Inspection and commissioning | Robots can measure and record; a person signs | Our robots log every part they place, which makes the hand-over file |

Three things follow:

1. **Design for robots first, build robots second.** Solar farms got robots because every
   table is the same. The largest step is to make the site out of a few repeated parts
   (cassette, upright frame, pipe length, glasshouse bay, kitchen skid) with joints that
   close without tools.
2. **Do not develop what can be hired.** Layout, drilling and earthmoving robots exist and
   improve every year without us.
3. **The honest ceiling is still the structure and the regulated trades.** A realistic long
   aim is robots doing most of what is inside the halls and the glasshouse, with people
   building the shell and signing for safety.

## Next steps

1. Weigh a real planted tray. The levels stay 0.5 m apart for now (decided 5 December
   2026); a growing trial with both 0.5 and 0.53 m settles whether 320 mm is enough.
2. Build one rack position of two levels at prototype scale and set a cassette down with a
   hand-driven fork, to find the tolerance the hooks really forgive.
3. Test two or three couplings for leaks over a few thousand matings.
4. Ask a racking installer what one level by hand really takes: that single figure decides
   whether the saving is 350 hours or 100.
5. Ask a glasshouse heating installer whether press-fitted pipe rails are accepted, and what
   laying them by hand takes per metre.

## Sources

Read on 3 December 2026 as search summaries only; adoption figures come largely from makers
and market reports and are directional.

1. abovea.tech, "Construction Robotics in 2026"; BD+C, "50 companies delivering robotics in construction"; The Robot Report on bricklaying robots; Construction Dive on robotics adoption.
2. Procore, "Construction robotics".
3. Bloomberg, 4 Dec 2024, "Robots are fueling the next wave of solar farm development".
4. ENR, a contractor's custom robots for installing solar panels; control.com, "Autonomous robots install solar panels 3 times faster".
5. Hortidaily, tube rail lift for crop change.
