from ep_cast import *


def build_room(g):
    shot, noshadow, mia, LAB = g["shot"], g["noshadow"], g["mia"], g["LAB"]
    for i in range(6):
        g["hide"](g["CZ"][i])
    sun((-.55, .62, -.60), 3.3)
    for i in range(14):                                    # floor boards
        box("board", (-3.3 + i * .5, 0, -.05), (.49, 6, .1), M(("#c98a5c", "#bd7f54", "#d19666")[i % 3], shade="#6b4468", blotch=.5, bscale=1.2))
    w = noshadow(box("wall", (0, 2.1, 1.6), (9, .1, 3.4), M("#e8b98a", shade="#a87890", blotch=.4, bscale=.6)))
    noshadow(box("wains", (0, 2.03, .42), (9, .06, .84), M("#a8644e", shade="#6a3c5c", blotch=.4))); noshadow(box("rail", (0, 1.99, .87), (9, .12, .07), M("#7c4640")))
    for i in range(18):
        noshadow(box("slat", (-4.2 + i * .5, 1.99, .42), (.025, .03, .8), M("#8a5046")))
    sk = K.flat("dusk", "#ff9e6a"); wx = 1.25                 # window on the evening city
    noshadow(box("wf", (wx, 2.0, 1.85), (1.5, .12, 1.5), M("#fbe9d0"))); noshadow(box("wg", (wx, 1.96, 1.85), (1.28, .1, 1.28), sk))
    noshadow(box("sun_", (wx + .3, 1.905, 1.62), (.001, .001, .001), sk)); r = random.Random(4)
    for i in range(8):
        h = r.uniform(.25, .75); noshadow(box("sky", (wx - .56 + i * .16, 1.90, 1.21 + h / 2), (.15, .012, h), K.flat("sk%d" % i, ("#7a4a86", "#8c5690", "#6a3f7c")[i % 3])))
        for q in range(int(h / .16)):
            if r.random() < .6:
                noshadow(box("lit", (wx - .56 + i * .16 + r.choice((-.03, .03)), 1.89, 1.27 + q * .16), (.03, .01, .045), K.flat("lit", "#ffd878")))
    noshadow(box("m1", (wx, 1.875, 1.85), (.05, .03, 1.28), M("#fbe9d0"))); noshadow(box("m2", (wx, 1.875, 1.85), (1.28, .03, .05), M("#fbe9d0")))
    for sg in (-1, 1):                                     # curtains
        for i in range(4):
            noshadow(cyl("cur", (wx + sg * (.70 + .085 * i), 1.86, 1.72), .055, 1.95, M("#c9566a" if i % 2 else "#d8687a", shade="#7a3560"), n=14))
    noshadow(cyl("rod", (wx, 1.86, 2.72), .025, 2.3, M("#6b4040"), (0, R(90), 0), n=12))
    box("bed", (-.35, 1.05, .22), (2.5, 1.35, .28), M("#8a5046", blotch=.3)); box("mat", (-.35, 1.05, .43), (2.4, 1.28, .20), M("#f6ead8", shade="#b090b0"), bev=.06)
    box("blk", (-.35, .98, .50), (2.44, 1.36, .13), M("#4f8fc0", shade="#35508a", blotch=.35), bev=.05); box("pil", (-1.25, 1.25, .66), (.55, .75, .20), M("#fff6e8", shade="#c0a4c0"), bev=.08)
    box("head", (-1.66, 1.05, .62), (.10, 1.45, 1.1), M("#7c4640"), bev=.03)
    box("nst", (1.35, 1.35, .28), (.55, .5, .56), M("#a8644e", blotch=.3), bev=.02); cyl("lst", (1.35, 1.35, .70), .035, .28, M("#e8c05a")); cyl("lsh", (1.35, 1.35, .94), .22, .27, K.flat("lamp", "#ffe6a0"), r2=.13)
    for i, (x, z, t, c) in enumerate(((-.9, 1.75, "∞", "#ff4a78"), (-.45, 2.05, "∞", "#3a8fd0"), (-1.35, 2.1, "∞", "#f0a030"), (-.15, 1.62, "∞", "#5aa860"))):    # her drawings
        n = "draw%d" % i; o = noshadow(panel(n, .34, .24)); o.location = (x, 2.02 - .002 * i, z); o.rotation_euler = (0, R((-6, 5, 8, -4)[i]), 0); screen_img(n, num_png(t, c, bg="#fff8ea", w=340, h=240))
    sit = lambda a=-86, b=84, sp=6: {"upperleg01__L": (a, 0, -sp), "upperleg01__R": (a, 0, sp), "lowerleg01__L": (b, 0, 0), "lowerleg01__R": (b, 0, 0), "foot__L": (0, 0, 0), "foot__R": (0, 0, 0)}
    d = sit(); P.open_hand(d, "L"); d["spine03"] = (7, 0, 0)
    pose(hero, (-.32, .42, 0), 12, d, {"L": (.62, -.16, -.38), "R": (.42, .10, -.72)}, hz=0, face_yaw=22, tilt=-14)
    d = sit(-84, 60); P.fist(d, "R", .7); d["spine03"] = (10, 0, 0); d["spine05"] = (6, 0, 0)
    pose(mia, (.36, .44, 0), -14, d, {"R": (.70, -.10, -.20), "L": (.30, .25, -.75)}, headw=1.28, hz=0, face_yaw=-34, tilt=-12)
    for rig, seat in ((hero, .57), (mia, .57)):               # sit on the blanket
        z = min(P.bone_w(rig, "upperleg01.L").z, P.bone_w(rig, "upperleg01.R").z); rig.location.z += seat + .085 * rig.scale.x - z
    bpy.context.view_layer.update()
    s = Scanner(hero, "L", 1.15); s.show("∞", "#ff5a8a"); s.follow((.25, -.75, .65))
    # the marker reaches the display
    tip = s.lcd.matrix_world.translation; sh = P.bone_w(mia, "upperarm01.R"); dv = (sh - tip).normalized()
    F.hand_ik(mia, {"R": (tip + Vector((.055, -.03, .085)), sh + Vector((-.1, -.5, -.6))), "L": (sh + Vector((.10, -.16, -.30)), sh + Vector((.4, -.1, -.5)))}); bpy.context.view_layer.update()
    hw = P.bone_w(mia, "finger2-1.R"); a, b = tip + (hw - tip).normalized() * .006, hw + (hw - tip).normalized() * .05
    c = cyl("marker", (a + b) / 2, .011, (b - a).length, M("#ff5a8a"), n=14); c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler(); c.pass_index = 5
    face(hero, eyes="calm", brows="calm", smile=.8, look=(.35, .45)); face(mia, eyes="calm", brows="up", smile=1.0, look=(-.35, .5))
    aim((.10, -2.75, 1.12), (.12, .6, .98), -1.5, 36); shot("room_wide", grade="warm")
    t = tip; aim(t + Vector((.16, -.62, .34)), t + Vector((.02, 0, .02)), 3, 40); shot("room_scan", grade="warm")
    h = head_o(mia).matrix_world.translation; aim(h + Vector((-.30, -1.05, .02)), h + Vector((-.03, 0, -.05)), 2, 40); face(mia, eyes="open", brows="up", mouth=.35, look=(-.2, 0)); shot("room_mia", grade="warm")
