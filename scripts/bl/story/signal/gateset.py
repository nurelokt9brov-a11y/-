"""the great gate at the end of the avenue: a real opening through the wall, a concrete portal,
two ribbed steel leaves that slide apart, amber beacons, and daylight pouring in"""
import math
import bpy
import world as W
from exitset import tex_mat, _stripes

R = math.radians
GW, GH = 40.0, 50.0  # opening


def build():
    wall = bpy.data.objects.get("WALL")
    wallm = wall.data.materials[0] if wall else None
    if wall:
        bpy.data.objects.remove(wall, do_unlink=True)
    conc = tex_mat("gconc", "concrete_wall_008", 14.0, tint=(0.4, 0.41, 0.44, 1), macro=0.4)
    # the wall rebuilt around a real passage (y 310..350)
    W.box("WALL_L", (430, 40, 260), (-GW / 2 - 215, 330, 130), conc)
    W.box("WALL_R", (430, 40, 260), (GW / 2 + 215, 330, 130), conc)
    W.box("WALL_T", (GW, 40, 260 - GH), (0, 330, GH + (260 - GH) / 2), conc)
    tun = tex_mat("gtun", "concrete_floor_worn_001", 6.0, tint=(0.4, 0.4, 0.42, 1))
    W.box("gfloor", (GW, 60, 0.4), (0, 335, 0.0), tun)
    # portal: deep pilasters + lintel standing proud of the wall face
    for sx in (-1, 1):
        W.box("gpil%d" % sx, (22, 14, 64), (sx * (GW / 2 + 11), 303, 32), conc)
        for k in range(6):
            W.box("grib%d_%d" % (sx, k), (22.6, 1.0, 1.2), (sx * (GW / 2 + 11), 295.6, 6 + k * 10), conc)
    W.box("glint", (GW + 44, 14, 12), (0, 303, GH + 6), conc)
    W.box("gsign", (24, 0.6, 4), (0, 295.8, GH + 6), W.pbr("gsignm", "#c9a227", "#a8861d", rough=0.5, metal=0.4))
    # two steel leaves, ribbed, hazard stripes along the meeting edge and the bottom
    steel = tex_mat("gsteel", "metal_plate", 5.0, tint=(0.3, 0.32, 0.36, 1))
    rib = tex_mat("grib", "rusty_metal_02", 3.0, tint=(0.22, 0.2, 0.2, 1))
    haz = _stripes()
    leaves = []
    for sx in (-1, 1):
        root = bpy.data.objects.new("gleaf%d" % sx, None)
        bpy.context.scene.collection.objects.link(root)
        root.location = (sx * GW / 4, 311.2, 0)
        parts = [W.box("glp%d" % sx, (GW / 2, 2.0, GH), (0, 0, GH / 2), steel)]
        for k in range(9):
            parts.append(W.box("glr%d_%d" % (sx, k), (GW / 2 - 1, 0.6, 0.8), (0, -1.2, 3 + k * 5.5), rib))
        for k in range(0):
            parts.append(W.box("glv%d_%d" % (sx, k), (0.8, 0.6, GH - 2), (-GW / 4 + 2 + k * (GW / 2 - 4) / 3, -1.3, GH / 2), rib))
        parts.append(W.box("glh%d" % sx, (1.6, 0.7, GH), (-sx * (GW / 4 - 0.8), -1.4, GH / 2), haz))
        parts.append(W.box("glb%d" % sx, (GW / 2, 0.7, 1.6), (0, -1.4, 0.8), haz))
        for o in parts:
            o.parent = root
        leaves.append(root)
    # amber beacons on the lintel
    beacons = []
    for sx in (-1, 1):
        W.cyl("gbeac%d" % sx, 0.8, 1.2, (sx * 14, 295.5, GH + 13), W.emis("gbeacm", "#ffa020", 30), verts=16)
        l = W.light("POINT", (sx * 14, 294.5, GH + 13), 0.0, (1.0, 0.6, 0.15), 1.0)
        beacons.append(l)
    # daylight beyond: a bright warm field at the end of the passage + light spilling toward the city
    import os
    still = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "assets", "gen", "green_view.png")
    W.panel("gatelight", GW * 1.6, GH * 1.25, (0, 352, GH * 0.55), W.emis("gatelight", "#fff1d6", 3.2, img=still if os.path.exists(still) else None))
    spill = W.light("AREA", (0, 312, GH / 2), 0.0, (1.0, 0.93, 0.8), GW, target=(0, 200, 0))
    spill.name = "gatespill"
    W.light("AREA", (0, 240, 70), 2.5e5, (0.85, 0.88, 0.95), 120, target=(0, 240, 0))  # soft sky fill on the plaza in the wall's shadow
    return dict(leaves=leaves, beacons=beacons, spill=spill)


def update(g, open_, t):
    for root, sx in zip(g["leaves"], (-1, 1)):
        root.location.x = sx * (GW / 4 + (GW / 2 + 1) * open_)
    moving = 0.0 < open_ < 1.0
    for i, l in enumerate(g["beacons"]):
        l.data.energy = (2e5 * (0.5 + 0.5 * math.sin(t * 9 + i * 3))) if moving or open_ > 0 else 0.0
    g["spill"].data.energy = 1.5e6 * open_
