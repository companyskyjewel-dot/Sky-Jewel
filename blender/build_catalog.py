"""Generate every ring design x shape listed in src/data/designs.json.

blender -b --factory-startup --python blender/build_catalog.py -- [design_id ...]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ring  # noqa: E402

ROOT = os.path.dirname(HERE)
data = json.load(open(os.path.join(ROOT, "src", "data", "designs.json"), encoding="utf-8"))
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

for d in data["designs"]:
    if only and d["id"] not in only:
        continue
    for shape, s in data["shapes"].items():
        p = d["params"]
        a = argparse.Namespace(
            out=os.path.join(ROOT, "public", "models", "rings", f"{d['id']}-{shape}.glb"),
            shape=shape, stone=s["width"], ratio=s["ratio"] if shape != "round" else 0.0,
            band=p.get("band", 2.0), thick=p.get("thick", 1.6), inner=16.5,
            pave=p.get("pave", 0), pave_end=p.get("pave_end", 80.0), halo=p.get("halo", 0),
            prongs=p.get("prongs", 4),
        )
        gen_ring.build(a)
print("CATALOG DONE")
