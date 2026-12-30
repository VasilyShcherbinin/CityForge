# Atlantic Close and Pacific Close frontage study

The SurveyPhoto05 views for `W188728647` and `W188728692` show oversized
four-light stacked bays. The address photographs show a mixture of smaller
casements, projecting bays, dormers and balcony doors. This layer covers
the 15 Atlantic and Pacific Close entries in [photo-homes.json](photo-homes.json).
That index records the way IDs, address, source pages, image URLs and hashes.
For a closer view, the listing CDN also served the same photos at
`_max_656x437` in place of `_max_296x197`. The larger views were checked on
30 December 2026 for Atlantic 1, 10, 11, 12, 61 and Pacific 1, 2, 6, 11.
Photography remains with the original listing photographers. No image
is included in the generated geometry or committed here.

## Reading the elevations

* The overlapping Atlantic 8, 10, 11 and 12 views show an end brick gable
  over a blue balcony, smaller white dormers, a taller blue vertical bay
  and another balcony. Nos. 1 and 6 have related blue bays in their
  group views. Narrow shadow joints and side lights separate the blue
  cladding boards from the glazing. The white entrance and panelled blue
  garage switch sides between plots. The garage at the end of the row
  appears blue and white in different listing photographs.
* Atlantic 58 and 59 show substantial blue framed decks. The 61 group
  has a mirrored pair of narrow and broad casements with the dormers
  closer to the shared wall. The allocation across 61 and 62 is inferred.
  The 7 photograph shows the garden side. Its street balcony treatment
  comes from the adjacent 6 group view. Its conservatory is unresolved.
* Pacific 1 has narrow lights alongside broader windows, pale arch keys
  and a former vehicle opening with full-height glazing. Pacific 6 shows
  white roller garage slats, dark entrance doors and a nearby angular
  oriel whose exact plot is uncertain. The wider footprint at 11 receives
  two buff bays with separate garages based on the wide group view.
  The 2 waterside photograph shows green balcony crosses under a white
  projecting gabled bay. That treatment is on the existing balcony side
  only. Exact boundaries within this group need confirmation.

## Rebuild and limitations

Include [photo_bays](../../scripts/unreal/photo_bays.py) after
`photo_homes` in `photo_export.py`. Both use the checked v2 model and report.
The frontage is located from the original door pane and wall basis. At
Pacific 2 the balcony plane locates the garden side. Building coordinates,
ridge vertices and terrain are untouched. The new opaque frontage projects
608 mm from the original masonry, just beyond the old 568 mm sill projection.
This additive approach shifts visible doors forward. It also needs a steep
lower tiled roof section to hide the original upper glazing. Check roof
junctions, exposed ends, window reflections and vehicle clearance in Unreal
before considering these a photographic match. Roof pitch, sill dimensions
and colours are estimates.

The independent geometry check emitted 15 non-empty groups and 10,523
finite triangles with positive area. A local front projection of the 14
streetside overlays was reviewed separately from Unreal. The actual level
needs its own rendered review including oblique waterfront views.
