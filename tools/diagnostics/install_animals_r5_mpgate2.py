"""Stage LandscapeAnimals 0.2.3.3 (0.2.3.2 with the single-player skirmish lobby fix).

    py -3 tools/diagnostics/install_animals_r5_mpgate2.py --game <game>

Builds from a `git archive` of the committed release, runs the release's offline gate checks from
that export (and the same checks on a mutant with the 0.2.3.2 lobby rule, which must fail), and
writes an install_abi_migration bundle under work/animal_install_r5_mpgate2/<stamp>/bundle. Nothing
is written to the game; the lead installs with
    py -3 ../shcde-byzantine-mod/tools/abi/install_abi_migration.py --game <game> --bundle <bundle>

Refuses unless: the game is closed, no other installer runs, every input below is committed, the
installed DLL is exactly the receipted 0.2.3.2 (receipt
../shcde-byzantine-mod/runtime/abi/receipts/20261127-125944.json), the installed info.json,
README.md and CHANGELOG.md equal the committed 0.2.3.2 release files, every installed art file
matches 0.2.3, the exported AnimalArt/AnimalDependencies/AnimalPlugin sources equal
animals_r5_mpgate apart from the version string, the source set is exactly the five expected files,
the source gate is RED on animals_r5_se2144 and animals_r5_mpgate and GREEN here, and the offline
gate checks pass (and fail on the lobby-rule mutant). Art is not replaced. No launch.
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
RELEASE = 'runtime/releases/animals_r5_mpgate2'
PREVIOUS = 'runtime/releases/animals_r5_mpgate'
OLDER = 'runtime/releases/animals_r5_se2144'
ART = 'runtime/releases/animals_r5'
VERSION, PREVIOUS_VERSION = '0.2.3.3', '0.2.3.2'
OWNED = [RELEASE, PREVIOUS, OLDER, ART, 'runtime/releases/animals_r2', 'tools/diagnostics/install_animals_r5_mpgate2.py']
INSTALLED_0232_DLL = '21CD8DC5039619061DA8775C84229044EA73215C34092A79E74E584C82F04B89'
INSTALLED_0232_RECEIPT = '../shcde-byzantine-mod/runtime/abi/receipts/20261127-125944.json'
SOURCES = ['AnimalArt.cs', 'AnimalDependencies.cs', 'AnimalPlugin.cs', 'AnimalRuntime.cs', 'AnimalSessionGate.cs']
META = ['info.json', 'README.md', 'CHANGELOG.md']
LOBBY_RULE = 'internal static bool LobbyCounts(AnimalNetworkReading reading) => reading.LobbyPresent && !reading.MatchRunning;'
LOBBY_RULE_0232 = 'internal static bool LobbyCounts(AnimalNetworkReading reading) => reading.LobbyPresent;'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def child_env():
    # Build settings live only in the child process (global build-hygiene rule).
    env = dict(os.environ)
    env.update({'DOTNET_ADD_GLOBAL_TOOLS_TO_PATH': 'false', 'DOTNET_GENERATE_ASPNET_CERTIFICATE': 'false',
                'DOTNET_CLI_TELEMETRY_OPTOUT': '1'})
    return env


def run(args, cwd, log=None, ok=(0,)):
    # One build at a time, below-normal priority so the author's desktop stays responsive.
    flags = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True,
                            encoding='utf-8', errors='replace', env=child_env(), creationflags=flags)
    if log:
        log.write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode not in ok:
        raise RuntimeError('Command failed: ' + str(args[:4]) + '\n' + (result.stdout + result.stderr)[-2500:])
    return result


def last_line(result):
    lines = result.stdout.strip().splitlines()
    return lines[-1] if lines else ''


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
    if sha(installed / 'LandscapeAnimals.dll') != INSTALLED_0232_DLL:
        raise RuntimeError('Installed LandscapeAnimals.dll is not the receipted 0.2.3.2 build; replan.')

    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage = ROOT / 'work/animal_install_r5_mpgate2' / stamp
    stage.mkdir(parents=True, exist_ok=False)
    commit = run(['git', 'rev-parse', 'HEAD'], ROOT).stdout.strip()
    archive = stage / 'source.zip'
    run(['git', 'archive', '--format=zip', f'--output={archive}', commit, *OWNED], ROOT)
    export = stage / 'export'
    with zipfile.ZipFile(archive) as z:
        z.extractall(export)
    older, old, new, art_root = export / OLDER, export / PREVIOUS, export / RELEASE, export / ART

    for name in META:
        if sha(installed / name) != sha(old / name):
            raise RuntimeError('Installed ' + name + ' differs from the committed 0.2.3.2 release; replan.')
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
    red_0231 = run([sys.executable, gate, older / 'src'], export, stage / 'gate-red-0231.log', ok=(1,))
    red_0232 = run([sys.executable, gate, old / 'src'], export, stage / 'gate-red-0232.log', ok=(1,))
    green = run([sys.executable, gate, new / 'src'], export, stage / 'gate-green.log')
    tests = run(['dotnet', 'run', '-c', 'Release', '--project', new / 'tests/GateTests.csproj'], export, stage / 'tests.log')

    # Mutant with the 0.2.3.2 lobby rule: the skirmish cases must fail.
    mutant = stage / 'mutant-0232-lobby-rule'
    shutil.copytree(new / 'src', mutant / 'src')
    shutil.copytree(new / 'tests', mutant / 'tests')
    gate_src = mutant / 'src/AnimalSessionGate.cs'
    text = gate_src.read_bytes()
    if text.count(LOBBY_RULE.encode()) != 1:
        raise RuntimeError('Lobby rule line not found exactly once; mutant not built')
    gate_src.write_bytes(text.replace(LOBBY_RULE.encode(), LOBBY_RULE_0232.encode()))
    mutant_run = run(['dotnet', 'run', '-c', 'Release', '--project', mutant / 'tests/GateTests.csproj'], mutant,
                     stage / 'tests-mutant.log', ok=(1,))

    run(['dotnet', 'build', new / 'LandscapeAnimals.csproj', '-c', 'Release', '-nologo', '-v', 'q',
         f'-p:GameDir={game}'], export, stage / 'build.log')

    bundle = stage / 'bundle'
    bundle.mkdir()
    sources = {'LandscapeAnimals.dll': new / 'bin/Release/net481/LandscapeAnimals.dll'}
    sources.update({name: new / name for name in META})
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
               'version': VERSION, 'replacesVersion': PREVIOUS_VERSION, 'replacesReceipt': INSTALLED_0232_RECEIPT,
               'issue': 'FWP-U-36a (0.2.3.2 skirmish regression)', 'files': rows, 'artReplaced': False,
               'reviewedExtenderBuilds': ['2.14.1.0', '2.14.4.0', '2.14.6.0'],
               'gameAssemblyCSharp': sha(game / 'Stronghold Crusader Definitive Edition_Data/Managed/Assembly-CSharp.dll'),
               'sourceGate': {'red0231': last_line(red_0231), 'red0232': last_line(red_0232), 'green': last_line(green)},
               'offlineTests': last_line(tests), 'mutant0232LobbyRule': last_line(mutant_run), 'gameStarted': False,
               'boar': 'still disabled', 'liveAcceptance': 'pending (G0/S5 silent runs by the lead; two-peer multiplayer not exercised)'}
    (stage / 'staging.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print('ANIMALS_R5_MPGATE2 staged bundle', bundle, 'receipt', stage / 'staging.json')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
