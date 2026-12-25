"""Part 3, 33.1 - 45.4 s: the Champion alone in his tower at night, the file of the other zero"""
from champ_act import *
from hall_set import lathe, cushion
from room_set import sheet, tube
from PIL import ImageFilter, ImageOps
SPX = os.environ["SPX"]; G = {}; DZ = 1.12; DY = -.98                        # height and middle of the desk; he stands behind it (y = 0), looks to -y


def flat_pic(name, path):
    m = K.paint(name, "#ffffff", "#8a7a9c", at=.05, img=path); return m


def fnt(s, b="Bold"):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-%s.ttf" % b, s)


def photo(src, name, box_):
    """an old brown photograph with a white border"""
    p = os.path.join(TMPD, name + ".png")
    if not os.path.exists(p):
        im = Image.open(SPX + "/cast/" + src).convert("RGB").crop(box_).resize((1000, 720), Image.LANCZOS); g_ = ImageOps.autocontrast(ImageOps.grayscale(im), 1); im = ImageOps.colorize(g_, "#3a2418", "#f4dfb4", "#a97c50"); a = np.asarray(im).astype(float); r = np.random.default_rng(3); a += r.normal(0, 7, a.shape[:2])[..., None]; im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
        for i in range(7):                                                   # scratches and a fold
            x = r.integers(0, 1000); d.line([(x, r.integers(0, 300)), (x + r.integers(-30, 30), r.integers(400, 720))], fill="#e8d2a8", width=2)
        d.line([(0, 235), (1000, 251)], fill="#dcc294", width=4); o = Image.new("RGB", (1080, 800), "#f1e4c8"); o.paste(im, (40, 40)); o.save(p)
    return p


def page(kind):
    """pages of the file, 1000 x 1300"""
    p = os.path.join(TMPD, "page_%s.png" % kind)
    if not os.path.exists(p):
        im = Image.new("RGB", (1000, 1300), {"cover": "#b98a56"}.get(kind, "#ecdcb8")); d = ImageDraw.Draw(im); r = random.Random(4)
        if kind == "cover":
            d.rectangle([40, 40, 960, 1260], outline="#7a5434", width=8); d.rectangle([180, 260, 820, 640], fill="#efe0bc"); d.text((500, 370), "FILE", font=fnt(120), fill="#4a3024", anchor="mm"); d.text((500, 520), "No. 0", font=fnt(130), fill="#b02a3a", anchor="mm"); q = Image.new("RGBA", (800, 260), (0, 0, 0, 0)); e = ImageDraw.Draw(q); e.rounded_rectangle([10, 10, 790, 250], 24, outline="#a8283a", width=14); e.text((400, 130), "50 YEARS OLD", font=fnt(88), fill="#a8283a", anchor="mm"); q = q.rotate(9, expand=True, resample=Image.BICUBIC); im.paste(q, (100, 800), q)
        elif kind == "last":
            d.text((500, 560), "DON'T", font=fnt(210), fill="#8c1f30", anchor="mm"); d.text((500, 800), "FIGHT.", font=fnt(210), fill="#8c1f30", anchor="mm")
        else:
            d.text((90, 90), {"one": "NUMBER: 0", "two": "SENT OUTSIDE"}[kind], font=fnt(74), fill="#4a3024"); y = 860
            while y < 1220:
                d.rectangle([90, y, r.randint(620, 900), y + 16], fill="#a08a6c"); y += 52
        for i in range(60):
            x, y = r.randint(0, 999), r.randint(0, 1299); q = r.randint(1, 5); d.ellipse([x, y, x + q, y + q], fill="#cdb488")
        im = im.filter(ImageFilter.GaussianBlur(.6)); im.save(p)
    return p


def lay(name, cx, cy, w, h, z, mat, rz=0.0):
    """a sheet on the desk that he (looking to -y) can read"""
    c, s = math.cos(R(rz)), math.sin(R(rz)); vs = [(cx + c * x - s * y, cy + s * x + c * y, z) for x, y in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2))]; o = mesh(name, vs, [(0, 1, 2, 3)], mat); uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = False; return o


def turner(name, x0, w, h, cy, z, zl, mat, back):
    """a page that turns over from the right half to the left one (for the reader); turn(k), 0..1; z, zl = its height before and after"""
    n = 24; o2 = mesh(name + "b", [(0, 0, 0)] * (2 * (n + 1)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], back); o2.visible_shadow = False; o = mesh(name, [(0, 0, 0)] * (2 * (n + 1)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat); uv = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            uv.data[li].uv = ((vi // 2) / n, 1 - vi % 2)
    def turn(k):
        a = math.pi * k; x, zz = x0, z; lo = z + (zl - z) * k
        for i in range(n + 1):
            u = i / n; b = a + math.sin(math.pi * k) * .9 * (u - .35)
            if i:
                x -= math.cos(b) * w / n; zz += math.sin(b) * w / n
            for s in (0, 1):
                c = Vector((x, cy + (-h / 2 if s == 0 else h / 2), max(lo, zz) + .00015 * i)); o.data.vertices[2 * i + s].co = c; o2.data.vertices[2 * i + s].co = c - Vector((math.sin(b), 0, math.cos(b))) * .0014
        o.data.update(); o2.data.update(); return Vector((x, cy + h * .30, max(lo, zz)))
    return o, turn, o2


W, H = .56, .73; SP0 = .02                                                   # page size, the spine


def build(need):
    s_ = sun((-.35, 1.0, -.62), 1.5); s_.data.angle = .02; ns = lambda o: (setattr(o, "visible_shadow", False), o)[1]; l = bpy.data.lights.new("lamp", "SPOT"); l.energy = 420; l.spot_size = R(120); l.spot_blend = .4; l.shadow_soft_size = .02; l.color = (1, .86, .62); lo = bpy.data.objects.new("lamp", l); COL.objects.link(lo); lo.location = (1.0, -1.15, 2.05); lo.rotation_euler = (R(-16), R(24), 0); G["lampo"] = lo
    wall, dk, gold, wood = M("#6a4a78", shade="#3a2850", blotch=.25), M("#3c2c58", shade="#231a40"), K.paint("h_gold", "#f2b84a", "#a8683e", at=.3, hi="#fff0b0", hi_at=.86), M("#7c4c3c", shade="#48304a", blotch=.3, bscale=2)
    mesh("fl", [(-9, -9, 0), (9, -9, 0), (9, 4.2, 0), (-9, 4.2, 0)], [(0, 1, 2, 3)], M("#70405a", shade="#402650", blotch=.3)); WX, WZ0, WZ1 = 3.7, .55, 5.0
    for sg in (-1, 1):
        box("wl", (sg * 6.4, 2.5, 3), (5.3, .5, 6), wall); box("jamb", (sg * WX, 2.35, 2.75), (.34, .7, 4.7), gold, bev=.05); sheet("drp", lambda u, v, sg=sg: (sg * (3.35 + u * 1.7), 1.95 + .14 * math.sin(u * 34 + .8 * math.sin(v * 4)), .02 + v * 5.6), 90, 12, K.paint("drape", "#b02a44", "#5a1838", at=.28, blotch=.12, bscale=2), .02)
    box("wb", (0, 2.5, .27), (7.4, .5, .55), wall); box("wt", (0, 2.5, 5.5), (7.4, .5, 1.0), wall); box("sill", (0, 2.2, .58), (7.4, .8, .09), gold, bev=.02); [box("mull", (x, 2.4, 2.8), (.10, .14, 4.5), dk, bev=.02) for x in (-1.85, 0, 1.85)]; box("mulh", (0, 2.4, 3.9), (7.4, .12, .09), dk, bev=.02)
    r = random.Random(8); lit = [K.flat("tl%d" % i, c) for i, c in enumerate(("#ffd98a", "#ffc46a", "#9fd0ff"))]; tw = [M(c, shade=s, blotch=.1) for c, s in (("#3e4078", "#2a2a5c"), ("#4a4684", "#322e64"), ("#34366a", "#24244e"))]
    for i in range(70):                                                      # the city far below
        y = r.uniform(26, 90); x = r.uniform(-.62, .62) * (y + 8); h = r.uniform(3, 13) * (1 + y / 90); w = r.uniform(2.4, 5); z0 = -17; ns(box("cty", (x, y, z0 + h / 2), (w, w, h), tw[i % 3]))
        for j in range(int(h * 2.2)):
            ns(box("cwin", (x + r.uniform(-.42, .42) * w, y - w / 2 - .03, z0 + r.uniform(.8, h - .4)), (.32, .03, .46), lit[min(2, r.randrange(7) // 3)]))
    b0 = set(bpy.data.objects); box("dk1", (0, DY, DZ - .05), (3.0, 1.35, .10), wood, bev=.02); box("dk2", (0, DY - .1, (DZ - .1) / 2), (2.7, .95, DZ - .1), wood, bev=.02); [box("dk3", (x, DY - .59, .52), (.8, .04, .66), M("#8f5a44", shade="#553a50"), bev=.02) for x in (-.88, 0, .88)]; box("dk4", (0, DY - .69, DZ - .05), (3.04, .03, .12), gold, bev=.01)
    lathe("lb", [(.0, 0), (.13, 0), (.11, .03), (.02, .05), (.016, .42), (.0, .42)], (1.18, DY - .2, DZ), gold); ns(lathe("ls", [(.21, .0), (.12, .20), (.0, .21)], (1.18, DY - .2, DZ + .36), M("#3f8a72", shade="#25566a"))); ns(cyl("lgl", (1.18, DY - .2, DZ + .37), .17, .01, K.flat("lgl", "#fff0b8"), n=24)); lathe("cup", [(.0, 0), (.06, 0), (.03, .03), (.02, .10), (.085, .16), (.10, .30), (.09, .30), (.0, .17)], (-1.12, DY - .18, DZ), gold); G["chair"] = box("chr", (0, .75, 1.05), (1.15, .16, 2.1), M("#8c2440", shade="#4e1838"), bev=.12)
    G["desk"] = [o for o in bpy.data.objects if o not in b0]; cv = K.paint("cov", "#a87846", "#6a4650", at=.2, blotch=.2); G["file"] = []
    if need & {2, 3, 4, 5}:
        f = G["file"]; z = DZ + .004; f.append(box("bk", (SP0 - W / 2 - .005, DY, z + .004), (W + .03, H + .03, .010), cv, bev=.003)); f.append(lay("pl", SP0 - W / 2, DY, W, H, z + .0125, flat_pic("pg_last", page("last"))))
        mk = lambda nm, kd, i: turner(nm, SP0, W, H, DY, z + .016 + .003 * i, z + .022 - .003 * i, flat_pic("pg_" + kd, page(kd)), M("#c9a26c" if i == 2 else "#e2cfa8", shade="#7a6484")); G["t2"] = mk("t2", "two", 0); G["t1"] = mk("t1", "one", 1); G["tc"] = mk("tc", "cover", 2); f += [G[k][j] for k in ("t1", "t2", "tc") for j in (0, 2)]
        def onto(nm, src, box_, dy, tilt, i):
            p = photo(src, nm, box_); return lay(nm, SP0 - W / 2 - .01, DY - .06 + dy, .46, .34, z + .0165 + .003 * i + .0055, flat_pic("m" + nm, p), tilt)
        G["ph1"] = onto("ph1", "1350w.png", (260, 60, 1660, 1068), .02, 4, 1); G["ph2"] = onto("ph2", "1365w.png", (380, 330, 1400, 1064), .02, -3, 0); f += [G["ph1"], G["ph2"]]


SOFT = {1: (6, 10, 8), 2: (9, 15, 9), 3: (14, 21, 13), 4: (19, 26, 16), 5: (22, 24, 15)}


def soft(sd, c=1.0, point=0.0, t=0.0):
    """a hand without tension: every finger a little more bent than the one before it, and never quite still"""
    for n, js in SOFT.items():
        k = c * (1 - .85 * point if n == 2 else 1 + .6 * point if n > 2 else 1) + .10 * math.sin(t * 2.1 + n * .9)
        for m, a in enumerate(js):
            b = champ.pose.bones.get("finger%d-%d.%s" % (n, m + 1, sd))
            if b:
                b.matrix_basis = Matrix.Rotation(R(a * k), 4, "X")
    bpy.context.view_layer.update()


def body(t, pos, yaw, right, left, lean=0.0, side=0.0, tw=0.0, hd=(0, 0, 0), gaze=None, brow=1.2, jaw=-3.0, c=(1.0, 1.0), point=0.0):
    """he breathes, his weight and head drift; right / left = (wrist in the world, elbow away from the shoulder as (side, forward, up), fingers, thumb)"""
    sw = math.sin(t * 1.15); f, s = champ_act(tuple(pos), yaw, t, jaw=jaw, lean=lean + 1.2 * math.sin(t * 1.9), side=side + 1.5 * sw, tw=tw + 2 * math.sin(t * .9), hd=(hd[0] + 1.5 * math.sin(t * 1.3), hd[1] + 2.5 * math.sin(t * .8 + 1), hd[2] + 1.5 * sw), brow=brow, gaze=gaze); soft("R", c[0], point, t); soft("L", c[1], 0, t + 2); T_ = []
    for sd, sg, (w, e, *a) in (("R", 1, right), ("L", -1, left)):
        T_.append((Vector(w), P.bone_w(champ, "upperarm01." + sd) + s * sg * e[0] + f * e[1] + up * e[2], *a))
    arms(champ, yaw, *T_); return f, s


SIT = (0, .22, -.40)                                                         # he sits at the desk, the elbows bent


def out(**k):
    return dict(dict(grade="night", ink=.85, nums=[], fill=.35, lamp=Vector((1.18, DY - .2, DZ + .37))), **k)


def s_(files):
    def f():
        show(champ); [setattr(o, "hide_render", not files) for o in G["file"]]
    return f


def high(q):
    """alone over the city: one arm propped on the window, the head sinks"""
    t = q.t; k = ss(q.d, .1, 1); G["chair"].hide_render = True; body(t, (-.42, 1.72, 0), 168, ((.02, 2.27, 2.28 - .03 * k), (.7, .2, -.5), (.1, .15, 1), (-1, .1, .1)), ((-.92, 1.80, 1.18), (.5, -.8, -.3), (.05, .25, -1), (.25, 1, .1)), lean=9 + 5 * k, side=-7, hd=(12 + 10 * k, 6 * k, 3), gaze=Vector((0, 1, -.6)), c=(.45, 1.1))
    return out(cam=((1.5 - .35 * q.d, -4.9 + .6 * q.d, 1.75), (-.15, 2.3, 2.15), 1, 26), nums=[(ctop(), "9,999", 10000)], ink=.7)


def grim(q):
    """at the desk; not laughing: he strokes his beard and thinks"""
    t = q.t; G["chair"].hide_render = False; z = .035 * math.sin(t * 4.2); a = dict(lean=12 + 3 * q.d, side=5, hd=(3, -7 + 8 * ss(q.d, .3, .9), 4), gaze=Vector((-.25 + .5 * ss(q.d, .3, .8), -1, -.55)), brow=1.5)
    L_ = ((.30, DY + .56, DZ + .06), (.7, .1, -.5), (-.9, -.6, -.05), (0, -1, .35)); body(t, SIT, 8, ((-.35, -.45, 1.5), (.6, .3, -.7)), L_, **a); h = P.bone_w(champ, "head"); f, s = P.fwd(8), P.side_r(8)
    body(t, SIT, 8, (h + f * .24 - up * (.40 - z) + s * .06, (.55, .5, -.9), (-.45, -.05, 1), (.6, .65, .3)), L_, c=(1.5, 1.0), **a)
    if q.n == 0 or "h" not in G:
        G["h"] = h.copy()
    h = G["h"]; return out(cam=(h + Vector((-.50 + .08 * q.d, -1.95 + .25 * q.d, -.20)), h + Vector((.04, 0, -.02)), -2, 34), nums=[(ctop(), "9,999", 10000)], ink=1.0)


def top_view(q, d=0.0, near=0.0):
    """from over his shoulder, the file the right way up"""
    return dict(cam=((SP0 - .16 - .05 * near, DY + .62 - .30 * near, DZ + 1.42 - .42 * near - .06 * q.d), (SP0 - .20 - .06 * near, DY + .03, DZ), 0, 34), lampk=.32)


REST = Vector((-.70, DY + .38, DZ + .055))


def hand_at(p, k, t, trace=None, back=0.0, **a):
    """he sits over the file. right hand: carries the edge of a page (k), or its first finger follows the lines (trace = place of the finger tip), or lies loose beside it; back = he draws away from it"""
    w, g, th = REST.copy(), Vector((.35, -1, -.10)), Vector((1, .35, .15)); w.x += .012 * math.sin(t * 1.7); pt = 0
    if trace is not None:
        g = Vector((.55, -1, -.28)).normalized(); w = Vector(trace) - g * .235 + up * .012; pt = 1
    w = w.lerp(Vector(p) + Vector((-.12, .19, .03)), k) + up * .10 * math.sin(math.pi * min(1, k)) * (k < 1); g = g.lerp(Vector((.45, -.9, -.12)), k); w = w.lerp(Vector((-.50, DY + .62, DZ + .30)), back); g = g.lerp(Vector((.7, -.6, .5)), back)
    a = dict(dict(lean=15 - 9 * back, side=3, hd=(12 - 8 * back, 0, 3), brow=1.2), **a); return body(t, SIT, 0, (w, (.75, .1, -.55), g, th), ((.60, DY + .42, DZ + .055), (.75, .1, -.55), (-.5, -1, -.08), (-1, .45, .15)), c=(1.0 + .5 * back - .3 * k, .9), point=pt, **a)


def line_at(t, a, b, n=2):
    """the finger goes along the written lines, back to the next one"""
    u = min(.999, max(0, (t - a) / (b - a))) * n; i = int(u); u = ss(u - i, 0, .85); return (-.03 - .30 * u, DY + .125 + .055 * i, DZ + .03)


def cover(q):
    t = q.t; k = ss(t, 37.85, 38.55); e = G["tc"][1](k); G["t1"][1](0); G["t2"][1](0); G["ph1"].hide_render = k < .12; G["ph2"].hide_render = True; hand_at(e, ss(t, 37.35, 37.8) * (1 - ss(t, 38.5, 38.8)), t); return out(**top_view(q))


def first(q):
    """there was another zero"""
    t = q.t; G["tc"][1](1); G["t1"][1](0); G["t2"][1](0); G["ph1"].hide_render = False; G["ph2"].hide_render = True; hand_at((0, 0, 0), 0, t, trace=line_at(t, 39.1, 40.6)); return out(**top_view(q, near=.35 + .75 * ss(q.d, 0, 1)))


def second(q):
    """the city sent him outside"""
    t = q.t; k = ss(t, 40.55, 41.05); G["tc"][1](1); e = G["t1"][1](k); G["t2"][1](0); G["ph1"].hide_render = k > .02; G["ph2"].hide_render = k < .10; hand_at(e, 1 - ss(t, 41.0, 41.3), t); return out(**top_view(q, near=1.10 * ss(t, 41.0, 42.4)))


def eyes(q):
    """he turns to the last page and does not want to read it"""
    t = q.t; G["tc"][1](1); G["t1"][1](1); k = ss(t, 43.6, 44.3); e = G["t2"][1](k); G["ph1"].hide_render = True; G["ph2"].hide_render = k > .02; w = ss(t, 43.1, 43.55) * (1 - ss(t, 44.25, 44.6)); r_ = ss(t, 44.35, 45.0); hand_at(e, w, t, back=r_, gaze=Vector((.05, -.75, -1)), brow=1.6 - 2.2 * r_, jaw=-3 + 6 * r_); h = P.bone_w(champ, "head")
    if q.n == 0 or "h2" not in G:
        G["h2"] = h.copy()
    h = G["h2"]; return out(cam=(h + Vector((-.75 + .1 * q.d, -2.05 + .35 * q.d, -.62)), h + Vector((.02, -.10, -.18 + .10 * q.d)), 2, 32), nums=[(ctop(), "9,999", 3)], ink=.95)


def words(q):
    """two words"""
    G["tc"][1](1); G["t1"][1](1); G["t2"][1](1); G["ph1"].hide_render = G["ph2"].hide_render = True; hand_at((0, 0, 0), 0, q.t, back=.35); return out(**top_view(q, near=.9 + .45 * q.d))


SHOTS = [(33.1, s_(False), high), (34.55, s_(False), grim), (36.2, s_(True), cover), (39.0, s_(True), first), (40.5, s_(True), second), (42.75, s_(True), eyes), (45.35, s_(True), words)]; END = 46.55
