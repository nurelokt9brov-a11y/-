"""'The Elevator Only Goes Down' - original mini horror story. Mark (office worker) rides an elevator that only goes
down: -1 his empty office, -5 his childhood bedroom, -9 his young parents, -13 himself stepping into the elevator.
usage: python3 elev.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 elev.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math, random, importlib.util
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_spec = importlib.util.spec_from_file_location("S", os.path.join(HERE, "..", "sleep", "sleep.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
K = S.K
from lib import lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, cyl, box, Cam, reset, sun, area
import elev_people as P

FPS = 24
END = 36.6
R = math.radians
text3d, pop, merge, blend, rest_arms, idle, blink, relaxed_fingers = (S.text3d, S.pop, S.merge, S.blend, S.rest_arms,
                                                                       S.idle, S.blink, S.relaxed_fingers)

# cabin layout (local coords; the cabin faces -Y, Mark stands inside looking out through the doors)
FL = 0.04          # floor top
DOOR_W = 0.86      # door opening width
DOOR_H = 2.06
IN_X = 0.75        # interior half width
IN_Y = 1.5         # interior depth
CEIL = 2.36
MARK_AT = (0.18, 0.82)
PANEL = (0.735, 0.42, 1.2)  # control panel on the right (+X) wall


# ---------------------------------------------------------------- materials
def steel(name, col="#b9c0c8", rough=0.42):
    m = mat(name, C(col), rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.9
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 140.0)  # vertical brushed streaks
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    rm = nt.nodes.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = rough - 0.08
    rm.inputs["To Max"].default_value = rough + 0.1
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], rm.inputs["Value"])
    nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    return m


def light_mat(name, emit=6.0):
    m = mat(name, C("#fff4e2"), 0.5, emit=emit)
    return m


def set_emit(m, v):
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v


def tri(name, w, h, loc, facing_x=-1, col="#ffffff", emit=4.0):
    """flat down-pointing triangle in the YZ plane (for the 'down' button)"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((0, -w / 2, h / 2)), bm.verts.new((0, w / 2, h / 2)), bm.verts.new((0, 0, -h / 2))]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.004
    o.data.materials.append(mat("tri_" + name, C(col), 0.4, emit=emit))
    o.visible_shadow = False
    return o


# ---------------------------------------------------------------- the cabin
class Cabin:
    """elevator cabin + facade with sliding doors; everything parented to self.root (facing -Y)"""

    def __init__(self, tag, loc=(0, 0, 0), rot_z=0.0, panel=True):
        self.tag = tag
        self.root = bpy.data.objects.new("cab" + tag, None)
        bpy.context.scene.collection.objects.link(self.root)
        parts = []
        wall = steel("steel" + tag)
        dark = steel("dsteel" + tag, "#7d848c", 0.38)
        floor_m = mat("floor" + tag, C("#3b3a3f"), 0.45)
        # floor, ceiling, side + back walls
        parts.append(box("floor", (2 * IN_X + 0.1, IN_Y + 0.1, FL), (0, IN_Y / 2, FL / 2)))
        assign(parts[-1], floor_m)
        parts.append(box("roof", (2 * IN_X + 0.1, IN_Y + 0.1, 0.06), (0, IN_Y / 2, CEIL + 0.03)))
        assign(parts[-1], mat("ceil" + tag, C("#e9e7e2"), 0.6))
        for sx in (-1, 1):
            parts.append(box("side", (0.05, IN_Y + 0.05, CEIL), (sx * (IN_X + 0.025), IN_Y / 2, CEIL / 2)))
            assign(parts[-1], wall)
        parts.append(box("back", (2 * IN_X + 0.1, 0.05, CEIL), (0, IN_Y + 0.025, CEIL / 2)))
        assign(parts[-1], wall)
        # handrail on the back wall + kick plates
        rail = cyl("rail", 0.018, 2 * IN_X - 0.2, (0, IN_Y - 0.06, 0.95), verts=24, rot=(0, R(90), 0))
        assign(rail, dark)
        parts.append(rail)
        for sx in (-1, 1):
            b = cyl("railpost", 0.012, 0.07, (sx * (IN_X - 0.16), IN_Y - 0.03, 0.95), verts=12, rot=(R(90), 0, 0))
            assign(b, dark)
            parts.append(b)
        # ceiling light panel
        self.lm = light_mat("lamp" + tag, 7.0)
        lp = box("lamp", (0.9, 0.9, 0.012), (0, IN_Y / 2, CEIL - 0.006))
        assign(lp, self.lm)
        lp.visible_shadow = False
        parts.append(lp)
        # front: two skins (outside facade + inside), each with the door opening; doors slide between them
        half = DOOR_W / 2
        for y0, nm, wd in ((-0.08, "facade", 1.05), (0.0, "inner", IN_X + 0.05)):
            for sx in (-1, 1):
                w = wd - half
                parts.append(box(nm, (w, 0.02, DOOR_H), (sx * (half + w / 2), y0 + 0.01, DOOR_H / 2)))
                assign(parts[-1], wall)
            parts.append(box(nm + "top", (2 * wd, 0.02, CEIL - DOOR_H), (0, y0 + 0.01, DOOR_H + (CEIL - DOOR_H) / 2)))
            assign(parts[-1], wall)
        # door frame trim (outside) for a finished look
        for sx in (-1, 1):
            parts.append(box("trim", (0.04, 0.03, DOOR_H + 0.04), (sx * (half + 0.02), -0.085, DOOR_H / 2 + 0.02)))
            assign(parts[-1], dark)
        parts.append(box("trimtop", (DOOR_W + 0.08, 0.03, 0.04), (0, -0.085, DOOR_H + 0.02)))
        assign(parts[-1], dark)
        parts.append(box("sill", (DOOR_W + 0.1, 0.1, 0.012), (0, -0.03, FL + 0.006)))
        assign(parts[-1], dark)
        # doors
        self.doors = []
        dm = steel("door" + tag, "#c3c9d0", 0.28)
        for sx in (-1, 1):
            d = box("door", (half + 0.004, 0.022, DOOR_H), (0, 0, 0))
            assign(d, dm)
            parts.append(d)
            self.doors.append((d, sx))
        # floor displays (inside above the doors, and outside above the facade opening)
        self.disp = {}
        for side, y, rz in (("in", 0.035, R(180)), ("out", -0.095, 0.0)):
            bx = box("disp" + side, (0.36, 0.03, 0.14), (0, y + (0.0 if side == "in" else 0.0), DOOR_H + 0.16))
            assign(bx, mat("dispbox" + tag, C("#0c0c10"), 0.3))
            parts.append(bx)
            tx = text3d("7", (0, y + (0.017 if side == "in" else -0.017), DOOR_H + 0.155), 0.1, "#ff3b2f", emit=7.0,
                        extrude=0.002, rot=(R(90), 0, rz), name="disptxt" + side + tag)
            parts.append(tx)
            self.disp[side] = tx
        # control panel on the right wall (inside)
        self.buttons = []
        self.down = None
        if panel:
            px, py, pz = PANEL
            pl = box("panel", (0.012, 0.17, 0.46), (px, py, pz))
            assign(pl, mat("panelm" + tag, C("#2a2c31"), 0.35))
            parts.append(pl)
            labels = ["7", "6", "5", "4", "3", "2", "1", "L"]
            for i, lb in enumerate(labels):
                col, row = i % 2, i // 2
                y = py - 0.04 + col * 0.08
                z = pz + 0.15 - row * 0.075
                b = cyl("btn" + lb, 0.022, 0.012, (px - 0.008, y, z), verts=32, rot=(0, R(90), 0))
                assign(b, mat("btnm" + tag, C("#d9dde2"), 0.25))
                t = text3d(lb, (px - 0.016, y, z), 0.022, "#1d1f24", emit=0.0, extrude=0.001,
                           rot=(R(90), 0, R(-90)), name="btxt")
                parts += [b, t]
                self.buttons.append((b, t, Vector((px - 0.008, y, z))))
            dz = pz - 0.17
            db = cyl("btndown", 0.032, 0.014, (px - 0.009, py, dz), verts=40, rot=(0, R(90), 0))
            self.down_m = mat("downm" + tag, C("#d9dde2"), 0.25, emit=0.0)
            assign(db, self.down_m)
            dt = tri("downarrow" + tag, 0.026, 0.022, (px - 0.018, py, dz), col="#e0362b", emit=1.5)
            parts += [db, dt]
            self.down = (db, dt)
        for p in parts:
            p.parent = self.root
        self.parts = parts
        # interior light (hidden from camera)
        bpy.ops.object.light_add(type="AREA", location=(0, IN_Y / 2, CEIL - 0.08))
        L = bpy.context.object
        L.data.energy = 140
        L.data.size = 0.9
        L.data.color = (1, 0.95, 0.88)
        L.visible_camera = False
        L.parent = self.root
        self.light = L
        self.root.location = loc
        self.root.rotation_euler = (0, 0, rot_z)

    def set_doors(self, u):
        """0 = closed, 1 = open"""
        half = DOOR_W / 2
        for d, sx in self.doors:
            d.location = (sx * (half / 2 + u * (half + 0.01)), -0.04, FL + DOOR_H / 2 - 0.01)

    def set_disp(self, s):
        for tx in self.disp.values():
            tx.data.body = s

    def set_light(self, k):
        set_emit(self.lm, 7.0 * k)
        self.light.data.energy = 140 * k

    def hide(self, flag=True):
        for p in self.parts:
            p.hide_render = flag
        self.light.hide_render = flag


# ---------------------------------------------------------------- outside sets
def group(name, objs, loc):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in objs:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, R(180))  # sets face the elevator (+Y)
    return root, objs


def office(loc):
    o = []
    wood = mat("desk", C("#c9b39a"), 0.5)
    o.append(assign(box("desktop", (1.3, 0.65, 0.04), (0, 0, 0.74)), wood))
    for sx in (-1, 1):
        o.append(assign(box("dleg", (0.04, 0.6, 0.72), (sx * 0.61, 0, 0.36)), mat("dleg", C("#55595f"), 0.4)))
    o.append(assign(box("drawer", (0.4, 0.55, 0.5), (0.4, 0, 0.45)), mat("drw", C("#e9e9ea"), 0.5)))
    o.append(assign(box("mon", (0.6, 0.03, 0.36), (0, -0.15, 1.08), bevel=0.01), mat("monb", C("#18191c"), 0.3)))
    o.append(assign(box("scr", (0.56, 0.005, 0.32), (0, -0.168, 1.08)), mat("scr", C("#5d7fa8"), 0.2, emit=1.2)))
    o.append(assign(box("monst", (0.04, 0.04, 0.2), (0, -0.12, 0.84)), mat("monb", C("#18191c"), 0.3)))
    o.append(assign(box("kbd", (0.42, 0.14, 0.02), (0, -0.32 + 0.6, 0.77)), mat("kbd", C("#2a2b2f"), 0.4)))
    o[-1].location.y = 0
    o.append(assign(cyl("mug", 0.04, 0.1, (-0.45, 0.05, 0.81)), mat("mug", C("#e05a3a"), 0.35)))
    # chair (in front of the desk, facing it)
    cm = mat("chair", C("#22252b"), 0.45)
    o.append(assign(box("seat", (0.48, 0.46, 0.08), (0, 0.55, 0.48), bevel=0.02), cm))
    o.append(assign(box("cback", (0.46, 0.06, 0.55), (0, 0.8, 0.82), bevel=0.02), cm))
    o.append(assign(cyl("cpole", 0.025, 0.4, (0, 0.55, 0.25)), mat("chrome", C("#9aa0a8"), 0.25)))
    for i in range(5):
        a = i * 2 * math.pi / 5
        o.append(assign(box("cfoot", (0.3, 0.04, 0.03), (0.15 * math.cos(a), 0.55 + 0.15 * math.sin(a), 0.05)), cm))
        o[-1].rotation_euler = (0, 0, a)
        o[-1].location = (0.15 * math.cos(a), 0.55 + 0.15 * math.sin(a), 0.05)
    # plant
    o.append(assign(cyl("pot", 0.13, 0.28, (-0.9, -0.1, 0.14)), mat("pot", C("#f2f0ea"), 0.5)))
    for i, (dx, dz, r) in enumerate(((0, 0.5, 0.2), (0.1, 0.62, 0.14), (-0.09, 0.6, 0.15))):
        o.append(assign(sphere("leaf", r, (-0.9 + dx, -0.1, dz)), mat("leaf", C("#3f8a4a"), 0.6)))
    return group("office", o, loc)


def bedroom(loc):
    o = []
    o.append(assign(box("kbed", (1.5, 0.75, 0.3), (0.1, 0.1, 0.2), bevel=0.02), mat("kbedw", C("#e8c27a"), 0.5)))
    o.append(assign(box("kmat", (1.42, 0.7, 0.12), (0.1, 0.1, 0.4), bevel=0.03), mat("kmat", C("#f4f4f2"), 0.7)))
    o.append(assign(box("kblank", (1.0, 0.74, 0.06), (0.3, 0.1, 0.48), bevel=0.03), mat("kblank", C("#4f8fe0"), 0.7)))
    o.append(assign(box("khead", (0.06, 0.8, 0.75), (-0.66, 0.1, 0.42), bevel=0.02), mat("kbedw", C("#e8c27a"), 0.5)))
    o.append(assign(sphere("kpil", 0.2, (-0.45, 0.1, 0.52), scale=(0.7, 1.2, 0.4)), mat("kpil", C("#ffffff"), 0.7)))
    # teddy bear sitting on the bed
    br = mat("bear", C("#9a6a3e"), 0.8)
    bx, by = 0.55, 0.05
    o.append(assign(sphere("tbody", 0.11, (bx, by, 0.61), scale=(1, 0.85, 1.15)), br))
    o.append(assign(sphere("thead", 0.085, (bx, by - 0.01, 0.8)), br))
    for sx in (-1, 1):
        o.append(assign(sphere("tear", 0.035, (bx + sx * 0.065, by, 0.87)), br))
        o.append(assign(sphere("tarm", 0.04, (bx + sx * 0.11, by - 0.04, 0.63), scale=(1, 1, 1.5)), br))
        o.append(assign(sphere("tleg", 0.045, (bx + sx * 0.06, by - 0.1, 0.53), scale=(1, 1.5, 1)), br))
        o.append(assign(sphere("teye", 0.012, (bx + sx * 0.03, by - 0.085, 0.82)), mat("teye", C("#111111"), 0.2)))
    o.append(assign(sphere("tnose", 0.022, (bx, by - 0.09, 0.79)), mat("tnose", C("#d9b48a"), 0.7)))
    # toy blocks on the floor
    for i, (x, y, z, col, ch) in enumerate(((-0.2, -0.55, 0.06, "#e8463c", "A"), (0.02, -0.6, 0.06, "#3f9be0", "B"),
                                             (-0.09, -0.58, 0.18, "#f2c230", "C"))):
        b = assign(box("blk", (0.12, 0.12, 0.12), (x, y, z), bevel=0.008), mat("blk" + ch, C(col), 0.45))
        b.rotation_euler = (0, 0, R(12 * (i - 1)))
        o.append(b)
        t = text3d(ch, (x, y - 0.062, z), 0.08, "#ffffff", emit=0.6, extrude=0.003, rot=(R(90), 0, R(12 * (i - 1))), name="blkt")
        o.append(t)
    # nightstand + lamp
    o.append(assign(box("nstand", (0.4, 0.4, 0.45), (-0.95, 0.15, 0.225), bevel=0.01), mat("kbedw", C("#e8c27a"), 0.5)))
    o.append(assign(cyl("lampb", 0.05, 0.25, (-0.95, 0.15, 0.575)), mat("lampb", C("#ffffff"), 0.4)))
    o.append(assign(cyl("lamps", 0.13, 0.16, (-0.95, 0.15, 0.76)), mat("lamps", C("#ffd98a"), 0.6, emit=2.0)))
    # rug
    o.append(assign(cyl("rug", 0.55, 0.01, (0.0, -0.5, 0.005), verts=64), mat("rug", C("#c46aa8"), 0.9)))
    return group("bedroom", o, loc)


# ---------------------------------------------------------------- poses
def reach_pose(u, press=0.0, side="L"):
    """reach toward the control panel with the left arm (u 0..1), press = small poke"""
    s = 1 if side == "L" else -1
    d = rest_arms()
    ua = blend({"upperarm01__L": (2, 0, -33)}, {"upperarm01__L": (55 + 5 * press, 20, 10)}, u)["upperarm01__L"]
    la = blend({"lowerarm01__L": (-32, 0, -6)}, {"lowerarm01__L": (-15 + 12 * press, 0, 0)}, u)["lowerarm01__L"]
    d["upperarm01__L"] = ua
    d["lowerarm01__L"] = la
    # index finger out, others curled while reaching
    for i in (3, 4, 5):
        d[f"finger{i}-1__L"] = (lerp(d[f"finger{i}-1__L"][0], 80, u), 0, 0)
        d[f"finger{i}-2__L"] = (lerp(d[f"finger{i}-2__L"][0], 90, u), 0, 0)
    for j in (1, 2, 3):
        d[f"finger2-{j}__L"] = (lerp(d[f"finger2-{j}__L"][0], 4, u), 0, 0)
    d["spine03"] = (0, 0, 8 * u)
    return d


def walk_in(t, t0, t1):
    """tiny two-step shuffle: returns (progress 0..1, leg pose)"""
    u = span(t, t0, t1)
    ph = math.sin(u * 2 * math.pi) * (1 - u ** 4)
    legs = {"upperleg01__L": (-14 * max(ph, 0), 0, 0), "lowerleg01__L": (22 * max(ph, 0), 0, 0),
            "upperleg01__R": (-14 * max(-ph, 0), 0, 0), "lowerleg01__R": (22 * max(-ph, 0), 0, 0)}
    return ease(u), legs


# ---------------------------------------------------------------- the shot
def lift_setup(scale, samples):
    K.base_setup(scale, samples)
    sun((-2.5, -3.0, 4), 4.0, (1, 0.94, 0.86), 3)
    area((2.5, -3.0, 2.2), (0, 0, 1.2), 140, 2.5)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    catcher = bpy.context.object
    catcher.is_shadow_catcher = True
    cy = bpy.context.scene.cycles
    cy.adaptive_threshold = 0.03
    cy.blur_glossy = 1.0          # filter glossy: less noise from the brushed steel
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.glossy_bounces = 2
    cy.diffuse_bounces = 2
    cy.transmission_bounces = 4
    return catcher


class Lift:
    """everything in one scene; parts are switched per time"""

    def __init__(self, extras=()):
        self.extras = extras

    def build(self):
        self.catcher = lift_setup(*self.rs)
        self.cab = Cabin("A")
        self.h, self.body, self.rig = P.person("mark")
        self.rig.location = (MARK_AT[0], MARK_AT[1], FL)
        # light that reaches the sets from the doorway side
        bpy.ops.object.light_add(type="AREA", location=(0, -0.5, 2.7))
        self.outl = bpy.context.object
        self.outl.data.energy = 260
        self.outl.data.size = 1.6
        self.outl.rotation_euler = (R(-50), 0, 0)
        self.outl.visible_camera = False
        self.sets = {}
        if "sets" in self.extras:
            self.sets["office"] = office((0, -1.9, 0))
            self.sets["bedroom"] = bedroom((0.05, -1.95, 0))
            self.dh, self.dbody, self.drig = P.person("dad")
            self.mh, self.mbody, self.mrig = P.person("mom")
            self.drig.location = (-0.33, -1.45, 0)
            self.mrig.location = (0.16, -1.55, 0)
            for r in (self.drig, self.mrig):
                r.rotation_euler = (0, 0, R(180))
            self.drig.rotation_euler = (0, 0, R(180 - 8))
            self.mrig.rotation_euler = (0, 0, R(180 + 10))
        if "clone" in self.extras:
            self.cab2 = Cabin("B", loc=(0, -3.3, 0), rot_z=R(180))
            self.cab2.set_doors(1.0)
            self.cab2.set_disp("-13")
            self.h2, self.body2, self.rig2 = P.person("mark")
        self.txt = text3d("PART 2?", (0, -0.3, 2.95), 0.32, PCOL, emit=PEMIT, name="part2")
        self.txt.hide_render = True

    def show_set(self, which):
        for k, (root, objs) in self.sets.items():
            for o in objs:
                o.hide_render = k != which
        if "sets" in self.extras:
            on = which == "parents"
            for r in (self.drig, self.mrig):
                for o in [r] + list(r.children_recursive):
                    o.hide_render = not on

    def mark(self, t, extra=None, face=None, rot=0.0, loc=None):
        r = self.rig
        for o in [r] + list(r.children_recursive):
            o.hide_render = False
        d = merge(rest_arms(), idle(t, 0.8))
        if extra:
            d.update(extra)
        self.h.pose(r, **d)
        r.rotation_euler = (0, 0, R(rot))
        if loc is not None:
            r.location = loc
        f = dict(eyeBlink_=blink(t, 3))
        if face:
            f.update(face)
        self.h.face_all(self.body, **f)

    # ------------------------------------------------------------------
    def frame(self, t, cam):
        cab = self.cab
        self.catcher.hide_render = False
        self.txt.hide_render = True
        self.cab.root.location = (0, 0, 0)
        cab.set_light(1.0)
        if self.sets:
            self.show_set(None)
        if t < 3.0:
            return self.intro(t, cam)
        if t < 6.3:
            return self.panel(t, cam)
        if t < 18.5:
            return self.floors(t, cam)
        if t < 20.3:
            return self.reaction(t, cam)
        if t < 23.2:
            return self.panic(t, cam)
        if t < 30.9:
            return self.thirteen(t, cam)
        if t < 33.6:
            return self.scream(t, cam)
        return self.end(t, cam)

    # 0 - 3.0  Mark steps in and reaches for the lobby button (seen from outside, doors open)
    def intro(self, t, cam):
        self.cab.set_doors(1.0)
        self.cab.set_disp("7")
        p, legs = walk_in(t, 0.0, 0.9)
        u = ease(span(t, 1.5, 2.3))
        y = lerp(MARK_AT[1] - 0.35, MARK_AT[1], p)
        self.mark(t, merge(reach_pose(u), legs), face=dict(mouthSmile_=0.15, eyeLookOutLeft=0.4 * u, eyeLookInRight=0.4 * u),
                  rot=32 * u, loc=(MARK_AT[0], y, FL))
        cam.set(keys(t, [(0, (0.08, -2.5, 1.45)), (3.0, (0.12, -2.2, 1.45))]), (0.12, 0.6, 1.22), lens=30, fstop=11, t=t)

    # 3.0 - 6.3  panel close-up: the buttons vanish, only DOWN is left
    def panel(self, t, cam):
        cab = self.cab
        cab.set_doors(1.0)
        for i, (b, tx, p) in enumerate(cab.buttons):
            ti = 3.15 + i * 0.2
            k = 1 - ease(span(t, ti, ti + 0.22))
            for o in (b, tx):
                o.hide_render = k <= 0.001
                o.scale = (1, max(k, 0.001), max(k, 0.001))
        glow = ease(span(t, 5.65, 5.85))
        set_emit(cab.down_m, 0.0)
        cab.down_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = C("#ff5a4a")
        set_emit(cab.down_m, 2.5 * glow)
        # Mark's hand comes in to press DOWN at 5.7
        self.mark(t, rot=32)
        for o in [self.rig] + list(self.rig.children_recursive):
            o.hide_render = True  # only the panel in this close-up
        px, py, pz = PANEL
        tgt = Vector((px, py, pz - 0.02))
        cam.set(tgt + Vector((-0.42 + 0.06 * span(t, 3.0, 6.3), -0.12, 0.03)), tgt, lens=35, fstop=4, t=t, shake=0.001)

    def restore_buttons(self):
        for b, tx, p in self.cab.buttons:
            for o in (b, tx):
                o.hide_render = True  # they are gone for the rest of the story
        set_emit(self.cab.down_m, 2.5)

    # 6.3 - 18.5  over the shoulder: -1 office, -5 bedroom, -9 parents
    def floors(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        disp = "-1" if t < 11.96 else ("-5" if t < 16.34 else "-9")
        cab.set_disp(disp)
        if t < 11.96:
            o = ease(span(t, 8.0, 8.6)) * (1 - ease(span(t, 10.95, 11.5)))
            self.show_set("office")
        elif t < 16.34:
            o = ease(span(t, 12.3, 12.9)) * (1 - ease(span(t, 15.75, 16.25)))
            self.show_set("bedroom")
        else:
            o = ease(span(t, 16.75, 17.4))
            self.show_set("parents")
            self.parents(t)
        cab.set_doors(o)
        # small drop jolt when a new floor arrives
        jolt = sum(math.exp(-((t - ta) / 0.12) ** 2) * math.sin((t - ta) * 40) for ta in (6.4, 11.96, 16.34))
        look = {"head": (-4, 0, 0), "neck01": (-3, 0, 0)}
        self.mark(t, look, face=dict(eyeWide_=0.2), rot=0, loc=(MARK_AT[0], MARK_AT[1], FL))
        pos = Vector((0.5, 1.42, 1.72 + 0.006 * jolt)) + Vector((-0.04, -0.1, 0)) * span(t, 6.3, 18.5)
        cam.set(pos, (-0.06, -0.6, 1.28), lens=22, fstop=11, t=t, shake=0.003)

    def parents(self, t):
        wave = ease(span(t, 17.6, 18.0))
        w = math.sin((t - 17.6) * 2 * math.pi * 1.6) * wave
        d = rest_arms()
        self.dh.pose(self.drig, **merge(d, idle(t + 1.3, 0.6)))
        self.dh.face_all(self.dbody, mouthSmile_=0.55, cheekSquint_=0.3, eyeBlink_=blink(t, 5))
        dm = merge(rest_arms(), {"head": (0, 0, 8 * wave), "neck01": (0, 0, 4 * wave)})  # warm head tilt, hands down
        self.mh.pose(self.mrig, **merge(dm, idle(t + 2.1, 0.6)))
        self.mh.face_all(self.mbody, mouthSmile_=0.6, cheekSquint_=0.35, eyeBlink_=blink(t, 6))

    # 18.5 - 20.3  his face: they are so young
    def reaction(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        cab.set_doors(1.0)
        cab.set_disp("-9")
        u = ease(span(t, 18.5, 19.2))
        self.mark(t, {"head": (-2, 0, 0)}, face=dict(eyeWide_=0.55 * u, browInnerUp=0.9 * u, mouthClose=0.0, jawOpen=0.12 * u,
                                                    mouthFrown_=0.3 * u, eyeSquint_=0.0), loc=(MARK_AT[0], MARK_AT[1], FL))
        hp = K.head_pt(self.rig)
        tgt = hp + Vector((0, 0, 0.0))
        cam.set(tgt + Vector((-0.08, -1.25 + 0.15 * span(t, 18.5, 20.3), -0.04)), tgt, lens=50, fstop=4, t=t)

    # 20.3 - 23.2  he presses every button; nothing works; lights flicker
    def panic(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        cab.set_doors(0.0)
        cab.set_disp("-9" if t < 22.6 else "-1?")
        cab.set_disp("-9")
        hit = abs(math.sin((t - 20.4) * 2 * math.pi * 1.6))
        u = ease(span(t, 20.35, 20.7))
        fl = 1.0
        if t > 21.95:
            rnd = random.Random(int(t * 12))
            fl = 0.25 + 0.75 * (rnd.random() > 0.45)
        cab.set_light(fl)
        set_emit(cab.down_m, 2.5 * fl)
        self.mark(t, reach_pose(u, press=hit * u), face=dict(browInnerUp=0.8, eyeWide_=0.6, jawOpen=0.15, mouthStretch_=0.3,
                                                             browDown_=0.0), rot=42 * u, loc=(MARK_AT[0], MARK_AT[1], FL))
        cam.set(keys(t, [(20.3, (-0.5, 0.1, 1.75)), (23.2, (-0.45, 0.2, 1.72))]), (0.32, 0.62, 1.38), lens=22, fstop=11, t=t,
                shake=0.006 if t > 21.95 else 0.003)

    # 23.2 - 30.9  -13: the doors open slowly ... and there is Mark, stepping into an elevator
    def thirteen(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        cab.set_disp("-13")
        cab.set_doors(ease(span(t, 24.6, 26.3)))
        self.mark(t, {"head": (-3, 0, 0)}, face=dict(eyeWide_=0.6), rot=0, loc=(MARK_AT[0], MARK_AT[1], FL))
        # the other Mark, in the other elevator, doing exactly what Mark did at the start
        tt = t - 26.6  # 0 at "there was Mark"
        p, legs = walk_in(tt, 0.0, 0.9)
        u = ease(span(tt, 2.6, 3.4))
        r2 = self.rig2
        d = merge(rest_arms(), idle(t + 0.7, 0.8))
        d.update(merge(reach_pose(u), legs))
        self.h2.pose(r2, **d)
        self.h2.face_all(self.body2, eyeBlink_=blink(t, 9), mouthSmile_=0.15)
        # cabin B is rotated 180 deg at y=-3.3: local (x, y) -> world (-x, -3.3 - y)
        ly = lerp(MARK_AT[1] - 0.35, MARK_AT[1], p)
        r2.location = (-MARK_AT[0], -3.3 - ly, FL)
        r2.rotation_euler = (0, 0, R(180 + 32 * u))
        push = ease(span(t, 26.3, 30.9))
        pos = Vector((0.46, 1.4, 1.7)) + Vector((-0.2, -0.45, -0.06)) * push
        # late sidestep so Mark's own head never hides the other Mark reaching for the button
        pos += Vector((OFFX, 0.0, 0.0)) * ease(span(t, 28.8, 30.3))
        tgt = Vector((-0.06, -0.6, 1.28)).lerp(Vector((-0.2, -3.3 - MARK_AT[1], 1.35)), push)
        cam.set(pos, tgt, lens=lerp(22, 48, push), fstop=11, t=t, shake=0.002)

    # 30.9 - 33.6  he tries to scream, the doors close in front of him
    def scream(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        cab.set_disp("-13")
        cab.set_doors(1 - ease(span(t, 32.35, 33.45)))
        u = ease(span(t, 30.9, 31.35))
        self.mark(t, {"head": (6 * u, 0, 0)}, face=dict(jawOpen=0.75 * u, eyeWide_=1.0 * u, browInnerUp=1.0 * u, browOuterUp_=0.7 * u,
                                                       mouthStretch_=0.45 * u, mouthFunnel=0.15 * u), loc=(MARK_AT[0], MARK_AT[1], FL))
        hp = K.head_pt(self.rig)
        tgt = hp + Vector((0, 0, -0.08))
        cam.set(tgt + Vector((-0.1, -1.5 + 0.25 * ease(span(t, 30.9, 33.6)), -0.02)), tgt, lens=45, fstop=8, t=t,
                shake=0.004)

    # 33.6 - END  the closed elevator keeps going down... PART 2?
    def end(self, t, cam):
        cab = self.cab
        self.restore_buttons()
        cab.set_doors(1.0 * 0)
        n = 13 + int(max(0.0, t - 33.6) / 0.3)
        cab.set_disp(f"-{n}")
        self.catcher.hide_render = True
        cab.root.location = (0, 0, -0.9 * ease(span(t, 33.9, END)))
        self.mark(t, loc=(MARK_AT[0], MARK_AT[1], FL - 0.9 * ease(span(t, 33.9, END))))
        pop(self.txt, t, 34.55)
        self.txt.location = (0, -0.3, 2.85 + 0.02 * math.sin(t * 3))
        cam.set(keys(t, [(33.6, (0.0, -4.0, 1.75)), (END, (0.0, -4.4, 1.8))]), (0, 0, 1.45), lens=32, fstop=11, t=t)


BASE, SETS, CLONE = Lift(), Lift(("sets",)), Lift(("clone",))
PCOL = os.environ.get('ELEV_PCOL', '#e8231a')
PEMIT = float(os.environ.get('ELEV_PEMIT', '0.6'))
OFFX = float(os.environ.get('ELEV_OFFX', '0.16'))
SHOTS = [(0.0, 6.3, BASE), (6.3, 20.3, SETS), (20.3, 23.2, BASE), (23.2, 30.9, CLONE), (30.9, END + 0.1, BASE)]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 1.0
    samples = int(rest[1]) if len(rest) > 1 else 48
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
        shot.frame(t, cam)
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
