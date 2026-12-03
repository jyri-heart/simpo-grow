# Delivery rover

The robot that takes food from the site to a door: an insulated catering box on a small
outdoor chassis, with a lid that opens only for the person the food is for. See
[the robot concept](../../../docs/robots.md) for how it fits into the family, and the
[Carrier](../carrier/README.md) for the drive, power and electronics it shares.

> **Status: a design proposal.** Nothing here has been built. Part choices are typical parts,
> not tested ones, masses are estimates, and sizes marked "measure" must be checked against
> what you actually buy. The software is tested in simulation only. **It is not a design for
> a robot that drives on public paths without a person beside it:** see
> [What v0 is](#what-v0-is-and-what-it-is-not).

<p>
  <img src="../images/model-delivery-rover.png" alt="The delivery rover seen from the front right: an insulated box in a frame on two large front wheels and two casters" width="44%">
  <img src="images/model-delivery-rover-rear.png" alt="The rover seen from behind and below, showing the casters, the battery and a brake shoe behind a front wheel" width="52%">
</p>

## At a glance

| | |
|---|---|
| Size | 720 mm long, 640 mm wide, 570 mm tall; a flag rod with a lamp reaches 1.3 m |
| Box | A catering box of expanded polypropylene, about 600 × 400 × 320 mm outside, 40 mm walls. No heater or cooler |
| Rated load | 10 kg of food and packaging. A planning figure |
| Wheels | Two 10-inch hub motors with air-filled tyres in front, driven and braked; two 160 mm swivel casters behind |
| Speed | Up to 1.5 m/s (5.4 km/h), set in software |
| Estimated weight | 28 kg empty, 38 kg with the rated load |
| Everything else | As the Carrier: 36 V battery, motor controller, Raspberry Pi, ESP32 safety controller |

![Side and top views of the rover inside the largest size the Finnish rules allow](images/layout.svg)

## The rules that shaped it

Finland has a vehicle class for small delivery robots, the *light automated goods carrier*.
The transport agency's summary of it, read on 3 December 2026, gives these limits:

| Limit | Rule | This design |
|---|---|---|
| Size | At most 800 mm long, 650 mm wide, 800 mm high, not counting a flexible flag rod | 720 × 640 × 570 mm |
| Speed | At most 15 km/h | 5.4 km/h |
| Mass | 70 kg up to 6 km/h; 35 kg above that | 38 kg with load |
| Motor power | At most 1 kW continuous, all motors together | Two motors of about 350 W. Read the rating plates |
| Brakes | Must not act on the rear wheels only; the robot must stop **and stay still** after a hit, a fault, a stop signal or leaving its area | Front wheels, with spring-applied parking brakes |
| Lights | White in front, red behind, on whenever it drives | Yes |
| Reflectors | Front, sides and rear | Yes |
| Sound signal | Required | A horn. Not chosen |

The same summary says such a robot may use the pavement if it gives pedestrians clear
passage and takes special care, and that it is a vehicle, not a pedestrian.

**This table is not a legal check.** The acts and the regulation themselves have not been
read, it is not clear from the summary whether the mass limit is with or without load, and
nothing here covers insurance, responsibility for an accident, or what other countries
require. Ask the agency before a rover goes onto any public path.

Three choices follow directly from the rules:

- **Two motors, not four or six.** The concept drawing had six wheels. Four hub motors
  would be over the power limit, and two are enough at walking pace.
- **Walking pace.** Staying under 6 km/h doubles the mass allowed, and a 38 kg rover would
  be over the limit of the faster class.
- **Parking brakes.** A hub motor rolls freely without power, so the motors alone cannot
  make the rover "stay still" on a slope.

## What v0 is, and what it is not

**v0 is a rover that drives a known route on private ground with a person watching it:**
across the site's own yard, or along the paths of one housing company that has agreed to
it. It follows the route, stops for anything in its way, waits at a door and comes back.

It is **not** a robot that finds its own way through a town. That needs dependable
positioning outdoors, seeing and judging people, cars, dogs and kerbs, crossing roads, and
an operator who can take over from a distance. Companies with hundreds of engineers have
spent years on this. None of it is designed here, and the software does not pretend
otherwise: it has no outdoor navigation at all.

## How it is built

- **Frame.** A cage of 30 mm profile, 660 × 460 mm, around the lower two thirds of the box.
  Its underside is 190 mm above the ground.
- **Front wheels.** Each hub motor's axle is held by a Carrier axle clamp on a short post
  that drops from the frame. Air-filled tyres, because solid ones shake food and electronics
  on rough asphalt.
- **Rear casters.** Two swivel casters with 160 mm wheels. The rover steers by driving its
  front wheels at different speeds, as the Carrier does.
- **Parking brakes.** Behind each front wheel, a printed shoe with a rubber face is pushed
  onto the tyre by a spring and pulled off by a solenoid. No power means brakes on. The
  spring is chosen so the two brakes together hold back about a third of the rover's
  weight: enough to hold it on a slope, too little to pitch it over its front wheels.
- **Box.** A standard catering box, bought, not made: it is cheap, washable and already
  approved for carrying food. It stands on the deck and can be lifted out for washing.
- **Lid frame and lock.** A frame of 20 mm profile lies on the lid, hinged at the rear. A
  12 V solenoid lock at the front holds it down; its bolt is out without power, so a flat
  battery leaves the box locked. A weatherproof keypad beside it takes the recipient's code.
- **Battery and electronics** hang under the deck in a sealed box, 105 mm above the ground.
- **To be seen.** Lights and reflectors as in the table, and a bicycle flag on a
  glass-fibre rod with a lamp on top, because a 57 cm robot is below a driver's line of
  sight behind a parked car.
- **Bumpers** with switches at both ends, and an emergency stop button on top.

## Slopes, ice and stopping

From `uv run simpo-rover-sim --slopes`, with the rated load. The centre of mass is about
0.25 m up and 65 % of the weight is on the front wheels.

| Ground | Holds still facing uphill | Facing downhill | Stops from top speed in | Speed allowed down a 5° slope |
|---|---|---|---|---|
| Dry asphalt | 18° | 20° | 0.33 m | 1.5 m/s |
| Wet asphalt | 12° | 19° | 0.34 m | 1.5 m/s |
| Packed snow | 8° | 11° | 0.60 m | 1.5 m/s |
| Ice | 4° | 4° | 1.66 m | 0 |

- **It slides long before it tips.** The estimate puts tipping at 32° or more in every
  direction.
- **Facing uphill is the weak case,** because the slope takes weight off the only wheels
  that drive and brake. A pavement ramp is typically up to about 5°.
- **On ice it cannot be trusted on any slope.** By this estimate it cannot hold on a 5°
  ramp, and cannot stop on one at all. Studded tyres would help; until that is tried,
  **v0 does not go out on ice**, which in Finland is a large part of the year.
- The software lowers the speed where the rover could not stop within one metre.
- The grip figures are textbook values, not measurements, and the brake has not been built.

## How long the food stays hot

Finnish food-safety guidance keeps hot food above 60 °C and chilled food below 6 °C through
transport. The box has no heating, so the question is how long the food takes to drift
across the line. From `uv run simpo-rover-sim --heat`:

| Contents | Outside | Holds for |
|---|---|---|
| Hot, one meal of 0.5 kg, packed at 75 °C | −20 °C | 4 min |
| The same with 2 kg of hot water in a bottle | −20 °C | 22 min |
| Hot, a full box of 4 kg | −20 °C | 31 min |
| Hot, a full box of 4 kg | 15 °C | 51 min |
| Chilled, 0.5 kg at 3 °C | 25 °C | 3 min |
| The same with a 0.5 kg ice pack | 25 °C | 97 min |
| Chilled, 4 kg | 25 °C | 26 min |

**The model is rough, and the box has not been measured.** It treats the food as one lump
losing heat as fast as the walls can carry it. That is probably too hard on a single meal,
which the air around it shields, and too kind in leaving out every opening of the lid. Read
the table as a comparison, not as times to plan by.

What it does show:

- **A nearly empty box holds its temperature far worse than a full one.** One household's
  dinner on a winter evening is the hard case, not the easy one.
- **Hot water bottles and ice packs are not optional.** They are the cheapest way to make a
  small order behave like a full box.
- **Distance is limited by heat, not by the battery.** At 1.5 m/s the rover covers 900 m in
  ten minutes. A 360 Wh battery would carry it for hours.
- **The first thing to build is not the rover.** It is a box, a thermometer and a cold
  evening. If the box cannot keep one meal hot for fifteen minutes, the rover needs a heated
  box and a different power budget.

## Handing over

One order per trip in v0, so one lid and one code.

1. The rover stops at the door and the recipient gets a message with a four-digit code.
2. They type it on the keypad. The lock opens; they lift the lid, take the food and close
   it. Closing locks it, and the rover leaves.
3. After three wrong codes the lid stays locked at this stop.
4. If nobody comes within five minutes, the rover takes the food back. Food that comes back
   is not sent out again.
5. A lid that is opened without the code, or opens while the rover is moving, stops the
   rover until a person resets it.

How the message is sent, and how the order gets from the
[orders service](../../../docs/architecture.md) to the rover, is not written.

## Bill of materials

In addition to the [Carrier's](../carrier/README.md#bill-of-materials) battery, motor
controller, computer and safety controller, and instead of its frame, wheels and casters.

| Part | Qty | Notes |
|---|---|---|
| Hub motor with 10-inch air-filled tyre | 2 | About 350 W each. Read the rating plate; measure the axle |
| Swivel caster, 160 mm wheel, about 190 mm overall height | 2 | Air-filled or soft rubber. Measure the height |
| Aluminium profile 30 × 30 mm, 660 mm | 4 | Frame, long sides |
| Aluminium profile 30 × 30 mm, 400 mm | 5 | Frame ends and caster rail |
| Aluminium profile 30 × 30 mm, 200 mm | 4 | Corner posts |
| Aluminium profile 30 × 30 mm, about 90 mm | 2 | Posts that drop to the front axles |
| Profile 20 × 20 mm, 640 mm and 280 mm | 2 + 2 | Lid frame |
| Aluminium or plywood sheet, 600 × 400 mm | 1 | Deck |
| Insulated catering box, expanded polypropylene, about 600 × 400 × 320 mm | 1 | Measure it before cutting the frame |
| Pull solenoid, 12 V, about 10 N at 5 mm | 2 | Brakes. Must be rated to stay on all the time |
| Compression springs | 2 | Brakes. Force found by trial |
| Rubber strip, 3 mm | | Brake faces |
| Solenoid lock, 12 V, locked without power | 1 | Lid |
| Keypad, weatherproof | 1 | |
| Lid switch | 1 | Tells the software whether the lid is shut |
| Lights: white front, red rear, 12 V | 2 | |
| Reflectors: front, two sides, rear | 4 | |
| Horn, 12 V | 1 | |
| Bicycle flag on a glass-fibre rod, and a small lamp | 1 | |
| Bumper switches | 4 | Two at each end |
| Sealed box for battery and electronics, cable glands | 1 | |
| Tilt sensor (an accelerometer board) | 1 | |
| Mobile-network modem | 1 | Link to the person watching. Not chosen |
| Hot water bottles, ice packs | | See the heat table |
| Metal angle brackets, T-nuts and bolts | About 60 | |

### Printed parts

![The rover's six printed parts laid out as they are printed](images/printed-parts.png)

Written as code in [`printed_parts.py`](printed_parts.py), with STL and STEP files in
[`printed/`](printed/). The sizes each part fits are listed under "Fits" at the top of the
script: measure your own parts, change the numbers and rebuild. From the Carrier, also
print two `axle-clamp-base` and two `axle-clamp-cap`.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `brake-shoe` | 2 | Presses on a front tyre | 254 mm tyre |
| `brake-bracket` | 2 | Carries a shoe's pivot and its solenoid | Solenoid body 26 × 21 mm. **A guess** |
| `lid-hinge` | 2 | Hinge of the lid frame, on the rear rail | 20 mm profile, M6 pivot |
| `latch-housing` | 1 | Holds the solenoid lock on the front rail | Lock body 54 × 42 × 28 mm. **A guess** |
| `latch-strike` | 1 | Catches the lock's bolt under the lid frame | Bolt 10 × 12 mm |
| `flag-socket` | 1 | Holds the flag rod | 6 mm rod |

**Printing.** ASA or PETG, which take sun and frost; not PLA. 0.4 mm nozzle, 0.2 mm
layers, 3 perimeters, 15 % infill, no supports. One set is about 250 cm³ of filament,
roughly 310 g, and about 24 hours with PrusaSlicer's default profile.

Every file was sliced with PrusaSlicer and is a single closed solid, with only short
bridges as overhangs. That shows the parts can be printed, not that they fit or hold.

**The brake is the least certain part of the rover.** Whether a printed shoe on a tyre
holds in rain, slush and frost, whether a small solenoid can pull it off against a spring
strong enough, and how it behaves as the tyre loses air, are all unknown. The lock is the
second: a printed housing will not stop someone with a screwdriver. It keeps honest people
honest.

## Wiring

The [Carrier's](../carrier/README.md#wiring), with these changes:

- **The brake solenoids are fed through the safety controller's contactor.** Whatever cuts
  motor power also drops the brakes on.
- **The lock, keypad and lid switch** go to the Raspberry Pi; the lid switch also goes to
  the safety controller.
- **Lights are on whenever the rover is switched on,** not under software control.
- Everything outside the sealed box needs connectors and cable made for wet and cold.

## Software

In [`robotics/rover/`](../../../robotics/rover/) as plain Python. Driving along a route
comes from the Carrier's package and is not repeated here.

| Module | What it does |
|---|---|
| `rules` | The limits in the table above, and a check of a rover against them |
| `geometry` | Dimensions and estimated masses; tipping, holding and stopping on slopes |
| `thermal` | How long the box holds hot or chilled food |
| `handover` | The lid: codes, wrong tries, waiting, alarms |
| `supervisor` | When the rover must stop and stay stopped, and how fast it may go on a slope |
| `sim` | A simulated trip: a path with slopes, a door, food that cools on the way |

```sh
uv run simpo-rover-sim            # take 2 kg of hot food 600 m and come back
uv run simpo-rover-sim --rules    # the design against the limits
uv run simpo-rover-sim --slopes   # the slope table
uv run simpo-rover-sim --heat     # the heat table
uv run pytest robotics/rover      # 21 tests
```

After an emergency stop, a bump, a tilt of more than 15°, a lid alarm or leaving its
permitted area, the rover stays stopped with its brakes on until a person resets it. Losing
the link to the person watching only pauses it.

Not written: outdoor positioning, seeing obstacles, the link to the person watching,
messages to recipients, the connection to the orders service, and all firmware.

## First steps

1. **The box alone.** One meal, a thermometer, a cold evening, with and without a hot water
   bottle. The steps, the file to fill in and the tool that reads it are in
   [box-test](box-test/README.md). This decides whether the rest is worth building as drawn.
2. **One brake on one wheel on the bench.** Does it hold the wheel against a known pull,
   wet and dry? Does the solenoid release it every time?
3. **Chassis without the box,** indoors: drive, stop, brakes on at power-off.
4. **Weigh it** and put the real masses into `geometry.py`.
5. **A ramp.** Does it hold facing up and facing down, loaded? Compare with the table.
6. **Outdoors on private ground, on a lead or with a hand on the stop button,** dry weather
   first.

## Not designed yet

- Everything that makes a robot safe among people on a public path: positioning, seeing,
  crossing roads, remote takeover. See above.
- Kerbs. A 254 mm wheel may climb about 50 mm; nothing has been worked out or tried.
- Winter: studded tyres, snow deeper than the casters can push through, salt and slush on
  the electronics, a cold battery.
- A heated or cooled box, if the plain one is not enough.
- More than one order per trip, which needs compartments and a lid for each.
- Hygiene: how the box is washed and checked between trips, and who is responsible for the
  food once it leaves the kitchen. A food-safety plan has to cover the rover.
- Theft and vandalism of the rover itself.
- Charging contacts and a dock.
- What the rover says or shows to someone it meets, and how a blind person knows it is
  there.
- Insurance and legal responsibility.
