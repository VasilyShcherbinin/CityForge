# Westquay bridge and multi-storey

Review of C055 (way/466122648) and C056 (way/87354468), Harbour Parade. Coordinates use local metres east, north and m ODN. [Procedural source](../../scripts/unreal/precinct_link.py) is called by the precinct exporter. The photographs supply observations only.

## Evidence

* [DDA Engineers project photographs](https://dda-engineers.co.uk/project/watermark-westquay-footbridge) show glass on stand-offs outside the lattice, paired round fixings in three rows, a dark walkway, wide overhead X braces, continuous light strips, slender dark supports, pale soffit and the east parking chevron. The oblique, broadside, interior, reverse, detail and underside views are recorded below in that order as wwq1a through wwq6. Dates and individual photographers unconfirmed.
* [Structural Steel Design Awards, 2017](https://steelconstruction.info/structural-steel-design-awards/watermark-westquay-footbridge-southampton) describes ACME and DDA's structure, 30 m support centres, 10 m west cantilever, 200 mm square chords and 500 by 250 mm support sections.
* [Peter Trimming, 10 June 2025](https://commons.wikimedia.org/wiki/File:Southampton_-_geograph.org.uk_-_8073975.jpg) gives a recent approach from the south. Check the blue tint, silhouetted diamonds, pale bands on bollards, yellow kerb lines and crossing zigzags. [Construction view, 9 October 2016](https://commons.wikimedia.org/wiki/File:Car_park_access_-_West_Quay_-_geograph.org.uk_-_5512034.jpg) by Mr Ignavy on Commons shows the west access.
* Rod Allday's [southern car park elevation](https://commons.wikimedia.org/wiki/File:West_Quay_multi-storey_car_park_-_geograph.org.uk_-_1722031.jpg) and [Harbour Parade view](https://commons.wikimedia.org/wiki/File:Harbour_Parade_Southampton_-_geograph.org.uk_-_1722226.jpg), 19 February 2010, show the curved signed stair, grilled lower floors, dark infill, pale open decks, roof rails and lights, and curving side gallery. These views predate Watermark. The separate northern bridge is outside this work. All four Geograph references were consulted via Commons under CC BY-SA 2.0.

## Replacement and checks

The previous C055 had wide flat diagonals, simulated room interiors and a plain underside. In the retained Survey meshes, the mask tests every vertex against `special_sites.walkway()` within 0.16 mm before removing the 3,048 paint triangles [48,3096) and 672 glass triangles [0,672). C056 keeps its original mass and receives additional elevations and details.

* C055 keeps the centre (-1237.53,780.79), bearing atan2(-2.64,42.85), 43 m length and 11.84 m walking surface. Supports are at -10.9 and +19.1 m along the local axis. New square-section bracing, lapped connections, 27 translucent panels each side, paired clips, strip lights and underside cross members complete the span. Repeats and widths are estimates. The inferred landing meets C049 at (-1213.5,765,11.84). The western doors are a closed threshold. Old road samples under the bridge cannot validate its raised deck.
* C056 retains the 3.27 m base and 23.17 m parapet. Roof fittings and the stair extend higher. No new height survey was made. The lower panels approximate the dark stone. Parking signs are static and do not report availability.
* The crossing and kerb markings follow road triangles. In isolation all 3,468 marking vertices lay over asphalt at 8 mm clearance within 0.002 mm. The 20 obstacle footprints changed 51 empty cells and left road and parking cells intact. Combined precinct counts can differ. Standalone export had 33,052 triangles, no degenerates and a balanced transform stack.

## UE inspection

In SurveyPrecinct01 B11 from (-1226.8,759.46) the truss, dark supports, kerb lines, crossing zigzags and bollards read together against the 2025 approach. B12 from (-1241,813) confirms the reverse face. Trees obscure part of both views, glazing has little blue tint and the underside is dark. The photographed street elevations of C055 are a match within those limits. A useful interior check is (-1255.5,781.9,13.49) towards (-1217.8,779.58,13.57), 80 degrees.

The initial B13 from (-1291.98,724.9,8.057) resolves C056's lower grille, dark panels, pale upper parapets, rails and lamps. A foreground wall masks the west stair. Retain Recognisable on this evidence alone. The revised B13 from (-1299,733,10.25) towards (-1317.9,735.5,14.5) aims at the curved signed face. The 2010 open foreground is now partly occupied by the Moxy hotel.

## Local source checksums

No source images are distributed. Local names refer to the working copies under `runs/precinct/link`.

| Source | SHA-256 |
|---|---|
| Car_park_access_-_West_Quay_-_geograph.org.uk_-_5512034.jpg | 1f0bdbce792e5b164fe74d95ad9c1dc6932b4084a40f859004cf1e1f59b09f94 |
| Harbour_Parade_Southampton_-_geograph.org.uk_-_1722226.jpg | 818c83a2769b7377371a11c751b817bd0829b289838da0e88414b7f5aed820b5 |
| Southampton_-_geograph.org.uk_-_8073975.jpg | acfae7a6e33d2bf6830ad29e81c0c5606ab627091a8d5fa2d2cfe29c0bff9522 |
| West_Quay_multi-storey_car_park_-_geograph.org.uk_-_1722031.jpg | e55fff11b018aa1ee23cdcc1ef2f8f4f4181072fcb1d77806e5b49b8bdcfa2ba |
| [wwq1a.jpg](https://dda-engineers.co.uk/application/files/9415/9965/4212/wwq1a.jpg) | f9e76afda39298fc33bb1b0bd2846e9661586b55b60e838f01a1f76d8e7891c5 |
| [wwq2.jpg](https://dda-engineers.co.uk/application/files/4115/9965/4212/wwq2.jpg) | 7ad6fdb31bbe29f835451dbb6b1880819c4f830475932daf1789f47feef99299 |
| [wwq3.jpg](https://dda-engineers.co.uk/application/files/7415/9965/4212/wwq3.jpg) | caaba911236f3d7a70d25608b4d8fb037911b8d3dc993af8e279f19720e12d5b |
| [wwq4.jpg](https://dda-engineers.co.uk/application/files/9915/9965/4212/wwq4.jpg) | fe8b964013dd47891a438e84e937d09f7f6bb23697e4fab7554cea5f202eb67d |
| [wwq5.jpg](https://dda-engineers.co.uk/application/files/5715/9965/4212/wwq5.jpg) | 6ad4b7f0c9f3f704099824b21ede8e37ace1ac91fa76d129561ed795f905192b |
| [wwq6.jpg](https://dda-engineers.co.uk/application/files/6915/9965/4213/wwq6.jpg) | 7e6e59fd03c69895f4514d385b4700b2d0ae383c06212a15a01dfdb719cefa98 |
