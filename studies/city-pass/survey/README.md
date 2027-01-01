# Sparse roof checks from the 7 May 2024 Southampton flight

The original 1 m surface raster sometimes supplies only one to seven
measurements inside the survey inset. Keep that check. For these sites
only, the second survey tests the actual exported roof mesh at a denser
set of measured coordinates. It does not change the geometry or grades.

The source is the Environment Agency [time-stamped point cloud](https://environment.data.gov.uk/dataset/094d4ec8-4c21-4aa6-817f-b7e45843c5e0)
from [flight P_13093 in SU4010](https://environment.data.gov.uk/tiles/collections/survey/lidar_point_cloud/2024/NaN/SU4010).
© Environment Agency copyright and/or database right 2019. All rights reserved.
Used under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

After creating the fixed city pin, run the following at the repository root.

```powershell
uv run --frozen --with laspy --with lazrs python scripts/audit/city_survey.py --download
```

The script caches the archive locally, checks each of the six relevant LAZ
file hashes and regenerates the sample in runs/citypass/references/ea-survey.
The result must match the checked-in CSV after newline normalization.
The normal level audit reads the CSV directly without network access or
the optional point-cloud packages.

The extract includes 4,668 last returns from all 159 sparse sites in the
original C and D population. Only noise classes 7 and 18 are discarded.
Positions are signed millimetres east and north from BNG (442960, 110840).
Heights are absolute millimetres ODN. The classification is the original
LAS code. Selection uses the same inset polygons as the primary test.

Within each occupied 0.5 m square the measured return nearest the median
height supplies a single vertical ray. Ties use the first point in sorted
coordinate order. Empty cells contribute no evidence. A reviewer may cite
this survey only if the original one to seven samples all intersect the
roof and the original errors meet the usual limits. At least 90% of the
new returns must be class 6 and there must be at least two occupied cells
per square metre. The new fit independently requires eight hits, 90% ray
coverage, median absolute error at most 2 m and at most 25% over 3 m.
The reviewer still needs an identified photo and a matching reopened
view. Record the decision with `"survey": "ea2024"` and a specific reason.
Both measurements remain in verified.json and the citywide audit.

## Changed sites across three surveys

The 2022 composite edition can show the earlier use of a site. For seven
disputed IDs compare the [2020 DSM](https://environment.data.gov.uk/tiles/collections/survey/lidar_tiles_dsm/2020/1/SU4010),
[March 2022 flights](https://environment.data.gov.uk/tiles/collections/survey/lidar_tiles_dsm/2022/1/SU4010)
and the May 2024 point cloud linked above, under the same OGL terms.

```powershell
uv run --frozen --with rasterio --with laspy --with lazrs python scripts/audit/city_change.py --download
```

The script checks each source file's SHA-256, grid centres and coverage.
It compares two regenerated extracts with the committed measurements.
The 5,274 grid heights in dated-dsm.csv use **decimetres** east and
north from the same origin and millimetres ODN. The 12,762 last returns
in dated-cloud.csv use the point format above. Retain only complete
flights at a site. At every tested grid centre the flight of 20 September
2020 matches the composite within 11 mm. This suggests the same source
surface but does not establish its acquisition date.

* C3411 and C3419 at Casita Park now have a roof where a car wash
  had been cleared. Both the 19 March 2022 DSM and 7 May 2024 survey
  must independently pass the usual coverage and error checks.
* C2885 at Canal House was still low on 4 March 2022. Compare the
  architect's 20.19 m top slab with the median building returns and
  corresponding model hits in May 2024. Require both within 25 cm,
  as well as the usual fit across **all** occupied cells.
* C4112 and C4189 cover the two Elmfield wings. The September 2020
  and 4 March 2022 DSMs in SU4012 show the earlier three storeys.
  The [council report of 27 June 2023](https://www.southampton.gov.uk/moderngov/documents/s62124/panel%20elmfield.pdf)
  describes the four-storey conversion under 20/01413/FUL and the
  amendment request 23/00357/MMA. Verify the change independently.
  Require the early medians to agree within 20 cm and the 2024 class 6
  median to be 2.8 to 3.3 m higher than in March 2022. Check the
  identified photographs, the model plateau within 25 cm of the new
  roof and full 2024 sample coverage with median error below 25 cm.
* C1031 at Vantage Tower and C3448 at Marine Parade retain all
  measurements for diagnosis. Neither qualifies for this route.

Only the five specified redevelopment plots can use `"survey": "dated"`.
They require full intersection with at least eight legacy samples,
dated redevelopment evidence, the identified photographic reference,
a replacement model, and a reviewed view from the reopened level.
Require at least two class 6 returns and two occupied half-metre cells
per square metre in the 2024 survey. The original fit stays visible in
the audit. No grade is assigned by survey agreement alone.
