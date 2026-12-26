"""Hand-inked cel look: flat two-tone paint with tinted shadows, plus black ink found in screen space
from object id / normal / depth buffers (thick around characters, thin on the set)."""
import os, math
import bpy
import numpy as np
from mathutils import Vector

R = math.radians


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def shade_of(h, k=0.58, tint=(0.80, 0.74, 1.0)):
    """shadow colour: darker and pulled toward violet"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(min(255, v * (k + 0.12 * t) * (0.86 + 0.16 * t))) for v, t in zip(c, tint))


def paint(name, color, shade=None, at=0.30, img=None, blotch=0.0, bscale=1.2, hi=None, hi_at=0.8, mix2=None, rough_edge=0.0):
    """lit / shadow two-tone; blotch adds big brushy patches of a second tone (mix2); hi = small highlight tone"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new("ShaderNodeOutputMaterial")
    dif = N.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = N.new("ShaderNodeShaderToRGB")
    L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new("ShaderNodeRGBToBW")
    L.new(s2r.outputs[0], bw.inputs[0])
    val = bw.outputs[0]
    tc = N.new("ShaderNodeTexCoord")
    geo = N.new("ShaderNodeNewGeometry")
    if rough_edge:
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 6
        L.new(geo.outputs["Position"], nz.inputs["Vector"])
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"
        L.new(nz.outputs["Fac"], mm.inputs[0]); mm.inputs[1].default_value = rough_edge
        ad = N.new("ShaderNodeMath"); ad.operation = "ADD"
        mm.inputs[2].default_value = -rough_edge / 2
        L.new(val, ad.inputs[0]); L.new(mm.outputs[0], ad.inputs[1])
        val = ad.outputs[0]

    def step(sock, at, soft=0.015):
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = at - soft
        mr.inputs["From Max"].default_value = at + soft
        L.new(sock, mr.inputs["Value"])
        return mr.outputs["Result"]

    def mix(f, a, b, mode="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        if hasattr(f, "links"):
            L.new(f, x.inputs[0])
        else:
            x.inputs[0].default_value = f
        for s, v in ((x.inputs[6], a), (x.inputs[7], b)):
            if hasattr(v, "links"):
                L.new(v, s)
            else:
                s.default_value = v
        return x.outputs[2]
    sh = shade or shade_of(color)
    if img:
        tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(img, check_existing=True)
        litc = tx.outputs["Color"]
        shc = mix(1.0, litc, lin(sh), "MULTIPLY")
    else:
        litc, shc = lin(color), lin(sh)
        if blotch:
            nz = N.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = bscale
            nz.inputs["Detail"].default_value = 6
            nz.inputs["Distortion"].default_value = 0.6
            L.new(geo.outputs["Position"], nz.inputs["Vector"])
            f = step(nz.outputs["Fac"], 0.55, 0.05)
            c2 = lin(mix2 or shade_of(color, 0.78, (0.9, 0.9, 1)))
            a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = blotch
            L.new(f, a.inputs[0])
            shc2 = tuple(0.8 * v for v in shc[:3]) + (1,)
            litc, shc = mix(a.outputs[0], litc, c2), mix(a.outputs[0], shc, shc2)
    c = mix(step(val, at), shc, litc)
    if hi:
        c = mix(step(val, hi_at), c, lin(hi))
    em = N.new("ShaderNodeEmission")
    L.new(c, em.inputs[0])
    L.new(em.outputs[0], out.inputs[0])
    return m


def flat(name, color, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = lin(color)
    em.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o.inputs[0])
    return m


def sky_flat(w, color):
    """background seen by the camera only: it must not light the cel materials"""
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = lin(color)
    nt.links.new(lp.outputs["Is Camera Ray"], bg.inputs[1])
    o = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], o.inputs[0])


def _buf_mat():
    """override material writing raw data as colour in one go:
    the render target is half float (11 significant bits), so each channel carries only what fits exactly:
    R = (1 + part id) * 2^weight class, G = depth, B = camera-space normal x, y as two 5-bit steps"""
    m = bpy.data.materials.new("buf")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links

    def math_(op, a, b=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for s, v in zip(n.inputs, (a, b, c)):
            if v is None:
                continue
            if hasattr(v, "links"):
                L.new(v, s)
            else:
                s.default_value = v
        return n.outputs[0]
    em, o, cc = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeCombineColor")
    L.new(cc.outputs[0], em.inputs[0]); L.new(em.outputs[0], o.inputs[0])
    oi, cd, at = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeCameraData"), N.new("ShaderNodeAttribute")
    at.attribute_name = "oid"                                             # merged meshes carry one id per part
    pid = math_("FRACT", math_("ADD", oi.outputs["Random"], at.outputs["Fac"]))
    cls = math_("ADD", math_("GREATER_THAN", oi.outputs["Object Index"], 1.5), math_("MULTIPLY_ADD", math_("GREATER_THAN", oi.outputs["Object Index"], 4.5), 2.0, 1.0))
    L.new(math_("MULTIPLY", math_("ADD", math_("MULTIPLY", pid, 0.998), 1.0), cls), cc.inputs[0])       # x1 set, x2 debris, x4 people
    L.new(cd.outputs["View Z Depth"], cc.inputs[1])
    g, vt, sp = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorTransform"), N.new("ShaderNodeSeparateXYZ")
    vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
    L.new(g.outputs["Normal"], vt.inputs[0]); L.new(vt.outputs[0], sp.inputs[0])
    qx = math_("FLOOR", math_("MULTIPLY_ADD", sp.outputs[0], 15.499, 16.0))
    qy = math_("FLOOR", math_("MULTIPLY_ADD", sp.outputs[1], 15.499, 16.0))
    L.new(math_("MULTIPLY_ADD", qx, 32.0, qy), cc.inputs[2])
    return m


def _load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3]


def setup(w, h, taa=16):
    taa = int(os.environ.get("TAA", taa))
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = taa
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.render.use_freestyle = False
    return sc


def render(prefix, ink_scale=2):
    """beauty png + ink buffers -> prefix_rgb.png, prefix_buf.npz (id, weight, depth, normal)"""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    ims = sc.render.image_settings
    ims.file_format = "PNG"
    ims.compression = 5
    sc.render.filepath = prefix + "_rgb.png"
    bpy.ops.render.render(write_still=True)
    taa, pct = sc.eevee.taa_render_samples, sc.render.resolution_percentage
    w = sc.world
    sc.world = bpy.data.worlds.get("bufw") or bpy.data.worlds.new("bufw")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 900, 528, 1)
    sc.eevee.taa_render_samples = 1
    sh = sc.eevee.use_shadows
    sc.eevee.use_shadows = os.environ.get("INKSH") == "1"                # flat numbers need no shadows: this pass is five times faster without
    fs = sc.render.filter_size
    sc.render.filter_size = 0.0
    sc.render.resolution_percentage = pct * ink_scale
    ims.file_format = "OPEN_EXR"
    ims.color_depth = "32"
    hid = [o for o in bpy.data.objects if o.get("noink") and not o.hide_render]
    for o in hid:
        o.hide_render = True
    vl.material_override = bpy.data.materials.get("buf") or _buf_mat()
    sc.render.filepath = prefix + "_i.exr"
    bpy.ops.render.render(write_still=True)
    r = _load(prefix + "_i.exr")
    os.remove(prefix + "_i.exr")
    lv = np.clip(np.floor(np.log2(np.maximum(r[..., 0], 1))), 0, 2)
    wt, pid = np.array([0, 2, 5], np.float32)[lv.astype(int)], r[..., 0] / 2 ** lv - 1
    q = np.round(r[..., 2])
    nx, ny = (np.floor(q / 32) - 15.5) / 15.5, (q % 32 - 15.5) / 15.5
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    out = {"i": np.stack([pid, wt / 10, r[..., 1] / 200], 2), "n": np.stack([nx, ny, nz], 2) * .5 + .5}
    vl.material_override = None
    for o in hid:
        o.hide_render = False
    sc.world = w
    sc.eevee.taa_render_samples = taa
    sc.render.filter_size = fs
    sc.eevee.use_shadows = sh
    sc.render.resolution_percentage = pct
    ims.file_format = "PNG"
    ims.color_depth = "8"
    np.savez(prefix + "_buf.npz", i=out["i"].astype(np.float32), n=out["n"].astype(np.float16))


# ------------------------------------------------------------ 2D side
def ink(buf, thick=9.0, inner=3.6, bg=2.6, crease=0.22):
    """-> ink coverage 0..1 at buffer resolution. weight 1 = character (thick outer line, thinner inner lines), 0 = set.
    thick / inner / bg are line widths in buffer pixels"""
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
    i, n = buf["i"], buf["n"].astype(np.float32) * 2 - 1
    ID, WT, Z = i[..., 0], i[..., 1] * 10, i[..., 2] * 200
    ch = WT > 0.5

    def diff(a, f):
        e = np.zeros(ID.shape, bool)
        e[:, 1:] |= f(a[:, 1:], a[:, :-1])
        e[1:, :] |= f(a[1:, :], a[:-1, :])
        return e
    e_id = diff(ID, lambda a, b: np.abs(a - b) > 1e-4)
    e_ch = diff(np.round(WT), lambda a, b: np.abs(a - b) > 0.5)
    zmin = np.minimum(Z, 60)
    e_z = diff(zmin, lambda a, b: np.abs(a - b) > 0.12 * np.minimum(a, b))
    s = 2
    e_n = np.zeros(ID.shape, bool)
    dx = 1 - (n[:, s:] * n[:, :-s]).sum(2)
    dy = 1 - (n[s:] * n[:-s]).sum(2)
    e_n[:, 1:-1] |= dx > crease
    e_n[1:-1] |= dy > crease

    def line(e, w):
        d = edt(~e)
        return np.clip(w / 2 - d + 0.5, 0, 1)
    far = np.clip(1.25 - Z / 60, 0.35, 1)          # lines thin out with distance
    a = line((e_id | e_z | e_n) & ~ch, bg) * far
    b = line((e_id | e_z | e_n) & ch, inner)
    c = np.where(ch, line(e_ch, thick * .55), line(e_ch, thick))   # the heavy line grows outward: fingers stay readable
    return np.maximum(np.maximum(a, b), c)
