# Prototype shelf

The first physical grow unit: one wire shelf with two growing tiers over a nutrient reservoir,
run by an ESP32 with the firmware in [`firmware/`](../../firmware/README.md).

> **Status: a proposal.** Nothing here has been built or tested yet. Part choices, pins and
> calibration values are starting points to be corrected against the real hardware.

## How it works

![Front and side views of the prototype shelf with numbered parts](images/overview.svg)

- **Growing method: NFT** (nutrient film technique). Plants sit in net pots in gently sloped
  channels and a thin film of nutrient solution runs past their roots. It suits leafy greens
  and herbs, uses little water and is light enough for a shelf.
- **Water goes up by pump and comes down by gravity.** One pump lifts solution from the
  reservoir to the top of a riser. Each channel has its own feed line and drains into a common
  return pipe back to the reservoir.
- **Channels are fed in parallel, not one into the next.** A cascade from tier to tier needs
  less tubing, but the lower tiers get water the upper ones have already depleted, a root
  disease travels down through every tier, and one blocked channel floods the rest.
- **If the pump stops, the water simply drains home.** The reservoir must be big enough to
  hold all the water in the system, so a power cut cannot cause a flood.
- **pH and EC are measured in the reservoir**, together with water temperature, which the EC
  reading needs for compensation. Every plant gets the same solution, so one measuring point
  is enough. The prototype only measures; automatic dosing of nutrients and pH adjuster is a
  later step.

## 3D model

<p>
  <img src="images/model-front-right.png" alt="3D model of the shelf seen from the front right" width="48%">
  <img src="images/model-back-left.png" alt="3D model of the shelf seen from the back left" width="48%">
</p>

The model is written as code in [`model.py`](model.py) with CadQuery and uses the same
dimensions as the drawings. It shows where things go and how much room they take; parts are
simplified shapes, not manufacturer geometry, and nothing is meant for printing or machining
yet.

| File | Use |
|---|---|
| [`models/prototype-shelf.stl`](models/prototype-shelf.stl) | For slicers and simple 3D viewers. One mesh, no colours |
| [`models/prototype-shelf.glb`](models/prototype-shelf.glb) | Coloured, for web and 3D viewers such as Blender |
| [`models/prototype-shelf.step`](models/prototype-shelf.step) | For CAD programs such as FreeCAD or Fusion. Parts stay separate and named |

The printed saddles and LED bar hangers are shown in orange.

The model files are stored with [Git LFS](https://git-lfs.com). Install it before cloning, or
run `git lfs pull` afterwards, to get the real files instead of small pointer files.

To look around the coloured model in a browser:

```sh
python3 -m http.server --directory hardware
```

Then open <http://localhost:8000/viewer.html>. The viewer loads three.js from a CDN, so it
needs an internet connection.

To rebuild the model after changing `dimensions.py` or `model.py`:

```sh
uv run --group cad python hardware/prototype-shelf/model.py
```

## Printed parts

![The ten printed parts laid out as they are printed](images/printed-parts.png)

Ten kinds of part are 3D printed. They are written as code in
[`printed_parts.py`](printed_parts.py), and ready-to-slice files are in [`printed/`](printed/)
as STL and STEP.

> **Measure your own parts before printing.** The sizes these parts fit (post, hose, pipe,
> probes, level sensor, deck wire and LED bars) are typical values, not measurements of any
> particular product. They are listed under "Fits" at the top of `printed_parts.py`. Check
> each with callipers, change the number and rebuild. No part here has been printed or
> test-fitted yet.

| Part | Print | What it does | Fits |
|---|---|---|---|
| `channel-saddle-high` | 4 | Cradles the feed end of a channel on the deck | Channel 100 mm wide |
| `channel-saddle-low` | 4 | Cradles the drain end, 17.5 mm lower, which sets the slope | Channel 100 mm wide |
| `probe-holder` | 1 | Holds the pH, EC and temperature probes upright in the lid | Probes 12, 12 and 6 mm |
| `level-sensor-mount` | 1 | Holds the level sensor looking down through the lid | Sensor body 25 mm |
| `post-clip-hose` | 4 | Clips the riser hose to a shelf post | Post 25.4 mm, hose 16 mm |
| `post-clip-pipe` | 3 | Clips the return pipe to a shelf post | Post 25.4 mm, pipe 32 mm |
| `post-clip-tab` | 1 | Carries the air sensor on a shelf post | Post 25.4 mm |
| `led-bar-hanger` | 8 | Snaps over a deck wire and carries an LED bar underneath | Wire 6 mm, bar 25 × 12 mm |
| `electronics-tray` | 1 | Mounting plate with a grid of M3 holes for the circuit boards | Any board |
| `standoff` | 12 | Lifts a circuit board 6 mm off the tray | M3 screws |

<img src="images/printed-saddle-in-place.png" alt="A printed saddle under a channel on the wire deck" width="60%">

The saddles replace hand-cut shims. Each has a full-width base, so it stands on a wire deck
whichever way the wires run, and its seat is tilted to the channel's slope. A cable tie
through the window holds it to a deck wire.

<img src="images/printed-hanger-in-place.png" alt="Printed hangers carrying LED bars under a wire deck, seen from below" width="60%">

Two hangers carry each LED bar. Slide them onto the bar from its ends, then press the hooks
over a deck wire that runs the same way as the bar. If your deck's wires run crosswise, tie
the hooks to them with cable ties instead.

The electronics tray is a plain plate with M3 holes every 15 mm, so it does not depend on
which boards you use. Fix each board with M3 screws and standoffs, or with cable ties through
the holes. It is printed feet up and turned over for use; the feet leave room underneath for
nuts and cables. Most ESP32 development boards have no mounting holes, so the simplest way to
mount one is a screw-terminal breakout board, which has them.

**Printing.**

- **Material:** PETG. The parts sit in a warm, humid place under lamps, where PLA slowly
  sags. PETG also tolerates splashes of nutrient solution.
- **Settings:** 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 15 % infill. No supports and no
  brim are needed: every file is already turned the way it should lie on the bed.
- **Amount:** about 390 cm³ of filament for the full set, roughly 500 g of PETG, and around
  40 hours of printing. These come from slicing with PrusaSlicer's default printer profile
  and will differ on your printer. The largest part is the tray, 200 × 140 mm on the bed.
- **Also needed:** ten M4 screws with nuts for the lid parts and the tray's feet, M3 screws
  with nuts for the boards, and cable ties.

The files were checked by slicing each one with PrusaSlicer: all are single closed solids and
have no overhangs steeper than 45 degrees. That shows they can be printed, not that they fit.

To rebuild after changing a size:

```sh
uv run --group cad python hardware/prototype-shelf/printed_parts.py
```

## Space and modularity

![Floor plan of two rows of modules sharing an aisle](images/space.svg)

The shelf is one **module**: it has its own reservoir, pump and controller and needs nothing
from its neighbours. A site grows by adding modules, and a leak, a pump failure or a plant
disease stays inside the module where it started.

| | |
|---|---|
| Floor space | 110 × 50 cm (0.55 m²). The shelf is 90 × 45 cm; the rest is the channel overhang and pipes |
| Height | About 185 cm built; allow 200 cm to reach the electronics on top |
| With aisle | About 1.0 m² per module when two rows share an 80 cm aisle |
| Capacity | 24 plants: 2 tiers × 2 channels × 6 sites |
| Weight | Roughly 80 kg with a full reservoir. An estimate, not weighed |
| Needs | One RCD-protected power outlet, Wi-Fi, a level floor that tolerates water |

The shelf has room for a third tier at the same 50 cm spacing if the electronics move to the
side, which would raise capacity to 36 plants on the same floor area. The prototype stays at
two tiers to keep the first build simple.

## Build guide

![Six build steps, each adding parts to the shelf](images/steps.svg)

Start on the bench before building anything: connect the ESP32 and the sensors you have, put
the probes in a glass of water, and check that readings reach the dashboard. That proves the
electronics and the software before water and plants are involved.

1. **Assemble the shelf.** Set the four decks at 10, 70, 120 and 170 cm from the floor. Level
   the shelf; the channel slope depends on it.
2. **Place the reservoir** on the bottom deck. Put the pump inside. Drill the lid for the
   riser hose, the return pipe, the three probes and the level sensor, and fit the float
   switch through the side wall about 6 cm above the bottom.
3. **Mount the channels**, two per tier. Stand each on two printed saddles: a high one 10 cm
   from the left end of the shelf and a low one 80 cm from it, which gives the slope. Tie the
   saddles to the deck. Drill six 5 cm holes for the net pots in each channel, 16 cm apart.
4. **Run the feed.** Take the riser hose from the pump up the left side of the shelf. At each
   tier, branch a feed line with a small valve into the high end of each channel.
5. **Run the return.** Fit a drain outlet to the low end of each channel and connect them to
   the return pipe on the right, sloping all the way down into the reservoir lid.
   **Then test with plain water:** fill the reservoir, run the pump for an hour, adjust the
   valves until every channel has a thin, even film, and look for leaks. Switch the pump off
   and check that everything drains back without overflowing the reservoir.
6. **Add lights and control.** Hang two LED bars under the deck above each tier, mount the
   fans and the air sensor, and put the electronics enclosure and power supply on the top
   deck. Wire it as shown below, install the firmware, calibrate the probes, then mix the
   nutrient solution and plant.

## Communication

**Wi-Fi and MQTT**, the same messages the simulator already speaks. The ESP32 has Wi-Fi built
in, MicroPython supports MQTT directly, and the controller, API and dashboard work unchanged.

Zigbee is a good fit for battery sensors, because it is low power and meshes. A grow unit is
mains powered and needs a controller anyway, so that advantage does not apply, and Zigbee
would add a coordinator and a gateway. Off-the-shelf Zigbee devices can still join later: a
gateway such as Zigbee2MQTT publishes them to the same MQTT broker.

For a full-size site next to a data centre, wired links are the better default: Ethernet for
controllers and an industrial bus such as RS-485 for sensors within a rack. A hall full of
metal racks, water and LED drivers is a hard place for radio.

## Bill of materials

### Controller and electronics

| Part | Qty | Notes |
|---|---|---|
| ESP32 development board (ESP32-DevKitC, WROOM-32E) | 1 | Runs MicroPython |
| Screw-terminal breakout board for the ESP32 | 1 | Optional. Gives the board mounting holes and screw terminals |
| 4-channel MOSFET switch module, logic-level, 3.3 V input | 1 | Lights, pump, fans, heat output |
| 24 V DC power supply, about 150 W, enclosed | 1 | Powers everything; the only mains device |
| DC-DC converter 24 V to 12 V, 3 A | 1 | Pump and fans |
| DC-DC converter 24 V to 5 V, 3 A | 1 | ESP32 and sensors |
| ADS1115 16-bit ADC breakout (I2C) | 1 | The ESP32's own ADC is too inaccurate for pH and EC |
| Splash-proof enclosure, terminal blocks, fuse holder with fuses, wire | | Mount above the highest water level |

### Sensors

| Part | Qty | Notes |
|---|---|---|
| SHT31 temperature and humidity sensor (I2C) | 1 | Air, at plant height, shaded from the LEDs |
| DS18B20 waterproof temperature probe + 4.7 kΩ resistor | 1 | Reservoir water |
| A02YYUW waterproof ultrasonic distance sensor (UART) | 1 | Reservoir level, mounted in the lid |
| Horizontal float switch | 1 | Low-water cut-off for the pump, independent of the level sensor |
| Analog pH sensor kit with probe (for example DFRobot Gravity pH V2) | 1 | Reservoir |
| Analog EC sensor kit with K=1 probe (for example DFRobot Gravity EC V2) | 1 | Reservoir |
| Analog signal isolator | 1 | Between one probe and the ADC; pH and EC probes in the same tank disturb each other otherwise |
| Calibration solutions: pH 4.0, pH 7.0, EC 1.413 mS/cm | | Needed before first use and regularly after |

Hobby-grade pH probes drift and wear out when left in the solution for months. For continuous
use, plan on industrial probes with isolated interface boards (for example Atlas Scientific
EZO); they cost several times more and are the first upgrade worth making.

### Actuators

| Part | Qty | Notes |
|---|---|---|
| 12 V brushless DC water pump, about 800 L/h, at least 2 m head | 1 | Sized for four channels at 1 to 2 L/min each |
| 24 V full-spectrum LED grow bars, 20 to 30 W, about 90 cm | 4 | Two per tier |
| 12 V fans, 120 mm | 2 | Air movement across the tiers |
| Heat output | | Unused on the prototype, or a small 24 V heater. Stands in for the data-centre heat valve |

### Structure and plumbing

| Part | Qty | Notes |
|---|---|---|
| Steel wire shelf, about 90 × 45 × 180 cm, 4 levels | 1 | Reservoir, two growing tiers, electronics on top |
| NFT channel, food-grade, about 100 × 50 mm, 1 m, with end caps | 4 | Six plant sites each, 24 in total |
| Opaque food-grade container with lid, 40 to 50 L | 1 | Reservoir; opaque to stop algae |
| Supply hose 13 mm, 4 mm feed lines with small valves | | One feed and valve per channel |
| Return pipe 32 to 40 mm with fittings and grommets | | Sloped back to the reservoir |
| Net pots 5 cm | 24 | |
| Rockwool cubes or clay pebbles | | Seedling support |
| Two-part hydroponic nutrient, pH-down solution | | |
| Drip tray under the shelf | 1 | |
| Printed parts, PETG, about 500 g | 1 set | See [Printed parts](#printed-parts) |
| M4 screws with nuts | 10 | For the lid parts and the electronics tray |
| M3 screws with nuts, cable ties | A handful | For mounting boards and tying parts down |

As a rough order of magnitude, expect a few hundred euros for everything, less with parts you
already own. This is an estimate, not a quote. The [pilot plan](../../docs/pilot.md) has a
fuller budget, with measuring tools and a reserve: about 850 to 1,650 euros.

## Wiring

![Block wiring diagram of sensors, ESP32, switch module and power](images/wiring.svg)

| ESP32 pin | Connects to |
|---|---|
| GPIO 25 | MOSFET channel 1: LED bars (24 V) |
| GPIO 26 | MOSFET channel 2: pump (12 V) |
| GPIO 32 | MOSFET channel 3: fans (12 V) |
| GPIO 33 | MOSFET channel 4: heat output |
| GPIO 27 | Float switch to ground. Closed while there is water |
| GPIO 21 (SDA), GPIO 22 (SCL) | I2C: SHT31 at 0x44, ADS1115 at 0x48 |
| GPIO 4 | DS18B20 data, with 4.7 kΩ pull-up to 3.3 V |
| GPIO 16 (RX) | A02YYUW TX; power the sensor from 3.3 V so its signal is 3.3 V |
| ADS1115 A0 | pH board output |
| ADS1115 A1 | EC board output, through the signal isolator |

Power the pH and EC boards from 3.3 V so their outputs stay within the ADC's range. All
grounds are common except on the isolated side of the signal isolator. Pins can be changed in
the firmware's `config.json`.

## Safety

- **Keep everything on the shelf at 24 V DC or below.** The only mains device is the enclosed
  power supply. Plug it into an outlet protected by a residual-current device (RCD) and keep
  it above and away from the water.
- **Fuse each supply rail** close to the power supply.
- **Route cables with a drip loop** so water running along a cable falls off before it reaches
  a connector.
- **The pump has two independent protections against running dry**: the float switch, which
  the firmware checks before every pump decision, and the level reading the controller sees.

## Drawings

The drawings are generated by [`draw.py`](draw.py) from the dimensions in
[`dimensions.py`](dimensions.py). After changing the design, regenerate them:

```sh
uv run python hardware/prototype-shelf/draw.py
```

## Not designed yet

- Nutrient and pH dosing pumps.
- Fan mounts, which depend on the fans chosen.
- A printed circuit board; the prototype is wired by hand.
- The connection to a real waste-heat loop.
