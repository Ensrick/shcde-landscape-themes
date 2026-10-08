"""Age-specific oak development: remove named branch subtrees and their leaves.

Import licensed source to recover real branch ownership, then open protected R4.
Do not shrink crowns or arbitrarily delete leaf triangles. Headless Blender5.2:
--python this_file -- build|check. Review-only output, no game changes.
"""
from pathlib import Path
import hashlib,json,sys
import bpy,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check as provenance_check
from oak_forest_wind_r4 import coordinates,protected,mesh_record,curves,fields
SOURCE=ROOT/'work/kermes_oak_wind_r4'
OUT=ROOT/'work/kermes_oak_young_r5'
REMOVED={'medium':['bone3','bone823','bone637'],
         'young':['bone2','bone821','bone637'],
         'sapling':['bone2','bone821','bone637','bone671']}
GROWTH={'sapling':(.42,.38),'young':(.62,.60),'medium':(.82,.80),'mature':(1,1)}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def components(mesh,points):
    """Reconnect coincident glTF seams for whole cards; do not weld actual art."""
    parent=np.arange(len(points));seen={}
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def join(a,b):
        x,y=find(a),find(b)
        if x!=y:parent[y]=x
    edges=np.empty(len(mesh.edges)*2,np.int32);mesh.edges.foreach_get('vertices',edges)
    for a,b in edges.reshape(-1,2):join(a,b)
    for i,key in enumerate(map(tuple,np.rint(points/1e-5).astype(np.int64))):
        if key in seen:join(i,seen[key])
        else:seen[key]=i
    labels=np.array([find(i) for i in range(len(points))])
    groups={}
    for i,root in enumerate(labels):groups.setdefault(int(root),[]).append(i)
    return [np.array(v,np.int32) for v in groups.values()]

def recover_source():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets_src/animated_oak_trees/source/AnimatedOak.glb'))
    bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
    donors=[bpy.data.objects['Mesh_0'],bpy.data.objects['Mesh_1']]
    arm=donors[0].find_armature();assert arm is not None
    descendants={}
    def subtree(bone):
        return {bone.name}|set().union(*(subtree(c) for c in bone.children))
    for stage,names in REMOVED.items():
        assert all(n in arm.data.bones for n in names)
        descendants[stage]=set().union(*(subtree(arm.data.bones[n]) for n in names))
    assert descendants['medium']<descendants['young']<descendants['sapling']
    dg=bpy.context.evaluated_depsgraph_get();result=[]
    for obj in donors:
        e=obj.evaluated_get(dg)
        mesh=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
        mesh.transform(obj.matrix_world);points=coordinates(mesh.vertices)
        assert len(points)==len(obj.data.vertices)
        dominant=[]
        for v in obj.data.vertices:
            assert v.groups,'Source vertex has no branch assignment'
            g=max(v.groups,key=lambda g:g.weight)
            dominant.append(obj.vertex_groups[g.group].name)
        result.append({'points':points,'dominant':np.array(dominant),
                       'cards':components(mesh,points) if obj==donors[1] else None,
                       'topology':[[list(p.vertices),p.material_index] for p in mesh.polygons]})
    bark=result[0]['points'];low=bark[bark[:,2]<2]
    origin=np.array([np.median(low[:,0]),np.median(low[:,1]),bark[:,2].min()])
    height=max(r['points'][:,2].max() for r in result)-origin[2]
    factor=6.4/height
    for r in result:r['points']=((r['points']-origin)*[factor*.82,factor*.82,factor]).astype(np.float32)
    keep={}
    for stage,removed in descendants.items():
        arrays=[]
        for index,r in enumerate(result):
            a=~np.isin(r['dominant'],list(removed))
            if index==1:
                # Retain or remove every complete card by majority branch ownership.
                for card in r['cards']:a[card]=bool(a[card].mean()>=.5)
            arrays.append(a)
        keep[stage]=arrays
    for index in (0,1):
        assert np.all(keep['sapling'][index]<=keep['young'][index])
        assert np.all(keep['young'][index]<=keep['medium'][index])
    return result,keep,{s:sorted(v) for s,v in descendants.items()}

def build():
    assert not (OUT/'lifecycle.blend').exists(),'Preserve prior R5 candidate before rebuilding'
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((SOURCE/'manifest.json').read_text(encoding='utf-8'))
    assert sha(SOURCE/'lifecycle.blend')==manifest['scene_sha256']
    inputs=dict(manifest['input_sha256'])
    for p in (Path(__file__),ROOT/'tools/render_young_oak_r5.py',ROOT/'tools/preview_young_oak_r5.py',
              ROOT/'tools/check_young_oak_mature_r5.py',ROOT/'tools/render_oak_wind_r4.py'):
        inputs[p.relative_to(ROOT).as_posix()]=sha(p)
    provenance=provenance_check({'input_sha256':inputs})
    source,selection,removed=recover_source()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'lifecycle.blend'),load_ui=False,use_scripts=False)
    baseline=protected();full_before={o.name:mesh_record(o.data) for o in bpy.data.objects if o.type=='MESH'}
    for stage,(width,height) in GROWTH.items():
        for index,role in enumerate(('TRUNK_BRANCHES','LEAVES')):
            o=bpy.data.objects[stage+'_'+role]
            points=coordinates(o.data.shape_keys.key_blocks['Basis'].data)
            expected=source[index]['points']*[width,width,height]
            assert points.shape==expected.shape and np.max(np.abs(points-expected))<2e-5,(o.name,'source vertex ordering mismatch')
            assert [[list(p.vertices),p.material_index] for p in o.data.polygons]==source[index]['topology'],(o.name,'topology mismatch')
    records={}
    for o in list(bpy.data.objects):
        stage=o.get('growth_stage');role=o.get('role')
        if o.type!='MESH' or stage not in REMOVED or role not in ('TRUNK_BRANCHES','LEAVES'):continue
        index=0 if role=='TRUNK_BRANCHES' else 1
        o.data=o.data.copy()  # group layers must not affect shared helpers
        basis=coordinates(o.data.shape_keys.key_blocks['Basis'].data if o.data.shape_keys else o.data.vertices)
        width,height=GROWTH[stage]
        original=source[index]['points']*[width,width,height]
        kd=KDTree(len(original))
        for i,v in enumerate(original):kd.insert(Vector(v),i)
        kd.balance()
        nearest=np.array([kd.find(Vector(p))[1] for p in basis],np.int32)
        keep=selection[stage][index][nearest]
        # All ground/cut-cap stem geometry remains. No cut/synthetic stub on roots.
        keep[basis[:,2]<=manifest['stages'][stage]['cut_m']+.01]=True
        if index==1:
            for card in components(o.data,basis):
                keep[card]=bool(keep[card].mean()>=.5)
        if keep.all():continue
        assert keep.any() and not o.modifiers
        group=o.vertex_groups.new(name='AGE_BRANCHES_KEEP')
        # Baked glTF meshes can retain orphaned deform weights despite having no
        # object group names. Clear this new index before assigning the selector.
        group.remove(list(range(len(basis))))
        group.add(np.flatnonzero(keep).tolist(),1.0,'REPLACE')
        modifier=o.modifiers.new('Age-specific branch development','MASK')
        modifier.vertex_group=group.name;modifier.threshold=.5;modifier.use_smooth=False
        records[o.name]={'stage':stage,'role':role,'mode':o.get('tree_mode'),
                         'input_vertices':len(keep),'selected_vertices':int(keep.sum()),
                         'keep_indices':np.flatnonzero(keep).tolist()}
    assert protected()==baseline,'Materials, raw geometry, matrices or action changed'
    assert all(mesh_record(bpy.data.objects[n].data)==r for n,r in full_before.items()),'Underlying shapes/UV/actions changed'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lifecycle.blend'),compress=True)
    manifest['input_sha256']=inputs;manifest['provenance']=provenance
    manifest['age_r5']={'base_scene_sha256':manifest['scene_sha256'],'protected':baseline,
                        'full_geometry':full_before,'mask_records':records,
                        'removed_branch_roots':REMOVED,'removed_branch_subtrees':removed,
                        'source_leaf_cards':len(source[1]['cards']),
                        'method':'Nested skeleton branch-subtree pruning, matching whole foliage cards; no rescaling',
                        'gust_preview_step_ms':140,'native_timing_modified':False}
    manifest['scene_sha256']=sha(OUT/'lifecycle.blend')
    manifest['status']='PROPOSED developmental canopy review; all mature data preserved; no export/install'
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print('OAK_DEVELOPMENT_BUILT',manifest['scene_sha256'],
          {n:round(r['selected_vertices']/r['input_vertices'],3) for n,r in records.items() if r['mode']=='standing'},flush=True)

def verify():
    manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
    assert sha(OUT/'lifecycle.blend')==manifest['scene_sha256']
    gate=provenance_check(manifest)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'lifecycle.blend'),load_ui=False,use_scripts=False)
    info=manifest['age_r5'];assert protected()==info['protected']
    assert all(mesh_record(bpy.data.objects[n].data)==r for n,r in info['full_geometry'].items())
    for o in bpy.data.objects:
        if o.name not in info['mask_records']:assert not o.modifiers,(o.name,'Unrelated modifier')
    source_poses=[]
    for f in np.linspace(1,25,49):
        bpy.context.scene.frame_set(int(f),subframe=float(f%1));bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();row={}
        for name,r in info['mask_records'].items():
            o=bpy.data.objects[name];m=o.evaluated_get(dg).to_mesh();points=coordinates(m.vertices)
            assert len(points)>0 and np.isfinite(points).all()
            world=points@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)
            assert world[:,2].min()>=-.003,(name,f,'Ground penetration')
            if r['mode']=='standing':
                basis=coordinates(o.data.shape_keys.key_blocks['Basis'].data)
                expected=basis.copy()
                for key in list(o.data.shape_keys.key_blocks)[1:]:expected+=(coordinates(key.data)-basis)*key.value
                keep=np.array(r['keep_indices'],np.int32)
                assert len(points)==len(keep)
                assert np.max(np.abs(points-expected[keep]))<3e-5,(name,f,'Wind/selection drift')
            row[name]={'evaluated_vertices':len(points),'minimum_world_z':float(world[:,2].min())}
            o.evaluated_get(dg).to_mesh_clear()
        source_poses.append({'pose':float(f),'geometry':row})
    result={'pass':True,'scene_sha256':manifest['scene_sha256'],'provenance':gate,
            'fractional_poses':49,'protected_raw_geometry_materials_actions_equal':True,
            'mature_modifiers_absent':True,'source_order_topology_confirmed_at_build':True,
            'nested_branch_removal':True,'all_changed_lifecycle_geometry_checked':True,
            'samples':source_poses,'limits':'Artistic acceptance/contact appearance/native export/live timing pending.'}
    (OUT/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('OAK_DEVELOPMENT_CHECKED',49,len(info['mask_records']),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert args in (['build'],['check'])
    build() if args[0]=='build' else verify()
