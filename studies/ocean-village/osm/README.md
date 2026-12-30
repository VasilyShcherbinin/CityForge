# Ocean Village map extract

## CityDetail land cover

[Supplementary features](landcover.geojson) © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), distributed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). This is the redistributable input to CityDetail. Keep the attribution and the database available with derived public work. Coordinates, area boundaries and projection are the same as the extended map below. The source requests on 30 December 2026 reused its three OSM URLs. Raw response metadata changes, so the release replay reads the checked-in projected file.

| File under runs/ground | SHA-256 |
| --- | --- |
| centre.osm | 6db01cf403bbbf4c70e467ccec73e50079d1e58e2b2c7b833bf6eff7f4556554 |
| west.osm | 2b84f33fdcf6dd20e8546b76d5eb43dc967e3012bbb8a1782fb03e675f127aef |
| extended.osm | 2d8f996170153173dbe31ed4b7fecaf2738d3bcbd0b9beb2e5f04b23e2463baf |
| landcover.geojson (here) | 5a9b9dfb62c6bed3b2e4cebd1a94a0d86fa9a70e0af38c565c344bc22d5e9134 |

To refresh deliberately, use the projection environment and OSTN15 grid documented in [the evidence study](../../../docs/architecture/11-southampton-evidence.md). Save the three raw responses in runs/ground and run `python studies/ocean-village/osm/landcover.py` from the repository root. The converter takes the highest version per OSM ID, retains holes in complete rings and skips incomplete rings. It excludes user metadata. The initial run matched 4,965 building ways to the archived outlines within 5 mm across the study, a projection consistency check. It does not measure ground survey accuracy. Review newer data before replacing the tracked file.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The [archived map](ocean.osm.gz) and [derived database](ocean.geojson) are distributed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain the map attribution and licence link with public outputs, and keep the derived database available under that licence. The raw XML includes public edit metadata. The projected file omits editor account fields.

## Inputs and coordinate system

[OSM API 0.6 map request](https://api.openstreetmap.org/api/0.6/map?bbox=-1.396,50.892,-1.385,50.899) on 29 December 2026. The query rectangle runs from −1.396 to −1.385 longitude, 50.892 to 50.899 latitude. Complete ways can extend beyond the selection. The archive uses gzip with no timestamp or filename. Its SHA-256 is `6a33ce969bb6e888d6231e37bdb5831df577fb1d04c2311f3b7b3a20c513a661`. Repeating the network request later can yield different data.

[project.py](project.py) transforms longitude and latitude using pyproj with OSTN15, treating WGS84 positions as ETRS89 for this study. Output tuples are **British National Grid eastings and northings in metres (EPSG:27700)**. The collection uses the projected GeoJSON convention with an explicit crs member. Consumers expecting RFC 7946 geographic coordinates must reproject. Coordinates round to millimetres before line assembly, with no implication of millimetre accuracy.

## Feature selection

Each feature has a string id equal to properties.osm_id, e.g. `way/262376853`, an integer properties.osm_version and the original tags of that way or relation. Relation members retain their separate tags in the archive. Building heights and storey counts, where present, remain tag strings.

| Selection | Count | Interpretation |
|---|---:|---|
| Buildings | 310 | 308 closed ways and two assembled relations, including courtyards. 138 polygons lie within 100 m of the marina. The set includes a roof and a boat. |
| Highways | 282 | 279 lines including roads and footpaths, three pedestrian polygons. |
| Piers | 29 | Centre lines, 28 touching the marina. Widths, individual berths and moored vessels require other evidence or procedural assumptions. |
| Water | 2 | Marina and adjacent River Itchen polygons. They meet without overlapping area. |

[Ocean Village Marina v12](https://www.openstreetmap.org/way/262376853/history/12) covers 67,472.7 m² around centroid E 442961.64, N 110840.25. The [River Itchen v13](https://www.openstreetmap.org/relation/3534881/history/13) extends beyond the map. Its local western bank is merged from six included member ways. The script splits the elevation rectangle E 442550–443400, N 110450–111250 along that bank and takes the eastern piece. This labelled approximation assumes continuous water to the eastern grid edge. It omits possible islands and structures beyond the mapped bank. The polygons describe plan extent only and carry no water level or tidal epoch.

## Replay

Install the [study projection dependencies and OSTN15 grid](../../../docs/architecture/11-southampton-evidence.md#reproduce-from-the-repository-root) first. Run offline from the repository root.

```sh
PYTHONPATH=runs/ealibs .venv/bin/python studies/ocean-village/osm/project.py
echo 'd1bc4b6f6636921f8276a64220b9b40fbe19204e110b72406dc8775cfb929419  studies/ocean-village/osm/ocean.geojson' | shasum -a 256 -c -
```

The converter checks the archived response and grid digests, the selected projection operation and geometry validity. Repeated runs in this environment produced the same 315 polygons and 308 lines.

## Extended map

The [Itchen extract](itchen.geojson) uses the same projected coordinates and map attribution. Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

The viewer rebuild uses only the derived extract. To refresh it, save the following 29 December 2026 inputs in `runs/`. The live responses may change.

| Local name | Request | SHA-256 |
|---|---|---|
| centre.osm | [OSM city centre](https://api.openstreetmap.org/api/0.6/map?bbox=-1.424,50.891,-1.399,50.911) | `853c26a3d1684edd7ede1178626b99f82dcf60b6724e6df5030a370582207bbf` |
| centre-dsm.tif | [EA surface request](../elevation/sources.json) with western subsets | `f7aa2f10e1f34125a0bb976713bc44daf7105e93165992dd235b7b3f1df993c1` |
| centre-dtm.tif | [EA terrain request](../elevation/sources.json) with western subsets | `4e37b448b9cf776ba72e30802ef53ee19161efa4c3e6e0388b7ea2fc80c2d3b8` |
| extended.osm | [OSM main area](https://api.openstreetmap.org/api/0.6/map?bbox=-1.398,50.891,-1.372,50.911) | `fea6ffb4d4cd131b2a553816c1a2a4ee4aec29fe606a13f637dbde69a3be3c78` |
| west.osm | [OSM western strip](https://api.openstreetmap.org/api/0.6/map?bbox=-1.402,50.891,-1.397,50.911) | `d1ee7b773243393b1513b6a3aeb817279b3fd071320b96a615082d1ac7734628` |
| dsm.tif | [EA surface request](../elevation/sources.json) with extended subsets | `fc9d51cdc5b5dca679624a4265b97f4ac41ec36c4fa1434405261a3c0acb6aad` |
| dtm.tif | [EA terrain request](../elevation/sources.json) with extended subsets | `c18086f54fdeea9e8a9615316160b5056386b4fce5ec552c5129da03702e5a0d` |

For the western WCS pair use `subset=E(440720,442240)&subset=N(110380,112440)`. For the eastern pair substitute `subset=E(442240,444160)&subset=N(110380,112440)`. With the projection dependencies above, run the [converter](extend.py) from the repository root.

```sh
PYTHONPATH=runs/ealibs .venv/bin/python studies/ocean-village/osm/extend.py
```

The converter merges by OSM ID, closes the Southampton Water shoreline, Itchen banks and two dock outlines beyond the display bounds, and retains complete building footprints of at least 3 m² inside the frame. The stadium building relation supplies the inner roof edge and the leisure relation supplies its name. The `p90` property uses the same core sampling rule as the marina, keeping estimates from 2.4 to below 100 m. The `deck` array on way 9703382 holds raw surface elevations at equal distances along the road. It is independent of the terrain grid. Review the bank endpoints, approach way IDs and church orientation before using a newer extract.
