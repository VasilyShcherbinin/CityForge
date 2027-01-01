"""Unreal -ExecutePythonScript. Capture an independent pass of each survey camera."""

import json
import re
import time
import traceback
from pathlib import Path

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

cmd = ue.SystemLibrary.get_command_line().split()


def arg(key, default):
    value = next(
        (s.split("=", 1)[1] for s in cmd if s.startswith("-CF" + key + "=")), default
    )
    if not re.fullmatch("[A-Za-z0-9_]+", value):
        raise ValueError(value)
    return value


level = arg("Level", "Drive")
study = arg("Study", "empress")
dest = cf.DATA.parents[2] / "runs" / study
if study in ("centre", "portrait") and "-CFAngles" in cmd:
    dest = dest / "angles"
if study == "station":
    dest = dest / "fit"
out = dest / level
if study in ("oldtown", "oldport", "oldwest", "oldcore", "oldmatch", "citypass"):
    study = "centre"
if study in ("portrait", "grove", "precinct", "tower", "station", "parade"):
    study = "benchmark"  # Share exposure, capture timing and scene inventory.
if study == "finish" and "-CFShadowDetail" in cmd:
    out = out / "detail"
out.mkdir(exist_ok=True, parents=True)
specs = json.loads((dest / "poses.json").read_bytes())
selection = arg("Cameras", "All")
if selection != "All":
    names = set(selection.split("_"))
    specs = [s for s in specs if s["name"] in names]
    if len(specs) != len(names):
        raise ValueError(selection)
# Surface changed sites early while retaining the entire comparison run.
priority = arg("FirstCameras", "None")
if priority != "None":
    labels = priority.split("_")
    order = {label: i for i, label in enumerate(labels)}
    if len(labels) != len(order) or not order.keys() <= {s["name"] for s in specs}:
        raise ValueError(priority)
    specs.sort(key=lambda s: order.get(s["name"], len(order)))
if not street.level.load_level(f"/Game/CityForge/{level}/L_{level}"):
    raise RuntimeError(level)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
world = editor.get_editor_world()
if world.get_name() != "L_" + level:
    raise RuntimeError(f"Unexpected world {world.get_name()} for {level}")
if study in (
    "finish",
    "realm",
    "tide",
    "photo",
    "fronts",
    "autumn",
    "areas",
    "centre",
    "benchmark",
):
    inventory = {}
    for actor in street.actors.get_all_level_actors():
        if not isinstance(actor, ue.StaticMeshActor):
            continue
        c = actor.static_mesh_component
        if not c.static_mesh or not c.get_material(0):
            continue
        inventory[actor.get_actor_label()] = [
            c.static_mesh.get_name(),
            c.get_material(0).get_path_name(),
            c.static_mesh.get_num_triangles(0),
        ]
    if level.startswith(
        ("SurveyPortrait", "SurveyGrove", "SurveyPrecinct", "SurveyParade")
    ):
        volumes = [
            a
            for a in street.actors.get_all_level_actors()
            if isinstance(a, ue.PostProcessVolume) and a.get_editor_property("unbound")
        ]
        settings = volumes[0].get_editor_property("settings")
        if not all(
            settings.get_editor_property(
                k + "lumen_front_layer_translucency_reflections"
            )
            for k in ("override_", "")
        ):
            raise ValueError("Shop reflections lost")
    if study in ("tide", "photo", "fronts", "autumn", "areas", "centre", "benchmark"):
        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import tide_sky

        if study in ("areas", "centre", "benchmark") or (
            study == "autumn" and level.startswith("SurveyAutumn")
        ):
            import autumn_sky as tide_sky

        (out / "sky.json").write_text(
            json.dumps(tide_sky.state(street.actors), indent=2)
        )
    if study in (
        "realm",
        "tide",
        "photo",
        "fronts",
        "autumn",
        "areas",
        "centre",
        "benchmark",
    ):
        inst = {}
        trees = {}
        for a in street.actors.get_all_level_actors():
            h = a.get_component_by_class(ue.HierarchicalInstancedStaticMeshComponent)
            if h:
                if study in (
                    "autumn",
                    "areas",
                    "centre",
                    "benchmark",
                ) and a.get_actor_label().startswith("SM_CF_Tree"):
                    transforms = []
                    for index in range(h.get_instance_count()):
                        t = h.get_instance_transform(index, world_space=True)
                        p = t.translation
                        s = t.scale3d
                        transforms.append(
                            [p.x / 100, -p.y / 100, p.z / 100, s.x, s.y, s.z]
                        )
                    trees[a.get_actor_label()] = transforms
                inst[a.get_actor_label()] = [
                    h.get_instance_count(),
                    h.static_mesh.get_name(),
                    h.get_material(0).get_path_name(),
                ]
        if trees:
            (out / "trees.json").write_text(json.dumps(trees))
        (out / "instances.json").write_text(json.dumps(inst, indent=2))
    (out / "surfaces.json").write_text(json.dumps(inventory, indent=2))
family = {
    "empress": "Empress",
    "quay": "Quay",
    "suspects": "Survey",
    "village": "SurveyVillage",
}.get(study)
if family and level.startswith(family):
    actual = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    for item in json.loads(
        (cf.DATA.parent / f"Saved/{family}Base/manifest.json").read_bytes()
    )["files"]:
        mesh = actual[item["actor"]].static_mesh_component.static_mesh
        if mesh.get_name() != Path(item["file"]).stem:
            raise ValueError(item["actor"])
    for item in json.loads(
        (cf.DATA.parent / f"Saved/{family}/manifest.json").read_bytes()
    )["files"]:
        key = Path(item["file"]).stem
        component = actual[key].static_mesh_component
        mesh = component.static_mesh
        if (
            family in ("Quay", "Survey", "SurveyVillage")
            and item["role"] == "tile"
            and component.get_material(0).get_name() != "M_CF_slate"
        ):
            raise ValueError("Wrong slate material")
        if mesh.get_num_triangles(0) != item[
            "triangles"
        ] or not street.api.has_vertex_colors(mesh):
            raise ValueError(key)
    ue.log(f"{family} mesh persistence verified")

for value in [
    "r.EyeAdaptation.CachedLightingPreExposure 8",
    "r.Shadow.Virtual.Clipmap.FirstLevel "
    + ("9" if "-CFShadowDetail" in cmd else "13"),
    "r.Shadow.Virtual.Clipmap.LastLevel 14",
    "r.Shadow.Virtual.NormalBias 1.25",
    "r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1536",
]:
    ue.SystemLibrary.execute_console_command(world, value)


def enu(v):
    return v[0], -v[1], v[2]


def finish():
    ue.unregister_slate_post_tick_callback(handle)
    ue.EditorPythonScripting.set_keep_python_script_alive(False)


def tick(dt):
    global camera, task, since
    try:
        elapsed = time.monotonic() - since
        if elapsed > 160:
            raise TimeoutError()
        if task:
            if task.is_task_done():
                task = camera = None
                specs.pop(0)
                since = time.monotonic()
            return
        if not specs:
            ue.log("Building capture complete")
            finish()
            return
        spec = specs[0]
        label = spec["name"]
        w, h = spec["size"]
        if camera is None:
            camera = street.camera(
                "Check" + label, enu(spec["eye"]), enu(spec["target"]), spec["fov"]
            )
            component = camera.get_component_by_class(ue.CameraComponent)
            component.set_aspect_ratio(w / h)
            component.set_editor_property("constrain_aspect_ratio", True)
            editor.set_level_viewport_camera_info(
                camera.get_actor_location(), camera.get_actor_rotation()
            )
            since = time.monotonic()
            return
        if elapsed < (
            2.2
            if study == "benchmark"
            else (0.14 if label[1:].isdigit() else 0.55)
            if study in ("photo", "fronts", "autumn", "areas", "centre")
            else 1.3
            if study in ("village", "finish", "realm", "tide")
            else 1.65
            if study == "suspects"
            else 3
        ):
            return
        scale = 2 if w < 1000 or study == "benchmark" else 1
        ue.log("Building capture " + label)
        task = ue.AutomationLibrary.take_high_res_screenshot(
            w * scale,
            h * scale,
            (out / (label + ".png")).as_posix(),
            camera,
            delay=0.35
            if study == "benchmark"
            else 0.055
            if study in ("photo", "fronts", "autumn", "areas", "centre")
            else 1.0,
        )
    except Exception:  # noqa: BLE001 - release the editor's tick handler on any failure
        ue.log_error(traceback.format_exc())
        finish()


since = time.monotonic()
task = camera = None
handle = ue.register_slate_post_tick_callback(tick)
ue.EditorPythonScripting.set_keep_python_script_alive(True)
