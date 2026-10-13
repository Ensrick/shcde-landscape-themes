"""Install committed animal size/tone correction with exact R4 baseline and rollback."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'shcde-byzantine-mod'
RELEASE = 'runtime/releases/animals_r5'
OWNED = [RELEASE, 'runtime/releases/animals_r4', 'runtime/releases/animals_r3',
         'runtime/releases/animals_r2', 'tools/animal_tone_r5.py',
         'tools/diagnostics/install_animals_r5.py', 'tools/.gitattributes']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def run(args, cwd, log=None):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True,
                            text=True, encoding='utf-8', errors='replace')
    if log: log.write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode:
        raise RuntimeError('Command failed: ' + str(args[:3]) + '\n' + (result.stdout + result.stderr)[-2500:])
    return result.stdout.strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args(); game = args.game.resolve()
    sys.path.insert(0, str(SHARED/'tools/abi'))
    import install_abi_migration as guarded
    guarded.game_closed(); guarded.no_other_installer()
    if run(['git', 'status', '--porcelain', '--', *OWNED], ROOT):
        raise RuntimeError('Release inputs must be committed')
    installed = game/'BepInEx/plugins/LandscapeAnimals'
    if sha(installed/'LandscapeAnimals.dll') != '101069831cea3bfe6ee9fd961746d7e25e25e8930d468a7a6a366ca0fd2c8f08':
        raise RuntimeError('Installed R4 DLL baseline changed')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage = ROOT/'work/animal_install_r5'/stamp; stage.mkdir(parents=True, exist_ok=False)
    # Preserve latest session and failed-size inputs before any new install.
    baseline = stage/'baseline'; baseline.mkdir()
    frozen = {}
    for relative in ['BepInEx/LogOutput.log', 'BepInEx/config/LandscapeAnimals.cfg',
                     'BepInEx/plugins/LandscapeAnimals/LandscapeAnimals.dll',
                     'BepInEx/plugins/LandscapeAnimals/animals/export.json']:
        source=game/relative
        if not source.exists(): raise RuntimeError('Baseline missing: '+relative)
        before=sha(source); target=baseline/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,target)
        if before!=sha(target) or before!=sha(source):raise RuntimeError('Baseline changed while copying')
        frozen[relative]=before
    (stage/'baseline.json').write_text(json.dumps(frozen,indent=2)+'\n',encoding='utf-8')
    currency=stage/'dependency.json'
    run(['pwsh','-NoProfile','-NonInteractive','-File',SHARED/'tools/dependencies/check_script_extender.ps1',
         '-GamePath',game,'-OutputPath',currency],ROOT,stage/'dependency.log')
    if not json.loads(currency.read_bytes())['passed']:raise RuntimeError('Dependency currency failed')
    commit=run(['git','rev-parse','HEAD'],ROOT);archive=stage/'source.zip'
    run(['git','archive','--format=zip',f'--output={archive}',commit,*OWNED],ROOT)
    export=stage/'export';export.mkdir()
    with zipfile.ZipFile(archive) as z:z.extractall(export)
    old=export/'runtime/releases/animals_r4';new=export/RELEASE
    for name in ['AnimalArt.cs','AnimalPlugin.cs','AnimalRuntime.cs']:
        expected=(old/'src'/name).read_bytes()
        if name=='AnimalArt.cs':
            token=b'new Vector2(frame.PivotX, frame.PivotY), 64,'
            assert expected.count(token)==1
            expected=expected.replace(token,b'new Vector2(frame.PivotX, frame.PivotY), 80,')
        else:expected=expected.replace(b'0.2.2',b'0.2.3')
        if (new/'src'/name).read_bytes()!=expected:raise RuntimeError('Unexpected gameplay/art loader change '+name)
    assert 64/80==0.8
    old_art=old/'animals';new_art=new/'animals'
    original=json.loads((old_art/'export.json').read_bytes());tone=json.loads((new_art/'export.json').read_bytes())
    if tone['native_ppu']!=80 or tone['native_keys']!=7792:raise RuntimeError('Incomplete tone metadata')
    if tone['tone_source_export_sha256']!=sha(old_art/'export.json'):raise RuntimeError('Unbound tone source')
    if tone['tone_recipe_sha256']!=sha(export/'tools/animal_tone_r5.py'):raise RuntimeError('Unbound tone recipe')
    sys.path.insert(0,str(export/'tools'));from animal_tone_r5 import finish
    for name,digest in original['files_sha256'].items():
        if sha(installed/'animals'/name)!=digest:raise RuntimeError('Installed R4 art changed '+name)
        if sha(new_art/name)!=tone['files_sha256'][name]:raise RuntimeError('Tone output hash changed '+name)
        if name.endswith('.png'):
            with Image.open(old_art/name) as a, Image.open(new_art/name) as b:
                assert a.size==b.size and a.getchannel('A').tobytes()==b.getchannel('A').tobytes()
                assert finish(a).tobytes()==b.tobytes()
        elif (old_art/name).read_bytes()!=(new_art/name).read_bytes():raise RuntimeError('Frame/pivot metadata changed')
    run(['dotnet','build',new/'LandscapeAnimals.csproj','-c','Release','-nologo','-v','q',f'-p:GameDir={game}'],
        export,stage/'build.log')
    bundle=stage/'bundle';bundle.mkdir()
    sources={'LandscapeAnimals.dll':new/'bin/Release/net481/LandscapeAnimals.dll'}
    sources.update({name:new/name for name in ['info.json','README.md','CHANGELOG.md']})
    sources.update({'animals/'+name:new_art/name for name in [*tone['files_sha256'],'export.json']})
    rows=[]
    for relative,source in sources.items():
        target=bundle/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        prior=installed/relative
        if not prior.is_file():raise RuntimeError('Upgrade target missing '+relative)
        rows.append({'target':'BepInEx/plugins/LandscapeAnimals/'+relative,'source':relative,
                     'sha256':sha(target).upper(),'replaces':sha(prior).upper(),
                     'sourceCommit':commit,'version':'0.2.3'})
    (bundle/'new-files.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    cmd=[sys.executable,SHARED/'tools/abi/install_abi_migration.py','--game',game,'--bundle',bundle]
    run(cmd+['--dry-run'],SHARED,stage/'preflight.log')
    state='STAGED'
    if args.install:
        output=run(cmd,SHARED,stage/'install.log');print(output[-1400:]);state='INSTALLED; startup/log/author QA pending'
    if sha(game/'BepInEx/config/LandscapeAnimals.cfg')!=frozen['BepInEx/config/LandscapeAnimals.cfg']:
        raise RuntimeError('Animal config changed')
    receipt={'state':state,'sourceCommit':commit,'version':'0.2.3','files':rows,
             'pixelsPerUnit':80,'relativeLinearScale':0.8,'saturation':1.10,'contrast':1.06,
             'alphaDimensionsPivotsFacingsActionsPreserved':True,'gameStarted':False,
             'baselineEvidence':'baseline.json','boar':'still disabled','liveAcceptance':'pending'}
    (stage/'installation.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('ANIMAL_R5',state,'receipt',stage/'installation.json')

if __name__=='__main__':main()
