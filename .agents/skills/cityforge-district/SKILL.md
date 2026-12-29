---
name: cityforge-district
description: Reuse the Southampton CityForge workflow to reconstruct, extend or review a real 3D city district from mapped footprints, elevation grids and photographic evidence. Use for new cities and district pilots in this repository.
---

# Reconstruct a district

Example request

> Use $cityforge-district for Bristol Harbourside. Start with a walkable pilot around the harbour. Build an offline 3D viewer, compare landmarks with photographs and list the most important corrections.

Work from the CityForge repository root. Read `studies/ocean-village/README.md` for the reference build. The Python ocean modules and demo bundler select Southampton by ID, path and coordinate. A new city needs a separate entry point and viewer configuration. Running the ocean commands alone rebuilds Southampton.

## 1. Define a pilot

Choose a compact, representative area with an ordinary street, a distinctive landmark and available elevation coverage. State the chosen boundary if the user left it open. Copy [the project brief](assets/district.md) to `studies/<slug>/README.md` for a new site. Resume existing work from its brief and last verified outputs. Keep local sources, overrides, cameras and attribution with that study. Use separate `runs/<slug>/<revision>/` and `demo/<slug>/` paths. Preserve other districts and earlier comparisons.

## 2. Register the evidence

- Archive the vector extract, surface model (DSM), terrain model (DTM) and permitted reference images. Record source URLs or file IDs, dates, licences, credits, checksums and any processing. Distinguish acquisition dates from publication dates.
- Choose a local projected CRS in metres. Preserve OSM way/relation IDs, versions, holes and complete outlines. Merge overlapping extracts by ID, inspect duplicates, repair invalid polygons and document clipping. Check at least two separated features against the grids for shifts or axis reversal.
- Check raster CRS, transform, extent, vertical datum, units, resolution and missing values. Align grids before subtraction. Use the transform at pixel centres, mask invalid samples in both grids and subtract DTM from DSM. Keep terrain separately. Translate all layers by one documented local origin. Use east/north/up internally and east/up/south in GLB.
- Adapt `studies/ocean-village/osm/project.py` and `extend.py` as examples. Replace bounds, grid offsets, projection, source hashes and river closures. Avoid carrying UK-specific grids or assumed water levels into another city.

## 3. Build the first pass

Sample valid cells within each footprint. Southampton starts with a 1.5 m inset, falls back to the original polygon below 8 m² of remaining area and uses the 90th percentile. Check sample counts, outliers, towers over podiums and stepped roofs. Adjust for local resolution. Where evidence is missing, label mapped heights, estimated storeys or local defaults explicitly. If elevation is unavailable, deliver a labelled footprint-based draft and defer elevation checks.

Build the terrain or document a flat approximation. Cut water from land, buffer roads by class, add paths and exclude occupied areas from planting. Treat bridges and elevated roads separately. Generate walls, storeys, windows and roofs with stable per-feature seeds. Keep separate seeds for landscape and optional props. Add boats only where appropriate and check clearances. Calibrate local styles from references. Keep exceptions keyed to local IDs.

Reuse geometry routines in `src/cityforge/ocean/district.py`, `roofs.py` and `src/cityforge/scene/` where appropriate. Audit hard-coded origins, raster indices in `review.py`, camera conversions in `survey.py`, landmark imports, palettes and coastal assumptions. Keep an ID-to-triangle index through mesh cleanup. Export model.glb and report.json with source and model hashes, height methods, overrides, coverage and flags.

## 4. Review and improve

Compare the highest model triangle with measured heights at matching cells. Record median absolute error, coverage and the fraction over 3 m. Southampton flags over 25% large differences as one review signal. Tune this to the data. Treat fit to training samples as an internal check. Inspect both flagged and unflagged buildings.

Use `studies/ocean-village/photos/README.md` as the comparison pattern. Save reference rights and estimated camera pose. Compare silhouette, openings and materials at the same pose before and after changes. Mark hidden details unknown. Keep a second view independent where possible. Mark any photo used for corrections as reused. Prioritise visible discrepancies, then revise roof zones, facade rules or landmark geometry and repeat the checks.

## 5. Release and expand

Validate and reload the GLB. Check finite geometry, sample selections and IDs, north orientation, scale, credits and matching report checksum. Adapt `demo/ocean-village/` with local titles, bounds, presets, data and comparisons. Remove its automatic Itchen extension for other cities. Test the offline viewer, building selection and export. Keep lighting and material experiments separate from geometry changes.

Save replay commands, environment versions, inputs, output hashes, before/after views and unresolved issues. Rebuild into a fresh directory and compare results. Expand with the same origin, deduplicate boundary features and inspect seams. Report checked coverage separately for the pilot and expansion.
