"""Matched Cycles lifecycle preview, all four native facings and growth stages."""
from pathlib import Path
import argparse,json,hashlib,math,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/kermes_oak_r1'
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
manifest=json.loads((OUT/'manifest.json').read_text());assert hashlib.sha256((OUT/'lifecycle.blend').read_bytes()).hexdigest()==manifest['scene_sha256']
recipe_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
RAW=OUT/'review'/hashlib.sha256((manifest['scene_sha256']+recipe_sha).encode()).hexdigest()[:12]/'_frames';RAW.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'lifecycle.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;sc.render.resolution_x=2048;sc.render.resolution_y=768;sc.render.resolution_percentage=100
sc.camera.data.sensor_fit='HORIZONTAL';sc.camera.data.ortho_scale=45.25;sc.cycles.samples=8 if a.pilot else 16
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True;sc.cycles.use_denoising=False
# Prefer the installed GPU only when a supported device actually exists.
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA','HIP'):
    try:
        prefs.compute_device_type=typ;prefs.get_devices()
        if any(d.type==typ for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==typ
            sc.cycles.device='GPU';break
    except Exception:pass
stages=('sapling','young','medium','mature');groups={};curves=[];seen=set()
def fcurves(data):
    if not data.animation_data or not data.animation_data.action:return []
    result=[]
    for layer in data.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:result.extend(bag.fcurves)
    return result
for o in bpy.data.objects:
    stage=o.get('growth_stage')
    if stage not in stages:continue
    for fc in fcurves(o):curves.append((o,stage,fc.data_path,fc.array_index,[fc.evaluate(f) for f in range(1,26)]))
    o.animation_data_clear()
    keys=o.data.shape_keys if o.type=='MESH' else None
    if keys and keys.as_pointer() not in seen:
        seen.add(keys.as_pointer())
        for fc in fcurves(keys):curves.append((keys,stage,fc.data_path,fc.array_index,[fc.evaluate(f) for f in range(1,26)]))
        keys.animation_data_clear()
for stage in stages:
    group=bpy.data.objects.new(stage+'_REVIEW_OFFSET',None);sc.collection.objects.link(group);groups[stage]=group
    for o in list(bpy.data.objects):
        if o.get('growth_stage')==stage and not o.parent and o!=group:o.parent=group
for lamp in [o for o in list(bpy.data.objects) if o.type=='LIGHT' and o.get('tree_local_fill')]:
    for stage in stages:
        copy=lamp.copy();copy.data=lamp.data.copy();sc.collection.objects.link(copy);copy.parent=groups[stage]
        receivers=bpy.data.collections.new(copy.name+'_'+stage+'_receivers')
        for obj in bpy.data.objects:
            if obj.type=='MESH' and obj.get('growth_stage')==stage:receivers.objects.link(obj)
        copy.light_linking.receiver_collection=receivers;copy.light_linking.blocker_collection=receivers
    bpy.data.objects.remove(lamp,do_unlink=True)
metadata={}
def render(name,az,modes,poses):
    sc.camera.rotation_euler=(math.radians(60),0,math.radians(az));right=sc.camera.rotation_euler.to_quaternion()@Vector((1,0,0))
    for i,stage in enumerate(stages):groups[stage].location=right*((i-1.5)*45.25/4)
    target=Vector((0,0,3.1))
    sc.camera.location=target+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,50))
    for o in bpy.data.objects:
        if o.type=='MESH':
            mode=modes[o['growth_stage']];typ=o.get('tree_mode')
            o.hide_render=not(typ==mode or (mode not in ('standing','withered') and typ=='stump'))
    for data,stage,path,index,values in curves:
        value=values[poses[stage]-1]
        if path=='rotation_axis_angle':data.rotation_axis_angle[index]=value
        else:data.key_blocks[path.split('"')[1]].value=value
    bpy.context.view_layer.update()
    # Centre each visible geometry envelope in its own review column. This
    # affects only the review layout; the saved projected root is the sprite pivot.
    # A fixed fall offset clips either the upright first pose or the lying last.
    dg=bpy.context.evaluated_depsgraph_get()
    for stage in stages:
        values=[groups[stage].matrix_world.translation.dot(right)]
        for o in bpy.data.objects:
            if o.type=='MESH' and o.get('growth_stage')==stage and not o.hide_render:
                evaluated=o.evaluated_get(dg)
                values.extend((evaluated.matrix_world@Vector(c)).dot(right) for c in evaluated.bound_box)
        local_center=(min(values)+max(values))*.5-groups[stage].location.dot(right)
        groups[stage].location-=right*local_center
    bpy.context.view_layer.update();roots={}
    for i,stage in enumerate(stages):
        point=world_to_camera_view(sc,sc.camera,groups[stage].matrix_world.translation);roots[stage]=[float(point.x*2048-i*512),float((1-point.y)*768)]
    metadata[name]={'azimuth':az,'modes':modes,'poses':poses,'roots_in_512px_cell':roots}
    target=RAW/name
    if not target.exists():sc.render.filepath=str(target);bpy.ops.render.render(write_still=True)
    for data,stage,path,index,values in curves:
        actual=data.rotation_axis_angle[index] if path=='rotation_axis_angle' else data.key_blocks[path.split('"')[1]].value
        assert abs(actual-values[poses[stage]-1])<1e-5,'Render action reset'
    print('OAK_FRAME',name,flush=True)
same=lambda x:{s:x for s in stages}
for az in (45,135,225,315):
    for f in ((1,13,25) if a.pilot else range(1,26)):render(f'wind_a{az}_{f:02d}.png',az,same('standing'),same(f))
    for step in ((0,4,7) if a.pilot else range(8)):
        poses=same([1,7,10,13,16,18,20,24][step]);poses['sapling']=[1,1,9,13,17,20,24,24][step]
        render(f'fall_a{az}_{step:02d}.png',az,same('fall'),poses)
    for step in ((0,4,8) if a.pilot else range(9)):
        modes={}
        for stage in stages:
            entries=manifest['stages'][stage]['harvest'];entry=entries[round(step*(len(entries)-1)/8)];modes[stage]=entry['kind'] if entry['kind'] in ('fall','stump') else entry['mode']
        render(f'harvest_a{az}_{step:02d}.png',az,modes,same(24))
    render(f'helpers_a{az}.png',az,same('withered'),same(13))
record={'scene_sha256':manifest['scene_sha256'],'render_recipe_sha256':recipe_sha,'renderer':'Cycles','pilot':a.pilot,'raw_directory':RAW.relative_to(ROOT).as_posix(),'pixels_per_m':2048/45.25,'frames':metadata}
(OUT/'review'/('pilot_metadata.json' if a.pilot else 'render_metadata.json')).write_text(json.dumps(record,indent=2)+'\n')
print('OAK_RENDER_DONE',len(metadata),flush=True)
