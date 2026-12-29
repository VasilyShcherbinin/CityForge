# Southampton evidence feasibility • 29 December 2026

**Recommendation for [WP03](../work-packages/WP03.md)** — start with a reviewed OSM outline and paired Environment Agency elevation grids. Use these for a reproducible roof check. Keep the St Mary’s model and its height constraints unchanged. This study lives outside the compiler and introduces no runtime dependencies.

![St Mary's height above terrain with the mapped perimeter in white](../../studies/southampton-evidence/height.png)

## What the grid resolves

| Feature | [Authored study](../../studies/st-marys/README.md) | Independent observation | Decision |
|---|---:|---|---|
| Central nave | 20 m ridge | Median of 13 strip peaks **19.06 m** above terrain, range 18.98–19.35 m | Similar massing. Review roof pitch, ridge and ground reference together before adjusting. |
| South-west tower | 61 m to finial | Highest of 79 cells **53.28 m** above terrain at E 442600.5, N 111649.5 | A 7.72 m discrepancy worth investigating. A narrow apex can fall between pulses or be smoothed away. Retain the reported height as disputed. |
| Tower shoulder | 34 m | Edge cells mix ground, walls, vegetation and sloping roof | No reliable shoulder measurement. Request a calibrated elevation or section. |

The peak is 58.162 m above Ordnance Datum Newlyn (ODN) minus 4.882 m modelled ground at that cell. Millimetres record the arithmetic only. The Environment Agency’s stated 15 cm vertical RMSE for input surveys does not bound feature height error. Unknowns include sampling, overhangs, ground interpolation beneath buildings, horizontal registration and capture dates. Dark areas inside the south wall illustrate why a footprint-wide average is unsafe. The plan comes from OSM, so this comparison tests vertical evidence only.

The [probe](../../studies/southampton-evidence/probe.py) checks equal 90 × 70 grids in British National Grid (EPSG:27700), one-metre cell spacing, exact extent and 6,300 valid cells in each. It maps the [saved outline](../../studies/st-marys/footprint.geojson) from longitude/latitude via OSTN15, approximating WGS84 coordinates as ETRS89 for this site check. It uses ring vertex 3 at local (0,−6), vertices 7→8 as east and cell centres for inclusion. Tower mask is an 8.7 m square centred on (5.25,−10.4). Nave strips cover x=[10,36) every 2 m and |y|≤2 m. A median of local maxima limits isolated outlier influence. These are hand-selected masks, unsuitable as a general roof detector.

## Coverage and rights

[Exact queries](../../studies/southampton-evidence/sources.json) record successful WCS 2.0.1 elevation downloads and WFS 2.0.0 index lookups near the tower. Results apply to this site only.

- **Elevation.** [Last-return surface](https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178) includes structures and vegetation. [Terrain](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) estimates bare earth. Both 2022 composites are in metres ODN. The [survey index](https://environment.data.gov.uk/dataset/9f0fa3fc-a860-4729-adc9-47fe53f658d0) returned four intersecting bounding boxes each. Testing polygon containment at the peak left 2018 and two 2020 candidates for both products. The 2022 polygon missed that point. Record actual acquisition as unresolved. For change detection use paired dated surveys.
- **Point clouds.** Fourteen index hits including SU4210_P_13093_20240507_20240507.laz (OSTN15/OSGM15). Older entries include OSTN02/OSGM02. Check coverage over the precise tower, classification, return numbers, outliers and base elevation before comparing epochs. No LAZ downloaded or decoded. Verify download rights independently of metadata.
- **Aerial imagery.** Two vertical records for SU4211, March 2012 at 10 cm and August 2019 at 25 cm, both RGBN ECW. Zero oblique index hits for the query. Check licence, image footprint, decoder support, warping and parallax before using either. The index cannot establish visibility.
- **Plans.** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), way 185281223 v8. Retain attribution, versions and separate map-derived records for share-alike review. For larger trials verify the [Hampshire extract](https://download.geofabrik.de/europe/united-kingdom/england/hampshire.html) boundary, pin its date and digest and parse offline. Avoid [public Nominatim](https://operations.osmfoundation.org/policies/nominatim/) for systematic enumeration. Compare pyosmium and OSMnx on identical saved inputs before selecting.
- **Façades.** Use [Historic England’s description](https://historicengland.org.uk/listing/the-list/list-entry/1302110) for feature identification and the [existing photo references](../../studies/st-marys/README.md) for manual checks. Verify [Commons permissions per file](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia). [Mapillary describes CC BY-SA imagery](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data). API terms, local coverage and pose quality remain untested. Retain author, source, date, licence version and edits. Use links alone until redistribution is cleared.

The two included TIFFs and derived elevation results contain Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The chart also incorporates the credited OSM outline.

## Reproduce from the repository root

The two TIFFs total under 100 kB. Provision the optional libraries and [PROJ grid](https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif) once alongside the existing project environment. Verified on local CPython 3.12.13. These temporary wheels are outside the project lock.

```sh
mkdir -p runs
UV_CACHE_DIR=.uv-cache uv pip install --target runs/ealibs --python .venv/bin/python --only-binary :all: pyproj==3.8.0 rasterio==1.5.2 numpy==2.6.0
curl -fsSL https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif -o runs/uk_os_OSTN15_NTv2_OSGBtoETRS.tif
echo '5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa  runs/uk_os_OSTN15_NTv2_OSGBtoETRS.tif' | shasum -a 256 -c -
```

The offline check regenerates the chart and compares the numeric results and source digests. Live index searches are separate and may change.

```sh
PYTHONPATH=runs/ealibs .venv/bin/python studies/southampton-evidence/probe.py | diff - studies/southampton-evidence/results.json
```

## Proposed next acceptance tests

1. Freeze a second site with adjoining roofs and a negative case with missing coverage. Require matching outline IDs, holes and parts across adapters. Fail explicitly on shifted grid, absent datum, nodata, wrong units or unavailable transform.
2. Decode a dated cloud and demonstrate per-feature residuals against surveyed controls. Keep separate quality flags for broad roofs and slender tips. Report unsupported features, sample counts and sensitivity to a one-cell mask shift.
3. For each 45° viewing sector record eligible licensed images or a reason for absence. Preserve intrinsics, orientation and crop transforms. Assess north-wall visibility explicitly.
4. Replay from pinned bytes without network. Reject any proposal with conflicting surveyed locks, stale parent digest or missing provenance. Require review before updating the trusted model.
