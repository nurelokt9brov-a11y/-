"""render a looping talking clip of the 3D hologram scientist on black, for the city screens and terminals.
usage: python3 sci_frames.py <outdir> [n=48]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import world as W  # noqa: E402
import scientist  # noqa: E402


def main():
    out = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    os.makedirs(out, exist_ok=True)
    W.setup(1.0, 8)
    sc = bpy.context.scene
    try:
        sc.render.use_freestyle = False
    except Exception:
        pass
    W.world_sky("#000000", "#000000", 0.0)
    s = scientist.Scientist(loc=(0, 0, 0))
    s.show(True)
    cd = bpy.data.cameras.new("c")
    cd.lens = 50
    c = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(c)
    c.location = (0.1, -3.0, 1.55)
    c.rotation_euler = (Vector((0, 0, 1.45)) - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1024, 768, 100
    for i in range(n):
        p = os.path.join(out, "sci_%03d.png" % i)
        if os.path.exists(p):
            continue
        t = i / 12.0
        s.update(t, 1.0)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
