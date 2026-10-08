import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'runtime/releases/diagnostic_palettes_r4'
NEW=ROOT/'runtime/releases/tree_identity_r5'

class TreeReleaseTests(unittest.TestCase):
    def test_preserve_working_ground_and_other_sources(self):
        old={p.name:p.read_bytes().replace(b'\r\n',b'\n') for p in (OLD/'src').glob('*.cs')}
        new={p.name:p.read_bytes().replace(b'\r\n',b'\n') for p in (NEW/'src').glob('*.cs')}
        self.assertEqual(set(new)-set(old),{'VegetationIdentity.cs'})
        self.assertFalse(set(old)-set(new))
        for name in set(old)-{'PlacementPalettes.cs','TreeSwap.cs','ThemePlugin.cs'}:
            self.assertEqual(old[name],new[name],name)
        self.assertEqual(old['ThemePlugin.cs'].replace(b'0.4.1',b'0.4.2'),new['ThemePlugin.cs'])

    def test_frozen_baseline_matches_r4_install_receipt(self):
        receipt=json.loads((ROOT/'runtime/out/landscape-repair-r4-installed.json').read_text(encoding='utf-8'))
        baseline=json.loads((NEW/'baseline_live_files.json').read_text(encoding='utf-8'))
        self.assertEqual(baseline['version'],'0.4.1')
        self.assertEqual(baseline['sha256'],receipt['baselineFiles']|receipt['installedFiles'])

    def test_candidate_version_and_fixture_export(self):
        self.assertEqual(json.loads((NEW/'info.json').read_text(encoding='utf-8'))['Version'],'0.4.2')
        spec=importlib.util.spec_from_file_location('r5installer',ROOT/'tools/diagnostics/install_tree_repair_r5.py')
        import sys
        sys.path.insert(0,str(ROOT/'tools/diagnostics'))
        try:
            m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        finally:sys.path.pop(0)
        for name in ('runtime/releases/diagnostic_palettes_r4','docs/engineering/L18_review_gate.json','tests/landscape_failure','tools/diagnostics','runtime/out/landscape-repair-r4-installed.json'):
            self.assertIn(name,m.EXPORT_PATHS)

    def test_protected_candidate_metadata(self):
        old=json.loads((OLD/'info.json').read_text(encoding='utf-8'))
        new=json.loads((NEW/'info.json').read_text(encoding='utf-8'))
        old.pop('Version');new.pop('Version');self.assertEqual(old,new)

if __name__=='__main__':unittest.main()
