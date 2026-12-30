# Ocean Village water, planting and daylight

[Pass 4](OCEAN_PHOTO.md) now uses this map as its parent. The Pass 3 level is `/Game/CityForge/SurveyTide03/L_SurveyTide03` in SouthamptonMap. [Pass 2](OCEAN_STREETS.md) remains the parent. Buildings, grades, road geometry, driving grid, starting location and controls are unchanged.

[Compare 22 camera positions](../runs/tide/index.html) · [Three matched pairs](../runs/tide/before-after.png) · [Eight-second flythrough](../runs/tide/SurveyTide03/Marina.mp4) · [Package and image checksums](../runs/tide/SurveyTide03/verified.json)

## What to inspect

- **Harbour Hotel, Itchen and Admirals Quay** show clearer changes in wave size between the berth edges and the open water. The first trial had a regular crosshatch at a distance. A second set of travelling waves and a finer, irregular layer broke up the pattern. The shader uses the existing Unreal reflection settings. Hull reflections still show some temporal noise. The simple white boats and identical moorings stand out more clearly.
- **Ocean Way and Pacific Close** show patches of ornamental grasses, perennial planting and shrubs. Planting is inferred and static at the roots. The new leaves move in a gentle wind. Tree shapes and shadows still repeat, and some tree bases remain bare. The existing 7,256 tree instances share revised bark and leaf shading across the map. Whole-tree branches remain static.
- **Skyline and aerial views** show cloud shadows and height-dependent haze. The daylight is an art direction choice. It is not a reconstruction of measured weather on a particular date. The far edge of the captured district is still visible in the aerials.
- The [earlier building study](OCEAN_VILLAGE.md) describes the existing limits on façade accuracy. The pedestrian and parked car instances remain static.

## Geometry and materials

Use the [study map and attribution](../studies/ocean-village/osm/README.md) and [terrain notes](../studies/ocean-village/elevation/README.md). Local east and north in metres use the OSGB origin 442960, 110840. UE converts to centimetres and negates north. The original water mesh remains at 0 m ODN with 439 triangles. It covers the district water, so the new surface also appears beyond the marina. It is opaque and uses animated normals. There are no actual tides, foam, underwater geometry or boat motion.

A generated 2048 × 2048 mask covers 1,024 m centred on the origin. Its channels describe shore distance up to 7 m, shelter from piers and hulls, and illustrative colour variation. The effect fades out before the mask would repeat. The water footprint and the clipped source map differed by 0.202 m² in a symmetric difference check. The bake verifies points on either side of two quay edges and records the hashes of the three source FBXs.

The water shader uses directional gravity wave dispersion, smaller travelling ripples, the original seamless water normal texture and a distance filter. The material keeps the water geometry flat. The sky uses a 46,000 lux directional light, 5800 K colour temperature, 0.72° angular diameter, 0.29 cloud shadow strength and height fog starting at 34 m. The parent sun direction and exposure remain in place. The visibility is deliberately high for building inspection.

The 2,818 new groups comprise 1,716 grass clumps, 711 perennial groups and 391 shrubs. The generator checks existing grass triangles, the land-use map, tree positions, camera clearances and half-metre driving cells. All are decorative, without new solid obstacles. Placement uses illustrative landscape patterns, not individual plant survey records. The reopened map matched all 101 original static mesh names and triangle counts. The instanced component inventory rose from 61 to 64. The saved sky settings persisted and the complete ground file matched the parent byte for byte.

## Measurement

UE 5.9.0 on the RTX 4090 and i7-14700K. An offscreen 1270 × 830 editor viewport panned ±0.6° over 180 frames per camera after warming up. Both runs used the same view settings, with the user's editor also open. The comparison images are 1600 × 1000.

| View | Pass 2 GPU median ms | Pass 3 GPU median ms | Pass 3 frame p95 ms |
|---|---:|---:|---:|
| Canute Road | 4.200 | 4.851 | 8.337 |
| Atlantic Close | 3.902 | 4.516 | 8.338 |
| Admirals Quay | 4.629 | 5.362 | 8.339 |
| Aerial | 3.573 | 4.340 | 8.337 |

Peak local GPU memory went from 4107.4 MB to 4115.2 MB. Median frame time remained near 8.33 ms at the observed pacing limit. The added GPU work is visible in the GPU counters. These samples do not establish full-screen performance or sustained driving speed. Chrome decoded all 44 comparison captures and tested the slider, camera controls and data table. The 92 Ocean Village tests passed. The installer verified all ten files, and the standalone game passed 16 driving checks including the Harbour Parade clearance check. The MP4 decoded at 1920 ? 1080 for eight seconds. Six frames were inspected across the camera path.

## Reproduce

Start from the repository root with [Pass 2 and its inputs](OCEAN_STREETS.md) available in the development project. Retain the v2 FBXs, Urban land-use texture and tree layout, runs/realm camera and placement data, and the ClearDay normal texture. Use the prepared Python and Blender environments, UE 5.9 and the existing local Chrome setup. These commands use a fresh map name.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/run_tide.ps1 -Level SurveyTide04 -WithFlight
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

The wrapper generates the vegetation and mask, builds the separate map, recaptures the two levels, profiles them and publishes the offline viewer. Use `-Recapture` with existing inputs for image and measurement updates. Use `-Editor` to change the engine path. The optional `-WithFlight` flag also captures 192 Unreal frames at 1920 × 1080, then uses the local SteelSeries FFmpeg with NVENC to produce a silent 24 fps MP4. Override its path with `-Encoder`. The capture script feeds a 24 fps clock to the water simulation in a temporary editor session. The camera and water advance by frame number. The editor still drives background cloud and vegetation timing. No material or level changes from the preview session are saved.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyTide04 -CheckDrive
```

Review the results before using `-UpdateShortcut` to run the standalone check and switch maps. The [previous link](../runs/tide/SurveyTide03/Original%20Drive%20Southampton.lnk) launches Pass 2. Copy it back to the desktop as **Drive Southampton.lnk** to revert. Generated packages and review files stay local. Archive runs/tide, Saved/Tide, Saved/Review/Flight and Saved/Profiling/CSV before reusing the comparison workspace.
