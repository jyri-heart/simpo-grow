# Box test: how long does the insulated box keep food hot or cold?

Status: **no measurement has been made yet.** The heat figures in the
[delivery rover design](../README.md) come from a rough model in
[`thermal.py`](../../../../robotics/rover/src/simpo_rover/thermal.py). This test replaces the
guess with a number. It needs no robot: only the box, a thermometer and an evening.

The question matters because of the food rules: hot food must stay at 60 °C or above and chilled
food at 6 °C or below during transport. The model says one hot meal alone in the box lasts only a
few minutes in frost. If that is true, the rover needs a heat store or a smaller inner box. If it
is false, the design is simpler.

## What you need

| Item | Notes |
| --- | --- |
| The box | The EPP thermobox from the bill of materials, 60 × 40 × 32 cm outside, or the closest you have. Write down which one. |
| Probe thermometer | A kitchen probe with a thin cable that fits under the lid. Better: a logger with two probes, so one can record the outside air. |
| Jar with a tight lid | About 0.5 l, for "one meal". Glass or plastic; write down which. |
| Water | The stand-in for food. Its heat capacity is known, so the result is exact. |
| Kitchen scale, clock | |
| A 2 l hot water bottle, 0.5 kg of ice packs | For the runs with a heat store. |

Hot water scalds. Fill the jar on a table, close the lid before carrying it, and keep children
away.

## The runs

Do run 1 first. It answers the main question in under an hour.

| Run | File name | In the box | Where | Stop when |
| --- | --- | --- | --- | --- |
| 1 | `hot-one-portion.csv` | 0.5 kg of water at about 80 °C in the jar | Outdoors, the colder the better | Below 55 °C, or after 60 min |
| 2 | `hot-with-bottle.csv` | The same jar, and a 2 l bottle of hot tap water beside it | Outdoors | Below 55 °C, or after 120 min |
| 3 | `hot-full.csv` | 4 kg of hot water in closed containers | Outdoors | Below 55 °C, or after 120 min |
| 4 | `cold-one-portion.csv` | 0.5 kg of water at about 3 °C from the fridge | Indoors, a warm room | Above 8 °C, or after 60 min |
| 5 | `cold-with-ice.csv` | The same, and 0.5 kg of ice packs | Indoors | Above 8 °C, or after 180 min |

## Steps for one run

1. Leave the box open in the place where you would load it (indoors for a hot run) for an hour, so
   it starts at a known temperature.
2. Weigh the water. Put the probe in the middle of the water, not touching the jar wall, and lead
   the cable out under the lid.
3. Put the jar in the middle of the box, close the lid, carry the box to the test place and start
   the clock. Set the box on the ground the way the rover would carry it, not on a warm floor mat.
4. Write down the temperature every 2 minutes (every 5 minutes for runs 2, 3 and 5). Do not open
   the lid.
5. Write down the outside temperature at the start and at the end, or log it beside every reading.
6. Note anything that might matter: wind, sun, the box standing on snow, a lid that did not seal.

For runs 2, 3 and 5 the fit is only as good as the weight you enter: enter the weight of
**everything** warm or cold in the box as `contents_kg`. The ice run will not follow a simple
curve while the ice melts; the tool will say the fit is poor, and then the time at which 6 °C was
crossed is the result that counts.

## Writing the results down

Copy [`template.csv`](template.csv) to the file name in the table and fill it in.
[`example-one-portion.csv`](example-one-portion.csv) shows a finished file; its numbers are made
up.

```
# contents_kg: 0.5
# ambient_c: -5
# notes: glass jar, light wind, box on snow
minutes,temp_c
0,78.5
2,75.1
```

If you logged the outside temperature at every reading, add it as a third column `ambient_c` and
leave the `# ambient_c` line out.

## Reading the result

```
uv run simpo-rover-sim --fit hardware/robots/delivery-rover/box-test/hot-one-portion.csv
```

Several files can be given at once. For each run the tool prints:

- **loss**: how many watts leave the box for each degree of difference, fitted from the curve;
- **vs model**: that figure against the guess in `thermal.py` (1.0x means the guess was right);
- **fit**: how well a simple cooling curve describes the readings (1.00 is perfect; below 0.97
  the tool warns);
- **crossed**: when the readings themselves passed 60 °C or 6 °C. This needs no model at all.

The last line gives the `leak_factor` to put into `thermal.py`. After that
`uv run simpo-rover-sim --heat` prints the hold times again with the measured figure.

## What the result decides

| Run 1 result at about -5 °C or colder | Meaning for the design |
| --- | --- |
| 60 °C held for 30 min or more | One meal travels as it is. No heat store needed for a 10 min trip. |
| 10 to 30 min | Fine for the 600 m trip, but only with a preheated box and no waiting at the door. Keep the hot water bottle as the winter rule. |
| Under 10 min | The model was right. The rover needs a small inner box per meal or a heat store before any hot delivery. |

## What this test does not tell

- Water in a jar is not food on a plate. A flat portion cools faster than a jar. A later run
  should use a real meal in the real packaging.
- The probe measures the middle. The edge of the food gets cold first.
- One box, one evening. Repeat run 1 at least once before trusting the number.
- Opening the lid at the door is not measured here. Add a run with one 30 second opening when the
  first runs are done.

Commit the CSV files to this folder. Measured runs are the first real data in this project.
