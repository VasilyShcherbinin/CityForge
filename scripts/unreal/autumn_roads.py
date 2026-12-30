"""Dry-weather asphalt and worn markings for the autumn lighting study."""

import cityforge_street as street
from surface_graph import Graph, lib, mp

import unreal as ue

ROADS = ("CF_Marina_asphalt_00", "CF_Outer_asphalt_00", "CF_Outer_asphalt_01")
LINES = ("SM_CF_Road_line_0", "SM_CF_Road_yellow_0", "SM_CF_Road_yellow_1")
TEXTURE = "/Game/CityForge/SurveyRealm03/Textures/T_R_asphalt_"


def wire(src, dst, pin, output=""):
    if not lib.connect_material_expressions(src, output, dst, pin):
        raise ValueError((output, pin))


def material(root, paint):
    m = Graph(root, "roadpaint" if paint else "asphalt", "M_A_")
    position = m.node("WorldPosition", x=-1950)
    xy = m.node("ComponentMask", x=-1680, r=True, g=True, b=False, a=False)
    wire(position, xy, "")

    def coords(period_cm):
        uv = m.node("Multiply", x=-1450, const_b=1.0 / period_cm)
        wire(xy, uv, "A")
        return uv

    def sample(kind, stype, uv):
        tex = street.db.load_asset(TEXTURE + kind)
        if not tex:
            raise ValueError(TEXTURE + kind)
        node = m.node(
            "TextureSample",
            texture=tex,
            sampler_type=getattr(ue.MaterialSamplerType, "SAMPLERTYPE_" + stype),
        )
        wire(uv, node, "UVs")
        return node

    # Retain the original 4.8 m aggregate scale and add independent longer
    # wear patterns shared by both asphalt and adjacent paint triangles.
    uv, large = coords(480), coords(1379)
    mask = sample("Mask", "MASKS", uv)
    params = {
        "PositionWS": (position, ""),
        "Chips": (sample("Color", "COLOR", uv), "RGB"),
        "GritMask": (mask, "RGB"),
        "Binder": (sample("Mask", "MASKS", large), "RGB"),
        "Wear": (sample("Color", "COLOR", large), "RGB"),
        "PaintRGB": (m.node("VertexColor"), ""),
        "PaintWeight": (m.node("Constant", r=float(paint)), ""),
    }
    m.output(mp.MP_BASE_COLOR, m.custom("asphalt", params, family="autumn"))
    m.output(mp.MP_NORMAL, sample("Normal", "NORMAL", uv))
    # Preserve dry chip highlights but remove the old after-rain gloss.
    grain = m.node("Multiply", const_b=0.31)
    wire(mask, grain, "A", "G")
    roughness = m.node("Add", const_b=0.39 if paint else 0.55)
    wire(grain, roughness, "A")
    m.output(mp.MP_ROUGHNESS, roughness)
    m.output(mp.MP_AMBIENT_OCCLUSION, mask, "B")
    m.scalar(mp.MP_SPECULAR, 0.30 if paint else 0.21)
    return m.done()


def build(root):
    actors = {a.get_actor_label(): a for a in street.actors.get_all_level_actors()}
    changes = {}
    for labels, paint in ((ROADS, False), (LINES, True)):
        mat = material(root, paint)
        for name in labels:
            actor = actors[name]
            c = actor.static_mesh_component
            actor.modify()
            c.modify()
            c.set_material(0, mat)
            changes[name] = [
                c.static_mesh.get_name(),
                c.get_material(0).get_path_name(),
                c.static_mesh.get_num_triangles(0),
            ]
    return changes
