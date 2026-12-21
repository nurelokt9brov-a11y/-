"""TopVerse (ep6): realistic 3D human built from CC0 MakeHuman data files.

Own code only: reads base.obj, applies .target offsets, fits .mhclo proxies
(hair, brows, lashes, eyes, clothes, shoes), textures, renders with Cycles.
Usage: python3 -I scripts/ep6_human.py <mh_root> <out_dir> [front,three,face]
  mh_root holds addon/mpfb/data (base mesh, targets) and data/ (assets).
"""
import gzip
import math
import os
import sys

import numpy as np

ROOT = sys.argv[1]
OUT = sys.argv[2]
VIEWS = (sys.argv[3] if len(sys.argv) > 3 else "front,three,face").split(",")
SYS = os.path.join(ROOT, "addon/mpfb/data")
AST = os.path.join(ROOT, "data")

import bpy  # noqa: E402
import addon_utils  # noqa: E402

addon_utils.enable("cycles", default_set=True)

# ---------------- character recipe ----------------
KAI = dict(
    targets=[
        ("macrodetails/caucasian-male-young", 0.62),
        ("macrodetails/caucasian-male-child", 0.38),
        ("macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions", 0.62),
        ("macrodetails/universal-male-young-maxmuscle-minweight", 0.25),
        ("macrodetails/height/male-young-averagemuscle-averageweight-maxheight", 0.25),
    ],
    skin="skins/young_caucasian_male/young_lightskinned_male_diffuse.png",
    eyes="eyes/materials/green_eye.png",
    hair="hair/short02/short02",
    brows="eyebrows/eyebrow001/eyebrow001",
    lashes="eyelashes/eyelashes01/eyelashes01",
    clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes04/shoes04"],
    shirt=(0.40, 0.52, 0.66),
    pants=(0.09, 0.09, 0.10),
    hair_tint=(0.42, 0.27, 0.16),
    arms_down=41,
    legs_in=1.5,
)


# ---------------- io helpers ----------------
def read_obj(path, group=None):
    vs, vts, faces, cur = [], [], [], None
    for ln in open(path, encoding="utf-8", errors="ignore"):
        p = ln.split()
        if not p:
            continue
        if p[0] == "v":
            vs.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            vts.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            cur = p[1] if len(p) > 1 else None
        elif p[0] == "f" and (group is None or cur == group):
            fv, ft = [], []
            for t in p[1:]:
                s = t.split("/")
                fv.append(int(s[0]) - 1)
                ft.append(int(s[1]) - 1 if len(s) > 1 and s[1] else -1)
            faces.append((fv, ft))
    return np.array(vs), np.array(vts) if vts else None, faces


def read_target(rel):
    path = os.path.join(SYS, "targets", rel + ".target.gz")
    idx, off = [], []
    for ln in gzip.open(path).read().decode().splitlines():
        p = ln.split()
        if len(p) == 4 and not ln.startswith("#"):
            idx.append(int(p[0]))
            off.append([float(x) for x in p[1:]])
    return np.array(idx, int), np.array(off).reshape(-1, 3)


def _num(x):
    try:
        float(x)
        return True
    except ValueError:
        return False


def read_mhclo(path):
    d = dict(scale={}, refs=[], delete=[], obj=None, offset=np.zeros(3))
    mode = None
    for ln in open(path, encoding="utf-8", errors="ignore"):
        if ln.startswith("#"):
            continue
        p = ln.split()
        if not p:
            continue
        if p[0] in ("x_scale", "y_scale", "z_scale"):
            d["scale"][p[0][0]] = (int(p[1]), int(p[2]), float(p[3]))
        elif p[0] == "obj_file":
            d["obj"] = p[1]
        elif p[0] == "verts":
            mode = "v"
        elif p[0] == "delete_verts":
            mode = "d"
        elif mode == "v" and all(_num(x) for x in p):
            if len(p) == 1:
                d["refs"].append(([int(p[0])] * 3, [1, 0, 0], [0, 0, 0]))
            elif len(p) >= 9:
                d["refs"].append(([int(x) for x in p[:3]], [float(x) for x in p[3:6]], [float(x) for x in p[6:9]]))
        elif mode == "d" and all(_num(x) or x == "-" for x in p):
            i = 0
            while i < len(p):
                if i + 2 < len(p) and p[i + 1] == "-":
                    d["delete"].extend(range(int(p[i]), int(p[i + 2]) + 1))
                    i += 3
                else:
                    d["delete"].append(int(p[i]))
                    i += 1
    return d


def fit_proxy(clo, base):
    ax = {}
    for k, i in (("x", 0), ("y", 1), ("z", 2)):
        if k in clo["scale"]:
            a, b, s = clo["scale"][k]
            ax[i] = abs(base[a, i] - base[b, i]) / s
        else:
            ax[i] = 1.0
    sc = np.array([ax[0], ax[1], ax[2]])
    out = np.zeros((len(clo["refs"]), 3))
    for n, (vi, w, o) in enumerate(clo["refs"]):
        out[n] = w[0] * base[vi[0]] + w[1] * base[vi[1]] + w[2] * base[vi[2]] + np.array(o) * sc
    return out


# ---------------- blender helpers ----------------
def make_mesh(name, verts, vts, faces, mat, smooth=True, subsurf=0, weights=None):
    me = bpy.data.meshes.new(name)
    used = sorted({i for fv, _ in faces for i in fv})
    remap = {o: n for n, o in enumerate(used)}
    v = verts[used]
    # MakeHuman is Y-up; Blender is Z-up
    v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.from_pydata(v.tolist(), [], [[remap[i] for i in fv] for fv, _ in faces])
    if vts is not None:
        uv = me.uv_layers.new(name="UV")
        k = 0
        for fv, ft in faces:
            for t in ft:
                uv.data[k].uv = vts[t] if t >= 0 else (0, 0)
                k += 1
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if weights is not None:
        W, names = weights
        sub = W[:, used]
        for bi, bn in enumerate(names):
            nz = np.nonzero(sub[bi] > 1e-4)[0]
            if len(nz) == 0:
                continue
            vg = ob.vertex_groups.new(name=bn)
            for k in nz:
                vg.add([int(k)], float(sub[bi, k]), "REPLACE")
        m = ob.modifiers.new("rig", "ARMATURE")
        m.object = bpy.data.objects["rig"]
    if subsurf:
        m = ob.modifiers.new("ss", "SUBSURF")
        m.levels = m.render_levels = subsurf
    return ob


def tex_mat(name, img, rough=0.6, sss=0.0, alpha=False, tint=None, normal=None, spec=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img)
        col = t.outputs["Color"]
        if tint:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(col, mix.inputs[6])
            mix.inputs[7].default_value = (*tint, 1)
            col = mix.outputs[2]
        nt.links.new(col, b.inputs["Base Color"])
        if alpha:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.08
    if normal and os.path.exists(normal):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(normal)
        n.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.7
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def asset(rel, ext):
    return os.path.join(AST, rel + ext)


# ---------------- rig ----------------
def read_groups(path):
    g, cur = {}, None
    for ln in open(path):
        if ln.startswith("g "):
            cur = ln.split()[1]
        elif ln.startswith("f ") and cur:
            g.setdefault(cur, set()).update(int(t.split("/")[0]) - 1 for t in ln.split()[1:])
    return g


def to_bl(v):
    return (float(v[0]), float(-v[2]), float(v[1]))


def build_rig(shaped, groups):
    import json

    from mathutils import Vector

    rdir = os.path.join(SYS, "rigs/standard")
    rig = json.load(open(os.path.join(rdir, "rig.default.json")))
    wj = json.load(open(os.path.join(rdir, "weights.default.json")))["weights"]

    def pos(e):
        if e["strategy"] == "CUBE":
            return to_bl(shaped[sorted(groups[e["cube_name"]])].mean(0))
        if e["strategy"] == "VERTEX":
            return to_bl(shaped[e["vertex_index"]])
        return to_bl(shaped[e["vertex_indices"]].mean(0))

    ad = bpy.data.armatures.new("rig")
    arm = bpy.data.objects.new("rig", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, b in rig.items():
        eb = ad.edit_bones.new(n)
        eb.head = Vector(pos(b["head"]))
        eb.tail = Vector(pos(b["tail"]))
        eb.roll = b.get("roll", 0)
    for n, b in rig.items():
        if b.get("parent"):
            ad.edit_bones[n].parent = ad.edit_bones[b["parent"]]
            ad.edit_bones[n].use_connect = b.get("use_connect", False)
    bpy.ops.object.mode_set(mode="OBJECT")
    names = list(wj)
    W = np.zeros((len(names), len(shaped)), np.float32)
    for bi, n in enumerate(names):
        for vi, w in wj[n]:
            W[bi, vi] = w
    s = W.sum(0)
    W[:, s > 0] /= s[s > 0]
    return arm, W, names


def proxy_weights(clo, W):
    P = np.zeros((W.shape[0], len(clo["refs"])), np.float32)
    for n, (vi, w, _) in enumerate(clo["refs"]):
        P[:, n] = w[0] * W[:, vi[0]] + w[1] * W[:, vi[1]] + w[2] * W[:, vi[2]]
    return P


def rot_world(arm, bone, axis, deg):
    from mathutils import Matrix

    pb = arm.pose.bones[bone]
    M = pb.matrix.copy()
    p = M.translation.copy()
    R = Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-p)
    pb.matrix = R @ M
    bpy.context.view_layer.update()


def pose(arm, rec):
    a = rec["arms_down"]
    rot_world(arm, "upperarm01.L", "Y", a)
    rot_world(arm, "upperarm01.R", "Y", -a)
    rot_world(arm, "lowerarm01.L", "Z", 8)
    rot_world(arm, "lowerarm01.R", "Z", -8)
    rot_world(arm, "upperleg01.L", "Y", rec["legs_in"])
    rot_world(arm, "upperleg01.R", "Y", -rec["legs_in"])


# ---------------- textures ----------------
def shirt_texture(src, color, dst, pants=None):
    from PIL import Image, ImageFilter

    im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
    h = im.shape[0]
    top = im[: int(h * 0.43)]
    lum = top.mean(2)
    sat = top.max(2) - top.min(2)
    logo = (sat > 0.12) | (lum < 0.72)
    m = Image.fromarray((logo * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    logo = np.asarray(m) > 0
    base = np.where(logo, np.median(lum[~logo]), lum)
    base = np.asarray(Image.fromarray((base * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))) / 255
    im[: int(h * 0.43)] = base[..., None] * np.array(color)[None, None] * 1.1
    if pants:
        low = im[int(h * 0.43):]
        lum = low.mean(2)
        lum = 0.6 * lum + 0.4 * np.median(lum)  # flatten the stone-wash fades
        im[int(h * 0.43):] = lum[..., None] * np.array(pants)[None, None] * 2.2
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(dst)
    return dst


# ---------------- build ----------------
def build(rec, workdir):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    objp = os.path.join(SYS, "3dobjs/base.obj")
    base, vts, body_faces = read_obj(objp, "body")
    groups = read_groups(objp)
    shaped = base.copy()
    for rel, w in rec["targets"]:
        i, o = read_target(rel)
        shaped[i] += w * o
    arm, W, names = build_rig(shaped, groups)

    deleted = set()
    proxies = []
    for rel in [rec["hair"], rec["brows"], rec["lashes"], "eyes/high-poly/high-poly"] + rec["clothes"]:
        clo = read_mhclo(asset(rel, ".mhclo"))
        deleted.update(clo["delete"])
        pv = fit_proxy(clo, shaped)
        _, pvt, pf = read_obj(os.path.join(os.path.dirname(asset(rel, ".mhclo")), clo["obj"]))
        proxies.append((rel, pv, pvt, pf, proxy_weights(clo, W)))

    faces = [f for f in body_faces if not any(i in deleted for i in f[0])]
    skin = tex_mat("skin", asset(rec["skin"], ""), rough=0.5, sss=0.18, spec=0.35)
    make_mesh("body", shaped, vts, faces, skin, subsurf=1, weights=(W, names))

    for rel, pv, pvt, pf, PW in proxies:
        nm = os.path.basename(rel)
        d = os.path.dirname(asset(rel, ""))
        wts = (PW, names)
        if rel.startswith("eyes/"):
            # drop the cornea shell (UVs in the black corner disc): matte eyes
            pf = [f for f in pf if not all(pvt[t][0] > 0.8 and pvt[t][1] < 0.2 for t in f[1])]
            mat = tex_mat("eye", asset(rec["eyes"], ""), rough=0.35, spec=0.4)
            make_mesh("eyes", pv, pvt, pf, mat, subsurf=1, weights=wts)
            continue
        png = [f for f in os.listdir(d) if f.endswith(".png") and "normal" not in f and "_ao" not in f]
        img = os.path.join(d, sorted(png, key=len)[0]) if png else None
        normal = os.path.join(d, nm + "_normal.png")
        if rel.startswith(("hair", "eyebrows", "eyelashes")):
            tint = rec["hair_tint"] if rel.startswith("hair") else None
            mat = tex_mat(nm, img, rough=0.75, alpha=True, normal=normal, tint=tint, spec=0.15)
            make_mesh(nm, pv, pvt, pf, mat, subsurf=0, weights=wts)
        else:
            if "casualsuit" in nm and rec.get("shirt"):
                img = shirt_texture(img, rec["shirt"], os.path.join(workdir, nm + "_%s.png" % abs(hash((tuple(rec["shirt"]), tuple(rec.get("pants") or ()))))), rec.get("pants"))
            mat = tex_mat(nm, img, rough=0.85, normal=normal, spec=0.15, tint=rec.get("cloth_tint", {}).get(nm))
            make_mesh(nm, pv, pvt, pf, mat, subsurf=1, weights=wts)
    (rec.get("pose_fn") or pose)(arm, rec)
    bpy.context.view_layer.update()
    ys = shaped[:, 1]
    return float(ys[[i for f in body_faces for i in f[0]]].min()), float(ys.max())


def stage(foot, top):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 128
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.38, 0.62, 0.88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sc.world = w
    H = top - foot
    # floor like their studio: light blue, catches a soft shadow
    bpy.ops.mesh.primitive_plane_add(size=60 * H, location=(0, 0, foot))
    fl = bpy.context.active_object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (0.42, 0.66, 0.92, 1)
    fb.inputs["Roughness"].default_value = 0.9
    fl.data.materials.append(fm)
    fl.is_shadow_catcher = True
    tgt = bpy.data.objects.new("tgt", None)
    tgt.location = (0, 0, foot + H * 0.55)
    sc.collection.objects.link(tgt)

    def light(name, loc, power, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = power
        ld.color = color
        ld.size = size
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        sc.collection.objects.link(ob)
        ob.constraints.new("TRACK_TO").target = tgt
        return ob

    light("key", (-1.3 * H, -0.7 * H, foot + 1.0 * H), 460 * H, 0.2 * H, (1, 0.96, 0.9))
    light("fill", (0.8 * H, -0.9 * H, foot + 0.9 * H), 150 * H, 0.8 * H, (0.85, 0.92, 1))
    light("rim", (0.3 * H, 0.9 * H, foot + 1.4 * H), 260 * H, 0.5 * H)
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    cam.constraints.new("TRACK_TO").target = aim
    return cam, cd, aim, H


def shoot(view, foot, top, rig, out):
    cam, cd, aim, H = rig
    sc = bpy.context.scene
    if view == "face":
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
        cd.lens = 85
        hz = top - 1.15
        aim.location = (0, 0, hz)
        cam.location = (2.4, -8.0, hz + 0.6)
    else:
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        cd.lens = 50
        D = 1.7 * H
        ang = math.radians(32 if view == "three" else 0)
        aim.location = (0, 0, foot + H * 0.53)
        cam.location = (D * math.sin(ang), -D * math.cos(ang), foot + H * 0.55)
    bpy.context.view_layer.update()
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def backdrop(png):
    from PIL import Image

    im = Image.open(png).convert("RGBA")
    w, h = im.size
    y = np.linspace(0, 1, h)[:, None, None]
    c0, c1 = np.array([112, 172, 220]), np.array([150, 208, 245])
    bg = (c0 * (1 - y) + c1 * y).repeat(w, 1).astype(np.uint8)
    out = Image.fromarray(bg, "RGB").convert("RGBA")
    out.alpha_composite(im)
    out.convert("RGB").save(png)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    foot, top = build(KAI, OUT)
    rig = stage(foot, top)
    for v in VIEWS:
        p = os.path.join(OUT, f"kai_{v}.png")
        shoot(v, foot, top, rig, p)
        backdrop(p)
        print("saved", p)
