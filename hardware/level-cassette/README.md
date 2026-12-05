# Level cassette

One level of one rack position as a single part: the beams a tray stands on, the lamps for
the tray below, the gutter, and the water and power plugs. The stacker crane carries it on
its forks and sets it on hooks, so the crane can fit out and repair its own rack.

**A first sketch. Not engineered in detail, not built, not tested.**
The idea, the sizing and the open points are in
[docs/self-assembly.md](../../docs/self-assembly.md).

```
uv run --group cad python hardware/level-cassette/model.py   # models/*.glb and *.step
uv run simpo-crane-sim --cassette                            # beam sizing
```

| File | What |
|---|---|
| `models/level-cassette.*` | The cassette alone |
| `models/level-cassette-in-rack.*` | Seated on four upright stubs, with a tray and the crane's forks |
| `images/` | Renders of the two models |
