"""Stage LandscapeAnimals 0.2.3.2 (0.2.3.1 plus the FWP-U-36a multiplayer gate).

    py -3 tools/diagnostics/install_animals_r5_mpgate.py --game <game>

Builds from a `git archive` of the committed release, runs the release's offline gate checks from
that export, and writes an install_abi_migration bundle under
work/animal_install_r5_mpgate/<stamp>/bundle. Nothing is written to the game; the lead installs with
    py -3 ../shcde-byzantine-mod/tools/abi/install_abi_migration.py --game <game> --bundle <bundle>

Refuses unless: the game is closed, no other installer runs, every input below is committed, the
installed DLL is exactly the receipted 0.2.3.1, every installed art file matches 0.2.3, the exported
AnimalArt/AnimalDependencies/AnimalPlugin sources equal animals_r5_se2144 apart from the version
string, the source set is exactly the five expected files, the source gate is RED on
animals_r5_se2144 and GREEN here, and the offline gate checks pass. Art is not replaced. No launch.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'shcde-byzantine-mod'
RELEASE = 'runtime/releases/animals_r5_mpgate'
PREVIOUS = 'runtime/releases/animals_r5_se2144'
ART = 'runtime/releases/animals_r5'
VERSION, PREVIOUS_VERSION = '0.2.3.2', '0.2.3.1'
OWNED = [RELEASE, PREVIOUS, ART, 'runtime/releases/animals_r2', 'tools/diagnostics/install_animals_r5_mpgate.py']
INSTALLED_0231_DLL = '692BB8AAC3D235D69617D523E0B2F72015C5099BAD0212DB86F032C8C09D82CA'
SOURCES = ['AnimalArt.cs', 'AnimalDependencies.cs', 'AnimalPlugin.cs', 'AnimalRuntime.cs', 'AnimalSessionGate.cs']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def child_env():
    env = dict(os.environ)
    env.update({'DOTNET_ADD_GLOBAL_TOOLS_TO_PATH': 'false', 'DOTNET_GENERATE_ASPNET_CERTIFICATE': 'false',
                'DOTNET_CLI_TELEMETRY_OPTOUT': '1'})
    return env


def run(args, cwd, log=None, ok=(0,)):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True,
                            encoding='utf-8', errors='replace', env=child_env())
    if log:
        log.write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode not in ok:
        raise RuntimeError('Command failed: ' + str(args[:4]) + '\n' + (result.stdout + result.stderr)[-2500:])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--game', type=Path, required=True)
    args = parser.parse_args()
    game = args.game.resolve()
    sys.path.insert(0, str(SHARED / 'tools/abi'))
    import install_abi_migration as guarded
    guarded.game_closed()
    guarded.no_other_installer()
    if run(['git', 'status', '--porcelain', '--', *OWNED], ROOT).stdout.strip():
        raise RuntimeError('Release inputs must be committed: ' + ', '.join(OWNED))
    installed = game / 'BepInEx/plugins/LandscapeAnimals'
    if sha(installed / 'LandscapeAnimals.dll') != INSTALLED_0231_DLL:
        raise RuntimeError('Installed LandscapeAnimals.dll is not the receipted 0.2.3.1 build; replan.')

    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage = ROOT / 'work/animal_install_r5_mpgate' / stamp
    stage.mkdir(parents=True, exist_ok=False)
    commit = run(['git', 'rev-parse', 'HEAD'], ROOT).stdout.strip()
    archive = stage / 'source.zip'
    run(['git', 'archive', '--format=zip', f'--output={archive}', commit, *OWNED], ROOT)
    export = stage / 'export'
    with zipfile.ZipFile(archive) as z:
        z.extractall(export)
    old, new, art_root = export / PREVIOUS, export / RELEASE, export / ART

    for name in ['AnimalArt.cs', 'AnimalDependencies.cs', 'AnimalPlugin.cs']:
        expected = (old / 'src' / name).read_bytes().replace(PREVIOUS_VERSION.encode(), VERSION.encode())
        if (new / 'src' / name).read_bytes() != expected:
            raise RuntimeError('Unexpected source change beyond the version string: ' + name)
    found = sorted(p.name for p in (new / 'src').iterdir())
    if found != sorted(SOURCES):
        raise RuntimeError('Unexpected release source set: ' + ', '.join(found))
    art = json.loads((art_root / 'animals/export.json').read_bytes())
    for name, digest in art['files_sha256'].items():
        if sha(installed / 'animals' / name) != digest.upper():
            raise RuntimeError('Installed art differs from 0.2.3: ' + name)
    if sha(installed / 'animals/export.json') != sha(art_root / 'animals/export.json'):
        raise RuntimeError('Installed export.json differs from 0.2.3')

    gate = new / 'tests/check_mp_gate.py'
    red = run([sys.executable, gate, old / 'src'], export, stage / 'gate-red.log', ok=(1,))
    green = run([sys.executable, gate, new / 'src'], export, stage / 'gate-green.log')
    tests = run(['dotnet', 'run', '-c', 'Release', '--project', new / 'tests/GateTests.csproj'], export, stage / 'tests.log')
    run(['dotnet', 'build', new / 'LandscapeAnimals.csproj', '-c', 'Release', '-nologo', '-v', 'q',
         f'-p:GameDir={game}'], export, stage / 'build.log')

    bundle = stage / 'bundle'
    bundle.mkdir()
    sources = {'LandscapeAnimals.dll': new / 'bin/Release/net481/LandscapeAnimals.dll'}
    sources.update({name: new / name for name in ['info.json', 'README.md', 'CHANGELOG.md']})
    rows = []
    for relative, source in sources.items():
        target = bundle / relative
        shutil.copy2(source, target)
        prior = installed / relative
        if not prior.is_file():
            raise RuntimeError('Upgrade target missing ' + relative)
        rows.append({'target': 'BepInEx/plugins/LandscapeAnimals/' + relative, 'source': relative,
                     'sha256': sha(target), 'replaces': sha(prior),
                     'sourceCommit': commit, 'version': VERSION})
    (bundle / 'new-files.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
    receipt = {'state': 'PROPOSED, staged (bundle ready; nothing written to the game)', 'sourceCommit': commit,
               'version': VERSION, 'issue': 'FWP-U-36a', 'files': rows, 'artReplaced': False,
               'reviewedExtenderBuilds': ['2.14.1.0', '2.14.4.0', '2.14.6.0'],
               'sourceGate': {'red': red.stdout.strip().splitlines()[-1], 'green': green.stdout.strip().splitlines()[-1]},
               'offlineTests': tests.stdout.strip().splitlines()[-1], 'gameStarted': False,
               'boar': 'still disabled', 'liveAcceptance': 'pending (two-peer multiplayer not exercised)'}
    (stage / 'staging.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print('ANIMALS_R5_MPGATE staged bundle', bundle, 'receipt', stage / 'staging.json')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
