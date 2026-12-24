"""Mia's drawn face, projected onto the front of her smooth head. mia_png(eyes, look, mouth, brows) -> png path"""
import os, math
from PIL import Image, ImageDraw, ImageFilter
SK, INK_, LIP = (244, 194, 158), (58, 30, 34), (196, 84, 88)


def bez(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def stroke(d, pts, w0, w1, col, mid=None):
    """tapered brush stroke; mid = width in the middle"""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = i / (n - 1); r = (w0 + (w1 - w0) * t if mid is None else (w0 + (mid - w0) * math.sin(math.pi * t) if t < .5 else w1 + (mid - w1) * math.sin(math.pi * t))) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def mia_png(folder, eyes="open", look=(0, 0), mouth="smile", brows="calm"):
    p = os.path.join(folder, "mia_%s_%.2f_%.2f_%s_%s.png" % (eyes, look[0], look[1], mouth, brows))
    if os.path.exists(p):
        return p
    S = 2048; im = Image.new("RGB", (S, S), SK); AX = .65                       # AX = head width / height: circles stay round on the head
    X = lambda x: S / 2 + x * S / 2; Y = lambda z: S / 2 - z * S / 2; U = S / 2
    b = Image.new("L", (S, S), 0); bd = ImageDraw.Draw(b)
    for sg in (-1, 1):
        bd.ellipse([X(sg * .50) - .17 * U, Y(-.36) - .08 * U, X(sg * .50) + .17 * U, Y(-.36) + .08 * U], fill=60)
    im.paste((246, 150, 130), mask=b.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    for sg in (-1, 1):
        cx, cy = X(sg * .41), Y(-.13); rx, ry = .188 * U, .096 * U; k = {"open": 1.0, "wide": 1.25, "half": .6, "closed": 0, "happy": 0}[eyes]
        inn, out = (cx - sg * rx, cy + ry * .30), (cx + sg * rx, cy - ry * .10)
        if k:
            upl = bez(inn, (cx - sg * rx * .05, cy - ry * 2.15 * k), out); low = bez(out, (cx + sg * rx * .10, cy + ry * 1.75), inn)
            m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(upl + low, fill=255); e = Image.new("RGB", (S, S), (250, 244, 238)); ed = ImageDraw.Draw(e)
            ix, iy = cx + look[0] * .055 * U, cy - .008 * U + look[1] * .03 * U; r = .130 * U; q = r * AX
            ed.ellipse([ix - r, iy - q, ix + r, iy + q], fill=(62, 34, 28)); ed.ellipse([ix - r * .82, iy - q * .70, ix + r * .82, iy + q * .84], fill=(122, 74, 46)); ed.ellipse([ix - r * .45, iy - q * .45, ix + r * .45, iy + q * .45], fill=(28, 16, 20)); ed.ellipse([ix - r * .55, iy - q * .62, ix - r * .12, iy - q * .19], fill=(255, 255, 255))
            sh = Image.new("L", (S, S), 0); ImageDraw.Draw(sh).line(upl, fill=110, width=int(.05 * U)); e.paste((96, 66, 72), mask=sh); im.paste(e, mask=m); d = ImageDraw.Draw(im)
            stroke(d, upl, .010 * U, .024 * U, INK_, .030 * U); stroke(d, bez(out, (out[0] + sg * .02 * U, out[1] - .008 * U), (out[0] + sg * .042 * U, out[1] - .026 * U)), .022 * U, .005 * U, INK_)
            stroke(d, low[4:26], .004 * U, .004 * U, (150, 92, 78), .010 * U); stroke(d, [(x, y - .038 * U) for x, y in upl[7:35]], .003 * U, .003 * U, (196, 134, 112), .009 * U)
        else:
            s_ = -1 if eyes == "happy" else 1; stroke(d, bez((cx - rx, cy + .02 * U), (cx, cy + .02 * U + s_ * .11 * U), (cx + rx, cy + .02 * U)), .010 * U, .010 * U, INK_, .026 * U)
        by = Y(.105); i_, o_ = {"calm": (0, 0), "up": (-.04, -.04), "sad": (-.05, .02), "down": (.05, -.015)}[brows]
        stroke(d, bez((cx - sg * rx * .95, by + i_ * U + .012 * U), (cx + sg * rx * .2, by - .050 * U + min(i_, o_) * U), (cx + sg * rx * 1.25, by + o_ * U + .022 * U)), .024 * U, .007 * U, (92, 54, 42), .030 * U)
    nx, ny = X(0), Y(-.385)
    stroke(d, bez((nx - .050 * U, ny + .002 * U), (nx, ny + .024 * U), (nx + .050 * U, ny + .002 * U)), .008 * U, .008 * U, (176, 104, 84), .012 * U)
    stroke(d, bez((nx + .085 * U, ny - .050 * U), (nx + .112 * U, ny - .018 * U), (nx + .080 * U, ny + .002 * U)), .004 * U, .006 * U, (190, 118, 96), .011 * U)
    mx, my = X(0), Y(-.585)
    if mouth == "smile":
        d.polygon(bez((mx - .17 * U, my), (mx, my + .125 * U), (mx + .17 * U, my)) + bez((mx + .17 * U, my), (mx, my + .035 * U), (mx - .17 * U, my)), fill=(228, 146, 130)); d.polygon(bez((mx - .17 * U, my), (mx - .04 * U, my - .050 * U), (mx, my - .018 * U)) + bez((mx, my - .018 * U), (mx + .04 * U, my - .050 * U), (mx + .17 * U, my)) + bez((mx + .17 * U, my), (mx, my + .040 * U), (mx - .17 * U, my)), fill=(212, 122, 112))
        stroke(d, bez((mx - .24 * U, my - .040 * U), (mx, my + .078 * U), (mx + .24 * U, my - .040 * U)), .008 * U, .008 * U, (122, 52, 54), .015 * U)
        for sg in (-1, 1):
            stroke(d, bez((mx + sg * .245 * U, my - .062 * U), (mx + sg * .272 * U, my - .040 * U), (mx + sg * .262 * U, my - .012 * U)), .004 * U, .004 * U, (196, 126, 104), .010 * U)
    elif mouth == "flat":
        stroke(d, bez((mx - .07 * U, my + .01 * U), (mx, my + .005 * U), (mx + .07 * U, my + .01 * U)), .008 * U, .008 * U, (140, 52, 60), .018 * U)
    else:                                                                  # talking: a (big), e (mid), o (round)
        w, h = {"a": (.115, .115), "e": (.12, .065), "o": (.065, .085), "laugh": (.15, .13)}[mouth]
        pts = bez((mx - w * U, my - .02 * U), (mx, my + .006 * U), (mx + w * U, my - .02 * U)) + bez((mx + w * U, my - .02 * U), (mx, my + 2 * h * U), (mx - w * U, my - .02 * U)) if mouth != "o" else [(mx + w * U * math.cos(a), my + .03 * U + h * U * math.sin(a)) for a in [i / 40 * 6.2832 for i in range(41)]]
        d.polygon(pts, fill=(126, 34, 46)); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=255); t = Image.new("RGB", (S, S), (126, 34, 46)); td = ImageDraw.Draw(t); td.ellipse([mx - w * U * .8, my + h * U * .55, mx + w * U * .8, my + h * U * 1.9], fill=(236, 110, 116))
        if mouth in ("a", "laugh", "e"):
            td.rectangle([mx - w * U, my - .03 * U, mx + w * U, my + .022 * U], fill=(255, 252, 246))
        im.paste(t, mask=m); d = ImageDraw.Draw(im); d.line(pts + pts[:1], fill=(110, 36, 48), width=int(.012 * U), joint="curve")
    im.resize((1024, 1024), Image.LANCZOS).save(p + ".%d.png" % os.getpid()); os.replace(p + ".%d.png" % os.getpid(), p); return p
