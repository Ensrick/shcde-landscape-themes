"""Complete 148-state art recipe for each downloaded tree variant; no game writes."""
from pathlib import Path
import argparse,hashlib,json,math,sys
import bpy
import numpy as np
from mathutils import Vector,Matrix,Quaternion
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from tree_mesh import coords,base_mesh,clip,keep_rooted_stem,wood_material,remove_upper_leaf_clusters
parser=argparse.ArgumentParser();parser.add_argument('--tree',required=True,choices=('pine01','pine02','pine03','cypress01','cypress02','cypress03'))
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);tree=args.tree
base=HERE/('candidates/pine_r1/pine_growth_wind.blend' if tree=='pine02' else f'candidates/{tree}_base/'+('pine_growth_wind.blend' if tree.startswith('pine') else 'growth_wind.blend'))
out=HERE/f'candidates/forest_r1/{tree}';out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
sc=bpy.context.scene;sc.frame_set(13);wood=wood_material();axis=Vector((-1,1,0)).normalized();direction=Vector((1,1,0)).normalized()
stages=('sapling','young','medium','mature')
fall_percent=[0,.5,1.4,2.6,4.3,6.5,9.2,12.8,17.3,22.8,29.5,37.8,47.5,58.5,69,77,84,91,97,100,98.6,99.1,99.7,100]
harvest={
 'mature':[('fall',1),('crown',.91),('crown',.81),('crown',.70),('log',.65),('log',.48),('log',.32),('log',.16),('stump',0)],
 'medium':[('fall',1),('crown',.78),('log',.45),('log',.20)],
 'young':[('crown',.78),('log',.23)],'sapling':[('log',.26)]}
report={'tree':tree,'source_base':str(base),'base_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),'wind_multiplier':2.4,'stages':{},'status':'complete native frame recipe; review candidate; not installed'}
def attach(name,mesh,col,stage,mode):
    o=bpy.data.objects.new(name,mesh);col.objects.link(o);o['growth_stage']=stage;o['tree_mode']=mode;return o
def transformed(points,m):
    mat=np.array(m);return points@mat[:3,:3].T+mat[:3,3]
for stage in stages:
    src=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage]
    col=bpy.data.collections.new(stage.upper()+'_LIFECYCLE');sc.collection.children.link(col)
    for o in src:
        o['tree_mode']='standing';a=coords(o.data.shape_keys.key_blocks['Basis'].data);k=o.data.shape_keys.key_blocks['WIND_EXCURSION']
        k.data.foreach_set('co',(a+(coords(k.data)-a)*2.4).astype(np.float32).ravel())
    allp=np.concatenate([coords(o.data.shape_keys.key_blocks['Basis'].data) for o in src]);height=float(allp[:,2].max());cut=.42*height/6.6;clearance=.012*height/6.6
    bark=next(o for o in src if o['role']=='TRUNK_BRANCHES');bp=coords(bark.data.shape_keys.key_blocks['Basis'].data)
    band=bp[np.abs(bp[:,2]-cut)<max(.012,cut*.1)]
    if len(band)<3:band=bp[np.argsort(abs(bp[:,2]-cut))[:16]]
    xy=np.median(band[:,:2],axis=0);hp=Vector((float(xy[0]),float(xy[1]),cut));hn=np.array(hp)
    def matrix(angle):return Matrix.Translation(hp)@Quaternion(axis,angle).to_matrix().to_4x4()@Matrix.Translation(-hp)
    def contact(points):
        lo=0.;hi=math.pi/2
        assert transformed(points,matrix(lo))[:,2].min()>0
        if transformed(points,matrix(hi))[:,2].min()>clearance:return hi
        for _ in range(40):
            mid=(lo+hi)/2
            if transformed(points,matrix(mid))[:,2].min()<clearance:hi=mid
            else:lo=mid
        return lo
    stumpmesh=base_mesh(bark);stumpcaps=clip(stumpmesh,cut,False,wood)
    stump=attach(stage+'_STUMP',stumpmesh,col,stage,'stump');assert stumpcaps>0
    hinge=bpy.data.objects.new(stage+'_CUT_HINGE',None);col.objects.link(hinge);hinge.location=hp;hinge.rotation_mode='AXIS_ANGLE';hinge['growth_stage']=stage;hinge['tree_mode']='fall_control'
    tops=[];caps=0
    for o in src:
        mesh=base_mesh(o);caps+=clip(mesh,cut,True,wood if o['role']=='TRUNK_BRANCHES' else None)
        if not len(mesh.polygons):bpy.data.meshes.remove(mesh);continue
        obj=attach(stage+'_FALL_'+o['role'],mesh,col,stage,'fall');obj['role']=o['role'];obj.parent=hinge;obj.matrix_parent_inverse=Matrix.Translation(-hp);tops.append(obj)
    assert caps>0
    tp=np.concatenate([coords(o.data.vertices) for o in tops]);first_contact=contact(tp);landing=first_contact
    ground_factors=[]
    if tree.startswith('cypress'):
        # Cypress branches reach almost to the root. A completely rigid crown
        # would arrest the tree at ~55 degrees. Compress the contacting underside
        # of the crown instead, continuously across bark and leaf attachments.
        landing=max(first_contact,math.radians(82))
        end=matrix(landing);invrot=np.array(end.to_3x3()).T
        wp=transformed(tp,end);lift=np.maximum(clearance-wp[:,2],0)
        delta=np.outer(lift,invrot@np.array((0,0,1)))
        for percent in fall_percent:
            angle=landing*percent/100;m=matrix(angle);p=transformed(tp,m);dz=delta@np.array(m.to_3x3())[2,:]
            below=p[:,2]<clearance;factor=float(np.max((clearance-p[below,2])/np.maximum(dz[below],1e-8))) if below.any() else 0.
            ground_factors.append(min(max(factor,0),1.00001))
        start=0
        for obj in tops:
            a=coords(obj.data.vertices);n=len(a);obj.shape_key_add(name='Basis');key=obj.shape_key_add(name='CROWN_GROUND_CONTACT')
            key.data.foreach_set('co',(a+delta[start:start+n]).astype(np.float32).ravel());start+=n
            key.slider_max=1.1
            for f,value in enumerate(ground_factors,1):key.value=value;key.keyframe_insert('value',frame=f)
            for fc in obj.data.shape_keys.animation_data.action.fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
    for frame,percent in enumerate(fall_percent,1):
        hinge.rotation_axis_angle=(landing*percent/100,*axis);hinge.keyframe_insert('rotation_axis_angle',frame=frame)
    for fc in hinge.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    hreport=[]
    for index,(kind,fraction) in enumerate(harvest[stage]):
        mode=f'harvest{index:02d}';hreport.append({'mode':mode,'kind':kind,'remaining_height_fraction':fraction})
        if kind in ('fall','stump'):continue # Explicit manifest alias; no duplicated mesh.
        objects=[]
        for o in (src if kind=='crown' else [bark]):
            mesh=base_mesh(o)
            if kind=='log':keep_rooted_stem(mesh)
            capmat=wood if o['role']=='TRUNK_BRANCHES' else None
            clip(mesh,cut,True,capmat)
            if str(o['role']).startswith('LEAVES'):
                remove_upper_leaf_clusters(mesh,cut+(height-cut)*fraction,height*.06)
            else:clip(mesh,cut+(height-cut)*fraction,False,capmat)
            if not len(mesh.polygons):bpy.data.meshes.remove(mesh);continue
            obj=attach(stage+'_'+mode+'_'+o['role'],mesh,col,stage,mode);obj['role']=o['role'];objects.append(obj)
        pts=np.concatenate([coords(o.data.vertices) for o in objects])
        angle=(max(contact(pts),math.radians(82)) if tree.startswith('cypress') else contact(pts)) if kind=='crown' else math.pi/2
        transform=matrix(angle)
        if kind=='log':
            transform.translation+=direction*(.20*height/6.6)
            transform.translation.z+=clearance-float(transformed(pts,transform)[:,2].min())
        if kind=='crown' and tree.startswith('cypress'):
            invrot=np.array(transform.to_3x3()).T
            for o in objects:
                p=coords(o.data.vertices);wp=transformed(p,transform);lift=np.maximum(clearance-wp[:,2],0)
                p+=np.outer(lift,invrot@np.array((0,0,1)));o.data.vertices.foreach_set('co',p.astype(np.float32).ravel());o.data.update()
            pts=np.concatenate([coords(o.data.vertices) for o in objects])
        for o in objects:o.matrix_world=transform
        hreport[-1]['ground_min_z_m']=float(transformed(pts,transform)[:,2].min())
        assert hreport[-1]['ground_min_z_m']>=-1e-5
    report['stages'][stage]={'height_m':height,'cut_m':cut,'hinge':list(hp),'landing_angle_degrees':math.degrees(landing),'first_rigid_contact_degrees':math.degrees(first_contact),'crown_ground_correction':bool(ground_factors),'ground_factors':ground_factors,'harvest':hreport}
# The exceptional withered-looking sprite retains geometry but uses a separate
# brown/desaturated leaf material. Its actual native trigger still needs runtime QA.
deadmaterials={}
for obj in [o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')=='mature' and o.get('tree_mode')=='standing']:
    dead=obj.copy();dead.animation_data_clear();sc.collection.objects.link(dead);dead.name='mature_WITHERED_'+obj['role'];dead['tree_mode']='withered'
    if str(obj['role']).startswith('LEAVES'):
        for slot in dead.material_slots:
            old=slot.material
            if old.name not in deadmaterials:
                mat=old.copy();mat.name=old.name+'_WITHERED';n=mat.node_tree.nodes;l=mat.node_tree.links
                p=next(n for n in n if n.type=='BSDF_PRINCIPLED');inp=p.inputs['Base Color'];link=next((k for k in l if k.to_socket==inp),None)
                if link:
                    output=link.from_socket;l.remove(link);hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.08
                    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.75;tint.inputs[2].default_value=(.5,.32,.17,1)
                    l.new(output,hs.inputs['Color']);l.new(hs.outputs[0],tint.inputs[1]);l.new(tint.outputs[0],inp)
                deadmaterials[old.name]=mat
            slot.link='OBJECT';slot.material=deadmaterials[old.name]
# Zero-based native suffix map, checked for exact coverage rather than names alone.
specs=[]
for stage,start,fallstart,harveststart,nfall in [('mature',0,100,108,8),('medium',25,117,125,8),('young',50,129,137,8),('sapling',75,139,145,6)]:
    for f in range(25):specs.append({'id':start+f,'stage':stage,'mode':'standing','pose':f+1})
    samples=[1,7,10,13,16,18,20,24] if nfall==8 else [1,9,13,17,20,24]
    for i,f in enumerate(samples):specs.append({'id':fallstart+i,'stage':stage,'mode':'fall','pose':f})
    for i,h in enumerate(report['stages'][stage]['harvest']):specs.append({'id':harveststart+i,'stage':stage,'mode':h['kind'] if h['kind'] in ('fall','stump') else h['mode'],'pose':24,'harvest_index':i})
specs.extend([{'id':146,'stage':'mature','mode':'withered','pose':13},{'id':147,'stage':'mature','mode':'stump','pose':13}]);specs.sort(key=lambda s:s['id'])
assert [s['id'] for s in specs]==list(range(148))
report['frames']=specs;report['sampling_note']='fall uses native 8/6 pose slots; review timing not measured gameplay timing'
sc.frame_set(13);sc['tree_variant']=tree
for obj in bpy.data.objects:
    if obj.type=='MESH':
        visible=obj.get('growth_stage')=='mature' and obj.get('tree_mode')=='standing';obj.hide_render=not visible;obj.hide_set(not visible)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'lifecycle.blend'),compress=True)
report['scene_sha256']=hashlib.sha256((out/'lifecycle.blend').read_bytes()).hexdigest()
(out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('TREE_LIFECYCLE_READY',tree,'148 states',json.dumps({k:round(v['landing_angle_degrees'],1) for k,v in report['stages'].items()}),flush=True)
