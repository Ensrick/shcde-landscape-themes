"""Stage or install LandscapeAnimals 0.2.3.1 (0.2.3 plus reviewed Script Extender builds).

    py -3 tools/diagnostics/install_animals_r5_se2144.py --game <game>             # stage only
    py -3 tools/diagnostics/install_animals_r5_se2144.py --game <game> --install   # install now

Stage only builds from a `git archive` of the committed release and writes an
install_abi_migration bundle under work/animal_install_r5_se2144/<stamp>/bundle. That bundle can
be passed to tools/dependencies/update_script_extender.ps1 as -DependentBundle, so the Extender
update and this plugin go in one transaction. --install instead requires the installed Extender
to be current and installs through tools/abi/install_abi_migration.py (install lock, journal,
rollback copy in BepInEx/plugins_archive, AbiCheck over the whole plugin set).

Refuses unless: the game is closed, no other installer runs, every input below is committed, the
installed DLL is exactly 0.2.3, every installed art file matches 0.2.3, and the exported sources
differ from animals_r5 only by the version string (plus the new AnimalDependencies.cs). Art is not
replaced. No game launch.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'shcde-byzantine-mod'
RELEASE = 'runtime/releases/animals_r5_se2144'
BASE = 'runtime/releases/animals_r5'
VERSION = '0.2.3.1'
OWNED = [RELEASE, BASE, 'runtime/releases/animals_r2', 'tools/diagnostics/install_animals_r5_se2144.py']
INSTALLED_023_DLL = 'AA2B3CDBE8C8875E98B37A9E138C5A8BF4C741EC24DF48AA7A2C68CD5C94BD9E'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def run(args, cwd, log=None):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True,
                            text=True, encoding='utf-8', errors='replace')
    if log:
        log.write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode:
        raise RuntimeError('Command failed: ' + str(args[:3]) + '\n' + (result.stdout + result.stderr)[-2500:])
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args()
    game = args.game.resolve()
    sys.path.insert(0, str(SHARED / 'tools/abi'))
    import install_abi_migration as guarded
    guarded.game_closed()
    guarded.no_other_installer()
    if run(['git', 'status', '--porcelain', '--', *OWNED], ROOT):
        raise RuntimeError('Release inputs must be committed: ' + ', '.join(OWNED))
    installed = game / 'BepInEx/plugins/LandscapeAnimals'
    if sha(installed / 'LandscapeAnimals.dll') != INSTALLED_023_DLL:
        raise RuntimeError('Installed LandscapeAnimals.dll is not the receipted 0.2.3 build; replan.')

    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage = ROOT / 'work/animal_install_r5_se2144' / stamp
    stage.mkdir(parents=True, exist_ok=False)
    baseline = {}
    for relative in ['BepInEx/LogOutput.log', 'BepInEx/config/LandscapeAnimals.cfg',
                     'BepInEx/plugins/LandscapeAnimals/LandscapeAnimals.dll',
                     'BepInEx/plugins/LandscapeAnimals/info.json']:
        source = game / relative
        if source.exists():
            target = stage / 'baseline' / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            baseline[relative] = sha(target)
    (stage / 'baseline.json').write_text(json.dumps(baseline, indent=2) + '\n', encoding='utf-8')

    commit = run(['git', 'rev-parse', 'HEAD'], ROOT)
    archive = stage / 'source.zip'
    run(['git', 'archive', '--format=zip', f'--output={archive}', commit, *OWNED], ROOT)
    export = stage / 'export'
    with zipfile.ZipFile(archive) as z:
        z.extractall(export)
    old, new = export / BASE, export / RELEASE
    for name in ['AnimalArt.cs', 'AnimalPlugin.cs', 'AnimalRuntime.cs']:
        expected = (old / 'src' / name).read_bytes().replace(b'0.2.3', VERSION.encode())
        if (new / 'src' / name).read_bytes() != expected:
            raise RuntimeError('Unexpected source change beyond the version string: ' + name)
    extra = sorted(p.name for p in (new / 'src').iterdir())
    if extra != ['AnimalArt.cs', 'AnimalDependencies.cs', 'AnimalPlugin.cs', 'AnimalRuntime.cs']:
        raise RuntimeError('Unexpected release source set: ' + ', '.join(extra))
    art = json.loads((old / 'animals/export.json').read_bytes())
    for name, digest in art['files_sha256'].items():
        if sha(installed / 'animals' / name) != digest.upper() or sha(old / 'animals' / name) != digest.upper():
            raise RuntimeError('Art differs from 0.2.3: ' + name)
    if sha(installed / 'animals/export.json') != sha(old / 'animals/export.json'):
        raise RuntimeError('Installed export.json differs from 0.2.3')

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

    state = 'STAGED (dependent bundle ready; nothing written to the game)'
    cmd = [sys.executable, SHARED / 'tools/abi/install_abi_migration.py', '--game', game, '--bundle', bundle]
    if args.install:
        currency = stage / 'dependency.json'
        run(['pwsh', '-NoProfile', '-NonInteractive', '-File', SHARED / 'tools/dependencies/check_script_extender.ps1',
             '-GamePath', game, '-OutputPath', currency], ROOT, stage / 'dependency.log')
        if not json.loads(currency.read_bytes().decode('utf-8-sig'))['passed']:
            raise RuntimeError('Script Extender currency gate failed; use the bundle as -DependentBundle instead.')
        run(cmd + ['--dry-run'], SHARED, stage / 'preflight.log')
        output = run(cmd, SHARED, stage / 'install.log')
        print(output[-1400:])
        state = 'INSTALLED; startup/log/author QA pending'
    receipt = {'state': state, 'sourceCommit': commit, 'version': VERSION, 'files': rows,
               'artReplaced': False, 'reviewedExtenderBuilds': ['2.14.1.0', '2.14.4.0', '2.14.6.0'],
               'gameStarted': False, 'baselineEvidence': 'baseline.json', 'boar': 'still disabled',
               'liveAcceptance': 'pending'}
    (stage / 'installation.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print('ANIMALS_R5_SE2144', state, 'bundle', bundle, 'receipt', stage / 'installation.json')


if __name__ == '__main__':
    main()
