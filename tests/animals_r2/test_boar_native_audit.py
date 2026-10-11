"""Offline regression for audit guards; not a fake boar gameplay acceptance."""
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("boar_audit", ROOT / "tools/animal_export_r2_boar_audit.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class HashGuard(unittest.TestCase):
    def test_changed_native_refuses(self):
        with self.assertRaisesRegex(ValueError, "Changed native binary"):
            module.verify_native_hash(b"not the approved native game")

    def test_empty_native_refuses(self):
        with self.assertRaisesRegex(ValueError, "Changed native binary"):
            module.verify_native_hash(b"")


if __name__ == "__main__":
    unittest.main()
