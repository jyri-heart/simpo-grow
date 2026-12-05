# The whole site, coarsely

**Status: a rough model on a made-up year. Nothing here is measured.** It joins the parts
that were until now estimated one at a time: weather, the data centre's heat, the glasshouse,
the rack halls, the crops, the kitchen, the residents' orders and the delivery robots. Each
part is a rule of thumb. The point is to see which part runs out first and roughly how large
the numbers are.

```
uv run simpo-site-sim            # one year, month by month
uv run simpo-site-sim --crops    # the crop figures
uv run simpo-site-sim --costs    # first cost estimate
```

The code is in [`site/`](../site/src/simpo_site). A year runs in under a second.

## What is in it

| Part | How it is modelled | File |
|---|---|---|
| Weather | A made-up year at 64° north from round monthly means of temperature and sunshine, hour by hour, the same every run | `weather.py` |
| Data centre | 5 MW of computing, 70 % of its heat captured, lifted by a heat pump | `heat.py` |
| Glasshouse | Heat lost through the glass against the sun and lamps coming in, each hour | `heat.py` |
| Rack halls | Lamps only; all lamp power becomes heat that must be removed | `site.py` |
| Crops | Grams of harvest per mole of light, one figure per crop; see [crops.md](crops.md) | `crops.py` |
| Work cells and cranes | Trays a day, from the [rack module estimates](rack-module-estimates.md) | `simpo_crane` |
| Kitchen | A batch cook-chill line; the slowest step sets the day; see [kitchen.md](kitchen.md) | `kitchen.py` |
| Orders | One meal per resident a day, fewer at weekends | `site.py` |
| Stores | Each harvest keeps for its own number of days, oldest used first, the rest spoils | `site.py` |
| Delivery | Robots making round trips in the meal-time hours | `site.py` |
| Costs | Low and high unit prices times the quantities above; see [costs.md](costs.md) | `costs.py` |

The year starts with the site already in full production. `simulate(cold_start=True)` starts
it empty instead.

## The default site

Two rack modules (1,660 m² of crop on twelve levels), a 3,000 m² glasshouse, 300 m² of
mushroom shelves, one kitchen line, 80 delivery robots, 2,500 residents ordering one meal a
day with 350 g of our own produce in each.

| | Result for the year |
|---|---|
| Meals served | 899,000 of 913,000 ordered (99 %) |
| Days short of produce | 47, all in January and February |
| Harvest | 333 t: cucumber 139, tomato 75, lettuce 49, mushrooms 34, leafy greens 14, sweet pepper 13, potato 6, herbs 3 |
| Spoiled in store | 15 t |
| Electricity | 4.0 GWh, or 4.4 kWh a meal: kitchen 1.35, glasshouse lamps 1.28, rack lamps 1.02, heat pump 0.19, mushrooms 0.08, hall cooling 0.07 |
| Glasshouse heat | 0.84 GWh, never short |
| Data centre's heat used | 2 % |
| Our own produce as a share of the meals' energy | 9 % |
| Trays to the work cells | 47 a day wanted, 480 possible |

## What it shows

1. **The data centre has far more heat than a glasshouse of this size can use.** A 5 MW data
   centre could heat about 24,000 m² of glass on a −25 °C night. Our 3,000 m² uses 2 % of the
   year's heat. Heat is not the scarce thing; light is. If the aim is to use the heat, the
   glasshouse has to be several times larger, or the heat has to go to homes as well.
2. **The rack halls heat themselves and more.** Their lamps give off 1.0 GWh a year that has
   to be removed. Piped to the glasshouse it would cover more than half of the glasshouse's
   need, leaving even less use for the data centre's heat. Cold outdoor air does most of the
   cooling for most of the year.
3. **The site grows the fresh part of a meal.** 350 g of vegetables is about 65 kcal of a
   700 kcal meal. Grains, pulses and oil come from outside, and [crops.md](crops.md) explains
   why that will not change.
4. **Winter is when produce runs short**, because glasshouse crops then live on lamps alone.
   The fix is more lamp power or more glass, not more racks.
5. **Delivery needs many robots.** At two meals a trip and twenty minutes a round, 2,600
   meals in six hours takes about 80 robots. Shared pick-up points, larger loads or longer
   delivery hours would cut that sharply, and chilled meals make longer hours possible.
6. **Work cells and cranes are far from their limit** at this size: a tenth of what one
   station per module could handle. The earlier worry about work-cell capacity belongs to
   much larger sites with daily inspection of every tray.
7. **The kitchen's electricity is the largest single use**, at an assumed 1.5 kWh a meal.
   That figure is a guess between 1 and 2 and is worth measuring early.

## What is missing or crude

- The weather is invented, not a record. A real hourly series for the chosen place is the
  first thing to swap in.
- Crops are fungible: the model counts kilograms and does not check that a menu can be made
  from them. In the default mix, leaves are about a fifth of the harvest.
- One rate of growth per crop. No effect of temperature, CO₂, disease or a failed batch.
- No humidity: the glasshouse's ventilation and the halls' dehumidifying are left out.
- No breakdowns, queues or battery charging for any robot.
- Orders are the same every day. No menus, no choice, no missed handovers.
- Heat for the kitchen and for homes is not included.
- Water is not followed at all.

Each of these is a place where one of the parts already in the repository, or a real
measurement, can replace a rule of thumb without changing the rest.
