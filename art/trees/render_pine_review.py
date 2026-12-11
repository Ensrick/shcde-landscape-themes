"""Render only bounded review images from the saved pine candidate, headlessly.
Run with Blender --background --disable-autoexec --python this_script -- [--wind]
"""
from pathlib import Path
import sys, json, math
import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
SCENE = HERE/'candidates/pine_r1/pine_growth_wind.blend'
OUT = HERE/'review/pine_r1'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(SCENE),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.cycles.use_animated_seed=False
sc.cycles.seed=0
sc.cycles.samples=32
sc.render.resolution_x=640
sc.render.resolution_y=720
sc.render.threads_mode='FIXED'
sc.render.threads=2
prefs=bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=typ
        prefs.get_devices()
        if any(d.type==typ for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==typ
            sc.cycles.device='GPU'
            break
    except Exception: pass

def show(stage):
    for o in bpy.data.objects:
        if o.type=='MESH':
            active=o.get('growth_stage')==stage
            o.hide_render=not active
            o.hide_set(not active)
def view(azimuth=45,elevation=30):
    sc.camera.rotation_euler=(math.radians(90-elevation),0,math.radians(azimuth))
    sc.camera.location=Vector((0,0,3.2))+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,25))
def render(name):
    sc.render.filepath=str(OUT/name)
    bpy.ops.render.render(write_still=True)
    print('REVIEW',name,flush=True)

if '--wind' in sys.argv:
    show('mature'); view()
    for frame in range(1,26):
        sc.frame_set(frame)
        render(f'wind_{frame:02d}.png')
else:
    sc.frame_set(13)
    for stage in ('sapling','young','medium','mature'):
        show(stage); view(); render(f'{stage}.png')
    show('mature')
    for azimuth in (135,225,315):
        view(azimuth); render(f'mature_az{azimuth}.png')
    # Verify the saved mesh and shape-key contact constraint, not only the build
    # recipe's calculated arrays. All 25 poses, all four growth stages.
    report={'scene':str(SCENE),'frames_sampled':25,'stages':{}}
    for stage in ('sapling','young','medium','mature'):
        show(stage)
        objs=[o for o in bpy.data.objects if o.type=='MESH' and o.get('growth_stage')==stage]
        bases={o.name:np.array([tuple(v.co) for v in o.data.vertices]) for o in objs}
        max_drift=0.
        for frame in range(1,26):
            sc.frame_set(frame)
            deps=bpy.context.evaluated_depsgraph_get()
            for o in objs:
                orig=bases[o.name]
                pin=orig[:,2]<max(v[:,2].max() for v in bases.values())*.10
                if not pin.any():continue
                ev=o.evaluated_get(deps); mesh=ev.to_mesh()
                coords=np.array([tuple(v.co) for v in mesh.vertices])
                max_drift=max(max_drift,float(np.linalg.norm(coords[pin]-orig[pin],axis=1).max()))
                ev.to_mesh_clear()
        report['stages'][stage]={'pinned_base_max_drift_m':max_drift,'meshes':len(objs)}
        assert max_drift<1e-6
    (OUT/'saved_scene_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('REVIEW_DONE',flush=True)
