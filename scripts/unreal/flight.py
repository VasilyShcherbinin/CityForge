"""Render an eight-second, 24 fps camera move from the ClearDay map."""
import time
import traceback
from pathlib import Path

import unreal as ue

level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
if not level.load_level("/Game/CityForge/ClearDay/L_ClearDay"):
    raise RuntimeError("Build ClearDay first")
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
camera = actors.spawn_actor_from_class(ue.CineCameraActor, ue.Vector())
lens = camera.get_component_by_class(ue.CineCameraComponent)
lens.set_editor_property("current_focal_length", 27.0)
focus = lens.get_editor_property("focus_settings")
focus.set_editor_property("focus_method", ue.CameraFocusMethod.DISABLE)
lens.set_editor_property("focus_settings", focus)
actors.select_nothing()
folder = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir())) / "Review" / "Flight"
folder.mkdir(exist_ok=True, parents=True)
count = 192


def position(i):
    t = i / (count - 1)
    # Continuous approach over the berths towards the hotel's curved fascia.
    eye = ue.Vector(5400 - 7300*t, 13000 - 3400*t - 1400*t*(1-t), 5200 - 2800*t)
    target = ue.Vector(-8700 - 1100*t, 3000 + 700*t, 1050 + 200*t)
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
            1920, 1080, (folder / f"{frame:04d}.png").as_posix(), camera, delay=0.04)
        start = time.monotonic()
    except Exception:
        ue.log_error(traceback.format_exc())
        stop()


task = None
frame = 0
position(0)
start = time.monotonic()
handle = ue.register_slate_post_tick_callback(tick)
ue.EditorPythonScripting.set_keep_python_script_alive(True)
