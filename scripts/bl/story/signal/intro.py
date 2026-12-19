"""The Signal Beyond the Wall - INTRO (0:00-0:46), 1920x1080, 24 fps, timed to the user's voice files 01-03.
usage: python3 intro.py <out_dir> <city|station> <f0> <f1> [scale]      frames already on disk are skipped
       python3 intro.py <out_dir> <city|station> <f,f,f> - [scale]      selected frames (shot checks)
"""
import sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import hero3 as H  # noqa: E402
import test_frames as TF  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from demo import ease, eout, back, span, lerp, clamp  # noqa: E402

R = math.radians
FPS = W.FPS
DUR = 46.0

# shot table: name, set, t0, t1  (cuts on the narration's sentence boundaries; 01 starts at 1.0 s)
SHOTS = [
    ("A_aerial", "city", 0.0, 7.2),      # In the year 2197, humanity lived inside the last surviving city
    ("B_wall", "city", 7.2, 10.8),       # Nobody knew what existed beyond its enormous walls
    ("C_screen", "city", 10.8, 15.6),    # the government had told everyone the same story
    ("D_crest", "city", 15.6, 18.0),     # The outside world was dead
    ("E_waste", "city", 18.0, 21.4),     # The air was poisonous. The land was destroyed.
    ("F_back", "city", 21.4, 24.7),      # anyone who crossed the wall would never return
    ("G_tower", "city", 24.7, 28.2),     # But one night, something happened
    ("H_clock", "station", 28.2, 30.6),  # At exactly 2:17 AM
    ("I_wide", "station", 30.6, 34.2),   # an old radio receiver detected a signal
    ("J_scope", "station", 34.2, 36.5),  # At first, it sounded like static
    ("K_face", "station", 36.5, 38.9),   # Then a human voice appeared
    ("L_radio", "station", 38.9, 40.7),  # (radio) If anyone can hear me...
    ("M_listen", "station", 40.7, 42.6), # ... don't believe what they told you
    ("N_stop", "station", 42.6, DUR),    # And suddenly, the signal stopped
]
VOICE = (38.9, 42.2)  # radio voice window


def shot_at(t):
    for s in SHOTS:
        if s[2] <= t < s[3]:
            return s
    return SHOTS[-1]


def drift(t, amp=1.0):
    return Vector((math.sin(t * 0.9) * 0.012, math.sin(t * 0.7 + 2) * 0.008, math.sin(t * 1.3 + 1) * 0.008)) * amp


# ------------------------------------------------------------------ sets
def city_set():
    TF.city_wall(day=False)
    TF.screens_tower()
    rnd = random.Random(21)
    k = 0
    # the wider city: blocks of towers filling the ring up to the wall (seen from the air)
    for gx in range(-300, 301, 28):
        for gy in range(-120, 300, 28):
            if (abs(gx) < 26 and gy < 190) or gy > 236:
                continue  # keep the avenue and the strip before the wall clear
            if rnd.random() < 0.18:
                continue
            w = rnd.uniform(10, 20)
            h = rnd.uniform(18, 70) * (1.3 if abs(gx) < 120 and 40 < gy < 220 else 1.0)
            W.box("cb%d" % k, (w, w, h), (gx + rnd.uniform(-3, 3), gy + rnd.uniform(-3, 3), h / 2),
                  W.windows_mat("cf%d" % (k % 24), seed=k % 24, lit=0.22, bay=1.8, floor=3.3))
            k += 1
    # outside the wall: the "dead world" as told - dark ash ground, dead trees, toxic fog
    ash = W.pbr("ash", "#2b2a27", "#1d1c1a", rough=0.95, scale=0.05, bump=0.5)
    W.box("outside", (2000, 1200, 0.1), (0, 950, -0.04), ash)
    bark = W.pbr("bark", "#1c1814", "#2a241e", rough=0.9, scale=3, bump=0.4)
    for i in range(140):
        x, y = rnd.uniform(-250, 250), rnd.uniform(380, 900)
        h = rnd.uniform(4, 11)
        W.cyl("tr%d" % i, 0.18 * h / 8, h, (x, y, h / 2), bark, verts=8)
        for b in range(3):
            bh = h * rnd.uniform(0.45, 0.85)
            ang = rnd.uniform(0, 6.28)
            ln = h * rnd.uniform(0.25, 0.45)
            c = Vector((x, y, bh)) + Vector((math.cos(ang), math.sin(ang), 0.9)).normalized() * ln / 2
            o = W.cyl("br%d_%d" % (i, b), 0.06 * h / 8, ln, c, bark, verts=6)
            o.rotation_euler = (R(50), 0, ang + R(90))
    for i in range(40):  # big dead trees near the low wasteland camera
        x, y = rnd.uniform(-60, 50), rnd.uniform(470, 640)
        h = rnd.uniform(9, 18)
        W.cyl("tn%d" % i, 0.3 * h / 12, h, (x, y, h / 2), bark, verts=8)
        for b in range(4):
            bh = h * rnd.uniform(0.4, 0.9)
            ang = rnd.uniform(0, 6.28)
            ln = h * rnd.uniform(0.25, 0.5)
            c = Vector((x, y, bh)) + Vector((math.cos(ang), math.sin(ang), 0.9)).normalized() * ln / 2
            o = W.cyl("bn%d_%d" % (i, b), 0.09 * h / 12, ln, c, bark, verts=6)
            o.rotation_euler = (R(50), 0, ang + R(90))
    for i in range(70):  # broken rubble
        s = rnd.uniform(1, 5)
        W.box("rb%d" % i, (s, s * rnd.uniform(0.5, 1.5), s * 0.4), (rnd.uniform(-250, 250), rnd.uniform(370, 900), s * 0.15), ash,
              rot=(0, 0, rnd.uniform(0, 3)))
    # moonlight for the outside (named so shots can switch it)
    W.light("SUN", (0, 0, 80), 0.0, (0.75, 0.85, 0.8), rot=(R(-58), 0, R(25))).name = "moon_out"  # from beyond the wall


import film as FILM  # noqa: E402  (shared IK hands + station props)


def station_set():
    TF.station()
    # clock digits switch 02:16 -> 02:17
    W.text_png(["02:16"], os.path.join(W.TMP, "clock16.png"), (512, 200), fg=(255, 60, 40), bg=(10, 4, 4), font=150)
    # radio speaker glow (lights up with the signal)
    W.light("POINT", (-0.45, 0.75, 1.02), 0.0, (1.0, 0.62, 0.25), 0.1).name = "radioglow"
    bpy.data.objects["radioglow"].data.energy = 0.0
    dark = bpy.data.materials["darkmetal"]
    W.box("kbtray", (0.62, 0.26, 0.025), (0.75, 0.865, 0.985), dark, bevel=0.004)
    W.box("kbd", (0.46, 0.16, 0.022), (0.75, 0.84, 1.008), W.pbr("kbcase", "#2c2e33", rough=0.6, scale=4), bevel=0.004)
    W.panel("kbkeys", 0.44, 0.14, (0.75, 0.84, 1.0195), W.emis("kbkeys", "#ffffff", 0.35, img=FILM.SC.keyboard_png())).rotation_euler = (0, 0, 0)


def set_haze(density, color):
    w = bpy.context.scene.world
    for n in w.node_tree.nodes:
        if n.type == "PRINCIPLED_VOLUME":
            n.inputs["Density"].default_value = density
            n.inputs["Color"].default_value = W.C(color)


def scope_png(t, mode):
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(W.TMP, "scope_%s_%05d.png" % (mode, int(t * FPS)))
    if os.path.exists(path):
        return path
    im = Image.new("RGB", (512, 384), (2, 14, 6))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 64):
        d.line([(x, 0), (x, 384)], fill=(8, 40, 16))
    for y in range(0, 384, 64):
        d.line([(0, y), (512, y)], fill=(8, 40, 16))
    rnd = random.Random(int(t * FPS))
    pts = []
    for x in range(0, 512, 3):
        if mode == "flat":
            y = 192 + rnd.uniform(-1.5, 1.5)
        elif mode == "static":
            y = 192 + rnd.uniform(-70, 70) * (0.5 + 0.5 * math.sin(x * 0.05 + t * 9))
        else:  # voice
            env = 0.5 + 0.5 * math.sin(t * 7 + x * 0.02)
            y = 192 + math.sin(x * 0.11 + t * 25) * 70 * env + rnd.uniform(-12, 12)
        pts.append((x, y))
    d.line(pts, fill=(120, 255, 150), width=4)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(5)), 0.4)
    im.save(path)
    return path


def set_image(mat, path):
    for n in bpy.data.materials[mat].node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.load(path, check_existing=True)


def set_emit(mat, s):
    for n in bpy.data.materials[mat].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = s


# ------------------------------------------------------------------ hero (station shots)
HERO_POS = Vector((0.62, 0.52, 0.0))


def voice_env(t):
    """rough loudness of the radio voice, for the dial pulse"""
    if not (VOICE[0] <= t < VOICE[1]):
        return 0.0
    u = t - VOICE[0]
    return clamp(0.55 + 0.45 * math.sin(u * 13) * math.sin(u * 3.1 + 1)) * (0.25 if 1.6 < u < 1.95 else 1.0)


def hero_state(t):
    """returns (rig yaw deg, pose dict, face dict, tint) - a living pose at every frame"""
    pose = H.relaxed(34, -38)
    br = math.sin(t * 2 * math.pi / 3.6)  # breathing
    sway = math.sin(t * 2 * math.pi / 5.3)
    # weight on the right leg, left knee soft, hips/shoulders counter-tilted
    pose.update({"upperleg01__L": (-6, 0, 4), "lowerleg01__L": (14, 0, 0), "spine05": (0, 0, 2.5 + sway),
                 "spine03": (6 + 1.2 * br, 0, -2), "spine01": (1 + 0.8 * br, 0, -1.5), "neck01": (4, 0, 0)})
    face = {"blink": 0.0}
    for b in (31.4, 33.9, 37.0, 40.1, 44.2):  # blinks (fast close, slower open)
        if b <= t < b + 0.16:
            face["blink"] = 1 - abs((t - b) / 0.08 - 1)
    tint = (0.66, 0.70, 0.84)
    yaw = 180.0  # back 3/4: working at the rack
    # I: working at the rack - right hand on a knob, small turning motion; at 32.3 he turns toward the radio
    work = 1 - ease(span(t, 32.3, 32.9))
    knob = math.sin(t * 5.0) * 4 * work
    pose.update({"upperarm01__R": (40 * work + 3 * (1 - work), 0, 30 * work + 34 * (1 - work)),
                 "lowerarm01__R": (25 * work - 38 * (1 - work), 0, 8 + knob), "wrist__R": (-10 * work, knob, 0)})
    turn = back(span(t, 32.3, 33.0), 1.4)
    yaw = 180 + 62 * turn  # turns his body toward the radio (his left)
    pose["head"] = (4 - 6 * turn, 0, 0)
    if t >= 36.5:  # K..N: facing the radio, leaning in to listen
        yaw = 242.0
        lean = ease(span(t, 37.0, 38.2)) * (1 - 0.6 * ease(span(t, 43.0, 44.0)))
        pose["spine03"] = (6 + 14 * lean + br, 0, -2)
        pose["head"] = (6 * lean, 0, 0)
        face.update(eyes="open", brows="calm", look=(0.0, 0.1))
        if t >= 37.2:
            face.update(eyes="wide", brows="up", mouth=0.12 * ease(span(t, 37.2, 37.6)))
        if t >= 40.7:  # listening: hand creeping toward the dial
            reach = ease(span(t, 40.9, 42.2)) * (1 - ease(span(t, 43.4, 44.6)))
            pose["upperarm01__R"] = (3 + 45 * reach, 0, 34 - 22 * reach)
            pose["lowerarm01__R"] = (-38 + 70 * reach, 0, 12)
            face.update(eyes="wide", brows="up", mouth=0.2)
        if t >= 42.6:  # signal stopped: frozen, mouth closes slowly
            face.update(eyes="wide", brows="up", mouth=0.2 * (1 - ease(span(t, 43.2, 44.4))))
        tint = (1.0, 0.82, 0.62) if VOICE[0] <= t < VOICE[1] + 0.4 else (0.78, 0.8, 0.88)
    return yaw, pose, face, tint


# ------------------------------------------------------------------ cameras
def cam_for(t, s, hero, hp):
    name, _, t0, t1 = s
    u = (t - t0) / (t1 - t0)
    e = ease(u)
    if name == "A_aerial":
        return lerp((-160, -140, 150), (-95, -40, 118), e), lerp((0, 230, 20), (0, 280, 50), e), 24
    if name == "B_wall":
        return lerp((24, 268, 1.8), (20, 276, 2.4), e), lerp((0, 330, 40), (0, 330, 230), ease(u * 1.1)), 18
    if name == "C_screen":
        return lerp((1.0, 2, 1.6), (0.4, 16, 6), e), lerp((-1, 46, 28), (-1, 46, 30), e), lerp(26, 34, e)
    if name == "D_crest":
        return lerp((0, 322, 282), (0, 372, 270), e), lerp((0, 760, 90), (0, 640, 0), e), 22
    if name == "E_waste":
        return lerp((-20, 430, 3.0), (-8, 452, 3.6), e), (12, 620, 9), 26
    if name == "F_back":
        return lerp((40, 620, 2.0), (34, 600, 4.0), e), lerp((0, 330, 120), (0, 330, 135), e), 28
    if name == "G_tower":
        return lerp((2.5, -8, 1.0), (1.5, 2, 1.6), e), lerp((0, 120, 22), (0, 120, 26), e), 20
    if name == "H_clock":
        return lerp((0.32, 0.55, 2.05), (0.2, 0.95, 2.18), e), (0.1, 1.45, 2.25), 40
    if name == "I_wide":
        return lerp((2.1, -2.3, 1.55), (1.7, -1.9, 1.45), e), lerp((0.2, 0.8, 1.15), (0.0, 0.85, 1.15), e), 26
    if name == "J_scope":
        return lerp((-0.98, 0.38, 1.04), (-1.02, 0.62, 1.01), e), (-1.05, 0.95, 1.0), 35
    face_dir = Vector((math.sin(R(hero_state(t)[0])), -math.cos(R(hero_state(t)[0])), 0))
    side = Vector((-face_dir.y, face_dir.x, 0))
    if name == "K_face":
        d = lerp(1.25, 0.85, e)
        return hp + face_dir * d + side * 0.35 + Vector((0, 0, -0.06)), hp + Vector((0, 0, -0.05)), 45
    if name == "L_radio":
        return lerp((-0.15, 0.05, 1.25), (-0.28, 0.25, 1.18), e), (-0.5, 1.05, 0.98), 30
    if name == "M_listen":
        d = lerp(1.2, 1.0, e)
        return hp + face_dir * d - side * 0.3 + Vector((0, 0, -0.12)), hp + Vector((0, 0, -0.1)), 45
    # N: slow pull back, hero frozen at the silent radio
    return lerp((-1.6, -0.6, 1.5), (-1.9, -1.1, 1.55), e), lerp((0.0, 0.8, 1.2), (0.0, 0.8, 1.25), e), 28


MIST = [None]


# ------------------------------------------------------------------ frame
def frame(t, kind, hero, set_tint, cam):
    s = shot_at(t)
    hp = Vector((0, 0, 0))
    if kind == "city":
        waste = s[0] in ("D_crest", "E_waste", "F_back")
        set_haze(0.0, "#1c2642")
        if s[0] == "D_crest":
            MIST[0]("#4e5648", 60, 1500, 0.7)
        elif waste:
            MIST[0]("#4e5648", 10, 650, 0.85)
        else:
            MIST[0]("#1a2440", 40, 1400, 0.75)
        bpy.data.objects["moon_out"].data.energy = 2.2 if waste else 0.0
    else:
        yaw, pose, face, tint = hero_state(t)
        hero.rig.location = HERO_POS
        hero.rig.rotation_euler = (0, 0, R(yaw))
        hero.pose(**pose)
        work = 1 - ease(span(t, 32.3, 32.9))
        if work > 0.01:  # the hand really rests on a knob (no clipping into the rack)
            for i in (2, 3, 4, 5):
                hero.rig.pose.bones["finger%d-1.R" % i].rotation_euler = (R(30), 0, 0)
                hero.rig.pose.bones["finger%d-2.R" % i].rotation_euler = (R(40), 0, 0)
            hero.rig.pose.bones["wrist.R"].rotation_euler = (R(28), 0, R(14 + 24 * math.sin(t * 5.0)))
        FILM.hand_ik(hero.rig, {"R": (Vector((0.63, 0.83, 1.15)), Vector((1.35, 0.35, 0.7)), work)} if work > 0.01 else {})
        hero.face(**face)
        set_tint(tint)
        bpy.context.view_layer.update()
        hp = hero.head.matrix_world.translation.copy()
        set_image("clock", os.path.join(W.TMP, "clock16.png" if t < 29.4 else "clock.png"))
        sig = t >= 30.9
        if VOICE[0] <= t < VOICE[1]:
            mode = "voice"
        elif t >= VOICE[1] or not sig:
            mode = "flat"
        else:
            mode = "static"
        set_image("scope", scope_png(t, mode))
        dial = 0.4
        if sig and t < VOICE[1] + 0.3:
            dial = 2.0 + (1.5 * voice_env(t) if mode == "voice" else 0.6 * (random.Random(int(t * FPS)).random()))
        if t >= VOICE[1] + 0.3:
            dial = 0.4 + 1.6 * (1 - ease(span(t, VOICE[1] + 0.3, VOICE[1] + 1.2)))
        set_emit("dial", dial)
        bpy.data.objects["radioglow"].data.energy = 6.0 * (dial - 0.4)
    pos, tgt, lens = cam_for(t, s, hero, hp)
    pos = Vector(pos) + drift(t, 25 if kind == "city" and s[0] in ("A_aerial",) else (6 if kind == "city" else 1))
    cam.set(pos, tgt, lens=lens, fstop=5.6 if kind == "station" else 11, shake=0)


def main():
    out, kind = sys.argv[1], sys.argv[2]
    if "," in sys.argv[3] or sys.argv[4] == "-":
        frames = [int(x) for x in sys.argv[3].split(",")]
    else:
        frames = list(range(int(sys.argv[3]), int(sys.argv[4]) + 1))
    scale = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    frames = [f for f in frames if shot_at(f / FPS)[1] == kind]
    os.makedirs(out, exist_ok=True)
    col = W.setup(scale, taa=int(os.environ.get("TAA", "8")))
    from lib import Cam
    cam = Cam()
    hero, set_tint = None, None
    if kind == "city":
        city_set()
        MIST[0] = W.mist_comp()
    else:
        station_set()
        hero = W.make_hero(col)
        set_tint = W.tint_hero(col)
    sc = bpy.context.scene
    for f in frames:
        path = os.path.join(out, "f_%04d.png" % f)
        if os.path.exists(path):
            continue
        t0 = time.time()
        frame(f / FPS, kind, hero, set_tint, cam)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, shot_at(f / FPS)[0], round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
