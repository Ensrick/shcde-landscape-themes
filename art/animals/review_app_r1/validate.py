"""Validate a packaged app against its exact-copy receipt, without a browser."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('app', type=Path)
args = parser.parse_args()
root = args.app.resolve(strict=True)
receipt = json.loads((root / 'app_receipt.json').read_text(encoding='utf-8'))
manifest = json.loads((root / 'review_manifest.json').read_text(encoding='utf-8'))
data = (root / 'data.js').read_text(encoding='utf-8')
assert data.startswith('window.ANIMAL_REVIEW_DATA=') and data.endswith(';\n')
payload = json.loads(data[len('window.ANIMAL_REVIEW_DATA='):-2])
assert payload['clips'] == manifest['clips']
assert len(payload['clips']) == receipt['clipCount'] == 74
assert len({c['video'] for c in payload['clips']}) == 74
assert hashlib.sha256((root / 'review_manifest.json').read_bytes()).hexdigest() == receipt['sourceManifestSha256'] == payload['sourceManifestSha256']
for rel, expected in {**receipt['sourceMediaHashes'], **receipt['appHashes']}.items():
    path = (root / rel).resolve(strict=True)
    assert path.is_relative_to(root), rel
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, rel
assert sum(c['bytes'] for c in payload['clips']) == receipt['videoBytes']
print(json.dumps({'clips': 74, 'media_files': len(receipt['sourceMediaHashes']), 'all_package_hashes': 'PASS', 'media_manifest_match': 'PASS'}))
