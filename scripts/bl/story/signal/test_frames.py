"""Character-check test frames for The Signal Beyond the Wall (intro sets).
usage: python3 test_frames.py <out.png> <shot> [scale]     shot: station | close | wall | screens
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import hero3 as H  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

R = math.radians
os.makedirs(W.TMP, exist_ok=True)


# ------------------------------------------------------------------ sets
def station():
    """old communication station at night: concrete room, metal desk, radio receiver, CRT scope, clock 02:17"""
    W.world_sky("#05070c", "#0b1020", 0.3)
    conc = W.pbr("concrete", "#4a4c50", "#34363a", rough=0.85, scale=1.6, bump=0.25)
    floor = W.pbr("floor", "#2a2b2e", "#1c1d20", rough=0.6, scale=2.5, bump=0.1, rough_var=0.3)
    metal = W.pbr("metal", "#5a6068", "#3e434a", rough=0.45, metal=0.8, scale=6, bump=0.05)
    dark = W.pbr("darkmetal", "#1c1f24", "#141619", rough=0.5, metal=0.6, scale=8, bump=0.05)
    wood = W.pbr("woodtop", "#3a2c22", "#2a1f18", rough=0.55, scale=3, bump=0.05)
    W.box("floor", (8, 8, 0.1), (0, 0, -0.05), floor)
    W.box("wallB", (8, 0.2, 3.2), (0, 1.6, 1.6), conc)
    W.box("wallL", (0.2, 8, 3.2), (-2.6, 0, 1.6), conc)
    W.box("ceil", (8, 8, 0.1), (0, 0, 3.2), conc)
    # window in the left wall: the city wall + towers outside
    W.box("winframe", (0.12, 2.0, 1.3), (-2.52, -0.6, 1.9), dark)
    W.panel("window", 1.8, 1.1, (-2.45, -0.6, 1.9), W.emis("night_out", "#ffffff", 1.0,
            img=W.night_city_png(os.path.join(W.TMP, "nightcity.png"))), face="+X")
    for z in (1.9,):
        W.box("mullion", (0.04, 0.05, 1.1), (-2.43, -0.6, z), dark)
    # desk along the back wall
    W.box("desk", (2.6, 0.8, 0.06), (0.2, 1.05, 0.76), wood, bevel=0.01)
    for x in (-1.0, 1.4):
        W.box("leg%d" % x, (0.05, 0.7, 0.74), (x, 1.05, 0.37), metal)
    # rack of old equipment on the desk
    W.box("rack", (1.2, 0.45, 0.62), (0.75, 1.22, 1.1), dark, bevel=0.01)
    for i in range(3):
        W.box("unit%d" % i, (1.12, 0.03, 0.16), (0.75, 0.985, 0.88 + i * 0.2), metal, bevel=0.004)
        for k in range(5):
            W.cyl("knob%d_%d" % (i, k), 0.018, 0.03, (0.35 + k * 0.14, 0.965, 0.88 + i * 0.2), metal, rot=(R(90), 0, 0))
        led = W.box("led%d" % i, (0.03, 0.01, 0.015), (1.2, 0.965, 0.9 + i * 0.2), W.emis("led%d" % i, "#ff4a2a" if i == 1 else "#5cff8a", 8))
    # the radio receiver: wooden-cased with an amber dial
    W.box("radio", (0.62, 0.34, 0.34), (-0.45, 1.12, 0.96), W.pbr("radiocase", "#4b3322", "#33231a", rough=0.5, scale=4), bevel=0.02)
    dial = W.text_png(["88 92 96 100 104 108"], os.path.join(W.TMP, "dial.png"), (1024, 256), fg=(60, 30, 5), bg=(255, 170, 70), font=70, glow=False)
    W.panel("dial", 0.34, 0.09, (-0.52, 0.948, 1.02), W.emis("dial", "#ffaa44", 2.0, img=dial))
    W.box("grille", (0.16, 0.01, 0.16), (-0.27, 0.945, 0.96), W.pbr("grille", "#2a2520", "#151210", rough=0.8, scale=40, bump=0.6))
    # CRT scope with a green waveform
    scope = os.path.join(W.TMP, "scope.png")
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (512, 384), (2, 14, 6))
    d = ImageDraw.Draw(im)
    for x in range(0, 512, 64):
        d.line([(x, 0), (x, 384)], fill=(8, 40, 16))
    for y in range(0, 384, 64):
        d.line([(0, y), (512, y)], fill=(8, 40, 16))
    rnd = random.Random(2)
    pts = [(x, 192 + math.sin(x * 0.09) * 60 * math.exp(-((x - 256) / 120) ** 2) + rnd.uniform(-10, 10)) for x in range(0, 512, 3)]
    d.line(pts, fill=(120, 255, 150), width=4)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(5)), 0.4)
    im.save(scope)
    W.box("crt", (0.42, 0.4, 0.36), (-1.05, 1.15, 0.98), dark, bevel=0.02)
    W.panel("crtglass", 0.32, 0.25, (-1.05, 0.948, 1.0), W.emis("scope", "#66ff99", 2.0, img=scope))
    # wall clock 02:17
    clk = W.text_png(["02:17"], os.path.join(W.TMP, "clock.png"), (512, 200), fg=(255, 60, 40), bg=(10, 4, 4), font=150)
    W.box("clockcase", (0.56, 0.05, 0.24), (0.1, 1.48, 2.25), dark)
    W.panel("clock", 0.5, 0.2, (0.1, 1.45, 2.25), W.emis("clock", "#ff3020", 2.0, img=clk))
    # cables, a chair, a mug: lived-in clutter
    W.cyl("mug", 0.04, 0.1, (0.05, 0.85, 0.84), W.pbr("mug", "#d8d2c4", rough=0.3, scale=2))
    W.box("seat", (0.48, 0.48, 0.07), (1.4, 0.0, 0.48), dark, bevel=0.01)
    W.box("back", (0.46, 0.05, 0.5), (1.4, -0.25, 0.8), dark, bevel=0.01)
    W.cyl("post", 0.03, 0.44, (1.4, 0.0, 0.24), metal)
    # practical lights: warm desk lamp, green scope spill, cool moonlight from the window
    W.light("POINT", (-0.6, 0.6, 1.55), 45, (1.0, 0.7, 0.4), 0.15)
    W.light("POINT", (-1.05, 0.7, 1.0), 12, (0.35, 1.0, 0.5), 0.2)
    W.light("AREA", (-2.3, -0.6, 1.9), 60, (0.45, 0.6, 1.0), 1.2, target=(0.5, 0.2, 1.0))
    W.light("POINT", (0.1, 1.3, 2.2), 6, (1.0, 0.25, 0.15), 0.2)


def city_wall(day=False):
    """the walled city: towers with lit windows, the colossal ring wall with searchlights, haze"""
    if day:
        W.world_sky("#7d93b5", "#d8c7a8", 1.0, haze=0.004)
    else:
        W.world_sky("#060a16", "#1c2642", 0.6, haze=0.006)
    asphalt = W.pbr("asphalt", "#1f2125", "#17181b", rough=0.55, scale=3, bump=0.2, rough_var=0.35)
    walk = W.pbr("walk", "#4a4b4e", "#3a3b3e", rough=0.8, scale=2, bump=0.15)
    W.box("ground", (400, 800, 0.1), (0, 200, -0.05), asphalt)
    W.box("walkL", (4, 200, 0.15), (-6, 60, 0.02), walk)
    W.box("walkR", (4, 200, 0.15), (6, 60, 0.02), walk)
    # towers along the avenue and deeper in the city
    rnd = random.Random(11)
    k = 0
    for side in (-1, 1):
        y = -10
        while y < 180:
            w = rnd.uniform(8, 16)
            h = rnd.uniform(25, 90)
            x = side * (8 + rnd.uniform(0, 3) + w / 2)
            t = W.box("tw%d" % k, (w, w, h), (x, y + w / 2, h / 2), W.windows_mat("fac%d" % k, seed=k, lit=0.2 if not day else 0.05, bay=1.7, floor=3.2))
            y += w + rnd.uniform(1, 4)
            k += 1
    # the wall: colossal concrete barrier across the end of the avenue
    wallm = W.pbr("wall", "#5d5f63", "#45474b", rough=0.9, scale=0.08, bump=0.4)
    W.box("WALL", (900, 40, 260), (0, 330, 130), wallm)
    for i in range(-12, 13):  # buttresses
        W.box("butt%d" % i, (10, 14, 250), (i * 36, 305, 125), wallm)
    # floodlights wash the wall face so it reads as a colossal lit structure at the end of the avenue
    for x in (-60, 0, 60):
        W.light("AREA", (x, 250, 20), 3.5e5, (0.75, 0.82, 1.0), 40, target=(x, 330, 120))
    # warning lights on top + searchlights
    red = W.emis("warn", "#ff2a1a", 40)
    for i in range(-12, 13):
        W.box("wl%d" % i, (1.6, 1.6, 1.6), (i * 36, 300, 252), red)
    if not day:
        for x in (-80, 30, 120):
            W.light("SPOT", (x, 300, 258), 4e6, (0.85, 0.9, 1.0), 2, target=(x * 0.3 + 40, 120, 0)).data.spot_size = R(9)
        W.light("SUN", (0, 0, 50), 0.25, (0.5, 0.6, 1.0), rot=(R(50), 0, R(160)))
        # warm street lamps
        for i, yy in enumerate(range(0, 120, 18)):
            x = -4.3 if i % 2 else 4.3
            W.cyl("pole%d" % i, 0.07, 6, (x, yy, 3), W.pbr("pole", "#202226", rough=0.4, metal=0.7))
            W.box("lamp%d" % i, (0.6, 0.3, 0.12), (x * 0.85, yy, 6), W.emis("lampm", "#ffd08a", 20))
            W.light("POINT", (x * 0.85, yy, 5.8), 2500, (1.0, 0.75, 0.45), 0.3)
    else:
        W.light("SUN", (0, 0, 50), 3.0, (1.0, 0.93, 0.82), rot=(R(40), 0, R(200)))


def screens_tower():
    """giant government screen on a tower above the avenue"""
    p = W.text_png(["THE OUTSIDE WORLD", "IS UNINHABITABLE.", "STAY INSIDE. STAY SAFE."], os.path.join(W.TMP, "gov.png"),
                   (1600, 900), fg=(255, 255, 255), bg=(150, 20, 18), font=84)
    W.box("screenback", (20.6, 1.0, 11.6), (-1, 46.6, 30), W.pbr("scrframe", "#15171b", rough=0.4, metal=0.7))
    W.panel("screen", 20, 11.25, (-1, 46, 30), W.emis("gov", "#ffffff", 1.6, img=p))
    for x in (-12, 10):
        W.box("truss%d" % x, (0.8, 0.8, 30), (x, 46.6, 15), W.pbr("truss", "#2a2d33", rough=0.5, metal=0.8))
    W.light("AREA", (-1, 43, 30), 3e4, (1.0, 0.3, 0.25), 20, target=(0, 0, 0))


# ------------------------------------------------------------------ shots
def main():
    out, shot = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    col = W.setup(scale, taa=int(os.environ.get("TAA", "16")))
    from lib import Cam
    cam = Cam()
    if shot in ("station", "close"):
        station()
    else:
        city_wall(day=False)
        if shot == "screens":
            screens_tower()
    hero = W.make_hero(col)
    pose = H.relaxed(34, -38)
    face = {}
    if shot in ("station", "close"):
        hero.rig.location = (0.1, 0.5, 0)
        hero.rig.rotation_euler = (0, 0, R(22))  # 3/4 to camera, turned toward the radio on his right
        # living pose: weight on the right leg, left knee relaxed, leaning in, right hand on the radio dial
        pose.update({"spine03": (10, 0, 0), "spine01": (4, 0, 0), "neck01": (6, 0, 0), "head": (6, -30, 4),
                     "upperleg01__L": (-8, 0, 4), "lowerleg01__L": (16, 0, 0),
                     "upperarm01__R": (42, 0, -6), "lowerarm01__R": (22, 0, 0), "wrist__R": (-15, 0, 0),
                     "lowerarm01__L": (-18, 0, -12)})
        face = dict(brows="up", look=(-0.3, -0.3))
    elif shot == "wall":
        hero.rig.location = (0.9, 1.4, 0)
        hero.rig.rotation_euler = (0, 0, R(160))  # back 3/4 to camera, looking at the wall
        pose.update({"head": (-14, 0, 0)})
    else:
        hero.rig.location = (0.8, 2.0, 0)
        hero.rig.rotation_euler = (0, 0, R(35))
        pose.update({"head": (-16, 0, -8)})
        face = dict(look=(0.0, 0.5))
    hero.pose(**pose)
    if face:
        hero.face(**face)
    bpy.context.view_layer.update()
    hp = hero.head.matrix_world.translation.copy()
    if shot == "station":
        cam.set((1.5, -2.5, 1.5), (-0.25, 0.75, 1.15), lens=26, fstop=5.6, shake=0)
    elif shot == "close":
        cam.set(hp + Vector((-0.85, 0.45, -0.08)), hp + Vector((0, 0, -0.04)), lens=50, fstop=2.0, shake=0)
    elif shot == "wall":
        cam.set((2.2, -1.6, 1.25), (-1.0, 120, 38), lens=24, fstop=8, shake=0)
    else:
        cam.set((2.6, -1.6, 0.8), (-0.5, 40, 17), lens=22, fstop=8, shake=0)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
