import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("installer", ROOT/"tools/diagnostics/install_landscape_repair.py")
installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_export_includes_actual_closure_test_fixture(self):
        dependency = "docs/engineering/L18_review_gate.json"
        self.assertIn(dependency,installer.EXPORT_PATHS)
        self.assertTrue((ROOT/dependency).is_file())

    def fixture(self, root):
        live=root/"live";live.mkdir();source=root/"source";source.mkdir()
        for name in ("LandscapeThemes.dll","info.json"):
            (live/name).write_bytes(b"old "+name.encode());(source/name).write_bytes(b"new "+name.encode())
        (live/"art.png").write_bytes(b"protected art")
        return live,{p.name:p for p in source.iterdir()},installer.files(live)

    def test_two_leaves_only_and_protected_art(self):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root);published=[]
            changes=installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,lambda:None,published.append)
            self.assertEqual(installer.files(live),old|changes)
            self.assertEqual(len(published),1)
            self.assertEqual((root/"backup/LandscapeThemes.dll").read_bytes(),b"old LandscapeThemes.dll")

    def test_first_leaf_failure_rolls_back(self):
        self.rollback_at(1)

    def test_second_leaf_failure_rolls_back(self):
        self.rollback_at(2)

    def rollback_at(self, count):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root);published=[]
            with self.assertRaisesRegex(RuntimeError,"Injected"):
                installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,lambda:None,published.append,fail_after=count)
            self.assertEqual(installer.files(live),old);self.assertEqual(published,[])

    def test_publication_failure_rolls_back(self):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root)
            def fail(_):raise RuntimeError("receipt failure")
            with self.assertRaisesRegex(RuntimeError,"receipt failure"):
                installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,lambda:None,fail)
            self.assertEqual(installer.files(live),old)

    def test_changed_baseline_refuses_before_write(self):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root);(live/"art.png").write_bytes(b"new art")
            current=installer.files(live)
            with self.assertRaisesRegex(RuntimeError,"baseline changed"):
                installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,lambda:None,lambda _:None)
            self.assertEqual(installer.files(live),current);self.assertFalse((root/"backup").exists())

    def test_running_game_refuses_before_write(self):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root)
            def closed():raise RuntimeError("running")
            with self.assertRaisesRegex(RuntimeError,"running"):
                installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,closed,lambda _:None)
            self.assertEqual(installer.files(live),old);self.assertFalse((root/"backup").exists())

    def test_extra_owned_file_refused(self):
        with tempfile.TemporaryDirectory() as f:
            root=Path(f);live,patch,old=self.fixture(root);patch["art.png"]=patch["info.json"]
            with self.assertRaisesRegex(ValueError,"Only DLL/info"):
                installer.apply_install_patch(live,patch,root/"backup",root/"failed",old,lambda:None,lambda _:None)
            self.assertEqual(installer.files(live),old)


if __name__=="__main__":unittest.main()
