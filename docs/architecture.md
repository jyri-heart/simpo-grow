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
        LE[Ledger and wallets]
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
  connection drops, the unit keeps running on its last safe settings.
- **Controller** (`services/controller`). Decides from the readings and the grow recipe what
  state each actuator should be in. The logic is pure Python with no I/O, so the same code runs
  against the simulator and real hardware.
- **API** (`services/api`). Records all telemetry and serves it over HTTP: latest readings,
  history, and a live stream (server-sent events). It also serves the operator dashboard.
  Storage is SQLite for now, so development needs no infrastructure; PostgreSQL with
  TimescaleDB is the planned production store.
- **Simulator** (`sim`). A virtual grow unit for developing and testing control logic without
  hardware. It speaks the same MQTT messages as a real unit, optionally faster than real time.
- **Ledger** (`services/ledger`). Residents' virtual currency as double-entry bookkeeping in a
  database. No blockchain.
- **Orders** (`services/orders`). Menu based on stock, ordering, payment from the ledger,
  preparation and delivery.
- **Robots** (`robotics`). ROS 2 (Python). Plant care and harvesting robots inside the site,
  delivery robots for home delivery.
- **Operator dashboard.** A web page served by the API: live readings, actuator states and
  24-hour charts for every unit. Plain JavaScript with no build step.
- **Resident app** (`apps`). Wallet and ordering, built as a web app (TypeScript). Planned.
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

## Roadmap

1. **Repository skeleton and architecture.** Done.
2. **Simulated grow unit.** Done: the simulator, controller, telemetry storage and operator
   dashboard run end to end over MQTT. Still open: grow recipes are a single built-in default,
   the dashboard is read-only, and the broker has no authentication.
3. **Wallet and ordering.** Ledger, earning balance, ordering from the app.
4. **First physical prototype.** One grow shelf on an ESP32.
5. **Robots, waste recycling, waste heat integration and food preparation.**

## Open questions

- Which crops and which meals are produced in the first phase?
- Growing method: hydroponics (NFT, DWC), aeroponics or something else?
- On what basis do residents earn virtual currency, and which regulations apply?
- Food safety requirements for automated food preparation.
- Permits for delivery robots on public paths.
