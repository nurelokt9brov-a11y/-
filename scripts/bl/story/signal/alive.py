"""The hero as a living person: thick hair that moves in the wind, ears, long tails of the headband. alive.dress(t, wind) after he is posed.
wind = a world vector, metres a second or so (1 = breeze, 3 = flying)"""
import bpy, math, random
from mathutils import Vector, Matrix
import toonkit as K
O = {}; UP = Vector((0, 0, 1))


def _mesh(name, vs, fs, mat, idx):
    o = O.get(name)
    if o is None:
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.pass_index = idx; [setattr(p, "use_smooth", True) for p in me.polygons]; O[name] = o
    else:
        o.data.vertices.foreach_set("co", [c for v in vs for c in v]); o.data.update()
    return o


def _dir(az, el):
    """a direction on the head: az 0 = the face, 180 = the back; el 90 = the top"""
    a, e = math.radians(az), math.radians(el); return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def _locks():
    r = random.Random(11); L = []
    for el, n, ln, w in ((78, 5, .75, .36), (60, 9, .80, .36), (42, 12, .72, .34), (27, 13, .62, .32)):
        for i in range(n):
            az = -180 + 360 * (i + .5 * (el % 4 > 1)) / n + r.uniform(-7, 7)
            if el < 35 and abs(az) < 62:                                      # the forehead stays free for the headband and the face
                continue
            L.append((az, el + r.uniform(-4, 4), ln * r.uniform(.8, 1.25), w * r.uniform(.85, 1.15), r.uniform(0, 6.3)))
    for az, ln in ((-44, .50), (-26, .62), (-8, .54), (13, .66), (33, .52)):          # the fringe falls over the band
        L.append((az, 47, ln, .27, az * .1))
    for el, ln in ((8, .50), (-10, .44), (-28, .36)):                          # down to the nape
        for i in range(8):
            L.append((108 + i * 20.5 + el % 3 * 4, el, ln * r.uniform(.85, 1.2), .32, i * 1.3 + el))
    return L


LK = _locks()


def warm(k=(1.0, .75, .50)):
    """living skin instead of white"""
    for n in ("he_skin", "he_face"):
        t = bpy.data.materials[n].node_tree
        if "warm" not in t.nodes:
            e = next(x for x in t.nodes if x.type == "EMISSION"); l = e.inputs["Color"].links[0]; s = l.from_socket; v = t.nodes.new("ShaderNodeVectorMath"); v.name = "warm"; v.operation = "MULTIPLY"; v.inputs[1].default_value = k; t.links.new(s, v.inputs[0]); t.links.new(v.outputs[0], e.inputs["Color"])



def dress(t, wind=(0, 0, 0), hair=False, long=1.0, wide=1.0):
    bpy.context.view_layer.update(); hd = bpy.data.objects["kai_head"]; m = hd.matrix_world; q = m.to_3x3(); s = q.col[0].length; qi = (q * (1 / s)).inverted(); wl = qi @ Vector(wind); W = min(wl.length, 3.2); wn = wl.normalized() if W > .01 else Vector((0, 0, 0)); g = qi @ Vector((0, 0, -1)); R0 = max(v.co.length for v in hd.data.vertices)
    warm()
    if hair:
        _hair(t, m, q, wl, W, wn, g, R0)
    _tails(t, wind, m, q, W, R0, long, wide)


def _hair(t, m, q, wl, W, wn, g, R0):
    vs, fs = [], []; mat = O.get("mat") or K.paint("he_hair", "#3a2a35", "#1b1220", at=.32, hi="#7a5a68", hi_at=.80); O["mat"] = mat
    # the cap under the locks
    nu, nv = 40, 14
    for i in range(nu):
        az = -180 + 360 * i / nu; low = 34 if abs(az) < 58 else (34 - (abs(az) - 58) * 1.6 if abs(az) < 82 else -16 - 34 * min(1, (abs(az) - 82) / 50))
        for j in range(nv + 1):
            vs.append(_dir(az, low + (90 - low) * j / nv) * R0 * (1.045 if j else .99))
    for i in range(nu):
        for j in range(nv):
            a, b = i * (nv + 1) + j, (i + 1) % nu * (nv + 1) + j; fs.append((a, b, b + 1, a + 1))
    for az, el, ln, w, ph in LK:
        d = _dir(az, el); p = d * R0 * 1.0; back = Vector((0, .55, .12)); fr = abs(az) < 50 and el < 52
        flow = (d * .75 + back * (0 if fr else .8) + Vector((.25 * math.sin(ph), 0, 0)) + (Vector((.35, -.1, -.95)) if fr else Vector((0, 0, -.35 if el < 20 else .25)))).normalized(); n = 6; b0 = len(vs); L_ = ln * R0
        for i in range(n + 1):
            u = i / n; sw = math.sin(t * (5 + 3.2 * W) - u * 2.6 + ph) * (.04 + .13 * W) * u; v_ = (flow * (1 - .22 * W * u) + wn * W * .55 * u + g * .30 * u * u / (1 + W) + d.cross(flow) * sw * 1.2 + d * abs(sw) * .5).normalized()
            out = p.normalized(); side = v_.cross(out); side = side.normalized() if side.length > .05 else d.orthogonal().normalized(); wd = w * R0 * .5 * (1 - u ** 1.7) * (1.0 if i else .85) + .004 * R0; th = wd * .55
            vs += [p + side * wd, p + out * th, p - side * wd, p - out * th * .6]
            if i:
                a = b0 + 4 * (i - 1); fs += [(a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k) for k in range(4)]
            p = p + v_ * L_ / n
            if p.length < R0 * 1.03:
                p = p.normalized() * R0 * 1.03
        fs.append((b0 + 4 * n, b0 + 4 * n + 1, b0 + 4 * n + 2, b0 + 4 * n + 3))
    h = _mesh("he_hair", vs, fs, mat, 5); h.matrix_world = m
    # ears
    vs, fs = [], []; skin = bpy.data.materials["he_skin"]
    for sg in (-1, 1):
        c = Vector((sg * 1.0, .06, -.10)) * R0; b0 = len(vs); nu, nv = 14, 8
        for i in range(nu):
            for j in range(nv + 1):
                a, e = 2 * math.pi * i / nu, math.pi * j / nv; x = Vector((sg * .09 * math.sin(e) * math.cos(a), .15 * math.sin(e) * math.sin(a), .23 * math.cos(e))); vs.append(c + Matrix.Rotation(sg * .45, 3, "Z") @ x * R0)
        fs += [(b0 + i * (nv + 1) + j, b0 + i * (nv + 1) + j + 1, b0 + (i + 1) % nu * (nv + 1) + j + 1, b0 + (i + 1) % nu * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    c = Vector((0, -1.0, -.17)) * R0; b0 = len(vs)                              # a small nose
    for i in range(14):
        for j in range(9):
            a, e = 2 * math.pi * i / 14, math.pi * j / 8; x = Vector((.065 * math.sin(e) * math.cos(a), .10 * math.sin(e) * math.sin(a), .10 * math.cos(e))); x.y -= .045 * max(0, -math.cos(e)); vs.append(c + x * R0)
    fs += [(b0 + i * 9 + j, b0 + i * 9 + j + 1, b0 + (i + 1) % 14 * 9 + j + 1, b0 + (i + 1) % 14 * 9 + j) for i in range(14) for j in range(8)]
    _mesh("he_ears", vs, fs, skin, 5).matrix_world = m


def _tails(t, wind, m, q, W, R0, long=1.0, wide=1.0):
    # tails of the headband
    vs, fs = [], []; b_ = m @ (Vector((0, .98, .36)) * R0); back = (q @ Vector((0, 1, 0))).normalized(); Ww = Vector(wind)
    for ph, ln, sd in ((0, .62, .035), (1.7, .50, -.035)):
        p = b_ + q.col[0].normalized() * sd * .5 * wide; n = 28; ln *= long; b0 = len(vs); h_ = min(1, .2 + .4 * W)
        for i in range(n + 1):
            u = i / n; fl = math.sin(t * (7 + 5 * h_ * 2) - u * 7 + ph) * u; fy = math.cos(t * (6 + 4 * h_ * 2) - u * 5 + ph) * u; dr = (back * .6 * (1 - u) + Ww * .8 - UP * .8 / (1 + 1.2 * W) + UP * fl * (.15 + .4 * h_) + back.cross(UP) * fy * (.15 + .3 * h_)).normalized(); wd = (UP * .8 + back.cross(UP) * .4).normalized() * .024 * wide * (1 - .3 * u); wd = wd * (.12 if i == n else 1); vs += [p + wd, p - wd]; p = p + dr * ln / n
        fs += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(n)]
    new = "he_tails" not in O; o = _mesh("he_tails", vs, fs, bpy.data.materials["he_band"], 5)
    if new:
        k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = .010; k.offset = 0
