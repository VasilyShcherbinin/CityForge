# Southampton in Unreal Engine 5.9

30 December 2026 · local Windows integration · southampton-ue-v2 at 3ee2d4b

Open [the comparison slider](unreal-review.html) locally after capture. Choose one of 15 cameras and switch the left side between the browser and Unreal baseline. Use the [landmark guide](UNREAL_EVIDENCE.md) for the evidence behind each model. [Replay instructions](UNREAL_REPLAY.md) cover the source project and transfer into SouthamptonMap.

## Result and integrity

UE 5.9.0 CL 61469031 ran the legacy FBX path with Python 3.13.17 and Editor Scripting Utilities. Both plugins were already enabled. The release was prepared for 5.6. UE 5.9 accepted the two original build calls. The additional cinematic script uses the current_focal_length property because the C++ setter was unavailable in the Python binding.

| Saved level | Static meshes | Source triangles | Reopened LOD 0 | Maps used | Cameras |
|---|---:|---:|---:|---:|---:|
| Marina | 20 | 987,568 | 987,568 | 6 | 5 |
| Southampton | 49 | 4,284,898 | 4,284,888 | 7 | 15 |
| ClearDay | 49 | 4,284,898 | 4,284,888 | 7 + 7 normals | 15 |

The marina and full import took about 62 and 84 seconds inside the editor, excluding startup. We reopened maps in new processes. All imported mesh bounds passed the 2 cm check. All actors retained zero location and rotation, unit scale, the expected mesh and role material, one slot, UV0 and vertex colours. The pilot has no ashlar surfaces. The full release declares 4,978 building IDs. Its meshes combine many buildings, so these tests cannot confirm every ID individually.

Ten triangles are absent from UE LOD 0. Outer asphalt 00 lost four, grass 00 one, plain 01 one, plain 02 three and stone 00 one. A diagnostic cast of raw FBX centimetres to float32 found two coincident-edge triangles in the affected asphalt and plain 02 chunks. This does not identify the exact rejected triangles. The FBX log also reports near-zero normals, tangents and binormals. Inspect the original triangles before changing cleanup thresholds. The source data remains byte-identical.

## Lighting and geometry decisions

ClearDay is a separate map referencing the same base meshes. It uses DX12 SM6, Lumen, virtual shadows, a 55,000 lux directional light from the southeast, sky capture at intensity 2.1, increased atmospheric Mie scattering and a fixed 12.65 EV100 exposure target. This is an illustrative clear morning without a date-specific sun calibration. The first daylight trial left shaded walls too dark. Sky fill and a change in sun angle improved the hotel. Several north-facing views still need fill.

The material pass adds generated tangent normals for brick, buff, ashlar, tile, stone and asphalt. The original brick repeat covers 16 courses in 1.2 m, equivalent to 75 cm per ten courses. This is a source-scale check. Mortar, wear and reflectance still need close-range calibration. Glazing retains an opaque tinted surface with roughness 0.14. Water uses a dark dielectric surface with animated ripples. Neither shader models transmission. Water height and shore geometry are unchanged.

A trial with Nanite copies of 13 garden, grass and ground meshes produced conspicuous breaks around the waterfront and did not clear the virtual shadow marking queue warning. The accepted level keeps conventional static meshes. The VSM warning occurs at load. Test smaller spatial chunks before switching those layers back to Nanite. Earlier Daylight and Morning maps are local experiments excluded from installation.

## Matched views

The [comparison](unreal-review.html) uses fixed UE poses for both renderers and the same 16:9 crop. The browser reference script bypasses the viewer's responsive framing and terrain adjustments. These images give a cross-renderer check of shared geometry. They cannot establish independent architectural accuracy.

| Camera | Observation and remaining uncertainty |
|---|---|
| Marina, Basin | Quays, tower, sails and foreground boats line up. The horizon exposes the survey cut. The water is less cyan and more reflective in ClearDay. Reflections show grain. No gross boat or quay offset is visible. |
| Hotel | Terrace bands and rounded platform read clearly in the new light. Glazing is still a dark shell. Boat decks are simplified. |
| Portcullis | Three glazed rows above the screen are visible. The tree overlaps the front and the north-facing base is very dark. Door detail needs another angle. |
| Terminus | Arches and the opposite terrace align. The new sun moves the heavy shadow from glazing to brick. The oblique view cannot verify every bay or threshold. |
| SouthWestern | Rounded façade, dormers and arches follow the reference. Flat road and pavement edges and very uniform walls still read as procedural. |
| SolentSky | Compared with the registered Saltmarsh Road photo. The vault and horizontal panels are present, but the top is clipped at 57 degrees. Upper glazing is too opaque and the smooth return panel is missing in the source model. |
| StMarys | Tower and spire are present with the nave behind. Aerial resolution is insufficient for the bell openings. |
| Stadium, StadiumEast | The opening, pitch, east bracing and lettering are present. The bright cladding loses detail and the forecourt remains sparse. |
| Tudor | Timber grid, gables and panes are visible. The right gable is cropped. The pavement lacks kerb definition. |
| Wyndham | The stepped galleries and supports are visible. The tree obscures the left foreground. The courtyard was not independently checked. |
| Victoria | Flame Grill and adjacent fronts follow the street slope. The crop does not establish all entrances or all 78 repaired façades. |
| PearTree | Bellcote and pitched roof agree in silhouette. Trees are faceted and the west face is deeply shaded. |

## Performance and limitations

Windows, i7-14700K, 32 GB RAM, RTX 4090 with 24,564 MiB, driver 616.92. C and D had approximately 661 and 531 GiB free at setup. Local tools included Git 2.44, Python 3.14, Anaconda with NumPy 1.26.4 and Pillow 10.4, Node 22.20 and Visual Studio 2022 Community. Blender was absent from PATH. No source geometry regeneration was required.

Each sample used 120 frames of Unreal CSV profiling after a two-second view settle in the offscreen CityForge editor. The window request was 1600 × 1000. Screenshots were separate 1920 × 1080 high-resolution passes. Values below are baseline / ClearDay. The original baseline used DX12 SM5. ClearDay used SM6. This comparison includes renderer changes.

| View | Median frame ms | p95 frame ms | Median GPU ms | Peak local GPU memory MB |
|---|---:|---:|---:|---:|
| Marina | 8.33 / 8.33 | 8.34 / 8.34 | 1.12 / 1.20 | 1230 / 2335 |
| Centre | 8.33 / 8.33 | 8.34 / 8.34 | 0.45 / 0.75 | 1305 / 2368 |
| Terminus | 8.33 / 8.33 | 8.34 / 8.34 | 0.74 / 0.71 | 1310 / 2368 |
| Victoria | 8.33 / 8.33 | 8.34 / 8.34 | 1.15 / 1.16 | 1310 / 2368 |

The editor tick was effectively capped near 120 Hz and a stationary offscreen viewport can skip draws. These numbers do not predict gameplay FPS, sustained 1080p throughput or memory in SouthamptonMap with hardware ray tracing. Profile an uncapped moving standalone camera before making a performance commitment.

The SouthamptonMap transfer verified 135 packages by SHA-256. MCP confirmed 20, 49 and 49 meshes when opening the three levels. Some background editor screenshot jobs finished during map changes and captured sky or compiling materials. We excluded these from the comparison and checked the loaded full baseline and ClearDay using completed live captures. The flight uses a 27 mm CineCamera and 192 independent screenshot passes. It has no temporal supersampling. Water animation uses editor time and may vary between runs.

The next visual priorities are better tree silhouettes, surveyed kerbs and markings, window recesses with interior depth, weathering at real drainage points and anti-aliasing tests in Movie Render Queue. Architectural proportions should be checked with additional photographs before changing the procedural model.

Map © OpenStreetMap contributors (ODbL). Elevation © Environment Agency 2022 (OGL v3). See [credits and evidence](UNREAL_EVIDENCE.md).
