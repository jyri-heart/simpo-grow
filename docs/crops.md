# Which crops

**Status: a desk study.** We have grown nothing. The figures below come from published
studies and statistics, gathered in one research pass on 3 December 2026, and several were
read only as search summaries (marked *). They are planning figures to be replaced by our own
trials. The numbers the simulation uses are in
[`site/src/simpo_site/crops.py`](../site/src/simpo_site/crops.py); print them with
`uv run simpo-site-sim --crops`.

## The short version

- **Racks under lamps:** lettuce as the base, with spinach, kale and pak choi for more
  protein, a little basil and other herbs, and microgreens.
- **Glasshouse:** cucumber first, tomato second, a small area of sweet pepper.
- **A dark room for mushrooms.** They need no light, give the most protein per square metre,
  like cool rooms and already have picking robots. They need bought-in compost or straw.
- **Potato is the only calorie crop worth its light,** and it needs twice the height of a
  rack level. Worth a trial on double-height levels, not a main crop.
- **Leave out** wheat and other grains, soybean for dry beans, and strawberry except as a
  treat.
- **The site grows the fresh part of a meal, not its energy.** In the default run our own
  produce is about a tenth of the meals' calories. Grains, pulses and oil are bought in.

## Why calories under lamps do not pay

Lamp electricity per 1,000 kcal of food, from the sources below:

| Crop | kWh per 1,000 kcal | Basis |
|---|---|---|
| Potato | about 35 | 27 kWh/kg from NASA yields [3] |
| Sweet potato | about 38 | [3] |
| Cucumber, lit glasshouse | 29 to 73 | measured in Finland, summer to winter [9]* |
| Tomato, lit glasshouse | 28 to 55 | our estimate of 5 to 10 kWh/kg |
| Lettuce, vertical farm | 53 to 120 | 8 to 18 kWh/kg [6]*[7]* |
| Soybean | 77 to 125 | [5][3] |
| Wheat | 100 to 155 | modelled to measured [2] |

A person eats about 2 kWh of food energy a day. Even the best crop here takes 35 kWh of
electricity to make 1 kWh of food. Grain and soy are no better than lettuce, because half the
plant is straw and they want very strong light: a study of wheat in vertical farms put its
cost at 46 times the market price [2], and soybean protein at about 16 MWh of electricity per
person per year [5].

One person's calories from indoor potato would take about 25 m² of lit crop and 26 MWh a
year; NASA's work arrives at the same area [4]*. So **feeding whole meals from lamps is an
electricity question, not a space question**, and this project does not try to. What lamps
and waste heat do well is fresh food through a northern winter, when it otherwise travels
furthest and costs most.

## Crop by crop

Yields are fresh weight per square metre of crop per year.

| Crop | Yield, kg/m² a year | Cycle | Light, mol/m² a day | kcal and protein per kg | Automatic harvest | Main objection |
|---|---|---|---|---|---|---|
| Lettuce | 60 to 105 in vertical farms [6]*; 48 from NASA figures [3] | 28 to 30 days [3] | 12 to 17 [10]* | 150; 14 g | Cut once on a conveyor: routine | Almost no calories |
| Spinach, kale, pak choi | Spinach 27 [3]; others not found | 21 to 30 days [3][11]* | 17 [3] | 230; 29 g (spinach) | As lettuce | Low calories; kale is the best of them |
| Basil and herbs | Weight not found; Finnish growers turn about 350 pots per m² a year [1] | not found | 13 to 23 [10]* | 230; 32 g | As lettuce | Flavour, not volume |
| Microgreens | About 1.5 kg/m² a cycle [11]* | 8 to 12 days [11]* | 9 to 16 [11]* | not found | Cut once: easy | Seed cost |
| Cucumber | Finnish average 113 to 120 [1]; modelled lit maximum about 150 to 170 [12]* | Two to three plantings a year [1] | 15 to over 30 [10]* | 150; 7 g | Pilots only [19]* | Watery, but the most kilograms |
| Tomato | Finnish average 42 to 48 [1]; lit 75 to 120 [12]*[13]* | One planting, about 11 months [1] | 20 to over 30 [10]* | 180; 9 g | Early commercial robots [19]* | Needs bumblebees |
| Sweet pepper | Finland 11 [1]; Netherlands 26 to 28; modelled lit maximum 64 [12]* | 85 days to first fruit [3] | 20 to over 30 [10]* | 280; 10 g | Research only [19]* | Little yield for its light |
| Mushrooms | 113 to 123 per m² of shelf in Finland [1] | About 8 crops a room a year [17]* | none | 220 to 330; 31 to 33 g | Commercial robots, a few tens in use [19]* | Needs bought-in compost or straw and its own air |
| Potato | 38 [3] | 105 to 138 days [3][4]* | 28 [3] | 770; 20 g | Not found for soil-less growing | Canopy 0.65 m [3]; long cycle |
| Bush beans | 54 by NASA's estimate, which is optimistic [3] | 75 to 85 days [3] | 24 [3] | 310; 18 g | One pass by machine looks possible | Canopy 0.5 m [3] |
| Strawberry | Finland 3.7 to 4.8 [1]; 15 in a container farm [18]* | 100 days [3] | 17 to over 20 [10]* | 320; 7 g | Trials to early commercial [19]* | About 94 kWh/kg in the one container study [18]* |
| Wheat | 7 measured, 11 to 19 modelled, per layer [2] | 70 days [2] | about 100 to 170 [2] | 3,290; 126 to 154 g | One pass: easy | 325 to 500 kWh/kg [2][3] |
| Soybean | 1.6 to 3.1 dry seed [5] | 99 days [5] | 23.5 [5] | 4,460; 365 g | One pass | About 345 kWh/kg of seed [5] |
| Duckweed | Thin data [20] | Continuous | 2 to 8 [20] | Protein up to 40 % of dry weight [20] | Skimming | Food approval not checked |

**Food values (kcal and protein) were recalled from the USDA tables, not fetched**: the
Finnish and US databases refused automated access. Check them against Fineli [16] before
they are quoted anywhere.

## What fits our racks

The rack module has twelve levels about half a metre apart, with room for a crop of roughly
35 cm under the lamps ([rack-module-estimates.md](rack-module-estimates.md)).

- **Fit as built:** lettuce, leafy greens, herbs, microgreens.
- **Need double-height levels:** potato (0.65 m) and bush beans (0.5 m) [3]. In the
  simulation such a crop gets half the growing area for the same rack space.
- **Do not fit:** high-wire tomato and cucumber. They belong in the glasshouse, where the
  sun pays for most of the light for half the year.

## What the simulation uses

| Crop | Space | Light, mol/m² a day | g per mol | kg/m² a year at full light | Lamp kWh per kg | Chosen because |
|---|---|---|---|---|---|---|
| Lettuce | rack | 15 | 12.0 | 66 | 9.1 | Low end of the vertical-farm range, 8 to 12 kWh/kg [6]* |
| Leafy greens | rack | 17 | 4.5 | 28 | 24 | Spinach from NASA figures [3] |
| Herbs | rack | 16 | 6.0 | 35 | 18 | Our guess: no weight figure found |
| Bush beans | rack, two levels | 24 | 5.0 | 44 | 22 | NASA's estimate cut by a fifth [3] |
| Potato | rack, two levels | 28 | 3.7 | 38 | 29 | NASA figures [3] |
| Cucumber | glasshouse | 25 | 14.0 | 128 | 7.8 | Between the Finnish average and the modelled maximum [1][12]* |
| Tomato | glasshouse | 25 | 8.5 | 78 | 13 | Low end of lit tomato [12]*[13]* |
| Sweet pepper | glasshouse | 25 | 4.0 | 36 | 27 | Between Dutch practice and the modelled maximum [12]* |
| Mushrooms | dark room | none | – | 115 per m² of shelf | 2.2 (unverified [17]*) | Finnish average [1] |

Growth in the model is one rule: grams of harvest per mole of light. The glasshouse crops
get sunlight first and lamps up to the daily goal, so their real yield in the run is below
the "full light" column in midwinter. The lamp figures assume 3.0 µmol per joule and that
85 % of the light reaches the crop, which is close to the 0.10 kWh per mole used in the
research pass; a measured soybean trial needed 0.125 [5], so all of this is slightly
optimistic.

## Open questions for trials

1. Real yield and electricity per kilogram for lettuce and spinach in our own tray, lamp and
   climate. This single number moves the whole cost of the rack halls.
2. Whether kale or pak choi beats spinach per unit of light. No figure was found.
3. Potato on double-height levels without soil: yield, and how a robot harvests it.
4. Cucumber and tomato with a harvesting robot, or with people for the first years.
5. Mushrooms: substrate supply near the site, and what spent compost is worth to a farmer.
6. Residents' wishes. A crop nobody orders is the most expensive one.

## Sources

1. Natural Resources Institute Finland (Luke), Horticultural Statistics 2024: greenhouse production, mushrooms, greenhouse energy. statdb.luke.fi
2. Asseng et al. 2020, "Wheat yield potential in controlled-environment vertical farms", PNAS.
3. NASA, Life Support Baseline Values and Assumptions Document, rev. 2 (2022), tables 4-89 to 4-112.
4. Wheeler and Tibbitts, potato in controlled environments*; Wheeler et al. 2019, Frontiers in Plant Science*.
5. Righini et al. 2024, soybean in a vertical farm, Journal of the Science of Food and Agriculture.
6. 2025 review of vertical-farm yields and energy, Agronomy for Sustainable Development*.
7. Wageningen University, life-cycle review of vertical-farm lettuce*.
8. Graamans et al. 2018, "Plant factories versus greenhouses"*.
9. Kaukoranta et al. 2017, cucumber under LED and HPS lamps in Finland, Acta Horticulturae 1170*.
10. Michigan State University, Urban Ag Series part 2, light targets*.
11. Virginia Tech SPES-756 and HortScience 54(7), microgreens*; University of Florida HS1279, baby leaf*.
12. Wageningen University reports on Dutch greenhouse yields and modelled lit maxima*.
13. NIBIO (Norway), lit tomato yields*.
14. Dwarf tomato in vertical farms, Frontiers in Plant Science 2023 and 2024*.
15. USDA FoodData Central (values recalled, not fetched).
16. Fineli, the Finnish food composition database (not reached).
17. Mushroom cycle, temperature and energy figures; the energy figure is from a grower's blog*.
18. Wittmann et al. 2025, strawberry in a container farm*.
19. Trade press on harvesting robots for tomato, cucumber, pepper, strawberry and mushrooms*.
20. Duckweed reviews, PMC12157068 and others*.
21. "Vertical farming limitations and potential demonstrated by back-of-the-envelope calculations", PMC12225668.
22. Luke, crop production statistics 2024*.
