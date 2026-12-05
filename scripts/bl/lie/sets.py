"""Sets for the lie short: office, bedroom, living room, plus props."""
import math, os
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from lib import *


def floor(color, size=30):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object
    assign(f, mat("floor", color, 0.6), smooth=False, lines=False)
    return f


def wall(name, color, loc, rot, w=12, h=6):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    assign(o, mat(name, color, 0.85), smooth=False, lines=False)
    return o


def window(x, z, y, w=1.1, h=1.3, cols=3, rows=4, frame="#e8e6e0", emit=3.0):
    m_win = mat("winglow", (1, 0.97, 0.9, 1), 0.2, emit=emit)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y + 0.02, z), rotation=(math.pi / 2, 0, 0))
    g = bpy.context.object
    g.scale = (w, h, 1)
    assign(g, m_win, smooth=False)
    mf = mat("winframe" + frame, C(frame), 0.5)
    for i in range(cols + 1):
        b = box("wf", (0.045, 0.04, h + 0.04), (x - w / 2 + i * w / cols, y, z))
        assign(b, mf, smooth=False)
    for j in range(rows + 1):
        b = box("wf", (w + 0.04, 0.04, 0.045), (x, y, z - h / 2 + j * h / rows))
        assign(b, mf, smooth=False)
    sill = box("sill", (w + 0.2, 0.12, 0.05), (x, y - 0.05, z - h / 2 - 0.04))
    assign(sill, mf, smooth=False)


def desk(x, y, w=1.6, d=0.7, top=0.76, color="#b98a56", leg="#3a3f4a"):
    t = box("desk", (w, d, 0.05), (x, y, top - 0.025), bevel=0.01)
    assign(t, mat("wood" + color, C(color), 0.5), smooth=False)
    ml = mat("leg" + leg, C(leg), 0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            l = box("leg", (0.05, 0.05, top - 0.05), (x + sx * (w / 2 - 0.06), y + sy * (d / 2 - 0.06), (top - 0.05) / 2))
            assign(l, ml, smooth=False)
    return top


def monitor(x, y, top, rot=0.0):
    m = mat("monitor", C("#24262c"), 0.35)
    sc = box("screen", (0.5, 0.03, 0.32), (x, y, top + 0.3), bevel=0.01)
    assign(sc, m, smooth=False)
    st = box("stand", (0.05, 0.05, 0.14), (x, y + 0.03, top + 0.07))
    assign(st, m, smooth=False)
    ba = box("base", (0.2, 0.14, 0.015), (x, y + 0.03, top + 0.008))
    assign(ba, m, smooth=False)
    gl = box("glow", (0.46, 0.005, 0.28), (x, y - 0.017, top + 0.3))
    assign(gl, mat("screenglow", C("#8fc4ff"), 0.3, emit=1.2), smooth=False, lines=False)
    for o in (sc, st, ba, gl):
        o.rotation_euler = (0, 0, rot)


def mug(x, y, z, color="#3b78c4"):
    c = cyl("mug", 0.045, 0.1, (x, y, z + 0.05), 24)
    assign(c, mat("mug" + color, C(color), 0.35))
    return c


def plant(x, y):
    pot = cyl("pot", 0.16, 0.32, (x, y, 0.16), 24)
    assign(pot, mat("pot", C("#c8623a"), 0.6))
    leaf = mat("leaf", C("#4f9a4a"), 0.6, sheen=0.3)
    for i in range(7):
        a = i / 7 * math.tau
        s = sphere("leaf", 0.13, (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, 0.45 + (i % 3) * 0.12), scale=(0.7, 0.7, 1.4))
        assign(s, leaf, sub=1)


def cooler(x, y):
    b = box("cooler", (0.34, 0.34, 1.0), (x, y, 0.5), bevel=0.03)
    assign(b, mat("coolerbody", C("#e9e9ee"), 0.5))
    w = cyl("bottle", 0.15, 0.4, (x, y, 1.22), 32)
    assign(w, mat("bottle", C("#9fd0f5"), 0.1))


def paper_img(path):
    """a terrible childish drawing (sun, house, stick dog)"""
    im = Image.new("RGB", (600, 800), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.ellipse([60, 60, 190, 190], outline=(250, 200, 0), width=14)
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.line([(125 + math.cos(r) * 85, 125 + math.sin(r) * 85), (125 + math.cos(r) * 125, 125 + math.sin(r) * 125)], fill=(250, 200, 0), width=10)
    d.polygon([(250, 420), (420, 300), (560, 430)], outline=(220, 40, 40), width=14)
    d.rectangle([280, 430, 540, 640], outline=(60, 90, 220), width=14)
    d.rectangle([380, 530, 440, 640], outline=(120, 70, 30), width=12)
    d.line([(60, 700), (140, 650), (210, 700)], fill=(30, 30, 30), width=10)
    d.ellipse([20, 600, 90, 660], outline=(30, 30, 30), width=10)
    for x in (80, 180):
        d.line([(x, 690), (x - 10, 760)], fill=(30, 30, 30), width=10)
    d.line([(20, 760), (580, 770)], fill=(60, 170, 60), width=16)
    im.save(path)
    return path


def height_chart(path):
    im = Image.new("RGB", (300, 2000), (250, 246, 232))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
    except Exception:
        f = None
    for i in range(0, 201):
        y = 2000 - i * 10
        w = 120 if i % 10 == 0 else (70 if i % 5 == 0 else 40)
        d.line([(0, y), (w, y)], fill=(30, 30, 40), width=6 if i % 10 == 0 else 3)
        if i % 10 == 0 and 0 < i < 200:
            d.text((140, y - 26), str(i), fill=(200, 50, 50), font=f)
    im.save(path)
    return path


# ---------------------------------------------------------------- sets
def office():
    floor(C("#9c8a78"))
    wall("owall", C("#c7d6d6"), (0, 2.2, 3), (math.pi / 2, 0, 0))
    wall("owall2", C("#bccccc"), (-3.2, 0, 3), (math.pi / 2, 0, math.pi / 2))
    wall("owall3", C("#bccccc"), (3.2, 0, 3), (math.pi / 2, 0, math.pi / 2))
    # wainscot stripe
    b = box("wain", (12, 0.02, 0.9), (0, 2.18, 0.45))
    assign(b, mat("wain", C("#93a7a5"), 0.7), smooth=False, lines=False)
    window(-0.9, 1.85, 2.17, 1.2, 1.4, 3, 4)
    window(1.0, 1.85, 2.17, 1.2, 1.4, 3, 4)
    top = desk(0, 0.35)
    mug(-0.5, 0.55, top)
    # far desks
    desk(-1.9, 1.4, 1.4, 0.6, color="#a47a4c")
    monitor(-1.9, 1.5, 0.76)
    desk(1.9, 1.4, 1.4, 0.6, color="#a47a4c")
    monitor(1.9, 1.5, 0.76)
    plant(2.6, 1.8)
    cooler(-2.6, 1.8)
    # wall board
    bd = box("board", (0.9, 0.03, 0.6), (2.3, 2.17, 1.6), bevel=0.01)
    assign(bd, mat("cork", C("#c9a26a"), 0.9), smooth=False)
    for i, c in enumerate(["#f26b6b", "#ffd75e", "#7ec8f2"]):
        n = box("note", (0.16, 0.01, 0.16), (2.05 + i * 0.24, 2.15, 1.65 - (i % 2) * 0.15))
        assign(n, mat("note" + c, C(c), 0.8), smooth=False, lines=False)
    world((0.78, 0.84, 0.92), 0.55)
    sun((-2.5, -4, 5), 3.0)
    area((-2.0, -2.5, 2.6), (0, 0, 1.0), 110)
    area((2.5, -1.5, 2.0), (0, 0.3, 1.0), 45, color=(0.85, 0.9, 1.0))
    return top


def bedroom():
    floor(C("#a9825c"))
    wall("bwall", C("#a9c6e3"), (0, 1.25, 3), (math.pi / 2, 0, 0))
    wall("bwall2", C("#9dbad6"), (-2.0, 0, 3), (math.pi / 2, 0, math.pi / 2))
    window(-0.55, 1.65, 1.22, 1.0, 1.0, 2, 2, emit=4.0)
    # bed along x
    fr = box("bedframe", (2.0, 1.0, 0.3), (-0.55, 0.62, 0.15), bevel=0.02)
    assign(fr, mat("bedwood", C("#8b5a36"), 0.5), smooth=False)
    hb = box("headboard", (0.08, 1.0, 0.85), (-1.55, 0.62, 0.42), bevel=0.02)
    assign(hb, mat("bedwood", C("#8b5a36"), 0.5), smooth=False)
    mt = box("mattress", (1.95, 0.96, 0.16), (-0.55, 0.62, 0.38), bevel=0.05)
    assign(mt, mat("sheet", C("#f4f1ea"), 0.8), sub=1)
    bl = box("blanket", (1.3, 1.0, 0.08), (-0.25, 0.62, 0.46), bevel=0.04)
    assign(bl, mat("blanket", C("#e0705a"), 0.85, sheen=0.5), sub=1)
    pl = sphere("pillow", 0.25, (-1.3, 0.62, 0.52), scale=(0.7, 1.4, 0.4))
    assign(pl, mat("pillow", C("#ffffff"), 0.8), sub=1)
    # nightstand + clock
    ns = box("nightstand", (0.45, 0.4, 0.5), (-1.9 + 0.3, -0.05, 0.25), bevel=0.02)
    assign(ns, mat("ns", C("#b07a4a"), 0.5), smooth=False)
    ck = cyl("clock", 0.08, 0.05, (-1.6, -0.05, 0.6), 24, rot=(math.pi / 2, 0, 0))
    assign(ck, mat("clock", C("#e33b3b"), 0.4))
    # door (open) at right of back wall
    dfm = mat("doorframe", C("#f2efe6"), 0.6)
    for x in (0.65, 1.55):
        assign(box("df", (0.08, 0.1, 2.1), (x, 1.22, 1.05)), dfm, smooth=False)
    assign(box("df", (0.98, 0.1, 0.08), (1.1, 1.22, 2.12)), dfm, smooth=False)
    hall = box("hall", (0.82, 0.02, 2.06), (1.1, 1.3, 1.03))
    assign(hall, mat("hall", C("#f6e7c8"), 0.8, emit=0.6), smooth=False, lines=False)
    dr = box("door", (0.06, 0.8, 2.0), (1.55, 0.85, 1.0), bevel=0.01)
    assign(dr, mat("door", C("#c89a6a"), 0.5), smooth=False)
    # rug
    rg = cyl("rug", 0.8, 0.01, (0.3, -0.3, 0.005), 48)
    rg.scale = (1.3, 0.8, 1)
    assign(rg, mat("rug", C("#6f8fc9"), 0.9), lines=False)
    world((0.85, 0.85, 0.95), 0.6)
    sun((-1.5, 4, 3), 3.5, color=(1.0, 0.88, 0.7))
    area((-1.5, -2.5, 2.4), (0, 0.4, 0.8), 120)
    area((1.1, 2.0, 1.2), (1.0, 0.3, 1.0), 60, color=(1, 0.9, 0.7))


def living():
    floor(C("#7a5a40"))
    wall("lwall", C("#d9a982"), (0, 1.3, 3), (math.pi / 2, 0, 0))
    window(1.2, 1.5, 1.27, 1.0, 1.1, 2, 2, frame="#f0e8dc", emit=5.0)
    m_sofa = mat("sofa", C("#4c6a8f"), 0.85, sheen=0.6)
    assign(box("sofa", (1.8, 0.7, 0.42), (-0.5, 0.85, 0.21), bevel=0.06), m_sofa, sub=1)
    assign(box("sofaback", (1.8, 0.22, 0.55), (-0.5, 1.13, 0.6), bevel=0.08), m_sofa, sub=1)
    for s in (-1, 1):
        assign(box("arm", (0.2, 0.7, 0.3), (-0.5 + s * 0.95, 0.85, 0.5), bevel=0.08), m_sofa, sub=1)
    # lamp
    assign(cyl("lamppole", 0.02, 1.4, (-1.75, 0.8, 0.7), 12), mat("brass", C("#c9a24a"), 0.3))
    bpy.ops.mesh.primitive_cone_add(radius1=0.28, radius2=0.16, depth=0.32, location=(-1.75, 0.8, 1.5))
    assign(bpy.context.object, mat("shade", C("#ffe2a8"), 0.7, emit=2.0))
    point((-1.75, 0.8, 1.42), 90, (1, 0.75, 0.45), 0.2)
    rg = cyl("rug", 1.0, 0.01, (0, 0, 0.005), 48)
    rg.scale = (1.4, 0.9, 1)
    assign(rg, mat("lrug", C("#c9584a"), 0.9), lines=False)
    # food bowl for the cat
    bw = cyl("bowl", 0.08, 0.05, (0.45, 0.25, 0.025), 24)
    assign(bw, mat("bowl", C("#5ab0e0"), 0.3))
    world((0.6, 0.45, 0.4), 0.45)
    sun((4, 4, 1.2), 3.0, color=(1.0, 0.6, 0.35), angle=4)
    area((-1.2, -2.0, 1.4), (0, 0, 0.3), 70, color=(1, 0.8, 0.6))
