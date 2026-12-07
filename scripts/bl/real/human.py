"""Realistic people for the shorts, built with MakeHuman (MPFB2 extension, CC0 assets)."""
import glob, os, math
import bpy, addon_utils

addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

LIB = "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data"


def f(kind, name, ext):
    hits = glob.glob(os.path.join(LIB, kind, name, "**", "*." + ext), recursive=True)
    if not hits:
        raise FileNotFoundError(f"{kind}/{name} *.{ext}")
    return sorted(hits, key=len)[0]


def make_person(gender=1.0, age=0.5, muscle=0.5, weight=0.5, height=0.5, skin="young_caucasian_male",
                hair="short02", eyebrows="eyebrow001", clothes=("elvs_crude_t-shirt_male", "cortu_cargo_pants", "shoes01"),
                eye_mat="brown", rig="default", subdiv=1):
    macro = TargetService.get_default_macro_info_dict()
    macro.update(gender=gender, age=age, muscle=muscle, weight=weight, height=height)
    body = HumanService.create_human(macro_detail_dict=macro, scale=0.1)
    if rig:
        HumanService.add_builtin_rig(body, rig, import_weights=True)
    HumanService.set_character_skin(f("skins", skin, "mhmat"), body, skin_type="ENHANCED_SSS")
    parts = []
    for kind, name, typ in (("eyes", "high-poly", "Eyes"), ("eyebrows", eyebrows, "Eyebrows"),
                            ("eyelashes", "eyelashes01", "Eyelashes"), ("teeth", "teeth_base", "Teeth"),
                            ("tongue", "tongue01", "Tongue")):
        try:
            parts.append(HumanService.add_mhclo_asset(f(kind, name, "mhclo"), body, asset_type=typ, subdiv_levels=0))
        except Exception as e:
            print("skip", kind, name, e)
    if hair:
        parts.append(HumanService.add_mhclo_asset(f("hair", hair, "mhclo"), body, asset_type="Hair", subdiv_levels=0))
    for c in clothes:
        parts.append(HumanService.add_mhclo_asset(f("clothes", c, "mhclo"), body, asset_type="Clothes", subdiv_levels=subdiv))
    if eye_mat != "brown":
        for o in bpy.data.objects:
            if "high-poly" in o.name and o.type == "MESH" and o.parent and o.parent == body.parent:
                for sl in o.material_slots:
                    for n in sl.material.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image and "_eye" in n.image.filepath:
                            n.image = bpy.data.images.load(os.path.join(LIB, "eyes", "materials", eye_mat + "_eye.png"), check_existing=True)
    if subdiv:
        m = body.modifiers.new("subd", "SUBSURF")
        m.levels = subdiv
        m.render_levels = subdiv
    return body


def face(body, **vals):  # noqa
    """ARKit face units on the body (needs FaceService.load_targets(..., load_arkit_faceunits=True))"""
    kb = body.data.shape_keys.key_blocks
    for k in kb:
        if k.name[0] != "$" and k.name != "Basis":
            k.value = 0.0
    for k, v in vals.items():
        if k.endswith("_"):  # both sides
            for s in ("Left", "Right"):
                kb[k[:-1] + s].value = v
        else:
            kb[k].value = v


def pose(rig, **bones):
    """bone name (dots as '__', e.g. upperarm01__L) -> (x, y, z) degrees"""
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
    for n, e in bones.items():
        pb = rig.pose.bones[n.replace("__", ".")]
        pb.rotation_euler = tuple(math.radians(a) for a in e)


def arms_down(extra=None):
    d = {"upperarm01__L": (0, 0, -32), "upperarm01__R": (0, 0, 32),
         "lowerarm01__L": (0, 0, -8), "lowerarm01__R": (0, 0, 8)}
    if extra:
        d.update(extra)
    return d


def skin_detail(body, strength=0.35, scale=900.0):
    """add pores / fine bumps to the skin (the CC0 skins ship only a diffuse map)"""
    for slot in body.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        targets = [n for n in nt.nodes if "Normal" in n.inputs and not n.inputs["Normal"].is_linked
                   and n.type in ("BSDF_PRINCIPLED", "GROUP", "SUBSURFACE_SCATTERING", "BSDF_DIFFUSE", "BSDF_GLOSSY")]
        if not targets:
            continue
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = scale; n1.inputs["Detail"].default_value = 4
        n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = scale * 0.6
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
        nt.links.new(tc.outputs["UV"], n1.inputs["Vector"]); nt.links.new(tc.outputs["UV"], n2.inputs["Vector"])
        nt.links.new(n1.outputs["Fac"], mx.inputs[0]); nt.links.new(n2.outputs["Distance"], mx.inputs[1])
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = strength; bn.inputs["Distance"].default_value = 0.02
        nt.links.new(mx.outputs[0], bn.inputs["Height"])
        for n in targets:
            nt.links.new(bn.outputs["Normal"], n.inputs["Normal"])
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.48


def tint(obj_name_part, rgb, amount=1.0):
    """multiply the base color of every material on objects whose name contains obj_name_part"""
    for o in bpy.data.objects:
        if obj_name_part in o.name and o.type == "MESH":
            for s in o.material_slots:
                m = s.material
                if not m or not m.use_nodes:
                    continue
                nt = m.node_tree
                for n in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                    inp = n.inputs["Base Color"]
                    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
                    mul.inputs["Factor"].default_value = amount
                    mul.inputs[7].default_value = tuple(rgb) + (1,)
                    if inp.is_linked:
                        src = inp.links[0].from_socket
                        nt.links.new(src, mul.inputs[6])
                    else:
                        mul.inputs[6].default_value = inp.default_value
                    nt.links.new(mul.outputs[2], inp)


def face_all(body, **vals):
    """set face units on the body and on every proxy (eyebrows, lashes...) that carries the same shape keys"""
    face(body, **vals)
    kb = body.data.shape_keys.key_blocks
    for o in bpy.data.objects:
        if o is body or o.type != "MESH" or not o.data.shape_keys or o.parent is not body.parent:
            continue
        okb = o.data.shape_keys.key_blocks
        for k in okb:
            if k.name in kb and k.name != "Basis" and k.name[0] != "$":
                k.value = kb[k.name].value


def gray_hair(name_part, value=1.6, sat=0.05, mix=0.45):
    """desaturate + lighten hair (and eyebrows) for older characters"""
    for o in bpy.data.objects:
        if name_part.lower() in o.name.lower() and o.type == "MESH":
            for s in o.material_slots:
                m = s.material
                if not m or not m.use_nodes:
                    continue
                nt = m.node_tree
                for n in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                    inp = n.inputs["Base Color"]
                    hs = nt.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Saturation"].default_value = sat
                    hs.inputs["Value"].default_value = value
                    if inp.is_linked:
                        nt.links.new(inp.links[0].from_socket, hs.inputs["Color"])
                    else:
                        hs.inputs["Color"].default_value = inp.default_value
                    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
                    mx.inputs["Factor"].default_value = mix
                    mx.inputs[7].default_value = (0.62, 0.62, 0.62, 1)
                    nt.links.new(hs.outputs["Color"], mx.inputs[6])
                    nt.links.new(mx.outputs[2], inp)


def puff(name_part, amount=0.012):
    """push a garment outward along its normals so the body doesn't poke through"""
    for o in bpy.data.objects:
        if name_part.lower() in o.name.lower() and o.type == "MESH":
            m = o.modifiers.new("puff", "DISPLACE")
            m.mid_level = 0.0
            m.strength = amount
