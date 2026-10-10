"""Copy exact existing review media into a portable, offline review application.

No pixel, video, source scene, approval or game-file modifications.
Usage: python package.py --source <R2 review folder> --output <new app folder>
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

APP_FILES = ('index.html', 'style.css', 'review-core.js', 'app.js', 'README.md', 'serve.py')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    output = args.output.resolve()
    if output.exists():
        raise SystemExit('Output exists; choose a new folder to preserve previous reviews.')
    if output == source or source in output.parents:
        raise SystemExit('Output must be separate from the source review.')
    manifest_path = source / 'review_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    clips = manifest['clips']
    keys = [c['video'] + '#' + c['sha256'] for c in clips]
    if not clips or len(keys) != len(set(keys)):
        raise SystemExit('Missing or duplicate clip identity.')
    inputs = {}
    for clip in clips:
        for field in ('video', 'poster', 'sheet'):
            if field not in clip:
                continue
            rel = clip[field]
            path = (source / rel).resolve(strict=True)
            if not path.is_relative_to(source):
                raise SystemExit('Unsafe media reference: ' + rel)
            digest = sha(path)
            if field == 'video' and (digest != clip['sha256'] or path.stat().st_size != clip['bytes']):
                raise SystemExit('Video differs from frozen manifest: ' + rel)
            inputs[rel] = digest
    app = Path(__file__).resolve().parent
    for file in APP_FILES:
        if not (app / file).is_file():
            raise SystemExit('Missing app source: ' + file)
    output.mkdir(parents=True)
    for file in APP_FILES:
        shutil.copyfile(app / file, output / file)
    for rel in inputs:
        target = output / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / rel, target)
        if sha(target) != inputs[rel]:
            raise SystemExit('Copied media mismatch: ' + rel)
    shutil.copyfile(manifest_path, output / 'review_manifest.json')
    data = {'schema': 'byzantine-animal-review-media/v1', 'mediaRevision': 'Byzantine Animals Complete Review R2', 'sourceManifestSha256': sha(manifest_path), 'clips': clips}
    (output / 'data.js').write_text('window.ANIMAL_REVIEW_DATA=' + json.dumps(data, ensure_ascii=True, separators=(',', ':')) + ';\n', encoding='utf-8', newline='\n')
    receipt = {'schema': 'byzantine-animal-review-package/v1', 'clipCount': len(clips), 'videoBytes': sum(c['bytes'] for c in clips), 'sourceManifestSha256': sha(manifest_path), 'sourceMediaHashes': inputs, 'appHashes': {f: sha(output / f) for f in (*APP_FILES, 'data.js')}, 'packagerSha256': sha(Path(__file__)), 'mediaModified': False, 'networkRequired': False, 'officialApprovalsModified': False, 'distribution': 'Local personal preview only; retain source asset licence restrictions.'}
    (output / 'app_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'clips': len(clips), 'copied_media_files': len(inputs), 'video_bytes': receipt['videoBytes'], 'hashes_verified': True}))


if __name__ == '__main__':
    main()
