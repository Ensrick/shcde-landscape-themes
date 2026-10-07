"""Stage new ground + unchanged existing rocks/cliffs; no installation.

Leaves build/themes/byzantine and every object package untouched. The output is
a ground-only partial theme; existing trees/buildings/olives must be preserved
when it is integrated after review. Locally derived native art remains ignored.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT/'work/ground_tiles_r1/final_candidate'
OUT = ROOT/'work/ground_tiles_r1/theme_candidate'
EXISTING = ROOT/'build/themes/byzantine/terrain'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def copy_checked(source, target, expected, hardlink=False):
    assert sha(source) == expected, f'Source changed: {source.name}'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert sha(target) == expected, f'Destination differs; preserve it and use a new round: {target.name}'
        return
    if hardlink:
        try:
            os.link(source, target)
        except OSError:
            shutil.copy2(source, target)
    else:
        shutil.copy2(source, target)
    assert sha(target) == expected


def main():
    m = json.loads((CANDIDATE/'manifest.json').read_text())
    checks = json.loads((CANDIDATE/'checks.json').read_text())
    assert checks['status'] == 'PASS' and checks['manifest_sha256'] == sha(CANDIDATE/'manifest.json')
    old = json.loads((EXISTING/'manifest.json').read_text())
    hashes = {f['path']: f['sha256'] for f in old['files']}
    rows = [r.split('\t') for r in (EXISTING/'frames.tsv').read_text().splitlines() if r and not r.startswith('#')]
    assert len(rows) == old['entries'] == 2404
    OUT.mkdir(parents=True, exist_ok=True)
    flat = {}
    supplemental = []
    for f in m['frames']:
        if f['group'] == 'tile_land_macros':
            copy_checked(CANDIDATE/f['file'], OUT/f['file'], f['sha256'])
            flat[str(f['id'])] = {'file': f['file'], 'w': f['w'], 'h': f['h'],
                                  'pivotX': f['pivot'][0], 'pivotY': f['pivot'][1]}
        else:
            copy_checked(CANDIDATE/f['file'], OUT/'terrain'/f['file'], f['sha256'])
            supplemental.append([str(v) for v in (f['gm'], f['id'], 0, 0, f['file'], f['w'], f['h'], *f['pivot'], f['ppu'])])
    assert len(flat) == 912 and len(supplemental) == 1037
    unchanged_rows = [r for r in rows if int(r[0]) not in (55, 2, 3)]
    assert len(unchanged_rows) == 772 and {int(r[0]) for r in unchanged_rows} == {56, 9}
    for row in unchanged_rows:
        if row[4] != '-':
            copy_checked(EXISTING/row[4], OUT/'terrain'/row[4], hashes[row[4]])
    supplemental += unchanged_rows
    assert len(supplemental) == 1809 and len({tuple(r[:2]) for r in supplemental}) == 1809
    terrain = OUT/'terrain'
    table = '# ground_tiles_r1: reviewed candidate, NOT installed\n'+'\n'.join('\t'.join(r) for r in supplemental)+'\n'
    (terrain/'frames.tsv').write_text(table, encoding='utf-8')
    # This byte-identical object sidecar is an existing installer dependency,
    # not new olive work. Prefer a hardlink to avoid duplicating its large atlas.
    copy_checked(EXISTING/'olive_atlas.png', terrain/'olive_atlas.png', hashes['olive_atlas.png'], hardlink=True)
    files = [{'path': r[4], 'sha256': sha(terrain/r[4])} for r in supplemental if r[4] != '-']
    files += [{'path': 'frames.tsv', 'sha256': sha(terrain/'frames.tsv')},
              {'path': 'olive_atlas.png', 'sha256': hashes['olive_atlas.png']}]
    manifest = {k: v for k, v in old.items() if k not in ('files', 'provenance', 'entries', 'private_pngs', 'native_references', 'tone_round')}
    manifest.update({'entries': 1809, 'private_pngs': sum(r[4] != '-' for r in supplemental),
                     'native_references': sum(r[4] == '-' for r in supplemental),
                     'tone_round': 'ground_tiles_r1', 'files': files,
                     'state': 'PROPOSED', 'installed': False,
                     'ground_candidate_manifest_sha256': sha(CANDIDATE/'manifest.json'),
                     'preserved_package_manifest_sha256': sha(EXISTING/'manifest.json'),
                     'unchanged_rock_cliff_rows': unchanged_rows,
                     'preserved_object_sidecar': 'olive_atlas.png: byte-identical, no object edit'})
    (terrain/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    (OUT/'manifest.json').write_text(json.dumps({'theme': 'byzantine', 'files': {'tile_land_macros': flat}}, indent=2)+'\n', encoding='utf-8')
    report = {'state': 'PROPOSED', 'installed': False, 'root_flat_frames': 912,
              'supplemental_frames': 1809, 'combined_ground_mappings': 2721,
              'unchanged_rock_cliff_rows': 772, 'unchanged_olive_sidecar': True,
              'existing_build_package_modified': False, 'trees_buildings_copied': False,
              'runtime_changes_still_required': ['Allow GM5 in TerrainArt and TileSwap.',
                                                'Update old 2404-frame installer/audit assumptions.',
                                                'Integrate from scoped commit after author review.'],
              'root_manifest_sha256': sha(OUT/'manifest.json'),
              'terrain_manifest_sha256': sha(terrain/'manifest.json')}
    (OUT/'package_checks.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
