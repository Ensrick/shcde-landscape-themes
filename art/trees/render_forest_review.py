"""Four-angle/four-age native-pose review and foliage-coverage AOVs, headlessly."""
from pathlib import Path
import argparse,json,math,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--tree',required=True);p.add_argument('--pilot',action='store_true');p.add_argument('--verify-pose',action='store_true');p.add_argument('--round',default='forest_r1');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
source=HERE/f'candidates/{a.round}/{a.tree}'
manifest=json.loads((source/'manifest.json').read_text());out=HERE/f'review/{a.round}/{a.tree}/_frames';out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source/'lifecycle.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene;sc.render.resolution_x=2048;sc.render.resolution_y=768;sc.render.resolution_percentage=100
sc.camera.data.sensor_fit='HORIZONTAL';sc.camera.data.ortho_scale=45.25
sc.cycles.samples=32 if a.tree.startswith('cypress') else 16;sc.cycles.use_animated_seed=False;sc.cycles.seed=0
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=typ;prefs.get_devices()
        if any(d.type==typ for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==typ
            sc.cycles.device='GPU'
            if typ=='OPTIX':sc.cycles.denoiser='OPTIX'
            break
    except Exception:pass
# A material-authored coverage pass, not a mask hand-painted over the sprites.
view=bpy.context.view_layer;aov=view.aovs.add();aov.name='LEAF_COVERAGE';aov.type='COLOR'
for m in bpy.data.materials:
    if not m.use_nodes:continue
    node=m.node_tree.nodes.new('ShaderNodeOutputAOV');node.name='LEAF_COVERAGE';node.aov_name='LEAF_COVERAGE'
    leaf=('Leaf' in m.name or 'FOLIAGE' in m.name) and 'WITHERED' not in m.name
    node.inputs['Color'].default_value=(1,1,1,1) if leaf else (0,0,0,1)
sc.use_nodes=True;n=sc.node_tree.nodes;n.clear();l=sc.node_tree.links
rl=n.new('CompositorNodeRLayers');output=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],output.inputs['Image'])
mask=n.new('CompositorNodeSetAlpha');l.new(rl.outputs['LEAF_COVERAGE'],mask.inputs['Image']);l.new(rl.outputs['Alpha'],mask.inputs['Alpha'])
save=n.new('CompositorNodeOutputFile');save.base_path=str(out);save.format.file_format='PNG';save.format.color_mode='RGBA';save.format.color_depth='8'
l.new(mask.outputs['Image'],save.inputs[0])
stages=('sapling','young','medium','mature');groups={}
# Rendering reevaluates active actions at the scene frame. Cache their samples,
# then disable the action bindings in this render-only session. This lets each
# age use its native pose without silently snapping back during render.
object_curves=[];key_curves=[];seen_keys=set()
for o in bpy.data.objects:
    stage=o.get('growth_stage')
    if stage not in stages:continue
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            object_curves.append((o,stage,fc.data_path,fc.array_index,[fc.evaluate(f) for f in range(1,26)]))
        o.animation_data_clear()
    keys=o.data.shape_keys if o.type=='MESH' else None
    if keys and keys.as_pointer() not in seen_keys:
        seen_keys.add(keys.as_pointer())
        if keys.animation_data and keys.animation_data.action:
            for fc in keys.animation_data.action.fcurves:
                key_curves.append((keys,stage,fc.data_path.split('"')[1],[fc.evaluate(f) for f in range(1,26)]))
            keys.animation_data_clear()
for stage in stages:
    group=bpy.data.objects.new(stage+'_REVIEW_OFFSET',None);sc.collection.objects.link(group);groups[stage]=group
    for o in list(bpy.data.objects):
        if (o.get('growth_stage')==stage or o.name==stage+'_ROOT_GROUND') and not o.parent and o!=group:o.parent=group
# Local fills must follow each age's layout offset, without illuminating the
# neighbouring age. Otherwise the four-column batch does not match single-tree
# review lighting. Sun/world remain global; this operates only in this session.
for lamp in [o for o in list(bpy.data.objects) if o.type=='LIGHT' and o.get('tree_local_fill')]:
    for stage in stages:
        copy=lamp.copy();copy.data=lamp.data.copy();sc.collection.objects.link(copy)
        copy.name=lamp.name+'_'+stage;copy.parent=groups[stage]
        receivers=bpy.data.collections.new(copy.name+'_receivers')
        for obj in bpy.data.objects:
            if obj.type=='MESH' and obj.get('growth_stage')==stage:receivers.objects.link(obj)
        copy.light_linking.receiver_collection=receivers
        copy.light_linking.blocker_collection=receivers
    bpy.data.objects.remove(lamp,do_unlink=True)
def setup(az,modes,poses):
    sc.camera.rotation_euler=(math.radians(60),0,math.radians(az));right=sc.camera.rotation_euler.to_quaternion()@Vector((1,0,0))
    for i,stage in enumerate(stages):groups[stage].location=right*((i-1.5)*45.25/4)
    cut=any(m not in ('standing','withered') for m in modes.values())
    fall_center=max(0,manifest['stages']['mature']['height_m']*.5-.5)
    target=Vector((0,0,4))+(Vector((1,1,0)).normalized()*fall_center if cut else Vector((0,0,0)))
    sc.camera.location=target+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,35))
    sc.frame_set(13)
    for stage in stages:
        f=poses[stage]
        for o in bpy.data.objects:
            if o.get('growth_stage')!=stage:continue
            if o.type=='MESH':
                mode=modes[stage];typ=o.get('tree_mode');visible=typ==mode or (mode not in ('standing','withered') and typ=='stump')
                o.hide_render=not visible;o.hide_set(not visible)
    for obj,stage,path,index,values in object_curves:
        if path=='rotation_axis_angle':obj.rotation_axis_angle[index]=values[poses[stage]-1]
    for keys,stage,name,values in key_curves:keys.key_blocks[name].value=values[poses[stage]-1]
    bpy.context.view_layer.update()
metadata={}
def render(name,az,modes,poses):
    setup(az,modes,poses)
    roots={}
    for i,stage in enumerate(stages):
        point=world_to_camera_view(sc,sc.camera,groups[stage].matrix_world.translation)
        roots[stage]=[float(point.x*2048-i*512),float((1-point.y)*768)]
    metadata[name]={'azimuth':az,'modes':modes,'poses':poses,'roots_in_512px_cell':roots}
    if (out/name).exists() and (out/(Path(name).stem+'_leaf.png')).exists():print('REUSE',a.tree,name,flush=True);return
    sc.render.filepath=str(out/name);save.file_slots[0].path=Path(name).stem+'_leaf_'
    bpy.ops.render.render(write_still=True)
    for obj,stage,path,index,values in object_curves:
        if path=='rotation_axis_angle':assert abs(obj.rotation_axis_angle[index]-values[poses[stage]-1])<1e-5,'Render changed fall pose'
    for keys,stage,key_name,values in key_curves:assert abs(keys.key_blocks[key_name].value-values[poses[stage]-1])<1e-5,'Render changed wind/contact pose'
    produced=out/(Path(name).stem+'_leaf_'+f'{sc.frame_current:04d}.png')
    produced.replace(out/(Path(name).stem+'_leaf.png'))
    print('FOREST_FRAME',a.tree,name,flush=True)
def identical(value):return {s:value for s in stages}
angles=(45,135,225,315)
if a.verify_pose:
    for az in (45,225):render(f'wind_a{az}_13.png',az,identical('standing'),identical(13))
    (out.parent/'pilot_lighting_metadata.json').write_text(json.dumps(metadata,indent=2))
    print('FOREST_LIGHTING_PILOT_DONE',a.tree,flush=True)
    raise SystemExit(0)
for az in angles:
    for f in ((1,13,25) if a.pilot else range(1,26)):
        render(f'wind_a{az}_{f:02d}.png',az,identical('standing'),identical(f))
    falls=[1,7,10,13,16,18,20,24]
    for step in ((0,4,7) if a.pilot else range(8)):
        poses=identical(falls[step]);poses['sapling']=[1,1,9,13,17,20,24,24][step]
        render(f'fall_a{az}_{step:02d}.png',az,identical('fall'),poses)
    # All ages progress through their own full native resource sequence; smaller
    # trees intentionally repeat holds once their fewer states are exhausted.
    for step in ((0,4,8) if a.pilot else range(9)):
        modes={}
        for stage in stages:
            entries=manifest['stages'][stage]['harvest'];entry=entries[round(step*(len(entries)-1)/8)]
            modes[stage]=entry['kind'] if entry['kind'] in ('fall','stump') else entry['mode']
        render(f'harvest_a{az}_{step:02d}.png',az,modes,identical(24))
    render(f'helpers_a{az}.png',az,identical('withered'),identical(13))
(out.parent/'render_metadata.json').write_text(json.dumps({'tree':a.tree,'scene_sha256':manifest['scene_sha256'],'pixels_per_blender_metre':2048/45.25,'native_pixels_per_unity_unit':64,'frames':metadata},indent=2),encoding='utf-8')
print('FOREST_RENDER_DONE',a.tree,flush=True)
