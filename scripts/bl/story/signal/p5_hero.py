"""the hero of part two: the same boy, calm. When the power wakes his eyes burn white, light runs in his arms and the 0 flares behind him"""
from p5_giant import *
from PIL import Image, ImageDraw, ImageFilter


def turnw(n, a, ax):
    S.turn(hero, n, Matrix.Rotation(R(a), 3, ax))


def timeline(cut, fast=()):
    """[(name, setup, draw, seconds)] -> SHOTS, STEP, END; only the fast shots are drawn on every one of the 30 pictures a second, the calm ones on every second"""
    S_, st, t = [], {}, 0.0
    for i, (n, a, b, d) in enumerate(cut):
        S_.append((round(t, 3), a, b)); st[i] = 1 if n in fast else 2; t = round((t + d) * 30) / 30
    return S_, st, t


def eyes_png(k):
    """k 0..1: calm dark eyes under low brows -> burning white"""
    n = int(round(k * 10)); out = "/tmp/claude-0/-home-user--/1bb77a2a-702e-5f3f-b250-c3f3a3fcc492/scratchpad/eyes_%02d_%d.png" % (n, os.getpid())
    if not os.path.exists(out):
        im = Image.open(H3.face_png(eyes="calm", brows="calm", smile=0)).convert("RGB"); im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS); W_, H_ = im.size; c = W_ / H3.FW; cx, cy = W_ * .25, H_ * .56 + 8 * c; sk = (245, 236, 232); ink = (24, 22, 44); d = ImageDraw.Draw(im); d.rectangle([cx - 270 * c, cy - 170 * c, cx + 270 * c, cy + 84 * c], fill=sk)
        for g in (-1, 1):
            X = lambda u: cx + g * (140 + u) * c; Y = lambda v: cy + v * c
            top = [(-70, 6), (-40, -16), (0, -26), (40, -30), (78, -22)]; low = [(84, -4), (60, 30), (20, 42), (-24, 38), (-56, 22)]; sh = [(X(u), Y(v)) for u, v in top + low]; d.polygon(sh, fill=(250, 248, 246))
            if n < 10:
                m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(sh, fill=255); q = Image.new("L", im.size, 0); ImageDraw.Draw(q).ellipse([X(4) - 33 * c, Y(-32), X(4) + 33 * c, Y(40)], fill=int(255 * (1 - k))); im.paste(ink, mask=Image.composite(q, Image.new("L", im.size, 0), m)); d = ImageDraw.Draw(im)
            d.polygon([(X(u), Y(v)) for u, v in ((-78, 14), (-42, -20), (0, -32), (42, -37), (96, -30), (90, -12), (76, -16), (40, -22), (0, -17), (-40, -7))], fill=ink); d.line([(X(u), Y(v)) for u, v in low[1:]], fill=(96, 74, 100), width=round(5 * c), joint="curve")
            d.polygon([(X(u), Y(v)) for u, v in ((-74, -50), (0, -78), (92, -100), (100, -90), (6, -58), (-72, -28))], fill=ink)
        d.rectangle([cx - 90 * c, cy + 110 * c, cx + 90 * c, cy + 260 * c], fill=sk); d.line([(cx - 44 * c, cy + 196 * c), (cx - 8 * c, cy + 190 * c), (cx + 46 * c, cy + 199 * c)], fill=ink, width=round(9 * c), joint="curve"); d.line([(cx + 4 * c, cy + 104 * c), (cx - 12 * c, cy + 124 * c), (cx + 4 * c, cy + 128 * c)], fill=(150, 112, 120), width=round(6 * c), joint="curve")
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(out)
    return out


def hero_eyes(k):
    m = bpy.data.materials["he_face"]; next(q for q in m.node_tree.nodes if q.type == "TEX_IMAGE").image = bpy.data.images.load(eyes_png(k), check_existing=True)


def still(rig, name, t, pos):
    """a recorded person who only stands: the weight goes from leg to leg, the chest and the arms live. There and back, so it never jumps. The feet stay where they are"""
    n = (len(runner.CLIPS[name]["P"]) - 2) / 60; u = t % (2 * n); runner.clip(rig, name, u if u < n else 2 * n - u); a, b = P.bone_w(rig, "foot.L"), P.bone_w(rig, "foot.R"); toe = "toe1-1." if "toe1-1.L" in rig.pose.bones else "foot."
    rig.location += Vector((pos[0] - (a.x + b.x) / 2, pos[1] - (a.y + b.y) / 2, 0)); bpy.context.view_layer.update(); rig.location.z += pos[2] + .03 - min(P.bone_w(rig, toe + q, toe == "foot.").z for q in "LR"); bpy.context.view_layer.update()


def calm(t, pos, yaw, k=0.0, ring=0.0, cam=None, wind=(1.2, .5, .2), chin=2):
    """he stands with his feet on the rock, arms down, not afraid of anything. k = how much of the power is awake -> lines of light"""
    leap(.05 + .12 * math.sin(t * 1.3) ** 2, pos, yaw, cock=1.2); f, s = P.fwd(yaw), P.side_r(yaw); br = math.sin(t * 2.1)
    turnw("spine03", 3 + 1.2 * br, s); turnw("neck01", -2, s); turnw("head", chin, s)
    for sd, g in (("R", 1), ("L", -1)):
        turnw("upperarm01." + sd, -g * (6 + br), f); turnw("lowerarm01." + sd, 5, s); turnw("upperleg01." + sd, -g * 4, f)
    if k == 0:                                                                # power asleep: a recorded man who waits
        hbase(yaw, .6); still(hero, "calm_man", t, pos); turnw("head", chin, s); bpy.context.view_layer.update()
    bpy.context.view_layer.update(); lo = min(P.bone_w(hero, "toe1-1." + q).z for q in "LR"); hero.location.z += pos[2] + .03 - lo; bpy.context.view_layer.update(); hero_eyes(k); alive.dress(t + 3, wind, long=1.7, wide=1.5); return lights(k, ring, cam, f, s)


def aura(k=1.0, s=1.0):
    """the burning air round him while his eyes burn"""
    c = (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "head")) / 2; return (c, "aura", k, s)


def lights(k, ring, cam, f, s):
    L = []; r = random.Random(4)
    if ring > 0:
        ch = P.bone_w(hero, "spine01", True) + up * .10 - f * .34; n = max(2, int(120 * min(1, ring))); L.append(([ch + s * math.cos(a) * .80 + up * math.sin(a) * 1.10 for a in [math.pi / 2 + 2 * math.pi * i / 120 for i in range(n + 1)]], .055, 1, 0))
    if k > 0:
        cam_d = Vector(cam)
        for sd in "LR":
            A = [P.bone_w(hero, "upperarm02." + sd), P.bone_w(hero, "lowerarm01." + sd), P.bone_w(hero, "wrist." + sd), P.bone_w(hero, "finger3-1." + sd)]; pts = []; q = []
            for i in range(25):
                u = i / 24 * 3; j = min(2, int(u)); c = A[j].lerp(A[j + 1], u - j); d = (cam_d - c).normalized(); ax = (A[j + 1] - A[j]).normalized(); w = d.cross(ax).normalized(); o = r.uniform(-1, 1) * .020 * (1 - .5 * i / 24); pts.append(c + d * (.052 - .010 * u) + w * o)
                if i % 5 == 3:
                    q.append([pts[-1]] + [pts[-1] + w * r.choice((-1, 1)) * .012 * m_ + ax * .016 * m_ for m_ in (1, 2)])
            L.append((pts[4:4 + int(21 * k)], .008, k, 1)); L += [(x, .004, .9 * k, 1) for x in q[1:]]
        hd = bpy.data.objects["kai_head"]; m = hd.matrix_world; R0 = max(v.co.length for v in hd.data.vertices)
        for g in (-1, 1):
            e0 = -.06 * 180 - 180 * 8 / H3.FH; P_ = lambda u, v: m @ (alive._dir(g * 360 * (140 + u) / H3.FW, e0 - 180 * v / H3.FH) * R0 * 1.015); L += [([P_(u, v) for u, v in ((-62, 6), (-40, -6), (0, -16), (40, -21), (74, -15), (80, -2), (58, 27), (20, 38), (-24, 34), (-52, 20))], .004, k, 3)]
    return L


def frame(q, k=0, ring=0, close=False):
    gz = ground(HX, HY); g = giant_pose((13, 86, -60), s=56, RA=((-.88, -.18, .30), (.10, -.62, .78)), LA=((.80, -.05, -.60), (.26, -.62, -.42)), lean=10, head=14); hc, q3, ey = eyes_of(g); p = Vector((HX, HY, gz)); c = Vector((HX - .35, HY - 3.1, gz + .62)); L = calm(q.t, p, -6, k, ring, c, chin=0)
    for o, v, t0, w, k_ in GI["cr"]:
        o.hide_render = True
    h = P.bone_w(hero, "head"); a = dict(cam=((h.x - .10, h.y - 1.25, h.z + .06), (h.x, h.y, h.z + .13), 0, 62)) if close else dict(cam=(c, (HX + .22, HY, gz + 1.22), 0, 30))
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, hot=ey, hotk=.8, mist=FAR[:1], light=L, shake=0, **a)


SHOTS = [(0, lambda: show(hero), lambda q: frame(q)), (1, lambda: show(hero), lambda q: frame(q, 1, 1)), (2, lambda: show(hero), lambda q: frame(q, 1, 0, True))]; END = 3
