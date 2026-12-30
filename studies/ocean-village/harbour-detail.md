# Harbour Hotel · Ocean Village

The [v2 study](hotel.md) created the stepped Harbour Hotel on its jetty. The [additive detail generator](../../scripts/unreal/harbour_detail.py) follows [way 508688901](https://www.openstreetmap.org/way/508688901) at the actual released location. It leaves the existing terrace plates, glazing, stairs, foundations and roof plant in place.

## Image evidence

The [HGP Architects project gallery](https://hgp-architects.co.uk/projects/harbour-hotel/) was checked on 30 December 2026. The dates of capture and permission to redistribute these photographs are unknown. Keep the originals in private local reference storage. No photographic pixels are incorporated into geometry or textures. See [camera controls and SHA-256 checksums](harbour-poses.json).

| Gallery image | Visible features | Interpretation |
| --- | --- | --- |
| [5 · main basin](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-5-1536x864.jpg) | Curtain wall at the bow, exposed support columns, alternating light and dark vertical panels, thin terrace railings and a rising stair | Add narrower divisions in the commercial bays, pale supports, drape folds, balcony shoe channels and fine end posts. The dark evening glass is a poor guide to daytime tint. |
| [7 · aerial](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-7-1536x864.jpg) | Seating groups and turquoise perimeter seats on the jetty, low round loungers near the tip, rooftop equipment, alternating blind coverage | Add a café terrace with banquettes, tables and daybeds on the previously empty jetty tip. Add vent grilles to the existing plant and varied guest-room curtains. The plans and furniture dimensions are estimates. |

Both images also informed the original model. Fitting the terrace edges at 1536 × 864 pixels gave RMS control residuals of 11.11 px for HotelBasin and 11.83 px for HotelAbove. The cameras are estimated from the model and do not establish real camera coordinates, focal lengths or drone altitude. The survey camera HotelDetail has no corresponding photograph. The projecting stair in the basin view appears closer to the bow in the model than in the photograph. Its alignment remains unresolved. The guard model leaves the view between the rails open. Curtain and reflective strips simulate what is visible through glazing. The original walls remain opaque. Controls do not test these details or independently certify the original model.

## Geometry

Inverse placement of the actual v2 GLB gives 100 × 22 m in plan and 25 m including plant. The arguments in district.py specify 109.3 × 19.8 × 23 m, but that call's scale is absent from the raw geometry copied into the combined district. To keep the details attached, the generator uses local east and north rotated +6.5° about (−115.1, −36.68) and raises local vertical positions by 4.16 m ODN. A pair of opposite glazing points on each of six levels matched the released mesh within 0.000007 m. Recheck the frame before applying the detail to a differently scaled export.

The additional 15,936 triangles use the project's paint, glass and plain materials. The generated surfaces do not change the published building envelope or its height grade. The terrace layout is interpretive, and no collision is added for its furniture.
