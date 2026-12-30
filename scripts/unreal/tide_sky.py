"""Unreal environment persistence checks for the daylight study."""

import unreal as ue


def state(actors):
    fields = {
        ue.DirectionalLight: (
            ue.DirectionalLightComponent,
            [
                "intensity",
                "light_source_angle",
                "cast_cloud_shadows",
                "cloud_shadow_strength",
                "temperature",
                "use_temperature",
            ],
        ),
        ue.SkyLight: (ue.SkyLightComponent, ["intensity", "real_time_capture"]),
        ue.ExponentialHeightFog: (
            ue.ExponentialHeightFogComponent,
            ["fog_density", "fog_height_falloff", "start_distance", "fog_max_opacity"],
        ),
        ue.SkyAtmosphere: (ue.SkyAtmosphereComponent, ["mie_scattering_scale"]),
        ue.VolumetricCloud: (
            ue.VolumetricCloudComponent,
            ["layer_bottom_altitude", "layer_height"],
        ),
    }
    result = {}
    for a in actors.get_all_level_actors():
        for cls, (component, keys) in fields.items():
            if isinstance(a, cls):
                c = a.get_component_by_class(component)
                values = {key: c.get_editor_property(key) for key in keys}
                result[a.get_class().get_name()] = values
    return result
