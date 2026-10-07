"""Build a complete separate oak candidate from verified Jagobo source geometry.

Usage: blender -b -t 2 --python tools/build_kermes_oak.py
Native wind walks out and back through 25 poses: sample a source excursion,
not a complete loop which would reverse twice under the game's table.
"""
from pathlib import Path
import hashlib,json,math,sys
import bpy
import numpy as np
from mathutils import Vector,Matrix,Quaternion
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
from kermes_oak_mesh import coords,base_mesh,clip,keep_rooted_stem,wood_material,remove_upper_leaf_clusters
OUT=ROOT/'work/kermes_oak_r1'; OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'assets_src/animated_oak_trees'
inputs={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.rglob('*') if p.is_file()}
for name in ('build_kermes_oak.py','kermes_oak_mesh.py'):
    p=ROOT/'tools'/name;inputs[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
gate=check({'input_sha256':inputs})
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE/'source/AnimatedOak.glb'))
sc=bpy.context.scene
donors=[bpy.data.objects['Mesh_0'],bpy.data.objects['Mesh_1']]
samples=[]
for frame in np.linspace(0,133,25):
    sc.frame_set(int(frame),subframe=float(frame-int(frame)));bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();pair=[]
    for obj in donors:
        evaluated=obj.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=dg)
        mesh.transform(obj.matrix_world);pair.append((mesh,coords(mesh.vertices)))
    samples.append(pair)
neutral=samples[0]
bark=neutral[0][1];low=bark[bark[:,2]<2];origin=np.array([np.median(low[:,0]),np.median(low[:,1]),bark[:,2].min()])
source_height=max(p[:,2].max() for _,p in neutral)-origin[2]
# Broad, compact Mediterranean crown. The source leaf atlas remains identifiable
# generic oak foliage: species-level leaf-detail fidelity is an author review item.
factor=6.4/source_height;scale=np.array([factor*.82,factor*.82,factor])
poses=[[((p-origin)*scale).astype(np.float32) for _,p in pair] for pair in samples]
templates=[m for m,_ in neutral]
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
for mesh,_ in [item for pair in samples[1:] for item in pair]:bpy.data.meshes.remove(mesh)
for m in list(bpy.data.materials):
    if not m.use_nodes:continue
    for shader in [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
        if 'foliage' in m.name.lower():
            n=m.node_tree.nodes;l=m.node_tree.links;inp=shader.inputs['Base Color']
            original=inp.links[0].from_socket if inp.is_linked else None
            tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.55
            tint.inputs[2].default_value=(.50,.74,.49,1)
            if original:l.new(original,tint.inputs[1])
            l.new(tint.outputs[0],inp)
            shader.inputs['Roughness'].default_value=.38
            shader.inputs['Coat Weight'].default_value=.10;shader.inputs['Coat Roughness'].default_value=.35
            shader.inputs['Subsurface Weight'].default_value=.035
        else:shader.inputs['Roughness'].default_value=.86
stages=('sapling','young','medium','mature')
for stage,h,w in zip(stages,(.38,.60,.80,1),(.42,.62,.82,1)):
    for index,template in enumerate(templates):
        mesh=template.copy();o=bpy.data.objects.new(stage+('_TRUNK_BRANCHES' if index==0 else '_LEAVES'),mesh);sc.collection.objects.link(o)
        o['growth_stage']=stage;o['role']='TRUNK_BRANCHES' if index==0 else 'LEAVES';o['tree_mode']='standing'
        growth=np.array([w,w,h]);basis=poses[0][index]*growth;mesh.vertices.foreach_set('co',basis.ravel());mesh.update();o.shape_key_add(name='Basis')
        for i in range(1,25):
            key=o.shape_key_add(name=f'SOURCE_WIND_{i+1:02d}');key.data.foreach_set('co',(poses[i][index]*growth).ravel())
            for f,value in ((1,0),(i+1,1),(25,0)):
                if f==25 and i==24:value=1
                key.value=value;key.keyframe_insert('value',frame=f)
            if i>1:key.value=0;key.keyframe_insert('value',frame=i)
            if i<24:key.value=0;key.keyframe_insert('value',frame=i+2)
        # Samples are exact at every native slot, with adjacent linear crossfade.
        for layer in mesh.shape_keys.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
wood=wood_material();axis=Vector((-1,1,0)).normalized();direction=Vector((1,1,0)).normalized()
fall_percent=[0,.5,1.4,2.6,4.3,6.5,9.2,12.8,17.3,22.8,29.5,37.8,47.5,58.5,69,77,84,91,97,100,98.6,99.1,99.7,100]
harvest={'mature':[('fall',1),('crown',.91),('crown',.81),('crown',.70),('log',.65),('log',.48),('log',.32),('log',.16),('stump',0)],
         'medium':[('fall',1),('crown',.78),('log',.45),('log',.20)],'young':[('crown',.78),('log',.23)],'sapling':[('log',.26)]}
report={'tree':'kermes01','native_group':70,'input_sha256':inputs,'provenance':gate,'stages':{},
        'donor':'Jagobo Animated Oak Trees, first upright oak', 'source_wind_frames':np.linspace(0,133,25).tolist(),
        'leaf_note':'Compact evergreen-inspired material/crown adaptation; original lobed leaf atlas retained, exact botanical leaf fidelity not asserted.',
        'status':'PROPOSED; complete lifecycle candidate; author review and live acceptance pending'}
def attach(name,mesh,col,stage,mode):
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);o['growth_stage']=stage;o['tree_mode']=mode;return o
def transformed(points,m):
    mat=np.array(m);return points@mat[:3,:3].T+mat[:3,3]
for stage in stages:
    src=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage]
    col=bpy.data.collections.new(stage.upper()+'_LIFECYCLE');sc.collection.children.link(col)
    allp=np.concatenate([coords(o.data.shape_keys.key_blocks['Basis'].data) for o in src]);height=float(allp[:,2].max());cut=.42*height/6.6;clearance=.012*height/6.6
    bark=next(o for o in src if o['role']=='TRUNK_BRANCHES');bp=coords(bark.data.shape_keys.key_blocks['Basis'].data)
    band=bp[np.abs(bp[:,2]-cut)<max(.012,cut*.1)]
    if len(band)<3:band=bp[np.argsort(abs(bp[:,2]-cut))[:16]]
    xy=np.median(band[:,:2],axis=0);hp=Vector((float(xy[0]),float(xy[1]),cut))
    def matrix(angle):return Matrix.Translation(hp)@Quaternion(axis,angle).to_matrix().to_4x4()@Matrix.Translation(-hp)
    def contact(points):
        lo=0.;hi=math.pi/2
        if transformed(points,matrix(hi))[:,2].min()>clearance:return hi
        for _ in range(40):
            mid=(lo+hi)/2
            if transformed(points,matrix(mid))[:,2].min()<clearance:hi=mid
            else:lo=mid
        return lo
    stumpmesh=base_mesh(bark);caps=clip(stumpmesh,cut,False,wood);assert caps>0
    attach(stage+'_STUMP',stumpmesh,col,stage,'stump')
    hinge=bpy.data.objects.new(stage+'_CUT_HINGE',None);col.objects.link(hinge);hinge.location=hp;hinge.rotation_mode='AXIS_ANGLE';hinge['growth_stage']=stage;hinge['tree_mode']='fall_control'
    tops=[];caps=0
    for o in src:
        mesh=base_mesh(o);caps+=clip(mesh,cut,True,wood if o['role']=='TRUNK_BRANCHES' else None)
        if not len(mesh.polygons):bpy.data.meshes.remove(mesh);continue
        obj=attach(stage+'_FALL_'+o['role'],mesh,col,stage,'fall');obj['role']=o['role'];obj.parent=hinge;obj.matrix_parent_inverse=Matrix.Translation(-hp);tops.append(obj)
    assert caps>0;tp=np.concatenate([coords(o.data.vertices) for o in tops]);landing=contact(tp)
    for frame,percent in enumerate(fall_percent,1):hinge.rotation_axis_angle=(landing*percent/100,*axis);hinge.keyframe_insert('rotation_axis_angle',frame=frame)
    for layer in hinge.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    hreport=[]
    for index,(kind,fraction) in enumerate(harvest[stage]):
        mode=f'harvest{index:02d}';hreport.append({'mode':mode,'kind':kind,'remaining_height_fraction':fraction})
        if kind in ('fall','stump'):continue
        objects=[]
        for o in (src if kind=='crown' else [bark]):
            mesh=base_mesh(o)
            if kind=='log':keep_rooted_stem(mesh)
            mat=wood if o['role']=='TRUNK_BRANCHES' else None;clip(mesh,cut,True,mat)
            if o['role']=='LEAVES':remove_upper_leaf_clusters(mesh,cut+(height-cut)*fraction,height*.06)
            else:clip(mesh,cut+(height-cut)*fraction,False,mat)
            if not len(mesh.polygons):bpy.data.meshes.remove(mesh);continue
            obj=attach(stage+'_'+mode+'_'+o['role'],mesh,col,stage,mode);obj['role']=o['role'];objects.append(obj)
        pts=np.concatenate([coords(o.data.vertices) for o in objects]);angle=contact(pts) if kind=='crown' else math.pi/2;transform=matrix(angle)
        if kind=='log':transform.translation+=direction*(.20*height/6.6);transform.translation.z+=clearance-float(transformed(pts,transform)[:,2].min())
        for o in objects:o.matrix_world=transform
        hreport[-1]['ground_min_z_m']=float(transformed(pts,transform)[:,2].min());assert hreport[-1]['ground_min_z_m']>=-1e-5
    report['stages'][stage]={'height_m':height,'cut_m':cut,'hinge':list(hp),'landing_angle_degrees':math.degrees(landing),'harvest':hreport}
for obj in [o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')=='mature' and o.get('tree_mode')=='standing']:
    dead=obj.copy();dead.data=base_mesh(obj);dead.animation_data_clear();sc.collection.objects.link(dead);dead.name='mature_WITHERED_'+obj['role'];dead['tree_mode']='withered'
    if obj['role']=='LEAVES':
        for slot in dead.material_slots:
            m=slot.material.copy();m.name='WITHERED_'+m.name;slot.material=m
            shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');inp=shader.inputs['Base Color'];original=inp.links[0].from_socket
            hs=m.node_tree.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.15;hs.inputs['Value'].default_value=.65
            m.node_tree.links.new(original,hs.inputs['Color']);m.node_tree.links.new(hs.outputs[0],inp)
specs=[]
for stage,start,fallstart,harveststart,nfall in [('mature',0,100,108,8),('medium',25,117,125,8),('young',50,129,137,8),('sapling',75,139,145,6)]:
    for f in range(25):specs.append({'id':start+f,'stage':stage,'mode':'standing','pose':f+1})
    for i,f in enumerate([1,7,10,13,16,18,20,24] if nfall==8 else [1,9,13,17,20,24]):specs.append({'id':fallstart+i,'stage':stage,'mode':'fall','pose':f})
    for i,h in enumerate(report['stages'][stage]['harvest']):specs.append({'id':harveststart+i,'stage':stage,'mode':h['kind'] if h['kind'] in ('fall','stump') else h['mode'],'pose':24,'harvest_index':i})
specs.extend([{'id':146,'stage':'mature','mode':'withered','pose':13},{'id':147,'stage':'mature','mode':'stump','pose':13}]);specs.sort(key=lambda s:s['id']);assert [s['id'] for s in specs]==list(range(148));report['frames']=specs
world=bpy.data.worlds.new('Mediterranean_sky');sc.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.78,1);world.node_tree.nodes['Background'].inputs[1].default_value=1.4*1.218
sun=bpy.data.lights.new('SUN_screen_upper_left','SUN');sun.energy=6.38;sun.angle=math.radians(4)
so=bpy.data.objects.new(sun.name,sun);sc.collection.objects.link(so);so.rotation_euler=(math.radians(40),0,math.radians(-72))
for name,pos,energy,size in [('soft_front',(7,-9,12),754,9),('soft_rear',(-7,9,10),116,10)]:
    lamp=bpy.data.lights.new(name,'AREA');lamp.energy=energy;lamp.shape='DISK';lamp.size=size;o=bpy.data.objects.new(name,lamp);sc.collection.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector((0,0,4))-o.location).to_track_quat('-Z','Y').to_euler();o['tree_local_fill']=True
cam=bpy.data.cameras.new('OAK_CAMERA');co=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(co);sc.camera=co;cam.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.fps=20
sc.frame_start=1;sc.frame_end=25;sc.frame_set(13)
for o in bpy.data.objects:
    if o.type=='MESH':o.hide_render=not(o.get('growth_stage')=='mature' and o.get('tree_mode')=='standing')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lifecycle.blend'),compress=True)
report['scene_sha256']=hashlib.sha256((OUT/'lifecycle.blend').read_bytes()).hexdigest();report['lighting']={'sun':6.38,'world':1.4*1.218,'fills':[754,116],'elevation':30,'native_pixels_per_m':2048/45.25}
(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('KERMES_OAK_READY',report['scene_sha256'],flush=True)
