import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("gate", ROOT/"tools/diagnostics/check_landscape_acceptance.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class GateTests(unittest.TestCase):
    def fixture(self, root):
        # Hypothetical record only, never project acceptance evidence.
        data = json.dumps({"version":"0.9.0", "sourceCommit":"a"*40}).encode()
        (root/"fixture.json").write_bytes(data)
        e = {"evidenceFile":"fixture.json", "evidenceSha256":hashlib.sha256(data).hexdigest()}
        return {"issue":"L-18", "verifiedVersion":"0.9.0", "verifiedSourceCommit":"a"*40,
                "requirements":[dict(e,id=k,status="verified",version="0.9.0",sourceCommit="a"*40) for k in sorted(gate.REQUIRED)],
                "authorVerdict":dict(e,confirmed=True,quote="hypothetical test only",date="2000-01-01"), "installation":dict(e)}

    def test_real_issue_cannot_close(self):
        data = json.loads((ROOT/"docs/engineering/L18_review_gate.json").read_text())
        self.assertTrue(gate.check(data,ROOT))

    def test_structurally_complete_record(self):
        with tempfile.TemporaryDirectory() as f:
            self.assertEqual(gate.check(self.fixture(Path(f)),Path(f)),[])

    def test_tests_cannot_replace_author_acceptance(self):
        with tempfile.TemporaryDirectory() as f:
            data = self.fixture(Path(f));data["authorVerdict"]["confirmed"] = False
            self.assertIn("author's in-game acceptance missing",gate.check(data,Path(f)))

    def test_matrix_cannot_drop_unverified_requirement(self):
        with tempfile.TemporaryDirectory() as f:
            data = self.fixture(Path(f));data["requirements"].pop()
            self.assertIn("required acceptance matrix missing, duplicated or changed",gate.check(data,Path(f)))

    def test_hash_tampering_and_wrong_installed_commit(self):
        with tempfile.TemporaryDirectory() as f:
            data = self.fixture(Path(f));data["verifiedSourceCommit"] = "b"*40
            self.assertIn("installation receipt does not identify verified source/version",gate.check(data,Path(f)))
            (Path(f)/"fixture.json").write_text("tampered")
            self.assertTrue(any("hash mismatch" in p for p in gate.check(data,Path(f))))

    def test_blockers_cannot_be_hidden_by_test_passes(self):
        with tempfile.TemporaryDirectory() as f:
            data = self.fixture(Path(f));data["openReleaseBlockers"] = ["callback cleanup untested"]
            self.assertIn("release blockers remain open",gate.check(data,Path(f)))


if __name__ == "__main__":
    unittest.main()
