"""Native-size animal pilot using the frozen Byzantine troop rendering helpers.

Headless Blender only. Original models/actions are opened read-only and never saved.
"""
from pathlib import Path
import argparse, ast, hashlib, json, math, sys
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from check_asset_provenance import check

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def native_turn(facing):
    if not 0 <= facing < 8: raise ValueError('native facing')
    return math.radians((3-facing)*45)

def read_project_helpers(path, expected_hash):
    assert sha(path)==expected_hash, ('troop helper changed', path)
    tree=ast.parse(path.read_text(encoding='utf-8'))
    wanted={'setup_render','set_view','setup_lights','Camera'}
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in wanted]
    assert {n.name for n in nodes}==wanted
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())

def assign(obj,name):
    obj.animation_data_create(); obj.animation_data.use_nla=False; obj.animation_data.action=bpy.data.actions[name]
    if obj.animation_data.action.slots: obj.animation_data.action_slot=obj.animation_data.action.slots[0]

def world_geometry(parts):
    dg=bpy.context.evaluated_depsgraph_get(); clouds=[]; triangles=[]; count=0
    for o in parts:
        e=o.evaluated_get(dg); mesh=e.to_mesh()
        try:
            v=np.empty(len(mesh.vertices)*3); mesh.vertices.foreach_get('co',v); m=np.array(e.matrix_world)
            clouds.append(v.reshape(-1,3)@m[:3,:3].T+m[:3,3]); mesh.calc_loop_triangles()
            tri=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32); mesh.loop_triangles.foreach_get('vertices',tri)
            triangles.append(tri.reshape(-1,3)+count); count+=len(mesh.vertices)
        finally: e.to_mesh_clear()
    return np.concatenate(clouds),np.concatenate(triangles)

def setup_scene(job, inp, cfg, calibration):
    source=ROOT/job['scene'];assert sha(source)==job['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    for img in bpy.data.images:
        if img.source=='FILE' and not img.packed_file and not Path(bpy.path.abspath(img.filepath)).is_file():
            matches=list((ROOT/'assets_src').rglob(Path(img.filepath.replace('\\','/')).name))
            assert len(matches)==1,(img.name,img.filepath,len(matches))
            img.filepath=str(matches[0]);img.reload()
    for o in bpy.data.objects:
        if o.type in ('LIGHT','CAMERA') or o.name in ('Chest_Arrow','Corpse_Pool') or 'Floor' in o.name or 'Ground' in o.name or o.name.startswith('REVIEW_'):o.hide_render=True
    for name in ('DEFX_Arrow','DEFX_Blood'):
        if name in bpy.data.objects:bpy.data.objects[name].hide_render=not(job['clip']=='ArrowDeath' if name=='DEFX_Arrow' else job['clip'] in ('Death','ArrowDeath'))
    assign(bpy.data.objects[job['rig']],job['action']);assign(bpy.data.objects['CONTACT_ROOT'],job['ground'])
    if job['clip'] in ('Death','ArrowDeath') and 'DEFX_Blood' in bpy.data.objects:
        assign(bpy.data.objects['DEFX_Blood'],'COMPLETE_BLOOD_GROW' if job['species']=='fawn' else 'DEFX_BLOOD_GROW')
    parts=[bpy.data.objects[n] for n in job['parts']] if job['parts'] else [o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and (o.name=='RealisticDeer_BODY' or o.name.startswith('Deer_Antler'))]
    for o in parts:o.hide_render=False
    # One whole-model turntable, no joint/geometry edits. Parent only source roots.
    roots=[o for o in bpy.data.objects if o.parent is None and o.type not in ('LIGHT','CAMERA')]
    tt=bpy.data.objects.new('ANIMAL_SPRITE_TURNTABLE',None);scene.collection.objects.link(tt)
    for o in roots:
        world=o.matrix_world.copy();o.parent=tt;o.matrix_world=world
    # Preserve R2's fixed per-species native pixel density, correct import PPU separately.
    cfg['px_per_m']=128/calibration['ortho']
    setup_render(cfg,cfg['render']['samples']); camera=Camera(cfg);setup_lights(cfg,cfg['lighting']['preset'])
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    assert any(d.use for d in prefs.devices),'OptiX required for bounded headless rendering'
    scene.cycles.device='GPU';scene.cycles.use_light_tree=True;scene.cycles.max_bounces=4
    return scene,tt,camera,parts

def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--species',nargs='+',default=['deer','stag','fawn','wolf','bear']);p.add_argument('--full',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.inputs=a.inputs.resolve();a.out=a.out.resolve();inp=json.loads(a.inputs.read_bytes());a.out.mkdir(parents=True,exist_ok=True)
    for rel,digest in inp['project_inputs'].items():assert sha(ROOT.parent/rel)==digest,rel
    plan_path=ROOT/inp['plan'];assert sha(plan_path)==inp['plan_sha256'];plan=json.loads(plan_path.read_bytes())
    registry=json.loads((ROOT/'docs/assets/landscape_assets.json').read_bytes())
    provenance=check({'input_sha256':{path:sha(ROOT/path) for path in plan['provenance_inputs']}},registry)
    read_project_helpers(ROOT.parent/inp['troop_renderer'],inp['project_inputs'][inp['troop_renderer']])
    records=[]
    for species in a.species:
        jobs=[j for j in plan['jobs'] if j['species']==species and (a.full or j['clip']=='Walk')]
        if not a.full:jobs=jobs[:1]
        for j in jobs:
            cfg=json.loads(json.dumps(inp['config']));sc,tt,cam,parts=setup_scene(j,inp,cfg,inp['calibrations'][species])
            for facing in range(8):
                tt.rotation_euler.z=native_turn(facing)
                phases=list(range(j['phases'])) if a.full or facing==1 else [0]
                for k in phases:
                    f=j['first']+(j['last']-j['first'])*(k/j['phases'] if j.get('loop') else k/max(1,j['phases']-1)) if j['phases']>1 else (j['last'] if j['clip'] in ('Death','ArrowDeath') else j['first'])
                    sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
                    key=f'{species}_{j["clip"]}_{j["phases"]}_d{facing}_p{k:03}';image=a.out/(key+'.png')
                    pts,tris=world_geometry(parts);sheared=pts.copy();z=pts[:,2]-cfg['ground_z'];sheared[:,0]+=cfg['shadow']['shear'][0]*z;sheared[:,1]+=cfg['shadow']['shear'][1]*z;sheared[:,2]=cfg['ground_z']
                    shadow=cam.to_px(sheared);np.savez_compressed(a.out/(key+'.shadow.npz'),pts=shadow.astype(np.float32),tris=tris)
                    # Failed/cached pixels must not be silently reused with revised recipes.
                    assert not image.exists(),('output already exists',image)
                    sc.render.filepath=str(image);bpy.ops.render.render(write_still=True)
                    records.append({'species':species,'clip':j['clip'],'phase':k,'phases':j['phases'],'facing':facing,'source_frame':f,'source_scene_sha256':j['sha256'],'image':image.name,'sha256':sha(image),'shadow':key+'.shadow.npz','shadow_sha256':sha(a.out/(key+'.shadow.npz')),'anchor':[cfg['canvas']['pivot_px'][0],cfg['canvas']['height']-cfg['canvas']['pivot_px'][1]],'px_per_m':cfg['px_per_m'],'turntable_deg':math.degrees(tt.rotation_euler.z),'camera':cam.info()})
                print('ANIMAL_R4',species,j['clip'],facing,len(phases),flush=True)
    result={'state':'PROPOSED pilot' if not a.full else 'RENDERED author QA pending','inputs_sha256':sha(a.inputs),'renderer_sha256':sha(Path(__file__)),'rows':records,'provenance':provenance,'config':inp['config'],'full':a.full}
    (a.out/'render.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print('ANIMAL_R4_COMPLETE',len(records),flush=True)

if __name__=='__main__':main()
