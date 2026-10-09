"""Read-only anatomy and action inventory of protected deer/stag scenes."""
from pathlib import Path
import bpy,json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
check({'input_sha256':{'tools/inspect_deer_rest_r1.py':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}})
out=ROOT/'work/deer_rest_r1';out.mkdir(parents=True,exist_ok=True)
records=[]
for animal,scene in [('deer','work/deer_demo_fit_r1/deer_fit_r1.blend'),('stag','work/stag_corpse_r2/stag_corpse_r2.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/scene),load_ui=False,use_scripts=False)
 rig=bpy.data.objects['RealisticDeer_TARGET'];root=bpy.data.objects['CONTACT_ROOT']
 rig.animation_data.action=bpy.data.actions['QT_TRANSFER_Idle'];rig.animation_data.action_slot=rig.animation_data.action.slots[0]
 root.animation_data.action=bpy.data.actions['GROUND_Idle'];root.animation_data.action_slot=root.animation_data.action.slots[0]
 bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
 bones=[{'name':p.name,'parent':p.parent.name if p.parent else None,'head':list(rig.matrix_world@p.head),'tail':list(rig.matrix_world@p.tail),'length':p.bone.length*rig.matrix_world.to_scale().x} for p in rig.pose.bones]
 meshes=[{'name':o.name,'visible':not o.hide_render,'vertices':len(o.data.vertices),'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'bone':o.parent_bone} for o in bpy.data.objects if o.type=='MESH']
 records.append({'animal':animal,'scene':scene,'sha256':hashlib.sha256((ROOT/scene).read_bytes()).hexdigest(),'world':list(map(list,rig.matrix_world)),'bones':bones,'meshes':meshes,'actions':[{'name':a.name,'frames':list(a.frame_range)} for a in bpy.data.actions]})
(out/'anatomy_r1.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print('DEER_ANATOMY',[(r['animal'],len(r['bones']),len(r['actions'])) for r in records])
