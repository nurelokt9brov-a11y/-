"""Shot list + per-frame posing for 'What if every lie made you shorter?'

usage: python3 shots.py <outdir> <from_frame> <to_frame> [scale] [samples]
Frames are at 30 fps (t = frame / 30); the final video is 60 fps with each frame shown twice.
Renders only frames in [from, to); one scene build per shot touched.
"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lib import *
import sets as S

FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WORDS = json.load(open(os.path.join(ROOT, "out", "lie", "words.json")))

MAX = dict(shirt="#f2efe6", vest="#1b2747", tie="#e07020", hair="#2e160a", hairstyle="short")
BOSS = dict(shirt="#f0ece2", vest="#5a5f68", tie="#c0392b", hair="#6b5a4a", hairstyle="side", body_r=0.235, body_h=0.56)
POMP = dict(shirt="#8fc1e3", vest=None, tie="#2d4f8a", hair="#e8892e", hairstyle="pomp", body_r=0.17)
LADY = dict(shirt="#e7a1b0", vest=None, tie=None, hair="#4a2a18", hairstyle="long", dress="#d9677f", body_r=0.15)
MOM = dict(shirt="#9fc79a", tie=None, hair="#6a3a1e", hairstyle="long", dress="#7fae7a", body_r=0.16)


def face_to(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return math.atan2(dx, -dy)


def pop_scale(t, t0, s0, s1):
    """shrink with a squash-stretch overshoot around t0"""
    if t < t0:
        return s0, 1.0
    u = (t - t0) / 0.35
    if u >= 1:
        return s1, 1.0
    s = s0 + (s1 - s0) * back(u, 2.4)
    sq = 1 + 0.25 * math.sin(u * math.pi * 2) * (1 - u)
    return s, sq


def spoken(t, a, b):
    return talk_mouth(t, WORDS, [(a, b)], base="__")


# ------------------------------------------------------------------ shots
class Shot:
    t0 = t1 = 0
    def build(self): ...
    def frame(self, t): ...


def blink(t, period=3.1, off=0.0):
    return ((t + off) % period) < 0.12


class Hook(Shot):
    """0 - 4.3: Max next to a height chart; on 'shorter' he pops down"""
    t0, t1 = 0.0, 4.3

    def build(self):
        S.office()
        self.max = Char("max", **MAX)
        S.plane_img("chart", 0.3, 2.0, S.height_chart(os.path.join(TMP, "chart.png")), (0.42, 0.1, 1.0))
        self.puff = Puff()
        self.cam = Cam()

    def frame(self, t):
        sc, sq = pop_scale(t, 2.95, 1.0, 0.85)
        m = self.max
        breathe = math.sin(t * 2.2) * 0.004
        shocked = t > 3.0
        m.pose(t, loc=(0, 0, 0), rot=0.12, scale=sc, squash=sq + breathe,
               head=(0.0, (-0.25 if shocked else 0.05) * ease(span(t, 3.1, 3.5)), 0.05 * math.sin(t)),
               handR=(0.24, -0.12, 0.72) if not shocked else (0.22, -0.2, 1.0 + 0.02 * math.sin(t * 8)))
        if shocked:
            m.set_face(eyes="wide", brows="raised", mouth="o", look=0.6)
        else:
            m.set_face(eyes="closed" if blink(t, 2.6, 1.2) else "half", brows="sly", mouth="smirk")
        self.puff.at(t, 2.95, (0, -0.05, 1.5), 0.28)
        z = keys(t, [(0, 1.05), (4.3, 1.0)])
        self.cam.set(keys(t, [(0, (0.25, -3.1, 1.15)), (4.3, (0.18, -2.6, 1.1))]), (0.08, 0, z), lens=38, t=t)


class Bedroom(Shot):
    """4.3 - 10.45: Max wakes on the bed edge; mom at the door asks about teeth; 'Yes' -> pop"""
    t0, t1 = 4.3, 10.45

    def build(self):
        S.bedroom()
        self.max = Char("max", **MAX)
        self.mom = Char("mom", **MOM)
        self.puff = Puff()
        self.cam = Cam()

    def frame(self, t):
        m, mo = self.max, self.mom
        sc, sq = pop_scale(t, 8.68, 1.0, 0.93)
        seat = 0.46
        mloc = Vector((-0.15, 0.08, seat - 0.72 * sc))
        footz = (0.04 - mloc.z / sc) if sc else 0.04
        stretch = ease(span(t, 4.45, 4.9)) * (1 - ease(span(t, 5.4, 5.9)))
        up = (0.0, -0.05, 1.95)
        rest_hand = lambda s: (s * 0.24, -0.25, 0.8)
        hl = Vector(rest_hand(-1)).lerp(Vector((-0.28, up[1], up[2])), stretch)
        hr = Vector(rest_hand(1)).lerp(Vector((0.28, up[1], up[2])), stretch)
        look_mom = ease(span(t, 5.6, 6.0))
        m.pose(t, loc=mloc, rot=0.25 * look_mom, scale=sc, squash=sq,
               head=(-0.1 * stretch, 0.35 * look_mom, 0.05 * math.sin(t * 1.3)),
               handL=hl, handR=hr,
               footL=(-0.1, -0.42, footz), footR=(0.1, -0.42, footz))
        if t < 5.0:
            face = dict(eyes="closed", brows="flat", mouth="o" if stretch > 0.3 else "flat")
        elif t < 7.9:
            face = dict(eyes="closed" if blink(t, 2.8) else "half", brows="flat", mouth="flat")
        elif t < 8.68:
            face = dict(eyes="half", brows="sly", mouth="smirk")
        else:
            face = dict(eyes="wide", brows="raised", mouth="o")
        mo_ = spoken(t, 7.9, 8.4)
        if mo_ != "__":
            face["mouth"] = mo_
        m.set_face(**face, look=0.5 * look_mom)
        # mom in the doorway, hands on hips, leaning in while asking
        mpos = (0.8, 0.7, 0)
        ask = spoken(t, 6.5, 7.5)
        lean = 0.08 * ease(span(t, 6.4, 6.7)) * (1 - ease(span(t, 7.6, 8.0)))
        mo.pose(t, loc=mpos, rot=face_to(mpos, (-0.15, 0.08)) + 0.25, lean=lean,
                head=(0.0, 0, 0.06 * math.sin(t * 2)),
                handL=(-0.24, -0.02, 0.86), handR=(0.24, -0.02, 0.86))
        suspicious = t > 8.0
        mo.set_face(eyes="squint" if suspicious else ("closed" if blink(t, 3.3, 0.7) else "open"),
                    brows="angry" if suspicious else "raised",
                    mouth=ask if ask != "__" else ("frown" if suspicious else "flat"))
        self.puff.at(t, 8.68, m.world((0, -0.05, 1.5)), 0.26)
        self.cam.set(keys(t, [(4.3, (0.35, -3.0, 1.15)), (8.4, (0.2, -2.6, 1.05)), (10.45, (0.1, -2.3, 1.0))]),
                     keys(t, [(4.3, (0.4, 0.3, 0.95)), (8.4, (0.2, 0.3, 0.95)), (10.45, (-0.05, 0.2, 0.95))]),
                     lens=35, t=t)


class Office(Shot):
    """10.45 - 17.2 boss drawing; 22.2 - 47.2 truth montage, alone, final question, final pop"""

    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1

    def build(self):
        self.top = S.office()
        self.max = Char("max", **MAX)
        self.boss = Char("boss", **BOSS, face=face_img(extra="mustache"))
        self.pomp = Char("pomp", **POMP)
        self.lady = Char("lady", **LADY)
        self.paper = S.plane_img("paper", 0.3, 0.4, S.paper_img(os.path.join(TMP, "paper.png")), (0, 0, 0), rot=(math.pi / 2, 0, 0))
        self.paper.rotation_mode = "XYZ"
        b = cyl("food", 0.1, 0.07, (0, 0, 0), 24)
        assign(b, mat("bowl2", C("#f2f2f2"), 0.3))
        g = sphere("slop", 0.09, (0, 0, 0.03), scale=(1, 1, 0.45))
        assign(g, mat("slop", C("#7fae3a"), 0.4), sub=1)
        parent(g, b)
        self.bowl = b
        self.plate = cyl("plate", 0.12, 0.02, (0, 0.2, self.top + 0.01), 32)
        assign(self.plate, mat("plate", C("#ffffff"), 0.3))
        sw = box("sandwich", (0.16, 0.1, 0.06), (0, 0.2, self.top + 0.05), bevel=0.02)
        assign(sw, mat("bread", C("#e3b46a"), 0.7), sub=1)
        self.sandwich = sw
        self.puff = Puff()
        self.cam = Cam()

    def bf(self, t, mouth_window, base="flat", eyes=None, brows="flat"):
        mo = spoken(t, *mouth_window) if mouth_window else "__"
        return dict(eyes=eyes or ("closed" if blink(t, 3.4, 0.4) else "half"), brows=brows,
                    mouth=mo if mo != "__" else base, extra="mustache")

    def frame(self, t):
        m, bo, po, la = self.max, self.boss, self.pomp, self.lady
        top = self.top
        for c in (bo, po, la):
            c.hide(True)
        self.paper.hide_render = True
        self.bowl.hide_render = True
        for ch in self.bowl.children:
            ch.hide_render = True
        self.plate.hide_render = self.sandwich.hide_render = t < 17.2 or t > 19.8
        self.puff.at(t, -9, (0, 0, 0))
        if t < 17.2:
            # ---------------- boss shows a terrible drawing
            bo.hide(False)
            self.paper.hide_render = False
            sc, sq = pop_scale(t, 16.58, 0.93, 0.86)
            mpos, bpos = (-0.45, -0.45, 0), (0.42, -0.4, 0)
            nervous = t > 14.0
            m.pose(t, loc=mpos, rot=face_to(mpos, bpos) * 0.3, scale=sc, squash=sq,
                   head=(0.0, 0.1, 0.04 * math.sin(t * 3) if nervous else 0),
                   handL=(-0.22, -0.18, 0.72) if not nervous else (-0.12, -0.25, 1.0), handR=(0.24, -0.12, 0.72) if not nervous else (0.12, -0.26, 1.0))
            fm = spoken(t, 14.7, 16.2)
            if t < 13.6:
                face = dict(eyes="closed" if blink(t, 3) else "half", brows="flat", mouth="flat")
            elif t < 14.75:
                face = dict(eyes="wide", brows="raised", mouth="wavy", extra="sweat")
            elif t < 16.58:
                face = dict(eyes="wide", brows="raised", mouth="grin" if fm == "__" else fm, extra="sweat")
            else:
                face = dict(eyes="wide", brows="raised", mouth="o")
            m.set_face(**face, look=0.4)
            raise_ = ease(span(t, 11.5, 12.1))
            bo.pose(t, loc=bpos, rot=face_to(bpos, mpos) * 0.5, head=(0.05, -0.1, 0.05 * math.sin(t * 2)),
                    handL=(-0.16, -0.3 - 0.05 * raise_, 0.9 + 0.22 * raise_), handR=(0.16, -0.3 - 0.05 * raise_, 0.9 + 0.22 * raise_))
            proud = t > 12.0
            bo.set_face(**self.bf(t, (13.6, 14.4), base="smile" if proud else "flat", eyes="happy" if proud and t < 13.6 else None, brows="raised" if proud else "flat"))
            pc = bo.world((0, -0.33 - 0.05 * raise_, 0.92 + 0.22 * raise_ + 0.04))
            self.paper.location = pc
            self.paper.rotation_euler = (math.pi / 2 + 0.05, 0, bo.root.rotation_euler.z)
            self.puff.at(t, 16.58, m.world((0, -0.05, 1.5)), 0.26)
            self.cam.set(keys(t, [(10.45, (0.0, -3.4, 1.25)), (13.5, (-0.05, -3.0, 1.2)), (14.7, (0.15, -2.2, 1.2)), (17.2, (0.1, -1.9, 1.15))]),
                         keys(t, [(10.45, (0, 0, 1.15)), (13.5, (0, 0, 1.15)), (14.7, (-0.3, -0.4, 1.25)), (17.2, (-0.35, -0.4, 1.2))]), lens=38, t=t)
            return
        if t < 19.8:
            # ---------------- lunch: too small to reach the table
            sc = 0.42
            jump = max(0.0, math.sin((t - 17.6) * math.pi * 1.6)) * 0.12 if t > 17.6 else 0
            mpos = (0.0, -0.18, jump)
            m.pose(t, loc=mpos, rot=math.pi * 0.85, scale=sc, squash=1 + (0.06 if jump > 0.02 else -0.04),
                   head=(-0.35, 0, 0), handL=(-0.12, 0.2, 1.75), handR=(0.12, 0.2, 1.75 + 0.05 * math.sin(t * 9)),
                   footL=(-0.08, 0.05, 0.12 if jump > 0.02 else 0.04), footR=(0.08, 0.05, 0.12 if jump > 0.02 else 0.04))
            m.set_face(eyes="angry", brows="angry", mouth="grin" if jump > 0.05 else "frown")
            self.cam.set(keys(t, [(17.2, (1.5, -1.0, 0.55)), (19.8, (1.3, -0.8, 0.5))]), (0.0, 0.0, 0.55), lens=32, t=t)
            return
        # ---------------- desk-top Max (tiny)
        dz = top
        if t < 25.2:
            # determined: 'So he stops lying. Completely.'
            mpos = (0.0, 0.2, dz)
            fist = ease(span(t, 23.9, 24.2))
            m.pose(t, loc=mpos, scale=0.22, head=(0.0, 0, 0),
                   handR=Vector((0.24, -0.12, 0.72)).lerp(Vector((0.3, -0.1, 1.6)), fist),
                   handL=(-0.25, -0.1, 0.75), squash=1 + 0.05 * fist * math.sin(t * 20))
            m.set_face(eyes="angry", brows="angry", mouth="flat" if t < 23.9 else "grin")
            self.cam.set(keys(t, [(22.2, (0.1, -1.4, 1.05)), (25.2, (0.05, -1.05, 1.0))]), (0, 0.2, dz + 0.2), lens=40, t=t)
            return
        if t < 26.9:
            po.hide(False)
            ppos = (0.5, 0.95, 0)
            mpos = (0.0, 0.2, dz)
            m.pose(t, loc=mpos, rot=face_to(mpos, ppos), scale=0.22, head=(0.15, 0, 0), handR=(0.3, -0.25, 1.15), handL=(-0.24, -0.1, 0.75))
            m.set_face(eyes="angry", brows="flat", mouth=(lambda x: "flat" if x == "__" else x)(spoken(t, 25.2, 26.5)))
            hurt = t > 26.1
            po.pose(t, loc=ppos, rot=face_to(ppos, mpos), head=(0.2, 0, -0.1 if hurt else 0),
                    handL=(-0.12, -0.2, 1.55) if hurt else None, handR=(0.12, -0.2, 1.55) if hurt else None)
            po.set_face(eyes="wide" if hurt else "open", brows="sad" if hurt else "flat", mouth="o" if hurt else "smile")
            self.cam.set((0.35, -1.7, 1.2), (0.25, 0.5, 1.1), lens=36, t=t)
            return
        if t < 27.9:
            la.hide(False)
            self.bowl.hide_render = False
            for ch in self.bowl.children:
                ch.hide_render = False
            lpos = (-0.45, 0.95, 0)
            mpos = (0.0, 0.2, dz)
            m.pose(t, loc=mpos, rot=face_to(mpos, lpos), scale=0.22, handL=(-0.3, -0.25, 1.15), handR=(0.24, -0.1, 0.75))
            m.set_face(eyes="angry", brows="flat", mouth=(lambda x: "frown" if x == "__" else x)(spoken(t, 26.9, 27.7)))
            la.pose(t, loc=lpos, rot=face_to(lpos, mpos), handL=(-0.1, -0.3, 0.95), handR=(0.1, -0.3, 0.95))
            la.set_face(eyes="squint", brows="angry", mouth="frown", extra="blush")
            self.bowl.location = la.world((0, -0.32, 0.96))
            self.cam.set((-0.3, -1.7, 1.2), (-0.22, 0.5, 1.1), lens=36, t=t)
            return
        if t < 30.4:
            bo.hide(False)
            bpos = (0.3, 1.0, 0)
            mpos = (0.0, 0.2, dz)
            m.pose(t, loc=mpos, rot=face_to(mpos, bpos) * 0.6, scale=0.22, head=(0.25, 0, 0), handR=(0.2, -0.1, 0.75), handL=(-0.2, -0.1, 0.75))
            m.set_face(eyes="half", brows="flat", mouth=(lambda x: "flat" if x == "__" else x)(spoken(t, 27.9, 30.0)))
            bo.pose(t, loc=bpos, rot=face_to(bpos, mpos), lean=0.05, head=(0.25, 0, 0),
                    handL=(0.12, -0.27, 0.98), handR=(-0.12, -0.29, 1.03))
            bo.set_face(eyes="angry", brows="angry", mouth="frown", extra="mustache")
            self.cam.set(keys(t, [(27.9, (-0.1, -1.9, 1.2)), (30.4, (-0.05, -1.7, 1.15))]), (0.15, 0.55, 1.15), lens=36, t=t)
            return
        if t < 35.1:
            # alone: sits on the desk edge, coworkers walk away in the back
            for c, x0 in ((po, -0.7), (la, 0.6), (bo, 1.6)):
                c.hide(False)
                w = t - 30.4
                x = x0 + (1 if x0 < 1 else -1) * 0.0
                c.pose(t, loc=(x + (0.25 * w if x0 < 0 else -0.25 * w) * 0, 1.0 + w * 0.35, 0), rot=math.pi, bob=abs(math.sin(w * 6)) * 0.02,
                       footL=(-0.08, 0.1 * math.sin(w * 6), 0.04), footR=(0.08, -0.1 * math.sin(w * 6), 0.04))
                c.set_face(eyes="half", brows="flat", mouth="flat", extra="mustache" if c is bo else None)
            sc = 0.22
            mloc = Vector((0.0, 0.05, dz - 0.0 * sc + (0.0)))
            seat = dz
            mloc = Vector((0.0, 0.04, seat - 0.72 * sc))
            fz = 0.04 - (mloc.z - (dz - 0.25)) / sc
            m.pose(t, loc=mloc, scale=sc, head=(0.35, 0, 0.1), handL=(-0.2, -0.2, 0.75), handR=(0.2, -0.2, 0.75),
                   footL=(-0.08, -0.4, 0.2), footR=(0.08, -0.4, 0.2))
            m.set_face(eyes="half", brows="sad", mouth="frown")
            self.cam.set(keys(t, [(30.4, (0.0, -1.7, 1.0)), (35.1, (0.0, -1.1, 0.92))]), (0, 0.05, dz + 0.05), lens=40, t=t)
            return
        # ---------------- final question + last pop
        bo.hide(False)
        bpos = (0.3, 0.95, 0)
        mpos = (0.0, 0.2, dz)
        sc, sq = pop_scale(t, 43.16, 0.22, 0.08)
        look = ease(span(t, 39.9, 40.4))
        m.pose(t, loc=mpos, rot=face_to(mpos, bpos) * 0.55 * look, scale=sc, squash=sq,
               head=(0.45 * look, 0, 0), handL=(-0.22, -0.1, 0.75), handR=(0.22, -0.1, 0.75) if t < 44.5 else (0.3, -0.1, 1.1))
        ms = spoken(t, 42.2, 42.8)
        if t < 41.2:
            face = dict(eyes="closed" if blink(t, 3) else "half", brows="flat", mouth="flat")
        elif t < 43.16:
            face = dict(eyes="half", brows="sly", mouth="smile" if ms == "__" else ms)
        elif t < 44.5:
            face = dict(eyes="wide", brows="raised", mouth="o")
        else:
            face = dict(eyes="half", brows="sad", mouth="smirk")
        m.set_face(**face)
        lean = 0.25 * ease(span(t, 35.3, 36.5))
        bo.pose(t, loc=bpos, rot=face_to(bpos, mpos), lean=lean, head=(0.05, 0, 0),
                handL=(-0.15, -0.3, 0.95), handR=(0.15, -0.3, 0.95))
        bo.set_face(**self.bf(t, (37.8, 39.6), base="smile" if t < 43.3 else "o", eyes="open" if t < 43.3 else "wide",
                              brows="raised"))
        self.puff.at(t, 43.16, m.world((0, -0.05, 1.5)), 0.14)
        self.cam.set(keys(t, [(35.1, (-0.3, -2.0, 1.15)), (40.0, (-0.25, -1.6, 1.05)), (43.1, (-0.2, -1.3, 1.0)), (44.0, (0.0, -0.95, 0.9)), (47.2, (0.0, -0.8, 0.88))]),
                     keys(t, [(35.1, (0.15, 0.6, 1.2)), (40.0, (0.1, 0.5, 1.1)), (43.1, (0.0, 0.3, 0.95)), (44.0, (0.05, 0.4, 1.12)), (47.2, (0.05, 0.4, 1.1))]),
                     lens=34, t=t)


class Evening(Shot):
    """19.8 - 22.2: cat-sized Max next to the cat"""
    t0, t1 = 19.8, 22.2

    def build(self):
        S.living()
        self.max = Char("max", **MAX)
        self.cat = Cat()
        self.cam = Cam()

    def frame(self, t):
        mpos, cpos = (-0.18, 0, 0), (0.25, 0.1, 0)
        self.max.pose(t, loc=mpos, rot=face_to(mpos, cpos) * 0.6, scale=0.22, head=(0, 0.2, 0))
        self.max.set_face(eyes="wide", brows="raised", mouth="wavy", extra="sweat", look=0.8)
        self.cat.pose(t, cpos, rot=face_to(cpos, mpos) * 0.7, head=(0.1 * math.sin(t * 1.5), 0, 0.2 * math.sin(t * 0.9)))
        self.cam.set(keys(t, [(19.8, (0.05, -1.15, 0.38)), (22.2, (0.03, -0.95, 0.34))]), (0.05, 0.05, 0.24), lens=35, t=t, fstop=2.2)


SHOTS = [Hook(), Bedroom(), Office(10.45, 17.2), Office(17.2, 19.8), Evening(), Office(22.2, 47.2)]
END = 47.2


def shot_at(t):
    for s in SHOTS:
        if s.t0 <= t < s.t1:
            return s
    return SHOTS[-1]


if __name__ == "__main__":
    out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6667
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    os.makedirs(out, exist_ok=True)
    cur = None
    for f in range(a, b):
        t = f / FPS
        path = os.path.join(out, "f%05d.png" % f)
        if os.path.exists(path):
            continue
        s = shot_at(t)
        if s is not cur:
            reset()
            s.build()
            render_setup(scale, samples)
            cur = s
        s.frame(t)
        render_to(path)
        print("done", f, flush=True)
