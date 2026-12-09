"""MakeHuman characters for the elevator short"""
import bpy, addon_utils


def _rig_since(before):
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]


def person(kind):
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    if kind == "mark":  # office worker, ~30
        body = human.make_person(gender=1.0, age=0.42, muscle=0.5, weight=0.45, skin="young_caucasian_male2", hair="short04",
                                 clothes=("male_elegantsuit01", "shoes02"), eye_mat="brownlight")
        human.tint("short04", (0.26, 0.2, 0.16))
        for o in bpy.data.objects:  # rename so a second Mark doesn't tint this hair twice
            if "short04" in o.name:
                o.name = "mkhair"
    elif kind == "dad":  # his father, young (90s)
        body = human.make_person(gender=1.0, age=0.36, muscle=0.5, weight=0.5, skin="young_caucasian_male", hair="short03",
                                 clothes=("namuhekam_male_polo_shirt", "cortu_cargo_pants", "shoes01"), eye_mat="brownlight")
        human.tint("polo", (0.45, 0.75, 0.6))
        human.tint("cargo", (0.5, 0.55, 0.7))
    else:  # his mother, young
        body = human.make_person(gender=0.0, age=0.34, muscle=0.4, weight=0.45, skin="young_caucasian_female",
                                 hair="toigo_curled_under_bob", eyebrows="eyebrow010",
                                 clothes=("toigo_fisherman_sweater", "toigo_wool_pants", "toigo_flats"), eye_mat="bluegreen")
        human.puff("sweater")
        human.puff("wool_pants", 0.006)
    rig = _rig_since(before)
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig
