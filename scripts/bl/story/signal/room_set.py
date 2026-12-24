"""The children's room in the morning: a real corner with ceiling, an open window, sun falling through it"""
from ep_cast import *
import glob, re
import numpy as np
import champ2 as C2
from PIL import ImageFilter
ROOT = "/home/user/-/assets/ph/mdl/"
XW, YB, YF, XL, ZC = 2.15, 1.85, -3.4, -2.6, 2.55                     # right wall, back wall, front, left wall, ceiling
WY, WZ = (-1.05, .95), (.85, 2.20)                                       # the window opening in the right wall
SUN = Vector((-2.05, .95, -.74)).normalized()
SH = "#8d7fae"                                                          # what the shade does to a painted texture
_c = {}
CUR = []
MIA_NUM = None


def smooth(o):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o


def tint_img(path, col=None, sat=1.0, gain=1.0):
    """a painted version of a photo texture: fewer details, own colour"""
    p = os.path.join(TMPD, "ph_%s_%s_%d_%d.png" % (os.path.basename(path)[:-4], (col or "x").strip("#"), sat * 100, gain * 100))
    if not os.path.exists(p):
        im = Image.open(path).convert("RGB").filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.SMOOTH_MORE); a = np.asarray(im).astype(float) / 255
        g = a.mean(2, keepdims=True)
        if col:
            c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)]) / 255; a = c * (g / max(g.mean(), .05)) ** .55
        a = np.clip((a.mean(2, keepdims=True) * (1 - sat) + a * sat) * gain, 0, 1); Image.fromarray((a * 255).astype("uint8")).save(p)
    return p


def prop(name, loc, rz=0.0, k=1.0, col=None, sat=1.15, gain=1.25, only=None, rot=None, shade=SH):
    """a modelled object, repainted in the drawing style"""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(ROOT + name + "/*.gltf")[0]); new = [o for o in bpy.data.objects if o not in before]
    e = bpy.data.objects.new(name, None); COL.objects.link(e); out = []
    for o in new:
        if o.type != "MESH" or (only and not only(o.name)):
            bpy.data.objects.remove(o, do_unlink=True); continue
        mw = o.matrix_world.copy(); o.parent = e; o.matrix_world = mw; out.append(o)
        gl = [i for i, m in enumerate(o.data.materials) if "glass" in m.name.lower()]
        if gl:
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gl], context="FACES"); bm.to_mesh(o.data); bm.free()
        for i, m in enumerate(o.data.materials):
            c = col(o.name) if callable(col) else col; key = (m.name, c, sat, gain)
            if key not in _c:
                bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); L_ = bs.inputs["Base Color"].links; q = L_[0].from_node if L_ else None
                while q and q.type != "TEX_IMAGE":
                    q = next((l.from_node for s in q.inputs for l in s.links), None)
                _c[key] = K.paint("ph_%d" % len(_c), "#ffffff", shade, img=tint_img(bpy.path.abspath(q.image.filepath), c, sat, gain)) if q else M(c or "#b08a60")
            o.data.materials[i] = _c[key]
    e.location = loc; e.rotation_euler = rot or (0, 0, R(rz)); e.scale = (k,) * 3; bpy.context.view_layer.update(); return out


def sheet(name, f, nu, nv, mat, thick=0.0):
    vs = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1
    o = smooth(mesh(name, vs, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)], mat))
    if thick:
        q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = thick; q.offset = 0
    return o


def cushion(name, c, s, mat, rot=(0, 0, 0), seed=0, n=40):
    """a soft pillow: pinched corners, a few dents"""
    vs, fs = [], []; r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(6)]
    for sg in (1, -1):
        b = len(vs)
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1; h = ((1 - u ** 4) * (1 - v ** 4)) ** .45 if abs(u) < 1 and abs(v) < 1 else 0; pin = 1 - .10 * (u * u * (1 - v * v) + v * v * (1 - u * u))
                dent = 1 - .22 * math.exp(-((u + .1) ** 2 + (v - .05) ** 2) / .16) * (sg > 0) + .05 * math.sin(4 * u + ph[0]) * math.sin(5 * v + ph[1]); vs.append((u * s[0] / 2 * pin, v * s[1] / 2 * pin, sg * h * dent * s[2] / 2))
        w = n + 1; fs += [((b + j * w + i, b + j * w + i + 1, b + (j + 1) * w + i + 1, b + (j + 1) * w + i) if sg > 0 else (b + j * w + i, b + (j + 1) * w + i, b + (j + 1) * w + i + 1, b + j * w + i + 1)) for j in range(n) for i in range(n)]
    o = smooth(mesh(name, vs, fs, mat)); o.location = c; o.rotation_euler = rot; return o


def tube(name, pts, r, mat, cyc=False, res=3):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        q.co = (*p, 1)
    s.use_cyclic_u = cyc; c.use_fill_caps = True; c.materials.append(mat); o = bpy.data.objects.new(name, c); COL.objects.link(o); return o


def child_art(i):
    """her drawings, crayon on paper"""
    p = os.path.join(TMPD, "art%d.png" % i)
    if os.path.exists(p):
        return p
    W_, H_ = 640, 460; im = Image.new("RGB", (W_, H_), ("#fdf4e0", "#f6efe0", "#eef2ea", "#fdf0dc", "#fbf3e4")[i % 5]); d = ImageDraw.Draw(im); r = random.Random(i + 3)

    def cr(pts, c, w=13):
        for _ in range(3):
            q = [(x + r.uniform(-3, 3), y + r.uniform(-3, 3)) for x, y in pts]; d.line(q, fill=c, width=w - _ * 3, joint="curve")
    ell = lambda x, y, a, b: [(x + a * math.cos(t / 30 * 2 * math.pi), y + b * math.sin(t / 30 * 2 * math.pi)) for t in range(32)]
    inf = lambda x, y, a, b: [(x + a * math.sin(t / 60 * 2 * math.pi), y + b * math.sin(4 * math.pi * t / 60)) for t in range(62)]
    if i == 0:
        cr(inf(320, 230, 210, 110), "#d8425e", 24)
    elif i == 1:                                                         # the two of them, holding hands under a sun
        cr(ell(90, 85, 45, 45), "#f0a52c", 14); [cr([(90 + 60 * math.cos(a), 85 + 60 * math.sin(a)), (90 + 88 * math.cos(a), 85 + 88 * math.sin(a))], "#f0a52c", 10) for a in [q * .785 for q in range(8)]]
        for x, h, c in ((280, 0, "#3f7fb8"), (430, 70, "#d8425e")):
            cr(ell(x, 150 + h, 48, 48), "#4a3a48", 11); cr([(x, 200 + h), (x, 310 + h * .5)], c, 22); cr([(x, 310 + h * .5), (x - 32, 400)], "#4a3a48", 11); cr([(x, 310 + h * .5), (x + 32, 400)], "#4a3a48", 11)
        cr([(280, 240), (355, 285), (430, 285)], "#4a3a48", 11); cr([(20, 420), (620, 415)], "#5aa05c", 20)
    elif i == 2:
        cr([(170, 390), (170, 210), (320, 100), (470, 210), (470, 390), (170, 390)], "#8a5a3c", 16); cr([(290, 390), (290, 290), (350, 290), (350, 390)], "#3f7fb8", 14); cr(ell(410, 260, 28, 28), "#f0a52c", 12)
    elif i == 3:
        cr(inf(200, 140, 120, 62), "#3f7fb8", 18); cr(inf(440, 310, 130, 70), "#5aa05c", 18)
    elif i == 4:
        cr(ell(320, 230, 130, 150), "#8a5cb0", 26)
    elif i in (8, 13):                                                  # a big sun, a flower
        cr(ell(320, 220, 95, 95), "#f0a52c", 22); [cr([(320 + 120 * math.cos(q * .785), 220 + 120 * math.sin(q * .785)), (320 + 175 * math.cos(q * .785), 220 + 175 * math.sin(q * .785))], ("#f0a52c", "#d8425e")[i == 13], 20) for q in range(8)]
    else:
        cr(inf(320 + r.uniform(-20, 20), 230, r.uniform(170, 220), r.uniform(85, 125)), ("#d8425e", "#3f7fb8", "#5aa05c", "#8a5cb0", "#e08a2c")[i * 3 % 5], 24)
    im.save(p); return p


def paper(name, c, w, h, img, rx=(0, 0, 0)):
    """a sheet of paper with curled corners, really standing off the wall (faces -y before rotation)"""
    o = sheet(name, lambda u, v: ((u - .5) * w, -.004 - .030 * max(0, u - .62) ** 1.5 * (1 - v) * 3 - .02 * max(0, .25 - v) * u, (v - .5) * h), 12, 10, K.paint(name, "#ffffff", "#cdbfcb", img=img, at=.2)); uv = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = ((vi % 13) / 12, (vi // 13) / 10)
    o.location = c; o.rotation_euler = rx; return o


def haze(c, f, to=(250, 218, 188)):
    return "#%02x%02x%02x" % tuple(int(int(c[i:i + 2], 16) * (1 - f) + t * f) for i, t in zip((1, 3, 5), to))


def city(ns):
    """real houses seen from the third floor: near roofs, a middle row, a far skyline and the great Wall behind"""
    r = random.Random(21); WALLS = ("#d98e68", "#e3b985", "#c9737a", "#9fa8b4", "#d9a08a", "#b88a94")

    def house(x, y, top, w, d, col, f, roof, cols, sm=1.0):
        lit, sh_ = haze(col, f), haze(K.shade_of(col, .66), f * .9); W = M(lit, shade=sh_, blotch=.22, bscale=.6); T = M(haze("#f0dcc0", f), shade=haze("#a48ea4", f)); gl = [M(haze(c, f), shade=haze(c, f)) for c in ("#4d5f86", "#5f7597", "#ffd98a")]
        b = -9; ns(box("hs", (x + d / 2, y, (top + b) / 2), (d, w, top - b), W)); ns(box("co", (x + d / 2 - .1, y, top + .02), (d + .5, w + .45, .22), T, bev=.03)); z = top - 1.25 * sm; k = 0
        while z > -5:
            for q in range(cols):
                wy_ = y - w / 2 + w * (q + .5) / cols; g_ = gl[2] if r.random() < .16 else gl[int(r.random() * 2)]
                ns(box("wf", (x - .05, wy_, z), (.16, .92 * sm, 1.32 * sm), T)); o = ns(box("wg", (x - .12, wy_, z), (.10, .74 * sm, 1.14 * sm), g_)); ns(box("wv", (x - .18, wy_, z + .12), (.05, .055, 1.10 * sm), T)); ns(box("wh", (x - .18, wy_, z + .18 * sm), (.05, .74 * sm, .055), T)); ns(box("sl", (x - .20, wy_, z - .70 * sm), (.32, 1.10 * sm, .11), T))
                if f < .3 and r.random() < .3:
                    ns(box("pt", (x - .34, wy_, z - .55 * sm), (.22, .70, .18), M(haze("#b5563c", f)))); [ns(cushion("fl", (x - .36, wy_ - .26 + .17 * u, z - .36 * sm), (.24, .24, .26), M(haze("#6a9a5c", f), shade=haze("#44705c", f)), n=6)) for u in range(4)]
            for q in range(max(1, int(d / 1.6))):                             # the sunny side has windows too
                xx_ = x + d * (q + .5) / max(1, int(d / 1.6)); ns(box("sf", (xx_, y - w / 2 - .04, z), (.80 * sm, .12, 1.2 * sm), T)); ns(box("sg", (xx_, y - w / 2 - .09, z), (.62 * sm, .10, 1.02 * sm), gl[1]))
            z -= 2.15 * sm; k += 1
            ns(box("bl", (x - .06, y, z + 1.08 * sm), (.16, w + .02, .10), T))
        if roof == "tile":                                                     # pitched, with real rows of tiles
            h = w * .34; e = .35; A = [(x - e, y - w / 2 - e, top + .1), (x + d + e, y - w / 2 - e, top + .1), (x + d + e, y, top + h), (x - e, y, top + h), (x - e, y + w / 2 + e, top + .1), (x + d + e, y + w / 2 + e, top + .1)]
            rm = M(haze("#c25b45", f), shade=haze("#8a4456", f), blotch=.3, bscale=1.5); ns(mesh("rf", A, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4)], rm))
            for q in range(1, 7):
                t = q / 7
                for sg in (0, 4):
                    a_, b_ = Vector(A[sg]).lerp(Vector(A[3]), t), Vector(A[1 if sg == 0 else 5]).lerp(Vector(A[2]), t); ns(tube("tl", [a_ + up * .02, b_ + up * .02], .035, rm, res=1))
            ns(box("ch", (x + d * .35, y + w * .20, top + h * .95), (.5, .5, 1.1), M(haze("#a86850", f), shade=haze("#74506a", f)))); ns(box("cc", (x + d * .35, y + w * .20, top + h * .95 + .58), (.62, .62, .12), T))
        elif roof == "tank":
            m_ = M(haze("#9a6a50", f), shade=haze("#6c4c64", f)); ty = y + w * .15; [ns(tube("lg", [(x + 1 + a_, ty + b_, top), (x + 1 + a_ * .8, ty + b_ * .8, top + 1.0)], .05, T)) for a_ in (-.5, .5) for b_ in (-.5, .5)]; ns(cyl("tk", (x + 1, ty, top + 1.6), .75, 1.3, m_, n=18)); ns(cyl("tc", (x + 1, ty, top + 2.45), .85, .45, T, n=18, r2=.05)); ns(tube("an", [(x + .6, y - w * .3, top), (x + .6, y - w * .3, top + 1.7)], .03, T)); [ns(tube("ar", [(x + .6, y - w * .3 - .35, top + z_), (x + .6, y - w * .3 + .35, top + z_)], .022, T)) for z_ in (1.1, 1.35, 1.6)]
        else:
            ns(box("pp", (x + d / 2, y, top + .35), (d * .9, w * .9, .6), W)); ns(box("hu", (x + 1.2, y - w * .2, top + 1.0), (1.4, 1.3, 1.2), T))
    for i, (y, w, t, ro) in enumerate(((3.6, 3.9, -.5, "tile"), (7.9, 4.2, .5, "tile"), (12.4, 4.2, -.2, "tile"), (16.6, 4.0, .8, "tile"))):
        house(15 + (i % 2) * .8, y, t, w, 4, WALLS[i], .16, ro, 3)
    for i, (y, w, t, ro) in enumerate(((8.2, 5.0, 3.6, "tank"), (13.4, 4.6, 5.0, "flat"), (18.4, 5.0, 3.2, "tile"), (23.6, 4.8, 5.4, "tank"), (28.5, 4.6, 3.8, "flat"))):
        house(27 + (i % 2), y, t, w, 5, WALLS[(i + 3) % 6], .42, ro, 3, 1.05)
    for i in range(13):                                                       # skyline, almost dissolved in the light
        x, w = 58 + r.uniform(0, 8), r.uniform(4, 6.5); y = 14 + i * 4.4; t = r.uniform(6.5, 12.5); c = haze(WALLS[i % 6], .66); ns(box("fr", (x + 2, y, t / 2 - 5), (4, w, t + 10), M(c, shade=haze("#8f7f9c", .60))))
        for q in range(int(w / .95)):
            for z in range(int(t / 1.4) + 3):
                o = ns(box("fw", (x - .02, y - w / 2 + .6 + q * .95, t - 1.2 - z * 1.4), (.04, .42, .75), M(haze("#6f6f94" if r.random() < .8 else "#ffe2a0", .55), shade=haze("#6f6f94" if r.random() < .8 else "#ffe2a0", .55)))); o["noink"] = 1
    ns(box("WALL", (120, 60, 0), (4, 190, 30), M(haze("#8d8fae", .66), shade=haze("#7f7fa4", .62)))); [ns(box("WT", (117.5, -20 + q * 14, 1), (3, 3.4, 34), M(haze("#8486a8", .62), shade=haze("#76769c", .58)))) for q in range(13)]
    for (x, y, z, k) in ((9.6, 3.2, -1.1, 1.25), (10.4, 5.4, -1.5, 1.4), (11.2, 9.0, -1.7, 1.5)):     # tree crowns below the window
        tr = M(haze("#7fa85e", .10), shade=haze("#4c7a62", .12), blotch=.35, bscale=2.5); L_ = []
        for q in range(16):
            a = r.uniform(0, 6.3); e_ = r.uniform(-.4, 1.4); L_.append(ns(cushion("lf", (x + math.cos(a) * math.cos(e_) * k * .8, y + math.sin(a) * math.cos(e_) * k * .8, z + math.sin(e_) * k * .75), (.95, .95, .85), tr, (r.uniform(-.4, .4), r.uniform(-.4, .4), a), q, 10)))


def dress(rig, key, shoe, sole, col):
    """cloth volume: real wrinkles pressed into the trousers; shoes get a coloured sole"""
    for o in rig.children_recursive:
        n = o.name.lower(); mt = " ".join(m.name for m in o.data.materials if m) if o.type == "MESH" else ""
        if o.type != "MESH":
            continue
        if key in n or key in mt:
            pm = K.paint("pants_" + rig.name, col, K.shade_of(col, .60), at=.24, blotch=.12, bscale=9); o.data.materials.clear(); o.data.materials.append(pm)
            t = bpy.data.textures.new("wr_" + rig.name, "CLOUDS"); t.noise_scale = .085; t.noise_depth = 2; q = o.modifiers.new("fine", "SUBSURF"); q.levels = q.render_levels = 1; e = bpy.data.objects.new("wrE", None); COL.objects.link(e); e.scale = (1.7, 1.7, .62); w = o.modifiers.new("wr", "DISPLACE"); w.texture = t; w.texture_coords = "OBJECT"; w.texture_coords_object = e; w.strength = .034 / o.matrix_world.to_scale().x; w.mid_level = .42
        elif any(q in n or q in mt for q in shoe):
            mw = o.matrix_world; z0 = min((mw @ v.co).z for v in o.data.vertices); o.data.materials.append(M(sole)); k = len(o.data.materials) - 1
            for p in o.data.polygons:
                if (mw @ p.center).z < z0 + .022:
                    p.material_index = k


def build_room(g):
    shot, noshadow, mia = g["shot"], g["noshadow"], g["mia"]
    for i in range(6):
        g["hide"](g["CZ"][i])
    s_ = sun(SUN, 4.6); s_.data.angle = .010
    # ---------------------------------------------------------------- the shell: thick walls, so the sun only gets in through the window
    wa = K.paint("wallA", "#ecca9e", "#b89c96", blotch=.20, bscale=.9); wb = K.paint("wallB", "#e0bc94", "#a18792", blotch=.20, bscale=.9); trim = M("#f2e4cc", shade="#a493a8"); ce = K.paint("ceil", "#ecd8bc", "#ab929a", blotch=.2, bscale=.7)
    r = random.Random(7); y = YF; k = 0                                      # boards run toward the back wall, staggered ends
    for i in range(int((XW - XL) / .19) + 1):
        y = YF + r.uniform(-1.2, 0)
        while y < YB:
            ln = r.uniform(1.1, 1.9); c = ("#c08a5e", "#b47d54", "#c99567", "#a97450")[k % 4]; k += r.choice((1, 2, 3)); box("board", (XL + .095 + i * .19, y + ln / 2, -.02), (.187, ln - .004, .04), M(c, shade=("#75546a", "#6b4c64", "#7c5a6e", "#64485f")[k % 4], blotch=.3, bscale=2.2)); y += ln
    box("back", ((XW + XL) / 2, YB + .1, ZC / 2), (XW - XL + .4, .2, ZC), wa); box("left", (XL - .1, (YB + YF) / 2, ZC / 2), (.2, YB - YF, ZC), wb); box("ceiling", ((XW + XL) / 2, (YB + YF) / 2, ZC + .1), (XW - XL + .4, YB - YF + .4, .2), ce)
    for a, b, c, d in ((YF, WY[0], 0, ZC), (WY[1], YB, 0, ZC), (WY[0], WY[1], 0, WZ[0]), (WY[0], WY[1], WZ[1], ZC)):
        box("rwall", (XW + .1, (a + b) / 2, (c + d) / 2), (.2, b - a, d - c), wb)
    box("skb", ((XW + XL) / 2, YB - .015, .06), (XW - XL, .03, .12), trim, bev=.008); box("skr", (XW - .015, (YB + YF) / 2, .06), (.03, YB - YF, .12), trim, bev=.008)
    box("crb", ((XW + XL) / 2, YB - .03, ZC - .035), (XW - XL, .06, .07), trim, bev=.02); box("crr", (XW - .03, (YB + YF) / 2, ZC - .035), (.06, YB - YF, .07), trim, bev=.02)
    # ---------------------------------------------------------------- window with depth: frame, sashes, sill, curtains, the city outside
    ym, zm = sum(WY) / 2, sum(WZ) / 2; wy, wz = WY[1] - WY[0], WZ[1] - WZ[0]
    for (cy, cz, sy, sz) in ((WY[0], zm, .09, wz + .18), (WY[1], zm, .09, wz + .18), (ym, WZ[1], wy + .18, .09)):
        box("casing", (XW - .012, cy, cz), (.05, sy, sz), trim, bev=.01)
    box("sill", (XW - .05, ym, WZ[0] - .02), (.24, wy + .26, .045), trim, bev=.012)
    for cy, sy in ((WY[0] + .03, .05), (ym, .055), (WY[1] - .03, .05)):
        box("sash", (XW + .11, cy, zm), (.05, sy, wz), trim, bev=.006)
    for cz in (WZ[0] + .03, WZ[0] + wz * .66, WZ[1] - .03):
        box("rail", (XW + .11, ym, cz), (.045, wy, .045), trim, bev=.006)
    cm = K.paint("curt", "#d98c74", "#8a5872", at=.25, blotch=.18, bscale=3)
    for sg, a in ((-1, WY[0]), (1, WY[1])):
        def cur(u, v, a=a, sg=sg, t=0.0):
            pin = .62 + .38 * abs(v - .36) ** .8 * 1.6; q = u * .46 * min(1, pin); sw = (1 - v) ** 1.4 * (.022 * math.sin(1.5 * t + 2.2 * u + a) + .012 * math.sin(2.7 * t + 5 * u)) if t else 0; f = math.sin(u * 2 * math.pi * 6 + .6 * math.sin(v * 5) + 6 * sw) * .034 * (.55 + .6 * (1 - v)) + sw
            return (XW - .10 - f, a + sg * (.20 - q) if False else a + sg * (.26 - q), .30 + v * (ZC - .52) + .012 * math.sin(u * 37))
        CUR.append((sheet("curtain", cur, 120, 30, cm, .006), cur))
    tube("rod", [(XW - .10, WY[0] - .36, ZC - .20), (XW - .10, WY[1] + .36, ZC - .20)], .014, M("#7a5444")); [smooth(cushion("knob", (XW - .10, y_, ZC - .20), (.06, .06, .06), M("#7a5444"), n=8)) for y_ in (WY[0] - .38, WY[1] + .38)]
    city(noshadow)
    # ---------------------------------------------------------------- bed
    wd = M("#a2694a", shade="#5e3f58", blotch=.35, bscale=3); x0, x1, y0, y1 = -.95, 1.15, .72, 1.78
    for x, h in ((x0 - .04, 1.02), (x1 + .04, .66)):
        for y in (y0 + .03, y1 - .03):
            box("post", (x, y, h / 2), (.075, .075, h), wd, bev=.012); cushion("ball", (x, y, h + .035), (.10, .10, .10), wd, n=10)
        for z in ([.42, .90] if h > .9 else [.36, .58]):
            box("cross", (x, (y0 + y1) / 2, z), (.045, y1 - y0 - .08, .07), wd, bev=.01)
        for i in range(6):
            box("bar", (x, y0 + .16 + i * .148, (.42 + h - .1) / 2), (.028, .035, h - .52 if h > .9 else .22), wd, bev=.006)
    box("side", ((x0 + x1) / 2, y0 + .02, .27), (x1 - x0, .04, .17), wd, bev=.01); box("matt", ((x0 + x1) / 2, (y0 + y1) / 2, .43), (x1 - x0 - .02, y1 - y0 - .02, .20), M("#efe2cc", shade="#9a88a4"), bev=.05)

    def quilt(u, v):                                                          # lies on the mattress, then hangs over the front edge in folds
        x = x0 + .52 + u * (x1 - x0 - .54); s = v * 1.36; a = 1.00; hang = max(0, s - a); top = .555 + .014 * math.sin(x * 9 + s * 4) * math.sin(s * 7 + 1) + .010 * math.sin(x * 23 + 2 * math.sin(s * 5)); w = min(1, hang / .10)
        ang = w * math.pi / 2; R_ = .064; y = y1 - .04 - min(s, a) * (y1 - y0 - .02) / a * 1.0 - R_ * math.sin(ang); z = top - R_ * (1 - math.cos(ang)) - max(0, hang - .10)
        f = w * (.018 + .10 * max(0, hang - .06)) * math.sin(x * 17 + 1.2 * math.sin(x * 4)); y -= f + .012 * w; z += .035 * w * math.sin(x * 5 + 1) * (hang / .36)
        for px, py in ((-.12, .98), (0, 0)):
            if px:
                z -= 0 if w else .045 * math.exp(-((x - px) ** 2 + (y - py) ** 2) / .045)
        return (x, y, z)
    qp = os.path.join(TMPD, "quilt.png")                                      # patchwork
    if not os.path.exists(qp):
        im = Image.new("RGB", (1400, 1000)); d = ImageDraw.Draw(im); rr = random.Random(5); pal = ["#4f7ea6", "#6d9bb8", "#e2c48e", "#c9695f", "#7fa58a", "#3f6590", "#dba06a"]
        for i in range(14):
            for j in range(10):
                c = rr.choice(pal); d.rectangle([i * 100, j * 100, i * 100 + 99, j * 100 + 99], fill=c); q = rr.random(); c2 = rr.choice(["#f3e6cc", "#35507c", "#a84f50"])
                if q < .22:
                    [d.ellipse([i * 100 + a * 30 + 14, j * 100 + b * 30 + 14, i * 100 + a * 30 + 26, j * 100 + b * 30 + 26], fill=c2) for a in range(3) for b in range(3)]
                elif q < .42:
                    [d.line([i * 100, j * 100 + a, i * 100 + 99, j * 100 + a], fill=c2, width=5) for a in (20, 50, 80)]
                d.rectangle([i * 100 + 5, j * 100 + 5, i * 100 + 94, j * 100 + 94], outline="#efe0c0", width=2)
        im.save(qp)
    q = sheet("quilt", quilt, 150, 90, K.paint("quilt", "#ffffff", SH, img=qp), .022); uv = q.data.uv_layers.new()
    for p in q.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = ((vi % 151) / 150, 1 - (vi // 151) / 90)
    cushion("pil1", (-.67, 1.42, .64), (.50, .62, .24), M("#f6ecd8", shade="#a08fae"), (0, R(-24), R(6)), 1); cushion("pil2", (-.60, 1.05, .66), (.40, .42, .20), M("#d8a24e", shade="#8c6468"), (R(12), R(-50), R(14)), 2)
    # ---------------------------------------------------------------- furniture and the small things of two children
    shf = prop("wooden_bookshelf_worn", (-1.72, 1.55, 0), 0, .92, col="#b98058")[0]; bn = lambda n: int((re.search(r"book(\d+)", n) or [0, 0])[1])

    def rest(x, z, y=1.45):                                                  # height of the shelf board under this point
        i_ = shf.matrix_world.inverted(); ok, l_, *_ = shf.ray_cast(i_ @ Vector((x, y, z + .16)), (i_.to_3x3() @ Vector((0, 0, -1))).normalized()); return (shf.matrix_world @ l_).z if ok else z
    COLS = ("#b8504a", "#3f6c90", "#d9a548", "#5a8a6a", "#7a5a86", "#d8c8a8", "#c8764a")
    for (sx, sz, a, b) in ((-1.70, .40, 1, 20), (-1.95, .785, 1, 9), (-1.66, 1.175, 1, 18), (-1.86, 1.56, 5, 20)):
        prop("book_encyclopedia_set_01", (sx, 1.52, rest(sx + .1, sz)), r.uniform(-2, 2), .98, col=lambda n: COLS[bn(n) * 5 % 7], only=lambda n, a=a, b=b: a <= bn(n) <= b)
    prop("rubber_duck_toy", (-1.30, 1.42, rest(-1.30, .79)), 25, .62, col="#efb93c"); prop("potted_plant_02", (1.82, 1.50, .64), 30, .62, sat=1.35, gain=1.5)
    prop("ClassicNightstand_01", (1.60, 1.60, 0), 0, .92, col="#9c6248"); prop("alarm_clock_01", (1.44, 1.46, .642), 18, 1.1, col="#c9564e")
    for (x, y, c, a) in ((.98, -.62, "#d9a548", 12), (1.16, -.55, "#b8504a", -20), (1.07, -.60, "#3f6c90", 35)):
        z = .055 if c != "#3f6c90" else .165; box("cube", (x, y, z), (.11, .11, .11), M(c), (0, 0, R(a)), .008)
    rc = ("#b8605a", "#e4cba0", "#4f7a94", "#e4cba0", "#b8605a", "#dba06a", "#7a4a5e")                     # round braided rug
    for i, c in enumerate(rc):
        rad = 1.02 - i * .145; tube("rug%d" % i, [(.15 + (rad - .036 - .072 * q) * math.cos(t) * 1.15, -.35 + (rad - .036 - .072 * q) * math.sin(t) * .80, .012) for q in (0,) for t in [2 * math.pi * j / 90 for j in range(90)]], .036, M(c, shade=K.shade_of(c)), True); tube("rugb%d" % i, [(.15 + (rad - .108) * math.cos(t) * 1.15, -.35 + (rad - .108) * math.sin(t) * .80, .012) for t in [2 * math.pi * j / 90 for j in range(90)]], .036, M(c, shade=K.shade_of(c)), True)
    WALL = []
    for i, (x, z, w, a) in enumerate(((.58, 1.94, .32, -6), (-.02, 1.50, .28, 5), (1.36, 2.02, .32, 7), (.42, 1.62, .30, 4), (1.74, 1.86, .30, -5), (-.62, 2.02, .30, -5), (.78, 1.40, .27, 6), (1.72, 1.44, .30, 6), (.16, 2.06, .30, 8), (-1.02, 1.86, .30, 5), (1.36, 1.34, .28, -6), (-.36, 1.52, .27, -8), (.20, 1.76, .30, -3), (1.02, 2.10, .30, 3)) if g.get("ANIM") else ()):
        o = noshadow(paper("more%d" % i, (x, YB - .010 - .002 * i, z), w, w * .72, child_art(5 + i), (0, R(a), 0))); o.hide_render = True; WALL.append(o)
    for i, (x, z, w, a) in enumerate(((.98, 1.80, .42, -4), (1.46, 1.66, .34, 5), (-.30, 1.88, .36, 3), (1.05, 1.42, .30, -7), (-.72, 1.66, .30, 6))):
        paper("art%d" % i, (x, YB - .004, z), w, w * .72, child_art(i), (0, R(a), 0)); cushion("pin", (x, YB - .02, z + w * .32), (.026, .026, .026), M(COLS[i]), n=6)
    g_ = []
    for a, b, n in (((XL + .5, YB - .05, 2.32), (-.05, YB - .05, 2.36), 15), ((-.05, YB - .05, 2.36), (XW - .05, YB - .05, 2.30), 14)):          # little lights on a sagging wire
        a, b = Vector(a), Vector(b); pts = [a.lerp(b, i / 40) - up * .17 * 4 * (i / 40) * (1 - i / 40) for i in range(41)]; tube("wire", pts, .0035, M("#5a4458")); g_ += [a.lerp(b, (i + .5) / n) - up * (.17 * 4 * ((i + .5) / n) * (1 - (i + .5) / n) + .028) for i in range(n)]
    for i, p in enumerate(g_):
        o = noshadow(cushion("bulb", p, (.034, .034, .050), K.flat("bulb%d" % (i % 3), ("#ffd890", "#ffe8b8", "#ffc878")[i % 3], 1.0), n=8))
    cz = 2.02; tube("cord", [(.25, .1, ZC), (.25, .1, cz + .10)], .006, M("#4a3a4e")); vs = [(math.cos(t) * q, math.sin(t) * q, z) for q, z in ((.045, .13), (.06, .10), (.16, .03), (.215, -.06)) for t in [2 * math.pi * i / 40 for i in range(40)]]
    o = smooth(mesh("shade", vs, [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(3) for i in range(40)], M("#5f8f92", shade="#3c5a72"))); o.location = (.25, .1, cz + .02); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .008; noshadow(o); noshadow(cushion("lampb", (.25, .1, cz), (.09, .09, .10), M("#f6ead0", shade="#cbb6b0"), n=10))
    # ---------------------------------------------------------------- his number: a solid figure hanging above the head
    c = bpy.data.curves.new("num", "FONT"); c.body = "0"; c.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"); c.size = .32; c.extrude = .022; c.bevel_depth = .006; c.bevel_resolution = 2; c.align_x = "CENTER"; c.align_y = "CENTER"; c.materials.append(K.paint("num_mat", "#ff6a58", "#e04a4c", hi="#ffb09a", hi_at=.9)); no = bpy.data.objects.new("num", c); COL.objects.link(no); noshadow(no); no.pass_index = 5
    # what hangs above Mia: MIA_NUM = None shows nothing (the user decides)
    c = c.copy(); c.name = "ask"; c.body = MIA_NUM or " "; c.size = .22; c.extrude = .016; c.materials.clear(); c.materials.append(K.paint("ask_mat", "#dfe6ee", "#9aa6bc")); na = bpy.data.objects.new("ask", c); COL.objects.link(na); noshadow(na); na.pass_index = 5
    for rg in (hero, mia):                                                    # work in the rest pose
        for pb in rg.pose.bones:
            pb.matrix_basis = Matrix()
    bpy.context.view_layer.update(); dress(hero, "pant", ("shoe",), "#a9a0c4", "#54669e"); dress(mia, "pant", ("shoe",), "#d8707c", "#6f8cba")
    from mia_face import mia_png
    fm = K.flat("crease", "#27264a"); ink_ = K.flat("marker_ink", "#d8304e")
    REST = dict(draw=1.0, breath=0, hy=0, hr=0, hp=0, heyes="soft", hsmile=1.6, hlook=(.75, .05), hblink=0, mlean=0, my=0, mr=0, mp=0, meyes="open", mmouth="smile", mlook=(-.55, .15), lift=0, rest=0, num=0, t=0)

    def act(**kw):
        """one drawing of the scene: everything that moves"""
        a_ = dict(REST, **kw)
        for o in [o for o in bpy.data.objects if o.name.split(".")[0] in ("inf", "nib", "mk1", "mk2")]:
            bpy.data.objects.remove(o, do_unlink=True)
        for o, fn in CUR:
            if a_["t"]:
                for i, v in enumerate(o.data.vertices):
                    v.co = fn((i % 121) / 120, (i // 121) / 30, t=a_["t"])
                o.data.update()
        # ---------------------------------------------------------------- the two of them
        d = {"upperleg01__L": (-80, 0, -12), "upperleg01__R": (-86, 0, 9), "lowerleg01__L": (62, 0, 0), "lowerleg01__R": (98, 0, 0), "foot__L": (6, 0, 0), "foot__R": (14, 0, 0), "spine03": (11, 0, 0), "spine05": (7, 0, 0)}
        for i in (2, 3, 4, 5):
            for s in "LR":
                d["finger%d-1__%s" % (i, s)] = (12 + 4 * i, 0, 0); d["finger%d-2__%s" % (i, s)] = (18 + 5 * i, 0, 0); d["finger%d-3__%s" % (i, s)] = (12, 0, 0)
        rotw = lambda rg, b, a, ax: S.turn(rg, b, Matrix.Rotation(R(a), 3, ax))
        HP = Vector((-.14, .80, 0)); hy = 4; fy = 9; pose(hero, HP, hy, d, None, hz=0)
        z = min(P.bone_w(hero, "upperleg01.L").z, P.bone_w(hero, "upperleg01.R").z); hero.location.z += .545 + .075 * hero.scale.x - z; bpy.context.view_layer.update()
        f, s = P.fwd(hy), P.side_r(hy); rotw(hero, "spine04", 7, f); rotw(hero, "spine02", 8, up); rotw(hero, "spine03", a_["breath"] * .8, P.side_r(hy)); rotw(hero, "neck01", -5, f); rotw(hero, "head", fy + a_["hy"], up); rotw(hero, "head", -11 + a_["hr"], P.fwd(hy + fy)); rotw(hero, "head", 5 + a_["hp"], P.side_r(hy + fy)); bpy.context.view_layer.update(); T_ = {}      # he leans in to her and tips his head
        kn, hp, sh = (P.bone_w(hero, "%s.R" % q) for q in ("lowerleg01", "upperleg01", "upperarm01")); T_["R"] = (hp.lerp(kn, .80) + up * .095 + s * .03 - f * .05, sh + s * .30 - f * .40 - up * .5)
        hp, sh = (P.bone_w(hero, "%s.L" % q) for q in ("upperleg01", "upperarm01")); T_["L"] = (Vector((hp.x + .17, hp.y - .02, .64)), sh - s * .25 - f * .6 - up * .3)
        F.hand_ik(hero, T_); bpy.context.view_layer.update()
        S.aim_hand(hero, "R", (f - up * .35 - s * .12).normalized(), (-s).normalized()); S.aim_hand(hero, "L", (f * .8 - s * .5 - up * .25).normalized(), (f * .5 + s).normalized()); bpy.context.view_layer.update()
        face(hero, eyes=a_["heyes"], brows="calm", smile=a_["hsmile"], look=a_["hlook"], blink=a_["hblink"])
        hb = next(o for o in hero.children_recursive if o.name.startswith("Cylinder")); hc = sum((hb.matrix_world @ Vector(c) for c in hb.bound_box), Vector()) / 8; nrm = (hb.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); fw = P.fwd(hy + fy + a_["hy"]); fw = (fw - nrm * nrm.dot(fw)).normalized(); rt = nrm.cross(fw).normalized()
        dg = bpy.context.evaluated_depsgraph_get(); inv = hb.matrix_world.inverted(); pass
        rb = hb.dimensions.x / 2 * hero.scale.x if hb.dimensions.x > .33 else hb.dimensions.x / 2

        def onband(a, h, off=.004):                                                  # angle around the band (degrees, + = toward his left), height
            d_ = (fw * math.cos(R(a)) - rt * math.sin(R(a)))
            b_ = part(hero, "kai_head"); bi = b_.matrix_world.inverted(); best = None
            for o_ in (b_,):
                oi = o_.matrix_world.inverted(); st = hc + nrm * h + d_ * .6; ok, l_, n_, _ = o_.ray_cast(oi @ st, (oi.to_3x3() @ -d_).normalized())
                if ok:
                    w_ = o_.matrix_world @ l_
                    if best is None or (w_ - st).length < (best - st).length:
                        best = w_
            return best + d_ * off
        n_ = max(3, int(91 * a_["draw"])); pts = [onband(6 + 29 * math.sin(t), .060 + .027 * math.sin(2 * t)) for t in [2 * math.pi * i / 90 * 1.01 + 4.94 for i in range(n_)]]; o = noshadow(tube("inf", pts, .0062, ink_)); o["noink"] = 1; tip = pts[-1]
        # Mia kneels on the bed beside him, holds on to his shoulder and draws; her eyes are on what she does
        d = {"spine03": (4, 0, 0), "upperleg01__L": (-10, 0, -5), "upperleg01__R": (4, 0, 7), "lowerleg01__L": (84, 0, 0), "lowerleg01__R": (94, 0, 0), "foot__L": (38, 0, 0), "foot__R": (38, 0, 0)}; P.fist(d, "L", .62)
        for i in (2, 3, 4, 5):
            d["finger%d-1__R" % i] = (8, 0, 0); d["finger%d-2__R" % i] = (14, 0, 0); d["finger%d-3__R" % i] = (8, 0, 0)
        my = -84; pose(mia, (.43, .80, 0), my, d, None, headw=1.17, hz=0); f, s = P.fwd(my), P.side_r(my)
        z = min(P.bone_w(mia, "lowerleg01.L").z, P.bone_w(mia, "lowerleg01.R").z); mia.location.z += .615 - z; bpy.context.view_layer.update(); rotw(mia, "spine04", 9, P.side_r(my) * -1); rotw(mia, "spine02", 8, up); rotw(mia, "spine03", a_["mlean"], P.side_r(my) * -1); bpy.context.view_layer.update()
        if (P.bone_w(mia, "head") - P.bone_w(mia, "spine04")).dot(f) < 0:
            rotw(mia, "spine04", -18, P.side_r(my) * -1); bpy.context.view_layer.update()
        eye = P.bone_w(mia, "head") + up * .10; v = tip.lerp(hc, .5) - eye; ay = math.degrees(math.atan2(v.x, -v.y)); ay = -59 + (ay + 59) * .4
        rotw(mia, "head", ay - my - 8 + a_["my"], up); rotw(mia, "head", 9 + a_["mr"], P.fwd(ay)); rotw(mia, "head", a_["mp"], P.side_r(ay)); bpy.context.view_layer.update()
        out_ = (tip - hc); out_ = (out_ - nrm * nrm.dot(out_)).normalized(); sl, sh = P.bone_w(mia, "upperarm01.L"), P.bone_w(mia, "upperarm01.R"); lift = a_["lift"]; tip = tip + (out_ + up * .4) * lift; tip = tip.lerp(Vector((.10, .50, tip.z - .20)), a_["rest"]); sn = (tip - (hc - nrm * .02)).normalized(); dr = (sl - up * .10 - tip).normalized(); dr = (dr + sn * max(0, .62 - dr.dot(sn)) * 1.25).normalized(); wr = tip + dr * .108 - up * .030; hp_, kn_ = P.bone_w(mia, "upperleg01.R"), P.bone_w(mia, "lowerleg01.R"); th = hp_.lerp(kn_, .42) + f * .085 + s * .035      # the other hand rests on her own thigh
        F.hand_ik(mia, {"L": (wr, sl - s * .35 - up * .55), "R": (th, sh + s * .30 - f * .35 - up * .45)}); bpy.context.view_layer.update()
        S.aim_hand(mia, "R", (-up + f * .25 - s * .15).normalized(), (-s + f * .1).normalized()); bpy.context.view_layer.update()
        a = tip + out_ * .003; h_ = (P.bone_w(mia, "finger2-1.L") + P.bone_w(mia, "finger1-3.L", True)) / 2; ax = (h_ - a).normalized(); L_ = (h_ - a).length + .045; L_ = max(L_, .19); pass
        q = ax.to_track_quat("Z", "Y").to_euler()
        for nm, u0, u1, r0, r1, c in (("nib", 0, .014, .0025, .006, ink_), ("mk1", .014, .040, .0085, .0095, M("#d8304e", shade="#8c2848")), ("mk2", .040, L_, .0095, .0095, M("#f3e8d4", shade="#a493a8"))):
            o = cyl(nm, a + ax * (u0 + u1) / 2, r0, u1 - u0, c, n=16, r2=r1); o.rotation_euler = q; o.pass_index = 5
        def creases():                                                            # short brush strokes where the cloth bends
            for rg in (hero, mia):
                FREF.clear(); pt = [o_ for o_ in rg.children_recursive if "pant" in o_.name.lower() or any("pants_" in m.name for m in getattr(o_.data, "materials", []) if m)]; k_ = 1.0 if rg is hero else .72; sp = []
                for sd, q in (("L", 1), ("R", -1)):
                    sp += [("lowerleg01." + sd, .012 * q, .012, 18 * q, .085 * k_, .9), ("lowerleg01." + sd, -.010 * q, -.040, -24 * q, .070 * k_, -.8), ("lowerleg01." + sd, .015 * q, -.085, 30 * q, .055 * k_, .7), ("foot." + sd, .006, .055, 14, .080 * k_, .8), ("foot." + sd, -.008, .090, -16, .065 * k_, -.7), ("foot." + sd, .010, .125, 20, .050 * k_, .7), ("upperleg01." + sd, .02 * q, -.05 * k_, 38 * q, .075 * k_, .6)]
                folds(rg, pt, sp if rg is hero else [q for q in sp if "upper" not in q[0]], fm)
        def mface(**k):
            next(n for n in bpy.data.materials["mia_face"].node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(mia_png(TMPD, **k), check_existing=True)
        mface(eyes=a_["meyes"], mouth=a_["mmouth"], brows="up", look=a_["mlook"])
        top = max((o_.matrix_world @ Vector(v)).z for o_ in (part(hero, "kai_head"),) for v in o_.bound_box); np_ = Vector((hc.x, hc.y, top + .19)); np_.z += a_["num"]; no.location = np_; na.location = P.bone_w(mia, "head") + up * (.36 - a_["num"]); return dict(hc=hc, np=np_, creases=creases)

    ST = act()

    def view(name, p, t, roll, lens, **k):
        ST.update(k.pop("st", {}))
        aim(p, t, roll, lens); no.rotation_euler = (R(90), 0, math.atan2(sc.camera.location.y - ST["np"].y, sc.camera.location.x - ST["np"].x) + R(90)); na.rotation_euler = (R(90), 0, math.atan2(sc.camera.location.y - na.location.y, sc.camera.location.x - na.location.x) + R(90)); no.hide_render = k.pop("nonum", False); na.hide_render = no.hide_render or not MIA_NUM; ST["creases"](); bpy.context.view_layer.update(); m = sc.camera.matrix_world
        shot(name, grade="room", cam=[list(v) for v in m], fx=sc.camera.data.lens / 36, sun=list(SUN), win=[XW, *WY, *WZ], glow=[prj(ST["np"])] if not no.hide_render else [], bulbs=[prj(p_) for p_ in g_], **k)
    if g.get("ANIM"):
        return g["ANIM"](dict(act=act, view=view, ST=ST, wall=WALL, prj=prj, bulbs=g_))
    view("room_wide", (-1.22, -2.15, 1.42), (.34, .85, .98), -1.5, 25)
    m_ = (ST["hc"] + P.bone_w(mia, "head")) / 2; view("room_two", m_ + Vector((-.42, -1.45, .10)), m_ + Vector((.02, 0, .03)), 2, 40)
    h = P.bone_w(mia, "head"); view("room_mia", h + Vector((-.62, -.70, .02)), h + Vector((-.06, .02, .06)), 2, 42, nonum=True)
