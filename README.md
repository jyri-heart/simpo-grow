# Simpo Grow

A fully automated food production system: plants are grown, turned into meals, and the waste is
recycled back into nutrients. Sites are built next to data centres so that waste heat warms the
grow space in winter. Local residents gradually earn a virtual currency, use it to order food
from their phone, and robots deliver the order to their home.

The main language is Python. Architecture and roadmap: [docs/architecture.md](docs/architecture.md).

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
