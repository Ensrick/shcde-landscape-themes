"""Exercise the actual compiled retirement tool; never load the game or create UI."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tool', required=True, type=Path)
    ap.add_argument('--baseline', required=True, type=Path)
    ap.add_argument('--candidate', required=True, type=Path)
    ap.add_argument('--game', required=True, type=Path)
    ap.add_argument('--report', required=True, type=Path)
    a = ap.parse_args()
    results = []
    with tempfile.TemporaryDirectory(prefix='legacy-menu-tests-') as tmp:
        root = Path(tmp)

        def invoke(mode, baseline, candidate, name, expected):
            report = root / (name + '.json')
            r = subprocess.run(['dotnet', str(a.tool.resolve()), mode, str(baseline),
                                str(candidate), str(report), str(a.game)],
                               capture_output=True, text=True, encoding='utf-8')
            assert (r.returncode == 0) == expected, (name, r.stdout, r.stderr)
            results.append({'name': name, 'status': 'PASS', 'observedExit': r.returncode,
                            'output': (r.stdout + r.stderr).strip()})
            return report

        report = invoke('verify', a.baseline, a.candidate, 'corrected-production-assembly', True)
        evidence = json.loads(report.read_text())
        assert evidence['result']['retiredMethods'] == 2
        assert evidence['injectedPreservationDriftRejected']
        invoke('verify', a.baseline, a.baseline, 'unmodified-production-menu-is-red', False)
        wrong = root / 'wrong-input.dll'
        wrong.write_bytes(a.baseline.read_bytes() + b'wrong-baseline')
        output = root / 'forbidden.dll'
        invoke('prepare', wrong, output, 'unrecognized-baseline-refused-before-output', False)
        assert not output.exists()
        fresh = root / 'reproduced.dll'
        invoke('prepare', a.baseline, fresh, 'fresh-build-reproduces-candidate', True)
        assert fresh.read_bytes() == a.candidate.read_bytes(), 'Recipe is not deterministic'
        previous = fresh.read_bytes()
        invoke('prepare', a.baseline, fresh, 'existing-candidate-is-not-overwritten', False)
        assert fresh.read_bytes() == previous
    a.report.write_text(json.dumps({'status': 'PASS', 'tests': results,
                                   'boundary': 'Real IL and metadata; no Unity/Noesis execution or live GUI verdict'},
                                  indent=2) + '\n')
    print(f'PASS: {len(results)} production assembly regressions; deterministic output; no game/UI execution')


if __name__ == '__main__':
    main()
