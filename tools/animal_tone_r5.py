"""Reproducible modest R4 animal color finish; never resize or modify alpha."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
SATURATION = 1.10
CONTRAST = 1.06

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def finish(image):
    source = image.convert('RGBA')
    alpha = source.getchannel('A')
    rgb = ImageEnhance.Color(source.convert('RGB')).enhance(SATURATION)
    # Fixed midtone anchor, not the atlas mean (which includes transparent space).
    lut = [max(0, min(255, round((v - 128) * CONTRAST + 128))) for v in range(256)]
    output = rgb.point(lut * 3).convert('RGBA')
    output.putalpha(alpha)
    # Keep invisible padding bytes too; black projected shadows remain black.
    return Image.composite(source, output, alpha.point(lambda a: 255 if a == 0 else 0))

def run(source, output):
    receipt = json.loads((source / 'export.json').read_bytes())
    for name, digest in receipt['files_sha256'].items():
        if sha(source / name) != digest:
            raise RuntimeError('R4 source changed: ' + name)
    output.mkdir(parents=True, exist_ok=False)
    shutil.copy2(source / 'frames.tsv', output / 'frames.tsv')
    for name in receipt['files_sha256']:
        if not name.endswith('.png'):
            continue
        with Image.open(source / name) as image:
            result = finish(image)
            assert result.size == image.size
            assert result.getchannel('A').tobytes() == image.getchannel('A').tobytes()
            result.save(output / name, compress_level=6)
        print('TONE_OK', name, flush=True)
    receipt.update(state='RENDERED; author size/color correction; live QA pending',
                   native_ppu=80, r4_native_ppu=64, relative_linear_scale=0.8,
                   saturation=SATURATION, contrast=CONTRAST, contrast_pivot=128,
                   tone_source_export_sha256=sha(source / 'export.json'),
                   # Git stores this text recipe with LF; pin committed export bytes.
                   tone_recipe_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                   unchanged='all rectangles, pivots, directions, frames, alpha and black shadows')
    receipt['files_sha256'] = {name: sha(output / name) for name in receipt['files_sha256']}
    (output / 'export.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT/'runtime/releases/animals_r4/animals')
    parser.add_argument('--output', type=Path, default=ROOT/'runtime/releases/animals_r5/animals')
    args = parser.parse_args()
    run(args.source, args.output)
