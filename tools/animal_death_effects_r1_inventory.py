"""Read-only inventory of the five preserved death source scenes."""
from pathlib import Path
import bpy, json, hashlib, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_asset_provenance import check
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
check({'input_sha256': {Path(__file__).relative_to(ROOT).as_posix(): sha(Path(__file__))}})
sources = {
 'wolf': ('work/wolf_rest_r16/wolf_rest_r16.blend','NATIVE_DeathComplete','GROUND_DeathComplete','Chest'),
 'deer': ('work/deer_rest_r4/deer_rest_r4.blend','QT_TRANSFER_Death','GROUND_Death','Chest'),
 'stag': ('work/stag_rest_r4/stag_rest_r4.blend','QT_TRANSFER_Death','GROUND_Death','Chest'),
 'bear': ('work/animal_native_actions_r2/bear_native_actions_r2.blend','REVIEW_DeathSource','REVIEW_GROUND_DeathSource','RigChest'),
 'boar': ('work/animal_native_actions_r2/boar_death_probe_r3/boar_pig_death_probe.blend','PROBE_PIG_DEATH_COMPLETE','PROBE_PIG_DEATH_CONTACT','Spine1'),
}
rows=[]
for animal,(file,body,ground,chest) in sources.items():
 src=ROOT/file
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
 rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
 rig=next((o for o in rigs if 'TARGET' in o.name),rigs[0])
 r={'animal':animal,'scene':file,'scene_sha256':sha(src),'rig':rig.name,'fps':sc.render.fps/sc.render.fps_base,
    'body_action':body,'ground_action':ground,'range':list(bpy.data.actions[body].frame_range),
    'bones':[{'name':b.name,'parent':b.parent.name if b.parent else None,'head':list(b.head_local),'tail':list(b.tail_local)} for b in rig.data.bones],
    'objects':[{'name':o.name,'type':o.type,'hide':o.hide_render,'parent':o.parent.name if o.parent else None,'scale':list(o.scale),
      'vertices':len(o.data.vertices) if o.type=='MESH' else None,'materials':[m.name for m in o.data.materials if m] if o.type=='MESH' else [],
      'modifiers':[(m.name,m.type,m.object.name if m.type=='ARMATURE' and m.object else None) for m in o.modifiers]} for o in bpy.data.objects],
    'materials':[{'name':m.name,'nodes':[(n.name,n.type,n.image.name if n.type=='TEX_IMAGE' and n.image else None) for n in m.node_tree.nodes],
      'links':[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links]} for m in bpy.data.materials if m.use_nodes]}
 rows.append(r)
 print('INVENTORY',animal,r['rig'],r['range'],r['fps'],flush=True)
out=ROOT/'work/animal_death_effects_r1';out.mkdir(parents=True,exist_ok=True)
(out/'inventory.json').write_bytes((json.dumps({'animals':rows},indent=2)+'\n').encode())
