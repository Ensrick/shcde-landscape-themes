"""R14/R16 channel preservation and actual saved head/paw direction check."""
from pathlib import Path
import bpy, json, hashlib, math, sys
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from check_asset_provenance import check
inputs = [Path(__file__), ROOT/'assets_src/wolf_demo_r1/WOLF_DEMO.fbx',
          ROOT/'assets_src/wolf_demo_r1/T_Wolf.png', ROOT/'assets_src/bear_wildmesh_r1/Bear Animated.fbx']
gate = check({'input_sha256':{f.relative_to(ROOT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}})
source = ROOT/'work/wolf_rest_r14/wolf_rest_r14.blend'
candidate = ROOT/'work/wolf_rest_r16/wolf_rest_r16.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'a49d00860f787f486034aea9c19e4cf06ed5e43c2a8b35a481f4b0f77cf4bfab'
allowed = {'pose.bones["'+n+'"].rotation_quaternion' for n in ('Neck1','Neck2','Neck3','Head')}
clips = ('LieDown','LyingIdle','Rise')
changed = {'NATIVE_'+c for c in clips}

def tracks(a):
    return {(f.data_path,f.array_index):[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation) for k in f.keyframe_points]
            for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves}

def action(o, a):
    o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=a
    if a.slots:o.animation_data.action_slot=a.slots[0]

def angle(v,w):
    v=v.copy();w=w.copy();v.z=w.z=0
    return math.degrees(v.angle(w))

def geometry():
    m=bpy.data.objects['RealisticWolf_MESH'];t=bpy.data.objects['RealisticWolf_TARGET']
    return {'vertices':[list(v.co) for v in m.data.vertices],
            'weights':[[(g.group,g.weight) for g in v.groups] for v in m.data.vertices],
            'faces':[list(p.vertices) for p in m.data.polygons],
            'uv':[[list(v.uv) for v in l.data] for l in m.data.uv_layers],
            'slots':[a.name for a in m.data.materials],
            'bones':[(b.name,b.parent.name if b.parent else None,[list(v) for v in b.matrix_local],b.length) for b in t.data.bones]}

def measurements():
    t=bpy.data.objects['RealisticWolf_TARGET'];r=bpy.data.objects['CONTACT_ROOT'];sc=bpy.context.scene;out=[]
    movable={'Neck1'} | {p.name for p in t.pose.bones if any(b.name=='Neck1' for b in p.parent_recursive)}
    mesh=bpy.data.objects['RealisticWolf_MESH']
    gids={mesh.vertex_groups[n].index for n in ('Neck1','Neck2','Neck3')}
    ids=[v.index for v in mesh.data.vertices if sum(g.weight for g in v.groups if g.group in gids)>.65]
    assert len(ids)>50
    for clip in clips:
        a=bpy.data.actions['NATIVE_'+clip];action(t,a);action(r,bpy.data.actions['GROUND_'+clip])
        first,last=a.frame_range
        for i in range(21):
            f=first+(last-first)*i/20;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
            bones={p.name: [list(x) for x in p.matrix] for p in t.pose.bones if p.name not in movable}
            h=t.pose.bones['Head'];hv=t.matrix_world.to_3x3()@(h.tail-h.head)
            paw=Vector((0,0,0))
            for n in ('LegFLAnkle','LegFRAnkle','LegBLAnkle','LegBRAnkle'):
                b=t.pose.bones[n];v=t.matrix_world.to_3x3()@(b.tail-b.head);v.z=0;paw+=v.normalized()
            ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            xyz=np.array([tuple(ev.matrix_world@ev.data.vertices[i].co) for i in ids])
            incl={}
            for n in ('Neck1','Neck2','Neck3'):
                pb=t.pose.bones[n]; v=t.matrix_world.to_3x3()@(pb.tail-pb.head)
                incl[n]=math.degrees(math.asin(v.normalized().z))
            out.append({'clip':clip,'frame':f,'bones':bones,'head_paw_degrees':angle(hv,paw),
                        'head_z':float((t.matrix_world@h.head).z),
                        'neck_vertices':len(ids),'neck_skin_p10_z':float(np.percentile(xyz[:,2],10)),
                        'neck_skin_min_z':float(xyz[:,2].min()),'neck_skin_mean_z':float(xyz[:,2].mean()),
                        'neck_inclination_degrees':incl})
    return out

bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
old={a.name:tracks(a) for a in bpy.data.actions};skin=geometry();before=measurements()
bpy.ops.wm.open_mainfile(filepath=str(candidate),load_ui=False,use_scripts=False)
assert geometry()==skin
for name,curves in old.items():
    if name not in changed:assert tracks(bpy.data.actions[name])==curves,name
    else:
        assert tracks(bpy.data.actions['BEFORE_R16_'+name])==curves,name
        now=tracks(bpy.data.actions[name]);assert now.keys()==curves.keys()
        assert all(now[k]==v for k,v in curves.items() if k[0] not in allowed),name
after=measurements();maxerr=0
for b,a in zip(before,after):
    assert b['clip']==a['clip'] and b['frame']==a['frame']
    for n,m in b['bones'].items():
        e=max(abs(x-y) for rb,ra in zip(m,a['bones'][n]) for x,y in zip(rb,ra));maxerr=max(maxerr,e)
        assert e<.00001,(n,e)
base_rest=[r['head_paw_degrees'] for r in before if r['clip']=='LyingIdle']
new_rest=[r['head_paw_degrees'] for r in after if r['clip']=='LyingIdle']
assert max(new_rest)<10,(base_rest,new_rest)
brest=[r for r in before if r['clip']=='LyingIdle'];arest=[r for r in after if r['clip']=='LyingIdle']
assert min(a['head_z']-b['head_z'] for b,a in zip(brest,arest))>.03
assert min(a['neck_skin_p10_z']-b['neck_skin_p10_z'] for b,a in zip(brest,arest))>.01
assert min(min(a['neck_inclination_degrees'].values()) for a in arest)>70
report={'status':'PASS; original channels/skin and head direction verified; visual/author review pending',
        'source_scene_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'scene_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'provenance':gate,
        'original_actions_checked':len(old),'pose_samples':len(after),'max_non_neck_matrix_error':maxerr,
        'baseline_rest_head_paw_degrees':base_rest,'candidate_rest_head_paw_degrees':new_rest,
        'head_min_z':min(r['head_z'] for r in after),
        'baseline_rest_neck':[{k:v for k,v in row.items() if k!='bones'} for row in brest],
        'candidate_rest_neck':[{k:v for k,v in row.items() if k!='bones'} for row in arest],
        'scope':'Geometry/native curves and horizontal anatomical landmark agreement; not clinical ROM or full self-collision'}
(candidate.parent/'neck_audit.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
print('HEAD_DIRECTION_AUDIT',json.dumps(report),flush=True)
