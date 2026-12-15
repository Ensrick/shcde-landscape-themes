"""Save separate lifecycle scenes with the reviewed R7 lighting. Preserve R3."""
from pathlib import Path
import hashlib,json,sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
recipe_path=ROOT/'art/terrain/review/contrast_r7/tree_lighting_recipe.json'
recipe=json.loads(recipe_path.read_text())['recipe']
trees=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['pine01','pine02','pine03','cypress01','cypress02','cypress03']

def material_digest():
    data=[]
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nodes=[]
        for n in m.node_tree.nodes:
            inputs=[]
            for s in n.inputs:
                if not hasattr(s,'default_value'):continue
                v=s.default_value
                try:v=list(v)
                except TypeError:pass
                inputs.append((s.name,v))
            nodes.append((n.name,n.bl_idname,inputs))
        data.append((m.name,nodes,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links]))
    return hashlib.sha256(json.dumps(data,sort_keys=True,default=str).encode()).hexdigest()

for tree in trees:
    source=HERE/f'candidates/forest_r3/{tree}'
    target=HERE/f'candidates/forest_r7/{tree}'
    manifest=json.loads((source/'manifest.json').read_text())
    source_hash=hashlib.sha256((source/'lifecycle.blend').read_bytes()).hexdigest()
    assert source_hash==manifest['scene_sha256']
    if (target/'manifest.json').exists():
        old=json.loads((target/'manifest.json').read_text())
        assert old['lighting_recipe']==recipe and old['prior_scene_sha256']==source_hash
        assert hashlib.sha256((target/'lifecycle.blend').read_bytes()).hexdigest()==old['scene_sha256']
        print('FOREST_R7_REUSE',tree,flush=True);continue
    assert not (target/'lifecycle.blend').exists(),'Unrecorded target scene; inspect before overwriting'
    target.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source/'lifecycle.blend'),load_ui=False,use_scripts=False)
    digest=material_digest();sc=bpy.context.scene
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.data.energy=recipe['sun_energy']
    for n in sc.world.node_tree.nodes:
        if n.type=='BACKGROUND':n.inputs['Strength'].default_value*=recipe['world_strength_multiplier']
    for spec in recipe['fills']:
        data=bpy.data.lights.new('R7_'+spec['name'],'AREA')
        data.energy=spec['energy'];data.shape='DISK';data.size=spec['size']
        obj=bpy.data.objects.new(data.name,data);sc.collection.objects.link(obj)
        obj.location=spec['position'];obj.rotation_euler=(Vector((0,0,4))-obj.location).to_track_quat('-Z','Y').to_euler()
        obj['tree_local_fill']=True
    assert material_digest()==digest,'Relighting changed a material'
    sc.frame_set(13);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target/'lifecycle.blend'),compress=True)
    manifest.update(prior_scene_sha256=source_hash,scene_sha256=hashlib.sha256((target/'lifecycle.blend').read_bytes()).hexdigest(),
        lighting_recipe=recipe,lighting_round='contrast_r7',material_digest=digest,
        status='R7 approved for in-game preview: brighter lighting/contrast; geometry and materials unchanged')
    (target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    assert hashlib.sha256((source/'lifecycle.blend').read_bytes()).hexdigest()==source_hash
    print('FOREST_R7_READY',tree,flush=True)
