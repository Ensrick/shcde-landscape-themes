"""Independent reopened-scene geometry/pose/provenance checks for the oak."""
from pathlib import Path
import hashlib,json,sys,math
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
from kermes_oak_mesh import coords
OUT=ROOT/'work/kermes_oak_r1';r=json.loads((OUT/'manifest.json').read_text())
assert hashlib.sha256((OUT/'lifecycle.blend').read_bytes()).hexdigest()==r['scene_sha256']
provenance=check(r)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'lifecycle.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;stages=('sapling','young','medium','mature');records=[];previous=None
for f in range(1,26):
    sc.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();points={};wind=[];fall=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or o.get('growth_stage') not in stages:continue
        evaluated=o.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(evaluated,depsgraph=dg);mesh.transform(o.matrix_world)
        a=coords(mesh.vertices);assert len(a) and np.isfinite(a).all(),o.name
        mode=o.get('tree_mode');minimum=float(a[:,2].min())
        if mode=='standing':
            assert minimum>=-.003,(o.name,f,minimum);points[o.name]=a;wind.append(minimum)
            basis=coords(o.data.shape_keys.key_blocks['Basis'].data)
            assert len(a)==len(basis),(o.name,'wind changes topology')
        if mode=='fall':assert minimum>=-.001,(o.name,f,minimum);fall.append(minimum)
        if mode=='stump':assert minimum>=-.003,(o.name,f,minimum)
        bpy.data.meshes.remove(mesh)
    movement=max(float(np.linalg.norm(points[k]-previous[k],axis=1).max()) for k in points) if previous else 0
    records.append({'pose':f,'standing_min_z':min(wind),'fall_min_z':min(fall),'standing_max_step_m':movement});previous=points
for stage,info in r['stages'].items():
    o=bpy.data.objects[stage+'_CUT_HINGE'];sc.frame_set(24);assert abs(math.degrees(o.rotation_axis_angle[0])-82)<.01
    assert any(m.name.startswith('EXPOSED_WOOD') for obj in bpy.data.objects if obj.type=='MESH' and obj.get('growth_stage')==stage and obj.get('tree_mode')=='stump' for m in obj.data.materials)
proof={'pass':True,'scene_sha256':r['scene_sha256'],'provenance':provenance,'poses_checked':25,'records':records,
       'note':'Independent evaluated vertices at all native wind/fall poses, not proof of live placement/render binding or artistic acceptance.'}
(OUT/'scene_checks.json').write_text(json.dumps(proof,indent=2)+'\n');print('OAK_SCENE_CHECKS_OK',25,flush=True)
