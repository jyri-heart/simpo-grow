# Hardware

Designs for the physical parts of Simpo Grow: bills of materials, wiring and, later, 3D models
as code (CadQuery). Binary exports (`.step`, `.stl`, `.3mf`, `.glb`) are stored in Git LFS, see
`.gitattributes`.

- [`prototype-shelf/`](prototype-shelf/README.md): the first physical grow unit, one shelf
  with two growing tiers. Parts list, drawings, build guide, wiring, a 3D model and printable
  parts.
- [`site-concept/`](site-concept/): drawings and 3D models for the full-size
  [site concept](../docs/site-concept.md), generated from planning assumptions.
- [`level-cassette/`](level-cassette/README.md): one rack level as a part the crane can fit
  and replace by itself. 3D model and beam sizing; see
  [docs/self-assembly.md](../docs/self-assembly.md).
- [`robots/`](robots/): drawing and 3D models of the robot family for the
  [robot concept](../docs/robots.md).
- [`scenes/`](scenes/): the concept pictures on the front page, and how to render them again.
- [`robots/carrier/`](robots/carrier/README.md): the Carrier drive base in detail. Parts list,
  printable parts and wiring.
- [`viewer.html`](viewer.html): a browser viewer for the 3D models. Serve this directory with
  `python3 -m http.server --directory hardware` and open `viewer.html`.
