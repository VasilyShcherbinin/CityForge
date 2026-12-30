"""Run with UnrealEditor -ExecutePythonScript. Captures use a fresh editor process."""
import json
import re
import statistics
import time
import traceback
from pathlib import Path

import unreal as ue
import cityforge_import as cf

args = ue.SystemLibrary.get_command_line().split()
day = next((arg.split("=", 1)[1] for arg in args if arg.startswith("-CFDay=")), None)
if day is not None and not re.fullmatch("[A-Za-z][A-Za-z0-9_]*", day):
    raise ValueError(day)
full = bool(day) or "-CFFull" in args
street = "-CFStreet" in args
name = day or ("Southampton" if full else "Marina")
root = "/Game/CityForge/" + name
out = cf.DATA.parent / "Saved" / "Review" / name
level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)


def audit():
    files, maps = cf.check(full=full)
    items = ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
    meshes = {a.get_actor_label(): a for a in items if isinstance(a, ue.StaticMeshActor)}
    replacements = {}
    if street:
        import cityforge_street

        if "-CFUrban" in args:
            import cityforge_urban
            cityforge_urban.audit(items, out, root)
            replacements = {item["replaces"]: item for _, item in cityforge_urban.additions() if "replaces" in item}
        else:
            cityforge_street.audit(items, out)
        files = [f for f in files if f["role"] != "garden"]
        meshes = {k: a for k, a in meshes.items() if k.startswith("CF_")}
    if len(meshes) != len(files):
        raise ValueError("Unexpected mesh count")
    api = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    rows = []
    for f in files:
        key = Path(f["file"]).stem
        f = replacements.get(key, f)
        a = meshes[key]
        c = a.static_mesh_component
        m = c.static_mesh
        role = f["role"]
        if (a.get_actor_location() != ue.Vector(0, 0, 0)
                or a.get_actor_scale3d() != ue.Vector(1, 1, 1)
                or a.get_actor_rotation() != ue.Rotator()
                or m.get_name() != Path(f["file"]).stem or c.get_material(0).get_name() != "M_CF_" + role):
            raise ValueError(key)
        rows.append(dict(mesh=key, triangles=m.get_num_triangles(0),
                         source=f["triangles"], colors=api.has_vertex_colors(m),
                         nanite=api.get_nanite_settings(m).get_editor_property("enabled"),
                         uv=api.get_num_uv_channels(m, 0), slots=c.get_num_materials()))
    for role in {f["role"] for f in files} & maps.keys():
        tex = maps[role]
        assets = "/Game/CityForge/Southampton" if day else root
        if not ue.EditorAssetLibrary.does_asset_exist(assets + "/Textures/" + Path(tex["file"]).stem):
            raise ValueError(tex)
    (out / "audit.json").write_text(json.dumps(rows, indent=2))
    ue.log(f"CF audit {len(rows)} meshes, {sum(r['triangles'] for r in rows)} triangles")
    return {a.get_actor_label()[5:]: a for a in items if isinstance(a, ue.CameraActor)
            and a.get_actor_label().startswith("View_")}


def finish():
    ue.unregister_slate_post_tick_callback(handle)
    ue.EditorPythonScripting.set_keep_python_script_alive(False)


def command(value):
    ue.SystemLibrary.execute_console_command(editor.get_editor_world(), value)


def tick(dt):
    global task, started, current
    try:
        elapsed = time.monotonic() - started
        if elapsed > 180:
            raise TimeoutError("Screenshot timed out")
        if task is not None:
            if not task.is_task_done():
                return
            task = None
            started = time.monotonic()
            return
        if current:
            if elapsed < 2:
                return
            if current in {"Marina", "Centre", "Terminus", "Victoria"}:
                if not samples:
                    ue.log("CF profile " + current)
                    command("csvprofile frames=120")
                samples.append(1000 * dt)
                if len(samples) < 180:
                    return
                frames = sorted(samples[30:])
                perf[current] = dict(median_ms=statistics.median(frames),
                                     p95_ms=frames[142], mean_ms=statistics.mean(frames))
                (out / "timings.json").write_text(json.dumps(perf, indent=2))
                samples.clear()
            ue.log("CF capture " + current)
            task = ue.AutomationLibrary.take_high_res_screenshot(
                1920, 1080, (out / (current + ".png")).as_posix(), cameras[current], delay=1.0)
            current = None
            return
        if elapsed < 0.4:
            return
        if not queue:
            ue.log("CF capture complete")
            finish()
            return
        current = queue.pop(0)
        camera = cameras[current]
        editor.set_level_viewport_camera_info(camera.get_actor_location(), camera.get_actor_rotation())
        started = time.monotonic()
    except Exception:
        ue.log_error(traceback.format_exc())
        finish()


if "-CFBuild" in args and "-CFUrban" in args and street and day:
    import cityforge_urban
    cityforge_urban.build(day)
elif "-CFBuild" in args and street and day:
    import cityforge_street
    cityforge_street.prepare()
    cityforge_street.build(day)
elif "-CFBuild" in args and day:
    import cityforge_daylight
    cityforge_daylight.build(day)
elif "-CFBuild" in args:
    cf.build(full=full)
else:
    if not level.load_level(root + "/L_" + name):
        raise RuntimeError(root)
    out.mkdir(exist_ok=True, parents=True)
    cameras = audit()
    if "-CFSurvey" in args and "-CFUrban" not in args:
        import cityforge_urban
        cameras.update(cityforge_urban.cameras())
    queue = ["Marina", "Hotel", "Basin"]
    if full:
        queue += sorted(set(cameras) - set(queue))
    for option in args:
        if option.startswith("-CFViews="):
            queue = option.split("=", 1)[1].split(",")
            if not set(queue).issubset(cameras):
                raise ValueError(queue)
    started = time.monotonic() + 6
    current = task = None
    samples = []
    perf = {}
    handle = ue.register_slate_post_tick_callback(tick)
    ue.EditorPythonScripting.set_keep_python_script_alive(True)
