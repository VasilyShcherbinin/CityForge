---
name: cityforge-improve-area
description: Improve an existing part of CityForge's Southampton map in Unreal. Use for district, street or landmark audits, photo and LiDAR corrections, Recognisable or Photographically Matched building passes, streets, vegetation, materials, lighting and verified driving levels. For a new city or source-data pilot use cityforge-district.
---

# Improve a Southampton area

Work from the CityForge repository root. Preserve the user's scope. For a question or an audit, inspect and report without editing the scene. For an implementation request, carry the selected work through actual Unreal renders, correction and verification. A single landmark can skip unrelated district passes.

## Establish the baseline

1. Inspect the current branch, local instructions and dirty files. Follow the existing development branch. Identify the active driving level, its verified parent chain and the latest relevant audit. The newest folder may be an unfinished trial. The driving map and latest quality register can differ. Record both. Read [Unreal workflow](references/unreal.md) for discovery, capture and installation.
2. Use [the scope helper](scripts/scope.py) with the project's Python. Run `--list` first. Choose a geographic group, existing study register, exact street, local bounds or explicit OSM IDs. Read [selection and evidence](references/evidence.md) for commands, boundaries and grade criteria. State which area and exceptions you chose. Pin the full selection before editing. Compare it to the prior studies and include linked structures deliberately.
3. Save matching street, oblique and skyline views before changing geometry. Inspect a representative route. List missing or duplicate meshes, roof and position warnings, obscured landmarks, unsupported generic fronts and public-space issues. Distinguish real defects from camera, shadow, survey and date differences. Show early renders during a longer build.

## Choose the appropriate passes

For a broad request, start with a representative street and its landmark. Continue by contiguous blocks until the requested scope is covered or specific gaps are documented. Keep track of completed, blocked and untouched IDs. Preserve earlier verified work. Do not run every pass for a narrow fix.

| Focus | Work and evidence |
|---|---|
| Building identity | Inspect individual IDs, starting with missing and suspect records, skyline landmarks and high-visibility routes. Check footprints, heights, ground, setbacks, roofs, entrances, orientation and through routes before refining detail. Use the Centre study for broad batches. |
| Landmark accuracy | Find multiple real photographs from different directions for major buildings. Compare proportions, opening counts and bays against measures. Rebuild the surrounding approach, signs, paths, stairs and railings when in scope. Check long views as well as close-ups. Use Westquay and Kimber's Tower as examples. |
| Materials and glazing | Inspect street-scale material size, normals, roughness, colour and UVs. Add recesses, reveals, reflective glazing and credible interior depth. Test close, oblique and distant angles with the same light. |
| Streets and public spaces | Follow actual roads, crossings, kerbs, drains, paving, signs, lamps, seating and accessibility routes. Place vehicles and people plausibly. Check collision, door clearance, sightlines and road markings against the terrain. |
| Planting, water and light | Use locally plausible species, canopy forms, grass, leaf litter and seasonal colour. Separate sheltered and open water where relevant. Match the inherited weather and time of day unless changing the look is requested. Keep buildings visible. |
| Photographic review | Compare the reopened UE result with each building's reference. Revisit errors by severity. Preserve unknowns and unverified elevations. Apply the existing grading rubric individually. |

For a large batch, separate research by street or ID range when parallel work is authorized. Give each worker exclusive output paths. Keep shared mesh export, map creation, camera capture and installation under one coordinator.

## Verify and deliver

- Make source changes reproducible. Use a fresh study, staging directory and UE level derived from the verified map. Preserve survey alignment, unaffected geometry, materials, traffic and collision. Keep release archives, reference photos, imported packages, caches and large generated outputs out of Git.
- Reopen in a fresh editor process. Inspect the actual matched images, investigate regressions, and rerender affected views. Verify the inventory and drive grid, compare timings when rendering cost changes, and check the new audit against the pinned selection. See [Unreal workflow](references/unreal.md).
- For an authorized deployment, verify the installed copy and driving tests before switching any existing shortcuts. Retain rollback paths. Stay within any request for preview, analysis or suggestions only.
- Report the active level, before/after links, photographic sources, changed counts, grade coverage, residual discrepancies and test outcomes. Distinguish implemented work from recommendations, and a trial block from the whole district. Record the exact replay commands and next unresolved IDs. Never infer that a district is photorealistic from the grade totals.
