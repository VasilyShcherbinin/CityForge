# Prudential Assurance Buildings, 97-101 Above Bar Street

The portrait overlay for OSM way/251422067 reuses the C176 frame. The street elevation runs north from outline vertex 13 to vertex 0. Ground is 15.20 m in the existing ENU model. This upper-storey overlay preserves the parent geometry. The [shop interior pass](portrait.md) separately opens the two ground-floor windows in copies of three Centre meshes.

## Photographic evidence

I inspected the four views below on 30 December 2026. All four informed the reconstruction, so none is an independent validation image. The original files are local study references. No photo pixels are embedded in the model.

| View | Evidence and rights | Use |
| --- | --- | --- |
| [GaryReggae, Above Bar Street](https://commons.wikimedia.org/wiki/File:Above_Bar_Street,_Southampton_-_geograph.org.uk_-_26134.jpg) | 26 June 2005, [Geograph 26134](https://www.geograph.org.uk/photo/26134), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | Oblique view from the south. Checks bay depth, relief along the edge of the oriels and the framing of the entrance. |
| [SilverTiger, Southampton, Hamble and Hound](https://tigergrowl.wordpress.com/2012/05/12/southampton-hamble-and-hound/) | [Photograph](https://tigergrowl.wordpress.com/wp-content/uploads/2012/05/120512180.jpg) accompanying the 12 May 2012 entry. Capture date unverified. No redistribution licence assumed. | Oblique view from the north. Shows the ribbed support over Greggs, checkerboard spandrel, dark coping and pale linings. |
| [Steve Daniels, The Prudential Assurance Building on Above Bar Street](https://www.geograph.org.uk/photo/7145562) | 11 April 2022, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | West-facing view across the street. Shows the paired windows, side lights and contrasting entrance shafts. The tenant next to Greggs was Mountbatten. |
| [Marco Harris, Above Bar Street](https://marcoharris.co.uk/property/above-bar-street-southampton/) | Reused the [front view](https://marcoharris.co.uk/wp-content/uploads/2024/02/bbdf77df-86be-4259-67a0-08d88b1296315C5005CFront20View.jpg) in the earlier [high street study](highstreet-research.json). The file path says February 2024. Capture date and rights are unknown. | Nearly frontal view. Clear paired gables, mouldings, raised piers, signboard and entrance ornament. This is the Kanoo and Greggs reference used for the shop era. |

The [Hampshire tile gazetteer](https://tilesoc.org.uk/tile-gazetteer/hampshire.html) describes the red terracotta window surrounds. I retained the existing base building palette and varied the facing blocks beneath the lower lights.

### Source checksums

SHA-256 of the original JPEG downloads. The first three files are in `runs/portrait/prudential/`. The last is in `runs/centre/highstreet/`.

| File | SHA-256 |
| --- | --- |
| 26134.jpg | `4a8061c7705e027cec0c480e481082821767b7ed14935764686dbd94b1cfd2b5` |
| silvertiger.jpg | `c8d7cf0715efce9bbb7ca39fb3e06d8119df988afd5f7c640b35e6726de5bdf8` |
| 7145562.jpg | `0583a893e2d4315f976ca816c0729b880a2bc4a22f73ff350920c259fb44066a` |
| marco.jpg | `bef8805b777d5547600e7164ca42af05976159030f589c4aa4f3a7c129783e8a` |

## Geometry checks and limits

The [generator](../../scripts/unreal/portrait_prudential.py) adds 24,276 triangles to the upper storeys and entrance surround. I checked projected registration over the existing bays and doors at B01 and in a second near-frontal view from (-982, 1179, 18) towards (-1003, 1179, 23.3) in local metres. The latter is an approximate visual check. Neither camera is a calibrated match to the source photographs.

The broad middle mullions split each four-light run on the first two floors into pairs. The attic centre retains four equal openings. The side gables have raking mouldings, ornamental rosettes and slender supports. The oriel rails use a dark recessed backing to suggest the visible slots. The original transom heights, roof mass, arch curve and shop extents constrain the fit. The rosette pattern, lead colours, small figure and moulding depths are interpretations. No rear elevations or concealed roof details were inferred from these views.
