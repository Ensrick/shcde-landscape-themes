"""Prepare pronounced periodic Greek-country mineral source textures for R8."""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image
from prepare_terrain_texture_r7 import periodic, gaussian_periodic

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'assets_src/terrain_texture_r8'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    report = dict(state='PROPOSED', installed=False,
                  author='Astra (ChatGPT Codex); author-directed built-in image_gen',
                  recipe='Periodic-plus-smooth boundary preparation, lightly filtered source grain, pronounced mean-centred linear RGB multipliers; original PBR normals retained.',
                  input_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in
                                [Path(__file__), ROOT / 'tools/prepare_terrain_texture_r7.py', ASSET / 'prompts.json']}, maps={})
    for key, sigma, limit, amplitude in [('soil', .7, .56, .36), ('limestone', 1.2, .62, .40)]:
        raw = ASSET / f'{key}_ai_raw.png'
        a = np.array(Image.open(raw).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), dtype=float) / 255.
        a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
        a = gaussian_periodic(periodic(a), sigma)
        relative = a / a.mean(axis=(0, 1)) - 1
        q = np.percentile(np.abs(relative), 90)
        relative = np.clip(relative * amplitude / max(q, 1e-6), -limit, limit)
        relative -= relative.mean(axis=(0, 1))
        relative = np.clip(relative, -limit, limit)
        made = np.rint((.5 + .5 * relative) * 255).astype(np.uint8)
        out = ASSET / f'{key}_variation.png'
        Image.fromarray(made).save(out)
        report['input_sha256'][raw.relative_to(ROOT).as_posix()] = sha(raw)
        report['maps'][key] = dict(path=out.relative_to(ROOT).as_posix(), sha256=sha(out),
            colour_space='Non-Color; multiply encoded RGB by2 for linear multiplier', working_size=[1024, 1024],
            filter_sigma_source_px=sigma, multiplier_limits=[1-limit, 1+limit], target_p90_variation=amplitude,
            channel_mean_multiplier=(made.mean(axis=(0, 1))/255*2).tolist(),
            mean_wrap_edge_delta_encoded=float((np.abs(made[0].astype(float)-made[-1]).mean()+
                                               np.abs(made[:, 0].astype(float)-made[:, -1]).mean())/2))
    (ASSET / 'preparation.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(report['maps'], indent=2))


if __name__ == '__main__':
    main()
