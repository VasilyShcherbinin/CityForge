# Three.js rendering

[SurveyTower02](../runs/three/SurveyTower02/index.html), the [city map](../demo/ocean-village/index.html) and [Above Bar Street](../runs/three/index.html) are standalone HTML files. Build them from the repository root with Node 22.20 or newer and `npm ci --prefix demo --ignore-scripts`. On Windows use `npm.cmd` if PowerShell blocks npm.ps1. Once packaged, each file opens offline in a WebGL 2 browser.

## Centre01

[Compare 20 frontages](../runs/three/Centre01/compare.html) · [Open the revised city](../runs/three/Centre01/index.html) · [Review evidence and rebuild](../studies/city-centre/three/README.md)

Centre01 adds 44 street and district cameras to the 49 SurveyTower02 presets. **Compare** opens paired views with camera and lighting held constant. The full 3D file works independently of the gallery. Keep the adjacent comparison file and the before and after folders together to use the gallery offline. Source links need an internet connection.

## SurveyTower02

[Open the full scene](../runs/three/SurveyTower02/index.html) · [Viewer preview](../runs/three/SurveyTower02/viewer.jpg) · [Tower study](../studies/city-centre/tower.md) · [Conversion report](../runs/three/SurveyTower02/conversion.json)

Open the 325 MB HTML file in desktop Chrome. It contains the geometry, materials, reference captures and renderer. Pick a view or press the arrow keys, drag to orbit, scroll to zoom and fly with WASD and Q/E. **Reset** returns to the selected pose. **Save PNG** captures the current frame.

The [packer](../scripts/three/tower.py) matches the recorded SurveyTower02 inventory against staged FBX files. It checks source hashes, triangle counts, instance counts and tree transforms. The scene contains 155 static meshes, 76 instance groups and 37,058 placements, including 10,076 trees. It keeps 9,208,782 source triangles in static geometry, including ten faces discarded by the original importer. Distant foliage and small props use simplified geometry or distance culling. This port covers the visual scene. Vehicle physics, collision and gameplay remain in the original project.

### Materials and Gaussian splats

The [materials](../demo/grove/materials.js) use the cached CC0 limestone, brick, paving and bark scans described below. Shaders distinguish the tower's clock panels, metalwork and weathered roof, and model the glazing and reflections at Westquay. Toggle **Gaussian splats** or adjust the opacity to compare the [clock with splats](../runs/three/SurveyTower02/Dial.png) and [materials alone](../runs/three/SurveyTower02/Dial-materials.png).

The [Gaussian renderer](../demo/grove/splats.js) fits 3D ellipsoids to the geometry using depth and surface normals from Three.js and colour from verified Unreal captures. It rejects depth breaks, sorts the splats by depth and blends them over the meshes. Each preset loads its own coverage. The eight tower presets combine multiple views. Westquay W01–W24 and Grove G01–G12 each use a single matched capture from the corresponding earlier survey. Marina, Hotel, Stadium, Itchen and City use materials alone. Browsers without `EXT_color_buffer_float` also use the material-only view.

The splats preserve lighting from the original renders. No photographic training data or trained model is required. Moving far from a preset can expose gaps or differences in lighting. **Save PLY** exports the active field in east/up/south metres with degree-zero colour, log scales, logit opacity and quaternion rotation. The [Dial example](../runs/three/SurveyTower02/Dial.ply) contains 367,772 splats.

### Rebuild and verify

Use the project's Python environment with the local source files described under [Above Bar Street](#above-bar-street), the full staged city FBX and manifest directories, and the recorded inventories, poses and verified captures in `runs/tower`, `runs/precinct` and `runs/grove`. These ignored inputs include SurveyTower02, SurveyPrecinct03 and SurveyGrove04. The public base GLB alone cannot rebuild this version. No Unreal executable is used.

```powershell
.venv/Scripts/python.exe scripts/three/tower.py --offline
node scripts/three/check_tower.mjs
```

For changes only to JavaScript or the page template, run `node demo/grove/bundle.mjs --tower` instead of repacking the geometry. The browser check uses Chrome and Playwright as described under [Verification](#verification). It renders all 49 presets, tests four material comparisons, validates the exported PLY and saves [verification results](../runs/three/SurveyTower02/verified.json) beside the viewer.

## City map and textures

Use a matching model.glb and report.json from the [Southampton release](https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2/Southampton-GLB.zip) or [rebuild the district](../studies/ocean-village/README.md#rebuild). The commands below use the prepared workspace. Substitute the extracted CityForge directory on another machine.

```sh
node demo/ocean-village/bundle.mjs runs/v2/glb/CityForge
node demo/ocean-village/export-textures.mjs
```

The first command verifies the model checksum and packages the inspector. The second works independently, including in a checkout without city data. An optional directory argument changes the PNG destination from `runs/three/textures`. The viewer generates these tiles in memory and needs no external textures.

[Three.js texture generation](../demo/ocean-village/textures.mjs) uses seeded variations and wrapped height differences. [Material selectors](../demo/ocean-village/surfaces.js) preserve the building indices and linear vertex colours. A shared texture array supplies the surface detail to MeshStandardMaterial. The glass reflects a procedural sky. Water retains the mapped shoreline and planar reflections on supported hardware. **Save GLB** returns the original geometry and colours. The custom shaders are specific to the viewer.

Each entry in [textures.json](../runs/three/textures/textures.json) records the repeat in metres, filenames and file checksums. Import the 512 × 512 PNGs as linear data with repeating UVs. Multiply the original linear colour by twice the modulation sample, use the RGB normal as a tangent-space +Y map, and use the greyscale roughness directly. For a stock Three.js roughnessMap the greyscale value should be present in green. Ten standard brick courses span 0.75 m.

## Above Bar Street

This higher-detail study requires the prepared Southampton workspace. Its 500 × 655 m cut covers Above Bar, Guildhall Square and the western edge of East Park. The public GLB alone lacks the later architecture, tree forms, interiors and camera data. The original [planting study](../studies/city-centre/grove.md) documents the references and assumptions.

```powershell
.venv/Scripts/python.exe scripts/three/grove.py --offline
```

The packer uses NumPy and Pillow from the project environment. It reads the existing pre-import FBX files and manifests from `unreal/CityForge/Data` and `unreal/CityForge/Saved`, including the Urban land-use raster, Centre replacements, Portrait and Grove. It uses the layouts in `runs/realm`, `runs/tide`, `runs/autumn` and `runs/areas`, road maps in `runs/realm/maps`, and `runs/grove/poses.json`. These local inputs are ignored by Git. No saved level, engine Python API or compiled game assets are read. The script checks each used FBX against its source manifest, converts east/north/up centimetres to east/up/south metres and preserves the window and bark coordinates.

Use the cached [brick, limestone and paving scans](../studies/city-centre/benchmark-textures.md) and [plane bark](../studies/city-centre/grove-textures.md). Omit `--offline` to fetch missing scans with their existing checksum checks. This only provisions the scans. The packer stores albedo as JPEG and normal XY plus roughness as lossless RGB PNG. The [Three.js materials](../demo/grove/materials.js) decode colour as sRGB, reverse the DirectX normal Y and sample roughness from blue. The street uses calibrated scan repeats, while the citywide tiles follow the nominal masonry sizes.

Open `runs/three/index.html`. Use the selector or arrow keys for B01–B12, drag to orbit, right-drag to pan, scroll to zoom and use **Save PNG** to capture the canvas. Use `node demo/grove/bundle.mjs` after JavaScript or page edits to repack the existing buffers. Rebuild with Python after source or geometry changes.

The street viewer simplifies foliage beyond 36 m and culls distant props. It uses a local shadow map, sky reflections, approximate blinds and curtains, and transparent shop panes over furnished interiors. Lighting differs from the earlier engine captures. The viewer is for visual inspection. The driving plugin, collisions and gameplay remain separate.

## Verification

```powershell
.venv/Scripts/python.exe -m pytest -q tests/ocean/test_material_pass.py
node scripts/three/check.mjs
```

The first command checks material assignment, geometry preservation and repeatable PNG exports. The optional second command requires the built street viewer, Chrome and the study's Playwright installation (`npm.cmd install --prefix runs/v2 --ignore-scripts playwright-core@1.55.0` if absent). It checks offline loading, shader errors, camera cycling and all twelve PNG downloads at 1600 × 1200. It writes B01.png through B12.png under `runs/three`.

Retain map attribution to [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, and elevation attribution to Environment Agency © 2022, [OGL v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The linked texture studies credit the CC0 scans from Poly Haven and ambientCG.
