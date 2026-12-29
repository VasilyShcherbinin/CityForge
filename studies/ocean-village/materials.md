# Ocean Village · reusable exterior finishes

The [Cycles renderer](../../demo/ocean-village/render.py) and [offline viewer](../../demo/ocean-village/view.js) apply procedural finishes to the same vertex-coloured GLB. Open a building in **Review in 3D**, choose **Street level**, then orbit to see the changing reflections. **Save GLB** exports the underlying geometry and colours. The shaders run separately. For an editable scene with the Cycles shaders, use the [Blender packing instructions](README.md#rebuild).

## Surface selection

[Shared rules](../../demo/ocean-village/surfaces.json) assign these finishes. A mesh with several finishes may specify a palette for each one in the mixed list. Those entries use the RGB triples passed to `Assembly.put` before its conversion to linear bytes. Each face must have one constant authored colour. Blender allows two bytes of tolerance for colour conversion during import. Mixed groups take precedence over whole-mesh rules. Unrecognised faces retain their original diffuse colour.

| Mesh or suffix | Treatment |
| --- | --- |
| Brick, Masonry, `_brick` | Staggered stretcher courses, varied fired colour and recessed mortar in Cycles |
| Stone, Stonework, `_stone` | Fine aggregate and larger vertical weathering patches |
| Glass, Rails, `_glazing` | Tinted reflective panes with slight surface distortion |
| Balustrades | Translucent rail panels at 22% opacity |
| Roof_tiles | Overlapping visual courses with dark joints |
| Joinery, Frames, Cladding, Terracotta | Subtle finish variation over the modelled panels |

For new geometry, choose a dedicated mesh group wherever possible. The mixed list handles older groups such as the Canute Chambers façade, which already contains individual brick quads, stone lettering panels and windows. The Curtis façade uses 92 mm courses aligned with its existing horizontal joints. Generic brick uses 225 × 75 mm modules. These are visual assumptions. Assignment of an inferred material to a generic building does not count as photographic evidence.

## Rendering and checks

[Cycles nodes](../../demo/ocean-village/surfaces.py) use world positions in metres and the geometric face normal to project masonry. Colour, roughness and bump come from procedural noise and joints. Mortar fades between 18 and 60 metres to reduce distant aliasing. [WebGL shaders](../../demo/ocean-village/surfaces.js) use a one-byte material code per vertex, dominant-axis projection, pixel-footprint filtering and angle-dependent sky reflections. The GLB triangle order and picking ranges are unchanged.

For a visual check, render the same cameras at the same width and sample count before and after a model revision. See the [photo benchmark](photos/README.md#repeat-the-review) for the survey command. Inspect the Canute entrance arches, the upper brickwork and lower rustication of the Curtis, the Royal Albert window surrounds and the Alexandra Quay railings. Verify the matching live views and browser console after a Three.js upgrade because the WebGL implementation extends its Phong shader.

The two renderers approximate the same finishes with different lighting and filtering. Window glass is opaque where rooms are absent. The browser reflects the procedural sky, while Cycles also reflects nearby geometry. Colour variation, runoff patterns and small-scale joints are inferred. They should never be used to confirm construction details or the condition of a real building.
