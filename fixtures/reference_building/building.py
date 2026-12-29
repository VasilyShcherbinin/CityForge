"""Reviewed synthetic south facade. No access to the expected schedule."""

from cityforge.sdk import assemble, wall_slot, add_opening, finalize


def build_building(spec):
    building = assemble(spec)
    for band in spec.storeys:
        for x in (2, 6, 10):
            door = band.index == 0 and x == 6
            kind = "door" if door else "window"
            slot = wall_slot(
                building,
                band.id,
                "zone0_0_0",
                u_m=x,
                z_m=0 if door else 0.9,
                width_m=1.2,
                height_m=2.1 if door else 1.2,
            )
            add_opening(building, slot, kind=kind, opening_id=f"{band.id}_{kind}_{x}")
    return finalize(building)
