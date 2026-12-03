# Concept scenes

The three pictures on the project's front page: the robot models placed in surroundings that
show what they are for.

| Scene | What it shows |
|---|---|
| `hall` | A grow hall with racks of leafy crops: the Tender at a rack, the Lifter raising a tray, a Carrier bringing another |
| `glasshouse` | The rail trolley on the pipe rails between two rows of tomatoes |
| `doorstep` | The delivery rover at a door at dusk, with the glasshouses and the data centre in the distance |

**These are illustrations, not photographs and not plans.** Nothing in them has been built.
The robots are the concept models from [`../robots/models/`](../robots/models/); the racks,
plants, buildings and lighting exist only in [`scene.html`](scene.html) and were made to
look right, not to be right. Where a picture and a design document disagree, the document
counts.

## Rebuilding them

The scenes are drawn in a browser with three.js, which is loaded from a public CDN, so this
needs a network connection. Rendering uses Playwright with Chromium.

```sh
python3 -m http.server 8765 --directory hardware &
node hardware/scenes/render.js                 # all three, into docs/images/
node hardware/scenes/render.js hall /tmp       # one scene, somewhere else
```

To look around a scene, open
<http://localhost:8765/scenes/scene.html?scene=hall>. To try a camera position, add
`&from=x,y,z&at=x,y,z&fov=degrees`, in metres with z up; the cameras used for the pictures
are the `look(...)` calls in `scene.html`.

If a robot's model changes, rebuild it with `hardware/robots/model.py` and render again.
