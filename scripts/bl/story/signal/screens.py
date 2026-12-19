"""2D images for in-world screens: station terminal, restricted database, damaged recording, hologram,
family photo, city warnings. All drawn with PIL, cached in W.TMP.
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TMP = os.environ.get("STORY_TMP", "/tmp/story_tex")
os.makedirs(TMP, exist_ok=True)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
HERE = os.path.dirname(os.path.abspath(__file__))
PORTRAIT = os.path.join(HERE, "..", "..", "..", "..", "out", "signal", "intro", "f_0900.png")


def F(n):
    return ImageFont.truetype(MONO, n)


def crt(im, tint=(1.0, 1.0, 1.0), lines=True, glow=0.35):
    if glow:
        im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(4)), glow)
    if lines:
        d = ImageDraw.Draw(im)
        for y in range(0, im.size[1], 4):
            d.line([(0, y), (im.size[0], y)], fill=(0, 0, 0))
        im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(1)), 0.5)
    return im


def cache(name):
    p = os.path.join(TMP, name + ".png")
    return p, os.path.exists(p)


def term(lines, name, hl=None, size=(1024, 768), fg=(120, 255, 160), bg=(2, 14, 8), font=40, cursor=True, title=None):
    """terminal page; hl = index of a highlighted (inverted) line"""
    p, ok = cache(name)
    if ok:
        return p
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    y = 30
    if title:
        d.rectangle([0, 0, size[0], 70], fill=fg)
        d.text((30, 14), title, font=F(40), fill=bg)
        y = 100
    for i, ln in enumerate(lines):
        col = fg
        if isinstance(ln, tuple):
            ln, col = ln
        if hl is not None and i == hl:
            d.rectangle([20, y - 4, size[0] - 20, y + font + 6], fill=col)
            d.text((30, y), ln, font=F(font), fill=bg)
        else:
            d.text((30, y), ln, font=F(font), fill=col)
        y += int(font * 1.35)
    if cursor:
        d.rectangle([30, y, 30 + font // 2, y + font], fill=fg)
    im = crt(im)
    im.save(p)
    return p


def records(k):
    """scrolling list of old communication records; k = scroll step"""
    rnd = random.Random(5)
    rows = []
    for i in range(60):
        y = 2197 - i // 3
        rows.append("%04d-%02d-%02d  FREQ %5.1f  %s" % (y, rnd.randint(1, 12), rnd.randint(1, 28), rnd.uniform(88, 108),
                                                        rnd.choice(["NOISE", "NOISE", "EMPTY", "NOISE", "CARRIER"])))
    return term(rows[k % 40:k % 40 + 13], "rec_%d" % (k % 40), title="COMM RECORDS  ARCHIVE 7", font=36, cursor=False)


def match(stage):
    """stage 0: MATCH FOUND, 1: not yesterday, 2: not last year, 3: 23 years ago"""
    if stage == 0:
        return term(["SIGNAL PATTERN ANALYSIS", "", "TONIGHT  02:17  [####]", "", ("MATCH FOUND", (255, 220, 90))],
                    "match0", title="ANALYZER", font=46)
    dates = {1: "2197-03-11  NO MATCH", 2: "2196       NO MATCH", 3: "2174-03-12  MATCH 99.8%"}
    col = (255, 90, 60) if stage < 3 else (255, 220, 90)
    return term(["SEARCHING ARCHIVE...", "", (dates[stage], col)], "match%d" % stage, title="ANALYZER", font=52)


def date_big():
    p, ok = cache("date2174")
    if ok:
        return p
    im = Image.new("RGB", (1024, 768), (2, 14, 8))
    d = ImageDraw.Draw(im)
    d.text((70, 160), "23 YEARS AGO", font=F(64), fill=(120, 255, 160))
    d.text((70, 300), "2174", font=F(260), fill=(255, 220, 90))
    im = crt(im)
    im.save(p)
    return p


def portrait_crop(size):
    try:
        im = Image.open(PORTRAIT).convert("RGB")
        w, h = im.size
        im = im.crop((int(w * 0.30), int(h * 0.0), int(w * 0.70), int(h * 0.71)))
        return im.resize(size)
    except Exception:
        im = Image.new("RGB", size, (60, 60, 70))
        return im


def name_screen():
    """the old signal contained his name: decoded text + his ID photo"""
    p, ok = cache("name")
    if ok:
        return p
    im = Image.new("RGB", (1024, 768), (2, 14, 8))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1024, 70], fill=(120, 255, 160))
    d.text((30, 14), "DECODED  2174-03-12", font=F(40), fill=(2, 14, 8))
    ph = portrait_crop((300, 360))
    ph = Image.blend(ph, Image.new("RGB", ph.size, (40, 255, 120)), 0.25)
    im.paste(ph, (40, 130))
    d.rectangle([40, 130, 340, 490], outline=(120, 255, 160), width=4)
    d.text((380, 150), "RECIPIENT:", font=F(40), fill=(120, 255, 160))
    d.text((380, 210), "STATION 7", font=F(52), fill=(255, 220, 90))
    d.text((380, 280), "TECHNICIAN", font=F(52), fill=(255, 220, 90))
    d.text((380, 380), "ID MATCH 100%", font=F(44), fill=(255, 90, 60))
    d.text((40, 560), "\"...IF YOU CAN HEAR ME...\"", font=F(40), fill=(120, 255, 160))
    im = crt(im)
    im.save(p)
    return p


def restricted(stage):
    if stage == 0:
        return term(["ACCESS LEVEL: 1", "REQUEST: LEVEL 5", "", ("OVERRIDE ACCEPTED", (255, 220, 90))],
                    "restr0", title="RESTRICTED DATABASE", font=48)
    rows = ["FACILITY_A.LOG     DELETED", "WALL_PLAN.DOC      DELETED", "CENSUS_2150.DAT    DELETED",
            "TRANSMIT_88.REC    DELETED", "OUTSIDE_SURVEY     DELETED", "PERSONNEL_B.LST    DELETED",
            ("REC_0417.VID       DAMAGED", (255, 220, 90))]
    return term(rows, "restr1", title="RESTRICTED DATABASE", font=40, hl=6 if stage == 2 else None)


def facility_png(name="facility", glitch=0):
    """damaged recording: a research facility outside the city (green, noisy)"""
    p, ok = cache("fac3_%s_%d" % (name, glitch))
    if ok:
        return p
    w, h = 1024, 768
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "assets", "gen", "facility_%d.png" % (glitch % 3 if glitch < 100 else 0))
    if glitch < 100 and os.path.exists(base):  # rendered 3D research complex (facility3d.py), aged like an old tape
        im = Image.open(base).convert("RGB").resize((w, h))
        im = Image.blend(im, Image.new("RGB", (w, h), (40, 90, 60)), 0.22)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w, 70], fill=(0, 0, 0))
        d.text((30, 14), "REC 0417  FACILITY A - RESEARCH COMPLEX", font=F(36), fill=(220, 255, 220))
        rnd = random.Random(glitch)
        for _ in range(3 + glitch % 4):
            y = rnd.randint(70, h - 30)
            hh = rnd.randint(4, 22)
            band = im.crop((0, y, w, y + hh))
            im.paste(band, (rnd.randint(-40, 40), y))
        im = Image.blend(im, Image.effect_noise((w, h), 60).convert("RGB"), 0.12)
        im = crt(im)
        im.save(p)
        return p
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        u = y / h
        d.line([(0, y), (w, y)], fill=(int(20 + 40 * u), int(60 + 70 * u), int(40 + 30 * u)))
    d.polygon([(0, 520), (200, 450), (420, 500), (700, 430), (1024, 480), (1024, 768), (0, 768)], fill=(30, 70, 40))
    d.rectangle([300, 360, 760, 560], fill=(140, 150, 145))
    d.rectangle([300, 340, 760, 370], fill=(110, 118, 115))
    for x in range(330, 740, 60):
        d.rectangle([x, 410, x + 34, 450], fill=(40, 60, 55))
    d.rectangle([500, 470, 560, 560], fill=(30, 35, 35))
    d.line([(650, 340), (650, 230)], fill=(170, 175, 170), width=8)
    d.ellipse([590, 170, 720, 260], outline=(190, 195, 190), width=8)
    d.text((40, 30), "REC 0417  FACILITY A", font=F(40), fill=(220, 255, 220))
    rnd = random.Random(glitch)
    a = im.load() if False else None
    for _ in range(6 + glitch % 5):
        y = rnd.randint(0, h - 30)
        hh = rnd.randint(4, 30)
        sh = rnd.randint(-60, 60)
        band = im.crop((0, y, w, y + hh))
        im.paste(band, (sh, y))
    noise = Image.effect_noise((w, h), 60).convert("RGB")
    im = Image.blend(im, noise, 0.18)
    im = crt(im)
    im.save(p)
    return p


def person(d, cx, base, s, col, hair=None, child=False, band=False):
    """flat silhouette person (matches the hero's simple style: round head, simple body)"""
    hr = 0.16 * s
    d.ellipse([cx - hr, base - s, cx + hr, base - s + 2 * hr], fill=col[0])
    if hair:
        d.chord([cx - hr, base - s - 2, cx + hr, base - s + 2 * hr], 180, 360, fill=hair)
    if band:
        d.rectangle([cx - hr, base - s + hr * 0.55, cx + hr, base - s + hr * 0.75], fill=(210, 30, 30))
        ey = base - s + hr * 1.1
        for ex in (cx - hr * 0.35, cx + hr * 0.35):
            d.ellipse([ex - hr * 0.1, ey - hr * 0.12, ex + hr * 0.1, ey + hr * 0.12], fill=(20, 20, 30))
    d.rounded_rectangle([cx - 0.17 * s, base - s + 2 * hr + 2, cx + 0.17 * s, base - 0.42 * s], 12, fill=col[1])
    d.rectangle([cx - 0.13 * s, base - 0.42 * s, cx + 0.13 * s, base], fill=col[2])


def scientist_png(k=0, holo=True, sub=None):
    """the scientist on a hologram / damaged recording: older man in a lab coat at a desk"""
    p, ok = cache("sci2_%d_%d_%s" % (k, holo, (sub or "")[:6].replace(" ", "_")))
    if ok:
        return p
    w, h = 1024, 1024
    bg = (2, 10, 22) if holo else (5, 18, 10)
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    if holo:
        coat, shirt, skin, hair, line = (150, 215, 255), (60, 130, 210), (110, 190, 245), (220, 245, 255), (20, 60, 110)
    else:
        coat, shirt, skin, hair, line = (190, 255, 205), (70, 160, 100), (140, 220, 160), (230, 255, 235), (20, 70, 40)
    cx = 512 + int(5 * math.sin(k * 0.4))
    hy = 330 + int(3 * math.sin(k * 0.7))
    # shelves behind
    for y in (220, 420):
        d.line([(60, y), (300, y)], fill=line, width=6)
        d.line([(724, y), (964, y)], fill=line, width=6)
        for x in range(70, 290, 34):
            d.rectangle([x, y - 60 + (x % 3) * 8, x + 22, y - 4], outline=line, width=3)
        for x in range(734, 950, 34):
            d.rectangle([x, y - 60 + (x % 3) * 8, x + 22, y - 4], outline=line, width=3)
    # shoulders / lab coat
    d.polygon([(cx - 300, 1024), (cx - 260, 640), (cx - 120, 560), (cx + 120, 560), (cx + 260, 640), (cx + 300, 1024)], fill=coat, outline=line)
    d.polygon([(cx - 70, 560), (cx, 720), (cx + 70, 560)], fill=shirt)
    d.line([(cx - 120, 560), (cx - 20, 760)], fill=line, width=6)
    d.line([(cx + 120, 560), (cx + 20, 760)], fill=line, width=6)
    d.rectangle([cx + 130, 700, cx + 200, 760], outline=line, width=5)  # pocket
    # neck + head
    d.rectangle([cx - 45, 470, cx + 45, 575], fill=skin)
    d.ellipse([cx - 150, hy - 170, cx + 150, hy + 170], fill=skin, outline=line, width=4)
    d.chord([cx - 158, hy - 182, cx + 158, hy + 60], 180, 360, fill=hair)  # grey hair
    d.ellipse([cx - 168, hy - 10, cx - 130, hy + 60], fill=hair)
    d.ellipse([cx + 130, hy - 10, cx + 168, hy + 60], fill=hair)
    # glasses + eyes + calm mouth
    for sx in (-1, 1):
        ex = cx + sx * 62
        d.ellipse([ex - 44, hy + 10, ex + 44, hy + 80], outline=line, width=7)
        bl = (k % 23) == 0
        if bl:
            d.line([(ex - 16, hy + 46), (ex + 16, hy + 46)], fill=line, width=7)
        else:
            d.ellipse([ex - 14, hy + 30, ex + 14, hy + 62], fill=line)
        d.line([(ex - 34, hy - 12), (ex + 30, hy - 18)], fill=line, width=8)  # brows
    d.line([(cx - 18, hy + 46), (cx + 18, hy + 46)], fill=line, width=6)
    mo = 6 + int(10 * abs(math.sin(k * 1.7))) if k % 4 else 4
    d.ellipse([cx - 30, hy + 112, cx + 30, hy + 112 + mo], fill=line)
    # arms on the desk
    d.rectangle([0, 900, w, 1024], fill=line)
    d.polygon([(cx - 290, 1024), (cx - 250, 860), (cx - 60, 900), (cx - 80, 960)], fill=coat, outline=line)
    d.polygon([(cx + 290, 1024), (cx + 250, 860), (cx + 60, 900), (cx + 80, 960)], fill=coat, outline=line)
    if sub:
        d.text((60, 940), sub, font=F(40), fill=(220, 240, 255))
    rnd = random.Random(k)
    for _ in range(3):
        y = rnd.randint(0, h - 20)
        band = im.crop((0, y, w, y + rnd.randint(3, 14)))
        im.paste(band, (rnd.randint(-30, 30), y))
    im = crt(im, glow=0.45)
    im.save(p)
    return p


def holo_image(kind, k=0):
    """hologram slides: city_past, wall_build, isolate, recovered, parents, map"""
    p, ok = cache("holo_%s_%d" % (kind, k))
    if ok:
        return p
    w, h = 1024, 1024
    im = Image.new("RGB", (w, h), (2, 10, 22))
    d = ImageDraw.Draw(im)
    blue, light, dim = (110, 200, 255), (200, 240, 255), (40, 90, 150)
    if kind in ("city_past", "wall_build", "isolate"):
        rnd = random.Random(3)
        x = 0
        while x < w:
            bw = rnd.randint(40, 110)
            top = rnd.randint(380, 700)
            d.rectangle([x, top, x + bw, 900], outline=blue, width=3)
            for yy in range(top + 14, 900, 30):
                for xx in range(x + 8, x + bw - 10, 22):
                    if rnd.random() < 0.4:
                        d.rectangle([xx, yy, xx + 8, yy + 12], fill=dim)
            x += bw + 10
        if kind != "city_past":
            hgt = 900 if kind == "isolate" else int(900 - 640 * min(1, k / 30))
            d.rectangle([0, hgt, 40, 900], fill=light)
            d.rectangle([984, hgt, 1024, 900], fill=light)
            d.line([(0, hgt), (40, hgt)], fill=light, width=6)
            if kind == "isolate":
                d.arc([-200, 120, 1224, 1500], 180, 360, fill=light, width=6)
                d.text((260, 60), "EXPERIMENT 7", font=F(64), fill=light)
        else:
            d.text((300, 60), "CITY  2140", font=F(64), fill=light)
        d.line([(0, 900), (w, 900)], fill=blue, width=4)
    elif kind == "recovered":
        d.text((250, 60), "OUTSIDE  2150", font=F(64), fill=light)
        for i in range(40):
            rnd = random.Random(i)
            x, y = rnd.randint(0, w), rnd.randint(520, 900)
            s = rnd.randint(40, 110)
            d.polygon([(x, y - s), (x - s // 3, y), (x + s // 3, y)], outline=blue, fill=dim)
        d.arc([100, 300, 924, 1300], 200, 340, fill=blue, width=4)
        d.text((330, 950), "AIR: CLEAN", font=F(56), fill=(140, 255, 170))
    elif kind == "parents":
        d.rectangle([700, 300, 760, 900], fill=dim)  # the wall
        for cx, hair in ((330 + 6 * k, (200, 240, 255)), (450 + 6 * k, None)):
            person(d, cx, 900, 420, ((140, 220, 255), (80, 160, 230), (50, 120, 200)), hair=hair)
        d.text((180, 80), "THEY TRIED TO REVEAL THE TRUTH", font=F(44), fill=light)
    elif kind == "map":
        d.text((200, 60), "NORTHERN TOWER", font=F(72), fill=light)
        d.ellipse([200, 650, 260, 710], outline=blue, width=6)
        d.text((150, 720), "YOU", font=F(44), fill=blue)
        d.line([(230, 650), (560, 420), (760, 260)], fill=light, width=6)
        d.polygon([(760, 200), (720, 330), (800, 330)], fill=(255, 210, 90))
        d.text((640, 350), "N", font=F(60), fill=(255, 210, 90))
    im = crt(im, glow=0.45)
    im.save(p)
    return p


def family_photo():
    """old printed family picture: father, mother, the little boy (red headband) in the center"""
    p, ok = cache("family")
    if ok:
        return p
    w, h = 1024, 768
    im = Image.new("RGB", (w, h), (196, 176, 140))
    d = ImageDraw.Draw(im)
    for y in range(h):
        u = y / h
        d.line([(0, y), (w, y)], fill=(int(150 + 40 * u), int(170 + 30 * u), int(120 + 20 * u)))
    d.polygon([(0, 520), (300, 470), (700, 500), (1024, 450), (1024, 768), (0, 768)], fill=(90, 130, 80))
    skin = (238, 205, 170)
    person(d, 330, 700, 520, (skin, (90, 110, 140), (60, 60, 80)), hair=(70, 45, 30))
    person(d, 700, 700, 500, (skin, (170, 90, 90), (70, 60, 70)), hair=(90, 50, 30))
    person(d, 512, 700, 300, (skin, (60, 110, 200), (40, 50, 90)), band=True)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    sep = Image.new("RGB", (w, h), (120, 90, 50))
    im = Image.blend(im, sep, 0.22)
    noise = Image.effect_noise((w, h), 30).convert("RGB")
    im = Image.blend(im, noise, 0.06)
    fr = Image.new("RGB", (w + 60, h + 60), (235, 228, 210))
    fr.paste(im, (30, 30))
    fr.save(p)
    return p


def warning():
    p, ok = cache("warning")
    if ok:
        return p
    im = Image.new("RGB", (1600, 900), (160, 10, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([40, 40, 1560, 860], outline=(255, 230, 230), width=12)
    for i, ln in enumerate(["UNAUTHORIZED", "COMMUNICATION", "DETECTED"]):
        tw = d.textlength(ln, font=F(130))
        d.text(((1600 - tw) / 2, 170 + i * 190), ln, font=F(130), fill=(255, 255, 255))
    im = crt(im, lines=True, glow=0.3)
    im.save(p)
    return p


def plain(color, name):
    p, ok = cache("plain_" + name)
    if not ok:
        Image.new("RGB", (64, 64), color).save(p)
    return p


def screen_text(lines, name, bg=(150, 20, 18)):
    p, ok = cache(name)
    if ok:
        return p
    im = Image.new("RGB", (1600, 900), bg)
    d = ImageDraw.Draw(im)
    fs = 96 if max(len(l) for l in lines) < 22 else 76
    y0 = 450 - len(lines) * fs * 0.65
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F(fs))
        d.text(((1600 - tw) / 2, y0 + i * fs * 1.3), ln, font=F(fs), fill=(255, 255, 255))
    im = crt(im, glow=0.3)
    im.save(p)
    return p


def still(path, name, holo=False):
    """a rendered frame of the green world shown on the city screens"""
    p, ok = cache(name)
    if ok:
        return p
    try:
        im = Image.open(path).convert("RGB").resize((1600, 900))
    except Exception:
        im = Image.new("RGB", (1600, 900), (40, 120, 60))
    im = crt(im, glow=0.2)
    im.save(p)
    return p


def keyboard_png():
    """top view of an old keyboard: rows of pale keys on a dark case"""
    p, ok = cache("keyboard")
    if ok:
        return p
    w, h = 1024, 320
    im = Image.new("RGB", (w, h), (30, 32, 36))
    d = ImageDraw.Draw(im)
    rows = [14, 14, 13, 12]
    kw = (w - 40) / 14.5
    for r, n in enumerate(rows):
        off = 20 + r * kw * 0.25
        for i in range(n):
            x0 = off + i * kw
            d.rounded_rectangle([x0 + 4, 16 + r * 66, x0 + kw - 4, 16 + r * 66 + 56], 8, fill=(196, 192, 182), outline=(90, 88, 84), width=3)
    d.rounded_rectangle([w * 0.28, 16 + 4 * 66 - 6, w * 0.72, h - 8], 8, fill=(196, 192, 182), outline=(90, 88, 84), width=3)
    im.save(p)
    return p


def sci3d(k, holo=True):
    """frame k of the rendered 3D hologram scientist (sci_frames.py); green old-tape look when not holo"""
    p, ok = cache("sci3d_%d_%d" % (k % 48, holo))
    if ok:
        return p
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "assets", "gen", "sci", "sci_%03d.png" % (k % 48))
    if not os.path.exists(src):
        return scientist_png(k % 16, holo=holo)
    im = Image.open(src).convert("RGB")
    if not holo:
        g = im.convert("L")
        im = Image.merge("RGB", (g.point(lambda v: int(v * 0.45)), g, g.point(lambda v: int(v * 0.55))))
        im = Image.blend(im, Image.effect_noise(im.size, 50).convert("RGB"), 0.1)
    d = ImageDraw.Draw(im)
    d.text((24, 16), "REC 01", font=F(34), fill=(200, 240, 255) if holo else (190, 255, 200))
    im = crt(im, glow=0.35) if holo else crt(im)
    im.save(p)
    return p
