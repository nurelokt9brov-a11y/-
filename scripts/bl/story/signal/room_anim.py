"""The bedroom scene in motion, 15 drawings a second, timed to the voices.
ROOM_ANIM="<out dir>:<k>:<n>[:first,second,...]" python3 ep1_stills.py <chars4> <tmp dir> 960 room"""
import os, math, json, time
FPS = 15; MIA0 = .30; NAR0 = 4.05; NCUT = 46.90; END = 8.6                   # Mia's line starts, the narrator comes back in, the scene ends
CUTS = [0, 2.25, 4.0, 6.05, END]
VIS = [(0, .10, "e"), (.10, .32, "o"), (.32, .55, "e"), (.55, .86, "flat"), (.86, 1.02, "a"), (1.02, 1.12, "flat"), (1.12, 1.28, "a"), (1.28, 1.42, "e"), (1.42, 1.58, "o"), (1.58, 1.7, "flat"), (2.16, 2.27, "e"), (2.27, 2.42, "a"), (2.42, 2.5, "flat"), (2.50, 2.74, "o"), (2.74, 2.88, "e"), (2.88, 3.0, "flat")]


def ss(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)


def blink(t, *at):
    """closed amount of a blink that starts at each given time"""
    for a in at:
        for j, v in enumerate((.55, 1.0, .5)):
            if a + j / FPS <= t + 1e-4 < a + (j + 1) / FPS:
                return v
    return 0


def state(t):
    m = "smile"
    for a, b, v in VIS:
        if a + MIA0 <= t < b + MIA0:
            m = v
    shot = max(i for i in range(4) if t + 1e-6 >= CUTS[i]); u = t - CUTS[shot]; sw = lambda f, p=0: math.sin(2 * math.pi * f * t + p)
    k = dict(t=t + 3, hsmile=1.6, breath=1.6 * sw(.27), num=.012 * sw(.4), hy=1.2 * sw(.19, 1), hr=1.0 * sw(.23, 2), hp=1.2 * sw(.27, .6), mmouth=m, mr=1.6 * sw(.33, .4), mp=1.2 * sw(.5, 1.2), mlean=.8 * sw(.27, 2))
    talk = m not in ("smile", "flat"); k["mp"] += 1.6 * talk
    bm, bh = blink(t, 1.45, 3.45, 5.2, 7.5), blink(t, .75, 2.9, 4.7, 6.9)
    if shot == 0:
        k.update(draw=.08 + .92 * min(1, max(0, (t - .1) / 2.0)), hlook=(.75, .05 - .30 * ss(t, .9, 1.2)), hsmile=.5 + 1.1 * ss(t, 1.1, 1.8))
    elif shot == 1:
        k.update(draw=1.0, lift=.06 * ss(u, 0, .15), rest=ss(u, .05, .55), mlean=-3 * ss(u, .1, .7), my=-6 * ss(t, 3.2, 3.7), hlook=(.75, -.25))
    elif shot == 2:                                                           # another morning, the same drawing
        k.update(draw=.08 + .92 * ss(u, .1, 1.75), hlook=(.75, -.2), hy=k["hy"] - 4 + 4 * ss(u, .2, .9))
    else:                                                                     # done: she sits back, he looks up at the wall of drawings
        q = ss(u, .3, 1.1); k.update(draw=1.0, lift=.06 * ss(u, 0, .2), rest=ss(u, .1, .65), mlean=-5 * ss(u, .1, .8), hlook=(.75, -.3 * q), hsmile=1.6 + .4 * q, my=-10 * q)
    k["meyes"] = "closed" if bm > .9 else "half" if bm else ("happy" if shot == 3 and 6.6 < t < 7.4 or shot == 1 and t > 3.55 and t < 3.9 else "open"); k["hblink"] = bh
    k["hlook"] = tuple(round(v, 1) for v in k["hlook"]); k["hsmile"] = round(k["hsmile"], 1); k["mlook"] = (-.55, .15)
    return shot, u, k


def run(g, api):
    from mathutils import Vector
    import ep_post as E, room_set as RS
    out, a, n, *pick = os.environ["ROOM_ANIM"].split(":"); a, n = int(a), int(n); os.makedirs(out, exist_ok=True); bpy, P, mia, OD = g["bpy"], g["P"], g["mia"], g["OD"]; NF = round(END * FPS)
    fr = [int(q) for q in pick[0].split(",")] if pick else range(NF); wall = api["wall"]
    ST = api["act"](); hc0, mh0 = ST["hc"].copy(), P.bone_w(mia, "head").copy()
    for j, i in enumerate(fr):
        dst = os.path.join(out, "r%04d.png" % i)
        if j % n != a or os.path.exists(dst):
            continue
        t = i / FPS; shot, u, k = state(t); T0 = time.time(); st = api["act"](**k); T1 = time.time(); d = u / (CUTS[shot + 1] - CUTS[shot]); V = Vector
        for q, o in enumerate(wall):                                          # the wall fills up, one sheet after another
            t0 = CUTS[3] + .30 + q * .105; w = (t - t0) * FPS; o.hide_render = not (shot == 3 and w >= -1e-3); s = {0: 1.25, 1: .94}.get(round(w), 1.0); o.scale = (s,) * 3
        if shot == 0:
            m = (hc0 + mh0) / 2; c = (m + V((-.42 + .10 * d, -1.74 + .14 * d, .12)), m + V((.02, 0, .13)), 2, 38)
        elif shot == 1:
            c = (mh0 + V((-.30 + .04 * d, -1.02 + .12 * d, .01)), mh0 + V((-.115, .02, .055)), 2, 44)
        elif shot == 2:
            c = (V((-1.22 + .16 * d, -2.15 + .12 * d, 1.42)), V((.34, .85, .98)), -1.5, 25)
        else:
            c = (V((.02 - .06 * d, -1.55 - .25 * d, 1.18)), V((.22, 1.0, 1.52)), 1.5, 30)
        nm = "r%04d" % i; api["view"](nm, *c, st=st, nonum=shot == 1); pre = os.path.join(OD, nm); T2 = time.time(); E.draw(pre, dst)
        for x in ("_rgb.png", "_buf.npz", "_meta.json"):
            os.path.exists(pre + x) and os.remove(pre + x)
        print("FRAME", i, "act %.1f render %.1f post %.1f" % (T1 - T0, T2 - T1, time.time() - T2), flush=True)
