"""Drawn adult faces for the townspeople: face(folder, spec, eyes, look, mouth, brows) -> png projected on the front of the head"""
import os, math
from PIL import Image, ImageDraw, ImageFilter
from mia_face import bez, stroke


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mul(c, k):
    return tuple(int(max(0, min(255, a * b))) for a, b in zip(c, k if isinstance(k, tuple) else (k,) * 3))


def face(folder, sp, eyes="open", look=(0, 0), mouth="flat", brows="calm"):
    p = os.path.join(folder, "ph%s_%s_%.1f_%.1f_%s_%s.png" % (sp["i"], eyes, look[0], look[1], mouth, brows))
    if os.path.exists(p):
        return p
    S = 1536; SK = hx(sp["skin"]); HR = hx(sp.get("brow", sp["hair"])); fem = sp["g"] < .5; AX = .66; old = sp.get("old", 0); INK_ = (44, 24, 34)
    ln = mul(SK, (.66, .56, .56)); lip = mul(SK, (.86, .62, .62)) if not fem else mul(SK, (.90, .54, .56)); im = Image.new("RGB", (S, S), SK)
    X = lambda x: S / 2 + x * S / 2; Y = lambda z: S / 2 - z * S / 2; U = S / 2; b = Image.new("L", (S, S), 0); bd = ImageDraw.Draw(b)
    for sg in (-1, 1):
        bd.ellipse([X(sg * .50) - .17 * U, Y(-.32) - .08 * U, X(sg * .50) + .17 * U, Y(-.32) + .08 * U], fill=46 if fem else 24)
    im.paste(mul(SK, (1.0, .74, .72)), mask=b.filter(ImageFilter.GaussianBlur(34)))
    if sp.get("beard"):                                                      # stubble / beard painted on the jaw, with a hole for the mouth
        m = Image.new("L", (S, S), 0); md = ImageDraw.Draw(m); hi = -.30 if sp["beard"] == "full" else -.42
        md.polygon([(X(-1.1), Y(.05)), (X(-.80), Y(.0)), (X(-.70), Y(-.36)), (X(-.30), Y(hi - .12)), (X(0), Y(hi - .14)), (X(.30), Y(hi - .12)), (X(.70), Y(-.36)), (X(.80), Y(.0)), (X(1.1), Y(.05)), (X(1.1), Y(-1.1)), (X(-1.1), Y(-1.1))], fill=255)
        md.ellipse([X(-.21), Y(-.555), X(.21), Y(-.72)], fill=0); m = m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.5)); c = HR if sp["beard"] == "full" else tuple(int(a * .55 + q * .45) for a, q in zip(SK, HR)); im.paste(c, mask=m)
    d = ImageDraw.Draw(im); EX, EY, ERX, ERY = .39, -.045, (.158 if fem else .148), (.066 if fem else .052)
    for sg in (-1, 1):
        cx, cy = X(sg * EX), Y(EY); rx, ry = ERX * U, ERY * U; k = {"open": 1.0, "wide": 1.45, "half": .62, "closed": 0, "happy": 0}[eyes]; inn, out = (cx - sg * rx, cy + ry * .35), (cx + sg * rx, cy + ry * .02)
        if k:
            upl = bez(inn, (cx - sg * rx * .05, cy - ry * 2.1 * k), out); low = bez(out, (cx + sg * rx * .10, cy + ry * (1.7 if k < 1.2 else 2.2)), inn); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(upl + low, fill=255); e = Image.new("RGB", (S, S), (246, 240, 234)); ed = ImageDraw.Draw(e)
            ix, iy = cx + look[0] * .055 * U, cy - .004 * U + look[1] * .025 * U; r = .084 * U; q = r * AX; ed.ellipse([ix - r, iy - q, ix + r, iy + q], fill=(46, 28, 30)); ed.ellipse([ix - r * .78, iy - q * .6, ix + r * .78, iy + q * .82], fill=hx(sp.get("iris", "#6a4630"))); ed.ellipse([ix - r * .42, iy - q * .42, ix + r * .42, iy + q * .42], fill=(24, 14, 20)); ed.ellipse([ix - r * .5, iy - q * .6, ix - r * .1, iy - q * .18], fill=(255, 255, 255))
            sh = Image.new("L", (S, S), 0); ImageDraw.Draw(sh).line(upl, fill=100, width=int(.036 * U)); e.paste((96, 66, 72), mask=sh); im.paste(e, mask=m); d = ImageDraw.Draw(im); stroke(d, upl, .008 * U, .018 * U, INK_, .022 * U if fem else .017 * U)
            if fem:
                stroke(d, bez(out, (out[0] + sg * .02 * U, out[1] - .006 * U), (out[0] + sg * .036 * U, out[1] - .022 * U)), .016 * U, .004 * U, INK_)
            stroke(d, low[6:26], .003 * U, .003 * U, ln, .007 * U); stroke(d, [(x, y - .030 * U) for x, y in upl[7:35]], .002 * U, .002 * U, ln, .007 * U)
        else:
            s_ = -1 if eyes == "happy" else 1; stroke(d, bez((cx - rx, cy + .012 * U), (cx, cy + .012 * U + s_ * .075 * U), (cx + rx, cy + .012 * U)), .008 * U, .008 * U, INK_, .020 * U)
            if eyes == "happy":
                stroke(d, bez((cx + sg * rx * 1.1, cy - .01 * U), (cx + sg * rx * 1.3, cy + .0 * U), (cx + sg * rx * 1.45, cy + .03 * U)), .003 * U, .003 * U, ln, .007 * U)
        by = Y(.115); i_, o_ = {"calm": (0, 0), "up": (-.045, -.045), "sad": (-.05, .02), "down": (.055, -.02)}[brows]; w = sp.get("bw", .026 if fem else .046) * U
        stroke(d, bez((cx - sg * rx * 1.05, by + i_ * U + .010 * U), (cx + sg * rx * .2, by - .040 * U + min(i_, o_) * U), (cx + sg * rx * 1.30, by + o_ * U + .026 * U)), w * .8, w * .25, mul(HR, .85), w)
        if old:
            stroke(d, bez((cx - sg * rx * .8, cy + .075 * U), (cx, cy + .115 * U), (cx + sg * rx * .8, cy + .070 * U)), .002 * U, .002 * U, ln, .008 * U)
        if old or mouth in ("laugh", "smirk"):
            stroke(d, bez((X(sg * .155), Y(-.41)), (X(sg * .27), Y(-.48)), (X(sg * .30), Y(-.63))), .003 * U, .003 * U, ln, .010 * U)
        if sp.get("glasses"):
            q = [(cx + .215 * U * math.cos(a), cy + .010 * U + .125 * U * math.sin(a) * (1 - .12 * math.cos(a) * sg)) for a in [2 * math.pi * i / 60 for i in range(62)]]; d.line(q, fill=(52, 34, 48), width=int(.020 * U), joint="curve"); d.line([(cx + sg * .21 * U, cy - .02 * U), (X(sg * 1.0), cy - .05 * U)], fill=(52, 34, 48), width=int(.018 * U))
    if sp.get("glasses"):
        d.line(bez((X(-.18), Y(-.04)), (X(0), Y(.02)), (X(.18), Y(-.04))), fill=(52, 34, 48), width=int(.018 * U))
    if old:
        for z, w in ((.30, .30), (.38, .22)):
            stroke(d, bez((X(-w), Y(z)), (X(0), Y(z + .03)), (X(w), Y(z))), .002 * U, .002 * U, ln, .008 * U)
    nx, ny = X(0), Y(-.40); stroke(d, bez((nx - .070 * U, ny + .002 * U), (nx, ny + .030 * U), (nx + .070 * U, ny + .002 * U)), .008 * U, .008 * U, ln, .013 * U)
    for sg in (-1, 1):
        stroke(d, bez((nx + sg * .110 * U, ny - .060 * U), (nx + sg * .150 * U, ny - .020 * U), (nx + sg * .105 * U, ny + .004 * U)), .004 * U, .006 * U, ln, .011 * U)
    mx, my = X(0), Y(-.635); dk = mul(lip, .55)
    if sp.get("stache") and mouth == "laugh":                                  # the open mouth sits below the moustache
        my += .075 * U
    if mouth in ("flat", "smirk", "frown"):
        w = .19 if not fem else .17; c = {"flat": (0, .006, 0), "smirk": (-.055, .05, -.02), "frown": (.03, -.035, .03)}[mouth]
        if fem or mouth != "flat":
            d.polygon(bez((mx - w * U, my + c[0] * U * .4), (mx, my + (.075 + c[1]) * U), (mx + w * U, my + c[2] * U * .4)) + bez((mx + w * U, my + c[2] * U * .4), (mx + .05 * U, my - .06 * U), (mx, my - .030 * U)) + bez((mx, my - .030 * U), (mx - .05 * U, my - .06 * U), (mx - w * U, my + c[0] * U * .4)), fill=lip)
        else:
            stroke(d, bez((mx - .10 * U, my + .055 * U), (mx, my + .070 * U), (mx + .10 * U, my + .055 * U)), .003 * U, .003 * U, ln, .012 * U)
        stroke(d, bez((mx - w * U, my + c[0] * U), (mx, my + c[1] * U), (mx + w * U, my + c[2] * U)), .008 * U, .008 * U, dk, .015 * U)
    else:
        w, h = {"laugh": (.31, .19), "a": (.14, .085), "o": (.075, .075), "e": (.16, .05)}[mouth]
        pts = bez((mx - w * U, my - .045 * U), (mx, my + .005 * U), (mx + w * U, my - .045 * U)) + bez((mx + w * U, my - .045 * U), (mx, my + 2 * h * U), (mx - w * U, my - .045 * U)) if mouth != "o" else [(mx + w * U * math.cos(a), my + .02 * U + h * U * math.sin(a)) for a in [i / 40 * 6.2832 for i in range(41)]]
        m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=255); t = Image.new("RGB", (S, S), (104, 26, 40)); td = ImageDraw.Draw(t); td.ellipse([mx - w * U * .6, my + h * U * .50, mx + w * U * .6, my + h * U * 2], fill=(206, 92, 98))
        if mouth != "o":
            td.polygon([(x, y + .040 * U) for x, y in pts[:41]] + [(x, y - .1 * U) for x, y in pts[:41]][::-1], fill=(252, 248, 240))
        im.paste(t, mask=m); d = ImageDraw.Draw(im); d.line(pts + pts[:1], fill=dk, width=int(.014 * U), joint="curve")
    if sp.get("stache"):
        my = Y(-.635) - (.02 * U if mouth == "laugh" else 0)
        for sg in (-1, 1):
            d.polygon(bez((mx, my - .125 * U), (mx + sg * .16 * U, my - .150 * U), (mx + sg * .27 * U, my + .010 * U)) + bez((mx + sg * .27 * U, my + .010 * U), (mx + sg * .12 * U, my - .025 * U), (mx, my - .045 * U)), fill=HR)
    im.resize((768, 768), Image.LANCZOS).save(p + ".%d.png" % os.getpid()); os.replace(p + ".%d.png" % os.getpid(), p); return p
