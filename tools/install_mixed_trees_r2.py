"""Build/install committed 0.3.1 tree-only overlay; no game launch or desktop use."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[1]
RELEASE='runtime/releases/mixed_palettes_r2';ART='art/kermes_oak/release/r3'
RECIPE='tools/install_mixed_trees_r2.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*a):return subprocess.check_output(['git','-C',str(ROOT),*a],text=True).strip()
def files(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
def safe(root,rel):
    p=(root/rel).resolve();assert p.is_relative_to(root.resolve()) and p!=root.resolve(),('Outside installation root',rel);return p
def closed(game):
    # Read process state only. No Steam command, injected audit, UI or game launch.
    exe=str(game/'Stronghold Crusader Definitive Edition.exe').replace("'","''")
    command="$p=Get-Process | Where-Object { $_.Path -eq '"+exe+"' }; if($p){exit 23}"
    r=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',command],capture_output=True)
    assert r.returncode==0,'SHCDE is running (or process check failed); close it before installation.'
def outside_stats(plugins,live):
    result={}
    for p in plugins.rglob('*'):
        if p.is_file() and not p.resolve().is_relative_to(live):
            st=p.stat();result[p.relative_to(plugins).as_posix()]=[st.st_size,st.st_mtime_ns]
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);p.add_argument('--install',action='store_true');a=p.parse_args()
    game=a.game.resolve();assert (game/'Stronghold Crusader Definitive Edition.exe').is_file()
    live=(game/'BepInEx/plugins/LandscapeThemes').resolve();assert live.is_dir()
    tracked=[RELEASE,ART,RECIPE];assert not git('status','--porcelain','--',*tracked),'Release paths must be committed'
    commit=git('rev-parse','HEAD');closed(game)
    receipt=ROOT/'runtime/out/mixed-trees-r2-installed.json'
    assert not receipt.exists(),'Preserve an earlier install receipt before reinstalling'
    before=files(live);baseline=json.loads((ROOT/RELEASE/'baseline_live_files.json').read_text())
    assert json.loads((live/'info.json').read_text())['Version']=='0.2.7','Installed baseline differs; stop rather than overwrite'
    for rel,digest in baseline['sha256'].items():assert before.get(rel)==digest,('Baseline changed',rel)
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out=ROOT/'work/mixed_palettes_r2'/('stage_'+stamp);out.mkdir(parents=True)
    archive=out/'source.zip';subprocess.run(['git','-C',str(ROOT),'archive','--format=zip','--output='+str(archive),commit,*tracked],check=True)
    source=out/'source'
    with zipfile.ZipFile(archive) as z:z.extractall(source)
    snapshot=source/RELEASE;art=source/ART/'package'
    with (out/'build.log').open('w') as log:
        subprocess.run(['dotnet','build',str(snapshot/'LandscapeThemes.csproj'),'-c','Release','--no-incremental','-p:GameDir='+str(game)],stdout=log,stderr=subprocess.STDOUT,check=True)
    manifest=json.loads((art/'manifest.json').read_text());assert manifest['native_frames']==592 and manifest['extra_fall_frames']==784
    for rel,digest in manifest['files'].items():assert sha(safe(art,rel))==digest,('Release art changed',rel)
    freeze=json.loads((source/ART/'FINAL.json').read_text());assert manifest['source_scene_sha256']==freeze['scene_sha256'] and freeze['state']=='FINAL'
    patch=out/'patch';patch.mkdir();target=patch/'themes/byzantine/trees';target.mkdir(parents=True)
    shutil.copy2(snapshot/'bin/Release/net481/LandscapeThemes.dll',patch/'LandscapeThemes.dll');shutil.copy2(snapshot/'info.json',patch/'info.json')
    for rel in manifest['files']:
        if rel.endswith('.png'):
            dest=safe(target,rel);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(art/rel,dest)
    old=(live/'themes/byzantine/trees/trees.tsv').read_text(encoding='utf-8');new=(art/'trees.tsv').read_text(encoding='utf-8')
    rows=[s for s in old.splitlines() if s and not s.startswith('#')];more=[s for s in new.splitlines() if s and not s.startswith('#')]
    assert len(rows)==3552 and len(more)==592
    keys=[tuple(s.split('\t')[i] for i in (0,1,2,12)) for s in rows+more];assert len(keys)==len(set(keys))
    (target/'trees.tsv').write_text(old.rstrip()+'\n'+new+'\n',encoding='utf-8');shutil.copy2(art/'falls.tsv',target/'falls.tsv')
    m=json.loads((live/'themes/byzantine/trees/manifest.json').read_text());m['native_frames']+=592;m['variants']+=manifest['variants'];m['oak_release']=manifest;m['extra_fall_frames']=784;m['status']='RENDERED R3 with 0.3.1 mixed-tree runtime; game QA pending'
    (target/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
    credit=(live/'themes/byzantine/trees/CREDITS.txt').read_text(encoding='utf-8')
    (target/'CREDITS.txt').write_text(credit.rstrip()+'\n\n'+(art/'CREDITS.txt').read_text(encoding='utf-8'),encoding='utf-8')
    changes=files(patch);allowed={'LandscapeThemes.dll','info.json','themes/byzantine/trees/trees.tsv','themes/byzantine/trees/falls.tsv','themes/byzantine/trees/manifest.json','themes/byzantine/trees/CREDITS.txt'}
    assert all(k in allowed or k.startswith('themes/byzantine/trees/kermes01/') and k.endswith('.png') for k in changes)
    assert files(live)==before,'Installed files changed during build; restage against actual baseline'
    report={'state':'PROPOSED staged overlay','version':'0.3.1','sourceCommit':commit,'baselineVersion':'0.2.7','baselineFiles':before,'patchFiles':changes,'treeNativeFrames':4144,'oakExtraFallFrames':784,'artSceneSha256':freeze['scene_sha256'],'groundFilesChanged':0,'otherPluginFilesTouched':[],'approval':freeze['author_words'],'gameTesting':'Author tests; no game launched'}
    (out/'stage.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    if not a.install:print(json.dumps({'stage':out.relative_to(ROOT).as_posix(),'patchFiles':len(changes),'installed':False}));return
    closed(game);assert files(live)==before,'Concurrent target modification before install'
    plugins=live.parent;other=outside_stats(plugins,live);backup=ROOT/'backups'/('mixed-trees-'+stamp)/'plugins/LandscapeThemes';backup.mkdir(parents=True)
    applied=[];saved=[]
    try:
        for rel in changes:
            closed(game)
            dst=safe(live,rel);src=safe(patch,rel);prior=safe(backup,rel)
            if dst.exists():
                assert sha(dst)==before[rel],('Concurrent file modification',rel)
                prior.parent.mkdir(parents=True,exist_ok=True);os.replace(dst,prior);saved.append(rel)
            dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);applied.append(rel)
            assert sha(dst)==changes[rel]
        after=files(live)
        for rel,digest in before.items():assert after.get(rel)==changes.get(rel,digest),('Unrelated target file changed',rel)
        assert set(after)==set(before)|set(changes)
    except BaseException:
        # Preserve attempted bytes, restore every prior file. No recursive deletion.
        rejected=out/'failed-install'
        for rel in reversed(list(dict.fromkeys(applied+saved))):
            dst=safe(live,rel);prior=safe(backup,rel)
            if dst.exists():
                hold=safe(rejected,rel);hold.parent.mkdir(parents=True,exist_ok=True);os.replace(dst,hold)
            if prior.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(prior,dst)
        assert files(live)==before,'Rollback requires manual inspection'
        raise
    outside=outside_stats(plugins,live)
    changed_other=[key for key in set(other)|set(outside) if other.get(key)!=outside.get(key)]
    report.update(state='INSTALLED; author game QA pending',installedUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),backup=backup.relative_to(ROOT).as_posix(),installedFiles={k:after[k] for k in changes},unchangedTargetFiles=len(set(before)-set(changes)),otherPluginStatEntries=len(other),concurrentOtherPluginStatChanges=changed_other)
    receipt.parent.mkdir(exist_ok=True)
    receipt.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');(out/'installed.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'state':report['state'],'version':'0.3.1','sourceCommit':commit,'patchFiles':len(changes),'unchangedTargetFiles':report['unchangedTargetFiles'],'otherPluginStatEntries':len(other),'concurrentOtherPluginStatChanges':len(changed_other),'receipt':receipt.relative_to(ROOT).as_posix(),'backup':report['backup']}))
if __name__=='__main__':main()
