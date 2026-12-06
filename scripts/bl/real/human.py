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
    if subdiv:
        m = body.modifiers.new("subd", "SUBSURF")
        m.levels = subdiv
        m.render_levels = subdiv
    return body


def face(body, **vals):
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
