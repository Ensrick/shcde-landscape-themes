"""Read-only incident collection. Nonzero means failure or insufficient evidence, not acceptance.

Does not launch a game, attach a debugger, operate the UI, or modify installation files.
Raw logs remain in the caller's output folder; portable report excerpts redact user paths.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def analyse_log(data: bytes) -> dict:
    lines = data.decode("utf-8-sig", errors="replace").splitlines()
    starts = [i for i, line in enumerate(lines) if re.search(r"Loading \[Landscape themes [^]]+\]", line)]
    start = starts[-1] if starts else 0
    version_match = re.search(r"Loading \[Landscape themes ([^]]+)\]", lines[start]) if starts else None
    scope = lines[start:]
    landscape = [(start+i+1, line) for i, line in enumerate(scope)
                 if "Landscape themes]" in line or "Loading [Landscape themes " in line]
    errors = [(n, line) for n, line in landscape if "[Error" in line or " state=failed" in line]
    art_failed = any("no usable frame" in line or "art could not be loaded" in line or
                     "stage=art state=failed" in line for _, line in landscape)
    startup_failed = any("could not start" in line or "stage=startup state=failed" in line for _, line in landscape)
    art_loaded = any("stage=art state=loaded" in line or "Selected terrain:" in line for _, line in landscape)
    def redact(line: str) -> str:
        return re.sub(r"[A-Za-z]:[\\/]Users[\\/][^\\/\s]+", "<user>", line)
    return {
        "logSha256": sha(data), "sourceLines": len(lines), "sessionStartLine": start+1,
        "sessionBoundaryKnown": bool(starts),
        "pluginVersion": version_match.group(1).strip() if version_match else None,
        "startupFailed": startup_failed, "artFailed": art_failed, "artLoadedEvidence": art_loaded,
        "selectionObserved": any("Next placement landscape:" in line for _, line in landscape),
        "placementObservation": "instrumented" if any("stage=snapshot" in line for _, line in landscape) else "unknown",
        "liveAcceptance": "unverified",
        "errors": [{"line": n, "text": redact(line)} for n, line in errors],
        "events": [{"line": n, "text": redact(line)} for n, line in landscape
                   if "LPD " in line or "ready:" in line or "Next placement" in line or
                   "no usable frame" in line or "art could not" in line or "Selected terrain:" in line],
    }


def classify(report: dict, installed_version: str) -> str:
    # Old-session errors survive installation. Never attribute them to a build
    # which the author has not launched yet.
    if report.get("fileProblems"):
        return "FAIL"
    if report.get("pluginVersion") == installed_version and (report["artFailed"] or report["startupFailed"]):
        return "FAIL"
    return "INCOMPLETE"


def verify_files(plugin: Path, expected: dict) -> list:
    problems = []
    root = plugin.resolve()
    for name, expected_sha in sorted(expected.items()):
        target = (root / name).resolve()
        if not target.is_relative_to(root):
            problems.append({"file": name, "reason": "unsafe receipt path"})
        elif not target.is_file():
            problems.append({"file": name, "reason": "missing"})
        else:
            actual = sha(target.read_bytes())
            if actual != expected_sha:
                problems.append({"file": name, "reason": "hash mismatch", "expected": expected_sha, "actual": actual})
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="New folder; refuses to overwrite evidence")
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error("Evidence output must be outside the game installation")
    receipt_data = args.receipt.read_bytes()
    receipt = json.loads(receipt_data)
    # Installed receipt records new DLL/info separately, with a baseline for untouched leaves.
    expected = dict(receipt["baselineFiles"])
    replacements = receipt.get("installedFiles", {})
    if not replacements:
        replacements = receipt.get("changedFiles", {})
    if not replacements or not all(isinstance(v,str) and len(v)==64 for v in replacements.values()):
        raise ValueError("Unsupported receipt schema: explicit installed replacement SHA-256s required")
    expected.update(replacements)
    log_path = args.game / "BepInEx" / "LogOutput.log"
    before = log_path.stat()
    log = log_path.read_bytes()
    after = log_path.stat()
    report = analyse_log(log)
    report.update({"collectedUtc": datetime.now(timezone.utc).isoformat(),
                   "version": receipt["version"], "sourceCommit": receipt["sourceCommit"],
                   "receiptSha256": sha(receipt_data), "verifiedFiles": len(expected),
                   "fileProblems": verify_files(args.game / "BepInEx/plugins/LandscapeThemes", expected),
                   "logChangedDuringRead": before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns})
    dependencies = {}
    for rel in ("BepInEx/plugins/000shcdese/SHCDESE.dll", "BepInEx/core/MonoMod.RuntimeDetour.dll",
                "Stronghold Crusader Definitive Edition_Data/Managed/Assembly-CSharp.dll"):
        p = args.game / rel
        dependencies[rel] = sha(p.read_bytes()) if p.is_file() else None
    report["dependencies"] = dependencies
    report["logMatchesInstalledVersion"] = report["pluginVersion"] == receipt["version"]
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "LogOutput.snapshot.log").write_bytes(log)
    (args.out / "install-receipt.snapshot.json").write_bytes(receipt_data)
    (args.out / "report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    verdict = classify(report, receipt["version"])
    print(json.dumps({"verdict": verdict, "files":len(expected), "fileProblems":len(report["fileProblems"]),
                      "artFailed":report["artFailed"], "startupFailed":report["startupFailed"],
                      "installedVersion":receipt["version"], "logVersion":report["pluginVersion"],
                      "logMatchesInstalledVersion":report["logMatchesInstalledVersion"],
                      "liveAcceptance":"unverified", "report":str(args.out / "report.json")}))
    return 2 if verdict == "FAIL" else 3


if __name__ == "__main__":
    raise SystemExit(main())
