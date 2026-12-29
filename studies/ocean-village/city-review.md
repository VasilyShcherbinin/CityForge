# Southampton building review

See the [subsequent façade review](photos/facade-review.md) for the current model, photo evidence and replay commands. The figures and model descriptions below refer to the earlier study.

[Open the searchable audit](../../demo/ocean-village/audit.html) · [Compare The Joiners](../../demo/ocean-village/index.html#benchmark/joiners) · [Compare Vantage Tower](../../demo/ocean-village/index.html#benchmark/vantage)

The model covers the current 3.44 × 2.06 km map. All 4,035 IDs from the earlier waterfront viewer remain. The city centre expansion adds 943. This is a footprint and roof check across 4,978 buildings, with selective visual research. It does not certify that each façade matches a photograph.

| Scope | Buildings | Treatment |
|---|---:|---|
| Marina studies | 291 | Retained geometry and existing measurement records. Triangle coordinates checked against the previous GLB. |
| Remaining marina envelopes | 15 | Rebuilt only in the combined scene. Uses are unresolved. The original standalone benchmark remains available. |
| Individual extension studies | 32 | Named sites and multi-building developments, including existing centre landmarks, stadium and St Mary’s. |
| Street or area inference | 1,156 | A street or neighbourhood example guides the building type. |
| Mapped use | 2,622 | OSM type or activity informs the façade. Window spacing, trim and colours are estimates. |
| Unresolved extension use | 862 | Geometry and scale guide the envelope. These need investigation. |

## What changed

The [housing study](homes.md) uses the street-facing wall for entrances and tests wall midpoints against adjacent footprints before adding openings. A midpoint can miss a partially shared wall. [Blocks](blocks.md) use steps, glazing and balcony patterns. The [landmark notes](landmarks.md) document eleven churches, venues and civic buildings with references. The [17 new comparisons](photos/city-tour.json) use the same [camera](photos/city.json) before and after. The 27 earlier comparisons remain tied to the marina study. Elevated cameras help show roofs and towers. Procedural gardens are hidden in the paired renders. The two render sets also differ in district material handling.

The [general façade pass](../../src/cityforge/ocean/citywide.py) uses mapped activities, approximate storeys and a street-facing entrance. [St Mary Street](https://www.southampton.gov.uk/media/ke4fvkxe/cs29_st_mary_street_af.pdf#page=1) and [Victoria Road](https://newtonscott.com/wp-content/uploads/2019/11/20-22-Victoria-Road-Woolston.pdf#page=2) informed the shopfronts. [Old Northam Road](https://www.southampton.gov.uk/media/bo5h3z2t/cs30_old_northam_road_tcm63-367838.pdf#page=2) and [Oxford Street](https://britishlistedbuildings.co.uk/101302153-17-to-24-oxford-street-bargate-ward) informed the mix of brick, render and upper windows. [Hazel Road](https://www.trinity-rose.co.uk/property/hazel-road-southampton-hampshire-so19-7gb/) informed the shuttered industrial bays. These examples can apply away from the photographed site. The map does not identify tenants from the examples.

## Geometry checks and limitations

For 4,687 reprocessed buildings the same cell centres were tested on the earlier and rebuilt meshes. The per-building statistic is the median absolute difference between the highest owned triangle above local ground and the Environment Agency surface minus terrain. The median of these building statistics fell from 0.49 m to 0.25 m. 3,742 individual scores improved. Among the 4,672 extension buildings, 484 previously exceeded 2 m and 160 do now. The 291 retained buildings in the audit use their earlier marina benchmark for the before column. Across both groups, 742,552 of 742,685 sampled rays hit geometry. Every building has at least one hit. Sparse samples are weak evidence.

The [sampler](../../src/cityforge/ocean/profiles.py) normally insets walls by 1.5 m, falling back to 0.35 m on small plots and then to the whole footprint if empty. Eligible buildings compare a median flat roof to two ridge orientations in 0.3 m rise increments with a penalty for extra slope. The extension uses 1,983 ridge fits and 2,506 median heights. 116 buildings required an assumed height. Other heights use mapped storeys, upper percentiles or architectural studies. These are in-sample measurements. A low score cannot verify wall materials, entrances, hidden wings or the survey date.

Start with **Worse by > 0.50 m** in the audit. There are 24 such cases including two Canute Road envelopes with little height evidence. Vantage Tower has a 64.08 m discrepancy. The [planning report](https://www.southampton.gov.uk/moderngov/documents/s29983/16.148%20-%20CQ4b%20-%20Panel%20Report%20-%2012.07.16%20ed.pdf#page=5) supports a completed tower much taller than the survey surface. Check dates before reducing those heights. Then check the 877 unresolved exteriors or uses and 23 uncertain extension sightlines. The inspector links to a planned Google Street View position. No Google panoramas were downloaded or used as automated verification.

## Reproduce

The [normal build](README.md#rebuild) uses the pinned [map inputs](osm/README.md#extended-map). Run `.venv/bin/python studies/ocean-village/osm/profile_inputs.py` after the map converter only if refreshing those inputs. It extracts exterior tags and a masked centimetre raster with −32768 denoting missing data. The two original elevation tile pairs must be present under runs/.

[Prior scores](osm/prior-fit.json) and [before renders](../../demo/ocean-village/original/frames.json) pin the previous 4,978-building GLB. The normal build uses these files directly. Regenerating those two historical artifacts requires that archived GLB and its report (locally runs/all/base). Use `.venv/bin/python -m cityforge.ocean.profiles runs/all/base` only for that baseline. To refresh the comparison frames after geometry changes, save the level scene before the terrain pass. Its digest is recorded as `flat_sha256`. The interactive district and exported GLB use the separate terrain revision. The bundler checks the camera, GLB and image digests.

```sh
.venv/bin/python -m cityforge.ocean.itchen runs/ocean --out runs/itchen --save-comparison
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/itchen/comparison.glb --survey studies/ocean-village/photos/city.json --width 740 --samples 8 --out demo/ocean-village/city
```

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Elevation © Environment Agency 2022 under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
