# Kitchen: first plan

**Status: a first concept. Nothing is built, bought or tested, and no authority has seen it.**
The aim is a kitchen that runs without people on the line. This page says how far today's
equipment gets towards that, what we would have to develop ourselves, and what the Finnish
rules ask for. The sizing is in [`site/src/simpo_site/kitchen.py`](../site/src/simpo_site/kitchen.py)
and is part of the whole-site run described in [site-simulation.md](site-simulation.md).

## The short version

- Build a **batch cook-chill line**: cook in large closed kettles, portion into trays, seal,
  chill, store cold, deliver. Not a row of robot arms cooking one order at a time.
- The line is made of machines that food factories already use. Robots do the moving
  between them: produce in, trays out, tools to the washer.
- **No commercial kitchen we found is automatic from raw produce to a clean line.** People
  still trim and inspect vegetables, load machines and, above all, clean. A fully automatic
  kitchen is therefore a development goal, reached in stages, not something to order.
- The first version should run **without people during production** and with a person for
  the daily check, release and whatever cleaning the machines cannot yet do.

## Why batch and not cook-to-order

| | Cook-to-order robot cells | Batch cook-chill line |
|---|---|---|
| Throughput | 50 to 120 meals an hour per cell (makers' claims) [2][3] | 20 to 40 trays a minute on a small tray line [5] |
| Still done by hand | Prepared ingredients are loaded by people [1][2][3] | Feeding and cleaning [5] |
| Track record | Several companies of this kind have closed; the reasons given were money and the preparation upstream, not the robots [10][11][12] | Ordinary food-factory practice |
| Fit for us | Would need 20 or more cells for one lunch peak | One line covers a neighbourhood with hours to spare |

Residents order ahead through credits, so the kitchen knows tomorrow's meals today. That is
exactly the case a batch line is good at.

## The line

```mermaid
flowchart LR
    G[Growing halls<br/>and glasshouse] -->|crates on carriers| I[Intake buffer<br/>cold]
    B[Bought-in dry goods] --> D[Dry store<br/>silos and dosing]
    I --> W[Wash, spin, cut]
    W -->|leaves, cut vegetables| P
    W --> K[Stirring kettles<br/>cook, then cool]
    D --> K
    K -->|pumped| P[Portion into trays<br/>weigh, seal, label]
    P --> C[Blast chill<br/>to 6 °C]
    C --> S[Cold store<br/>by order]
    S --> L[Loading bay<br/>delivery robots]
    L -->|crates back| R[Crate washer]
    R --> I
```

| Step | Machine | Automatic today | Left to solve |
|---|---|---|---|
| Intake | Crates from the work cells on the same carriers that serve the racks | Our own robots, not yet built | Weighing and logging each crate against its tray |
| Wash and cut | Flume washer, spin or air dryer, belt cutter; from 200 kg an hour upwards [6] | Washing, drying, conveying | Trimming and inspection. We avoid most of it by harvesting to a fixed size in the work cell and adding a camera check |
| Dry goods | Silos or bins with screw dosing | Common in bakeries and feed | Refilling: a person or a supplier's delivery, weekly |
| Cook | Stirring kettles of 40 to 300 L that heat, stir and cool in the same vessel, some with a wash programme [7] | Heating, stirring, cooling | Loading solids. Our plan: dosing from above by conveyor and pump, lid closed |
| Portion and seal | Volumetric fillers for anything pumpable, multihead weigher for leaves and pieces, tray denester, sealer, in-line checkweigher [4][5] | Filling and sealing at 20 to 40 trays a minute | Sticky or uneven foods jam. The menu is limited to what fillers handle |
| Chill | Blast chiller or spiral, trays on racks | Chilling | Moving racks in and out: a carrier job |
| Store and load | Cold store with trays held by order | Depends on us | A picking robot or shuttle that puts the right trays in each delivery robot |
| Crates and trays back | Crate washers of 170 crates an hour upwards [9] | Washing | Infeed and outfeed |

### What the menu has to look like

Everything hot must be **pumpable or scoopable**: soups, stews, curries, porridges, sauces,
cooked grains, mashed and diced potato. Cold components are washed leaves, cut cucumber,
tomato and herbs, placed by weight. No assembled dishes, nothing gripped piece by piece.
Wet leaves are handled in bulk and pressed flat, never picked up one at a time [5][6].

This suits what the site grows. It also means the meal is about one third our own produce by
energy; grains, pulses and oil are bought in and stored dry (see
[crops.md](crops.md) for why staple crops do not pay under lamps).

### Chilled or hot at the door

The research points to **chilled delivery, reheated at home**, as the default:

- Hot food must stay at 60 °C or more all the way to the handover [19][22]. In a Finnish
  winter that is the harder promise, and one late robot breaks it.
- Chilled food must stay at 6 °C or below [20][22], which outdoor air helps with for most of
  the year, and a chilled meal can wait for the resident.
- Chilled meals allow one production run a day instead of cooking against the lunch peak.

The delivery robot's insulated box was first sized for hot meals. The same box holds cold
just as well, and hot delivery stays possible for a canteen-style drop where a group eats at
once. Which of the two residents actually want is a question for them, not for us.

## Size

Defaults in `Kitchen`, one line:

| Step | Capacity | Meals a day | Basis |
|---|---|---|---|
| Washing | 200 kg/h for 6 h | 3,400 | Smallest stage of a modular line [6]; 350 g of our produce per meal |
| Cooking | Two 300 L kettles, 3 h per batch, 12 h | 5,800 | Kettle sizes [7]; batch time is our assumption |
| Packing | 20 trays/min for 4 h | 4,800 | Low end of small tray lines [5] |
| Chilling | 400 kg per 2 h load, 14 h | 6,200 | Our assumption, inside the four-hour rule |

So one small line carries about 3,400 meals a day and washing is the first step to grow.
Every machine here is the small model: the kitchen is not what limits the site.

- **Floor:** about 90 m² per 1,000 meals a day is a US rule of thumb for central kitchens
  [33]; small plants need more. Allow **400 to 500 m²** with cold stores and the loading bay.
- **Electricity:** 0.4 to 0.6 kWh per meal for cooking alone in one measured canteen [34].
  With refrigeration, ventilation and washing we assume **1 to 2 kWh per meal**.
- **Water:** 1.3 to 2.7 L per meal for cooking alone [34]; with produce, crate and line
  washing we assume **10 to 20 L per meal**.
- **Heat:** kettles and washers want 60 to 100 °C. The data centre's heat, lifted by the same
  heat pump that serves the glasshouse, can preheat the water. Not yet in the model.

## Cleaning is the real obstacle

Closed vessels and pipes clean themselves: rinse, caustic, rinse, acid, about 60 to 90
minutes a cycle [15]. Open equipment does not. Fillers, hoses, gaskets, belts and sealer
tooling are taken apart and washed by hand in every plant we found, including a modern Finnish
salad line [5][15]. *Listeria* lives in exactly those places.

Our plan, in order of how sure we are:

1. **Keep as much as possible closed.** Cook, cool and transfer in kettles and pipes that
   clean in place.
2. **Make the open parts few and removable.** Filler heads, weigher buckets and sealer tools
   on quick couplings, lifted off by a robot arm and put through a parts washer, with a
   second clean set going on.
3. **Wash-down by robot.** A washable arm (makers sell IP69K, food-grade-lubricated models
   [13]) with foam and rinse lances for belts, frames and floors.
4. **Check by measurement.** Rinse-water conductivity and temperature for closed circuits;
   swabs for open surfaces.

Steps 2 to 4 are development work with no product to copy. EHEDG published hygienic design
criteria for robots in open food processing in March 2026; the parts on grippers and mobile
robots are still to come [13]. Until our own cleaning is proven by swab results, **plan for
two to four hours of hand cleaning and checking a day.**

## Rules that shape the design

From the Finnish Food Authority unless marked. This is our reading, not legal advice: the
municipal food control authority decides, and should be asked early.

| Subject | Rule | Effect on the design |
|---|---|---|
| Starting | Notify the municipal authority at least four weeks before starting; an own-check plan must exist [16] | Temperature and cleaning records are produced by the line itself |
| Cooling | From 60 °C to 6 °C or colder within four hours, measured and recorded [20][21] | Sets the chiller; every batch logged |
| Cold chain | Prepared foods and cut vegetables at 6 °C or below [20] | Cold store, cold loading bay, logger in each delivery box |
| Hot holding | 60 °C or more in holding, transport and serving [19] | Why chilled delivery is the default |
| Reheating | Above 70 °C throughout [18] | Printed on the label for the resident |
| Shelf life | One to two days for food sold cold from restaurant-type kitchens [23]; longer needs *Listeria* shelf-life studies under EU 2073/2005 [24] | Cook each day for the next; no weekly batches at first |
| Delivery | Tell the authority when deliveries start; packages stay closed; boxes are washed [22] | Sealed trays; washable delivery boxes |
| Allergens | Meals ordered online: name, allergens and origin shown when ordering [25]; prepacked food carries full labelling [25] | The ordering app and the tray label come from the same recipe record |
| Own produce | Growing is primary production, notified to the municipality [28]; cutting vegetables and making salads needs the food-premises notification [29] | One operator, two notifications |
| Sprouts | Sprout producers need approval and seed traceability (EU 210/2013, 208/2013) [30]; Finnish exemptions exist for small direct sales [31] | Whether we fall under an exemption is an open question. Leave sprouts out at first |
| Traceability | One step back and one forward, records kept at least a year [32] | Tray → crate → batch → meal → resident, all logged already |

## Stages

| Stage | People | What is new |
|---|---|---|
| 0. Rented kitchen | Cooks | Recipes that suit kettles and fillers; residents' feedback; real portion weights |
| 1. Line with operators | 2 to 3 per shift | Kettles, tray line, chiller. Robots only carry crates and racks |
| 2. No people during production | 1 for release, cleaning and checks | Automatic dosing into kettles, order picking, loading of delivery robots |
| 3. Automatic cleaning | Daily inspection only | Tool-change and wash-down robots, proven by swab results over months |

A responsible person stays in every stage. The own-check and the release of a batch are a
person's duty in law and should be.

## Biggest risks

1. **Cleaning and *Listeria*** in a wet plant with nobody watching.
2. **Variable produce and sticky food** jamming fillers and spoiling seals unattended.
3. **Money and rules.** The robot kitchens that closed did so for financial reasons. Shelf
   life beyond two days, sprouts, and handing temperature-controlled, allergen-labelled meals
   to a robot at the door all need the authority's agreement first.

## Not found

Batch times for kettles, throughput of tunnel ovens, a European floor-area rule, whole-kitchen
energy per meal, a Finnish day limit for cook-chill, and how often mains water must be tested.
These are marked as assumptions above and should be replaced with suppliers' and the
authority's answers.

## Sources

Read on 3 December 2026 in a research pass. Sources marked * were read only as search
summaries and should be checked again before anything depends on them. Makers' throughput
figures are their own claims.

1. restaurantdive.com, "Sweetgreen automated kitchen…"*; qsrmagazine.com*
2. thenationalnews.com, 13 Oct 2026, robot kitchen in Abu Dhabi*; therobotreport.com*
3. robotlab.com, wok robot product page*; nrn.com, auto-wok*
4. technologyreview.com, 11 Jul 2024, "Robot-packed meals are coming to the frozen-food aisle"; automationworld.com*; foodengineeringmag.com*
5. ishidaeurope.com, case study of a Finnish salad producer's tray line; healthcarepackaging.com, ready-meal assembly line*
6. freshplaza.com, "Modular processing lines expand fresh-cut capacity to 1,500 kg per hour"*
7. Stirring kettle product pages (hospitalityhub.com.au, mkn.com)*
8. thecaterer.com, roll-in combi ovens*; wiesheu.de, automatic loading*
9. elpress.com, crate washer capacity*; jbtmarel.com*
10. nrn.com, robot pizza company shuts down*; thespoon.tech*; news.crunchbase.com*
11. techcrunch.com, 11 Jul 2022, salad robot shut down; therobotreport.com*
12. therobotreport.com, UK food robotics startup shutting down*; thespoon.tech*
13. ehedg.org, Guideline 62 Part 1 (March 2026); kuka.com and yaskawa.eu.com, hygienic robots*
14. EN 1672-2:2020, food processing machinery, hygiene requirements (clause text not read)*
15. extension.okstate.edu, "What is clean-in-place"; 3-a.org, cleanability of equipment*
16. ruokavirasto.fi, guide to starting a restaurant business (2025); hel.fi, registering food operations*
17. ruokavirasto.fi, "Make an announcement of a food business or apply for an approval"
18. ruokavirasto.fi, "Reheating"
19. ruokavirasto.fi, "Temperature management"
20. ruokavirasto.fi, Oiva guide 6
21. ruokavirasto.fi, cooling guide (jaahdyttaminen_uk.pdf)
22. ruokavirasto.fi, guide on transporting food (ohje_ruoan_kuljetuksesta_0223_en.pdf)
23. ruokavirasto.fi, guide for restaurants delivering food to retailers (ohje_ravintoloille_0121en.pdf)
24. fsai.ie, Guidance Note 15, cook-chill systems*; Regulation (EC) 2073/2005
25. ruokavirasto.fi, "Information on foods sold through distance selling"
26. ruokavirasto.fi, "Non-prepacked food"
27. ruokavirasto.fi, water guide annexes*
28. hel.fi, notification of primary production*
29. ruokavirasto.fi, "Processing vegetable products from your own crop" (annex 2)
30. Regulation (EU) 210/2013*
31. ruokavirasto.fi, microbiological requirements, annex 10 on sprouts*
32. ruokavirasto.fi, Oiva guide 16*
33. thelunchbox.org, "About central kitchens"*
34. rational-online.com, resource-saving study at a 380-lunch site (commissioned by the maker)*
