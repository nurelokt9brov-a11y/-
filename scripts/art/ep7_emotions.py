# Generates art/ep7/emotions.svg: Ep7 cast with reference-style emotions (drawn style of the approved servant).
INK = "#1b1726"
HEAD = '<path d="M88 194 C84 120 144 92 212 92 C282 92 336 122 334 192 C334 256 284 290 210 290 C138 290 90 262 88 194 Z" fill="#ffffff" stroke-width="11"/><path d="M312 150 C334 178 334 220 318 244 C302 266 278 278 256 283 C296 258 318 214 312 150 Z" fill="#e9ecf3" stroke="none"/>'
def L(d, w=8): return f'<path d="{d}" stroke-width="{w}"/>'
def F(d): return f'<path d="{d}" fill="{INK}" stroke="none"/>'
def teeth(x0, y0, w, h, n=5):
    s = f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="{h*0.45:.0f}" fill="#fff" stroke-width="6"/>'
    s += L(f"M{x0+4} {y0+h/2} L{x0+w-4} {y0+h/2}", 3)
    for i in range(1, n): s += L(f"M{x0+w*i/n:.0f} {y0+3} L{x0+w*i/n:.0f} {y0+h-3}", 3)
    return s
def goggle(cx, cy, r=21, px=0, py=0): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke-width="6"/><circle cx="{cx+px}" cy="{cy+py}" r="{r*0.38:.0f}" fill="{INK}" stroke="none"/>'
def sweat(x=300, y=140): return f'<path d="M{x} {y} C{x-12} {y+20} {x-12} {y+34} {x} {y+34} C{x+12} {y+34} {x+12} {y+20} {x} {y} Z" fill="#7fc4ff" stroke-width="4"/>'
MO = "<<M>>"
def M(x): return MO + x + MO
FACES = {
  "smug": F("M150 192 C150 214 176 214 176 192 Z")+F("M238 192 C238 214 264 214 264 192 Z")+L("M144 191 L182 191",7)+L("M232 191 L270 191",7)+L("M144 166 L182 162",10)+L("M232 154 L270 168",10)+M(L("M196 244 C206 252 222 250 230 238",6)),
  "happy": L("M148 200 C154 182 172 182 178 200",8)+L("M236 200 C242 182 260 182 266 200",8)+L("M146 158 C156 150 172 150 182 156",9)+L("M232 156 C242 150 258 150 268 158",9)+M(f'<path d="M176 228 C182 268 240 268 246 228 Z" fill="#4a1a20" stroke-width="6"/><path d="M190 252 C200 262 222 262 232 252 C222 246 200 246 190 252 Z" fill="#e0606a" stroke="none"/>'),
  "angry": L("M142 152 L184 178",12)+L("M272 152 L230 178",12)+F("M150 190 L178 196 C178 214 152 216 150 196 Z")+F("M264 190 L236 196 C236 214 262 216 264 196 Z")+M(teeth(178, 226, 64, 26)),
  "shock": goggle(162, 192)+goggle(252, 192)+L("M142 150 C154 138 170 138 182 146",9)+L("M232 146 C244 138 260 138 272 150",9)+M(f'<ellipse cx="211" cy="252" rx="13" ry="20" fill="#4a1a20" stroke-width="6"/>'),
  "laugh": L("M146 178 L178 194 L146 210",8)+L("M268 178 L236 194 L268 210",8)+L("M146 156 C156 148 172 148 182 154",9)+L("M232 154 C242 148 258 148 268 156",9)+M(f'<path d="M172 226 C178 272 244 272 250 226 Z" fill="#4a1a20" stroke-width="6"/>'+teeth(180, 226, 62, 12, 6)),
  "nervous": f'<circle cx="163" cy="196" r="10" fill="{INK}"/><circle cx="251" cy="196" r="10" fill="{INK}"/>'+L("M146 170 L182 160",9)+L("M232 160 L268 170",9)+M(L("M186 246 C194 238 202 252 210 244 C218 236 226 252 236 244",5))+sweat(),
  "greedy": goggle(163, 194, 19, 4, 0)+goggle(251, 194, 19, -4, 0)+L("M144 160 L182 154",9)+L("M232 154 L270 160",9)+M(f'<path d="M166 224 C172 276 250 276 256 224 Z" fill="#4a1a20" stroke-width="6"/>'+teeth(172, 224, 78, 16, 7))+'<path d="M290 120 L296 132 L308 134 L296 138 L290 150 L284 138 L272 134 L284 132 Z" fill="#f2c230" stroke-width="3"/>',
  "sad": L("M146 200 C154 214 172 214 178 200",8)+L("M236 200 C242 214 260 214 268 200",8)+L("M146 166 L182 154",9)+L("M232 154 L268 166",9)+M(L("M190 254 C200 240 222 240 232 254",6))+'<path d="M162 214 C158 236 166 256 160 276" stroke="#7fc4ff" stroke-width="9"/><path d="M252 214 C256 236 248 256 254 276" stroke="#7fc4ff" stroke-width="9"/>',
}
def stache(): return f'<path d="M208 232 C196 222 176 224 166 236 C162 242 166 248 172 244 C182 236 196 238 208 242 C220 238 234 236 244 244 C250 248 254 242 250 236 C240 224 220 222 208 232 Z" fill="{INK}" stroke-width="3"/>'
def hat(kind, col):
    if kind == "top": return f'<path d="M120 108 C150 92 270 92 300 106 L296 118 C266 106 154 106 124 120 Z" fill="{col}" stroke-width="8"/><path d="M150 104 L146 -4 C186 -12 238 -12 278 -4 L272 100 C236 92 186 92 150 104 Z" fill="{col}" stroke-width="9"/><path d="M152 78 C188 70 236 70 272 76 L271 92 C236 86 188 86 152 94 Z" fill="#b3262f" stroke="none"/>'
    if kind == "bowler": return f'<path d="M112 116 C150 100 272 100 310 116 C300 126 124 126 112 116 Z" fill="{col}" stroke-width="8"/><path d="M140 112 C136 52 170 30 212 30 C254 30 288 52 282 112 C252 104 170 104 140 112 Z" fill="{col}" stroke-width="9"/>'
    if kind == "hair": return f'<path d="M100 150 C96 96 150 80 212 80 C276 80 326 100 322 150 C300 120 250 110 210 118 C170 110 124 120 100 150 Z" fill="{col}" stroke-width="9"/>'
    if kind == "cap": return f'<path d="M104 132 C104 84 150 70 212 70 C274 70 318 84 318 132 Z" fill="{col}" stroke-width="9"/><path d="M200 128 C240 122 320 124 344 138 C320 148 240 144 200 140 Z" fill="{col}" stroke-width="8"/>'
    return ""
def body(coat, shade, arms, extra=""):
    legs = '<path d="M182 520 C178 620 186 720 176 860 L150 866" stroke="#2c2a48" stroke-width="11"/><path d="M232 520 C240 630 226 740 236 858 L262 862" stroke="#2c2a48" stroke-width="11"/>'
    torso = f'<path d="M128 300 C126 262 168 252 208 252 C252 252 292 262 292 306 C298 380 300 470 286 516 C272 548 146 552 132 516 C116 470 122 380 128 300 Z" fill="{coat}" stroke-width="10"/><path d="M250 262 C286 270 292 300 292 320 C298 392 300 470 286 516 C276 538 250 544 236 545 C262 500 268 380 250 262 Z" fill="{shade}" stroke="none"/>'
    return legs + torso + extra + arms
def hand(x, y): return f'<circle cx="{x}" cy="{y}" r="13" fill="{INK}" stroke="none"/>'
ARMS = {
  "down":  L("M128 330 C96 400 92 500 104 604",10)+hand(104,608)+L("M292 330 C324 400 328 500 316 604",10)+hand(316,608),
  "hip":   L("M128 330 C92 400 84 500 104 600",10)+hand(106,604)+L("M296 330 C346 390 352 470 300 512",10)+hand(296,514),
  "clasp": L("M126 330 C82 410 90 520 160 556 C186 566 200 540 204 526",10)+L("M294 330 C338 410 330 520 260 556 C234 566 220 540 216 526",10)+hand(204,522)+hand(218,522),
  "up":    L("M128 330 C90 290 70 200 60 120",10)+hand(58,112)+L("M292 330 C330 290 350 200 360 120",10)+hand(362,112),
  "fists": L("M128 330 C80 380 70 440 110 470",10)+hand(114,470)+L("M292 330 C340 380 350 440 310 470",10)+hand(306,470),
  "face":  L("M128 330 C70 330 80 250 120 230",10)+hand(124,228)+L("M292 330 C350 330 340 250 300 230",10)+hand(296,228),
  "belly": L("M128 330 C90 400 110 460 170 440",10)+hand(172,438)+L("M292 330 C330 400 310 470 250 470",10)+hand(248,470),
}
SUIT = '<path d="M176 262 L208 360 L240 262 Z" fill="#fff" stroke-width="5"/><path d="M176 262 L208 360 L186 380 L160 270" fill="#585c66" stroke-width="5"/><path d="M240 262 L208 360 L230 380 L256 270" fill="#585c66" stroke-width="5"/><path d="M200 272 L216 272 L222 330 L208 346 L194 330 Z" fill="#b3262f" stroke-width="4"/>'
def btns(c): return f'<g fill="{c}" stroke="{INK}" stroke-width="3">' + "".join(f'<circle cx="{x}" cy="{y}" r="8"/>' for y in (320, 370, 420) for x in (190, 226)) + '</g>'
def tie(c): return f'<path d="M190 268 L226 268 L208 282 Z" fill="#fff" stroke-width="4"/><path d="M202 280 L214 280 L220 340 L208 354 L196 340 Z" fill="{c}" stroke-width="4"/>'
CAST = [
  ("LUSTIG", "smug", "#6f7480", "#5c616c", SUIT, "hip", ("top", "#1d1a24"), True),
  ("POISSON", "greedy", "#9a6a3e", "#85582f", btns("#e8c56a"), "clasp", ("bowler", "#4a3222"), False),
  ("DEALER 1", "shock", "#3f8a4f", "#337540", btns("#e8e1d0"), "up", ("bowler", "#2a2a2a"), False),
  ("DEALER 2", "angry", "#b8323c", "#9c2832", tie("#1d1a24"), "fists", ("hair", "#5a3420"), True),
  ("DEALER 3", "nervous", "#3a6fd0", "#2f5db4", tie("#f2b630"), "belly", ("cap", "#2b3a6a"), False),
  ("DEALER 4", "laugh", "#7a3fa8", "#66338e", btns("#f2b630"), "belly", ("hair", "#2a1d16"), False),
  ("DEALER 5", "sad", "#e07a2f", "#c46624", tie("#2f56c4"), "face", ("bowler", "#3a2618"), False),
]
def face(emo, st):
    a = FACES[emo].split(MO)
    eyes = a[0] + (a[2] if len(a) > 2 else ""); mouth = a[1] if len(a) > 1 else ""
    if st: return eyes + f'<g transform="translate(0,16)">{mouth}</g>' + f'<g transform="translate(208,232) scale(0.85) translate(-208,-244)">{stache()}</g>'
    return eyes + mouth
def char(x, y, sc, c, face_=None, head_only=False):
    name, emo, coat, shade, extra, arms, (hk, hc), st = c
    emo = face_ or emo
    inner = (HEAD + face(emo, st) + hat(hk, hc)) if head_only else (body(coat, shade, ARMS[arms] if arms not in ("up", "face") else "", extra) + HEAD + face(emo, st) + hat(hk, hc) + (ARMS[arms] if arms in ("up", "face") else ""))
    return f'<g transform="translate({x},{y}) scale({sc})" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" fill="none">{inner}</g>'
W, Hh = 2100, 1500
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}"><rect width="{W}" height="{Hh}" fill="#bfe3ff"/>']
lab = lambda x, y, t, s=30: f'<text x="{x}" y="{y}" font-family="Arial Black, Arial" font-weight="900" font-size="{s}" text-anchor="middle" fill="{INK}">{t}</text>'
for i, c in enumerate(CAST):
    x = 30 + i * 296
    out.append(char(x, 70, 0.66, c)); out.append(lab(x + 140, 680, c[0], 28)); out.append(lab(x + 140, 714, c[1].upper(), 22))
out.append(lab(W / 2, 800, "LUSTIG — ALL EMOTIONS", 40))
for i, e in enumerate(FACES):
    x = 40 + i * 258
    out.append(char(x, 880, 0.58, CAST[0], face_=e, head_only=True)); out.append(lab(x + 122, 1080, e.upper(), 26))
out.append(lab(W / 2, 1170, "POISSON — ALL EMOTIONS", 40))
for i, e in enumerate(FACES):
    x = 40 + i * 258
    out.append(char(x, 1230, 0.58, CAST[1], face_=e, head_only=True)); out.append(lab(x + 122, 1430, e.upper(), 26))
out.append("</svg>")
open("art/ep7/emotions.svg", "w").write("".join(out))
print("ok")

# ---- export drawing parts for the Remotion 2D video ----
import json
parts = {"head": HEAD, "eyes": {}, "mouth": {}, "stache": stache(), "hats": {k: hat(k, "HATCOL") for k in ("top", "bowler", "hair", "cap")}}
for k, v in FACES.items():
    a = v.split(MO); parts["eyes"][k] = a[0] + (a[2] if len(a) > 2 else ""); parts["mouth"][k] = a[1] if len(a) > 1 else ""
parts["suit"] = SUIT; parts["btns"] = btns("TRIM"); parts["tie"] = tie("TIECOL")
open("src/ep7/art2d.json", "w").write(json.dumps(parts))
print("parts ok")
