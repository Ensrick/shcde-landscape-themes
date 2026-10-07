"""Fail closed on unregistered/unverified render inputs. Standard-library only."""
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'docs/assets/landscape_assets.json'


def check(manifest, registry=None):
    registry = registry or json.loads(REGISTRY.read_text(encoding='utf-8'))
    indexed = {}
    for asset in registry['assets']:
        for file in asset['files']:
            path = file['path'].replace('\\', '/')
            if path in indexed:
                raise ValueError(f'Duplicate registered path: {path}')
            indexed[path] = (asset, file)
    inputs = {}
    for raw_path, expected in manifest['input_sha256'].items():
        path = raw_path.replace('\\', '/')
        if path in inputs and inputs[path].lower() != expected.lower():
            raise ValueError(f'Conflicting input hashes: {path}')
        inputs[path] = expected
    checked = []
    for path, expected in inputs.items():
        local = (ROOT / path).resolve()
        if not local.is_relative_to(ROOT):
            raise ValueError(f'Input outside repository: {path}')
        digest = hashlib.sha256(local.read_bytes()).hexdigest()
        if digest != expected.lower():
            raise ValueError(f'Render input changed: {path}')
        # Scripts/recipes are already hashed in the round manifest. All imported
        # assets and the procedural stone authoring source also need an entry.
        if (path not in indexed and not path.startswith('assets_src/')
                and not local.name.startswith(('create_mediterranean_stones','mediterranean_surface_detail'))
                and local.suffix.lower() in ('.py', '.json', '.md')):
            continue
        if path not in indexed:
            raise ValueError(f'Unregistered asset: {path}')
        asset, record = indexed[path]
        if asset['status'] != 'VERIFIED':
            raise ValueError(f'Unverified asset: {asset["id"]}')
        required = ('author', 'source', 'license', 'evidence', 'verified_on')
        if any(not asset.get(key) for key in required):
            raise ValueError(f'Incomplete provenance: {asset["id"]}')
        if digest != record['sha256'].lower():
            raise ValueError(f'Registered asset bytes changed: {path}')
        checked.append(path)
    if not checked:
        raise ValueError('Manifest identifies no checked art assets')
    return {'pass': True, 'checked_art_inputs': checked,
            'registry_sha256': hashlib.sha256(REGISTRY.read_bytes()).hexdigest()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(args.manifest.read_text())), indent=2))
