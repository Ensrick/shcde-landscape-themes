"""R2 reviews: all four growth stages at each of four camera angles.
Blender background --python this.py -- --mode pilot|stills|wind|fall
"""
from pathlib import Path
import argparse,json,math,sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
OUT=HERE/'review/pine_r2/_frames';OUT.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument('--mode',default='pilot');parser.add_argument('--scene');parser.add_argument('--out');args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if args.out:OUT=HERE/args.out;OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(HERE/args.scene if args.scene else HERE/'candidates/pine_r2/pine_growth_wind_fall.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.render.resolution_x=1536;sc.render.resolution_y=512
sc.camera.data.sensor_fit='HORIZONTAL';sc.camera.data.ortho_scale=36
sc.cycles.samples=12;sc.cycles.use_animated_seed=False;sc.cycles.seed=0
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.use_persistent_data=True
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

stages=('sapling','young','medium','mature')
# Reparent each assembly beneath a review-only translation. Do not rotate the
# models: these are four cameras around the same tree and same world fall vector.
groups={}
for stage in stages:
    group=bpy.data.objects.new(stage+'_REVIEW_OFFSET',None);sc.collection.objects.link(group)
    groups[stage]=group
    for o in list(bpy.data.objects):
        belongs=o.get('growth_stage')==stage or o.name==stage+'_ROOT_GROUND'
        if belongs and not o.parent and o!=group:
            o.parent=group

def setup(azimuth,mode):
    rot=(math.radians(60),0,math.radians(azimuth))
    sc.camera.rotation_euler=rot
    right=sc.camera.rotation_euler.to_quaternion()@Vector((1,0,0))
    for i,stage in enumerate(stages):groups[stage].location=right*((i-1.5)*9)
    target=Vector((0,0,3))
    if mode!='standing':target+=Vector((1,1,0)).normalized()*2.3
    sc.camera.location=target+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,35))
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        typ=o.get('tree_mode')
        visible=(typ==mode or (typ is None and mode=='standing' and o.get('growth_stage')) or (mode!='standing' and typ=='stump'))
        o.hide_render=not visible;o.hide_set(not visible)

def render(name):
    target=OUT/name
    if target.exists():
        print('REUSE',name,flush=True);return
    sc.render.filepath=str(target);bpy.ops.render.render(write_still=True)
    print('FRAME',name,flush=True)

angles=(45,135,225,315)
if args.mode=='benchmark':
    print('DEVICE',sc.cycles.device,'DENOISER',sc.cycles.denoiser,'DEVICES',[(d.name,d.type,d.use) for d in prefs.devices],flush=True)
    setup(45,'standing');sc.frame_set(13);render('benchmark.png')
elif args.mode=='detail':
    sc.render.resolution_x=640;sc.render.resolution_y=640;sc.cycles.samples=32
    for mode in ('stump','log2'):
        setup(45,mode);sc.frame_set(24)
        for group in groups.values():group.location=(0,0,0)
        for o in bpy.data.objects:
            if o.type=='MESH' and o.get('growth_stage')!='mature':o.hide_render=True
        target=Vector((0,0,.2)) if mode=='stump' else Vector((.8,.8,.25))
        sc.camera.data.ortho_scale=1.3 if mode=='stump' else 3.7
        sc.camera.location=target+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,35))
        render(f'detail_{mode}.png')
elif args.mode=='pilot':
    for az in angles:
        setup(az,'fall');sc.frame_set(24);render(f'fall_a{az}_24.png')
    setup(45,'log2');sc.frame_set(24);render('log2_a45.png')
elif args.mode=='stills':
    for az in angles:
        setup(az,'standing');sc.frame_set(13);render(f'growth_a{az}.png')
        for mode in ('log1','log2','log3','stump'):
            setup(az,mode);sc.frame_set(24);render(f'{mode}_a{az}.png')
elif args.mode=='wind':
    for az in angles:
        setup(az,'standing')
        for f in range(1,26):sc.frame_set(f);render(f'wind_a{az}_{f:02d}.png')
elif args.mode=='fall':
    for az in angles:
        setup(az,'fall')
        for f in range(1,25):sc.frame_set(f);render(f'fall_a{az}_{f:02d}.png')
elif args.mode=='all':
    for az in angles:
        setup(az,'standing')
        for f in range(1,26):sc.frame_set(f);render(f'wind_a{az}_{f:02d}.png')
        setup(az,'fall')
        for f in range(1,25):sc.frame_set(f);render(f'fall_a{az}_{f:02d}.png')
        for mode in ('log1','log2','log3','stump'):
            setup(az,mode);sc.frame_set(24);render(f'{mode}_a{az}.png')
else:raise ValueError(args.mode)
print('R2_RENDER_DONE',args.mode,flush=True)
