# Simpo Grow

<p align="center">
  <img src="docs/images/hero.svg" alt="Aerial view at dusk of a data centre surrounded on all sides by glowing greenhouses that run on its waste heat, with a robot delivering food to nearby homes" width="100%">
</p>

**Free, fresh, local food. Grown by robots, warmed by data centres, open to everyone.**

Imagine a greenhouse that never sleeps. Robots sow, tend and harvest. Sensors watch every leaf.
The kitchen turns the harvest into meals, and a robot brings dinner to your door. You pay
nothing, because the system quietly tops up your meal credits for you.

That is Simpo Grow, and we are building it in the open.

<p align="center">
  <img src="docs/images/scene-hall.jpg" alt="A grow hall packed with racks of lettuce twelve levels high under white lights. Every pair of racks has its own narrow aisle with a floor rail and a guide rail under the ceiling. Orange cranes stand in two of the three aisles, each carrying a tray; the cranes are shared between aisles. In front, a small robot with an arm tends a tray on a table and another carries a crate of lettuce" width="100%">
</p>
<p align="center">
  <img src="docs/images/scene-workcell.jpg" alt="Close view of the work cell in front of the racks: a small wheeled robot reaches with a thin arm over a tray of lettuce on a steel table, another robot carries lettuce away, and behind them the orange crane holds the next tray in the narrow aisle" width="100%">
</p>
<p align="center">
  <img src="docs/images/scene-glasshouse.jpg" alt="A robot trolley on pipe rails between two tall rows of tomato plants, raising cameras on a mast whose top runs in a guide rail overhead" width="49%">
  <img src="docs/images/scene-doorstep.jpg" alt="A small delivery robot with an insulated box waiting at a front door at dusk, with glowing glasshouses and a data centre in the distance" width="49%">
</p>

<p align="center"><em>How it is meant to look: a crane bringing trays of salad down to the robots, a trolley checking
tomatoes, dinner arriving at the door. These are concept pictures made from our
<a href="docs/robots.md">robot designs</a>. Nothing in them has been built yet.</em></p>

## Why it matters

### 🌍 Good for the planet

- **Waste heat becomes food.** Data centres throw away enormous amounts of heat. We put the
  greenhouse right beside them and use that heat to grow food through the coldest winter.
- **Nothing is wasted.** Food scraps and plant waste are turned back into nutrients for the next
  crop. The loop is closed.
- **Food grows where people live.** No long-haul trucks, no flights, no weeks in cold storage.
  Harvested today, eaten today.
- **Far less water and land.** Closed-loop indoor growing recirculates its water and stacks crops
  vertically, all year round, whatever the weather.

### 🍽️ Free food for local people

Every resident near a Simpo Grow site has meal credits on their phone. They top up
automatically, all the time. There is nothing to buy and nothing to earn. When you are
hungry, open the app, order a meal, and a robot delivers it to your home.

Credits are a fair way to share out the food there is, not money. They cannot be bought,
sold or passed on, and a balance stops growing once it holds a few days' worth, so nobody
can hoard them.

### 🤝 Everybody wins

- **Residents** eat fresh, healthy food for free.
- **Data centres** turn a waste problem into something their neighbours love.
- **Communities** get food security that does not depend on distant supply chains.
- **The planet** gets lower emissions, less waste and more land left to nature.

## Build your own

Simpo Grow is fully open source. The software, the 3D models of every part, the electronics and
the build instructions are all published in this repository as they are developed, so anyone can
build a greenhouse of their own, from a single shelf at home to a full site beside a data centre.

> **Project status:** we are just getting started. The control software, a simulator, the
> meal credit and ordering app, and a first parts list and firmware for a prototype shelf exist
> today. Nothing has been built in hardware yet; robot software and build guides are on the
> way. See the
> [roadmap](docs/architecture.md#roadmap). This is the perfect moment to get involved and shape
> the project.

## Join us

Have an idea? Found a better way to do something? Written some code, designed a part, or grown
something amazing? Share it.

- **Suggest ideas** and report problems in [Issues](../../issues).
- **Send your own code, models and docs** as a pull request. Good contributions are merged and
  become part of the system for everyone.

No single company or country can fix the food system alone. But together, improving this one
shared design step by step, we can change the world and feed the hungry.

**Let's grow.** 🌱

---

## How it works

Plants are grown in automated grow units, harvested and prepared into meals by robots, and the
waste is recycled into nutrients. Residents order with their meal credits and delivery robots bring
the food home. The main language is Python. Architecture and roadmap:
[docs/architecture.md](docs/architecture.md). How a full-size site beside a data centre could
look: [docs/site-concept.md](docs/site-concept.md). A first coarse run of a
whole site through a year, with the crop study, the kitchen plan and rough costs:
[docs/site-simulation.md](docs/site-simulation.md), [docs/crops.md](docs/crops.md),
[docs/kitchen.md](docs/kitchen.md), [docs/costs.md](docs/costs.md). How much of the system the robots
could put together themselves: [docs/self-assembly.md](docs/self-assembly.md). How two cranes
can serve four aisles: [docs/transfer-car.md](docs/transfer-car.md). How harvest and seedlings
move between the buildings: [docs/logistics.md](docs/logistics.md). Why meal credits are made and
unmade and not recirculated: [docs/credits.md](docs/credits.md). Which authorities, permits and
taxes the plan meets in Finland: [docs/regulation.md](docs/regulation.md). The plan for a first
pilot with one shelf: [docs/pilot.md](docs/pilot.md).

## Layout

| Directory | Contents | Status |
|---|---|---|
| `core/` | Shared data models and MQTT topics (`simpo_core`) | First version |
| `services/controller/` | Grow unit control logic (`simpo_controller`) | First version |
| `services/api/` | HTTP API, operator dashboard and resident app (`simpo_api`) | First version |
| `sim/` | Simulated grow unit (`simpo_sim`) | First version |
| `dev/` | Whole system in one process for local development (`simpo_dev`) | First version |
| `services/ledger/` | Meal credit ledger (`simpo_ledger`) | First version |
| `services/orders/` | Residents, menu and food orders (`simpo_orders`) | First version |
| `site/` | One coarse year of a whole site: heat, light, crops, kitchen, delivery and first costs (`simpo_site`) | Rough estimates only |
| `firmware/` | Grow unit firmware (MicroPython, ESP32) | First version, untested on hardware |
| `robotics/` | Robot software: drive logic for the Carrier base, lift logic and tipping estimates for the Lifter, arm reach and pot handling for the Tender, rail driving and crop scanning for the rail trolley, rule checks, heat estimates and handover for the delivery rover, each with a simulator; and floor-use and crane-time estimates for the rack module | Started, simulation only |
| `hardware/` | Prototype shelf: parts list, drawings, wiring and 3D model | Started |
| `infra/` | MQTT broker for development; deployment is planned | Started |

## Development

You need [uv](https://docs.astral.sh/uv/).

```sh
uv sync               # install dependencies and workspace packages
uv run pytest         # tests
uv run ruff check .   # lint
uv run ruff format .  # format
```

### Try it

```sh
uv run simpo-dev
```

This starts an MQTT broker, the controller, the API and a simulated grow unit in one process,
and prints two links:

- **Operator dashboard** at <http://127.0.0.1:8000>. The unit lives through a winter day every
  five minutes while the controller keeps it warm, and the dashboard follows along live.
- **Resident app** at `/app/`, signed in as a demo resident. Watch the credits top up, order a
  meal, and follow it to the door. A stand-in for the kitchen and robots moves each order to
  the next stage every few seconds.

To run the pieces separately against a real broker:

```sh
docker compose -f infra/docker-compose.yml up   # MQTT broker on localhost:1883
uv run simpo-controller
uv run simpo-api                                # dashboard on http://127.0.0.1:8000
uv run simpo-sim run --speed 5
```

`uv run simpo-sim day` prints one simulated day without any network. Services read the broker
address from `SIMPO_MQTT_HOST` and `SIMPO_MQTT_PORT`.

Run this way, the API starts with no residents and an empty menu. Set `SIMPO_ADMIN_TOKEN` to
enable the admin API, then register a resident and stock the menu:

```sh
export SIMPO_ADMIN_TOKEN=choose-a-long-random-value
uv run simpo-api

curl -X POST localhost:8000/api/admin/residents \
  -H "Authorization: Bearer $SIMPO_ADMIN_TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Aino", "address": "Kasvihuonekatu 1"}'
curl -X PUT localhost:8000/api/admin/menu/tomato-soup \
  -H "Authorization: Bearer $SIMPO_ADMIN_TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Tomato soup", "description": "With basil", "price": 30, "available": 10}'
```

The first call returns the resident's access token once. They sign in at
`/app/#token=<token>` or by typing the token into the app.

All code, comments and documentation are written in English.

## License

[AGPL-3.0](LICENSE)
