"""Part two: one of the mountains opens its eyes"""
from stage import *
from street_set import stand_pose
from mathutils import Quaternion
GI = {}; EP = os.environ["SPX"] + "/still/giant.blend"


def load():
    with bpy.data.libraries.load(EP) as (a, b):
        b.objects = list(a.objects)
    for o in b.objects:
        if o.name not in COL.objects:
            COL.objects.link(o)
        GI[o.name] = o
    for n in ("ISLE0", "ISLE1", "ISLE2", "CLIFF"):
        GI[n].hide_render = n != "CLIFF"
        for c in GI[n].children:
            c.hide_render = n != "CLIFF"


def isle(k, p, s, rz):
    for q in [GI["ISLE%d" % k]] + list(GI["ISLE%d" % k].children):
        o = bpy.data.objects.new("isl", q.data); COL.objects.link(o); o.location = p; o.scale = (s,) * 3; o.rotation_euler = (0, 0, R(rz)); o.visible_shadow = s > 2


def turnb(rig, n, q):
    pb = rig.pose.bones[n]; M_ = rig.matrix_world @ pb.matrix; c = M_.translation.copy(); pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c) @ M_); bpy.context.view_layer.update()


def aimb(rig, n, child, d):
    """turn bone n so that its child joint lies in direction d"""
    v = P.bone_w(rig, child) - P.bone_w(rig, n); turnb(rig, n, v.rotation_difference(Vector(d)))


def giant_pose(p, yaw=0, s=46, RA=((-.88, -.18, .30), (.10, -.62, .78)), LA=((.80, -.05, -.60), (.26, -.62, -.42)), lean=10, head=14, look=0):
    g = GI["GIANTRIG"]; g.location = p; g.scale = (s,) * 3; g.rotation_euler = (0, 0, R(yaw))
    for pb in g.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update(); X = Vector((1, 0, 0)); Z = Vector((0, 0, 1)); [turnb(g, n, Quaternion(X, R(a))) for n, a in (("spine05", lean * .3), ("spine03", lean * .4), ("spine01", lean * .3), ("neck01", head * .4), ("head", head * .6))]; turnb(g, "head", Quaternion(Z, R(look)))
    for sd, (a, b) in (("R", RA), ("L", LA)):
        aimb(g, "upperarm01." + sd, "lowerarm01." + sd, a); aimb(g, "lowerarm01." + sd, "wrist." + sd, b)
    return g


def build(need):
    s_ = sun((.86, .06, -.50), 5.0); s_.data.angle = .02; load(); GI["CLIFF"].location = (0, 0, 0)
    for i, (k, x, y, z, w, a) in enumerate(((0, -58, 118, 30, 3.0, 20), (1, -34, 165, 14, 2.6, 140), (2, 84, 160, 44, 3.4, 60), (1, -72, 88, 2, 1.7, 250), (0, 78, 100, 8, 1.7, 200), (2, -22, 185, 62, 2.0, 10), (1, 110, 185, 20, 3.4, 90))):
        isle(k, (x, y, z), w, a)
    r = random.Random(3); GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]


def rock_bit(i):
    r = random.Random(i); bm = bmesh.new(); [bm.verts.new((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) for _ in range(12)]; h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in h["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS"); me = bpy.data.meshes.new("cr"); bm.to_mesh(me); bm.free(); a = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); [setattr(a.data[j], "vector", v.co * .08) for j, v in enumerate(me.vertices)]; c = me.attributes.new("cav", "FLOAT", "POINT"); [setattr(q, "value", .7) for q in c.data]; me.materials.append(GI["GIANT"].data.materials[0]); return me


def ground(x, y):
    k = (x, y)
    if k not in GI:
        o = GI["CLIFF"]; bpy.context.view_layer.update(); ok, p, *_ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 30)), Vector((0, 0, -1))); GI[k] = (o.matrix_world @ p).z
    return GI[k]


def rise(q):
    g = giant_pose((13, 86, -60), s=56); hw = P.bone_w(g, "wrist.R"); hd = g.matrix_world @ g.pose.bones["head"].matrix
    for o, v, t0, w, k in GI["cr"]:
        a = (q.t + t0) % 1.8; o.scale = (k,) * 3; o.location = hw + v - up * (2 + 3 * a + 13 * a * a); o.rotation_euler = (w * a, w * 1.3 * a, w)
    x, y = -2.6, 4.6; gz = ground(x, y); stand_pose(hero, 1, (x, y, gz), 172, headw=1.0, kind="wait", hy=0, hp=-26); cz = ground(-1, -16) + 1.3 if False else gz + 1.2; hc = P.bone_w(g, "head"); f = Vector((0, -1, 0)); q3 = (g.matrix_world.to_3x3() @ g.pose.bones["head"].matrix.to_3x3() @ g.data.bones["head"].matrix_local.to_3x3().inverted()).normalized(); ey = [hc + q3 @ (Vector(g["eyes"][3 * j:3 * j + 3]) * 56) - up * .2 for j in (0, 1)]
    if os.environ.get("RAY"):                                                # where do parts of him lie that should not be there?
        me = GI["GIANT"].evaluated_get(bpy.context.evaluated_depsgraph_get()).data; import collections; C = collections.Counter(); go = GI["GIANT"]; mw = go.matrix_world
        for v, w in zip(me.vertices, go.data.vertices):
            p_ = mw @ v.co
            if p_.x < -30 and p_.z < 5:
                C[go.vertex_groups[max(w.groups, key=lambda q_: q_.weight).group].name] += 1
        print("RAY", C.most_common(5), flush=True)
    return dict(grade="epic", ink=.55, sunaz=13, time=q.t, hot=ey, mist=[(Vector((-10, 70, 8)), 26, .55), (Vector((40, 72, 14)), 24, .6), (Vector((10, 66, -4)), 40, .7), (Vector((-46, 60, 30)), 20, .4)], cam=((-1.6, -19, cz), (-.2, 10, cz + 10.8), 0, 20.5), nums=[(hc + up * 14.5, "30,000", 10000)])


SHOTS = [(0, lambda: show(hero), rise)]; END = 2
