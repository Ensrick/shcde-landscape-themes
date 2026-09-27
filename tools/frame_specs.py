"""Write per-frame size/pivot specs for tile_land_macros from the atlas metadata.

Only measurements are taken from the stock atlas (rect size, pivot); no pixels.
Usage: py -3 tools/frame_specs.py <tile_land_macros.json> [out.json]
"""
import json, os, sys

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "tile_land_macros_specs.json")
specs = {}
for e in json.load(open(src)):
    sid = int(e["name"].split()[-1])
    w, h = int(e["rect"]["w"]), int(e["rect"]["h"])
    specs[str(sid)] = {"w": w, "h": h, "pivotX": e["pivot"]["x"], "pivotY": e["pivot"]["y"],
                       "ppu": e["pixelsPerUnit"]}
json.dump(specs, open(out, "w"), indent=0, sort_keys=True)
print(len(specs), "frames ->", out)
