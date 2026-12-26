"""real masonry for part two: every stone is its own body with worn edges, chipped corners, own colour; broken concrete; nothing hangs in the air"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector
TXR = "/home/user/-/assets/ph/tex/"; _T = {}


def stone_mat(name, tint=(1.0, .90, .96), amb=(.27, .21, .32), moss=.0, k=.21, path=TXR + "rock_face_03/", bump=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rc"; sh = N.new("ShaderNodeAttribute"); sh.attribute_name = "sh"
    def tex(f, s, nc=False):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (s,) * 3; L.new(at.outputs["Vector"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); i = bpy.data.images.load(f, check_existing=True); i.colorspace_settings.name = "Non-Color" if nc else "sRGB"; t.image = i; t.projection = "BOX"; t.projection_blend = .2; L.new(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    def mix(f, a, b, mode="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)): L.new(v, x.inputs[i]) if hasattr(v, "links") else setattr(x.inputs[i], "default_value", v)
        return x.outputs[2]
    c = mix(1.0, tex(path + "Diffuse.jpg", k), tint + (1,), "MULTIPLY"); bw = N.new("ShaderNodeRGBToBW"); L.new(c, bw.inputs[0]); c = mix(.5, c, bw.outputs[0])
    c = mix(1.0, c, (1.25 * tint[0], 1.15 * tint[1], 1.25 * tint[2], 1), "MULTIPLY")
    if moss:
        g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], sp.inputs[0]); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .55; n.inputs["Detail"].default_value = 6; w = N.new("ShaderNodeNewGeometry"); L.new(w.outputs["Position"], n.inputs["Vector"])
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(sp.outputs[2], a.inputs[0]); L.new(n.outputs[0], a.inputs[1]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = 1 - moss; r.inputs["From Max"].default_value = 1.10 - moss; L.new(a.outputs[0], r.inputs[0]); c = mix(r.outputs[0], c, mix(1.0, tex(TXR + "aerial_grass_rock/Diffuse.jpg", k * 1.4), (.62, .90, .50, 1), "MULTIPLY"))
    c = mix(1.0, c, sh.outputs["Color"], "MULTIPLY"); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .05; dp = path + "Displacement.jpg"
    d = N.new("ShaderNodeBsdfDiffuse"); L.new(c, d.inputs[0])
    if bump: L.new(tex(dp, k, True), b.inputs["Height"]); L.new(b.outputs[0], d.inputs["Normal"])
    e = N.new("ShaderNodeEmission"); L.new(mix(1.0, c, amb + (1,), "MULTIPLY"), e.inputs[0]); e.inputs[1].default_value = 1.5; s = N.new("ShaderNodeAddShader"); L.new(d.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); o = N.new("ShaderNodeOutputMaterial"); L.new(s.outputs[0], o.inputs[0]); return m


def cube_(n):
    """surface of a box as a net of n cells, welded"""
    if n not in _T:
        ids, F = {}, []; v = lambda *p: ids.setdefault(p, len(ids))
        for ax in range(3):
            a, b = (ax + 1) % 3, (ax + 2) % 3
            for sd in (0, n[ax]):
                for i in range(n[a]):
                    for j in range(n[b]):
                        q = []
                        for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): p = [0] * 3; p[ax] = sd; p[a] = i + x; p[b] = j + y; q.append(v(*p))
                        F.append(q if sd else q[::-1])
        _T[n] = (np.array(list(ids)) / np.array(n) * 2.0 - 1, np.array(F))
    return _T[n]


class Stones:
    def __init__(s): s.v, s.f, s.rc, s.sh, s.n = [], [], [], [], 0

    def add(s, c, ax, half, seed, res=.2, rnd=.07, rough=.03, shade=None, chip=.5, core=False):
        """c centre, ax three unit axes (rows), half sizes; core = a plain dark body inside so that no light comes through the joints"""
        r = random.Random(seed); h = np.array(half, float); ax = np.array([tuple(a) for a in ax]); c = np.array(tuple(c)); p, F = cube_(tuple(max(2, min(12, int(round(2 * x / res)))) for x in half)); w = p * h; rnd = min(rnd, h.min() * .6); q = np.clip(w, rnd - h, h - rnd); d = w - q; l = np.linalg.norm(d, axis=1, keepdims=True); nn = d / np.maximum(l, 1e-6); w = q + nn * np.minimum(l, rnd)
        k = np.array([r.uniform(0, 99) for _ in range(3)]); wob = np.sin(w @ np.array([2.3, 3.1, 1.7]) + k[0]) * .5 + np.sin(w @ np.array([-5.1, 4.3, 6.2]) + k[1]) * .32 + np.sin(w @ np.array([11., -9, 8]) + k[2]) * .2; w = w + nn * (wob * rough)[:, None]
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    if r.random() < chip:
                        m = r.uniform(.12, .42) * min(1.0, h.min() * 2.2); n_ = np.array([sx * r.uniform(.5, 1), sy * r.uniform(.5, 1), sz * r.uniform(.5, 1)]); n_ /= np.linalg.norm(n_); o = (w - h * [sx, sy, sz]) @ n_ + m * .55; w = w - np.maximum(o, 0)[:, None] * n_      # a corner knocked off, flat
        e = np.clip((h - np.abs(w)) / .10, 0, 1); e = np.sort(e, axis=1)[:, 1]; t = (r.uniform(.78, 1.12) if shade is None else shade); s._put(c + w @ ax, F, w @ ax + k, t * (.62 + .38 * e))
        if core:
            p, F = cube_((1, 1, 1)); s._put(c + (p * (h + [.03, .03, .03]) - p * [0, .14, 0]) @ ax, F, p + k, np.full(len(p), .16))

    def _put(s, v, F, rc, sh): s.v.append(v); s.f.append(F + s.n); s.rc.append(rc); s.sh.append(sh); s.n += len(v)

    def make(s, name, mat, col, warp=None):
        v = np.concatenate(s.v); v = warp(v) if warp else v; f = np.concatenate(s.f); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); attrs(me, np.concatenate(s.rc), np.concatenate(s.sh)); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); col.objects.link(o); print("STONES", name, len(v)); return o


def attrs(me, rc, sh):
    a = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.asarray(rc, np.float32).ravel()); a = me.attributes.new("sh", "FLOAT_COLOR", "POINT"); sh = np.asarray(sh, np.float32); a.data.foreach_set("color", np.stack([sh, sh, sh, np.ones_like(sh)], 1).ravel())


def chunks(name, items, mat, col, seed=1):
    """broken concrete: items = (x, y, ground z, size). Pieces of slabs and lumps with broken faces, lying on the ground, sunk a little"""
    r = random.Random(seed); V, F, RC, SH = [], [], [], []
    for x, y, z, s in items:
        flat_ = r.random() < .55; e = (r.uniform(.6, 1.3) * s, r.uniform(.45, 1.0) * s, (r.uniform(.10, .2) if flat_ else r.uniform(.35, .7)) * s); bm = bmesh.new()
        for _ in range(16 if s > .5 else 11):
            a = r.uniform(0, 6.283); k = r.uniform(.72, 1.0); bm.verts.new((math.cos(a) * k * e[0], math.sin(a) * k * e[1], r.choice((-1, 1)) * e[2] * r.uniform(.75, 1)))
        g = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context="VERTS"); bm.normal_update()
        tz, ta = r.uniform(0, 6.283), r.gauss(0, .30 if flat_ else .5); u = Vector((math.cos(tz), math.sin(tz), 0)); from_ = [v.co.copy() for v in bm.verts]
        from mathutils import Matrix
        M = Matrix.Rotation(ta, 3, u) @ Matrix.Rotation(r.uniform(0, 6.283), 3, "Z"); P = [M @ p for p in from_]; lo = min(p.z for p in P); hi = max(p.z for p in P); dz = z - lo - .22 * (hi - lo); t = r.uniform(.72, 1.1); k = r.uniform(0, 50); bm.verts.index_update()
        for f in bm.faces:                                                     # hard faces: every face has its own corners
            b = len(V); F.append(tuple(range(b, b + len(f.verts)))); g_ = t * r.uniform(.86, 1.06)
            for v in f.verts: p = P[v.index]; V.append((p.x + x, p.y + y, p.z + dz)); RC.append((p.x + k, p.y, p.z)); SH.append(g_)
        bm.free()
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); attrs(me, RC, SH); me.materials.append(mat); o = bpy.data.objects.new(name, me); col.objects.link(o); return o


class Plates:
    """a floor that lies flat until it is hit; then big plates part, rise in a wave and stay tilted"""

    def __init__(s, name, P, thick, mat, col, keep=lambda c: True, gap=.02, warp=None, seed=1):
        """P = points, one per plate (n x 2)"""
        from scipy.spatial import Voronoi
        vo = Voronoi(np.asarray(P)); r = random.Random(seed); V, F, RC, SH, own = [], [], [], [], []; s.c = []; hi = np.max(P, 0) + 9; lo = np.min(P, 0) - 9
        for i, reg in enumerate(vo.point_region):
            g = vo.regions[reg]
            if -1 in g or len(g) < 3: continue
            q = vo.vertices[g]; c = q.mean(0)
            if (q > hi).any() or (q < lo).any() or not keep(q): continue
            a = np.argsort(np.arctan2(*(q - c).T[::-1])); q = q[a]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .06]]; m = len(q)
            if m < 3: continue
            d = q - c; l = np.linalg.norm(d, axis=1, keepdims=True); q = c + d * np.maximum(.3, 1 - gap / l); th = thick(c) * r.uniform(.8, 1.25); k = len(s.c); s.c.append(c); t = r.uniform(.82, 1.08); o = r.uniform(0, 40); b = len(V); bev = min(.05, l.min() * .15)
            for (f_, z, sh) in ((max(.5, 1 - bev / l.mean()), 0, 1), (1, -bev * .7, .8), (.94, -th, .42)):       # top, worn edge, broken under side
                for p in c + (q - c) * f_: V.append((p[0], p[1], z)); RC.append((p[0] + o, p[1], z)); SH.append(t * sh); own.append(k)
            F.append(tuple(range(b, b + m)))
            for h in (0, 1): F += [(b + h * m + j, b + (h + 1) * m + j, b + (h + 1) * m + (j + 1) % m, b + h * m + (j + 1) % m) for j in range(m)]
        s.v = np.array(V, float); s.own = np.array(own); s.c = np.array(s.c); n = len(s.c); g = np.random.default_rng(seed); s.g = g.normal(size=(n, 2)); s.h = g.uniform(-1, 1, n); s.w = warp; s.key = None
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); attrs(me, RC, SH); me.materials.append(mat); s.o = bpy.data.objects.new(name, me); col.objects.link(s.o); s.set(np.zeros(n), np.zeros((n, 2)), "flat"); print("PLATES", name, n, len(V))

    def set(s, dz, tilt, key=None):
        if key is not None and key == s.key: return
        s.key = key; d = s.v[:, :2] - s.c[s.own]; v = s.v.copy(); g = tilt[s.own]; v[:, 2] += dz[s.own] + (d * g).sum(1); v[:, :2] += -g * s.v[:, 2:3]; v = s.w(v) if s.w else v; s.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); s.o.data.update()
