"""Moderate tall grass with continuous periodic patch scattering."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/preview_grass_additions_r1.py'
code=source.read_text(encoding='utf-8')
# Scatter over the entire 4x4 patch, not sixteen isolated inset tiles. Toroidal
# distances keep density continuous at the outside boundary as well.
scatter='''
def periodic_roots(seed):
    rand=random.Random(seed);points=[]
    for index in range(192):
        candidates=[(rand.uniform(0,4),rand.uniform(0,4)) for _ in range(32)]
        def distance(point):
            return min((min(abs(point[0]-a),4-abs(point[0]-a))**2+
                        min(abs(point[1]-b),4-abs(point[1]-b))**2 for a,b in points),default=1.)
        points.append(max(candidates,key=distance))
    return points
patches=[periodic_roots(90270+i) for i in range(4)]
'''
code=code.replace('placements=[]',scatter+'\nplacements=[]')
start=code.index('        for k,(proto,mesh) in enumerate(zip(protos,meshes)):')
end=code.index('            ob=bpy.data.objects.new',start)
code=code[:start]+'''        patch=(row['offset']-88)//16
        rr,cc=scope['piece_order'](4)[(row['offset']-88)%16]
        tile_roots=[(i,a-cc,b-rr) for i,(a,b) in enumerate(patches[patch]) if int(a)==cc and int(b)==rr]
        for k,a,b in tile_roots:
            proto=protos[k%4];mesh=meshes[k%4]
            bb=[Vector(p) for p in proto.bound_box];native_h=max(p.z for p in bb)-min(p.z for p in bb)
            height=.14 if k%4==1 else .27
            scale=min(2.40,height/native_h)*rng.uniform(.97,1.03);angle=rng.uniform(0,2*math.pi)
            local=Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((1.,1.,2.,1.))@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
            root=scope['tile_world'](0,0,0,0,a,b);root.z=.001;roots.append((a,b))
''' +code[end:]
for old,new in (
    ('work/grass_additions_r1','work/grass_additions_r5'),
    ("'height_px':native_h*scale*scope['ZPX']","'height_px':2*native_h*scale*scope['ZPX']"),
    ('angle=rng.uniform(0,2*math.pi);radius=.085','angle=rng.uniform(0,2*math.pi);radius=.11'),
    ('sc.render.resolution_x=64*4;sc.render.resolution_y=h*4',"sc.render.resolution_x=row['size'][0]*4;sc.render.resolution_y=h*4;cam.data.ortho_scale=row['size'][0]/scope['PPU']"),
    ('up*((h/2-16)/scope[\'PPU\'])','up*((h/2-16-16)/scope[\'PPU\'])'),
    ("'clumps_per_tile':4", "'clumps_per_patch':192"),
    ("'nonuniform_scale':False", "'nonuniform_scale':True"),
    ('for i,(position,colour) in enumerate(zip((0.,.16,.50,.80),palette)):',
     "for i,(position,colour) in enumerate(zip((0.,.16,.50,.80),palette)):\n                mid=palette[1];colour=[max(0.,min(255.,m+(c-m)*1.65)) for c,m in zip(colour,mid)]"),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
path=ROOT/'work/grass_additions_r5'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(path.read_text());recipe['source_hashes'][str(source.relative_to(ROOT))]=hashlib.sha256(source.read_bytes()).hexdigest()
recipe.update(blade_height_multiplier_vs_r3=2.,height_fraction_of_r4=.4,
              material_palette_contrast=1.65,top_padding_pixels=32,side_padding_pixels=32,bottom_padding_pixels=16,
              root_scatter='periodic 4x4 patch best-candidate, no per-tile inset',
              ground_geometry_unchanged=True)
path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
