"""3D hologram of the city on the lab projector: a turning miniature city, the wall rising around it"""
import os, math, random
import bpy
import world as W
from scientist import holo_mat

KEYS = {"city_past": "CITY - BEFORE THE WALL", "wall_build": "THE WALL IS BUILT", "isolate": "EXPERIMENT 7: ISOLATION"}


def _label_png(text):
    p = os.path.join(W.TMP, "hcity_%s.png" % text.split()[0].lower().strip(":"))
    W.text_png([text], p, size=(1600, 200), fg=(170, 225, 255), bg=(0, 0, 0), font=86, glow=True)
    return p


class HoloCity:
    def __init__(self, center=(0, 33.3, 1.32), radius=0.78, label_mat=None):
        self.root = bpy.data.objects.new("hcity_root", None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.location = center
        col = bpy.data.collections.new("holocity")
        bpy.context.scene.collection.children.link(col)
        self.col = col
        self.mats = [holo_mat("hc_b", k=0.35, lo=0.1, hi=1.0), holo_mat("hc_t", k=0.45, lo=0.12, hi=1.2), holo_mat("hc_w", k=0.3, lo=0.08, hi=1.3)]
        mb, mt, mw = self.mats
        rnd = random.Random(7)
        objs = []
        # ground disc with streets
        objs.append(W.cyl("hc_disc", radius * 1.02, 0.02, (0, 0, 0), mb, verts=64))
        for i in range(110):
            a = rnd.uniform(0, 6.283)
            r = radius * math.sqrt(rnd.uniform(0.0, 0.8))
            x, y = math.cos(a) * r, math.sin(a) * r
            x, y = round(x / 0.1) * 0.1, round(y / 0.1) * 0.1  # city blocks on a grid
            hgt = 0.03 + 0.36 * math.exp(-(r / (radius * 0.45)) ** 2) * rnd.uniform(0.4, 1.0) + rnd.uniform(0, 0.06)
            s = rnd.uniform(0.04, 0.075)
            objs.append(W.box("hc_bd%d" % i, (s, s, hgt), (x, y, hgt / 2 + 0.01), mt if hgt > 0.25 else mb))
        for i in range(3):  # a few domes and a tall needle tower
            a = 2.1 * i
            o = W.cyl("hc_dm%d" % i, 0.07, 0.07, (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.04), mb, verts=16)
            objs.append(o)
        objs.append(W.cyl("hc_needle", 0.012, 0.55, (0.05, 0.02, 0.275), mt, verts=8))
        # the wall: open cylinder around the city, scaled up from the ground
        bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=radius * 0.93, depth=1.0, end_fill_type="NOTHING", location=(0, 0, 0.5))
        wall = bpy.context.object
        wall.name = "hc_wall"
        wall.data.materials.append(mw)
        for v in wall.data.vertices:  # pivot at the base
            v.co.z += 0.5
        wall.location = (0, 0, 0)
        self.wall = wall
        objs.append(wall)
        for o in objs:
            o.parent = self.root
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            o.visible_shadow = False
        for m in self.mats:
            m.use_backface_culling = False
        # floating caption (additive: black is see-through)
        self.label_mat = label_mat
        self.label = W.panel("hc_label", 1.9, 0.24, (center[0], center[1], center[2] + 0.78), label_mat)
        for c in list(self.label.users_collection):
            c.objects.unlink(self.label)
        col.objects.link(self.label)
        self.show(False)

    def show(self, on):
        self.col.hide_render = not on
        self.col.hide_viewport = not on

    def update(self, key, tl, t, hv, set_image):
        on = key in KEYS and hv > 0.01
        self.show(on)
        if not on:
            return
        self.root.rotation_euler = (0, 0, 0.18 * t)
        self.root.scale = (1, 1, max(0.02, hv))
        hw = 0.0 if key == "city_past" else 1.0 if key == "isolate" else min(1.0, max(0.0, (tl - 0.3) / 2.4))
        self.wall.scale = (1, 1, max(0.001, 0.42 * hw))
        self.wall.hide_render = hw < 0.01
        set_image(self.label_mat.name, _label_png(KEYS[key]))
        flick = 0.92 + 0.08 * math.sin(t * 31)
        for i, m in enumerate(self.mats):
            n = m.node_tree.nodes
            n["scroll"].outputs[0].default_value = -t * 0.05
            n["gain"].outputs[0].default_value = (2.6 if i == 2 and key == "isolate" else 2.0) * hv * flick
