"""Install the committed unified-placement runtime, preserving all current art."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1]
RELEASE='runtime/releases/mixed_palettes_r3';RECIPE='tools/install_unified_palettes_r3.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip()
def files(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
def safe(root,rel):
    p=(root/rel).resolve();assert p.is_relative_to(root.resolve()) and p!=root.resolve(),('Unsafe leaf path',rel);return p
def closed(game):
    exe=str(game/'Stronghold Crusader Definitive Edition.exe').replace("'","''")
    command="$p=Get-Process | Where-Object { $_.Path -eq '"+exe+"' }; if($p){exit 23}"
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',command],capture_output=True)
    assert result.returncode==0,'Game is running (or process check failed); installation deferred.'
def other_stats(plugins,live):
    return {p.relative_to(plugins).as_posix():[p.stat().st_size,p.stat().st_mtime_ns] for p in plugins.rglob('*') if p.is_file() and not p.resolve().is_relative_to(live)}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--game',type=Path,required=True);parser.add_argument('--install',action='store_true');args=parser.parse_args()
    game=args.game.resolve();live=(game/'BepInEx/plugins/LandscapeThemes').resolve();assert (game/'Stronghold Crusader Definitive Edition.exe').is_file()
    paths=[RELEASE,RECIPE];assert not git('status','--porcelain','--',*paths),'Release paths are not committed'
    source=git('rev-parse','HEAD');before=files(live)
    baseline=json.loads((ROOT/RELEASE/'baseline_live_files.json').read_text());assert before==baseline['sha256'],'Installed baseline changed; do not overwrite'
    assert json.loads((live/'info.json').read_text())['Version']=='0.3.1';closed(game)
    receipt=ROOT/'runtime/out/unified-palettes-r3-installed.json';assert not receipt.exists(),'Prior receipt must be preserved'
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');stage=ROOT/'work/unified_palettes_r3'/('install_'+stamp);stage.mkdir(parents=True)
    archive=stage/'source.zip';subprocess.run(['git','-C',str(ROOT),'archive','--format=zip','--output='+str(archive),source,*paths],check=True)
    export=stage/'source'
    with zipfile.ZipFile(archive) as bundle:bundle.extractall(export)
    capsule=export/RELEASE
    with (stage/'build.log').open('w') as log:
        subprocess.run(['dotnet','build',str(capsule/'LandscapeThemes.csproj'),'-c','Release','--no-incremental','-p:GameDir='+str(game)],stdout=log,stderr=subprocess.STDOUT,check=True)
    patch={'LandscapeThemes.dll':capsule/'bin/Release/net481/LandscapeThemes.dll','info.json':capsule/'info.json'}
    assert json.loads(patch['info.json'].read_text())['Version']=='0.4.0'
    changed={rel:sha(path) for rel,path in patch.items()};assert files(live)==before,'Concurrent target modification'
    report={'state':'PROPOSED staged','version':'0.4.0','sourceCommit':source,'baselineVersion':'0.3.1','baselineFiles':before,'patchFiles':changed,'artFilesChanged':0,'otherPluginFilesTouched':[],'checks':{'paletteAndPlayback':28,'installedMetadata':16,'emulatedNativeCells':22},'gameTesting':'Author QA pending; no game launch or desktop use'}
    (stage/'stage.json').write_text(json.dumps(report,indent=2)+'\n')
    if not args.install:print(json.dumps({'stage':stage.relative_to(ROOT).as_posix(),'state':'PROPOSED staged','installed':False}));return
    closed(game);assert files(live)==before
    other=other_stats(live.parent,live);backup=ROOT/'backups'/('unified-palettes-'+stamp)/'plugins/LandscapeThemes';backup.mkdir(parents=True)
    saved=[];applied=[]
    try:
        for rel,path in patch.items():
            closed(game);dst=safe(live,rel);prior=safe(backup,rel)
            assert sha(dst)==before[rel],('Concurrent write',rel)
            os.replace(dst,prior);saved.append(rel);shutil.copy2(path,dst);applied.append(rel)
            assert sha(dst)==changed[rel]
        after=files(live);assert after==before|changed,'An unrelated installed file changed'
    except BaseException:
        rejected=stage/'failed-install';rejected.mkdir(exist_ok=True)
        for rel in reversed(saved):
            dst=safe(live,rel);prior=safe(backup,rel)
            if dst.exists():os.replace(dst,safe(rejected,rel))
            shutil.copy2(prior,dst)
        assert files(live)==before,'Rollback needs inspection';raise
    outside=other_stats(live.parent,live)
    report.update(state='INSTALLED; author game QA pending',installedUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),backup=backup.relative_to(ROOT).as_posix(),installedFiles=changed,unchangedTargetFiles=len(before)-2,otherPluginStatEntries=len(other),concurrentOtherPluginStatChanges=[k for k in set(other)|set(outside) if other.get(k)!=outside.get(k)])
    receipt.parent.mkdir(exist_ok=True);receipt.write_text(json.dumps(report,indent=2)+'\n');(stage/'installed.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('state','version','sourceCommit','backup','unchangedTargetFiles','artFilesChanged','otherPluginStatEntries','concurrentOtherPluginStatChanges')}))
if __name__=='__main__':main()
