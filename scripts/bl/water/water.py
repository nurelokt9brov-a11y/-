"""'What if you stopped drinking water for 7 days?' - Leo on the blue background + bottle, blood vessel, organs.
usage: python3 water.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 water.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sleep"))
sys.path.insert(0, os.path.join(HERE, "..", "blink"))
sys.path.insert(0, HERE)
_argv = sys.argv
sys.argv = ["x"]
import sleep as S
sys.argv = _argv
import leo as L
import props as P
import bpy
from mathutils import Vector
from lib import lerp, clamp, ease, eout, span, keys, Cam, reset, area

FPS = 24
END = 37.3
R = math.radians
text3d, pop, merge, rest_arms, idle = S.text3d, S.pop, S.merge, S.rest_arms, S.idle


def eblink(t, t0, close=0.09, hold=0.03, open_=0.12):
    if t < t0 or t > t0 + close + hold + open_:
        return 0.0
    if t < t0 + close:
        return ease((t - t0) / close)
    if t < t0 + close + hold:
        return 1.0
    return 1.0 - ease((t - t0 - close - hold) / open_)


def throb(t, times, d=0.28):
    """0..1 spikes at the given times"""
    v = 0.0
    for a in times:
        if a <= t < a + d:
            u = (t - a) / d
            v = max(v, math.sin(math.pi * min(1, u * 2.5)) if u < 0.2 else math.exp(-(u - 0.2) * 5))
    return v


def blinks(t, ts):
    return max([eblink(t, a) for a in ts] + [0.0])


def soft_lights():
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
            if o.data.type == "AREA":
                o.data.shape = "DISK"
            if o.data.type == "SUN":
                o.data.angle = R(25)  # no hard hair/collar shadow bands on the face


def fast(sc, trans=4):
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.glossy_bounces = 2
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transmission_bounces = trans
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0


def pallor(body):
    """skin -> pale, grey, slightly bluish (dehydration). returns setter(0..1)"""
    vals = []
    for sl in body.material_slots:
        m = sl.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        for n in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
            inp = n.inputs["Base Color"]
            if not inp.is_linked:
                continue
            src = inp.links[0].from_socket
            v = nt.nodes.new("ShaderNodeValue")
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            nt.links.new(src, hsv.inputs["Color"])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY_ADD"
            mul.inputs[1].default_value = -0.45
            mul.inputs[2].default_value = 1.0
            nt.links.new(v.outputs[0], mul.inputs[0])
            nt.links.new(mul.outputs[0], hsv.inputs["Saturation"])
            mv = nt.nodes.new("ShaderNodeMix")
            mv.data_type = "RGBA"
            mv.blend_type = "MULTIPLY"
            mv.inputs[7].default_value = (0.9, 0.9, 0.97, 1)
            nt.links.new(v.outputs[0], mv.inputs["Factor"])
            nt.links.new(hsv.outputs[0], mv.inputs[6])
            nt.links.new(mv.outputs[2], inp)
            vals.append(v)

    def setter(a):
        for v in vals:
            v.outputs[0].default_value = a
    return setter


class Shot:
    pass


# ====================================================================== Leo
class Leo(Shot):
    def build(self):
        S.scene_setup(*self.rs)
        sc = bpy.context.scene
        fast(sc)
        soft_lights()
        self.h, self.body, self.rig, self.eye = L.make_leo()
        self.look = L.EyeLook(self.eye)
        self.pale = pallor(self.body)
        self.h.pose(self.rig, **rest_arms())
        self.days = text3d("7 DAYS", (0, -0.1, 2.0), 0.075, "#16325c", emit=0.0, name="days")
        self.no = text3d("NO WATER", (0, -0.1, 1.9), 0.06, "#e8231a", emit=0.6, name="no")
        self.pct = text3d("60% WATER", (0, -0.05, 2.3), 0.3, "#16325c", emit=0.0, extrude=0.03, name="pct")
        self.lose = text3d("-2 L A DAY", (0, -0.05, 2.1), 0.24, "#e8231a", emit=0.6, extrude=0.03, name="lose")
        self.lbl = text3d("2 L", (0, 0, 0), 0.13, "#1f5fd0", emit=0.0, extrude=0.006, name="lbl")
        self.q = text3d("???", (0, -0.1, 1.9), 0.07, "#16325c", emit=0.0, name="q")
        self.drink = text3d("DRINK!", (0, -0.1, 1.95), 0.075, "#e8231a", emit=0.6, name="drink")
        self.bottle = P.Bottle((0.62, 0.15, 0.0), 1.1)
        self.glass = P.Glass((0, 0, 0))

    def hide_props(self):
        for o in (self.days, self.no, self.pct, self.lose, self.q, self.drink, self.lbl):
            o.hide_render = True
        self.bottle.set(0.0, 0.0)
        self.glass.set(0.0)

    def frame(self, t, cam):
        self.hide_props()
        self.pale(0.0)
        self.look.set(0, 0)
        if t < 3.2:
            return self.hook(t, cam)
        if t < 9.1:
            return self.bodyshot(t, cam)
        if t < 12.7:
            return self.day1(t, cam)
        if t < 14.85:
            return self.day2(t, cam)
        if t < 26.0:
            return self.confused(t, cam)
        if t < 33.05:
            return self.day7(t, cam)
        return self.relief(t, cam)

    def hp(self):
        return S.K.head_pt(self.rig)

    def face_cam(self, t, cam, dist=0.55, dx=0.0, dz=0.06, fstop=5.6, shake=0.0015):
        hp = self.hp()
        tgt = hp + Vector((0, -0.08, dz))
        cam.set(tgt + Vector((dx, -dist, 0.0)), tgt, lens=50, fstop=fstop, t=t, shake=shake)

    # 0 - 3.2  what if you stopped drinking water for 7 days?  (text already on screen at frame 0)
    def hook(self, t, cam):
        h, r = self.h, self.rig
        self.pale(0.15)
        h.pose(r, **merge(rest_arms(), idle(t, 0.6), {"head": (-2, 0, 0)}))
        sw = throb(t, [1.25], 0.45)  # dry swallow
        w = ease(span(t, 1.7, 2.2))
        h.face_all(self.body, eyeWide_=0.25 + 0.35 * w, browInnerUp=0.45 + 0.3 * w, mouthPress_=0.35 * sw + 0.15,
                   mouthRollLower=0.3 * sw, jawOpen=0.03 + 0.05 * w, mouthFrown_=0.2, eyeBlink_=blinks(t, [0.55]))
        hp = self.hp()
        self.days.location = hp + Vector((0, -0.12, 0.33))
        self.no.location = hp + Vector((0, -0.12, 0.255))
        pop(self.days, t, -0.5)
        pop(self.no, t, -0.5)
        # little punch on "7 days"
        k = 1 + 0.12 * throb(t, [1.86], 0.35)
        self.days.scale = (k,) * 3
        tgt = hp + Vector((0, -0.05, 0.1))
        cam.set(tgt + Vector((0.06, -1.0 + 0.16 * ease(span(t, 0, 3.2)), 0.0)), tgt, lens=50, fstop=8, t=t)

    # 3.2 - 9.1  60% water, you lose 2 litres a day (bottle drains)
    def bodyshot(self, t, cam):
        h, r = self.h, self.rig
        self.pale(0.1)
        h.pose(r, **merge(rest_arms(), idle(t), {"head": (-2, 0, 0)}))
        dr = ease(span(t, 5.7, 8.4))
        h.face_all(self.body, eyeWide_=0.2 + 0.4 * dr, browInnerUp=0.3 + 0.5 * dr, mouthFrown_=0.3 * dr,
                   mouthSmile_=0.25 * (1 - dr), eyeBlink_=blinks(t, [4.6, 7.5]))
        self.rig.location = (-0.22, 0, 0)
        self.bottle.set(lerp(0.9, 0.12, dr), 1.0)
        pop(self.pct, t, 4.1)
        pop(self.lose, t, 5.9)
        self.pct.location = (0.18, -0.05, 2.42)
        self.lose.location = (0.18, -0.05, 2.12)
        self.lbl.hide_render = False
        self.lbl.location = (0.62, 0.15 - 0.2 * self.bottle.s - 0.012, 0.39 * self.bottle.s)
        self.lbl.scale = (1, 1, 1)
        cam.set(keys(t, [(3.2, (0.3, -3.55, 1.3)), (9.1, (0.27, -3.15, 1.32))]), (0.18, 0, 1.3), lens=35, fstop=11, t=t)

    # 9.1 - 12.7  day 1: thirsty, head starts pounding
    def day1(self, t, cam):
        h, r = self.h, self.rig
        self.rig.location = (0, 0, 0)
        self.pale(0.25)
        th = throb(t, [11.5, 11.95, 12.4], 0.35)
        h.pose(r, **merge(rest_arms(), idle(t, 0.5), {"head": (-1 + 2.5 * th, 0, 0)}))
        sw = throb(t, [9.9], 0.5)
        pd = ease(span(t, 11.2, 11.6))
        h.face_all(self.body, mouthPress_=0.3 * sw + 0.1, mouthRollLower=0.35 * sw, browInnerUp=0.5 * (1 - pd),
                   browDown_=0.25 * pd + 0.45 * th, eyeSquint_=0.15 * pd + 0.45 * th, noseSneer_=0.15 * pd + 0.3 * th,
                   mouthStretch_=0.2 * pd + 0.2 * th, eyeBlink_=blinks(t, [9.4]) + 0.25 * th, jawOpen=0.02)
        d = 0.6 - 0.06 * span(t, 9.1, 12.7) - 0.03 * th
        self.face_cam(t, cam, dist=d, dz=0.07)

    # 12.7 - 14.85  day 2: mouth goes dry (lips pressed / rolled, dry swallow)
    def day2(self, t, cam):
        h, r = self.h, self.rig
        self.rig.location = (0, 0, 0)
        self.pale(0.4)
        h.pose(r, **merge(rest_arms(), idle(t, 0.4)))
        sw = throb(t, [13.25, 14.2], 0.5)
        h.face_all(self.body, mouthRollUpper=0.25 + 0.3 * sw, mouthRollLower=0.35 + 0.35 * sw, mouthPress_=0.2 + 0.3 * sw,
                   browInnerUp=0.55, eyeSquint_=0.15, jawOpen=0.04 * (1 - sw), eyeBlink_=blinks(t, [13.9]))
        hp = self.hp()
        tgt = hp + Vector((0, -0.1, -0.02))
        cam.set(tgt + Vector((-0.04, -0.42 + 0.05 * span(t, 12.7, 14.85), 0.0)), tgt, lens=50, fstop=5.6, t=t, shake=0.001)

    # 23.7 - 26.0  ...and your brain gets confused
    def confused(self, t, cam):
        h, r = self.h, self.rig
        self.rig.location = (0, 0, 0)
        self.pale(0.6)
        self.look.set(0.35, 0)
        u = t - 23.7
        sway = math.sin(u * 2.3)
        h.pose(r, **merge(rest_arms(), idle(t, 0.7), {"head": (3, 5 * sway, 4 * math.sin(u * 1.7)), "neck01": (0, 3 * sway, 0)}))
        h.face_all(self.body, eyeLookOutLeft=0.25 + 0.1 * sway, eyeLookOutRight=0.25 - 0.1 * sway, eyeLookUp_=0.1,
                   browInnerUp=0.7, browOuterUp_=0.2, jawOpen=0.08, mouthLowerDown_=0.12, mouthFrown_=0.25,
                   eyeBlink_=blinks(t, [24.9]) + 0.15)
        hp = self.hp()
        self.q.location = hp + Vector((0.0, -0.12, 0.27))
        pop(self.q, t, 24.25)
        self.q.rotation_euler = (R(90), R(8 * math.sin(u * 3)), 0)
        tgt = hp + Vector((0, -0.05, 0.1))
        cam.set(tgt + Vector((0.05 * math.sin(u * 0.9), -0.85 + 0.06 * span(t, 23.7, 26.0), 0.0)), tgt, lens=50, fstop=8, t=t,
                shake=0.004)

    # 29.75 - 33.05  day 7: most people never make it this far
    def day7(self, t, cam):
        h, r = self.h, self.rig
        self.rig.location = (0, 0, 0)
        self.pale(1.0)
        self.look.set(0.6, 0.0)
        u = ease(span(t, 29.75, 32.9))
        h.pose(r, **merge(rest_arms(), idle(t, 0.6), {"head": (6 + 10 * u, 2 * math.sin(t * 0.8), 0), "neck01": (4 * u, 0, 0),
                                                       "spine05": (3 * u, 0, 0)}))
        lid = lerp(0.45, 0.75, u) + 0.25 * ease(span(t, 32.4, 32.9))
        h.face_all(self.body, eyeBlink_=min(1.0, lid), browInnerUp=0.45, mouthFrown_=0.35, jawOpen=0.06,
                   mouthLowerDown_=0.1, cheekPuff=0.0)
        hp = self.hp()
        tgt = hp + Vector((0, -0.05, 0.05))
        cam.set(tgt + Vector((-0.06, -0.62 - 0.25 * u, 0.02)), tgt, lens=50, fstop=6.3, t=t)

    # 33.05 - END  go drink a glass of water. right now. your kidneys will thank you
    def relief(self, t, cam):
        h, r = self.h, self.rig
        self.rig.location = (0, 0, 0)
        h.pose(r, **merge(rest_arms(), idle(t, 0.6)))
        sm = ease(span(t, 33.3, 33.8))
        wink = eblink(t, 36.35, close=0.12, hold=0.25, open_=0.18)
        h.face_all(self.body, eyeBlink_=blinks(t, [33.5]), eyeBlinkLeft=max(blinks(t, [33.5]), wink),
                   mouthSmile_=0.15 + 0.6 * sm + 0.15 * wink, cheekSquint_=0.3 * sm + 0.3 * wink, eyeSquintLeft=0.2 * wink)
        hp = self.hp()
        k = pop(self.drink, t, 34.68, s=1.0)
        self.drink.location = hp + Vector((0, -0.14, 0.3))
        g = S.pop(self.glass.root, t, 33.8)
        self.glass.set(g)
        self.glass.root.location = hp + Vector((0.115, -0.3, -0.13 + 0.006 * math.sin(t * 2.2)))
        self.glass.root.rotation_euler = (0, 0, R(10 * math.sin(t * 0.8)))
        tgt = hp + Vector((0.04, -0.05, 0.1))
        cam.set(tgt + Vector((0.06, -1.0, 0.0)) + Vector((0, 0.1, 0)) * span(t, 33.05, END), tgt, lens=50, fstop=8, t=t)


# ====================================================================== blood vessel (day 2 / day 3)
class Vessel(Shot):
    def build(self):
        S.scene_setup(*self.rs)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.is_shadow_catcher:
                o.hide_render = True
        sc = bpy.context.scene
        fast(sc, 4)
        area((0.3, -2.4, 0.2), (0, 0, 1.2), 40, 1.5, (1, 0.95, 0.92))
        soft_lights()
        self.v = P.BloodVessel((0, 0, 1.2))
        self.bpm = text3d("130 BPM", (0, -0.6, 1.72), 0.12, "#e8231a", emit=0.6, extrude=0.02, name="bpm")
        self.toxt = text3d("TOXINS", (0, -0.6, 1.76), 0.12, "#3f9a12", emit=0.5, extrude=0.02, name="tox")
        # integrate flow + heart phase over the whole video once
        self.tab = []
        dist, ph, dt = 0.0, 0.0, 1 / 480
        tt = 14.0
        while tt <= 24.5:
            bpm = 72 if tt < 16.2 else lerp(72, 140, ease(span(tt, 16.2, 16.9)))
            ph += bpm / 60 * dt
            beat = math.exp(-((ph % 1.0) * 7))
            thick = ease(span(tt, 15.3, 16.2))
            if tt > 21.5:
                thick = 1.0
            base = lerp(0.55, 0.32, thick)
            dist += base * (1 + 0.9 * beat) * dt
            self.tab.append((tt, dist, beat, thick))
            tt += dt

    def state(self, t):
        i = min(len(self.tab) - 1, max(0, int((t - 14.0) * 480)))
        return self.tab[i]

    def frame(self, t, cam):
        _, dist, beat, thick = self.state(t)
        self.bpm.hide_render = True
        self.toxt.hide_render = True
        if t < 19.0:
            n = int(lerp(70, 165, thick))
            self.v.set(dist, n, beat, 0.0, t)
            pop(self.bpm, t, 16.55)
            self.bpm.location = (0.22, -0.75, 1.6)
            self.bpm.scale = tuple(x * (1 + 0.08 * beat) for x in self.bpm.scale)
            p = keys(t, [(14.85, (0.55, -2.6, 0.95)), (19.0, (0.35, -2.25, 1.05))])
            cam.set(p, (0, 0, 1.22), lens=50, fstop=8, t=t, shake=0.003)
            return
        tox = ease(span(t, 22.1, 23.2))
        self.v.set(dist, 165, beat, tox, t)
        pop(self.toxt, t, 22.15)
        self.toxt.location = (-0.18, -0.75, 1.64)
        p = keys(t, [(22.0, (-0.45, -2.45, 1.4)), (23.75, (-0.3, -2.15, 1.3))])
        cam.set(p, (0, 0, 1.2), lens=50, fstop=8, t=t, shake=0.003)


# ====================================================================== organs (day 3 kidneys / day 5)
class Organs(Shot):
    def build(self):
        S.scene_setup(*self.rs)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.is_shadow_catcher:
                o.hide_render = True
        sc = bpy.context.scene
        fast(sc, 2)
        area((0.2, -2.6, 0.6), (0, 0, 1.2), 50, 2.0, (1, 0.95, 0.92))
        soft_lights()
        self.o = P.Organs(z0=0.0)

    def frame(self, t, cam):
        o = self.o
        bpm = 78 if t < 25 else 110
        beat = math.exp(-(((t * bpm / 60) % 1.0) * 6))
        br = math.sin(t * 2 * math.pi / 3.2)
        kd = ease(span(t, 20.55, 21.7))
        kflash = throb(t, [20.4], 0.5) if t < 22 else 0.0
        if t < 25.0:
            # day 3: kidneys shutting down (close-up)
            o.set("kidneys", dead=kd, flash=kflash)
            for k in ("heart", "lungs", "liver", "stomach"):
                o.show(k, False)
            p = keys(t, [(19.0, (0.1, -1.8, 0.84)), (22.0, (0.04, -1.6, 0.82))])
            cam.set(p, (0, 0, 0.8), lens=50, fstop=8, t=t, shake=0.002)
            return
        # day 5: organs fail one by one
        fails = [("stomach", 27.5), ("liver", 28.02), ("lungs", 28.42), ("heart", 29.05)]
        o.set("kidneys", dead=1.0)
        for k in ("heart", "lungs", "liver", "stomach"):
            o.show(k, True)
        for key, tf in fails:
            d = ease(span(t, tf + 0.08, tf + 0.45))
            fl = throb(t, [tf], 0.45)
            kw = {}
            if key == "heart":
                kw["beat"] = beat * (1 - d)
            if key == "lungs":
                kw["breath"] = br * (1 - d)
            o.set(key, dead=d, flash=fl, **kw)
        p = keys(t, [(25.9, (0.0, -3.15, 1.34)), (29.75, (0.0, -2.95, 1.32))])
        cam.set(p, (0, 0, 1.3), lens=50, fstop=11, t=t, shake=0.002)


LEO, VES, ORG = Leo(), Vessel(), Organs()
SHOTS = [(0.0, 14.85, LEO), (14.85, 19.1, VES), (19.1, 22.0, ORG), (22.0, 23.7, VES), (23.7, 25.9, LEO),
         (25.9, 29.75, ORG), (29.75, END + 0.1, LEO)]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 1.0
    samples = int(rest[1]) if len(rest) > 1 else 16
    os.makedirs(out, exist_ok=True)
    cur = None
    cam = None
    import time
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
        t0 = time.time()
        shot.frame(t, cam)
        t1 = time.time()
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("TIMING frame %d setup %.1fs render %.1fs" % (f, t1 - t0, time.time() - t1), flush=True)


if __name__ == "__main__":
    main()
