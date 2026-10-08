"""Run RED installed-source regression and candidate checks; stop at first unexpected result.

No game process, Unity player, desktop input or installation. Raw stdout is saved once.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="New evidence folder")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    results = []
    native = args.game/"Stronghold Crusader Definitive Edition_Data/Plugins/x86_64/CrusaderDE.dll"
    fixture = args.out/"native-tree-slots.json"
    suites = [
        ("native_tree_slots", [sys.executable, "tools/diagnostics/emulate_tree_slots.py", "--native", str(native), "--out", str(fixture)], 0, "NATIVE_TREE_SLOTS_OK 3"),
        ("tree_source_RED", ["dotnet", "run", "--project", "tests/landscape_failure/TreePlacement.csproj", "-c", "Release", "--", str(fixture)], 1, "TREE_PLACEMENT passed=11 failed=10"),
        ("tree_source_GREEN", ["dotnet", "run", "--project", "tests/landscape_failure/TreePlacement.csproj", "-c", "Release", "-p:TreeSource=../../runtime/releases/tree_identity_r5/src", "--", str(fixture)], 0, "TREE_PLACEMENT passed=21 failed=0"),
        ("tree_SE_identity", ["dotnet", "run", "--project", "tests/landscape_failure/TreeBindings.csproj", "-c", "Release", "-p:GameDir="+str(args.game), "--", str(args.game)], 0, "TREE_BINDINGS_OK 12"),
        ("tree_release_envelope", [sys.executable, "-m", "unittest", "discover", "-s", "tests/landscape_failure", "-p", "test_tree_release.py", "-v"], 0, "Ran 4 tests"),
        ("installed_source_RED", ["dotnet", "run", "--project", "tests/landscape_failure/ArtLifecycle.csproj", "-c", "Release"], 1, "passed=3 failed=7"),
        ("candidate_source_GREEN", ["dotnet", "run", "--project", "tests/landscape_failure/ArtLifecycle.csproj", "-c", "Release", "-p:ArtSource=../../runtime/releases/tree_identity_r5/src"], 0, "passed=10 failed=0"),
        ("diagnostic_counters", ["dotnet", "run", "--project", "tests/landscape_failure/Diagnostics.csproj", "-c", "Release"], 0, "diagnostics passed=7"),
        ("collector_contract", [sys.executable, "-m", "unittest", "discover", "-s", "tests/landscape_failure", "-p", "test_diagnostics.py", "-v"], 0, "Ran 14 tests"),
        ("closure_gate_contract", [sys.executable, "-m", "unittest", "discover", "-s", "tests/landscape_failure", "-p", "test_review_gate.py", "-v"], 0, "Ran 6 tests"),
        ("installer_rollback_contract", [sys.executable, "-m", "unittest", "discover", "-s", "tests/landscape_failure", "-p", "test_installer.py", "-v"], 0, "Ran 8 tests"),
        ("retained_palette_contract", ["dotnet", "run", "--project", "runtime/releases/mixed_palettes_r3/tests/PaletteTests.csproj", "-c", "Release"], 0, "PALETTE_TESTS_OK 28"),
        ("installed_SE_bindings", ["dotnet", "run", "--project", "runtime/releases/mixed_palettes_r3/tests/Bindings.csproj", "-c", "Release", "-p:GameDir="+str(args.game), "--", str(args.game)], 0, "BINDINGS_OK 16"),
        ("candidate_build", ["dotnet", "build", "runtime/releases/tree_identity_r5/LandscapeThemes.csproj", "-c", "Release", "-p:GameDir="+str(args.game)], 0, "0 Warning(s)"),
    ]
    for name, command, expected, marker in suites:
        if command[0] == "dotnet":
            # Frozen projects also shared obj/apphost files. Isolate outputs without
            # modifying their source; a zero exit from the wrong executable is not PASS.
            props = ["-p:UseArtifactsOutput=true", "-p:ArtifactsPath="+str((args.out/"artifacts").resolve())]
            at = command.index("--") if "--" in command else len(command)
            command[at:at] = props
        run = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        output = args.out / (name+".log")
        output.write_text(run.stdout, encoding="utf-8")
        passed = run.returncode==expected and (not marker or marker in run.stdout)
        results.append({"suite": name, "expectedExit": expected, "actualExit":run.returncode,
                        "expectedOutcomeObserved":passed, "output":output.name})
        (args.out / "results.json").write_text(json.dumps({"utc":datetime.now(timezone.utc).isoformat(),
            "results":results,"liveAcceptance":"unverified"},indent=2)+"\n", encoding="utf-8")
        print(("PASS " if passed else "FAIL ")+name+" expected_exit="+str(expected)+" actual_exit="+str(run.returncode),flush=True)
        if not passed:
            print(run.stdout);return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
