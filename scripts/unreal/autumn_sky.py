"""Street lighting choices and persistence checks for the October study."""

import tide_sky

import unreal as ue

POST = {
    "auto_exposure_min_brightness": 12.48,
    "auto_exposure_max_brightness": 12.48,
    "auto_exposure_bias": 0.0,
    "bloom_intensity": 0.125,
    "vignette_intensity": 0.0,
    "motion_blur_amount": 0.12,
    "color_saturation": (1.0, 1.0, 1.0, 0.975),
    "color_contrast": (1.0, 1.0, 1.0, 0.97),
    "color_gain": (1.0, 1.0, 1.017, 1.0),
    "color_offset": (0.002, 0.003, 0.005, 0.0),
    "color_saturation_shadows": (1.0, 1.0, 1.0, 0.73),
    "color_gain_shadows": (1.04, 1.008, 0.95, 1.0),
    "film_toe": 0.49,
}


def state(actors):
    record = tide_sky.state(actors)
    for a in actors.get_all_level_actors():
        if isinstance(a, ue.SkyAtmosphere):
            color = a.get_component_by_class(
                ue.SkyAtmosphereComponent
            ).get_editor_property("sky_luminance_factor")
            record["skyRGB"] = [color.r, color.g, color.b]
        if isinstance(a, ue.DirectionalLight):
            rot = a.get_actor_rotation()
            record["sun"] = [rot.pitch, rot.yaw]
        if isinstance(a, ue.PostProcessVolume) and a.get_editor_property("unbound"):
            s = a.get_editor_property("settings")
            post = {}
            for key, default in POST.items():
                if not s.get_editor_property("override_" + key):
                    raise ValueError(key)
                v = s.get_editor_property(key)
                post[key] = [v.x, v.y, v.z, v.w] if isinstance(default, tuple) else v
            record["grade"] = post
    return record
