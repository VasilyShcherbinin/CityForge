# Ocean Village · Southampton

[Explore in 3D](../../demo/ocean-village/index.html) · [Aerial](../../demo/ocean-village/aerial.png) · [Waterline](../../demo/ocean-village/harbour.png) · [Sunset](../../demo/ocean-village/sunset.png)

Open the local HTML in a WebGL 2 browser. Orbit the district, select one of twelve camera presets or hide the boats to inspect the pontoons. **Save GLB** always exports the full model. Reflections, lighting and wave shading are supplied separately by the viewer and Blender.

## Ground elevation

[Open the elevation map](../../demo/ocean-village/index.html#terrain). Use the mountain button to show the ground with 5 m contours and select land to read the modelled elevation above Ordnance Datum Newlyn (ODN). Toggle back to restore buildings or choose any camera preset. The inspector shows each level building base separately from its height. Save GLB includes the raised terrain in either view. The colour scale is a viewer overlay.

The [terrain model](elevation/README.md#city-terrain) uses 1 m Environment Agency data sampled onto an 8 m mesh. Roads, paths, railway lines, planting and quays follow the slopes. The model simplifies kerbs, individual steps, cuttings and embankments.

## City centre and waterfront

[City centre](../../demo/ocean-village/index.html#centre) · [Bargate](../../demo/ocean-village/index.html#bargate) · [Westquay](../../demo/ocean-village/index.html#westquay) · [IKEA](../../demo/ocean-village/index.html#ikea)

The [city centre models](../../src/cityforge/ocean/centre.py) use the [Bargate architectural study](../../docs/architecture/14-architecture-studio.md) aligned to the southern archways, mapped town wall segments, two Westquay shopping buildings and separate car parks for Westquay and IKEA. Westquay North uses three approximate roof levels and a raised atrium based on the surface grid. [West Quay Road](https://www.geograph.org.uk/photo/1722004) and the [Watermark WestQuay photographs on page 9](https://www.engageliverpool.com/wp-content/uploads/2018/05/Prix-Versailles-2018-Award-Winners.pdf#page=9) informed the store colours and horizontal fins. Entrances, signs, rooftop equipment, parking decks, paving and wall profiles are illustrative.

## St Mary’s and Itchen Bridge

[St Mary’s](../../demo/ocean-village/index.html#marys) · [Stadium](../../demo/ocean-village/index.html#stadium) · [Itchen Bridge](../../demo/ocean-village/index.html#bridge) · [North-up plan](../../demo/ocean-village/index.html#plan)

The [expanded map](osm/itchen.geojson) covers 3.44 × 2.06 km and both riverbanks. It adds 4,672 buildings to the 306-building marina study. Both stages use the same horizontal origin. The combined stage places buildings on terrain after checking their roof heights. The [extension](../../src/cityforge/ocean/itchen.py) retains 291 marina buildings, replaces 15 generic envelopes, keeps the berths and boats, replaces the landscape and adds railway lines. Archived comparison renders retain their original level ground and camera poses.

The [church model](../st-marys/README.md) is aligned to the west front. The stadium uses the mapped roof opening and pitch, with illustrative seating and roof trusses. The [city review](city-review.md) records height sources, individual studies and inferred façades. Trees and road widths are illustrative. The bridge follows the A3025 centreline and 81 surface samples, median filtered in ODN. The two ramps meet the terrain at their outer ends. Pier spacing, girder depth, rails and lamps are estimates. Other road crossings are simplified.

The [building audit](../../demo/ocean-village/audit.html) links all 4,978 measurements directly to the inspector. The review export keeps the 291 unchanged marina records with their original checksum for the benchmark command. The 15 replacements and 4,672 additional buildings sit under `district` with the full GLB checksum. The [source notes](osm/README.md#extended-map) cover projection, elevation and licences.

## Review a building

[Photo verification and sources](photos/facade-review.md) · [Clock tower](../../demo/ocean-village/index.html#benchmark/clocktower) · [Palmerston Park](../../demo/ocean-village/index.html#benchmark/bandstand)

The façade review screened all 4,978 footprints. 61 photo-guided revisions and 71 public-use point matches overlap at three sites. Candidate photographs require a manual subject and date check. The earlier city review gives the baseline for these changes.

[Explore 96 rebuild comparisons](../../demo/ocean-village/index.html#benchmark) · [Inspection results and roof proposals](photos/README.md)

[Start with Solent Sky](../../demo/ocean-village/index.html#way/31861783) or click a building. **Review buildings** opens the inspector. Search by name, street, use or map ID. **Next** and **Previous** step through the filtered street sequence. Overview shows the footprint and Street level sets the planned eye and direction. **Lightship** on the museum record shows the separate exhibit. Direct links use the OSM ID after the hash, including relation IDs.

1. **Survey.** [Camera selection](../../src/cityforge/ocean/survey.py) evaluates mapped roads and paths, preferring a clear view and named streets. Street level is 1.65 m above the modelled ground except on tour subjects, which use an estimated comparison pose. Ordering on branched streets is approximate. This sequence is for virtual inspection and may include private roads. After removing the duplicate Royal Albert Hotel area, all 306 planned rays clear other mapped buildings in plan. Even clear rays can encounter vegetation, street furniture or outdated map geometry.
2. **Check.** The [automated comparison](../../src/cityforge/ocean/review.py) samples the highest triangle of each building at in-footprint cell centres. Its data are also used for fitting. The 3 m threshold is a triage choice. The queue flags large differences at more than one quarter of matched samples, limited coverage, incomplete elevations, uncertain sightlines, special uses with generic exteriors, unsupported gables, some mapped height and level conflicts, manual heights and the unconfirmed museum frontage. Of the [49 original cases](revision.md), 28 remain flagged. A new height-per-storey flag at Tagus House brings the marina total to 29. Select **Original 49** for the full set, **Automated flags** for outstanding cases or **Before and after** to compare paired renders. An unflagged roof says little about entrances, windows or materials. See the [independent audit](audit.md) for priorities and limitations.
3. **Compare.** The [Street View link](https://developers.google.com/maps/documentation/urls/get-started#street-view-action) requests the planned location, bearing, pitch and horizontal field of view even after orbiting. Google may snap to another panorama. Check position and date manually. No Google imagery is downloaded, analysed or included. Follow [Google’s imagery guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/). Use independently licensed evidence for modelling.
4. **Record.** Assess the building and write notes. Browser storage is local to this viewer and model checksum. File URL storage support varies. Export reviews before moving or rebuilding the viewer. The JSON includes all IDs, machine flags and roof statistics with your review status and any notes. Use the [benchmark command](photos/README.md#repeat-the-review) to prioritise exported corrections.

The [museum study](museum.md) documents the evidence and inferred details. A [photograph of Calshot Spit](https://commons.wikimedia.org/wiki/File:Former_lightship_%22Calshot_Spit%22_at_Solent_Sky_museum,_Southampton,_England.jpg) informed the hull, beacon and lettering. The exhibit was shifted 0.42 m southeast for cladding clearance. Ocean Way's multi-storey car park now has six open decks. Its height remains flagged. Separate seeds for each building, gardens and berths keep later local edits from changing the rest of the district. This reset changed the earlier illustrative boat count from 256 to 245.

## Evidence and interpretation

- The [projected map](osm/README.md) supplies streets, paths, quays, 28 pier centre lines and a 67,472.72 m² marina. The study selects buildings with centroids on the land mask and treats the lightship as a separate land exhibit and excludes the standalone roof. It uses 306 of the 310 records. The eastern river boundary is approximate. The western display base extends beyond the survey rectangle under three boundary buildings and the outer streets are simplified.
- The [1 m Environment Agency elevation study](elevation/README.md) provides an estimate of roof height above terrain for 300 buildings. Use the 90th percentile of surface minus terrain inside the footprint inset by 1.5 m, reverting to the whole footprint where the inset leaves less than 8 m². Two missing or low estimates use a 6 m fallback. Three podiums close to Moresby and Hawkins use manual estimates because tower returns inflate their heights. See the generated report for the method and value per ID.
- The [campus](noc.md), [cinema](cinema.md) and [tower studies](towers.md) record the geometry and evidence for landmark revisions.
- The [hotel study](hotel.md) uses a purpose-built 109.3 × 19.8 × 23 m exterior with curved terraces. The [marina operator's photographs](https://www.mdlmarinas.co.uk/marinas/mdl-ocean-village-marina/photo-gallery/) informed the tower glazing, brick strips, white framing and boat mix. [Waggers’ panorama](https://commons.wikimedia.org/wiki/File:Ocean_village_panorama.jpg) helped place those details in context. Photographs are visual references only. No photographs are embedded in the GLB.
- The tops of Moresby, Hawkins and Alexandra Quay use estimated setbacks within their mapped envelopes. Most other buildings use procedural windows, balconies and flat or hipped roofs. Floor counts, gardens, trees, lighting, rails, piles and widths are illustrative. Some surfaces intersect or share walls. The floating dock office, interiors, individual shopfronts and distant skyline are omitted.
- The 245 vessels use three hull designs and seeded placement. Buffered hull rectangles clear the shore, mapped piers and previously placed boats. Berths and short finger pontoons are inferred. This is a visual reconstruction with mixed survey dates and no tidal model. It is unsuitable for navigation or dimensional surveys.

## Coordinate frame

Subtract E442960 N110840 m from British National Grid coordinates. Scene construction uses east, north, up. The GLB stores east, up, south in metres. The full map uses metres above ODN. Water is held at 0 m as a visual reference without tide simulation. The standalone marina and archived comparisons retain the original +2.6 m ground plane.

## Rebuild

From the repository root with the existing Python environment and Node packages installed in trial and demo, run

```sh
.venv/bin/python -m cityforge.ocean --out runs/ocean
.venv/bin/python -m cityforge.ocean.itchen runs/ocean --out runs/itchen
.venv/bin/python studies/ocean-village/audit.py runs/itchen
node demo/ocean-village/bundle.mjs runs/itchen
.venv/bin/pytest -q tests/ocean
```

When passed a marina directory directly, the bundler runs the extension automatically under its `waterfront/` subdirectory using `.venv/bin/python` or `$PYTHON`. Pass `--marina-only` to package the original survey in isolation.

The first command builds the marina. The second accepts that verified model and writes the expanded scene to a separate directory. Each exporter writes model.glb and report.json including input and model checksums, geometry counts and validator results. The viewer bundles a compressed copy after checking the checksum. The derived map and rasters are local. Their source notes above cover reprocessing.

For the stills, use Blender 5.3 with the [Poly Haven sky cache](../../demo/photography/assets.json). The fetch step downloads the shared photography assets if missing. Remove --gpu for CPU rendering on systems without Metal. The last command saves an editable scene with the sky packed.

```sh
.venv/bin/python demo/photography/assets.py --fetch
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --gpu --out demo/ocean-village sunset harbour aerial museum exhibit
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --pack sunset
```

## Credits for the model and rendered views

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The [derived database](osm/ocean.geojson) is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Lighting from Poly Haven, CC0. Include attribution with redistributed views and GLBs.
