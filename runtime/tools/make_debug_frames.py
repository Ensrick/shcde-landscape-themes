"""Debug frames for the landscape theme switch: flat coloured diamonds with the frame id.

Writes runtime/out/debug-themes/byzantine/ in the theme input contract:
  manifest.json {"theme","files":{"tile_land_macros":{"<id>":{"file","w","h","pivotX","pivotY"}}}}
  tile_land_macros/<id>.png
Each frame has the stock frame's size and pivot (read from the stock sprite METADATA only; no
stock pixels are read). pivotX/pivotY are normalised (0-1, Unity's convention).

  py -3 runtime/tools/make_debug_frames.py [--sprites <tile_land_macros.json>]
"""
import argparse
import json
import pathlib

from PIL import Image, ImageDraw, ImageFont

RUNTIME = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_SPRITES = pathlib.Path(r"C:\Users\danjo\source\repos\crusader-de-moats\_extracted\sprites\tile_land_macros.json")

# The ground types DESIGN.md gives a Byzantine counterpart (tile_inventory.md block map,
# sprite ids base+1 .. base+152). Colours only tell the blocks apart.
BLOCKS = {
    "earth_and_stones": (153, (150, 128, 96)),
    "earth": (305, (176, 160, 84)),
    "oasis_grass": (457, (46, 120, 52)),
    "scrub": (761, (150, 172, 88)),
    "thick_scrub": (1193, (88, 142, 60)),
}
PIVOT_FROM_BOTTOM = 16.5  # every stock tile_land_macros frame, in pixels


def frame(w, h, colour, label):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = h - PIVOT_FROM_BOTTOM  # diamond centre sits on the pivot
    top, bottom = cy - 16.5, cy + 16.5
    d.polygon([(0, cy), (w / 2, top), (w, cy), (w / 2, bottom)], fill=colour + (255,),
              outline=tuple(max(0, c - 60) for c in colour) + (255,))
    font = ImageFont.load_default()
    box = d.textbbox((0, 0), label, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((w - tw) / 2 - box[0], cy - th / 2 - box[1]), label, fill=(255, 255, 255, 255), font=font)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprites", type=pathlib.Path, default=DEFAULT_SPRITES)
    ap.add_argument("--out", type=pathlib.Path, default=RUNTIME / "out" / "debug-themes" / "byzantine")
    args = ap.parse_args()
    meta = {int(e["name"].rsplit(" ", 1)[1]): e for e in json.loads(args.sprites.read_text())}
    folder = args.out / "tile_land_macros"
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for base, colour in BLOCKS.values():
        for sid in range(base, base + 152):
            e = meta[sid]
            w, h = int(e["rect"]["w"]), int(e["rect"]["h"])
            frame(w, h, colour, str(sid)).save(folder / f"{sid}.png")
            files[str(sid)] = {"file": f"tile_land_macros/{sid}.png", "w": w, "h": h,
                               "pivotX": e["pivot"]["x"], "pivotY": e["pivot"]["y"]}
    manifest = {"theme": "byzantine", "debug": True, "files": {"tile_land_macros": files}}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"{len(files)} debug frames -> {args.out}")


if __name__ == "__main__":
    main()
