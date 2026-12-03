# Concept scenes

The four pictures on the project's front page: the robot models placed in surroundings that
show what they are for.

| Scene | What it shows |
|---|---|
| `hall` | A rack module seen from its work cell: racks 12 levels high on both sides of a 1.5 m aisle, the crane on its floor rail and overhead guide rail carrying a tray, and the Tender and a Carrier at the work cell |
| `workcell` | The same hall from inside the work cell: the Tender at a tray the crane has brought down, a Carrier taking lettuce away, and the crane fetching the next tray |
| `glasshouse` | The rail trolley on the pipe rails between two rows of tomatoes, its mast top in the overhead guide rail |
| `doorstep` | The delivery rover at a door at dusk, with the glasshouses and the data centre in the distance |

**These are illustrations, not photographs and not plans.** Nothing in them has been built.
The robots are the concept models from [`../robots/models/`](../robots/models/); the racks,
plants, buildings and lighting exist only in [`scene.html`](scene.html) and were made to
look right, not to be right. Where a picture and a design document disagree, the document
counts.

The hall and the glasshouse do follow the main dimensions of
[the site concept](../../docs/site-concept.md): rack depth, aisle width, level spacing and
hall height in the hall; row spacing, pipe rail and guide rail height in the glasshouse. The
crane in the hall is a sketch drawn in `scene.html`, not a design.

## Photorealistic versions

These renders are meant as the starting point for an image generator that can take a
reference picture. [`prompts.md`](prompts.md) has one prompt per scene and says what to
check in the result before using it.

## Rebuilding them

The scenes are drawn in a browser with three.js, which is loaded from a public CDN, so this
needs a network connection. Rendering uses Playwright with Chromium.

```sh
python3 -m http.server 8765 --directory hardware &
node hardware/scenes/render.js                 # all four, into docs/images/
node hardware/scenes/render.js hall /tmp       # one scene, somewhere else
```

To look around a scene, open
<http://localhost:8765/scenes/scene.html?scene=hall>. To try a camera position, add
`&from=x,y,z&at=x,y,z&fov=degrees`, in metres with z up; the cameras used for the pictures
are the `look(...)` calls in `scene.html`.

If a robot's model changes, rebuild it with `hardware/robots/model.py` and render again.
