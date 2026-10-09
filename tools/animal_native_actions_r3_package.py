"""Package complete rendered native clips, retaining every sampled source frame."""
from pathlib import Path
import sys, json, hashlib, argparse, html
from PIL import Image, ImageDraw, ImageFont, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_asset_provenance import check

p = argparse.ArgumentParser()
p.add_argument('--bank', type=Path, required=True)
p.add_argument('--prepare',type=Path,required=True)
p.add_argument('--destination', type=Path, required=True)
args = p.parse_args()
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
gate = check({'input_sha256': {Path(__file__).relative_to(ROOT).as_posix(): sha(Path(__file__))}})
bank = args.bank.resolve()
assert bank.is_relative_to(ROOT)
manifest_path = bank / 'manifest.json'
m = json.loads(manifest_path.read_text())
assert not m['pilot'] and sha(ROOT / m['scene']) == m['scene_sha256']
prep=json.loads(args.prepare.read_text());assert prep['scene']==m['scene'] and prep['scene_sha256']==m['scene_sha256']
destination = args.destination.resolve()
assert not destination.exists(), 'Never replace earlier review evidence'
destination.mkdir(parents=True)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 16)
small = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)
background = (92, 99, 77)
clips = list(dict.fromkeys(r['clip'] for r in m['frames']))
outputs = []
inputs = {manifest_path.relative_to(ROOT).as_posix(): sha(manifest_path)}

def paint(row, caption):
    path = ROOT / row['image']
    inputs[row['image']] = sha(path)
    with Image.open(path) as source:
        assert source.mode == 'RGBA' and source.size == (384, 384)
        frame = Image.new('RGBA', source.size, (*background, 255))
        frame.alpha_composite(source)
    image = Image.new('RGB', (384, 414), background)
    image.paste(frame.convert('RGB'), (0, 30))
    ImageDraw.Draw(image).text((8, 7), caption, font=small, fill=(245, 244, 230))
    return image

for clip in clips:
    views = [[r for r in m['frames'] if r['clip'] == clip and r['azimuth'] == az] for az in (45, 225)]
    assert views[0] and len(views[0]) == len(views[1])
    count = len(views[0])
    native=next(r for r in prep['clips'] if r['clip']==clip)
    expected=list(range(native['first'],native['last']+1,m['source_frame_step']))
    if expected[-1]!=native['last']:expected.append(native['last'])
    assert [r['frame'] for r in views[0]]==expected,'Full first-to-last source coverage required'
    assert all([r['phase'] for r in view] == list(range(count)) for view in views)
    assert all(r['count'] == count for view in views for r in view)
    assert [r['frame'] for r in views[0]] == [r['frame'] for r in views[1]]
    frames = []
    repeat = max(1, round(90 / count)) if clip in ('Walk', 'Run') else 1
    for cycle in range(repeat):
        for k, (a, b) in enumerate(zip(*views)):
            label = f'{m["animal"].title()} {clip}: source {a["frame"]:g} | cycle {cycle + 1}, frame {k + 1}/{count}'
            pair = Image.new('RGB', (768, 444), background)
            ImageDraw.Draw(pair).text((8, 6), label, font=font, fill=(255, 253, 239))
            for i, row in enumerate((a, b)):
                pair.paste(paint(row, f'view {row["azimuth"]} degrees; native {m["source_fps"]:g} fps'), (i * 384, 30))
            frames.append(pair)
    if clip == 'DeathSource':
        # Presentation-only final hold; no disappearing corpse or invented source keys.
        for j in range(30):
            hold = frames[count - 1].copy()
            ImageDraw.Draw(hold).rectangle((0, 0, 768, 30), fill=background)
            ImageDraw.Draw(hold).text((8, 6), f'Final corpse hold (review only) {j + 1}/30', font=font, fill=(255, 253, 239))
            frames.append(hold)
    durations = [round((i + 1) * 100 / 30) * 10 - round(i * 100 / 30) * 10 for i in range(len(frames))]
    gif = destination / (clip.lower() + '_two_views.gif')
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=2, optimize=False)
    with Image.open(gif) as decoded:
        decoded_count = decoded.n_frames
        decoded_ms = sum(f.info.get('duration', 0) for f in ImageSequence.Iterator(decoded))
    assert decoded_count == len(frames) and decoded_ms == sum(durations)
    board = Image.new('RGB', (1920, 888), background)
    for column, u in enumerate((0, .25, .5, .75, 1)):
        k = round((count - 1) * u)
        for v in range(2):
            board.paste(paint(views[v][k], f'{clip} source {views[v][k]["frame"]:g}, view {views[v][k]["azimuth"]}'), (column * 384, v * 444))
    board_path = destination / (clip.lower() + '_phases.jpg')
    board.save(board_path, quality=95, subsampling=0)
    outputs.append({'clip': clip, 'source_action': views[0][0]['source_action'], 'source_frames_per_view': count,
                    'gif': gif.name, 'gif_sha256': sha(gif), 'decoded_frames': decoded_count,
                    'decoded_ms': decoded_ms, 'review_repeat_cycles': repeat,
                    'board': board_path.name, 'board_sha256': sha(board_path),
                    'classification': 'standing hit reaction, NOT death or attack' if clip == 'WoundInspect' else 'PROPOSED native action'})
    print('PACKAGED', m['animal'], clip, decoded_count, decoded_ms, flush=True)

page = '<!doctype html><meta charset="utf-8"><title>Native animal action review</title><style>body{background:#5c634d;color:#fff;font:18px Arial}img{max-width:100%}section{margin:3em 0}</style>'
page += '<h1>' + html.escape(m['animal'].title()) + ' native actions â€” proposed</h1><p>Complete supplied clips. No game installation or export. Two viewing angles; original action timing. Boar previews are personal-use only.</p>'
for r in outputs:
    page += f'<section><h2>{html.escape(r["clip"])}</h2><p>{html.escape(r["source_action"])} â€” {html.escape(r["classification"])}</p><img src="{r["gif"]}"><p><a href="{r["board"]}">Five-phase sheet</a></p></section>'
(destination / 'index.html').write_bytes(page.encode('utf-8'))
receipt = {'status': 'PROPOSED offline complete native clips; author review and native mapping pending',
           'provenance': gate, 'source_manifest': manifest_path.relative_to(ROOT).as_posix(),
           'scene': m['scene'], 'scene_sha256': m['scene_sha256'], 'inputs_sha256': inputs,
           'native_coverage':'Exact sampled source range including terminal pose; review30fps duration quantization, half-step terminal source frame held one full review frame if present','recipe_sha256': sha(Path(__file__)), 'outputs': outputs, 'review_page_sha256': sha(destination / 'index.html')}
(destination / 'review_manifest.json').write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
