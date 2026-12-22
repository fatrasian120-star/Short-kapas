"""Download the CC0 Poly Haven assets used by render.py. Any failure stops the job (no silent fallback)."""
import json, os, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
UA = {"User-Agent": "short-kapas/1.0"}
HDRI = "kloofendal_48d_partly_cloudy_puresky"
TEX = ["dry_ground_01", "hessian_230", "weathered_planks"]
MODELS = ["barrel_03", "wooden_crate_01", "grass_medium_01"]

def get(url, path=None):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f: f.write(data)
        print("got", os.path.relpath(path, ROOT))
    return data

def files(aid): return json.loads(get(f"https://api.polyhaven.com/files/{aid}"))

get(files(HDRI)["hdri"]["2k"]["hdr"]["url"], os.path.join(ROOT, "sky.hdr"))
for t in TEX:
    f = files(t)
    for m in ("Diffuse", "nor_gl"):
        get(f[m]["1k"]["jpg"]["url"], os.path.join(ROOT, t, m + ".jpg"))
for a in MODELS:
    g = files(a)["gltf"]["1k"]["gltf"]
    get(g["url"], os.path.join(ROOT, a, a + ".gltf"))
    for rel, inc in g.get("include", {}).items():
        get(inc["url"], os.path.join(ROOT, a, rel))
