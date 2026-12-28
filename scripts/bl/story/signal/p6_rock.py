"""a burning mountain that falls on a city: the rock, its cracks, its pieces, and how its fire lies on the screen"""
from p5_fight import *
from p5_stone import *
from mathutils import noise as NS
RK = {}


def hot_mat():
    """dark burnt stone; the attribute hot makes it glow from inside"""
    m = stone_mat("meteor", (.62, .50, .50), (.24, .13, .14), k=.10, bump=.7); nt = m.node_tree; N, L = nt.nodes, nt.links; o = next(n for n in N if n.type == "OUTPUT_MATERIAL"); s0 = o.inputs[0].links[0].from_socket; a = N.new("ShaderNodeAttribute"); a.attribute_name = "hot"; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .05; e[0].color = (0, 0, 0, 1); e[1].position = 1; e[1].color = (1, .80, .30, 1); x = e.new(.35); x.color = (.55, .03, .0, 1); x = e.new(.7); x.color = (1, .30, .02, 1)
    L.new(a.outputs["Fac"], r.inputs[0]); em = N.new("ShaderNodeEmission"); L.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.7; ad = N.new("ShaderNodeAddShader"); L.new(s0, ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); return m


def skin(me, f=1.9, off=0.0, wide=.06):
    """where the stone glows: thin cracks"""
    n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); h = np.empty(n, np.float32); sh = np.empty(n)
    for i, c in enumerate(co):
        v = Vector(c) * f + Vector((off, 0, 0)); a = NS.noise(v + NS.noise_vector(v * .9) * .35); b = NS.noise(v * 2.3 + Vector((9, 3, 1))); h[i] = max(max(0, 1 - abs(a) / wide), .7 * max(0, 1 - abs(b) / (wide * .8))) * min(1, max(0, .75 + 1.3 * NS.noise(v * .45))); sh[i] = 1 - .35 * min(1, h[i] * 2)
    for q in ("rc", "sh", "hot"):
        if q in me.attributes: me.attributes.remove(me.attributes[q])
    attrs(me, co * 3 + off, sh); at = me.attributes.new("hot", "FLOAT", "POINT"); at.data.foreach_set("value", h)


def rock(sub=7):
    """the meteor, radius about 1"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = random.Random(12); pl = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.80, .95)) for _ in range(22)]; cr = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.10, .30)) for _ in range(26)]
    for v in bm.verts:
        n = v.co.normalized(); k = min([1.0] + [d / n.dot(a) for a, d in pl if n.dot(a) > .3])
        for a, w in cr:
            g = (n - a).length / w
            if g < 1.35: k += w * (.26 * (g * g - 1) if g < 1 else .10 * (1.35 - g) / .35)
        v.co = n * k * (.98 + .055 * NS.hetero_terrain(n * 2.6, 1.0, 2.1, 6, .6))
    me = bpy.data.meshes.new("meteor"); bm.to_mesh(me); bm.free(); [setattr(f, "use_smooth", True) for f in me.polygons]; RK["m"] = hot_mat(); me.materials.append(RK["m"]); skin(me); o = RK["o"] = bpy.data.objects.new("meteor", me); COL.objects.link(o); return o


def shards(n=84):
    """what is left of it"""
    ms = []
    for i in range(12):
        me = rock_bit(40 + i); me.materials.clear(); me.materials.append(RK["m"]); skin(me, 1.3, i * 3.1, .10); ms.append(me)
    r = random.Random(8); RK["sh"] = []
    for i in range(n):
        v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.15, .92) ** .6; o = bpy.data.objects.new("shard", ms[i % 12]); COL.objects.link(o); o.hide_render = True; RK["sh"].append((o, v, r.uniform(-2, 2), r.random()))


def place(p, R_, spin=0.0):
    o = RK["o"]; o.hide_render = False; o.location = p; o.scale = (R_,) * 3; o.rotation_euler = (.3 + spin, .5 + spin * .6, .2)


def flat_(cam, p):
    """place on the screen, in lens lengths"""
    c, a = Vector(cam[0]), Vector(cam[1]); f = (a - c).normalized(); s = f.cross(up).normalized(); u = s.cross(f); q = Matrix.Rotation(-R(cam[2]), 3, f) @ (Vector(p) - c); d = max(.1, q.dot(f)); return q.dot(s) / d, -q.dot(u) / d


def comet(cam, p, back, R_, k=1.0, ln=5.0, tr=""):
    """its fire; back = where it comes from. Seen from the front the tail gets short"""
    p = Vector(p); b = Vector(back).normalized(); a0 = flat_(cam, p); a1 = flat_(cam, p + b * R_ * .5); an = math.atan2(a1[1] - a0[1], a1[0] - a0[0]); see = (p - Vector(cam[0])).normalized(); sn = math.sqrt(max(0, 1 - see.dot(b) ** 2)); return (p, "comet|%.4f|%.2f%s" % (an, max(2.0, 1.7 + (ln - 1.7) * sn), tr), k, R_ * 1.02)
