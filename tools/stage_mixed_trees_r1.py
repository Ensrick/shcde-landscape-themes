"""Build a committed tree-only patch candidate. Never installs or launches SHCDE."""
from pathlib import Path
import argparse,datetime,hashlib,json,shutil,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[1]
RELEASE='runtime/releases/mixed_palettes_r1'
ART='art/kermes_oak/candidate/r1'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def run(*args,**kwargs):return subprocess.run(args,check=True,**kwargs)
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args],text=True).strip()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--game',type=Path,required=True);a=p.parse_args()
    game=a.game.resolve();live=game/'BepInEx/plugins/LandscapeThemes'
    assert (game/'Stronghold Crusader Definitive Edition.exe').is_file(),'Game not found'
    tracked=[RELEASE,ART,'tools/stage_mixed_trees_r1.py']
    assert not git('status','--porcelain','--',*tracked),'Candidate files must be committed before staging'
    commit=git('rev-parse','HEAD');base=json.loads((ROOT/RELEASE/'baseline_live_files.json').read_text())
    before={p.relative_to(live).as_posix():sha(p) for p in live.rglob('*') if p.is_file()}
    assert json.loads((live/'info.json').read_text())['Version']=='0.2.7','Different installed baseline; do not overwrite'
    for rel,digest in base['sha256'].items():assert before.get(rel)==digest,('Installed baseline changed',rel)
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out=ROOT/'work/mixed_palettes_r1'/('stage_'+stamp);out.mkdir(parents=True)
    archive=out/'source.zip';run('git','-C',str(ROOT),'archive','--format=zip','--output='+str(archive),commit,*tracked)
    source=out/'source'
    with zipfile.ZipFile(archive) as z:z.extractall(source)
    snapshot=source/RELEASE;art=source/ART
    with (out/'build.log').open('w') as log:
        run('dotnet','build',str(snapshot/'LandscapeThemes.csproj'),'-c','Release','--no-incremental','-p:GameDir='+str(game),stdout=log,stderr=subprocess.STDOUT)
    patch=out/'patch';patch.mkdir()
    shutil.copy2(snapshot/'bin/Release/net481/LandscapeThemes.dll',patch/'LandscapeThemes.dll')
    shutil.copy2(snapshot/'info.json',patch/'info.json')
    target=patch/'themes/byzantine/trees';target.mkdir(parents=True)
    manifest=json.loads((art/'manifest.json').read_text());assert manifest['native_frames']==592
    atlas_hashes={c['view']:c['sha256'] for c in manifest['checks']}
    for angle in (45,135,225,315):
        src=art/'kermes01'/('view'+str(angle))/'atlas.png';assert sha(src)==atlas_hashes[angle]
        dest=target/'kermes01'/('view'+str(angle));dest.mkdir(parents=True);shutil.copy2(src,dest/'atlas.png')
    old=(live/'themes/byzantine/trees/trees.tsv').read_text();new=(art/'trees.tsv').read_text()
    rows=[s for s in old.splitlines() if s and not s.startswith('#')]
    more=[s for s in new.splitlines() if s and not s.startswith('#')]
    assert len(rows)==3552 and len(more)==592
    assert all(len(s.split('\t'))==13 and s.split('\t')[1]=='70' for s in more)
    keys=[tuple(s.split('\t')[i] for i in (0,1,2,12)) for s in rows+more];assert len(keys)==len(set(keys))
    (target/'trees.tsv').write_text(old.rstrip()+'\n'+'\n'.join(more)+'\n',encoding='utf-8')
    m=json.loads((live/'themes/byzantine/trees/manifest.json').read_text())
    m['native_frames']+=592;m['variants']+=manifest['variants'];m['oak_candidate']=manifest
    m['status']='PROPOSED tree-only mixed palettes; art/live QA pending'
    (target/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
    credits=(live/'themes/byzantine/trees/CREDITS.txt').read_text(encoding='utf-8')
    (target/'CREDITS.txt').write_text(credits.rstrip()+'\n\n'+(art/'CREDITS.txt').read_text(encoding='utf-8'),encoding='utf-8')
    changes={f.relative_to(patch).as_posix():sha(f) for f in patch.rglob('*') if f.is_file()}
    allowed={'LandscapeThemes.dll','info.json','themes/byzantine/trees/trees.tsv','themes/byzantine/trees/manifest.json','themes/byzantine/trees/CREDITS.txt'}
    assert all(k in allowed or k.startswith('themes/byzantine/trees/kermes01/') for k in changes)
    after={p.relative_to(live).as_posix():sha(p) for p in live.rglob('*') if p.is_file()}
    assert before==after,'Live files changed concurrently during staging; candidate must be rebuilt'
    report={'state':'PROPOSED staged patch, not installed','version':'0.3.0','sourceCommit':commit,
            'baselineVersion':'0.2.7','baselineFiles':before,'patchFiles':changes,'preservedLiveFiles':len(before),
            'treeFramesBefore':3552,'treeFramesAfter':4144,'artSceneSha256':manifest['source_scene_sha256'],
            'approval':'pending author art review','groundR8Included':False}
    (out/'stage.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (out/'README.txt').write_text('PROPOSED small overlay patch; NOT a whole plugin. Do not replace the live plugin directory with this patch.\nArt approval and a committed guarded installer/backup/receipt are required before deployment. No game files were changed.\n',encoding='utf-8')
    print(json.dumps({'stage':out.relative_to(ROOT).as_posix(),'patchFiles':len(changes),'unchangedLiveFiles':len(before),'treeFrames':4144,'sourceCommit':commit}))

if __name__=='__main__':main()
