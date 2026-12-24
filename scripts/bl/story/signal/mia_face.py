"""Mia's drawn face, projected onto the front of her smooth head. mia_png(eyes, look, mouth, brows) -> png path"""
import os, math
from PIL import Image, ImageDraw, ImageFilter
SK, INK_, LIP = (255, 214, 184), (58, 30, 34), (196, 84, 88)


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
    S = 2048; im = Image.new("RGB", (S, S), SK)
    X = lambda x: S / 2 + x * S / 2; Y = lambda z: S / 2 - z * S / 2; U = S / 2
    b = Image.new("L", (S, S), 0); bd = ImageDraw.Draw(b)
    for sg in (-1, 1):
        bd.ellipse([X(sg * .52) - .15 * U, Y(-.42) - .085 * U, X(sg * .52) + .15 * U, Y(-.42) + .085 * U], fill=120)
    im.paste((255, 150, 140), mask=b.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(im)
    for sg in (-1, 1):
        cx, cy = X(sg * .37), Y(-.12); rx, ry = .155 * U, .205 * U; k = {"open": 1.0, "wide": 1.12, "half": .72, "closed": 0, "happy": 0}[eyes]
        if k:
            m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m); md.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
            top = cy + ry - 2 * ry * k; md.rectangle([0, 0, S, top], fill=0)
            e = Image.new("RGB", (S, S), (255, 253, 250)); ed = ImageDraw.Draw(e); ed.rectangle([0, 0, S, top + .055 * U], fill=(226, 212, 226))
            ix, iy = cx + look[0] * .055 * U, cy + look[1] * .06 * U + .01 * U; r1, r2 = .118 * U, .158 * U
            ed.ellipse([ix - r1, iy - r2, ix + r1, iy + r2], fill=(74, 36, 30))
            for j in range(30):                                            # the iris glows toward its lower edge
                t = j / 29; q = 1 - .10 * t; yy = iy + r2 * (.10 + .55 * t); h = r2 * .30 * (1 - t * .6); col = tuple(int(a + (c - a) * t) for a, c in zip((100, 52, 34), (190, 112, 62)))
                ed.ellipse([ix - r1 * .78 * (1 - t * .35), yy - h, ix + r1 * .78 * (1 - t * .35), yy + h * .7], fill=col)
            ed.ellipse([ix - r1 * .46, iy - r2 * .52, ix + r1 * .46, iy + r2 * .36], fill=(30, 14, 20))
            ed.ellipse([ix - r1 * .62, iy - r2 * .72, ix - r1 * .02, iy - r2 * .14], fill=(255, 255, 255)); ed.ellipse([ix + r1 * .26, iy + r2 * .30, ix + r1 * .56, iy + r2 * .56], fill=(255, 240, 225))
            im.paste(e, mask=m); d = ImageDraw.Draw(im); L_ = top
            lid = bez((cx - sg * rx * 1.02, L_ + ry * .52 * k), (cx - sg * rx * .1, L_ - ry * .42 * k), (cx + sg * rx * 1.16, L_ + ry * .44 * k)); stroke(d, lid, .012 * U, .030 * U, INK_, .042 * U)
            for a, b_ in ((.88, .30), (1.08, .20)):                       # two lashes at the outer corner
                stroke(d, bez((cx + sg * rx * (a + .02), L_ + ry * (.24 if a < 1 else .44) * k), (cx + sg * rx * (a + .22), L_ + ry * .16), (cx + sg * rx * (a + .36), L_ - ry * (b_ - .22))), .026 * U, .006 * U, INK_)
            stroke(d, bez((cx - sg * rx * .25, cy + ry * 1.02), (cx + sg * rx * .4, cy + ry * 1.10), (cx + sg * rx * .92, cy + ry * .62)), .004 * U, .008 * U, (150, 84, 76), .011 * U)
            stroke(d, bez((cx - sg * rx * .7, L_ - ry * .06), (cx, L_ - ry * .40), (cx + sg * rx * .85, L_ + ry * .02)), .004 * U, .004 * U, (214, 146, 122), .010 * U)
        else:
            s_ = -1 if eyes == "happy" else 1; lid = bez((cx - rx, cy + .04 * U), (cx, cy + .04 * U + s_ * .20 * U), (cx + rx, cy + .04 * U)); stroke(d, lid, .014 * U, .014 * U, INK_, .040 * U)
        by = Y(.235); dy = {"calm": (0, 0), "up": (-.05, -.05), "sad": (-.07, .02), "down": (.07, -.01)}[brows]
        stroke(d, bez((cx - sg * rx * .85, by + dy[0] * U + .02 * U), (cx + sg * rx * .1, by - .075 * U + dy[1] * U), (cx + sg * rx * 1.15, by + dy[1] * U + .03 * U)), .020 * U, .008 * U, (112, 60, 42), .030 * U)
    nx, ny = X(0), Y(-.40); stroke(d, bez((nx - .032 * U, ny), (nx, ny + .020 * U), (nx + .032 * U, ny)), .006 * U, .006 * U, (214, 134, 112), .014 * U)
    mx, my = X(0), Y(-.60)
    if mouth == "smile":
        stroke(d, bez((mx - .125 * U, my - .012 * U), (mx, my + .085 * U), (mx + .125 * U, my - .012 * U)), .008 * U, .008 * U, (140, 52, 60), .020 * U)
    elif mouth == "flat":
        stroke(d, bez((mx - .07 * U, my + .01 * U), (mx, my + .005 * U), (mx + .07 * U, my + .01 * U)), .008 * U, .008 * U, (140, 52, 60), .018 * U)
    else:                                                                  # talking: a (big), e (mid), o (round)
        w, h = {"a": (.115, .115), "e": (.12, .065), "o": (.065, .085), "laugh": (.15, .13)}[mouth]
        pts = bez((mx - w * U, my - .02 * U), (mx, my + .006 * U), (mx + w * U, my - .02 * U)) + bez((mx + w * U, my - .02 * U), (mx, my + 2 * h * U), (mx - w * U, my - .02 * U)) if mouth != "o" else [(mx + w * U * math.cos(a), my + .03 * U + h * U * math.sin(a)) for a in [i / 40 * 6.2832 for i in range(41)]]
        d.polygon(pts, fill=(126, 34, 46)); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=255); t = Image.new("RGB", (S, S), (126, 34, 46)); td = ImageDraw.Draw(t); td.ellipse([mx - w * U * .8, my + h * U * .55, mx + w * U * .8, my + h * U * 1.9], fill=(236, 110, 116))
        if mouth in ("a", "laugh", "e"):
            td.rectangle([mx - w * U, my - .03 * U, mx + w * U, my + .022 * U], fill=(255, 252, 246))
        im.paste(t, mask=m); d = ImageDraw.Draw(im); d.line(pts + pts[:1], fill=(110, 36, 48), width=int(.012 * U), joint="curve")
    im.resize((1024, 1024), Image.LANCZOS).save(p); return p
