# Fallen leaves in the autumn street study

The supplied park and street references show sparse leaves on grass and hard surfaces under deciduous crowns. The shapes and placement here are procedural. Neither New York imagery nor surveyed leaf positions are embedded.

First generate the views and tree positions as described in [October afternoon](../../docs/OCEAN_AUTUMN.md). Run `runs/street-venv/Scripts/python.exe scripts/unreal/autumn_litter.py` at the repository root with the prepared Fronts01 map, Urban tree list, Realm layout, Realm street archive and v2 marina FBXs. This produces a one-entry manifest and `SM_R_Autumn_plain.fbx` in `unreal/CityForge/Saved/Autumn/Litter`. Use the ordinary CityForge FBX importer at world origin with the Finish plain vertex-colour material.

The generator uses the Urban and Realm tree positions inside the marina pilot, excluding three tree placements removed during the earlier photo study. It samples wind-aligned patches and scattered outliers around 688 original and 129 new tree positions. The density is higher on the Canute Road approach and Ocean Village streets. The existing half-metre driving grid rejects solid cells and road interiors. The topmost intersecting surface triangle supplies each leaf's height and slope. Kerbs, grates and road markings from the Realm cast mesh exclude a sample wherever they are the top surface.

The verified export has 16,000 folded leaves and 128,000 triangles. The supporting geometry comprises 9,883 centres on the grass sheet, 1,744 on asphalt, 3,940 on terrain and 433 on Realm paving. A shader can display a different finish on part of a sheet.

The generator reads back the exported vertices, winding, colour channel and UVs. An independent regeneration agreed with the FBX positions to within 0.04 mm. Each centre is 5 mm above its supporting plane to reduce depth fighting. Small edges may intersect raised details across a triangle boundary. The leaves are decorative, stationary and do not affect the driving grid.
