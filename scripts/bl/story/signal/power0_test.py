"""POWER 0 - 15 s cold-open fight test in the city at dusk.
usage: python3 power0_test.py <out_dir> [scale] [frames: all | even | a,b,c | mid] [worker k/n]"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import world as W
import film as F
import power0 as P
from demo import ease, span, lerp, clamp

R = math.radians
FPS = 30
DUR = 15.0
HX, HY = 0.0, 40.0          # hero stands mid-avenue, facing +y (the screens)
HYAW, CYAW = 180.0, 0.0
T1, T2 = 1.6, 7.8           # the two impacts
SCAN = (9.8, 11.8)          # 2D scanner insert (not rendered)

# shot table: (t0, t1, id)
SHOTS = [(0.0, 1.0, "s1_wide"), (1.0, 1.6, "s2_champ_air"), (1.6, 2.5, "s3_catch"), (2.5, 3.7, "s4_street"),
         (3.7, 4.7, "s5_hero_calm"), (4.7, 5.6, "s6_champ_shock"), (5.6, 6.8, "s7_roar"), (6.8, 7.8, "s8_charge"),
         (7.8, 8.6, "s9_hit2"), (8.6, 9.8, "s10_crater"), (9.8, 11.8, "scan"), (11.8, 15.0, "s12_look")]


def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def champ_state(t):
    """-> pos, kind, u, glow"""
    cy0 = HY + 1.55
    if t < T1:
        # leap from far down the avenue: arc, landing on the punch
        a = clamp(t / T1)
        y = lerp(HY + 16, cy0, ease(a, 1.3) if False else a)
        z = 7.0 * 4 * a * (1 - a) * (1 - a * 0.3)
        z = max(0.0, z * (1 - ease(span(t, 1.3, T1))))
        kind, u = ("air", 0.0) if t < 1.35 else ("punch", ease(span(t, 1.35, T1)))
        return Vector((HX, y, z)), kind, u, 0.6 * span(t, 0.6, 1.4)
    if t < 5.6:
        return Vector((HX, cy0, 0)), "punch", 1.0, max(0.0, 0.6 - (t - T1) * 1.5)
    if t < 6.8:  # hops back and powers up
        b = ease(span(t, 5.6, 5.95))
        return Vector((HX, cy0 + 2.0 * b, 0.25 * math.sin(math.pi * b))), "roar", 1.0, ease(span(t, 5.9, 6.6))
    if t < T2:  # charge: windup, then the full punch to the chest
        a = span(t, 6.8, T2)
        y = lerp(cy0 + 2.0, HY + 1.25, ease(a))
        return Vector((HX, y, 0)), ("windup", 0) if False else ("punch" if a > 0.55 else "windup"), \
            ease(span(t, 7.3, T2)), 1.0
    tr = 0.0
    if t > 8.6:
        tr = 1.0
    return Vector((HX, HY + 1.25, 0)), "punch", 1.0, max(0.0, 1.0 - (t - T2) * 2.5) + 0.0 * tr


def build(scale):
    os.environ.setdefault("NCROWD", "70")
    hero, set_tint, cam = F.build("city", scale, int(os.environ.get("TAA", "8")))
    col = hero.rig.users_collection[0]
    ch = P.build_champion(col)
    tmp = bpy.data.collections.new("champ_tmp")
    for o in col.objects:
        if o not in F.G["hero_objs"]:
            tmp.objects.link(o)
    ch_tint = W.tint_hero(tmp)
    hp = Vector((HX, HY, 0))
    fx = P.FX((HX, HY + 0.62, 1.12), (HX, HY + 0.25, 1.05), (HX, HY))
    # the ranking on every screen
    rk = os.path.join(W.TMP, "p0_rank.png")
    ranking_png(rk)
    for m in ("gov", "scr2", "scr3", "scr4"):
        F.set_image(m, rk)
        F.set_emit(m, 1.8)
    # onlookers on both sidewalks, facing the fight
    rnd = random.Random(5)
    crowd = F.G.get("crowd") or []
    for i, c in enumerate(crowd):
        sd = -1 if i % 2 else 1
        c["px"] = sd * rnd.uniform(10.5, 17.0)
        c["py"] = rnd.uniform(HY - 22, HY + 26)
    return hero, set_tint, cam, ch, ch_tint, fx


def ranking_png(path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1600, 900), (10, 12, 26))
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(P.FONT, 92)
    fm = ImageFont.truetype(P.FONT, 70)
    d.rectangle([0, 0, 1600, 150], fill=(150, 20, 30))
    d.text((60, 22), "CITY POWER RANKING", font=fb, fill=(255, 255, 255))
    rows = [("#1", "CHAMPION", "9,999", (255, 205, 80)), ("#2", "RANK 2", "7,410", (230, 230, 240)),
            ("#3", "RANK 3", "6,980", (230, 230, 240)), ("#4", "RANK 4", "6,215", (230, 230, 240))]
    for k, (a, b, c, col) in enumerate(rows):
        y = 210 + k * 170
        d.text((60, y), a, font=fm, fill=col)
        d.text((230, y), b, font=fm, fill=col)
        w = d.textlength(c, font=fm)
        d.text((1540 - w, y), c, font=fm, fill=col)
    im.save(path)


def update_crowd(t):
    crowd = F.G.get("crowd") or []
    import hero3 as H
    for c in crowd:
        r = c["rig"]
        r.scale = (c["sc"],) * 3
        r.location = (c["px"], c["py"], 0)
        dx, dy = HX - c["px"], HY - c["py"]
        yaw = math.degrees(math.atan2(dx, -dy))
        r.rotation_euler = (0, 0, R(yaw))
        d = H.relaxed(34, -38)
        sw = math.sin(t * 0.8 + c["ph"])
        jolt = 0.0
        for T in (T1, T2):
            if t >= T + abs(c["px"]) / 55:
                jolt = max(jolt, math.exp(-(t - T - abs(c["px"]) / 55) * 2.5))
        shield = 1.0 if t > T1 + 0.2 else 0.0
        d["spine03"] = (2 - 14 * jolt, 1.5 * sw, 0)
        d["head"] = (4 - 10 * jolt, 0, 0)
        if shield and (hash(c["rig"].name) % 3 == 0):  # some shield their faces
            d["upperarm01__L"] = (70, 0, -20)
            d["lowerarm01__L"] = (110, 0, -10)
        F.apply_pose(r, d)


def setup_light():
    F.set_sky("#6f86c8", "#ffb27a", 2.6)
    bpy.context.scene.view_settings.exposure = 0.6
    sun = bpy.data.objects["daysun"]
    sun.data.energy = 6.0
    sun.data.color = (1.0, 0.72, 0.5)
    sun.rotation_euler = (R(76), 0, R(160))
    for o in F.G["lamps"]:
        if o.name != "daysun" and o.data.type == "SPOT":
            o.data.energy = 2.5e6
    F.G["mist"]("#d09a86", 60, 900, 0.45)


def frame(t, hero, set_tint, cam, ch, ch_tint, fx):
    sid = shot_at(t)[2]
    tl = t - shot_at(t)[0]
    # champion
    cpos, kind, u, glow = champ_state(t)
    P.place(ch.rig, cpos, CYAW)
    P.place(hero.rig, (HX, HY, 0), HYAW)
    contact1 = Vector((HX, HY + 0.62, 1.12))
    chest = Vector((HX, HY + 0.18, 1.0))
    if kind == "punch" and t < 5.6:
        tgt = contact1 + Vector((0, 0.1, 0))
    elif kind == "punch":
        tgt = chest + Vector((0, 0.12, 0))
    else:
        tgt = None
    P.champ_pose(ch, kind, u, tgt=tgt, yaw=CYAW)
    if T2 <= t < 9.8:  # arm trembles against the body that does not move
        pb = ch.rig.pose.bones["spine03"]
    fistw = P.bone_w(ch.rig, "lowerarm02.R", tail=True)
    # hero: catches the first punch with one open hand, takes the second without moving
    if T1 - 0.12 <= t < 5.6:
        P.hero_pose(hero, "catch", ease(span(t, T1 - 0.12, T1)), tgt=fistw + Vector((0, -0.13, 0)), yaw=HYAW, t=t)
    else:
        P.hero_pose(hero, "stand", 1.0, yaw=HYAW, t=t)
    # faces
    if t < T1:
        P.set_champ_face(ch, eyes="narrow", brows="down", mouth=1.0 if t > 0.9 else 0.4)
    elif t < 4.7:
        P.set_champ_face(ch, eyes="narrow", brows="down", mouth=0.3)
    elif t < 5.6:
        P.set_champ_face(ch, eyes="wide", brows="up", mouth=0.5 if tl > 0.4 else 0.0)
    elif t < T2:
        P.set_champ_face(ch, eyes="narrow", brows="down", mouth=1.0)
    elif t < 11.8:
        P.set_champ_face(ch, eyes="wide", brows="up", mouth=0.6)
    else:
        P.set_champ_face(ch, eyes="wide", brows="sad", mouth=0.3)
    if t < 11.8:
        hero.face(eyes="calm", brows="calm", mouth=0.0, smile=0.0, look=(0.0, 0.25))
    else:
        hero.face(eyes="calm", brows="calm", mouth=0.0, smile=ease(span(t, 12.3, 12.9)) * 0.9, look=(0.0, 0.5))
    tint = (0.68, 0.6, 0.56)
    set_tint(tint)
    ch_tint(tint)
    fx.update(t, T1, T2, fist_w=fistw, glow=glow)
    update_crowd(t)
    bpy.context.view_layer.update()
    hh = hero.head.matrix_world.translation.copy()
    chh = ch.head.matrix_world.translation.copy()
    up = Vector((0, 0, 1))
    # cameras
    if sid == "s1_wide":
        u_ = ease(tl / 1.0)
        pos, tg, lens = Vector((-2.2, HY - 3.6, 0.45)).lerp(Vector((-2.0, HY - 3.0, 0.4)), u_), Vector((HX, HY + 6, 3.2)), 24
    elif sid == "s2_champ_air":
        pos = chh + Vector((2.3, -2.6, -0.9))
        tg, lens = chh + Vector((0, 0, -0.5)), 30
    elif sid == "s3_catch":
        u_ = ease(tl / 0.9)
        pos, tg, lens = Vector((HX - 3.4 + 0.5 * u_, HY - 1.3, 1.1)), Vector((HX, HY + 0.8, 1.25)), 30
    elif sid == "s4_street":
        u_ = ease(tl / 1.2)
        pos, tg, lens = Vector((HX + 3 - u_, HY - 18, 8.5 - 0.5 * u_)), Vector((HX, HY + 8, 2.5)), 26
    elif sid == "s5_hero_calm":
        f = P.fwd(HYAW)
        s = P.side_r(HYAW)
        pos = hh + f * (0.55 - 0.08 * tl) - s * (1.05 - 0.1 * tl) - up * 0.1
        tg, lens = hh - up * 0.05, 36
    elif sid == "s6_champ_shock":
        f = P.fwd(CYAW)
        pos = chh + f * (0.75 - 0.1 * tl) + Vector((-1.15 + 0.12 * tl, 0, -0.2))
        tg, lens = chh, 36
    elif sid == "s7_roar":
        u_ = ease(tl / 1.2)
        pos, tg, lens = Vector((HX + 3.4, HY - 1.8, 0.35)).lerp(Vector((HX + 3.0, HY - 1.2, 0.3)), u_), chh - up * 0.7, 22
    elif sid == "s8_charge":
        f = P.fwd(HYAW)
        pos = Vector((HX - 0.55, HY - 1.3, 1.45))
        tg, lens = Vector((HX, HY + 3.5, 1.5)), 30
    elif sid == "s9_hit2":
        pos, tg, lens = Vector((HX - 3.0, HY - 1.4, 0.3)), Vector((HX, HY + 0.6, 0.95)), 24
    elif sid == "s10_crater":
        u_ = ease(tl / 1.2)
        pos, tg, lens = Vector((HX - 3.6, HY - 5.5, 6.8)).lerp(Vector((HX - 3.2, HY - 5.0, 6.3)), u_), Vector((HX, HY + 0.6, 0.4)), 26
    else:  # s12: low, in front of the hero, looking up past him at the Champion
        f = P.fwd(HYAW)
        s = P.side_r(HYAW)
        u_ = ease(span(t, 11.8, 13.2))
        # side-front, low, on the side away from the Champion's punching arm (never inside him)
        pos = hh + Vector((1.3 - 0.3 * u_, 0.45 - 0.05 * u_, -0.55 + 0.05 * u_))
        tg, lens = hh + Vector((0, 0.3, 0.02)), 30
    cam.set(pos, tg, lens=lens, fstop=11, shake=0)
    # where the two heads are on screen (for the 2D power tags)
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    tags = {}
    for k, v in (("hero", hh + up * 0.28), ("champ", chh + up * 0.42)):
        p = world_to_camera_view(sc, sc.camera, v)
        tags[k] = [p.x, 1 - p.y, p.z]
    return sid, tags


def main():
    out = sys.argv[1]
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    sel = sys.argv[3] if len(sys.argv) > 3 else "even"
    wk = sys.argv[4] if len(sys.argv) > 4 else "0/1"
    k, n = (int(x) for x in wk.split("/"))
    N = int(DUR * FPS)
    if sel == "even":
        frames = list(range(0, N, 2))
    elif sel == "mid":
        frames = [int((a + b) / 2 * FPS) // 2 * 2 for a, b, i in SHOTS if i != "scan"]
    else:
        frames = [int(x) for x in sel.split(",")]
    frames = [f for f in frames if not (SCAN[0] <= f / FPS < SCAN[1]) and f / FPS < 13.4]
    frames = frames[k::n]
    os.makedirs(out, exist_ok=True)
    hero, set_tint, cam, ch, ch_tint, fx = build(scale)
    setup_light()
    import citizens
    sc = bpy.context.scene
    for f in frames:
        path = os.path.join(out, "f_%04d.png" % f)
        if os.path.exists(path):
            continue
        t0 = time.time()
        sid, tags = frame(f / FPS, hero, set_tint, cam, ch, ch_tint, fx)
        citizens.set_ink(sc.camera.matrix_world.translation.z < 6.0)
        citizens.cull(sc.camera)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        json.dump(dict(sid=sid, tags=tags), open(path[:-4] + ".json", "w"))
        print("FRAME", f, sid, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
