"""Fail-closed L-18 closure gate. Never changes issue state or certifies gameplay itself."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = {"R%02d" % n for n in range(1, 11)}


def check(review: dict, root: Path) -> list[str]:
    problems = []
    if review.get("issue") != "L-18":
        problems.append("wrong issue")
    requirements = review.get("requirements", [])
    if {r.get("id") for r in requirements} != REQUIRED or len(requirements) != len(REQUIRED):
        problems.append("required acceptance matrix missing, duplicated or changed")
    source = review.get("verifiedSourceCommit") or ""
    version = review.get("verifiedVersion") or ""
    if not re.fullmatch(r"[0-9a-f]{40}", source):
        problems.append("verified corrected source commit missing")
    if not version or version == "0.4.0":
        problems.append("corrected installed version not verified")
    if review.get("openReleaseBlockers"):
        problems.append("release blockers remain open")

    def evidence(entry, label):
        path, digest = entry.get("evidenceFile"), entry.get("evidenceSha256")
        if not path or not digest:
            problems.append(label+": evidence/hash missing")
            return None
        target = (root/path).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            problems.append(label+": evidence missing or outside repo")
            return None
        data = target.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            problems.append(label+": evidence hash mismatch")
            return None
        return data

    for r in requirements:
        label = str(r.get("id"))
        if r.get("status") != "verified" or r.get("version") != version or r.get("sourceCommit") != source:
            problems.append(label+": no verification on corrected installation")
        evidence(r, label)
    verdict = review.get("authorVerdict", {})
    if not verdict.get("confirmed") or not verdict.get("quote") or not verdict.get("date"):
        problems.append("author's in-game acceptance missing")
    evidence(verdict, "author verdict")
    install = evidence(review.get("installation", {}), "installation receipt")
    if install is not None:
        try:
            receipt = json.loads(install)
            if receipt.get("sourceCommit") != source or receipt.get("version") != version:
                problems.append("installation receipt does not identify verified source/version")
        except (ValueError, TypeError):
            problems.append("invalid installation receipt")
    return problems


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, default=ROOT/"docs/engineering/L18_review_gate.json")
    args = p.parse_args()
    problems = check(json.loads(args.review.read_text(encoding="utf-8")), ROOT)
    print(json.dumps({"issue":"L-18", "closureAllowed":not problems, "problems":problems},indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
