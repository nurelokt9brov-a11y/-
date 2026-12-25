"""Part 2, 32.2 - 34.95 s: the Champion on every screen: UNDER 50 -> OUT. Also the still pictures for the screens and posters"""
from champ_act import *
from hall_set import lathe, cushion
from room_set import sheet
RED = "#b02a44"


def text(s, size, loc, mat, rz=0.0, ext=.03, align="CENTER"):
    cu = bpy.data.curves.new("tx", "FONT"); cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True); cu.body = s; cu.size = size; cu.align_x, cu.align_y = align, "CENTER"; cu.extrude = ext; cu.materials.append(mat); o = bpy.data.objects.new("tx", cu); COL.objects.link(o); o.location = loc; o.rotation_euler = (R(90), 0, R(rz)); return o


def build(need):
    s_ = sun((.45, .75, -.55), 3.5); s_.data.angle = .02; gold = K.paint("h_gold", "#f2b84a", "#a8683e", at=.3, hi="#fff0b0", hi_at=.86); dr = K.paint("drape", RED, "#5a1838", at=.28, blotch=.12, bscale=2); dk = M("#3a2c58", shade="#221a40", blotch=.2)
    mesh("fl", [(-9, -8, 0), (9, -8, 0), (9, 6, 0), (-9, 6, 0)], [(0, 1, 2, 3)], M("#7a4a5a", shade="#46284e", blotch=.3)); box("wall", (0, 3.6, 4), (18, .3, 9), dk)
    for sg in (-1, 1):                                                       # heavy red drapes left and right
        sheet("drp", lambda u, v, sg=sg: (sg * (2.35 + u * 4.6), 2.6 + .20 * math.sin(u * 40 + .8 * math.sin(v * 4)), .02 + v * 7), 160, 12, dr, .02)
        for z in (0, 1):
            cyl("col", (sg * 2.05, 2.9, 3.5), .20, 7, gold, n=24)
    star = [(math.cos(math.pi / 2 + j * math.pi / 5) * (1.35 if j % 2 == 0 else .58), math.sin(math.pi / 2 + j * math.pi / 5) * (1.35 if j % 2 == 0 else .58)) for j in range(10)]; o = mesh("emb", [(x, 0, z) for x, z in star], [tuple(range(10))[::-1]], gold); o.location = (0, 3.35, 3.35); sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = .12
    G["pod"] = [box("pd", (0, -.95, .52), (1.7, .55, 1.04), M("#5a3a4e", shade="#38223e"), bev=.03), box("pd2", (0, -.95, 1.08), (1.86, .68, .09), gold, bev=.02), box("pd3", (0, -1.24, .55), (.9, .05, .5), gold, bev=.02)]
    for x in (-.16, .16):
        G["pod"].append(cyl("mic", (x, -1.02, 1.26), .012, .34, M("#2c2a40"), (R(18), 0, 0), 10)); G["pod"].append(cyl("mich", (x, -1.08, 1.44), .036, .09, M("#4a4866"), (R(18), 0, 0), 16))
    cy = K.flat("t_cream", "#fff4dc"); rd = K.flat("t_red", "#ff5a5a"); G["t"] = [text("UNDER 50", .62, (1.95, 1.6, 2.62), cy), text("OUT", 1.25, (1.95, 1.6, 1.78), rd)]


G = {}


def speech(q):
    """he leans on the desk, then the finger says it"""
    show(champ); t = q.t; pt = ss(t, 33.75, 34.05); hit = math.exp(-max(0, t - 34.05) * 9) * (t >= 34.05); cam = ((-.60 + .16 * q.d, -3.55 + .35 * q.d, 1.70), (.52, 0, 1.92 - .02 * q.d), -1.5, 31); f, s = champ_stand((-.12, 0, 0), 8, t, head=0 + 3 * math.sin(t * 2.1), tilt=4 + 5 * math.exp(-((t - 33.1) * 4) ** 2) + 4 * hit, point=pt, at=Vector((-.45, -3.4, 1.62)), low=6 * ss(t, 33.6, 34.05), gaze=Vector((-.4, -3.4, 1.7)) - P.bone_w(champ, "head"))
    for o, a in zip(G["t"], (32.95, 34.05)):
        k = pop(t, a); o.hide_render = k == 0; o.scale = (max(k, .01),) * 3
    return dict(cam=cam, grade="hall", spot=[.42, .42, .62], lift=1.0, nums=[(ctop(), "9,999", 10000)], ink=.85, shake=.035 * math.exp(-(t - 34.05) * 6) if t >= 34.05 else 0)


def portrait(q):
    """plain picture for the screens; q.t only chooses the pose"""
    show(champ); t = q.t; [setattr(o, "hide_render", True) for o in G["t"]]; pt = ss(q.t, 90.5, 91.0); champ_stand((0, 0, 0), 4, t, head=3 * math.sin(t * 2), tilt=5, point=pt, at=Vector((-.2, -3.4, 1.7)), gaze=Vector((0, -3.4, 1.7)) - P.bone_w(champ, "head")); return dict(cam=((0, -3.6, 1.62), (0, 0, 1.86), 0, 30), grade="hall", spot=[.5, .42, .75], lift=1.0, nums=[], ink=1.0)


SHOTS = [(32.2, None, speech), (90, None, portrait)]; END = 92; FILM = 34.95                                                      # the pictures from 90 s on are only for the screens
