"""a delivery truck of our own design, its front to -y; returns the empty that carries it"""
from stage import *
from hall_set import lathe


def build_truck():
    before = set(bpy.data.objects); body, tr, dk, gl, ty, hub = M("#d8603c", shade="#8a3450", blotch=.2, bscale=1.2), M("#f0e2c8", shade="#a890a8", blotch=.2), M("#3c3a56", shade="#24223e"), M("#8ec4d8", shade="#5a7fa8"), M("#2c2a3c", shade="#1a1828"), M("#d8d2dc", shade="#8c86a4")
    box("cg", (0, 1.55, 1.75), (2.2, 3.5, 2.1), tr, bev=.07); [box("cgl", (sg * 1.11, 1.55, 1.75), (.03, 3.1, .26), body) for sg in (-1, 1)]; box("fr", (0, .4, .62), (1.7, 6.0, .22), dk)
    vs = [(-1.02, -2.45, .62), (1.02, -2.45, .62), (1.02, -.35, .62), (-1.02, -.35, .62), (-1.02, -2.45, 1.45), (1.02, -2.45, 1.45), (1.02, -.35, 2.40), (-1.02, -.35, 2.40), (-1.02, -2.10, 1.62), (1.02, -2.10, 1.62), (.96, -1.62, 2.40), (-.96, -1.62, 2.40)]
    # cab as posts and panels, so that the driver is seen through the windows
    box("hood", (0, -2.05, 1.05), (2.04, .9, .92), body, bev=.12); box("cabf", (0, -1.0, .95), (2.04, 1.35, .72), body, bev=.05); box("roof", (0, -.95, 2.46), (2.0, 1.45, .12), body, bev=.05); box("back", (0, -.32, 1.85), (2.0, .08, 1.2), body)
    for sg in (-1, 1):
        box("pf", (sg * .96, -1.60, 1.88), (.09, .09, 1.16), body); box("pb", (sg * .96, -.40, 1.88), (.09, .16, 1.16), body); box("mir", (sg * 1.18, -1.62, 1.75), (.10, .06, .34), dk, bev=.02); box("lmp", (sg * .72, -2.51, 1.08), (.34, .05, .24), M("#fff0c0"), bev=.03); box("fnd", (sg * .98, -1.95, .78), (.26, .95, .20), dk, bev=.05); box("dlin", (sg * 1.025, -1.0, .98), (.01, 1.1, .03), dk); box("dhan", (sg * 1.04, -.62, 1.10), (.03, .16, .05), hub, bev=.01)
    box("grl", (0, -2.51, .98), (.86, .05, .34), dk, bev=.02); [box("grl2", (0, -2.54, .88 + .1 * i), (.8, .03, .03), hub) for i in range(3)]; box("bmp", (0, -2.58, .58), (2.1, .18, .24), hub, bev=.04); box("dash", (0, -1.50, 1.30), (1.8, .28, .16), dk, bev=.03); cu = tube_ring((-.45, -1.28, 1.50), .19, dk); box("seat", (0, -.62, 1.35), (1.7, .22, .75), M("#7a4a44", shade="#4a2c40"), bev=.05)
    wh = []
    for sg in (-1, 1):
        for y in (-1.95, 1.0, 2.3):
            c = cyl("tyre", (sg * .92, y, .44), .44, .30, ty, (0, R(90), 0), 28); h = cyl("hub", (sg * 1.08, y, .44), .22, .03, hub, (0, R(90), 0), 18); wh += [c, h]
    e = bpy.data.objects.new("truck", None); COL.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in before and o is not e and o.parent is None]:
        o.parent = e
    return e


def tube_ring(c, r, m):
    from room_set import tube
    return tube("wheel", [(c[0] + r * math.cos(a), c[1] - .35 * r * math.sin(a) * .8, c[2] + r * math.sin(a) * .9) for a in [2 * math.pi * i / 24 for i in range(25)]], .016, m)
