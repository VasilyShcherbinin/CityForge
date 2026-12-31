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
