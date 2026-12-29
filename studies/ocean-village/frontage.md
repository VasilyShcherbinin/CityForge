# Ocean Village · Waterfront façades

[Start at Moresby](../../demo/ocean-village/index.html#way/184359510) or [open Alexandra Quay](../../demo/ocean-village/index.html#way/516805504). Select **Waterfront façades** to step through six records, then **Compare façades** to inspect the immediate change from commit dcb85b2. The older **Compare renders** button uses the earlier district baseline described in the [roof review](revision.md). Both comparisons show renders made from matching cameras. Reference photographs open separately.

## Visual evidence

- [HGP Architects’ Admiral’s Quay project](https://hgp-architects.co.uk/projects/admirals-quay/) describes a shared podium garden. Its [waterfront photograph](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-admirals_quay-15-540x960.jpg) informed the contrasting glazed blade and projecting dark decks at Moresby and the warm orange return below grey upper floors at Hawkins. The [glazing detail](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-admirals_quay-4-960x540.jpg) informed pane divisions, opening lights and reflective balcony fronts.
- The [MDL gallery](https://www.mdlmarinas.co.uk/marinas/mdl-ocean-village-marina/photo-gallery/) shows pale piers alternating with dark balcony stacks at the western quay. The [panorama](https://commons.wikimedia.org/wiki/File:Ocean_village_panorama.jpg) helps locate the shopfronts and promenade relative to the hotel.
- The [frontage builder](../../src/cityforge/ocean/frontage.py) preserves the previously fitted storey totals and roof plates. The three lower records are ways 519433062, 509291787 and 410661848. Glazing, doors, awnings and planting represent the appearance of this frontage. Individual tenancies, exact frame spacing, materials, rear elevations, café seating and the low roof planting are inferred. No reference images or Google imagery are embedded. Transparency on the balcony sheets is supplied in Blender and the viewer. Other GLB consumers may show opaque sheets.

## Checks and limits

The previous western display extension accidentally overlapped the basin. Its new area is restricted to points outside the survey rectangle. A test intersects the upward-facing ground triangles with the mapped basin, allowing 1 cm of edge tolerance. Compare the boat and quay positions as well as the buildings in the close-ups.

All three tower checks still cover 2,342 cells. Their combined count of absolute differences over 3 m changed from 642 to 641. The ray checks include projecting slabs and balcony rails. Hawkins’ median difference rose from 1.20 to 1.23 m, Moresby stayed at 2.66 m and Alexandra Quay stayed at 0.63 m. The two towers and all three commercial estimates remain flagged. These checks say little about the accuracy of windows and finishes. Dated, straight-on photographs of the retail elevations would help verify the next pass.

The [review record](batch.json) preserves the immediate previous GLB hash and prior fit for the six buildings. Recreate the paired renderings with the [existing workflow](revision.md#replay), using the previous GLB for the before images, the current GLB for the after images and the camera names `admirals quay`. Rebundle after rendering.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Poly Haven lighting, CC0.
