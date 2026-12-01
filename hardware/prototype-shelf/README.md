# Prototype shelf

The first physical grow unit: one wire shelf with two growing tiers over a nutrient reservoir,
run by an ESP32 with the firmware in [`firmware/`](../../firmware/README.md).

> **Status: a proposal.** Nothing here has been built or tested yet. Part choices, pins and
> calibration values are starting points to be corrected against the real hardware.

## How it works

```mermaid
flowchart TB
    R["Reservoir at the bottom<br/>pump, pH, EC, water temperature, level"]
    M["Riser with a feed line to every channel"]
    T2["Upper tier: 2 NFT channels, LED bars"]
    T1["Lower tier: 2 NFT channels, LED bars"]
    D["Common return pipe"]
    R -- pump --> M
    M --> T2
    M --> T1
    T2 -- gravity --> D
    T1 -- gravity --> D
    D -- gravity --> R
```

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

As a rough order of magnitude, expect a few hundred euros for everything, less with parts you
already own. This is an estimate, not a quote.

## Wiring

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

## Not designed yet

- Nutrient and pH dosing pumps.
- 3D models of the shelf, channel brackets and sensor mounts.
- A printed circuit board; the prototype is wired by hand.
- The connection to a real waste-heat loop.
