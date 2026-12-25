"""Part 2, 30.0 - 32.2 s: everybody stops in front of the big screen"""
from p2_law import *


def build(need):
    common(); wipe("banner", "wire", "bt"); fr_, dk = M("#4a4866", shade="#2c2a4c"), M("#3a3a58", shade="#24223e"); y = 21; box("frm", (0, y + .25, 7.0), (11.4, .5, 6.7), fr_, bev=.08); [box("leg", (sg * 5.0, y + .3, 2.0), (.45, .45, 4.0), dk) for sg in (-1, 1)]; [box("leg2", (sg * 5.0, y + .3, .2), (1.1, 1.1, .5), dk, bev=.05) for sg in (-1, 1)]; G_["m"] = pic_mat("news", news(0, "")); s = pic_panel("scr", 10.7, 6.02, G_["m"]); s.location = (0, y - .03, 7.0); [box("lampb", (x, y - .2, 10.45), (.5, .5, .18), dk) for x in (-4, -1.3, 1.3, 4)]
    G_["pe"] = stander(-15); people(G_["pe"], 7, 92, (-6.2, 6.2), (-8.6, 17), lambda x, y: 180 + math.degrees(math.atan2(-x, 21 - y)) * -1, gap=.86)


def shot(q):
    next(n for n in G_["m"].node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(news(min(15, 6 + q.n // 2), ""), check_existing=True); return dict(cam=((-1.9 + .45 * q.d, -13.2 + 2.0 * q.d, 3.5 - .25 * q.d), (.15, 12, 4.45), -1.2, 25), nums=sway(q.t), ink=.5)


SHOTS = [(30.0, None, shot)]; END = 32.2
