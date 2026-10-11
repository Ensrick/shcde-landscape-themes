"""Build/test committed animal inputs and use the shared guarded game installer.

Never launches the game. Existing landscape and unit plugins are protected.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil, subprocess, sys, zipfile

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT.parent / 'shcde-byzantine-mod'
RELEASE = 'runtime/releases/animals_r2'
OWNED = [RELEASE, 'tests/animals_r2', 'tools/diagnostics/install_animals_r2.py']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def run(argv, cwd, log=None):
    r = subprocess.run([str(x) for x in argv], cwd=cwd, text=True,
                       encoding='utf-8', errors='replace', stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    if log: log.write_text(r.stdout, encoding='utf-8')
    if r.returncode: raise RuntimeError('Command failed: ' + str(argv[:3]) + '\n' + r.stdout[-2500:])
    return r.stdout.strip()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--install', action='store_true')
    a = p.parse_args(); game = a.game.resolve()
    if run(['git','status','--porcelain','--',*OWNED], ROOT):
        raise RuntimeError('Animal release/test/installer inputs must be committed')
    if not (game/'Stronghold Crusader Definitive Edition.exe').is_file():
        raise RuntimeError('Wrong game directory')
    cfg=game/'BepInEx/config/LandscapeAnimals.cfg'
    if cfg.exists():
        raise RuntimeError('Existing animal config needs a separately reviewed upgrade; not overwritten')
    native=game/'Stronghold Crusader Definitive Edition_Data/Plugins/x86_64/CrusaderDE.dll'
    if sha(native)!='fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2':
        raise RuntimeError('Unreviewed native game binary')
    resource=game/'Stronghold Crusader Definitive Edition_Data/resources.assets'
    if sha(resource)!='9567ebdce10ef16baf12cf49a9cbdfa064d6b159cdbf3b2d180ea6d04c79730a':
        raise RuntimeError('Unreviewed native sprite metadata resource')
    commit=run(['git','rev-parse','HEAD'], ROOT)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    stage=ROOT/'work/animal_install_r2'/stamp; stage.mkdir(parents=True,exist_ok=False)
    gate=stage/'dependency.json'
    run(['powershell','-NoProfile','-NonInteractive','-File',SHARED/'tools/dependencies/check_script_extender.ps1',
         '-GamePath',game,'-OutputPath',gate], ROOT, stage/'dependency.log')
    if not json.loads(gate.read_bytes()).get('passed'): raise RuntimeError('Official dependency currency failed')
    archive=stage/'source.zip'
    run(['git','archive','--format=zip',f'--output={archive}',commit,*OWNED],ROOT)
    export=stage/'export'; export.mkdir()
    with zipfile.ZipFile(archive) as z: z.extractall(export)
    for project, tail in [('Kernel', []),('Bindings',['--',game])]:
        out=run(['dotnet','run','--project',f'tests/animals_r2/{project}.csproj','-c','Release',f'-p:GameDir={game}',*tail],
                export,stage/f'{project}.log')
        expected='ANIMAL_KERNEL_OK 34' if project=='Kernel' else 'ANIMAL_BINDINGS_OK 43'
        if expected not in out: raise RuntimeError('Unexpected regression identity: '+project)
    run(['dotnet','build',f'{RELEASE}/LandscapeAnimals.csproj','-c','Release','-nologo','-v','q',f'-p:GameDir={game}'],
        export,stage/'build.log')
    art=export/RELEASE/'animals'; receipt=json.loads((art/'export.json').read_bytes())
    if receipt['native_keys'] != 7792 or receipt['facings'] != 8: raise RuntimeError('Incomplete native sprite bank')
    for name,digest in receipt['files_sha256'].items():
        if sha(art/name)!=digest: raise RuntimeError('Committed atlas/hash mismatch: '+name)
    bundle=stage/'bundle'; bundle.mkdir()
    sources={'LandscapeAnimals.dll':export/RELEASE/'bin/Release/net481/LandscapeAnimals.dll'}
    sources.update({name:export/RELEASE/name for name in ['info.json','README.md','PROVENANCE.json','AUDIT.md']})
    sources.update({'animals/'+f.name:f for f in art.iterdir() if f.is_file()})
    rows=[]
    for relative,source in sources.items():
        target=bundle/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        rows.append({'target':'BepInEx/plugins/LandscapeAnimals/'+relative,'source':relative,
                     'sha256':sha(target).upper(),'sourceCommit':commit,'version':'0.2.0'})
    (bundle/'new-files.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    installer=SHARED/'tools/abi/install_abi_migration.py'
    cmd=[sys.executable,installer,'--game',game,'--bundle',bundle]
    run(cmd+['--dry-run'],SHARED,stage/'preflight.log')
    state='STAGED'
    if a.install:
        output=run(cmd,SHARED,stage/'install.log'); print(output); state='INSTALLED author QA pending'
    report={'state':state,'version':'0.2.0','sourceCommit':commit,'archiveSha256':sha(archive),
            'files':rows,'gameStarted':False,'boar':'disabled; exact native collision/aggro adapter unresolved',
            'rollback':'shared rollback_abi_migration.py --receipt <receipt named in install.log>'}
    (stage/'animal-install.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('ANIMAL_INSTALL',state,'receipt',stage/'animal-install.json')

if __name__=='__main__': main()
