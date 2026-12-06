# Architecture

## Overview

```mermaid
flowchart LR
    subgraph Site["Production site (next to a data centre)"]
        DC[Data centre] -- waste heat --> GU
        GU["Grow units<br/>sensors, lights, pumps, climate control"]
        RB["Robots<br/>plant care, harvesting"]
        KT["Kitchen<br/>food preparation"]
        WP["Waste processing<br/>composting into nutrients"]
        GU --> RB --> KT
        KT -- organic waste --> WP -- nutrients --> GU
    end

    MQ{{MQTT broker}}
    GU <--> MQ
    RB <--> MQ

    subgraph Services["Backend services (Python)"]
        CT[Controller]
        OR[Orders]
        LE[Meal credit ledger]
        DB[(PostgreSQL + TimescaleDB)]
        CT --- DB
        OR --- DB
        LE --- DB
    end
    MQ <--> CT

    RA["Resident app"] --> OR
    RA --> LE
    OD[Operator dashboard] --> CT
    OR --> KT
    KT --> DR["Delivery robots"] --> Home[Resident's home]
```

## Components

- **Grow unit.** An ESP32 microcontroller (MicroPython) reads the sensors and drives the lights,
  pumps, heat valve and fans. It publishes readings and receives commands over MQTT. If the
  controller goes silent, the unit keeps its plants watered on a built-in cycle, and it never
  runs the pump on a low reservoir. Firmware is in `firmware/`; the first physical design is
  in `hardware/prototype-shelf/`.
- **Controller** (`services/controller`). Decides from the readings and the grow recipe what
  state each actuator should be in. The logic is pure Python with no I/O, so the same code runs
  against the simulator and real hardware.
- **API** (`services/api`). Records all telemetry and serves it over HTTP: latest readings,
  history, and a live stream (server-sent events). It also serves the operator dashboard.
  Storage is SQLite for now, so development needs no infrastructure; PostgreSQL with
  TimescaleDB is the planned production store.
- **Simulator** (`sim`). A virtual grow unit for developing and testing control logic without
  hardware. It speaks the same MQTT messages as a real unit, optionally faster than real time.
- **Ledger** (`services/ledger`). Residents' meal credits as double-entry bookkeeping in a
  database, in whole credits. No blockchain. Credits are a way of sharing out the food there
  is, not money: they cannot be bought, sold or passed on. Every resident earns an allowance
  continuously (100 credits per day for now) until their balance holds three days' worth,
  when earning stops. Spent credits are redeemed out of circulation, so the credits in
  circulation are exactly what residents hold. A fixed supply that goes round was tried and
  is not recommended; see [credits.md](credits.md).
- **Orders** (`services/orders`). Residents, the menu with its stock, and orders. Placing an
  order reserves stock and redeems credits atomically; cancelling before the kitchen starts
  refunds and restocks. Orders move through placed, preparing, out for delivery and delivered.
  Orders refused for lack of stock and portions written off as waste are recorded. From
  these the service reports how well supply and demand matched and suggests a new allowance:
  lower when orders are refused, higher when food is wasted. An operator applies it.
- **Robots** (`robotics`). ROS 2 (Python). A family of five robot types built from shared
  modules: Carrier, Tender, Lifter, rail trolley and delivery rover. See
  [the robot concept](robots.md). All five have detailed
  designs and software tested in simulation; nothing is built yet. `robotics/crane` holds
  planning estimates for the rack module: floor use and crane trip times.
- `site/` joins the parts into one coarse year of a whole site, with crops, kitchen and
  first costs: see [site-simulation.md](site-simulation.md).
- **Operator dashboard.** A web page served by the API: live readings, actuator states and
  24-hour charts for every unit. Plain JavaScript with no build step.
- **Resident app.** A phone-first web page served by the API at `/app/`: credit balance,
  today's menu, ordering and order tracking. Plain JavaScript with no build step.
- **Hardware** (`hardware`). 3D models are written as code with CadQuery.

## Messages

MQTT topics have the form `simpo/<site>/<unit>/<kind>`:

| Topic | Direction | Payload |
|---|---|---|
| `…/telemetry` | unit → controller | `Telemetry`: readings and current actuator states |
| `…/command` | controller → unit | `Command`: desired actuator states |

Messages are JSON and defined in `core/src/simpo_core/models.py`. Receivers ignore fields
they do not know, so units and services can be upgraded independently.

The controller schedules lights and irrigation from the timestamp in each telemetry message,
read as UTC. Per-site time zones are not handled yet.

## Design decisions

- **Devices talk MQTT over Wi-Fi** in the prototype, and over wired Ethernet at full-size
  sites. Zigbee devices can be bridged into the same broker with a gateway but are not the
  backbone: grow units are mains powered, so Zigbee's low-power advantage does not apply.
- **A grow unit is a self-contained module** with its own reservoir, pump and controller.
  Sites scale by adding modules, and faults stay local. The prototype module takes about
  0.55 m² of floor, or 1 m² including its share of an aisle, and holds 24 plants.
- **Water is pumped up and returns by gravity.** Each tier is fed separately and drains to a
  common return, so a stopped pump empties the tiers safely into the reservoir.
- **pH, EC and water temperature are measured in the reservoir.**
- **Growing is hydroponic, but hydroponics does not cover every food.** Leafy greens, herbs,
  strawberries, tomatoes, peppers and cucumbers grow well this way; fruiting crops need drip
  irrigation in a substrate rather than NFT. Mushrooms grow on solid substrate and can use
  plant waste. Staple calories such as grains and most root crops are not practical in stacked
  hydroponics, so a complete diet needs another source for them.

## Full-size sites

[Site concept](site-concept.md) sketches a site built against a data centre: stacked rack
halls where a crane on rails brings trays to robots in ground-level work cells, and a
glasshouse where robots ride the heating pipes. It is a concept, not an engineered design.

## Access control

- **Residents** sign in to the wallet and ordering endpoints with a bearer token issued when
  they are registered. Only a hash of the token is stored.
- **Admin endpoints** (registering residents, stocking the menu, advancing orders) require the
  token in `SIMPO_ADMIN_TOKEN` and are disabled when it is not set.
- **Telemetry endpoints and the operator dashboard are not protected yet**, and neither is the
  MQTT broker. The API must not be exposed to the internet in this state, and it needs to be
  served over HTTPS before real tokens are used.

## Roadmap

1. **Repository skeleton and architecture.** Done.
2. **Simulated grow unit.** Done: the simulator, controller, telemetry storage and operator
   dashboard run end to end over MQTT. Still open: grow recipes are a single built-in default,
   the dashboard is read-only, and the broker has no authentication.
3. **Meal credits and ordering.** Done: ledger with an automatic, capped allowance, menu,
   ordering, cancellation and order tracking in the resident app, and metrics that suggest
   how to adjust the allowance. Still open: orders are advanced by hand or by the demo
   stand-in until the kitchen and robots exist, stock is entered by hand rather than from
   harvests, residents cannot order ahead, lost access tokens cannot be reissued, and the
   allowance, cap and prices are placeholders.
4. **First physical prototype.** Started: a parts list, plumbing and wiring proposal for one
   shelf, and firmware whose logic is tested. Nothing has been built or run on hardware yet.
   The shelf also has drawings, a 3D model and printable parts. Still open: test-fitting
   the printed parts, and correcting the design against real hardware. A plan for building
   it and measuring three crops of lettuce is in [pilot.md](pilot.md).
5. **Robots, waste recycling, waste heat integration and food preparation.**

## Open questions

- Which crops and which meals are produced in the first phase?
- Where do staple foods come from, given that hydroponics does not suit grains?
- How is plant and food waste turned into nutrients that a hydroponic system can use?
- Are credits counted per person or per household, do children get the same, and who counts
  as a resident?
- Which rules apply to meal credits and to free food as a benefit? A first survey is in
  [regulation.md](regulation.md); it still needs legal advice and an advance tax ruling.
- Food safety requirements for automated food preparation.
- Permits for delivery robots on public paths.
