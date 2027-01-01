"""Read-only UE editor pass for runs/finish. Use -ExecutePythonScript and -CFLevel."""

import csv
import hashlib
import json
import math
import re
import statistics
import time
import traceback

import cityforge_import as cf
import cityforge_street as street

import unreal as ue

NAMES = ("Canute", "Atlantic", "Admirals", "Aerial")
AREAS = "-CFStudy=areas" in ue.SystemLibrary.get_command_line().split()
if AREAS:
    NAMES = (
        "Terminus",
        "High",
        "AboveBar",
        "Station",
        "Albert",
        "StMary",
        "Victoria",
        "Peartree",
        "Aerial",
    )
BENCHMARK = "-CFStudy=benchmark" in ue.SystemLibrary.get_command_line().split()
PORTRAIT = "-CFStudy=portrait" in ue.SystemLibrary.get_command_line().split()
GROVE = "-CFStudy=grove" in ue.SystemLibrary.get_command_line().split()
PRECINCT = "-CFStudy=precinct" in ue.SystemLibrary.get_command_line().split()
if BENCHMARK or PORTRAIT or GROVE or PRECINCT:
    NAMES = tuple(f"B{i:02}" for i in range(1, 6))
if GROVE:
    NAMES += ("B11", "B12")
if PRECINCT:
    NAMES += ("B08", "B11", "B16")
FRAMES = 180
SAVED = cf.DATA.parent / "Saved"
CSV = SAVED / "Profiling/CSV"
ROOT = cf.DATA.parents[2] / (
    "runs/precinct"
    if PRECINCT
    else "runs/grove"
    if GROVE
    else "runs/portrait"
    if PORTRAIT
    else "runs/benchmark"
    if BENCHMARK
    else "runs/areas"
    if AREAS
    else "runs/autumn"
    if "-CFStudy=autumn" in ue.SystemLibrary.get_command_line().split()
    else "runs/tide"
    if "-CFStudy=tide" in ue.SystemLibrary.get_command_line().split()
    else "runs/realm"
    if "-CFStudy=realm" in ue.SystemLibrary.get_command_line().split()
    else "runs/finish"
)
if "-CFStudy=oldport" in ue.SystemLibrary.get_command_line().split():
    ROOT = cf.DATA.parents[2] / "runs/oldport"
    NAMES = ("P015", "Street", "Aerial")
if "-CFStudy=oldwest" in ue.SystemLibrary.get_command_line().split():
    ROOT = cf.DATA.parents[2] / "runs/oldwest"
    NAMES = ("W048", "Street", "Aerial")
if "-CFStudy=oldcore" in ue.SystemLibrary.get_command_line().split():
    ROOT = cf.DATA.parents[2] / "runs/oldcore"
    NAMES = ("Bank", "Street", "Aerial")
if "-CFStudy=oldmatch" in ue.SystemLibrary.get_command_line().split():
    ROOT = cf.DATA.parents[2] / "runs/oldmatch"
    NAMES = ("Bugle", "Westgate", "Aerial")
if "-CFStudy=citypass" in ue.SystemLibrary.get_command_line().split():
    ROOT = cf.DATA.parents[2] / "runs/citypass"
    NAMES = ("Hexham", "HighStreet", "Aerial")
level = next(
    v.split("=", 1)[1]
    for v in ue.SystemLibrary.get_command_line().split()
    if v.startswith("-CFLevel=")
)
if not re.fullmatch("[a-zA-Z0-9]+", level):
    raise ValueError(level)
dest = ROOT / level
dest.mkdir(exist_ok=True, parents=True)
poses = {p["name"]: p for p in json.loads((ROOT / "poses.json").read_bytes())}
queue = [poses[name] for name in NAMES]
if not street.level.load_level(f"/Game/CityForge/{level}/L_{level}"):
    raise RuntimeError(level)
editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
world = editor.get_editor_world()


def command(text):
    ue.SystemLibrary.execute_console_command(world, text)


commands = (
    "r.EyeAdaptation.CachedLightingPreExposure 8",
    "r.Shadow.Virtual.Clipmap.FirstLevel "
    + (
        "9"
        if "-CFShadowDetail" in ue.SystemLibrary.get_command_line().split()
        else "13"
    ),
    "r.Shadow.Virtual.Clipmap.LastLevel 14",
    "r.Shadow.Virtual.NormalBias 1.25",
    "r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1536",
    # Leave the rendering thread headroom for each offscreen district sample.
    "t.MaxFPS 50"
    if PRECINCT
    else "t.MaxFPS 72"
    if AREAS or BENCHMARK or PORTRAIT or GROVE
    else "t.MaxFPS 0",
    "r.VSyncEditor 0",
    "r.ScreenPercentage 100",
)
for cmd in commands:
    command(cmd)

street.level.editor_set_game_view(True)
viewport = street.level.get_active_viewport_config_key()
result = {
    "level": level,
    "poses_sha256": hashlib.sha256((ROOT / "poses.json").read_bytes()).hexdigest(),
    "mode": "Offscreen editor game view. Horizontal pan +/-0.6 degrees per 180 frames from each study eye.",
    "commands": list(commands),
    "views": {},
}


def profile(path):
    # Wait for the CSV writer's metadata trailer. Never publish incomplete frames.
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file))
    if len(rows) < FRAMES + 3 or "[endtimestamp]" not in rows[-1]:
        return None
    # Counters first seen mid-capture are appended to the final header.
    if rows[-2][: len(rows[0])] != rows[0] or len(rows) != FRAMES + 3:
        raise ValueError(f"Unexpected CSV format in {path}")
    metadata = dict(zip(rows[-1][::2], rows[-1][1::2]))
    result["hardware"] = {
        k: metadata[f"[{k}]"] for k in ["gpu", "cpu", "engineversion", "vsyncenabled"]
    }

    def samples(key):
        index = rows[0].index(key)
        values = [float(row[index]) for row in rows[1:-2]]
        if not all(map(math.isfinite, values)):
            raise ValueError(key)
        return sorted(values)

    def median(key):
        return round(statistics.median(samples(key)), 3)

    size = editor.get_level_viewport_size()
    metrics = {
        "frames": FRAMES,
        "viewport_px": [size.x, size.y],
        "fov": street.level.get_level_viewport_fov(viewport),
        "median_ms": median("FrameTime"),
        "p95_ms": samples("FrameTime")[math.ceil(0.95 * FRAMES) - 1],
        "gpu_ms": median("GPUTime"),
        "gpu_p95_ms": samples("GPUTime")[math.ceil(0.95 * FRAMES) - 1],
        "local_peak_mb": max(samples("GPUMem/LocalUsedMB")),
        "draw_calls": median("RHI/DrawCalls"),
        "frames_with_basepass": sum(v > 0 for v in samples("DrawCall/Basepass")),
        "csv": path.relative_to(SAVED).as_posix(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    if min(metrics[k] for k in ("median_ms", "gpu_ms", "local_peak_mb")) <= 0:
        raise ValueError(metrics)
    return metrics


def location(enu):
    return ue.Vector(enu[0] * 100, -enu[1] * 100, enu[2] * 100)


def finish():
    ue.unregister_slate_post_tick_callback(handle)
    ue.EditorPythonScripting.set_keep_python_script_alive(False)


def tick(dt):
    global since, frames, previous, eye, rotation
    try:
        if not queue:
            (dest / "performance.json").write_text(json.dumps(result, indent=2))
            ue.log("Finish profile complete " + level)
            finish()
            return
        p = queue[0]
        if frames == 0:
            eye = location(p["eye"])
            rotation = ue.MathLibrary.find_look_at_rotation(eye, location(p["target"]))
            street.level.set_level_viewport_fov(float(p["fov"]), viewport)
            since = time.monotonic()
        # A stationary offscreen editor can omit scene draws. Keep the eye fixed
        # and sweep a short arc around the reference heading on every tick.
        yaw = rotation.yaw + 0.6 * math.sin(math.tau * frames / FRAMES)
        editor.set_level_viewport_camera_info(eye, ue.Rotator(0, rotation.pitch, yaw))
        street.level.editor_invalidate_viewports()
        frames += 1
        elapsed = time.monotonic() - since
        if elapsed > 120:
            raise TimeoutError(p["name"])
        if previous is None:
            if elapsed < (6 if not result["views"] else 2.5) or frames < 80:
                return
            previous = set(CSV.glob("*.csv"))
            frames = FRAMES
            command(f"csvprofile frames={FRAMES}")
            ue.log("Finish profile " + p["name"])
            return
        if frames < 2 * FRAMES + 8 or frames % 8:
            return
        new = set(CSV.glob("*.csv")) - previous
        if not new:
            return
        if len(new) != 1:
            raise RuntimeError("Concurrent profiles detected")
        values = profile(new.pop())
        if not values:
            return
        ue.log(str(values))
        result["views"][p["name"]] = values
        queue.pop(0)
        previous = None
        frames = 0
    except Exception:  # noqa: BLE001 - release the editor tick on every failure
        ue.log_error(traceback.format_exc())
        finish()


frames = 0
previous = None
handle = ue.register_slate_post_tick_callback(tick)
ue.EditorPythonScripting.set_keep_python_script_alive(True)
