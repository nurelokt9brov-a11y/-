"""python3 rock_make.py <chars6.blend> <out.blend> : a man's body turned into a walking mountain (own skeleton, fists closed),
three islands and one cliff, all out of cracked layered rock with grown-over ledges and firs"""
import sys, math, random, time
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree
R = math.radians; bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); ch = bpy.data.objects["CHAMP"]


def cells(p, s, seed):
    d, q = noise.voronoi(p * s + Vector((seed, 0, 0))); return d[1] - d[0], noise.cell(q[0] * 9.7)


def carve(me, u, seed, grow_=1.0, face=None):
    """u = size of the big blocks. Everything is done along the first normals: blocks, ledges, cracks, grain"""
    n = len(me.vertices); no = [v.normal.copy() for v in me.vertices]; co = [v.co.copy() for v in me.vertices]
    for v, p, q in zip(me.vertices, co, no):
        w = p + noise.noise_vector(p / u * .8) * u * .22; f1, c1 = cells(w, .62 / u, seed); f2, c2 = cells(w * 1.0, 1.7 / u, seed + 5); h = (c1 - .5) * .30 + (c2 - .5) * .13
        h -= .24 * max(0, 1 - f1 / .10) ** 1.3 + .09 * max(0, 1 - f2 / .12); s = p.z / u * 2.3 + noise.noise(p / u * .9) * .9; l = s - math.floor(s); h += .10 * (l ** 3 - .25) * (1 - abs(q.z)); h += .075 * (noise.hetero_terrain(p / u * 3.1, 1.0, 2.1, 5, .6) - .9) * .6; v.co = p + q * h * u * grow_ * (1 if face is None or (p - face).length > .16 else .42)
    me.update()


def remesh(o, vox):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; m.use_smooth_shade = True; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; return me


def img(p, nc=False):
    i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = "Non-Color" if nc else "sRGB"; return i


T = "/home/user/-/assets/ph/tex/"


def rock_mat(name, s, tint=(.80, .74, .78), moss=.55, amb=(.13, .115, .19)):
    """s = tiles per unit of the rest shape"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = "rc"; nz = N.new("ShaderNodeAttribute"); nz.attribute_name = "rn"
    def tex(f, k, nc=False):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (k,) * 3; L.new(at.outputs["Vector"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = img(T + f, nc); t.projection = "BOX"; t.projection_blend = .25; L.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    def mix(f, a, b, mode="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            L.new(v, x.inputs[i]) if hasattr(v, "links") else setattr(x.inputs[i], "default_value", v)
        return x.outputs[2]
    def rng(v, a, b):
        q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = b; L.new(v, q.inputs[0]); return q.outputs[0]
    def noi(k, d=5):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = k; n.inputs["Detail"].default_value = d; L.new(at.outputs["Vector"], n.inputs["Vector"]); return n.outputs[0]
    a = mix(rng(noi(s * .7), .42, .58), tex("cliff_side/Diffuse.jpg", s), tex("rock_face_03/Diffuse.jpg", s * .8)); grey = mix(.55, a, mix(1, (.5, .5, .55, 1), a, "SOFT_LIGHT")); a = mix(1, grey, tint + (1,), "MULTIPLY")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(nz.outputs["Vector"], sp.inputs[0]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L.new(noi(s * 2.4), ad.inputs[0]); ad.inputs[1].default_value = .9; L.new(sp.outputs[2], ad.inputs[2]); g = mix(1, mix(.5, tex("aerial_grass_rock/Diffuse.jpg", s * 1.7), tex("aerial_rocks_02/Diffuse.jpg", s)), (.62, .95, .50, 1), "MULTIPLY"); c = mix(rng(ad.outputs[0], moss + .45, moss + .62), a, g)
    cr = N.new("ShaderNodeAttribute"); cr.attribute_name = "cav"; c = mix(rng(cr.outputs["Fac"], .30, .62), mix(1, c, (.20, .17, .24, 1), "MULTIPLY"), c); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .75; bp.inputs["Distance"].default_value = .35 / s * .12; L.new(mix(rng(noi(s * .7), .42, .58), tex("cliff_side/Displacement.jpg", s, True), tex("rock_face_03/Displacement.jpg", s * .8, True)), bp.inputs["Height"])
    d = N.new("ShaderNodeBsdfDiffuse"); L.new(c, d.inputs[0]); L.new(bp.outputs[0], d.inputs["Normal"]); e = N.new("ShaderNodeEmission"); L.new(mix(1, c, amb + (1,), "MULTIPLY"), e.inputs[0]); e.inputs[1].default_value = 1.6; s_ = N.new("ShaderNodeAddShader"); L.new(d.outputs[0], s_.inputs[0]); L.new(e.outputs[0], s_.inputs[1]); o = N.new("ShaderNodeOutputMaterial"); L.new(s_.outputs[0], o.inputs[0]); return m


def fir_mat():
    m = bpy.data.materials.new("fir"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (.045, .085, .035, 1); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.008, .013, .014, 1); s = nt.nodes.new("ShaderNodeAddShader"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(d.outputs[0], s.inputs[0]); nt.links.new(e.outputs[0], s.inputs[1]); nt.links.new(s.outputs[0], o.inputs[0]); return m


FIR = fir_mat()


def firs(o, n, h, seed, up_=.70, weights=False):
    """little firs on the ledges, grown into the same mesh"""
    r = random.Random(seed); me = o.data; nv = len(me.vertices); no = np.zeros(nv * 3, np.float32); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3); co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); C = np.where(no[:, 2] > up_)[0]
    if not len(C): return
    V, F, src = [], [], []; cl = [int(r.choice(C)) for _ in range(max(1, n // 9))]; kd = kdtree.KDTree(len(C)); [kd.insert(co[i], int(i)) for i in C]; kd.balance()
    for _ in range(n):                                                       # they stand in groups, not evenly
        p = Vector(co[r.choice(cl)]) + Vector((r.gauss(0, 1), r.gauss(0, 1), 0)) * h * 3.2; q, i, _d = kd.find(p); k = h * r.uniform(.45, 1.25); w = k * .20; a0 = r.random() * 6
        for lv in range(3):
            z0, z1, w_ = k * (.12 + .26 * lv), k * (.55 + .225 * lv), w * (1 - .27 * lv); b = len(V); V += [(q.x + w_ * r.uniform(.7, 1.2) * math.cos(a0 + j * 1.0472), q.y + w_ * r.uniform(.7, 1.2) * math.sin(a0 + j * 1.0472), q.z + z0 - .1 * k) for j in range(6)] + [(q.x, q.y, q.z + z1)]; F += [(b + j, b + (j + 1) % 6, b + 6) for j in range(6)]; src += [i] * 7
    t = bpy.data.meshes.new("firs"); t.from_pydata(V, [], F); t.materials.append(FIR); f = bpy.data.objects.new(o.name + "_firs", t); bpy.context.scene.collection.objects.link(f); f["src"] = src; return f


def finish(o, vox):
    """rest place, rest normal and hollow (0..1) are kept in the mesh, so that the paint moves with the stone"""
    me = o.data; n = len(me.vertices); co = np.zeros(n * 3, np.float32); me.vertices.foreach_get("co", co); no = np.zeros(n * 3, np.float32); me.vertices.foreach_get("normal", no)
    for nm, v in (("rc", co), ("rn", no)):
        a = me.attributes.new(nm, "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", v)
    c = co.reshape(-1, 3); nn = no.reshape(-1, 3); e = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); avg = c.copy(); cnt = np.ones(n)
    s = c.copy()
    for _ in range(7):                                                       # smoothed surface: what lies under it is a hollow
        acc = np.zeros_like(s); k = np.zeros(n); np.add.at(acc, e[:, 0], s[e[:, 1]]); np.add.at(acc, e[:, 1], s[e[:, 0]]); np.add.at(k, e[:, 0], 1); np.add.at(k, e[:, 1], 1); s = acc / np.maximum(k, 1)[:, None]
    h = ((c - s) * nn).sum(1) / vox; a = me.attributes.new("cav", "FLOAT", "POINT"); a.data.foreach_set("value", np.clip(.5 + h * .22, 0, 1).astype(np.float32)); [setattr(p, "use_smooth", True) for p in me.polygons]


def blob(name, L, vox, u, seed, mat):
    bm = bmesh.new()
    for p, q in L:
        nw = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)["verts"]; [setattr(v, "co", Vector((v.co.x * q[0], v.co.y * q[1], v.co.z * q[2])) + Vector(p)) for v in nw]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); print(name, [round(x, 1) for x in o.dimensions], flush=True); remesh(o, vox); carve(o.data, u, seed); o.data.materials.clear(); o.data.materials.append(mat); finish(o, vox); return o


if __name__ == "__main__":
    T0 = time.time(); sc = bpy.context.scene; ch.location = (0, 0, 0); ch.rotation_euler = (0, 0, 0); ch.scale = (1, 1, 1)
    for pb in ch.pose.bones:
        pb.matrix_basis = Matrix(); pb.rotation_mode = "XYZ"; n = pb.name
        if n.startswith("finger") and n[6] in "2345":
            pb.rotation_euler = (R({"1": 70, "2": 85, "3": 55}[n[8]]), 0, 0)
        if n.startswith("finger1"):
            pb.rotation_euler = (R({"1": 0, "2": 10, "3": 10}[n[8]]), 0, 0)
    [setattr(ch.pose.bones["wrist." + sd], "scale", (1.55,) * 3) for sd in "LR"]; [setattr(ch.pose.bones["finger1-1." + sd], "scale", (.35,) * 3) for sd in "LR"]; ch.pose.bones["jaw"].rotation_euler = (R(9), 0, 0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in ch.children_recursive:
        if o.type == "MESH" and o.name in ("Human.001", "ch_belt", "ch_wrapL", "ch_wrapR", "Human.cortu_cargo_pants.001", "ch_tank", "Human.toigo_ankle_boots_male"):
            e = o.evaluated_get(dg); bm = bmesh.new(); bm.from_mesh(e.to_mesh()); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.holes_fill(bm, edges=[q for q in bm.edges if q.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); b = len(V); V += [e.matrix_world @ v.co for v in bm.verts]; F += [tuple(b + v.index for v in p.verts) for p in bm.faces]; bm.free(); e.to_mesh_clear()
    mw_ = ch.matrix_world; J = lambda n, t=False: mw_ @ (ch.pose.bones[n].tail if t else ch.pose.bones[n].head)
    def rod(a, b_, r0, r1):                                                  # solid core of a limb, so that nothing stays hollow
        bm = bmesh.new(); m_ = Matrix.Translation((a + b_) / 2) @ (b_ - a).to_track_quat("Z", "Y").to_matrix().to_4x4(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r0, radius2=r1, depth=(b_ - a).length, matrix=m_); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r0, matrix=Matrix.Translation(a)); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r1, matrix=Matrix.Translation(b_)); bm.verts.index_update(); k = len(V); V.extend(v.co.copy() for v in bm.verts); F.extend(tuple(k + v.index for v in p.verts) for p in bm.faces); bm.free()
    for sd in "LR":
        rod(J("upperarm01." + sd), J("lowerarm01." + sd), .104, .088); rod(J("lowerarm01." + sd), J("wrist." + sd), .092, .066); rod(J("upperleg01." + sd), J("lowerleg01." + sd), .115, .080); rod(J("lowerleg01." + sd), J("foot." + sd), .080, .060); rod(J("neck01"), J("upperarm01." + sd), .085, .088)
    def ball(c, r):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); bm.verts.index_update(); k = len(V); V.extend(Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c) for v in bm.verts); F.extend(tuple(k + v.index for v in p.verts) for p in bm.faces); bm.free()
    for sd in "LR":                                                          # a whole fist
        a = J("wrist." + sd); b_ = J("finger3-1." + sd); rod(a, b_, .062, .074); rod(J("finger2-1." + sd), J("finger5-1." + sd), .070, .062)
    for c, r in (((0, -.055, 1.915), (.088, .105, .112)), ((0, -.095, 1.822), (.072, .072, .042)), ((0, -.080, 1.850), (.078, .080, .05)), ((.034, -.150, 1.930), (.042, .028, .016)), ((-.034, -.150, 1.930), (.042, .028, .016)), ((0, -.166, 1.898), (.013, .020, .034)), ((0, -.180, 1.880), (.018, .018, .014)), ((.050, -.120, 1.874), (.030, .034, .022)), ((-.050, -.120, 1.874), (.030, .034, .022)), ((0, -.158, 1.836), (.036, .018, .010)), ((0, -.155, 1.812), (.032, .022, .013)), ((.088, -.04, 1.89), (.014, .025, .034)), ((-.088, -.04, 1.89), (.014, .025, .034))):
        ball(c, r)
    rod(J("spine03"), J("neck01"), .15, .10); rod(J("neck01"), J("head"), .090, .082); rod(J("spine05"), J("spine03"), .15, .15); EYES = [sum((bpy.data.objects["ch_eye_w%d" % s].matrix_world @ v.co for v in bpy.data.objects["ch_eye_w%d" % s].data.vertices), Vector()) / 362 for s in (1, -1)]; print("eyes", EYES)
    me = bpy.data.meshes.new("GIANT"); me.from_pydata(V, [], F); g = bpy.data.objects.new("GIANT", me); sc.collection.objects.link(g); hb = ch.pose.bones; hd = hb["head"].head.copy(); print("body", len(V), "head", tuple(hd), "top", max(v.z for v in V), "neck", tuple(hb["neck01"].head), flush=True)
    remesh(g, .0045); bm = bmesh.new(); bm.from_mesh(g.data); seen, best = set(), []
    for v0 in bm.verts:                                                      # one body, no loose crumbs
        if v0 not in seen:
            st, comp = [v0], []; seen.add(v0)
            while st:
                v = st.pop(); comp.append(v); [(seen.add(q), st.append(q)) for q in (e.other_vert(v) for e in v.link_edges) if q not in seen]
            best.append(comp)
    best.sort(key=len); print("parts", [len(c) for c in best][-6:]); [bmesh.ops.delete(bm, geom=c, context="VERTS") for c in best[:-1]]; bm.to_mesh(g.data); bm.free(); print("remesh", len(g.data.vertices), time.time() - T0, flush=True); carve(g.data, .105, 3, .62, Vector((0, -.12, 1.88)))
    for v in g.data.vertices:                                                # deep sockets, heavy brow over them
        for e_ in EYES:
            d = v.co - e_; k = math.exp(-((d.x / .026) ** 2 + (d.z / .013) ** 2)) * (abs(d.y) < .06); v.co.y += .030 * k; k2 = math.exp(-((d.x / .034) ** 2 + ((d.z - .026) / .012) ** 2)) * (abs(d.y) < .06); v.co.y -= .016 * k2
    g.data.update(); g.data.materials.clear(); g.data.materials.append(rock_mat("g_rock", 1.55)); finish(g, .0045); print("carved", time.time() - T0, flush=True)
    rig = ch.copy(); rig.data = ch.data.copy(); rig.name = "GIANTRIG"; rig["eyes"] = [c for e_ in EYES for c in (e_ - J("head"))]; rig.animation_data_clear(); sc.collection.objects.link(rig); bpy.ops.object.select_all(action="DESELECT"); rig.hide_viewport = False; bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode="POSE"); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode="OBJECT")
    hu = bpy.data.objects["Human.001"]; e = hu.data; kd = kdtree.KDTree(len(e.vertices)); H = hu.evaluated_get(dg); mw = hu.matrix_world                    # weights: from the nearest point of the posed skin
    md = [(m, m.show_viewport) for m in hu.modifiers]; [setattr(m, "show_viewport", m.type == "ARMATURE") for m in hu.modifiers]; bpy.context.view_layer.update(); H = hu.evaluated_get(bpy.context.evaluated_depsgraph_get()); hm = H.to_mesh(); assert len(hm.vertices) == len(e.vertices); [kd.insert(H.matrix_world @ v.co, i) for i, v in enumerate(hm.vertices)]; kd.balance(); bn = set(rig.data.bones.keys()); nm = {q.index: "wrist." + q.name[-1] if q.name.startswith(("finger", "metacarpal")) else q.name for q in hu.vertex_groups}
    def skin(o, where):
        G = {}
        for i, p in enumerate(where):
            w = {}
            for _, j, d in kd.find_n(p, 4 if abs(p.x) > .42 or p.z > 1.2 else 40):
                for q in e.vertices[j].groups:
                    if nm[q.group] in bn and not (abs(p.x) < .42 and p.z < 1.2 and nm[q.group].startswith(("wrist", "lowerarm"))):
                        w[nm[q.group]] = w.get(nm[q.group], 0) + q.weight / (d + .004)
            s = sum(w.values()) or 1; [G.setdefault(k, []).append((i, v / s)) for k, v in w.items() if v / s > .02]
        for k, L in G.items():
            vg = o.vertex_groups.new(name=k); [vg.add((i,), w, "REPLACE") for i, w in L]
        o.parent = rig; m = o.modifiers.new("a", "ARMATURE"); m.object = rig
    f = firs(g, 900, .016, 5); src = list(f["src"]); C = [v.co.copy() for v in g.data.vertices]; skin(g, C); skin(f, [C[i] for i in src]); del f["src"]; print("skinned", time.time() - T0, flush=True); keep = [rig, g, f]
    im = rock_mat("i_rock", .16, moss=.30); r = random.Random(2)
    for k in range(3):                                                       # islands about 10 units wide, top near z = 0
        L = [((0, 0, -.9), (5.2, 3.9, 1.0)), ((r.uniform(-1, 1), 0, -2.6), (3.6, 2.9, 2.0)), ((r.uniform(-1, 1), .2, -4.6), (2.1, 1.8, 2.4)), ((r.uniform(-1, 1), 0, -6.8), (1.0, .9, 2.2))] + [((r.uniform(-3.6, 3.6), r.uniform(-2.2, 2.2), -2.2 - r.random()), (r.uniform(.7, 1.3), r.uniform(.7, 1.3), r.uniform(1.2, 2.4))) for _ in range(9)] + [((r.uniform(-3, 3), r.uniform(-.5, 2.2), r.uniform(0, .5)), (r.uniform(.5, 1.0), r.uniform(.5, .9), r.uniform(.6, 1.9))) for _ in range(4)]
        o = blob("ISLE%d" % k, L, .085, 1.5, 20 + k, im); f = firs(o, 420, .34, 60 + k, .80); del f["src"]; f.parent = o; keep += [o, f]
    cm = rock_mat("c_rock", .22, moss=.34); L = [((0, -9, -4.4), (9, 10, 4.2)), ((-1.5, 0, -3.2), (4.6, 5.0, 3.0)), ((-2.6, 4.0, -2.6), (2.5, 2.9, 2.3)), ((6, -4, -4.6), (5, 6, 3.6)), ((-9, -4, -4.4), (5, 6, 3.4))] + [((r.uniform(-10, 9), r.uniform(-6, 2), r.uniform(-2.4, -1.2)), (r.uniform(.5, 1.5),) * 3) for _ in range(16)]
    o = blob("CLIFF", L, .085, 1.6, 44, cm); keep += [o]; print("all", time.time() - T0, [(q.name, len(q.data.vertices)) for q in keep if q.type == "MESH"], flush=True)
    bpy.data.libraries.write(sys.argv[2], set(keep), fake_user=True); print("DONE", flush=True)
