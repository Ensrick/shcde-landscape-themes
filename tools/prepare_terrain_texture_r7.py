"""Prepare neutral-centred periodic colour multipliers from AI source maps.

Keeps original files. This is technical texture preparation, not editing any
render or synthesizing geometry. The original PBR grain/normals stay in Blender.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'assets_src/terrain_texture_r7'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def periodic(a):
    # Periodic-plus-smooth decomposition: remove the smooth boundary mismatch
    # rather than crossfading/duplicating motifs across a large edge strip.
    h, w, _ = a.shape
    v = np.zeros_like(a)
    v[0] = a[-1] - a[0]
    v[-1] = -v[0]
    d = a[:, -1] - a[:, 0]
    v[:, 0] += d
    v[:, -1] -= d
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing='ij')
    denominator = 2 * np.cos(2 * np.pi * xx / w) + 2 * np.cos(2 * np.pi * yy / h) - 4
    denominator[0, 0] = 1
    smooth_fft = np.fft.fft2(v, axes=(0, 1)) / denominator[:, :, None]
    smooth_fft[0, 0] = 0
    return a - np.fft.ifft2(smooth_fft, axes=(0, 1)).real


def gaussian_periodic(a, sigma):
    h, w, _ = a.shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    kernel = np.exp(-2 * np.pi ** 2 * sigma ** 2 * (fx ** 2 + fy ** 2))
    return np.fft.ifft2(np.fft.fft2(a, axes=(0, 1)) * kernel[:, :, None], axes=(0, 1)).real


def main():
    report = {'state': 'PROPOSED', 'installed': False,
              'author': 'Astra (ChatGPT Codex); built-in image_gen sources directed by the author',
              'recipe': 'Periodic-plus-smooth FFT boundary preparation; mean-centred colour multipliers; original PBR microdetail retained by the Blender material.',
              'input_sha256': {'tools/prepare_terrain_texture_r7.py': sha(Path(__file__))},
              'maps': {}}
    for key, sigma, limit, amplitude in [('soil', 8., .20, .12), ('limestone', 2., .28, .18)]:
        raw_path = ASSET / f'{key}_ai_raw.png'
        a = np.array(Image.open(raw_path).convert('RGB').resize((1024, 1024), Image.Resampling.LANCZOS), dtype=float) / 255.
        a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
        a = gaussian_periodic(periodic(a), sigma)
        relative = a / a.mean(axis=(0, 1)) - 1
        # A restrained local mineral variation, with no automatic change in
        # the whole material's hue or brightness. Encoded0.5 means neutral1.0.
        q = np.percentile(np.abs(relative), 90)
        relative = np.clip(relative * amplitude / max(q, 1e-6), -limit, limit)
        relative -= relative.mean(axis=(0, 1))
        relative = np.clip(relative, -limit, limit)
        made = np.rint((.5 + .5 * relative) * 255).astype(np.uint8)
        out = ASSET / f'{key}_variation.png'
        Image.fromarray(made).save(out)
        report['input_sha256'][raw_path.relative_to(ROOT).as_posix()] = sha(raw_path)
        report['maps'][key] = {'path': out.relative_to(ROOT).as_posix(), 'sha256': sha(out),
            'colour_space': 'Non-Color; shader doubles encoded RGB to obtain linear multipliers',
            'working_size': [1024, 1024], 'filter_sigma_source_px': sigma,
            'channel_mean_multiplier': (made.mean(axis=(0, 1)) / 255 * 2).tolist(),
            'multiplier_limits': [1 - limit, 1 + limit], 'target_p90_variation': amplitude,
            'mean_wrap_edge_delta_encoded': float((np.abs(made[0].astype(float) - made[-1]).mean() +
                                                  np.abs(made[:, 0].astype(float) - made[:, -1]).mean()) / 2)}
    report['input_sha256']['assets_src/terrain_texture_r7/prompts.json'] = sha(ASSET / 'prompts.json')
    (ASSET / 'preparation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['maps'], indent=2))


if __name__ == '__main__':
    main()
