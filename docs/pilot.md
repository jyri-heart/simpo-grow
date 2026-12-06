# Pilot: one shelf, lettuce, a handful of households

**Status: a plan.** Nothing is bought or built. Prices are our own estimates of typical
hobby prices, not checked against any shop, and the expected yield is what our model says,
which is the thing the pilot is there to test. The pilot does not depend on where the full
site will be.

## Why

Every large number in this repository rests on a few small ones that nobody here has
measured. The pilot measures them on the [prototype shelf](../hardware/prototype-shelf/README.md):
24 lettuce plants on two tiers, about 1 m² of floor.

| Question | Why it matters | Where the answer goes |
|---|---|---|
| How many grams of lettuce per unit of light, and how many kWh per kilogram? | The single number that moves the cost of the rack halls most ([crops.md](crops.md)) | `crops.py`: 12 g per mole and 9.1 kWh/kg today, from literature |
| Does lettuce grow evenly with 320 mm between channel and lamp, or does it need 350 mm? | Levels are kept 0.5 m apart for now; this settles it ([self-assembly.md](self-assembly.md)) | `dimensions.py`: `LEVEL_PITCH` |
| How many minutes of hand work per head? | People are a large and guessed line in [costs.md](costs.md) | `costs.py`: `people` |
| What does a planted channel weigh, with water? | The level cassette is sized for a tray we assumed weighs 90 kg | `cassette.py`: `TRAY_FULL_KG` |
| How long do the cheap pH and EC probes stay true? What breaks first? | Decides the first upgrades | Prototype shelf README |
| Do the firmware, controller, dashboard and ordering app work for weeks on end? | They have only run against a simulator | Issues and fixes |
| Will people order a lettuce in the app and come back for the next one? | A crop nobody orders is the most expensive one | [credits.md](credits.md), menu |

## What success looks like

- Three crop cycles harvested and weighed, with electricity metered for each.
- A measured figure, with its spread, for each of the first four questions above.
- The shelf ran unattended for at least seven days in a row without a fault that hurt the
  crop.
- At least five households ordered and collected lettuce through the app more than once.

A harvest below the model's is still a success: it is the number we came for.

## What the model expects

Worked from the shelf's parts list and `crops.py`. All of it is to be replaced by
measurement.

| | Expected | Basis |
|---|---|---|
| Lamps | 100 W, 16 h a day | Four bars of about 25 W |
| Light at the crop | about 260 µmol/m² a second, 15 mol/m² a day | **Guess:** bars of 2.5 µmol per joule, 85 % reaching 0.4 m² per tier |
| Time on the shelf | 28 days after two weeks as a seedling | Lettuce in `crops.py` |
| Harvest per cycle | about 4 kg, 170 g a head | 12 g per mole of light |
| Electricity per cycle | about 60 kWh: 45 for lamps, 15 for pump, fans and electronics | **Guess** for the 20 W of pump and fans |
| Electricity per kilogram | about 14 kWh, 11 of it lamps | The site model assumes 9.1 with better lamps |

## Design of the trial

**Two lamp heights at once.** The shelf's decks are 50 cm apart, which leaves about 350 mm
between channel and lamp. On one tier the lamps hang 30 mm lower, giving the 320 mm that the
[level cassette](../hardware/level-cassette/README.md) leaves. Everything else is the same:
same solution, same hours of light, same variety.

| Cycle | Lower tier | Upper tier | Planting | Purpose |
|---|---|---|---|---|
| 1 | 350 mm | 320 mm | All 24 at once | Learn to run it. Expect mistakes; the figures are a rehearsal |
| 2 | 320 mm | 350 mm | All 24 at once | Tiers swapped, so that a warmer or draughtier tier is not mistaken for lamp height |
| 3 | Better height | Better height | Six a week | Steady weekly harvest for the households; reliability over time |

Two tiers and two cycles are a small trial. It can show a large difference between 320 and
350 mm, not a small one. If the heads look the same and weigh within a tenth of each other,
320 mm is enough for lettuce.

**One variety**, a common butterhead or batavia sold for hydroponics, from one seed lot.
Herbs and other leaves wait until the lettuce figures exist.

**Light is not the variable.** Lowering a lamp raises the light under its middle. Measure
the light at six points per tier at channel height and note it; if the tiers differ by more
than a tenth, dim the nearer one by shortening its hours.

## What is measured, and with what

| Measurement | How often | Tool |
|---|---|---|
| Electricity, whole shelf and lamps alone | Logged every minute | Two metering smart plugs, or one plug and the lamp hours from the controller |
| Fresh weight of every head, without roots | At harvest | Kitchen scale to 1 g |
| Height and width of every head; tipburn or stretching, yes or no | At harvest, with a photo per tier | Ruler, phone |
| Light at channel height, six points per tier | At the start of each cycle | Lux meter, converted to µmol with the lamp maker's factor. Accurate to perhaps a fifth. A quantum sensor is better and costs several hundred euros |
| Air temperature and humidity, water temperature, level, pH, EC | Every minute | The shelf's own sensors, through the dashboard |
| pH and EC against a hand meter | Weekly | Pen meter, calibrated the same day |
| Water and nutrient added | Each top-up | Measuring jug, notebook |
| Weight of one planted channel, wet | Weeks 2 and 4 of a cycle | Luggage scale or bathroom scale |
| Minutes of work, by task | Every visit | Phone timer, notebook |
| Faults and what fixed them | As they happen | Notebook, issues in this repository |

Keep the raw readings as files in the repository, one folder per cycle, so that the figures
in the documents can be traced.

## Who gets the lettuce

Five to ten households near the shelf, who agree to try the ordering app. In cycle 3 the
shelf gives about six heads a week. Each household gets an account and the normal allowance;
a head is put on the menu with its stock entered by hand; they order, and collect from an
agreed place. No money changes hands. Afterwards, ask each of them five questions: was it
good, was ordering easy, would they want it weekly, what else would they want, what annoyed
them.

Collect as little data as possible: a first name and the orders. Say so, and delete it when
the pilot ends ([regulation.md](regulation.md)).

## Rules to check first

This is our reading of the survey in [regulation.md](regulation.md), not advice.

- Growing vegetables and handing them over whole is primary production. The Food Act asks
  for a notification unless the activity is not a trade, and exempts activity whose risks
  are minor. A shelf of lettuce shared with neighbours is at the small end of both, but
  **ask the municipal food control before the first hand-over** and write down the answer.
  It is also the first conversation we need to have with them anyway.
- Hand over whole heads, unwashed and uncut. Cutting and washing make it a kitchen.
- Use mains water. Then the irrigation water needs no testing.
- Tell every household what it is: grown in nutrient solution under lamps, by a prototype,
  to be washed before eating.
- Electricity: everything on the shelf is 24 V or below, and the one mains device is a
  bought, enclosed power supply on an outlet with a residual-current device.

## Where

Any heated indoor space will do: about 2 m² of floor that tolerates water, 15 to 25 °C, one
protected outlet, Wi-Fi, and someone who passes by most days. A spare room, a heated garage
or a corner of a community space. The broker, controller and dashboard run on a small
computer nearby.

## Time

| Weeks | What |
|---|---|
| 1 to 2 | Order parts. Print the ten printed parts, about 40 hours of printing |
| 3 | Bench test: ESP32, sensors and switches on a table, readings on the dashboard. Sow the first seeds |
| 4 | Build the shelf. Run plain water for a day; fix leaks. Calibrate the probes |
| 5 to 8 | Cycle 1 |
| 7 | Sow for cycle 2 |
| 9 to 12 | Cycle 2 |
| 11 onward | Sow six a week |
| 13 to 20 | Cycle 3, weekly harvests to the households |
| 21 | Write up; put the measured figures into the models |

About five months from the first order to the write-up. Building takes two or three days;
after that expect one to two hours a week, more in harvest weeks. The reservoir holds
40 to 50 litres, which should carry the shelf through a week away. That is one of the things
to confirm.

## Budget

Euros, our estimates, to be replaced by real prices as parts are ordered.

| Group | Low | High | Contents |
|---|---|---|---|
| Structure and plumbing | 175 | 330 | Wire shelf, four channels with end caps, reservoir, pump, hoses, valves, return pipe, fittings, drip tray |
| Light and air | 95 | 230 | Four LED bars, two fans. The bars are the widest range and matter most |
| Power and control | 90 | 165 | 24 V supply, two converters, ESP32 with breakout, switch module, ADC, enclosure, terminals, fuses, wire |
| Sensors | 170 | 250 | Air sensor, water probe, level sensor, float switch, pH and EC kits, isolator, calibration solutions |
| Printed parts and fasteners | 30 | 40 | A kilogram of PETG, screws, cable ties. Assumes a printer can be borrowed |
| Growing supplies for three cycles | 40 | 70 | Net pots, rockwool, nutrients, pH-down, seeds |
| Measuring | 90 | 155 | Two metering plugs, scale, lux meter, pH and EC pen |
| Small computer for broker and dashboard | 0 | 90 | Nothing if an old laptop serves |
| **Parts** | **690** | **1,330** | |
| Reserve, 20 % | 140 | 265 | Wrong sizes, broken probes, a second pump |
| **To build** | **about 830** | **about 1,600** | |
| Electricity for 16 weeks of growing | 25 | 50 | About 60 kWh every four weeks, at 10 to 20 cents per kWh |
| **Whole pilot** | **about 850** | **about 1,650** | |

Not included: anyone's time, a 3D printer, a quantum light sensor (300 to 600 €), and the
industrial pH and EC probes the shelf's README names as the first upgrade.

The shelf's own README says "a few hundred euros". That was for the bare shelf with parts
already owned; the measuring tools, the reserve and the cautious ends of the ranges make up
the difference.

## What can go wrong

| Risk | What we do |
|---|---|
| A leak or overflow | Drip tray; the water test in week 4; the reservoir holds all the water in the system |
| The pump runs dry | Float switch and level reading, both already in the design |
| pH or EC probe drifts and the solution goes wrong | Weekly check against the pen; replace the solution every two weeks whatever the probes say |
| Algae, root rot, pests | Opaque reservoir and covered channels; clean everything between cycles; one sticky trap |
| Tipburn at 320 mm | It is a result. Note it and the conditions |
| Nobody has time in a harvest week | Batch cycles are forgiving by a few days; say so to the households |
| The households lose interest | Five questions afterwards tell us why |
| The figures look better than they are | Publish the raw readings and the mistakes with them |

## After the pilot

1. Put the measured figures into `crops.py`, `costs.py` and `cassette.py`, and run the site
   simulation and the cost estimate again.
2. Decide the level pitch.
3. Correct the prototype shelf's design and parts list against what was built.
4. Choose the next step from what was learned: a third tier and dosing pumps, a second
   crop, or the first robot working at the shelf.
