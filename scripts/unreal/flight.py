"""Render a 24 fps camera move from ClearDay or a separate marina study."""

import re
import time
import traceback
from pathlib import Path

import unreal as ue

level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
name = next(
    (
        s.split("=")[1]
        for s in ue.SystemLibrary.get_command_line().split()
        if s.startswith("-CFLevel=")
    ),
    "ClearDay",
)
if not re.fullmatch("ClearDay|SurveyTide[A-Za-z0-9]+", name):
    raise ValueError(name)
tide = name.startswith("SurveyTide")
if not level.load_level(f"/Game/CityForge/{name}/L_{name}"):
    raise RuntimeError(name)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
if tide:
    for command in [
        "r.EyeAdaptation.CachedLightingPreExposure 8",
        "r.Shadow.Virtual.Clipmap.FirstLevel 13",
        "r.Shadow.Virtual.Clipmap.LastLevel 14",
        "r.Shadow.Virtual.NormalBias 1.25",
    ]:
        ue.SystemLibrary.execute_console_command(editor.get_editor_world(), command)


def film_water():
    # Isolated -ExecutePythonScript session only. Nothing is saved to the level
    # or material package. The simulation advances one 24th of a second per still.
    (water,) = [
        a.static_mesh_component
        for a in actors.get_all_level_actors()
        if a.get_actor_label() == "CF_Marina_water_00"
    ]
    mat = water.get_material(0)
    lib = ue.MaterialEditingLibrary
    main = lib.get_material_property_input_node(mat, ue.MaterialProperty.MP_NORMAL)
    samples = [
        n
        for n in lib.get_inputs_for_material_expression(mat, main)
        if isinstance(n, ue.MaterialExpressionTextureSample)
    ]
    pans = [
        n
        for tex in samples
        for n in lib.get_inputs_for_material_expression(mat, tex)
        if isinstance(n, ue.MaterialExpressionPanner)
    ]
    if len(pans) != 2:
        raise ValueError(len(pans))
    clock = lib.create_material_expression(
        mat, ue.MaterialExpressionScalarParameter, -1400, 2400
    )
    clock.set_editor_property("parameter_name", "MovieSeconds")
    for node, pin in [(main, "ClockS"), (pans[0], "Time"), (pans[1], "Time")]:
        if not lib.connect_material_expressions(clock, "", node, pin):
            raise ValueError(pin)
    lib.recompile_material(mat)
    return water.create_dynamic_material_instance(0, mat)


water_preview = film_water() if tide else None
camera = actors.spawn_actor_from_class(ue.CineCameraActor, ue.Vector())
lens = camera.get_component_by_class(ue.CineCameraComponent)
lens.set_editor_property("current_focal_length", 27.0)
focus = lens.get_editor_property("focus_settings")
focus.set_editor_property("focus_method", ue.CameraFocusMethod.DISABLE)
lens.set_editor_property("focus_settings", focus)
actors.select_nothing()
folder = (
    Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir()))
    / "Review"
    / "Flight"
)
if tide:
    folder = folder / name
folder.mkdir(exist_ok=True, parents=True)
count = 192


def position(i):
    t = i / (count - 1)
    # Continuous approach over the berths towards the hotel's curved fascia.
    eye = ue.Vector(
        5400 - 7300 * t, 13000 - 3400 * t - 1400 * t * (1 - t), 5200 - 2800 * t
    )
    target = ue.Vector(-8700 - 1100 * t, 3000 + 700 * t, 1050 + 200 * t)
    if tide:
        water_preview.set_scalar_parameter_value("MovieSeconds", i / 24.0)
        # Clear channel between the two berth rows. Stay above the water,
        # turning towards Admirals Quay as the camera passes the boats.
        eye = ue.Vector(
            2900 - 5350 * t, -3070 - 1550 * t * t, 1260 - 1030 * t + 150 * t * t
        )
        target = ue.Vector(-13600 + 4000 * t, -6300 - 5900 * t, 650 + 1050 * t)
    rot = ue.MathLibrary.find_look_at_rotation(eye, target)
    camera.set_actor_location_and_rotation(eye, rot, False, True)
    editor.set_level_viewport_camera_info(eye, rot)


def stop():
    ue.unregister_slate_post_tick_callback(handle)
    ue.EditorPythonScripting.set_keep_python_script_alive(False)


def tick(dt):
    global task, frame, start
    try:
        elapsed = time.monotonic() - start
        if elapsed > 90:
            raise TimeoutError(frame)
        if elapsed < 8 and frame == 0 and task is None:
            return
        if task is not None:
            if not task.is_task_done():
                return
            frame += 1
            if frame == count:
                ue.log("CF flight complete")
                stop()
                return
            position(frame)
            task = None
            return
        task = ue.AutomationLibrary.take_high_res_screenshot(
            1920, 1080, (folder / f"{frame:04d}.png").as_posix(), camera, delay=0.04
        )
        start = time.monotonic()
    except Exception:  # noqa: BLE001 - release the editor tick on every capture failure
        ue.log_error(traceback.format_exc())
        stop()


task = None
frame = 0
position(0)
start = time.monotonic()
handle = ue.register_slate_post_tick_callback(tick)
ue.EditorPythonScripting.set_keep_python_script_alive(True)
