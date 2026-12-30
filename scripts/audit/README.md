# Southampton building evidence

For the citywide A–E map, grade definitions, checks and local review exports, see [Building quality](../../docs/BUILDING_QUALITY.md). It runs independently of the private photo register below.

From the project root use the Python 3.12 environment created by uv. The archived local working folder is runs/building-audit. Photographs remain local to their individual research folders. Public redistribution rights vary. Keep the report private.

1. Run `.venv/bin/python scripts/audit/candidates.py runs/terminus/final/report.json runs/building-audit` to split the 4,978 distinct IDs into ten longitudinal bands. The camera positions use the local survey transform and a 2D clear segment to the mapped exterior. The first 12 leads per ID are ranked by exact title phrase and distance. A sightline does not establish camera orientation, date, correct building identity or visibility.
2. Run `.venv/bin/python scripts/audit/ground.py runs/terminus/final/report.json runs/building-audit/ground.json` to sample each outline at intervals of at most 0.5 m against the exported terrain. The nearest perimeter sample to the survey camera is a proxy for the street edge. A positive value means terrain above the building datum. This screen cannot detect basements or independently confirm pavement occlusion.
3. Each numbered folder holds rows.json, leads.json, risks.json keyed by map ID, and verified.json, an array of visually confirmed photo matches with id, file, url and note. Store a local relative path in file. Multiple buildings can share a photograph only when each is identifiable. A model render, repeated download, map or search result never counts. The club folder adds further inspections. Prior records are included only with an existing image and documented observations. The risks are independent sector assessments, not a uniform confidence scale.
4. Run `.venv/bin/python scripts/audit/assemble.py runs/building-audit` and open runs/building-audit/index.html. This reads existing evidence, deduplicates by decoded RGB and a 63-bit perceptual hash (Hamming distance ≤5 per building), and creates local thumbnails, CSV and JSON. More aggressive crops, alternate dates or minor viewpoint changes need manual review. The dashboard distinguishes model previews from reference photos. A five-photo result can include partial views, so it does not imply complete elevation coverage. Use the source link to check date and photographer. For archive-only operation the fetch script defaults to zero network requests. Downloads were stopped after throttling.

## Review the repaired city

Preserve the original sector rows and reference notes as a baseline. Refresh the edge measurements and register from the same build.

```sh
.venv/bin/python scripts/audit/ground.py runs/repair/city/report.json runs/building-audit/ground.json
.venv/bin/python scripts/audit/assemble.py runs/building-audit runs/repair/city/report.json
```

Open runs/building-audit/index.html. Each record offers the survey position and up to four nearby road positions via [Google Maps URLs](https://developers.google.com/maps/documentation/urls/get-started#street-view-action). Check sightlines, building identity and panorama date manually. Road positions can be obstructed or unavailable. Links never count as photos. The page stores decisions in the current browser where supported. Export notes before changing browsers, moving the file or closing a private window. The JSON export contains observations keyed by OSM ID. Do not include imagery in notes.

The initial screening and photo comments predate repairs. Revised previews are identified separately. For other buildings use City view for the current geometry. The adjusted shops and unadjusted over 1 m filters separate threshold changes from terrain signals. A rise measured near the camera is not a door measurement.

The latest register has 223 building matches across 187 distinct images. 100 IDs have at least one photograph, 19 have at least five and 24,698 matches are still needed. Two additional exterior views from The Stadium Guide count. Interior-only views and the unconfirmed auction gallery are excluded.
