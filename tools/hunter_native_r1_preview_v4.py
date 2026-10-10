"""Private, read-only hunter carry evidence; no generated or modified game art."""
from pathlib import Path
import argparse, hashlib, json, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'ranger-sprite-prototype/.deps'))
sys.path.insert(0, str(ROOT / 'tools'))
import UnityPy
from PIL import Image, ImageDraw, ImageFont
from check_asset_provenance import check

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(8*1024*1024), b''): h.update(b)
    return h.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--sh1', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    own = Path(__file__).resolve()
    gate = check({'input_sha256': {own.relative_to(ROOT).as_posix(): sha(own)}})
    out = args.output
    assert not out.exists(), 'Preserve previous packages; choose a new output directory'
    out.mkdir(parents=True)
    source = args.game / 'Stronghold Crusader Definitive Edition_Data/resources.assets'
    env = UnityPy.load(str(source))
    sprites = {}
    for obj in env.objects:
        if obj.type.name == 'Sprite':
            name = obj.peek_name() or ''
            if name.startswith('body_hunter-'): sprites[name] = obj
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
    receipt = {'status': 'OBSERVED native artwork; no installation',
        'source_file': 'SHCDE/resources.assets', 'source_sha256': sha(source),
        'source_bytes': source.stat().st_size, 'recipe_sha256': sha(own),
        'provenance_gate': gate, 'cadence': 'Illustrative 100 ms/frame; native simulation cadence not measured',
        'routing': 'Eight interleaved facings observed; compass names not inferred',
        'rights': 'Firefly Studios proprietary pixels, local private inspection only',
        'frames': [], 'output_hashes': {}}
    pairs = []
    board = Image.new('RGB', (4*260, 2*700), (36, 40, 34))
    bd = ImageDraw.Draw(board)
    native_deer = {}
    for direction in range(8):
        animation = []
        first = None
        for frame in range(16):
            panel = Image.new('RGB', (260, 700), (89, 100, 76))
            d = ImageDraw.Draw(panel)
            for row, (kind, start) in enumerate((('DEER — retained original', 256), ('GAZELLE — Crusader addition', 1672))):
                index = start + frame*8 + direction
                obj = sprites[f'body_hunter-{index}']
                sp = obj.read()
                pixels = sp.image.convert('RGBA')
                pivot = [float(sp.m_Pivot.x), float(sp.m_Pivot.y)]
                assert 0 <= pivot[0] <= 1 and 0 <= pivot[1] <= 1
                assert pixels.size == (round(sp.m_Rect.width), round(sp.m_Rect.height))
                # Preserve the stored sprite pivot; nearest-neighbour zoom only.
                x = round(130 - 2*pivot[0]*pixels.width)
                y = round(row*340 + 265 - 2*(1-pivot[1])*pixels.height)
                zoom = pixels.resize((pixels.width*2, pixels.height*2), Image.Resampling.NEAREST)
                assert x >= 0 and y >= row*340 and x+zoom.width <= panel.width and y+zoom.height <= (row+1)*340
                panel.paste(zoom, (x,y), zoom)
                d.text((8,row*340+8), kind, font=font, fill='white')
                if kind.startswith('DEER'): native_deer[index] = hashlib.sha256(pixels.tobytes()).hexdigest()
                receipt['frames'].append({'kind': kind.split(' ')[0], 'facing_index': direction,
                    'frame': frame, 'native_index_zero_based': index, 'renderer_image_one_based': index+1,
                    'path_id': obj.path_id, 'pixel_sha256': hashlib.sha256(pixels.tobytes()).hexdigest(),
                    'dimensions': list(pixels.size), 'pivot': pivot})
            d.text((8,681), f'Facing {direction+1} · frame {frame+1}/16', font=font, fill='white')
            animation.append(panel)
            if first is None: first = panel.copy()
        gif = f'carry_facing_{direction+1}.gif'
        animation[0].save(out/gif, save_all=True, append_images=animation[1:], duration=100, loop=0, disposal=2)
        with Image.open(out/gif) as decoded: assert decoded.n_frames == 16
        pairs.append(gif)
        board.paste(first, ((direction%4)*260, (direction//4)*700))
        first.save(out/f'carry_facing_{direction+1}.png')
    board.save(out/'all_facings.png')
    # Cross-check retained deer pixels against SH1DE without publishing extra copies.
    original = args.sh1 / 'Stronghold 1 Definitive Edition_Data/resources.assets'
    original_env = UnityPy.load(str(original))
    matches = {}
    for obj in original_env.objects:
        if obj.type.name != 'Sprite': continue
        name = obj.peek_name() or ''
        if name.startswith('body_hunter-') and name[12:].isdigit():
            index = int(name[12:])
            if index in native_deer:
                pixels = obj.read().image.convert('RGBA')
                matches[index] = hashlib.sha256(pixels.tobytes()).hexdigest() == native_deer[index]
    assert len(matches) == 128
    receipt['sh1_deer_carry_comparison'] = {'file': 'SH1DE/resources.assets', 'sha256': sha(original),
        'compared_frames': len(matches), 'identical_pixel_frames': sum(matches.values()), 'all_128_deer_frames_pixel_identical': all(matches.values())}
    cards = ''.join(f'<article><h2>Facing {n+1}</h2><img src="{name}" alt="Native deer and gazelle carry facing {n+1}"></article>' for n,name in enumerate(pairs))
    html = '''<!doctype html><meta charset="utf-8"><title>Native hunter carry comparison</title>
<style>body{background:#20251f;color:#eee;font:16px system-ui;margin:24px}h1{font-size:24px}main{display:grid;grid-template-columns:repeat(auto-fit,260px);gap:18px}article{background:#363e32;padding:10px}h2{font-size:16px}img{width:260px;image-rendering:pixelated}</style>
<h1>Hunter returning: deer and gazelle</h1><p>Both sequences extracted unchanged from your installed Crusader DE. Top: original deer. Bottom: Crusader gazelle.</p>
<p>All 8 facings, all 16 frames each. Shown at 2× nearest-neighbour zoom. Preview timing is illustrative; not an in-game test.</p><main>''' + cards + '</main><p>Private native-game artwork inspection. No game files changed.</p>'
    (out/'index.html').write_text(html, encoding='utf-8')
    for path in sorted(out.iterdir()): receipt['output_hashes'][path.name] = sha(path)
    (out/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'facings':8,'frames_per_cycle':16,'native_frames':len(receipt['frames']),
        'retained_deer_frames_compared': len(matches), 'pixel_identical_to_sh1': sum(matches.values()), 'output': str(out)}))

if __name__ == '__main__': main()
