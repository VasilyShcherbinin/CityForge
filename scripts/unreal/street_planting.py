"""Planting corrections at Buriton, Pear Tree, Richmond, Obelisk, Portsmouth and College Roads.

Keep both HISM halves and their original rotations and scales. The first
three trunk radii come from drive_ground.add_props, the rest from area_layout.
Positions in metres ENU, using the original ground offsets for the two sets.
"""

from collections import defaultdict

# ID, variant, inherited xy, new xyz, collision radius, original and new cells
MOVES = (
    # No. 5 College Road has a bare driveway. The verge behind the
    # sign near No. 1 has a surveyed crown in the May 2024 flight.
    ("way/808509746", 1, (999.102, -282.686), (973.132, -302.217, 18.017), 0.4608702, 2, 2),
    ("way/760501785", 0, (1094.799, 509.101), (1090.83, 510.56, 23.809), 0.4886, 3, 3),
    ("way/760501785", 3, (1100.078, 508.501), (1105.52, 509.43, 24.118), 0.44968, 4, 4),
    ("way/66084295", 3, (1119.374, 969.979), (1117.68, 974.34, 29.157), 0.41838, 2, 1),
    (
        "way/184122066",
        3,
        (-1392.29073, 618.37428),
        (-1399.55, 632.59, 2.8405),
        0.54,
        3,
        4,
    ),
    # Clear the stepped left entrance at the east end of the Obelisk pair.
    ("way/809291651", 3, (1084.493, -53.584), (1086.039, -54.21, 19.16072), 0.4, 2, 2),
    # Keep the EFES stop and its shelter clear of the original trunk.
    ("way/814926737", 3, (852.52245, 288.78683), (845.098, 289.317, 12.99619), 0.54, 4, 3),
)


def targets(keys):
    result = defaultdict(dict)
    for key, group, origin, xyz, *_ in MOVES:
        if key in keys:
            for part in ("bark", "foliage"):
                label = f"SM_CF_Tree{group}_{part}_0"
                result[label][tuple(round(v, 3) for v in origin)] = xyz
    return dict(result)


def position(values):
    return tuple(round(v, 3) for v in values[:2])


def relocate(actors, ue, keys):
    for label, moves in targets(keys).items():
        actor = actors[label]
        component = actor.get_component_by_class(
            ue.HierarchicalInstancedStaticMeshComponent
        )
        actor.modify()
        component.modify()
        pending = []
        for i in range(component.get_instance_count()):
            pose = component.get_instance_transform(i, world_space=True)
            p = pose.translation
            old = position((p.x / 100, -p.y / 100))
            if old in moves:
                x, y, z = moves.pop(old)
                pose.translation = ue.Vector(x * 100, -y * 100, z * 100)
                pending.append((i, pose))
        if moves:
            raise ValueError(("Missing inherited tree", label, moves))
        for i, pose in pending:
            if not component.update_instance_transform(
                i, pose, world_space=True, mark_render_state_dirty=True, teleport=True
            ):
                raise ValueError(("Tree move failed", label, i))


def verify(before, after, keys):
    """Match exactly everywhere except the moved transforms (sub-mm rounding)."""
    if before.keys() != after.keys():
        raise ValueError("Tree groups")
    jobs = targets(keys)
    for label, rows in before.items():
        moves = jobs.pop(label, {})
        new = list(after[label])
        old = []
        for row in rows:
            xy = position(row)
            if xy not in moves:
                old.append(row)
                continue
            target = (*moves.pop(xy), *row[3:])
            found = [
                r
                for r in new
                if len(r) == 6 and all(abs(a - b) < 0.0001 for a, b in zip(target, r))
            ]
            if len(found) != 1:
                raise ValueError(("Tree pose", label, target))
            new.remove(found[0])
        if moves or sorted(old) != sorted(new):
            raise ValueError(("Unexpected tree change", label))
    if jobs:
        raise ValueError("Missing tree groups")


def pits(data, keys):
    """Relocate only the inherited trunk footprints, before adding garden walls."""
    import drive_ground as drive
    import numpy as np
    import shapely as sh

    out = bytearray(data)
    grid = np.frombuffer(out, "u1", count=int(np.prod(drive.SHAPE))).reshape(
        drive.SHAPE
    )
    mask = np.zeros_like(grid)
    for key, _, xy, xyz, r, src, dst in MOVES:
        if key not in keys:
            continue
        for coord, count, expected in ((xy, src, drive.SOLID), (xyz[:2], dst, 0)):
            shape = sh.Point(coord).buffer(r, quad_segs=4 if r < 0.54 else 16)
            drive.stamp(mask, shape, 1)
            idx = np.flatnonzero(mask)
            if len(idx) != count or not (grid.flat[idx] == expected).all():
                raise ValueError(("Tree pit conflict", key, coord))
            grid.flat[idx] = drive.SOLID - expected
            mask.flat[idx] = 0
    return bytes(out)
