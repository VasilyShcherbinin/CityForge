# Southampton City Centre

[SurveyParade01 in Unreal](parade.md) · [Updated City Centre audit](../../runs/quality/SurveyParade01/index.html) · [Compare Unreal frontages](../../runs/parade/SurveyParade01/compare.html)

[Compare 20 Above Bar frontages](../../runs/three/Centre01/compare.html) · [Explore in Three.js](../../runs/three/Centre01/index.html) · [Reference photos and findings](three/README.md) · [Three.js quality map](../../runs/quality/ThreeCentre01/index.html)

See the [Civic Centre tower correction](tower.md) for the revised silhouette and Havelock Road entrance, [paired renders](../../runs/tower/index.html) and [updated city audit](../../runs/quality/SurveyTower02/index.html).

The [Westquay and City Centre landmark study](precinct.md) includes [photograph comparisons](../../runs/precinct/photos.html), [24 pairs of Unreal captures](../../runs/precinct/index.html) and an [updated building audit](../../runs/quality/SurveyPrecinct03/index.html).

[Building comparisons](../../runs/centre/index.html) | [District CSV](../../runs/centre/buildings.csv) | [City audit](../../runs/quality/SurveyCentre10/index.html) | [Verification record](../../runs/centre/SurveyCentre10/verified.json)

See the [Above Bar Street and Guildhall Square benchmark](benchmark.md) for the subsequent lighting, surface and street furniture study.

The [Phase 2 architectural study](portrait.md) follows the benchmark with ten matched camera pairs and multi-angle photo evidence for the landmark elevations.

See the [Phase 3 planting study](grove.md) for Above Bar trees, Guildhall Square planting and an East Park grass trial.

## Scope

This study uses the existing Centre group from [area_views.py](../../scripts/unreal/area_views.py). The centroid of the recorded outline must have east coordinate from -1315 inclusive to -720 exclusive and north coordinate at least 680 metres. The extent ends at the v2 data boundary. The study includes East Street, Bargate, Above Bar, Westquay, the Civic Centre, the Solent campus and the northern shop terraces. The boundaries are production choices. Nearby Old Town, Central Station, Chapel and St Mary's have separate groups.

SurveyAreas03 supplies the drivable October scene. The latest building register before this revision was SurveyFronts01. Of 246 City Centre IDs, 12 started at B and 234 at C. Some IDs describe overhead structures or parts of the same building. The 4,732 city records outside this group are checked for equality with the parent. The ordering of the 246 IDs is pinned in centre_views.py because local camera numbers are also used for design overrides.

## SurveyCentre10 follow-up

Open the [before and after sheet](../../runs/centre/before-after.png). Compare the [90 selected sites](../../runs/centre/followup.html), [measurements and references](../../runs/centre/followup.csv) and [additional angles](../../runs/centre/angles.html) directly with SurveyCentre06. The [full gallery](../../runs/centre/index.html) retains SurveyAreas03 as its starting point. Search by camera number, address or map ID. The [older gallery](../../runs/centre/archive06.html) remains available in this workspace.

The [starting list](screen06.json) combines 43 aerial assessments with 50 failed roof checks. Three sites occur on both lists. The [decision register](revision.json) covers each of the 90 unique IDs. The original 246 recognition grades are unchanged. These are provisional assessments, with no photographic grade assigned. The follow-up render review used the same October light as the original. Site changes focus on buildings. Trees can still partially hide windows, hedges remain simplified and dark glazing can obscure the interiors. Some signs are historic or stylised. The Asda entrance shows branding on both the canopy and upper fascia. The service side of the sports hall remains a plain mass. The tower records share a view.

The [west](west-research.json), [Above Bar and New Road](highstreet-research.json) and [north](top-research.json) records include the observation, source, limitations and critique of the earlier render. Of the 43 aerial assessments, 20 now have direct photographs and 13 have supporting photographs of a terrace or shared building. This brings the district to 100 direct, 136 group and 10 aerial. The aerial cases are C048, C124, C178, C179, C180, C201, C219, C233, C237 and C243. Their service elevations and openings are inferred. Source images were used for fitting. Older shops and dates do not establish today's tenants.

### Revised geometry

Street frames in [centre_sections.py](../../scripts/unreal/centre_sections.py) measure depth from the registered front. A sequence of roof heights and depth breaks is clipped to the footprint. Rectangular masks define cross wings. Skipping internal wall faces prevents the upper tiers from filling the adjoining lower rooms. Interpreted examples include the East Street extensions, the pier and parapet sequence at 83 to 97 Above Bar, and the lower billboard wall on New Road. Separate generators cover Westquay, Quilter, 140 Above Bar, the park pavilion, the Bluestar kiosk, the Prudential frontage, Park House and the northern shops.

The two Survey03 replacements at C186 and C210 are retired by matching the original per-address face ranges against the stored vertices. Six earlier Survey03 replacements remain. Address ranges for the release meshes are matched by triangle coordinates and winding, keeping the existing foundations except at the overhead structures. Five older raised slabs are removed by address. Five missing faces in three parent Unreal assets predate this build. Both the old and new counts must agree with that same difference. At C127 only the opening between the two piers is released in the driving grid. The previous 113 solid cells no longer block the loading entrance. The terrain floats are unchanged.

### Results

Of the original 50 roof flags, 41 now pass. No passing site failed in the follow-up. This brings the district to 237 of 246 passing. The median of the 50 individual median absolute errors dropped from 1.406 m to 0.413 m. The number of sample cells over 3 m apart fell from 36,663 to 25,580. Larger roofs account for many more cells than small shops.

The saved level contains 423,002 added triangles and 129,412 retired triangles relative to SurveyAreas03. There are 27 verified files. All 98 tests in tests/ocean passed and the standalone SouthamptonMap run passed all 16 checks on its standard driving route. The extra 13 views compare the two City Centre releases at 1440 by 1080. The route does not independently exercise each shop or loading entrance. See [the saved inventory](../../runs/centre/SurveyCentre10/verified.json) and [per-building measurements](../../runs/centre/SurveyCentre10/roofs.json). Unreal Engine 5.9 emitted near-zero tangent warnings on some retained assets. The face and vertex attribute checks do not rule out local shading artefacts.

### Outstanding measurements

The original four thresholds remain in force. An additional check compares the top surface directly to the absolute Environment Agency surface in metres ODN. The original check compares elevations relative to a single building base with the surface above local ground at each cell. The two measurements diverge on slopes. Both use the same input survey as the model. Neither is independent validation.

* C017 Moxy. The [contractor](https://clarkcontracts.com/portfolio/moxy-hotel-southampton/) documents an eight-storey hotel. The [development description](https://innov8ds.co.uk/portfolio/moxy-hotel-southampton-2/) mentions rear parking. The low returns along the back are inconsistent with a solid hotel across the full mapped width. Retain the upper wing until a surveyed footprint distinguishes the two.
* C055 Westquay footbridge. Returns are concentrated on the road below the bridge. Keep clearance beneath the span.
* C103 Westquay North, C169 Asda, C186 Quilter and C245 Solent Sports Complex. The long sections contain distinct levels and sloping terrain. The respective absolute median errors are 0.71, 0.22, 0.32 and 0.28 m. The respective relative median errors are 2.78, 2.59, 2.89 and 2.57 m. Verify the remaining height differences against a different dated survey and construction drawings before altering the upper wings.
* C213 John Hansard Gallery. The [architect](https://czwg.com/projects/community-and-public-use/studio-144/) identifies a passage between two buildings. Ground returns near Guildhall Place need a better boundary around the overhang.
* C214 and C215 refer to the same Civic Centre clock tower. A small inset crosses the shaft and surrounding lower roof. The two records are retained.

### Aerial cross-checks

Esri World Imagery tiles were viewed on 30 December 2026 to inspect roof layout and neighbouring uses. Dates of photography and local providers are unconfirmed. These links cover the [hotel](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175746/260092), [gallery west](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175732/260098), [gallery east](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175732/260099), [tower](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175732/260094), [Quilter](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175735/260094) and [sports hall](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175729/260103). Parallax is particularly visible at the office block and tower. Measurements use the one metre elevation survey.

## SurveyCentre06 results (historical)

All 246 records now carry a provisional B grade, up from 12. Of the 246, 196 pass the roof check and 50 still need investigation. For a street-level review, start with the 43 aerial assessments and the 123 group assessments. The [district gallery](../../runs/centre/index.html) links each decision to its reference and paired Unreal renders.

The saved and reopened level has 273,604 new triangles and 983 retired triangles across the district. The build verifies 18 files and 246 camera pairs. All 16 standalone driving checks and 96 project tests in tests/ocean passed. The gallery test decoded all 492 images and verified the configured source links against the register. The citywide totals are 85 Photographically Matched, 519 Recognisable, 4,364 Approximate and 10 D records.

## Initial evidence and decisions

The [south](south.json), [middle](mid.json) and [north](north.json) registers contain 82 OSM IDs each. Each record links its reference, describes the visible features and records uncertainties. Sources were reviewed on 30 December 2026. Capture dates are given where known. Unknown dates, older tenants, projected designs and hidden returns limit the assessment. Imagery linked from the registers retains the rights and credits of its authors. No external photographs, signs, logo artwork or fonts ship with the code. Store lettering uses Blender's built-in font and a mixture of mapped and photographed names.

* 80 direct references show the building or its identifiable exterior.
* 123 group references show a row, adjoining frontage or shared building.
* 43 aerial references support the position and massing. Most architectural openings and finishes in these cases are inferred.

There are 137 distinct primary URLs. See also [rail-side structure, Broadcasting House and campus findings](rail-campus.md). Kaplan shares the Broadcasting House exterior. Two IDs cover the clock tower. Coffee and Bangerz each have overlapping map volumes, so each shop gets a single frontage.

The three **-check.json** files record observations from the first Unreal trial, including failures. The **-final.json** files are the individual SurveyCentre03 judgements. [Follow-up decisions](followup.json) supersede individual entries after the later modelling and camera corrections. The gallery shows the effective decision. Each site has its own inspection viewpoint. The paired views use identical poses between levels. Photographs were used for fitting and evaluation. They do not necessarily share the virtual cameras' focal lengths or locations.

B is the provisional Recognisable grade used in Ocean Village. The identifiable subject can be the building, a repeated terrace, a shared exterior or an aerial mass. A recognisable building can still have wrong roof heights. No Photographically Matched or Photorealistic grade is assigned here. The source notes retain both visible and unresolved characteristics. The C176, C228 and C240 aerial judgements particularly need additional street photography. Each has a low median roof error but more than a quarter of roof samples differ by over 3 m.

## Initial geometry and survey

The study reuses the [Southampton map and elevation inputs](../ocean-village/README.md). Coordinates are metres east, north and up relative to British National Grid 442960, 110840. Heights are metres ODN. The GLB uses east/up/south, the FBX export uses centimetres and Unreal mirrors the north axis. The v2 report, model, original map and terrain inputs are checked by roof_compare.verified. No existing OSM boundary or source FBX is edited.

There are new mesh faces at 222 IDs. The remaining 24 use existing or shared geometry. The exporter builds a separate elevation layer on measured wall axes. It samples the terrain at shop doors and uses the existing masonry, glass, paint and stone materials. The additional glass UVs drive the room shader. Twenty-three higher street volumes follow local surface cross-sections. Special cases include the Guildhall portico, the projecting Quilter glazing, the telephone exchange, the twin gables on Palmerston Road and Forest View. Street fittings and hidden elevations remain interpretive. Thin projections, balcony details, exact window divisions, interior depth and roof plant still vary in quality.

The bridge, car wash, canopy and shelter replace solid buildings. Superseded balconies, roof triangles and a fence across a retail entrance are removed by exact vertex and winding matches. Rewritten chunks retain the attributes of untouched triangles. Four triangles already missing from two parent Unreal meshes are accounted for separately. New mesh counts are checked on import and reload. The grid changes are confined to the Harbour Parade underpass, the entrance gap and Guildhall steps. Survey elevations remain byte-identical. The 16 installed driving tests exercise the existing standard route. The City Centre captures are editor renders.

[Roof measurements](../../runs/centre/roofs.json) use valid one metre surface cells and the highest indexed geometry at each location. Eight Survey03 replacements supersede their v2 faces. The default footprint inset is 1.5 m with the small-site fallbacks in roof_compare. The screen requires eight hits, at least 90% coverage, median absolute error up to 2 m and no more than 25% over 3 m. Measurements compare to the same survey used for modelling. They exclude separately generated street scenery and are an internal check. The city audit preserves original v2 metrics. Choose **City Centre roof review** or read the district CSV for current measurements.

## Replay

Use the prepared Windows workspace with Unreal Engine 5.9, the local v2 release, the October [district parent](../../docs/SOUTHAMPTON_AREAS.md), the SurveyFronts01 quality register, the prior Survey03 and Urban inputs, both Python environments and the project's existing Playwright installation. Build a fresh suffix from the repository root. The review and generated mesh staging paths hold the most recent run. The follow-up comparisons also require the local SurveyCentre06 level, its verified.json and 246 original PNGs with the same camera poses. To reconstruct that parent from the prepared inputs, run the original build at commit 0790ea1 with the name SurveyCentre06 in a separate workspace and retain those outputs.

~~~powershell
$level = 'SurveyCentre11'
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_centre.ps1 -Level $level
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_centre.ps1 -Level $level -AnglesOnly
node scripts/audit/test_centre.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
~~~

Use -Recapture only with the matching staged geometry and existing level. Use -ReuseBefore only for unchanged poses and the same parent. Each comparison pass starts a fresh editor. The desktop installers back up the previous shortcuts in the level's run directory. The source register, observations, generator and tests are tracked. Captures, downloaded references, exported meshes, drive grids and Unreal packages remain local.
