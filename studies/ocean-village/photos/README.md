# Ocean Village · building review

See the [subsequent façade review](facade-review.md) for the current model, photo evidence and replay commands. The figures and model descriptions below refer to the earlier study.

[Open the rebuild tour](../../../demo/ocean-village/index.html#benchmark/moresby) in a local WebGL 2 browser. The first ten views compare photographs to two model revisions. The next seventeen show paired renders with links to the source material. Choose **Review in 3D** to inspect the building, or filter the inspector by **Rebuilt in this pass** and **Unresolved exteriors**.

## What changed

The review covers 306 Ocean Village footprints. Geometry changed on 264. Another 27 retain earlier specialist models and 15 still use generic geometry. The separate Itchen map extension is outside this benchmark. Every building has an [evidence label](results.json) and [previous roof measurements](coverage.json).

| Evidence for the updated model | Count | What it supports |
| --- | ---: | --- |
| Building photograph | 17 | Visible parts of a specific building. The opposite side, dimensions, opening depths and present occupation can remain uncertain. |
| Area reference | 145 | A development or terrace type, combined with the individual footprint and heights. Window positions, colours and door locations are estimates. |
| Map and elevation | 102 | Shape, height, mapped use or storeys where available. The exterior is inferred. |

Of the 264 changed footprints, median absolute roof differences improved on 149, stayed level on 102 and increased on 13. The largest increase was 0.22 m at 69 Captains Place. Differences above 3 m fell from 5,297 to 5,037 on the same 63,720 matched cells. These are comparisons with the survey used for fitting. A new height-per-level flag at Tagus House brings the total to 29. Its high pitched roof needs separate consideration from the four office levels. Hawkins gained one large difference.

### What the photographs show

| Primary reference | Match | Partial | Mismatch | Unseen |
| --- | ---: | ---: | ---: | ---: |
| Silhouette | 8 | 1 | 0 | 1 |
| Openings | 4 | 6 | 0 | 0 |
| Materials | 4 | 6 | 0 | 0 |

All ten photographs have now informed modelling. A separate reviewing agent graded the render pairs. These grades describe visible agreement with the same sources. They cannot establish current accuracy or estimate an error rate across the district. The [inspection record](inspection.json) preserves findings and next steps. The [earlier three historic comparisons](rebuild.json) retain independent second-angle observations and their original baseline.

- [Moresby](../../../demo/ocean-village/index.html#benchmark/moresby) now has a lower rust-coloured wing and a pale upper wall with ribbon windows beside dark balconies. Its median roof difference moved from 2.66 to 2.51 m. 197 of 441 cells still differ by over 3 m. [Tower and Channel Way sources](../tower-update.md) cover the shared podium and glazing.
- [National Oceanography Centre](../../../demo/ocean-village/index.html#benchmark/national_oceanography_centre) now has buff cores, paired flue cages, projecting oriels and arched surrounds. The reviewer flagged two red foreground blocks. A follow-up used the measured low roofs and muted quay cladding. Their doors remain unknown. Median error on the main building moved from 0.23 to 0.21 m, with 524 large differences in 10,026 cells. The long-lens view uses a water plane beyond the map edge. [Campus evidence](../noc-update.md) describes the details.
- The [Harbour Hotel](../hotel-update.md), [cinema and museum](../specialists.md) have revised canopies, glazing or entrance details. The Albert Road museum entrance still needs a dated photograph. [Material rules](../materials.md) apply to Blender and Three.js. Exported GLBs retain geometry and vertex colours.
- [Maritime Chambers and Wight House](../maritime.md), [Canute Road venues](../venues.md) and [Ocean Way offices](../offices.md) include individual sources, coverage and limitations. The former cinema now occupied by Injoy uses [historic entrance photos](https://cinematreasures.org/theaters/21361/photos/144476) and two shallow measured auditorium slopes around a lower central spine. The sign is left blank.

### Repeated streets

The [street builder](../../../src/cityforge/ocean/streets.py) fits a transverse ridge on 134 narrow plots. It derives depth and width from each mapped outline and samples the height grid to estimate roof rise. The nearest named road or planned inspection viewpoint suggests which end faces the street. It does not locate actual thresholds. Larger blocks use a separate façade pattern. A street example does not verify every member of its row.

- [Andes Close](https://www.watersideproperties.com/property/andes-close-ocean-village-southampton-sosal99310475/) and [Alcantara Crescent](https://www.rightmove.co.uk/properties/88949805) guide the raised entrances, garages and high glazing strips. The regular distribution of gables is illustrative.
- [Captains Place](https://www.rightmove.co.uk/properties/88273155) guides red masonry, arched infill and lower door canopies. [Atlantic Close](https://www.rightmove.co.uk/properties/89943054) and [Pacific Close](https://www.rightmove.co.uk/properties/155744258) guide garage access, projecting bays and marine balconies. Fourteen unaddressed plots on the nearby quay use the latter pattern with lower confidence.
- [Sapphire Court and Cobalt Quarter](https://www.inca-ltd.org.uk/project/ocean-village-southampton/) supply the white and blue development palette. The six footprints use a common design. Bays, soffits, returns and balconies remain approximate.

The [tour index](tour.json) lists all additional external sources. Third-party property and venue images are not bundled. Opening a source requires a connection. The ten locally bundled Commons photos retain the licences below.

The [east](east/index.json), [south](south/index.json) and [west](west/index.json) manifests link each photograph to its Commons source, author, licence, viewing notes and map ID. The photos retain their individual CC BY-SA licences. Some are downsized Commons thumbnails. Retain attribution and licence links when redistributing. See [Commons reuse guidance](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en) and [Geograph reuse guidance](https://www.geograph.org.uk/faq3.php?q=reuse).

Source selection and [camera placement](cameras.json) were manual. Camera positions use local east, north and up in metres relative to British National Grid E442960 N110840, with ground at 2.6 m. The lens is in mm and aspect is height divided by width. Approximate pose, different dates, lighting and obscuration rule out pixel-level scoring. The Royal Albert Hotel photo has an offset geotag. Check the [listed building](https://historicengland.org.uk/listing/the-list/list-entry/1092079) and visible frontage. The survey renders hide the procedural garden mesh to reduce occlusion.

Street View remains a manual link. No Google images are included. [Mapillary](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) remains a possible second source. No API token was available, so local coverage is unverified.

## Repeat the review

Use the [district setup](../README.md#rebuild) and run from the repository root.

```sh
.venv/bin/python -m cityforge.ocean --out runs/bench --benchmark
.venv/bin/python -m cityforge.ocean --out runs/bench-feedback --reviews ~/Downloads/ocean-reviews.json
```

The first command rebuilds and validates the district, joins the survey, creates alternative meshes, checks them and writes a ranked review queue. The optional second command consumes **Export reviews** from the same model revision. Keep personal notes in a separate output directory. A requested fix takes priority over visible mismatches, existing flags and roof improvements. A positive review preserves contrary evidence. Mismatched model hashes and duplicate or unknown IDs fail validation.

- `benchmark.json` covers all 306 buildings with provenance, previous measurements where available, evidence status, decisions and next actions. Only ten have visual assessments.
- The roof pass preserves 196 buildings, defers 41 and tests 69 alternatives. For suitable generic footprints it fits a flat roof or a gable along either rectangle axis using alternating 4 m blocks. It checks the generated triangles against the reserved blocks. Both roofs must cover every test cell. Median absolute error must drop by at least 0.50 m with no increase in errors above 3 m. The original model can use the same elevation cells. This measures internal consistency only.
- `candidates.glb` contains six alternatives in district coordinates, grouped by map ID. The other 63 failed screening. Check the shape and façade against independent imagery before adopting any change. The released GLB is unchanged.
- `summary.json` is produced only on runs without reviewer input. [The pinned copy](results.json) supplies the offline viewer.

To refresh all views after preparing the Blender sky cache, run the following with the model under review. For a changed model, first generate it without the benchmark flag, render it, independently reassess the pairs and update the grades and input hashes in `inspection.json`. Update `batch.json` and the photo records `coverage.json` and `rebuild.json` with the model hashes, measurements and second-angle findings. Keep the earlier model separately. Re-run the benchmark before publishing. The builder checks model, camera, photo and render hashes.

```sh
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/bench/model.glb --survey studies/ocean-village/photos/cameras.json --width 900 --samples 24 --out demo/ocean-village/benchmark
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/bench/model.glb --survey studies/ocean-village/photos/angles.json --width 900 --samples 20 --out demo/ocean-village/angles
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/bench/model.glb --survey studies/ocean-village/photos/streets.json --width 800 --samples 12 --out demo/ocean-village/streets
# Baselines are already included. To regenerate the prior district, use a GLB built at 99d18eb.
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/east/model.glb --survey studies/ocean-village/photos/streets.json --width 800 --samples 12 --out demo/ocean-village/earlier
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/east/model.glb --survey studies/ocean-village/photos/cameras.json --width 900 --samples 20 --out demo/ocean-village/prior moresby national_oceanography_centre hawkins alexandra harbour_lights solent_sky harbour_hotel
# Historic baseline only. Recreate runs/previous/model.glb from commit 451757d first.
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/previous/model.glb --survey studies/ocean-village/photos/cameras.json --width 900 --samples 20 --out demo/ocean-village/generic canute curtis royal_albert
cp runs/bench/summary.json studies/ocean-village/photos/results.json
node demo/ocean-village/bundle.mjs runs/bench
```
