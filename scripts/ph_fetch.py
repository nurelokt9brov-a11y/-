"""Download CC0 assets from Poly Haven into public/ph/.

usage: ph_fetch.py hdri:<id>[:res] tex:<id>[:res] model:<id>[:res] ...
HDRIs -> public/ph/hdri/<id>.hdr; textures -> public/ph/tex/<id>/{diff,nor,rough}.jpg;
models -> public/ph/models/<id>/<id>.gltf (+ bin and textures, paths kept as in the gltf).
"""
import json, os, sys, urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "public", "ph")


def get(url, dest=None):
    req = urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
    return data


for arg in sys.argv[1:]:
    kind, aid, *rest = arg.split(":")
    res = rest[0] if rest else ("2k" if kind == "hdri" else "1k")
    files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    if kind == "hdri":
        url = files["hdri"][res]["hdr"]["url"]
        get(url, os.path.join(ROOT, "hdri", f"{aid}.hdr"))
    elif kind == "tex":
        for key, name in [("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")]:
            if key in files:
                get(files[key][res]["jpg"]["url"], os.path.join(ROOT, "tex", aid, f"{name}.jpg"))
    elif kind == "model":
        g = files["gltf"][res]["gltf"]
        base = os.path.join(ROOT, "models", aid)
        get(g["url"], os.path.join(base, f"{aid}.gltf"))
        for rel, info in g.get("include", {}).items():
            get(info["url"], os.path.join(base, rel))
    print("ok", kind, aid, res)
