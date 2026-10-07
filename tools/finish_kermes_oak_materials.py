"""Same lighting and geometry; tone donor leaves for a compact evergreen oak."""
from pathlib import Path
import hashlib,json,shutil,sys
import bpy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/kermes_oak_r1'
p=OUT/'manifest.json';record=json.loads(p.read_text());scene=OUT/'lifecycle.blend'
assert hashlib.sha256(scene.read_bytes()).hexdigest()==record['scene_sha256']
assert not record.get('material_finish'),'Already applied'
shutil.copy2(scene,OUT/'lifecycle_before_materials.blend');shutil.copy2(p,OUT/'manifest_before_materials.json')
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
for m in bpy.data.materials:
    if not m.use_nodes:continue
    for node in m.node_tree.nodes:
        if node.type=='MIX_RGB' and node.blend_type=='MULTIPLY' and 'foliage' in m.name.lower():
            node.inputs[0].default_value=.85;node.inputs[2].default_value=(.36,.56,.33,1)
record['material_finish']={'leaf_multiply':{'strength':.85,'linear_rgb':[.36,.56,.33]},'geometry_animation_light_preserved':True,'before_scene_sha256':record['scene_sha256']}
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(scene),compress=True)
record['scene_sha256']=hashlib.sha256(scene.read_bytes()).hexdigest();script=Path(__file__);record['input_sha256'][script.relative_to(ROOT).as_posix()]=hashlib.sha256(script.read_bytes()).hexdigest()
p.write_text(json.dumps(record,indent=2)+'\n');print('OAK_MATERIAL_FINISHED',record['scene_sha256'])
