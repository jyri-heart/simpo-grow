# Can the robots build the system?

**Status: an idea with a first estimate. Nothing is designed in detail, built or tested, and
every time below is our own assumption.**

Short answer: not the building, but most of what is inside the racks. People and ordinary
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

| Part of the cassette | What it does | Assumed weight |
|---|---|---|
| Two side rails and cross members | The tray stands on them; four hooks carry the cassette | 14 kg |
| Lamp bars and driver | Hang underneath and light the tray below | 7 kg |
| Gutter, feed pipe, valve | Water to the tray and back | 4 kg |
| Water coupling and power plug | Mate with the riser as the cassette is lowered | 1.5 kg |
| **Together** | | **about 27 kg** |

A planted tray with water is assumed to weigh about 90 kg, so the crane that carries trays
carries a cassette with room to spare. The cassette has the same pockets underneath as a
tray, so the crane needs no new tool.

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
- **Weight and stiffness.** A 2.4 m frame of 14 kg that carries a 90 kg tray has not been
  calculated.

## The same idea elsewhere

- **Glasshouse:** the rail trolley could hang crop wires, sensors and lamps from its mast if
  they clip on. The pipe rails it runs on are laid by people.
- **Kitchen:** the tool-change in the [kitchen plan](kitchen.md), where an arm swaps filler
  heads for washing, is the same principle: parts made to be handled by the robot that is
  already there.

## Next steps

1. Design one cassette in CAD with real profiles and check its bending under a full tray.
2. Build one rack position of two levels at prototype scale and set a cassette down with a
   hand-driven fork, to find the tolerance the hooks really forgive.
3. Test two or three couplings for leaks over a few thousand matings.
4. Ask a racking installer what one level by hand really takes: that single figure decides
   whether the saving is 350 hours or 100.
