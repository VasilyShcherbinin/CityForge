# Street material pass

The [shared rules](../../demo/ocean-village/surfaces.json) give both the [browser](../../demo/ocean-village/surfaces.js) and [Cycles](../../demo/ocean-village/surfaces.py) the same nominal sizes in metres. The table shows the module including one joint. These dimensions and the weathering are artistic estimates. They provide no new photographic evidence about a building.

| Finish | Width × height | Joint |
| --- | --- | --- |
| Brick | 225 × 75 mm | 10 mm |
| Curtis buff brick | 225 × 92 mm | 10 mm |
| Roof tile | 265 × 205 mm | 9 mm |
| Stone and town wall blocks | 610 × 305 mm | 12 mm |

Stone trim and paving retain unjointed aggregate. Roads and parking use a separate asphalt finish with finer grain. Small brick and stone bevels affect the light at close range. Horizontal caps suppress the vertical pattern. The viewer projects horizontal courses to the nearest axis or diagonal, limiting foreshortening on vertical walls to about 8%. Cycles uses the geometric tangent. Courses can restart at a corner.

Glazing retains its authored colour behind a clear reflective layer. Cycles uses less metallic backing and a smoother coat. The browser gives a stronger reflection at grazing angles and reduces distortion at distance. Opaque windows still hide buildings without interiors. The viewer reflects the sky and cannot show a building across the street.

## Costs and checks

The viewer keeps one byte per vertex for the finish, with unchanged indices and colours. There are no extra texture downloads, draw passes or reflection probes. Pixel footprint gates fine grain, glass distortion and joint relief. The mobile frame rate has not been measured.

Run `.venv/bin/pytest -q tests/ocean/test_material_pass.py` with the demo dependencies installed for the Three.js checks. Both tests passed. A standalone Chromium smoke test linked the glass and opaque Phong variants. Blender 5.3.1 instantiated the material graphs. These checks do not assess final appearance. Inspect a brick wall obliquely, the old town wall at walking height and a band of glass while orbiting. Check the distant view for flicker at course transitions.
