"""Part 2, the city under the new law: law = 30.0 - 32.2 (the crowd before the screen), wall = 34.95 - 39.75 (the queue, the gates close), sign = 39.75 - 47.05 (the poster, the list)"""
from stage import *
import street_set as ST
from street_set import avenue, Folk, stand_pose, walk_pose, GAIT, NPH, NUMS, fuse, grab, put
from hall_set import bake_uv, sit
from PIL import ImageFilter
SPX = os.environ["SPX"]; PIC = SPX + "/cast/"; G_ = {}; PE = []


def pic_mat(name, path):
    m = K.flat(name, "#ffffff"); nt = m.node_tree; em = next(n for n in nt.nodes if n.type == "EMISSION"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); nt.links.new(t.outputs[0], em.inputs[0]); return m


def pic_panel(name, w, h, mat):
    """a flat picture that faces -y"""
    o = mesh(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], mat); uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return o


def fnt(s):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)


def wrap(im, txt, y, s, col, w=.9, st=None):
    d = ImageDraw.Draw(im); f = fnt(s)
    while d.textlength(txt, font=f) > im.width * w:
        s = int(s * .95); f = fnt(s)
    d.text((im.width / 2, y), txt, font=f, fill=col, anchor="mm", stroke_width=st or 0, stroke_fill="#2a1430"); return s


def news(i, big):
    """what the big screen shows"""
    p = os.path.join(TMPD, "news%d%s.png" % (i, big)); 
    if not os.path.exists(p):
        im = Image.open(PIC + "%04d.png" % (1350 + i)).convert("RGB").resize((1280, 720)); d = ImageDraw.Draw(im); d.rectangle([0, 590, 1280, 720], fill="#b02a44"); d.rectangle([0, 580, 1280, 592], fill="#ffd564"); wrap(im, "NEW LAW", 655, 100, "#fff4dc"); im.save(p + ".t.png"); os.replace(p + ".t.png", p)
    return p


def poster():
    """the Champion from the belt up fills the sheet; the dark red band cuts him off, so he never floats"""
    p = os.path.join(TMPD, "poster2.png")
    if not os.path.exists(p):
        W, H = 1500, 2130; S_ = 2; im = Image.new("RGB", (W * S_, H * S_), "#f4c25a"); d = ImageDraw.Draw(im); cx, cy = 750 * S_, 900 * S_
        for k in range(28):                                                  # rays behind him
            a = k * math.pi / 14; d.polygon([(cx, cy), (cx + 6000 * math.cos(a), cy + 6000 * math.sin(a)), (cx + 6000 * math.cos(a + .112), cy + 6000 * math.sin(a + .112))], fill="#e8963c")
        st = lambda r1, r2, c: d.polygon([(cx + (r1 if j % 2 == 0 else r2) * S_ * math.cos(-math.pi / 2 + j * math.pi / 5), cy + (r1 if j % 2 == 0 else r2) * S_ * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)], fill=c)
        st(735, 330, "#2a1c40"); st(690, 305, "#4a3a78"); im = im.resize((W, H), Image.LANCZOS)
        c = Image.open(PIC + "poster.png").convert("RGB"); a = np.asarray(Image.open(PIC + "poster_mask.png").convert("L").resize(c.size, Image.BICUBIC).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))); ys, xs = np.nonzero(a > 128); x0, x1, y0 = xs.min(), xs.max(), ys.min(); k = 1330 / (x1 - x0); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS); m = Image.fromarray(a).resize(c.size, Image.LANCZOS); off = (int(750 - k * (x0 + x1) / 2), int(385 - k * y0))
        sh = Image.new("L", (W, H), 0); sh.paste(m.point(lambda v: int(v * .45)), (off[0] + 26, off[1] + 30)); im.paste(Image.new("RGB", (W, H), "#4a1838"), (0, 0), sh.filter(ImageFilter.GaussianBlur(5))); im.paste(c, off, m); d = ImageDraw.Draw(im); y1 = 1560
        for a_, b_ in ((0, 300), (y1, H)):
            d.rectangle([0, a_, W, b_], fill="#8c2338")
        for y in (300, y1):
            d.rectangle([0, y - 14, W, y + 14], fill="#ffd564"); d.line([(0, y - 15), (W, y - 15)], fill="#4a1838", width=5); d.line([(0, y + 15), (W, y + 15)], fill="#4a1838", width=5)
        def big(txt, y, size, col):
            f = fnt(size)
            while d.textlength(txt, font=f) > W - 170:
                size -= 4; f = fnt(size)
            d.text((W / 2 + 7, y + 9), txt, font=f, fill="#3a1028", anchor="mm"); d.text((W / 2, y), txt, font=f, fill=col, anchor="mm", stroke_width=5, stroke_fill="#3a1028")
        big("TOURNAMENT", 160, 220, "#ffe9b0"); big("THE WINNER CHANGES", 1700, 150, "#fff4dc"); big("ONE LAW", 1920, 290, "#ffd564"); d.rectangle([22, 22, W - 23, H - 23], outline="#ffd564", width=12)
        for x in (60, W - 60):                                               # pins
            for y in (60, H - 60):
                d.ellipse([x - 17, y - 17, x + 17, y + 17], fill="#d8d4e0", outline="#3a1028", width=5)
        im.save(p)
    return p


def sheet_png(k):
    """the list of fighters; k = how much of his line is written"""
    p = os.path.join(TMPD, "list_%02d.png" % int(k * 20))
    if not os.path.exists(p):
        W, H = 1200, 1500; im = Image.new("RGB", (W, H), "#f6ead2"); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 190], fill="#8c2338"); wrap(im, "FIGHTERS", 95, 120, "#ffe9b0"); f = fnt(70)
        for i, (a, b) in enumerate((("NAME", "NUMBER"), ("Bruno", "500"), ("Vesna", "2,000"), ("Goliath", "6,000"), ("", ""), ("", ""))):
            y = 290 + i * 165; d.line([(60, y + 70), (W - 60, y + 70)], fill="#a08a94", width=5)
            if i < 1:
                d.text((90, y), a, font=fnt(52), fill="#8c2338", anchor="lm"); d.text((W - 90, y), b, font=fnt(52), fill="#8c2338", anchor="rm")
            else:
                d.text((90, y), a, font=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf", 72), fill="#34406a", anchor="lm"); d.text((W - 90, y), b, font=f, fill="#34406a", anchor="rm")
        d.line([(770, 230), (770, 1210)], fill="#a08a94", width=5); y = 290 + 4 * 165
        if k > 0:                                                            # a signature, then a big hand-drawn zero
            pts = [(100 + 470 * u, y - 8 + 34 * math.sin(u * 19) * (1 - .55 * u) - 34 * (u < .08)) for u in [j / 90 * min(1, k / .5) for j in range(91)]]; d.line(pts, fill="#d8304e", width=13, joint="curve")
        if k > .55:
            q = min(1, (k - .55) / .45); pts = [(960 + 62 * math.sin(a), y - 10 - 58 * math.cos(a)) for a in [-.3 - 6.5 * q * j / 60 for j in range(61)]]; d.line(pts, fill="#d8304e", width=17, joint="curve")
        im.save(p)
    return p


def zero_pt(k):
    """where the pen is on the sheet, 0..1 in both directions from the lower left corner"""
    y = 290 + 4 * 165
    if k <= .5:
        u = k / .5; x, y = 100 + 470 * u, y - 8 + 34 * math.sin(u * 19) * (1 - .55 * u)
    elif k < .55:
        x, y = 570 + (960 - 570) * (k - .5) / .05, y - 60
    else:
        a = -.3 - 6.5 * min(1, (k - .55) / .45); x, y = 960 + 62 * math.sin(a), y - 10 - 58 * math.cos(a)
    return x / 1200, 1 - y / 1500


def stander(hp, ks=(0, 1)):
    """light standing people who look up"""
    out = []
    for i in range(1, 8):
        r = CT[i]; hide(r, False)
        for k in ks:
            stand_pose(r, k, kind="wait", hp=hp); me = bake_uv(r, "st%d_%d" % (i, k), None, .30); out.append((me, Vector(max(me.vertices, key=lambda v: v.co.z).co)))
        hide(r)
    return out


def people(L, seed, n, xs, ys, yaw, skip=lambda x, y: False, nums=NUMS, gap=.72):
    [bpy.data.objects.remove(o, do_unlink=True) for o, *_ in PE]; PE.clear(); r = random.Random(seed); used = []; c = 0
    while len(used) < n and c < 8000:
        c += 1; x, y = r.uniform(*xs), r.uniform(*ys)
        if any(abs(x - a) < gap and abs(y - b) < gap * .95 for a, b in used) or skip(x, y) or abs(abs(x) - 4.85) < .4:
            continue
        used.append((x, y)); me, tp = L[r.randrange(len(L))]; o = bpy.data.objects.new("pe", me); COL.objects.link(o); o.location = (x, y, .16 if abs(x) > 4.6 else 0); a = yaw(x, y) + r.uniform(-9, 9); o.rotation_euler = (0, 0, R(a)); k = r.uniform(.94, 1.05); o.scale = (k,) * 3; PE.append((o, tp, "{:,}".format(nums[r.randrange(len(nums))]), len(used), a, r.random()))


def sway(t):
    for o, tp, nm, i, a, rn in PE:
        o.rotation_euler = (R(.8 * math.sin(t * 1.5 + 6 * rn)), R(1.1 * math.sin(t * 1.1 + 9 * rn)), R(a + 2.4 * math.sin(t * .8 + 7 * rn)))
    bpy.context.view_layer.update(); return [(o.matrix_world @ tp, nm, i) for o, tp, nm, i, *_ in PE]


def common(gate=False):
    s_ = sun((.42, .60, -.88), 3.6); s_.data.angle = .006; K.paint("h_gold", "#f2b84a", "#a8683e", at=.3, hi="#fff0b0", hi_at=.86); ST.noshadow = ST.RS.noshadow = ST.HS.noshadow = lambda o: (setattr(o, "visible_shadow", False), o)[1]; ST.mia = mia; avenue(["st_gate" if gate else "st_box"]); [look(i, eyes="open", mouth="flat", brows="sad" if gate else "up", look=(0, .3)) for i in range(1, 8)]


def build(need):
    raise SystemExit("use p2_crowd, p2_wall or p2_sign")
