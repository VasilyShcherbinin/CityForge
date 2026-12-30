# Southampton City Centre

[Building comparisons](../../runs/centre/index.html) | [District CSV](../../runs/centre/buildings.csv) | [City audit](../../runs/quality/SurveyCentre06/index.html) | [Verification record](../../runs/centre/SurveyCentre06/verified.json)

## Scope

This study uses the existing Centre group from [area_views.py](../../scripts/unreal/area_views.py). The centroid of the recorded outline must have east coordinate from -1315 inclusive to -720 exclusive and north coordinate at least 680 metres. The extent ends at the v2 data boundary. The study includes East Street, Bargate, Above Bar, Westquay, the Civic Centre, the Solent campus and the northern shop terraces. The boundaries are production choices. Nearby Old Town, Central Station, Chapel and St Mary's have separate groups.

SurveyAreas03 supplies the drivable October scene. The latest building register before this revision was SurveyFronts01. Of 246 City Centre IDs, 12 started at B and 234 at C. Some IDs describe overhead structures or parts of the same building. The 4,732 city records outside this group are checked for equality with the parent. The ordering of the 246 IDs is pinned in centre_views.py because local camera numbers are also used for design overrides.

## SurveyCentre06 results

All 246 records now carry a provisional B grade, up from 12. Of the 246, 196 pass the roof check and 50 still need investigation. For a street-level review, start with the 43 aerial assessments and the 123 group assessments. The [district gallery](../../runs/centre/index.html) links each decision to its reference and paired Unreal renders.

The saved and reopened level has 273,604 new triangles and 983 retired triangles across the district. The build verifies 18 files and 246 camera pairs. All 16 standalone driving checks and 96 project tests in tests/ocean passed. The gallery test decoded all 492 images and verified the configured source links against the register. The citywide totals are 85 Photographically Matched, 519 Recognisable, 4,364 Approximate and 10 D records.

## Evidence and decisions

The [south](south.json), [middle](mid.json) and [north](north.json) registers contain 82 OSM IDs each. Each record links its reference, describes the visible features and records uncertainties. Sources were reviewed on 30 December 2026. Capture dates are given where known. Unknown dates, older tenants, projected designs and hidden returns limit the assessment. Imagery linked from the registers retains the rights and credits of its authors. No external photographs, signs, logo artwork or fonts ship with the code. Store lettering uses Blender's built-in font and a mixture of mapped and photographed names.

* 80 direct references show the building or its identifiable exterior.
* 123 group references show a row, adjoining frontage or shared building.
* 43 aerial references support the position and massing. Most architectural openings and finishes in these cases are inferred.

There are 137 distinct primary URLs. See also [rail-side structure, Broadcasting House and campus findings](rail-campus.md). Kaplan shares the Broadcasting House exterior. Two IDs cover the clock tower. Coffee and Bangerz each have overlapping map volumes, so each shop gets a single frontage.

The three **-check.json** files record observations from the first Unreal trial, including failures. The **-final.json** files are the individual SurveyCentre03 judgements. [Follow-up decisions](followup.json) supersede individual entries after the later modelling and camera corrections. The gallery shows the effective decision. Each site has its own inspection viewpoint. The paired views use identical poses between levels. Photographs were used for fitting and evaluation. They do not necessarily share the virtual cameras' focal lengths or locations.

B is the provisional Recognisable grade used in Ocean Village. The identifiable subject can be the building, a repeated terrace, a shared exterior or an aerial mass. A recognisable building can still have wrong roof heights. No Photographically Matched or Photorealistic grade is assigned here. The source notes retain both visible and unresolved characteristics. The C176, C228 and C240 aerial judgements particularly need additional street photography. Each has a low median roof error but more than a quarter of roof samples differ by over 3 m.

## Geometry and survey

The study reuses the [Southampton map and elevation inputs](../ocean-village/README.md). Coordinates are metres east, north and up relative to British National Grid 442960, 110840. Heights are metres ODN. The GLB uses east/up/south, the FBX export uses centimetres and Unreal mirrors the north axis. The v2 report, model, original map and terrain inputs are checked by roof_compare.verified. No existing OSM boundary or source FBX is edited.

There are new mesh faces at 222 IDs. The remaining 24 use existing or shared geometry. The exporter builds a separate elevation layer on measured wall axes. It samples the terrain at shop doors and uses the existing masonry, glass, paint and stone materials. The additional glass UVs drive the room shader. Twenty-three higher street volumes follow local surface cross-sections. Special cases include the Guildhall portico, the projecting Quilter glazing, the telephone exchange, the twin gables on Palmerston Road and Forest View. Street fittings and hidden elevations remain interpretive. Thin projections, balcony details, exact window divisions, interior depth and roof plant still vary in quality.

The bridge, car wash, canopy and shelter replace solid buildings. Superseded balconies, roof triangles and a fence across a retail entrance are removed by exact vertex and winding matches. Rewritten chunks retain the attributes of untouched triangles. Four triangles already missing from two parent Unreal meshes are accounted for separately. New mesh counts are checked on import and reload. The grid changes are confined to the Harbour Parade underpass, the entrance gap and Guildhall steps. Survey elevations remain byte-identical. The 16 installed driving tests exercise the existing standard route. The City Centre captures are editor renders.

[Roof measurements](../../runs/centre/roofs.json) use valid one metre surface cells and the highest indexed geometry at each location. Eight Survey03 replacements supersede their v2 faces. The default footprint inset is 1.5 m with the small-site fallbacks in roof_compare. The screen requires eight hits, at least 90% coverage, median absolute error up to 2 m and no more than 25% over 3 m. Measurements compare to the same survey used for modelling. They exclude separately generated street scenery and are an internal check. The city audit preserves original v2 metrics. Choose **City Centre roof review** or read the district CSV for current measurements.

## Replay

Use the prepared Windows workspace with Unreal Engine 5.9, the local v2 release, the October [district parent](../../docs/SOUTHAMPTON_AREAS.md), the SurveyFronts01 quality register, the prior Survey03 and Urban inputs, both Python environments and the project's existing Playwright installation. Build a fresh suffix from the repository root. The review and generated mesh staging paths hold the most recent run.

~~~powershell
$level = 'SurveyCentre07'
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_centre.ps1 -Level $level
node scripts/audit/test_centre.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
~~~

Use -Recapture only with the matching staged geometry and existing level. Use -ReuseBefore only for unchanged poses and the same parent. Each comparison pass starts a fresh editor. The desktop installers back up the previous shortcuts in the level's run directory. The source register, observations, generator and tests are tracked. Captures, downloaded references, exported meshes, drive grids and Unreal packages remain local.
