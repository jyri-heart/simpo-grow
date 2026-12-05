# Costs: first rough estimate

**Status: an order of magnitude, not a budget.** No supplier has been asked for a price.
About a third of the unit costs we looked for have no public figure at all; those lines are
our own guesses and are marked. The purpose of this page is to show which lines are large and
which are unknown, so that the next round of work goes to the right ones.

The model is [`site/src/simpo_site/costs.py`](../site/src/simpo_site/costs.py). Run it with
`uv run simpo-site-sim --costs`. Change a price in `Prices` and the totals follow.

## The site being priced

The default site of the [whole-site simulation](site-simulation.md): two rack modules
(1,660 m² of crop), a 3,000 m² glasshouse, 300 m² of mushroom shelves, a kitchen for about
2,600 chilled meals a day, 80 delivery robots and 2,500 residents ordering one meal a day.

## Result

| Million euros | Low | High | Basis |
|---|---|---|---|
| **To build** | **8.7** | **35.7** | |
| Rack halls with racks, cranes, lamps | 2.2 | 5.2 | US$1,500 to 3,500 per m² of crop in a review of vertical farms [4]* |
| Glasshouse with lamps and heating | 0.9 | 2.1 | **Guess:** 300 to 700 €/m². The only public figure is 75 to 125 €/m² for a Dutch shell with basics [1] |
| Mushroom rooms | 0.15 | 0.45 | **Guess** |
| Heat link and heat pump | 0.2 | 1.0 | 700 to 1,600 € per kW of heat for large German projects [8]; our low end of 300 is a guess, since a glasshouse wants cooler water |
| Kitchen with its building | 2.6 | 13.0 | Finnish central kitchens: 2,150 and 5,000 € per daily meal [12][13]; our low end of 1,000 is a guess |
| Kitchen robots and cleaning | 0.5 | 1.5 | **Guess.** A robot arm is US$30,000 to 60,000 and about twice that installed [21]* |
| Robots in the growing halls | 0.3 | 1.0 | **Guess** |
| Delivery robots, 80 | 0.4 | 1.2 | **Guess:** 5,000 to 15,000 € each. No maker publishes a price |
| Design, integration, reserve | 1.5 | 10.2 | **Guess:** 20 to 40 % on top |
| **To run, a year** | **1.4** | **4.4** | |
| Electricity, 4.0 GWh | 0.22 | 0.37 | 55 to 92 €/MWh all in, by tax class [26][28]*[29]* |
| Data-centre heat | 0.00 | 0.02 | **Guess:** 0 to 20 €/MWh. No tariff exists for raw low-temperature heat [33] |
| Bought-in food | 0.54 | 0.90 | 0.6 to 1.0 € a meal; a Finnish school meal's ingredients are about 0.96 € [42] |
| Packaging | 0.09 | 0.22 | **Guess:** 0.10 to 0.25 € a meal |
| Plants, media, nutrients, CO₂ | 0.08 | 0.16 | Dutch norms for seedlings and media [35], times 1.5 to 3 for the rest |
| Mushroom substrate | 0.01 | 0.02 | **Guess** |
| People, 6 to 12 full-time | 0.26 | 0.94 | **Guess** at the number; 25 to 46 € an hour [36][37][38] |
| Upkeep and spare parts | 0.17 | 1.78 | 2 to 5 % of the building cost a year [7]*[8] |
| **Payments on the building, a year** | **0.9** | **3.7** | 5 % interest, each part over its own life (5 to 20 years) |

| Per meal, 899,000 meals a year | Low | High |
|---|---|---|
| Running only | 1.5 € | 4.9 € |
| With the building paid off over its life | 2.5 € | 9.0 € |

### With value-added tax

The figures above are without VAT. An operator that gives the food away probably cannot
deduct the VAT it pays ([regulation.md](regulation.md)), and then the tax is a cost. Added
here at Finland's 2026 rates: 25.5 % on everything bought, 13.5 % on bought-in food, nothing
on wages. Upkeep is taxed in full, which overstates it where our own people do the work.

| With VAT | Low | High |
|---|---|---|
| To build, million euros | 11.0 | 44.7 |
| To run, million euros a year | 1.6 | 5.2 |
| Per meal, running only | 1.8 € | 5.8 € |
| Per meal, with the building paid off over its life | 3.0 € | 10.9 € |

So non-deductible VAT adds about a fifth to a meal. Whether any of it can be recovered is a
question for the advance ruling.

For comparison: a Finnish school meal cost 2.92 € on average in 2022, everything included
[41], and one wellbeing services county charged clients 8.44 € for a home-delivered meal in
2024 [43]*. So the range runs from "about a school meal, delivered to the door" to "about
what home delivery is charged at today". Both ends are possible on what we know now, and that
is the honest finding.

## What it tells us

1. **The kitchen is the largest and least certain building line**, not the growing halls.
   The Finnish examples are hospital and municipal kitchens with their buildings; whether an
   automated line in a plain hall costs a fifth of that or the same is unknown.
2. **Electricity is not the largest running cost at this size.** Bought-in food, people and
   upkeep are each as large or larger. That changes if rack area grows: lamps are about 9 kWh
   per kilogram of lettuce.
3. **People decide the low and the high end.** Six people or twelve is a guess either way,
   and it is the question the whole "fully automatic" aim is about.
4. **The data centre's heat is nearly free and nearly irrelevant to the cost.** It is worth
   having, but it is about one per cent of the yearly bill at this glasshouse size.
5. **Delivery robots wear out fastest.** Eighty robots over five years is 0.1 to 0.3 M€ a
   year, the same order as all the electricity.
6. **The tax class of electricity is worth about 22 €/MWh.** Professional glasshouse growing
   is in the lower class [30]*; whether rack halls and the kitchen are needs checking.

## Not in the estimate

Land, connection fees for electricity and water, the software and its upkeep, insurance,
administration, the credit system, and any income: sales of surplus, subsidies, or what a
municipality or a data-centre owner might pay. Value-added tax is left out throughout.

VAT is left out of the main table and added in the second one above.

## What to do next, in order of how much each would narrow the range

1. Ask two kitchen-line suppliers for a budget price for the line in [kitchen.md](kitchen.md).
2. Ask a Finnish glasshouse builder for a turnkey price per m² with lamps and heating.
3. Look up hall prices in Statistics Finland's new-build calculator [6]. **It is withdrawn on
   15 December 2026**, and it only works by hand.
4. Count people properly: write the daily and weekly tasks that stay manual in each stage.
5. Price our own robots from their parts lists once those exist.
6. Ask the data-centre owner what the heat would cost and at what temperature.

## Sources

Gathered on 3 December 2026. * marks figures taken from a search summary, not the opened
page; check these first. US dollars are converted at 0.9 € (our assumption).

1. Hortidaily, 8 Nov 2023, greenhouse construction orders: €0.75 to 1.25 M per hectare.
4. Pennisi et al. 2025, citing Monzini and Orsini 2024: vertical-farm set-up cost per m² of cultivation*.
6. Statistics Finland, new-build price calculator, stat.fi (not queried: interactive only).
7. A US guide to automated storage systems: upkeep 3 to 5 % a year* (weak source).
8. Agora Energiewende and Fraunhofer IEG, Dec 2023, "The roll-out of large-scale heat pumps in Germany".
12. Yle, 1 Sep 2025: a central hospital kitchen, €7.5 M for 1,500 meals a day.
13. Sodankylä central kitchen handbook: €4.3 M for 2,000 portions a day (2014).
21. A robot supplier's price guide for collaborative arms*.
26. euenergy.live, Finnish day-ahead prices: 45.7 €/MWh in 2024, 40.7 in 2025.
28. One Finnish network company's medium-voltage tariff from 1 Jan 2025*.
29. Finnish Tax Administration, electricity tax classes: 22.4 and 0.5 €/MWh in 2026*.
30. Finnish Tax Administration, electricity tax*.
31. Pärssinen et al. 2019, Sustainable Cities and Society: waste heat bought at 15 to 50 €/MWh at district-heating temperature.
33. A supplier's article on data-centre waste heat in Finnish district heating, Oct 2026.
35. Frontiers in Sustainable Food Systems 2026, vertical farm against greenhouse on Dutch KWIN 2023 norms.
36. Finnish horticulture collective agreement 2025–2028, wage table.
37. Finnish hotel and restaurant pay scales from 1 July 2027.
38. Statistics Finland, Labour cost survey 2024.
41. Kaleva, 19 Oct 2022: school meal 2.92 € on average.
42. MTV Uutiset, 14 Jan 2023: school meal prices by city; ingredients about a third.
43. A wellbeing services county's client fees 2024*.

Looked for and not found: a Finnish turnkey glasshouse price, lamp price per m², hall price
per m², the price of one stacker crane or one rack position, a new tray sealer, the unit cost
of a pavement delivery robot, the cost of any Finnish data-centre heat project, nutrient and
water costs, and the production cost of an elderly-care meal.
