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


VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../out/vo_power0/narr2.mp3")
# the right and the left hand: (time, place from the shoulder: side, forward, up)
HR = [(32.2, (.10, .46, -.50)), (32.42, (.16, .40, -.34)), (32.66, (.34, .42, -.06)), (32.84, (.22, .30, .16)), (32.95, (.08, .50, -.68)), (33.2, (.09, .49, -.66)), (33.38, (.16, .34, .10)), (33.52, (.24, .40, .14)), (33.66, (.12, .40, .12)), (33.86, (-.02, .16, .10)), (34.05, (.46, .46, .06)), (34.3, (.45, .46, .03)), (34.95, (.45, .47, .05))]
HL = [(32.2, (.10, .46, -.50)), (32.9, (.10, .47, -.50)), (33.3, (.11, .46, -.50)), (33.75, (.12, .42, -.52)), (34.05, (.24, .06, -.58)), (34.95, (.24, .08, -.58))]


def speech(q):
    """he hammers it on the desk, shakes the finger, then throws them all out"""
    if "env" not in G:
        G["env"] = voice_env(VO, 32.2, 34.95)
    show(champ); t = q.t; en = G["env"]; jaw = float(en[min(q.n, len(en) - 1)]); h1, h2 = [math.exp(-max(0, t - a) * 8) * (t >= a) for a in (32.95, 34.05)]; nod = 5 * jaw
    lean = kf(t, [(32.2, 6), (32.8, -2), (32.95, 17), (33.3, 13), (33.8, 2), (34.05, 14), (34.95, 9)]); tw = kf(t, [(32.2, 0), (32.8, -12), (32.95, 8), (33.5, -4), (33.84, 16), (34.05, -20), (34.95, -16)]); hy = kf(t, [(32.2, -16), (32.55, 14), (32.95, 2), (33.4, -10), (33.8, 12), (34.05, -6), (34.4, 6), (34.95, 2)]); hr = kf(t, [(32.2, 3), (32.7, -7), (33.0, 2), (33.45, 8), (33.85, -4), (34.05, 6), (34.95, 3)])
    pole = lambda sd: (.95, -.45, -.55); gz = Vector((-.45 if t < 34.1 else 1.2, -3.6, 1.75)) - P.bone_w(champ, "head"); wag = 6 * math.sin(t * 21) * ss(t, 33.38, 33.45) * (1 - ss(t, 33.7, 33.78)); hr_ = Vector(kf(t, HR)) + Vector((.05 * math.sin(t * 21) * (33.4 < t < 33.72), 0, 0))
    champ_act((-.12 + .04 * math.sin(t * 2.6), -.22, 0), 8, t, jaw=2 + 15 * jaw, lean=lean, tw=tw, side=3 * math.sin(t * 2.6), hd=(4 + nod + 6 * h1 + 6 * h2, hy, hr + wag * .3), hands={"R": (tuple(hr_), (.9, -.3, -.7) if t < 33.9 else (.5, -.5, -.6)), "L": (kf(t, HL), (.95, -.45, -.5))}, aim_={"R": ((.92, .38, .10), (-.05, .15, 1))} if t > 33.97 else None, point=1 if t > 33.32 else 0, open_=1 if 32.5 < t < 32.87 else 0, brow=1.0 + .5 * jaw - 1.3 * (32.55 < t < 32.85), gaze=gz)
    for o, a in zip(G["t"], (32.95, 34.05)):
        k = pop(t, a); o.hide_render = k == 0; o.scale = (max(k, .01),) * 3
    z = ss(t, 34.0, 34.12); cam = ((-.60 + .22 * q.d + .10 * z, -3.55 + .30 * q.d + .05 * z, 1.66 - .12 * z), (.50 - .22 * z, 0, 1.93 + .06 * z), -1.5 - 2.0 * z, 31)
    return dict(cam=cam, grade="hall", spot=[.42, .42, .62], lift=1.0, nums=[(ctop(), "9,999", 10000)], ink=.85, shake=.05 * h1 + .06 * h2)


def portrait(q):
    """plain pictures: 90 = the screens, 91 = the big one for the poster (the fist to the viewer)"""
    show(champ); t = q.t; [setattr(o, "hide_render", True) for o in G["t"]]
    if t < 90.9:
        champ_stand((0, 0, 0), 4, t, head=3 * math.sin(t * 2), tilt=5, gaze=Vector((0, -3.4, 1.7)) - P.bone_w(champ, "head")); return dict(cam=((0, -3.6, 1.62), (0, 0, 1.86), 0, 30), grade="hall", spot=[.5, .42, .75], lift=1.0, nums=[], ink=1.0)
    [setattr(o, "hide_render", True) for o in G["pod"]]; champ_act((0, 0, 0), -6, 0, jaw=0, lean=6, tw=-14, hd=(4, 8, -4), hands={"R": ((.33, .10, .30), (.95, .0, -.25)), "L": ((.26, .02, -.50), (.9, -.7, -.2))}, brow=1.4, gaze=Vector((0, -3.0, 1.5)) - P.bone_w(champ, "head")); return dict(cam=((0, -2.95, 1.42), (.0, 0, 1.86), 0, 33), grade="hall", spot=[.5, .42, .95], lift=1.0, nums=[], ink=1.1)


SHOTS = [(32.2, None, speech), (90, None, portrait)]; END = 92; FILM = 34.95                                                      # the pictures from 90 s on are only for the screens
