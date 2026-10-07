"""Install committed 0.4.1 repair/diagnostics; preserve every art leaf and failed receipt.

Runs regressions from a committed export. Never launches the game or controls UI.
"""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
RELEASE = "runtime/releases/diagnostic_palettes_r4"
RECIPE = "tools/diagnostics/install_landscape_repair.py"
EXPORT_PATHS = [RELEASE, "runtime/releases/mixed_palettes_r3", "tests/landscape_failure",
                "tools/diagnostics", "tools/test_native_palette_cells_r3.py", ".gitattributes",
                "docs/engineering/L18_review_gate.json"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in root.rglob("*") if p.is_file()}


def leaf(root, relative):
    p = (root/relative).resolve()
    if not p.is_relative_to(root.resolve()) or p == root.resolve():
        raise ValueError("Unsafe leaf: "+relative)
    return p


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True, encoding="utf-8").strip()


def closed(game):
    executable = str(game/"Stronghold Crusader Definitive Edition.exe").replace("'", "''")
    command = "$ErrorActionPreference='Stop'; $p=Get-Process | Where-Object { $_.Path -eq '"+executable+"' -or $_.ProcessName -eq 'Stronghold Crusader Definitive Edition' }; if($p){exit 23}"
    result = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command], capture_output=True)
    if result.returncode != 0:
        raise RuntimeError("Game is running or process check failed; installation deferred")


def other_stats(plugins, live):
    return {p.relative_to(plugins).as_posix(): [p.stat().st_size, p.stat().st_mtime_ns]
            for p in plugins.rglob("*") if p.is_file() and not p.resolve().is_relative_to(live.resolve())}


def apply_install_patch(live, patch, backup, failed, expected, check_closed, publish, fail_after=None):
    """Exactly two owned leaves; validated rollback includes partial-copy failure.

    fail_after is test-only injection; production caller never supplies it.
    publish runs after complete installed integrity validation; publication failure rolls back.
    """
    if set(patch) != {"LandscapeThemes.dll", "info.json"}:
        raise ValueError("Only DLL/info are owned by this repair")
    changed = {name: sha(p) for name, p in patch.items()}
    if files(live) != expected:
        raise RuntimeError("Installed baseline changed before patch")
    check_closed()
    backup.mkdir(parents=True, exist_ok=False)
    saved = []
    try:
        for name, source in patch.items():
            check_closed()
            destination, prior = leaf(live, name), leaf(backup, name)
            if sha(destination) != expected[name]:
                raise RuntimeError("Concurrent owned-file write: "+name)
            os.replace(destination, prior)
            saved.append(name)
            shutil.copy2(source, destination)
            if sha(destination) != changed[name]:
                raise RuntimeError("Copy integrity failure: "+name)
            if fail_after == len(saved):
                raise RuntimeError("Injected installation failure")
        after = files(live)
        if after != expected | changed:
            raise RuntimeError("Protected installed files changed")
        publish(after)
    except BaseException:
        failed.mkdir(parents=True, exist_ok=True)
        for name in reversed(saved):
            check_closed()
            destination, prior = leaf(live, name), leaf(backup, name)
            if destination.exists():
                os.replace(destination, leaf(failed, name))
            shutil.copy2(prior, destination)
        if files(live) != expected:
            raise RuntimeError("Rollback integrity failure; manual review required")
        raise
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    game = args.game.resolve()
    live = game/"BepInEx/plugins/LandscapeThemes"
    if not (game/"Stronghold Crusader Definitive Edition.exe").is_file():
        raise ValueError("Not the expected game installation")
    if git("status", "--porcelain", "--", *EXPORT_PATHS):
        raise RuntimeError("Repair/export inputs are not committed")
    closed(game)
    baseline = json.loads((ROOT/RELEASE/"baseline_live_files.json").read_text(encoding="utf-8"))
    before = files(live)
    if before != baseline["sha256"]:
        raise RuntimeError("Failed 0.4.0 installation no longer matches frozen baseline")
    if json.loads((live/"info.json").read_text(encoding="utf-8"))["Version"] != "0.4.0":
        raise RuntimeError("Repair requires the failed 0.4.0 baseline")
    receipt = ROOT/"runtime/out/landscape-repair-r4-installed.json"
    if receipt.exists():
        raise RuntimeError("Existing receipt must be preserved; do not reuse this install identity")
    source = git("rev-parse", "HEAD")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    stage = ROOT/"work/landscape_repair_r4"/stamp
    stage.mkdir(parents=True, exist_ok=False)
    archive = stage/"source.zip"
    subprocess.run(["git", "-C", str(ROOT), "archive", "--format=zip", "--output="+str(archive), source, *EXPORT_PATHS], check=True)
    export = stage/"source"
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(export)
    checks = export/"work/committed-export-checks"
    with (stage/"regressions.log").open("w", encoding="utf-8") as log:
        subprocess.run([sys.executable, str(export/"tools/diagnostics/run_landscape_regressions.py"),
                        "--game", str(game), "--out", str(checks)], cwd=export, stdout=log, stderr=subprocess.STDOUT, check=True)
    native = game/"Stronghold Crusader Definitive Edition_Data/Plugins/x86_64/CrusaderDE.dll"
    with (stage/"native-cells.log").open("w", encoding="utf-8") as log:
        subprocess.run([sys.executable, str(export/"tools/test_native_palette_cells_r3.py"), str(native)],
                        cwd=export, stdout=log, stderr=subprocess.STDOUT, check=True)
    if "NATIVE_CELL_TESTS_OK 22" not in (stage/"native-cells.log").read_text(encoding="utf-8"):
        raise RuntimeError("Unexpected native test identity/result")
    results = json.loads((checks/"results.json").read_text(encoding="utf-8"))
    if len(results["results"]) != 9 or not all(r["expectedOutcomeObserved"] for r in results["results"]):
        raise RuntimeError("Unexpected regression coverage/outcome")
    dlls = list((checks/"artifacts/bin/LandscapeThemes").rglob("LandscapeThemes.dll"))
    if len(dlls) != 1:
        raise RuntimeError("Ambiguous committed build output")
    patch = {"LandscapeThemes.dll": dlls[0], "info.json": export/RELEASE/"info.json"}
    if json.loads(patch["info.json"].read_text(encoding="utf-8"))["Version"] != "0.4.1":
        raise RuntimeError("Wrong repair version")
    escaped = str(dlls[0]).replace("'", "''")
    version = subprocess.check_output(["powershell", "-NoProfile", "-Command",
        "[Reflection.AssemblyName]::GetAssemblyName('"+escaped+"').Version.ToString()"], text=True).strip()
    if version != "0.4.1.0":
        raise RuntimeError("Compiled assembly version mismatch")
    closed(game)
    if files(live) != before:
        raise RuntimeError("Concurrent target changes during committed-export checks")
    report = {"state":"PROPOSED staged; author acceptance pending", "version":"0.4.1", "sourceCommit":source,
              "baselineVersion":"0.4.0", "baselineFiles":before, "patchFiles":{n:sha(p) for n,p in patch.items()},
              "artFilesChanged":0, "otherPluginFilesTouched":[], "nativeDllSha256":sha(native),
              "checks":results, "nativeCellCases":22, "archiveSha256":sha(archive),
              "gameTesting":"No game launch or desktop input; corrected-version live QA pending"}
    (stage/"staged.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    if not args.install:
        print(json.dumps({"state":"PROPOSED staged", "stage":stage.relative_to(ROOT).as_posix()}))
        return
    other = other_stats(live.parent, live)
    backup = ROOT/"backups"/("landscape-repair-"+stamp)/"plugins/LandscapeThemes"
    def publish(after):
        outside = other_stats(live.parent, live)
        report.update(state="INSTALLED diagnostic repair; author acceptance pending",
                      installedUtc=datetime.now(timezone.utc).isoformat(),
                      installedFiles={n:after[n] for n in patch}, unchangedTargetFiles=len(before)-2,
                      backup=backup.relative_to(ROOT).as_posix(), otherPluginStatEntries=len(other),
                      concurrentOtherPluginStatChanges=[k for k in set(other)|set(outside) if other.get(k)!=outside.get(k)])
        frozen = stage/"installed.json"
        frozen.write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")
        receipt.parent.mkdir(exist_ok=True)
        # Same-repository NTFS hard link: atomic publication, refuses an existing receipt.
        os.link(frozen, receipt)
    changed = apply_install_patch(live,patch,backup,stage/"failed-install",before,lambda:closed(game),publish)
    print(json.dumps({"state":report["state"], "version":"0.4.1", "sourceCommit":source,
                      "installedFiles":changed, "unchangedArtAndDataFiles":len(before)-2,
                      "backup":report["backup"], "receipt":receipt.relative_to(ROOT).as_posix(),
                      "concurrentOtherPluginStatChanges":report["concurrentOtherPluginStatChanges"]}))


if __name__ == "__main__":
    main()
