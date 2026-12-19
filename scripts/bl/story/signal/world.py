"""The Signal Beyond the Wall - realistic 3D world + the flat 2D hero (ink lines only on the hero).
16:9 1920x1080, 30 fps (user spec). Shared helpers for all chapters.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import hero3 as H  # noqa: E402  (also sets the other sys.path entries)
import bpy, bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

R = math.radians
FPS = 24
TMP = os.environ.get("STORY_TMP", "/tmp/story_tex")


def C(h, a=1.0):
    return H.hexc(h, a)


# ------------------------------------------------------------------ render setup
def setup(scale=0.5, taa=16):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H.setup(scale)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = int(scale * 100)
    sc.render.fps = FPS
    sc.eevee.taa_render_samples = taa
    sc.render.line_thickness = 4.0 * scale * 1.0
    # Standard transform keeps the hero's flat sheet colours exact (his cel shaders are emission);
    # the world gets its realism from PBR materials, practical lights and haze
    sc.view_settings.view_transform = "Standard"
    try:
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = False
    except Exception:
        pass
    hero_col = bpy.data.collections.new("hero")
    sc.collection.children.link(hero_col)
    ls = sc.view_layers[0].freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = hero_col
    ls.collection_negation = "INCLUSIVE"   # ink ONLY on the hero: the world stays realistic
    return hero_col


def make_hero(hero_col):
    before = set(bpy.data.objects)
    hero = H.Hero()
    for o in bpy.data.objects:
        if o not in before:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            hero_col.objects.link(o)
    return hero


# ------------------------------------------------------------------ materials
def pbr(name, c1, c2=None, rough=0.7, metal=0.0, scale=4.0, bump=0.15, rough_var=0.25, emit=None, emit_str=0.0):
    """principled material with noise colour variation, roughness breakup and bump: reads as a real surface"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[0].color = C(c1)
    ramp.color_ramp.elements[1].color = C(c2 or c1)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.0, rough - rough_var)
    mr.inputs["To Max"].default_value = min(1.0, rough + rough_var)
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    L.new(mr.outputs["Result"], b.inputs["Roughness"])
    if bump:
        nz2 = N.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = scale * 9
        nz2.inputs["Detail"].default_value = 10.0
        L.new(tc.outputs["Object"], nz2.inputs["Vector"])
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        L.new(nz2.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = C(emit)
        b.inputs["Emission Strength"].default_value = emit_str
    return m


def emis(name, color, strength=5.0, img=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = C(color) if isinstance(color, str) else color
    em.inputs[1].default_value = strength
    if img:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(img, check_existing=True)
        nt.links.new(tx.outputs["Color"], em.inputs[0])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def windows_mat(name, seed=0, lit=0.3, warm="#ffcf8f", cool="#a8c8ff", base="#23262d", bay=2.4, floor=3.4):
    """tower facade at real scale: concrete bands + glass windows (bay x floor metres), a random share lit.
    Facade coords = (x + y, z) so both side orientations of a box get a proper grid."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sp.inputs[0])
    u = N.new("ShaderNodeMath")
    u.operation = "ADD"
    L.new(sp.outputs["X"], u.inputs[0])
    L.new(sp.outputs["Y"], u.inputs[1])
    def cell(src, size):
        dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = size
        L.new(src, dv.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(dv.outputs[0], fr.inputs[0])
        fl = N.new("ShaderNodeMath"); fl.operation = "FLOOR"; L.new(dv.outputs[0], fl.inputs[0])
        return fr.outputs[0], fl.outputs[0]
    fu, iu = cell(u.outputs[0], bay)
    fv, iv = cell(sp.outputs["Z"], floor)
    def band(f, lo, hi):
        a = N.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo; L.new(f, a.inputs[0])
        c = N.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = hi; L.new(f, c.inputs[0])
        m_ = N.new("ShaderNodeMath"); m_.operation = "MULTIPLY"; L.new(a.outputs[0], m_.inputs[0]); L.new(c.outputs[0], m_.inputs[1])
        return m_.outputs[0]
    win = N.new("ShaderNodeMath"); win.operation = "MULTIPLY"
    L.new(band(fu, 0.12, 0.88), win.inputs[0]); L.new(band(fv, 0.28, 0.92), win.inputs[1])
    cmb = N.new("ShaderNodeCombineXYZ")
    L.new(iu, cmb.inputs[0]); L.new(iv, cmb.inputs[1]); cmb.inputs[2].default_value = seed * 3.17
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"
    L.new(cmb.outputs[0], wn.inputs["Vector"])
    on = N.new("ShaderNodeMath"); on.operation = "LESS_THAN"; on.inputs[1].default_value = lit
    L.new(wn.outputs["Value"], on.inputs[0])
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    L.new(win.outputs[0], em.inputs[0]); L.new(on.outputs[0], em.inputs[1])
    # brightness varies per window (curtains, lamps)
    wn2 = N.new("ShaderNodeTexWhiteNoise"); wn2.noise_dimensions = "3D"
    off = N.new("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (7.1, 3.3, 1.9)
    L.new(cmb.outputs[0], off.inputs[0]); L.new(off.outputs[0], wn2.inputs["Vector"])
    br = N.new("ShaderNodeMapRange"); br.inputs["To Min"].default_value = 0.6; br.inputs["To Max"].default_value = 2.6
    L.new(wn2.outputs["Value"], br.inputs["Value"])
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"
    L.new(em.outputs[0], st.inputs[0]); L.new(br.outputs["Result"], st.inputs[1])
    L.new(st.outputs[0], b.inputs["Emission Strength"])
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs["A"].default_value = C(cool); col.inputs["B"].default_value = C(warm)
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.3
    L.new(wn2.outputs["Value"], gt.inputs[0]); L.new(gt.outputs[0], col.inputs["Factor"])
    L.new(col.outputs["Result"], b.inputs["Emission Color"])
    # glass vs concrete
    bc = N.new("ShaderNodeMix"); bc.data_type = "RGBA"
    bc.inputs["A"].default_value = C(base); bc.inputs["B"].default_value = C("#0c0f15")
    L.new(win.outputs[0], bc.inputs["Factor"]); L.new(bc.outputs["Result"], b.inputs["Base Color"])
    rg = N.new("ShaderNodeMapRange"); rg.inputs["To Min"].default_value = 0.8; rg.inputs["To Max"].default_value = 0.08
    L.new(win.outputs[0], rg.inputs["Value"]); L.new(rg.outputs["Result"], b.inputs["Roughness"])
    mt = N.new("ShaderNodeMapRange"); mt.inputs["To Min"].default_value = 0.0; mt.inputs["To Max"].default_value = 0.6
    L.new(win.outputs[0], mt.inputs["Value"]); L.new(mt.outputs["Result"], b.inputs["Metallic"])
    return m


# ------------------------------------------------------------------ geometry helpers
def box(name, size, loc, mat=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new("bev", "BEVEL")
        bm.width = bevel
        bm.segments = 2
    if mat:
        o.data.materials.append(mat)
    return o


def cyl(name, r, depth, loc, mat=None, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def light(kind, loc, energy, color=(1, 1, 1), size=0.5, rot=None, target=None):
    d = bpy.data.lights.new(kind + "L", kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
    elif kind in ("POINT", "SPOT"):
        d.shadow_soft_size = size
    o = bpy.data.objects.new(kind + "L", d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    elif rot:
        o.rotation_euler = rot
    return o


def world_sky(top="#0b1226", horizon="#2a3557", strength=1.0, haze=0.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord")
    sepz = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sepz.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = C(horizon)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = C(top)
    L.new(sepz.outputs["Z"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    if haze:
        vol = N.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = haze
        vol.inputs["Color"].default_value = C(horizon)
        L.new(vol.outputs[0], N["World Output"].inputs["Volume"])
    return w


def text_png(lines, path, size=(1024, 256), fg=(255, 80, 60), bg=(5, 8, 12), font=64, glow=True):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", font)
    hh = font * 1.25
    y0 = (size[1] - hh * len(lines)) / 2
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        d.text(((size[0] - w) / 2, y0 + i * hh), ln, font=f, fill=fg)
    if glow:
        g = im.filter(ImageFilter.GaussianBlur(6))
        im = Image.blend(im, g, 0.35)
        im = Image.eval(im, lambda v: min(255, int(v * 1.25)))
    # scanlines
    d = ImageDraw.Draw(im)
    for y in range(0, size[1], 4):
        d.line([(0, y), (size[0], y)], fill=tuple(int(c * 0.82) for c in bg))
    im.save(path)
    return path


def panel(name, w, h, loc, mat, face="-Y", rot_z=0.0):
    """flat image panel with clean 0-1 UVs, facing -Y (toward a camera at negative y) or +X"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    if face == "-Y":
        o.rotation_euler = (R(90), 0, rot_z)
    elif face == "+X":
        o.rotation_euler = (R(90), 0, R(90) + rot_z)
    o.data.materials.append(mat)
    return o


def night_city_png(path, size=(1400, 800), seed=4):
    """painted view through a window: towers with lit windows and the colossal wall with red lights"""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = size
    im = Image.new("RGB", size)
    d = ImageDraw.Draw(im)
    for y in range(h):
        u = y / h
        d.line([(0, y), (w, y)], fill=(int(8 + 22 * u), int(12 + 26 * u), int(28 + 40 * u)))
    # the wall across the horizon
    wy = int(h * 0.30)
    d.rectangle([0, wy, w, h], fill=(38, 40, 48))
    for x in range(0, w, 70):
        d.rectangle([x, wy - 4, x + 18, h], fill=(46, 48, 56))
        d.ellipse([x + 4, wy - 10, x + 14, wy], fill=(255, 50, 30))
    rnd = random.Random(seed)
    for layer, (shade, top) in enumerate(((20, 0.38), (14, 0.25), (9, 0.12))):
        x = -20
        while x < w:
            bw = rnd.randint(50, 130)
            by = int(h * (top + rnd.uniform(0, 0.25)))
            d.rectangle([x, by, x + bw, h], fill=(shade, shade + 2, shade + 8))
            for wy2 in range(by + 8, h, 14):
                for wx in range(x + 6, x + bw - 6, 12):
                    if rnd.random() < 0.28:
                        c = (255, 214, 150) if rnd.random() < 0.7 else (170, 200, 255)
                        k = 0.45 + 0.25 * layer
                        d.rectangle([wx, wy2, wx + 5, wy2 + 7], fill=tuple(int(v * k) for v in c))
            x += bw + rnd.randint(2, 12)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(2.5)), 0.5)
    im.save(path)
    return path


def tint_hero(hero_col):
    """insert a multiply tint before every hero emission so scene light colours the flat 2D hero.
    returns a setter: set_tint((r, g, b))"""
    nodes = []
    seen = set()
    for o in hero_col.objects:
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if not m or m.name in seen or not m.use_nodes:
                continue
            seen.add(m.name)
            nt = m.node_tree
            for em in [n for n in nt.nodes if n.type == "EMISSION"]:
                inp = em.inputs["Color"]
                if not inp.is_linked:
                    continue
                src = inp.links[0].from_socket
                mx = nt.nodes.new("ShaderNodeMix")
                mx.data_type = "RGBA"
                mx.blend_type = "MULTIPLY"
                mx.inputs["Factor"].default_value = 1.0
                nt.links.new(src, mx.inputs["A"])
                nt.links.new(mx.outputs["Result"], inp)
                nodes.append(mx)

    def set_tint(rgb):
        for mx in nodes:
            mx.inputs["B"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    set_tint((1, 1, 1))
    return set_tint


def mist_comp():
    """depth fog in the compositor (a world volume in EEVEE absorbs all sunlight). returns set_mist(color, start, depth, amount)"""
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    amt = N.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    L.new(rl.outputs["Mist"], amt.inputs[0])
    L.new(amt.outputs[0], mx.inputs["Factor"])
    L.new(rl.outputs["Image"], mx.inputs["A"])
    out = N.new("NodeGroupOutput")
    L.new(mx.outputs["Result"], out.inputs[0])

    def set_mist(color, start, depth, amount=1.0):
        ms = sc.world.mist_settings
        ms.start, ms.depth, ms.falloff = start, depth, "QUADRATIC"
        mx.inputs["B"].default_value = C(color) if isinstance(color, str) else color
        amt.inputs[1].default_value = amount
    return set_mist


def split_ink():
    """Freestyle only sees what is in its view layer and builds a view map of ALL that geometry, which blows
    up memory with scanned props. Render the ink on its own view layer holding just the hero collection and
    lay the lines over the main image in the compositor."""
    sc = bpy.context.scene
    main = sc.view_layers[0]
    wc = bpy.data.collections.get("world") or bpy.data.collections.new("world")
    if wc.name not in sc.collection.children:
        sc.collection.children.link(wc)
    for o in list(sc.collection.objects):
        wc.objects.link(o)
        sc.collection.objects.unlink(o)
    ls0 = main.freestyle_settings.linesets[0]
    ink = sc.view_layers.get("ink") or sc.view_layers.new("ink")
    main.use_freestyle = False
    ink.use_freestyle = True
    ink.freestyle_settings.as_render_pass = True
    ink.freestyle_settings.crease_angle = main.freestyle_settings.crease_angle
    ls = ink.freestyle_settings.linesets[0] if ink.freestyle_settings.linesets else ink.freestyle_settings.linesets.new("ink")
    for k in ("select_by_visibility", "select_by_edge_types", "select_silhouette", "select_border", "select_crease",
              "select_by_collection", "collection_negation"):
        setattr(ls, k, getattr(ls0, k))
    ls.collection = ls0.collection
    ls.linestyle = ls0.linestyle
    ink.samples = 1
    ink_exclude()
    ng = sc.compositing_node_group
    N, L = ng.nodes, ng.links
    out = next(n for n in N if n.type == "GROUP_OUTPUT")
    last = out.inputs[0].links[0].from_socket
    rl = N.new("CompositorNodeRLayers")
    rl.layer = "ink"
    ao = N.new("CompositorNodeAlphaOver")
    print("ALPHAOVER", [i.name for i in ao.inputs])
    ins = [i for i in ao.inputs if i.type == "RGBA"]
    L.new(last, ins[0])
    L.new(rl.outputs["Freestyle"], ins[1])
    L.new(ao.outputs[0], out.inputs[0])


def ink_exclude():
    """in the ink layer keep only the hero collection (and whatever is parented under it)"""
    sc = bpy.context.scene
    ink = sc.view_layers.get("ink")
    if not ink:
        return
    for lc in ink.layer_collection.children:
        lc.exclude = lc.collection.name != "hero"
