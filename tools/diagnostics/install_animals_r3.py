"""Committed0.2.1 lifecycle upgrade, preserving installed art/config and other plugins.

Never starts the game. Uses the shared guarded transaction and rollback receipts.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil, subprocess, sys, zipfile

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'shcde-byzantine-mod'
RELEASE = 'runtime/releases/animals_r3'
OWNED = [RELEASE, 'runtime/releases/animals_r2', 'tests/animals_r2',
         'tests/animals_r3', 'tools/diagnostics/install_animals_r3.py']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
FAILED_DLL = '7852380fc183cb8c3255ae1a0324550c97c1b91bddca4b4e6e7ab56fb9261189'

def invoke(argv, cwd, log):
    result = subprocess.run([str(x) for x in argv], cwd=cwd, text=True,
                            encoding='utf-8', errors='replace', stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    log.write_text(result.stdout, encoding='utf-8')
    return result

def run(argv, cwd, log=None):
    result = subprocess.run([str(x) for x in argv], cwd=cwd, text=True,
                            encoding='utf-8', errors='replace', stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    if log: log.write_text(result.stdout, encoding='utf-8')
    if result.returncode: raise RuntimeError('Command failed: '+str(argv[:3])+'\n'+result.stdout[-2500:])
    return result.stdout.strip()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',type=Path,required=True);p.add_argument('--install',action='store_true')
    a=p.parse_args();game=a.game.resolve()
    if run(['git','status','--porcelain','--',*OWNED],ROOT):
        raise RuntimeError('Release/test/installer inputs must be committed')
    if not (game/'Stronghold Crusader Definitive Edition.exe').is_file(): raise RuntimeError('Wrong game path')
    installed=game/'BepInEx/plugins/LandscapeAnimals'
    if sha(installed/'LandscapeAnimals.dll') != FAILED_DLL: raise RuntimeError('Upgrade baseline changed; audit before overwriting')
    if sha(game/'BepInEx/plugins/LandscapeThemes/LandscapeThemes.dll') != 'a944c7c400c04d14f1bd95138f29158351c27502e1c6a0bf187a7a4099c5d017':
        raise RuntimeError('Landscape palette dependency changed')
    native=game/'Stronghold Crusader Definitive Edition_Data/Plugins/x86_64/CrusaderDE.dll'
    if sha(native) != 'fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2': raise RuntimeError('Unreviewed native binary')
    resource=game/'Stronghold Crusader Definitive Edition_Data/resources.assets'
    if sha(resource) != '9567ebdce10ef16baf12cf49a9cbdfa064d6b159cdbf3b2d180ea6d04c79730a': raise RuntimeError('Unreviewed sprite metadata')
    cfg=game/'BepInEx/config/LandscapeAnimals.cfg';config_hash=sha(cfg)
    commit=run(['git','rev-parse','HEAD'],ROOT)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage=ROOT/'work/animal_install_r3'/stamp;stage.mkdir(parents=True,exist_ok=False)
    gate=stage/'dependency.json'
    run(['pwsh','-NoProfile','-NonInteractive','-File',SHARED/'tools/dependencies/check_script_extender.ps1',
         '-GamePath',game,'-OutputPath',gate],ROOT,stage/'dependency.log')
    if not json.loads(gate.read_bytes()).get('passed'): raise RuntimeError('Official dependency currency failed')
    archive=stage/'source.zip'
    run(['git','archive','--format=zip',f'--output={archive}',commit,*OWNED],ROOT)
    export=stage/'export';export.mkdir()
    with zipfile.ZipFile(archive) as z:z.extractall(export)
    # Same failing production path, no copied/reimplemented plugin method.
    args=['dotnet','run','--project','tests/animals_r3/Lifecycle.csproj','-c','Release']
    red=invoke(args+['-p:Baseline=true'],export,stage/'baseline-red.log')
    if red.returncode == 0 or red.stdout.strip() != 'ANIMAL_LIFECYCLE_FAILED TRANSIENT_SHELL_DESTROYED_PERSISTENT_DRIVER':
        raise RuntimeError('Unexpected baseline failure; cannot certify regression')
    green=run(args,export,stage/'lifecycle-green.log')
    if green != 'ANIMAL_LIFECYCLE_OK 21':raise RuntimeError('Incomplete lifecycle regression')
    for project,tail,expected in [('Kernel',[],'ANIMAL_KERNEL_OK 34'),('Bindings',['--',game],'ANIMAL_BINDINGS_OK 43')]:
        out=run(['dotnet','run','--project',f'tests/animals_r2/{project}.csproj','-c','Release',f'-p:GameDir={game}',*tail],
                export,stage/f'{project}.log')
        if expected not in out:raise RuntimeError('Unexpected regression identity: '+project)
    r2=export/'runtime/releases/animals_r2'
    if (export/RELEASE/'src/AnimalRuntime.cs').read_bytes() != (r2/'src/AnimalRuntime.cs').read_bytes().replace(b'ANIMALS_READY version=0.2.0',b'ANIMALS_READY version=0.2.1'):
        raise RuntimeError('Unexpected native runtime change')
    run(['dotnet','build',f'{RELEASE}/LandscapeAnimals.csproj','-c','Release','-nologo','-v','q',f'-p:GameDir={game}'],
        export,stage/'build.log')
    art=r2/'animals';receipt=json.loads((art/'export.json').read_bytes())
    if receipt['native_keys']!=7792 or receipt['facings']!=8:raise RuntimeError('Incomplete native artwork')
    for name,digest in receipt['files_sha256'].items():
        if sha(art/name)!=digest or sha(installed/'animals'/name)!=digest:raise RuntimeError('Atlas/table source or installed bytes changed: '+name)
    # Config and every atlas are protected inventory, not upgrade targets.
    bundle=stage/'bundle';bundle.mkdir()
    sources={'LandscapeAnimals.dll':export/RELEASE/'bin/Release/net481/LandscapeAnimals.dll'}
    sources.update({name:export/RELEASE/name for name in ['info.json','README.md','AUDIT.md','CHANGELOG.md']})
    rows=[]
    for relative,source in sources.items():
        target=bundle/relative;shutil.copy2(source,target)
        row={'target':'BepInEx/plugins/LandscapeAnimals/'+relative,'source':relative,
             'sha256':sha(target).upper(),'sourceCommit':commit,'version':'0.2.1'}
        old=installed/relative
        if old.exists():row['replaces']=sha(old).upper()
        rows.append(row)
    (bundle/'new-files.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    cmd=[sys.executable,SHARED/'tools/abi/install_abi_migration.py','--game',game,'--bundle',bundle]
    run(cmd+['--dry-run'],SHARED,stage/'preflight.log')
    state='STAGED'
    if a.install:
        output=run(cmd,SHARED,stage/'install.log');print(output);state='INSTALLED author QA pending'
    if sha(cfg)!=config_hash:raise RuntimeError('Protected config changed')
    report={'state':state,'version':'0.2.1','sourceCommit':commit,'archiveSha256':sha(archive),
            'files':rows,'configPreservedSha256':config_hash,'artUnchanged':True,'gameStarted':False,
            'baselineRed':'TRANSIENT_SHELL_DESTROYED_PERSISTENT_DRIVER','lifecycleChecks':21,
            'boar':'disabled; native contact-only adapter unresolved',
            'rollback':'shared rollback_abi_migration.py --receipt <receipt named in install.log>'}
    (stage/'animal-install.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('ANIMAL_INSTALL',state,'receipt',stage/'animal-install.json')

if __name__=='__main__':main()
