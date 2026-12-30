# StreetLife · Unreal 5.9

Open **/Game/CityForge/StreetLife/L_StreetLife** in SouthamptonMap. Pilot **View_Terminus** for the reflective street, **View_OceanWay** for oncoming cars, **View_PearTree** for foliage or **View_Basin** for water. [Compare 15 shared poses locally](unreal-review.html#street). Three new views are OceanWay, Canute and Terrace.

For the later Canute Road reconstruction, land-cover corrections and 25 matched viewpoints, see [CityDetail](UNREAL_DISTRICT.md). The current StreetLife review command adds seven temporary survey cameras to the original eighteen without resaving this map.

## What changed

The new level derives from ClearDay and keeps its buildings, terrain, water geometry and cameras. In this level only, the five garden chunks are replaced with hierarchical instances at all 7,008 original trunk locations. Four variants combine tapered branching with 15,120 individual leaf faces per tree. Only the new tree geometry uses Nanite with area preservation. The new foliage material uses two-sided subsurface shading.

The generator derives indicative double yellow lines, broken white centre lines, kerb strips and drain markers from the study road network. It samples the existing terrain and uses left-side driving conventions. Each rigid car uses a slope estimate across the wheels. The level contains six vehicle designs and colour combinations, ten adult pedestrian variants and a tapered streetlamp. These are original procedural meshes. Traffic, people and lamps are static. There are no paid assets, independently surveyed parking restrictions, traffic simulation, working lamps or close-up character rigs. Treat road labels, street furniture and population as visualization. Inspect kerb joins on curves and contacts near entrances, slopes and crossings before relying on any one location.

The new sky uses the engine volumetric clouds. A world-space packed texture drives road roughness, damp albedo and paint wear. The water combines two animated normals. Reflective glass remains opaque. Surface modulation adds texture to stone and grass. Lumen reflection quality is set to 3 and scene lighting and final gather quality to 2. The wetness pattern depicts a passing shower and is independent of runoff or drainage. Interiors, distant skyline edges, occasional overly dark shade and repeated materials still limit realism.

## Validation

In the reopened editor, 56 new FBX meshes supplied 7 road chunks and 49 instanced components. The map audit checks that every expected component has its mesh, material and instance count. In the live SouthamptonMap project, MCP confirmed 7,008 trees, 952 cars, 1,370 people and 638 streetlamps. Multipart vehicles and trees are counted once per transform. The installed addition contains 83 packages. UE map check returned zero errors and warnings. The renderer still issues the non-Nanite VSM marking queue warning at load. No production frame-rate guarantee follows from stationary offscreen captures.

The local review includes 18 1920 × 1080 stills under unreal/CityForge/Saved/Review/StreetLife. All 45 pairs across the 15 shared cameras and three references decoded successfully. The four 120-frame CSV profiles for this pass ran in the order Terminus, Marina, Centre, Victoria. Median frame times were 8.33, 8.33, 8.42 and 8.34 ms, with peak local GPU memory of 2,973, 3,040, 3,039 and 3,040 MB respectively. These are capped editor measurements with screenshots taken separately. For the default replay order use profile_summary.py as in the [original replay](UNREAL_REPLAY.md).

## Rebuild on Windows

First follow the [base workflow](UNREAL_REPLAY.md) through ClearDay. Work from the repository root. The main environment uses Python 3.12. The separate Blender 5.3.1 wheel needs Python 3.13. Use new StreetInputs, StreetAssets and StreetLife destinations for a changed generator. The importer can resume a partial run using existing assets and does not replace them automatically.

```powershell
$env:PYTHONUTF8 = '1'
uv sync --locked --python 3.12
uv venv --no-project --python 3.13 runs/street-venv
$blender = 'runs/street-venv/Scripts/python.exe'
uv pip install --python $blender bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
.venv/Scripts/python.exe scripts/unreal/street_layout.py
& $blender scripts/unreal/street_surfaces.py
& $blender scripts/unreal/street_export.py
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 -Map StreetLife -Build
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run.ps1 -Map StreetLife
```

Stop on any failed step. The layout reader expects the original v2 garden FBX buffers in centimetres. The baseline scene uses British National Grid E442960 N110840. Only the UE transform changes north to negative Y. The batch editor uses a process-only preference to prevent a second MCP listener. For a target with the three base levels already installed and no street folders, run the following command once.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_levels.ps1 -StreetOnly -Project "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
```

The installer checks copied packages by SHA-256. Existing maps are never overwritten. Keep StreetAssets and StreetLife with Southampton and ClearDay. The source repository excludes generated assets and captures.

Map © OpenStreetMap contributors (ODbL). Elevation © Environment Agency 2022 (OGL v3). Retain the [original study credits](../studies/ocean-village/README.md#credits-for-the-model-and-rendered-views).
