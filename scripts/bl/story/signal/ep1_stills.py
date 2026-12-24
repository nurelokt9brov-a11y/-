"""Key drawings of the new scenes, one process per set: python3 ep1_stills.py <chars.blend> <outdir> <width> <hall|room|street> [shot,...]"""
import sys, os, json
CH, OD, W_, SET = sys.argv[1:5]; ONLY = sys.argv[5].split(",") if len(sys.argv) > 5 else None
os.makedirs(OD, exist_ok=True); sys.argv = ["x", CH, os.path.join(OD, SET), W_]
from ep_cast import *
tuck(hero, ("shirt",), .035); tuck(hero, ("pant",)); mia = bpy.data.objects["MIA"]; hero.scale = (.82,) * 3 if SET != "street" else (1,) * 3
for r_ in (champ,):
    hide(r_)
CZ = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name[:2] in ("CZ", "CT")]
if SET == "room":
    [hide(o) for o in CZ]
cam_new(); LAB = []


def shot(name, **meta):
    if ONLY and name not in ONLY:
        return
    bpy.context.view_layer.update(); pre = os.path.join(OD, name); f0 = [mia, hero]
    json.dump(dict(set=SET, labels=[[*prj(p), t, c, s] for p, t, c, s in LAB], **meta), open(pre + "_meta.json", "w")); K.render(pre, 2); print("STILL", name, flush=True)


def shot_any(name, **meta):
    global ONLY
    keep, ONLY = ONLY, None; shot(name, **meta); ONLY = keep


def want(*n):
    return not ONLY or any(q in ONLY for q in n)


def noshadow(o):
    o.visible_shadow = False; return o


if SET == "hall":
    from hall_set import build_hall
    build_hall(globals())
elif SET == "room":
    from room_set import build_room
    if os.environ.get("ROOM_ANIM"):
        import room_anim; ANIM = lambda api: room_anim.run(globals(), api)
    build_room(globals())
else:
    from street_set import build_street
    build_street(globals())
