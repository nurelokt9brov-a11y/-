"""Cast and helpers for the power number story: the hero as a boy, his sister Mia, baked onlookers, wrist scanner.
import it after sys.argv is set for still1 (chars.blend, out prefix, width)"""
from still1 import *
import still1 as S
import hero3 as H3
from PIL import Image, ImageDraw, ImageFont
up = Vector((0, 0, 1)); TMPD = os.path.join(os.path.dirname(OUT) or ".", "tex"); os.makedirs(TMPD, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def dup(src, name):
    """an independent copy of a character: own rig, own materials"""
    rig = src.copy(); rig.data = src.data.copy(); rig.name = name; COL.objects.link(rig); mats = {}
    for pb in rig.pose.bones:
        for q in list(pb.constraints):
            if q.type == "IK":
                pb.constraints.remove(q)
    for o in src.children_recursive:
        c = o.copy(); c.data = o.data.copy(); COL.objects.link(c); c.parent = rig
        for m in c.modifiers:
            if m.type == "ARMATURE":
                m.object = rig
        for i, m in enumerate(c.data.materials):
            if m:
                mats.setdefault(m.name, m.copy()); c.data.materials[i] = mats[m.name]
        c["of"] = o.name
    rig["face"] = mats["he_face"].name if "he_face" in mats else ""
    return rig, mats


def face(rig, band=None, **kw):
    m = bpy.data.materials[rig["face"]] if rig.get("face") else bpy.data.materials["he_face"]
    n = next(q for q in m.node_tree.nodes if q.type == "TEX_IMAGE"); p = H3.face_png(**kw)
    n.image = bpy.data.images.load(p, check_existing=True)


def part(rig, key):
    return next(o for o in rig.children_recursive if key in o.name.lower())


def head_o(rig):
    return part(rig, "kai_head")


def pose(rig, pos, yaw, d=None, hands=None, headw=1.0, hz=None, floor=0.0, face_yaw=0, tilt=0):
    """place, pose, put the feet on the floor, then arms by IK (targets as functions of the placed body)"""
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    P.place(rig, pos, yaw); b = P.base_pose(); b.update(d or {}); P.pose_rig(rig, b, {})
    if hz is None:
        S.ground(rig, floor)
    else:
        rig.location.z = hz
    bpy.context.view_layer.update()
    if headw != 1:
        rig.pose.bones["head"].scale = (headw,) * 3
    if face_yaw:
        S.turn(rig, "head", Matrix.Rotation(R(face_yaw), 3, "Z"))
    if tilt:
        S.turn(rig, "head", Matrix.Rotation(R(tilt), 3, P.side_r(yaw + face_yaw)))
    if hands:
        f, s = P.fwd(yaw), P.side_r(yaw); T_ = {}
        for sd, (a, o, u, *w) in hands.items():
            sh = P.bone_w(rig, "upperarm01." + sd); sg = 1 if sd == "R" else -1
            al = (P.bone_w(rig, "lowerarm01." + sd) - sh).length + (P.bone_w(rig, "lowerarm02." + sd, True) - P.bone_w(rig, "lowerarm01." + sd)).length
            T_[sd] = (sh + (f * a + s * sg * o + up * u) * al, sh + (s * sg * .5 - up * .8 - f * .2) * al * 1.5)
        F.hand_ik(rig, T_)
    bpy.context.view_layer.update()


def hair_mia(rig, col="#8a4a3a", tie="#ff7fae"):
    """cap of hair, fringe and two bunches, all fixed to the ball head"""
    h = head_o(rig); m = M(col, shade="#4a2440", blotch=.25, bscale=2); t = M(tie); objs = []

    def ball(name, c, r, mt, cut=None):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))
        if cut:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co)], context="VERTS")
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mt)
        for p in me.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(name, me); COL.objects.link(o); o.parent = h; o.location = c; o.pass_index = 5; objs.append(o); return o
    # face looks to -y of the ball; the hair line dips to both sides of the forehead
    q = ball("mia_cap", (0, .03, .03), (1.07, 1.07, 1.07), m, lambda c: c.z < (.50 - .16 * math.cos(c.x * 9) * (abs(c.x) < .5) if c.y < -.25 else -.55 + .55 * max(0, (-c.y + .25) / .5)))
    sd = q.modifiers.new("s", "SOLIDIFY"); sd.thickness = .07; sd.offset = -1
    for sg in (-1, 1):
        ball("mia_tie", (sg * 1.02, .22, .42), (.17, .17, .17), t)
        a = ball("mia_bun", (sg * 1.36, .26, .16), (.30, .28, .46), m); a.rotation_euler = (0, R(-sg * 24), 0)
    return objs


def make_mia():
    rig, mats = dup(hero, "MIA")
    for key, col in (("he_shirt", "#ff8fb4"), ("he_pants", "#7a62b8"), ("he_shoes", "#ffd24d")):
        if key in mats:
            new = M(col, blotch=.2)
            for o in rig.children_recursive:
                for i, q in enumerate(getattr(o.data, "materials", [])):
                    if q == mats[key]:
                        o.data.materials[i] = new
    hair_mia(rig); rig.scale = (.60,) * 3
    for o in rig.children_recursive:
        o.pass_index = 5
    return rig


# ------------------------------------------------------------ wrist scanner
def num_png(txt, col="#ff4a4a", w=512, h=256, bg="#141a38", frame=None, size=None):
    p = os.path.join(TMPD, "n_%s.png" % "".join(c if c.isalnum() else "_%x" % ord(c) for c in txt + col + bg + str((w, h, size))))
    if not os.path.exists(p):
        im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
        if txt == "∞" or txt.startswith("0∞"):              # drawn by a child with a marker
            pts = [(w / 2 + w * .30 * math.sin(a), h / 2 + h * .30 * math.sin(2 * a) * (1 + .06 * math.sin(a * 3))) for a in [i / 80 * 2 * math.pi for i in range(82)]]
            d.line(pts, fill=col, width=int(h * .10), joint="curve")
            for x, y in pts:
                r = h * .05; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        else:
            s = size or int(h * .86); f = ImageFont.truetype(FONT, s)
            while d.textlength(txt, font=f) > w * .9:
                s = int(s * .94); f = ImageFont.truetype(FONT, s)
            d.text((w / 2, h / 2), txt, font=f, fill=col, anchor="mm")
        im.save(p)
    return p


def screen_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.flat(name, "#ffffff"); nt = m.node_tree; em = next(n for n in nt.nodes if n.type == "EMISSION")
    t = nt.nodes.new("ShaderNodeTexImage"); nt.links.new(t.outputs[0], em.inputs[0]); return m


def screen_img(name, path):
    next(n for n in screen_mat(name).node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(path, check_existing=True)


def panel(name, w, h):
    o = mesh(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], screen_mat(name))
    uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    return o


class Scanner:
    """a thick band with a small display, worn on the forearm; follows the arm on every drawing"""
    def __init__(s, rig, sd, k=1.0, name="scan"):
        s.rig, s.sd, s.k = rig, sd, k; s.root = bpy.data.objects.new(name, None); COL.objects.link(s.root); s.name = name
        b = cyl(name + "_band", (0, 0, 0), .052, .062, M("#39406a", blotch=.2), n=28); c = box(name + "_case", (0, -.050, 0), (.088, .022, .068), M("#e8e4ee"), bev=.008)
        d = panel(name + "_lcd", .070, .044); d.location = (0, -.0625, 0); s.lcd = d
        for o in (b, c, d):
            o.parent = s.root; o.pass_index = 5
        s.root.scale = (k,) * 3; s.show("0")

    def show(s, txt, col="#ff4a4a"):
        screen_img(s.name + "_lcd", num_png(txt, col))

    def follow(s, out, u=.80, roll=0):
        """out = world direction the display should face"""
        a, b = P.bone_w(s.rig, "lowerarm01." + s.sd), P.bone_w(s.rig, "lowerarm02." + s.sd, True); z = (b - a).normalized(); y = -(Vector(out) - z * z.dot(Vector(out))).normalized(); x = y.cross(z)
        m = Matrix((x, y, z)).transposed(); 
        if roll:
            m = m @ Matrix.Rotation(R(roll), 3, "Y")
        s.root.rotation_euler = m.to_euler(); s.root.location = a.lerp(b, u); bpy.context.view_layer.update()


# ------------------------------------------------------------ people frozen into light single meshes
def bake(rig, name):
    """all visible parts of a posed character as one mesh around its own feet"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V_, F_, MI, ID_, MT = [], [], [], [], []; inv = Matrix.Rotation(-rig.rotation_euler.z, 4, "Z") @ Matrix.Translation(-rig.location)
    for k, o in enumerate(rig.children_recursive):
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V_); mw = inv @ o.matrix_world
        V_ += [tuple(mw @ v.co) for v in me.vertices]; F_ += [tuple(b + i for i in p.vertices) for p in me.polygons]
        for p in me.polygons:
            m = o.data.materials[min(p.material_index, len(o.data.materials) - 1)]
            if m not in MT:
                MT.append(m)
            MI.append(MT.index(m))
        ID_ += [(k * .137) % 1] * len(me.vertices); e.to_mesh_clear()
    me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_)
    for m in MT:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", [True] * len(F_)); at = me.attributes.new("oid", "FLOAT", "POINT"); at.data.foreach_set("value", ID_); me.update()
    return me


def cam_new(lens=35):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); COL.objects.link(o); sc.camera = o; c.lens = lens; c.clip_start = .02; return o


def aim(pos, tg, roll=0, lens=35):
    c = sc.camera; pos, tg = Vector(pos), Vector(tg); c.location = pos; c.rotation_euler = (tg - pos).to_track_quat("-Z", "Y").to_euler(); c.rotation_euler.rotate_axis("Z", R(roll)); c.data.lens = lens; bpy.context.view_layer.update()


def sun(d=(.62, .72, -.62), e=3.3):
    if sc.world is None:
        sc.world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("w")
    K.sky_flat(sc.world, "#00ff00"); s = bpy.data.lights.new("sun", "SUN"); s.energy = e; s.angle = .004; o = bpy.data.objects.new("sun", s); COL.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); return o


def prj(p):
    q = wv(sc, sc.camera, Vector(p)); return [q.x, 1 - q.y, q.z]


def hide(rig, on=True):
    for o in [rig] + list(rig.children_recursive):
        o.hide_render = on
