"""Horizon terminal portal frame in quay-local metres, shared by mesh and drive grid.

Registration from the frontal photographs in horizon.json. The two inner
uprights flank the crossing. Each V meets at its own foot, offset from
the nearest column, with three pairs on either side.
"""

CENTER = 54.5
DEPTH = 100.183
OFFSETS = (6.106, 15.427, 24.744, 34.064, 43.382, 52.479)
COLUMNS = tuple(sorted(CENTER + side * x for side in (-1, 1) for x in OFFSETS))
BRACES = tuple(
    (CENTER + side * OFFSETS[j], CENTER + side * foot, CENTER + side * OFFSETS[j + 1])
    for side in (-1, 1)
    for j, foot in ((0, 9.618), (2, 27.231), (4, 44.826))
)
