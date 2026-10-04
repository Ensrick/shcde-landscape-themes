"""Headless inspection and isolated short/sparse-grass review; never installs.

Load the existing renderer definitions without running its main function.
Use --diagnose to inspect loaded tuft prototypes. Review mode added after the
inventory establishes the actual geometry, dimensions and material dependencies.
"""
from pathlib import Path
import sys,json,hashlib,math
import bpy
from mathutils import Vector,Matrix

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/custom_grass_sparse_r1';OUT.mkdir(parents=True,exist_ok=True)
source=ROOT/'tools/render_ground.py'
scope={'__file__':str(source),'__name__':'grass_renderer_reference'}
reference=source.read_text(encoding='utf-8').rsplit('\nmain()',1)[0]
reference=reference.replace('outdir = os.path.join(ROOT, "work", "renders", TYPE)', 'outdir = os.path.join(ROOT, "work", "custom_grass_sparse_r1", "renders")')
reference=reference.replace('bpy.ops.render.render(write_still=True)', 'review_render(sc)')
exec(compile(reference,str(source),'exec'),scope)
scene,cam=scope['reset']()
cfg=scope['CFG'];clumps=scope['load_clumps'](cfg['clumps'])
for obj in clumps.values():scene.collection.objects.link(obj)
bpy.context.view_layer.update()
depsgraph=bpy.context.evaluated_depsgraph_get()
report=[]
for (lib,variant),ob in clumps.items():
    ev=ob.evaluated_get(depsgraph);mesh=ev.to_mesh()
    bb=[Vector(p) for p in ob.bound_box]
    dims=[max(p[i] for p in bb)-min(p[i] for p in bb) for i in range(3)]
    report.append({'library':lib,'variant':variant,'name':ob.name,'vertices':len(ob.data.vertices),'evaluated_vertices':len(mesh.vertices),'dimensions':dims,'location':list(ob.location),'rotation':list(ob.rotation_euler),'scale':list(ob.scale),'modifiers':[(m.name,m.type) for m in ob.modifiers],'materials':[m.name for m in ob.data.materials]})
    ev.to_mesh_clear()
provenance={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,ROOT/'tools/tile_land_macros_specs.json',*[ROOT/'assets_src'/f'{n}_4k'/f'{n}_4k.blend' for n in ('grass_medium_01','grass_medium_02','withered_grass')]]}
(OUT/'prototype_inventory.json').write_text(json.dumps({'state':'diagnostic','prototypes':report,'input_hashes':provenance},indent=2),encoding='utf-8')
print('GRASS_INVENTORY '+json.dumps(report),flush=True)
if '--diagnose' in sys.argv:sys.exit(0)

# Edit the native 3D rendering recipe rather than thinning finished sprites.
cfg.update(count=(3,4),scale=(1.10,1.35),squash=(.50,.62),dome_k=.08,
           dead=.60,hsv=(.50,1.15,2.2),
           clumps=[('grass_medium_01',v) for v in ('small_a','small_b','mid_c')])
placement=[]
def sparse_scatter(rng,gx,gy,r,c,H,h,protos,count,scale_rng,kind_scale=1.,is_stone=False,squash=(1.,1.)):
    if is_stone:raise ValueError('This first review is custom Earth only')
    sites=[(.25,.25),(.75,.25),(.25,.75),(.75,.75)]
    rng.shuffle(sites);obs=[]
    for a,b in sites[:count]:
        a+=rng.uniform(-.075,.075);b+=rng.uniform(-.075,.075)
        proto=rng.choice(protos);s=rng.uniform(*scale_rng)
        sq=rng.uniform(*squash);rot=rng.uniform(0,2*math.pi)
        for attempt in range(10):
            base=scope['tile_world'](gx,gy,r,c,a,b);base.z=scope['bump'](a,b,H)-.003
            M=Matrix.Translation(base)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)@Matrix.Diagonal((1,1,sq,1))
            corners=[M@Vector(p) for p in proto.bound_box]
            px=scope['frame_px'](corners,gx,gy,r,c)
            if max(y for x,y in px)<h-1.5:break
            # Move away from the back crop instead of crushing or clipping grass.
            a=min(.88,a+.035);b=min(.88,b+.035)
        ob=bpy.data.objects.new('short_tuft',proto.data);ob.matrix_world=M
        bpy.context.scene.collection.objects.link(ob);obs.append(ob)
        corners=[M@Vector(p) for p in proto.bound_box]
        px=scope['frame_px'](corners,gx,gy,r,c)
        assert max(y for x,y in px)<h-1,'Short tuft would clip at frame top'
        placement.append({'tile':[r,c],'frame_height':h,'ground_dome_metres':H,'root':[a,b],
                          'prototype':proto.name,'scale':s,'vertical_squash':sq,
                          'blade_height_pixels':(max(p.z for p in corners)-min(p.z for p in corners))*scope['ZPX']})
    assert len(obs)==count and 3<=count<=4
    return obs
scope['scatter']=sparse_scatter

def review_render(sc):
    path=Path(sc.render.filepath);bpy.ops.render.render(write_still=True)
    grounds=[ob for ob in sc.objects if ob.type=='MESH' and ob.name.startswith('g') and ob.name[1:].isdigit() and ob.visible_camera]
    for ob in grounds:ob.visible_camera=False
    masks=OUT/'grass_only';masks.mkdir(exist_ok=True)
    sc.render.filepath=str(masks/path.name);bpy.ops.render.render(write_still=True)
    for ob in grounds:ob.visible_camera=True
    sc.render.filepath=str(path)
scope['review_render']=review_render
scope['main']()
recipe={'state':'PROPOSED','type':'earth','clumps_per_tile':[3,4],'root_layout':'one jittered point per occupied quadrant; root advances slightly if back crop would clip it; no empty tiles',
        'tuft_scale':[1.10,1.35],'vertical_squash':[.50,.62],'dead_amount':.60,'hsv':[.50,1.15,2.2],'single_tile_dome_factor':.08,
        'placements':placement,'input_hashes':provenance,'limits':'Offline sample only, not all 152 frames or runtime acceptance'}
(OUT/'recipe.json').write_text(json.dumps(recipe,indent=2),encoding='utf-8')
print('GRASS_REVIEW_COMPLETE '+json.dumps({'placements':len(placement),'out':str(OUT)}),flush=True)
