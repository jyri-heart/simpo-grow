# Simpo Grow

<p align="center">
  <img src="docs/images/hero.svg" alt="Aerial view at dusk of a data centre surrounded on all sides by glowing greenhouses that run on its waste heat, with a robot delivering food to nearby homes" width="100%">
</p>

**Free, fresh, local food. Grown by robots, warmed by data centres, open to everyone.**

Imagine a greenhouse that never sleeps. Robots sow, tend and harvest. Sensors watch every leaf.
The kitchen turns the harvest into meals, and a robot brings dinner to your door. You pay
nothing, because the system quietly fills your wallet for you.

That is Simpo Grow, and we are building it in the open.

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

Every resident near a Simpo Grow site has a wallet on their phone. Virtual currency accumulates
in it automatically, all the time. There is nothing to buy and nothing to earn. When you are
hungry, open the app, order a meal, and a robot delivers it to your home.

### 🤝 Everybody wins

- **Residents** eat fresh, healthy food for free.
- **Data centres** turn a waste problem into something their neighbours love.
- **Communities** get food security that does not depend on distant supply chains.
- **The planet** gets lower emissions, less waste and more land left to nature.

## Build your own

Simpo Grow is fully open source. The software, the 3D models of every part, the electronics and
the build instructions are all published in this repository as they are developed, so anyone can
build a greenhouse of their own, from a single shelf at home to a full site beside a data centre.

> **Project status:** we are just getting started. The control software and a simulator exist
> today; hardware designs, robot software and build guides are on the way. See the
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
waste is recycled into nutrients. Residents order with their wallet and delivery robots bring
the food home. The main language is Python. Architecture and roadmap:
[docs/architecture.md](docs/architecture.md).

## Layout

| Directory | Contents | Status |
|---|---|---|
| `core/` | Shared data models and MQTT topics (`simpo_core`) | First version |
| `services/controller/` | Grow unit control logic (`simpo_controller`) | First version |
| `sim/` | Simulated grow unit (`simpo_sim`) | First version |
| `services/ledger/` | Virtual currency ledger and wallets | Planned |
| `services/orders/` | Food orders and deliveries | Planned |
| `firmware/` | Microcontroller code (MicroPython, ESP32) | Planned |
| `robotics/` | ROS 2 packages for the robots | Planned |
| `apps/` | Resident app and operator dashboard | Planned |
| `hardware/` | 3D models (CadQuery), schematics, bills of materials | Planned |
| `infra/` | Docker, deployment | Planned |

## Development

You need [uv](https://docs.astral.sh/uv/).

```sh
uv sync               # install dependencies and workspace packages
uv run pytest         # tests
uv run ruff check .   # lint
uv run ruff format .  # format
uv run simpo-sim      # simulate one winter day
```

All code, comments and documentation are written in English.

## License

[AGPL-3.0](LICENSE)
