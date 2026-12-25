"""Part 4, 0 - 8.5 s: at the great wall. Clock of part 4 = narrator + 4.2 s; first the Champion speaks"""
from gate_set import *
from champ_act import champ_stand, champ_eyes, brows, ctop, voice_env
from mia_face import mia_png
CY = Y - 3.4; HIT = 5.05; G = {}


def build(need):
    build_gate(); wall_at(-1)


def mface(**k):
    tex("mia_face", mia_png(TMPD, **k))


def mia_stand(pos, yaw, t, sad=True):
    mia.scale = (1.17,) * 3; pose(mia, pos, yaw, {"spine03": (6, 0, 0), "head": (2, 0, 4), "upperleg01__L": (-4, 0, 1), "lowerleg01__L": (6, 0, 0), **{"finger%d-%d__%s" % (a, b, c): (22, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}, None, headw=1.12); f, s = P.fwd(yaw), P.side_r(yaw); c = (P.bone_w(mia, "upperarm01.L") + P.bone_w(mia, "upperarm01.R")) / 2; b = .01 * math.sin(t * 3)
    arms(mia, yaw, *[(c + f * .17 - up * (.16 + b) + s * g * .045, P.bone_w(mia, "upperarm01." + q) + s * g * .4 - up * .6, up * .8 - s * g * .5 + f * .1, f * -.7 + up * .3) for q, g in (("R", 1), ("L", -1))]); mface(eyes="closed" if int(t * 15) % 47 in (3, 4) else "wide", mouth="flat", brows="sad" if sad else "up", look=(0, 0))


def base(**k):
    return dict(dict(grade="city", ink=.8, nums=[], haze=.8), **k)


def s_(*rk):
    def f():
        show(*rk); noise_off(); wall_at(-1); [setattr(o, "hide_render", True) for o in G.get("cr", [])]
    return f


s_r, fy = P.side_r(0), Vector((0, 1, 0))


def say(f):
    """how loud the Champion speaks in this drawing"""
    if "env" not in G:
        G["env"] = voice_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../out/vo_power0/champ.mp3"), 0, 4.55)
    return float(G["env"][f]) if 0 <= f < len(G["env"]) else 0.0


def arrive(q):
    t = q.t; v = say(q.f); o_ = ss(t, .25, .6) * (1 - ss(t, 1.35, 1.75)); champ_stand((.04 * math.sin(t * 2.4), CY, 0), 0, t, head=kf(t, [(0, -14), (.5, 6), (1.1, -8), (1.8, 3)]), tilt=9 + 4 * v, low=2 + 5 * o_, gaze=Vector((0, -1, -.15)), brow=1.2 + .5 * v, jaw=v, tw=10 * o_, side=3 + 4 * math.sin(t * 2.4), wide=.35); sh = P.bone_w(champ, "upperarm01.R"); r0, r1 = sh + s_r * .27 - up * .80 - fy * .15, sh + s_r * .52 + up * (.02 + .05 * v) - fy * .42; sL = P.bone_w(champ, "upperarm01.L"); arms(champ, 0, (r0.lerp(r1, .28 * o_), sh + s_r * .9 - up * .7 + fy * .4), (sL - s_r * .20 - up * .80 - fy * (.12 + .05 * math.sin(t * 2.4)), sL - s_r * .9 - up * .6 + fy * .5)); mia_stand((1.70, CY + 1.3, 0), 8, t); stand_pose(hero, 1, (.42, CY - 6.3, 0), 180, headw=1.0, kind="wait", br=1.5 * math.sin(t * 2.6)); return base(cam=((-1.55 + .3 * q.d, CY - 10.2 + .7 * q.d, 1.55), (.35, CY, 2.35), -1.5, 27), nums=[(ctop(), "9,999", 10000), (top(hero), "0", 3), (top(mia), "9", 4)])


def nine(q):
    """This is 9999"""
    t = q.t; k = ss(t, 2.05, 2.45); f, s = champ_stand((0, CY, 0), 4, t, head=kf(t, [(1.8, -8), (2.5, 4), (3.1, -6), (4.2, 2)]), tilt=6 + 5 * say(q.f), jaw=say(q.f), tw=-7 * k, side=2 + 3 * math.sin(t * 2.6), wide=.35, low=3 * k, gaze=Vector((-.15, -1, -.1)), brow=1.3 + .5 * say(q.f)); sh = P.bone_w(champ, "upperarm01.R"); r0 = sh + s * .27 - up * .80 + f * .15; sL = P.bone_w(champ, "upperarm01.L"); arms(champ, 4, (r0 - s * .06 + f * .06 * k, sh + s * .9 - up * .6 - f * .5), (sL - s * .21 - up * .80 + f * (.12 + .04 * math.sin(t * 2.6)), sL - s * .9 - up * .6 - f * .5)); h = P.bone_w(champ, "head")
    if q.n == 0 or "h" not in G:
        G["h"] = h.copy()
    h = G["h"]; return base(cam=(h + Vector((-.85 + .12 * q.d, -2.60 + .40 * q.d, -.50)), h + Vector((.02, 0, .06)), -3, 38), nums=[(ctop(), "9,999", 10000)], pop=pop(t, 2.55) if t > 2.5 else 1, shake=.02 * math.exp(-(t - 2.55) * 6) if t > 2.55 else 0)


def guard_pose(y, k, back, low=0.0):
    """both forearms crossed before the face; k = how far up"""
    d = {}; [P.fist(d, q) for q in "LR"]; d.update({"upperleg01__L": (-34 - 14 * low, 0, -10), "lowerleg01__L": (40 + 22 * low, 0, 0), "upperleg01__R": (20, 0, 12), "lowerleg01__R": (26 + 20 * low, 0, 0), "foot__R": (-14, 0, 0), "spine05": (10 + 8 * low, 0, 0), "spine03": (10 + 6 * low, 0, 0), "head": (-10 - 8 * low, 0, 0)}); pose(hero, (0, y, 0), 180, d, None, headw=1.0); f, s = P.fwd(180), P.side_r(180); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); c = (sR + sL) / 2 + f * .30 + up * .12
    arms(hero, 180, ((sR - up * .45 + s * .1).lerp(c - s * .10 + f * .03, k), sR + s * .35 - up * .55 + f * .2), ((sL - up * .45 - s * .1).lerp(c + s * .10 - f * .03, k), sL - s * .35 - up * .55 + f * .2)); return f, s


def cracks(t, c):
    if "cr" not in G:
        r = random.Random(4); L = []; K_ = K.flat("crk", "#2c2040")
        for j in range(22):
            a = r.uniform(0, 2 * math.pi); p = Vector((0, 0, .014)); e_ = 0
            for i in range(7):
                a += r.uniform(-.55, .55); e = p + Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.3, .75); n = Vector((-math.sin(a), math.cos(a), 0)) * .05 * (1 - i / 7.5); o = mesh("crk", [p - n, p + n, e + n * .8, e - n * .8], [(0, 1, 2, 3)], K_); o["d"] = e_; L.append(o); e_ += (e - p).length; p = e
        G["cr"] = L
    for o in G["cr"]:
        o.hide_render = t < 0 or o["d"] > t * 26; o.location = c


def hits(q):
    """everything he has: the street breaks under them"""
    t = q.t - HIT; a = max(0, t); bk = .95 * (1 - math.exp(-a * 5)); y = CY - 1.75; guard_pose(y - bk, ss(t, -.5, -.16), bk, low=ss(t, -.02, .12)); face(hero, eyes="open" if t < .02 or t > .5 else "narrow", brows="down", smile=0, look=(0, .3)); hit = Vector((-.03, y + .52 - min(bk, .55), 1.47)); champ_punch((0, CY, 0), 0, t, hit); cracks(t, (0, y, 0)); DUST["d"].at(t, (0, y - .2, .1), 9, 1.3, life=1.1); DUST["r"].at(t, (0, y, .05), 6, 7, life=2); mia_stand((2.6, CY + 1.9, 0), 20, q.t); return base(cam=((-4.7 + .5 * q.d, y - 2.6 - .4 * q.d, .92), (.05, y + .35 - .3 * a, 1.45), 2.5, 27), shake=.22 * math.exp(-t * 4.5) if t >= 0 else 0, wave=[Vector((0, y + .3, 1.5)), a * 1.2] if t >= -.01 else None, nums=[(ctop(), "9,999", 3)], ink=.75)


def scared(q):
    """the arms come down: he still stands. The one who is afraid is the Champion"""
    t = q.t; y = CY - 2.9; k = 1 - ss(q.u, .15, .6); guard_pose(y, k, 0, low=.3 * k); face(hero, eyes="open", brows="down", smile=0, look=(0, .2)); b = ss(q.u, .5, 1.1); champ_stand((0, CY + .55 * b, 0), 0, t * 2, head=0, tilt=5 - 7 * b, low=-3 * b, wide=.4, side=3 - 5 * b, gaze=Vector((0, -1, -.28)), brow=1.2 - 2.4 * b); sL, sR = P.bone_w(champ, "upperarm01.L"), P.bone_w(champ, "upperarm01.R"); f, s = P.fwd(0), P.side_r(0); arms(champ, 0, (sR + s * .22 - up * (.80 - .10 * b) + f * (.13 + .16 * b), sR + s * .9 - up * .6 - f * .5), (sL - s * .22 - up * (.80 - .10 * b) + f * (.13 + .16 * b), sL - s * .9 - up * .6 - f * .5)); champ_eyes(Vector((0, -1, -.3))); DUST["d"].at(q.u + .75, (0, CY - 1.95, .1), 9, 1.3, life=1.7); return base(cam=((-.95 + .1 * q.d, y - 1.75 + .15 * q.d, 1.72), (.20, CY + .3, 2.02), -1.5, 33), nums=[(ctop(), "9,999", 10000)])


SHOTS = [(0, s_(hero, champ, mia), arrive), (1.8, s_(champ), nine), (4.2, s_(hero, champ, mia), hits), (6.35, s_(hero, champ), scared)]; END = 8.5
