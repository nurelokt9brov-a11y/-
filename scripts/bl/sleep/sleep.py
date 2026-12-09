"""'11 days without sleep' (Randy Gardner, 1964) - realistic teen on the blue background, hour counter clock,
blurry eyes, grumpy, street-sign hallucination, exhausted, brain regions switching off, 14 h sleep, doctor says no.
usage: python3 sleep.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 sleep.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math, random, importlib.util
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
_spec = importlib.util.spec_from_file_location("K", os.path.join(HERE, "..", "knuckle", "shots.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
from lib import lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, cyl, box, Cam, reset, sun, area

FPS = 24
END = 36.6
R = math.radians
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


# ---------------------------------------------------------------- helpers
def blink(t, seed=0, period=2.6):
    rnd = random.Random(seed)
    tb = 0.4 + rnd.random()
    while tb < END:
        if tb <= t < tb + 0.14:
            return 1.0 - abs((t - tb) / 0.07 - 1.0) * 0.6
        tb += period + rnd.random() * 1.6
    return 0.0


def idle(t, amt=1.0):
    b = math.sin(t * 2 * math.pi / 3.6)
    s = math.sin(t * 2 * math.pi / 5.3)
    sw = 1.5 * math.sin(t * 2 * math.pi / 3.6 + 0.5) * amt
    return {"upperarm01__L": (sw, 0, 0), "upperarm01__R": (-sw * 0.8, 0, 0),
            "spine03": (1.2 * b * amt, 0, 1.5 * s * amt), "spine01": (0.8 * b * amt, 0, 0),
            "spine05": (0, 1.2 * s * amt, 0), "neck01": (1.5 * math.sin(t * 1.1) * amt, 0, 2.0 * math.sin(t * 0.7 + 1) * amt),
            "head": (1.5 * math.sin(t * 0.9 + 2) * amt, 1.2 * math.sin(t * 0.6) * amt, 2.5 * math.sin(t * 0.5 + 0.4) * amt)}


def relaxed_fingers(d, sides=("L", "R"), k=1.0):
    for side in sides:
        for i in (2, 3, 4, 5):
            d[f"finger{i}-1__{side}"] = (18 * (0.6 + 0.12 * i) * k, 0, 0)
            d[f"finger{i}-2__{side}"] = (18 * (0.9 + 0.12 * i) * k, 0, 0)
            d[f"finger{i}-3__{side}"] = (18 * 0.6 * k, 0, 0)
        d[f"finger1-2__{side}"] = (7 * k, 0, 0)
    return d


def rest_arms(extra=None):
    d = {"upperarm01__L": (2, 0, -33), "upperarm01__R": (2, 0, 33), "lowerarm01__L": (-32, 0, -6), "lowerarm01__R": (-32, 0, 6)}
    relaxed_fingers(d)
    if extra:
        d.update(extra)
    return d


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = tuple(a + b for a, b in zip(out[k], v)) if k in out else v
    return out


def blend(a, b, u):
    """pose a -> pose b (missing bones count as zero)"""
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, (0, 0, 0)), b.get(k, (0, 0, 0))
        out[k] = tuple(lerp(x, y, u) for x, y in zip(va, vb))
    return out


def text3d(body, loc, size, color="#ffffff", emit=3.0, extrude=0.012, rot=(R(90), 0, 0), name="txt"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = extrude * 0.25
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat("txt_" + color, C(color), 0.35, emit=emit))
    o.visible_shadow = False
    return o


def face_cam(o, cam_obj):
    """keep a text upright and turned to the camera"""
    if not any(c.type == "TRACK_TO" for c in o.constraints):
        c = o.constraints.new("TRACK_TO")
        c.target = cam_obj
        c.track_axis = "TRACK_Z"
        c.up_axis = "UP_Y"


def pop(o, t, t_in, t_out=None, s=1.0):
    """scale-pop in at t_in (overshoot), shrink away at t_out"""
    a = span(t, t_in, t_in + 0.3)
    k = 0.0 if a <= 0 else (eout(a) * (1 + 0.18 * math.sin(math.pi * a)))
    if t_out is not None:
        k *= 1 - ease(span(t, t_out, t_out + 0.25))
    o.hide_render = k <= 0.001
    o.scale = (max(k, 0.001) * s,) * 3
    return k


def fade_mats(objs, tag):
    """insert a transparent mix before every material output on objs; returns setter(alpha)"""
    nodes = []
    done = set()
    for o in objs:
        for sl in o.material_slots:
            m = sl.material
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            outn = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
            if outn is None or not outn.inputs["Surface"].is_linked:
                continue
            src = outn.inputs["Surface"].links[0].from_socket
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(src, mx.inputs[2])
            nt.links.new(mx.outputs[0], outn.inputs["Surface"])
            mx.inputs["Fac"].default_value = 1.0
            nodes.append(mx)

    def setter(a):
        for n in nodes:
            n.inputs["Fac"].default_value = a
        for o in objs:
            o.hide_render = a <= 0.002
    return setter


def scene_setup(scale, samples):
    K.base_setup(scale, samples)
    sun((-2.5, -2.5, 4), 4.6, (1, 0.94, 0.86), 3)
    area((2.5, -2.5, 1.8), (0, 0, 1.1), 120, 2.5)
    area((0.5, 3, 2.2), (0, 0, 1.2), 300, 2, (0.85, 0.92, 1))
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True
    sc = bpy.context.scene
    sc.cycles.adaptive_threshold = 0.02


def _rig_since(before):
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]


def make_randy():
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = human.make_person(gender=1.0, age=0.33, muscle=0.45, weight=0.42, skin="young_caucasian_male", hair="short02",
                             clothes=("namuhekam_male_polo_shirt", "cortu_cargo_pants", "shoes02"), eye_mat="bluegreen")
    rig = _rig_since(before)
    human.tint("polo", (1.25, 0.36, 0.3))
    human.tint("cargo", (0.55, 0.5, 0.42))
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig


def make_other(kind):
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    if kind == "doc":
        body = human.make_person(gender=1.0, age=0.85, skin="old_caucasian_male", hair="short01",
                                 clothes=("male_elegantsuit01", "shoes02"), eye_mat="bluegreen")
        human.gray_hair("short01", mix=0.7)
    else:  # the "person" the sign turns into
        body = human.make_person(gender=1.0, age=0.6, muscle=0.5, weight=0.55, skin="middleage_caucasian_male", hair="short03",
                                 clothes=("male_worksuit01", "shoes01"), eye_mat="brownlight")
    rig = _rig_since(before)
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig


def kids_of(rig):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.parent is rig]


def dark_circles(body, amount=0.0):
    """value node that makes the skin a little paler and greyer (tiredness); returns setter"""
    nodes = []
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
            v = nt.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = amount; v.label = "circles"
            mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
            mul.inputs[7].default_value = (0.9, 0.84, 0.88, 1)  # tired: a little paler / greyer
            nt.links.new(src, mul.inputs[6])
            nt.links.new(v.outputs[0], mul.inputs["Factor"])
            nt.links.new(mul.outputs[2], inp)
            nodes.append((v, None))

    def setter(a):
        for v, _ in nodes:
            v.outputs[0].default_value = a
    return setter


# ---------------------------------------------------------------- props
def clock(loc, r=0.26, face_col="#ffffff", rim_col="#e0433a"):
    """floating wall clock facing -Y; returns (root, minute_hand, hour_hand)"""
    root = bpy.data.objects.new("clock", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    parts = []
    f = cyl("face", r, 0.03, (0, 0, 0), verts=96, rot=(R(90), 0, 0))
    assign(f, mat("clockface", C(face_col), 0.4, emit=0.25))
    parts.append(f)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.11, major_segments=96, minor_segments=24,
                                     location=(0, 0, 0), rotation=(R(90), 0, 0))
    rim = bpy.context.object
    assign(rim, mat("clockrim", C(rim_col), 0.3))
    parts.append(rim)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        big = i % 3 == 0
        tk = box("tick", (0.012 if big else 0.007, 0.01, 0.05 if big else 0.03),
                 (math.sin(a) * r * 0.8, -0.022, math.cos(a) * r * 0.8))
        tk.rotation_euler = (0, a, 0)
        assign(tk, mat("tick", C("#2a2a30"), 0.4))
        parts.append(tk)
    hands = []
    for name, ln, w, col in (("minute", r * 0.78, 0.014, "#2a2a30"), ("hour", r * 0.5, 0.022, "#2a2a30")):
        piv = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = root
        piv.location = (0, -0.03 - (0.006 if name == "minute" else 0), 0)
        h = box(name + "_m", (w, 0.008, ln), (0, 0, ln * 0.42), bevel=0.003)
        assign(h, mat("hand", C(col), 0.4))
        h.parent = piv
        hands.append(piv)
    cap = cyl("cap", 0.02, 0.02, (0, -0.045, 0), verts=24, rot=(R(90), 0, 0))
    assign(cap, mat("clockrim", C(rim_col), 0.3))
    parts.append(cap)
    for p in parts:
        p.parent = root
    for p in root.children_recursive:
        p.visible_shadow = False
    return root, hands[0], hands[1]


def set_clock(minute, hour, hours):
    minute.rotation_euler = (0, R(hours * 360.0), 0)
    hour.rotation_euler = (0, R(hours * 30.0 + 300), 0)


def street_sign(loc):
    root = bpy.data.objects.new("sign", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    pole = cyl("pole", 0.028, 2.18, (0, 0, 1.09), verts=24)
    assign(pole, mat("metal", C("#9aa3ab"), 0.35))
    m = pole.data.materials[0]
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    base = cyl("base", 0.06, 0.05, (0, 0, 0.025), verts=24)
    assign(base, mat("metal", C("#9aa3ab"), 0.35))
    plate = box("plate", (1.0, 0.025, 0.26), (0, -0.045, 2.08), bevel=0.014)
    assign(plate, mat("signgreen", C("#1f7a46"), 0.35))
    border = box("border", (0.95, 0.027, 0.22), (0, -0.045, 2.08), bevel=0.012)
    assign(border, mat("signwhite", C("#f4f4f4"), 0.4, emit=0.3))
    inner = box("inner", (0.92, 0.03, 0.19), (0, -0.045, 2.08), bevel=0.01)
    assign(inner, mat("signgreen", C("#1f7a46"), 0.35))
    tx = text3d("MAIN ST", (0, -0.063, 2.08), 0.13, "#ffffff", emit=1.5, extrude=0.004, name="signtxt")
    objs = [pole, base, plate, border, inner, tx]
    for o in objs:
        o.parent = root
    tx.location = (0, -0.063, 2.08)
    return root, objs


def make_bed():
    objs = []
    frame = box("bedframe", (1.12, 2.2, 0.32), (0, 0, 0.2), bevel=0.02)
    assign(frame, mat("wood", C("#8a5a36"), 0.55))
    head = box("headboard", (1.12, 0.07, 0.95), (0, 1.07, 0.48), bevel=0.025)
    assign(head, mat("wood", C("#8a5a36"), 0.55))
    foot = box("footboard", (1.12, 0.07, 0.6), (0, -1.07, 0.3), bevel=0.025)
    assign(foot, mat("wood", C("#8a5a36"), 0.55))
    mattress = box("mattress", (1.02, 2.05, 0.2), (0, 0, 0.45), bevel=0.06)
    assign(mattress, mat("sheet", C("#f2f0ea"), 0.8, sheen=0.4), sub=1)
    pillow = sphere("pillow", 0.5, (0, 0.8, 0.6), scale=(0.62, 0.34, 0.12), seg=48, rings=24)
    assign(pillow, mat("pillow", C("#ffffff"), 0.85, sheen=0.5), sub=1)
    objs += [frame, head, foot, mattress, pillow]
    return objs


def drape(blocker_objs, x0, x1, y0, y1, top_z, floor_z, res=0.025, gap=0.03, hang=0.12, name="blanket"):
    """a blanket grid laid over blocker_objs (raycast from above, blurred so it drapes); sides hang down"""
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for o in blocker_objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(o.matrix_world)
        trees.append(BVHTree.FromBMesh(bm))
        bm.free()
        bpy.data.meshes.remove(me)
    nx = int((x1 - x0 + 2 * hang) / res) + 1
    ny = int((y1 - y0) / res) + 1
    H = [[top_z] * nx for _ in range(ny)]
    for j in range(ny):
        y = y0 + j * res
        for i in range(nx):
            x = x0 - hang + i * res
            z = top_z
            if x0 <= x <= x1:
                for tr in trees:
                    hit = tr.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
                    if hit[0] is not None:
                        z = max(z, hit[0].z + gap)
            H[j][i] = z
    for _ in range(6):  # relax so it drapes instead of shrink-wrapping
        N = [row[:] for row in H]
        for j in range(ny):
            for i in range(nx):
                acc, n = 0, 0
                for dj in (-1, 0, 1):
                    for di in (-1, 0, 1):
                        jj, ii = j + dj, i + di
                        if 0 <= jj < ny and 0 <= ii < nx:
                            acc += H[jj][ii]
                            n += 1
                N[j][i] = max(acc / n, H[j][i] - 0.015)
        H = N
    verts, faces = [], []
    for j in range(ny):
        y = y0 + j * res
        for i in range(nx):
            x = x0 - hang + i * res
            z = H[j][i]
            if x < x0:
                z = lerp(floor_z, z, ((x - (x0 - hang)) / hang) ** 0.35)
                x = x0 - (x0 - x) * 0.25
            elif x > x1:
                z = lerp(floor_z, z, (((x1 + hang) - x) / hang) ** 0.35)
                x = x1 + (x - x1) * 0.25
            verts.append((x, y, z))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = 0.025
    s.offset = 1
    sd = o.modifiers.new("sub", "SUBSURF")
    sd.levels = sd.render_levels = 1
    for p in me.polygons:
        p.use_smooth = True
    return o


def brain():
    """procedural brain: two folded hemispheres, cerebellum, stem; material with regions that switch off"""
    objs = []
    tex = bpy.data.textures.new("gyri", "MARBLE")
    tex.marble_type = "SHARPER"
    tex.noise_basis_2 = "SIN"
    tex.noise_scale = 0.09
    tex.turbulence = 12.0
    tex.noise_depth = 3
    for sx in (-1, 1):
        h = sphere("hemi", 1.0, (0, 0, 0), scale=(0.44, 0.62, 0.44), seg=320, rings=160)
        for v in h.data.vertices:  # flatten the inner face, flatter bottom
            if v.co.x * sx < -0.0:
                v.co.x *= 0.16
            if v.co.z < -0.15:
                v.co.z = -0.15 + (v.co.z + 0.15) * 0.6
        h.location = (sx * 0.078, 0, 0)
        d = h.modifiers.new("gyri", "DISPLACE")
        d.texture = tex
        d.texture_coords = "OBJECT"
        d.strength = 0.075
        d.mid_level = 0.5
        sd = h.modifiers.new("sub", "SUBSURF")
        sd.levels = sd.render_levels = 1
        objs.append(h)
    cb = sphere("cerebellum", 1.0, (0, 0.38, -0.3), scale=(0.33, 0.2, 0.16), seg=96, rings=48)
    tx2 = bpy.data.textures.new("folia", "WOOD")
    tx2.wood_type = "BANDNOISE"
    tx2.noise_scale = 0.08
    tx2.turbulence = 2.0
    d = cb.modifiers.new("folia", "DISPLACE")
    d.texture = tx2
    d.texture_coords = "OBJECT"
    d.strength = 0.012
    sd = cb.modifiers.new("sub", "SUBSURF")
    sd.levels = sd.render_levels = 1
    objs.append(cb)
    st = cyl("stem", 0.085, 0.42, (0, 0.2, -0.42), verts=32, rot=(R(-22), 0, 0))
    sd = st.modifiers.new("sub", "SUBSURF")
    sd.levels = sd.render_levels = 2
    objs.append(st)
    # material
    m = bpy.data.materials.new("brain")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.42
    p.inputs["Subsurface Weight"].default_value = 0.25
    p.inputs["Subsurface Radius"].default_value = (0.08, 0.03, 0.03)
    p.inputs["Coat Weight"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 4.5
    vor.inputs["Randomness"].default_value = 0.9
    wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 3.0; wn.inputs["Detail"].default_value = 3
    wm = nt.nodes.new("ShaderNodeMix"); wm.data_type = "VECTOR"; wm.inputs["Factor"].default_value = 0.35
    nt.links.new(tc.outputs["Object"], wm.inputs[4]); nt.links.new(wn.outputs["Color"], wm.inputs[5])
    nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
    nt.links.new(wm.outputs[1], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    thr = nt.nodes.new("ShaderNodeValue"); thr.label = "off"; thr.outputs[0].default_value = 0.0
    # off = cell_value < thr  (smoothstep for a soft edge in time)
    cmp = nt.nodes.new("ShaderNodeMapRange")
    cmp.interpolation_type = "SMOOTHSTEP"
    nt.links.new(sep.outputs[0], cmp.inputs["Value"])
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    nt.links.new(thr.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = 0.1
    nt.links.new(sub.outputs[0], cmp.inputs["From Min"])
    nt.links.new(thr.outputs[0], cmp.inputs["From Max"])
    cmp.inputs["To Min"].default_value = 1.0
    cmp.inputs["To Max"].default_value = 0.0
    # cmp: 1 = switched off, 0 = awake
    # groove darkening from the curvature-ish pointiness
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = C("#b0566a")
    ramp.color_ramp.elements[1].position = 0.56
    ramp.color_ramp.elements[1].color = C("#f2a3ad")
    nt.links.new(geo.outputs["Pointiness"], ramp.inputs["Fac"])
    offc = nt.nodes.new("ShaderNodeMix"); offc.data_type = "RGBA"
    offc.inputs[7].default_value = C("#7d8299")
    nt.links.new(cmp.outputs["Result"], offc.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], offc.inputs[6])
    nt.links.new(offc.outputs[2], p.inputs["Base Color"])
    # awake regions glow softly and pulse; off ones don't
    pulse = nt.nodes.new("ShaderNodeValue"); pulse.label = "pulse"; pulse.outputs[0].default_value = 0.35
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(cmp.outputs["Result"], inv.inputs[1])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], em.inputs[0]); nt.links.new(pulse.outputs[0], em.inputs[1])
    p.inputs["Emission Color"].default_value = C("#ff7a8c")
    nt.links.new(em.outputs[0], p.inputs["Emission Strength"])
    for o in objs:
        o.data.materials.append(m)
        for pl in o.data.polygons:
            pl.use_smooth = True
    root = bpy.data.objects.new("brain", None)
    bpy.context.scene.collection.objects.link(root)
    for o in objs:
        o.parent = root
    return root, objs, thr, pulse


# ---------------------------------------------------------------- shots
class Shot:
    built = False


class Randy(Shot):
    """standing Randy on the blue background: intro (clock + 264 h), day 1 eyes, day 3 grumpy, day 11 exhausted, recovered"""

    def build(self):
        scene_setup(*self.rs)
        self.h, self.body, self.rig = make_randy()
        self.rig.rotation_euler = (0, 0, R(-6))
        self.circles = dark_circles(self.body)
        self.h.pose(self.rig, **rest_arms())
        self.hd = K.head_pt(self.rig)
        # intro props
        self.clock, self.mh, self.hh = clock((0.66, 0.25, 1.62))
        self.year = text3d("1964", (0.3, 0.3, 2.05), 0.48, "#ffffff", emit=3.0, name="year")
        self.count = text3d("0 HOURS", (0.66, 0.25, 1.2), 0.14, "#ffffff", emit=3.0, name="count")
        self.days = text3d("11 DAYS", (0.66, 0.25, 1.0), 0.17, "#ffe04a", emit=2.5, name="days")
        # day 3: the word that falls apart
        self.letters = []
        for i, ch in enumerate("WORDS"):
            o = text3d(ch, (0, 0, 0), 0.11, "#ffffff", emit=3.0, name="l" + ch)
            self.letters.append(o)
        self.q = text3d("?", (0, 0, 0), 0.16, "#ffe04a", emit=2.5, name="q")
        # day 11: unfinished sentence + counting backward
        self.sent = text3d("", (0, 0, 0), 0.07, "#ffffff", emit=3.0, name="sent")
        self.nums = [text3d(s, (0, 0, 0), 0.12, "#ffffff", emit=3.0, name="n" + s) for s in ("100", "99", "98", "96?", "...")]
        # recovered sparkles
        self.stars = []
        rnd = random.Random(4)
        for i in range(7):
            s = text3d("+", (0, 0, 0), 0.09, "#fff3a0", emit=4.0, name="star")
            self.stars.append((s, rnd.uniform(0, 6.28), rnd.uniform(0.25, 0.45), rnd.uniform(-0.1, 0.35), rnd.uniform(0, 0.4)))

    def hide_props(self):
        for o in [self.year, self.count, self.days, self.q, self.sent] + self.letters + self.nums + [s[0] for s in self.stars]:
            o.hide_render = True
        self.clock.hide_render = True
        for c in self.clock.children_recursive:
            c.hide_render = True

    def frame(self, t, cam):
        self.hide_props()
        r, h = self.rig, self.h
        hd = self.hd
        if t < 8.5:
            return self.intro(t, cam)
        if t < 11.7:
            return self.day1(t, cam)
        if t < 15.3:
            return self.day3(t, cam)
        if t < 24.5:
            return self.day11(t, cam)
        return self.recovered(t, cam)

    # -- 0 - 8.5
    def intro(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.0)
        h.pose(r, **merge(rest_arms(), idle(t), {"head": (0, 0, -6 * ease(span(t, 3.2, 4.0)) + 6 * ease(span(t, 7.6, 8.3)))}))
        tired = ease(span(t, 5.0, 8.0))
        h.face_all(self.body, mouthSmile_=lerp(0.35, 0.05, tired), eyeWide_=lerp(0.15, 0.35, tired), browInnerUp=0.25 * tired,
                   eyeBlink_=max(blink(t, 1), 0.0), cheekSquint_=lerp(0.2, 0.0, tired))
        pop(self.year, t, 0.15, 3.1)
        k = pop(self.clock, t, 3.0)
        for c in self.clock.children_recursive:
            c.hide_render = k <= 0.001
        hours = 264 * ease(span(t, 4.0, 5.9))
        set_clock(self.mh, self.hh, hours)
        pop(self.count, t, 3.3)
        self.count.data.body = f"{int(round(hours))} HOURS"
        pop(self.days, t, 6.45)
        cam.set(keys(t, [(0, (0.35, -3.5, 1.3)), (8.5, (0.38, -2.9, 1.32))]), (0.3, 0, 1.22), lens=35, fstop=11, t=t)

    # -- 8.5 - 11.7  extreme close-up, the eyes stop focusing
    def day1(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.35)
        u = ease(span(t, 9.9, 10.8))
        h.pose(r, **merge(rest_arms(), idle(t, 0.6)))
        wob = math.sin(t * 5.3) * 0.5 + math.sin(t * 3.1) * 0.5
        h.face_all(self.body, eyeBlink_=max(0.3 * u, blink(t, 2) * 0.9), eyeLookOutLeft=0.35 * u * (0.6 + 0.4 * wob),
                   eyeLookOutRight=0.35 * u * (0.6 - 0.4 * wob), browInnerUp=0.3 * u, eyeSquint_=0.1 * u)
        bpy.context.view_layer.update()
        hp = r.matrix_world @ r.pose.bones["head"].head
        eye = hp + Vector((0.0, -0.09, 0.075))
        pos = eye + Vector((0.0, -0.62 + 0.08 * span(t, 8.5, 11.7), 0.0))
        d = (eye - pos).length
        foc = d + u * (0.07 * math.sin(t * 4.0) + 0.05)
        cam.set(pos, eye, lens=50, focus=foc, fstop=1.6, t=t, shake=0.002)

    # -- 11.7 - 15.3  grumpy, forgets words
    def day3(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.55)
        g = ease(span(t, 12.5, 13.1))
        conf = ease(span(t, 13.9, 14.4))
        fists = merge(K.fist("L", 75 * g), K.fist("R", 75 * g))
        base = rest_arms()
        for k_ in list(base):
            if k_.startswith("finger"):
                base[k_] = tuple(v * (1 - g) for v in base[k_])
        pose = merge(base, fists, idle(t, 0.8), {"spine05": (4 * g, 0, 0), "head": (-5 * g + 4 * conf, 9 * conf, 0),
                                                 "upperarm01__L": (0, 0, 3 * g), "upperarm01__R": (0, 0, -3 * g)})
        h.pose(r, **pose)
        h.face_all(self.body, browDown_=1.0 * g * (1 - 0.5 * conf), browInnerUp=0.5 * conf, mouthFrown_=0.75 * g,
                   noseSneer_=0.6 * g * (1 - conf), mouthPress_=0.6 * g, eyeSquint_=0.5 * g, mouthShrugLower=0.4 * g, mouthPucker=0.25 * conf,
                   eyeBlink_=max(0.15, blink(t, 3)), mouthRollLower=0.15 * conf)
        bpy.context.view_layer.update()
        hp = r.matrix_world @ r.pose.bones["head"].head
        # the word, then it falls apart
        base_p = hp + Vector((-0.02, -0.1, 0.36))
        for i, o in enumerate(self.letters):
            k = pop(o, t, 13.65 + i * 0.06)
            fall = span(t, 14.15 + i * 0.07, 15.0 + i * 0.07)
            rnd = random.Random(i)
            o.location = base_p + Vector((i * 0.085 - 0.17 + fall * rnd.uniform(-0.12, 0.12), 0, -0.9 * fall * fall))
            o.rotation_euler = (R(90) + fall * rnd.uniform(-2, 2), fall * rnd.uniform(-3, 3), 0)
            o.hide_render = k <= 0.001 or fall >= 0.98
        pop(self.q, t, 14.5)
        self.q.location = hp + Vector((0.15, -0.1, 0.2 + 0.02 * math.sin(t * 6)))
        tgt = hp + Vector((0, 0, -0.08))
        tgt = tgt + Vector((0, 0, 0.12))
        cam.set(tgt + Vector((0.12, -1.45, -0.08)) + Vector((0, 0.15, 0)) * span(t, 11.7, 15.3), tgt, lens=45, fstop=8, t=t)

    # -- 20.3 - 24.5  day 11, exhausted
    def day11(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.9)
        sway = math.sin(t * 1.3)
        nod = max(0.0, math.sin((t - 20.3) * 1.6)) ** 3  # head keeps dropping
        pose = merge(rest_arms(), idle(t, 1.5), {"spine05": (9, 0, 2 * sway), "spine03": (4, 0, 0), "neck01": (10 + 12 * nod, 0, 0),
                                                  "head": (8 + 6 * nod, 4 * sway, 0),
                                                  "upperarm01__L": (0, 0, 2), "upperarm01__R": (0, 0, -2),
                                                  "clavicle__L": (0, 0, -5), "clavicle__R": (0, 0, 5)})
        h.pose(r, **pose)
        h.face_all(self.body, eyeBlink_=max(0.55 + 0.25 * nod, blink(t, 5)), jawOpen=0.12 + 0.05 * sway, browInnerUp=0.35,
                   mouthFrown_=0.25, eyeLookDownLeft=0.3, eyeLookDownRight=0.3, mouthLowerDown_=0.1)
        bpy.context.view_layer.update()
        hp = r.matrix_world @ r.pose.bones["head"].head
        # unfinished sentence (typed out, then stops)
        full = "I just wanted to..."
        n = int(len(full) * span(t, 21.35, 22.3))
        self.sent.data.body = full[:max(n, 1)]
        k = pop(self.sent, t, 21.3, 22.55)
        self.sent.location = hp + Vector((0, -0.14, 0.3))
        # counting backward, the numbers drift up and get muddled
        times = (22.75, 23.15, 23.55, 23.95, 24.3)
        for i, (o, ti) in enumerate(zip(self.nums, times)):
            k = pop(o, t, ti, ti + 0.17 if i < 4 else None)
            u = span(t, ti, ti + 0.8)
            o.location = hp + Vector((-0.05 + 0.01 * i, -0.14, 0.24 + 0.1 * u))  # one at a time, centred above head
            o.rotation_euler = (R(90), R(6 * math.sin(t * 3 + i)), 0)
        tgt = hp + Vector((0, 0, 0.04))
        cam.set(tgt + Vector((-0.1, -1.5, 0.0)) + Vector((0.05, 0.25, 0)) * ease(span(t, 20.3, 24.5)), tgt, lens=50, fstop=8, t=t)

    # -- 32.6 - 34.0  fully recovered
    def recovered(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.0)
        u = ease(span(t, 32.7, 33.2))
        up = {"upperarm01__L": (lerp(2, -10, u), 0, lerp(-33, 62, u)), "upperarm01__R": (lerp(2, -10, u), 0, lerp(33, -62, u)),
              "lowerarm01__L": (lerp(-32, -5, u), 0, lerp(-6, 15, u)), "lowerarm01__R": (lerp(-32, -5, u), 0, lerp(6, -15, u))}
        d = rest_arms(up)
        relaxed_fingers(d, k=1 - 0.7 * u)
        h.pose(r, **merge(d, idle(t, 0.6), {"spine05": (-4 * u, 0, 0), "head": (-6 * u, 0, 0)}))
        h.face_all(self.body, mouthSmile_=0.85 * u, cheekSquint_=0.45 * u, eyeWide_=0.2 * u, browInnerUp=0.1,
                   eyeBlink_=blink(t, 7), jawOpen=0.08 * u)
        bpy.context.view_layer.update()
        hp = r.matrix_world @ r.pose.bones["head"].head
        for s, ph, rad, dz, dl in self.stars:
            k = pop(s, t, 32.9 + dl)
            a = ph + t * 1.5
            s.location = hp + Vector((math.cos(a) * rad, -0.05 + math.sin(a) * 0.1, dz + 0.05 * math.sin(t * 4 + ph)))
            s.rotation_euler = (R(90), R(t * 90 + ph * 57), 0)
            s.scale = (max(k, 0.001) * (0.8 + 0.3 * math.sin(t * 9 + ph)),) * 3
        cam.set(keys(t, [(32.6, (0.15, -2.9, 1.25)), (34.0, (0.15, -2.6, 1.3))]), (0.05, 0, 1.2), lens=35, fstop=11, t=t)


class Sign(Shot):
    """day 4: tired Randy waves at a street sign that turns into a man"""

    def build(self):
        scene_setup(*self.rs)
        self.h, self.body, self.rig = make_randy()
        self.circles = dark_circles(self.body)
        self.rig.location = (-0.38, 0, 0)
        self.rig.rotation_euler = (0, 0, R(38))
        self.sign, self.sign_objs = street_sign((0.5, 0.4, 0))
        self.sign_fade = fade_mats(self.sign_objs, "sign")
        self.h2, self.body2, self.rig2 = make_other("man")
        self.rig2.location = (0.5, 0.4, 0)
        self.rig2.rotation_euler = (0, 0, R(-42))
        self.man_objs = kids_of(self.rig2)
        self.man_fade = fade_mats(self.man_objs, "man")

    def frame(self, t, cam):
        r, h = self.rig, self.h
        self.circles(0.7)
        sw = ease(span(t, 18.35, 19.05))  # sign -> man
        wob = math.sin(span(t, 17.9, 19.3) * math.pi)
        self.sign.scale = (1 + 0.02 * wob * math.sin(t * 23), 1, 1 - 0.04 * wob * math.sin(t * 17 + 1))
        self.sign.rotation_euler = (0, R(0.8 * wob * math.sin(t * 11)), 0)
        self.sign.location.x = 0.5 - 0.12 * ease(span(t, 18.13, 18.5))  # keep plate inside frame as camera closes in
        self.sign_fade(1 - sw)
        self.man_fade(sw)
        self.rig2.scale = (1 + 0.05 * wob * math.sin(t * 19), 1, 1 - 0.03 * wob * math.sin(t * 13))
        # the man nods back, friendly
        self.h2.pose(self.rig2, **merge(rest_arms(), idle(t + 3, 0.8), {"head": (5 * ease(span(t, 19.4, 19.8)) * (1 - ease(span(t, 19.9, 20.3))), 0, 0)}))
        self.h2.face_all(self.body2, mouthSmile_=0.4, cheekSquint_=0.2, eyeBlink_=blink(t, 9))
        # Randy: stares, then waves
        wv = ease(span(t, 19.0, 19.35))
        wave = math.sin((t - 19.0) * 2 * math.pi * 2.2) * wv
        arm = {"upperarm01__L": (lerp(2, -8, wv), 0, lerp(-33, 55, wv)), "lowerarm01__L": (lerp(-32, -20, wv), 0, lerp(-6, 60, wv) + 18 * wave)}
        d = rest_arms(arm)
        if wv > 0:
            for i in (2, 3, 4, 5):
                for j in (1, 2, 3):
                    d[f"finger{i}-{j}__L"] = (lerp(d[f"finger{i}-{j}__L"][0], 4, wv), 0, 0)
        look = ease(span(t, 15.4, 16.2))
        h.pose(r, **merge(d, idle(t, 0.9), {"head": (4 - 4 * wv, 0, -10 * look), "neck01": (0, 0, -6 * look), "spine05": (5 * (1 - wv), 0, 0)}))
        sees = ease(span(t, 18.9, 19.3))
        h.face_all(self.body, eyeBlink_=max(0.35 * (1 - sees), blink(t, 6)), eyeWide_=0.35 * sees, browInnerUp=0.3 + 0.3 * sees,
                   mouthSmile_=0.55 * sees, cheekSquint_=0.25 * sees, jawOpen=0.08 + 0.1 * sees,
                   eyeLookOutRight=0.25 * look, eyeLookInLeft=0.25 * look)
        cam.set(keys(t, [(15.3, (0.1, -3.3, 1.3)), (20.3, (0.12, -2.95, 1.32))]), (0.08, 0.2, 1.3), lens=36, fstop=11, t=t)


class Brain(Shot):
    def build(self):
        scene_setup(*self.rs)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.is_shadow_catcher:
                o.hide_render = True
        self.root, self.objs, self.thr, self.pulse = brain()
        self.root.location = (0, 0, 1.4)
        self.zs = []
        rnd = random.Random(11)
        for i in range(9):
            z = text3d("z", (0, 0, 0), 0.26, "#ffffff", emit=3.5, name="z")
            self.zs.append((z, Vector((rnd.uniform(-0.45, 0.45), rnd.uniform(-0.4, 0.2), rnd.uniform(0.1, 0.4))), 25.35 + i * 0.33, rnd.uniform(-1, 1)))

    def frame(self, t, cam):
        self.root.rotation_euler = (R(4), 0, R(-6 + 10 * span(t, 24.5, 28.7)))
        self.thr.outputs[0].default_value = 0.72 * ease(span(t, 25.2, 28.2))
        self.pulse.outputs[0].default_value = 0.25 + 0.2 * (0.5 + 0.5 * math.sin(t * 7))
        for z, off, ti, wob in self.zs:
            k = pop(z, t, ti, ti + 1.1)
            u = span(t, ti, ti + 1.35)
            z.location = Vector(self.root.location) + off + Vector((0.08 * math.sin(t * 3 + wob * 3), -0.2, 0.45 * u))
        tgt = Vector((0, 0, 1.38))
        a = R(-68 + 14 * span(t, 24.5, 28.7))
        pos = tgt + Vector((math.sin(a) * 2.9, -math.cos(a) * 2.9, 0.9))
        for z, off, ti, wob in self.zs:
            face_cam(z, cam.obj)
        cam.set(pos, tgt + Vector((0, 0, 0.12)), lens=45, fstop=11, t=t)


class Bed(Shot):
    """28.7 - 32.6  he finally sleeps: 14 hours"""

    def build(self):
        scene_setup(*self.rs)
        self.h, self.body, self.rig = make_randy()
        self.bed = make_bed()
        self.rig.rotation_euler = (R(-90), 0, 0)
        self.rig.location = (0, -0.8, 0.7)
        pose = merge(rest_arms({"upperarm01__L": (2, 0, -36), "upperarm01__R": (2, 0, 36), "lowerarm01__L": (-44, 0, -4), "lowerarm01__R": (-44, 0, 4)}),
                     {"head": (-10, 0, 10), "neck01": (-6, 0, 0)})
        self.base_pose = pose
        self.h.pose(self.rig, **pose)
        bpy.context.view_layer.update()
        blockers = [o for o in kids_of(self.rig) if o.type == "MESH" and ("polo" in o.name.lower() or "cargo" in o.name.lower()
                                                                          or "shoe" in o.name.lower() or o is self.body)]
        self.blanket = drape(blockers + [self.bed[3]], -0.53, 0.53, -1.02, 0.52, 0.56, 0.36, gap=0.065)
        assign(self.blanket, mat("blanket", C("#3f6fb0"), 0.85, sheen=0.6), smooth=True)
        self.clock, self.mh, self.hh = clock((-0.25, 0.85, 1.45), r=0.2)
        self.count = text3d("0 HOURS", (-0.25, 0.85, 1.14), 0.11, "#ffffff", emit=3.0, name="count")
        self.zs = []
        for i in range(4):
            self.zs.append((text3d("z", (0, 0, 0), 0.09 + 0.02 * i, "#ffffff", emit=3.5, name="z"), 28.85 + i * 0.3))

    def frame(self, t, cam):
        r, h = self.rig, self.h
        br = math.sin(t * 2 * math.pi / 4.2)
        h.pose(r, **merge(self.base_pose, {"spine03": (1.5 * br, 0, 0), "spine01": (1.0 * br, 0, 0)}))
        h.face_all(self.body, eyeBlink_=1.0, jawOpen=0.08 + 0.02 * br, mouthSmile_=0.2, browInnerUp=0.05)
        hours = 14 * ease(span(t, 30.0, 31.9))
        set_clock(self.mh, self.hh, hours)
        k = pop(self.clock, t, 29.6)
        for c in self.clock.children_recursive:
            c.hide_render = k <= 0.001
        pop(self.count, t, 30.0)
        self.count.data.body = f"{int(hours + 0.5)} HOURS"
        cam.set(keys(t, [(28.7, (1.25, -0.25, 1.55)), (32.6, (1.1, -0.05, 1.5))]), (0, 0.55, 0.95), lens=32, fstop=11, t=t)
        bpy.context.view_layer.update()
        hp = r.matrix_world @ r.pose.bones["head"].head
        for i, (z, ti) in enumerate(self.zs):
            kk = pop(z, t, ti, ti + 1.15)
            u = span(t, ti, ti + 1.4)
            z.location = hp + Vector((0.1 + 0.03 * math.sin(t * 4 + i), -0.12 - 0.22 * u, 0.22 + 0.28 * u))
            face_cam(z, cam.obj)
        for o in (self.clock, self.count):  # face the camera
            d = Vector(cam.obj.location) - Vector(o.location)
            o.rotation_euler = (R(90) if o is self.count else 0, 0, math.atan2(d.x, -d.y))


class Doctor(Shot):
    """34.0 - END  doctors still don't recommend it: head shake + finger wag"""

    def build(self):
        scene_setup(*self.rs)
        self.h, self.body, self.rig = make_other("doc")
        self.rig.rotation_euler = (0, 0, R(-8))

    def frame(self, t, cam):
        r, h = self.rig, self.h
        u = ease(span(t, 34.35, 34.8))
        shake = math.sin((t - 34.5) * 2 * math.pi * 1.7) * ease(span(t, 34.5, 34.8)) * (1 - ease(span(t, 36.0, 36.4)))
        wag = math.sin((t - 34.8) * 2 * math.pi * 2.4) * ease(span(t, 34.8, 35.0))
        arm = {"upperarm01__R": (lerp(2, 30, u), 0, lerp(33, 30, u)), "lowerarm01__R": (lerp(-32, 75, u), lerp(0, 40, u), lerp(6, 0, u) + 14 * wag)}
        d = rest_arms(arm)
        # index up, others curled, thumb tucked
        for i in (3, 4, 5):
            d[f"finger{i}-1__R"] = (lerp(d[f"finger{i}-1__R"][0], 85, u), 0, 0)
            d[f"finger{i}-2__R"] = (lerp(d[f"finger{i}-2__R"][0], 95, u), 0, 0)
            d[f"finger{i}-3__R"] = (lerp(d[f"finger{i}-3__R"][0], 60, u), 0, 0)
        for j in (1, 2, 3):
            d[f"finger2-{j}__R"] = (lerp(d[f"finger2-{j}__R"][0], 0, u), 0, 0)
        d["finger1-2__R"] = (lerp(7, 40, u), 0, 0)
        d["finger1-3__R"] = (lerp(0, 35, u), 0, 0)
        h.pose(r, **merge(d, idle(t, 0.6), {"head": (0, 0, 13 * shake), "neck01": (0, 0, 5 * shake)}))
        h.face_all(self.body, browDown_=0.45 * u, mouthPress_=0.4 * u, mouthSmile_=0.12, eyeSquint_=0.2 * u, eyeBlink_=blink(t, 8),
                   mouthFrown_=0.15 * u)
        sx = Vector((-0.12 * ease(span(t, 34.96, 35.6)), 0, 0))  # pan so the wagging hand stays in frame
        cam.set(keys(t, [(34.0, (0.12, -2.0, 1.48)), (END, (0.1, -1.75, 1.5))]) + sx, Vector((0.02, 0, 1.38)) + sx, lens=40, fstop=8, t=t)


RANDY, SIGN, BRAIN, BED, DOC = Randy(), Sign(), Brain(), Bed(), Doctor()
SHOTS = [(0.0, 15.3, RANDY), (15.3, 20.3, SIGN), (20.3, 24.5, RANDY), (24.5, 28.7, BRAIN), (28.7, 32.6, BED),
         (32.6, 34.0, RANDY), (34.0, END + 0.1, DOC)]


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
