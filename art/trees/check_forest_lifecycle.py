"""Reopen each saved tree; verify all wind/fall poses and every harvest state."""
from pathlib import Path
import json,hashlib,sys,argparse
import bpy
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from tree_mesh import coords
p=argparse.ArgumentParser();p.add_argument('--round',default='forest_r1');p.add_argument('trees',nargs='*');args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
trees=args.trees or ['pine01','pine02','pine03','cypress01','cypress02','cypress03']
for tree in trees:
    folder=HERE/f'candidates/{args.round}/{tree}';manifest=json.loads((folder/'manifest.json').read_text());scene=folder/'lifecycle.blend'
    assert hashlib.sha256(scene.read_bytes()).hexdigest()==manifest['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;report={'tree':tree,'scene_sha256':manifest['scene_sha256'],'frame_ids':len(manifest['frames']),'stages':{}}
    assert [f['id'] for f in manifest['frames']]==list(range(148))
    for obj in bpy.data.objects:
        if obj.type=='MESH':obj.hide_set(False)
    def world(o,dg):
        ev=o.evaluated_get(dg);p=coords(ev.data.vertices);m=np.array(ev.matrix_world);return p@m[:3,:3].T+m[:3,3]
    for stage in ('sapling','young','medium','mature'):
        objs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage]
        standing=[o for o in objs if o.get('tree_mode')=='standing'];fall=[o for o in objs if o.get('tree_mode')=='fall'];stump=next(o for o in objs if o.get('tree_mode')=='stump')
        bases={o.name:coords(o.data.shape_keys.key_blocks['Basis'].data).copy() for o in standing}
        height=manifest['stages'][stage]['height_m'];maxroot=0;maxstump=0;minfall=100.;tip=[]
        sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();dg.update();stump_start=world(stump,dg).copy()
        for f in range(1,26):
            sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();dg.update()
            for o in standing:
                p=world(o,dg);b=bases[o.name];mask=b[:,2]<=height*.1
                if mask.any():maxroot=max(maxroot,float(np.linalg.norm(p[mask]-b[mask],axis=1).max()))
                if f in (1,25) and o==standing[0]:tip.append(p.copy())
            maxstump=max(maxstump,float(abs(world(stump,dg)-stump_start).max()))
            if f<=24:minfall=min(minfall,min(float(world(o,dg)[:,2].min()) for o in fall))
        assert maxroot<1e-5 and maxstump<1e-5,(tree,stage,'root/stump drift',maxroot,maxstump)
        assert minfall>=-1e-4,(tree,stage,'fall penetrates floor',minfall)
        assert float(abs(tip[1]-tip[0]).max())>.01,(tree,stage,'wind static')
        sc.frame_set(24);dg=bpy.context.evaluated_depsgraph_get();dg.update()
        harvest=[]
        for entry in manifest['stages'][stage]['harvest']:
            mode=entry['kind'] if entry['kind'] in ('fall','stump') else entry['mode'];selected=[o for o in objs if o.get('tree_mode')==mode]
            assert selected,(tree,stage,mode,'missing geometry')
            mz=min(float(world(o,dg)[:,2].min()) for o in selected);assert mz>=-1e-4,(tree,stage,mode,mz)
            harvest.append({'mode':mode,'minimum_world_z':mz,'meshes':len(selected)})
        report['stages'][stage]={'wind_poses':25,'fall_poses':24,'root_max_drift':maxroot,'stump_max_drift':maxstump,'fall_min_z':minfall,'harvest':harvest}
    (folder/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('FOREST_CHECK_PASS',tree,'all wind/fall poses; native 148 frame map',flush=True)
