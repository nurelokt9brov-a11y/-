"""Shared Blender toolkit for the 'What if every lie made you shorter' short.

Toon characters (wide painted-face head, cylinder torso, thin black IK limbs, ball hands),
materials, props and helpers. Everything is posed procedurally per frame (no keyframes):
shots call Char.pose(...) then render a still.
"""
import math, os
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from PIL import Image, ImageDraw

INK = (0.03, 0.025, 0.035, 1)
TMP = os.environ.get("LIE_TMP", "/tmp/lie_tex")
os.makedirs(TMP, exist_ok=True)


# ---------------- small math ----------------
def V(*a):
    return Vector(a[0] if len(a) == 1 else a)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def eout(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back(t, s=1.7):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def span(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def keys(t, ks):
    """piecewise eased interpolation over [(time, value), ...] (values: float / tuple / Vector)"""
    if t <= ks[0][0]:
        return _v(ks[0][1])
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
            return _v(v0) * (1 - u) + _v(v1) * u if not isinstance(v0, (int, float)) else v0 + (v1 - v0) * u
    return _v(ks[-1][1])


def _v(x):
    return x if isinstance(x, (int, float)) else Vector(x)


# ---------------- materials ----------------
_MATS = {}


def mat(name, color, rough=0.6, sheen=0.0, emit=0.0, tex=None):
    key = (name,)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = color
        b.inputs["Emission Strength"].default_value = emit
    if tex:
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = tex if isinstance(tex, bpy.types.Image) else bpy.data.images.load(tex)
        im.interpolation = "Cubic"
        nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    _MATS[key] = m
    return m


def tex_node(m):
    return next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")


def C(hexs, a=1.0):
    """hex -> linear rgba"""
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


def assign(o, m, sub=0, smooth=True, lines=True):
    o.data.materials.clear()
    o.data.materials.append(m)
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = sub
        s.render_levels = sub
    if smooth and hasattr(o.data, "polygons"):
        for p in o.data.polygons:
            p.use_smooth = True
    if not lines:
        o["nolines"] = 1
    return o


# ---------------- primitives (mesh baked at given location; origin at world 0) ----------------
def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o


def box(name, size, loc, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 3
    return o


def cyl(name, r, depth, loc, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    return o


def unit_tube(name, r, verts=16):
    """cylinder of length 1 along +Z with origin at its base: place with set_tube"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1, vertices=verts, location=(0, 0, 0.5))
    o = bpy.context.object
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    o.rotation_mode = "QUATERNION"
    return o


def set_tube(o, a, b):
    a, b = Vector(a), Vector(b)
    d = b - a
    o.location = a
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()) if d.length > 1e-6 else Quaternion()
    o.scale = (1, 1, max(d.length, 1e-4))


def parent(child, par):
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.collection.objects.link(e)
    return e


def plane_img(name, w, h, img_path, loc, rot=(math.pi / 2, 0, 0), emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    m = mat(name, (1, 1, 1, 1), 0.7, tex=img_path)
    if emit:
        b = m.node_tree.nodes["Principled BSDF"]
        nt = m.node_tree
        nt.links.new(tex_node(m).outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    assign(o, m, smooth=False)
    return o


def ik2(a, b, l1, l2, pole):
    """two-bone IK: returns the middle joint between a and b bending toward pole"""
    a, b, pole = Vector(a), Vector(b), Vector(pole)
    d = b - a
    dist = min(d.length, (l1 + l2) * 0.999)
    dist = max(dist, abs(l1 - l2) + 1e-3)
    dirv = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    p = pole - dirv * pole.dot(dirv)
    p = p.normalized() if p.length > 1e-6 else Vector((1, 0, 0))
    return a + dirv * x + p * h


# ---------------- painted faces ----------------
FW, FH = 2048, 1024
SKIN = (255, 244, 228)
_FACES = {}


def face_img(eyes="half", brows="flat", mouth="flat", skin=SKIN, extra=None, look=0.0):
    """Paint a face texture. Front of the UV sphere is u=0.25.
    eyes: half | open | wide | closed | happy | squint | angry
    brows: flat | sly | raised | angry | sad | none
    mouth: flat | smirk | smile | grin | open | o | frown | talk | wavy | tiny"""
    key = (eyes, brows, mouth, skin, extra, round(look, 2))
    if key in _FACES:
        return _FACES[key]
    S = 2  # supersample
    im = Image.new("RGB", (FW * S, FH * S), skin)
    d = ImageDraw.Draw(im)
    cx, cy = FW * 0.25 * S, FH * 0.555 * S
    ink = (22, 18, 26)
    k = S
    lx = look * 22 * k
    for s in (-1, 1):
        ex, ey = cx + s * 100 * k, cy - 10 * k
        rx, ry = 30 * k, 38 * k
        if eyes in ("half", "open", "wide", "angry", "squint"):
            if eyes == "wide":
                rx, ry = 34 * k, 46 * k
            cut = {"half": 0.35, "open": -2, "wide": -2, "angry": 0.1, "squint": 0.5}[eyes]
            m = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(m)
            md.ellipse([ex + lx - rx, ey - ry, ex + lx + rx, ey + ry], fill=255)
            if cut > -1:
                if eyes == "angry":  # slanted lid: inner side lower
                    md.polygon([(ex - rx * 2, ey - ry * 2), (ex + rx * 2, ey - ry * 2), (ex + rx * 2, ey - ry * (0.1 + 0.5 * s)), (ex - rx * 2, ey - ry * (0.1 - 0.5 * s))], fill=0)
                else:
                    md.rectangle([0, 0, im.size[0], ey - ry * cut], fill=0)
            im.paste(ink, (0, 0), m)
            if eyes in ("half", "squint"):
                d.line([(ex - rx * 1.45, ey - ry * (cut - 0.05)), (ex, ey - ry * (cut + 0.07)), (ex + rx * 1.45, ey - ry * (cut - 0.05))], fill=ink, width=16 * k, joint="curve")
            if eyes in ("open", "wide"):
                hr = 9 * k
                d.ellipse([ex + lx - rx * 0.35 - hr, ey - ry * 0.4 - hr, ex + lx - rx * 0.35 + hr, ey - ry * 0.4 + hr], fill=(255, 255, 255))
        elif eyes == "closed":
            d.arc([ex - rx * 1.3, ey - ry * 0.6, ex + rx * 1.3, ey + ry * 0.9], 200, 340, fill=ink, width=15 * k)
        elif eyes == "happy":
            d.arc([ex - rx * 1.2, ey - ry * 0.2, ex + rx * 1.2, ey + ry * 1.4], 200, 340, fill=ink, width=17 * k)
        # brows
        by = ey - 102 * k
        w = 30 * k
        if brows == "flat":
            d.line([(ex - 60 * k, by + 6 * k), (ex, by - 4 * k), (ex + 60 * k, by + 4 * k)], fill=ink, width=w, joint="curve")
        elif brows == "sly":
            lift = 22 * k if s > 0 else 0
            d.line([(ex - 62 * k, by + 10 * k - (8 * k if s < 0 else lift)), (ex, by - 10 * k - lift), (ex + 62 * k, by + 4 * k - lift * 0.6)], fill=ink, width=w, joint="curve")
        elif brows == "raised":
            d.line([(ex - 60 * k, by - 10 * k), (ex, by - 34 * k), (ex + 60 * k, by - 14 * k)], fill=ink, width=w, joint="curve")
        elif brows == "angry":
            d.line([(ex - s * 62 * k, by - 18 * k), (ex + s * 62 * k, by + 26 * k)], fill=ink, width=w + 4 * k)
        elif brows == "sad":
            d.line([(ex - s * 62 * k, by + 12 * k), (ex + s * 62 * k, by - 22 * k)], fill=ink, width=w)
    # mouth
    my = cy + 82 * k
    if mouth == "flat":
        d.line([(cx - 34 * k, my), (cx + 34 * k, my)], fill=ink, width=14 * k)
    elif mouth == "smirk":
        d.arc([cx - 46 * k, my - 40 * k, cx + 62 * k, my + 40 * k], 20, 150, fill=ink, width=14 * k)
    elif mouth == "tiny":
        d.line([(cx - 14 * k, my + 4 * k), (cx + 18 * k, my - 4 * k)], fill=ink, width=13 * k)
    elif mouth == "smile":
        d.arc([cx - 70 * k, my - 60 * k, cx + 70 * k, my + 36 * k], 15, 165, fill=ink, width=15 * k)
    elif mouth == "frown":
        d.arc([cx - 52 * k, my - 4 * k, cx + 52 * k, my + 60 * k], 200, 340, fill=ink, width=14 * k)
    elif mouth == "wavy":
        pts = [(cx - 60 * k + i * 15 * k, my + (8 * k if i % 2 else -8 * k)) for i in range(9)]
        d.line(pts, fill=ink, width=12 * k, joint="curve")
    elif mouth in ("grin", "open", "o", "talk"):
        if mouth == "grin":
            box_ = [cx - 82 * k, my - 30 * k, cx + 82 * k, my + 50 * k]
            d.chord(box_, 0, 180, fill=ink)
            d.rectangle([cx - 70 * k, my - 30 * k + 0, cx + 70 * k, my - 6 * k], fill=(255, 255, 255))
            d.chord(box_, 0, 180, outline=ink, width=12 * k)
            d.line([(cx - 82 * k, my + 10 * k), (cx + 82 * k, my + 10 * k)], fill=ink, width=12 * k)
            for i in range(-3, 4):
                d.line([(cx + i * 22 * k, my - 30 * k), (cx + i * 22 * k, my - 6 * k)], fill=ink, width=5 * k)
        else:
            rx, ry = {"open": (42, 30), "o": (24, 32), "talk": (34, 20)}[mouth]
            d.ellipse([cx - rx * k, my - ry * k + 6 * k, cx + rx * k, my + ry * k + 6 * k], fill=ink)
            d.ellipse([cx - rx * 0.6 * k, my + ry * 0.35 * k + 6 * k, cx + rx * 0.6 * k, my + ry * k + 4 * k], fill=(200, 80, 80))
    if extra == "sweat":
        sx, sy = cx + 190 * k, cy - 120 * k
        d.ellipse([sx - 18 * k, sy, sx + 18 * k, sy + 44 * k], fill=(150, 205, 255), outline=ink, width=6 * k)
        d.polygon([(sx - 15 * k, sy + 14 * k), (sx, sy - 22 * k), (sx + 15 * k, sy + 14 * k)], fill=(150, 205, 255))
    if extra == "blush":
        for s in (-1, 1):
            bx = cx + s * 160 * k
            d.ellipse([bx - 40 * k, cy + 26 * k, bx + 40 * k, cy + 56 * k], fill=(255, 190, 180))
    if extra == "mustache":
        d.chord([cx - 90 * k, my - 52 * k, cx + 90 * k, my + 4 * k], 180, 360, fill=(60, 40, 30))
    im = im.resize((FW, FH), Image.LANCZOS)
    path = os.path.join(TMP, "face_%s.png" % "_".join(str(x) for x in key).replace(" ", "").replace("(", "").replace(")", "").replace(",", "-"))
    im.save(path)
    img = bpy.data.images.load(path)
    _FACES[key] = img
    return img


# ---------------- character ----------------
class Char:
    """A posable toon person. Local frame: feet on z=0, facing -Y."""

    def __init__(self, name, shirt="#f2efe6", vest=None, tie="#e07020", tie_stripes=False, hair="#2e160a",
                 hairstyle="short", pants=None, body_r=0.175, body_h=0.5, skin=SKIN, dress=None, buttons=True,
                 face=None):
        self.name = name
        self.skin = skin
        self.root = empty(name)
        self.objs = []
        self.body_r = body_r
        hip = 0.72
        self.hip = hip
        top = hip + body_h
        self.shoulder_z = top - 0.08
        self.sh_x = body_r - 0.005
        m_shirt = mat(name + "shirt", C(shirt), 0.75, sheen=0.3)
        m_ink = mat("ink", INK, 0.45)
        # torso: rounded cylinder (or flared dress)
        if dress:
            bpy.ops.mesh.primitive_cone_add(radius1=body_r * 1.55, radius2=body_r * 0.85, depth=body_h + 0.12, vertices=40, location=(0, 0, hip - 0.06 + (body_h + 0.12) / 2))
            body = bpy.context.object
            bm = bmesh.new()
            bm.from_mesh(body.data)
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_length() < 0.2 and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4 and e.verts[0].co.z > hip], offset=0.06, segments=4, affect="EDGES")
            bm.to_mesh(body.data)
            bm.free()
            assign(body, mat(name + "dress", C(dress), 0.75, sheen=0.3), sub=1)
        else:
            bpy.ops.mesh.primitive_cylinder_add(radius=body_r, depth=body_h, vertices=32, location=(0, 0, hip + body_h / 2))
            body = bpy.context.object
            bm = bmesh.new()
            bm.from_mesh(body.data)
            caps = [e for e in bm.edges if len(e.link_faces) == 2 and any(abs(f.normal.z) > 0.9 for f in e.link_faces)]
            bmesh.ops.bevel(bm, geom=caps, offset=min(0.07, body_r * 0.4), segments=4, affect="EDGES")
            bm.to_mesh(body.data)
            bm.free()
            assign(body, m_shirt, sub=1)
        self.body = body
        self._own(body)
        if vest and not dress:
            bpy.ops.mesh.primitive_cylinder_add(radius=body_r + 0.007, depth=body_h - 0.06, vertices=48, location=(0, 0, hip + body_h / 2 - 0.01), end_fill_type="NOTHING")
            v = bpy.context.object
            bm = bmesh.new()
            bm.from_mesh(v.data)
            zb = -(body_h - 0.06) / 2
            kill = [q for q in bm.verts if q.co.y < -body_r * 0.6 and abs(q.co.x) < 0.045 + (q.co.z - zb) * 0.12]
            bmesh.ops.delete(bm, geom=kill, context="VERTS")
            bm.to_mesh(v.data)
            bm.free()
            so = v.modifiers.new("thick", "SOLIDIFY")
            so.thickness = 0.012
            assign(v, mat(name + "vest", C(vest), 0.7, sheen=0.4), sub=1)
            self._own(v)
            if buttons:
                for i in range(3):
                    b = sphere("btn", 0.011, (0.052, -body_r - 0.006, hip + 0.1 + i * 0.09))
                    assign(b, mat("button", C("#d8b860"), 0.3), lines=False)
                    self._own(b)
        if tie and not dress:
            bm = bmesh.new()
            pts = [(-0.022, top - 0.04), (0.022, top - 0.04), (0.03, top - 0.3), (0, top - 0.35), (-0.03, top - 0.3)]
            vs = [bm.verts.new((x, -body_r - 0.003, z)) for x, z in pts]
            bm.faces.new(vs)
            me = bpy.data.meshes.new("tie")
            bm.to_mesh(me)
            t = bpy.data.objects.new("tie", me)
            bpy.context.collection.objects.link(t)
            so = t.modifiers.new("thick", "SOLIDIFY")
            so.thickness = 0.008
            assign(t, mat(name + "tie", C(tie), 0.5))
            self._own(t)
        if not dress:
            for s in (-1, 1):
                bm = bmesh.new()
                vs = [bm.verts.new((x, -body_r + 0.01 + abs(x) * 0.25, z)) for x, z in [(s * 0.01, top), (s * 0.1, top), (s * 0.035, top - 0.08)]]
                bm.faces.new(vs)
                me = bpy.data.meshes.new("collar")
                bm.to_mesh(me)
                c = bpy.data.objects.new("collar", me)
                bpy.context.collection.objects.link(c)
                so = c.modifiers.new("thick", "SOLIDIFY")
                so.thickness = 0.01
                assign(c, m_shirt)
                self._own(c)
        # neck + head on a pivot
        self.neck_z = top
        self.head_pivot = empty(name + "_head", (0, 0, top))
        parent(self.head_pivot, self.root)
        neck = unit_tube("neck", 0.028)
        set_tube(neck, (0, 0, top - 0.05), (0, 0, top + 0.1))
        assign(neck, m_ink, lines=False)
        self._own(neck)
        hz = top + 0.25
        self.head_z = hz
        head = sphere("head", 0.25, (0, 0, hz), scale=(1.06, 1.0, 0.94), seg=48, rings=24)
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
        self.face_mat = mat(name + "face", (1, 1, 1, 1), 0.55, tex=face or face_img(skin=skin))
        assign(head, self.face_mat, sub=1)
        parent(head, self.head_pivot)
        self.head = head
        self._hair(hairstyle, hair, hz)
        # limbs (dynamic)
        self.limbs = {}
        for side in ("L", "R"):
            for part, r in (("ua", 0.013), ("fa", 0.013), ("th", 0.014), ("sh", 0.014)):
                t = unit_tube(name + part + side, r, 12)
                assign(t, m_ink, lines=True)
                parent(t, self.root)
                self.limbs[part + side] = t
            for part, r, sc in (("el", 0.013, (1, 1, 1)), ("kn", 0.014, (1, 1, 1)), ("hand", 0.038, (1, 1, 1)), ("foot", 0.042, (1.0, 1.6, 0.7))):
                j = sphere(name + part + side, r, (0, 0, 0), scale=sc, seg=20, rings=10)
                assign(j, m_ink, lines=(part in ("hand", "foot")))
                parent(j, self.root)
                self.limbs[part + side] = j
        if pants:
            pass
        self.state = {}
        self.pose(0)

    def _own(self, o):
        parent(o, self.root)
        self.objs.append(o)

    def _hair(self, style, color, hz):
        if style == "bald":
            return
        m = mat(self.name + "hair", C(color), 0.6)
        if style == "pomp":  # tall silly pompadour
            h = sphere("pomp", 0.16, (0.02, -0.06, hz + 0.27), scale=(1.5, 1.3, 1.25), seg=32, rings=16)
            bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
            assign(h, m, sub=1)
            parent(h, self.head_pivot)
        r = 0.258
        hair = sphere("hair", r, (0, 0.004, hz + 0.008), scale=(1.06, 1.0, 0.94), seg=48, rings=24)
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
        bm = bmesh.new()
        bm.from_mesh(hair.data)

        def keep(v):
            x, y, z = v.co.x, v.co.y, v.co.z - hz
            h = math.hypot(x, y) + 1e-6
            front = max(0.0, -y) / h
            if style == "long":
                lim = -0.3 + front ** 0.8 * 0.38
                return z > lim and not (front > 0.55 and z < 0.09)
            if style == "side":  # bald top, hair ring at sides/back
                return -0.08 < z < 0.08 and front < 0.5
            lim = 0.07 + front ** 1.5 * 0.1 - (0.025 if x < -0.04 else 0) * front
            return z > lim

        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v)], context="VERTS")
        bm.to_mesh(hair.data)
        bm.free()
        so = hair.modifiers.new("thick", "SOLIDIFY")
        so.thickness = 0.02
        assign(hair, m, sub=1)
        parent(hair, self.head_pivot)
        if style == "long":  # hair falls to the shoulders at the back
            back_ = sphere("hairback", 0.23, (0, 0.06, hz - 0.2), scale=(1.15, 0.8, 1.0), seg=32, rings=16)
            bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
            assign(back_, m, sub=1)
            parent(back_, self.head_pivot)

    def set_face(self, **kw):
        img = face_img(skin=self.skin, **kw)
        tex_node(self.face_mat).image = img

    def pose(self, t, loc=(0, 0, 0), rot=0.0, scale=1.0, squash=1.0, lean=0.0, head=(0, 0, 0),
             handL=None, handR=None, footL=None, footR=None, bob=0.0):
        """loc/rot place the character; hands/feet given in local space (None = rest).
        head = (pitch, yaw, roll) radians. squash scales Z vs XY (volume-ish preserving)."""
        r = self.root
        r.location = Vector(loc) + Vector((0, 0, bob))
        r.rotation_euler = (lean, 0, rot)
        sq = squash
        r.scale = (scale / math.sqrt(sq), scale / math.sqrt(sq), scale * sq)
        hp = self.head_pivot
        hp.rotation_euler = head
        hip = self.hip
        for s, side in ((-1, "L"), (1, "R")):
            sh = Vector((s * self.sh_x, 0, self.shoulder_z))
            hand = Vector((s * (self.sh_x + 0.07), -0.04, self.shoulder_z - 0.5)) if (handL if s < 0 else handR) is None else Vector(handL if s < 0 else handR)
            el = ik2(sh, hand, 0.27, 0.26, (s * 1.0, 0.35, -0.6))
            set_tube(self.limbs["ua" + side], sh, el)
            set_tube(self.limbs["fa" + side], el, hand)
            self.limbs["el" + side].location = el
            self.limbs["hand" + side].location = hand
            hp_ = Vector((s * 0.075, 0, hip + 0.04))
            ft = Vector((s * 0.08, -0.0, 0.04)) if (footL if s < 0 else footR) is None else Vector(footL if s < 0 else footR)
            kn = ik2(hp_, ft, 0.37, 0.37, (0, -1, 0))
            set_tube(self.limbs["th" + side], hp_, kn)
            set_tube(self.limbs["sh" + side], kn, ft)
            self.limbs["kn" + side].location = kn
            self.limbs["foot" + side].location = ft + Vector((0, -0.03, -0.005))

    def world(self, local):
        bpy.context.view_layer.update()
        return self.root.matrix_world @ Vector(local)

    def hide(self, h=True):
        for o in [self.root] + list(self.root.children_recursive):
            o.hide_render = h


def talk_mouth(t, words, speaker_windows, base="smile"):
    """open/close the mouth while a speaker's words are playing"""
    for a, b in speaker_windows:
        if a <= t <= b:
            for ws, we, _ in words:
                if ws - 0.02 <= t <= we and a <= ws <= b:
                    ph = (t - ws) * 11
                    return "talk" if math.sin(ph * math.pi) > -0.2 else "open"
            return base
    return base


# ---------------- cat ----------------
def cat_face():
    im = Image.new("RGB", (FW, FH), (235, 150, 70))
    d = ImageDraw.Draw(im)
    cx, cy = FW * 0.25, FH * 0.55
    ink = (22, 18, 26)
    for s in (-1, 1):
        ex = cx + s * 95
        d.ellipse([ex - 28, cy - 70, ex + 28, cy + 10], fill=ink)
        d.ellipse([ex - 14, cy - 58, ex + 2, cy - 42], fill=(255, 255, 255))
        for k in (-1, 0, 1):
            d.line([(cx + s * 70, cy + 70 + k * 12), (cx + s * 230, cy + 50 + k * 34)], fill=ink, width=6)
    d.polygon([(cx - 22, cy + 30), (cx + 22, cy + 30), (cx, cy + 52)], fill=(230, 110, 120))
    d.arc([cx - 40, cy + 40, cx, cy + 80], 0, 160, fill=ink, width=8)
    d.arc([cx, cy + 40, cx + 40, cy + 80], 20, 180, fill=ink, width=8)
    p = os.path.join(TMP, "cat_face.png")
    im.save(p)
    return p


class Cat:
    def __init__(self):
        self.root = empty("cat")
        fur = mat("fur", C("#e8954a"), 0.8, sheen=0.5)
        body = sphere("catbody", 0.13, (0, 0.05, 0.17), scale=(0.9, 1.6, 0.9), seg=32, rings=16)
        assign(body, fur, sub=1)
        parent(body, self.root)
        self.head_pivot = empty("cathead", (0, -0.17, 0.3))
        parent(self.head_pivot, self.root)
        head = sphere("cathead", 0.11, (0, -0.2, 0.33), scale=(1.15, 1.0, 0.95), seg=32, rings=16)
        bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
        assign(head, mat("catface", (1, 1, 1, 1), 0.8, tex=cat_face()), sub=1)
        parent(head, self.head_pivot)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(radius1=0.045, depth=0.08, location=(s * 0.07, -0.2, 0.43), rotation=(0, s * 0.35, 0))
            e = bpy.context.object
            assign(e, fur)
            parent(e, self.head_pivot)
            for fy in (-0.12, 0.18):
                lg = unit_tube("catleg", 0.028)
                set_tube(lg, (s * 0.06, fy, 0.12), (s * 0.06, fy, 0.0))
                assign(lg, fur)
                parent(lg, self.root)
        self.tail = []
        for i in range(6):
            t = unit_tube("tail", 0.022 - i * 0.002)
            assign(t, fur)
            parent(t, self.root)
            self.tail.append(t)

    def pose(self, t, loc, rot=0.0, head=(0, 0, 0), scale=1.0):
        self.root.location = loc
        self.root.rotation_euler = (0, 0, rot)
        self.root.scale = (scale,) * 3
        self.head_pivot.rotation_euler = head
        p = Vector((0, 0.24, 0.2))
        for i, seg in enumerate(self.tail):
            a = 0.5 + i * 0.25 + 0.25 * math.sin(t * 3 + i * 0.7)
            q = p + Vector((0.04 * math.sin(t * 2.2 + i), math.cos(a) * 0.06, math.sin(a) * 0.06 + 0.01))
            set_tube(seg, p, q)
            p = q


# ---------------- pop puff ----------------
class Puff:
    def __init__(self, n=9):
        m = mat("puff", (1, 1, 1, 1), 0.9, emit=0.6)
        self.balls = []
        for i in range(n):
            b = sphere("puff", 1, seg=16, rings=8)
            assign(b, m, sub=1)
            b.hide_render = True
            self.balls.append(b)

    def at(self, t, t0, center, size=0.25):
        u = (t - t0) / 0.45
        for i, b in enumerate(self.balls):
            if u < 0 or u > 1:
                b.hide_render = True
                continue
            b.hide_render = False
            a = i / len(self.balls) * math.tau + 0.3
            rr = size * (0.4 + 0.9 * eout(u))
            b.location = Vector(center) + Vector((math.cos(a) * rr, -0.1, math.sin(a) * rr * 0.8))
            s = size * 0.35 * math.sin(math.pi * min(1, u * 1.15)) + 1e-4
            b.scale = (s, s, s)


# ---------------- scene, lights, camera, render ----------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _FACES.clear()


def world(color=(0.75, 0.82, 0.92), strength=0.6):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = tuple(color) + (1,)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength


def sun(direction_from=(-3, -4, 5), energy=3.2, color=(1.0, 0.95, 0.86), angle=8):
    s = bpy.data.lights.new("sun", "SUN")
    s.energy = energy
    s.color = color
    s.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", s)
    o.rotation_euler = (-Vector(direction_from)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def area(loc, target, energy=120, size=3, color=(1, 1, 1)):
    a = bpy.data.lights.new("area", "AREA")
    a.energy = energy
    a.size = size
    a.color = color
    o = bpy.data.objects.new("area", a)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def point(loc, energy=60, color=(1, 0.8, 0.55), radius=0.15):
    p = bpy.data.lights.new("pt", "POINT")
    p.energy = energy
    p.color = color
    p.shadow_soft_size = radius
    o = bpy.data.objects.new("pt", p)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


class Cam:
    def __init__(self):
        c = bpy.data.cameras.new("cam")
        c.lens = 50
        c.dof.use_dof = True
        c.dof.aperture_fstop = 2.8
        self.cam = c
        self.obj = bpy.data.objects.new("cam", c)
        bpy.context.scene.collection.objects.link(self.obj)
        bpy.context.scene.camera = self.obj

    def set(self, pos, target, lens=50, focus=None, fstop=2.8, t=0.0, shake=0.004):
        pos = Vector(pos) + Vector((math.sin(t * 1.3) * shake, 0, math.sin(t * 1.7 + 1) * shake * 0.7))
        self.obj.location = pos
        self.obj.rotation_euler = (Vector(target) - pos).to_track_quat("-Z", "Y").to_euler()
        self.cam.lens = lens
        self.cam.dof.focus_distance = focus if focus else (Vector(target) - pos).length
        self.cam.dof.aperture_fstop = fstop


def render_setup(scale=0.6667, samples=12):
    scene = bpy.context.scene
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.use_adaptive_sampling = True
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = int(round(scale * 100))
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    r.use_freestyle = True
    r.line_thickness_mode = "ABSOLUTE"
    r.line_thickness = 5.0 * scale
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("lines")
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_external_contour = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = INK[:3]
    ls.linestyle.thickness = 3.0
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"


def render_to(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
