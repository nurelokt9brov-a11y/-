"""City crowd drawn in the hero's style: MakeHuman bodies with cel colours, round sphere heads with
the same simple face, painted hair, Freestyle ink. A few templates are built once, then every crowd
member is a linked copy (shared meshes, own pose) so 100+ people stay cheap."""
import os, math, random
import bpy
from PIL import Image, ImageDraw
import hero3 as H
import world as W

TMP = W.TMP

SPECS = [  # gender, clothes, top/bottom/shoe colours, skin, hair colour, hair style
    dict(g=1.0, clothes=("elvs_crude_t-shirt_male", "cortu_cargo_pants", "shoes02"), cols=("#5d7a4f", "#3a3f4a", "#2a2a2e"), skin="#f1d9c4", hair="#2b2320", st="short"),
    dict(g=0.0, clothes=("joepal_crude_t-shirt_female", "toigo_wool_pants", "toigo_flats"), cols=("#c0504a", "#2f3550", "#4a3a34"), skin="#f5e2d2", hair="#6b3f24", st="bob"),
    dict(g=1.0, clothes=("toigo_fisherman_sweater", "toigo_wool_pants", "shoes03"), cols=("#d9b54a", "#4a4f5c", "#e8e8ea"), skin="#c89270", hair="#1d1a1a", st="short"),
    dict(g=0.0, clothes=("toigo_fisherman_sweater", "toigo_harem_pants", "toigo_ballet_flats"), cols=("#6f8fae", "#3b3640", "#2a2a2e"), skin="#e9c8a8", hair="#d9b46a", st="bun"),
    dict(g=1.0, clothes=("elvs_crude_t-shirt_male", "toigo_wool_pants", "toigo_ankle_boots_male"), cols=("#7c5a3e", "#2f2f35", "#2a2a2e"), skin="#8a5a3c", hair="#151313", st="bald"),
    dict(g=0.0, clothes=("toigo_basic_tucked_t-shirt", "cortu_cargo_pants", "shoes02"), cols=("#4f8c7a", "#30353f", "#e8e8ea"), skin="#7d5238", hair="#151313", st="bun"),
    dict(g=1.0, clothes=("toigo_fisherman_sweater", "cortu_cargo_pants", "shoes01"), cols=("#9a9aa2", "#2c3448", "#2a2a2e"), skin="#f0d3b8", hair="#9b9ba0", st="short"),
    dict(g=0.0, clothes=("joepal_crude_t-shirt_female", "toigo_harem_pants", "toigo_flats"), cols=("#c98fb0", "#444a5e", "#2a2a2e"), skin="#d8a882", hair="#3b2418", st="bob"),
]


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def face_tex(i, sp):
    """the hero's calm face, re-skinned, with hair painted on the sphere"""
    path = os.path.join(TMP, "cit_face%d.png" % i)
    if os.path.exists(path):
        return path
    im = Image.open(H.face_png()).convert("RGB")
    skin = _hex(sp["skin"])
    px = im.load()
    base = (245, 236, 232)
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if abs(p[0] - base[0]) < 6 and abs(p[1] - base[1]) < 6 and abs(p[2] - base[2]) < 6:
                px[x, y] = skin
    d = ImageDraw.Draw(im)
    if sp["st"] != "bald":
        hc = _hex(sp["hair"])
        FW, FH = im.size
        top = {"short": 0.31, "bob": 0.33, "bun": 0.33}[sp["st"]] * FH
        d.rectangle([0, 0, FW, top], fill=hc)
        # soft hairline wave over the forehead (front is at u = 0.25)
        for k in range(24):
            x0 = FW * (0.25 - 0.2 + 0.4 * k / 24)
            d.ellipse([x0 - 30, top - 26, x0 + 30, top + 18], fill=hc)
        back = {"short": 0.42, "bob": 0.62, "bun": 0.45}[sp["st"]] * FH
        # sides and back of the head (u 0.4 .. 1.1, wrapping)
        for x0, x1 in ((FW * 0.42, FW), (0, FW * 0.08)):
            d.rectangle([x0, 0, x1, back], fill=hc)
        if sp["st"] == "bob":  # side hair down to the jaw, around the face
            d.rectangle([FW * 0.36, 0, FW * 0.42, FH * 0.58], fill=hc)
            d.rectangle([FW * 0.08, 0, FW * 0.14, FH * 0.58], fill=hc)
    im.save(path)
    return path


def template(i, sp, col):
    """build one citizen with the Hero builder, then re-dress it"""
    import human
    orig = human.make_person
    human.make_person = lambda **kw: orig(**{**kw, "gender": sp["g"], "clothes": sp["clothes"], "subdiv": 0,
                                             "height": 0.45 + 0.4 * ((i * 37) % 10) / 10, "weight": 0.3 + 0.08 * (i % 4)})
    before = set(bpy.data.objects)
    try:
        h = H.Hero()
    finally:
        human.make_person = orig
    new = [o for o in bpy.data.objects if o not in before]
    # no headband: that is only the hero's
    for o in list(new):
        if o.type == "MESH" and o.parent is h.head:
            new.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    top, bot, shoe = sp["cols"]
    for o in new:
        if o.type != "MESH":
            continue
        n = o.name.lower()
        if o is h.body or o is h.neck:
            o.data.materials.clear()
            o.data.materials.append(H.cel("cskin%d" % i, sp["skin"], _shade(sp["skin"])))
        elif o is h.head:
            o.data.materials.clear()
            o.data.materials.append(H.cel("cface%d" % i, "#ffffff", "#e3dae2", img=face_tex(i, sp), at=0.16))
        else:
            c = shoe if any(k in n for k in ("shoe", "flat", "boot")) else bot if any(k in n for k in ("pant", "trouser", "jean")) else top
            o.data.materials.clear()
            o.data.materials.append(H.cel("ccl%d_%s" % (i, o.name[:12]), c, _shade(c)))
    if sp["st"] == "bun":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
        b = bpy.context.object
        b.data.materials.append(H.cel("cbun%d" % i, sp["hair"], _shade(sp["hair"])))
        b.parent = h.head
        b.location = (0, 0.78, 0.55)
        b.scale = (0.36, 0.3, 0.32)
        new.append(b)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    meshes = [o for o in new if o.type == "MESH"]
    ratio = float(os.environ.get("CROWD_DECIM", "0.2"))
    for o in meshes:
        if o is h.head or o is h.neck or len(o.data.vertices) < 3000:
            continue
        _decimate(o, ratio)
    for o in (h.head,):  # 64x32 sphere is overkill for a crowd head
        _decimate(o, 0.35)
    return dict(rig=h.rig, meshes=meshes, h=h)


def _decimate(o, ratio):
    """bake shape keys + subsurf-free mesh down to a fraction of its faces; weights survive the collapse"""
    vl = bpy.context.view_layer
    for x in vl.objects:
        x.select_set(False)
    vl.objects.active = o
    o.select_set(True)
    if o.data.shape_keys:
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    for m in list(o.modifiers):
        if m.type in ("SUBSURF", "MULTIRES"):
            o.modifiers.remove(m)
    d = o.modifiers.new("dec", "DECIMATE")
    d.ratio = ratio
    while o.modifiers[0] != d:
        bpy.ops.object.modifier_move_up(modifier=d.name)
    n0 = len(o.data.vertices)
    bpy.ops.object.modifier_apply(modifier=d.name)
    print("DECIM", o.name, n0, len(o.data.vertices))


def _shade(hx):
    r, g, b = _hex(hx)
    return "#%02x%02x%02x" % (int(r * 0.72), int(g * 0.7), int(b * 0.8))


def instance(tpl, col, name):
    """linked copy: own rig object (own pose), meshes share data"""
    rig = tpl["rig"].copy()
    rig.name = name
    col.objects.link(rig)
    for o in tpl["meshes"]:
        c = o.copy()
        col.objects.link(c)
        if o.parent is tpl["rig"]:
            c.parent = rig
        elif o.parent is not None and o.parent.type == "MESH":
            pass  # re-parented below (bun on the head)
        for m in c.modifiers:
            if m.type == "ARMATURE" and m.object is tpl["rig"]:
                m.object = rig
        c["_src"] = o.name
    # bun follows its own head copy
    kids = [o for o in col.objects if o.get("_src") and o.parent is not None and o.parent.type == "MESH"]
    heads = {o["_src"]: o for o in col.objects if o.get("_src") and o.parent is rig}
    for k in kids:
        if k.parent.name in heads:
            k.parent = heads[k.parent.name]
    for o in col.objects:
        if o.get("_src"):
            del o["_src"]
    return rig


def build_crowd(n, avoid=None, seed=3, n_tpl=8):
    col = bpy.data.collections.new("crowd")
    hull = os.environ.get("CROWDINK", "fs") == "hull"
    if hull:  # inverted-hull ink: far cheaper than Freestyle on 100+ bodies
        bpy.context.scene.collection.children.link(col)
    else:
        bpy.data.collections["hero"].children.link(col)
    tpls = [template(i, SPECS[i % len(SPECS)], col) for i in range(n_tpl)]
    if hull:
        for tp in tpls:
            for o in tp["meshes"]:
                H.outline(o, 0.012 if o is tp["h"].head else 0.008)
    rnd = random.Random(seed)
    out = []
    for k, tp in enumerate(tpls):
        out.append(_member(tp["rig"], rnd, avoid, k))
    for i in range(n - len(tpls)):
        tp = tpls[i % len(tpls)]
        out.append(_member(instance(tp, col, "cit%d" % i), rnd, avoid, i))
    return out


def _member(rig, rnd, avoid, i):
    x = rnd.uniform(-7.0, 7.0)
    y = rnd.uniform(-6, 125)
    if avoid and abs(x - avoid[0]) < 0.9 and avoid[1] - 3 < y < avoid[2] + 3:
        x += 1.8 if x > avoid[0] else -1.8
    return dict(rig=rig, x=x, y=y, dir=rnd.choice((-1, 1)), sp=rnd.uniform(0.95, 1.45), ph=rnd.uniform(0, 6.28),
                face=rnd.uniform(-25, 25), idle=rnd.random() < 0.12, sc=rnd.uniform(0.94, 1.06))


def set_ink(on):
    """Freestyle ink on the crowd only when the camera is close enough for lines to read"""
    col = bpy.data.collections.get("crowd")
    hero_col = bpy.data.collections["hero"]
    if col is None or os.environ.get("CROWDINK", "fs") == "hull":
        return
    sc = bpy.context.scene
    inside = col.name in hero_col.children
    if on and not inside:
        sc.collection.children.unlink(col)
        hero_col.children.link(col)
    elif not on and inside:
        hero_col.children.unlink(col)
        sc.collection.children.link(col)
    W.ink_exclude()


def cull(cam_obj, maxd=140.0):
    """hide crowd members behind the camera or far away (EEVEE on CPU pays for every vertex)"""
    import mathutils
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    col = bpy.data.collections.get("crowd")
    if col is None:
        return
    bpy.context.view_layer.update()  # rigs and camera were just moved this frame
    cp = cam_obj.matrix_world.translation
    for o in col.objects:
        if o.type != "ARMATURE":
            continue
        p = o.matrix_world.translation + mathutils.Vector((0, 0, 1.0))
        v = world_to_camera_view(sc, cam_obj, p)
        vis = v.z > -1.0 and -0.25 < v.x < 1.25 and -0.6 < v.y < 1.6 and (p - cp).length < maxd
        for c in o.children_recursive:
            c.hide_render = not vis
