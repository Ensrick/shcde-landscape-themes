"""Read-only forelimb joint/polarity diagnostic; original scenes are never saved."""
from pathlib import Path
import json, sys, hashlib
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
check({'input_sha256':{Path(__file__).relative_to(ROOT).as_posix():hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
def assign(o,a):
 o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
 if a and a.slots:o.animation_data.action_slot=a.slots[0]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'work/deer_demo_fit_r1/deer_fit_r1.blend'),load_ui=False,use_scripts=False)
t=bpy.data.objects['RealisticDeer_TARGET'];s=bpy.data.objects['QuaterniusDeer_SOURCE'];r=bpy.data.objects['CONTACT_ROOT'];s.hide_set(False);sc=bpy.context.scene
data={'source_bones':[{ 'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(s.matrix_world@b.head_local),'tail':list(s.matrix_world@b.tail_local)} for b in s.data.bones if 'Front' in b.name or b.name.startswith('FF.')], 'target_bones':[{'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(t.matrix_world@b.head_local),'tail':list(t.matrix_world@b.tail_local)} for b in t.data.bones if 'LegF' in b.name], 'clips':[]}
for clip,frames in [('Idle',[79,80,80.25,80.5,80.75,81,82,83,84,84.25,84.5,84.75,85,86,87,88]),('Walk',[12,13,14,14.25,14.5,14.75,15,16,17])]:
 assign(t,bpy.data.actions['QT_TRANSFER_'+clip]);assign(r,bpy.data.actions['GROUND_'+clip]);assign(s,bpy.data.actions['AnimalArmature|'+clip]);rows=[]
 for f in frames:
  sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  rows.append({'frame':f,'target':{p.name:{'head':list(t.matrix_world@p.head),'tail':list(t.matrix_world@p.tail),'local_q':list(p.rotation_quaternion),'world_q':list((t.matrix_world@p.matrix).to_quaternion())} for p in t.pose.bones if p.name.startswith('LegFL')},'source':{p.name:{'head':list(s.matrix_world@p.head),'tail':list(s.matrix_world@p.tail)} for p in s.pose.bones if ('Front' in p.name or p.name.startswith('FF.')) and p.name.endswith('.L')}})
 data['clips'].append({'clip':clip,'samples':rows})
out=ROOT/'work/deer_leg_timing_r1/joints.json';assert not out.exists();out.write_bytes((json.dumps(data,indent=2)+'\n').encode())
