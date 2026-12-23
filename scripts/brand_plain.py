"""Plain channel art, no text, no characters: a glossy ringed planet on a violet-blue gradient.

Usage: python3 -I scripts/brand_plain.py <render_dir> <out_dir>
"""
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(SRC, exist_ok=True)


def mat(name, rgb, rough=0.25, rgb2=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.7
    b.inputs["Coat Roughness"].default_value = 0.05
    if rgb2:  # soft wavy bands
        tc, w, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexWave"), n.new("ShaderNodeValToRGB")
        w.bands_direction = "Z"
        w.inputs["Scale"].default_value = 0.42
        w.inputs["Distortion"].default_value = 2.2
        w.inputs["Detail"].default_value = 1.0
        w.inputs["Detail Scale"].default_value = 0.6
        r.color_ramp.elements[0].color = (*rgb, 1)
        r.color_ramp.elements[1].color = (*rgb2, 1)
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.35, 0.65
        l.new(tc.outputs["Object"], w.inputs["Vector"])
        l.new(w.outputs["Fac"], r.inputs["Fac"])
        l.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


def light(loc, power, size, rgb):
    d = bpy.data.lights.new("l", "AREA")
    d.energy, d.size, d.color = power, size, rgb
    o = bpy.data.objects.new("l", d)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", 48, True
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.3, 0.7, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
light((-5, -7, 7), 900, 4, (1, 0.96, 0.9))
light((6, -3, -3), 350, 5, (0.5, 0.5, 1))
light((4, 6, 5), 900, 3, (0.6, 0.85, 1))
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.6)
ball = bpy.context.active_object
bpy.ops.object.shade_smooth()
ball.rotation_euler = (math.radians(-12), math.radians(-20), 0)
bpy.ops.mesh.primitive_torus_add(major_radius=2.55, minor_radius=0.3, major_segments=192, minor_segments=32)
ring = bpy.context.active_object
ring.scale = (1, 1, 0.16)
ring.rotation_euler = (math.radians(20), math.radians(-20), 0)
bpy.ops.object.shade_smooth()
ring.data.materials.append(mat("ring", (0.08, 0.8, 0.9)))
cd = bpy.data.cameras.new("c")
cam = bpy.data.objects.new("c", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location, cam.rotation_euler = (0, -16, 0), (math.radians(90), 0, 0)
cd.type, cd.ortho_scale = "ORTHO", 6.4


def shot(name, size):
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.filepath = os.path.join(SRC, name + ".png")
    bpy.ops.render.render(write_still=True)
    return Image.open(sc.render.filepath).convert("RGBA")


ball.data.materials.append(mat("planet", (1.0, 0.3, 0.03), 0.25, (1.0, 0.62, 0.06)))
planet = shot("planet", 1400)
ring.hide_render = True
balls = []
for nm, c in (("pink", (0.95, 0.08, 0.35)), ("cyan", (0.05, 0.65, 0.9)), ("lime", (0.35, 0.8, 0.1))):
    ball.data.materials[0] = mat(nm, c)
    balls.append(shot(nm, 500))


def background(w, h, cx, cy, reach, seed):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.clip(np.hypot(x - cx, y - cy) / reach, 0, 1)[..., None]
    d = d * d * (3 - 2 * d)
    a, b = np.array((118, 72, 255), np.float32), np.array((26, 14, 92), np.float32)
    rgb = a * (1 - d) + b * d + np.random.default_rng(1).uniform(-1.2, 1.2, (h, w, 1))  # dither: no banding
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    rnd = np.random.default_rng(seed)
    st = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(st)
    for _ in range(int(w * h / 26000)):
        px, py, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.choice([2, 3, 4, 6], p=[.45, .3, .17, .08])
        dr.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, int(rnd.uniform(90, 230))))
    im.alpha_composite(st.filter(ImageFilter.GaussianBlur(0.8)))
    return im


def put(im, o, cx, cy, size, blur=0):
    o = o.resize((size, size), Image.LANCZOS)
    if blur:
        o = o.filter(ImageFilter.GaussianBlur(blur))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    layer.paste(o, (int(cx - size / 2), int(cy - size / 2)))
    im.alpha_composite(layer)


S = 1600
av = background(S, S, S / 2, S / 2, S * 0.72, 4)
put(av, planet, S / 2, S / 2, 1620)
av.convert("RGB").resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, "plain_avatar.png"))
W, H = 2560, 1440
bn = background(W, H, W / 2, H / 2, 1500, 7)
for i, (x, y, s, bl) in enumerate(((250, 300, 420, 5), (2330, 1130, 560, 7), (820, 1150, 220, 2), (1890, 260, 260, 2),
                                   (700, 640, 150, 0), (1860, 800, 190, 0), (420, 960, 170, 2), (2200, 560, 130, 1))):
    put(bn, balls[i % 3], x, y, s, bl)
put(bn, planet, W / 2, H / 2, 640)
bn.convert("RGB").save(os.path.join(OUT, "plain_banner.png"))
# how YouTube crops them
pv = Image.new("RGB", (1280, 1120), "white")
pv.paste(bn.convert("RGB").resize((1280, 720)), (0, 0))
pv.paste(bn.convert("RGB").crop((507, 508, 2053, 931)).resize((800, 219)), (440, 780))
x = 20
for s in (240, 98, 48):
    m = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4, s * 4), fill=255)
    pv.paste(av.convert("RGB").resize((s, s), Image.LANCZOS), (x, 780), m.resize((s, s)))
    x += s + 15
pv.save(os.path.join(SRC, "check.png"))
