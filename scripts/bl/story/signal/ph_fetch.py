"""Download CC0 Poly Haven textures (1k/2k jpg maps) and models (gltf) into assets/ph/."""
import json, os, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (asset-fetch)"}


def _open(url, timeout):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "assets", "ph")
ROOT = os.path.abspath(ROOT)


def _get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with _open(url, 120) as r, open(path + ".part", "wb") as f:
        f.write(r.read())
    os.replace(path + ".part", path)
    return path


def files(aid):
    with _open("https://api.polyhaven.com/files/" + aid, 60) as r:
        return json.load(r)


def texture(aid, res="2k"):
    """returns {'diff': path, 'nor_gl': path, 'rough': path, 'disp': path?, 'arm': ...}"""
    d = files(aid)
    out = {}
    for k in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement", "arm"):
        if k in d and res in d[k] and "jpg" in d[k][res]:
            u = d[k][res]["jpg"]["url"]
            out[k] = _get(u, os.path.join(ROOT, "tex", aid, os.path.basename(u)))
    return out


def model(aid, res="1k"):
    d = files(aid)
    g = d["gltf"][res]["gltf"]
    main = _get(g["url"], os.path.join(ROOT, "mdl", aid, os.path.basename(g["url"])))
    for rel, inc in g.get("include", {}).items():
        _get(inc["url"], os.path.join(ROOT, "mdl", aid, rel))
    return main


if __name__ == "__main__":
    kind = sys.argv[1]
    for a in sys.argv[2:]:
        print(a, texture(a) if kind == "tex" else model(a), flush=True)
