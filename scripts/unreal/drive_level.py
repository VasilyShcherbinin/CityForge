"""Run from UnrealEditor with -ExecutePythonScript, after building CityForgeDrive."""

import hashlib
import json
import shutil
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

root = "/Game/CityForge/Drive"
saved = cf.DATA.parent / "Saved"
mesh_dir = saved / "DriveCar"
ground = saved / "DriveGround/ground.bin"
mode = ue.load_class(None, "/Script/CityForgeDrive.CityDriveMode")
if not mode or ground.stat().st_size != 28792116:
    raise RuntimeError("Build the drive plugin and ground data first")
if ue.EditorLoadingAndSavingUtils.get_dirty_map_packages():
    raise RuntimeError("Unsaved map")
if street.db.does_asset_exist(root + "/L_Drive"):
    raise RuntimeError("Drive level already exists")
parked = json.loads((saved / "Parking/cars.json").read_text())
files = json.loads((mesh_dir / "manifest.json").read_text())["files"]
if len(files) != 13:
    raise RuntimeError("Expected 13 car parts")
for item in files:
    if (
        hashlib.sha256((mesh_dir / item["file"]).read_bytes()).hexdigest()
        != item["sha256"]
    ):
        raise RuntimeError(item["file"])
    path = root + "/Meshes"
    key = path + "/" + Path(item["file"]).stem
    mesh = (
        street.db.load_asset(key)
        if street.db.does_asset_exist(key)
        else cf.load_asset(ue, path, item, True, mesh_dir)
    )
    if mesh.get_num_triangles(0) != item[
        "triangles"
    ] or not street.api.has_vertex_colors(mesh):
        raise RuntimeError(key)

if not street.level.new_level_from_template(
    root + "/L_Drive", "/Game/CityForge/CityDetail/L_CityDetail"
):
    raise RuntimeError(root)
world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
settings = world.get_world_settings()
settings.modify()
settings.set_editor_property("default_game_mode", mode)
actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
for a in actors.values():
    if isinstance(a, ue.PlayerStart):
        street.actors.destroy_actor(a)
start = street.actors.spawn_actor_from_class(
    ue.PlayerStart, ue.Vector(-47200, -17505, 410), ue.Rotator(yaw=1.3)
)
start.set_actor_label("Canute Road - eastbound")
for item in street.read_files():
    group = item["group"]
    if not group.startswith("Car"):
        continue
    host = actors[Path(item["file"]).stem]
    c = host.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
    host.modify()
    c.modify()
    c.clear_instances()
    transforms = [
        ue.Transform(
            location=ue.Vector(x * 100, -y * 100, z * 100),
            rotation=ue.Rotator(pitch=pitch, yaw=-yaw, roll=roll),
            scale=ue.Vector(size, size, size),
        )
        for x, y, z, yaw, pitch, roll, size in parked[group]
    ]
    c.add_instances(transforms, False, True, False)
    if c.get_instance_count() != len(transforms):
        raise RuntimeError(group)
street.actors.select_nothing()
shutil.copyfile(ground, cf.DATA.parent / "Content/CityForge/Drive/ground.bin")
if not street.level.save_current_level():
    raise RuntimeError(root)
ue.log("CityForge Drive level saved")
