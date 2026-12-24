"""The ceremony in motion, 15 drawings a second, cut to the narrator (narr1, 29.10 - 46.80 s).
HALL_ANIM="<out dir>:<k>:<n>[:first,second,...]" python3 ep1_stills.py <chars5> <tmp dir> 960 hall <hall_wide,hall_crowd | hall_scan | hall_laugh,hall_mia>
The third part picks which audience is built: watching, none, laughing. Only the drawings of its own shots are made."""
import os, math, time, random
FPS = 15; N0 = 29.10; END = 17.70
CUTS = [q - N0 for q in (29.10, 31.05, 33.15, 35.05, 36.95, 39.05, 41.45, 43.25, 45.25)] + [END]
CLOSE, BEEP, Z1, PULL2, Z2 = (q - N0 for q in (34.36, 35.20, 36.14, 37.20, 38.24))
GROUP = {"watch": (0, 1), "stage": (2, 3, 4, 5), "laugh": (6, 7, 8)}
CLAP = (.062, .044, 0, .034)                                                 # palms: open, closing, together, opening (3.75 claps a second)
NF = round(END * FPS)


def ss(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)


def fr(t):
    return int(round(t * FPS))


def shot_of(i):
    return max(k for k in range(9) if i >= fr(CUTS[k]))


def pop(i, t0):
    """size of the number that jumps out at t0"""
    k = i - fr(t0); return 0 if k < 0 else (.45, 1.42, 1.22, .92, 1.03)[k] if k < 5 else 1.0


def digits(i):
    return "%04d" % random.Random(i // 2 * 7 + 3).randrange(1000, 9999)


def blink(i, *at):
    return any(fr(a) <= i < fr(a) + 2 for a in at)


def run(g, api):
    from mathutils import Vector as V
    import ep_post as E
    out, a, n, *pick = os.environ["HALL_ANIM"].split(":"); a, n = int(a), int(n); os.makedirs(out, exist_ok=True); OD = g["OD"]; P = g["P"]; hero = g["hero"]; mine = GROUP["laugh" if api["laugh"] else "watch" if api["seat"] else "stage"]
    todo = [int(q) for q in pick[0].split(",")] if pick else range(NF); todo = [i for i in todo if shot_of(i) in mine]; red = "#ff5040"; q0 = api["mia0"]
    for j, i in enumerate(todo):
        dst = os.path.join(out, "h%04d.png" % i)
        if j % n != a or os.path.exists(dst):
            continue
        t = i / FPS; sh = shot_of(i); u = t - CUTS[sh]; d = u / (CUTS[sh + 1] - CUTS[sh]); sw = lambda f, p=0: math.sin(2 * math.pi * f * t + p); T0 = time.time()
        k = dict(t=t, breath=1.5 * sw(.35), hy=1.2 * sw(.21, 1), hr=.8 * sw(.27, 2), cbreath=1.0 * sw(.25, 1), chy=1.2 * sw(.17), num=.012 * sw(.5)); v = dict(num=0, brd=" ", cf={}); sad = dict(eyes="open", brows="sad", smile=-.4, look=(.5, -.3)); shake = 0
        crew = dict(light=(-.30, -.80, -.52), spot=[.5, .55, .75], lift=.8)
        for o, *_ in api["seat"]:                                            # two seats in front of Mia stay empty so that nobody hides her
            o.hide_render = sh >= 7 and tuple(o["row"]) in ((0, 1), (0, 2), (0, 3)) + (((0, 4), (0, 5)) if sh == 8 else ())
        if sh == 0:                                                          # he walks out in front of everybody
            k.update(walk=.15 + 1.28 * u, hy=-14 * ss(u, .7, 1.3), chy=6); c = ((-1.9 + .45 * d, -14.6 + 1.5 * d, 3.75 - .1 * d), (.0, 3.0, 3.50 - .12 * d), -1.5, 27); v.update(cuffed=False, ink=.42, hf=dict(eyes="open", brows="sad", smile=0, look=(0, 0)))
        elif sh == 1:                                                        # what he sees
            k.update(hy=-14 + 34 * ss(u, .15, 1.6), hp=-3); c = ((1.05 - .22 * d, 5.0 - .35 * d, 2.95 - .10 * d), (-.55, -8, 2.05), 1.5, 24); v.update(opening=62, **crew)
        elif sh == 2:                                                        # the bracelet shuts
            q = (t - CLOSE) * FPS; op = 62 + 3 * sw(1.1) if q < -3 else (46, 24, 5, 0, 4, 0)[int(min(5, max(0, q + 3)))]; k.update(fing=.75 * (max(0, 1 - abs(q - 1) / 4)), lever=.55 * ss(t, CLOSE - .45, CLOSE)); shake = .010 if 0 <= q < 3 else 0; c = ((-.34 + .05 * d, 1.92 + .07 * d, 2.26 - .05 * d), (.27, 2.66, 1.92), -4, 46 + 5 * d); v.update(opening=op, lcd="" if t < CLOSE + .2 else "8888")
        elif sh == 3:                                                        # beep, digits race, zero
            on = t >= BEEP; z = i >= fr(Z1); k.update(lever=.55 + .45 * ss(t, BEEP - .1, BEEP + .15), flinch=max(0, 1 - abs(i - fr(Z1) - 2) / 6), hy=k["hy"] - 6 * ss(t, BEEP, BEEP + .3), chy=k["chy"] + 16 * ss(t, Z1, Z1 + .3), chp=-10 * ss(t, Z1, Z1 + .3)); v.update(num=pop(i, Z1), brd="0" if z else digits(i) if on else " ", lcd="0" if z else digits(i) if on else "8888", hf=dict(eyes="wide" if z else "open", brows="sad", smile=-.8 if z else -.2, look=(.3, .6 if z else -.2)), cf=dict(eyes="wide", mouth="o", brows="up", look=(-.4, .4)) if z else {}); shake = .03 if 0 <= i - fr(Z1) < 4 else 0; c = ((-1.6 + .18 * d, -1.6 + .35 * d, 2.15), (.12 + .05 * d, 4.2, 3.12), -1.5, 28)
        elif sh == 4:                                                        # once more; the same
            z = i >= fr(Z2); go = t >= PULL2 + .15; k.update(lever=1 - ss(t, CUTS[4], PULL2) + ss(t, PULL2, PULL2 + .22), hp=5 * ss(t, PULL2, PULL2 + .4) * (not z), flinch=.8 * max(0, 1 - abs(i - fr(Z2) - 2) / 6), chp=6 * (1 - ss(t, Z2, Z2 + .3)), chy=k["chy"] + 9 * ss(t, Z2, Z2 + .3)); v.update(num=pop(i, Z2) if z else 1 - ss(t, PULL2, PULL2 + .2), brd="0" if z or not go else digits(i), lcd="0" if z or not go else digits(i), hf=dict(sad, eyes="closed" if blink(i, CUTS[4] + .5) else "wide" if z else "open", smile=-1.0 if z else -.4, look=(.1, .1) if z else (.5, -.4)), cf=dict(eyes="wide" if z else "open", mouth="a" if z else "flat", brows="up", look=(-.5, .1) if z else (-.3, -.4))); shake = .022 if 0 <= i - fr(Z2) < 4 else 0; c = ((-1.35 + .16 * d, -.05 + .30 * d, 2.05), (.42, 2.95, 2.12), 0, 33)
        elif sh == 5:                                                        # his face
            w = ss(u, .9, 1.4); k.update(hy=-14 + 6 * w, hp=-7 + 14 * w, hr=-4 * w, chy=12 * sw(.6), chp=4); v.update(num=1, brd="0", lcd="0", hf=dict(eyes="closed" if blink(i, CUTS[5] + .85) else "open", brows="sad", smile=-1.0, look=(.05, round(.8 * (1 - w) - .7 * w, 1))), cf=dict(eyes="half", mouth="frown", brows="up", look=(-.5, 0))); c = ((-.62 + .10 * d, 1.02 + .34 * d, 2.40), (.13, 3.0, 2.50), 1.5, 36)
        elif sh == 6:                                                        # the whole hall
            c = ((.9 - .25 * d, -1.2 - .45 * d, 1.95 - .05 * d), (-2.3, -5.9, 1.42), 2, 36); shake = .006; v.update(brd="0", num=1, **crew)
        else:                                                                # only she claps
            ph = i % 4; e = sh == 8; hop = (0, .05, .075, .05, 0, -.01)[i % 12] if e and i % 12 < 6 else 0; k.update(gap=.034 * 0 + CLAP[ph], hop=hop, mhr=4 * sw(.8), mhp=-3 + 2.5 * sw(1.9), mhy=2 * sw(.5), mbr=1.5 * sw(1.87)); eyes = "happy" if e and u > .45 and u < 1.15 else "closed" if blink(i, CUTS[7] + .9) else "open"; v.update(brd="0", num=1, mf=dict(eyes=eyes, mouth="laugh", brows="up", look=(0, .3)), **dict(crew, spot=[.5, .5, .62], lift=.75))
            c = ((q0 + V((-1.25 + .15 * d, 2.15 - .25 * d, .16)), q0 + V((.10, 0, -.16)), -1.5, 36)) if not e else ((q0 + V((-.50 + .05 * d, 1.42 - .16 * d, .02)), q0 + V((.0, 0, -.09)), 1.5, 42))
        if shake:
            rn = random.Random(i); c = (V(c[0]) + V([rn.uniform(-1, 1) * shake for _ in range(3)]), *c[1:])
        api["act"](**k); T1 = time.time(); glow = []
        if v["brd"] == "0" and 2 < sh < 6:
            glow = [(V((0, 6.5, 5.35)), 1.1, red, .30)] + ([(api["zero"].location.copy(), .20, red, .28 + .35 * max(0, 1 - abs(i - fr(Z1 if sh == 3 else Z2)) / 6))] if v["num"] > .3 else [])
        nm = "h%04d" % i; api["view"](nm, *c, glow=glow, layout=os.path.join(out, "layout%d.json" % sh) if sh in (0, 1, 6, 7, 8) else None, **v); T2 = time.time(); pre = os.path.join(OD, nm); E.draw(pre, dst + ".tmp.png"); os.replace(dst + ".tmp.png", dst)
        for x in ("_rgb.png", "_buf.npz", "_meta.json"):
            os.path.exists(pre + x) and os.remove(pre + x)
        print("FRAME", i, "shot", sh, "act %.1f render %.1f post %.1f" % (T1 - T0, T2 - T1, time.time() - T2), flush=True)
