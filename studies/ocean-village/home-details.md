# Street-level detail for small homes

[Street examples and evidence limits](homes.md) still govern material and layout choices. The dimensions below are modelling defaults. The source photographs do not establish individual window sizes, positions, recess depths or the actual entrance to each house.

The primary frontage retains the previous camera score, door position, bay rules and random draws. On a stepped or divided frontage, up to two additional exposed segments receive a plinth, eaves trim and one or two window columns. Their outward normals must align with the primary frontage (dot product above 0.8), their midpoints must lie within 2.6 m of its plane and they must face the street camera. The district's existing shared-wall check applies before selection. Setbacks, partial party walls and other obstructions can still make the predicted opening wrong.

For each ordinary front window the builder removes a rectangle from the wall, fills four tapered reveals and sets the glass 115 mm inside. The sill projects 135 mm, and the single entrance threshold projects 290 mm at a height of 95 mm. Bays and rear openings keep their previous treatment. All details belong to their original building assembly. Roof shape, fitted heights, ground level and the random stream inherited by the roof builder stay under the existing district workflow.

## Suggested checks

- Inspect the upper and lower windows on the stepped frontage of 106 Bernard Street (way/235654697) from local eye (−552, 410, 4.25), target (−553, 418.5, 6.3), 24 mm lens. Check the secondary frontage alongside the door.
- For 85 Bridge Road (way/759985777), use eye (947.65, 687.97, 4.25), target (947.8, 697.05, 5.8), 18 mm lens. Check the recessed wing on the left.
- Run `.venv/bin/python -m pytest -q tests/ocean/test_home_details.py` to check the wall cutout, threshold winding, budget on a stepped fixture, blank party walls, eave limit and seed stability.

A standalone stress check on the 2,739 home outlines from the original citywide report emitted a median of 140 and mean of 164 facade triangles. No non-finite or zero-area triangles occurred. The check treated all edges as exposed and estimated pitched eaves at 1.5 m below the reported peak with a 2.3 m minimum. These figures exclude roofs and do not measure final scene performance.
