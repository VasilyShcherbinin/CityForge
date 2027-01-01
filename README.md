# CityForge

[Compare 15 street repairs](demo/ocean-village/repairs/index.html) · [Evidence and height checks](studies/ocean-village/repairs.md) · [Local photo audit workflow](scripts/audit/README.md)

CityForge builds an evidence-guided model of Southampton. Three.js generates the surface textures and renders the city in a WebGL 2 browser. The viewers run offline after packaging.

**[City Centre audit](runs/quality/SurveyParade01/index.html)** · [Compare 20 Unreal frontages](runs/parade/SurveyParade01/compare.html) · [SurveyParade01 build notes](studies/city-centre/parade.md)

**[Compare 20 Three.js frontages](runs/three/Centre01/compare.html)** · [Explore the updated city in Three.js](runs/three/Centre01/index.html) · [Photographic review](studies/city-centre/three/README.md)

[Original SurveyTower02 conversion](runs/three/SurveyTower02/index.html) · [Preview the clock tower](runs/three/SurveyTower02/viewer.jpg) · [Build the full scene](docs/THREE.md#surveytower02)

The full local scene includes all 155 static meshes, 76 instance groups and 49 camera positions. Toggle Gaussian splats to compare the detail from matched renders with the underlying Three.js materials. The full build needs the prepared survey workspace.

[Open the city map](demo/ocean-village/index.html) · [Explore Above Bar Street](runs/three/index.html) · [Three.js build guide](docs/THREE.md)

To build from a fresh checkout, extract [Southampton-GLB.zip](https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2/Southampton-GLB.zip) under `runs/preview`. Run these commands from the repository root with Node 22.20 or newer.

```sh
npm ci --prefix demo --ignore-scripts
node demo/ocean-village/bundle.mjs runs/preview/CityForge
node demo/ocean-village/export-textures.mjs
```

Open `demo/ocean-village/index.html` for the map and 96 comparisons. The last command also saves twelve sets of tileable PNG maps under `runs/three/textures`. The [Above Bar study](docs/THREE.md#above-bar-street) uses additional local geometry and texture sources.

[Earlier packaged viewer](https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2/Southampton-Viewer.zip) · [Archived Unreal workflow](docs/UNREAL_HANDOVER.md)

[Window details](studies/ocean-village/home-details.md) · [Landmark changes](studies/ocean-village/landmark-details.md) · [Materials](studies/ocean-village/material-pass.md)

## Southampton · City centre, Ocean Village and St Mary’s

[Terminus Terrace · five comparisons](demo/ocean-village/terminus/index.html) · [Study notes](studies/ocean-village/terminus.md) · [Portcullis Apartments](demo/ocean-village/portcullis/index.html)

[Explore ground elevation](demo/ocean-village/index.html#terrain) · [Terrain data and method](studies/ocean-village/elevation/README.md#city-terrain)

Select land to read the elevation in metres. Use the mountain button to switch between 5 m contours and the 3D city.

[City centre](demo/ocean-village/index.html#centre) · [The Bargate](demo/ocean-village/index.html#bargate) · [Westquay](demo/ocean-village/index.html#westquay) · [IKEA](demo/ocean-village/index.html#ikea)

[Itchen Bridge](demo/ocean-village/index.html#bridge) · [St Mary’s Church](demo/ocean-village/index.html#marys) · [St Mary’s Stadium](demo/ocean-village/index.html#stadium) · [Full map](demo/ocean-village/index.html#plan)

[Canute Chambers](demo/ocean-village/index.html#benchmark/canute) · [Admiral Sir Lucius Curtis](demo/ocean-village/index.html#benchmark/curtis) · [Royal Albert Hotel](demo/ocean-village/index.html#benchmark/royal_albert)

[27-view rebuild tour](demo/ocean-village/index.html#benchmark/moresby) · [National Oceanography Centre](demo/ocean-village/index.html#benchmark/national_oceanography_centre) · [Andes Close](demo/ocean-village/index.html#benchmark/andes) · [Findings and roof proposals](studies/ocean-village/photos/README.md)

[Compare waterfront façades](demo/ocean-village/index.html#way/184359510) · [Admiral’s Quay](demo/ocean-village/admirals.jpg) · [Alexandra Quay](demo/ocean-village/quay.jpg) · [Visual evidence](studies/ocean-village/frontage.md)

[Explore the marina in 3D](demo/ocean-village/index.html) · [Aerial](demo/ocean-village/aerial.png) · [Waterline](demo/ocean-village/harbour.png) · [Sunset](demo/ocean-village/sunset.png) · [Evidence, credits and rebuild](studies/ocean-village/README.md)

[Compare Harbour Lights](demo/ocean-village/index.html#way/53669936) · [Review of the 49 flagged buildings](studies/ocean-village/revision.md) · [Tower render](demo/ocean-village/towers.jpg)

[Review buildings starting at Solent Sky](demo/ocean-village/index.html#way/31861783) · [Museum](demo/ocean-village/museum.png) · [Calshot Spit](demo/ocean-village/exhibit.png) · [Independent checks](studies/ocean-village/audit.md)

![Ocean Village at sunset in Blender Cycles](demo/ocean-village/sunset.png)

[Compare the Civic Centre clock tower](demo/ocean-village/index.html#benchmark/clocktower) · [Façade review](studies/ocean-village/photos/facade-review.md) · [Search the building audit](demo/ocean-village/audit.html) · [Compare The Joiners](demo/ocean-village/index.html#benchmark/joiners) · [Roof measurements and limitations](studies/ocean-village/city-review.md)

The viewer includes 4,978 buildings, 28 mapped pier lines and 245 illustrative boats. Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Elevation © Environment Agency 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## The Bargate · Light study

[Compare the original and rendered views](demo/photography/index.html) · [Overcast](demo/photography/overcast.png) · [Golden hour](demo/photography/golden.png) · [After rain](demo/photography/rain.png) · [Rebuild in Blender](demo/photography/README.md)

![Bargate after rain, Blender Cycles visualisation](demo/photography/rain.png)

The gate is the architectural study below. The surrounding street, vegetation and lighting are illustrative.

## Architecture studio · Southampton

[Open the offline editor](demo/architecture/index.html) · [Fitting, photo evidence and replay](docs/architecture/14-architecture-studio.md) · [North towers](demo/architecture/north.png) · [St Mary’s](demo/architecture/st_marys.png)

![Editable Bargate model](demo/architecture/bargate.png)

Switch between **Architecture** and **LiDAR draft** at the same angle. Use the sliders to change the passage and battlements or the church roof and spire. Inspect individual groups, export a complete GLB or save and reload a set of controls.

## Southampton · automated reconstruction

[Open the offline gallery](demo/reconstruction/index.html) · [Method, results and replay](docs/architecture/13-reconstruction.md) · [St Mary’s draft](demo/reconstruction/st_marys/draft.glb) · [Bargate draft](demo/reconstruction/bargate/draft.glb)

![St Mary’s reconstructed from elevation and footprint evidence](demo/reconstruction/church.png)

Switch between the two landmarks, inspect the one-metre samples and use **Error map** to find the least reliable areas. Both are draft envelopes with solid bases. The authored church below remains unchanged.

## Building studies · v0.2 preview

[Open the offline 3D gallery](demo/gallery/index.html) · [Compiler and measurements](docs/architecture/10-scene-preview.md) · [Southampton evidence](docs/architecture/11-southampton-evidence.md) · [Isolation status](docs/architecture/12-isolation.md)

![Interactive guildhall study](demo/gallery/guildhall.png)

Use **Hide masonry** to inspect the three joined zones, then switch between **St Mary’s** and **LiDAR** to compare the church with the measured site. Each GLB can be downloaded from the viewer. The height grid comes from the Environment Agency. The church remains an authored interpretation. Only trusted examples are enabled.

**[St Mary’s Church, Southampton](studies/st-marys/index.html)** · [Exterior study and sources](studies/st-marys/README.md) · [3D model](studies/st-marys/st-marys.glb)

## Reference building

Open [the standalone demo](demo/index.html) locally in a WebGL browser. Everything is embedded. Drag to orbit, scroll to zoom, or use **Look inside** to lift the storeys and remove the roof. Reset restores measured geometry. The grid, terracotta roof colour, outlines and exploded view are explanatory overlays. The four neutral Blender views show the original building. The GLB is available [separately](demo/asset.glb) with its [semantic sidecar](demo/manifest.json).

![Opening up the reference shell](demo/inside.png)

## What this demonstrates

An approved Python program builds a 12 × 8 × 9 m shell from the synthetic specification. The SDK creates a separate solid for each wall and the roof. Manifold cuts eight window openings and a door through the south facade. There is no glazing, furniture or interior slab. The fixture is synthetic and makes no claims about a real site.

The host measures the worker's triangle data, checks the trusted schedule, validates the GLB with Khronos and reloads each primitive. Verification repeats from saved data without running the authored program. Blender renders the verified file in four orthographic views. Successful runs advance last_valid.json after the image and artifact checks pass. See [measured results](demo/results.json) and the [architecture index](docs/architecture/README.md).

## Reproduce from this checkout

The measured environment is macOS arm64 with uv 0.11.29, CPython 3.12.13, Node 26.5.0, npm and Blender 5.3.1 build 6dba84d904e6 on PATH. Use the editable project installation from the repository root. The worker, validator and demo use repository assets. The runtime uses POSIX file locks.

Provision once with network access if the caches are empty.

```sh
export UV_CACHE_DIR="$PWD/.uv-cache"
export UV_PYTHON_INSTALL_DIR="$PWD/.uv-python"
export npm_config_cache="$PWD/.npm-cache"
uv sync --locked --python 3.12
npm ci --prefix trial --ignore-scripts --no-audit --no-fund
npm ci --prefix demo --ignore-scripts --no-audit --no-fund
```

Build, verify and render offline. Use a fresh run directory for an independent repeat.

```sh
.venv/bin/cityforge build --fixture reference_building --out runs/example
.venv/bin/cityforge verify --run runs/example
.venv/bin/cityforge render --run runs/example
node demo/bundle.mjs runs/example
```

The last command regenerates the demo from the selected completed attempt. It needs the demo dependencies only during packaging. Run `sh scripts/check.sh` with the caches above for the offline lint, unit and integration suite. Integration renders real scenes and injects failures in temporary directories.

## Scope and trust

This milestone accepts only the digest-pinned reference fixture. The worker uses an isolated Python import environment. It has no operating-system sandbox for arbitrary code. The oracle, slot bounds and image checks use the known reference dimensions and south-facing openings. Source updates require review of the digest registry. The signed-off human release and general-purpose viewer are separate milestones.
