# Southampton building quality

The [City Centre study](../studies/city-centre/README.md) records 246 provisional Recognisable grades. Open [246 paired views](../runs/centre/index.html) or the [citywide map](../runs/quality/SurveyCentre10/index.html). Use the City Centre filters to find all 246 sites, 10 aerial assessments or 9 outstanding roof checks. The [90 follow-up comparisons](../runs/centre/followup.html) and [additional views](../runs/centre/angles.html) use the previous City Centre build as their baseline.

[Ocean Village](OCEAN_VILLAGE.md) covers the original marina and its approaches in [SurveyVillage03](../runs/quality/SurveyVillage03/index.html#way/185004148). [Compare 78 views](../runs/village/index.html) and inspect the aerial references and eight additional roof judgements separately.

The [64-site follow-up](SURVEY.md) retains the original selection in [Survey03](../runs/quality/Survey03/index.html). [Compare 39 views](../runs/suspects/index.html) or choose **Survey follow-up** in the map to inspect the ten unresolved sites.

The [Canute Road and waterfront revision](QUAY.md) includes [11 paired views](../runs/quay/index.html) and a [Quay03 audit](../runs/quality/Quay03/index.html#way/96921758) that retains the Empress Heights pilot.

The [Empress Heights pilot](EMPRESS_HEIGHTS.md) adds a [separate revised map](../runs/quality/Empress03/index.html#way/31119372). The counts below describe the earlier versions.

Open the [driving map](../runs/quality/drive/index.html) or the [original v2 map](../runs/quality/v2/index.html) locally after generating them. The map works offline. The 3D viewer and paired Unreal renders use existing local files. Street View, OpenStreetMap and external study links require internet access. No street imagery is downloaded by the generator.

## Starting an inspection

1. Choose **Near drive start · 300 m** and **D** to find Empress Heights. Its indexed roof has a median absolute difference of 5.66 m with 1,260 of 1,709 hits differing by over 3 m. The 234 inferred windows come from the additional joinery pass. Neither measurement establishes whether the façade matches today. Check the survey date, massing, podium and roof levels before changing the model.
2. Search for **100 Canute Road** and compare the two maps. Union Castle House has a documented identity error in v2. The driving map uses its replacement. The [CityDetail study](UNREAL_DISTRICT.md) explains why the replacement's full-footprint 0.26 m median and the original inset measurement use different samples.
3. Choose **Unreal comparison views** to see buildings linked to archived StreetLife and CityDetail renders. Several buildings can share a camera. These are prior captures of a neighbourhood. Check what is visible before recording an observation.
4. Select a footprint or list item. Use **3D viewer · v2** for the original mesh. **Street View** requests the planned survey eye and bearing. Check that the panorama actually shows the right address, elevation and date. Press **Record review** to enter a grade, notes and evidence. Include the camera, screenshot path or reference URL and any hidden details. The provisional grade remains visible.
5. Use **Reviews** to export JSON or download the filtered CSV. Reviews are browser-local and scoped to the model, report and overlay hashes. Moving the HTML or changing browser profiles can hide them. Import adds missing reviews for the same build and preserves existing records. **Use estimate** removes one local review. Export before clearing browser storage.

## Screening results

| Grade | Meaning | Original v2 | CityDetail / Drive |
| --- | --- | ---: | ---: |
| A | Photorealistic, manual assessment required | 0 | 0 |
| B | Candidate for recognisable architecture | 78 | 79 |
| C | Approximate or unresolved | 4,832 | 4,832 |
| D | Suspected discrepancy or documented fault | 68 | 67 |
| E | No indexed above-foundation geometry | 0 | 0 |

The driving start has 298 footprints within 300 m, measured from the closest point of the footprint to the start. Of these, 32 screen as B, 265 as C and one as D. The wider C group needs street-level review even where roof fit is good. The filters overlap. For example, the drive dataset contains 318 roof warnings, 788 unresolved uses or exteriors and 74 street-edge differences over 1 m in absolute value. The edge check accounts for recorded shopfront lifts and uses a survey-facing sample as a proxy for the threshold.

### What the grades establish

* The generator requires the pinned v2 report and matching GLB. The projected Itchen extract and land mask provide an independent ID inventory. The ship Calshot is outside the land selection. A duplicate, missing ID, corrupt mesh interval or hash mismatch stops the audit.
* The geometry check reads the actual non-foundation triangles per ID. It checks finite coordinates, overlapping plan bounds and nonzero vertical extent after the GLB axis conversion. An empty range set is E. An extent problem is D. All 4,978 passed these limited checks. They cannot detect per-instance draw failures, occlusion, bad shading or missing buildings outside the register.
* Roof measurements come from the released fit records against the original elevation data. A usable sample requires at least eight hits, at least 90% coverage and a median. Over 25% of hits differing by more than 3 m triggers a warning. A median above 3 m with usable samples triggers D for ordinary EA median, ridge fit, DSM–DTM p90 or assumed-height buildings. Guided and individual studies and other height sources get a conflict flag and C instead. This protects likely date mismatches and podium cases pending review. There are 15 such conflicts. Of the 67 D candidates, 42 use assumed heights.
* B requires a linked photo-guided study, usable roof coverage, median error at most 2 m and no 25% warning. Some street studies extrapolate from neighbouring buildings. Union Castle House has an explicit version-specific rule. Remaining records default to C. An A needs a manual decision based on real views, proportions, openings, materials and detailing.
* The Drive pass reads the CityDetail manifests. It annotates 452 distinct buildings with inferred window or roof additions or the Union Castle replacement. It does not remeasure roof fit after these additions. Existing visual studies are reused evidence and the grades are estimates until reviewed. Manual grades affect the local register only.

## Reproduce

Use the repository Python 3.12 environment. Extract the release Southampton-GLB.zip to `runs/v2/glb` first. The optional v2 inspector expects `runs/v2/CityForge/index.html` from Southampton-Viewer.zip. For the second command keep the local Frontages, Urban, UnionBase and Union outputs from [CityDetail](UNREAL_DISTRICT.md).

```powershell
.venv/Scripts/python.exe scripts/audit/quality.py
.venv/Scripts/python.exe scripts/audit/quality.py --drive
.venv/Scripts/python.exe -m pytest tests/ocean/test_quality.py -q
```

Each run writes index.html, audit.json and buildings.csv under the ignored `runs/quality/v2` or `runs/quality/drive` directory. The JSON includes provenance hashes, camera coordinates, review signals and local links. Baseline exports exclude manual edits. Rebuild after moving the repository to refresh absolute local links. For the optional browser test, keep both builds and archived Unreal screenshots. The test uses a disposable browser profile.

```powershell
npm.cmd install --prefix runs/v2 --ignore-scripts --no-audit --no-fund playwright-core@1.55.0
node scripts/audit/test_quality.mjs
```

Map and outlines © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, all rights reserved, licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). See the [map](../studies/ocean-village/osm/README.md), [elevation](../studies/ocean-village/elevation/README.md) and [photo](../studies/ocean-village/photos/README.md) source notes.
