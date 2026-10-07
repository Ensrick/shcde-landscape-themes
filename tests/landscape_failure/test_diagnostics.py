import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("collector", ROOT / "tools/diagnostics/collect_landscape_incident.py")
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class DiagnosticsTests(unittest.TestCase):
    def test_extracts_observed_plugin_version(self):
        r=collector.analyse_log(b"[Info:BepInEx] Loading [Landscape themes 0.4.0]\n")
        self.assertEqual(r["pluginVersion"],"0.4.0")

    def test_stale_failed_log_is_not_new_build_failure(self):
        r=collector.analyse_log(b"Loading [Landscape themes 0.4.0]\n[Error:Landscape themes] art could not be loaded\n")
        self.assertEqual(collector.classify(r,"0.4.1"),"INCOMPLETE")
        self.assertEqual(collector.classify(r,"0.4.0"),"FAIL")

    def test_missing_log_version_cannot_attribute_failure(self):
        r=collector.analyse_log(b"[Error:Landscape themes] art could not be loaded\n")
        self.assertEqual(collector.classify(r,"0.4.1"),"INCOMPLETE")

    def test_installed_hash_failure_is_independent_of_stale_log(self):
        r=collector.analyse_log(b"Loading [Landscape themes 0.4.0]\n")
        r["fileProblems"]=[{"file":"LandscapeThemes.dll","reason":"hash mismatch"}]
        self.assertEqual(collector.classify(r,"0.4.1"),"FAIL")

    def test_ready_is_not_functional_acceptance(self):
        r = collector.analyse_log(b"[Info:Landscape themes] Landscape themes 0.4.0 ready:\n")
        self.assertFalse(r["artLoadedEvidence"])
        self.assertEqual(r["liveAcceptance"], "unverified")
        self.assertEqual(r["placementObservation"], "unknown")

    def test_observed_040_failure(self):
        log = b"[Info:BepInEx] Loading [Landscape themes 0.4.0]\n[Info:Landscape themes] ready:\n[Error:Landscape themes] Theme 'byzantine': no usable frame (no stock 912)\n[Error:Landscape themes] art could not be loaded; Missing native terrain 2/1\n[Info:Landscape themes] Next placement landscape: byzantine; existing map unchanged."
        r = collector.analyse_log(log)
        self.assertTrue(r["artFailed"])
        self.assertTrue(r["selectionObserved"])
        self.assertEqual(len(r["errors"]), 2)

    def test_most_recent_plugin_session(self):
        r = collector.analyse_log(b"Loading [Landscape themes 0.4.0]\n[Error:Landscape themes] art could not be loaded\nLoading [Landscape themes 0.4.1]\n[Info:Landscape themes] LPD stage=art state=loaded\n")
        self.assertFalse(r["artFailed"])
        self.assertTrue(r["artLoadedEvidence"])
        self.assertEqual(r["sessionStartLine"], 3)

    def test_no_session_boundary_is_explicit(self):
        self.assertFalse(collector.analyse_log(b"")["sessionBoundaryKnown"])

    def test_error_after_art_load_still_records_failure(self):
        r = collector.analyse_log(b"[Info:Landscape themes] LPD stage=art state=loaded\n[Info:Landscape themes] LPD stage=art state=failed reason=IOException\n")
        self.assertTrue(r["artFailed"])

    def test_paths_are_redacted(self):
        fake_path = "C:" + chr(92) + "Users" + chr(92) + "testperson" + chr(92) + "game"
        r = collector.analyse_log(("[Error:Landscape themes] art could not be loaded " + fake_path + "\n").encode())
        self.assertNotIn("testperson", r["errors"][0]["text"])

    def test_placement_only_when_instrumented(self):
        r = collector.analyse_log(b"[Info:Landscape themes] LPD stage=snapshot state=observed record_ground=4\n")
        self.assertEqual(r["placementObservation"], "instrumented")
        self.assertEqual(r["liveAcceptance"], "unverified")

    def test_hash_mismatch_and_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "a.dll").write_bytes(b"actual")
            problems = collector.verify_files(p, {"a.dll": "0" * 64, "missing": "0" * 64})
            self.assertEqual([x["reason"] for x in problems], ["hash mismatch", "missing"])

    def test_hash_match(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            (p / "a.dll").write_bytes(b"actual")
            self.assertEqual(collector.verify_files(p, {"a.dll": collector.sha(b"actual")}), [])

    def test_receipt_path_cannot_escape_installation(self):
        with tempfile.TemporaryDirectory() as folder:
            problems = collector.verify_files(Path(folder), {"../elsewhere": "0" * 64})
            self.assertEqual(problems[0]["reason"], "unsafe receipt path")


if __name__ == "__main__":
    unittest.main()
