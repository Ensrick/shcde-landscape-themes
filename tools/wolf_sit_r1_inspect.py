"""Read-only original evaluated skin landmarks and floor-correction attribution."""
from pathlib import Path
import bpy,json,sys,hashlib,argparse
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'));from check_asset_provenance import check
p=argparse.ArgumentParser();p.add_argument('--scene',default='work/wolf_sit_r1');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);base=ROOT/a.scene;rec=json.loads((base/'prepare.json').read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():sha(Path(__file__))}});src=ROOT/rec['scene'];assert sha(src)==rec['scene_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);t=bpy.data.objects['RealisticWolf_TARGET'];root=bpy.data.objects['CONTACT_ROOT'];body=bpy.data.objects['RealisticWolf_MESH'];sc=bpy.context.scene
def action(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
rows=[]
for clip in ('SitDown','SittingIdle','SitRise'):
 action(t,bpy.data.actions['NATIVE_'+clip]);action(root,bpy.data.actions['GROUND_'+clip]);f0,f1=t.animation_data.action.frame_range
 for u in (0,.25,.5,.75,1):
  f=f0+(f1-f0)*u;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get());xyz=[ev.matrix_world@v.co for v in ev.data.vertices];indices=sorted(range(len(xyz)),key=lambda i:xyz[i].z)[:10];rows.append({'clip':clip,'frame':f,'root':list(root.location),'lowest_skin':[{'vertex':i,'world':list(xyz[i]),'groups':[(body.vertex_groups[g.group].name,g.weight) for g in body.data.vertices[i].groups]} for i in indices],'bones':{p.name:{'head':list(t.matrix_world@p.head),'tail':list(t.matrix_world@p.tail)} for p in t.pose.bones if p.name in ('Pelvis','Chest','Head','Tail1','Tail2','Tail3','LegFL1','LegFL2','LegFL3','LegFLAnkle','LegBL1','LegBL2','LegBL3','LegBLAnkle')}})
(base/'landmarks.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8');print('LANDMARKS',len(rows))
