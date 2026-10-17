import importlib.util,unittest,tempfile,hashlib
from pathlib import Path
spec=importlib.util.spec_from_file_location('greek',Path(__file__).resolve().parents[2]/'tools/prepare_greek_landscape.py')
greek=importlib.util.module_from_spec(spec);spec.loader.exec_module(greek)
class Catalogue(unittest.TestCase):
    def test_metadata_only_preserves_inputs(self):
        with tempfile.TemporaryDirectory(prefix='greek-catalogue-') as temp:
            root=Path(temp);(root/'frames.tsv').write_text('test frame metadata',encoding='utf-8');(root/'trees').mkdir();(root/'trees/test.bin').write_bytes(b'original-source')
            result=greek.catalogue(root)
            self.assertEqual(result['id'],'ensrick:greek');self.assertEqual(result['label'],'Greek')
            self.assertFalse(result['art_copied']);self.assertFalse(result['source_modified']);self.assertFalse(result['world_provider_ready'])
            self.assertEqual(len(result['files']),2);self.assertEqual((root/'trees/test.bin').read_bytes(),b'original-source')
            row=next(row for row in result['files'] if row['path']=='trees/test.bin')
            self.assertEqual(row['sha256'],hashlib.sha256(b'original-source').hexdigest())
            self.assertEqual(row['family'],'trees');self.assertNotIn(str(root),str(result))
    def test_missing_table(self):
        with tempfile.TemporaryDirectory(prefix='greek-catalogue-') as temp:
            with self.assertRaises(ValueError):greek.catalogue(Path(temp))
    def test_buildings_separate(self):self.assertEqual(greek.family(Path('buildings/frames.tsv')),'building-variants-separate-migration')
    def test_olive_tree(self):self.assertEqual(greek.family(Path('terrain/olive_atlas.png')),'trees')
    def test_macro_ground(self):self.assertEqual(greek.family(Path('tile_land_macros/153.png')),'ground-and-elevation')
if __name__=='__main__':unittest.main()
