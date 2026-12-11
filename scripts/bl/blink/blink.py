"""'What if you stopped blinking for 24 hours?' - Leo on the blue background + a big cut-away eyeball.
usage: python3 blink.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 blink.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sleep"))
sys.path.insert(0, HERE)
_argv = sys.argv
sys.argv = ["x"]
import sleep as S
sys.argv = _argv
import eyeball as EB
import leo as L
import bpy
from mathutils import Vector
from lib import lerp, clamp, ease, eout, span, keys, Cam, reset

FPS = 24
END = 36.6
R = math.radians
text3d, pop, merge, rest_arms, idle = S.text3d, S.pop, S.merge, S.rest_arms, S.idle


def eblink(t, t0, close=0.09, hold=0.03, open_=0.12):
    """one blink starting at t0 -> 0..1"""
    if t < t0 or t > t0 + close + hold + open_:
        return 0.0
    if t < t0 + close:
        return ease((t - t0) / close)
    if t < t0 + close + hold:
        return 1.0
    return 1.0 - ease((t - t0 - close - hold) / open_)


def tremble(t, a=1.0):
    return a * (0.5 * math.sin(t * 37) + 0.3 * math.sin(t * 23 + 1) + 0.2 * math.sin(t * 51 + 2))


class Shot:
    pass


# ====================================================================== Leo
class Leo(Shot):
    def build(self):
        S.scene_setup(*self.rs)
        sc = bpy.context.scene
        sc.cycles.adaptive_threshold = float(os.environ.get("BL_THR", "0.05"))
        if not os.environ.get("BL_SLOW"):
            sc.cycles.glossy_bounces = 2
            sc.cycles.diffuse_bounces = 2
            sc.cycles.transmission_bounces = 4
            sc.cycles.caustics_reflective = False
            sc.cycles.caustics_refractive = False
            sc.cycles.blur_glossy = 1.0
        # the scene sun is nearly a point (3 deg): in face close-ups it draws hard hair/collar shadow bands
        # across the face, so every shot after the full-body intro uses a soft 25 deg sun
        self.suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
        self.h, self.body, self.rig, self.eye = L.make_leo()
        self.look = L.EyeLook(self.eye)
        self.tears = L.Tears(self.body, self.eye)
        self.h.pose(self.rig, **rest_arms())
        self.no = text3d("NO BLINKING", (0, -0.05, 1.98), 0.13, "#e8231a", emit=0.6, name="no")
        self.hrs = text3d("24 HOURS", (0, -0.05, 2.2), 0.24, "#16325c", emit=0.0, name="hrs")
        self.bl = text3d("BLINK!", (0, -0.1, 1.95), 0.075, "#e8231a", emit=0.6, name="bl")
        self.fifteen = text3d("15 / MIN", (0, -0.1, 1.9), 0.06, "#16325c", emit=0.0, name="fift")

    def hide_props(self):
        for o in (self.no, self.hrs, self.bl, self.fifteen):
            o.hide_render = True

    def frame(self, t, cam):
        self.hide_props()
        for o in self.suns:
            o.data.angle = math.radians(3 if t < 3.1 else 25)
        self.tears.update(t, 0, 99)
        if t < 3.1:
            return self.intro(t, cam)
        if t < 5.15:
            return self.fifteen_(t, cam)
        if t < 12.7:
            return self.burn(t, cam)
        if t < 16.5:
            return self.red(t, cam)
        if t < 22.3:
            return self.dart(t, cam)
        if t < 33.2:
            return self.cloudy(t, cam)
        return self.relief(t, cam)

    def hp(self):
        return S.K.head_pt(self.rig)

    def eye_cam(self, t, cam, dist=0.34, dx=0.0, dz=0.0, lens=50, shake=0.0015, fstop=5.6):
        hp = self.hp()
        eye = hp + Vector((0.0, -0.09, 0.042 + dz))
        cam.set(eye + Vector((dx, -dist, 0.0)), eye, lens=lens, fstop=fstop, t=t, shake=shake)

    # 0 - 3.1  what if you stopped blinking for 24 hours?
    def intro(self, t, cam):
        h, r = self.h, self.rig
        self.look.set(0, 0)
        h.pose(r, **merge(rest_arms(), idle(t), {"head": (-3, 0, 0)}))
        w = ease(span(t, 0.75, 1.1))
        h.face_all(self.body, eyeWide_=0.15 + 0.55 * w, browInnerUp=0.3 * w, browOuterUp_=0.35 * w, mouthSmile_=0.25 * (1 - w),
                   eyeBlink_=S.blink(t, 1) if t < 0.75 else 0.0)
        pop(self.no, t, 0.8)
        pop(self.hrs, t, 1.62)
        cam.set(keys(t, [(0, (0.3, -3.4, 1.3)), (3.1, (0.28, -2.9, 1.35))]), (0.0, 0, 1.3), lens=35, fstop=11, t=t)

    # 3.1 - 5.15  you blink about 15 times a minute
    def fifteen_(self, t, cam):
        h, r = self.h, self.rig
        self.look.set(0, 0)
        h.pose(r, **merge(rest_arms(), idle(t, 0.6)))
        b = max(eblink(t, 3.32), eblink(t, 4.05), eblink(t, 4.62))
        h.face_all(self.body, eyeBlink_=b, mouthSmile_=0.3, cheekSquint_=0.15)
        hp = self.hp()
        self.fifteen.location = hp + Vector((0, -0.12, 0.29))
        pop(self.fifteen, t, 3.76)
        tgt = hp + Vector((0, -0.05, 0.12))
        cam.set(tgt + Vector((0.08, -0.95, 0.0)) + Vector((0, 0.12, 0)) * span(t, 3.1, 5.15), tgt, lens=50, fstop=8, t=t)

    # 10.6 - 12.7  your eyes start to burn (straining close-up)
    def burn(self, t, cam):
        h, r = self.h, self.rig
        self.look.set(0.15 * ease(span(t, 11.2, 12.6)), 0)
        h.pose(r, **merge(rest_arms(), idle(t, 0.4), {"head": (tremble(t, 0.4), 0, 0)}))
        s = ease(span(t, 10.7, 11.6))
        h.face_all(self.body, eyeWide_=0.75, browInnerUp=0.5 + 0.4 * s, browOuterUp_=0.5, noseSneer_=0.25 * s,
                   mouthStretch_=0.25 * s, mouthLowerDown_=0.1 * s, eyeSquint_=0.06 * s + 0.03 * tremble(t))
        self.eye_cam(t, cam, dist=0.36 - 0.05 * span(t, 10.6, 12.7))

    # 12.7 - 16.5  after one minute: red and watering
    def red(self, t, cam):
        h, r = self.h, self.rig
        red = lerp(0.2, 0.95, ease(span(t, 13.9, 14.6)))
        self.look.set(red, 0, wet=t > 14.6)
        h.pose(r, **merge(rest_arms(), idle(t, 0.4), {"head": (tremble(t, 0.5), 0, 0)}))
        w = ease(span(t, 14.6, 15.2))
        h.face_all(self.body, eyeWide_=0.6 - 0.25 * w, browInnerUp=0.9, browOuterUp_=0.3, eyeSquint_=0.25 * w,
                   noseSneer_=0.3 + 0.2 * w, mouthFrown_=0.4 * w, mouthStretch_=0.3)
        self.tears.update(t, 1.0, 14.7)
        self.eye_cam(t, cam, dist=0.3 - 0.03 * span(t, 12.7, 16.5), dz=-0.012)

    # 19.8 - 22.3  every movement feels like sandpaper
    def dart(self, t, cam):
        h, r = self.h, self.rig
        self.look.set(0.85, 0)
        h.pose(r, **merge(rest_arms(), idle(t, 0.4)))
        # eyes flick left / right; each flick makes him wince
        flicks = [(20.15, 1), (20.75, -1), (21.3, 1), (21.85, -1)]
        side, wince = 0.0, 0.0
        for tf, sd in flicks:
            u = ease(span(t, tf, tf + 0.12))
            if t >= tf:
                side = lerp(side, sd, u)
            wince = max(wince, math.exp(-max(0.0, t - tf) * 5) * (t >= tf))
        lo = max(side, 0) * 0.7
        ro = max(-side, 0) * 0.7
        h.face_all(self.body, eyeLookOutLeft=lo, eyeLookInRight=lo, eyeLookInLeft=ro, eyeLookOutRight=ro,
                   eyeSquint_=0.2 + 0.45 * wince, browDown_=0.5 * wince, noseSneer_=0.25 + 0.5 * wince,
                   mouthStretch_=0.35 * wince + 0.1, browInnerUp=0.5 * (1 - wince), eyeWide_=0.3 * (1 - wince))
        hp = self.hp()
        tgt = hp + Vector((0, -0.08, 0.06))
        cam.set(tgt + Vector((0.03, -0.5 + 0.04 * span(t, 19.8, 22.3), 0.0)), tgt, lens=50, fstop=5.6, t=t)

    # 27.1 - 33.2  after 24 hours: cloudy cornea, then the world fades (2D blur added at assembly)
    def cloudy(self, t, cam):
        h, r = self.h, self.rig
        cl = 0.75 * ease(span(t, 29.0, 30.1))
        self.look.set(0.95, cl)
        h.pose(r, **merge(rest_arms(), idle(t, 0.5), {"head": (2, 3 * ease(span(t, 28, 31)), 0)}))
        h.face_all(self.body, eyeWide_=0.35, browInnerUp=0.6, mouthFrown_=0.3, jawOpen=0.06, mouthLowerDown_=0.1,
                   eyeSquint_=0.1)
        hp = self.hp()
        tgt = hp + Vector((0, -0.08, 0.07))
        d = lerp(0.5, 0.62, ease(span(t, 27.1, 33.2)))
        cam.set(tgt + Vector((-0.03, -d, 0.0)), tgt, lens=50, fstop=5.6, t=t)

    # 33.2 - END  so... blink. right now. you're welcome
    def relief(self, t, cam):
        h, r = self.h, self.rig
        self.look.set(0, 0)
        h.pose(r, **merge(rest_arms(), idle(t, 0.6)))
        b = eblink(t, 33.5, close=0.14, hold=0.12, open_=0.22)
        sm = ease(span(t, 33.9, 34.4))
        wink = eblink(t, 35.62, close=0.12, hold=0.25, open_=0.18)
        h.face_all(self.body, eyeBlink_=b, eyeBlinkLeft=max(b, wink), mouthSmile_=0.15 + 0.6 * sm + 0.15 * wink,
                   cheekSquint_=0.3 * sm + 0.3 * wink, browInnerUp=0.2 * (1 - sm), eyeSquintLeft=0.2 * wink)
        hp = self.hp()
        self.bl.location = hp + Vector((0, -0.14, 0.3))
        pop(self.bl, t, 33.56)
        tgt = hp + Vector((0, -0.05, 0.13))
        cam.set(tgt + Vector((0.05, -1.0, 0.0)) + Vector((0, 0.1, 0)) * span(t, 33.2, END), tgt, lens=50, fstop=8, t=t)


# ====================================================================== eyeball
class Eye(Shot):
    def build(self):
        S.scene_setup(*self.rs)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.is_shadow_catcher:
                o.hide_render = True
        sc = bpy.context.scene
        sc.cycles.blur_glossy = 1.0
        sc.cycles.caustics_reflective = False
        sc.cycles.caustics_refractive = False
        sc.cycles.glossy_bounces = 2
        sc.cycles.diffuse_bounces = 2
        sc.cycles.transmission_bounces = 6
        sc.cycles.adaptive_threshold = 0.05
        from lib import area
        area((0.3, -2.2, 0.3), (0, 0, 1.0), 60, 1.5, (1, 0.95, 0.9))  # warm fill from below for the lower lid
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.visible_camera = False
                if o.data.type == "AREA":
                    o.data.shape = "DISK"  # round catchlights instead of square ones
        self.e = EB.Eyeball((0, 0, 1.25))

    def frame(self, t, cam):
        e = self.e
        base = dict(red=0, sdry=0, cdry=0, gap=0, cover=1, crack=0, cloud=0)
        e.set_bacteria(0, t)
        e.look(0, 0)
        if t < 10.6:
            # each blink spreads the tear film, then it breaks apart
            lid = eblink(t, 5.4, close=0.16, hold=0.06, open_=0.3)
            cover = 0.0 if t < 5.4 else (1.0 if t > 5.92 else (0.0 if t < 5.62 else ease((t - 5.62) / 0.3)))
            gap = ease(span(t, 9.4, 10.5))
            base.update(cover=cover, gap=gap, cdry=0.2 * gap, red=0.1 * gap)
            e.set(**base)
            e.set_lid(lid)
            yaw = 6 * math.sin(t * 0.5)
            cam.set(keys(t, [(5.15, (0.35, -2.75, 1.5)), (10.6, (0.15, -2.2, 1.38))]), (0, 0, 1.24), lens=50, fstop=11, t=t)
            return
        if t < 19.8:
            # after one hour: drying out
            d = ease(span(t, 17.4, 19.4))
            base.update(gap=1, sdry=0.3 + 0.7 * d, cdry=0.3 + 0.35 * d, red=0.35 + 0.25 * d)
            e.set(**base)
            e.set_lid(0)
            e.look(0, 8 * math.sin((t - 16.5) * 0.9))
            cam.set(keys(t, [(16.5, (-0.4, -2.5, 1.5)), (19.8, (-0.15, -2.15, 1.35))]), (0, 0, 1.24), lens=50, fstop=11, t=t)
            return
        # after 10 hours: cracks and bacteria (macro)
        c = ease(span(t, 23.5, 25.2))
        base.update(gap=1, sdry=1, cdry=0.55, red=0.85, crack=c)
        e.set(**base)
        e.set_lid(0)
        e.set_bacteria(ease(span(t, 25.55, 27.0)), t)
        p = keys(t, [(22.3, (0.3, -2.3, 1.5)), (24.8, (0.15, -1.75, 1.36)), (27.1, (0.1, -1.55, 1.32))])
        cam.set(p, (0, -0.45, 1.25), lens=50, fstop=11, t=t)


LEO, EYE = Leo(), Eye()
SHOTS = [(0.0, 5.15, LEO), (5.15, 10.6, EYE), (10.6, 16.5, LEO), (16.5, 19.8, EYE), (19.8, 22.3, LEO),
         (22.3, 27.1, EYE), (27.1, END + 0.1, LEO)]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 1.0
    samples = int(rest[1]) if len(rest) > 1 else 32
    os.makedirs(out, exist_ok=True)
    cur = None
    cam = None
    for f in frames:
        path = os.path.join(out, "f%05d.png" % f)
        if os.path.exists(path):
            continue
        t = f / FPS
        shot = next((s for a, b, s in SHOTS if a <= t < b), None)
        if shot is None:
            continue
        if shot is not cur:
            reset()
            shot.rs = (scale, samples)
            cam = Cam()
            shot.build()
        cur = shot
        import time
        t0 = time.time()
        shot.frame(t, cam)
        t1 = time.time()
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("TIMING frame %d setup %.1fs render %.1fs" % (f, t1 - t0, time.time() - t1), flush=True)


if __name__ == "__main__":
    main()
