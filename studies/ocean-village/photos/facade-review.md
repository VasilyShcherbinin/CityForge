# Southampton façade review

[Compare the Civic Centre clock tower](../../../demo/ocean-village/index.html#benchmark/clocktower) · [Horizon Cruise Terminal](../../../demo/ocean-village/index.html#benchmark/horizon) · [St Mary’s Stadium](../../../demo/ocean-village/index.html#benchmark/site164654552) · [Open the audit](../../../demo/ocean-village/audit.html)

See the [additional Portcullis study](../portcullis.md) for the subsequent Platform Road revision outside the 96-view tour.

See the [Terminus Terrace revision](../terminus.md) for the following 16 local building updates.

## Results

The map still contains 4,978 distinct OSM building IDs. Every footprint was screened. **61 buildings received photo-guided revisions**. This includes nine subjects already in the tour and 52 new views. The 96 comparisons include the 27 marina views, 17 earlier city views and 52 additions. The inspector supports photo checks, deferred checks, possible matches, mapped occupants and roof regressions.

| Evidence | Scope | What it supports |
|---|---:|---|
| Geotagged Commons catalogue | 4,674 photos | Approximate location and title search |
| Buildings with possible photos | 768 | 76 name matches and 692 street-only candidates |
| Reviewed name candidates | 76 | 41 additional revisions, 8 overlapping other checks and 27 deferred |
| Direct photo studies | 61 | 20 targeted reviews plus 41 from the search |
| Unique public-use point labels | 71 | Possible occupants, including three of the direct photo studies |
| Unresolved use or exterior | 791 | 776 extension uses and 15 marina exteriors |

These groups overlap. A footprint with an identified use can still have an inaccurate façade. The number of unresolved labels fell from 877 to 791. The remaining buildings have not all had visual checks. No Google imagery was extracted or assessed programmatically.

The [photo manifest](city/checks.json) joins OSM IDs to sources, previous errors and camera keys. [Civic sites](civic-check.json), [landmarks](landmark-check.json), [towers](block-check.json), [modern sites](modern-check.json), [hotels](inn-check.json), [shops](shop-check.json), [commercial blocks](commercial-check.json), [historic buildings](historic-check.json) and [other street fronts](front-check.json) record observations, changes and unknowns. The images used to fit a building cannot independently validate the resulting design. For instance the [2017 photograph of the clock tower](https://commons.wikimedia.org/?curid=149981753) supports a pale shaft and open belfry. Individual dial details remain estimates. Two OSM polygons contribute to this single landmark. The [2024 terminal view](https://commons.wikimedia.org/?curid=146416439) supports the sweeping canopy and braces, but cannot establish the exact roof height.

15 of the new references are stored unmodified as Commons thumbnails or originals, with credit, licence, source, capture date as listed and SHA-256 in the manifest. Other photographs are linked. The first and second model views share a camera. The reference photo can differ in date, camera position, lens, occlusions and lighting. Flat comparison renders omit procedural gardens. Live inspection uses terrain. Never treat an automatically selected picture as proof of identity. See [27 deferred matches](deferred.json), including a ship in front of the oceanography centre, a museum interior and a construction site.

## Priorities

The roof error increased by more than 0.50 m on 11 of the 61 revisions relative to the immediately preceding map. Select **Photo revisions · error up > 0.5 m**. Horizon Cruise Terminal rose from 3.33 m to 13.52 m median absolute discrepancy. Check for a more recent survey before inferring the height from the older surface. The broader audit has 31 increases against the earlier district and marina baselines. The two filters answer different questions. A photographer’s view alone does not verify a ridge height.

The [shortlist](shortlist.json) includes 112 unresolved extension uses. Select **Possible photo matches**, open the candidate links and compare the date and direction before choosing a building. The [matching script](match.py) uses normalized full-name or street phrases of at least six characters, distances to the closest exterior of 1–135 m for names or 1–55 m for streets, and an unobstructed segment to that exterior. It returns at most three candidates per footprint. The test ignores terrain, trees, actual camera direction, interior rings and differences in acquisition date. The [catalogue](commons.json) contains page ID, filename, latitude and longitude from Commons geosearch (file namespace, JPEG/PNG, 29 December 2026). Results are capped and incomplete. 18 of 24 neighbourhood searches returned usable data, plus a central query. Search throttling and missing geotags leave gaps. The catalogue contains metadata only. Rights for each photograph are listed on its Commons page.

The [point extractor](../osm/occupants.py) checks the archived OSM nodes against the earlier unresolved set. A public label must be at least one metre inside a single building. Ambiguous, conflicting and inactive labels are excluded. These are snapshot associations. The point does not establish the entire building’s use, a current lease, its entrance or its architectural details.

## Replay

Follow the [study setup](../README.md#rebuild). Sources and before renders are pinned, including the earlier flat model with digest e6d86593d03eda427956f9290ee88840add58f3f2121159cc2f8f025f18fb8ea. Rebuilding the original point associations requires the earlier report in runs/all/final and the source extracts. Ordinary builds use [occupants.json](../osm/occupants.json). The tour checks camera, image and model digests. The audit verifies the marina hash and unique IDs.

```sh
.venv/bin/python -m cityforge.ocean.itchen runs/ocean --out runs/itchen --save-comparison
.venv/bin/python studies/ocean-village/photos/match.py runs/itchen
.venv/bin/python studies/ocean-village/audit.py runs/itchen
# Refresh the renders only after a geometry or camera revision, using the study sky cache.
render_southampton_survey() {
  blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/itchen/comparison.glb --survey "studies/ocean-village/photos/$1.json" --width "$3" --samples "$4" --out "demo/ocean-village/$2"
}
render_southampton_survey city rechecked 680 6
render_southampton_survey facades postcheck 680 6
render_southampton_survey matched matched 620 4
node demo/ocean-village/bundle.mjs runs/itchen
.venv/bin/pytest -q tests/ocean
```

The current local terrain GLB digest is 3a28ec39b4096795c4d3469f0e3c01ca8d326fe71f323958e55da01eee8199ea. The flat comparison digest is 8bd4b632d0fdc335980f6cb9cfece4044d62c8c64dd8242f0cc06f98f668ce8b. Site data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Elevation © Environment Agency 2022 under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
