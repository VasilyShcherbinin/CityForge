"""Retain all Phase 2 eyes and add two vegetation views."""

from pathlib import Path

from portrait_views import VIEWS, main

if __name__ == "__main__":
    main(
        [
            *VIEWS,
            ("East Park edge", -943, 1343, -928, 1372, 1.4, 78),
            ("Above Bar canopy", -991.2, 1162.3, -992, 1180, 2.7, 81),
        ],
        Path("runs/grove"),
    )
