# Scope and photographic review

All project paths below are relative to the CityForge checkout. Use the helper shipped beside this file. The examples assume PowerShell and the repository copy of the skill. If running a personal installation, use that skill's absolute script path instead.

## Select and pin

Use the version from the verified quality register. SurveyTower02 below illustrates the call. Replace it with the actual audit parent. The helper requires a versioned `runs/quality/<level>/audit.json` whose internal version matches its folder.

```powershell
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
$parent = 'SurveyTower02'
& $py $scope --level $parent --list
& $py $scope --level $parent --area OldTown --out runs/old-town/baseline.json
```

The list and preview commands are read-only. Each call takes one selector. Use these alternatives to preview smaller areas without creating files.

```powershell
& $py $scope --level $parent --area 'St Mary''s'
& $py $scope --level $parent --street 'Victoria Road'
& $py $scope --level $parent --bounds -1120 240 -920 570
& $py $scope --level $parent --ids way/251430771 way/251430777 way/251061517
```

- Geographic groups come from `scripts/unreal/area_views.py`. The helper assigns polygon centroids, including holes. Bounds include west and south but exclude east and north. They use local east/north metres. Streets are exact, case-insensitive audit labels. Check both sides, anonymous service entries and off-street approaches. An audit street is often a proximity estimate.
- `Marina` is a geographic control. `OceanVillage` is the standing-building register including approaches. `Centre` is a geographic group. `CityCentre` is the historical register. Registers overlap geographic groups. Do not sum both. Separate cleared sites, bridge parts, shared footprints and split buildings. Count OSM IDs and distinguish actual structures.
- The output is a new, exclusive JSON file containing the audit hash, ordered IDs, sequence hash, source rows and an inspection queue. The queue prioritises missing and suspect records followed by named sites and warnings. Override the order for user priorities and actual visibility. Use the ordered IDs to pin camera assignments, never the queue index. Do not transplant historical camera overrides onto a new order.
- For a composite site, find related IDs in the audit and v2 report, then include them explicitly before work. Record a mapping from each ID to its role, survey samples and camera names. The two tower polygons represent one tapering shaft. The street entrance belongs to a third record.
- If the local audit is absent, inspect prior tracked studies, use the matching verified inputs to reproduce the appropriate parent audit or build an explicitly provisional selection from available outlines. Never label an older audit as the installed map. Keep unsupported cases open.

## Gather and compare evidence

Start from the existing audit, `studies/ocean-village/photos/`, `studies/city-centre/` and any local district research. Search online by building, address, former names, street and Southampton. Use regular image searches, Geograph, Commons, council publications, Historic England, architects, venue pages and planning or letting documents. Follow the user's preference to avoid Google Maps and Street View. Inspect actual images and trace their sources. Search snippets and aerial colour alone cannot resolve a shopfront.

For a major landmark, use at least two distinct photographs when available. A long view checks width and skyline, a square-on view checks bay spacing and an oblique view checks returns and street connections. Separate fitting views from independent checks. Record the era represented and explain conflicting tenants, renovations or demolition dates. Use photographic observations to drive original procedural work. Do not embed unlicensed photos or introduce paid assets.

Track entries by OSM ID and camera. Include address, elevation, source URLs, photographer, capture or publication date, rights, local hash where available, direct/shared/aerial evidence, observations, model discrepancy, specific edit, unresolved details and previous/proposed grade. Keep research files local and commit rights-cleared metadata and decisions. Useful examples include `studies/city-centre/revision.json`, `studies/city-centre/precinct-north.md` and `studies/ocean-village/fronts-review.json`.

## Interpret grades and preserve history

Use the current guide in `scripts/audit/quality.html` and the rubric in `docs/OCEAN_PHOTO.md`. Keep physical accuracy separate from rendering quality.

| Grade | Decision |
|---|---|
| E Missing | Confirm absent or broken geometry, allowing for cleared plots and intentional open space. |
| D Suspect | Investigate height, alignment, duplicates, orientation or a reported defect. A warning needs confirmation. |
| C Approximate | Generic, uncertain, or unresolved form. |
| B Recognisable | Document the identifying form, evidence, roof agreement or justified exception and what remains inferred. |
| P Photographically Matched | Inspect the actual UE elevation against an identified photo. Check massing, levels, opening groups, palette and distinctive details. Name the face and period. A neighbour's photo alone cannot justify a match. |
| A Photorealistic | Requires manual review against current photographs including materials, light and street context. |

Keep decisions explicit. No bulk promotion for running a generator, finding a URL or passing a height threshold. Preserve the original fit and warning fields, append new measurements separately and state unresolved cases. Use `scripts/audit/quality.py` and a study-specific overlay like `scripts/audit/tower_review.py` to publish into a new version directory. Preserve previous browser review data. Compare the new register with the pin.

```powershell
& $py $scope --level $newLevel --verify runs/old-town/baseline.json
```

This compares record contents by ID, rejects changed population or edits outside the pinned selection and prints grade changes. It does not check scene geometry, grade validity or manual browser overrides. For legitimate boundary changes reconcile the scope explicitly before comparing.
