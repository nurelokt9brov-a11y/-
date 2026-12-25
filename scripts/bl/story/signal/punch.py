"""One living right punch for every fighter. t = seconds from the contact.
Down and coiled (-1.2 .. -.5), a held breath that trembles, then the push starts at the back foot: hips, chest, shoulder, fist; after the contact the shock runs back through the body."""
import math
T_K = (-1.2, -.80, -.48, -.26, -.10, 0, .12, .60)


def ss(x, a, b):
    x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)


def kf(t, v):
    if t <= T_K[0]:
        return v[0]
    for i in range(len(T_K) - 1):
        if t <= T_K[i + 1]:
            u = (t - T_K[i]) / (T_K[i + 1] - T_K[i]); u = u * u * (3 - 2 * u); return v[i] + (v[i + 1] - v[i]) * u
    return v[-1]


def body(t, m=1.0):
    """-> joint angles, twist, lean, how far the body is behind its place (metres, scale 1). m = how big the movement is"""
    K = lambda *v: kf(t, v); d = {}; hold = ss(t, -.8, -.5) * (1 - ss(t, -.27, -.2)); tr = hold * math.sin(t * 67); bob = math.sin(t * 12) * (1 - ss(t, -1.2, -.8)); rb = math.exp(-max(0, t) * 6) * math.sin(max(0, t) * 26) * (t > 0); br = math.sin(t * 5) * ss(t, .4, .9)
    tw = K(2, -14, -21, -20, 3, 17, 20, 15) * m - 4 * rb; ln = K(6, 9, 5, 7, 19, 25, 21, 16) * m + .5 * tr + 7 * rb + 1.0 * br; hip = K(0, -8, -14, 2, 16, 14, 10, 8) * m
    d["upperleg01__L"] = (K(-24, -34, -44, -66, -66, -60, -66, -58) - 3 * bob, 0, -9); d["lowerleg01__L"] = (K(28, 50, 58, 62, 54, 58, 70, 60) + 5 * bob, 0, 0); d["foot__L"] = (K(-4, -14, -12, 6, 10, 2, -4, -2), 0, 0)
    d["upperleg01__R"] = (K(8, -14, -24, -6, 26, 34, 30, 28) - 3 * bob, 0, 12); d["lowerleg01__R"] = (K(22, 52, 66, 50, 20, 10, 20, 20) + 5 * bob, 0, 0); d["foot__R"] = (K(-12, -30, -30, -34, -40, -38, -36, -34), 0, 0)
    d["spine05"] = (ln * .62, 0, hip * .5); d["spine03"] = (ln * .48, 2.0 * rb, tw); d["spine02"] = (2, 0, tw); d["spine01"] = (.6 * tr, 0, tw * .7)
    d["neck01"] = (-ln * .30 - 2 + 3 * rb, 0, -tw * 1.2 - hip * .25); d["head"] = (-ln * .55 - 2 + 6 * rb, 0, -tw - hip * .25); return d, tw, ln, K(0, -.10, -.26, -.24, -.06, 0, 0, 0) * m


def hands(t, sR, sL, f, s, up, hit, big=1.0):
    """-> right hand, its pole, left hand, its pole (world)"""
    a, b = ss(t, -1.15, -.62), ss(t, -.25, 0); guard, cock = sR + (f * .30 - up * .06 - s * .06) * big, sR + (-f * .30 - up * .16 + s * .20) * big; cock = cock + up * .006 * big * math.sin(t * 71) * ss(t, -.7, -.5)
    k = min(1, max(0, (t + .17) / .17)) ** 1.6; arc = math.sin(math.pi * k) * .10 * big; r = guard.lerp(cock, a).lerp(hit, k) + s * arc + up * arc * .4
    rp = (sR + (s * .4 - up * .7 - f * .1) * big).lerp(sR + (s * .55 + up * .12 - f * 1.0) * big, a).lerp(sR + (s * .8 - up * .5) * big, ss(t, -.12, 0))
    l = (sL + (f * .34 - up * .14 + s * .02) * big).lerp(sL + (f * .50 + up * .02 - s * .02) * big, a).lerp(sL + (-f * .16 - up * .42 - s * .20) * big, ss(t, -.20, .03)); lp = (sL + (-s * .5 - up * .9) * big).lerp(sL + (-f * 1.1 - s * .4 - up * .3) * big, ss(t, -.20, .0)); return r, rp, l, lp
