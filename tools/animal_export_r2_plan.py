"""Freeze approved animal sources and chart-derived native sprite bands for private QA."""
from pathlib import Path
import json, hashlib, argparse, sys

ROOT = Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/p).read_bytes())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
    out=a.out.resolve(); out.mkdir(parents=True,exist_ok=True)
    jobs={}
    def add(species,clip,scene,rig,action,ground,first,last,parts=None):
        scene=ROOT/scene
        assert scene.is_file(),scene
        jobs[species+':'+clip]={'species':species,'clip':clip,'scene':scene.relative_to(ROOT).as_posix(),'sha256':sha(scene),'rig':rig,'action':action,'ground':ground,'first':first,'last':last,'parts':parts}
    for s in ['deer','stag']:
        d=read(f'work/deer_leg_timing_r2/{s}/candidate_v3/all_clips.json')
        assert sha(ROOT/d['scene'])==d['scene_sha256']
        for c in d['clips']:add(s,c['clip'],d['scene'],'RealisticDeer_TARGET',c['action'],c['ground'],*c['range'])
    d=read('work/animal_completion_r2/fawn/prepare.json')
    for c in d['clips']:add('fawn',c['clip'],d['scene'],d['rig'],c['review_action'],c['ground_action'],c['first'],c['last'],d['parts'])
    jobs['fawn:ArrowDeath']={**jobs['fawn:Death'],'clip':'ArrowDeath'}
    # The exact sources used by the accepted review, not superseded retargets.
    for s in ['bear','boar','wolf']:
        d=next(v for v in read('work/animal_death_effects_r1/prepare.json')['animals'] if v['animal']==s)
        for c in ['Death','ArrowDeath']:add(s,c,d['scene'],d['rig'],d['body_action'],d['ground_action'],d['first'],d['last'],d['visible_body_parts'])
    d=read('work/bear_inplace_r1/candidate_v2/prepare.json')
    for c in d['clips']:add('bear',c['clip'],d['scene'],'RigRoot',c['action'],c['ground'],*c['range'],['sm_3_0_0'])
    d=read('work/animal_native_actions_r2/bear_prepare.json'); death=jobs['bear:Death']['scene']
    for c in d['clips']:
        if c['clip'] not in ['DeathSource','Walk','Run']:add('bear',c['clip'],death,'RigRoot',c['review_action'],c['ground_action'],c['first'],c['last'],['sm_3_0_0'])
    for c in ['LieDown','LyingIdle','Rise']:add('bear',c,death,'RigRoot','NATIVE_'+c,'GROUND_'+c,1,101,['sm_3_0_0'])
    for folder,clips in [('wolf_native_r8',['Idle','Idle_2','Idle_2_HeadLow','Walk','Gallop','Attack']),('wolf_rest_r16',['LieDown','LyingIdle','Rise'])]:
        m=read(f'work/{folder}/render_{folder}/manifest.json')
        for clip in clips:
            rows=[v for v in m['frames'] if v['clip']==clip]; assert rows,clip
            actionclip=clip
            add('wolf',clip,m['scene'],'RealisticWolf_TARGET',('NATIVE_' if folder=='wolf_rest_r16' else 'QT_TRANSFER_')+actionclip,'GROUND_'+actionclip,min(v['frame'] for v in rows),max(v['frame'] for v in rows),['RealisticWolf_MESH'])
    d=read('work/wolf_sit_r7/prepare.json')
    for c in d['actions']:add('wolf',c['clip'],d['scene'],'RealisticWolf_TARGET','NATIVE_'+c['clip'],'GROUND_'+c['clip'],1,c['frames'],['RealisticWolf_MESH'])
    add('wolf','Eating',jobs['wolf:Death']['scene'],'RealisticWolf_TARGET','QT_TRANSFER_Eating','GROUND_Eating',1,181,['RealisticWolf_MESH'])
    d=read('work/animal_native_actions_r2/boar_prepare.json')
    for c in d['clips']:
        if c['clip']!='WoundInspect':add('boar',c['clip'],jobs['boar:Death']['scene'],'Armature',c['review_action'],c['ground_action'],c['first'],c['last'],['_000_SK_Boar_LOD0','_001_SK_Boar_LOD0'])
    d=read('work/animal_completion_r1/boarattack/prepare.json');c=d['clips'][0]
    add('boar','Attack',d['scene'],d['rig'],c['review_action'],c['ground_action'],c['first'],c['last'],d['parts'])
    (out/'sources.json').write_text(json.dumps(jobs,indent=2)+'\n',encoding='utf-8')
    bands=[]
    def band(s,clip,start,count,bank,carrier,variant,loop=False):
        assert s+':'+clip in jobs,(s,clip)
        bands.append({'species':s,'clip':clip,'start':start,'phases':count,'bank':bank,'carrier':carrier,'variant':variant,'loop':loop})
    for variant in [0,1]:
      for s,start in [('stag',0),('deer',472),('fawn',944)]:
        young=s=='fawn';walk=8 if young else 16;runstart=start+walk*8;eatstart=runstart+walk*8
        band(s,'Walk',start,walk,'body_deer',44,variant,True);band(s,'Gallop',runstart,walk,'body_deer',44,variant,True)
        band(s,'Eating',eatstart,11,'body_deer',44,variant,True);band(s,'LieDown',eatstart+88,8 if young else 9,'body_deer',44,variant)
        band(s,'LyingIdle',1224 if young else eatstart+160,4,'body_deer',44,variant,True)
      # Native male/female sprites retain their biological age/sex; visual variant
      # swaps adult presentation only, keeping the baby bank a baby.
      adult='deer' if variant==0 else 'stag'
      for b in bands:
        if b['carrier']==44 and b['variant']==variant and b['species']!='fawn':b['species']=adult
      for s,start,num,clip in [('stag',1264,24,'ArrowDeath'),('stag',1456,12,'Death'),('deer',1560,23,'ArrowDeath'),('deer',1744,11,'Death'),('fawn',1840,23,'ArrowDeath'),('fawn',2032,9,'Death')]:band('fawn' if s=='fawn' else adult,clip,start,num,'body_deer',44,variant)
      for s,start,clip in [('fawn',1256,'LyingIdle'),(adult,1552,'Death'),(adult,1832,'Death'),('fawn',2024,'ArrowDeath')]:band(s,clip,start,1,'body_deer',44,variant)
    for s,carrier,variant,bank in [('wolf',87,0,'body_hyena'),('boar',87,2,'body_hyena')]:
      band(s,'Walk',0,16,bank,carrier,variant,True);band(s,'Gallop' if s=='wolf' else 'Run',128,16,bank,carrier,variant,True)
      band(s,'Attack',256,12,bank,carrier,variant);band(s,'Attack',352,16,bank,carrier,variant)
      band(s,'SitDown' if s=='wolf' else 'StandIdle',480,5,bank,carrier,variant)
      band(s,'SittingIdle' if s=='wolf' else 'AlertIdle',520,4,bank,carrier,variant,True)
      band(s,'ArrowDeath',552,26,bank,carrier,variant);band(s,'Death',760,23,bank,carrier,variant)
    for clip,start,count,loop in [('Walk',0,16,True),('Run',128,16,True),('Attack',256,13,False),('Attack',360,15,False),('SitDown',480,4,False),('SittingIdle',512,6,True),('LookAround',560,8,True),('Death',624,16,False),('ArrowDeath',752,24,False)]:
      # The supplied bear uses separate named whole attacks. Resolve its clip names.
      if clip=='Attack':clip=next(n.split(':')[1] for n in jobs if n.startswith('bear:') and 'Attack' in n)
      if clip=='LookAround':clip=next(n.split(':')[1] for n in jobs if n.startswith('bear:') and 'Look' in n)
      band('bear',clip,start,count,'body_lion',45,0,loop)
    renderjobs={}
    for b in bands:
      key=(b['species'],b['clip'],b['phases'],b['loop'])
      renderjobs[key]={**jobs[b['species']+':'+b['clip']], 'phases':b['phases'],'loop':b['loop']}
    ordered=sorted(renderjobs.values(),key=lambda j:(j['species'],j['clip']!='Walk',j['scene'],j['clip']))
    registry=read('docs/assets/landscape_assets.json');inputs=[]
    for asset in registry['assets']:
      if asset['id'] in ['pig_quaternius_r1','boar_personal_review_r1','bear_wildmesh_r1','deer_demo_wildmesh_r1','wolf_demo_wildmesh_r1','quaternius_animals_r1']:inputs.extend(f['path'] for f in asset['files'])
    plan={'version':2,'state':'private author QA; native cadence acceptance pending','jobs':ordered,'bands':bands,'native_heights':{'deer':67,'stag':82,'fawn':50,'wolf':57,'bear':76,'boar':48},'provenance_inputs':inputs,'native_resource_sha256':read('work/animal_export_r2/native/native.json')['source_sha256']}
    (out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    print('FROZEN_SOURCES',len(jobs))
if __name__=='__main__':main()
