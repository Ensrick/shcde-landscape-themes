"""Verify exact Sketchfab archive identity, preserve source, record provenance."""
from pathlib import Path
import hashlib, io, json, urllib.request, urllib.parse, zipfile

ROOT = Path(__file__).resolve().parents[1]
ZIP = Path.home() / 'Downloads/wolf-realistic-3d-model-demo-free(1).zip'
UID = '8840b859a566485c874a27b1731e1db8'
URL = f'https://sketchfab.com/3d-models/wolf-realistic-3d-model-demo-free-{UID}'
DEST = ROOT / 'assets_src/wolf_demo_r1'
REVIEW = ROOT / 'art/animals/wolf_demo_fit_r1'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    zone = Path(str(ZIP) + ':Zone.Identifier').read_text()
    host = next(line.split('=', 1)[1] for line in zone.splitlines() if line.startswith('HostUrl='))
    host_path = urllib.parse.urlsplit(host).path
    assert f'/archives/{UID}/source/' in host_path, 'Archive does not match primary asset UID'
    api = json.load(urllib.request.urlopen(f'https://api.sketchfab.com/v3/models/{UID}', timeout=30))
    assert api['uid'] == UID and api['user']['username'] == 'WildMesh_3D'
    assert api['license']['slug'] == 'by-nc'
    assert api['license']['url'].rstrip('/').endswith('/by-nc/4.0')
    raw = ZIP.read_bytes()
    outer = zipfile.ZipFile(io.BytesIO(raw))
    assert outer.testzip() is None
    inner_data = outer.read('source/source.zip')
    inner = zipfile.ZipFile(io.BytesIO(inner_data))
    assert inner.testzip() is None
    selected = {'WOLF_DEMO.fbx': inner.read('source/WOLF_DEMO.fbx'),
                'T_Wolf.png': inner.read('textures/T_Wolf.png')}
    assert selected['T_Wolf.png'] == outer.read('textures/T_Wolf.png')
    DEST.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)
    records = []
    for name, data in selected.items():
        path = DEST / name
        if path.exists():
            assert path.read_bytes() == data, 'Do not overwrite a different source'
        else:
            path.write_bytes(data)
        records.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(data), 'bytes': len(data)})
    receipt = {
        'status': 'VERIFIED', 'verified_on': '2026-10-08', 'author': api['user']['displayName'],
        'source': URL, 'source_uid': UID, 'license': 'CC-BY-NC-4.0',
        'license_evidence': api['license'],
        'archive': {'name': ZIP.name, 'sha256': digest(raw), 'bytes': len(raw),
                    'identity_evidence': 'NTFS HostUrl archive UID matches primary Sketchfab API; query/signature discarded'},
        'inner_archive': {'member': 'source/source.zip', 'sha256': digest(inner_data)},
        'files': records, 'api_animation_count': api['animationCount'],
        'note': 'Demo has two advertised clips. Full-version 100+ claim is not demo coverage. Local noncommercial fitting/motion review; attribution required. No model publication or game install in this round.'}
    (REVIEW / 'source_receipt.json').write_bytes((json.dumps(receipt, indent=2) + '\n').encode())
    registry = ROOT / 'docs/assets/landscape_assets.json'
    r = json.loads(registry.read_text())
    assert not any(a['id'] == 'wolf_demo_wildmesh_r1' for a in r['assets'])
    entry = {'id': 'wolf_demo_wildmesh_r1', 'kind': 'third_party', 'status': 'VERIFIED',
             'author': receipt['author'], 'source': URL, 'license': receipt['license'],
             'evidence': [f'https://api.sketchfab.com/v3/models/{UID}', 'https://creativecommons.org/licenses/by-nc/4.0/',
                          'art/animals/wolf_demo_fit_r1/source_receipt.json'],
             'verified_on': '2026-10-08', 'use': 'Noncommercial realistic wolf rig fit R1; source model/UV/material preserved; credit required',
             'files': records}
    # Add exact own section without regenerating unrelated registry rows.
    text = registry.read_text()
    marker = '  "assets": [\n'
    assert text.count(marker) == 1
    registry.write_bytes(text.replace(marker, marker + json.dumps(entry, indent=2).replace('\n', '\n    ').join(['    ', ',\n']), 1).encode())
    credits = ROOT / 'CREDITS.md'
    section = f'\n## Realistic wolf demo fit R1 (2026-10-08)\n\n"WOLF - Realistic 3D Model (DEMO FREE)" by WildMesh 3D, [original]({URL}),\n[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).\nChanges in this local proposal: fit/adapt Quaternius CC0 wolf motion; original\nmodel, texture and rig preserved. Requires attribution; noncommercial use only.\nExact archive identity/licence/file hashes: art/animals/wolf_demo_fit_r1/source_receipt.json.\nNo public redistribution or installed game changes in this review round.\n'
    assert '## Realistic wolf demo fit R1' not in credits.read_text()
    with credits.open('ab') as f:
        f.write(section.encode())
    print(json.dumps(receipt, indent=2))

if __name__ == '__main__':
    main()
