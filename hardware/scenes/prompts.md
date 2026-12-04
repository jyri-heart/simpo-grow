# Prompts for photorealistic versions of the scenes

The pictures in `docs/images/` are plain 3D renders. To get a photorealistic version, give an
image generator **the render as a reference picture** together with the prompt below. Use a
tool with an "image to image", "reference image" or "edit this image" mode, and keep the
strength low enough that the layout stays the same: the layout is the part that is true to
the design.

No generated picture exists in this repository yet.

## Rules for using a generated picture

1. **Say what it is.** Caption it as a concept picture made with an image generator. Nothing
   in it has been built.
2. **Check it against the render.** Reject a result if any of these changed:
   - the aisle between the racks is wider than one tray;
   - a robot or a person stands in the rack aisle;
   - the crane or the trolley has lost its overhead guide rail;
   - a crane stands anywhere but in an aisle between two racks, on its floor rail;
   - the racks have fewer or more than 12 levels, or the trolley has grown an arm;
   - there are logos, brand names or readable text;
   - there are people. The scenes have none, and invented faces do not belong here.
3. **Keep the render.** Commit the generated picture beside the render, not over it, as
   `scene-<name>-photo.jpg`, so the two can be compared.
4. Check the terms of the generator you use: the picture must be allowed in a public,
   openly licensed repository.

## Common ending for every prompt

> Photorealistic, natural colours, sharp detail, shot on a full-frame camera with a 24 mm
> lens, no people, no text, no logos, no watermarks. Keep the composition, the camera
> position and the proportions of the reference image exactly.

## Hall: `scene-hall.jpg`

> Interior of a modern indoor vertical farm in a tall industrial hall, 7.5 m high. Steel
> racks twelve levels high, each level a white tray 2.4 m long full of green lettuce heads
> under white LED strip lights. The racks stand back to back in pairs with very narrow
> aisles, 1.5 m wide, between them. Every aisle has a single steel rail in the floor and a
> guide rail under the ceiling. Two of the three aisles have an orange automated stacker
> crane with two tall masts on those rails, each carriage at a different height holding one
> tray of lettuce; the third aisle is empty, because the cranes are shared between aisles. In the
> open area in front of the racks, a steel table holds one tray of lettuce at waist height;
> beside it a small wheeled robot, knee high, with an aluminium frame and a thin robot arm
> on a post, tends the plants. A second small wheeled robot carries a crate of lettuce
> across the polished grey concrete floor, which has yellow lane markings. Dark ceiling
> with steel beams, dark grey walls, cool white light spilling from the racks.

## Work cell: `scene-workcell.jpg`

> Close view inside a modern indoor vertical farm, at the open work area in front of very
> tall steel racks filled with white trays of green lettuce under white LED strip lights.
> In the foreground a small wheeled robot, knee high, with an open aluminium frame, black
> rubber wheels and a thin robot arm on a slim post, reaches over a white tray of lettuce
> that stands on a steel table at waist height. To the right a second small wheeled robot
> carries a crate of lettuce across the grey concrete floor with yellow lane markings.
> Behind them, in a very narrow aisle between two racks, an orange automated stacker crane
> on a steel floor rail holds another tray of lettuce on its carriage.

## Glasshouse: `scene-glasshouse.jpg`

> Inside a modern commercial tomato glasshouse, bright diffuse daylight through a glass
> roof with white steel trusses. Two long rows of tall high-wire tomato vines, 4.5 m high,
> growing from white hanging gutters about 1 m above the floor, with trusses of red, orange
> and green tomatoes. Between the rows, on the white floor, a pair of white heating pipes
> forms a narrow rail track. On the track stands a slim robot trolley: a low aluminium
> frame chassis with small orange wheels, and a thin vertical mast 2.5 m tall carrying two
> small cameras with light bars, one facing each row. The top of the mast runs in a narrow
> steel guide channel that hangs from the roof on thin rods, 2.9 m above the floor, and
> continues along the whole row above the track. View along the path at knee height.

## Doorstep: `scene-doorstep.jpg`

> Dusk in a quiet Nordic residential street in early winter, blue hour, warm light from a
> porch lamp and a window. On the paved path in front of a wooden house door waits a small
> delivery robot, knee high: a low aluminium frame on two larger front wheels and two small
> rear casters, carrying a dark grey insulated foam box with a lid, a small light on the
> front and a thin flag pole with an orange pennant. In the distance beyond the houses, a
> row of glasshouses glows warm yellow and a large plain data centre building stands behind
> them. Light snow on the grass, wet paving reflecting the lamp.
