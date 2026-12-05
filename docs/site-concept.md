# Site concept: growing next to a data centre

How Simpo Grow could look at full size, built against a data centre. This follows from the
[prototype shelf](../hardware/prototype-shelf/README.md) and answers two questions: how big
is a module at this scale, and how do robots reach plants on many levels.

> **Status: a concept.** Nothing here is engineered, costed or tested. Sizes are planning
> assumptions chosen to make the idea concrete, and every figure derived from them is
> arithmetic, not a measurement. The assumptions live in
> [`hardware/site-concept/dimensions.py`](../hardware/site-concept/dimensions.py).

## The idea in brief

- **Plants grow in standard trays, and the trays move.** Robots stay on the ground in work
  cells; a crane on rails brings each tray to them. No robot climbs between levels.
- **Two kinds of growing space**, because crops differ: stacked rack halls for leafy greens
  and herbs, and a glasshouse for tall fruiting crops.
- **The data centre's heat goes mainly to the glasshouse.** The rack halls make more heat of
  their own than they need.
- **Everything is still built from modules** that run independently, as on the prototype.

## Site layout

![Plan of a data centre with rack halls on two sides, a glasshouse to the south and a service building to the north](../hardware/site-concept/images/site-plan.svg)

| Zone | What happens there | Why it sits there |
|---|---|---|
| Data centre | Produces low-grade heat all year | The centre of the site |
| Rack halls | Leafy greens and herbs in stacked trays under lamps | Need no daylight, so they take the sides without sun |
| Glasshouse | Tomatoes, cucumbers, peppers and strawberries on high wires | Needs daylight and the most heat, so it takes the sunny side |
| Nursery | Seeding, germination, setting seedlings into trays | Next to the rack halls it feeds |
| Kitchen and dispatch | Washing, cooking, packing, loading delivery robots | On the road side |
| Nutrient recovery | Composting and water treatment | Next to the kitchen, where most waste appears |
| Service corridor | Carriers take crates of harvest to the kitchen and seedlings to the halls | Warm and indoors, joining every building; see [logistics.md](logistics.md) |

The example measures about 106 by 95 metres. A real site would follow the data centre's
shape, the plot and the sun.

![3D model of the example site seen from the south](../hardware/site-concept/images/model-site.png)

The same layout as a 3D model, seen from the south: the glasshouse in front, the data centre
behind it with a rack hall on either side, and the service building along the road. Orange
pipes show the heat loop.

## From prototype to site

The prototype's principles carry over. What changes is that plants stop being fixed in place.

| | Prototype shelf | Rack module |
|---|---|---|
| Plants sit in | Channels fixed to the shelf | Trays that are carried around |
| Levels | 2 | 12 |
| Plant sites | 24 | About 20 700 |
| Floor | 0.55 m² | About 140 m² |
| Tier spacing | 50 cm | 50 cm |
| Water | Pumped up, fed to each tier separately, returns by gravity | The same, per rack level |
| Sensors | pH, EC, temperature and level in the reservoir | The same, per irrigation zone |
| Planting and harvest | By hand | By robots in a work cell |
| Reaching the plants | Standing in front of the shelf | A crane brings the tray down |

## Rack module

![Cross-section and side view of a rack module with a stacker crane](../hardware/site-concept/images/rack-module.svg)

![3D model of a rack module with its crane and work cell](../hardware/site-concept/images/model-rack-module.png)

A rack module is two racks facing one narrow aisle, with a crane in the aisle and a work cell
at one end. It is the unit a site is built from: each has its own irrigation, lamps and
controller, and a fault in one does not stop its neighbours. Cranes are shared: a
[transfer car](transfer-car.md) across the back ends of the aisles carries a crane from one
aisle to another, and a hall of four modules has two cranes.

| | |
|---|---|
| Tray | 2.4 × 1.2 m, 72 plant sites |
| Racks | 12 levels, 12 tray positions long, on both sides of the aisle |
| Trays | 288 |
| Plant sites | 20 736 |
| Size | 4.1 × 34 m (about 140 m² of floor), 7.5 m high |
| Growing area | About 830 m², six times the floor it stands on |

**Water.** Each rack position has a fixed spout above the tray's high end and a fixed gutter
under its low end. Nothing is plugged in: water falls from the spout into the tray, runs
along the channels and drips into the gutter. Each level is fed separately and drains by
gravity to a reservoir at floor level, as on the prototype.

**Rough output.** If every site held lettuce on a five-week cycle, one module would yield
about 600 heads a day. The cycle length is an assumption, and real output depends on the crop
mix and on losses.

**How tight, and is one crane enough?** [Rack module estimates](rack-module-estimates.md)
compares this module with taller, deeper and longer ones, and estimates the crane's trip
times. In short: height adds the most plants per floor area, and the work cell, not the
crane, limits how many trays can be handled in a day.

**Rough power.** Lamps for leafy greens typically draw on the order of 100 to 200 W per square
metre of crop. For one module that is roughly 80 to 170 kW while the lamps are on, nearly all
of which becomes heat inside the hall. This drives the heat design below.

## How robots reach the plants

Three ways of moving, each matched to its job.

### 1. In the rack halls: a crane on rails, and the trays come down

Yes, there are rails. In each aisle runs a **stacker crane**: a mast that runs along a rail on the
floor, steadied by a guide rail overhead. A carriage rides up and down the mast and reaches
into the rack with telescopic forks to take or place a tray. One crane serves every level on
both sides of its aisle. This is the same machine automated warehouses use. A crane works
only an hour or two a day in one aisle, so two cranes serve four aisles, moved between them
by a [transfer car](transfer-car.md).

The crane carries trays to the **work cell** at the end of the aisle that opens onto the
service corridor. There, robots at ground
level do the handling: planting seedlings, checking plants with cameras, harvesting, and
sending empty trays to be washed.

![View down the crane aisle of the rack module](../hardware/site-concept/images/model-rack-aisle.png)

Looking down the aisle: the crane's mast on its floor rail, with the carriage holding a tray
it has just taken from the rack on the right.

Why move the trays instead of sending robots up to the plants:

- **Robots stay somewhere dry, bright and easy to service.** Robot arms and cameras are the
  costly and delicate part. On the ground they can be reached, cleaned and repaired without
  working at height.
- **The growing space can be packed tight.** The aisle is 1.5 m wide, just enough for a tray
  1.2 m deep to pass. It only has to fit the crane, not a person or a mobile robot with its
  own batteries and lift, and nothing else ever drives in it.
- **A tray rarely needs to move.** A plant is touched a handful of times in its life, so one
  crane has ample time to serve a whole aisle.
- **Plants are safe if the crane stops.** Water and light are fixed to the rack, so crops keep
  growing while a crane is repaired.

Alternatives considered: robots that climb the racks, mobile robots with lifts, and a
shuttle on every level with an elevator at the aisle end. All of them put more machines into
the wet, humid growing space, and the shuttle system is built for far more movements per
hour than plants need.

### 2. In the glasshouse: the heating pipes are the rails

![Cross-section of glasshouse rows with heating pipes used as rails by a robot trolley, and an overhead guide rail above each path](../hardware/site-concept/images/glasshouse.svg)

Tall crops cannot travel on trays, so here the robot goes to the plant. Between every two
rows, a pair of heating pipes lies just above the floor. Trolleys ride on them, with a lift to
reach the full height of the plants. This "pipe rail" arrangement is standard in modern
glasshouses, where people use it today on harvest trolleys.

It fits this project unusually well: the pipes that carry the data centre's warm water
through the crop are the same pipes the robots drive on. To change rows, a trolley rolls off
the pipes onto a concrete path at the end and drives to the next row on its own wheels.

**A guide rail overhead.** A tall machine on a rail 0.55 m wide is easy to tip: a plant that
catches it or a person who leans on it can be enough. So every path also has a light steel
channel 2.9 m above the floor, open downwards and hung from the roof structure, and every
machine that rides the pipes carries a post with a roller that runs inside it. The channel
carries no weight. It holds the top of the machine, as the guide rail above a rack aisle
holds the crane, so the machine cannot fall over while it is on the pipes. The price is one
more length of steel per path and a thin shadow on the crop. The channel begins where a
trolley has finished climbing onto the pipes; how its roller is led into the mouth of the
channel is not designed. On the concrete path there is no guide, so a trolley crosses it with
everything lowered.

![3D model of a glasshouse bay with crop rows, pipe rails and two trolley robots](../hardware/site-concept/images/model-glasshouse-bay.png)

A bay of five rows as a 3D model. Each path between rows has one loop of pipe: warm water
flows out along the supply pipe (red), turns at the far end and comes back along the return
pipe (orange). Both connect to headers sunk into the edge of the concrete path, so a trolley
can drive across them.

<p>
  <img src="../hardware/site-concept/images/model-glasshouse-row.png" alt="A trolley robot on the pipe rails with its lift raised, reaching into the crop" width="44%">
  <img src="../hardware/site-concept/images/model-glasshouse-path.png" alt="A trolley robot crossing the concrete path beside the pipe headers" width="54%">
</p>

Left, a trolley at work: flanged wheels on the two pipes, a scissor lift raising the platform,
and on it an arm, a camera mast and a crate for the harvest; the dark post behind the
platform reaches the guide channel overhead. Right, a trolley with its lift lowered, crossing
the concrete to the next row.

These site models show the first sketch of the trolley. Its
[detailed design](../hardware/robots/rail-trolley/README.md) has a mast instead of a scissor
lift and, for now, cameras instead of an arm: it photographs the crop and does not harvest.

### 3. Outside: delivery robots on the ground

Delivery robots load at the dispatch dock and travel on paths and pavements. They never enter
the growing spaces, which keeps dirt and pests out.

## Where the data centre's heat goes

The two growing spaces have opposite needs.

- **The glasshouse needs heat**, a great deal of it in a northern winter, and it can use heat
  at low temperature when the pipes have enough surface. This is where most of the waste heat
  belongs.
- **The rack halls have heat to spare.** Their lamps release more heat than the plants need,
  so these halls must be cooled and dried rather than warmed. They use data-centre heat only
  for small jobs, such as warming incoming winter air.

So stacking plants as densely as possible and using as much waste heat as possible pull in
different directions. This concept gives the sunny side to a glasshouse that absorbs the
heat, and uses the remaining sides for dense racks.

Two things need engineering before any of this is sized:

- **Water temperature.** Waste heat from air-cooled servers is only lukewarm, while
  liquid-cooled servers give warmer water. Depending on which the data centre has, a heat pump
  may be needed between the two.
- **Summer.** The data centre makes heat all year and the glasshouse wants little in summer,
  so the data centre still needs its own way to reject heat.

## The path of a plant

```mermaid
flowchart LR
    S[Seed] --> N[Nursery]
    N --> T[Set into a tray<br/>in a work cell]
    T --> R[Rack position<br/>for about five weeks]
    R --> H[Harvest<br/>in a work cell]
    H --> K[Kitchen]
    K --> D[Delivery robot]
    D --> Home[Resident]
    H -- roots and trimmings --> W[Nutrient recovery]
    K -- food waste --> W
    W -- nutrients --> R
    H -- empty tray --> Wash[Tray washing] --> T
```

## What this means for the software

- **A grow unit becomes an irrigation zone**: a set of rack levels sharing a reservoir. The
  existing telemetry, commands and failsafe apply unchanged.
- **Trays need tracking.** Each tray gets an identity, a position, a crop and a planting date.
  This is new, and it is what links growing to the stock the ordering service sells.
- **A scheduler decides tray moves**: what to plant, what to bring down for inspection and
  what to harvest, driven by orders and by what is ripe. This is new.
- **Cranes and conveyors are industrial machines** with their own controllers. The plan is to
  command them through a gateway rather than to write their motion control here.
- **Work-cell robots and glasshouse trolleys** are where the planned ROS 2 work goes.

## 3D models

Both models are written as code in
[`hardware/site-concept/model.py`](../hardware/site-concept/model.py) from the same planning
assumptions as the drawings. Shapes are simplified, and nothing is engineered.

| Model | Shows | Files in `hardware/site-concept/models/` |
|---|---|---|
| Rack module | Racks, trays, lamps, pipes, reservoirs, the crane, and a work cell with two robot arms | `rack-module.glb`, `rack-module.step` |
| Glasshouse bay | Five crop rows with gutters, plants and lamps; pipe rails with supply and return headers; two trolley robots | `glasshouse-bay.glb`, `glasshouse-bay.step` |
| Site | Buildings as simple volumes, with the racks, crop rows and pipe rails visible through the walls | `site.glb`, `site.step` |

To look around them in a browser:

```sh
python3 -m http.server --directory hardware
```

Then open one of:

- <http://localhost:8000/viewer.html?model=site-concept/models/site.glb>
- <http://localhost:8000/viewer.html?model=site-concept/models/rack-module.glb>
- <http://localhost:8000/viewer.html?model=site-concept/models/glasshouse-bay.glb>

The model files are stored with Git LFS, and the viewer needs an internet connection for
three.js.

To rebuild them after changing the assumptions:

```sh
uv run --group cad python hardware/site-concept/model.py
```

## Steps from here

1. **Prototype shelf.** One fixed shelf, to prove the growing loop and the software.
2. **Tray bay.** A few rack positions, three levels high, with trays moved by hand. This tests
   the one thing the prototype cannot: watering through a spout and gutter with nothing
   plugged in.
3. **One aisle.** A short rack module with a crane and a simple work cell.
4. **One hall, and a glasshouse bay with pipe rails,** beside a real source of waste heat.

## Open questions

- How much heat a given data centre can supply, at what temperature, and whether a heat pump
  is needed.
- Tray size and weight, which the crane, the racks and the work cells all depend on.
- How many trays one crane can move per hour, and whether that covers inspection as well as
  planting and harvest.
- Which crops go where, and how many people the mix feeds.
- Hygiene: keeping pests and disease out when trays, robots and air move between zones.
- Fire safety and building rules for a tall, densely packed hall attached to a data centre.
- What the data centre operator requires of a neighbour that shares its heat and its wall.
