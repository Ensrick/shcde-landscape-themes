"""Young standing oak R6: soften the main-stem bend and shorten eight percent.

Headless Blender --python this_file -- build|check. Separate review candidate;
fall/harvest geometry deliberately stays at R5 until standing shape approval.
"""
from pathlib import Path
import json,hashlib,sys
import bpy,numpy as np

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from oak_forest_wind_r4 import coordinates,protected,mesh_record,motion_record
from check_asset_provenance import check as provenance_check
BASE=ROOT/'work/kermes_oak_young_r5';OUT=ROOT/'work/kermes_oak_young_r6'
ANCHORS=ROOT/'art/kermes_oak/review/young_posture_r6/stem_anchors.json'
HEIGHT=.92;STRAIGHTEN=.65
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def correction(points,anchors):
    a=np.array([v['head'] for v in anchors]);z=points[:,2];xy=np.zeros((len(points),2))
    for i in range(len(a)-1):
        t=np.clip((z-a[i,2])/(a[i+1,2]-a[i,2]),0,1)
        t=t*t*(3-2*t)
        xy+=t[:,None]*(a[i+1,:2]-a[i,:2])
    return xy*STRAIGHTEN

def build():
    assert not (OUT/'lifecycle.blend').exists(),'Preserve existing candidate before retry'
    OUT.mkdir(parents=True,exist_ok=True)
    base=json.loads((BASE/'manifest.json').read_text(encoding='utf-8'))
    assert sha(BASE/'lifecycle.blend')==base['scene_sha256']
    inputs=dict(base['input_sha256'])
    for p in (Path(__file__),ANCHORS,ROOT/'tools/render_young_oak_r6.py',ROOT/'tools/preview_young_oak_r6.py'):
        inputs[p.relative_to(ROOT).as_posix()]=sha(p)
    gate=provenance_check({'input_sha256':inputs})
    anchors=json.loads(ANCHORS.read_text(encoding='utf-8'))['anchors']
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'lifecycle.blend'),load_ui=False,use_scripts=False)
    before=protected();original={o.name:mesh_record(o.data) for o in bpy.data.objects if o.type=='MESH'}
    edited={}
    for name in ('young_TRUNK_BRANCHES','young_LEAVES'):
        o=bpy.data.objects[name];o.data=o.data.copy()
        basis=coordinates(o.data.shape_keys.key_blocks['Basis'].data)
        offset=correction(basis,anchors)
        changed=basis.copy();changed[:,:2]-=offset;changed[:,2]*=HEIGHT
        curves=motion_record(o.data.shape_keys)
        for key in o.data.shape_keys.key_blocks:
            old=coordinates(key.data)
            # A single coherent spatial rest correction; wind deltas scale with
            # height and keep their original timing. Bark and leaves share it.
            updated=changed+(old-basis)*HEIGHT
            key.data.foreach_set('co',updated.astype(np.float32).ravel())
        o.data.update()
        assert motion_record(o.data.shape_keys)==curves
        edited[name]={'maximum_xy_correction_m':float(np.linalg.norm(offset,axis=1).max()),
                      'height_before_m':float(basis[:,2].max()),'height_after_m':float(changed[:,2].max())}
    after=protected()
    for section in before:
        if section=='standing_basis':
            assert {n:v for n,v in before[section].items() if n not in edited}=={n:v for n,v in after[section].items() if n not in edited}
        else:assert before[section]==after[section],section
    for o in bpy.data.objects:
        if o.type=='MESH':
            now=mesh_record(o.data)
            if o.name not in edited:assert now==original[o.name]
            else:
                for key in ('uv','polygons','materials','curves'):assert now[key]==original[o.name][key]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lifecycle.blend'),compress=True)
    record={'state':'PROPOSED','scene_sha256':sha(OUT/'lifecycle.blend'),'base_scene_sha256':base['scene_sha256'],
            'input_sha256':inputs,'provenance':gate,'height_multiplier':HEIGHT,'bend_reduction':STRAIGHTEN,
            'anchors':anchors,'changed':edited,'protected_after':after,
            'geometry_after':{o.name:mesh_record(o.data) for o in bpy.data.objects if o.type=='MESH'},
            'limits':'Standing shape only. Rebuild young fall/contact/harvest from approved shape before native export; no install.'}
    (OUT/'manifest.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('YOUNG_POSTURE_BUILT',record['scene_sha256'],edited,flush=True)

def verify():
    m=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'));assert sha(OUT/'lifecycle.blend')==m['scene_sha256']
    gate=provenance_check(m)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'lifecycle.blend'),load_ui=False,use_scripts=False)
    assert protected()==m['protected_after']
    for o in bpy.data.objects:
        if o.type=='MESH':assert mesh_record(o.data)==m['geometry_after'][o.name]
    rows=[]
    for f in np.linspace(1,25,49):
        bpy.context.scene.frame_set(int(f),subframe=float(f%1));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        row={'pose':float(f),'meshes':{}}
        for name in m['changed']:
            o=bpy.data.objects[name];ev=o.evaluated_get(dg);mesh=ev.to_mesh();p=coordinates(mesh.vertices)
            assert len(p)>0 and np.isfinite(p).all() and p[:,2].min()>=-.003
            basis=coordinates(o.data.shape_keys.key_blocks['Basis'].data)
            fixed=basis[:,2]<=3.84*HEIGHT*.10
            for key in list(o.data.shape_keys.key_blocks)[1:]:
                delta=coordinates(key.data)-basis
                if fixed.any():assert np.max(np.abs(delta[fixed]))<1e-6,'Root wind drift'
            row['meshes'][name]={'vertices':len(p),'min_z':float(p[:,2].min()),'max_z':float(p[:,2].max())}
            ev.to_mesh_clear()
        rows.append(row)
    result={'pass':True,'scene_sha256':m['scene_sha256'],'provenance':gate,'fractional_poses':49,
            'all_other_ages_lifecycle_materials_uvs_actions_preserved':True,'samples':rows,
            'limits':m['limits']}
    (OUT/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('YOUNG_POSTURE_CHECKED',49,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert args in (['build'],['check'])
    build() if args==['build'] else verify()
