# Kingsbridge Lane, Broadcasting House and the Solent campus

Reviewed 30 December 2026 against SurveyCentre03. C numbers refer to the ordered [district register](../../runs/centre/selection.json). Coordinates use the CityForge east and north offsets from British National Grid 442960, 110840 metres. Aerial release dates below identify Esri editions. Acquisition dates are unknown. This register links to the imagery for comparison and contains no third-party photographs.

## C201 · small railway-side structure

[OpenStreetMap way 737414707](https://www.openstreetmap.org/way/737414707/history) is a separate 8.85 by 2.69 m rectangle near 50.907296, −1.408748. The mapper recorded a missing building from Bing aerial imagery in [changeset 76018506](https://www.openstreetmap.org/changeset/76018506) on 21 October 2019. The single version has only a building tag. The outline is separate from the larger industrial building [737414708](https://www.openstreetmap.org/way/737414708) to the west. The nearest railway centreline is about 8 m from the small structure's centre.

The current canopy in the [aerial tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175734/260092) makes this difficult to judge. The [February 2023 Wayback tile](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/57965/19/175734/260092) clearly shows a narrow pale oblong roof immediately north of the rails. The roof is visible in the [December 2021 edition](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/26120/19/175734/260092) and less distinctly in [February 2019](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/17677/19/175734/260092). The projected outline spans pixels 67–115 horizontally and 31–49 vertically from the upper left of this 256-pixel tile. Its position, orientation and size coincide with the small roof. [Stanley Howe's 2010 lane view](https://www.geograph.org.uk/photo/1718174) shows the larger roof beyond the trees. It cannot verify the little building's door or use.

The [Unreal view](../../runs/centre/SurveyCentre03/C201.png) and 16 sampled cells with a 0.79 m median absolute error support provisional B for aerial massing. The 2.6 m model height was assumed. Red brick, the door and any operational railway purpose remain unverified. The imagery supports historical existence only.

## C212 · Kaplan Financial inside C211

[Kaplan's Southampton guide, page 3](https://kaplan.co.uk/docs/default-source/pdfs/welcome-brochures/southampton.pdf#page=3) locates the teaching centre at Broadcasting House, 10 Havelock Road. The [centre page](https://kaplan.co.uk/about/locations/southampton) also names Broadcasting House, although the address line contains an extra Oxford Street fragment. [BBC South way 251430776](https://www.openstreetmap.org/way/251430776) carries the same house name, number and road. The two postcode suffixes differ. [Kaplan way 468776720](https://www.openstreetmap.org/way/468776720/history) was drawn as an accountancy college in January 2017.

The entire 1,276.15 m² Kaplan polygon falls inside the 2,756 m² BBC footprint. A polygon difference on the district register gives 0 m² outside. [Peter Facey's frontal photograph](https://www.geograph.org.uk/photo/1666418) shows a single low complex with glazed side wings, a projecting gabled entrance and a roof mast. The [aerial view](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175732/260092) shows a continuous bent roof. Together the address, full containment and photos support a shared exterior.

Review [C211](../../runs/centre/SurveyCentre03/C211.png) and [C212](../../runs/centre/SurveyCentre03/C212.png) together. Retain the education ID as a tenant record. Group B is justified for the shared exterior, with no separate visible college frontage to score. The college's actual room boundaries and floors are unknown. Check the interior mesh for any projection through the BBC roof before treating the nested polygon as a second physical volume.

## C206 · Reginald Mitchell Building

The [university campus plan, page 3](https://www.solent.ac.uk/documents/open-days/ug-open-day-programme-260425.pdf#page=3) and the [student portal](https://students.solent.ac.uk/university-life/campus) distinguish Reginald Mitchell, Michael Andrews and Christopher Cockerell. [OSM way 102693103](https://www.openstreetmap.org/way/102693103/history) has the current RM identity. [Basher Eyre's photograph from New Road](https://www.geograph.org.uk/photo/2342173) and [JThomas's view from the park side](https://www.geograph.org.uk/photo/7311980) show the long bands of light-framed glazing, solid brown end and higher rear volume. The [campus aerial](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/175733/260104) helps separate the southern range from the curved adjacent structures. Heights come from the Environment Agency surface relative to terrain.

| Part of inset footprint | North offset | Cells | Median surface height | Survey03 roof plate |
| --- | --- | ---: | ---: | ---: |
| New Road wing | below 1333 m | 740 | 20.33 m | 20.76 m |
| Tall eastern section | 1333 to below 1373 m | 650 | 34.09 m | 34.04 m |
| North return | 1373 m and above | 293 | 12.11 m | 11.87 m |

The [Survey03 source](../../scripts/unreal/survey_blocks.py) includes a fourth, small plant volume at 38.82 m. The eastern section's 90th percentile is 38.54 m. The [New Road view](../../runs/centre/SurveyCentre03/C206.png) shows a long banded wing with a higher block behind it. The rear and low north section need oblique coverage.

The original street audit's 8.80 m roof median used superseded geometry. The earlier Survey03 audit recorded 1.94 m against absolute heights. For the current ground-relative screen, use [roof_compare.py](../../scripts/audit/roof_compare.py) on the 1.5 m inset. For way 102693103 concatenate its Survey and Centre triangles from their respective `unreal/CityForge/Saved/*/sites.npz` archives. Subtract the release ground datum of 9.71 m from the highest hit per cell and compare against the sampled relative heights. This gave a 1.10 m median absolute error, 365 of 1,683 cells over 3 m and complete coverage. The stepped mass supports B. The top 10% of residuals still exceed 7 m, so exact edge placement and plant heights are approximate.

## Sources and rights

OpenStreetMap contributors, ODbL. Environment Agency LiDAR from the existing [elevation study](../ocean-village/elevation/README.md). Esri World Imagery and Wayback, respective providers retain imagery rights. Geograph photographs under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) by Stanley Howe (18 February 2010), Peter Facey (17 January 2010), Basher Eyre (4 March 2011) and JThomas (28 April 2022). Kaplan and Solent University publications remain with their publishers.

| Inspected source | SHA-256 of retrieved image |
| --- | --- |
| Esri Wayback 57965 | `6e8fbf6af39d5920b0df59c762e918c3b4889ee2e8504859c06fb282d5d9b936` |
| Esri Wayback 26120 | `c52f32443663c8a27bc902452ac9fe2a8181e730cb013a111ce2352eb4b8f3e8` |
| Esri Wayback 17677 | `6b28387ec4080b2194461cbf71335d4b37769ce7691c40e0853af276a93c7633` |
| Geograph 1718174, stamped preview | `88b0581642c8495097484200d0f5417f9712467ae3abc5e3ebcd440713dd7d09` |
| Geograph 1666418, stamped preview | `59c7d5cfc31c6b79d3c3913b138f6e577c15d297b526bf77c89f84acbad7f9b5` |
| Geograph 2342173, stamped preview | `439c229be25008f6efe100814395d354ed13a4f6950434461314547b5abe7db0` |
| Geograph 7311980, stamped preview | `c4ee2fc3e6d8c17d0d045e5a2599b26390db6f25deeec0dd6f98422cab493f3f` |
