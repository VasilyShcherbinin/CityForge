"""Optional geospatial adapter for pinned Environment Agency 2022 composites."""

import json
from pathlib import Path

import shapely
from shapely.affinity import translate

from cityforge.compiler import digest
from cityforge.compiler.artifacts import ROOT
from cityforge.contracts.base import require

STUDIES = ROOT / "studies"
SITES = {
    "st_marys": ("southampton-evidence", "st-marys", 442580, 111690, 70, 90),
    "bargate": ("second-site", "second-site", 441975, 111660, 40, 40),
}
GRID = "uk_os_OSTN15_NTv2_OSGBtoETRS.tif"
GRID_HASH = "5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa"


def load_site(site, grid_dir: Path):
    import pyproj
    import rasterio

    dataset, outline, east, north, rows, cols = SITES[site]
    folder = STUDIES / dataset
    hashes = json.loads((folder / "results.json").read_text())["sha256"]
    footprint = STUDIES / outline / "footprint.geojson"
    for file in [footprint, folder / "dsm.tif", folder / "dtm.tif"]:
        require(digest(file) == hashes[file.name], "source digest mismatch")
    grid = grid_dir.resolve() / GRID
    require(digest(grid) == GRID_HASH, "incorrect OSTN15 grid")
    projection = pyproj.Transformer.from_pipeline(
        "+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad "
        f"+step +inv +proj=hgridshift +grids={grid} "
        "+step +proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 +x_0=400000 "
        "+y_0=-100000 +ellps=airy"
    )
    feature = json.loads(footprint.read_text())
    world = shapely.transform(
        shapely.geometry.shape(feature["geometry"]),
        projection.transform,
        interleaved=False,
    )
    plan = translate(world, xoff=-east, yoff=-north)

    def read(name):
        with rasterio.open(folder / name) as r:
            require(
                r.crs
                and r.crs.to_epsg() == 27700
                and r.count == 1
                and r.shape == (rows, cols)
                and r.transform == rasterio.Affine(1, 0, east, 0, -1, north),
                "misaligned grid",
            )
            heights = r.read(1, masked=True)
            require(heights.count() == heights.size, "missing coverage")
            return heights.data.astype(float)

    metadata = {
        "site": site,
        "origin_EN_m": [east, north],
        "crs": "EPSG:27700",
        "vertical": "EA composite 2022 metres ODN, surface minus terrain",
        "map": feature["properties"],
        "sha256": hashes | {GRID: GRID_HASH},
        "area_m2": plan.area,
    }
    return plan, read("dsm.tif") - read("dtm.tif"), metadata
