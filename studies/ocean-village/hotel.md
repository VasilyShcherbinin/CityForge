# Southampton Harbour Hotel

The [architect's project page](https://hgp-architects.co.uk/projects/harbour-hotel/) describes the jetty, concrete frame and terrace setbacks. These published HGP views were visually inspected for the procedural exterior.

| View | What informed the model |
| --- | --- |
| [Aerial view over the moorings](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-7-1536x864.jpg) | Five projecting terrace edges below a shorter roof, rounded corners, tables, rooftop equipment, landward slatted canopy, short stairs. |
| [View from the main basin](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-5-1536x864.jpg) | Dark mullions, double-height glazing, white horizontal trim, long outer stair and the curved transition between roof heights. |
| [View along the jetty](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-6-768x432.jpg) | Relative placement of the stepped end, round jetty tip, moorings, basin and neighbouring towers. |

[J&B Hopkins](https://www.jbhopkins.co.uk/portfolio/harbour-hotel-ocean-village/) also identifies the ground-floor restaurant, double-height event space and roof bar. No images are embedded or required at runtime.

## Placement and limits

`cityforge.ocean.hotel.build(length, width, height)` takes the scene's external bounding dimensions in metres, including plant. The origin is the centre of that rectangle at paving level. In local plan the stepped end faces +X and the main basin is on the +Y side. In the returned Y-up GLB these directions are +X and −Z respectively. Apply the site transform once. The scene supplies the jetty separately.

Storey heights, setbacks, bays, furniture, stair runs and plant layout are visual approximations scaled to the input envelope. The model represents the exterior only. Opaque tinted surfaces stand in for reflective glass, with open guard rails. Components can intersect at joins. The geometry is for visualisation and does not establish structural or access dimensions.
